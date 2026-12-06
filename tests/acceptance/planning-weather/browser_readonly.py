"""Render the built console against a read-only replay of five isolated API responses.
The sixth response is explicitly an old-format fixture. No flight operation is exposed.
"""
import base64, json, os, subprocess as sp, tempfile, threading, time
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import urlopen
import websocket

root=Path(__file__).resolve().parents[3]; dist=root/'console/dist'; assert (dist/'index.html').is_file()
expected=json.loads((root/'docs/planning-weather-evidence.json').read_text()); wrf=json.loads((root/'docs/wrf-provenance-screen.json').read_text())['response']
rows=[(r['case'],r['row_id'],r['task_id']) for r in expected]+[('wrf',wrf['rowId'],wrf['taskId'])]
project='dsh-uav-platform-v2-planning-weather-check'; checker=project+'-checker-1'
assert sp.check_output(['docker','inspect','--format','{{index .Config.Labels "dsh.env-id"}}',checker],text=True).strip()==project
helper=(Path(__file__).parent/'cases.py').read_text().split('# One diagnostic batch identifier')[0]
client=helper+'''
rows=json.load(__import__('sys').stdin);out=[]
for case,row,biz in rows:
 a,t=call('/tasks/'+str(row));b,r=call('/tasks/'+str(row)+'/result'); assert a==b==200 and t['code']==r['code']==200 and t['data']['taskId']==r['data']['taskId']==biz
 task=t['data'];out.append([{k:task.get(k) for k in ['id','taskId','algorithmType','status','createdAt','completedAt']},r['data']])
print(json.dumps(out))'''
proc=sp.run(['docker','exec','-i',checker,'python','-c',client],capture_output=True,input=json.dumps(rows),text=True,timeout=90);assert proc.returncode==0,'Cannot read isolated planning samples'
pairs=json.loads(proc.stdout);rows.append(('old_fixture',99001,'old-fixture'));pairs.append([dict(id=99001,taskId='old-fixture',algorithmType='fixture',status='SUCCESS',createdAt='2026-01-01T00:00:00'),dict(taskId='old-fixture',waypointsJson='[]')]);results={str(t['id']):r for t,r in pairs}
# Explicitly synthetic faults; never request these row IDs from the backend.
for case, row, biz in [('not_ready_fixture',99002,'pending-result'),('read_failure_fixture',99003,'failed-read'),('corrupt_points_fixture',99004,'corrupt-points')]:
 rows.append((case,row,biz)); task=dict(id=row,taskId=biz,algorithmType='fixture',status='SUCCESS',createdAt='2026-01-01T00:00:00')
 result=dict(taskId=biz,waypointsJson='not-json',weatherRisk=dict(status='WIND_THRESHOLD_EXCEEDED',scope='REFERENCED_WIND_GRID',reason='CANDIDATE_CROSSES_EXCEEDANCE',affectedSegments=[0]))
 pairs.append([task,result]); results[str(row)]=result
observed_requests=[]
class Site(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kw): super().__init__(*args,directory=str(dist),**kw)
 def log_message(self,*args): pass
 def do_GET(self):
  path=self.path.split('?')[0]
  if path.startswith('/api/v1/planning/tasks/') and path.endswith('/result'): observed_requests.append(path)
  if path in ('/api/v1/planning/tasks/99002/result','/api/v1/planning/tasks/99003/result'):
   pending='/99002/' in path; raw=json.dumps({'code':3000 if pending else 500,'message':'fixture','data':None}).encode();self.send_response(200 if pending else 500);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(raw);return
  if path.startswith('/api/'):
   if path=='/api/v1/planning/tasks': data=[t for t,r in pairs]
   elif path.startswith('/api/v1/planning/tasks/') and path.endswith('/result'): data=results[path.split('/')[-2]]
   elif 'demo-mode' in path: data={'demoMode':False}
   else: data=[]
   raw=json.dumps({'code':200,'data':data}).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(raw);return
  if path in ['/planning','/login','/dashboard','/']: self.path='/index.html'
  return super().do_GET()
