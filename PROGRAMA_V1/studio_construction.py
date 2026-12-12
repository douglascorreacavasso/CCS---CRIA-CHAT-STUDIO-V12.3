"""V10: executable, bounded informational flows; no commercial side effects."""
import re, copy, base64, io, zipfile, os, stat, time, hashlib, tempfile
from pathlib import Path, PurePosixPath
from studio_growth import PageParser
from emissor import emitir_site, dados_publicos
from studio_specialization import CAT

def check_flow(flow):
 if not isinstance(flow,dict) or not isinstance(flow.get('nodes'),list) or not 1<=len(flow['nodes'])<=50: raise ValueError('Fluxo deve ter 1 a 50 blocos')
 nodes={}
 for n in flow['nodes']:
  if not isinstance(n,dict) or not isinstance(n.get('id'),str) or not re.fullmatch('[a-z][a-z0-9_]{0,31}',n['id']) or n['id'] in nodes: raise ValueError('ID de bloco inválido ou duplicado')
  if n.get('type') not in ('menu','text','end') or not isinstance(n.get('text'),str) or not 1<=len(n['text'].strip())<=1500:raise ValueError('Bloco inválido')
  opts=n.get('options',[])
  if not isinstance(opts,list) or len(opts)>12 or (n['type']=='end' and opts) or (n['type']!='end' and not opts):raise ValueError('Conexões inválidas')
  for o in opts:
   if not isinstance(o,dict) or not isinstance(o.get('label'),str) or not 1<=len(o['label'].strip())<=100 or not isinstance(o.get('target'),str):raise ValueError('Opção inválida')
  cleaned=[]
  for o in opts:
   item=dict(label=o['label'],target=o['target'])
   for k,vkey in [('set','value'),('when','equals')]:
    if k not in o:continue
    v=o[k]
    if not isinstance(v,dict) or set(v)!={'var',vkey} or not isinstance(v['var'],str) or not re.fullmatch(r'[a-z][a-z0-9_]{0,31}',v['var']) or v['var'] in ('constructor','prototype') or not isinstance(v[vkey],str) or not 1<=len(v[vkey])<=80:raise ValueError('Variável/condição inválida')
    item[k]=dict(v)
   cleaned.append(item)
  if opts and all('when' in o for o in cleaned):raise ValueError('Menu precisa de uma opção incondicional de saída')
  nodes[n['id']]=dict(id=n['id'],type=n['type'],text=n['text'],options=cleaned)
  if 'title18' in n:
   if not isinstance(n['title18'],str) or not 1<=len(n['title18'].strip())<=100:raise ValueError('Título do bloco inválido')
   nodes[n['id']]['title18']=n['title18']
  if 'ref18' in n:
   ref=n['ref18']
   if not isinstance(ref,dict) or ref.get('kind') not in ('produto','faq','horario','endereco','contato','catalogo','humano','suporte','lead','agenda','faqmenu'):raise ValueError('Referência do bloco inválida')
   if ref['kind'] in ('produto','faq'):
    if set(ref)!={'kind','key'} or not isinstance(ref['key'],str) or not 1<=len(ref['key'])<=1000:raise ValueError('Chave do bloco inválida')
   elif set(ref)!={'kind'}:raise ValueError('Referência do bloco inválida')
   nodes[n['id']]['ref18']=dict(ref)
 start=flow.get('start'); seen=set(); active=set()
 if not isinstance(start,str):raise ValueError('Início inválido')
 def visit(i):
  if i not in nodes:raise ValueError('Destino inexistente')
  if i in active:raise ValueError('Ciclo não permitido; use encerramento')
  if i in seen:return
  active.add(i)
  for o in nodes[i]['options']:visit(o['target'])
  active.remove(i);seen.add(i)
 visit(start)
 if seen!=set(nodes):raise ValueError('Blocos inalcançáveis')
 trigger=flow.get('trigger','guia de atendimento')
 if not isinstance(trigger,str) or not 3<=len(trigger.strip())<=100 or trigger.startswith('#'):raise ValueError('Gatilho inválido')
 result=dict(start=start,trigger=trigger.strip(),nodes=list(nodes.values()))
 if flow.get('auto_start') is True:result['auto_start']=True
 return result

def draft(p):
 interview=p.get('specialization',{}).get('entrevista',{}); answers=interview.get('respostas',{}); pairs=[(k,v.strip()) for k,v in answers.items() if v.strip()][:12]
 if not pairs:raise ValueError('Preencha a entrevista antes de gerar o fluxo')
 return check_flow({'start':'inicio','trigger':'guia de atendimento','nodes':[{'id':'inicio','type':'menu','text':'Escolha um assunto:', 'options':[{'label':k,'target':f'q{i}'} for i,(k,v) in enumerate(pairs)]}]+[{'id':f'q{i}','type':'end','text':v,'options':[]} for i,(k,v) in enumerate(pairs)]})

