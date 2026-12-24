"""Offline local snapshot before switching candidate. No automatic overwrite, no upload."""
import argparse,hashlib,json,shutil
from pathlib import Path
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()
def inventory(root):
    result={}
    for p in root.rglob("*"):
        if p.is_symlink():raise ValueError("Symlink encontrado; use pasta de dados local íntegra.")
        if p.is_file():result[p.relative_to(root).as_posix()]={"bytes":p.stat().st_size,"sha256":sha(p)}
    return result
def snapshot(source,dest):
    source=source.resolve();dest=dest.resolve()
    if not source.is_dir() or dest.exists() or source in dest.parents or dest in source.parents:raise ValueError("Destino novo, separado da origem, obrigatório.")
    before=inventory(source)
    shutil.copytree(source,dest)
    if before!=inventory(dest) or before!=inventory(source):raise ValueError("Origem mudou durante a cópia; não usar snapshot, nenhum original alterado.")
    # Manifest kept beside backup, never in source or public output.
    manifest=dest.with_name(dest.name+".inventory.json")
    with manifest.open("x",encoding="utf8") as f:json.dump({"schema":1,"files":before},f,ensure_ascii=False,indent=2)
    return {"files":len(before),"bytes":sum(x["bytes"] for x in before.values()),"match":True}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",type=Path,required=True);p.add_argument("--destination",type=Path,required=True);p.add_argument("--offline-confirmed",action="store_true");a=p.parse_args()
    if not a.offline_confirmed:raise SystemExit("Feche CCS/backend antes; confirme offline antes da cópia.")
    print(json.dumps(snapshot(a.source,a.destination)))
