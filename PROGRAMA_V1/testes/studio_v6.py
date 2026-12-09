import unittest,copy,json
from pathlib import Path
from studio_v3 import Studio,s
import studio_growth as g
class V6(Studio):
 def test_sectors(self):self.assertEqual(len(g.SECTORS),20)
 def test_interview(self):
  self.do('growth_save_interview',segmento='pizzaria',respostas={'tamanhos':'P M G'});self.assertIn('bordas',self.p['growth']['entrevista']['pendentes'])
 def test_library(self):
  self.do('growth_library');self.assertIn('qual o expediente',self.p['chat']['frases_aprendidas']);self.assertIsNone(self.p['provas'])
 def test_training(self):
  self.do('growth_train');t=self.p['growth']['treino'];self.assertGreater(t['total'],0);self.assertEqual(t['hash'],s.digest(self.p));self.assertNotIn('frases_aprendidas',self.p['chat'])
 def test_promotion_block(self):
  with self.assertRaises(ValueError):self.do('growth_promote')
 def test_design(self):
  self.do('growth_design',nome='Assistente',cor='#123456',lado='esquerda',tom='formal');from emissor import dados_publicos;self.assertEqual(dados_publicos(self.p['chat'],{})['visual']['nome'],'Assistente')
 def test_quote(self):
  self.do('growth_save_quote',valores={'base':100,'acrescimo':30});q=self.p['growth']['orcamento'];self.assertEqual(q['preco'],'130.00');self.assertTrue(Path(q['arquivo']).exists())
 def test_quote_invalid(self):
  with self.assertRaises(ValueError):g.quote({'base':-1})
 def test_site(self):
  self.do('provas');src='<html><body><p>Original</p></body></html>';self.do('growth_integrate',html=src);d=Path(self.p['growth']['integracao']['pasta']);self.assertEqual((d/'original.html').read_text(),src);self.assertIn('criachat-bella.js',(d/'integrado.html').read_text());self.assertTrue((d/'criachat-bella.js').exists())
 def test_maintenance(self):
  self.do('growth_maintenance',nota='Revisar',status='revisar');self.assertEqual(len(self.p['growth']['manutencao']),1)
 def test_shared_promotion(self):
  self.do('growth_train');self.assertTrue(self.p['growth']['treino']['elegivel']);self.do('growth_promote');lib=json.loads((s.ROOT/'biblioteca'/'generica.json').read_text());self.assertIn('qual o expediente',lib['mostrar_horario']);self.assertNotIn('bella',json.dumps(lib));self.assertEqual(len(s.dispatch('meta',{})['clientes']),1)
 def test_stale_candidate(self):
  self.do('growth_train');self.do('cenario',cenario={'nome':'extra','turnos':['horario'],'esperado':'horario'});
  with self.assertRaises(ValueError):self.do('growth_promote')
 def test_duplicate_site(self):
  with self.assertRaises(ValueError):g.integrate(self.p['chat'],'<body><script src="criachat-bella.js"></script></body>',s.ROOT/'invalid')
 def test_design_invalid(self):
  with self.assertRaises(ValueError):self.do('growth_design',nome='Teste',cor='red;display:none',lado='direita',tom='formal')
if __name__=='__main__':
 suite=unittest.TestSuite(V6(n) for n in V6.__dict__ if n.startswith('test_'));r=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(not r.wasSuccessful())
