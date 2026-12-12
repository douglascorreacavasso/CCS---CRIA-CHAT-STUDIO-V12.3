"""V12.4: portable flow contract, channel diagnostics, supervised reconstruction and private structural graph."""
import copy,json,hashlib,sqlite3,re,time
from pathlib import Path
from contextlib import closing
from studio_construction import check_flow,draft
from studio_feedback import mine
from studio_intelligence import signature,normalized
from grafo import norm

LIMITS={'whatsapp':{'options':10,'button':20,'callback':256},'instagram':{'options':13,'button':20,'callback':1000},'telegram':{'options':12,'button':100,'callback':64}}
SCHEMA={'$schema':'https://json-schema.org/draft/2020-12/schema','title':'Cria Chat portable flow','type':'object','required':['format','version','chat'],'additionalProperties':False,'properties':{'format':{'const':'criachat.ccb'},'version':{'const':1},'chat':{'type':'object','required':['id','nome','tipo','dados','falas','versao_atual']}}}
def portable(chat):
 from emissor import dados_publicos
 c=copy.deepcopy(dados_publicos(chat,{}));c['versao_atual']=c.pop('versao');c.pop('assinatura',None);c['dados']['nao_entendido']=[];
 if c.get('flow_v10') is None:c.pop('flow_v10',None)
 return {'format':'criachat.ccb','version':1,'chat':c}
def channel(chat,dest):
 f=chat.get('flow_v10') or {};issues=[];lim=LIMITS.get(dest)
 if lim:
  for n in f.get('nodes',[]):
   if len(n['options'])>lim['options']:issues.append({'node':n['id'],'issue':'Quantidade de opções excedida'})
   for i,o in enumerate(n['options']):
    if len(o['label'])>lim['button']:issues.append({'node':n['id'],'issue':'Rótulo longo: '+o['label']})
    if len(('#v10:'+str(i)).encode())>lim['callback']:issues.append({'node':n['id'],'issue':'Callback longo'})
 return {'destino':dest,'issues':issues,'ok':not issues,'scope':'Limites de planejamento para fluxos personalizados; regras de API e menus nativos exigem homologação.'}
def graph_sync(root,p):
 """Private structural snapshot; no customer text, identifiers or field values in graph."""
 folder=root/'interno';folder.mkdir(parents=True,exist_ok=True)
 with closing(sqlite3.connect(folder/'grafo_estrutural.sqlite3')) as db, db:
  db.executescript('CREATE TABLE IF NOT EXISTS nodes(id TEXT PRIMARY KEY, kind TEXT NOT NULL, origin TEXT NOT NULL); CREATE TABLE IF NOT EXISTS edges(src TEXT,dst TEXT,relation TEXT,PRIMARY KEY(src,dst,relation));')
  c=p['chat'];allowed={'empresa','produtos','categorias','horarios','contatos','extras','faq'}
  for k in sorted(allowed & set(c.get('dados',{}))):
   db.execute('INSERT OR IGNORE INTO nodes VALUES(?,?,?)',('campo:'+k,'conceito','infraestrutura'))
  from roteiros import padrao
  native={f['acao'] for f in padrao(c['tipo'])}
  for a in native:
   db.execute('INSERT OR IGNORE INTO nodes VALUES(?,?,?)',('acao:'+a,'procedimento','infraestrutura'))
  if c.get('flow_v10'):
   f=c['flow_v10'];types={n['id']:n['type'] for n in f['nodes']}
   for t in set(types.values()):db.execute('INSERT OR IGNORE INTO nodes VALUES(?,?,?)',('bloco:'+t,'conceito','infraestrutura'))
   for n in f['nodes']:
    for o in n['options']:db.execute('INSERT OR IGNORE INTO edges VALUES(?,?,?)',('bloco:'+n['type'],'bloco:'+types[o['target']],'antes_de'))
