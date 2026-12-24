"""CCS n8n REST connector candidate. Secrets travel only to the selected loopback vault.
No persistent CCS secrets, activation, workflow overwrite, Docker, or external provider call.
"""
from __future__ import annotations
import copy
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import quote

ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
MODELS = {"weather", "faq-webhook", "faq-telegram", "https", "openapi-read"}
TYPES = {"telegramApi", "httpQueryAuth", "httpHeaderAuth"}
ID_RE = re.compile(r"[A-Za-z0-9_-]{1,80}")
KEY_RE = re.compile(r"[A-Za-z0-9_.=-]{8,4096}")
NAME_RE = re.compile(r"[\w .-]{1,80}", re.UNICODE)
BASE = "n8n-nodes-base."
WEATHER_ENDPOINTS = {"https://api.openweathermap.org/geo/1.0/direct", "https://api.openweathermap.org/data/2.5/weather"}
ENV_APPID = "={{ $env.OPENWEATHER_API_KEY }}"

def fail(msg="Configuração de conectores inválida. Revise os campos."):
    raise ValueError(msg)

def destination(port, key):
    if type(port) is not int or port not in (5678, 5679): fail("Somente n8n local, portas 5678/5679.")
    if not isinstance(key, str) or not KEY_RE.fullmatch(key): fail("Chave API n8n inválida.")

def api(port, key, method, path, data=None):
    destination(port, key)
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=15)
    try:
        raw = None if data is None else json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf-8")
        conn.request(method, "/api/v1/" + path, body=raw, headers={
            "X-N8N-API-KEY": key, "Content-Type": "application/json", "Accept": "application/json"
        })
        response = conn.getresponse()
        content = response.read(1_000_001)
        if response.status not in (200, 201) or len(content) > 1_000_000:
            fail("n8n recusou " + method + " (" + str(response.status) + "). Confira versão, chave e permissões.")
        # Provider errors/bodies can contain private data; do not echo.
        return json.loads(content)
    except (http.client.HTTPException, OSError, UnicodeError, json.JSONDecodeError):
        fail("Falha na resposta n8n. Confira o editor antes de repetir.")
    finally:
        conn.close()

def safe_metadata(row, expected=None):
    if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not ID_RE.fullmatch(row["id"]):
        fail("Recibo de credencial inválido.")
    if not isinstance(row.get("name"), str) or not row["name"].strip() or len(row["name"]) > 120 or any(ord(c) < 32 for c in row["name"]):
        fail("Nome de credencial inválido.")
    if row.get("type") not in TYPES or (expected and row["type"] != expected):
        fail("Tipo de credencial não corresponde ao conector.")
    return {k: row[k] for k in ("id", "name", "type")}

def inventory(port, key):
    result = []
    cursor = None
    seen = set()
    for _ in range(10):
        page = api(port, key, "GET", "credentials?limit=100" + ("&cursor=" + quote(cursor, safe="") if cursor else ""))
        if not isinstance(page, dict) or not isinstance(page.get("data"), list):
            fail("Catálogo de credenciais indisponível; verifique a API oficial desta versão.")
        for row in page["data"]:
            if isinstance(row, dict) and row.get("type") in TYPES:
                item = safe_metadata(row)
                if item["id"] in seen: fail("Catálogo duplicado; revise a instância.")
                seen.add(item["id"]); result.append(item)
        cursor = page.get("nextCursor")
        if not cursor: return result
        if not isinstance(cursor, str) or len(cursor) > 2048: fail("Paginação inválida.")
    fail("Catálogo excedeu limite seguro. Use ID específico no editor n8n.")

