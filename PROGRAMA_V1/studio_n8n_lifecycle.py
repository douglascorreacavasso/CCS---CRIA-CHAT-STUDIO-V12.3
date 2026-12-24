"""CCS R38 project adapter for the pinned candidate New API lifecycle."""
from __future__ import annotations
import hashlib,importlib.util,os,re,secrets,sys,threading,time
from pathlib import Path
import studio_project_newapi as B

PIN="361aaa4fbfc8892ee06f29ce4abaeac1249f4880"
PROJECT="clima-br-telegram"
PROBE="ccs.n8n.lifecycle.preflight"
APPLY="ccs.n8n.lifecycle.apply"

def load(path):
    path=Path(path).resolve()
    raw=path.read_bytes()
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=PIN:
        raise ValueError("Módulo Docker New API diverge do candidato aprovado.")
    name="ccs_n8n_lifecycle_"+secrets.token_hex(8)
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module
    try:spec.loader.exec_module(module)
    except BaseException:sys.modules.pop(name,None);raise
    return module,name

def handle(action,body,api_source=None,lifecycle_source=None,driver=None):
    if not isinstance(body,dict) or body.get("id")!=PROJECT:
        raise ValueError("Candidato de destino vinculado somente ao projeto Clima BR - Telegram.")
    if action=="v21_lifecycle_preflight" and set(body)=={"id"}:
        op=PROBE;payload={}
    elif action=="v21_lifecycle_apply" and set(body)=={"id","confirmed","digest","action"} and body.get("confirmed") is True and body.get("action") in ("open_desktop","start_existing","create_and_start") and isinstance(body.get("digest"),str) and re.fullmatch("[0-9a-f]{64}",body["digest"]):
        op=APPLY;payload={k:body[k] for k in ("confirmed","digest","action")}
    else:raise ValueError("Inspecione, confirme e use apenas a ação apresentada.")
    api_source=api_source or os.environ.get("CCS_NEW_API_SOURCE")
    if not api_source:raise ValueError("Configure a fonte pinada New API.")
    lifecycle_source=lifecycle_source or os.environ.get("CCS_NEW_API_LIFECYCLE_SOURCE") or str(Path(api_source).parent/"ccs_n8n_lifecycle.py")
    try:module,name=load(lifecycle_source)
    except (OSError,ValueError):raise ValueError("Módulo candidato Docker New API ausente ou divergente; nenhuma ação executada.") from None
    api=None;api_name=None;server=None;t=None
    try:
        api,api_name=B.load(api_source)
        server=module.session(api,driver,op)
        t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
        caps=B.request(server,"/api/capabilities")["operations"]
        if len(caps)!=1 or caps[0]["id"]!=op or caps[0]["mutates"]!=(op==APPLY):raise ValueError("Escopo New API divergente.")
        job=B.request(server,"/api/jobs",{"operation":op,"input":payload})
        if not re.fullmatch("[a-f0-9]{24}",job.get("id","")):raise ValueError("Recibo New API inválido.")
        for _ in range(600):
            result=B.request(server,"/api/jobs/"+job["id"])
            if result.get("status") not in ("queued","running"):break
            time.sleep(.1)
        if result.get("status")!="completed":raise ValueError("Operação New API não confirmada. Refaça a inspeção, não repita às cegas.")
        r=result["result"]
        proof=r if op==PROBE else r["readback"]
        if proof.get("profile")!=PROJECT or proof.get("digest")!=module.digest({k:v for k,v in proof.items() if k!="digest"}) or proof.get("ready_for_telegram") is not False:raise ValueError("Recibo de destino divergente.")
        if op==APPLY and r.get("before_digest")!=payload["digest"]:raise ValueError("Recibo de operação divergente.")
        return {**r,"new_api_status":"completed","operation":op,"new_api_source_blob":PIN}
    finally:
        if server is not None and t is not None:B.close(server,t,api_name)
        elif api_name:sys.modules.pop(api_name,None)
        sys.modules.pop(name,None)
