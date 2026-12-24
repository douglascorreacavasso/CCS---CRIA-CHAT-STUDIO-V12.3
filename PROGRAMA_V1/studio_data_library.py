"""Additive per-chat explicit data selection. Existing client record format unchanged."""
from __future__ import annotations
import hashlib,json
def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
def catalogue(p):
    data=p["chat"]["dados"];entries=[];index={}
    def add(path,value,kind,caption):
        ident=digest([p["chat"]["id"],path,value])
        if ident in index:return
        index[ident]=(path,value);entries.append({"id":ident,"label":caption,"kind":kind,"preview":str(value)[:90] if kind!="source" else ""})
    for group,items in data.items():
        if isinstance(items,dict):
            for k,v in items.items():
                if v not in ("",None,[]):add([group,k],v,"field",group+" / "+k)
        elif isinstance(items,list):
            for i,row in enumerate(items):
                if isinstance(row,dict):
                    for k,v in row.items():
                        if v not in ("",None,[]):add([group,i,k],v,"field",group+" / "+str(i+1)+" / "+k)
                else:add([group,i],row,"record",group+" / "+str(i+1))
    for source in p.get("mineracao_v13",{}).get("fontes",[]):
        if isinstance(source,dict) and source.get("sha256") and source.get("texto"):
            add(["source",source["sha256"]],source,"source",source.get("nome","Fonte")+" · "+source.get("metodo","Extração"))
    return entries,index
def context(p):
    entries,index=catalogue(p);scopes=p.get("data_scope_v33",{});selected=set(scopes.get(p["chat"]["id"],[]))
    data=p["chat"]["dados"];filtered={k:({f:"" for f in v} if isinstance(v,dict) else []) for k,v in data.items()}
    rows={};sources=[]
    for key in sorted(selected & set(index)):
        path,value=index[key]
        if path[0]=="source":
            # Source text is not sent to a connector; only explicitly selected data is returned to local workbench.
            sources.append({k:value[k] for k in ("nome","sha256","metodo","texto") if k in value});continue
        group=path[0]
        if isinstance(data[group],dict):filtered[group][path[1]]=value
        elif len(path)==2:rows.setdefault(group,{})[path[1]]=value
        else:
            i,k=path[1:];row=rows.setdefault(group,{}).setdefault(i,{f:"" for f in data[group][i]});row[k]=value
    for group,items in rows.items():filtered[group]=[items[k] for k in sorted(items)]
    return {"project_id":p["chat"]["id"],"revision":p["rev"],"selected":sorted(selected & set(index)),"stale_count":len(selected-set(index)),"dados":filtered,"sources":sources}
def handle(s,a,b,p):
    entries,index=catalogue(p);ident=p["chat"]["id"]
    if a=="v33_library_meta":
        selected=p.get("data_scope_v33",{}).get(ident,[])
        return {"project_id":ident,"revision":p["rev"],"entries":entries,"selected":[x for x in selected if x in index],"stale_count":len(set(selected)-set(index))}
    if a=="v33_library_context":return context(p)
    if a=="v33_library_save":
        chosen=b.get("selected")
        if not isinstance(chosen,list) or len(chosen)>2000 or any(not isinstance(x,str) or x not in index for x in chosen) or len(set(chosen))!=len(chosen):
            raise ValueError("Seleção inválida ou pertencente a outro cliente/revisão.")
        p.setdefault("data_scope_v33",{})[ident]=chosen
        p["rev"]+=1;p["chat"]["versao_atual"]+=1;p["provas"]=None;p["_motivo"]="Permissões da biblioteca de dados para chat"
        s.save(p);return p
    raise ValueError("Operação desconhecida.")
