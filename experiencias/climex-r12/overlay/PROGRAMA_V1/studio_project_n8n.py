"""Saved customer project → n8n candidate. Never reads connector secrets from storage."""
from __future__ import annotations
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
import studio_n8n_connected as N
import studio_provenance
from studio_construction import check_flow
ROOT=Path(getattr(sys,"_MEIPASS",Path(__file__).resolve().parent))

def engine(project,config,action="compile",message=None,fixture=None):
    c=project["chat"];flow=check_flow(c.get("flow_v10"))
    payload={"chat":{"id":c["id"],"nome":c["nome"],"flow_v10":flow,"tone_v36":c.get("tone_v36","normal")},"config":config,"action":action}
    if action=="simulate":
        if not isinstance(message,str) or len(message)>500 or not isinstance(fixture,dict):raise ValueError("Entrada de simulação inválida.")
        payload.update(message=message,fixture=fixture)
    code="""const P=require(process.argv[1]),fs=require('fs');
try{const p=JSON.parse(fs.readFileSync(0,'utf8'));const r=p.action==='simulate'?P.simulate(p.chat,p.config,p.message,p.fixture):P.compile(p.chat,p.config);process.stdout.write(JSON.stringify(r))}catch(e){process.stderr.write(String(e.message));process.exit(2)}"""
    node=shutil.which(os.environ.get("CRIA_CHAT_NODE","node"))
    if not node:raise ValueError("Motor Node.js indisponível.")
    try:r=subprocess.run([node,"-e",code,str(ROOT/"studio/project_n8n_core.js")],input=json.dumps(payload,ensure_ascii=False,allow_nan=False).encode(),capture_output=True,timeout=15,shell=False,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    except (OSError,subprocess.TimeoutExpired):raise ValueError("Motor do projeto não confirmou a compilação.")
    if r.returncode:raise ValueError("Fluxo incompatível: "+r.stderr.decode("utf-8","replace")[:350])
    result=json.loads(r.stdout)
    if action=="simulate":return result
    result["requirements"]=N.requirements(result["workflow"])
    result["digest"]=hashlib.sha256(json.dumps({"revision":project["rev"],"workflow":result["workflow"],"config":result["config"]},sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
    result["revision"]=project["rev"]
    result["provenance"]={"project_id":c["id"],"revision":project["rev"],"flow_sha256":hashlib.sha256(json.dumps(flow,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest(),"source_text_exported":False,"scope":"explicit saved flow and connector configuration only","tone":c.get("tone_v36","normal")}
    return result

def handle(s,action,b,p):
    if action=="v32_project_n8n_save":
        result=engine(p,b.get("config"));p["chat"]["n8n_v32"]=result["config"]
        p["chat"]["versao_atual"]+=1;p["rev"]+=1;p["provas"]=None;p["_motivo"]="Conectores n8n do projeto";s.save(p);return p
    config=p["chat"].get("n8n_v32")
    if not config:raise ValueError("Configure e salve os conectores deste projeto primeiro.")
    if action=="v32_project_n8n_simulate":return engine(p,config,"simulate",b.get("message"),b.get("fixture",{}))
    source=os.environ.get('CCS_NEW_API_SOURCE')
    if source:
        import studio_project_newapi as bridge
        current=bridge.compile(source,p,lambda:engine(p,config),b.get('digest','') if action=='v32_project_n8n_export' else '')
    else:
        current=engine(p,config);current['new_api_status']='not_configured'
    if action=="v32_project_n8n_preview":
        current["source_provenance"]=studio_provenance.review(p);return current
    if action in ("v32_project_n8n_existing_inspect","v32_project_n8n_existing_update"):
        import studio_project_update as update
        if b.get("digest")!=current["digest"] or current.get("new_api_status")!="completed":raise ValueError("Recompile pela New API e confira a revisão.")
        port,key,wid=b.get("port"),b.get("key"),b.get("workflow_id")
        remote=update.inspect_bound(current,port,key,wid)
        if action.endswith("_inspect"):return remote
        if b.get("confirmed") is not True or b.get("remote_digest")!=remote["graph_digest"]:raise ValueError("Confirme o estado do workflow existente antes de atualizar.")
        return {**update.update_bound(current,port,key,wid,remote["credential_id"],remote["node_count"],remote["trigger_id"],remote["graph_digest"]),"project_revision":current["revision"],"project_digest":current["digest"]}
    if action=="v32_project_n8n_export":
        if b.get("digest")!=current["digest"]:raise ValueError("A revisão do projeto mudou. Recompile e revise antes de exportar.")
        provenance=studio_provenance.review(p)
        verify=None
        verify_source=os.environ.get("CCS_NEW_API_N8N_SOURCE")
        if verify_source:
            if not source or b.get("port")!=5679 or b.get("confirmed") is not True:raise ValueError("A verificação New API exige o destino dedicado e confirmação explícita.")
            import studio_n8n_existing as existing
            verify=bridge.verifier(source,verify_source,b.get("key"),existing.preflight)
        try:receipt=N.import_bound(current["workflow"],b,verify=verify)
        finally:
            if verify:verify.close()
        receipt["source_provenance_sha256"]=provenance["selection_sha256"]
        return {**receipt,"project_id":p["chat"]["id"],"project_revision":p["rev"],"project_digest":current["digest"],"new_api_status":current["new_api_status"],"new_api_operation":current.get("new_api_operation")}
    raise ValueError("Operação desconhecida.")
