import os,sys,shutil,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]; os.chdir(root)
sep=os.pathsep
args=[sys.executable,'-m','PyInstaller','--noconfirm','--clean','--onedir','--name','backend','--distpath','build','--workpath','build/pyinstaller','--specpath','build','--paths',str(root/'PROGRAMA_V1'),'--collect-all','reportlab','--collect-all','pypdf','--collect-all','cryptography','--collect-all','pypdfium2','--collect-all','pypdfium2_raw','--collect-all','PIL','--collect-all','yaml']
for d in ('studio','web','modelos','cain24'): args+=['--add-data',f'{root / "PROGRAMA_V1" / d}{sep}{d}']
if os.name=='nt':args+=['--icon',str(root/'assets/icon.ico')]
subprocess.run(args+['desktop/backend.py'],check=True)
rt=root/'build/runtime';rt.mkdir(parents=True,exist_ok=True); node=shutil.which('node');assert node, 'Node ausente';shutil.copy2(node,rt/('node.exe' if os.name=='nt' else 'node'))
