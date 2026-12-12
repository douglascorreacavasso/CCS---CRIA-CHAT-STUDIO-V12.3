"""Static Windows executable, embedded source, original icon and local HTTP download checks."""
import io, os, re, struct, subprocess, sys, tempfile, threading, urllib.request, zipfile
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
root=Path(__file__).resolve().parents[1]
orig=(root/'assets/icon.ico').read_bytes(); _,kind,n=struct.unpack_from('<HHH',orig);assert kind==1
icons=[]
for i in range(n):
    e=struct.unpack_from('<BBBBHHII',orig,6+i*16);icons.append(orig[e[7]:e[7]+e[6]])
for name,machine in [('INICIAR.exe',0x8664),('INICIAR-ARM64.exe',0xaa64)]:
    raw=(root/name).read_bytes();assert raw[:2]==b'MZ';pe=struct.unpack_from('<I',raw,0x3c)[0];assert raw[pe:pe+4]==b'PE\0\0'
    mach,sections,_,_,_,opt_size,_=struct.unpack_from('<HHIIIHH',raw,pe+4);assert mach==machine
    opt=pe+24;assert struct.unpack_from('<H',raw,opt)[0]==0x20b;assert struct.unpack_from('<H',raw,opt+68)[0]==2 # GUI
    rsva,rsize=struct.unpack_from('<II',raw,opt+112+2*8);assert rsva and rsize
    tables=[]
    for i in range(sections):
        off=opt+opt_size+40*i;label=raw[off:off+8];vs,va,sz,fo=struct.unpack_from('<IIII',raw,off+8);tables.append((va,max(vs,sz),fo))
    def at(rva):
        for va,sz,fo in tables:
            if va<=rva<va+sz:return fo+rva-va
        raise AssertionError('RVA outside section')
    base=at(rsva)
    def entry(d,k):
        named,ids=struct.unpack_from('<HH',raw,base+d+12)
        for i in range(named+ids):
            key,target=struct.unpack_from('<II',raw,base+d+16+8*i)
            if key==k:return target&0x7fffffff
        raise AssertionError((d,k))
    def res(typ,id):
        node=entry(entry(0,typ),id);leaf=entry(node,1033);addr,sz,_,_=struct.unpack_from('<IIII',raw,base+leaf);pos=at(addr);return raw[pos:pos+sz]
    assert [res(3,i+1) for i in range(n)]==icons
    assert struct.unpack_from('<HHH',res(14,101))==(0,1,n)
    payload=(root/'desktop/bootstrap/payload.zip').read_bytes();assert payload in raw
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        assert z.testzip() is None
        for required in ['PROGRAMA_V1/studio/index.html','PROGRAMA_V1/studio/i18n.js','PROGRAMA_V1/studio/quiz_en.js','PROGRAMA_V1/studio/course_en.js','PROGRAMA_V1/studio/guide_en.js','PROGRAMA_V1/web/motor.js','desktop/source_main.cjs','desktop/source_backend.py','desktop/source_smoke.py','desktop/package.json','requirements-runtime.txt','assets/icon.png']:
            assert required in z.namelist(),required
            assert z.read(required)==(root/required).read_bytes(),required
    print(name,'PE GUI, arquitetura, seis imagens do ícone original e payload incorporado: OK')
# Verify actual bytes from static web server, no release/API involved.
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)));t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
try:
    url='http://127.0.0.1:'+str(server.server_port)+'/';html=urllib.request.urlopen(url,timeout=5).read().decode();assert 'href="INICIAR.exe"' in html and 'href="INICIAR-ARM64.exe"' in html
    for name in ['INICIAR.exe','INICIAR-ARM64.exe']:
        with urllib.request.urlopen(url+name,timeout=10) as r:assert r.status==200 and r.read()==(root/name).read_bytes()
    print('Página e dois downloads HTTP diretos: OK (sem GitHub API)')
finally:server.shutdown();server.server_close()
# Real startup of the source backend from a path with spaces; does not launch Electron.
with tempfile.TemporaryDirectory(prefix='Cria Chat ') as d:
    env={**os.environ,'CRIA_CHAT_DATA':str(Path(d)/'dados teste'),'CRIA_CHAT_NODE':os.environ.get('CRIA_TEST_NODE','node')}
    p=subprocess.Popen([sys.executable,'-u',str(root/'desktop/source_backend.py')],cwd=d,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    try:
        line=p.stdout.readline();assert re.fullmatch(r'READY \d+\s*',line),line;url='http://127.0.0.1:'+line.split()[1]
        html=urllib.request.urlopen(url,timeout=5).read().decode();assert 'Cria Chat Studio V12' in html and '__TOKEN__' not in html
        assert urllib.request.urlopen(url+'/motor.js',timeout=5).status==200
        print('Processo real do backend, porta dinâmica, caminho com espaços e recursos operacionais: OK')
    finally:p.terminate();p.wait(timeout=10)
