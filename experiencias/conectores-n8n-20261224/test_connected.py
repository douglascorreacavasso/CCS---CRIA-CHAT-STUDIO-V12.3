"""Exercise actual CCS backend and actual browser, with an isolated fake n8n REST service.
Only synthetic secret strings; no Docker, real account, provider, production workflow.
"""
import copy,http.client,json,os,pathlib,socket,subprocess,sys,tempfile,threading,time,urllib.request
from types import SimpleNamespace
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[2]; SOURCE=ROOT/'PROGRAMA_V1'
sys.path.insert(0,str(SOURCE))
import studio_n8n_connected as N
CHECKS=[]
def check(ok,msg):
    assert ok,msg
    CHECKS.append(msg)
def reject(f,name):
    try:f()
    except ValueError:CHECKS.append(name);return
    raise AssertionError(name)
KEY='fixture_only_n8n_key'
TG='123456789:'+'A'*35
WEATHER='0123456789abcdef0123456789abcdef'
HEADER='fixture-header-value-123'
creds={'existing-tg':{'id':'existing-tg','name':'Telegram de teste','type':'telegramApi','data':{'accessToken':TG}},
       'existing-header':{'id':'existing-header','name':'Webhook teste','type':'httpHeaderAuth','data':{'name':'X-CCS-Token','value':HEADER}}}
