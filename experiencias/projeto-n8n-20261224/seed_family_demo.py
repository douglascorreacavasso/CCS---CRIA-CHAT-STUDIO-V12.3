"""Seed additional synthetic client/chat family examples in explicitly selected candidate."""
import argparse,json,re,urllib.request
from pathlib import Path
a=argparse.ArgumentParser();a.add_argument("--port",type=int,required=True);a.add_argument("--create",action="store_true");args=a.parse_args()
if not args.create or not 1024<=args.port<=65535:raise SystemExit("Select an isolated port and confirm --create.")
base=f"http://127.0.0.1:{args.port}";h=urllib.request.urlopen(base+"/",timeout=5).read().decode();token=re.search(r'<meta name="studio-token" content="([^"]+)"',h).group(1)
def call(op,b={}):
    req=urllib.request.Request(base+"/api/"+op,data=json.dumps(b,ensure_ascii=False).encode(),headers={"Content-Type":"application/json","X-Studio-Token":token},method="POST")
    with urllib.request.urlopen(req,timeout=20) as r:return json.loads(r.read())
ids={c["id"] for c in call("meta")["clientes"]}
root=call("abrir",{"id":"clima-br-telegram"})
if root["chat"]["nome"]!="Clima BR – Telegram":raise SystemExit("Expected synthetic example unavailable.")
if "catalogo-webhook" not in ids:
    d=json.loads((Path(__file__).parent/"catalogo-webhook.json").read_text(encoding="utf8"))["chat"]
    p=call("criar",{"id":d["id"],"tipo":d["tipo"],"dados":d["dados"]})
    p=call("v16_flow",{"id":d["id"],"rev":p["rev"],"flow":d["flow_v10"],"layout":{}})
    p=call("v32_project_n8n_save",{"id":d["id"],"rev":p["rev"],"config":d["n8n_v32"]})
fam=call("v34_family_list",{"id":root["chat"]["id"],"rev":root["rev"]})
for slug,title in [("ajuda-demo","Clima BR · Ajuda (demo)"),("atendimento-demo","Clima BR · Atendimento multi-turn (demo)")]:
    if any(c["name"]==title for c in fam["chats"]):continue
    p=call("v34_family_create",{"id":root["chat"]["id"],"rev":root["rev"],"chat_slug":slug,"title":title,"selected":[],"confirmed":True})
    f={"start":"inicio","trigger":"atendimento demonstrativo","auto_start":True,"nodes":[{"id":"inicio","type":"menu","text":"Escolha o assunto","options":[{"label":"Ajuda","target":"orientacao"}]},{"id":"orientacao","type":"menu","text":"Vou ajudar. Qual tema?","options":[{"label":"Dados","target":"dados"},{"label":"Encerrar","target":"fim"}]},{"id":"dados","type":"end","text":"Somente dados selecionados neste chat.","options":[]},{"id":"fim","type":"end","text":"Até logo.","options":[]}]}
    if slug=="ajuda-demo":
       f["nodes"]=[{"id":"inicio","type":"menu","text":"Posso ajudar?","options":[{"label":"Ajuda","target":"fim"}]},{"id":"fim","type":"end","text":"Envie Cidade, UF e BR ao Clima BR.","options":[]}]
    p=call("v16_flow",{"id":p["chat"]["id"],"rev":p["rev"],"flow":f,"layout":{}})
print(json.dumps(call("v34_family_list",{"id":root["chat"]["id"],"rev":root["rev"]}),ensure_ascii=True))
