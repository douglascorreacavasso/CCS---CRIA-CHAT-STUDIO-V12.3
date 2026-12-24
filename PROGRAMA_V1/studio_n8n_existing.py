"""Start only an approved existing n8n container, through scoped New API.

No create/run/pull/volume commands, no arbitrary container/command, no secrets.
"""
from __future__ import annotations
import hashlib,json,os,re,threading
import studio_project_newapi as B
from studio_weather_docker import docker_call
from studio_automation import health

NAME="n8n-pos-clima"
PROJECT="E:/POS_CHATBOT_CLIMA"
DATA=PROJECT+"/n8n-data"
FLOW=PROJECT+"/workflow-chatbot-telegram(2).json"
IMAGE="n8nio/n8n@sha256:d53243d06c7f7de81910ac922ff55ed4b58c9c3c761d7f2f8443d0567990def3"
PORT=5679
INSPECT="ccs.n8n.inspect_existing"
START="ccs.n8n.start_existing"
LOCK=threading.Lock()
FMT='[{{json .Id}},{{json .Name}},{{json .Config.Image}},{{json .Image}},{{json .State.Status}},{{json .Mounts}},{{json .HostConfig.PortBindings}}]'

def source_matches(got,expected):
    if not isinstance(got,str):return False
    got=got.replace("\\","/").lower()
    exp=expected.lower()
    linux=exp[0]+exp[2:]
    return got in (exp,"/run/desktop/mnt/host/"+linux,"/host_mnt/"+linux,"/mnt/host/"+linux)

def inspect(run=docker_call,check_health=health):
    # Exact fields only. Never dump environment, labels or arbitrary inspect output.
    try: ident,name,image,image_id,state,mounts,ports=json.loads(run("inspect","--type","container","--format",FMT,NAME,timeout=10))
    except (ValueError,TypeError):raise ValueError("Instância n8n autorizada não localizada ou inspeção indisponível.")
    if not isinstance(ident,str) or not re.fullmatch("[a-f0-9]{64}",ident) or name!="/"+NAME:
        raise ValueError("Identidade do container não corresponde ao compose aprovado.")
    if image!=IMAGE:
        if not isinstance(image_id,str) or not re.fullmatch("sha256:[a-f0-9]{64}",image_id):raise ValueError("Identidade imutável da imagem indisponível.")
        try: digests=json.loads(run("image","inspect","--format","{{json .RepoDigests}}",image_id,timeout=10))
        except (ValueError,TypeError):raise ValueError("Não foi possível confirmar digest da imagem local.")
        pin=IMAGE.split("@sha256:")[1]
        allowed={"n8nio/n8n@sha256:"+pin,"docker.io/n8nio/n8n@sha256:"+pin,"docker.n8n.io/n8nio/n8n@sha256:"+pin}
        if not isinstance(digests,list) or not any(d in allowed for d in digests):
            safe_image=image if isinstance(image,str) and re.fullmatch(r"[a-zA-Z0-9/:@._-]{1,200}",image) else "[não confirmada]"
            raise ValueError("Imagem local não corresponde ao digest do compose aprovado: "+safe_image)
    if state not in ("created","exited","running"):
        raise ValueError("Estado não permite início seguro.")
    if ports!={"5678/tcp":[{"HostIp":"127.0.0.1","HostPort":"5679"}]}:
        raise ValueError("Mapeamento de porta não corresponde ao destino local dedicado.")
    if not isinstance(mounts,list) or len(mounts)!=2:raise ValueError("Montagens divergentes do projeto autorizado.")
    by={m.get("Destination"):m for m in mounts}
    for dst,src,rw in (("/home/node/.n8n",DATA,True),("/workflow-clima.json",FLOW,False)):
        m=by.get(dst,{})
        if m.get("Type")!="bind" or m.get("RW") is not rw or not source_matches(m.get("Source"),src):
            raise ValueError("Montagem não corresponde ao projeto existente E:/POS_CHATBOT_CLIMA.")
    info={"container":NAME,"container_id":ident,"image":IMAGE,"state":state,"mount_data":DATA,"mount_workflow":FLOW,"port":PORT,"address":"127.0.0.1"}
    info["digest"]=hashlib.sha256(B.canonical(info)).hexdigest()
    info["health"]=check_health(PORT)
    info["safe_to_start"]=state in ("created","exited") and not info["health"]
    return info

def preflight(run=docker_call,check_health=health):
    try:return {"verified":True,**inspect(run,check_health)}
    except ValueError as exc:return {"verified":False,"safe_to_start":False,"reason":str(exc)}

def start(expected,confirmed,run=docker_call,check_health=health):
    if confirmed is not True or not isinstance(expected,str) or not re.fullmatch("[a-f0-9]{64}",expected):raise ValueError("Confirme a inspeção deste destino.")
    if not LOCK.acquire(False):raise ValueError("Operação já em curso.")
    try:
        before=inspect(run,check_health)
        if expected!=before["digest"]:raise ValueError("A identidade/estado mudou; refaça a inspeção.")
        if before["state"]=="running":return {**before,"started":False,"message":"Já em execução; nenhuma alteração."}
        if not before["safe_to_start"]:raise ValueError("Destino não permite início seguro.")
        # Only allowed write: start immutable ID. No run/create/volume/pull or overwrite.
        run("start",before["container_id"],timeout=12)
        after=inspect(run,check_health)
        if after["container_id"]!=before["container_id"] or after["state"]!="running":raise ValueError("Início não confirmado; consulte status antes de repetir.")
        return {**after,"started":True,"message":"Instância existente em execução; aguarde healthz se necessário."}
    finally:LOCK.release()

def handle(action,body,run=docker_call,check_health=health,source=None):
    source=source or os.environ.get("CCS_NEW_API_SOURCE")
    if not source:raise ValueError("Configure a fonte New API pinada.")
    if action=="v21_existing_n8n_preflight":
        if body!={}:raise ValueError("Inspeção do destino não aceita argumentos.")
        op_id=INSPECT;schema_fields={};handler=lambda p,c:preflight(run,check_health);payload={}
    elif action=="v21_existing_n8n_start":
        if set(body)!={"confirmed","digest"} or body["confirmed"] is not True:raise ValueError("Confirmação explícita obrigatória.")
        op_id=START;schema_fields={"confirmed":{"type":"boolean","enum":[True]},"digest":{"type":"string","pattern":"[a-f0-9]{64}","maxLength":64}}
        handler=lambda p,c:start(p["digest"],p["confirmed"],run,check_health);payload=body
    else:raise ValueError("Operação desconhecida.")
    api,module=B.load(source)
    op=api.Operation(op_id,"Verificar/iniciar apenas n8n existente com identidade pinada",api.object_schema(schema_fields),handler,op_id==START,"CCS allowlist local: no container or volume creation")
    server=api.LocalServer(0,operations=[op],scope=[op_id]);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        caps=B.request(server,"/api/capabilities")["operations"]
        if len(caps)!=1 or caps[0]["id"]!=op_id or caps[0]["mutates"]!=(op_id==START):raise ValueError("Escopo New API divergente.")
        job=B.submit(server,payload,operation=op_id)
        if job.get("status")!="completed":raise ValueError("New API recusou ou não confirmou o destino existente. Nenhuma criação é permitida.")
        return {**job["result"],"operation":op_id,"new_api_status":"completed"}
    finally:B.close(server,thread,module)
