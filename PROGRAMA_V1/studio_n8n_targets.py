"""CCS per-project candidate adapter, using a pinned New API module.
Host must supply approved profile and key privately; never accept those in UI body.
No automatic network deployment; the resulting bundle is for the existing reviewed importer.
"""
from __future__ import annotations
import hashlib,importlib.util,re,secrets,sys,threading
from pathlib import Path
import studio_project_newapi as B
PIN="28e23765d31e3c06181e5c98a7090bfad7635f41"
OPS={"probe":"ccs.n8n.target.probe","start":"ccs.n8n.target.start_existing","export":"ccs.n8n.target.prepare_export"}
def load(path):
    path=Path(path).resolve();raw=path.read_bytes()
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=PIN:raise ValueError("Fonte candidata New API divergente.")
    name="ccs_target_"+secrets.token_hex(8);spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);sys.modules[name]=module
    try:spec.loader.exec_module(module)
    except BaseException:sys.modules.pop(name,None);raise
    return module,name
def handle(action,body,project,compiler,api_source,target_source,approved_profile,key,transport_factory=None,podman_factory=None):
    pid=project["chat"]["id"];revision=project["rev"]
    if action not in OPS or not isinstance(body,dict) or body.get("id")!=pid or body.get("revision")!=revision or approved_profile.get("id")!=pid:raise ValueError("Projeto/perfil/revisão divergentes.")
    if action=="probe":
        if set(body)!={"id","revision"}:raise ValueError("Parâmetros de inspeção inválidos.")
        payload={}
    else:
        if set(body)!={"id","revision","confirmed","expected_digest"} or body["confirmed"] is not True or not re.fullmatch("[0-9a-f]{64}",body["expected_digest"]):raise ValueError("Confirme a ação exibida.")
        payload={k:body[k] for k in ("confirmed","expected_digest")}
    module,name=load(target_source);api_name=None;s=None;t=None
    try:
        api,api_name=B.load(api_source);p=module.Profile(**approved_profile)
        workflow=None
        if action=="export":
            compiled=compiler()
            if compiled["revision"]!=revision or hashlib.sha256(B.canonical({"revision":revision,"workflow":compiled["workflow"],"config":compiled["config"]})).hexdigest()!=compiled["digest"]:raise ValueError("Compilação salva divergiu.")
            workflow=compiled["workflow"]
        s=module.session(api,p,key,workflow,pid,revision,OPS[action],transport_factory(p) if transport_factory else None,podman_factory(p) if podman_factory else None)
        t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
        cap=B.request(s,"/api/capabilities")["operations"]
        if len(cap)!=1 or cap[0]["id"]!=OPS[action] or cap[0]["mutates"]!=(action=="start"):raise ValueError("Escopo divergente.")
        j=B.submit(s,payload,operation=OPS[action])
        if j["status"]!="completed":raise ValueError("New API não confirmou a operação.")
        result=j["result"];proof=result["connection"] if action=="export" else result["readback"] if action=="start" else result
        if proof["profile"]!=pid or proof["digest"]!=module.digest({k:v for k,v in proof.items() if k!="digest"}) or proof["ready_for_telegram"] is not False:raise ValueError("Recibo de destino divergente.")
        if action=="export" and (result["project_id"]!=pid or result["revision"]!=revision or result["deployment"]!="not_sent" or result["workflow_sha256"]!=module.digest(workflow) or result["workflow"]!=workflow):raise ValueError("Pacote de exportação divergente.")
        return {**result,"new_api_status":"completed","source_blob":PIN}
    finally:
        if s is not None and t is not None:B.close(s,t,api_name)
        elif api_name:sys.modules.pop(api_name,None)
        sys.modules.pop(name,None)
