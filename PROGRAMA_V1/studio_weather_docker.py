"""Explicit opt-in, fixed CCS weather draft → pinned New API → local n8n Docker.
No credentials, no external calls, no arbitrary workflow or command inputs.
"""
from __future__ import annotations
import hashlib,importlib.util,json,os,pathlib,re,secrets,shutil,subprocess,sys,tempfile,threading,time,urllib.request

CONTAINER="n8n-pos-clima"
PORT_MAPPING="127.0.0.1:5679"
N8N_VERSION="2.27.5"
DOCKER_HOST="npipe:////./pipe/dockerDesktopLinuxEngine"
CCS_SHA="0c12e38ed47e609efbadd8ced4f0c9e352c24e71db48cf429d6ac9bc7a60762f"
NEWAPI_BLOB="4177b2dec6f8b81cebee858126e3810c359b3be5"
OP="ccs.weather.generate"
ID_RE=re.compile(r"ccsWeatherUi[a-f0-9]{12}")
NODE_TYPES={"n8n-nodes-base."+x for x in ("telegramTrigger","telegram","httpRequest","code","if","set")}
LOCK=threading.Lock()

def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")

def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
def file_sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(p):
    b=p.read_bytes();return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()

def generate_native(core, ctx):
    if ctx.cancel.is_set():raise ValueError("Operação cancelada")
    if file_sha(core)!=CCS_SHA:raise ValueError("Motor CCS diverge do pin aprovado")
    node=shutil.which("node")
    if not node:raise ValueError("Node.js local indisponível")
    # The code and model are constants, not fields received from the client.
    cmd=[node,"-e","const A=require(process.argv[1]);const w=A.n8nBuild('weather',{id:'demo'});A.validateWorkflow(w);process.stdout.write(JSON.stringify({workflow:w,native_tests:A.testAll()}));",str(core)]
    r=subprocess.run(cmd,capture_output=True,check=True,timeout=15,shell=False,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    result=json.loads(r.stdout);validate_weather(result["workflow"])
    result["workflow_sha256"]=digest(result["workflow"]);result["source_sha256"]=CCS_SHA
    if result["native_tests"]<595:raise ValueError("Regressão no motor CCS")
    return result

def validate_weather(w):
    if not isinstance(w,dict) or set(w)!={"name","nodes","connections","active","settings","pinData","tags"} or w["active"] is not False or w["pinData"]!={} or w["tags"]!=[]:
        raise ValueError("Apenas o rascunho inativo e sem dados fixados do modelo clima")
    if w["name"]!="CCS demo — weather" or w["settings"]!={"executionOrder":"v1"}:raise ValueError("Modelo de clima inválido")
    nodes=w["nodes"]
    if not isinstance(nodes,list) or len(nodes)!=16:raise ValueError("Esperados 16 nós do modelo CCS clima")
    if any(not isinstance(n,dict) or "credentials" in n or n.get("type") not in NODE_TYPES for n in nodes):raise ValueError("Tipo de nó ou credencial não permitido")
    names={n.get("name") for n in nodes};ids={n.get("id") for n in nodes}
    if len(names)!=16 or len(ids)!=16 or None in names or None in ids:raise ValueError("Nós repetidos ou inválidos")
    con=w["connections"];edges=0
    if not isinstance(con,dict):raise ValueError("Conexões inválidas")
    for name, branches in con.items():
        if name not in names or set(branches)!={"main"}:raise ValueError("Origem inválida")
        for branch in branches["main"]:
            for item in branch:
                if item.get("node") not in names or item.get("type")!="main" or item.get("index")!=0:raise ValueError("Destino inválido")
                edges+=1
    if edges!=19:raise ValueError("Esperadas 19 conexões")
    reachable=set();todo=[nodes[0]["name"]]
    while todo:
        name=todo.pop()
        if name in reachable:continue
        reachable.add(name)
        todo.extend(item["node"] for branch in con.get(name,{}).get("main",[]) for item in branch)
    if reachable!=names:raise ValueError("Grafo desconectado")
    # Input supplied by UI must be identical to the trusted generation below;
    # validation alone does not authorize arbitrary Code/HTTP nodes.
    return w

def newapi_generate(core,source):
    if not source.is_file() or blob(source)!=NEWAPI_BLOB:raise ValueError("Fonte New API pinada não encontrada ou divergente; configure somente a candidata operacional autorizada")
    spec=importlib.util.spec_from_file_location("ccs_pinned_newapi",source)
    api=importlib.util.module_from_spec(spec);sys.modules[spec.name]=api;spec.loader.exec_module(api)
    operation=api.Operation(OP,"Modelo clima CCS fixo",api.object_schema({"model":{"type":"string","enum":["weather"]}}),lambda p,ctx:generate_native(core,ctx),False,"CCS pinado; modelo fixo")
    server=api.LocalServer(0,operations=[operation],scope=[OP])
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    def request(route,body=None):
        req=urllib.request.Request(f"http://127.0.0.1:{server.server_port}"+route,data=None if body is None else canonical(body),headers={"Authorization":"Bearer "+server.token,"Content-Type":"application/json"})
        # Ignore environment proxy settings even when loopback proxy exclusions are unusual.
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=5) as response:return json.loads(response.read())
    try:
        capabilities=request("/api/capabilities")
        if len(capabilities.get("operations",[]))!=1 or capabilities["operations"][0]["id"]!=OP:raise ValueError("Contrato New API divergente")
        job=request("/api/jobs",{"operation":OP,"input":{"model":"weather"}})
        if not re.fullmatch(r"[a-f0-9]{24}",job["id"]):raise ValueError("Recibo New API inválido")
        for _ in range(200):
            result=request("/api/jobs/"+job["id"])
            if result.get("status") not in ("queued","running"):break
            time.sleep(.1)
        if result.get("status")!="completed":raise ValueError("New API não concluiu a geração")
        v=result["result"];validate_weather(v["workflow"])
        if digest(v["workflow"])!=v["workflow_sha256"]:raise ValueError("Recibo New API não confere")
        return v
    finally:
        server.shutdown();server.server_close();thread.join(timeout=5)

