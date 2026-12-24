"""Project destination selector for the local CCS studio. Profile config is local and nonsecret.
Credentials are per request and are not stored; no remote deployment from this module."""
from __future__ import annotations
import hashlib,json,os,re,sys
from pathlib import Path
import studio_n8n_targets as bridge
ID=re.compile(r"[A-Za-z0-9_-]{1,80}\Z")
HEX=re.compile(r"[a-f0-9]{64}\Z")
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def source_paths():
    api=os.environ.get("CCS_NEW_API_SOURCE","")
    target=os.environ.get("CCS_NEW_API_TARGET_SOURCE","") or (str(Path(api).parent/"ccs_n8n_target.py") if api else "")
    if not api or not target:raise ValueError("Fontes candidatas New API não configuradas.")
    return api,target
def registered(project_id):
    file=os.environ.get("CCS_N8N_TARGET_PROFILES_FILE")
    if not file:return {}
    try:
        f=Path(file)
        if not f.is_file() or f.stat().st_size>128_000:raise ValueError()
        doc=json.loads(f.read_text(encoding="utf-8"))
        if set(doc)!={"version","profiles"} or doc["version"]!=1 or not isinstance(doc["profiles"],list) or len(doc["profiles"])>40:raise ValueError()
        result={}
        api,target=source_paths()
        mod,name=bridge.load(target)
        try:
            for row in doc["profiles"]:
                if not isinstance(row,dict) or set(row)!={"alias","label","target"} or not isinstance(row["alias"],str) or not ID.fullmatch(row["alias"]) or not isinstance(row["label"],str) or not 1<=len(row["label"])<=100 or not isinstance(row["target"],dict):raise ValueError()
                p=mod.Profile(**row["target"])
                if p.id!=project_id:continue
                if row["alias"] in result:raise ValueError()
                result[row["alias"]]=row
        finally:sys.modules.pop(name,None)
        return result
    except (OSError,KeyError,AttributeError,TypeError,ValueError):
        raise ValueError("Cadastro local de destinos inválido ou fonte não pinada; nenhuma conexão realizada.") from None
def public_profile(row):
    return {"alias":row["alias"],"label":row["label"],"runtime":row["target"]["runtime"],"endpoint":row["target"]["base"]}
def bind_receipt(project,row,proof):
    # Outer fingerprint binds profile identity, endpoint/anchor and project revision.
    # No key, no private path or anchor details returned to browser.
    base={"profile":public_profile(row),"project_id":project["chat"]["id"],"revision":project["rev"],"target_proof":proof}
    return {**base,"selection_digest":digest({"project_id":base["project_id"],"revision":base["revision"],"profile_fingerprint":digest(row),"target_digest":proof["digest"]})}
def handle(action,b,p,compiler):
    pid=p["chat"]["id"];rev=p["rev"]
    if not isinstance(b,dict) or b.get("id")!=pid or type(b.get("rev")) is not int or b["rev"]!=rev:raise ValueError("Projeto ou revisão divergente.")
    rows=registered(pid)
    if action=="v32_project_n8n_target_list":
        if set(b)!={"id","rev"}:raise ValueError("Lista recebe somente projeto/revisão.")
        return {"profiles":[public_profile(x) for x in rows.values()],"revision":rev,"configured":bool(rows)}
    op=action.removeprefix("v32_project_n8n_target_")
    fields={"id","rev","alias","key","confirmed"}
    if op in ("start","export"):fields.add("selection_digest")
    if op not in ("probe","start","export") or set(b)!=fields or b.get("confirmed") is not True or not isinstance(b.get("alias"),str) or b["alias"] not in rows or not isinstance(b.get("key"),str) or not 1<=len(b["key"])<=4096 or any(ord(c)<33 or ord(c)>126 for c in b["key"]):raise ValueError("Selecione destino existente e confirme esta conexão; informe chave somente para esta operação.")
    row=rows[b["alias"]];api,target=source_paths();key=b["key"]
    def call(verb,body):
        # Actual New API LocalServer; secrets not part of job inputs.
        return bridge.handle(verb,body,p,compiler,api,target,row["target"],key)
    base={"id":pid,"revision":rev}
    proof=call("probe",base)
    receipt=bind_receipt(p,row,proof)
    if op=="probe":return receipt
    if not isinstance(b["selection_digest"],str) or not HEX.fullmatch(b["selection_digest"]) or b["selection_digest"]!=receipt["selection_digest"]:raise ValueError("Destino, estado ou revisão mudou; verifique novamente.")
    if op=="start" and proof["action"]!="start_existing":raise ValueError("Somente início de destino existente verificado está disponível.")
    if op=="export" and proof["connection_verified"] is not True:raise ValueError("Conexão e identidade da instância não confirmadas.")
    result=call(op,{**base,"confirmed":True,"expected_digest":proof["digest"]})
    return {"selection":receipt,"result":result,"ready_for_telegram":False}
