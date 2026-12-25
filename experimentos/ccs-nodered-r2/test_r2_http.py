import hashlib,json,os,sys,tempfile,threading,urllib.request,urllib.error,subprocess
from pathlib import Path
from http.server import ThreadingHTTPServer
H=Path(__file__).resolve().parent;ROOT=H if (H/'PROGRAMA_V1').is_dir() else H.parents[1];sys.path.insert(0,str(ROOT/'PROGRAMA_V1'))
def run():
 with tempfile.TemporaryDirectory() as temp:
  data=Path(temp);p=json.loads((H/'catalogo-webhook.json').read_text());p['chat']['id']='aaa-reply';p['chat']['nome']='FAQ sintético';p['chat']['flow_v10']={'start':'menu','nodes':[{'id':'menu','type':'menu','text':'Menu','options':[{'label':'Olá','target':'hello'},{'label':'sair','target':'bye'}]},{'id':'hello','type':'end','text':'Oi!','options':[]},{'id':'bye','type':'end','text':'Até logo!','options':[]}]};p['chat']['n8n_v32']={'version':1,'channel':'webhook','fallback':'hello','actions':{}}
  file=data/'aaa-reply.json';file.write_text(json.dumps(p));original=file.read_bytes()
  other=json.loads((H/'catalogo-webhook.json').read_text());(data/'catalogo-webhook.json').write_text(json.dumps(other))
  os.environ.update(CRIA_CHAT_DATA=str(data),CCS_NEW_API_SOURCE=os.environ.get('CCS_NEW_API_SOURCE',str(H/'server.py')),CCS_NEW_API_NODERED_SOURCE=os.environ.get('CCS_NEW_API_NODERED_SOURCE',str(H/'ccs_nodered_target.py')),CCS_R2_ROOT=str(ROOT))
  import studio_server as S
  srv=ThreadingHTTPServer(('127.0.0.1',0),S.Handler);t=threading.Thread(target=srv.serve_forever,daemon=True);t.start();url=f'http://127.0.0.1:{srv.server_port}'
  def req(action,body,auth=True):
   headers={'Content-Type':'application/json'}
   if auth:headers['X-Studio-Token']=S.TOKEN
   try:
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(url+'/api/'+action,data=json.dumps(body).encode(),headers=headers),timeout=20) as r:return r.status,json.loads(r.read())
   except urllib.error.HTTPError as e:return e.code,json.loads(e.read())
  try:
   pre='v32_project_nodered_preview';exp='v32_project_nodered_export';base={'id':'aaa-reply','rev':p['rev'],'target':'node-red'}
   assert req(pre,base,False)[0]==403
   status,r=req(pre,base);assert status==200,r;assert r['new_api_status']=='completed' and 'flow' not in r and r['disabled'] is True
   assert req(pre,{**base,'rev':p['rev']+1})[0]==400
   assert req(pre,{**base,'target':'n8n'})[0]==400
   assert req(pre,{**base,'key':'not-allowed'})[0]==400
   assert req(pre,{**base,'id':'catalogo-webhook'})[0]==400
   assert req(exp,{**base,'confirmed':False,'selection_digest':r['selection_digest']})[0]==400
   assert req(exp,{**base,'confirmed':True,'selection_digest':'0'*64})[0]==400
   status,pack=req(exp,{**base,'confirmed':True,'selection_digest':r['selection_digest']});assert status==200,pack;assert pack['flow'][0]['disabled'] and pack['deployment']=='not_sent'
   assert pack['flow_digest']==hashlib.sha256(json.dumps(pack['flow'],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
   print('HTTP 10 checks PASS; native New API operation completed',flush=True)
   out=H/'generated-flow.json';screen=H/'nodered-ui.png'
   r=subprocess.run(['node',str(H/'test_r2_dom.js'),url,S.TOKEN,str(out)],capture_output=True,text=True,timeout=90);print(r.stdout,flush=True);assert r.returncode==0,r.stderr
   if os.environ.get('CCS_REAL_BROWSER')=='1':
    r=subprocess.run(['node',str(H/'test_r2_browser.js'),url,str(out),str(screen)],capture_output=True,text=True,timeout=90);print(r.stdout,flush=True);assert r.returncode==0,r.stderr
   assert json.loads(out.read_text())==pack['flow']
   assert file.read_bytes()==original
   print('DOM download matches New API result; project bytes unchanged.',flush=True)
  finally:srv.shutdown();srv.server_close();t.join()
if __name__=='__main__':run()
