"""V12 commercial settings and reviewed sector FAQ candidates."""
import copy,json,math,re
from pathlib import Path
from studio_growth import quote
from studio_specialization import CAT,COMMON
from studio_intelligence import signature
from grafo import norm

DEFAULT={'hora':0,'horas':0,'integracoes':0,'treino':0,'design':0,'plataformas':0,'complexidade':0,'acrescimo':30,'mensalidade':0}
def settings(s):
 f=s.ROOT/'config/quote.json';return json.loads(f.read_text(encoding='utf8')) if f.exists() else DEFAULT.copy()
def validated(raw):
 if not isinstance(raw,dict) or set(raw)!=set(DEFAULT):raise ValueError('Campos de orçamento inválidos')
 if any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=1e6 for v in raw.values()):raise ValueError('Valores inválidos')
 calc(raw);return raw
def calc(raw):
 v={k:raw[k] for k in ('integracoes','treino','design','plataformas','complexidade','acrescimo','mensalidade')};v['base']=raw['hora']*raw['horas'];return quote(v)
def library(sector):
 if sector not in CAT:raise ValueError('Segmento inválido')
 return [{'topic':t,'variants':[f'Informações sobre {t}',f'Gostaria de saber sobre {t}',f'Poderia explicar {t}'],'rule':'Use somente resposta comercial confirmada; se faltar informação, encaminhe à equipe.'} for t in COMMON+CAT[sector]]

def handle(s,a,b):
 if a=='v12_price_get':return {'settings':settings(s),'references':json.loads((s.BASE/'studio/market_reference.json').read_text(encoding='utf8'))}
 if a=='v12_price_set':
  v=validated(b['settings']);f=s.ROOT/'config/quote.json';f.parent.mkdir(parents=True,exist_ok=True);tmp=f.with_suffix('.tmp');tmp.write_text(json.dumps(v),encoding='utf8');tmp.replace(f);return {'settings':v,'estimate':calc(v)}
 if a=='v12_price_estimate':return calc(settings(s))
 if a=='v12_sector_library':return library(b['sector'])
 p=s.load(b['id']);c=p['chat']
 if b.get('rev')!=p['rev']:raise ValueError('Revisão desatualizada')
 if a=='v12_visual':
  v=b['visual'];theme=v.get('theme');radius=v.get('radius');width=v.get('width');avatar=v.get('avatar')
  if theme not in ('claro','escuro') or type(radius) is not int or not 0<=radius<=30 or type(width) is not int or not 280<=width<=480 or avatar not in ('💬','🤖','👋','☎'):raise ValueError('Aparência inválida')
  c.setdefault('visual',{}).update(theme=theme,radius=radius,width=width,avatar=avatar);c['versao_atual']+=1;p['provas']=None
 elif a=='v12_sector_train':
  interview=p.get('specialization',{}).get('entrevista',{});topic=b.get('topic');item=next((x for x in library(interview.get('segmento')) if x['topic']==topic),None);answer=interview.get('respostas',{}).get(topic,'').strip()
  if not item or not answer or b.get('confirmed') is not True:raise ValueError('Confirme uma resposta preenchida na entrevista')
  candidate=copy.deepcopy(c);question=item['variants'][0];faq=candidate['dados']['faq'];existing=next((x for x in faq if norm(x['pergunta'])==norm(question)),None)
  if existing and existing['resposta']!=answer:raise ValueError('FAQ conflitante; revise antes de treinar')
  if not existing:faq.append({'pergunta':question,'resposta':answer})
  aliases=candidate.setdefault('faq_aliases_v12',{});fid=next((f['id'] for f in c['falas'] if f['acao']=='responder_faq'),None)
  if not fid:raise ValueError('Tipo sem intenção FAQ')
  for q in item['variants']:
   n=norm(q)
   if n in aliases and aliases[n]!=question:raise ValueError('Variante conflitante')
   if n in c.get('frases_aprendidas',{}):raise ValueError('Variante já ensinada no grafo')
   aliases[n]=question
  tests=[{'nome':'Variante '+str(j),'turnos':[q],'esperado':fid,'texto_esperado':answer} for j,q in enumerate(item['variants'])]
  base=s.run_node({'chat':c,'cenarios':p['cenarios']});r=s.run_node({'chat':candidate,'cenarios':p['cenarios']+tests});n=len(tests);prev=r['resultados'][:-n];reg=[x['nome'] for x,y in zip(base['resultados'],prev) if x['ok'] and not y['ok']];passed=sum(x['ok'] for x in r['resultados'][-n:]);p['sector_candidate_v12']={'chat':candidate,'hash':s.digest(p),'scenario_hash':signature(p['cenarios']),'interview_hash':signature(interview),'passed':passed,'total':n,'regressions':reg,'eligible':passed==n and not reg,'topic':topic,'scope':'Verificação das variantes propostas, não avaliação independente'}
 elif a=='v12_sector_promote':
  r=p.get('sector_candidate_v12',{});interview=p.get('specialization',{}).get('entrevista',{})
  if not r.get('eligible') or r['hash']!=s.digest(p) or r['scenario_hash']!=signature(p['cenarios']) or r['interview_hash']!=signature(interview):raise ValueError('Candidato desatualizado ou reprovado')
  p['chat']=r['chat'];p['chat']['versao_atual']+=1;p['provas']=None;p.pop('sector_candidate_v12')
 else:raise ValueError('Operação desconhecida')
 p['rev']+=1;p['_motivo']=a;s.save(p);return p
