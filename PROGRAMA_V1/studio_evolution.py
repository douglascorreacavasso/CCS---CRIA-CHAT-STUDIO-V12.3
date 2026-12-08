"""V8: bounded multi-turn evaluation, synthetic training, review and graph repair."""
import copy, json, subprocess, os, hashlib, random, time
import grafo
from studio_intelligence import normalized, signature
# Each persona has distinct behavioral parameters; no external model or real consumer data.
TRAITS=['direto','formal','impaciente','indeciso','cauteloso','curioso','distraido','repetitivo','comparador','corrige']
GOALS=['horario','endereco','contato','catalogo','humano','horario_contato','endereco_horario','contato_endereco','catalogo_horario','humano_contato']
PROFILES=[dict(id=f'{i}-{j}',estilo=t,objetivo=g,repeticoes=1+int(i==7),troca=i in (3,6,9),prefixo=['','Por gentileza, ','Rápido: ','Talvez: ','Só confirmando: ','Gostaria de saber: ','Ah, esqueci: ','Repito: ','Para comparar: ','Na verdade: '][i]) for i,t in enumerate(TRAITS) for j,g in enumerate(GOALS)]
ACTIONS={'horario':'mostrar_horario','endereco':'mostrar_endereco','contato':'mostrar_contato','catalogo':'listar_apresentacoes','humano':'encaminhar_humano'}
# Disjoint core phrases by partition. Authored synthetic, not independent real data.
BANK={
 'train':{'horario':['em que horas atendem','qual o período de atendimento'],'endereco':['qual a rua da empresa','onde encontro a unidade'],'contato':['qual o número comercial','como faço contato'],'catalogo':['quais opções oferecem','quero conhecer o catálogo'],'humano':['preciso conversar com uma pessoa','quero um atendente']},
 'validation':{'horario':['quando começa o expediente','vocês abrem cedo'],'endereco':['em qual bairro fica a loja','indique o endereço'],'contato':['posso ligar para vocês','qual telefone da equipe'],'catalogo':['mostre as opções disponíveis','o que vendem'],'humano':['gostaria de atendimento humano','tem alguém para atender']},
 'test':{'horario':['qual o intervalo de funcionamento','até quando ficam abertos'],'endereco':['onde está localizada a empresa','qual o local de atendimento'],'contato':['me informe o whatsapp','existe um número para ligação'],'catalogo':['quais produtos posso escolher','apresente seu catálogo'],'humano':['posso falar com uma pessoa','me encaminhe ao atendente']}}

def cases(chat,split,count=100,seed=0):
 if split not in BANK or type(count)!=int or not 1<=count<=5000 or type(seed)!=int or not 0<=seed<=1000000:raise ValueError('Parâmetros de bancada inválidos')
 ids={f['acao']:f['id'] for f in chat['falas']};rng=random.Random(seed);out=[];seen=set()
 eligible=[p for p in PROFILES if all(ACTIONS[k] in ids for k in p['objetivo'].split('_'))]
 if not eligible:return []
 for n in range(count*8):
  p=eligible[n%len(eligible)];goals=p['objetivo'].split('_');turns=[]
  if p['troca']:goals=list(reversed(goals))
  for k in goals:
   phrase=rng.choice(BANK[split][k]);msg=p['prefixo']+phrase
   # Contextual behavior: repeat or switch topic, rather than merely attach a label.
   turns.extend([{'text':msg,'expected':ids[ACTIONS[k]]}]*p['repeticoes'])
  key=tuple(normalized(t['text']) for t in turns)
  if key in seen:continue
  seen.add(key);out.append({'id':f'{split}-{seed}-{n}','profile':p['id'],'turns':turns})
  if len(out)>=count:break
 return out

