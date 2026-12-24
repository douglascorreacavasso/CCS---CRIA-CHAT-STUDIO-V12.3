"""Create the Clima BR academic project using the CCS project API, no credentials.
Run against an explicitly chosen local candidate instance only; never overwrites a client.
"""
import argparse,json,re,urllib.request,urllib.error
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument("--port",required=True,type=int);p.add_argument("--create",action="store_true");args=p.parse_args()
if not 1024<=args.port<=65535 or not args.create:raise SystemExit("Specify local candidate port and --create.")
base=f"http://127.0.0.1:{args.port}"
html=urllib.request.urlopen(base+"/",timeout=8).read().decode();token=re.search(r'<meta name="studio-token" content="([^"]+)"',html).group(1)
def call(a,b={}):
    request=urllib.request.Request(base+"/api/"+a,data=json.dumps(b,ensure_ascii=False).encode(),headers={"Content-Type":"application/json","X-Studio-Token":token},method="POST")
    with urllib.request.urlopen(request,timeout=20) as r:return json.loads(r.read())
if call("v32_project_n8n_capability").get("scope")!="saved-ccs-client-single-turn":raise SystemExit("Not a compatible candidate.")
d=json.loads((Path(__file__).parent/"clima-br-telegram.json").read_text(encoding="utf-8"))["chat"]
ident=d["id"]
if any(x["id"]==ident for x in call("meta")["clientes"]):raise SystemExit("Client exists; open it. No overwrite performed.")
project=call("criar",{"id":ident,"tipo":d["tipo"],"dados":d["dados"]})
project=call("v16_flow",{"id":ident,"rev":project["rev"],"flow":d["flow_v10"],"layout":{}})
project=call("v32_project_n8n_save",{"id":ident,"rev":project["rev"],"config":d["n8n_v32"]})
report=call("v32_project_n8n_preview",{"id":ident,"rev":project["rev"]})
print(json.dumps({"project":ident,"name":project["chat"]["nome"],"revision":project["rev"],"nodes":len(report["workflow"]["nodes"]),"connectors":report["requirements"],"status":"Saved, no credentials or external execution."},ensure_ascii=False))
