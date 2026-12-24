"""Pinned New API generic contract: no real n8n, credentials or external calls."""
import json,os,sys,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"PROGRAMA_V1"))
import studio_project_newapi as B
import studio_project_n8n as P
source=os.environ["CCS_NEW_API_SOURCE"]
checks=[]
def ck(x,label):
    assert x,label
    checks.append(label)
def block(fn):
    try:fn()
    except (ValueError,urllib.error.HTTPError):return True
    return False
def read(name):return json.loads((Path(__file__).parent/name).read_text(encoding="utf-8"))
graphs=[]
for name in ("clima-br-telegram.json","catalogo-webhook.json"):
    p=read(name);compiler=lambda:P.engine(p,p["chat"]["n8n_v32"])
    native=compiler();result=B.compile(source,p,compiler)
    ck(result["new_api_operation"]==B.OP and result["new_api_status"]=="completed" and result["digest"]==native["digest"] and result["workflow"]==native["workflow"],"Pinned New API reconstructs "+name)
    ck(not result["workflow"]["active"] and all("credentials" not in n for n in result["workflow"]["nodes"]),"Inactive, no credential material "+name)
    graphs.append(result["workflow"])
    server,thread,mod=B.session(source,p,compiler)
    try:
        body={"project_id":p["chat"]["id"],"revision":p["rev"],"expected_digest":native["digest"]}
        ck(B.submit(server,body)["status"]=="completed","Expected digest accepted")
        ck(B.submit(server,{**body,"expected_digest":"0"*64})["status"]=="failed","Divergent digest denied")
        ck(B.submit(server,{**body,"revision":p["rev"]+1})["status"]=="failed","Other revision denied")
        ck(B.submit(server,{**body,"project_id":"another-client"})["status"]=="failed","Other project denied")
        ck(block(lambda:B.submit(server,{**body,"credentials":{"token":"synthetic"}})),"Credential payload rejected by closed schema")
        ck(block(lambda:B.submit(server,{**body,"url":"https://example.invalid"})),"URL override rejected by closed schema")
        ck(block(lambda:B.submit(server,body,"ccs.project.publish")),"Unregistered operation rejected")
    finally:B.close(server,thread,mod)
ck(graphs[0]!=graphs[1],"Distinct saved projects yield distinct graphs")
# Unapproved API destinations are independently rejected by the trusted CCS compiler.
p=read("catalogo-webhook.json");conf=p["chat"]["n8n_v32"]
for action in conf["actions"].values():
    if action["kind"]=="get_json":action["url"]="http://127.0.0.1:5678/api/v1/credentials"
ck(block(lambda:B.compile(source,p,lambda:P.engine(p,conf))),"Unsafe destination denied by trusted compiler")
print(json.dumps({"passed":len(checks),"checks":checks,"scope":"Actual pinned New API operation + existing CCS compiler, no n8n/provider calls"},ensure_ascii=True))
