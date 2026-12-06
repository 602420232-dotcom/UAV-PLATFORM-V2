"""Synthetic isolated time comparison plus read-only API role matrix. No flight dispatch."""
import json, subprocess as sp
from pathlib import Path

repo=Path(__file__).resolve().parents[3]
project='dsh-uav-platform-v2-planning-weather-check'; checker=project+'-checker-1'
assert sp.check_output(['docker','inspect','--format','{{index .Config.Labels "dsh.env-id"}}',checker],text=True).strip()==project
# Existing ephemeral test identity is used only inside its labelled task environment.
helper=(Path(__file__).parent/'cases.py').read_text().split('# One diagnostic batch identifier')[0]
client=helper+'''
import uuid
row=sys_input=json.load(__import__('sys').stdin)['rowId']
roles=[]
try:
    with urlopen('http://planning:8086/api/v1/planning/tasks/'+str(row)+'/result',timeout=8) as resp:
        got=json.load(resp); roles.append(dict(role='anonymous',http=resp.status,returned=bool(got.get('data'))))
except HTTPError as exc: roles.append(dict(role='anonymous',http=exc.code,returned=False))
status,data=call('/tasks/'+str(row)+'/result'); roles.append(dict(role='OPERATOR',http=status,returned=data.get('code')==200 and bool(data.get('data'))))
rows=[];batch=uuid.uuid4().hex
for label,stamp,expect in [('same','2026-09-15T01:00:00Z','CANDIDATE_WIND_SCREEN_ONLY'),('mismatch','2026-09-15T02:00:00Z','VALID_TIME_MISMATCH'),('unqualified','2026-09-15_01:00:00','VALID_TIME_UNCOMPARABLE'),('outside','2026-09-15T01:00:00Z','GRID_DOES_NOT_COVER_CANDIDATE'),('invalid_wind','2026-09-15T01:00:00Z','GRID_OR_COORDINATES_INVALID')]:
    weather=dict(grid=dict(west=100,south=40,dx=1,dy=1),windLimitMps=12,u10=[[0,0]],v10=[[0,0]],provenance=dict(validTime=stamp,source='time-comparison-fixture'))
    body=dict(start=dict(lon=100,lat=40,alt=10),end=dict(lon=101,lat=40,alt=10),optimizationTarget='RISK',constraints=dict(requestedValidTime='2026-09-15T09:00:00+08:00',weather_context=weather,acceptance_batch=batch))
    if label=='outside': body['end']['lon']=105
    if label=='invalid_wind': weather['u10']=[[0,'missing']]
    h,reply=call('/path',body); assert h==200 and reply.get('code')==200; task=reply['data']; rid=str(task['id'])
    for _ in range(30):
        h,r=call('/tasks/'+rid+'/result')
        if r.get('code')==200: break
        time.sleep(1)
    obj=r.get('data') or {}; risk=obj.get('weatherRisk') or {}; assert obj.get('taskId')==task['taskId'] and risk.get('reason')==expect
    assert risk['status']==('NO_THRESHOLD_EXCEEDANCE' if label=='same' else 'WEATHER_UNAVAILABLE')
    coverage=risk['provenance']['coverage']
    expected_coverage={'same':'COVERED','outside':'OUTSIDE'}.get(label,'UNKNOWN')
    assert coverage==expected_coverage
    if label!='same': assert json.loads(obj['waypointsJson'])==[]
    rows.append(dict(case=label,taskId=task['taskId'],reason=risk['reason'],status=risk['status'],coverage=coverage))
print(json.dumps(dict(timeCases=rows,serviceAccess=roles)))
'''
source=json.loads((repo/'docs/wrf-provenance-screen.json').read_text())
r=sp.run(['docker','exec','-i',checker,'python','-c',client],input=json.dumps(source['response']),capture_output=True,text=True,timeout=125)
assert r.returncode==0,'Isolated comparison failed; inspect state before repeating'
report=json.loads(r.stdout);assert report['serviceAccess'][0]['http'] in (401,403) and not report['serviceAccess'][0]['returned'] and report['serviceAccess'][1]['returned']
(repo/'docs/evidence/planning-ui/time-grid-and-access.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report))
