"""V7: avaliação sintética separada, opt-in e portão de provas diagnóstico."""
import copy, hashlib, json, re, unicodedata
from studio_growth import PHRASES
# No phrase below is used to build the candidate. Synthetic, not real-user validation.
HOLDOUT={
'mostrar_horario':['até que horas ficam abertos','vocês fecham cedo','qual é o período de funcionamento','em qual horário abrem','informem o expediente de vocês'],
'mostrar_endereco':['em qual rua estão','onde vocês estão localizados','qual rua fica a loja','como faço para chegar','poderia indicar a localização'],
'mostrar_contato':['qual número para ligar','tem telefone comercial','qual é o whatsapp de vocês','me passe o email','como posso ligar para vocês'],
}
STYLES=['direto','educado','formal','breve','impaciente','curioso','objetivo','cauteloso','iniciante','recorrente']
WRAPPERS=['{}','Por gentileza, {}','Olá, {}','Me diga: {}','Preciso saber: {}','Uma dúvida: {}','Poderia informar: {}','Só para conferir: {}','Oi, gostaria de saber: {}','Boa tarde, {}']
CONTEXTS=['primeiro contato','retorno','consulta rápida','pesquisa','comparação','planejamento','dúvida','informação','verificação','atendimento']
PROFILES=[{'id':f'{i:02d}-{j:02d}','estilo':a,'contexto':b} for i,a in enumerate(STYLES) for j,b in enumerate(CONTEXTS)]
def signature(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def normalized(x):return ' '.join(re.sub(r'[^a-z0-9 ]',' ',unicodedata.normalize('NFKD',x.lower()).encode('ascii','ignore').decode()).split())
def heldout(chat):
 tests=[]; used=set(); known={normalized(x) for xs in PHRASES.values() for x in xs}|{normalized(x) for x in chat.get('frases_aprendidas',{})}
 for f in chat['falas']:
  for phrase in HOLDOUT.get(f['acao'],[]):
   for i,wrap in enumerate(WRAPPERS):
    msg=wrap.format(phrase);key=normalized(msg)
    if key in used or key in known or normalized(phrase) in known:continue
    used.add(key);tests.append({'nome':f'holdout:{f["id"]}:{i}:{phrase}','turnos':[msg],'esperado':f['id']})
 return tests

def evaluate(s,p):
 chat=p['chat'];candidate=copy.deepcopy(chat);candidate['inteligencia_v7']=True
 tests=heldout(chat); a=s.run_node({'chat':chat,'cenarios':tests+p['cenarios']});b=s.run_node({'chat':candidate,'cenarios':tests+p['cenarios']}); offset=a['total']-len(tests)-len(p['cenarios']);ar=a['resultados'][offset:offset+len(tests)];br=b['resultados'][offset:offset+len(tests)]
 regressions=[x['nome'] for x,y in zip(a['resultados'],b['resultados']) if x['ok'] and not y['ok']]
 return {'hash':s.digest(p),'scenarios_hash':signature(p['cenarios']),'holdout_total':len(tests),'base':sum(x['ok'] for x in ar),'candidato':sum(x['ok'] for x in br),'regressoes':regressions,'elegivel':bool(tests) and not regressions and sum(x['ok'] for x in br)>=sum(x['ok'] for x in ar),'escopo':'avaliação sintética separada da biblioteca V6; não cega nem independente de autoria; perfis são combinações, não agentes reais'}

def formal(s,p):
 q=s.run_node({'chat':p['chat'],'cenarios':p['cenarios']});seen=set();unique=[];offset=q['total']-len(p['cenarios'])
 for sc,res in zip(p['cenarios'],q['resultados'][offset:]):
  key=tuple(normalized(t) for t in sc['turnos'])
  if key not in seen:seen.add(key);unique.append(res)
 subset=unique[:50];passed=sum(x['ok'] for x in subset)
 return {'hash':s.digest(p),'distintos':len(unique),'avaliados':len(subset),'aprovados':passed,'meta_numerica':len(subset)==50 and passed>=48,'problemas_auditoria':q['auditoria']['problemas'],'auditoria_truncada':q['auditoria']['truncado'],'pronto_producao':False,'motivo':'revisão humana, cobertura de caminhos e homologação pendentes'}

def handle(s,a,b,p):
 g=p.setdefault('inteligencia',{})
 if a=='v7_evaluate':g['avaliacao']=evaluate(s,p)
 elif a=='v7_enable':
  v=g.get('avaliacao',{})
  if not v.get('elegivel') or v.get('hash')!=s.digest(p) or v.get('scenarios_hash')!=signature(p['cenarios']):raise ValueError('Avaliação atual elegível necessária')
  p['chat']['inteligencia_v7']=True;p['chat']['versao_atual']+=1;p['provas']=None
 elif a=='v7_disable':p['chat']['inteligencia_v7']=False;p['chat']['versao_atual']+=1;p['provas']=None
 elif a=='v7_formal':g['formal']=formal(s,p)
 else:raise ValueError('Operação inválida')
 p['rev']+=1;p['_motivo']=a;s.save(p);return p
