#!/usr/bin/env python3
"""Offline preflight for the pinned academic n8n weather-bot export.
Never calls APIs, reads environment variables, or prints input values.
"""
import argparse, json, re, sys
from pathlib import Path
NODES = {
 "Telegram Trigger":"telegramTrigger", "Capturar queue":"set", "Normalizar e validar":"code",
 "Chat válido?":"if", "Entrada válida?":"if","HTTP - Geocodificar":"httpRequest",
 "Confirmar cidade e UF":"code","Localização confirmada?":"if","Nome único?":"if",
 "HTTP - Clima por queue (compatível)":"httpRequest","Validar clima por nome":"code",
 "Precisa coordenadas?":"if","HTTP - Clima por coordenadas":"httpRequest",
 "Extrair temperatura e validar HTTP":"code","Resposta válida?":"if",
 "Telegram - Temperatura":"telegram","Telegram - Mensagem de erro":"telegram"}
GRAPH = {
 "Telegram Trigger":[["Capturar queue"]],"Capturar queue":[["Normalizar e validar"]],
 "Normalizar e validar":[["Chat válido?"]],"Chat válido?":[["Entrada válida?"]],
 "Entrada válida?":[["HTTP - Geocodificar"],["Telegram - Mensagem de erro"]],
 "HTTP - Geocodificar":[["Confirmar cidade e UF"]],"Confirmar cidade e UF":[["Localização confirmada?"]],
 "Localização confirmada?":[["Nome único?"],["Telegram - Mensagem de erro"]],
 "Nome único?":[["HTTP - Clima por queue (compatível)"],["HTTP - Clima por coordenadas"]],
 "HTTP - Clima por queue (compatível)":[["Validar clima por nome"]],
 "Validar clima por nome":[["Precisa coordenadas?"]],"Precisa coordenadas?":[["HTTP - Clima por coordenadas"],["Resposta válida?"]],
 "HTTP - Clima por coordenadas":[["Extrair temperatura e validar HTTP"]],
 "Extrair temperatura e validar HTTP":[["Resposta válida?"]],
 "Resposta válida?":[["Telegram - Temperatura"],["Telegram - Mensagem de erro"]]}
TELE = ("Telegram Trigger","Telegram - Temperatura","Telegram - Mensagem de erro")
HTTP = {
 "HTTP - Geocodificar":("https://api.openweathermap.org/geo/1.0/direct",{"q":"={{ $json.queue }}","limit":"5"}),
 "HTTP - Clima por queue (compatível)":("https://api.openweathermap.org/data/2.5/weather",{"q":"={{ $json.queue }}","units":"metric","lang":"pt_br"}),
 "HTTP - Clima por coordenadas":("https://api.openweathermap.org/data/2.5/weather",{"lat":"={{ $('Confirmar cidade e UF').first().json.lat }}","lon":"={{ $('Confirmar cidade e UF').first().json.lon }}","units":"metric","lang":"pt_br"})}
ENV_EXPR = "={{ $env.OPENWEATHER_API_KEY }}"
SECRET_KEYS = {"accesstoken","access_token","token","apikey","api_key","password","secret","authorization","telegram_bot_token","openweather_api_key"}
TOKEN = re.compile(r"(?<!\d)\d{5,20}:[A-Za-z0-9_-]{20,}(?![A-Za-z0-9_-])")
HEX32 = re.compile(r"(?<![A-Za-z0-9])[A-Fa-f0-9]{32}(?![A-Za-z0-9])")
def asdict(v): return v if isinstance(v,dict) else {}
def aslist(v): return v if isinstance(v,list) else []
def secret_signal(v, key="", depth=0):
    if depth>40: return True
    if isinstance(v,dict):
        return any(secret_signal(item,str(k).lower(),depth+1) for k,item in v.items())
    if isinstance(v,list): return any(secret_signal(x,key,depth+1) for x in v)
    if isinstance(v,str):
        if TOKEN.search(v): return True
        if key in SECRET_KEYS and v.strip(): return True
        if key not in {"id","webhookid","versionid"} and HEX32.search(v): return True
    return False
