"""CCS Node-RED destination: preview then explicitly confirm offline export."""
import hashlib,importlib.util,json,os,re,secrets,shutil,subprocess,sys,threading
from pathlib import Path
import studio_project_newapi as B
import studio_project_n8n as N
from studio_construction import check_flow
ROOT=Path(__file__).resolve().parent.parent
CONVERTER_PIN='539395233fd202613b4baf0cc6046a96cb2948072f02e82aa91524e82c31b515'
ADAPTER_PIN='a653cbe28d903e5a9d82fa772fd925651c3656e5db2ae7af143fa7c0922ac7f9'
OP='ccs.nodered.prepare_draft'
def pinned(path,expected):
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=expected and hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest()!=expected:raise ValueError('Fonte candidata não conferiu.')
    return str(Path(path).resolve())
def builder(project):
    c=project['chat'];config=c.get('n8n_v32')
    if not config or config.get('channel')!='webhook' or any(a.get('kind')!='reply' for a in config.get('actions',{}).values()):raise ValueError('Node-RED R2: somente webhook com respostas terminais. Telegram, clima, GET externo e estados não suportados.')
    current=N.engine(project,config)
    chat={'id':c['id'],'nome':c['nome'],'flow_v10':check_flow(c.get('flow_v10')),'tone_v36':c.get('tone_v36','normal')}
    file=pinned(ROOT/'experimentos/ccs-nodered-r1/convert.js',CONVERTER_PIN)
    node=shutil.which(os.environ.get('CRIA_CHAT_NODE','node'))
    if not node:raise ValueError('Motor Node.js indisponível.')
    r=subprocess.run([node,file,str(ROOT)],input=B.canonical({'chat':chat,'config':current['config'],'workflow':current['workflow']}),capture_output=True,timeout=15)
    if r.returncode or len(r.stdout)>2_000_000:raise ValueError('Fluxo fora do subset Node-RED ou conversão não confirmada.')
    return current['digest'],json.loads(r.stdout)
def handle(action,b,p):
    pid=p['chat']['id'];rev=p['rev']
    if b.get('id')!=pid or type(b.get('rev')) is not int or b.get('rev')!=rev:raise ValueError('Projeto ou revisão divergente.')
    preview=action=='v32_project_nodered_preview'
    expected={'id','rev','target'} if preview else {'id','rev','target','confirmed','selection_digest'}
    if action not in ('v32_project_nodered_preview','v32_project_nodered_export') or set(b)!=expected or b['target']!='node-red' or (not preview and (b['confirmed'] is not True or not isinstance(b['selection_digest'],str) or not re.fullmatch('[0-9a-f]{64}',b['selection_digest']))):raise ValueError('Destino ou confirmação inválida.')
    # Fail explicitly on unsupported subset before starting the isolated New API session.
    source,flow=builder(p)
    api,name=B.load(os.environ.get('CCS_NEW_API_SOURCE',''))
    s=t=None;modname='ccs_nodered_'+secrets.token_hex(8)
    try:
        selected=pinned(os.environ.get('CCS_NEW_API_NODERED_SOURCE',''),ADAPTER_PIN)
        spec=importlib.util.spec_from_file_location(modname,selected);mod=importlib.util.module_from_spec(spec);sys.modules[modname]=mod;spec.loader.exec_module(mod)
        s=mod.session(api,pid,rev,lambda:(source,flow));t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
        ops=B.request(s,'/api/capabilities')['operations']
        if len(ops)!=1 or ops[0]['id']!=OP or ops[0]['mutates'] is not False:raise ValueError('Escopo New API divergente.')
        payload={'project_id':pid,'revision':rev,'expected_digest':'' if preview else b['selection_digest'],'confirmed':not preview}
        job=B.submit(s,payload,operation=OP)
        if job.get('status')!='completed':raise ValueError('New API recusou o digest ou a confirmação; revise novamente.')
        result=job['result'];receipt=mod.receipt(pid,rev,source,flow)
        if any(result.get(k)!=v for k,v in receipt.items()) or (preview and 'flow' in result) or (not preview and (result.get('flow')!=flow or result['selection_digest']!=b['selection_digest'])):raise ValueError('Readback New API divergente.')
        return result
    finally:
        if s and t:B.close(s,t,name)
        else:sys.modules.pop(name,None)
        sys.modules.pop(modname,None)