def run(s,chat,cs):
 r=subprocess.run([os.environ.get('CRIA_CHAT_NODE','node'),str(s.BASE/'studio/evolution_runner.js')],input=json.dumps({'chat':chat,'cases':cs},ensure_ascii=False),text=True,encoding='utf8',capture_output=True,timeout=25,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
 if r.returncode:raise ValueError('Bancada falhou: '+r.stderr[:300])
 return json.loads(r.stdout)

def evaluate(s,p,count,seed):
 c=p['chat'];sets={k:cases(c,k,count,seed) for k in BANK};candidate=copy.deepcopy(c);learned=dict(c.get('frases_aprendidas',{}));add={};safe={f['id'] for f in c['falas'] if f['acao'] in ('mostrar_horario','mostrar_endereco','mostrar_contato','listar_apresentacoes')}
 base_train=run(s,c,sets['train'])
 for case,result in zip(sets['train'],base_train['results']):
  for turn,obs in zip(case['turns'],result['turns']):
   key=grafo.norm(turn['text']);fid=turn['expected']
   if not obs['ok'] and fid in safe and key not in learned and key not in p.get('evolution',{}).get('quarantine',{}) and len(key)<80:add[key]=fid
 candidate['frases_aprendidas']={**learned,**add};candidate['inteligencia_v8']=True
 comparisons={};reg=[]
 for split in ('validation','test'):
  a=run(s,c,sets[split]);b=run(s,candidate,sets[split]); regress=[x['id'] for x,y in zip(a['results'],b['results']) if x['ok'] and not y['ok']];reg+=regress
  comparisons[split]={'total':a['total'],'base':a['passed'],'candidate':b['passed'],'turns':b['turns'],'failures':[x for x in b['results'] if not x['ok']][:20],'regressions':regress}
 # Preserve previous suites and client scenarios.
 a=s.run_node({'chat':c,'cenarios':p['cenarios']});b=s.run_node({'chat':candidate,'cenarios':p['cenarios']});reg += [x['nome'] for x,y in zip(a['resultados'],b['resultados']) if x['ok'] and not y['ok']]
 return {'hash':s.digest(p),'scenario_hash':signature(p['cenarios']),'seed':seed,'requested_per_split':count,'actual':{k:len(v) for k,v in sets.items()},'train':{'total':base_train['total'],'passed':base_train['passed']},'comparisons':comparisons,'additions':add,'regressions':reg,'eligible':bool(not reg and all(v['total'] and v['candidate']>=v['base'] for v in comparisons.values()) and any(v['candidate']>v['base'] for v in comparisons.values())),'scope':'Cenários sintéticos por partição; não cegos, nem equivalentes a consumidores reais. Aprovação manual.'}

def handle(s,a,b,p):
 e=p.setdefault('evolution',{});c=p['chat']
 if a=='v8_evaluate':
  report=evaluate(s,p,b.get('count',100),b.get('seed',0));e['report']=report;e.setdefault('runs',[]).append({'time':time.time(),'actual':report['actual'],'eligible':report['eligible'],'seed':report['seed']});e['runs']=e['runs'][-50:]
 elif a=='v8_promote':
  r=e.get('report',{})
  if not r.get('eligible') or r['hash']!=s.digest(p) or r['scenario_hash']!=signature(p['cenarios']):raise ValueError('Candidato inelegível ou desatualizado')
  for phrase,fid in r['additions'].items():grafo.ensinar(p['grafo'],phrase,fid)
  c.setdefault('frases_aprendidas',{}).update(r['additions']);c['inteligencia_v8']=True;c['versao_atual']+=1;p['provas']=None;e.pop('report',None)
 elif a=='v8_quarantine':
  phrase=grafo.norm(b['phrase']); learned=c.get('frases_aprendidas',{})
  if phrase not in learned:raise ValueError('Associação não encontrada')
  fid=learned.pop(phrase); removed={k:v for k,v in p['grafo']['arestas'].items() if v['de']=='frase:'+phrase and v['rel']=='quis_dizer'}
  for k in removed:p['grafo']['arestas'].pop(k)
  e.setdefault('quarantine',{})[phrase]={'fid':fid,'edges':removed};c['versao_atual']+=1;p['provas']=None
 elif a=='v8_restore':
  phrase=grafo.norm(b['phrase']); q=e.get('quarantine',{}).get(phrase)
  if not q or phrase in c.get('frases_aprendidas',{}) or q['fid'] not in {f['id'] for f in c['falas']}:raise ValueError('Restauração conflitante ou inválida')
  grafo.ensinar(p['grafo'],phrase,q['fid']);c.setdefault('frases_aprendidas',{})[phrase]=q['fid'];del e['quarantine'][phrase];c['versao_atual']+=1;p['provas']=None
 elif a=='v8_disable':
  c['inteligencia_v8']=False;c['versao_atual']+=1;p['provas']=None
 elif a=='v8_formal_review':
  from studio_intelligence import formal
  q=formal(s,p); checks=b.get('checks',{}); required=('nome','diferencas','caminhos_sem_prova')
  if not isinstance(checks,dict) or any(checks.get(k) is not True for k in required) or b.get('name')!=c['nome']:raise ValueError('Revisão explícita e nome exato necessários')
  q['review']=checks;q['scenario_hash']=signature(p['cenarios']);q['local_review_passed']=bool(q['meta_numerica'] and not q['problemas_auditoria'] and not q['auditoria_truncada']);q['pronto_producao']=False;e['formal_review']=q
 elif a=='v8_graph':
  return {'summary':grafo.resumo(p['grafo']),'graph':grafo.para_desenho(p['grafo']),'quarantine':e.get('quarantine',{})}
 else:raise ValueError('Operação V8 inválida')
 p['rev']+=1;p['_motivo']=a;s.save(p);return p
