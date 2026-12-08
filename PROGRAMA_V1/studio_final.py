"""V12: offline practical academy and portable full-data snapshots."""
import hashlib, json, zipfile, time, os, sqlite3, tempfile, re
from pathlib import Path
from contextlib import closing
from studio_operations import db

LESSONS=[('Cadastro','Informe um identificador válido para uma empresa fictícia.','demo_loja'),('Preço','Calcule 2 itens de R$ 12,50 (em centavos).','2500'),('Fluxo','Qual ID de destino corresponde ao bloco fim?','fim'),('Treino','Envie uma pergunta de horário ao motor de exemplo.','horario'),('Provas','Informe o mínimo de aprovações de 50 provas.','48'),('Segurança','Qual informação deve permanecer privada: token ou cor?','token')]

def exercise(s,b):
 i=b.get('lesson'); v=b.get('answer')
 if type(i) is not int or not 0<=i<len(LESSONS) or not isinstance(v,str) or len(v)>300:raise ValueError('Exercício inválido')
 v=v.strip(); ok=False
 if i==0:
  try:s.ident(v);ok=True
  except ValueError:pass
 elif i==3:
  from analisador import analisar
  from roteiros import padrao,apresentacoes_padrao
  d=analisar('Empresa: Loja fictícia\nHorário: segunda a sexta 9h às 18h');c={'id':'aula','nome':'Loja fictícia','tipo':'faq','dados':d,'falas':padrao('faq'),'apresentacoes':apresentacoes_padrao(d),'versao_atual':1}
  result=s.run_node({'chat':c,'cenarios':[{'nome':'pratica','turnos':[v],'esperado':'horario'}]});ok=any(x['nome']=='pratica' and x['ok'] for x in result['resultados'])
 else:ok=v.casefold()==LESSONS[i][2]
 f=s.ROOT/'aula/pratica.json'; f.parent.mkdir(parents=True,exist_ok=True); done=json.loads(f.read_text()) if f.exists() else []
 if ok and i not in done:
  done=sorted(set(done+[i]));tmp=f.with_suffix('.tmp');tmp.write_text(json.dumps(done));tmp.replace(f)
 return {'ok':ok,'completed':done,'xp':len(done)*100}

def full_backup(s):
 root=s.ROOT;root.mkdir(parents=True,exist_ok=True);dest=root/'backups_integral';dest.mkdir(exist_ok=True);name=dest/(str(time.time_ns())+'.zip');manifest={}
 with tempfile.TemporaryDirectory() as t, zipfile.ZipFile(name,'x',zipfile.ZIP_DEFLATED) as z:
  def add(p,n):
   data=p.read_bytes();manifest[n]=hashlib.sha256(data).hexdigest();z.writestr(n,data)
  for p in sorted(root.rglob('*')):
   if p.is_symlink() or not p.is_file():continue
   n=p.relative_to(root)
   if n.parts[0]=='backups_integral' or p.name.startswith('operacoes.sqlite3') or p.suffix=='.tmp':continue
   add(p,n.as_posix())
  if (root/'operacoes.sqlite3').exists():
   copy=Path(t)/'operacoes.sqlite3'
   with closing(sqlite3.connect(root/'operacoes.sqlite3')) as src,closing(sqlite3.connect(copy)) as dst:src.backup(dst)
   add(copy,'operacoes.sqlite3')
  z.writestr('MANIFESTO_SHA256.json',json.dumps(manifest,indent=2))
 return {'arquivo':str(name),'arquivos':len(manifest),'aviso':'Contém dados privados sem criptografia. Guarde em local seguro. Restaure com aplicativo fechado, em pasta nova.'}

def verify_backup(path):
 with zipfile.ZipFile(path) as z:
  m=json.loads(z.read('MANIFESTO_SHA256.json'));names=z.namelist()
  if len(names)!=len(set(names)) or set(names)!=set(m)|{'MANIFESTO_SHA256.json'}:raise ValueError('Manifesto inválido')
  for n,h in m.items():
   if hashlib.sha256(z.read(n)).hexdigest()!=h:raise ValueError('Backup corrompido')
 return len(m)

def handle(s,a,b):
 if a=='v12_academy':
  f=s.ROOT/'aula/pratica.json';done=json.loads(f.read_text()) if f.exists() else []
  return {'lessons':[{'name':x[0],'task':x[1]} for x in LESSONS],'completed':done,'xp':len(done)*100}
 if a=='v12_exercise':return exercise(s,b)
 if a=='v12_full_backup':return full_backup(s)
 if a=='v12_segment_proofs':
  p=s.load(b['id']);c=p['chat'];f=c.get('flow_v10')
  if not f:raise ValueError('Gere e salve um fluxo a partir da entrevista')
  r=s.run_node({'chat':c,'cenarios':[]});rows=[x for x in r['resultados'] if x['nome'].startswith('Fluxo V10 ')]
  return {'total':len(rows),'aprovados':sum(x['ok'] for x in rows),'resultados':rows,'aviso':'Provas de estados alcançáveis do fluxo; não são treinamento semântico nem avaliação independente.'}
 raise ValueError('Operação desconhecida')

def restore_backup(source, destination):
 """Offline restore to a new directory only. No writes to existing data."""
 from pathlib import PurePosixPath
 source=Path(source); destination=Path(destination)
 if destination.exists():raise ValueError('Escolha uma pasta nova, inexistente')
 with zipfile.ZipFile(source) as z:
  names=z.namelist()
  if len(names)>20000 or sum(i.file_size for i in z.infolist())>2_000_000_000:raise ValueError('Backup excede limite de restauração')
  if len({n.casefold() for n in names})!=len(names):raise ValueError('Caminho duplicado')
  for n in names:
   if '\\' in n or any(x in ('','.','..') or ':' in x for x in n.split('/')) or PurePosixPath(n).is_absolute():raise ValueError('Caminho inválido')
  verify_backup(source)
  import shutil
  destination.parent.mkdir(parents=True,exist_ok=True)
  with tempfile.TemporaryDirectory(dir=destination.parent) as t:
   stage=Path(t)/'data';stage.mkdir()
   for n in names:
    if n=='MANIFESTO_SHA256.json':continue
    p=stage/n;p.parent.mkdir(parents=True,exist_ok=True)
    with z.open(n) as r,p.open('xb') as w:shutil.copyfileobj(r,w)
   if destination.exists():raise ValueError('Destino já existe')
   stage.rename(destination)
 return destination
