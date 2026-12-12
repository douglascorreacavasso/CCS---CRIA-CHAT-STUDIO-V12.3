"""V6: ferramentas locais de produção, sem dependências externas."""
import copy, json, re, math, time, datetime, hashlib, html
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from html.parser import HTMLParser
from emissor import emitir_site, dados_publicos

SECTORS={
'pizzaria': ['tamanhos','sabores combinados','bordas','taxa de entrega'], 'restaurante':['cardápio','reservas','alérgenos','entrega'], 'hamburgueria':['combos','adicionais','retirada'], 'clinica':['especialidades','agendamento','convênios'], 'odontologia':['procedimentos','horários','avaliação'], 'salao':['serviços','profissionais','duração'], 'barbearia':['cortes','profissionais','horários'], 'academia':['planos','aulas','matrícula'], 'imobiliaria':['imóveis','visitas','filtros'], 'oficina':['veículos','diagnóstico','orçamento'], 'petshop':['banho e tosa','porte','vacinas exigidas'], 'hotel':['quartos','check-in','cancelamento'], 'escola':['cursos','matrícula','horários'], 'roupas':['tamanhos','estoque','trocas'], 'eletronicos':['especificações','garantia','estoque'], 'escritorio':['serviços','triagem','encaminhamento'], 'construcao':['materiais','entrega','orçamento'], 'assistencia':['equipamentos','garantia','prazo'], 'ecommerce':['entrega','trocas','rastreamento'], 'eventos':['datas','ingressos','acessibilidade']}
# Apenas frases sintéticas genéricas: nenhum dado de clientes entra na biblioteca compartilhada.
PHRASES={'mostrar_horario':['qual o expediente','horario de funcionamento','em que horas funciona','quando abre','qual o horaro'], 'mostrar_endereco':['qual a localizacao','onde fica a empresa','como chegar','qual o endreco'], 'mostrar_contato':['qual o telefone','como entro em contato','numero de contato'], 'encaminhar_humano':['preciso de uma pessoa','quero falar com atendente','atendimento humano'], 'listar_apresentacoes':['quais as opcoes','mostrar catalogo','ver os produtos','quais servicos oferecem']}
PROFILES=['direto','educado','abreviado','impaciente','formal']
PREFIX=['','por favor ','me diga ','preciso saber: ','poderia informar ']

def scenarios(chat):
 out=[]
 for f in chat['falas']:
  for phrase in PHRASES.get(f['acao'],[]):
   for profile,prefix in zip(PROFILES,PREFIX):
    out.append({'nome':profile+': '+phrase,'turnos':[prefix+phrase],'esperado':f['id']})
 return out

def interview(p,sector,answers):
 if sector not in SECTORS: raise ValueError('Segmento inválido')
 keys=['objetivo do atendimento','pagamentos','encaminhamento humano']+SECTORS[sector]
 if not isinstance(answers,dict) or any(k not in keys or not isinstance(v,str) or len(v)>2000 for k,v in answers.items()):raise ValueError('Respostas inválidas')
 return {'segmento':sector,'perguntas':keys,'respostas':answers,'pendentes':[k for k in keys if not answers.get(k,'').strip()]}

def quote(b):
 keys=['base','integracoes','treino','design','plataformas','complexidade','mensalidade','acrescimo']
 vals={}
 for k in keys:
  v=b.get(k,0)
  if type(v) not in (float,int) or not math.isfinite(v) or not 0<=v<=1e7:raise ValueError('Valor inválido: '+k)
  vals[k]=Decimal(str(v))
 cost=sum(vals[k] for k in keys[:6]); price=cost*(1+vals['acrescimo']/100)
 money=lambda x: str(x.quantize(Decimal('.01'),rounding=ROUND_HALF_UP))
 return {'parametros':b,'custo':money(cost),'preco':money(price),'mensalidade':money(vals['mensalidade']),'origem':'valores definidos pelo operador, não pesquisa de mercado'}

class PageParser(HTMLParser):
 def __init__(self):super().__init__();self.body=0;self.closed_bodies=0;self.scripts=[];self.base=False
 def handle_starttag(self,tag,attrs):
  if tag=='body':self.body+=1
  if tag=='base':self.base=True
  if tag=='script':self.scripts.append(dict(attrs).get('src',''))
 def handle_endtag(self,tag):
  if tag=='body':self.closed_bodies+=1;self.end=self.getpos()

def integrate(chat,source,target):
 if not isinstance(source,str) or len(source)>1_000_000:raise ValueError('HTML inválido')
 parser=PageParser();parser.feed(source);parser.close()
 if parser.body!=1 or parser.closed_bodies!=1 or parser.base or any('criachat-' in x for x in parser.scripts):raise ValueError('Exige HTML com body único, sem base ou chatbot existente')
 target.mkdir(parents=True,exist_ok=False)
 name='criachat-'+chat['id']+'.js'; line,col=parser.end; pos=sum(len(x) for x in source.splitlines(keepends=True)[:line-1])+col
 (target/'original.html').write_text(source,encoding='utf8');emitir_site(chat,dados_publicos(chat,{}),str(target))
 (target/'integrado.html').write_text(source[:pos]+f'<script src="{name}" defer></script>\n'+source[pos:],encoding='utf8')
 return {'pasta':str(target),'original_sha256':hashlib.sha256(source.encode()).hexdigest(),'aviso':'HTML estático; recursos externos não copiados; revisão de CSP e navegador pendente'}

