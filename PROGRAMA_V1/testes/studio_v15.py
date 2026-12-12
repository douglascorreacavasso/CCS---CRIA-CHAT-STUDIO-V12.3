import sys,tempfile,unittest,json,os,subprocess,sqlite3,hashlib,copy
from pathlib import Path
from datetime import datetime,timezone,timedelta
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio_server as s
from emissor import emitir
class T(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();s.ROOT=Path(self.tmp.name);self.p=s.dispatch('criar',{'id':'bella','tipo':'atendimento','dados':s.dispatch('analisar',{'texto':(s.BASE/'testes/bella_massa.txt').read_text()})})
 def tearDown(self):self.tmp.cleanup()
 def call(self,a,**b):return s.dispatch(a,{'id':'bella','rev':s.load('bella')['rev'],**b})
 def export(self,d='whatsapp'):
  self.call('provas');p=self.call('exportar',destinos=[d],nome_confirmado=self.p['chat']['nome']);return Path(p['pacote']['destinos'][0]['pasta'])
 def node(self,f,script,persist=True):return subprocess.check_output(['node','-e',script],cwd=f,env={**os.environ,'CRIA_CHAT_PERSIST_CONSENT':'1' if persist else '0'},text=True).strip()
 def test_log_erase(self):
  f=self.export();now=datetime.now(timezone.utc).isoformat();(f/'conversas.jsonl').write_text('\n'.join(json.dumps({'pessoa':x,'quando':now,'log':[]}) for x in ['A','B'])+'\n');self.node(f,"require('./nucleo_servidor').responder('A','apagar meus dados','test')");self.assertEqual([json.loads(x)['pessoa'] for x in (f/'conversas.jsonl').read_text().splitlines()],['B'])
 def test_retention(self):
  f=self.export();old=(datetime.now(timezone.utc)-timedelta(days=100)).isoformat();(f/'conversas.jsonl').write_text(json.dumps({'pessoa':'old','quando':old})+'\n');self.node(f,"require('./nucleo_servidor').cleanup()");self.assertEqual((f/'conversas.jsonl').read_text(),'')
 def test_handoff(self):
  f=self.export();self.node(f,"let n=require('./nucleo_servidor');for(let i=0;i<3;i++)n.responder('A','zzzzzzzz','test','e'+i)");db=sqlite3.connect(f/'sessoes.sqlite3');self.assertEqual(db.execute('select status from handoff').fetchone()[0],'pendente');db.close();self.assertIn('fila local',self.node(f,"console.log(require('./nucleo_servidor').responder('A','horario','test','e4')[0].texto)"));env={**os.environ,'CRIA_CHAT_PERSIST_CONSENT':'1'};subprocess.check_call(['node','operador_local.js','assumir','A'],cwd=f,env=env);subprocess.check_call(['node','operador_local.js','liberar','A'],cwd=f,env=env);self.assertNotIn('fila local',self.node(f,"console.log(require('./nucleo_servidor').responder('A','horario','test','e5')[0].texto)"))
 def test_handoff_erase(self):
  f=self.export();self.node(f,"let n=require('./nucleo_servidor');for(let i=0;i<3;i++)n.responder('A','zzzzzzzz','test','e'+i);n.responder('A','apagar meus dados','test')");db=sqlite3.connect(f/'sessoes.sqlite3');self.assertEqual(db.execute('select count(*) from handoff').fetchone()[0],0);db.close()
 def formal(self):
  rows=[{'nome':str(i),'turnos':['horario '+str(i)],'esperado':'horario'} for i in range(50)];return self.call('v14_formal',cases=rows,independentes=True,nome_confirmado=self.p['chat']['nome'],revisou_diferencas=True,revisou_caminhos=True)
 def test_trace_site(self):
  self.formal();self.export('site');r=self.call('v15_qualify',destino='site');self.assertEqual(r['traces']['equivalentes'],50);self.assertFalse(r['production_ready'])
 def test_trace_site_crlf(self):
  # The site emitter reads UTF-8 text with universal newlines, unlike binary exports.
  from unittest.mock import patch
  original=Path.read_bytes
  def crlf(path):
   data=original(path)
   return data.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n') if path==s.BASE/'web/motor.js' else data
  self.formal();self.export('site')
  with patch.object(Path,'read_bytes',crlf):
   r=self.call('v15_qualify',destino='site');self.assertEqual(r['traces']['equivalentes'],50)
 def test_trace_server(self):
  self.formal();self.export();self.assertEqual(self.call('v15_qualify',destino='whatsapp')['traces']['equivalentes'],50)
 def test_tampered_zip(self):
  self.formal();self.export('site');f=Path(s.load('bella')['pacote']['destinos'][0]['zip']);f.write_bytes(f.read_bytes()+b'changed');self.assertRaises(ValueError,self.call,'v15_qualify',destino='site')
 def test_version(self):
  self.export();before=s.load('bella');h=[{'dias':'todos','horario':'10:00-12:00'}];r=self.call('v15_revision',hours=h);self.assertEqual(r['chat']['versao_atual'],before['chat']['versao_atual']+1);self.assertEqual(r['chat']['falas'],before['chat']['falas']);self.assertEqual(r['pacote'],before['pacote']);self.assertIsNone(r['provas'])
 def test_invalid_price(self):self.assertRaises(ValueError,self.call,'v15_revision',prices={'invalid':5})
 def test_stale_proofs(self):
  self.formal();self.export('site');self.call('v15_revision',hours=[{'dias':'todos','horario':'10:00-12:00'}]);self.assertRaises(ValueError,self.call,'v15_qualify',destino='site')
if __name__=='__main__':unittest.main(verbosity=2)
