"""Read-only local provenance review; does not authorize connector publication."""
import hashlib,json
from studio_data_library import catalogue
from motriz_ariadne.motor import executar

def review(p):
    project=p["chat"]["id"];selected=set(p.get("data_scope_v33",{}).get(project,[]))
    _,idx=catalogue(p);items=[{"id":"flow"}];edges=[];unknown=0;count=0
    for k in sorted(selected):
        if k not in idx:continue
        path,value=idx[k]
        if path[0]!="source":continue
        count+=1
        url=value.get("url");license=value.get("licenca") or value.get("license")
        if not isinstance(url,str) or not url or not isinstance(license,str) or not license:unknown+=1
        items.append({"id":k,"url":url if isinstance(url,str) else "", "licenca":license if isinstance(license,str) else ""});edges.append([k,"flow"])
    result=executar({"peca":"flow","itens":items,"feito_de":edges})
    problems=result.get("problemas",[]) if isinstance(result,dict) else []
    digest=hashlib.sha256(json.dumps({"project":project,"revision":p["rev"],"items":sorted(selected),"count":count},sort_keys=True,separators=(",",":")).encode()).hexdigest()
    return {"project_id":project,"revision":p["rev"],"selection_sha256":digest,"selected_sources":count,"applicable":count>0,"missing_declaration":unknown,"ariadne_problem_count":len(problems),"source_provenance_ok":bool(result.get("pode_publicar",False)) and unknown==0,"external_authorization":False,"source_text_exported":False,"engine":"ARIADNE 0.1.0 b7d5206a; local metadata only"}
