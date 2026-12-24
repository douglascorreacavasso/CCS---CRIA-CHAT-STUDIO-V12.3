"""Bounded multi-turn state-machine preflight for saved CCS flow.
Persistent, authenticated local CCS preflight. n8n multi-turn publication remains separately gated.
"""
from __future__ import annotations
import hashlib,json,re,secrets,threading,time,unicodedata,sqlite3,os
from pathlib import Path
from contextlib import contextmanager
from studio_construction import check_flow
TTL=20*60
MAX_SESSIONS=128
MAX_TURNS=50
LOCK=threading.RLock()
ROOT_OVERRIDE=None
def db_path():
    return Path(ROOT_OVERRIDE or os.environ.get("CRIA_CHAT_DATA",Path(__file__).resolve().parent/"dados_studio"))/"sessions_v35"/"state.sqlite3"
@contextmanager
def transaction():
    p=db_path();p.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    new_file=not p.exists()
    c=sqlite3.connect(p,timeout=5,isolation_level=None)
    if new_file and os.name!="nt":os.chmod(p,0o600)
    try:
        c.execute("PRAGMA busy_timeout=5000")
        c.execute("BEGIN IMMEDIATE")
        version=c.execute("PRAGMA user_version").fetchone()[0]
        if version not in (0,1):raise ValueError("Versão de banco de sessões desconhecida; nenhum dado removido.")
        c.execute("CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY, project TEXT NOT NULL, revision INTEGER NOT NULL, digest TEXT NOT NULL, state TEXT NOT NULL, expires REAL NOT NULL)")
        if version==0:c.execute("PRAGMA user_version=1")
        c.execute("DELETE FROM sessions WHERE expires<=?",(time.time(),))
        yield c
        c.execute("COMMIT")
    except BaseException:
        if c.in_transaction:c.execute("ROLLBACK")
        raise
    finally:c.close()
def token_hash(ident):return hashlib.sha256(ident.encode("ascii")).hexdigest()
def find(c,ir,ident):
    row=c.execute("SELECT state FROM sessions WHERE token_hash=? AND project=? AND revision=? AND digest=?",(token_hash(ident),ir["project_id"],ir["revision"],ir["digest"])).fetchone()
    if not row:raise ValueError("Sessão não pertence a este projeto/revisão ou expirou.")
    return json.loads(row[0])
def validate_id(ident):
    if not isinstance(ident,str) or not re.fullmatch("[a-f0-9]{32}",ident):raise ValueError("Sessão inválida.")
def persist(c,ident,state):
    c.execute("UPDATE sessions SET state=? WHERE token_hash=?",(canonical(state).decode(),token_hash(ident)))

def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def norm(text):return " ".join("".join(c for c in unicodedata.normalize("NFD",text.casefold()) if not unicodedata.combining(c)).split())
def compile(p):
    flow=check_flow(p["chat"].get("flow_v10"));nodes={n["id"]:n for n in flow["nodes"]}
    for n in nodes.values():
        if n.get("ref18"):raise ValueError("Referências de dados exigem resolução explícita aprovada antes do preflight multi-turn.")
        labels=[norm(o["label"]) for o in n["options"]]
        if len(labels)!=len(set(labels)):raise ValueError("Opções equivalentes em conflito no mesmo bloco.")
    return {"project_id":p["chat"]["id"],"revision":p["rev"],"start":flow["start"],"nodes":nodes,"digest":hashlib.sha256(canonical({"revision":p["rev"],"flow":flow,"project":p["chat"]["id"]})).hexdigest(),"publication_supported":False,"limits":{"max_turns":MAX_TURNS,"ttl_seconds":TTL},"session_store":"CCS local SQLite persistent, token hashed, revision scoped; not n8n"}
def view(ir,state,ident,error=None):
    node=ir["nodes"][state["node"]]
    opts=[o for o in node["options"] if not o.get("when") or state["vars"].get(o["when"]["var"])==o["when"]["equals"]]
    return {"project_id":ir["project_id"],"revision":ir["revision"],"session_id":ident,"digest":ir["digest"],"node":state["node"],"text":node["text"],"options":[{"number":i+1,"label":o["label"]} for i,o in enumerate(opts)],"ended":node["type"]=="end","turn":state["turn"],"error":error,"publication_supported":False}
def begin(p):
    ir=compile(p);now=time.time()
    with LOCK,transaction() as c:
        if c.execute("SELECT count(*) from sessions").fetchone()[0]>=MAX_SESSIONS:raise ValueError("Limite de sessões de homologação; aguarde expiração.")
        ident=secrets.token_hex(16)
        state={"project":ir["project_id"],"revision":ir["revision"],"digest":ir["digest"],"node":ir["start"],"vars":{},"turn":0,"expires":now+TTL}
        c.execute("INSERT INTO sessions VALUES(?,?,?,?,?,?)",(token_hash(ident),ir["project_id"],ir["revision"],ir["digest"],canonical(state).decode(),now+TTL))
        return view(ir,state,ident)
def resume(p,ident):
    validate_id(ident);ir=compile(p)
    with LOCK,transaction() as c:return view(ir,find(c,ir,ident),ident)
def step(p,ident,message):
    validate_id(ident)
    if not isinstance(message,str) or len(message)>100:raise ValueError("Entrada de teste inválida.")
    ir=compile(p)
    with LOCK,transaction() as c:
        state=find(c,ir,ident)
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
        state["node"]=selected["target"];state["turn"]+=1;persist(c,ident,state)
        return view(ir,state,ident)
def handle(a,b,p):
    if a=="v35_state_manifest":return compile(p)
    if a=="v35_state_begin":return begin(p)
    if a=="v35_state_resume":return resume(p,b.get("session_id"))
    if a=="v35_state_step":return step(p,b.get("session_id"),b.get("message"))
    raise ValueError("Operação desconhecida.")