def reconstruct(b):
 # Operator explicitly classifies each line; never replay external bot wording automatically.
 rows=b.get('rows');
 if not isinstance(rows,list) or not 1<=len(rows)<=24:raise ValueError('Informe 1 a 24 etapas revisadas')
 nodes=[]
 for i,row in enumerate(rows):
  if not isinstance(row,dict):raise ValueError('Etapa inválida')
  label=row.get('label','').strip();answer=row.get('answer','').strip()
  if not label or not answer or len(label)>100 or len(answer)>1500:raise ValueError('Preencha cada rótulo e resposta própria do cliente')
  nodes.append({'id':f'n{i}','type':'end' if i==len(rows)-1 else 'text','text':answer,'options':[] if i==len(rows)-1 else [{'label':rows[i+1].get('label',''),'target':f'n{i+1}'}]})
 return check_flow({'start':'n0','trigger':b.get('trigger','guia de atendimento'),'nodes':nodes,'auto_start':True})
def handle(s,a,b,p=None):
 if a=='v14_ocr':return mine(b['nome'],b['conteudo'])
 if a=='v14_reconstruct':return reconstruct(b)
 if a=='v14_import':
  doc=b['document'];
  if not isinstance(doc,dict) or set(doc)!=set(SCHEMA['required']) or doc['format']!='criachat.ccb' or doc['version']!=1:raise ValueError('Formato CCB v1 inválido')
  c=copy.deepcopy(doc['chat']);c['id']=s.ident(b['new_id']);c['versao_atual']=1
  # Import only fields that can be exported; unknown data discarded, validation before save.
  c=portable(c)['chat'];s.validate(c)
  from roteiros import padrao
  expected={f['id']:f['acao'] for f in padrao(c['tipo'])}
  if len(c['falas'])!=len(expected) or {f['id']:f['acao'] for f in c['falas']}!=expected or any(not isinstance(f.get('texto'),str) or not isinstance(f.get('gatilhos'),list) or any(not isinstance(g,str) for g in f['gatilhos']) for f in c['falas']):raise ValueError('Falas nativas inválidas')
  if 'flow_v10' in c and c['flow_v10']:c['flow_v10']=check_flow(c['flow_v10'])
  if s.path(c['id']).exists():raise ValueError('Cliente já existe')
  import grafo
  p={'chat':c,'rev':1,'grafo':grafo.vazio(),'cenarios':[],'instalacoes':[],'provas':None};s.save(p);return p
 c=p['chat']
 if a=='v14_portable':return portable(c)
 if a=='v14_limits':return [channel(c,d) for d in ('whatsapp','instagram','telegram')]
 if a=='v14_merge':
  current=c.get('flow_v10');new=draft(p)
  if not current:return new
  current=check_flow(current);new=check_flow(new);used={n['id'] for n in current['nodes']};mapping={}
  for n in new['nodes']:
   for i in range(100):
    candidate='gerado_'+str(i)+'_'+n['id'][:18]
    if candidate not in used:used.add(candidate);mapping[n['id']]=candidate;break
  for n in new['nodes']:
   n['id']=mapping[n['id']]
   for o in n['options']:o['target']=mapping[o['target']]
  root=next('unir_'+str(i) for i in range(100) if 'unir_'+str(i) not in used)
  return check_flow({'start':root,'trigger':current['trigger'],'auto_start':current.get('auto_start',False),'nodes':[{'id':root,'type':'menu','text':'Escolha uma área de atendimento:','options':[{'label':'Atendimento existente','target':current['start']},{'label':'Novas informações','target':mapping[new['start']]}]}]+current['nodes']+new['nodes']})
 if a in ('v14_library_preview','v14_library_promote','v14_library_list'):return library14(s,p,a,b)

 if a=='v14_formal':
  # Separate operator-authored test cases, never copied into learning scenarios.
  rows=b.get('cases');expected={f['id'] for f in c['falas']};known={tuple(normalized(t) for t in x['turnos']) for x in p['cenarios']};unique=set()
  if not isinstance(rows,list) or len(rows)!=50:raise ValueError('Forneça exatamente 50 provas independentes')
  for r in rows:
   if not isinstance(r,dict) or not isinstance(r.get('nome'),str) or r.get('esperado') not in expected or not isinstance(r.get('turnos'),list) or not 1<=len(r['turnos'])<=15 or any(not isinstance(t,str) or not 1<=len(t)<=1000 for t in r['turnos']):raise ValueError('Prova inválida')
   key=tuple(normalized(t) for t in r['turnos'])
   if key in unique or key in known:raise ValueError('Prova repetida ou usada no treino')
   unique.add(key)
  if b.get('nome_confirmado')!=c['nome'] or b.get('independentes') is not True:raise ValueError('Confirme autoria independente e nome do cliente')
  result=s.run_node({'chat':c,'cenarios':rows});tests=result['resultados'][-50:];audit=result['auditoria'];passed=sum(t['ok'] for t in tests)
  data={'hash':s.digest(p),'cases':copy.deepcopy(rows),'cases_hash':signature(rows),'training_hash':signature(p['cenarios']),'passed':passed,'total':50,'results':tests,'auditoria':audit,'numerical_gate':passed>=48,'reviewed_diffs':b.get('revisou_diferencas') is True,'reviewed_paths':b.get('revisou_caminhos') is True,'production_ready':False,'scope':'Provas fornecidas pelo operador; não homologação externa. Auditoria de caminhos limitada.'}
  p['formal_v14']=data;p['rev']+=1;s.save(p);return p
 if a=='v14_quote':return quote14(s,p,b)

 if a=='v14_correction':
  fid=b['fala'];text=b['text'].strip();old=next((x for x in c['falas'] if x['id']==fid),None)
  if old is None or old['acao'] not in ('mostrar_horario','mostrar_endereco','mostrar_contato','so_texto','responder_faq','mostrar_menu') or not 1<=len(text)<=1500:raise ValueError('Correção textual restrita às respostas informativas')
  candidate=copy.deepcopy(c);next(x for x in candidate['falas'] if x['id']==fid)['texto']=text
  before=s.run_node({'chat':c,'cenarios':p['cenarios']});after=s.run_node({'chat':candidate,'cenarios':p['cenarios']})
  if any(x['ok'] and not y['ok'] for x,y in zip(before['resultados'],after['resultados'])):raise ValueError('Correção rejeitada: regressão')
  c.update(candidate);c['versao_atual']+=1;p['provas']=None;p['rev']+=1;p['_motivo']=a;s.save(p);return p
 raise ValueError('Operação desconhecida')


