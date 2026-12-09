import os,sys,tempfile,unittest,copy,threading,json,urllib.request,urllib.error
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio_server as s
class Studio(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();s.ROOT=Path(self.tmp.name);self.d=s.dispatch('analisar',{'texto':(s.BASE/'testes/bella_massa.txt').read_text()});self.p=s.dispatch('criar',{'id':'bella','tipo':'atendimento','dados':self.d})
 def tearDown(self):self.tmp.cleanup()
 def do(self,a,**kw):self.p=s.dispatch(a,dict(id='bella',rev=self.p['rev'],**kw));return self.p
 def test_persistencia(self):self.assertEqual(s.load('bella'),self.p)
 def test_duplicado(self):
  with self.assertRaises(ValueError):s.dispatch('criar',{'id':'bella','tipo':'atendimento','dados':self.d})
 def test_path(self):
  with self.assertRaises(ValueError):s.load('../bella')
 def test_revisao(self):
  with self.assertRaises(ValueError):s.dispatch('provas',{'id':'bella','rev':0})
 def test_preco(self):
  d=copy.deepcopy(self.d);d['produtos'][0]['preco']=-1
  with self.assertRaises(ValueError):self.do('dados',dados=d)
  self.assertEqual(s.load('bella')['rev'],1)
 def test_falas(self):
  f=copy.deepcopy(self.p['chat']['falas']);f[0]['texto']='Olá personalizado';self.do('falas',falas=f);self.assertEqual(s.load('bella')['chat']['falas'][0]['texto'],'Olá personalizado')
 def test_ensino_isolado(self):
  self.do('ensinar',frase='teste inedito',fala='horario');other=s.dispatch('criar',{'id':'outro','tipo':'atendimento','dados':self.d});self.assertEqual(self.p['chat']['frases_aprendidas']['teste inedito'],'horario');self.assertNotIn('frases_aprendidas',other['chat'])
 def test_cenario(self):
  self.do('cenario',cenario={'nome':'horario','turnos':['horario'],'esperado':'horario'});self.do('provas');q=self.p['provas'];self.assertEqual(q['total'],q['aprovados'])
 def test_export_bloqueado(self):
  with self.assertRaises(ValueError):self.do('exportar',destinos=['site'],nome_confirmado=self.p['chat']['nome'])
 def test_export_e_instalacao(self):
  self.do('provas');self.do('exportar',destinos=['site','whatsapp','instagram','windows','janela'],nome_confirmado=self.p['chat']['nome']);self.assertEqual(len(self.p['pacote']['destinos']),5);self.assertTrue(all(Path(x['zip']).exists() for x in self.p['pacote']['destinos']));self.do('instalacao',destino='site');self.assertEqual(len(self.p['instalacoes']),1)
 def test_invalidacao(self):
  self.do('provas');self.do('ensinar',frase='teste',fala='horario');self.assertIsNone(self.p['provas'])
 def test_http(self):
  server=s.ThreadingHTTPServer(('127.0.0.1',0),s.Handler);threading.Thread(target=server.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{server.server_port}'
  try:
   self.assertIn(s.TOKEN,urllib.request.urlopen(url).read().decode());r=urllib.request.Request(url+'/api/meta',data=b'{}',headers={'X-Studio-Token':s.TOKEN});self.assertEqual(len(json.load(urllib.request.urlopen(r))['clientes']),1)
   with self.assertRaises(urllib.error.HTTPError) as e:urllib.request.urlopen(urllib.request.Request(url+'/api/meta',data=b'{}'))
   self.assertEqual(e.exception.code,403)
  finally:server.shutdown();server.server_close()
if __name__=='__main__':unittest.main(verbosity=2)