def integrate_zip(chat, encoded, destination):
 """Copy static web assets without executing code or extracting archive paths."""
 if not isinstance(encoded,str) or len(encoded)>1_800_000:raise ValueError('ZIP acima do limite')
 try:raw=base64.b64decode(encoded,validate=True)
 except ValueError:raise ValueError('ZIP inválido')
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  files={};seen=set();infos=z.infolist()
  if len(infos)>300 or sum(i.file_size for i in infos)>15_000_000:raise ValueError('ZIP excede limites')
  for i in infos:
   name=i.filename;parts=name.rstrip('/').split('/');path=PurePosixPath(name)
   if path.is_absolute() or '\\' in name or any(x in ('','.','..') or ':' in x or x.startswith('.') for x in parts) or stat.S_ISLNK(i.external_attr>>16):raise ValueError('Caminho de arquivo inválido')
   if i.is_dir():continue
   if name.casefold() in seen:raise ValueError('Arquivo duplicado')
   seen.add(name.casefold());files[name]=z.read(i)
  if 'index.html' not in files:raise ValueError('Exige index.html na raiz do ZIP estático')
  if any(PurePosixPath(n).suffix.lower() in ('.php','.py','.exe','.sh','.bat','.cmd','.dll','.env','.key','.pem') for n in files):raise ValueError('ZIP contém arquivos não estáticos ou sensíveis')
  name='criachat-'+chat['id']+'.js'
  if name.casefold() in seen:raise ValueError('Chatbot já existente')
  pages=[]
  for n,data in list(files.items()):
   if PurePosixPath(n).suffix.lower() not in ('.html','.htm'):continue
   try:source=data.decode('utf-8-sig')
   except UnicodeDecodeError:raise ValueError('HTML precisa usar UTF-8')
   parser=PageParser();parser.feed(source);parser.close()
   if parser.body!=1 or parser.closed_bodies!=1 or parser.base or any('criachat-' in x for x in parser.scripts):raise ValueError('HTML incompatível: '+n)
   line,col=parser.end;pos=sum(len(x) for x in source.splitlines(keepends=True)[:line-1])+col
   relative='../'*(len(PurePosixPath(n).parts)-1)+name
   files[n]=(source[:pos]+f'<script src="{relative}" defer></script>\n'+source[pos:]).encode();pages.append(n)
  with tempfile.TemporaryDirectory() as t:
   emitir_site(chat,dados_publicos(chat,{}),t);files[name]=(Path(t)/name).read_bytes()
  destination.parent.mkdir(parents=True,exist_ok=True)
  with zipfile.ZipFile(destination,'x',compression=zipfile.ZIP_DEFLATED) as out:
   for n,data in files.items():out.writestr(n,data)
 return {'arquivo':str(destination),'paginas':pages,'arquivos':len(files),'original_sha256':hashlib.sha256(raw).hexdigest(),'aviso':'Cópia estática; scripts originais não executados. Revisar CSP e testar navegador.'}

def handle(s,a,b,p):
 c=p['chat']
 if a=='v10_draft':return draft(p)
 if a=='v10_check':return check_flow(b['flow'])
 if a=='v10_segment_tests':
  sec=p.get('specialization',{}).get('entrevista',{}).get('segmento');return {'segmento':sec,'cenarios':[{'assunto':k,'pergunta':'Quais são as informações sobre '+k+'?','esperado':'Resposta comercial confirmada ou encaminhamento; revisar manualmente'} for k in CAT.get(sec,[])]}
 if a=='v10_site_zip':
  q=p.get('provas') or {}
  if q.get('hash')!=s.digest(p) or not q.get('total') or q['total']!=q['aprovados']:raise ValueError('Execute provas atuais antes da integração')
  try:r=integrate_zip(c,b['conteudo'],s.ROOT/'sites_integrados'/c['id']/('site-'+str(time.time_ns())+'.zip'))
  except (zipfile.BadZipFile,RuntimeError) as exc:raise ValueError('ZIP inválido ou protegido') from exc
  return r
 if a=='v10_save':c['flow_v10']=check_flow(b['flow'])
 elif a=='v10_settings':
  tone=b.get('tone'); enabled=b.get('context')
  if tone not in ('neutro','formal','amigavel','objetivo','consultivo') or type(enabled) is not bool:raise ValueError('Configuração inválida')
  c['tone_v10']=tone;c['context_v10']=enabled
 elif a=='v10_disable':c.pop('flow_v10',None)
 else:raise ValueError('Operação desconhecida')
 c['versao_atual']+=1;p['rev']+=1;p['provas']=None;p['_motivo']=a;s.save(p);return p