def inspect(workflow, mode="delivery", openweather=False, env_access=False, https_webhook=False, dedicated=False):
    issues=[]; checks=[]
    def require(ok, code, action):
        checks.append(code)
        if not ok: issues.append({"code":code,"action":action})
    w=asdict(workflow)
    nodes=aslist(w.get("nodes")); by={}
    for n in nodes:
        n=asdict(n); name=n.get("name")
        if isinstance(name,str): by[name]=n
    require(len(nodes)==len(by)==len(NODES) and set(by)==set(NODES),"NODES","Importe uma só cópia do JSON acadêmico de 17 nós.")
    require(all(by.get(k,{}).get("type")=="n8n-nodes-base."+v and not by.get(k,{}).get("disabled") for k,v in NODES.items()),"TYPES","Confira tipos e nós habilitados no editor.")
    ids=[asdict(n).get("id") for n in nodes]
    require(all(isinstance(x,str) and x for x in ids) and len({x for x in ids if isinstance(x,str)})==len(nodes),"IDS","Confirme identificadores únicos dos nós.")
    con=asdict(w.get("connections"))
    normalized={}; valid=True
    for origin,channels in con.items():
        if not isinstance(channels,dict) or set(channels)!={"main"} or not isinstance(channels["main"],list): valid=False; continue
        norm=[]
        for lane in channels["main"]:
            if not isinstance(lane,list): valid=False; norm.append([]); continue
            dest=[]
            for edge in lane:
                if not isinstance(edge,dict) or not isinstance(edge.get("node"),str) or edge.get("type")!="main" or edge.get("index")!=0:
                    valid=False; continue
                dest.append(edge["node"])
            norm.append(dest)
        # n8n may serialize unconnected trailing outputs as empty lanes.
        while norm and not norm[-1]: norm.pop()
        if norm: normalized[origin]=norm
    require(valid and normalized==GRAPH and set(con).issubset(NODES),"GRAPH","Restaure as conexões e ramificações IF originais.")
    require(w.get("active") is False,"INACTIVE","Desative a cópia antes de validar/exportar; não publique durante o teste.")
    require(w.get("pinData",{})=={},"PIN_DATA","Remova dados fixados antes de compartilhar; não os copie.")
    require(not secret_signal(w),"SECRET_SIGNAL","Há sinal de segredo literal ou estrutura inválida. Não compartilhe este JSON; revise privadamente.")
    trigger=asdict(by.get(TELE[0],{}).get("parameters"))
    require(trigger.get("updates")==["message"] and isinstance(by.get(TELE[0],{}).get("webhookId"),str) and bool(by[TELE[0]]["webhookId"]),"TRIGGER","Confira Trigger de mensagens e identificador de webhook.")
    for i,(name,(url,expected)) in enumerate(HTTP.items(),1):
        p=asdict(by.get(name,{}).get("parameters")); raw=aslist(asdict(p.get("queryParameters")).get("parameters"))
        pairs={x.get("name"):x.get("value") for x in raw if isinstance(x,dict) and isinstance(x.get("name"),str)}
        ok=(set(p)=={"method","url","sendQuery","queryParameters","options"} and not by.get(name,{}).get("credentials") and p.get("method")=="GET" and p.get("url")==url and p.get("sendQuery") is True and len(raw)==len(pairs)
            and pairs==dict(expected,appid=ENV_EXPR))
        require(ok,"HTTP_"+str(i),"Confira GET, endereço oficial e expressão OPENWEATHER_API_KEY; não cole chave no nó.")
    refs=[]
    for i,name in enumerate(TELE,1):
        node=by.get(name,{}); creds=asdict(node.get("credentials"))
        if mode=="delivery":
            require((node.get("credentials") is None or isinstance(node.get("credentials"),dict)) and not creds,"TELE_REF_"+str(i),"Remova referência de credencial local deste arquivo de entrega.")
        else:
            ref=asdict(creds.get("telegramApi"))
            ident=ref.get("id")
            ok=set(creds)=={"telegramApi"} and set(ref).issubset({"id","name"}) and isinstance(ident,str) and bool(ident.strip())
            require(ok,"TELE_REF_"+str(i),"No n8n, selecione a credencial Telegram API no nó "+name+".")
            if ok: refs.append(ident)
        if i>1:
            p=asdict(node.get("parameters"))
            require(p.get("resource")=="message" and p.get("operation")=="sendMessage" and p.get("chatId")=="={{ $json.chat_id }}" and p.get("text")=="={{ $json.message }}","CHAT_PAIR_"+str(i),"Preserve o retorno somente ao chat que originou a mensagem.")
    if mode=="local":
        require(len(refs)==3 and len(set(refs))==1,"SAME_TELE","Selecione a mesma credencial Telegram API nos três nós.")
        require(dedicated,"DEDICATED","Confirme a instância dedicada; não altere o container compartilhado.")
        require(openweather,"ENV_ATTESTATION","Confirme, sem enviar o valor, que OPENWEATHER_API_KEY existe no ambiente privado da instância dedicada.")
        require(env_access,"ENV_ACCESS_ATTESTATION","Confirme a política de acesso a variáveis da instância dedicada e confiável.")
        require(https_webhook,"WEBHOOK_ATTESTATION","Confirme URL HTTPS pública aprovada, certificado válido e encaminhamento restrito do webhook; não exponha o editor.")
    return {"schema":"ccs.n8n.weather.preflight/1","mode":mode,"checks":len(checks),"issues":issues,"offline_gate":not issues,
            "live_verified":False,"external_calls":0,"notice":"Apenas metadados; validade de token, chave, TLS, URL e entrega real não foram testados. Declarações são manuais."}
def main(argv=None):
    a=argparse.ArgumentParser(description=__doc__); a.add_argument("workflow",type=Path); a.add_argument("--mode",choices=["delivery","local"],default="delivery")
    for flag in ("openweather","env-access","https-webhook","dedicated"): a.add_argument("--confirm-"+flag,action="store_true")
    args=a.parse_args(argv)
    try:
        p=args.workflow
        if p.suffix.lower()!=".json" or p.stat().st_size>2_000_000: raise ValueError()
        w=json.loads(p.read_text(encoding="utf-8"))
        report=inspect(w,args.mode,args.confirm_openweather,args.confirm_env_access,args.confirm_https_webhook,args.confirm_dedicated)
    except (OSError,ValueError,TypeError,RecursionError,KeyError):
        report={"schema":"ccs.n8n.weather.preflight/1","offline_gate":False,"live_verified":False,"external_calls":0,"issues":[{"code":"INPUT","action":"Forneça somente um workflow JSON válido, até 2 MB."}]}
    print(json.dumps(report,ensure_ascii=False,indent=2));return 0 if report["offline_gate"] else 2
if __name__=="__main__": sys.exit(main())

