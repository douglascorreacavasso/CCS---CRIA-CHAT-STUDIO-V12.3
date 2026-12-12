"""Local release qualification: inspect the actual ZIP, no untrusted code executed."""
import copy,hashlib,json,os,subprocess,zipfile
from pathlib import Path
from studio_contract import channel
from studio_intelligence import signature

def sha(data):return hashlib.sha256(data).hexdigest()
def qualify(s,p,b):
 d=b.get('destino');pack=next((x for x in (p.get('pacote') or {}).get('destinos',[]) if x['destino']==d),None)
 if not pack:raise ValueError('Gere primeiro um pacote de teste desse destino')
 formal=p.get('formal_v14') or {};cases=formal.get('cases') or []
 if formal.get('hash')!=s.digest(p) or len(cases)!=50 or formal.get('cases_hash')!=signature(cases) or formal.get('training_hash')!=signature(p['cenarios']):raise ValueError('Execute novamente as 50 provas independentes da configuração atual')
 if p['pacote']['versao']!=p['chat']['versao_atual']:raise ValueError('Pacote desatualizado')
 zpath=Path(pack['zip']);root=(s.ROOT/'exportados_experimentais').resolve()
 if not zpath.resolve().is_relative_to(root):raise ValueError('Pacote fora da pasta autorizada')
 if sha(zpath.read_bytes())!=pack['sha256']:raise ValueError('ZIP modificado depois da exportação')
 with zipfile.ZipFile(zpath) as z:
  prefix=d+'/';manifest=json.loads(z.read(prefix+'MANIFESTO_SHA256.json'));names={x.filename for x in z.infolist() if not x.is_dir()}
  if len(names)!=len([x for x in z.infolist() if not x.is_dir()]) or names!={prefix+x for x in manifest}|{prefix+'MANIFESTO_SHA256.json'}:raise ValueError('Inventário divergente')
  for n,h in manifest.items():
   if sha(z.read(prefix+n))!=h:raise ValueError('Integridade inválida: '+n)
  if any(Path(n).name=='.env' and 'COLE_AQUI' not in z.read(prefix+n).decode(errors='replace') and d!='janela' for n in manifest):raise ValueError('Arquivo .env real no pacote')
  source=(s.BASE/'web/motor.js').read_bytes();cfg=None
  if d in ('site','wordpress'):
   data=z.read(prefix+'criachat-'+p['chat']['id']+'.js').decode();marker='\nwindow.__CRIACHAT_DADOS = ';start=data.index(marker);motor=data[data.index(' */\n')+4:start];
   if motor!=source.decode('utf-8').replace('\r\n','\n').replace('\r','\n'):raise ValueError('Motor incorporado diverge do motor atual')
   cfg,end=json.JSONDecoder().raw_decode(data[start+len(marker):]);
  elif 'motor.js' in manifest and 'dados_chat.json' in manifest:
   if z.read(prefix+'motor.js')!=source:raise ValueError('Motor exportado diverge do motor atual')
   cfg=json.loads(z.read(prefix+'dados_chat.json'))
  else:raise ValueError('Qualificação de traços ainda não disponível para este formato')
 r=subprocess.run([os.environ.get('CRIA_CHAT_NODE','node'),str(s.BASE/'studio/trace15.js')],input=json.dumps({'chat':p['chat'],'exported':cfg,'cases':cases},ensure_ascii=False),text=True,encoding='utf8',capture_output=True,timeout=45,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
 if r.returncode:raise ValueError('Falha na comparação de traços: '+r.stderr[:250])
 result=json.loads(r.stdout);audit=formal.get('auditoria') or {};checks={'provas_48_de_50':formal['passed']>=48,'diferencas_revisadas':formal.get('reviewed_diffs') is True,'caminhos_revisados':formal.get('reviewed_paths') is True,'auditoria_sem_problemas':not audit.get('problemas'),'auditoria_nao_truncada':audit.get('truncado') is False,'limites_planejados':channel(p['chat'],d)['ok'],'tracos_equivalentes':result['equivalentes']==50,'manifesto_integro':True}
 return {'destino':d,'versao':p['chat']['versao_atual'],'zip_sha256':pack['sha256'],'checks':checks,'traces':result,'qualificacao_local':all(checks.values()),'production_ready':False,'scope':'Compara motor e configuração realmente extraídos do ZIP em VM determinística. Não executa interface do widget, transporte, API ou homologação comercial.'}

def revise(s,p,b):
 c=copy.deepcopy(p['chat']);products=b.get('prices',{});hours=b.get('hours');byid={x['id']:x for x in c['dados']['produtos']}
 if not isinstance(products,dict) or not set(products)<=set(byid):raise ValueError('Produto desconhecido')
 for k,v in products.items():
  if type(v) not in (int,float) or not 0<=v<=10000000:raise ValueError('Preço inválido')
  if byid[k].get('tamanhos'):raise ValueError('Produto com variações: use conferência completa')
  byid[k]['preco']=v
 if hours is not None:c['dados']['horarios']=hours
 s.validate(c)
 if c==p['chat']:raise ValueError('Nenhuma alteração')
 from roteiros import apresentacoes_padrao
 c['apresentacoes']=apresentacoes_padrao(c['dados']);c['versao_atual']+=1;p['chat']=c;p['rev']+=1;p['provas']=None;p['_motivo']='Revisão de preços/horários';p.pop('formal_v14',None);s.save(p);return p
