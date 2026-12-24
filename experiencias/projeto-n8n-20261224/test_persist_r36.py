from pathlib import Path
import http.client,json,os,re,socket,subprocess,sys,tempfile,time,sqlite3,hashlib
from urllib.request import urlopen,Request
from urllib.error import HTTPError
ROOT=Path(__file__).resolve().parents[2]; SRC=ROOT/"PROGRAMA_V1"
def port():
 with socket.socket() as s:s.bind(("127.0.0.1",0));return s.getsockname()[1]
with tempfile.TemporaryDirectory(prefix="ccs_r36_fixture_") as td:
 env=os.environ|{"CRIA_CHAT_DATA":td};pnum=port();base=f"http://127.0.0.1:{pnum}"
 def start():
  p=subprocess.Popen([sys.executable,"-B",str(SRC/"studio_server.py"),"--port",str(pnum)],cwd=SRC,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  for _ in range(50):
   try:
    html=urlopen(base,timeout=.3).read().decode();return p,re.search(r'studio-token" content="([^"]+)',html).group(1)
   except Exception:time.sleep(.1)
  p.terminate();raise RuntimeError("server")
 def call(a,b={},expect=200,auth=True):
  headers={"Content-Type":"application/json"}
  if auth:headers["X-Studio-Token"]=token
  try:
   with urlopen(Request(base+"/api/"+a,data=json.dumps(b).encode(),headers=headers),timeout=5) as r: code=r.status;obj=json.load(r)
  except HTTPError as e:code=e.code;obj=json.load(e)
  assert code==expect,(a,code,obj);return obj
 def create(i):
  d=call("analisar",{"texto":"Empresa: "+i+"\nFAQ: informações"}) if False else {"empresa":{"nome":i},"contatos":{},"extras":{},"produtos":[],"categorias":[],"horarios":[],"faq":[],"nao_entendido":[]}
  p=call("criar",{"id":i,"tipo":"faq","dados":d})
  flow={"start":"inicio","trigger":"consulta local","nodes":[{"id":"inicio","type":"menu","text":"Escolha","options":[{"label":"Premium","target":"meio","set":{"var":"plano","value":"premium"}}]},{"id":"meio","type":"menu","text":"Selecione","options":[{"label":"Especial","target":"fim","when":{"var":"plano","equals":"premium"}},{"label":"Padrão","target":"fim"}]},{"id":"fim","type":"end","text":"Concluído","options":[]}]}
  return call("v16_flow",{"id":i,"rev":p["rev"],"flow":flow,"layout":{}})
 proc,token=start()
 try:
  a=create("fixtureA");b=create("fixtureB")
  q={"id":"fixtureA","rev":a["rev"]}
  s=call("v35_state_begin",q);sid=s["session_id"]
  nxt=call("v35_state_step",q|{"session_id":sid,"message":"Premium"});assert nxt["turn"]==1
  call("v35_state_resume",{"id":"fixtureB","rev":b["rev"],"session_id":sid},400)
  call("v35_state_resume",q|{"session_id":sid},403,False)
  old=Path(td)/"fixtureA.json";before=hashlib.sha256(old.read_bytes()).hexdigest()
  proc.terminate();proc.wait(5);proc,token=start()
  resumed=call("v35_state_resume",q|{"session_id":sid});assert resumed["turn"]==1 and len(resumed["options"])==2
  assert hashlib.sha256(old.read_bytes()).hexdigest()==before
  db=Path(td)/"sessions_v35/state.sqlite3";assert sid.encode() not in db.read_bytes()
  terminal=call("v35_state_step",q|{"session_id":sid,"message":"Especial"});assert terminal["ended"]
  call("v35_state_step",{"id":"fixtureB","rev":b["rev"],"session_id":sid,"message":"Especial"},400)
  tone=call("v36_tone_save",q|{"profile":"natural_br"});assert tone["chat"]["tone_v36"]=="natural_br"
  assert call("v36_tone_get",{"id":"fixtureB","rev":b["rev"]})["profile"]=="normal"
  call("v35_state_resume",{"id":"fixtureA","rev":tone["rev"],"session_id":sid},400)
  prov=call("v36_provenance",{"id":"fixtureA","rev":tone["rev"]});assert prov["source_text_exported"] is False and prov["external_authorization"] is False
  print("12 guards verified: HTTP auth, cross-client, restart, revision, no reset, no raw session token, terminal, tone isolation, provenance.")
 finally:
  proc.terminate();proc.wait(5)
