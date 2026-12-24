"""Real CCS customer API, real persisted project revisions, local n8n REST fixture.
No real bot, user data, external requests, Docker, activation, or installed app modifications.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from types import SimpleNamespace
import copy,http.client,json,os,re,subprocess,sys,threading,urllib.request,urllib.error
ROOT=Path(__file__).resolve().parents[2]; SRC=ROOT/"PROGRAMA_V1";sys.path.insert(0,str(SRC))
import studio_n8n_connected as N
CHECKS=[]
def ck(v,msg):assert v,msg;CHECKS.append(msg)
KEY="fixture-only-api-key"
SECRETS={"telegramApi":"123456789:"+"A"*35,"httpQueryAuth":"0123456789abcdef0123456789abcdef","httpHeaderAuth":"fixture-header-value-only"}
creds={};workflows={};requests=[]
class N8N(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,d,status=200):
        b=json.dumps(d).encode();self.send_response(status);self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        assert self.headers["X-N8N-API-KEY"]==KEY;requests.append(("GET",self.path))
        if self.path.startswith("/api/v1/credentials?"):return self.reply({"data":list(creds.values()),"nextCursor":None})
        if self.path.startswith("/api/v1/credentials/"):return self.reply(creds[self.path.rsplit("/",1)[-1]])
        if self.path.startswith("/api/v1/workflows/"):return self.reply(workflows[self.path.rsplit("/",1)[-1]])
        raise AssertionError("Unexpected endpoint")
    def do_POST(self):
        assert self.headers["X-N8N-API-KEY"]==KEY;requests.append(("POST",self.path));b=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path=="/api/v1/credentials":
            assert b["type"] in SECRETS and SECRETS[b["type"]] in b["data"].values();assert set(b)=={"name","type","data"}
            ident="fixture-"+str(len(creds));creds[ident]={**b,"id":ident};return self.reply(creds[ident])
        if self.path=="/api/v1/workflows":
            assert not any(v in json.dumps(b) for v in [KEY,*SECRETS.values()])
            ident="project-fixture-"+str(len(workflows));workflows[ident]={**b,"id":ident,"active":False}
            return self.reply(workflows[ident],201)
        raise AssertionError("Unexpected endpoint")
firebase=ThreadingHTTPServer(("127.0.0.1",0),N8N);th=threading.Thread(target=firebase.serve_forever,daemon=True);th.start()
def connect(host,port,*args,**kwargs):
    assert host=="127.0.0.1" and port in (5678,5679)
    return http.client.HTTPConnection(host,firebase.server_port,*args,**kwargs)
N.http=SimpleNamespace(client=SimpleNamespace(HTTPConnection=connect,HTTPException=http.client.HTTPException))
def weather_action():
    return {"kind":"weather","method":"GET","geoUrl":"https://api.openweathermap.org/geo/1.0/direct","weatherUrl":"https://api.openweathermap.org/data/2.5/weather","params":{"units":"metric","lang":"pt_br","geoLimit":5},"decimals":0,"invalid":"Envie Cidade,UF,BR.","notFound":"Município não encontrado.","error":"Serviço de clima indisponível."}
def leaf(i,t):return {"id":i,"type":"end","text":t,"options":[]}
def flow(menu,opts,leaves):
    return {"start":"inicio","trigger":"consulta de atendimento","auto_start":True,"nodes":[{"id":"inicio","type":"menu","text":menu,"options":[{"label":k,"target":v} for k,v in opts]},*leaves]}
weather_flow=flow("Escolha uma consulta.",[("/start","bem_vindo"),("/help","ajuda"),("Cidade,UF,BR","clima")],[leaf("bem_vindo","Olá! Sou Clima BR. Envie uma cidade com UF."),leaf("ajuda","Exemplo: Curitiba,PR,BR"),leaf("clima","🌤️ Temperatura em {city}, {uf}: {temp}{unit}.")])
weather_config={"version":1,"channel":"telegram","fallback":"clima","actions":{"clima":weather_action()}}
status_flow=flow("Consulta de catálogo.",[("status","resultado"),("ajuda","instrucoes")],[leaf("resultado","Produto: {value}"),leaf("instrucoes","Digite status para consultar o catálogo público.")])
status_config={"version":1,"channel":"webhook","fallback":"instrucoes","actions":{"resultado":{"kind":"get_json","method":"GET","url":"https://example.com/catalogo","param":"q","field":"status","error":"Sem disponibilidade."}}}
def new(typ):
    b={"mode":"new","name":"CCS projeto teste "+typ,"secret":SECRETS[typ]}
    if typ=="httpHeaderAuth":b["header"]="X-CCS-Token"
    return b
try:
 with TemporaryDirectory(prefix="ccs-project-data-") as td:
    os.environ["CRIA_CHAT_DATA"]=td
    import studio_server as S
    if "--start-existing-fixture" in sys.argv:
        from test_existing_n8n import Fake
        import studio_n8n_existing as E
        fake=Fake();orig=E.handle
        E.handle=lambda action,body:orig(action,body,fake.run,fake.health)
    if "--verify-newapi-fixture" in sys.argv:
        import studio_project_newapi as B, studio_n8n_existing as E
        E.preflight=lambda:{"verified":True,"state":"running","health":True,"address":"127.0.0.1","port":5679,"container_id":"a"*64,"digest":"b"*64}
        orig_load=B.load_n8n
        def load_fixture(path):
            m,name=orig_load(path)
            # Still real HTTP over fixture n8n via CCS's test transport; never real container.
            m.n8n_get=lambda key,kind,ident:N.api(5679,key,"GET",kind+"/"+ident)
            return m,name
        B.load_n8n=load_fixture
    def launch():
        app=ThreadingHTTPServer(("127.0.0.1",0),S.Handler);thread=threading.Thread(target=app.serve_forever,daemon=True);thread.start();return app,thread
    app,app_thread=launch()
    base="http://127.0.0.1:"+str(app.server_port)
    html=urllib.request.urlopen(base+"/").read().decode()
    token=re.search(r'<meta name="studio-token" content="([^"]+)"',html).group(1)
    def call(action,b={},expect=200):
        req=urllib.request.Request(base+"/api/"+action,data=json.dumps(b,ensure_ascii=False).encode(),headers={"Content-Type":"application/json","X-Studio-Token":token},method="POST")
        try:
            with urllib.request.urlopen(req,timeout=40) as response:r=json.loads(response.read());code=response.status
        except urllib.error.HTTPError as e:r=json.loads(e.read());code=e.code
        assert code==expect,(action,code,r.get("erro",""));return r
    def create(ident,name,f,config):
        d=call("analisar",{"texto":""});d["empresa"]["nome"]=name
        p=call("criar",{"id":ident,"tipo":"faq","dados":d})
        p=call("v16_flow",{"id":ident,"rev":p["rev"],"flow":f,"layout":{}})
        return call("v32_project_n8n_save",{"id":ident,"rev":p["rev"],"config":config})
    def preview(p):return call("v32_project_n8n_preview",{"id":p["chat"]["id"],"rev":p["rev"]})
    def export(p,prev,bindings,expect=200,confirm=True):return call("v32_project_n8n_export",{"id":p["chat"]["id"],"rev":p["rev"],"digest":prev["digest"],"bindings":bindings,"key":KEY,"port":5679,"confirmed":confirm},expect)
    def verify(p,prev,receipt):
        w=workflows[receipt["id"]]
        if "--verify-newapi-fixture" in sys.argv:ck(receipt["new_api_readback_status"]=="completed" and receipt["same_settings"] and receipt["new_api_readback_graph_sha256"]==receipt["graph_sha256"] and receipt["ready_for_telegram"] is False,"independent pinned New API readback; settings verified by CCS")
        ck(receipt["active"] is False and receipt["same_nodes"] and receipt["same_connections"] and w["active"] is False,"n8n fixture readback inactive and exact")
        ck(receipt["project_id"]==p["chat"]["id"] and receipt["project_revision"]==p["rev"],"receipt identifies saved client revision")
        ck(set(prev["mapping"])=={n["id"] for n in p["chat"]["flow_v10"]["nodes"]},"mapping covers all actual CCS blocks")
        ck(not any(s in json.dumps(prev)+json.dumps(p)+json.dumps(receipt)+json.dumps(w) for s in [KEY,*SECRETS.values()]),"project/portable graph/receipt/workflow contain no real secret")
    a=create("clima-br-telegram","Clima BR – Telegram",weather_flow,weather_config)
    b=create("catalogo-webhook","Catálogo Público – Webhook",status_flow,status_config)
    ck({x["id"] for x in call("meta")["clientes"]}=={"clima-br-telegram","catalogo-webhook"},"two clients persisted and independently listed in Início")
    # Reopen through the actual app API; don't depend on a global template or UI memory.
    a=call("abrir",{"id":"clima-br-telegram"});b=call("abrir",{"id":"catalogo-webhook"})
    ck(a["chat"]["nome"]=="Clima BR – Telegram" and a["chat"]["flow_v10"]["nodes"][1]["id"]=="bem_vindo","Clima client reopens with actual chat flow")
    ck(a["chat"]["n8n_v32"]["channel"]=="telegram" and b["chat"]["n8n_v32"]["channel"]=="webhook","per-client saved channel independent")
    p=preview(a);q=preview(b)
    ck(p["workflow"]["name"]==a["chat"]["nome"] and q["workflow"]["name"]==b["chat"]["nome"] and p["workflow"]!=q["workflow"],"two different compilations from persisted clients")
    ck(len(p["requirements"]["httpQueryAuth"])==3 and "telegramApi" in p["requirements"] and "httpHeaderAuth" not in p["requirements"],"Telegram and three OpenWeather nodes inferred")
    ck(set(q["requirements"])=={"httpHeaderAuth"},"Webhook connector inferred, no Telegram or Weather")
    args={"id":"clima-br-telegram","rev":a["rev"],"message":"Curitiba,PR,BR","fixture":{"geo":{"statusCode":200,"body":[{"name":"Curitiba","state":"Paraná","country":"BR","lat":-25.43,"lon":-49.27}]},"weather":{"statusCode":200,"body":{"cod":200,"sys":{"country":"BR"},"coord":{"lat":-25.43,"lon":-49.27},"main":{"temp":24.6}}}}}
    sim=call("v32_project_n8n_simulate",args)
    ck(sim["target"]=="clima" and "25°C" in sim["message"],"weather route and transformation simulated from real project")
    ck(call("v32_project_n8n_simulate",{**args,"message":"/start"})["message"]==weather_flow["nodes"][1]["text"],"start command uses editable block text")
    ck(call("v32_project_n8n_simulate",{"id":b["chat"]["id"],"rev":b["rev"],"message":"status","fixture":{"http":{"statusCode":200,"body":{"status":"disponível"}}}})["message"]=="Produto: disponível","second project GET transformation fixture")
    original_requests=len(requests);export(a,p,{"telegramApi":new("telegramApi"),"httpQueryAuth":new("httpQueryAuth")},400,False)
    ck(len(requests)==original_requests,"explicit confirmation required before any n8n credential/workflow request")
    receipt=export(a,p,{"telegramApi":new("telegramApi"),"httpQueryAuth":new("httpQueryAuth")});verify(a,p,receipt)
    rec_b=export(b,q,{"httpHeaderAuth":new("httpHeaderAuth")});verify(b,q,rec_b)
    f=copy.deepcopy(a["chat"]["flow_v10"]);f["nodes"][1]["text"]="Olá! Clima brasileiro, agora com novas instruções."
    f["nodes"][0]["options"].append({"label":"sobre","target":"sobre"});f["nodes"].append(leaf("sobre","Projeto acadêmico de clima."))
    a=call("v16_flow",{"id":a["chat"]["id"],"rev":a["rev"],"flow":f,"layout":{}})
    a=call("abrir",{"id":a["chat"]["id"]})
    cfg=copy.deepcopy(a["chat"]["n8n_v32"]);cfg["actions"]["clima"]["decimals"]=1
    a=call("v32_project_n8n_save",{"id":a["chat"]["id"],"rev":a["rev"],"config":cfg})
    newer=preview(a)
    ck(newer["digest"]!=p["digest"] and len(newer["workflow"]["nodes"])>len(p["workflow"]["nodes"]) and "sobre" in newer["mapping"],"editing saved CCS graph changes native n8n node count and digest")
    ck(newer["workflow"]["connections"]!=p["workflow"]["connections"],"editing saved graph changes native n8n edges")
    ck(call("v32_project_n8n_simulate",{**args,"rev":a["rev"]})["message"].endswith("24.6°C."),"edited transformation changes response")
    ck(call("v32_project_n8n_simulate",{**args,"rev":a["rev"],"message":"sobre"})["message"]=="Projeto acadêmico de clima.","new route actually used by simulation")
    before=len(requests);export(a,p,{"telegramApi":new("telegramApi"),"httpQueryAuth":new("httpQueryAuth")},400)
    ck(len(requests)==before,"stale preview digest denied before network")
    existing={c["type"]:{"mode":"existing","id":c["id"]} for c in creds.values() if c["type"] in ("telegramApi","httpQueryAuth")}
    r3=export(a,newer,existing);verify(a,newer,r3)
    ck(len(creds)==3 and len(workflows)==3,"edited project reused two credentials without duplication; created fresh inactive draft")
    bad=copy.deepcopy(cfg);bad["actions"]["clima"]["weatherUrl"]="http://127.0.0.1/private"
    before=len(requests);call("v32_project_n8n_save",{"id":a["chat"]["id"],"rev":a["rev"],"config":bad},400)
    ck(len(requests)==before and call("abrir",{"id":a["chat"]["id"]})["rev"]==a["rev"],"unauthorized URL rejected without save/network")
    # Save exact sanitized fixture projects as evidence and re-open after restarting server.
    app.shutdown();app.server_close();app_thread.join(timeout=5)
    app,app_thread=launch();base="http://127.0.0.1:"+str(app.server_port)
    persisted=call("abrir",{"id":"clima-br-telegram"})
    ck(persisted["rev"]==a["rev"] and persisted["chat"]["n8n_v32"]["actions"]["clima"]["decimals"]==1,"real data persisted after CCS HTTP server restart")
    if "--environment-fixture" in sys.argv:
        ENV="={{ $env.OPENWEATHER_API_KEY }}"
        mismatch="❌ Cidade não encontrada. Use o formato Cidade,UF,BR (ex.: São Paulo,SP,BR)."
        cfg_env=copy.deepcopy(weather_config); action=cfg_env["actions"]["clima"]
        action.update(authMode="environment", invalid=mismatch,notFound=mismatch,decimals=0)
        e=create("clima-env-fixture","Clima acadêmico - fixture",weather_flow,cfg_env)
        pe=preview(e); ew=pe["workflow"]
        ck(pe["new_api_status"]=="completed" and pe["new_api_operation"]=="ccs.project.compile","environment project compiled by pinned New API")
        ck(e["chat"]["n8n_v32"]["actions"]["clima"]["authMode"]=="environment","environment mode persisted per project")
        ck(set(pe["requirements"])=={"telegramApi"} and ew["nodes"][0]["type"]=="n8n-nodes-base.telegramTrigger","Telegram binding only; native trigger first")
        env_http=[n for n in ew["nodes"] if n["type"]=="n8n-nodes-base.httpRequest"]
        ck(len(env_http)==3 and all(n["parameters"]["authentication"]=="none" and n["parameters"]["method"]=="GET" and n["parameters"]["options"]["redirect"]["redirect"]["followRedirects"] is False and {"name":"appid","value":ENV} in n["parameters"]["queryParameters"]["parameters"] and "genericAuthType" not in n["parameters"] for n in env_http),"three official weather requests use fixed environment reference, no generic auth")
        named=next(n for n in env_http if n["name"].endswith("Clima por nome"))
        ck(dict((x["name"],x["value"]) for x in named["parameters"]["queryParameters"]["parameters"])=={"q":"={{ $json.queue }}","units":"metric","lang":"pt_br","appid":ENV},"exact academic weather query, Celsius and PT-BR")
        ck(any(n["type"]=="n8n-nodes-base.if" for n in ew["nodes"]) and any(n["type"]=="n8n-nodes-base.code" and "normalizeCity" in n["parameters"]["jsCode"] for n in ew["nodes"]),"native normalization and IF nodes present")
        for name,state,uf,lat,lon,temp,expected in [
            ("Curitiba","Paraná","PR",-25.43,-49.27,24.6,"25°C"),("São Paulo","São Paulo","SP",-23.55,-46.63,20.2,"20°C"),("Belo Horizonte","Minas Gerais","MG",-19.92,-43.94,23.8,"24°C")]:
            fixture={"geo":{"statusCode":200,"body":[{"name":name,"state":state,"country":"BR","lat":lat,"lon":lon}]},"weather":{"statusCode":200,"body":{"cod":200,"sys":{"country":"BR"},"coord":{"lat":lat,"lon":lon},"main":{"temp":temp}}}}
            sim=call("v32_project_n8n_simulate",{"id":e["chat"]["id"],"rev":e["rev"],"message":" "+name+" , "+uf+" , BR ","fixture":fixture})
            ck(sim["target"]=="clima" and expected in sim["message"] and sim["mode"]=="fixture","simulated city "+name+" expected rounded temperature")
        ea={"id":e["chat"]["id"],"rev":e["rev"],"message":"Cidade Imaginária,SP,BR","fixture":{"geo":{"statusCode":200,"body":[]}}}
        ck(call("v32_project_n8n_simulate",ea)["message"]==mismatch,"nonexistent city exact academic message")
        ck(call("v32_project_n8n_simulate",{**ea,"message":"Curitiba,ZZ,BR"})["message"]==mismatch,"invalid UF exact academic message")
        ck(call("v32_project_n8n_simulate",{**ea,"fixture":{"geo":{"statusCode":401,"body":{}}}})["message"]==action["error"],"environment provider denial not mistaken for city absent")
        # Execute generated Code nodes in isolated Node with n8n-like inputs.
        nrm=next(n for n in ew["nodes"] if n["name"].endswith("Normalizar cidade"))
        loc=next(n for n in ew["nodes"] if n["name"].endswith("Confirmar município e UF"))
        payload={"normalize":nrm["parameters"]["jsCode"],"locate":loc["parameters"]["jsCode"]}
        code="""const p=JSON.parse(require('fs').readFileSync(0,'utf8')), run=(s,input,refs)=>new Function('$input','$',s)({first:()=>({json:input})},()=>({first:()=>({json:refs})}))[0].json;const n=run(p.normalize,{message:' São Paulo , SP , BR ',chatId:'1'});const l=run(p.locate,{statusCode:401,body:{}},n);console.log(JSON.stringify({queue:n.queue,located:l.located,message:l.message}));"""
        generated=json.loads(subprocess.check_output(["node","-e",code],input=json.dumps(payload).encode()))
        ck(generated["queue"]=="sao paulo,SP,BR" and generated["located"] is False and generated["message"]==action["error"],"actual exported Code nodes normalize accents and classify provider failure")
        before=len(requests)
        export(e,pe,{"telegramApi":new("telegramApi"),"httpQueryAuth":new("httpQueryAuth")},400)
        ck(len(requests)==before,"environment mode rejects extraneous Query Auth credential before network")
        er=export(e,pe,{"telegramApi":new("telegramApi")});verify(e,pe,er)
        ew_bound=workflows[er["id"]]
        ck(all("credentials" not in n for n in ew_bound["nodes"] if n["type"]=="n8n-nodes-base.httpRequest") and all(set(n["credentials"])=={"telegramApi"} for n in ew_bound["nodes"] if n["type"] in ("n8n-nodes-base.telegramTrigger","n8n-nodes-base.telegram")),"bound draft has Telegram references only")
        ck(sum(req==("POST","/api/v1/credentials") for req in requests[before:])==1,"one synthetic Telegram credential created, no OpenWeather secret")
        for badkey,val in [("authMode","arbitrary"),("envName","OTHER"),("appid","SYNTHETIC_LITERAL"),("weatherUrl","https://example.invalid/weather")]:
            bad_env=copy.deepcopy(cfg_env);bad_env["actions"]["clima"][badkey]=val
            call("v32_project_n8n_save",{"id":e["chat"]["id"],"rev":e["rev"],"config":bad_env},400)
        ck(call("abrir",{"id":e["chat"]["id"]})["rev"]==e["rev"],"invalid modes/variable overrides/literal appid/destination rejected without mutation")
        for transform in [
            lambda p:p.update(url="https://example.invalid/weather"),
            lambda p:p["queryParameters"]["parameters"][-1].update(value="={{ $env.OTHER }}"),
            lambda p:p["queryParameters"]["parameters"][-1].update(value="SYNTHETIC_LITERAL"),
            lambda p:p["queryParameters"]["parameters"].append({"name":"appid","value":ENV}),
            lambda p:p.update(authentication="genericCredentialType",genericAuthType="httpQueryAuth"),
            lambda p:p["options"]["redirect"]["redirect"].update(followRedirects=True)]:
            bw=copy.deepcopy(ew);transform(next(n["parameters"] for n in bw["nodes"] if n["name"].endswith("Clima por nome")))
            try:N.requirements(bw);assert False,"tampered environment request accepted"
            except ValueError:pass
        ck(True,"six manipulated environment HTTP request variants denied by server guard")
        ck(call("abrir",{"id":"clima-br-telegram"})["chat"]["n8n_v32"]["actions"]["clima"].get("authMode") is None and "httpQueryAuth" in preview(a)["requirements"],"legacy vault project preserved")
        app.shutdown();app.server_close();app_thread.join(timeout=5)
        app,app_thread=launch();base="http://127.0.0.1:"+str(app.server_port)
        e2=call("abrir",{"id":e["chat"]["id"]})
        ck(e2["chat"]["n8n_v32"]==e["chat"]["n8n_v32"] and preview(e2)["digest"]==pe["digest"],"environment project reload/recompile deterministic")
    if "--municipality-fixture" in sys.argv:
        cfg_m=copy.deepcopy(weather_config)
        cfg_m["actions"]["clima"].update(authMode="environment",geoMode="municipality_ranked")
        m=create("municipio-fixture","Clima municipal fixture",weather_flow,cfg_m)
        pm=preview(m)
        ck(pm["new_api_status"]=="completed" and pm["new_api_result_kind"]=="digest_only_verified" and set(pm["requirements"])=={"telegramApi"},"ranked IBGE workflow compiled by pinned New API with exact large-envelope receipt")
        # Deliberately perturb only the second compiler call: receipt must reject.
        import studio_project_newapi as bridge, studio_project_n8n as project_engine
        calls=[]
        def drifting_compiler():
            result=project_engine.engine(m,m["chat"]["n8n_v32"])
            calls.append(1)
            if len(calls)>1:result["mapping"]["clima"].append("TAMPER")
            return result
        try:bridge.compile(os.environ["CCS_NEW_API_SOURCE"],m,drifting_compiler);assert False,"large receipt accepted inconsistent compiler"
        except ValueError:pass
        ck(len(calls)==2,"large receipt detects nondeterministic local recompilation")
        rows=[{"name":"Belo Horizonte","state":"Minas Gerais","country":"BR","lat":-19.9227318,"lon":-43.9450948},{"name":"Belo Horizonte","state":"Rio Grande do Norte","country":"BR","lat":-5.66925825,"lon":-35.90163},{"name":"Belo Horizonte","state":"Rio de Janeiro","country":"BR","lat":-22.4916089,"lon":-44.12068},{"name":"Belo Horizonte","state":"São Paulo","country":"BR","lat":-22.5793011,"lon":-46.69396},{"name":"Belo Horizonte","state":"Minas Gerais","country":"BR","lat":-17.378381,"lon":-44.9682433}]
        def weather(row,temp):return {"statusCode":200,"body":{"cod":200,"sys":{"country":"BR"},"coord":{"lat":row["lat"],"lon":row["lon"]},"main":{"temp":temp}}}
        fixture={"geo":{"statusCode":200,"body":rows},"weather":weather(rows[-1],99),"coords":weather(rows[0],24.6)}
        sim=call("v32_project_n8n_simulate",{"id":m["chat"]["id"],"rev":m["rev"],"message":"Belo Horizonte,MG,BR","fixture":fixture})
        ck(sim["target"]=="clima" and "25°C" in sim["message"] and "99" not in sim["message"],"real BH public geo fixture with wrong coordinate named response, verified coordinate fallback")
        receipt_m=export(m,pm,{"telegramApi":new("telegramApi")});verify(m,pm,receipt_m)
        ck(receipt_m["new_api_readback_status"]=="completed","ranked workflow readback with embedded municipal table succeeds")
        reopened=call("abrir",{"id":m["chat"]["id"]})
        ck(reopened["chat"]["n8n_v32"]["actions"]["clima"]["geoMode"]=="municipality_ranked" and preview(reopened)["digest"]==pm["digest"],"saved opt-in municipality mode and deterministic compilation")
    if "--multichat" in sys.argv:
        root=call("abrir",{"id":"clima-br-telegram"})
        d=copy.deepcopy(root["chat"]["dados"]);d["empresa"]["descricao"]="Descrição autorizada do cliente";d["contatos"]["email"]="nao-herdar@example.invalid"
        root=call("dados",{"id":root["chat"]["id"],"rev":root["rev"],"dados":d})
        md=call("v33_library_meta",{"id":root["chat"]["id"],"rev":root["rev"]})
        allowed=next(e["id"] for e in md["entries"] if e["label"]=="empresa / descricao")
        params={"id":root["chat"]["id"],"rev":root["rev"],"chat_slug":"suporte","title":"Chat Suporte fixture","selected":[allowed],"confirmed":True}
        call("v34_family_create",{**params,"confirmed":False},400)
        ck(True,"multi-chat creation requires explicit confirmation")
        child1=call("v34_family_create",params)
        child2=call("v34_family_create",{**params,"chat_slug":"pedidos","title":"Chat Pedidos fixture","selected":[]})
        ck(child1["chat"]["id"]!=child2["chat"]["id"] and all(x["chat_family_v34"]["parent_client_id"]==root["chat"]["id"] for x in (child1,child2)),"two independent persisted chats in same customer family")
        ck(child1["chat"]["dados"]["empresa"]["descricao"]==d["empresa"]["descricao"] and child1["chat"]["dados"]["contatos"]["email"]=="" and child2["chat"]["dados"]["empresa"]["descricao"]=="" and child2["chat"]["dados"]["contatos"]["email"]=="","only authorized parent fields inherited; deny-by-default second chat")
        ck(call("abrir",{"id":root["chat"]["id"]})["chat"]["dados"]==d,"customer root and mined records unchanged")
        fm=call("v34_family_list",{"id":child1["chat"]["id"],"rev":child1["rev"]})
        ck(len(fm["chats"])==3 and fm["parent_client_id"]==root["chat"]["id"],"family listed from child with three independent records")
        call("v34_family_create",params,400)
        ck(True,"duplicate child ID denied without overwriting")
        foreign=call("abrir",{"id":"catalogo-webhook"})
        call("v34_family_create",{**params,"id":foreign["chat"]["id"],"rev":foreign["rev"],"chat_slug":"foreign"},400)
        ck(True,"child cannot inherit another client's selector")
        custom=flow("Escolha", [("oi","resposta")],[leaf("resposta","Resposta individual")])
        child1=call("v16_flow",{"id":child1["chat"]["id"],"rev":child1["rev"],"flow":custom,"layout":{}})
        child1=call("v32_project_n8n_save",{"id":child1["chat"]["id"],"rev":child1["rev"],"config":{"version":1,"channel":"webhook","fallback":"resposta","actions":{}}})
        cw=preview(child1)["workflow"];ck(cw["name"]=="Chat Suporte fixture" and "nao-herdar@example.invalid" not in json.dumps(cw),"child compiles only its independent flow, no unselected parent data")
        reopened=call("abrir",{"id":child2["chat"]["id"]})
        ck("flow_v10" not in reopened["chat"] and reopened["rev"]==1,"editing one chat never mutates sibling")
        app.shutdown();app.server_close();app_thread.join(timeout=5);app,app_thread=launch();base="http://127.0.0.1:"+str(app.server_port)
        ck(call("abrir",{"id":child1["chat"]["id"]})["chat"]["flow_v10"]==child1["chat"]["flow_v10"] and call("abrir",{"id":child2["chat"]["id"]})["chat"]["dados"]==child2["chat"]["dados"],"family chats persisted across real CCS HTTP restart")
    if "--state-machine" in sys.argv:
        assert "--multichat" in sys.argv
        c=call("abrir",{"id":child1["chat"]["id"]})
        f={"start":"inicio","trigger":"atendimento teste","auto_start":True,"nodes":[
          {"id":"inicio","type":"menu","text":"Selecione plano","options":[{"label":"Premium","target":"categoria","set":{"var":"plano","value":"premium"}},{"label":"Básico","target":"categoria","set":{"var":"plano","value":"basico"}}]},
          {"id":"categoria","type":"menu","text":"Selecione opção","options":[{"label":"Especial","target":"especial","when":{"var":"plano","equals":"premium"}},{"label":"Padrão","target":"padrao"}]},
          leaf("especial","Atendimento especial"),leaf("padrao","Atendimento normal")]}
        c=call("v16_flow",{"id":c["chat"]["id"],"rev":c["rev"],"flow":f,"layout":{}})
        args={"id":c["chat"]["id"],"rev":c["rev"]}
        manifest=call("v35_state_manifest",args)
        ck(not manifest["publication_supported"] and len(manifest["nodes"])==4,"multi-turn manifest derived from actual saved flow, publication explicitly blocked")
        a1=call("v35_state_begin",args);a2=call("v35_state_begin",args)
        ck(a1["session_id"]!=a2["session_id"],"separate local sessions")
        def step(a,message,expect=200):return call("v35_state_step",{**args,"session_id":a["session_id"],"message":message},expect)
        bad=step(a1,"unknown");ck(bad["node"]=="inicio" and bad["turn"]==0 and bad["error"],"unknown input has no transition")
        premium=step(a1,"Premium");basic=step(a2,"2")
        ck([x["label"] for x in premium["options"]]==["Especial","Padrão"] and [x["label"] for x in basic["options"]]==["Padrão"],"conditional options and variables isolated across sessions")
        denied_basic=step(a2,"Especial");ck(denied_basic["node"]=="categoria" and denied_basic["turn"]==1,"conditional route cannot be bypassed")
        end=step(a1,"Especial");ck(end["ended"] and end["text"]=="Atendimento especial","deterministic multi-turn terminal")
        ck(step(a1,"Padrão")["ended"],"terminated session does not restart automatically")
        call("v35_state_step",{"id":child2["chat"]["id"],"rev":child2["rev"],"session_id":a2["session_id"],"message":"Padrão"},400)
        ck(True,"cross-chat session denied")
        c=call("v16_flow",{"id":c["chat"]["id"],"rev":c["rev"],"flow":f,"layout":{}})
        call("v35_state_step",{"id":c["chat"]["id"],"rev":c["rev"],"session_id":a2["session_id"],"message":"Padrão"},400)
        ck(True,"changed saved revision invalidates prior session")
        call("v32_project_n8n_preview",{"id":c["chat"]["id"],"rev":c["rev"]},400)
        ck(True,"multi-turn rejected for n8n publication until persistence adapter")
    if "--ui" in sys.argv:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            path=os.environ.get("CCS_TEST_BROWSER") or ("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" if os.name=="nt" else "/usr/bin/chromium")
            browser=pw.chromium.launch(executable_path=path,headless=True,args=["--disable-dev-shm-usage"])
            ctx=browser.new_context(viewport={"width":1440,"height":900})
            ctx.route("**/*",lambda route:route.continue_() if route.request.url.startswith((base+"/","blob:","data:")) else route.abort())
            page=ctx.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)));page.on("dialog",lambda d:d.accept())
            page.goto(base+"/")
            page.get_by_text("Clima BR – Telegram",exact=True).wait_for(timeout=10000)
            page.locator("article").filter(has_text="Clima BR – Telegram").get_by_role("button",name="Abrir",exact=True).click()
            page.get_by_role("button",name="Mesas do projeto · Chat e integração n8n",exact=True).click()
            ck(page.get_by_role("heading",name="Mesas do projeto · Clima BR – Telegram").is_visible(),"actual UI opens customer project and stage workspace")
            if "--start-existing-fixture" in sys.argv:
                preflight=page.get_by_role("button",name="Verificar destino n8n existente",exact=True)
                start_button=page.get_by_role("button",name="Iniciar somente n8n existente",exact=True)
                start_button.click();ck(not fake.writes(),"UI denies start-existing without preflight and consent")
                with page.expect_response(lambda r:r.url.endswith("/api/v21_existing_n8n_preflight")) as response:preflight.click()
                r=response.value.json();ck(r["verified"] and r["safe_to_start"] and not fake.writes(),"UI New API preflight exact fixture identity, no writes")
                page.get_by_text("Autorizo iniciar apenas o container existente mostrado acima, sem criar outra instância.",exact=True).click()
                with page.expect_response(lambda r:r.url.endswith("/api/v21_existing_n8n_start")) as response:start_button.click()
                r=response.value.json();ck(r["started"] and r["health"] and len(fake.writes())==1 and fake.writes()[0][0]=="start","UI confirmation leads to scoped fake start only, verified readback")
            ck(page.get_by_label("Canal deste chat",exact=True).input_value()=="telegram","real UI loaded persisted per-project channel")
            page.locator("fieldset").filter(has=page.get_by_text("clima · Bloco final",exact=True)).get_by_label("Casas decimais",exact=True).select_option("2")
            with page.expect_response(lambda r:r.url.endswith("/api/v32_project_n8n_save")) as saved_response: page.get_by_role("button",name="Salvar configuração n8n do projeto",exact=True).click()
            assert saved_response.value.status==200
            page.get_by_text("Nenhuma chave armazenada no CCS.",exact=True).wait_for()
            page.get_by_role("button",name="Simular este chat",exact=True).wait_for()
            page.get_by_role("button",name="Simular este chat",exact=True).click()
            page.get_by_text("24.60°C",exact=False).wait_for(timeout=10000)
            ck(True,"actual UI saves and simulates edited transformation")
            page.get_by_role("button",name="Compilar fluxograma deste chat",exact=True).click()
            page.get_by_role("button",name="Preparar conectores do fluxo atual",exact=True).click()
            page.get_by_label("Origem da credencial · Telegram",exact=True).select_option("new")
            page.get_by_label("Origem da credencial · OpenWeather (appid)",exact=True).select_option("new")
            page.get_by_label("Segredo da nova credencial · Telegram",exact=True).fill(SECRETS["telegramApi"])
            page.get_by_label("Segredo da nova credencial · OpenWeather (appid)",exact=True).fill(SECRETS["httpQueryAuth"])
            page.get_by_label("Chave API n8n para esta operação",exact=True).fill(KEY)
            ck(page.get_by_label("Segredo da nova credencial · Telegram",exact=True).get_attribute("type")=="password" and page.get_by_label("Chave API n8n para esta operação",exact=True).get_attribute("type")=="password","actual UI credential/API fields masked")
            button=page.get_by_role("button",name="Exportar este chat para n8n",exact=True)
            before=len(requests);button.click();page.wait_for_timeout(100)
            ck(len(requests)==before,"actual UI denies export without confirmation checkbox")
            page.get_by_text("Autorizo criar este rascunho inativo e, se selecionadas, novas credenciais somente no n8n local. Revisei destinatário e dados.",exact=True).click()
            with page.expect_response(lambda r:r.url.endswith("/api/v32_project_n8n_export"),timeout=20000) as response:button.click()
            result=response.value.json();assert response.value.status==200,result
            ck(result["active"] is False and result["same_nodes"] and result["same_connections"] and result["project_id"]=="clima-br-telegram","actual user entry → project API → n8n fixture readback")
            if os.environ.get("CCS_NEW_API_SOURCE"):
                ck(result["new_api_operation"]=="ccs.project.compile" and result["new_api_status"]=="completed","actual UI uses pinned generic New API compile before REST fixture")
            ck(result["linked_connectors"]["httpQueryAuth"]["node_count"]==3 and result["linked_connectors"]["telegramApi"]["node_count"]>=3,"weather and Telegram references mapped from edited project")
            page.get_by_text("Abrir rascunho conferido no n8n",exact=True).wait_for()
            ck(page.get_by_label("Segredo da nova credencial · Telegram",exact=True).input_value()=="" and page.get_by_label("Chave API n8n para esta operação",exact=True).input_value()=="","actual UI clears secrets after send")
            ck(not errors and not any(v in page.inner_text("body") for v in [KEY,*SECRETS.values()]),"actual browser visible receipt has no secret or JS exceptions")
            page.screenshot(path=str(ROOT/"experiencias/projeto-n8n-20261224/prova-ui-fixture.png"),full_page=True)
            if "--mesas" in sys.argv:
                shotdir=ROOT/"experiencias/projeto-n8n-20261224"
                ck(page.locator("#desknav33 [data-desk]").count()==6 and page.locator("#nav button").count()==22,"six additive desks, all 22 original nav actions retained")
                page.locator("#desknav33").get_by_role("button",name="1 · Clientes e projetos",exact=True).click()
                page.get_by_text("Clima BR – Telegram",exact=True).wait_for()
                page.screenshot(path=str(shotdir/"mesa01-clientes-fixture.png"),full_page=True)
                page.locator("article").filter(has_text="Clima BR – Telegram").get_by_role("button",name="Abrir",exact=True).click()
                page.get_by_role("button",name="Biblioteca de dados",exact=True).click()
                page.get_by_role("heading",name="Biblioteca de dados · Clima BR – Telegram",exact=True).wait_for()
                page.get_by_text("empresa / nome",exact=False).wait_for()
                page.get_by_role("heading",name="Chats do mesmo cliente",exact=True).wait_for()
                current=call("abrir",{"id":"clima-br-telegram"})
                meta=call("v33_library_meta",{"id":"clima-br-telegram","rev":current["rev"]})
                ck(not meta["selected"] and not call("v33_library_context",{"id":"clima-br-telegram","rev":current["rev"]})["dados"]["empresa"]["nome"],"restricted library denies all unselected data")
                chosen=page.locator("#panel label").filter(has_text="empresa / nome").get_by_role("checkbox")
                chosen.check()
                with page.expect_response(lambda r:r.url.endswith("/api/v33_library_save")) as response:page.get_by_role("button",name="Salvar permissões deste chat",exact=True).click()
                current=response.value.json();assert response.value.status==200
                context=call("v33_library_context",{"id":"clima-br-telegram","rev":current["rev"]})
                ck(context["dados"]["empresa"]["nome"]=="Clima BR – Telegram" and len(context["selected"])==1,"selected field only persisted and returned")
                other=call("abrir",{"id":"catalogo-webhook"})
                call("v33_library_save",{"id":"catalogo-webhook","rev":other["rev"],"selected":context["selected"]},400)
                ck(not call("v33_library_context",{"id":"catalogo-webhook","rev":other["rev"]})["selected"],"other client cannot use selected field ID")
                page.get_by_text("Seleção guardada nesta revisão",exact=False).wait_for()
                page.screenshot(path=str(shotdir/"mesa01-biblioteca-fixture.png"),full_page=True)
                page.get_by_role("button",name="Abrir bancada com dados selecionados",exact=True).click()
                canvas=page.locator(".flowworkspace16 .canvas16");phone=page.locator(".sim20 .phone20");canvas.wait_for();phone.wait_for()
                bb=canvas.bounding_box();pb=phone.bounding_box()
                ck(bb and pb and bb["x"]+bb["width"]<=pb["x"]+2,"editor and customer phone preview visible simultaneously")
                page.get_by_label("Canal da prévia",exact=True).select_option("telegram")
                page.get_by_text("02 · Prévia Telegram",exact=True).wait_for()
                page.locator(".inspector16 textarea").fill("Mensagem nova de teste local.")
                page.get_by_role("button",name="Testar alterações do fluxo",exact=True).click()
                page.wait_for_timeout(500); assert "Mensagem nova de teste local." in page.locator(".phonelog20").inner_text()
                ck(True,"edited draft immediately replays in customer preview without saving first")
                before=page.locator("svg [data-node]").count()
                page.get_by_role("button",name="+ Novo bloco",exact=True).click()
                ck(page.locator("svg [data-node]").count()==before+1,"new visual block added in simultaneous workspace")
                page.screenshot(path=str(shotdir/"mesa02-construcao-fixture.png"),full_page=True)
                page.locator("#desknav33").get_by_role("button",name="3 · Fluxograma",exact=True).click()
                page.locator(".flowworkspace16 .canvas16").wait_for()
                page.screenshot(path=str(shotdir/"mesa03-fluxograma-fixture.png"),full_page=True)
                page.locator("#desknav33").get_by_role("button",name="4 · Conectores",exact=True).click()
                page.get_by_role("heading",name="Mesas do projeto · Clima BR – Telegram").wait_for()
                page.screenshot(path=str(shotdir/"mesa04-conectores-fixture.png"),full_page=True)
                page.locator("#desknav33").get_by_role("button",name="5 · Simulação",exact=True).click()
                page.locator(".phone20").wait_for()
                page.screenshot(path=str(shotdir/"mesa05-simulacao-fixture.png"),full_page=True)
                page.locator("#desknav33").get_by_role("button",name="6 · Publicação",exact=True).click()
                page.get_by_role("heading",name="Mesas do projeto · Clima BR – Telegram").wait_for()
                page.get_by_role("button",name="Compilar fluxograma deste chat",exact=True).click()
                page.get_by_text("New API: compilação verificada",exact=False).wait_for()
                page.screenshot(path=str(shotdir/"mesa06-publicacao-fixture.png"),full_page=True)
                if "--multichat" in sys.argv:
                    page.locator("#desknav33").get_by_role("button",name="1 · Clientes e projetos",exact=True).click()
                    page.get_by_label("Buscar clientes e chats",exact=True).fill("Chat Suporte fixture")
                    ck(page.get_by_text("Chat Suporte fixture",exact=True).is_visible() and not page.get_by_text("Catálogo Público – Webhook",exact=True).is_visible(),"customer/chat searchable in unified shell")
                    page.get_by_label("Buscar clientes e chats",exact=True).fill("")
                    page.locator("article").filter(has_text="Clima BR – Telegram").get_by_role("button",name="Abrir",exact=True).click()
                    page.get_by_role("button",name="Biblioteca de dados",exact=True).click()
                    page.get_by_role("heading",name="Chats do mesmo cliente",exact=True).wait_for()
                    page.get_by_role("button",name="Limpar seleção",exact=True).click()
                    page.get_by_label("Nome do novo chat",exact=True).fill("Chat interface fixture")
                    page.get_by_label("Identificador curto do novo chat",exact=True).fill("ui")
                    page.get_by_text("Criar chat independente somente com os campos/fontes acima selecionados.",exact=False).click()
                    with page.expect_response(lambda r:r.url.endswith("/api/v34_family_create"),timeout=20000) as response:page.get_by_role("button",name="Criar novo chat neste cliente",exact=True).click()
                    child=response.value.json();assert response.value.status==200
                    page.get_by_role("heading",name="Biblioteca de dados · Chat interface fixture",exact=True).wait_for()
                    ck(child["chat"]["dados"]["contatos"]["email"]=="" and child["chat_family_v34"]["parent_client_id"]=="clima-br-telegram","actual UI creates independent default-denied child chat")
                    page.get_by_role("heading",name="Chats do mesmo cliente",exact=True).wait_for()
                    page.screenshot(path=str(shotdir/"mesa01-multichat-fixture.png"),full_page=True)
                    legacy=page.get_by_role("button",name="Todas as ferramentas originais",exact=True)
                    ck(not page.locator("#nav").is_visible(),"legacy navigation compact by default")
                    legacy.click();ck(page.locator("#nav").is_visible() and page.locator("#nav button").count()==22,"legacy navigation expands with all tools")
                    page.get_by_role("button",name="Modo aula",exact=True).click()
                    page.locator("dialog[open]").wait_for();ck(True,"Academy opens in new shared shell")
                    page.keyboard.press("Escape")
                if "--state-machine" in sys.argv:
                    page.locator("#desknav33").get_by_role("button",name="1 · Clientes e projetos",exact=True).click()
                    page.locator("article").filter(has_text="Chat Suporte fixture").get_by_role("button",name="Abrir",exact=True).click()
                    page.locator("#desknav33").get_by_role("button",name="4 · Conectores",exact=True).click()
                    page.get_by_role("heading",name="Pré-validação multi-turn · máquina de estados",exact=True).wait_for()
                    page.get_by_role("button",name="Iniciar sessão multi-turn",exact=True).click()
                    page.get_by_role("button",name="1. Premium",exact=True).click()
                    page.get_by_role("button",name="1. Especial",exact=True).click()
                    page.get_by_text("Atendimento especial",exact=False).wait_for()
                    ck(page.get_by_role("button",name="Exportar este chat para n8n",exact=True).count()==0,"real UI validates multi-turn but blocks publication")
                    page.screenshot(path=str(shotdir/"mesa04-multiturn-fixture.png"),full_page=True)
                ck(not errors,"all six actual desk screens rendered without JavaScript errors")
            browser.close()
    for file in Path(td).rglob("*.json"):
        data=file.read_text(encoding="utf-8")
        assert not any(v in data for v in [KEY,*SECRETS.values()])
    ck(True,"all persisted CCS JSON checked free of synthetic credentials/API key")
    ck(not any("activate" in path for _,path in requests),"no activation endpoint invoked")
    demo=ROOT/"experiencias/projeto-n8n-20261224"
    # Export sanitized actual API-created project snapshots only from temporary fixture data.
    for project in ("clima-br-telegram","catalogo-webhook"):
        saved=call("abrir",{"id":project});(demo/(project+".json")).write_text(json.dumps(saved,ensure_ascii=False,indent=2),encoding="utf-8")
    (demo/"clima-workflow-fixture.json").write_text(json.dumps(newer["workflow"],ensure_ascii=False,indent=2),encoding="utf-8")
    (demo/"catalogo-workflow-fixture.json").write_text(json.dumps(q["workflow"],ensure_ascii=False,indent=2),encoding="utf-8")
    report={"passed":len(CHECKS),"checks":CHECKS,"scope":("Actual local CCS HTTP API, UI headless browser and persisted revisions; independent n8n REST fixture, no live provider." if "--ui" in sys.argv else "Actual local CCS HTTP API and persisted client revisions, independent n8n REST fixture (no live provider); UI code syntax verified separately, not rendered."),"initial":{"nodes":len(p["workflow"]["nodes"]),"edges":sum(len(g) for c in p["workflow"]["connections"].values() for g in c["main"])},"edited":{"nodes":len(newer["workflow"]["nodes"]),"edges":sum(len(g) for c in newer["workflow"]["connections"].values() for g in c["main"])},"second":{"nodes":len(q["workflow"]["nodes"]),"edges":sum(len(g) for c in q["workflow"]["connections"].values() for g in c["main"])}}
    (demo/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8");print(json.dumps(report,ensure_ascii=False))
    app.shutdown();app.server_close();app_thread.join(timeout=5)
finally: firebase.shutdown();firebase.server_close();th.join(timeout=5)
