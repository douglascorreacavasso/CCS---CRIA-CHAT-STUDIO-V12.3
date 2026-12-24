"""Revision export: an existing client workflow only, never creates credentials or workflows."""
import copy, hashlib, json, uuid
import studio_n8n_connected as N
def graph_digest(row):
    return hashlib.sha256(json.dumps({k:row[k] for k in ("name","nodes","connections","settings")},sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def inspect_bound(compiled,port,key,workflow_id):
    if port!=5679 or not isinstance(workflow_id,str) or not N.ID_RE.fullmatch(workflow_id): raise ValueError("Escolha o workflow no destino dedicado.")
    row=N.api(port,key,"GET","workflows/"+workflow_id)
    if row.get("id")!=workflow_id or row["name"]!=compiled["workflow"]["name"]:raise ValueError("Nome ou identidade divergente do cliente.")
    ts=[n for n in row["nodes"] if n["type"].endswith(".telegramTrigger")]
    refs={n.get("credentials",{}).get("telegramApi",{}).get("id") for n in row["nodes"] if n["type"].endswith((".telegram",".telegramTrigger"))}
    if len(ts)!=1 or len(refs)!=1 or None in refs or not row.get("active"):raise ValueError("Vínculo Telegram ativo único não confirmado.")
    return {"id":workflow_id,"name":row["name"],"node_count":len(row["nodes"]),"trigger_id":ts[0]["id"],"credential_id":next(iter(refs)),"active":True,"graph_digest":graph_digest(row)}
def update_bound(compiled, port, key, workflow_id, credential_id, expected_count, expected_trigger, expected_digest=None):
    if port!=5679 or not N.ID_RE.fullmatch(workflow_id) or not N.ID_RE.fullmatch(credential_id): raise ValueError("Destino dedicado obrigatório.")
    w=compiled["workflow"]
    old=N.api(port,key,"GET","workflows/"+workflow_id)
    if old.get("id")!=workflow_id or len(old["nodes"])!=expected_count or not old.get("active"): raise ValueError("Revisão remota divergente; nenhuma alteração.")
    if expected_digest is not None and (graph_digest(old)!=expected_digest or old["name"]!=w["name"]):raise ValueError("Conteúdo remoto mudou; compile e confira novamente.")
    cred=next((x for x in N.inventory(port,key) if x["id"]==credential_id and x["type"]=="telegramApi"),None)
    if not cred: raise ValueError("Credencial existente não confirmada.")
    byname={x["name"]:x for x in old["nodes"]}
    bound=copy.deepcopy(w)
    groups=N.requirements(bound)
    if set(groups)!={"telegramApi"}: raise ValueError("Conectores inesperados.")
    for node in bound["nodes"]:
        prev=byname.get(node["name"])
        node["id"]=prev["id"] if prev else str(uuid.uuid5(uuid.NAMESPACE_URL,workflow_id+"/"+node["name"]))
        if node["name"] in groups["telegramApi"]:
            node["credentials"]={"telegramApi":{"id":cred["id"],"name":cred["name"]}}
        if prev and "webhookId" in prev:node["webhookId"]=prev["webhookId"]
    tr=[n for n in bound["nodes"] if n["type"].endswith(".telegramTrigger")]
    if len(tr)!=1 or tr[0]["id"]!=expected_trigger or not tr[0].get("webhookId"): raise ValueError("Gatilho original não preservado.")
    body={k:bound[k] for k in ("name","nodes","connections","settings")}
    # Existing workflow update only. No POST /workflows, no new binding.
    N.api(port,key,"PUT","workflows/"+workflow_id,body)
    actual=N.api(port,key,"GET","workflows/"+workflow_id)
    if actual.get("id")!=workflow_id: raise ValueError("ID remoto alterado.")
    expected=copy.deepcopy(bound["nodes"]); nodes=copy.deepcopy(actual["nodes"])
    for n in nodes:
        b=next((x for x in expected if x["name"]==n["name"]),None)
        if b and "webhookId" not in b and n["type"].endswith(".telegram"):n.pop("webhookId",None)
    if nodes!=expected or actual["connections"]!=bound["connections"]: raise ValueError("Revisão escrita, mas leitura divergente; não repetir.")
    return {"id":workflow_id,"nodes":len(nodes),"active":actual.get("active"),"version_id":actual.get("versionId"),"active_version_id":actual.get("activeVersionId"),"same_nodes":True,"same_connections":True,"created":False}
