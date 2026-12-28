"""CAIN R24 local, isolated receiver for informational shortcuts in CCS draft flows."""
import copy, hashlib, json, sqlite3, subprocess, os
from pathlib import Path
from studio_construction import check_flow
ENGINE=Path(__file__).resolve().parent/'cain24'
SAFE_REFS={"faq","horario","endereco","contato"}

def canonical(x):
    return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def sha(x):
    return hashlib.sha256(canonical(x).encode()).hexdigest()
def call(s,script,payload):
    try:
        proc=subprocess.run([os.environ.get('CRIA_CHAT_NODE','node'),str(ENGINE/script)],input=canonical(payload),encoding='utf-8',capture_output=True,timeout=10,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        if proc.returncode: raise ValueError('CAIN indisponivel; fluxo original preservado')
        data=json.loads(proc.stdout)
        if not data.get('ok'): raise ValueError('CAIN recusou a proposta')
        return data
    except (OSError,subprocess.TimeoutExpired,json.JSONDecodeError):
        raise ValueError('CAIN indisponivel; fluxo original preservado') from None
def connect(root):
    d=root/'cain24'; d.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(d/'experience.sqlite',timeout=5)
    db.execute('CREATE TABLE IF NOT EXISTS receipts (project TEXT, receipt TEXT PRIMARY KEY, rev INTEGER, target TEXT, source TEXT, version TEXT, verdict INTEGER, payload TEXT)')
    db.execute('CREATE TABLE IF NOT EXISTS graphs (project TEXT PRIMARY KEY, state TEXT NOT NULL)')
    return db
def graph(db,project):
    row=db.execute('SELECT state FROM graphs WHERE project=?',(project,)).fetchone()
    return json.loads(row[0]) if row else None
def native(s,p,flow):
    chat=copy.deepcopy(p['chat']); chat['flow_v10']=flow
    report=s.run_node({'chat':chat,'cenarios':p.get('cenarios',[])})
    return {'total':report['total'],'passed':report['aprovados']}
def safe_n(n):
    return n.get('ref18',{}).get('kind') in SAFE_REFS or not n.get('ref18')
def propose(s,p,b,db,project):
    if b.get('authorized') is not True: raise ValueError('Ative explicitamente a consulta CAIN')
    f=check_flow(b['flow']); nodes={n['id']:n for n in f['nodes']}; src=f['start']
    first=nodes[src]
    if first['type']!='menu' or first.get('ref18') or len(first['options'])>=12:
        return {'status':'abstain','reason':'Inicio sem menu informativo livre','alternatives':[]}
    # Only unconditional, non-mutating transitions, traversing informational menus.
    # No intermediate text node and no dynamic/transactional menu is bypassed.
    ix={name:i for i,name in enumerate(nodes)}
    actions=[]; edges={}
    for n in f['nodes']:
        if n['type']!='menu' or n.get('ref18') or any('set' in o or 'when' in o for o in n['options']):continue
        for o in n['options']:
            t=nodes[o['target']]
            if not (t['type']=='menu' and not t.get('ref18') or t['type']=='end' and safe_n(t)):continue
            name='edge_'+str(len(actions))
            actions.append({'id':name,'role':name,'requires':[[0,ix[n['id']],ix[n['id']]]],'delta':[],'assign':[[0,ix[t['id']]]]})
            edges[name]=(n['id'],t['id'],o['label'])
    if not 1<=len(actions)<=64:return {'status':'abstain','reason':'Limite do contrato CAIN ou sem arestas seguras','alternatives':[]}
    direct={o['target'] for o in first['options']}
    targets=[n['id'] for n in nodes.values() if n['type']=='end' and safe_n(n) and n['id'] not in direct and n['id']!=src]
    # Use actual independent CAIN transition graph for project-specific feedback ranking.
    state=graph(db,project)
    if state:
        ranked=call(s,'ccs-graph.cjs',{'action':'rank','project':project,'state':state,'source':src})['ranking']
        scores={a['destino']:(a['nota'],a['acertos']-a['erros']) for a in ranked}
        targets.sort(key=lambda t:tuple(-v for v in scores.get(t,(0,0)))+(t,))
    else: targets.sort()
    baseline=native(s,p,f)
    if not baseline['total'] or baseline['total']!=baseline['passed']:
        return {'status':'abstain','reason':'Fluxo original nao passou na prova nativa','alternatives':[],'baseline':baseline}
    alternatives=[]; original_hash=sha(f)
    for target in targets[:12]:
        q={'version':3,'goal':'plan','id':'ccs-'+sha([src,target,original_hash])[:16],'context':{'domain':'ccs-informational','initial':[ix[src]],'limits':[len(nodes)-1],'target':[[0,ix[target],ix[target]]],'actions':actions,'horizon':16},'constraints':{'budget':512,'alternatives':2}}
        r=call(s,'bridge-r24.cjs',{'action':'request','request':q})['result']
        if type(r.get('used')) is not int or not 0<=r['used']<=512: raise ValueError('Orcamento CAIN invalido')
        for a in r.get('alternatives',[]):
            path=a.get('path'); cur=src
            if not isinstance(path,list) or not 2<=len(path)<=16:continue
            labels=[]; sequence=[src]; valid=True
            for step in path:
                if step not in edges or edges[step][0]!=cur:valid=False;break
                _,cur,label=edges[step];sequence.append(cur);labels.append(label)
            if not valid or cur!=target or a.get('state')!=[ix[target]]:continue
            label=('Atalho: '+labels[-1])[:100]
            if any(o['label']==label for o in first['options']):continue
            candidate=copy.deepcopy(f); csrc=next(n for n in candidate['nodes'] if n['id']==src)
            csrc['options'].append({'label':label,'target':target})
            candidate=check_flow(candidate)
            # Guard exact structural delta and replay through native CCS bot runner.
            cmp=copy.deepcopy(candidate); next(n for n in cmp['nodes'] if n['id']==src)['options'].pop()
            if cmp!=f:raise ValueError('CAIN modificou a base')
            proof=native(s,p,candidate)
            if not proof['total'] or proof['total']!=proof['passed']:continue
            receipt=sha({'project':project,'revision':p['rev'],'original':original_hash,'candidate':sha(candidate),'path':sequence,'proof':proof,'engine':'24'})
            payload={'receipt':receipt,'source':src,'target':target,'path':sequence,'label':label,'flow':candidate,'proof':proof,'used':r['used'],'route':r.get('route',''),'original':original_hash}
            # No raw client chat, graph or credentials stored in CAIN's journal.
            db.execute('INSERT OR IGNORE INTO receipts VALUES (?,?,?,?,?,?,NULL,?)',(project,receipt,p['rev'],target,src,'24',canonical({k:v for k,v in payload.items() if k not in ('flow','label')})))
            alternatives.append(payload);break
        if len(alternatives)>=3:break
    return {'status':'proposed' if alternatives else 'abstain','reason':'Atalhos informativos em rascunho; revise antes de salvar' if alternatives else 'Sem variantes com prova nativa','alternatives':alternatives,'baseline':baseline,'version':'CAIN R24'}
def handle(s,a,b,p):
    project=sha(['CCS',p['chat']['id']])
    db=connect(s.ROOT)
    try:
        with db:
            if a=='cain24_propose': return propose(s,p,b,db,project)
            if a=='cain24_feedback':
                if type(b.get('accepted')) is not bool:raise ValueError('Feedback explicito obrigatorio')
                row=db.execute('SELECT rev,target,source,verdict FROM receipts WHERE project=? AND receipt=?',(project,b.get('receipt'))).fetchone()
                if not row or row[0]!=p['rev'] or row[3] is not None:raise ValueError('Recibo inexistente, obsoleto ou avaliado')
                result=call(s,'ccs-graph.cjs',{'action':'learn','project':project,'state':graph(db,project),'source':row[2],'target':row[1],'receipt':b['receipt'],'accepted':b['accepted']})
                db.execute('INSERT OR REPLACE INTO graphs VALUES (?,?)',(project,canonical(result['state'])))
                db.execute('UPDATE receipts SET verdict=? WHERE receipt=?',(int(b['accepted']),b['receipt']))
                return {'ok':True,'stats':result['stats']}
            raise ValueError('Operacao CAIN desconhecida')
    finally:db.close()
