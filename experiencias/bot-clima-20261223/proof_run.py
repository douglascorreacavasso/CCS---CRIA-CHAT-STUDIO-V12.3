import os, json, pathlib, threading, time, hashlib, subprocess, sys, socket, urllib.request, urllib.error
from playwright.sync_api import sync_playwright
import new_api_server as api
ROOT=pathlib.Path(__file__).resolve().parent
SOURCE=ROOT/'ccs'/'PROGRAMA_V1'
PROOF=ROOT/'proof';PROOF.mkdir(exist_ok=True)
CORE=SOURCE/'studio'/'automation_core.js'
CORE_SHA='0c12e38ed47e609efbadd8ced4f0c9e352c24e71db48cf429d6ac9bc7a60762f'
API_BLOB='4177b2dec6f8b81cebee858126e3810c359b3be5'
def bsha(p):
 b=p.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
assert sha(CORE.read_bytes())==CORE_SHA
assert bsha(ROOT/'new_api_server.py')==API_BLOB
checks=[]
def ck(k,x):
 assert x,k
 checks.append(k)
def gen(payload,ctx):
 if ctx.cancel.is_set():raise ValueError('cancelled')
 # Fixed source, fixed model only; no arbitrary input/code execution.
 cmd=['node','-e',"const A=require(process.argv[1]);const w=A.n8nBuild('weather',{id:'demo'});A.validateWorkflow(w);process.stdout.write(JSON.stringify({workflow:w,native_tests:A.testAll()}));",str(CORE)]
 r=subprocess.run(cmd,cwd=str(ROOT),capture_output=True,check=True,timeout=15)
 v=json.loads(r.stdout);w=v['workflow']
 if w['active'] or any(n.get('credentials') for n in w['nodes']):raise ValueError('unsafe export')
 v.update({'workflow_sha256':sha(canonical(w)),'node_count':len(w['nodes']),'edge_count':sum(len(branch) for c in w['connections'].values() for branch in c['main']),'source_sha256':CORE_SHA})
 return v
operation=api.Operation('ccs.weather.generate','Export CCS draft weather model without credentials',api.object_schema({'model':{'type':'string','enum':['weather']}}),gen,False,'CCS pinned native automation_core.js; explicit local candidate adapter')
server=api.LocalServer(0,operations=[operation],scope=[operation.id]);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
def request(path,payload=None,auth=True):
 data=None if payload is None else json.dumps(payload).encode()
 headers={'Content-Type':'application/json'}
 if auth:headers['Authorization']='Bearer '+server.token
 req=urllib.request.Request(f'http://127.0.0.1:{server.server_port}'+path,data=data,headers=headers)
 try:
  with urllib.request.urlopen(req,timeout=5) as r:return r.status,json.loads(r.read())
 except urllib.error.HTTPError as e:return e.code,json.loads(e.read())
try:
 ck('API unauthenticated rejected',request('/api/capabilities',auth=False)[0]==401)
 status,cap=request('/api/capabilities');ck('real API fixed operation',status==200 and cap['operations'][0]['id']==operation.id)
 status,schema=request('/openapi.json');ck('real OpenAPI',status==200 and bool(schema.get('paths')))
 (PROOF/'api-contract.json').write_bytes(canonical(cap))
 status,_=request('/api/jobs',{'operation':operation.id,'input':{'model':'other'}});ck('invalid model rejected',status==422)
 status,job=request('/api/jobs',{'operation':operation.id,'input':{'model':'weather'}});ck('queued via New API',status==202)
 for _ in range(100):
  status,res=request('/api/jobs/'+job['id'])
  if res['status'] not in ['queued','running']:break
  time.sleep(.1)
 ck('New API job complete',res['status']=='completed');apiresult=res['result'];ck('CCS native tests',apiresult['native_tests']>=595)
 w=apiresult['workflow'];ck('inactive without credentials',w['active'] is False and all(not n.get('credentials') for n in w['nodes']))
 _,events=request('/api/events')
 (PROOF/'api-receipt.json').write_bytes(canonical({'operation':res['operation'],'status':res['status'],'workflow_sha256':apiresult['workflow_sha256'],'native_tests':apiresult['native_tests'],'node_count':apiresult['node_count'],'edge_count':apiresult['edge_count'],'events':[e.get('event') for e in events.get('events',[])],'source_sha256':CORE_SHA,'new_api_git_blob':API_BLOB}))
finally:server.shutdown();server.server_close();thread.join()
# Start actual CCS Python server in isolated candidate data directory. Fail if local test port is occupied.
with socket.socket() as probe:probe.bind(('127.0.0.1',8766))
env=os.environ.copy();env['CRIA_CHAT_DATA']=str(ROOT/'isolated-ccs-data');env['PYTHONDONTWRITEBYTECODE']='1'
ccs=subprocess.Popen([sys.executable,'-B',str(SOURCE/'studio_server.py'),'--port','8766'],cwd=str(ROOT),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
try:
 for _ in range(40):
  if ccs.poll() is not None:raise RuntimeError('CCS server stopped: '+ccs.stderr.read().decode('utf-8','replace')[-1000:])
  try:
   urllib.request.urlopen('http://127.0.0.1:8766/',timeout=.3).close();break
  except Exception:time.sleep(.2)
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True,args=['--disable-gpu','--no-first-run'])
  context=browser.new_context(viewport={'width':1440,'height':900},accept_downloads=True)
  context.route('**/*',lambda route:route.continue_() if route.request.url.startswith(('http://127.0.0.1:8766/','blob:','data:')) else route.abort())
  page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto('http://127.0.0.1:8766/');page.get_by_text('Automações',exact=True).first.wait_for(timeout=10000);page.get_by_text('Automações',exact=True).first.click()
  page.get_by_text('Gerar e validar destinos',exact=True).click()
  page.get_by_text('Baixar workflow-ccs-weather.json',exact=True).wait_for()
  page.screenshot(path=str(PROOF/'01-ccs-geracao.png'),full_page=True)
  with page.expect_download() as download:page.get_by_text('Baixar workflow-ccs-weather.json',exact=True).click()
  download.value.save_as(str(PROOF/'workflow-ccs-weather.json'))
  ui=json.loads((PROOF/'workflow-ccs-weather.json').read_text(encoding='utf-8'))
  ck('real CCS UI download equals API output',canonical(ui)==canonical(w))
  page.get_by_text('Simular clima',exact=True).click();ck('CCS UI synthetic result', '25°C' in page.locator('body').inner_text())
  page.get_by_text('Executar bancada de lógica',exact=True).click();ck('CCS UI native checks visible',str(apiresult['native_tests']) in page.locator('body').inner_text())
  page.screenshot(path=str(PROOF/'02-ccs-simulacao.png'),full_page=True)
  ck('browser no JS exception',not errors)
  browser.close()
finally:
 ccs.terminate();ccs.wait(timeout=8)
report={'checks':checks,'passed':len(checks),'native_checks':apiresult['native_tests'],'workflow_sha256':apiresult['workflow_sha256'],'nodes':apiresult['node_count'],'edges':apiresult['edge_count'],'scope':'CCS actual UI and New API actual local job; n8n import and Telegram/Weather real external call not executed; original unchanged'}
(PROOF/'report.json').write_bytes(canonical(report));print(json.dumps(report,ensure_ascii=False))
