"""Gerenciador n8n local isolado; sem instalação de Docker ou alteração de instâncias alheias."""
import http.client
import json
import os
import re
import shutil
import subprocess
import threading
import socket

NAME = "ccs-n8n-v1211"
VOLUME = "ccs_n8n_v1211_data"
LABEL = "io.ccs.managed"
OWNER = "automation-v1"
PORT = 5679
LOCK = threading.Lock()
JOB = {"state": "idle", "message": "Nenhuma operação iniciada"}

def docker(*args, timeout=15):
    exe = shutil.which("docker")
    if not exe:
        raise ValueError("Docker não encontrado. Instale pelo site oficial e inicie o serviço.")
    try:
        r = subprocess.run([exe, *args], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout, shell=False,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired):
        raise ValueError("Docker indisponível ou tempo limite atingido")
    if r.returncode:
        raise ValueError("Docker não concluiu a operação. Confira serviço, espaço e porta.")
    return r.stdout.strip()

def local_docker():
    host = os.environ.get("DOCKER_HOST", "")
    if host and not host.startswith(("unix://", "npipe://")):
        raise ValueError("Contexto Docker remoto bloqueado")
    endpoint = json.loads(docker("context", "inspect", "--format", "{{json .Endpoints.docker.Host}}"))
    if not isinstance(endpoint, str) or not endpoint.startswith(("unix://", "npipe://")):
        raise ValueError("Use somente contexto Docker local")
    return docker("info", "--format", "{{.ServerVersion}}")

def owned_container():
    rows = docker("container", "ls", "-a", "--filter", "name=^/" + NAME + "$", "--format", "{{.ID}}")
    if not rows:
        return False
    label = docker("inspect", "--format", '{{index .Config.Labels "io.ccs.managed"}}', NAME)
    if label != OWNER:
        raise ValueError("Nome reservado já utilizado por container não gerenciado pelo CCS")
    return True

def owned_volume():
    names = docker("volume", "ls", "--format", "{{.Name}}").splitlines()
    if VOLUME not in names:
        docker("volume", "create", "--label", LABEL + "=" + OWNER, VOLUME)
    if docker("volume", "inspect", "--format", '{{index .Labels "io.ccs.managed"}}', VOLUME) != OWNER:
        raise ValueError("Volume existente não pertence ao CCS")

def health(port):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        conn.request("GET", "/healthz")
        return conn.getresponse().status == 200
    except (OSError, http.client.HTTPException):
        return False
    finally:
        conn.close()

def occupied():
    with socket.socket() as sock:
        try:
            sock.bind(("127.0.0.1", PORT))
            return False
        except OSError:
            return True

def install(version):
    local_docker()
    image = "docker.n8n.io/n8nio/n8n:" + version
    if owned_container():
        if docker("inspect", "--format", "{{.Config.Image}}", NAME) != image:
            raise ValueError("Versão existente diferente; não será atualizada automaticamente. Faça backup e migração explícita.")
        docker("start", NAME, timeout=60)
        return "Instância existente iniciada. Confira healthz e a conta proprietária."
    if occupied():
        raise ValueError("Porta reservada ocupada por outro serviço")
    owned_volume()
    docker("run", "-d", "--name", NAME, "--label", LABEL + "=" + OWNER,
           "--publish", "127.0.0.1:5679:5678", "--mount",
           "type=volume,source=" + VOLUME + ",target=/home/node/.n8n",
           "-e", "GENERIC_TIMEZONE=America/Sao_Paulo", "-e", "TZ=America/Sao_Paulo",
           "-e", "N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true",
           "-e", "N8N_BLOCK_ENV_ACCESS_IN_NODE=true", image, timeout=900)
    return "Container criado. Confira healthz e conclua o primeiro acesso. Não houve publicação."

def stop():
    local_docker()
    if not owned_container():
        raise ValueError("Instância gerenciada não encontrada")
    docker("stop", NAME, timeout=60)
    return "Instância parada; volume preservado."

def start_job(action, version=None):
    with LOCK:
        if JOB["state"] == "running":
            raise ValueError("Já existe operação de instalação/parada")
        JOB.update(state="running", message="Operação iniciada")
    def work():
        try:
            msg = install(version) if action == "install" else stop()
            result = {"state": "done", "message": msg}
        except Exception as e:
            result = {"state": "error", "message": str(e) if isinstance(e, ValueError) else "Falha interna da operação"}
        with LOCK:
            JOB.update(result)
    threading.Thread(target=work, daemon=True).start()
    return {"state": "running", "message": "Acompanhe pelo botão de status"}

