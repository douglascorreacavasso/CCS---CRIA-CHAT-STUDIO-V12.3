import sys,tempfile,unittest,copy,json,sqlite3,subprocess,os,zipfile
from datetime import date,timedelta
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio_server as s
import studio_contract as c
from emissor import emitir,DESTINOS
class T(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();s.ROOT=Path(self.tmp.name);self.p=s.dispatch('criar',{'id':'bella','tipo':'atendimento','dados':s.dispatch('analisar',{'texto':(s.BASE/'testes/bella_massa.txt').read_text()})})
 def tearDown(self):self.tmp.cleanup()
 def call(self,a,**b):return s.dispatch(a,{'id':'bella','rev':s.load('bella')['rev'],**b})
 def test_graph_private(self):
  f=s.ROOT/'interno/grafo_estrutural.sqlite3';self.assertTrue(f.exists());db=sqlite3.connect(f);rows=db.execute('select * from nodes').fetchall();db.close();self.assertTrue(rows);self.assertNotIn('Bella',str(rows));self.assertNotIn('grafo',c.portable(self.p['chat']))
 def test_ccb_roundtrip(self):
  doc=self.call('v14_portable');q=s.dispatch('v14_import',{'document':doc,'new_id':'new'});self.assertEqual(q['chat']['dados']['produtos'],self.p['chat']['dados']['produtos']);self.assertEqual(q['chat']['id'],'new');self.assertIsNone(q['provas'])
 def test_ccb_reject_action(self):
  doc=self.call('v14_portable');doc['chat']['falas'][0]['acao']='finalizar_pedido'
  with self.assertRaises(ValueError):s.dispatch('v14_import',{'document':doc,'new_id':'bad'})
 def test_reconstruct(self):
  f=s.dispatch('v14_reconstruct',{'rows':[{'label':'inicio','answer':'Olá, escolha uma opção.'},{'label':'Contato','answer':'Telefone da empresa.'}]});self.assertEqual(f['nodes'][0]['options'][0]['target'],'n1');self.assertTrue(f['auto_start']);self.call('v10_save',flow=f)
 def test_channel_limit(self):
  chat=copy.deepcopy(self.p['chat']);chat['flow_v10']={'nodes':[{'id':'n','options':[{'label':'a'*30,'target':'end'}]}]};self.assertFalse(c.channel(chat,'whatsapp')['ok'])
 def test_exports(self):
  self.assertEqual(len(DESTINOS),12);q=emitir(self.p['chat'],list(DESTINOS),str(s.ROOT/'exp'),{});self.assertEqual(len(q['destinos']),12)
  for d in q['destinos']:
   self.assertTrue(Path(d['zip']).exists());self.assertTrue((Path(d['pasta'])/'MANIFESTO_SHA256.json').exists());self.assertTrue(zipfile.is_zipfile(d['zip']))
 def test_pdf_tariffs(self):
  now=date.today();r=self.call('v14_quote',development=1000,monthly=100,rate='0.05',source='Tabela de teste',table_date=str(now),valid_until=str(now+timedelta(days=1)),signature='Teste',volumes=[1000,5000,10000],confirmed=True);self.assertEqual(r['scenarios'][0]['total_monthly'],'150.00');self.assertTrue(Path(r['arquivo']).read_bytes().startswith(b'%PDF'))
 def test_expired_tariffs(self):
  old=str(date.today()-timedelta(days=1))
  with self.assertRaises(ValueError):self.call('v14_quote',development=1,monthly=1,rate=1,source='teste',table_date=old,valid_until=old,volumes=[1,2,3],confirmed=True)
 def test_formal_repeated(self):
  with self.assertRaises(ValueError):self.call('v14_formal',cases=[{'nome':'q','turnos':['horario'],'esperado':'horario'}]*50,independentes=True,nome_confirmado=self.p['chat']['nome'])
 def test_formal_gate(self):
  cases=[{'nome':str(i),'turnos':['horario '+str(i)],'esperado':'horario'} for i in range(50)];r=self.call('v14_formal',cases=cases,independentes=True,nome_confirmado=self.p['chat']['nome']);self.assertEqual(r['formal_v14']['total'],50);self.assertFalse(r['formal_v14']['production_ready']);self.assertEqual(r['cenarios'],[])
 def test_session_sqlite(self):
  q=emitir(self.p['chat'],['whatsapp'],str(s.ROOT/'exp'),{});folder=Path(q['destinos'][0]['pasta']);env={**os.environ,'CRIA_CHAT_PERSIST_CONSENT':'1'}
  def run(script):return subprocess.check_output(['node','-e',script],cwd=folder,env=env,text=True).strip()
  self.assertEqual(run("let n=require('./nucleo_servidor'); console.log(n.responder('x','horario','test','evt1').length>0)"),'true')
  self.assertEqual(run("let n=require('./nucleo_servidor'); console.log(n.responder('x','horario','test','evt1').length)"),'0')
  f=folder/'sessoes.sqlite3';db=sqlite3.connect(f);self.assertEqual(db.execute('select count(*) from sessions').fetchone()[0],1);db.close()
  run("let n=require('./nucleo_servidor'); n.responder('x','apagar meus dados','test','evt2')")
  db=sqlite3.connect(f);self.assertEqual(db.execute('select count(*) from sessions').fetchone()[0],0);self.assertEqual(db.execute('select count(*) from events').fetchone()[0],0);db.close()
 def test_library(self):
  self.call('cenario',cenario={'nome':'Segredo comercial','turnos':['horario'], 'esperado':'horario'})
  from studio_specialization import CAT
  sec=next(iter(CAT));r=self.call('v14_library_preview',sector=sec,index=0);self.assertNotIn('Segredo comercial',str(r));self.assertNotIn('horario',str(r['receita']['entradas']));self.call('v14_library_promote',sector=sec,index=0,hash=r['hash'],confirmed=True);self.assertEqual(len(self.call('v14_library_list',sector=sec)['receitas']),1)
 def test_merge(self):
  f=s.dispatch('v14_reconstruct',{'rows':[{'label':'início','answer':'Resposta existente'}]});self.call('v10_save',flow=f);p=s.load('bella');p['specialization']={'entrevista':{'respostas':{'Teste':'Informação nova'}}};s.save(p);r=self.call('v14_merge');self.assertTrue(any(x==f['nodes'][0] for x in r['nodes']));self.assertEqual(len(r['nodes']),4)
 def test_graph_hidden(self):
  self.assertNotIn('grafo',s.browser_payload(self.p));self.assertNotIn('grafo',s.browser_payload(self.p)['historico'][0]['estado'])
 def test_fallback(self):
  f=s.ROOT/'fixture.json';f.write_text(json.dumps(self.p['chat']));script="const m=require('./web/motor').criar(require(process.argv[1]));let s=m.inicio().estado;let r;for(let i=0;i<3;i++){r=m.responder(s,'zzzzzzzz');s=r.estado}console.log(r.respostas.some(x=>x.resultado==='humano'))";self.assertEqual(subprocess.check_output(['node','-e',script,str(f)],cwd=s.BASE,text=True).strip(),'true')
if __name__=='__main__':unittest.main(verbosity=2)