def regenerate(spec, supplied):
    if not isinstance(spec, dict) or spec.get("model") not in MODELS:
        fail("Modelo não homologado para conectores.")
    model = spec["model"]
    if model == "openapi-read":
        if set(spec) != {"model", "plan"}: fail()
    else:
        if set(spec) != {"model", "chat", "cfg"} or not isinstance(spec["chat"], dict) or not isinstance(spec["cfg"], dict): fail()
        if set(spec["chat"]) - {"id", "dados"} or set(spec["cfg"]) - {"url", "param", "field"}: fail()
        if "dados" in spec["chat"] and (not isinstance(spec["chat"]["dados"], dict) or set(spec["chat"]["dados"]) != {"faq"}): fail()
    # Regenerate the trusted CCS graph with no credentials from the browser.
    script = """
const fs=require('fs'),A=require(process.argv[1]),X=require(process.argv[2]),M=require(process.argv[3]);
try{
 const s=JSON.parse(fs.readFileSync(0,'utf8'));
 if(X.audit(s).length)throw Error('secret');
 const w=s.model==='openapi-read'?M.compile(M.validate(s.plan),X):A.n8nBuild(s.model,s.chat,s.cfg);
 A.validateWorkflow(w);
 if(X.audit(w).length)throw Error('secret');
 process.stdout.write(JSON.stringify(w));
}catch(e){process.exit(2)}
"""
    node = shutil.which(os.environ.get("CRIA_CHAT_NODE", "node"))
    if not node: fail("Motor Node.js do CCS indisponível.")
    try:
        res = subprocess.run([node, "-e", script, str(ROOT/"studio/automation_core.js"), str(ROOT/"studio/interchange_core.js"), str(ROOT/"studio/api_core.js")],
                             input=json.dumps(spec, ensure_ascii=False,allow_nan=False).encode(), capture_output=True, timeout=15,
                             shell=False, creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        if res.returncode: fail("Modelo não recompilável ou dados sensíveis: revise o plano antes de exportar.")
        trusted = json.loads(res.stdout)
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
        fail("Motor CCS não confirmou a recompilação.")
    if trusted != supplied:
        fail("O rascunho mudou desde a geração. Gere novamente; nenhum conector foi enviado.")
    return trusted

def requirements(workflow):
    mapping = {}
    for node in workflow["nodes"]:
        t = node["type"]; p = node.get("parameters", {})
        connector = None
        if t == BASE+"httpRequest":
            # Only the literal approved environment reference may be exported
            # and exclusively as the appid query param on official HTTPS GETs.
            rows = p.get("queryParameters", {}).get("parameters", [])
            env_rows = [row for row in rows if isinstance(row, dict) and (str(row.get("name","")).lower()=="appid" or "$env" in str(row.get("name","")) or "$env" in str(row.get("value","")))]
            if env_rows:
                if (env_rows != [{"name":"appid","value":ENV_APPID}] or
                    p.get("url") not in WEATHER_ENDPOINTS or p.get("method")!="GET" or
                    p.get("sendQuery") is not True or p.get("authentication")!="none" or
                    "genericAuthType" in p or p.get("options",{}).get("redirect",{}).get("redirect",{}).get("followRedirects") is not False):
                    fail("Appid deve ser referência fixa OpenWeather em GET oficial sem redirecionamentos.")
        if t in (BASE+"telegram", BASE+"telegramTrigger"): connector = "telegramApi"
        elif t == BASE+"httpRequest" and p.get("authentication") == "genericCredentialType":
            if p.get("genericAuthType") != "httpQueryAuth" or p.get("url") not in (
              "https://api.openweathermap.org/geo/1.0/direct", "https://api.openweathermap.org/data/2.5/weather"):
                fail("HTTP autenticado fora do modelo OpenWeather aprovado.")
            connector = "httpQueryAuth"
        elif t == BASE+"webhook":
            if p.get("authentication") != "headerAuth": fail("Webhook sem Header Auth.")
            connector = "httpHeaderAuth"
        elif p.get("authentication") not in (None, "none"):
            fail("Autenticação desconhecida.")
        if connector:
            mapping.setdefault(connector, []).append(node["name"])
    return mapping

def prepare_bindings(req, bindings):
    if not isinstance(bindings, dict) or set(bindings) != set(req):
        fail("Configure exatamente os conectores exigidos pelo fluxo.")
    prepared = {}
    for typ, b in bindings.items():
        if not isinstance(b,dict): fail()
        if b.get("mode") == "existing":
            if set(b) != {"mode","id"} or not isinstance(b["id"], str) or not ID_RE.fullmatch(b["id"]): fail("ID de credencial existente inválido.")
            prepared[typ] = ("existing", b["id"])
        elif b.get("mode") == "new":
            expected={"mode","name","secret"} | ({"header"} if typ=="httpHeaderAuth" else set())
            if set(b) != expected or not isinstance(b["name"], str) or not NAME_RE.fullmatch(b["name"]) or not b["name"].strip(): fail("Use nome identificável sem segredos.")
            secret = b["secret"]
            if not isinstance(secret,str) or not 8<=len(secret)<=1024 or secret.startswith("=") or any(ord(c)<32 or ord(c)==127 for c in secret): fail("Segredo inválido.")
            if typ=="telegramApi":
                if not re.fullmatch(r"[0-9]{6,16}:[A-Za-z0-9_-]{25,80}",secret): fail("Formato de token Telegram inválido.")
                data={"accessToken":secret}
            elif typ=="httpQueryAuth":
                if not re.fullmatch(r"[A-Fa-f0-9]{32}",secret): fail("Formato da chave OpenWeather inválido.")
                data={"name":"appid","value":secret}
            else:
                header=b["header"]
                if not isinstance(header,str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9-]{0,79}", header) or header.lower() in {"host","cookie","set-cookie","content-length","connection","x-n8n-api-key"}: fail("Cabeçalho de webhook inválido.")
                data={"name":header,"value":secret}
            if secret in b["name"]: fail("Não informe o segredo no nome.")
            prepared[typ] = ("new", {"name":b["name"],"type":typ,"data":data})
        else: fail("Selecione uma credencial existente ou crie uma nova.")
    return prepared

def import_connected(body):
    if body.get("confirmed") is not True: fail("Confirmação explícita obrigatória.")
    port,key=body.get("port"),body.get("key"); destination(port,key)
    workflow=regenerate(body.get("spec"),body.get("workflow"))
    return import_bound(workflow,body)

def import_bound(workflow,body,verify=None):
    """Internal use only: workflow already compiled from a trusted server-side project."""
    if body.get("confirmed") is not True: fail("Confirmação explícita obrigatória.")
    port,key=body.get("port"),body.get("key"); destination(port,key)
    req=requirements(workflow)
    prepared=prepare_bindings(req,body.get("bindings"))
    if not req: fail("Este modelo não possui conectores configuráveis.")
    # Preflight all existing IDs before creating anything. Never accept arbitrary credential references from input.
    resolved={}
    for typ,(mode,value) in prepared.items():
        if mode=="existing":
            resolved[typ]=safe_metadata(api(port,key,"GET","credentials/"+value),typ)
            if resolved[typ]["id"] != value: fail("Identidade da credencial existente divergente.")
    created=[]
    workflow_id=None
    try:
        for typ,(mode,value) in prepared.items():
            if mode=="new":
                result=safe_metadata(api(port,key,"POST","credentials",value),typ)
                if result["name"] != value["name"]: fail("Recibo da nova credencial divergente.")
                resolved[typ]=result; created.append(typ)
        # Bind only type and reference IDs, not credential data; the original portable graph is untouched.
        bound=copy.deepcopy(workflow)
        for typ,names in req.items():
            item=resolved[typ]
            for node in bound["nodes"]:
                if node["name"] in names:
                    node["credentials"]={typ:{"id":item["id"],"name":item["name"]}}
        body4={k:bound[k] for k in ("name","nodes","connections","settings")}
        receipt=api(port,key,"POST","workflows",body4)
        if not isinstance(receipt,dict) or not isinstance(receipt.get("id"),str) or not ID_RE.fullmatch(receipt["id"]):
            fail("Recibo de workflow inválido.")
        workflow_id=receipt["id"]
        actual=api(port,key,"GET","workflows/"+workflow_id)
        if (
            receipt.get("active") is not False or not isinstance(actual,dict)
            or actual.get("id") != workflow_id or actual.get("active") is not False
            or actual.get("nodes")!=bound["nodes"] or actual.get("connections")!=bound["connections"]
            or actual.get("name")!=bound["name"] or not isinstance(actual.get("settings"),dict)
            or any(actual["settings"].get(k)!=v for k,v in bound["settings"].items())
        ):
            fail("O n8n não confirmou o rascunho inativo e os conectores exatamente como enviados.")
        graph_sha=hashlib.sha256(json.dumps({"nodes":actual["nodes"],"connections":actual["connections"]},sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
        settings_sha=hashlib.sha256(json.dumps(bound["settings"],sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
        verification=verify(workflow_id,graph_sha,{typ:meta["id"] for typ,meta in resolved.items()}) if verify else {"new_api_readback_status":"not_configured"}
        return {**verification,"graph_sha256":graph_sha,"settings_sha256":settings_sha,"created":True,"id":workflow_id,"active":False,"same_nodes":True,"same_connections":True,"same_settings":True,"same_name":True,
                "node_count":len(bound["nodes"]),"edge_count":sum(len(b) for c in workflow["connections"].values() for b in c["main"]),
                "linked_connectors":{typ:{"node_count":len(names),"created_in_n8n":typ in created} for typ,names in req.items()},
                "url":"http://127.0.0.1:"+str(port)+"/workflow/"+workflow_id,
                "message":"Rascunho conferido; credenciais ficam no n8n. Não executado nem ativado."}
    except ValueError:
        # No auto rollback/delete, and no response bodies or secret-bearing error strings. Warn of possible partial writes.
        note="Criação pode ter sido parcial. Confira credenciais e workflows no editor antes de repetir."
        if workflow_id: note += " ID de workflow: "+workflow_id+"."
        if created: note += " Tipos novos confirmados: "+", ".join(created)+"."
        raise ValueError(note) from None
