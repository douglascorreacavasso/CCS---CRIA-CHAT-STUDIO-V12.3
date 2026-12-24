"""Pure test of bounded local session controls, synthetic state only."""
import copy,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/"PROGRAMA_V1"))
import studio_state_machine as M
p={"rev":3,"chat":{"id":"fixture-child","flow_v10":{"start":"inicio","trigger":"ajuda local","nodes":[{"id":"inicio","type":"menu","text":"Escolha","options":[{"label":"Fim","target":"fim"}]},{"id":"fim","type":"end","text":"Até logo","options":[]}]}}}
def denied(fn):
    try:fn()
    except ValueError:return True
    return False
a=M.begin(p);k=a["session_id"]
assert denied(lambda:M.step(p,k,None))
assert denied(lambda:M.step(p,k,"x"*101))
assert denied(lambda:M.step(p,"bad","Fim"))
M.SESSIONS[k]["expires"]=time.monotonic()-1
assert denied(lambda:M.step(p,k,"Fim")) and k not in M.SESSIONS
M.MAX_SESSIONS=1
b=M.begin(p)
assert denied(lambda:M.begin(p))
M.SESSIONS[b["session_id"]]["turn"]=M.MAX_TURNS
assert denied(lambda:M.step(p,b["session_id"],"Fim"))
print("6/6 state TTL, quota, turn limit and invalid input controls")
