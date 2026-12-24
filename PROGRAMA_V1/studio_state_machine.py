"""Bounded multi-turn state-machine preflight for saved CCS flow.
No n8n publication: persistent authenticated session store is not homologated.
"""
from __future__ import annotations
import hashlib,json,re,secrets,threading,time,unicodedata
from studio_construction import check_flow
TTL=20*60
MAX_SESSIONS=128
MAX_TURNS=50
SESSIONS={}
LOCK=threading.Lock()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def norm(text):return " ".join("".join(c for c in unicodedata.normalize("NFD",text.casefold()) if not unicodedata.combining(c)).split())
def compile(p):
    flow=check_flow(p["chat"].get("flow_v10"));nodes={n["id"]:n for n in flow["nodes"]}
    for n in nodes.values():
        if n.get("ref18"):raise ValueError("Referências de dados exigem resolução explícita aprovada antes do preflight multi-turn.")
        labels=[norm(o["label"]) for o in n["options"]]
        if len(labels)!=len(set(labels)):raise ValueError("Opções equivalentes em conflito no mesmo bloco.")
    return {"project_id":p["chat"]["id"],"revision":p["rev"],"start":flow["start"],"nodes":nodes,"digest":hashlib.sha256(canonical({"revision":p["rev"],"flow":flow,"project":p["chat"]["id"]})).hexdigest(),"publication_supported":False,"limits":{"max_turns":MAX_TURNS,"ttl_seconds":TTL},"session_store":"CCS temporary local test only"}
def view(ir,state,ident,error=None):
    node=ir["nodes"][state["node"]]
    opts=[o for o in node["options"] if not o.get("when") or state["vars"].get(o["when"]["var"])==o["when"]["equals"]]
    return {"project_id":ir["project_id"],"revision":ir["revision"],"session_id":ident,"digest":ir["digest"],"node":state["node"],"text":node["text"],"options":[{"number":i+1,"label":o["label"]} for i,o in enumerate(opts)],"ended":node["type"]=="end","turn":state["turn"],"error":error,"publication_supported":False}
def purge(now):
    for k in list(SESSIONS):
        if SESSIONS[k]["expires"]<=now:del SESSIONS[k]
def begin(p):
    ir=compile(p);now=time.monotonic()
    with LOCK:
        purge(now)
        if len(SESSIONS)>=MAX_SESSIONS:raise ValueError("Limite de sessões de homologação; aguarde expiração.")
        ident=secrets.token_hex(16)
        state={"project":ir["project_id"],"revision":ir["revision"],"digest":ir["digest"],"node":ir["start"],"vars":{},"turn":0,"expires":now+TTL}
        SESSIONS[ident]=state
        return view(ir,state,ident)
def step(p,ident,message):
    if not isinstance(ident,str) or not re.fullmatch("[a-f0-9]{32}",ident) or not isinstance(message,str) or len(message)>100:raise ValueError("Entrada de teste inválida.")
    ir=compile(p);now=time.monotonic()
    with LOCK:
        purge(now);state=SESSIONS.get(ident)
        if not state or state["project"]!=ir["project_id"] or state["revision"]!=ir["revision"] or state["digest"]!=ir["digest"]:raise ValueError("Sessão não pertence a este projeto/revisão ou expirou.")
        node=ir["nodes"][state["node"]]
        if node["type"]=="end":return view(ir,state,ident,"Conversa encerrada; inicie nova sessão.")
        if state["turn"]>=MAX_TURNS:raise ValueError("Limite de turnos atingido.")
        opts=[o for o in node["options"] if not o.get("when") or state["vars"].get(o["when"]["var"])==o["when"]["equals"]]
        key=norm(message);selected=None
        if re.fullmatch("[1-9][0-9]?",key) and int(key)<=len(opts):selected=opts[int(key)-1]
        else:selected=next((o for o in opts if norm(o["label"])==key),None)
        if selected is None:return view(ir,state,ident,"Escolha uma opção disponível.")
        assignment=selected.get("set")
        if assignment:
            if assignment["var"] not in state["vars"] and len(state["vars"])>=32:raise ValueError("Limite de variáveis atingido.")
            state["vars"][assignment["var"]]=assignment["value"]
        state["node"]=selected["target"];state["turn"]+=1
        return view(ir,state,ident)
def handle(a,b,p):
    if a=="v35_state_manifest":return compile(p)
    if a=="v35_state_begin":return begin(p)
    if a=="v35_state_step":return step(p,b.get("session_id"),b.get("message"))
    raise ValueError("Operação desconhecida.")
