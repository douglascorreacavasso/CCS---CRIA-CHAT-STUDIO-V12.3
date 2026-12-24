"""Saved customer project → n8n candidate. Never reads connector secrets from storage."""
from __future__ import annotations
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
import studio_n8n_connected as N
from studio_construction import check_flow
ROOT=Path(getattr(sys,"_MEIPASS",Path(__file__).resolve().parent))

def engine(project,config,action="compile",message=None,fixture=None):
    c=project["chat"];flow=check_flow(c.get("flow_v10"))
    payload={"chat":{"id":c["id"],"nome":c["nome"],"flow_v10":flow},"config":config,"action":action}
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
    if action=="v32_project_n8n_preview":return current
    if action=="v32_project_n8n_export":
        if b.get("digest")!=current["digest"]:raise ValueError("A revisão do projeto mudou. Recompile e revise antes de exportar.")
        receipt=N.import_bound(current["workflow"],b)
        return {**receipt,"project_id":p["chat"]["id"],"project_revision":p["rev"],"project_digest":current["digest"],"new_api_status":current["new_api_status"],"new_api_operation":current.get("new_api_operation")}
    raise ValueError("Operação desconhecida.")
