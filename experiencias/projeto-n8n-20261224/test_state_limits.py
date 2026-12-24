"""Pure test of bounded local session controls, synthetic state only."""
import copy,sys,time,tempfile,sqlite3,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/"PROGRAMA_V1"))
import studio_state_machine as M
p={"rev":3,"chat":{"id":"fixture-child","flow_v10":{"start":"inicio","trigger":"ajuda local","nodes":[{"id":"inicio","type":"menu","text":"Escolha","options":[{"label":"Fim","target":"fim"}]},{"id":"fim","type":"end","text":"Até logo","options":[]}]}}}
def denied(fn):
    try:fn()
    except ValueError:return True
    return False
tmp=tempfile.TemporaryDirectory(); M.ROOT_OVERRIDE=Path(tmp.name)
a=M.begin(p);k=a["session_id"]
assert denied(lambda:M.step(p,k,None))
assert denied(lambda:M.step(p,k,"x"*101))
assert denied(lambda:M.step(p,"bad","Fim"))
with sqlite3.connect(M.db_path()) as c:c.execute("UPDATE sessions SET expires=? WHERE token_hash=?",(time.time()-1,M.token_hash(k)))
assert denied(lambda:M.step(p,k,"Fim"))
M.MAX_SESSIONS=1
b=M.begin(p)
assert denied(lambda:M.begin(p))
with sqlite3.connect(M.db_path()) as c:
    row=c.execute("SELECT state FROM sessions WHERE token_hash=?",(M.token_hash(b["session_id"]),)).fetchone();state=json.loads(row[0]);state["turn"]=M.MAX_TURNS;c.execute("UPDATE sessions SET state=? WHERE token_hash=?",(json.dumps(state),M.token_hash(b["session_id"])))
assert denied(lambda:M.step(p,b["session_id"],"Fim"))
print("6/6 state TTL, quota, turn limit and invalid input controls")
