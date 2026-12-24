"""Actual studio_server HTTP and Chromium test. Only fixture endpoints and synthetic test project."""
from __future__ import annotations
import hashlib,json,os,subprocess,sys,tempfile,threading,urllib.request,urllib.error
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
HERE=Path(__file__).resolve().parent
ROOT=HERE/"PROGRAMA_V1"
sys.path.insert(0,str(ROOT))
KEY="fixture-key"
ANCHOR={"id":"anchor","nodes":[],"connections":{},"settings":{}}
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def run():
    seen=[]
    class Fixture(BaseHTTPRequestHandler):
        def log_message(self,*_):pass
        def do_GET(self):
            key=self.headers.get("X-N8N-API-KEY")
            seen.append((self.path, key is not None))
            if self.path in ("/healthz","/healthz/readiness") and key is None:body={}
            elif self.path=="/api/v1/workflows/anchor" and key==KEY: body=ANCHOR
            else:self.send_response(401);self.end_headers();return
            self.send_response(200);self.end_headers();self.wfile.write(json.dumps(body).encode())
        def do_POST(self):seen.append(("unexpected-post",False));self.send_response(405);self.end_headers()
    n8n=ThreadingHTTPServer(("127.0.0.1",0),Fixture);nt=threading.Thread(target=n8n.serve_forever,daemon=True);nt.start()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp);data=tmp/"data";data.mkdir()
            project=json.loads((HERE/"catalogo-webhook.json").read_text(encoding="utf-8"));project_path=data/"catalogo-webhook.json";project_path.write_text(json.dumps(project,ensure_ascii=False),encoding="utf-8");before=project_path.read_bytes()
            profile={"id":"catalogo-webhook","runtime":"npm","base":f"http://127.0.0.1:{n8n.server_port}","anchor_id":"anchor","anchor_sha":digest({k:ANCHOR[k] for k in ("nodes","connections","settings")})}
            prof=tmp/"profiles.json";reg={"version":1,"profiles":[{"alias":"first","label":"Destino A","target":profile},{"alias":"second","label":"Destino B","target":profile},{"alias":"other","label":"Outro projeto","target":{**profile,"id":"other"}}]};prof.write_text(json.dumps(reg),encoding="utf-8")
            config_before=prof.read_bytes()
            os.environ.update(CRIA_CHAT_DATA=str(data),CCS_NEW_API_SOURCE=str(HERE/"server.py"),CCS_NEW_API_TARGET_SOURCE=str(HERE/"ccs_n8n_target.py"),CCS_N8N_TARGET_PROFILES_FILE=str(prof))
            import studio_server as studio
            srv=ThreadingHTTPServer(("127.0.0.1",0),studio.Handler);st=threading.Thread(target=srv.serve_forever,daemon=True);st.start()
            url=f"http://127.0.0.1:{srv.server_port}"
            try:
                def req(action,body,auth=True):
                    h={"Content-Type":"application/json"}
                    if auth:h["X-Studio-Token"]=studio.TOKEN
                    try:
                        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(url+"/api/"+action,data=json.dumps(body).encode(),headers=h),timeout=10) as r:return r.status,json.loads(r.read())
                    except urllib.error.HTTPError as e:return e.code,json.loads(e.read())
                prefix="v32_project_n8n_target_";base={"id":project["chat"]["id"],"rev":project["rev"]}
                assert req(prefix+"list",base,False)[0]==403
                status,listing=req(prefix+"list",base);assert status==200 and len(listing["profiles"])==2 and not seen
                assert req(prefix+"probe",{**base,"alias":"other","key":KEY,"confirmed":True})[0]==400 and not seen
                assert req(prefix+"probe",{**base,"alias":"first","key":KEY,"confirmed":False})[0]==400 and not seen
                assert req(prefix+"probe",{**base,"alias":"first","key":KEY,"confirmed":True,"base":"https://unapproved.invalid"})[0]==400 and not seen
                assert req(prefix+"list",{**base,"rev":base["rev"]+1})[0]==400
                def probe(alias,key=KEY):return req(prefix+"probe",{**base,"alias":alias,"key":key,"confirmed":True})
                status,a=probe("first");assert status==200 and a["target_proof"]["connection_verified"] is True
                status,b=probe("second");assert status==200 and a["selection_digest"]!=b["selection_digest"]
                def export(alias,d,confirm=True):return req(prefix+"export",{**base,"alias":alias,"key":KEY,"confirmed":confirm,"selection_digest":d})
                assert export("second",a["selection_digest"])[0]==400
                assert export("first",a["selection_digest"],False)[0]==400
                status,bundle=export("first",a["selection_digest"]);assert status==200,bundle
                assert bundle["result"]["deployment"]=="not_sent" and bundle["result"]["workflow"]["active"] is False
                assert KEY not in json.dumps(bundle) and KEY not in json.dumps(a)
                # Change anchor fingerprint; stale proof cannot be used then restore test profile.
                changed=json.loads(prof.read_text());changed["profiles"][0]["target"]["anchor_sha"]="0"*64;prof.write_text(json.dumps(changed))
                assert export("first",a["selection_digest"])[0]==400
                prof.write_bytes(config_before)
                bad,invalid=probe("first","other-key");assert bad==200 and invalid["target_proof"]["identity"]=="unauthorized"
                assert req(prefix+"start",{**base,"alias":"first","key":KEY,"confirmed":True,"selection_digest":a["selection_digest"]})[0]==400
                status,preview=req("v32_project_n8n_preview",base);assert status==200,preview
                assert preview["workflow"]==bundle["result"]["workflow"]
                print("HTTP guards + native preview equivalence passed",flush=True)
                dom=subprocess.run(["node",str(HERE/"test_targets_dom.js"),url,studio.TOKEN],capture_output=True,text=True,timeout=90)
                print(dom.stdout);assert dom.returncode==0,dom.stderr
                if os.environ.get("CCS_REAL_BROWSER_TEST")=="1":
                    browser=subprocess.run(["node",str(HERE/"test_targets_browser.js"),url,str(HERE/"targets-ui.png")],capture_output=True,text=True,timeout=90)
                    print(browser.stdout);assert browser.returncode==0,browser.stderr
                else:print("Real Chromium optional: not executed in this run.",flush=True)
                assert project_path.read_bytes()==before and prof.read_bytes()==config_before
                assert all(x[0]!="unexpected-post" for x in seen)
                assert all(a==("/api/v1/workflows/anchor") for a,k in seen if k)
                print("No target POST; project/profile unchanged; key never in receipts; auth only anchor.",flush=True)
            finally:srv.shutdown();srv.server_close();st.join()
    finally:n8n.shutdown();n8n.server_close();nt.join()
if __name__=="__main__":run()
