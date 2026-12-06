"""Black-box calls inside this task's private Compose network only."""
import base64, hashlib, hmac, json, os, time
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def enc(x): return base64.urlsafe_b64encode(x).rstrip(b'=').decode()
def call(path, body=None):
    prefix=enc(canonical({'alg':'HS256'}))+'.'+enc(canonical({'sub':'acceptance','roles':['OPERATOR'],'exp':int(time.time())+180}))
    auth=prefix+'.'+enc(hmac.digest(base64.b64decode(os.environ['ACCEPT_JWT_SECRET']),prefix.encode(),'sha256'))
    req=Request('http://planning:8086/api/v1/planning'+path, data=canonical(body) if body else None, headers={'Authorization':'Bearer '+auth,'Content-Type':'application/json'})
    try:
        with urlopen(req,timeout=8) as resp: return resp.status,json.load(resp)
    except HTTPError as e: return e.code,{}
    except (URLError, TimeoutError, ValueError): return None,{}

# One diagnostic batch identifier shared across all four cases; not a flight input.
import uuid
batch = uuid.uuid4().hex
rows=[]
start={'lon':0,'lat':2,'alt':100}; end={'lon':4,'lat':2,'alt':100}
for case in ('calm','local_gust','full_band','missing'):
    u=[[0]*5 for _ in range(5)]
    if case=='local_gust': u[2][2]=30
    if case=='full_band':
        for line in u: line[2]=30
    weather={'u10':u,'v10':[[0]*5 for _ in range(5)]} if case!='missing' else None
    constraints={'weather_context':weather} if weather is not None else {}
    constraints['acceptance_batch']=batch
    constraints['weather_grid']='synthetic_unit_xy'
    code,reply=call('/path',dict(start=start,end=end,optimizationTarget='RISK',uavModel='synthetic',constraints=constraints))
    task=reply.get('data') or {}
    rows.append(dict(case=case, request_http=code, request_code=reply.get('code'), task_id=task.get('taskId'), row_id=task.get('id'),expected_goal=[4,2],api_end=end,expected_weather_hash=hashlib.sha256(canonical(weather)).hexdigest() if weather else None))
for _ in range(30):
    pending=False
    for row in rows:
        if not row['row_id'] or row.get('status') in ('SUCCESS','FAILED','TIMEOUT','CANCELLED'): continue
        code,reply=call('/tasks/'+str(row['row_id'])); task=reply.get('data') or {}
        row.update(status_http=code,status=task.get('status'),error=task.get('errorMsg'))
        if task.get('status') not in ('SUCCESS','FAILED','TIMEOUT','CANCELLED'): pending=True
    if not pending: break
    time.sleep(1)
for row in rows:
    code,r=call('/tasks/'+str(row['row_id'])+'/result') if row['row_id'] else (None,{})
    result=r.get('data') or {}; raw=result.get('waypointsJson'); pts=json.loads(raw) if isinstance(raw,str) else []
    verdict=result.get('weatherRisk') or {}
    row.update(result_http=code,result_code=r.get('code'),result_task_id=result.get('taskId'),waypoints=pts,weather_risk=verdict)
    matched=bool(row['task_id'] and row['task_id']==result.get('taskId') and row.get('status')=='SUCCESS' and code==200 and r.get('code')==200)
    if row['case']=='calm':
        observed=(verdict.get('status')=='NO_THRESHOLD_EXCEEDANCE' and isinstance(pts,list) and len(pts)>=2
                  and all(pts[0].get(k)==start[k] and pts[-1].get(k)==end[k] for k in ('lon','lat','alt')))
    elif row['case']=='missing':
        observed=(verdict.get('status')=='WEATHER_UNAVAILABLE' and verdict.get('reason')=='WEATHER_MISSING' and pts==[])
    else:
        observed=(verdict.get('status')=='WIND_THRESHOLD_EXCEEDED' and verdict.get('affectedSegments')==[0] and pts==[])
    row['verified_outcome']=bool(matched and observed)
print(json.dumps(rows))
