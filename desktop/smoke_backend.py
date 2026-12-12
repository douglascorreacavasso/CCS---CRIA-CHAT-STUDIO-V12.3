import os,sys,subprocess,tempfile,urllib.request,json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]; exe=root/'build/backend'/('backend.exe' if os.name=='nt' else 'backend');node=root/'build/runtime'/('node.exe' if os.name=='nt' else 'node')
with tempfile.TemporaryDirectory() as d:
 p=subprocess.Popen([str(exe),'--port','0'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'CRIA_CHAT_DATA':d,'CRIA_CHAT_NODE':str(node)})
 try:
  line=p.stdout.readline(); assert line.startswith('READY '),line;url='http://127.0.0.1:'+line.split()[1]
  html=urllib.request.urlopen(url,timeout=10).read().decode();token=re.search('name="studio-token" content="([^"]+)"',html).group(1)
  def call(a,b):return json.load(urllib.request.urlopen(urllib.request.Request(url+'/api/'+a,data=json.dumps(b).encode(),headers={'Content-Type':'application/json','X-Studio-Token':token}),timeout=10))
  assert 'clientes' in call('meta',{});assert call('v12_exercise',{'lesson':3,'answer':'horario'})['ok'];assert call('v12_full_backup',{})['arquivos']>0;assert call('aula_salvar',{'index':1,'completed':[0,0]})['completed']==[0];assert call('aula_ler',{})['index']==1
  assert subprocess.run([str(node),'--version'],capture_output=True).returncode==0
  assert json.loads(call('v25_parse_dify',{'source':'kind: app\napp:\n  name: Teste\n'})['json'])['app']['name']=='Teste'
  print('Smoke backend, Node e tutorial OK')
 finally:p.terminate();p.wait(timeout=10)
