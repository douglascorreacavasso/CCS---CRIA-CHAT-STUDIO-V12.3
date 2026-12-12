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
# Preserve the original identity and generate only a derived packaging resource.
# macOS requires a minimum 512 px icon; the checked-in logo is unchanged.
from PIL import Image
root=p.parent
out=root/'build'/'packaging'/'icon-mac.png'
out.parent.mkdir(parents=True,exist_ok=True)
with Image.open(root/'assets/icon.png') as source:
    image=source.convert('RGBA')
    image.thumbnail((512,512),Image.Resampling.LANCZOS)
    # Upscale a small logo proportionally; do not stretch or crop it.
    scale=512/max(image.size)
    image=image.resize(tuple(max(1,round(v*scale)) for v in image.size),Image.Resampling.LANCZOS)
    canvas=Image.new('RGBA',(512,512))
    canvas.paste(image,((512-image.width)//2,(512-image.height)//2))
    canvas.save(out)
d['build']['mac']['icon']=out.relative_to(root).as_posix()
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
