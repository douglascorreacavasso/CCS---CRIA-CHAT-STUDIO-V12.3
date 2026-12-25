"""CCS GET destination selection by local authority; never sends external requests."""
import hashlib,importlib.util,json,os,re,secrets,shutil,subprocess,sys,threading
from pathlib import Path
import studio_project_newapi as B
import studio_project_n8n as N
from studio_construction import check_flow
from studio_nodered_target import pinned,CONVERTER_PIN
ROOT=Path(__file__).resolve().parent.parent
PIN='6c22177b98f0b1bfc3c61f43b3916d917683b6e781334c50e03230aa64745efb'
ADAPTER_PIN='22dcbe875aed022ba726e13bd550a32d78daf7945ef1067afdca0977cdf76adc'
OP='ccs.nodered.prepare_get_draft'
ALIAS=re.compile(r'[a-zA-Z0-9_-]{1,60}\Z')
def config(p):
    cfg=p['chat'].get('n8n_v32') or {}; actions=cfg.get('actions',{})
    if cfg.get('channel')!='webhook' or not isinstance(actions,dict) or any(not isinstance(a,dict) or a.get('kind') not in ('reply','get_json') for a in actions.values()):raise ValueError('GET Node-RED: somente webhook e respostas terminais.')
    gets=[a for a in actions.values() if a['kind']=='get_json']
    if len(gets)!=1 or not isinstance(gets[0].get('url'),str):raise ValueError('GET Node-RED exige exatamente uma consulta GET JSON.')
    return cfg,gets[0]['url']
def profiles(p,source):
    file=os.environ.get('CCS_NODERED_API_PROFILES_FILE')
    if not file:return {}
    try:
        f=Path(file)
        if not f.is_file() or f.stat().st_size>64000:raise ValueError()
        d=json.loads(f.read_text('utf-8'))
        if set(d)!={'version','profiles'} or d['version']!=1 or not isinstance(d['profiles'],list) or len(d['profiles'])>40:raise ValueError()
        pid=p['chat']['id'];rows={};seen=set()
        for row in d['profiles']:
            if not isinstance(row,dict) or set(row)!={'alias','project_id','source'} or not isinstance(row['alias'],str) or not ALIAS.fullmatch(row['alias']) or not isinstance(row['project_id'],str) or not ALIAS.fullmatch(row['project_id']) or not isinstance(row['source'],str) or not re.fullmatch(r'https://[A-Za-z0-9.-]+(?:/[A-Za-z0-9_./~-]*)?',row['source']):raise ValueError()
            key=(row['project_id'],row['alias'])
            if key in seen:raise ValueError()
            seen.add(key)
            if row['project_id']==pid and row['source']==source:rows[row['alias']]=row
        return rows
    except (OSError,ValueError,TypeError,KeyError):raise ValueError('Cadastro local de aliases inválido; nenhuma operação realizada.') from None
def builder(p,cfg):
    current=N.engine(p,cfg);c=p['chat']
    chat={'id':c['id'],'nome':c['nome'],'flow_v10':check_flow(c.get('flow_v10')),'tone_v36':c.get('tone_v36','normal')}
    pinned(ROOT/'experimentos/ccs-nodered-r1/convert.js',CONVERTER_PIN)
    file=pinned(ROOT/'experimentos/ccs-nodered-r3/convert.js',PIN)
    node=shutil.which(os.environ.get('CRIA_CHAT_NODE','node'))
    if not node:raise ValueError('Motor Node.js indisponível.')
    r=subprocess.run([node,file,str(ROOT)],input=B.canonical({'chat':chat,'config':current['config'],'workflow':current['workflow']}),capture_output=True,timeout=15)
    if r.returncode or len(r.stdout)>2_000_000:raise ValueError('Fluxo fora do subset GET R3.')
    return current['digest'],json.loads(r.stdout)
def handle(action,b,p):
    pid=p['chat']['id'];rev=p['rev']
    if b.get('id')!=pid or type(b.get('rev')) is not int or b['rev']!=rev or b.get('target')!='node-red-get':raise ValueError('Projeto, revisão ou destino divergente.')
    cfg,source=config(p);rows=profiles(p,source)
    if action=='v32_project_nodered_get_list':
        if set(b)!={'id','rev','target'}:raise ValueError('Lista recebe somente projeto/revisão/destino.')
        return {'profiles':list(rows.values()),'revision':rev,'target':'node-red-get'}
    preview=action=='v32_project_nodered_get_preview'
    fields={'id','rev','target','alias'} if preview else {'id','rev','target','alias','confirmed','selection_digest'}
    if action not in ('v32_project_nodered_get_preview','v32_project_nodered_get_export') or set(b)!=fields or not isinstance(b['alias'],str) or b['alias'] not in rows or (not preview and (b['confirmed'] is not True or not isinstance(b['selection_digest'],str) or not re.fullmatch('[0-9a-f]{64}',b['selection_digest']))):raise ValueError('Alias autorizado, revisão e confirmação são obrigatórios.')
    profile=rows[b['alias']];source_digest,flow=builder(p,cfg)
    api,name=B.load(os.environ.get('CCS_NEW_API_SOURCE',''));s=t=None;mn='ccs_nodered_get_'+secrets.token_hex(8)
    try:
        path=pinned(os.environ.get('CCS_NEW_API_NODERED_GET_SOURCE',''),ADAPTER_PIN)
        spec=importlib.util.spec_from_file_location(mn,path);mod=importlib.util.module_from_spec(spec);sys.modules[mn]=mod;spec.loader.exec_module(mod)
        s=mod.session(api,pid,rev,profile,lambda:(source_digest,flow));t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
        ops=B.request(s,'/api/capabilities')['operations']
        if len(ops)!=1 or ops[0]['id']!=OP or ops[0]['mutates'] is not False:raise ValueError('Escopo divergente.')
        payload={'project_id':pid,'revision':rev,'api_alias':profile['alias'],'expected_digest':'' if preview else b['selection_digest'],'confirmed':not preview}
        job=B.submit(s,payload,operation=OP)
        if job.get('status')!='completed':raise ValueError('New API recusou alias/digest; revise novamente.')
        r=job['result'];receipt=mod.receipt(pid,rev,profile,source_digest,flow)
        if any(r.get(k)!=v for k,v in receipt.items()) or (preview and 'flow' in r) or (not preview and (r.get('flow')!=flow or r['selection_digest']!=b['selection_digest'])):raise ValueError('Readback divergente.')
        return r
    finally:
        if s and t:B.close(s,t,name)
        else:sys.modules.pop(name,None)
        sys.modules.pop(mn,None)
