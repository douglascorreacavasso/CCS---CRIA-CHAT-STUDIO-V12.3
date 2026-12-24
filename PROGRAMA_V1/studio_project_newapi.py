"""CCS saved-project preflight via pinned New API. No credentials or Docker operations."""
from __future__ import annotations
import hashlib,importlib.util,json,re,secrets,sys,threading,time,urllib.request,urllib.error
from pathlib import Path

PIN="4177b2dec6f8b81cebee858126e3810c359b3be5"
OP="ccs.project.compile"

def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def load(path):
    path=Path(path).resolve()
    if not path.is_file():raise ValueError("Fonte operacional New API não localizada.")
    raw=path.read_bytes()
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=PIN:raise ValueError("Fonte New API diverge do pin aprovado.")
    name="ccs_project_newapi_"+secrets.token_hex(8)
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod
    try:spec.loader.exec_module(mod)
    except BaseException:sys.modules.pop(name,None);raise
    return mod,name

def session(source,project,compiler):
    api,name=load(source);pid=project["chat"]["id"];revision=project["rev"]
    schema=api.object_schema({
      "project_id":{"type":"string","minLength":1,"maxLength":120,"pattern":"[a-zA-Z0-9_-]+"},
      "revision":{"type":"integer","minimum":1},
      "expected_digest":{"type":"string","pattern":"(?:[0-9a-f]{64}|)","maxLength":64}
    })
    def run(payload,ctx):
        if ctx.cancel.is_set():raise ValueError("Operação cancelada.")
        if payload["project_id"]!=pid or payload["revision"]!=revision:raise ValueError("Projeto ou revisão não corresponde à sessão autorizada.")
        result=compiler()
        if result["revision"]!=revision or (payload["expected_digest"] and result["digest"]!=payload["expected_digest"]):raise ValueError("Digest divergente; compile a revisão novamente.")
        if result["workflow"].get("active") is not False or any("credentials" in n for n in result["workflow"]["nodes"]):raise ValueError("Rascunho contém configuração não permitida.")
        envelope={"project_id":pid,**result,"new_api_operation":OP,"new_api_status":"completed","source_blob":PIN}
        # Preserve the pinned New API result limit. For large deterministic graphs,
        # the job still executes the compiler and returns an exact full-envelope receipt.
        wire=api.encode(envelope)
        if len(wire)>api.MAX_RESULT:
            if len(wire)>1_000_000:raise ValueError("Grafo acima do limite CCS.")
            return {"project_id":pid,"revision":revision,"digest":result["digest"],"new_api_operation":OP,"new_api_status":"completed","source_blob":PIN,"result_kind":"digest_only","envelope_sha256":hashlib.sha256(canonical(envelope)).hexdigest(),"wire_size":len(wire)}
        return envelope
    operation=api.Operation(OP,"Compilar revisão salva de um projeto CCS",schema,run,False,"CCS project snapshot; no credential inputs or writes")
    server=api.LocalServer(0,operations=[operation],scope=[OP]);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    return server,thread,name

def request(server,route,body=None):
    req=urllib.request.Request(f"http://127.0.0.1:{server.server_port}"+route,data=None if body is None else canonical(body),headers={"Authorization":"Bearer "+server.token,"Content-Type":"application/json"})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=5) as r:return json.loads(r.read())

def submit(server,payload,operation=OP):
    job=request(server,"/api/jobs",{"operation":operation,"input":payload})
    if not re.fullmatch("[a-f0-9]{24}",job["id"]):raise ValueError("Recibo New API inválido.")
    for _ in range(200):
        result=request(server,"/api/jobs/"+job["id"])
        if result.get("status") not in ("queued","running"):return result
        time.sleep(.1)
    raise ValueError("New API excedeu o prazo de compilação.")

def close(server,thread,name):
    server.shutdown();server.server_close();thread.join(timeout=5);sys.modules.pop(name,None)

