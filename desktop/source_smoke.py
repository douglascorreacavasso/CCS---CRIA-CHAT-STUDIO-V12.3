"""Run before declaring the Windows online setup successful."""
import sys, tempfile, os, subprocess, json, re, urllib.request
from pathlib import Path
import reportlab, pypdf, cryptography, pypdfium2, PIL, yaml
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
root=Path(sys.argv[1]);node=sys.argv[2]
sys.path.insert(0,str(root/'PROGRAMA_V1'))
import studio_server
from studio_imports import parse_dify
assert json.loads(parse_dify("kind: app\napp:\n  name: Teste\n")["json"])["app"]["name"]=="Teste"
from http.server import ThreadingHTTPServer
import threading
with tempfile.TemporaryDirectory() as d:
 studio_server.ROOT=Path(d);os.environ['CRIA_CHAT_NODE']=node
 server=ThreadingHTTPServer(('127.0.0.1',0),studio_server.Handler)
 t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
 try:
  url='http://127.0.0.1:'+str(server.server_port)
  html=urllib.request.urlopen(url,timeout=10).read().decode();token=re.search('name="studio-token" content="([^"]+)"',html).group(1)
  def call(a,b):
   return json.load(urllib.request.urlopen(urllib.request.Request(url+'/api/'+a,data=json.dumps(b).encode(),headers={'Content-Type':'application/json','X-Studio-Token':token}),timeout=15))
  assert 'clientes' in call('meta',{})
  assert call('v12_exercise',{'lesson':3,'answer':'horario'})['ok']
  assert call('aula_ler',{})=={}
  assert call('aula_salvar',{'index':1,'completed':[0,0]})['completed']==[0]
  assert call('aula_ler',{})['index']==1
  assert call('aula_salvar',{'index':1,'completed':[0],'guide':{'index':2,'completed':[0,1,1]}})['guide']=={'index':2,'completed':[0,1]}
  assert call('aula_ler',{})['guide']['index']==2
  assert call('aula_salvar',{'index':1,'completed':[0]})['guide']['completed']==[0,1]
  assert call('aula_salvar',{'index':23,'completed':[0,23],'course':{'index':15,'completed':[0,15]}})['course']['completed']==[0,15]
  assert call('aula_ler',{})['guide']['index']==2
  assert 'Cria Chat' in html
  assert AESGCM.generate_key(128)
  print('Motor HTTP, Node, bibliotecas PDF, criptografia e modo aula: OK')
 finally:
  server.shutdown();server.server_close()