def train(s,p):
 c=copy.deepcopy(p['chat']); tests=scenarios(c); base=s.run_node({'chat':c,'cenarios':tests+p['cenarios']}); learned=dict(c.get('frases_aprendidas',{})); additions={}
 # Candidate only; training variants never override existing explicit associations.
 for f in c['falas']:
  for phrase in PHRASES.get(f['acao'],[])[:3]:
   if phrase not in learned: additions[phrase]=f['id']
 c['frases_aprendidas']={**learned,**additions}; result=s.run_node({'chat':c,'cenarios':tests+p['cenarios']})
 regressions=[a['nome'] for a,b in zip(base['resultados'],result['resultados']) if a['ok'] and not b['ok']]
 return {'base':base['aprovados'],'candidato':result['aprovados'],'total':result['total'],'regressoes':regressions,'adicoes':additions,'hash':s.digest(p),'scenarios_hash':hashlib.sha256(json.dumps(p['cenarios'],sort_keys=True).encode()).hexdigest(),'elegivel':not regressions and result['aprovados']>base['aprovados'],'escopo':'frases sintéticas; avaliação sintética inclui exemplos de treino; não mede generalização independente'}

def handle(s,a,b,p=None):
 if a=='growth_meta':return {'segmentos':SECTORS,'perfis':PROFILES}
 if a=='growth_interview':return interview(p,b['segmento'],b.get('respostas',{}))
 if a=='growth_quote':return quote(b['valores'])
 if a=='growth_status':return p.get('growth',{})
 g=p.setdefault('growth',{});c=p['chat']
 if a=='growth_save_interview':g['entrevista']=interview(p,b['segmento'],b['respostas'])
 elif a=='growth_design':
  color=b['cor']; name=b['nome']; side=b['lado']; tone=b['tom']
  if not re.fullmatch('#[0-9a-fA-F]{6}',color) or not isinstance(name,str) or not 1<=len(name.strip())<=80 or side not in ['esquerda','direita'] or tone not in ['neutro','formal','amigavel']:raise ValueError('Design inválido')
  c.update(cor=color,visual={**c.get('visual',{}),'nome':name,'lado':side},personalidade=tone);p['provas']=None;c['versao_atual']+=1
 elif a=='growth_train':g['treino']=train(s,p)
 elif a=='growth_promote':
  t=g.get('treino',{});
  if not t.get('elegivel') or t.get('hash')!=s.digest(p) or t.get('scenarios_hash')!=hashlib.sha256(json.dumps(p['cenarios'],sort_keys=True).encode()).hexdigest():raise ValueError('Candidato não aprovado ou desatualizado')
  import grafo
  for phrase,fid in t['adicoes'].items():grafo.ensinar(p['grafo'],phrase,fid)
  # Persist only approved synthetic phrases by action, never client IDs or raw conversation.
  lib=s.ROOT/'biblioteca'/'generica.json'; shared=json.loads(lib.read_text()) if lib.exists() else {}; byid={f['id']:f['acao'] for f in c['falas']}
  for phrase,fid in t['adicoes'].items():
   action=byid.get(fid)
   if phrase in PHRASES.get(action,[]):shared.setdefault(action,[]);shared[action]=sorted(set(shared[action]+[phrase]))
  lib.parent.mkdir(parents=True,exist_ok=True);tmp=lib.with_suffix('.tmp');tmp.write_text(json.dumps(shared,ensure_ascii=False));tmp.replace(lib)
  c['frases_aprendidas']={**c.get('frases_aprendidas',{}),**t['adicoes']};c['versao_atual']+=1;p['provas']=None;g.pop('treino')
 elif a=='growth_library':
  import grafo
  lib=s.ROOT/'biblioteca'/'generica.json'; shared=json.loads(lib.read_text()) if lib.exists() else {}
  for f in c['falas']:
   for phrase in sorted(set(PHRASES.get(f['acao'],[])[:2]+[x for x in shared.get(f['acao'],[]) if x in PHRASES.get(f['acao'],[])])):
    if phrase not in c.get('frases_aprendidas',{}):grafo.ensinar(p['grafo'],phrase,f['id']);c.setdefault('frases_aprendidas',{})[phrase]=f['id']
  c['versao_atual']+=1;p['provas']=None
 elif a=='growth_integrate':
  q=p.get('provas') or {}
  if q.get('hash')!=s.digest(p) or not q.get('total') or q['total']!=q['aprovados']:raise ValueError('Execute provas atuais primeiro')
  g['integracao']=integrate(c,b['html'],s.ROOT/'sites_integrados'/c['id']/str(time.time_ns()))
 elif a=='growth_save_quote':
  g['orcamento']=quote(b['valores']);out=s.ROOT/'propostas'/c['id'];out.mkdir(parents=True,exist_ok=True);f=out/('proposta-'+str(time.time_ns())+'.html');q=g['orcamento'];f.write_text('<!doctype html><meta charset="utf-8"><h1>Proposta comercial</h1><p>'+html.escape(c['nome'])+'</p><p>Desenvolvimento: R$ '+q['preco']+'</p><p>Suporte mensal: R$ '+q['mensalidade']+'</p><p>Escopo a confirmar. Douglas Corrêa Cavasso.</p>',encoding='utf8');q['arquivo']=str(f)
 elif a=='growth_maintenance':
  note=b['nota']; status=b['status'];
  if not isinstance(note,str) or not 1<=len(note.strip())<=2000 or status not in ['revisar','resolvido','aguardando']:raise ValueError('Registro inválido')
  g.setdefault('manutencao',[]).append({'nota':note,'status':status,'data':datetime.datetime.now(datetime.timezone.utc).isoformat(),'versao':c['versao_atual']})
 else:raise ValueError('Operação desconhecida')
 p['rev']+=1;p['_motivo']=a;s.save(p);return p
