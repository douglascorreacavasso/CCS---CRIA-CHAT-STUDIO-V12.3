"""Studio V3: servidor local, sem dependências externas para o fluxo básico."""
import sys, json, re, os, secrets, subprocess, tempfile, hashlib, threading, math
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
from analisador import analisar
from roteiros import padrao, apresentacoes_padrao, TIPOS
from emissor import emitir, DESTINOS
import grafo
import studio_growth as growth
import studio_intelligence as intelligence
import studio_history as history
import studio_evolution as evolution
import studio_specialization as specialization
import studio_construction as construction
import studio_operations as operations
import studio_final as final
import studio_connect as connect
import studio_commercial as commercial
import studio_feedback as feedback
import studio_contract as contract
import studio_release as release
import studio_workspace as workspace
import studio_automation as automation
import studio_imports
import studio_deployment
BASE=Path(getattr(sys,"_MEIPASS",Path(__file__).resolve().parent))
ROOT=Path(os.environ.get('CRIA_CHAT_DATA',BASE/'dados_studio')).resolve()
TOKEN=secrets.token_urlsafe(24); LOCK=threading.RLock()
def ident(s):
 if not isinstance(s,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',s): raise ValueError('ID inválido')
 return s
def path(i): return ROOT/(ident(i)+'.json')
def load(i): return json.loads(path(i).read_text(encoding='utf-8'))
def save(p):
 ROOT.mkdir(parents=True,exist_ok=True); dest=path(p['chat']['id']); history.record(p,load(p['chat']['id']) if dest.exists() else None); tmp=dest.with_suffix('.tmp');tmp.write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(dest); contract.graph_sync(ROOT,p)
def digest(p): return hashlib.sha256(json.dumps(p['chat'],sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def validate(c):
 if not isinstance(c.get('nome'),str) or not c['nome'].strip(): raise ValueError('Empresa: informe o nome no campo de conferência')
 if len(c['nome'])>300:raise ValueError('Empresa: nome deve ter até 300 caracteres')
 if c['tipo'] not in TIPOS: raise ValueError('Tipo inválido')
 d=c.get('dados'); ids=set()
 if not isinstance(d,dict):raise ValueError('Dados comerciais inválidos')
 for key in ('empresa','contatos','extras'):
  if not isinstance(d.get(key),dict): raise ValueError('Grupo inválido: '+key)
 for key in ('produtos','categorias','horarios','faq','nao_entendido'):
  if not isinstance(d.get(key),list): raise ValueError('Lista inválida: '+key)
 for item in d['faq']:
  if not isinstance(item,dict) or not all(isinstance(item.get(k),str) and item[k].strip() for k in ('pergunta','resposta')): raise ValueError('FAQ incompleto')
 for item in d['horarios']:
  if not isinstance(item,dict) or not all(isinstance(v,str) for v in item.values()): raise ValueError('Horário inválido')
 for cat in d['categorias']:
  if not isinstance(cat,str): raise ValueError('Categoria inválida')
 for x in d.get('produtos',[]):
  if not isinstance(x,dict):raise ValueError('Produto inválido')
  if not isinstance(x.get('nome'),str) or not x['nome'].strip(): raise ValueError('Produto sem nome')
  i=ident(x['id']);
  if i in ids: raise ValueError('ID de produto duplicado')
  ids.add(i)
  sizes=x.get('tamanhos',[])
  if not isinstance(sizes,list) or any(not isinstance(y,dict) or not isinstance(y.get('nome'),str) or not y['nome'].strip() for y in sizes):raise ValueError('Produto '+x['nome']+': tamanho inválido')
  for item in [x]+sizes:
   v=item.get('preco');
   if v is not None and (type(v) not in (int,float) or not math.isfinite(v) or v<0): raise ValueError('Produto '+x['nome']+': preço inválido')
 if c['tipo']=='atendimento' and not d.get('produtos'): raise ValueError('Atendimento requer produtos conferidos')
 if not c.get('falas'): raise ValueError('Sem falas')
def run_node(payload):
 r=subprocess.run([os.environ.get('CRIA_CHAT_NODE','node'),str(BASE/'studio/runner.js')],input=json.dumps(payload,ensure_ascii=False),text=True,encoding='utf-8',capture_output=True,timeout=15,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
 if r.returncode: raise ValueError('Motor de provas falhou: '+r.stderr[:400])
 return json.loads(r.stdout)
def dispatch(a,b):
 if a in ('ui_language_get','ui_language_save'):
  f=ROOT/'interface'/'language.json'
  if a=='ui_language_get':
   if not f.exists():return {'language':'pt-BR'}
   value=json.loads(f.read_text(encoding='utf-8')).get('language')
   return {'language':value if value in ('pt-BR','en') else 'pt-BR'}
  value=b.get('language')
  if value not in ('pt-BR','en'):raise ValueError('Idioma inválido / Invalid language')
  f.parent.mkdir(parents=True,exist_ok=True);tmp=f.with_suffix('.tmp');tmp.write_text(json.dumps({'language':value}),encoding='utf-8');tmp.replace(f);return {'language':value}
 if a.startswith('v28_'):return studio_deployment.handle(a,b)
 if a=='v25_parse_dify':return studio_imports.parse_dify(b.get('source'))
 if a.startswith('v21_'):return automation.handle(a,b)
 if a=="v17_identity":return workspace.prepare_identity(sys.modules[__name__],b)
 if a=="v16_merge":return workspace.merge(b["atual"],b["novo"])
 if a=="v16_commit":return workspace.commit(sys.modules[__name__],b)
 if a in ("v14_ocr","v14_reconstruct","v14_import"):return contract.handle(sys.modules[__name__],a,b)
 if a in ("v13_mine","v13_analyze","v13_learn","v13_catalog"):return feedback.handle(sys.modules[__name__],a,b)
 if a.startswith("v12_vault_") or a in ("v12_url_import","v12_connector_test"):return connect.handle(sys.modules[__name__],a,b)
 if a.startswith("v12_price_") or a.startswith("v12_sector_") or a=="v12_visual":return commercial.handle(sys.modules[__name__],a,b)
 if a.startswith("v12_"):return final.handle(sys.modules[__name__],a,b)
 if a in ("v9_meta","v9_import","v9_preview"):return specialization.handle(sys.modules[__name__],a,b)
 if a in ('aula_ler','aula_salvar'):
  f=ROOT/'aula/progresso.json'
  if a=='aula_ler': return json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
  ids=b.get('completed',[]); index=b.get('index',0)
  if not isinstance(ids,list) or any(type(i) is not int or not 0<=i<44 for i in ids) or type(index) is not int or not 0<=index<44: raise ValueError('Progresso inválido')
  guide=b.get('guide')
  if guide is None and f.exists(): guide=json.loads(f.read_text(encoding='utf-8')).get('guide')
  if guide is not None:
   if not isinstance(guide,dict):raise ValueError('Guia inválido')
   gi=guide.get('index',0);gc=guide.get('completed',[])
   if type(gi) is not int or not 0<=gi<21 or not isinstance(gc,list) or any(type(i) is not int or not 0<=i<21 for i in gc):raise ValueError('Progresso do guia inválido')
   guide={'index':gi,'completed':sorted(set(gc))}
  course=b.get('course')
  if course is None and f.exists(): course=json.loads(f.read_text(encoding='utf-8')).get('course')
  if course is not None:
   if not isinstance(course,dict):raise ValueError('Formação inválida')
   ci=course.get('index',0);cc=course.get('completed',[])
   if type(ci) is not int or not 0<=ci<36 or not isinstance(cc,list) or any(type(i) is not int or not 0<=i<36 for i in cc):raise ValueError('Progresso da formação inválido')
   course={'index':ci,'completed':sorted(set(cc))}
  data={'completed':sorted(set(ids)),'index':index}
  if course is not None:data['course']=course
  if guide is not None:data['guide']=guide
  f.parent.mkdir(parents=True,exist_ok=True);tmp=f.with_suffix('.tmp');tmp.write_text(json.dumps(data),encoding='utf-8');tmp.replace(f);return data
 if a in ('growth_meta','growth_quote','growth_interview'): return growth.handle(sys.modules[__name__],a,b)
 if a=='v32_project_n8n_capability': return {'version':1,'scope':'saved-ccs-client-single-turn','secrets_in_project':False,'supported_channels':['telegram','webhook']}
 if a=='meta':
  clients=[]
  for client_file in sorted(ROOT.glob('*.json')):
   item=load(client_file.stem);clients.append({'id':client_file.stem,'nome':item['chat']['nome'],'parent_client_id':item.get('chat_family_v34',{}).get('parent_client_id')})
  return {'tipos':TIPOS,'destinos':DESTINOS,'clientes':clients}
 if a=='analisar': return analisar(b['texto'])
 if a=='criar':
  i=ident(b['id']); t=b['tipo']; d=b['dados']; c=dict(id=i,nome=d['empresa']['nome'],tipo=t,dados=d,falas=padrao(t),apresentacoes=apresentacoes_padrao(d),versao_atual=1);validate(c)
  if path(i).exists(): raise ValueError('Cliente já existe; abra o cadastro')
  p=dict(chat=c,rev=1,grafo=grafo.vazio(),cenarios=[],instalacoes=[],provas=None);save(p);return p
 p=load(b['id']); c=p['chat']
 if a=='abrir': return p
 if b.get('rev')!=p['rev']: raise ValueError('Revisão desatualizada; reabra o cliente')
 if a=="v36_provenance":
  import studio_provenance
  return studio_provenance.review(p)
 if a=="v36_tone_get":return {"profile":c.get("tone_v36","normal"),"revision":p["rev"]}
 if a=="v36_tone_save":
  profile=b.get("profile")
  if profile not in ("normal","natural_br"):raise ValueError("Perfil de tom invalido.")
  if profile==c.get("tone_v36","normal"):return p
  c["tone_v36"]=profile;p["rev"]+=1;c["versao_atual"]+=1;p["provas"]=None;p["_motivo"]="Perfil de tom opcional";save(p);return p
 if a.startswith("v35_state_"):
  import studio_state_machine
  studio_state_machine.ROOT_OVERRIDE=ROOT
  return studio_state_machine.handle(a,b,p)
 if a.startswith("v34_family_"):
  import studio_chat_family
  return studio_chat_family.handle(sys.modules[__name__],a,b,p)
 if a.startswith("v33_library_"):
  import studio_data_library
  return studio_data_library.handle(sys.modules[__name__],a,b,p)
 if a.startswith("v32_project_nodered_get_"):
  import studio_nodered_get_target
  return studio_nodered_get_target.handle(a,b,p)
 if a.startswith("v32_project_nodered_"):
  import studio_nodered_target
  return studio_nodered_target.handle(a,b,p)
 if a.startswith("v32_project_n8n_"):
  import studio_project_n8n
  return studio_project_n8n.handle(sys.modules[__name__],a,b,p)
 if a=="v16_flow":return workspace.save_flow(sys.modules[__name__],p,b)
 if a=="v15_qualify":return release.qualify(sys.modules[__name__],p,b)
 if a=="v15_revision":return release.revise(sys.modules[__name__],p,b)
 if a.startswith("v14_"):return contract.handle(sys.modules[__name__],a,b,p)
 if a.startswith("v13_"):return feedback.handle(sys.modules[__name__],a,b,p)
 if a.startswith("v11_"):return operations.handle(sys.modules[__name__],a,b,p)
 if a.startswith("v10_"):return construction.handle(sys.modules[__name__],a,b,p)
 if a.startswith("v9_"):return specialization.handle(sys.modules[__name__],a,b,p)
 if a.startswith('v8_'): return evolution.handle(sys.modules[__name__],a,b,p)
 if a.startswith('v7_'): return intelligence.handle(sys.modules[__name__],a,b,p)
 if a.startswith('growth_'): return growth.handle(sys.modules[__name__],a,b,p)
 if a=='comparar': return history.compare(p,b['historico_rev'])
 if a=='restaurar':
  history.restore(p,b['historico_rev']);validate(p['chat']);p['rev']+=1;save(p);return p
 if a=='dados':
  c['dados']=b['dados']; c['nome']=c['dados']['empresa']['nome'];c['apresentacoes']=apresentacoes_padrao(c['dados']);validate(c)
 elif a=='falas':
  old={f['id']:f for f in c['falas']}; new=b['falas'];
  if set(old)!=set(f['id'] for f in new) or len(new)!=len(old): raise ValueError('IDs de falas devem permanecer intactos')
  for f in new:
   o=old[f['id']];
   if f['acao']!=o['acao'] or not isinstance(f['texto'],str) or not isinstance(f['gatilhos'],list) or not all(isinstance(x,str) for x in f['gatilhos']): raise ValueError('Fala inválida')
  c['falas']=new
 elif a=='ensinar':
  frase=b['frase'].strip(); fid=b['fala'];
  if not frase or len(frase)>79 or frase.startswith('#') or fid not in {f['id'] for f in c['falas']}: raise ValueError('Frase ou intenção inválida')
  grafo.ensinar(p['grafo'],frase,fid);c['frases_aprendidas']=grafo.frases_aprendidas(p['grafo'])
 elif a=='cenario':
  s=b['cenario'];
  if not s.get('nome') or not isinstance(s.get('turnos'),list) or not 1<=len(s['turnos'])<=30 or not all(isinstance(x,str) and 0<len(x)<=1000 for x in s['turnos']) or s.get('esperado') not in {f['id'] for f in c['falas']}: raise ValueError('Cenário inválido')
  p['cenarios'].append(s)
 elif a=='provas':
  p['provas']=run_node({'chat':c,'cenarios':p['cenarios']});p['provas']['hash']=digest(p)
 elif a=='exportar':
  validate(c); q=p.get('provas') or {};ds=b['destinos'];
  if not isinstance(ds,list) or not ds or any(d not in DESTINOS for d in ds): raise ValueError('Destinos inválidos')
  if q.get('hash')!=digest(p) or not q.get('total') or q['aprovados']!=q['total'] or b.get('nome_confirmado')!=c['nome']: raise ValueError('Exige provas locais atuais aprovadas e confirmação do nome')
  result=emitir(c,list(dict.fromkeys(ds)),str(ROOT/'exportados_experimentais'),{});result['experimental']=True;result['aviso']='Pacote de teste local; não homologado para produção.';p['pacote']=result
 elif a=='manual':
  from manual_pdf import gerar
  target=ROOT/'manuais'/ident(c['id']);target.mkdir(parents=True,exist_ok=True);f=target/'manual.pdf';gerar(c,str(f),{'assinatura':'Douglas'});p['manual']=str(f)
 elif a=='instalacao':
  if not p.get('pacote'): raise ValueError('Gere um pacote primeiro')
  destino=b['destino'];
  if destino not in [d['destino'] for d in p['pacote']['destinos']]: raise ValueError('Destino não exportado')
  p['instalacoes'].append({'destino':destino,'versao':p['pacote']['versao'],'situacao':'registrada manualmente; não monitorada'})
 else: raise ValueError('Operação desconhecida')
 if a in ('dados','falas','ensinar','cenario'):
  p['provas']=None
  if a!='cenario': c['versao_atual']+=1
 p['rev']+=1
 if a in ('dados','falas','ensinar','cenario'): p['_motivo']=a
 save(p);return p
def browser_payload(v):
 # Internal knowledge data is not returned to the frontend, including revision snapshots.
 if isinstance(v,dict):return {k:browser_payload(x) for k,x in v.items() if k!='grafo'}
 if isinstance(v,list):return [browser_payload(x) for x in v]
 return v
class Handler(BaseHTTPRequestHandler):
 def reply(self,data,status=200,typ='application/json; charset=utf-8'):
  if not isinstance(data,bytes): data=json.dumps(data,ensure_ascii=False).encode()
  self.send_response(status);self.send_header('Content-Type',typ);self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('X-Frame-Options','DENY');self.send_header('Referrer-Policy','no-referrer');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
 def do_GET(self):
  if self.headers.get('Host') not in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}'): return self.reply({'erro':'Host inválido'},403)
  p=urlparse(self.path).path
  files={'/mesas.js':('studio/mesas.js','text/javascript'),'/guide_en.js':('studio/guide_en.js','text/javascript'),'/course_en.js':('studio/course_en.js','text/javascript'),'/quiz_en.js':('studio/quiz_en.js','text/javascript'),'/i18n.js':('studio/i18n.js','text/javascript'),'/practice_core.js':('studio/practice_core.js','text/javascript'),'/practice_lab.js':('studio/practice_lab.js','text/javascript'),'/business_core.js':('studio/business_core.js','text/javascript'),'/business_lab.js':('studio/business_lab.js','text/javascript'),'/deployment_core.js':('studio/deployment_core.js','text/javascript'),'/deployment_lab.js':('studio/deployment_lab.js','text/javascript'),'/webdelivery_core.js':('studio/webdelivery_core.js','text/javascript'),'/webdelivery_lab.js':('studio/webdelivery_lab.js','text/javascript'),'/api_core.js':('studio/api_core.js','text/javascript'),'/api_lab.js':('studio/api_lab.js','text/javascript'),'/imports_core.js':('studio/imports_core.js','text/javascript'),'/imports_lab.js':('studio/imports_lab.js','text/javascript'),'/channel_core.js':('studio/channel_core.js','text/javascript'),'/channel_lab.js':('studio/channel_lab.js','text/javascript'),'/dialogue_core.js':('studio/dialogue_core.js','text/javascript'),'/dialogue.js':('studio/dialogue.js','text/javascript'),'/interchange_core.js':('studio/interchange_core.js','text/javascript'),'/interchange.js':('studio/interchange.js','text/javascript'),'/automation_core.js':('studio/automation_core.js','text/javascript'),'/automation.js':('studio/automation.js','text/javascript'),'/contract.js':('studio/contract.js','text/javascript'),'/feedback.js':('studio/feedback.js','text/javascript'),'/final.js':('studio/final.js','text/javascript'),'/':('studio/index.html','text/html; charset=utf-8'),'/operations.js':('studio/operations.js','text/javascript'),'/construction.js':('studio/construction.js','text/javascript'),'/app.js':('studio/app.js','text/javascript'),'/evolution.js':('studio/evolution.js','text/javascript'),'/specialization.js':('studio/specialization.js','text/javascript'),'/growth.js':('studio/growth.js','text/javascript'),'/v4.js':('studio/v4.js','text/javascript'),'/motor.js':('web/motor.js','text/javascript'),'/style.css':('studio/style.css','text/css'),'/tutorial.js':('studio/tutorial.js','text/javascript'),'/logo.png':('studio/logo.png','image/png')}
  if p not in files: return self.reply({'erro':'Não encontrado'},404)
  f,t=files[p];data=(BASE/f).read_bytes();self.reply(data.replace(b'__TOKEN__',TOKEN.encode()) if p=='/' else data,typ=t)
 def do_POST(self):
  try:
   if self.headers.get('Host') not in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}'): return self.reply({'erro':'Host inválido'},403)
   if self.headers.get('X-Studio-Token')!=TOKEN: return self.reply({'erro':'Acesso negado'},403)
   if self.headers.get('Origin') not in (None,'http://'+self.headers.get('Host','')): return self.reply({'erro':'Origem inválida'},403)
   n=int(self.headers.get('Content-Length',0));
   if not 0<n<=(36_000_000 if urlparse(self.path).path in ('/api/v13_mine','/api/v13_analyze','/api/v13_sources','/api/v14_ocr','/api/v16_commit','/api/v16_merge') else 2_000_000): raise ValueError('Tamanho inválido')
   b=json.loads(self.rfile.read(n));a=urlparse(self.path).path.removeprefix('/api/');
   if a=='v8_graph':return self.reply({'erro':'Grafo interno, sem acesso pela interface'},403)
   with LOCK: result=dispatch(a,b)
   self.reply(browser_payload(result))
  except (ValueError,KeyError,TypeError,FileNotFoundError) as e: self.reply({'erro':str(e)},400)
  except Exception as e: self.log_error('Falha interna: %s',type(e).__name__);self.reply({'erro':'Falha interna; consulte o terminal local'},500)
if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('--port',type=int,default=8765);args=ap.parse_args(); print(f'Cria Chat Studio: http://127.0.0.1:{args.port}',flush=True);ThreadingHTTPServer(('127.0.0.1',args.port),Handler).serve_forever()
