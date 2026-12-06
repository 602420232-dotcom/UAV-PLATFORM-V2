"""Real issuer+gateway on the task network. Disposable credential store, no flight writes."""
import bcrypt, ipaddress, json, os, re, secrets, subprocess as sp, time
from pathlib import Path
repo=Path(__file__).resolve().parents[3]; project='dsh-uav-platform-v2-planning-weather-check'; net=project+'_default'
planning=project+'-planning-1'; checker=project+'-checker-1'; runid=secrets.token_hex(5)
db='issuerdb-'+runid; gateway='issuergw-'+runid; jarpath='/tmp/platform-probe-'+runid+'.jar'; pidpath='/tmp/platform-probe-'+runid+'.pid'
def docker(*args, **kwargs):
    return sp.run(['docker',*args],capture_output=True,text=True,encoding='utf8',errors='replace',**kwargs)
def label(cid): return docker('inspect','--format','{{index .Config.Labels "dsh.env-id"}}',cid).stdout.strip()
assert all(label(c)==project for c in [planning,checker]);assert docker('network','inspect','--format','{{index .Labels "dsh.env-id"}}',net).stdout.strip()==project
addr=docker('inspect','--format','{{(index .NetworkSettings.Networks "'+net+'").IPAddress}}',planning,check=True).stdout.strip();assert ipaddress.ip_address(addr).is_private
accounts={role:('qa_'+role.lower()+'_'+runid,secrets.token_urlsafe(18)) for role in ['OPERATOR','OBSERVER']}
common=['--pull','never','--network',net,'--label','dsh.env-id='+project]; env=dict(os.environ,MYSQL_ROOT_PASSWORD=secrets.token_hex(16),MYSQL_PASSWORD=secrets.token_hex(16));created=[]; started=False
expected=json.loads((repo/'docs/wrf-provenance-screen.json').read_text())['response']
report={'gatewayLogin':True,'fixtureAccounts':True,'publishedHostPorts':False,'rowId':expected['rowId'],'checks':[]}
try:
    c=docker('run','-d',*common,'--name',db,'--tmpfs','/var/lib/mysql','-e','MYSQL_ROOT_PASSWORD','-e','MYSQL_PASSWORD','-e','MYSQL_USER=acceptance','-e','MYSQL_DATABASE=uav_platform','mysql:8.4.7',env=env,check=True).stdout.strip();created.append(c)
    def sql(query):return docker('exec','-i',c,'sh','-c','MYSQL_PWD="$MYSQL_PASSWORD" exec mysql --protocol=tcp -h127.0.0.1 -uacceptance -N -B uav_platform',input=query)
    for _ in range(90):
        if sql('SELECT 1;').returncode==0:break
        time.sleep(1)
    else: raise RuntimeError('disposable account DB unavailable')
    schema=(repo/'scripts/init-rbac.sql').read_text(encoding='utf8');ddl=re.findall(r'CREATE TABLE IF NOT EXISTS .*?;',schema,re.S);seeds=re.search(r'INSERT INTO `sys_role` .*?;',schema,re.S).group();assert len(ddl)>=6
    fixture='\n'.join(ddl+[seeds]);
    for role,(user,pw) in accounts.items():
        digest=bcrypt.hashpw(pw.encode(),bcrypt.gensalt(prefix=b'2a')).decode();fixture+=f"\nINSERT INTO sys_user(username,password,status) VALUES ('{user}','{digest}',1); INSERT INTO sys_user_role(user_id,role_id) SELECT LAST_INSERT_ID(),id FROM sys_role WHERE role_code='{role}';"
    assert sql(fixture).returncode==0,'disposable RBAC fixture failed'
    issuer=repo/'services/platform-api/target/platform-api-2.0.0.jar';gwjar=repo/'gateway/api-gateway/target/api-gateway-2.0.0.jar';assert issuer.is_file() and gwjar.is_file()
    docker('cp',str(issuer),planning+':'+jarpath,check=True)
    # Inherit the task's signing configuration without extracting it. The issuer
    # shares the task container namespace but uses a dedicated disposable database.
    issuer_proc=sp.Popen(['docker','exec','-e','MYSQL_HOST='+db,'-e','SPRING_DATASOURCE_URL=jdbc:mysql://'+db+':3306/uav_platform?useUnicode=true&characterEncoding=UTF-8&useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=Asia/Shanghai','-e','MYSQL_USERNAME=acceptance','-e','MYSQL_PASSWORD','-e','KAFKA_BOOTSTRAP_SERVERS=kafka:9092',planning,'sh','-c','echo $$ > "$2"; exec java -Xmx320m -jar "$1" --server.port=8081 --logging.level.root=WARN', 'probe',jarpath,pidpath],env=env,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,encoding='utf8',errors='replace');started=True
    # Drain continuously so a full stdout pipe cannot stall JVM startup. Keep only diagnostic categories.
    import threading
    categories=set()
    def collect():
        for msg in issuer_proc.stdout:
            categories.update(re.findall(r'Caused by: ([\w.$]+)',msg))
            for marker in ('Unsupported character encoding','Unknown database','Access denied for user','Communications link failure','Could not resolve placeholder','APPLICATION FAILED TO START','Connection refused','already in use','started on port','UnknownHostException','UnsatisfiedDependencyException'):
                if marker in msg: categories.add(marker)
    drain=threading.Thread(target=collect,daemon=True);drain.start()
    gid=docker('run','-d',*common,'--name',gateway,'--add-host','planning-api:'+addr,'--add-host','platform-api:'+addr,'-e','REDIS_HOST=redis','-e','SPRING_DATA_REDIS_HOST=redis','-e','SPRING_CLOUD_NACOS_DISCOVERY_ENABLED=false','-e','SPRING_CLOUD_GATEWAY_DISCOVERY_LOCATOR_ENABLED=false','--mount','type=bind,source='+str(gwjar)+',target=/app/gateway.jar,readonly','eclipse-temurin:21-jre-alpine','java','-Xmx256m','-jar','/app/gateway.jar',check=True).stdout.strip();created.append(gid)
    for host,port in [(addr,8081),(gateway,8088)]:
        for _ in range(65):
            if docker('exec',checker,'python','-c','import socket,sys;socket.create_connection((sys.argv[1],int(sys.argv[2])),1).close()',host,str(port)).returncode==0:break
            if port==8081 and issuer_proc.poll() is not None:
                # Capture only class / configuration identifiers, not values or log bodies.
                drain.join(timeout=2)
                raise RuntimeError('issuer startup categories: '+str(sorted(categories)))
            time.sleep(1)
        else:raise RuntimeError('listener unavailable: '+str(port)+' categories: '+str(sorted(categories)))
    client='''import sys,json
from urllib.request import urlopen,Request
from urllib.error import HTTPError
x=json.load(sys.stdin);base='http://'+x['gateway']+':8088';out=[]
def req(path,data=None,token=None):
 headers={'Content-Type':'application/json'}
 if token: headers['Authorization']='Bearer '+token
 request=Request(base+path,headers=headers,data=json.dumps(data).encode() if data else None)
 try:r=urlopen(request,timeout=12)
 except HTTPError as ex:r=ex
 raw=r.read(); obj={}
 try:obj=json.loads(raw)
 except ValueError:pass
 return r.status,obj
path='/api/v1/planning/tasks/'+str(x['row'])+'/result';h,obj=req(path);out.append(dict(role='anonymous',resultHttp=h,matched=False,returned=bool(obj.get('data'))))
for role,(u,p) in x['accounts'].items():
 h,login=req('/api/v1/auth/login',dict(username=u,password=p));l=login.get('data') or {};summary=dict(role=role,loginHttp=h,loginCode=login.get('code'),issuedRole=l.get('role'));out.append(summary)
 if l.get('token') and l.get('role')==role:
  h,obj=req(path,token=l['token']);data=obj.get('data') or {};summary.update(resultHttp=h,resultCode=obj.get('code'),matched=data.get('taskId')==x['biz'],returned=bool(data))
print(json.dumps(out))'''
    probe=docker('exec','-i',checker,'python','-c',client,input=json.dumps(dict(gateway=gateway,accounts=accounts,row=expected['rowId'],biz=expected['taskId'])),check=True);report['checks']=json.loads(probe.stdout)
finally:
    if started:
        assert label(planning)==project
        docker('exec',planning,'sh','-c','if test -s "$2"; then p=$(cat "$2"); if test -r /proc/$p/cmdline && grep -Fq -- "$1" /proc/$p/cmdline; then kill "$p"; fi; fi; rm -f -- "$1" "$2"','cleanup',jarpath,pidpath,check=True)
    for cid in reversed(created):
        assert label(cid)==project;docker('rm','-fv',cid,check=True)
(repo/'docs/evidence/planning-ui/gateway-issued-roles-fixed.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report))
checks=report['checks'];assert checks[0]['resultHttp'] in (401,403) and not checks[0]['returned'];assert checks[1].get('matched') and checks[1].get('issuedRole')=='OPERATOR';assert checks[2].get('issuedRole')=='OBSERVER' and checks[2].get('resultHttp')==403 and checks[2].get('resultCode')==1002 and not checks[2].get('returned')