def docker_call(*args,timeout=35,stdin=None):
    exe=shutil.which("docker")
    if not exe:raise ValueError("Docker CLI não localizado; nenhuma permissão será alterada")
    try:r=subprocess.run([exe,"--host",DOCKER_HOST,*args],capture_output=True,input=stdin,timeout=timeout,shell=False,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    except (OSError,subprocess.TimeoutExpired):raise ValueError("Docker indisponível ou tempo limite; confira a instância antes de tentar outra vez")
    if r.returncode:
        stderr=r.stderr.decode("utf-8","replace").lower()
        if "permission denied" in stderr or "access is denied" in stderr:return_error="Acesso Docker negado. Nenhuma permissão foi concedida; utilize o transporte REST com chave local ou autorize a execução no ambiente."
        else:return_error="Docker recusou o comando fixo. Confira o editor antes de repetir; nenhuma ativação foi solicitada."
        raise ValueError(return_error)
    return r.stdout.decode("utf-8","replace").strip()

def import_fixed(w,root,run=docker_call,make_id=lambda:"ccsWeatherUi"+secrets.token_hex(6)):
    validate_weather(w)
    if run("port",CONTAINER,"5678/tcp")!=PORT_MAPPING:raise ValueError("Destino não é a instância local dedicada na porta 5679")
    if run("exec",CONTAINER,"n8n","--version").splitlines()[-1]!=N8N_VERSION:raise ValueError("Versão n8n ainda não homologada para este corredor")
    before=set(run("exec",CONTAINER,"n8n","list:workflow","--onlyId").splitlines())
    ident=make_id()
    if not ID_RE.fullmatch(ident) or ident in before:raise ValueError("ID já existe/inválido; nenhum workflow sobrescrito")
    root=pathlib.Path(root);root.mkdir(parents=True,exist_ok=True)
    remote_in="/tmp/"+ident+"-in.json";remote_out="/tmp/"+ident+"-out.json"
    # Create a new private test directory and use only internal ID-derived remote paths.
    with tempfile.TemporaryDirectory(prefix="weather-",dir=root) as tmp:
        src=pathlib.Path(tmp)/"input.json";dst=pathlib.Path(tmp)/"readback.json"
        src.write_bytes(canonical({**w,"id":ident}))
        copied=False
        try:
            copied=True
            run("exec","-i",CONTAINER,"tee",remote_in,stdin=src.read_bytes())
            # Redo the identity check immediately before the write, not after.
            if ident in set(run("exec",CONTAINER,"n8n","list:workflow","--onlyId").splitlines()):raise ValueError("ID apareceu durante preparo; nada importado")
            run("exec",CONTAINER,"n8n","import:workflow","--input="+remote_in,timeout=50)
            run("exec",CONTAINER,"n8n","export:workflow","--id="+ident,"--output="+remote_out,timeout=40)
            run("cp",CONTAINER+":"+remote_out,str(dst))
            data=json.loads(dst.read_bytes())
            got=data[0] if isinstance(data,list) and len(data)==1 else data
            after=set(run("exec",CONTAINER,"n8n","list:workflow","--onlyId").splitlines())
            if not isinstance(got,dict) or got.get("id")!=ident or got.get("active") is not False or got.get("nodes")!=w["nodes"] or got.get("connections")!=w["connections"] or ident not in after or not before<=after or any("credentials" in n for n in got["nodes"]):
                raise ValueError("Importação sem confirmação completa. Confira o editor antes de repetir; não ativar.")
            graph={"nodes":w["nodes"],"connections":w["connections"]}
            receipt={"id":ident,"name":w["name"],"active":False,"version":N8N_VERSION,"node_count":16,"edge_count":19,"credentials":0,"same_nodes":True,"same_connections":True,"previous_ids_preserved":True,"graph_sha256":digest(graph),"workflow_sha256":digest(w),"url":"http://localhost:5679/workflow/"+ident}
            return receipt
        finally:
            if copied:
                # Only remove these two own temporary files, never any workflow.
                try:run("exec",CONTAINER,"rm","-f","--",remote_in,remote_out)
                except ValueError:pass

def handle(body):
    if os.environ.get("CCS_ENABLE_WEATHER_DOCKER")!="1":raise ValueError("Corredor Docker não habilitado nesta sessão. Use exportação JSON ou REST oficial com chave local.")
    if not isinstance(body,dict) or set(body)!={"confirmed","workflow"} or body["confirmed"] is not True:raise ValueError("Confirmação explícita obrigatória")
    expected=validate_weather(body["workflow"])
    api_path=os.environ.get("CCS_NEW_API_SOURCE")
    if not api_path:raise ValueError("Configure a fonte operacional New API pinada da sessão")
    data_dir=os.environ.get("CRIA_CHAT_DATA")
    if not data_dir:raise ValueError("Defina diretório dedicado da sessão CCS para comprovantes e temporários")
    if not LOCK.acquire(False):raise ValueError("Importação já em andamento")
    try:
        core=pathlib.Path(__file__).resolve().parent/"studio"/"automation_core.js"
        generated=newapi_generate(core,pathlib.Path(api_path).resolve())
        if canonical(expected)!=canonical(generated["workflow"]):raise ValueError("Workflow UI não corresponde à geração New API pinada; nada enviado")
        receipt=import_fixed(generated["workflow"],pathlib.Path(data_dir)/"weather-docker-qa")
        receipt.update({"new_api_operation":OP,"new_api_status":"completed","native_tests":generated["native_tests"],"source_sha256":CCS_SHA,"new_api_blob":NEWAPI_BLOB})
        return receipt
    finally:LOCK.release()

