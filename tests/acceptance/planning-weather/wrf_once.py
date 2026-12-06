"""One historical WRF wind screening through the isolated backend, no flight dispatch."""
import hashlib, json, subprocess, sys
from pathlib import Path
import netCDF4
import numpy as np
from scipy.interpolate import LinearNDInterpolator

SOURCE=Path(sys.argv[1]); LIMIT=10.0  # diagnostic threshold in m/s, not aircraft performance
PROJECT='dsh-uav-platform-v2-planning-weather-check'; CHECKER=PROJECT+'-checker-1'
assert subprocess.check_output(['docker','inspect','--format','{{index .Config.Labels "dsh.env-id"}}',CHECKER],text=True).strip()==PROJECT
with netCDF4.Dataset(SOURCE) as d:
    def field(k): return np.ma.asarray(d[k][0]).astype(float).filled(np.nan)
    lat,lon,u,v,c,s=map(field,['XLAT','XLONG','U10','V10','COSALPHA','SINALPHA'])
    assert d['U10'].units==d['V10'].units=='m s-1'
    stamp=b''.join(d['Times'][0].tolist()).decode(); dx,dy=float(d.DX),float(d.DY)
    source_shape=list(u.shape)
# Small interior tile fixed by domain center, chosen independently of wind magnitude.
y,x=(n//2 for n in u.shape); west=float(lon[y,x])-.09; south=float(lat[y,x])-.09; step=.03
X,Y=np.meshgrid(west+step*np.arange(7),south+step*np.arange(7)); geom=np.column_stack((lon.ravel(),lat.ravel())); eu=u*c-v*s; nv=v*c+u*s
wind=LinearNDInterpolator(geom,np.column_stack((eu.ravel(),nv.ravel())))(X,Y)
assert np.isfinite(wind).all()
weather=dict(grid=dict(west=west,south=south,dx=step,dy=step),windLimitMps=LIMIT,u10=wind[:,:,0].tolist(),v10=wind[:,:,1].tolist())
# Single horizontal candidate from column 1 through 5 of row 3; use the separate native
# magnitude (invariant to wind rotation) of the neighbouring source grid points as a cross-check.
start=dict(lon=float(X[3,1]),lat=float(Y[3,1]),alt=10); end=dict(lon=float(X[3,5]),lat=float(Y[3,5]),alt=10)
segment_max=float(np.hypot(wind[3,1:6,0],wind[3,1:6,1]).max()); mask=(abs(lat-start['lat'])<=step/2)&(lon>=start['lon']-step/2)&(lon<=end['lon']+step/2)
native=np.hypot(u[mask],v[mask]); assert native.size and np.isfinite(native).all()
with SOURCE.open('rb') as fp: sha=hashlib.file_digest(fp,'sha256').hexdigest()
weather['provenance']=dict(source=SOURCE.name,sourceSha256=sha,validTime=stamp,variableHeightM=10,windUnits='m/s',thresholdSource='historical diagnostic threshold')
# Times in this file has no explicit zone: do not invent one.
payload=dict(start=start,end=end,uavModel='WRF-historical-screen',optimizationTarget='RISK',constraints=dict(weather_context=weather))
client="import base64, hashlib, hmac, json, os, time\nfrom urllib.request import Request, urlopen\nfrom urllib.error import HTTPError, URLError\n\ndef canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':')).encode()\ndef enc(x): return base64.urlsafe_b64encode(x).rstrip(b'=').decode()\ndef call(path, body=None):\n    prefix=enc(canonical({'alg':'HS256'}))+'.'+enc(canonical({'sub':'acceptance','roles':['OPERATOR'],'exp':int(time.time())+180}))\n    auth=prefix+'.'+enc(hmac.digest(base64.b64decode(os.environ['ACCEPT_JWT_SECRET']),prefix.encode(),'sha256'))\n    req=Request('http://planning:8086/api/v1/planning'+path, data=canonical(body) if body else None, headers={'Authorization':'Bearer '+auth,'Content-Type':'application/json'})\n    try:\n        with urlopen(req,timeout=8) as resp: return resp.status,json.load(resp)\n    except HTTPError as e: return e.code,{}\n    except (URLError, TimeoutError, ValueError): return None,{}"+'''
body=json.load(__import__("sys").stdin); http,reply=call('/path',body); assert http==reply['code']==200, (http,reply.get('code')); task=reply['data']; row=str(task['id'])
for _ in range(40):
    h,t=call('/tasks/'+row); status=(t.get('data') or {}).get('status');
    if status in ('FAILED','SUCCESS'): break
    time.sleep(1)
h,res=call('/tasks/'+row+'/result'); obj=res.get('data') or {}; print(json.dumps(dict(taskId=task['taskId'], rowId=task['id'], status=status, resultCode=res.get('code'), matched=obj.get('taskId')==task['taskId'],weatherRisk=obj.get('weatherRisk'))))
'''
cmd=subprocess.run(['docker','exec','-i',CHECKER,'python','-c',client],input=json.dumps(payload),capture_output=True,text=True,timeout=90); assert cmd.returncode==0, 'API submission/read failed; do not auto-repeat'
api=json.loads(cmd.stdout); expected='WIND_THRESHOLD_EXCEEDED' if segment_max>LIMIT else 'NO_THRESHOLD_EXCEEDANCE'
assert api['matched'] and api['resultCode']==200 and api['status']=='SUCCESS' and api['weatherRisk']['status']==expected and api['weatherRisk']['scope']=='REFERENCED_WIND_GRID'
assert api['weatherRisk'].get('provenance')==dict(weather['provenance'],coverage='COVERED',thresholdMps=LIMIT), 'provenance read-back mismatch'
assert (native.max()>LIMIT)==(segment_max>LIMIT), 'native comparison disagrees'
report=dict(source=SOURCE.name,sha256=sha,wrf_times=stamp,native_shape=source_shape,native_spacing_m=[dx,dy],method='Earth-relative rotated U10/V10, linear Delaunay interpolation on XLONG/XLAT; no extrapolation',grid=weather['grid'],target_shape=[7,7],start=start,end=end,threshold_mps=LIMIT,segment_max_mps=segment_max,native_corridor_max_mps=float(native.max()),native_corridor_points=int(native.size),response=api)
Path('docs/wrf-provenance-screen.json').write_text(json.dumps(report,indent=2),encoding='utf-8'); print(json.dumps(report))
