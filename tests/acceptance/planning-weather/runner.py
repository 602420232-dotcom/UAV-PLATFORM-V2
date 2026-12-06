"""Task-specific Docker acceptance wrapper. Run via the task's deploy entry."""
import base64
import datetime as dt
import json
import os
from pathlib import Path
import secrets
import subprocess as sp
import sys
import time
import urllib.request

here = Path(__file__).resolve().parent
repo = here.parents[2]
task = repo.parent
project = os.environ['DEPLOY_ENV_ID']
state = Path(os.environ['DEPLOY_STATE_FILE']).resolve()
if (project != 'dsh-uav-platform-v2-planning-weather-check' or not (repo/'.git').is_file()
        or state != task/'.worktree-space/deploy/.state.json'):
    raise SystemExit('Not the designated isolated task')
cmd = ['docker','compose','--env-file',os.devnull,'-p',project,'-f',str(here/'compose.yaml')]
env = dict(os.environ, ACCEPT_DB_PASSWORD=secrets.token_hex(24),
           ACCEPT_JWT_SECRET=base64.b64encode(secrets.token_bytes(32)).decode())
def compose(*args, **kw):
    return sp.run(cmd+list(args), env=env, check=True, **kw)
def save(**fields):
    data = json.loads(state.read_text()) if state.exists() else {}
    data.update(fields)
    temp=state.with_suffix('.tmp'); temp.write_text(json.dumps(data)); temp.replace(state)
def url():
    endpoint=compose('port','planning','8086',capture_output=True,encoding='utf-8').stdout.strip()
    if not endpoint.startswith('127.0.0.1:'): raise RuntimeError('unexpected published interface')
    return 'http://'+endpoint+'/actuator/health'
if sys.argv[1] == 'up':
    # Never rotate the credentials of a running task or attach to existing databases.
    if not compose('ps','-aq',capture_output=True,encoding='utf-8').stdout.strip():
        compose('up','-d','--pull','never')
    endpoint=url()
    for _ in range(120):
        try:
            with urllib.request.urlopen(endpoint,timeout=3) as r:
                if json.load(r).get('status')=='UP': break
        except (ValueError,OSError): pass
        time.sleep(2)
    else: raise SystemExit('Planning health did not reach UP')
    save(url=endpoint); print('Isolated planning API ready')
elif sys.argv[1] == 'smoke':
    result=compose('exec','-T','checker','python','/app/acceptance_cases.py',capture_output=True,encoding='utf-8')
    rows=json.loads(result.stdout)
    logs=compose('logs','--no-color','--no-log-prefix','python',capture_output=True,encoding='utf-8').stdout
    markers={}
    for line in logs.splitlines():
        if line.startswith('ACCEPTANCE_INPUT '):
            item=json.loads(line.split(' ',1)[1]); markers[item['task_id']]=item
    for row in rows:
        event=markers.get(row.get('task_id')) or {}
        row['python_received']=event
        row['input_match']=bool(event) and event.get('goal')==row['expected_goal'] and event.get('weather_hash')==row['expected_weather_hash'] and event.get('end')==row['api_end']
    # Never equate a completed computation with weather safety. This harness can
    # disprove these cases; an absent business verdict is explicitly unverified.
    passed=({r['case'] for r in rows}=={'calm','local_gust','full_band','missing'}
            and len(rows)==len({r['task_id'] for r in rows})==4
            and all(r['input_match'] and r['verified_outcome'] for r in rows))
    evidence=repo/'docs/planning-weather-evidence.json'; evidence.write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf-8')
    save(lastSmoke={'result':'pass' if passed else 'fail','at':dt.datetime.now(dt.timezone.utc).isoformat()})
    print('Cases recorded:',len(rows),'PASS' if passed else 'FAIL'); sys.exit(0 if passed else 1)
else: raise SystemExit('Expected up or smoke')
