"""Additive multi-chat family: each chat has independent legacy-compatible project file."""
from __future__ import annotations
import copy,hashlib,re
import studio_data_library as D

def root_id(p):return p.get("chat_family_v34",{}).get("parent_client_id") or p["chat"]["id"]

def list_family(s,p):
    parent=root_id(p);base=s.load(parent)
    entries=[{"id":parent,"name":base["chat"]["nome"],"root":True,"revision":base["rev"]}]
    for path in sorted(s.ROOT.glob("*.json")):
        if path.stem==parent:continue
        item=s.load(path.stem)
        if item.get("chat_family_v34",{}).get("parent_client_id")==parent:
            entries.append({"id":item["chat"]["id"],"name":item["chat"]["nome"],"root":False,"revision":item["rev"]})
    return {"parent_client_id":parent,"active_chat_id":p["chat"]["id"],"chats":entries}

def project_data(parent,chosen,title):
    _,idx=D.catalogue(parent)
    if not isinstance(chosen,list) or len(chosen)>2000 or any(not isinstance(x,str) or x not in idx for x in chosen) or len(chosen)!=len(set(chosen)):
        raise ValueError("Seleção contém item inválido, não autorizado ou de outro cliente.")
    temp=copy.deepcopy(parent);temp.setdefault("data_scope_v33",{})[parent["chat"]["id"]]=chosen
    allowed=D.context(temp);data=allowed["dados"]
    # Structural title is user-supplied, not inherited customer fields.
    if not data["empresa"].get("nome"):data["empresa"]["nome"]=title
    # Missing optional numeric fields cannot become empty strings in the legacy validator.
    for row in data.get("produtos",[]):
        if not isinstance(row,dict):raise ValueError("Registro de produto incompleto.")
        if row.get("preco")=="":row["preco"]=None
        if row.get("tamanhos")=="":row["tamanhos"]=[]
    return data,allowed["sources"]

def create(s,p,b):
    if root_id(p)!=p["chat"]["id"]:raise ValueError("Crie outros chats pelo cadastro do cliente raiz.")
    if set(b)!={"id","rev","chat_slug","title","selected","confirmed"} or b["confirmed"] is not True:raise ValueError("Confirme a criação de outro chat com seleção explícita.")
    slug=b["chat_slug"];title=b["title"]
    if not isinstance(slug,str) or not re.fullmatch("[a-z0-9][a-z0-9_-]{0,23}",slug):raise ValueError("Identificador do chat inválido.")
    if not isinstance(title,str) or not title.strip() or len(title)>100 or any(ord(c)<32 for c in title):raise ValueError("Título do chat inválido.")
    if len(list_family(s,p)["chats"])>=21:raise ValueError("Limite de 20 chats adicionais por cliente.")
    parent=p["chat"]["id"];ident=parent[:42]+"--"+slug+"-"+hashlib.sha256(parent.encode()).hexdigest()[:8]
    s.ident(ident)
    if s.path(ident).exists():raise ValueError("Chat já existe; nenhum registro foi sobrescrito.")
    data,sources=project_data(p,b["selected"],title)
    c={"id":ident,"nome":title,"tipo":"faq","dados":data,"falas":s.padrao("faq"),"apresentacoes":s.apresentacoes_padrao(data),"versao_atual":1}
    s.validate(c)
    child={"chat":c,"rev":1,"grafo":s.grafo.vazio(),"cenarios":[],"instalacoes":[],"provas":None,
      "chat_family_v34":{"parent_client_id":parent,"parent_revision":p["rev"],"selected_parent_fields":b["selected"],"schema":1}}
    if sources:child["mineracao_v13"]={"fontes":sources}
    # The only data in a child is explicitly selected at creation + its own title/edits.
    entries,_=D.catalogue(child);child["data_scope_v33"]={ident:[e["id"] for e in entries]}
    s.save(child);return child

def handle(s,a,b,p):
    if a=="v34_family_list":return list_family(s,p)
    if a=="v34_family_create":return create(s,p,b)
    raise ValueError("Operação desconhecida.")
