"""Rebuild the actual Windows GUI online installers, using Go and the checked-in COFF icon objects."""
import os, subprocess
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
root=Path(__file__).resolve().parents[1]; b=root/'desktop/bootstrap'
with ZipFile(b/'payload.zip','w',ZIP_DEFLATED) as z:
    for p in sorted((root/'PROGRAMA_V1').rglob('*')):
        if p.is_file() and not any(x in p.relative_to(root).parts for x in ('__pycache__','dados_studio','testes')) and p.suffix!='.pyc':z.write(p,p.relative_to(root).as_posix())
    for n in ['desktop/source_main.cjs','desktop/source_backend.py','desktop/source_smoke.py','desktop/package.json','requirements-runtime.txt','assets/icon.png','assets/icon.ico','LEIA_V12.md','LEIA_WINDOWS.md','LEIA_V12_3.md','LEIA_V12_4.md','LEIA_V12_5.md','LEIA_V12_6.md','LEIA_V12_7.md','LEIA_V12_8.md','LEIA_V12_9.md','LEIA_V12_10.md']:
        z.write(root/n,n)
for arch,name in [('amd64','INICIAR.exe'),('arm64','INICIAR-ARM64.exe')]:
    subprocess.run(['go','build','-trimpath','-ldflags=-H=windowsgui -s -w','-o',str(root/name),'.'],cwd=b,env={**os.environ,'GOOS':'windows','GOARCH':arch,'CGO_ENABLED':'0'},check=True)
