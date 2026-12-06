"""Probe repository gateway wiring on the existing task network; no credentials or writes."""
import json, subprocess as sp, time
from pathlib import Path
repo=Path(__file__).resolve().parents[3]
p='dsh-uav-platform-v2-planning-weather-check'; net=p+'_default'; name=p+'-gateway-probe'
def run(*args, **kwargs):
    return sp.run(['docker',*args],capture_output=True,text=True,**kwargs)
for service in ('planning','checker'):
    name_id=p+'-'+service+'-1'
    assert run('inspect','--format','{{index .Config.Labels "dsh.env-id"}}',name_id).stdout.strip()==p
assert run('network','inspect','--format','{{index .Labels "dsh.env-id"}}',net).stdout.strip()==p
jar=repo/'gateway/api-gateway/target/api-gateway-2.0.0.jar';assert jar.is_file()
addr=run('inspect','--format','{{(index .NetworkSettings.Networks "'+net+'").IPAddress}}',p+'-planning-1',check=True).stdout.strip()
import ipaddress
assert ipaddress.ip_address(addr).is_private
cid=run('run','-d','--pull','never','--network',net,'--network-alias','gateway-probe','--name',name,'--label','dsh.env-id='+p,'--add-host','planning-api:'+addr,'-e','REDIS_HOST=redis','-e','SPRING_DATA_REDIS_HOST=redis','-e','SPRING_CLOUD_NACOS_DISCOVERY_ENABLED=false','-e','SPRING_CLOUD_GATEWAY_DISCOVERY_LOCATOR_ENABLED=false','--mount','type=bind,source='+str(jar)+',target=/app/gateway.jar,readonly','eclipse-temurin:21-jre-alpine','java','-jar','/app/gateway.jar',check=True).stdout.strip()
try:
    # Only the HTTP listener is polled. The actual result request is sent once.
    probe="import socket; socket.create_connection(('gateway-probe',8088),timeout=1).close()"
    for _ in range(45):
        if run('exec',p+'-checker-1','python','-c',probe).returncode==0: break
        if run('inspect','--format','{{.State.Running}}',cid).stdout.strip()!='true': raise RuntimeError('Gateway process stopped; inspect before retry')
        time.sleep(1)
    else: raise RuntimeError('Gateway listener did not become ready')
    row=json.loads((repo/'docs/wrf-provenance-screen.json').read_text())['response']['rowId']
    src='''import sys,json
from urllib.request import urlopen
from urllib.error import HTTPError
try: r=urlopen(sys.argv[1],timeout=10)
except HTTPError as e: r=e
print(json.dumps(dict(http=r.status,bodyBytes=len(r.read()),requestIdPresent=bool(r.headers.get('X-Request-ID')))))'''
    path='/api/v1/planning/tasks/'+str(row)+'/result'; response=json.loads(run('exec',p+'-checker-1','python','-c',src,'http://gateway-probe:8088'+path,check=True).stdout)
    report=dict(listenerPort=8088,hostPortPublished=False,requestedPath=path,anonymousResponse=response,issuerLoginTested=False)
    (repo/'docs/evidence/planning-ui/gateway-anonymous-probe.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report))
finally:
    assert run('inspect','--format','{{index .Config.Labels "dsh.env-id"}}',cid).stdout.strip()==p
    run('rm','-f',cid,check=True)