def check_workflow(w):
    if not isinstance(w, dict) or w.get("active") is not False:
        raise ValueError("Somente workflow inativo")
    nodes = w.get("nodes")
    if not isinstance(nodes, list) or not 1 <= len(nodes) <= 50:
        raise ValueError("Quantidade de nós inválida")
    allowed = {"n8n-nodes-base." + x for x in ("telegramTrigger","telegram","webhook","respondToWebhook","httpRequest","code","if","set")}
    if any(not isinstance(n, dict) or "credentials" in n or n.get("type") not in allowed for n in nodes):
        raise ValueError("Tipo de nó não autorizado ou credencial embutida")
    data = {k: w[k] for k in ("name", "nodes", "connections", "settings")}
    raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
    if len(raw) > 1_000_000 or re.search(rb"\b\d{6,12}:[A-Za-z0-9_-]{25,}\b|-----BEGIN .*PRIVATE KEY-----", raw):
        raise ValueError("Workflow muito grande ou possível segredo incorporado")
    return raw

def import_local(port, key, workflow):
    if type(port) is not int or port not in (5678, 5679):
        raise ValueError("Somente instâncias locais nas portas 5678/5679")
    if not isinstance(key, str) or not 8 <= len(key) <= 4096 or not re.fullmatch(r"[A-Za-z0-9_.=-]+", key):
        raise ValueError("Chave API inválida")
    raw = check_workflow(workflow)
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=15)
    try:
        conn.request("POST", "/api/v1/workflows", body=raw, headers={"X-N8N-API-KEY": key, "Content-Type": "application/json", "Accept": "application/json"})
        res = conn.getresponse()
        payload = res.read(1_000_001)
        if res.status not in (200, 201) or len(payload) > 1_000_000:
            raise ValueError("Importação recusada pelo n8n (HTTP " + str(res.status) + "). Revise chave, versão e permissões.")
        d = json.loads(payload)
        if not isinstance(d, dict) or d.get("active") is not False or not d.get("id"):
            raise ValueError("Resposta sem confirmação de rascunho inativo. Confira o editor antes de repetir.")
        return {"created": True, "id": d.get("id"), "name": d.get("name"), "active": d.get("active"), "message": "Confira o rascunho no editor. Não publica nem configura credenciais."}
    except (OSError, http.client.HTTPException, json.JSONDecodeError):
        raise ValueError("Não foi possível confirmar a importação. Confira o editor antes de repetir.")
    finally:
        conn.close()

def handle(action, b):
    if action in ("v21_lifecycle_preflight","v21_lifecycle_apply"):
        import studio_n8n_lifecycle
        return studio_n8n_lifecycle.handle(action,b)
    if action in ("v21_existing_n8n_preflight","v21_existing_n8n_start"):
        import studio_n8n_existing
        return studio_n8n_existing.handle(action,b)
    if action == "v21_status":
        try:
            engine = local_docker()
            managed = owned_container()
            ds = {"available": True, "version": engine, "managed": managed}
        except (ValueError, json.JSONDecodeError) as e:
            ds = {"available": False, "message": str(e)}
        with LOCK:
            job = dict(JOB)
        return {"docker": ds, "n8n_5678_health": health(5678), "n8n_5679_health": health(5679), "job": job}
    if b.get("confirmed") is not True:
        raise ValueError("Confirmação explícita obrigatória")
    if action == "v21_install":
        v = b.get("version")
        if not isinstance(v, str) or not re.fullmatch(r"[1-9]\d{0,2}\.\d{1,3}\.\d{1,3}", v):
            raise ValueError("Informe versão numérica fixa, sem latest")
        return start_job("install", v)
    if action == "v21_stop":
        return start_job("stop")
    if action == "v21_weather_docker":
        from studio_weather_docker import handle as weather_docker
        return weather_docker(b)
    if action == "v21_connected_inventory":
        from studio_n8n_connected import inventory
        return {"credentials": inventory(b.get("port"), b.get("key"))}
    if action == "v21_import_connected":
        from studio_n8n_connected import import_connected
        return import_connected(b)
    if action == "v21_import":
        return import_local(b.get("port"), b.get("key"), b.get("workflow"))
    raise ValueError("Operação desconhecida")