def compile(source,project,compiler,expected_digest=""):
    server,thread,name=session(source,project,compiler)
    try:
        ops=request(server,"/api/capabilities").get("operations",[])
        if len(ops)!=1 or ops[0]["id"]!=OP or ops[0]["mutates"] is not False:raise ValueError("Contrato New API divergente.")
        payload={"project_id":project["chat"]["id"],"revision":project["rev"],"expected_digest":expected_digest}
        job=submit(server,payload)
        if job.get("status")!="completed":raise ValueError("New API recusou a compilação; revise projeto, revisão e digest.")
        result=job["result"]
        if result.get("result_kind")=="digest_only":
            # Recompile the same saved revision with the same compiler. Never trust
            # a large graph that differs from the scoped New API job.
            receipt=result
            if (set(receipt)!={"project_id","revision","digest","new_api_operation","new_api_status","source_blob","result_kind","envelope_sha256","wire_size"} or
                receipt["project_id"]!=payload["project_id"] or receipt["revision"]!=payload["revision"] or receipt["source_blob"]!=PIN or
                receipt["new_api_operation"]!=OP or receipt["new_api_status"]!="completed" or type(receipt["wire_size"]) is not int or not 32768<receipt["wire_size"]<=1_000_000):
                raise ValueError("Recibo resumido New API inválido.")
            local=compiler()
            if local["revision"]!=payload["revision"] or local["workflow"].get("active") is not False or any("credentials" in n for n in local["workflow"]["nodes"]):
                raise ValueError("Recompilação local fora do escopo.")
            result={"project_id":payload["project_id"],**local,"new_api_operation":OP,"new_api_status":"completed","source_blob":PIN}
            wire=json.dumps(result,ensure_ascii=True,allow_nan=False,separators=(",",":")).encode()
            if (receipt["digest"]!=result["digest"] or receipt["wire_size"]!=len(wire) or
                receipt["envelope_sha256"]!=hashlib.sha256(canonical(result)).hexdigest()):
                raise ValueError("Recompilação local divergiu do recibo New API.")
            result["new_api_result_kind"]="digest_only_verified"
        # Independent verification of the exact canonical digest in the returned graph.
        check=hashlib.sha256(canonical({"revision":result["revision"],"workflow":result["workflow"],"config":result["config"]})).hexdigest()
        if result["project_id"]!=payload["project_id"] or result["revision"]!=payload["revision"] or check!=result["digest"] or (expected_digest and check!=expected_digest):raise ValueError("Comprovante New API divergente.")
        return result
    finally:close(server,thread,name)


N8N_PIN="ff09e51b76f89328fa293342508c0cd8151cb90a"
def load_n8n(path):
    path=Path(path).resolve()
    if not path.is_file():raise ValueError("Fonte verificadora New API n8n não encontrada.")
    raw=path.read_bytes()
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=N8N_PIN:raise ValueError("Pin do verificador New API n8n divergente.")
    name="ccs_n8n_pinned_"+secrets.token_hex(8);spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod
    try:spec.loader.exec_module(mod)
    except BaseException:sys.modules.pop(name,None);raise
    return mod,name

def verifier(source,verifier_source,key,preflight):
    """Prepare a read-only scoped New API verification after import. Key is closure-only."""
    api,api_name=load(source);module,name=load_n8n(verifier_source)
    # Do not import if the expected dedicated local host is unavailable or identity diverges.
    status=module.status(preflight)
    if status.get("identity_verified") is not True or status.get("health") is not True:
        sys.modules.pop(api_name,None);sys.modules.pop(name,None)
        raise ValueError("Instância n8n dedicada não confirmada; nenhuma importação executada.")
    def check(workflow_id,graph_sha,credential_ids):
        server=None;thread=None
        try:
            server=module.session(preflight,key,workflow_id,graph_sha,credential_ids,api=api)
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            job=submit(server,{"workflow_id":workflow_id,"expected_graph_sha256":graph_sha},operation="ccs.n8n.verify_workflow")
            if job.get("status")!="completed":raise ValueError("New API não confirmou o readback.")
            result=job["result"]
            if result.get("draft_verified") is not True or result.get("workflow_id")!=workflow_id or result.get("graph_sha256")!=graph_sha or result.get("active") is not False:raise ValueError("Readback New API divergente.")
            return {"new_api_readback_status":"completed","new_api_readback_graph_sha256":graph_sha,"new_api_readback_source_blob":N8N_PIN,"ready_for_telegram":False}
        except (OSError,urllib.error.URLError,KeyError,TypeError) as exc:raise ValueError("Readback New API indisponível; confira o rascunho antes de repetir.") from None
        finally:
            if server is not None:server.shutdown();server.server_close()
            if thread is not None:thread.join(timeout=5)
            sys.modules.pop(api_name,None);sys.modules.pop(name,None)
    check.close=lambda:(sys.modules.pop(api_name,None),sys.modules.pop(name,None))
    return check