site=ThreadingHTTPServer(('127.0.0.1',0),Site);threading.Thread(target=site.serve_forever,daemon=True).start(); url='http://127.0.0.1:'+str(site.server_port)
edge=Path(os.environ['ProgramFiles(x86)'])/'Microsoft/Edge/Application/msedge.exe'; output=root/'docs/evidence/planning-ui';output.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
 browser=sp.Popen([str(edge),'--headless=new','--disable-gpu','--disable-background-networking','--no-first-run','--remote-debugging-port=0','--user-data-dir='+temp,'--window-size=1400,960','about:blank'],stdout=sp.DEVNULL,stderr=sp.DEVNULL)
 try:
  active=Path(temp)/'DevToolsActivePort'
  for _ in range(150):
   if active.exists(): break
   time.sleep(.1)
  port=active.read_text().splitlines()[0];target=next(x for x in json.load(urlopen('http://127.0.0.1:'+port+'/json/list')) if x['type']=='page');ws=websocket.create_connection(target['webSocketDebuggerUrl'],suppress_origin=True,timeout=12);seq=0
  def command(method,params=None):
   global seq
   seq+=1;i=seq;ws.send(json.dumps(dict(id=i,method=method,params=params or {})))
   while True:
    msg=json.loads(ws.recv());
    if msg.get('id')==i:
     if 'error' in msg: raise RuntimeError(method+' failed')
     return msg['result']
  def js(expr):
   response=command('Runtime.evaluate',{'expression':expr,'returnByValue':True})
   if response.get('exceptionDetails'): raise RuntimeError('Evaluation failed: '+response['exceptionDetails']['text'])
   return response['result'].get('value')
  def wait(expr):
   for _ in range(100):
    if js(expr): return
    time.sleep(.12)
   text=js("Array.from(document.querySelectorAll('[role=dialog]')).filter(e=>e.offsetWidth>0).map(e=>e.innerText).join(' / ')")
   raise RuntimeError('Expected case '+case+' row '+str(row)+'; observed dialog: '+str(text)[:350]+'; result GETs='+str(observed_requests[-3:]))
  command('Page.enable'); case='role-routing'; row='none'; route_matrix=[]
  # Browser-session fixtures, not externally issued accounts.
  for role,expected_path in [('anonymous','/login'),('OBSERVER','/dashboard')]:
   before=len(observed_requests); setup='localStorage.clear()'
   if role=='OBSERVER':
    setup+=";localStorage.setItem('uav_platform_token','ui-fixture-only');localStorage.setItem('uav_platform_user_info',JSON.stringify({username:'fixture',role:'OBSERVER'}))"
   init=command('Page.addScriptToEvaluateOnNewDocument',{'source':setup})['identifier']
   command('Page.navigate',{'url':url+'/planning'});wait('location.pathname==='+json.dumps(expected_path)+' && !!document.querySelector("#app") && document.body.innerText.trim().length>0')
   assert len(observed_requests)==before and not js("Boolean(document.querySelector('.planning-page'))")
   route_matrix.append(dict(role=role,requested='/planning',landed=js('location.pathname'),planningResultReads=0,source='browser session fixture; not issuer login'))
   command('Page.removeScriptToEvaluateOnNewDocument',{'identifier':init})
  command('Page.enable');command('Page.addScriptToEvaluateOnNewDocument',{'source':"localStorage.setItem('uav_platform_token','ui-fixture-only');localStorage.setItem('uav_platform_user_info',JSON.stringify({username:'fixture',role:'OPERATOR'}));"});command('Page.navigate',{'url':url+'/planning'});
  labels=['未超过本次风速阈值','指定航段风速超限','指定航段风速超限','无法评估','未超过本次风速阈值','无评估结果','当前无可读取结果','查询失败或结果标识不匹配','指定航段风速超限'];summary=[]
  for i,(case,row,biz) in enumerate(rows):
   if i==4: command('Page.reload',{'ignoreCache':True})
   expr="Array.from(document.querySelectorAll('.el-table__row')).filter(r=>r.cells[0]?.innerText.trim()==="+json.dumps(str(row))+").flatMap(r=>Array.from(r.querySelectorAll('button'))).find(b=>b.innerText.trim()==='结果' && !b.disabled && b.getClientRects().length)"
   # Wait for the actual named control, not just the first button in a row.
   wait('Boolean('+expr+')'); js('('+expr+').scrollIntoView({block:"center"})')
   hit="(()=>{const b="+expr+"; if(!b)return null;const r=b.getBoundingClientRect(), x=r.left+r.width/2,y=r.top+r.height/2;return b.contains(document.elementFromPoint(x,y))?{x,y}:null})()"
   wait(hit); point=js(hit); assert point, 'button was replaced before dispatch'
   previous=len(observed_requests)
   for kind in ('mousePressed','mouseReleased'):
    command('Input.dispatchMouseEvent',dict(type=kind,button='left',clickCount=1,**point))
   dlg="Array.from(document.querySelectorAll('[role=dialog]')).find(e=>e.offsetWidth>0)";wait('('+dlg+')?.innerText.includes('+json.dumps(labels[i])+') && ('+dlg+')?.innerText.includes('+json.dumps(biz)+')');body=js('('+dlg+').innerText');assert '可飞' not in body
   requested='/api/v1/planning/tasks/'+str(row)+'/result';assert observed_requests[previous:]==[requested], (case,observed_requests[previous:])
   if i in (1,2): assert '第 1 航段' in body
   if case=='wrf':
    assert all(text in body for text in ('有地理参考的风场筛查','时区未注明','10 m/s','航段覆盖：域内',wrf['weatherRisk']['provenance']['sourceSha256']))
   if case=='corrupt_points_fixture': assert '航点缺失或格式异常' in body and '第 1 航段' in body
   if case in ('not_ready_fixture','read_failure_fixture'): assert '未超过本次风速阈值' not in body and '指定航段风速超限' not in body
   file=output/(case+'.png');file.write_bytes(base64.b64decode(command('Page.captureScreenshot',{'format':'png'})['data']));summary.append(dict(case=case,rowId=row,taskId=biz,label=labels[i],resultGet=requested,source=('legacy fixture' if i==5 else 'error fixture') if i>=5 else 'read-only isolated API replay',screenshot=file.name));js('('+dlg+").querySelector('.el-dialog__headerbtn').click()");wait('!('+dlg+')')
  route_matrix.append(dict(role='OPERATOR',requested='/planning',landed=js('location.pathname'),planningResultReads=len(observed_requests),source='browser session fixture; not issuer login'))
  assert route_matrix[-1]['landed']=='/planning' and len(observed_requests)==len(rows)
  (output/'role-routing.json').write_text(json.dumps(route_matrix,indent=2),encoding='utf8')
  (output/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8');print('PASS: five API replays, four fixtures, switch and reload')
 finally:
  browser.terminate();browser.wait(timeout=20);site.shutdown()
