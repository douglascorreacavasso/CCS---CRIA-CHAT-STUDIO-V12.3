import hashlib,json,os,sys,tempfile,threading,urllib.request,urllib.error,subprocess
from pathlib import Path
from http.server import ThreadingHTTPServer
H=Path(__file__).resolve().parent;ROOT=H.parents[1];sys.path.insert(0,str(ROOT/'PROGRAMA_V1'))
def run():
 with tempfile.TemporaryDirectory() as temp:
  data=Path(temp);src=json.loads((ROOT/'experimentos/ccs-nodered-r2/catalogo-webhook.json').read_text());p=json.loads(json.dumps(src));c=p['chat'];c['id']='get-r3';c['nome']='GET synthetic lab';c['flow_v10']={'start':'menu','nodes':[{'id':'menu','type':'menu','text':'Menu','options':[{'label':'status','target':'api'},{'label':'pedido hoje','target':'api'},{'label':'ajuda','target':'help'}]},{'id':'api','type':'end','text':'Resultado: {value}','options':[]},{'id':'help','type':'end','text':'Digite status ou pedido hoje.','options':[]}]};c['n8n_v32']={'version':1,'channel':'webhook','fallback':'help','actions':{'api':{'kind':'get_json','method':'GET','url':'https://example.com/api/status','param':'q','field':'item.status','error':'Sem disponibilidade.'}}}
  file=data/'get-r3.json';file.write_text(json.dumps(p));original=file.read_bytes()
  r2=json.loads(json.dumps(src));r2['chat']['id']='aaa-reply';r2['chat']['nome']='FAQ sintético';r2['chat']['flow_v10']={'start':'menu','nodes':[{'id':'menu','type':'menu','text':'Menu','options':[{'label':'Olá','target':'hello'},{'label':'sair','target':'bye'}]},{'id':'hello','type':'end','text':'Oi!','options':[]},{'id':'bye','type':'end','text':'Até logo!','options':[]}]};r2['chat']['n8n_v32']={'version':1,'channel':'webhook','fallback':'hello','actions':{}}
  r2file=data/'aaa-reply.json';r2file.write_text(json.dumps(r2));r2orig=r2file.read_bytes()
  registry=data/'profiles.cfg';rows=[{'alias':'alpha','project_id':'get-r3','source':c['n8n_v32']['actions']['api']['url']},{'alias':'beta','project_id':'get-r3','source':c['n8n_v32']['actions']['api']['url']},{'alias':'other','project_id':'different','source':c['n8n_v32']['actions']['api']['url']},{'alias':'wrongsource','project_id':'get-r3','source':'https://example.com/other'}]
  registry.write_text(json.dumps({'version':1,'profiles':rows}));reg_orig=registry.read_bytes()
  os.environ['CCS_NODERED_API_PROFILES_FILE']=str(registry);os.environ['CRIA_CHAT_DATA']=str(data)
  import studio_server as S
  srv=ThreadingHTTPServer(('127.0.0.1',0),S.Handler);t=threading.Thread(target=srv.serve_forever,daemon=True);t.start();url=f'http://127.0.0.1:{srv.server_port}'
  def req(action,body,auth=True):
   headers={'Content-Type':'application/json'}
   if auth:headers['X-Studio-Token']=S.TOKEN
   try:
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(url+'/api/'+action,data=json.dumps(body).encode(),headers=headers),timeout=20) as r:return r.status,json.loads(r.read())
   except urllib.error.HTTPError as e:return e.code,json.loads(e.read())
  try:
   prefix='v32_project_nodered_get_';base={'id':'get-r3','rev':p['rev'],'target':'node-red-get'};a={**base,'alias':'alpha'}
   assert req(prefix+'list',base,False)[0]==403
   status,res=req(prefix+'list',base);assert status==200 and [x['alias'] for x in res['profiles']]==['alpha','beta']
   assert req(prefix+'preview',{**base,'alias':'other'})[0]==400
   assert req(prefix+'preview',{**base,'alias':'wrongsource'})[0]==400
   assert req(prefix+'preview',{**a,'key':'fixture-credential'})[0]==400
   assert req(prefix+'preview',{**a,'url':'https://unapproved.invalid'})[0]==400
   assert req(prefix+'preview',{**a,'rev':p['rev']+1})[0]==400
   status,preview=req(prefix+'preview',a);assert status==200,preview;assert preview['operation']=='ccs.nodered.prepare_get_draft' and 'flow' not in preview
   status,b=req(prefix+'preview',{**a,'alias':'beta'});assert status==200 and b['selection_digest']!=preview['selection_digest']
   assert req(prefix+'export',{**a,'alias':'beta','confirmed':True,'selection_digest':preview['selection_digest']})[0]==400
   assert req(prefix+'export',{**a,'confirmed':False,'selection_digest':preview['selection_digest']})[0]==400
   assert req(prefix+'export',{**a,'confirmed':True,'selection_digest':'0'*64})[0]==400
   registry.write_text(json.dumps({'version':1,'profiles':rows[1:]}));assert req(prefix+'export',{**a,'confirmed':True,'selection_digest':preview['selection_digest']})[0]==400;registry.write_bytes(reg_orig)
   registry.write_text(json.dumps({'version':1,'profiles':rows+[rows[0]]}));assert req(prefix+'list',base)[0]==400;registry.write_bytes(reg_orig)
   status,pack=req(prefix+'export',{**a,'confirmed':True,'selection_digest':preview['selection_digest']});assert status==200,pack;assert pack['flow'][0]['disabled'] and pack['deployment']=='not_sent'
   assert pack['flow_digest']==hashlib.sha256(json.dumps(pack['flow'],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
   # R2 still serves plain webhook; R2 refuses this GET and R4 refuses reply-only project.
   old={'id':'aaa-reply','rev':p['rev'],'target':'node-red'}
   status,oldpreview=req('v32_project_nodered_preview',old);assert status==200,oldpreview
   status,oldpack=req('v32_project_nodered_export',{**old,'confirmed':True,'selection_digest':oldpreview['selection_digest']});assert status==200 and oldpack['flow'][0]['disabled'] and not any(n['type']=='http request' for n in oldpack['flow'])
   assert oldpack['flow']==json.loads((ROOT/'experimentos/ccs-nodered-r2/generated-flow.json').read_text())
   assert req('v32_project_nodered_preview',{**base,'target':'node-red'})[0]==400
   assert req(prefix+'list',{**old,'target':'node-red-get'})[0]==400
   # Native n8n preview still works as a separate endpoint.
   status,native=req('v32_project_n8n_preview',{'id':'get-r3','rev':p['rev']});assert status==200,native;assert native['workflow']['active'] is False
   print('HTTP New API + CCS: 22 check groups PASS',flush=True)
   out=H/'generated-flow.json'
   r=subprocess.run(['node',str(H/'test_dom.js'),url,S.TOKEN,str(out),str(ROOT)],capture_output=True,text=True,timeout=90);print(r.stdout,flush=True);assert r.returncode==0,r.stderr
   assert json.loads(out.read_text())==pack['flow'];assert file.read_bytes()==original and r2file.read_bytes()==r2orig and registry.read_bytes()==reg_orig
   print('DOM download identical to New API; both projects and registry byte-identical.',flush=True)
  finally:srv.shutdown();srv.server_close();t.join()
if __name__=='__main__':run()