def quote14(s,p,b):
 from datetime import date
 from decimal import Decimal,InvalidOperation,ROUND_HALF_UP
 from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table
 from reportlab.lib.styles import getSampleStyleSheet
 from xml.sax.saxutils import escape
 def amount(x):
  try:v=Decimal(str(x))
  except InvalidOperation:raise ValueError('Valor monetário inválido')
  if not v.is_finite() or not 0<=v<=100000000:raise ValueError('Valor monetário inválido')
  return v
 def money(x):return str(x.quantize(Decimal('.01'),rounding=ROUND_HALF_UP))
 dev,monthly,rate=[amount(b[k]) for k in ('development','monthly','rate')];source=b.get('source','').strip();signed=b.get('signature','').strip();valid=date.fromisoformat(b['valid_until']);issued=date.fromisoformat(b['table_date']);today=date.today()
 if not source or len(source)>500 or len(signed)>120 or issued>today or valid<issued or valid<today:raise ValueError('Tabela sem origem ou vencida; PDF bloqueado')
 volumes=b['volumes'];
 if not isinstance(volumes,list) or len(volumes)!=3 or any(type(x) is not int or not 0<=x<=10000000 for x in volumes):raise ValueError('Informe três volumes de mensagens')
 if b.get('confirmed') is not True:raise ValueError('Confirme que os valores foram verificados pelo operador')
 data={'client':p['chat']['nome'],'development':money(dev),'monthly':money(monthly),'rate':str(rate),'scenarios':[{'volume':x,'external':money(rate*x),'total_monthly':money(monthly+rate*x)} for x in volumes],'source':source,'table_date':str(issued),'valid_until':str(valid),'signature':signed,'warning':'Tabela fornecida pelo operador; estimativa simplificada por tarifa efetiva, não validação oficial da Meta. Pré-requisitos: conta empresarial, credenciais, hospedagem HTTPS e homologação dos canais.'}
 folder=s.ROOT/'orcamentos'/p['chat']['id'];folder.mkdir(parents=True,exist_ok=True);name=folder/('proposta-'+str(time.time_ns())+'.pdf');styles=getSampleStyleSheet();story=[Paragraph('Proposta comercial — '+escape(data['client']),styles['Title']),Paragraph(escape(data['warning']),styles['BodyText']),Spacer(1,12),Paragraph('Desenvolvimento: R$ '+data['development']+' | Mensalidade: R$ '+data['monthly'],styles['BodyText']),Spacer(1,10),Table([['Volume','Tarifa estimada','Mensal total']]+[[str(r['volume']),r['external'],r['total_monthly']] for r in data['scenarios']]),Spacer(1,12),Paragraph(escape('Fonte: '+source+' | Tabela: '+str(issued)+' | Validade: '+str(valid)),styles['BodyText']),Paragraph(escape(signed),styles['BodyText'])];SimpleDocTemplate(str(name)).build(story);name.with_suffix('.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8');return {**data,'arquivo':str(name)}