workflows={};calls=[]
class Fake(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def send(self,d,status=200):
        b=json.dumps(d).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        assert self.headers['X-N8N-API-KEY']==KEY
        calls.append(('GET',self.path))
        if self.path.startswith('/api/v1/credentials?'):return self.send({'data':list(creds.values()),'nextCursor':None})
        if self.path.startswith('/api/v1/credentials/'):
            return self.send(creds.get(self.path.rsplit('/',1)[-1],{}))
        if self.path.startswith('/api/v1/workflows/'):return self.send(workflows[self.path.rsplit('/',1)[-1]])
        raise AssertionError('Unapproved fixture endpoint')
    def do_POST(self):
        assert self.headers['X-N8N-API-KEY']==KEY
        calls.append(('POST',self.path))
        b=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        if self.path=='/api/v1/credentials':
            assert b['type'] in N.TYPES and set(b)=={'name','type','data'}
            if b['type']=='telegramApi':assert b['data']=={'accessToken':TG}
            if b['type']=='httpQueryAuth':assert b['data']=={'name':'appid','value':WEATHER}
            if b['type']=='httpHeaderAuth':assert b['data']=={'name':'X-CCS-Token','value':HEADER}
            ident='fixture-cred-'+str(len(creds));row={**b,'id':ident};creds[ident]=row
            return self.send(row) # deliberately include secret to test response allowlist
        if self.path=='/api/v1/workflows':
            text=json.dumps(b)
            assert all(s not in text for s in (KEY,TG,WEATHER,HEADER))
            assert set(b)=={'name','nodes','connections','settings'}
            ident='fixture-wf-'+str(len(workflows));row={**b,'id':ident,'active':False};workflows[ident]=row
            return self.send(row,201)
        raise AssertionError('Unapproved fixture endpoint')
def gen(spec):
    js="const A=require(process.argv[1]),X=require(process.argv[2]),M=require(process.argv[3]);const s=JSON.parse(require('fs').readFileSync(0,'utf8'));console.log(JSON.stringify(s.model==='openapi-read'?M.compile(s.plan,X):A.n8nBuild(s.model,s.chat,s.cfg)))"
    return json.loads(subprocess.run(['node','-e',js,str(SOURCE/'studio/automation_core.js'),str(SOURCE/'studio/interchange_core.js'),str(SOURCE/'studio/api_core.js')],input=json.dumps(spec),text=True,capture_output=True,check=True).stdout)
def body(spec,bindings):
    return {'port':5679,'key':KEY,'confirmed':True,'spec':spec,'workflow':gen(spec),'bindings':bindings}
def spec(model):
    return {'model':model,'chat':{'id':'testclient','dados':{'faq':[{'pergunta':'Horário?','resposta':'9h às 18h'}]}},'cfg':{'url':'https://example.com/catalog','param':'id','field':'status'}}
def verify_receipt(r,b):
    check(r['active'] is False and r['same_nodes'] and r['same_connections'],'readback equal, inactive')
    check(all(x not in json.dumps(r) for x in (KEY,TG,WEATHER,HEADER)),'receipt no secrets')
    for n in workflows[r['id']]['nodes']:
        if 'credentials' in n:
            for typ,ref in n['credentials'].items():
                assert ref['id'] in creds and creds[ref['id']]['type']==typ
    check(b['workflow']['nodes']==gen(b['spec'])['nodes'] and not any('credentials' in n for n in b['workflow']['nodes']),'portable graph unchanged, no credential references')
# Actual socket is OS-chosen ephemeral port. Only the module-local HTTP namespace is
# swapped in this test process; no request reaches a real local n8n or Docker instance.
srv=ThreadingHTTPServer(('127.0.0.1',0),Fake);thread=threading.Thread(target=srv.serve_forever,daemon=True);thread.start()
def isolated_connection(host,port,*args,**kwargs):
    assert host=='127.0.0.1' and port in (5678,5679)
    return http.client.HTTPConnection(host,srv.server_port,*args,**kwargs)
N.http=SimpleNamespace(client=SimpleNamespace(HTTPConnection=isolated_connection,HTTPException=http.client.HTTPException))
try:
    wb=body(spec('weather'),{'telegramApi':{'mode':'existing','id':'existing-tg'},'httpQueryAuth':{'mode':'new','name':'Clima teste','secret':WEATHER}})
    before=len(calls)
    reject(lambda:N.import_connected({**wb,'confirmed':False}),'no consent, denied')
    reject(lambda:N.import_connected({**wb,'port':443}),'remote port denied')
    bad=copy.deepcopy(wb);bad['workflow']['nodes'][3]['name']='manipulated'
    reject(lambda:N.import_connected(bad),'graph edited denied')
    bad=copy.deepcopy(wb);bad['bindings']['httpHeaderAuth']={'mode':'existing','id':'existing-header'}
    reject(lambda:N.import_connected(bad),'unexpected connector denied')
    bad=copy.deepcopy(wb);bad['bindings']['httpQueryAuth']['secret']='=expression'
    reject(lambda:N.import_connected(bad),'expression secret denied')
    check(len(calls)==before,'all denied before any network call')
    r=N.import_connected(wb);verify_receipt(r,wb)
    check(r['linked_connectors']['telegramApi']['node_count']==3 and r['linked_connectors']['httpQueryAuth']['node_count']==3,'Weather links all six nodes')
    check(r['node_count']==16 and r['edge_count']==19,'Weather 16 nodes, 19 edges')
    for m,typ,ident in [('faq-webhook','httpHeaderAuth','existing-header'),('faq-telegram','telegramApi','existing-tg'),('https','httpHeaderAuth','existing-header')]:
        b=body(spec(m),{typ:{'mode':'existing','id':ident}})
        verify_receipt(N.import_connected(b),b)
    b=body({'model':'openapi-read','plan':{'format':'ccs.api.read','version':1,'id':'catalogo','base':'https://example.com','path':'/produtos/{id}','params':[{'name':'id','where':'path','type':'string','required':True}],'field':'status','expected':None,'success':'Resultado: {value}','failure':'Erro'}},{'httpHeaderAuth':{'mode':'existing','id':'existing-header'}})
    verify_receipt(N.import_connected(b),b)
    items=N.inventory(5679,KEY)
    check(all(set(c)=={'id','name','type'} for c in items) and TG not in json.dumps(items),'catalog metadata only')
    if '--backend-only' not in sys.argv:
        # Real CCS application and browser, fake n8n service.
        with tempfile.TemporaryDirectory(prefix='ccs-browser-fixture-') as temp:
            os.environ['CRIA_CHAT_DATA']=temp
            import studio_server
            server=ThreadingHTTPServer(('127.0.0.1',0),studio_server.Handler);port=server.server_port
            app_thread=threading.Thread(target=server.serve_forever,daemon=True);app_thread.start()
            try:
                with sync_playwright() as pw:
                    browser_binary=os.environ.get('CCS_TEST_BROWSER') or ('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe' if os.name=='nt' else '/usr/bin/chromium')
                    browser=pw.chromium.launch(executable_path=browser_binary,headless=True,args=['--disable-dev-shm-usage'])
                    ctx=browser.new_context(viewport={'width':1440,'height':900})
                    ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith((f'http://127.0.0.1:{port}/','data:','blob:')) else r.abort())
                    page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
                    page.goto(f'http://127.0.0.1:{port}/');page.get_by_role('button',name='Automações',exact=True).click()
                    page.get_by_role('button',name='Preparar conectores do fluxo atual').click()
                    page.get_by_label('Origem da credencial · Telegram',exact=True).select_option('new')
                    page.get_by_label('Origem da credencial · OpenWeather (appid)',exact=True).select_option('new')
                    page.get_by_label('Segredo da nova credencial · Telegram',exact=True).fill(TG)
                    page.get_by_label('Segredo da nova credencial · OpenWeather (appid)',exact=True).fill(WEATHER)
                    page.get_by_label('Chave API n8n para esta operação',exact=True).fill(KEY)
                    check(page.get_by_label('Segredo da nova credencial · Telegram',exact=True).get_attribute('type')=='password','real UI secrets masked')
                    n=len(calls);button=page.get_by_role('button',name='Exportar diretamente ao n8n com conectores')
                    button.click()
                    page.wait_for_timeout(100);check(len(calls)==n,'real UI no request without consent')
                    page.get_by_text('Autorizo criar este rascunho inativo e, se selecionadas, novas credenciais somente no n8n local. Revisei destinatário e dados.',exact=True).click()
                    with page.expect_response(lambda r:r.url.endswith('/api/v21_import_connected'),timeout=20000) as response:button.click()
                    result=response.value.json();assert response.value.status==200,result
                    check(result['active'] is False and result['same_nodes'] and result['same_connections'],'real browser → backend → local REST fixture → readback')
                    check(result['linked_connectors']['telegramApi']['node_count']==3 and result['linked_connectors']['httpQueryAuth']['node_count']==3,'browser links three Telegram and three Weather nodes')
                    page.get_by_text('Abrir rascunho conferido no n8n',exact=True).wait_for()
                    check(page.get_by_label('Chave API n8n para esta operação',exact=True).input_value()=='' and page.get_by_label('Segredo da nova credencial · Telegram',exact=True).input_value()=='','keys cleared in real browser')
                    check(not errors,'no browser exceptions')
                    check(all(x not in page.inner_text('body') for x in (KEY,TG,WEATHER,HEADER)),'browser visible receipt contains no secrets')
                    page.screenshot(path=str(ROOT/'experiencias/conectores-n8n-20261224/prova-ui-fixture.png'),full_page=True)
                    browser.close()
            finally:
                server.shutdown();server.server_close();app_thread.join(timeout=3)
    check(not any('activate' in path for _,path in calls),'no activation endpoint called')
    report={'passed':len(CHECKS),'checks':CHECKS,'scope':('CCS backend and local n8n REST fixture; UI not run.' if '--backend-only' in sys.argv else 'Actual CCS UI/headless Chromium and CCS backend; n8n REST fixture only.')+' No Telegram/OpenWeather requests; production untouched.'}
    (ROOT/'experiencias/conectores-n8n-20261224/report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
    print(json.dumps(report,ensure_ascii=False))
finally:srv.shutdown();srv.server_close();thread.join(timeout=3)
