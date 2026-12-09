"""Configure verified author contact for native packages; never invent it."""
import json, os, re, sys
from pathlib import Path
p=Path(__file__).resolve().parents[1]/"package.json"
d=json.loads(p.read_text(encoding="utf8"))
email=os.environ.get("AUTHOR_EMAIL", "").strip()
if not re.fullmatch(r"[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+", email) and sys.platform.startswith("linux"):
    raise SystemExit("Configure a repository variable AUTHOR_EMAIL with the confirmed public author email.")
ref=os.environ.get("GITHUB_REF", "")
if ref.startswith("refs/tags/") and ref != "refs/tags/v"+d["version"]:
    raise SystemExit("Tag and package.json version differ.")
if email and re.fullmatch(r"[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+", email):
    d["author"]={"name":"Douglas Corrêa Cavasso","email":email}
    d["build"]["linux"]["maintainer"]="Douglas Corrêa Cavasso <"+email+">"
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
