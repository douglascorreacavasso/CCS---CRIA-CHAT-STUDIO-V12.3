"""Start-existing safety proof using fake Docker runner only."""
import copy,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"PROGRAMA_V1"))
import studio_n8n_existing as E
checks=[]
def ck(ok,label):assert ok,label;checks.append(label)
class Fake:
    def __init__(self):
        self.calls=[]
        self.obj=["a"*64,"/"+E.NAME,E.IMAGE,"sha256:"+"c"*64,"exited",[{"Type":"bind","Source":"/run/desktop/mnt/host/e/POS_CHATBOT_CLIMA/n8n-data","Destination":"/home/node/.n8n","RW":True},{"Type":"bind","Source":"E:/POS_CHATBOT_CLIMA/workflow-chatbot-telegram(2).json","Destination":"/workflow-clima.json","RW":False}],{"5678/tcp":[{"HostIp":"127.0.0.1","HostPort":"5679"}]}]
    def run(self,*args,**kw):
        self.calls.append(args)
        if args==("inspect","--type","container","--format",E.FMT,E.NAME):return json.dumps(self.obj)
        if args==("image","inspect","--format","{{json .RepoDigests}}","sha256:"+"c"*64):return json.dumps([E.IMAGE] if self.obj[2]=="n8nio/n8n:2.27.5" else ["other@sha256:"+"d"*64])
        if args==("start","a"*64):self.obj[4]="running";return "a"*64
        raise AssertionError("Unexpected command")
    def health(self,port):assert port==E.PORT;return self.obj[4]=="running"
    def writes(self):return [x for x in self.calls if x[0] not in ("inspect","image")]
def denied(fn):
    try:fn()
    except ValueError:return True
    return False
def test():
    fake=Fake();source=os.environ["CCS_NEW_API_SOURCE"]
    read=lambda:E.handle("v21_existing_n8n_preflight",{},fake.run,fake.health,source)
    def start(body):return E.handle("v21_existing_n8n_start",body,fake.run,fake.health,source)
    fake.obj[2]="n8nio/n8n:2.27.5"
    base=read()
    ck(base["verified"] and base["safe_to_start"] and not fake.writes(),"New API read-only preflight exact known mounts and loopback port")
    ck(denied(lambda:start({"confirmed":False,"digest":base["digest"]})) and not fake.writes(),"Explicit confirmation required")
    ck(denied(lambda:start({"confirmed":True,"digest":"0"*64})) and not fake.writes(),"Stale digest rejected")
    ck(denied(lambda:start({"confirmed":True,"digest":base["digest"],"name":"other"})) and not fake.writes(),"Arbitrary destination rejected")
    for i,value,label in [
      (0,"b"*64,"ID changed"),(1,"/other","Container name changed"),(2,"other:latest","Image changed"),
      (4,"paused","Invalid state"),(5,[],"Mount missing"),(6,{"5678/tcp":[{"HostIp":"0.0.0.0","HostPort":"5679"}]},"Exposed port")]:
        saved=copy.deepcopy(fake.obj);fake.obj[i]=value
        ck(denied(lambda:start({"confirmed":True,"digest":base["digest"]})) and not fake.writes(),label+" denied before write")
        fake.obj=saved
    saved=copy.deepcopy(fake.obj)
    fake.obj[5][0]["Source"]="E:/Other_project/n8n-data"
    ck(not read()["verified"] and not fake.writes(),"Wrong project data mount rejected")
    fake.obj=saved
    rec=start({"confirmed":True,"digest":base["digest"]})
    ck(rec["started"] and rec["state"]=="running" and rec["health"] and fake.writes()==[("start","a"*64)],"Exactly one allowed start of immutable existing ID; readback healthy")
    a=read();rec=start({"confirmed":True,"digest":a["digest"]})
    ck(not rec["started"] and len(fake.writes())==1,"Running instance no-op")
    ck(not any(x[0] in ("run","create","volume","pull","rm","exec") for x in fake.calls),"No create/pull/volume/overwrite commands")
    print(json.dumps({"passed":len(checks),"checks":checks,"scope":"New API real pinned; fake Docker only"},ensure_ascii=True))
if __name__=="__main__":test()
