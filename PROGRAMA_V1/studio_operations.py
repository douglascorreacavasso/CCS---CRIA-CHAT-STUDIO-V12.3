"""V11: local operations; snapshots and ledger are separate from runtime exports."""
import json, hashlib, sqlite3, time, re, copy, math
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from contextlib import closing
from pathlib import Path

def encode(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,allow_nan=False).encode('utf-8')
def sha(v): return hashlib.sha256(encode(v)).hexdigest()
def db(root):
 root.mkdir(parents=True,exist_ok=True)
 c=sqlite3.connect(root/'operacoes.sqlite3'); c.execute('CREATE TABLE IF NOT EXISTS ledger (id INTEGER PRIMARY KEY, client TEXT NOT NULL, kind TEXT NOT NULL, cents INTEGER NOT NULL CHECK(cents>0), description TEXT NOT NULL, created INTEGER NOT NULL)');return c

def cents(value):
 try:
  if isinstance(value,bool): raise ValueError('Valor inválido')
  d=Decimal(str(value))
  if not d.is_finite() or not 0<d<=Decimal('100000000') or d!=d.quantize(Decimal('.01')):raise ValueError('Valor monetário inválido')
  return int(d*100)
 except (InvalidOperation,OverflowError):raise ValueError('Valor monetário inválido')

def backup_dir(s,p): return s.ROOT/'backups_v11'/s.ident(p['chat']['id'])
def backup(s,p):
 folder=backup_dir(s,p);folder.mkdir(parents=True,exist_ok=True); name=str(time.time_ns()); data=copy.deepcopy(p); f=folder/(name+'.json')
 with f.open('x',encoding='utf-8') as w:json.dump({'schema':1,'sha256':sha(data),'data':data},w,ensure_ascii=False,allow_nan=False)
 return name

def layout(p,raw):
 ids={n['id'] for n in p['chat'].get('flow_v10',{}).get('nodes',[])}
 if not isinstance(raw,dict) or set(raw)-ids:raise ValueError('Bloco inexistente')
 for v in raw.values():
  if not isinstance(v,list) or len(v)!=2 or any(type(x) not in (int,float) or not math.isfinite(x) or not 0<=x<=10000 for x in v):raise ValueError('Posição inválida')
 return raw

def handle(s,a,b,p):
 i=p['chat']['id']
 if a=='v11_backup':return {'backup':backup(s,p)}
 if a=='v11_backups':return {'backups':sorted((f.stem for f in backup_dir(s,p).glob('*.json') if re.fullmatch(r'\d{16,22}',f.stem)),reverse=True)}
 if a=='v11_restore':
  n=b.get('backup','')
  if not isinstance(n,str) or not re.fullmatch(r'\d{16,22}',n):raise ValueError('Backup inválido')
  envelope=json.loads((backup_dir(s,p)/(n+'.json')).read_text(encoding='utf-8'));q=envelope['data']
  if envelope.get('schema')!=1 or envelope.get('sha256')!=sha(q) or q['chat']['id']!=i:raise ValueError('Backup corrompido ou de outro cliente')
  s.validate(q['chat']);backup(s,p);q['rev']=p['rev']+1;q['chat']['versao_atual']=p['chat']['versao_atual']+1;q['provas']=None
  for k in ('pacote','manual','v7_candidate','v8_candidate'):q.pop(k,None)
  q['_motivo']='Restauração backup V11';s.save(q);return q
 if a=='v11_layout':p['layout_v11']=layout(p,b['layout']);p['rev']+=1;s.save(p);return p
 if a=='v11_ledger_add':
  kind=b.get('kind');desc=b.get('description','')
  if kind not in ('receita','despesa') or not isinstance(desc,str) or not 1<=len(desc.strip())<=300:raise ValueError('Lançamento inválido')
  amount=cents(b.get('amount'))
  with closing(db(s.ROOT)) as c, c:c.execute('INSERT INTO ledger(client,kind,cents,description,created) VALUES(?,?,?,?,?)',(i,kind,amount,desc.strip(),int(time.time())))
  return {'ok':True}
 if a=='v11_ledger':
  with closing(db(s.ROOT)) as c:
   totals=dict(c.execute('SELECT kind,SUM(cents) FROM ledger WHERE client=? GROUP BY kind',(i,)));rows=c.execute('SELECT id,kind,cents,description,created FROM ledger WHERE client=? ORDER BY id DESC LIMIT 200',(i,)).fetchall()
  return {'receitas':totals.get('receita',0),'despesas':totals.get('despesa',0),'saldo':totals.get('receita',0)-totals.get('despesa',0),'ultimos':rows}
 if a=='v11_diagnostics':
  q=p.get('provas') or {};pack=p.get('pacote') or {};return {'cliente':i,'revisao':p['rev'],'versao':p['chat']['versao_atual'],'provas_atuais':q.get('hash')==s.digest(p),'provas':q.get('aprovados',0),'total':q.get('total',0),'pacotes':[{'destino':d.get('destino'),'presente':Path(d.get('zip','')).is_file(),'sha256_ok':(hashlib.sha256(Path(d['zip']).read_bytes()).hexdigest()==d['sha256']) if d.get('sha256') and Path(d.get('zip','')).is_file() else None} for d in pack.get('destinos',[])],'instalacoes_registradas':len(p.get('instalacoes',[])),'monitoramento_remoto':False}
 raise ValueError('Operação desconhecida')
