"""Histórico local, sem duplicar pacotes ou registros de instalação."""
import copy, datetime, hashlib, json
FIELDS=('chat','grafo','cenarios')
def snapshot(p): return copy.deepcopy({k:p[k] for k in FIELDS})
def signature(p): return hashlib.sha256(json.dumps(snapshot(p),sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def record(p,old):
 h=copy.deepcopy(old.get('historico',[]) if old else [])
 if old and not h: h.append(entry(old,'Importação V3'))
 if not old or signature(old)!=signature(p): h.append(entry(p,p.pop('_motivo','Alteração de configuração')))
 p['historico']=h[-50:]
 return p
def entry(p,motivo): return {'rev':p['rev'],'data':datetime.datetime.now(datetime.timezone.utc).isoformat(),'motivo':motivo,'estado':snapshot(p)}
def compare(p,rev):
 e=next((e for e in p.get('historico',[]) if e['rev']==rev),None)
 if e is None: raise ValueError('Versão não encontrada')
 return {k:{'anterior':e['estado'][k],'atual':p[k]} for k in FIELDS if e['estado'][k]!=p[k]}
def restore(p,rev):
 e=next((e for e in p.get('historico',[]) if e['rev']==rev),None)
 if e is None: raise ValueError('Versão não encontrada')
 version=p['chat']['versao_atual'];p.update(copy.deepcopy(e['estado']));p['chat']['versao_atual']=version+1;p['provas']=None;p.pop('pacote',None);p.pop('manual',None);p['_motivo']=f'Restauração da revisão {rev}'
 return p