def library14(s,p,a,b):
 from studio_specialization import CAT
 sector=b.get('sector')
 if sector not in CAT:raise ValueError('Especialização inválida')
 folder=s.ROOT/'biblioteca_por_ramo';folder.mkdir(exist_ok=True);dest=folder/(hashlib.sha256(sector.encode()).hexdigest()+'.json');records=json.loads(dest.read_text(encoding='utf8')) if dest.exists() else []
 if a=='v14_library_list':return {'segmento':sector,'receitas':records}
 index=b.get('index')
 if type(index) is not int or not 0<=index<len(p['cenarios']):raise ValueError('Selecione cenário existente')
 scenario=p['cenarios'][index];tests=s.run_node({'chat':p['chat'],'cenarios':[scenario]})
 if not tests['resultados'][-1]['ok']:raise ValueError('Cenário incompleto ou reprovado')
 # No free text is copied, regardless of recognizer quality: abstract shape only.
 kinds=['botao' if x.startswith('#') else 'texto' for x in scenario['turnos']];expected=next((f['acao'] for f in p['chat']['falas'] if f['id']==scenario['esperado']),None)
 if not expected:raise ValueError('Intenção não reconhecida')
 shape={'segmento':sector,'entradas':[{'tipo':k,'valor':'{entrada_'+str(i+1)+'}'} for i,k in enumerate(kinds)],'resultado':expected,'origem':'aprovacao_operador'}
 if a=='v14_library_preview':return {'receita':shape,'hash':signature(shape),'aviso':'Nenhum texto, nome, preço, endereço, telefone ou valor de cliente será copiado. Apenas a forma; não é frase pronta de treinamento.'}
 if b.get('confirmed') is not True or b.get('hash')!=signature(shape):raise ValueError('Confirme a prévia atual')
 if shape not in records:records.append(shape);tmp=dest.with_suffix('.tmp');tmp.write_text(json.dumps(records,ensure_ascii=False),encoding='utf8');tmp.replace(dest)
 dbpath=s.ROOT/'interno/grafo_estrutural.sqlite3'
 with closing(sqlite3.connect(dbpath)) as db, db:
  rid='receita:'+signature(shape);target='acao:'+expected
  db.execute('INSERT OR IGNORE INTO nodes VALUES(?,?,?)',(rid,'receita','aprovacao_operador'));db.execute('INSERT OR IGNORE INTO nodes VALUES(?,?,?)',(target,'procedimento','infraestrutura'));db.execute('INSERT OR IGNORE INTO edges VALUES(?,?,?)',(rid,target,'exemplo_de'))
 return {'receita':shape,'total':len(records)}
