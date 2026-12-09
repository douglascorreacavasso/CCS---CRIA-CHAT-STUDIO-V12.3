import unittest
from studio_v3 import Studio,s
import studio_intelligence as i
from emissor import dados_publicos
class V7(Studio):
 def test_profiles(self):self.assertEqual(len({x['id'] for x in i.PROFILES}),100)
 def test_holdout(self):
  tests=i.heldout(self.p['chat']);self.assertEqual(len(tests),150);self.assertEqual(len({i.normalized(t['turnos'][0]) for t in tests}),150)
 def test_evaluate(self):
  self.do('v7_evaluate');v=self.p['inteligencia']['avaliacao'];print('AVALIACAO V7',v);self.assertEqual(v['holdout_total'],150);self.assertNotIn('inteligencia_v7',self.p['chat'])
 def test_activate(self):
  self.do('v7_evaluate');self.assertTrue(self.p['inteligencia']['avaliacao']['elegivel']);self.do('v7_enable');self.assertTrue(self.p['chat']['inteligencia_v7']);self.assertIsNone(self.p['provas'])
 def test_block(self):
  with self.assertRaises(ValueError):self.do('v7_enable')
 def test_stale(self):
  self.do('v7_evaluate');self.do('cenario',cenario={'nome':'extra','turnos':['horario'],'esperado':'horario'})
  with self.assertRaises(ValueError):self.do('v7_enable')
 def test_formal(self):
  self.do('cenario',cenario={'nome':'a','turnos':['horario'],'esperado':'horario'});self.do('cenario',cenario={'nome':'b','turnos':['Horário!'],'esperado':'horario'});self.do('v7_formal');v=self.p['inteligencia']['formal'];self.assertEqual(v['distintos'],1);self.assertFalse(v['pronto_producao'])
 def test_export(self):
  self.p['chat']['inteligencia_v7']=True;self.assertTrue(dados_publicos(self.p['chat'],{})['inteligencia_v7'])
 def test_disable(self):
  self.do('provas');self.do('v7_disable');self.assertFalse(self.p['chat']['inteligencia_v7']);self.assertIsNone(self.p['provas'])
if __name__=='__main__':
 suite=unittest.TestSuite(V7(n) for n in V7.__dict__ if n.startswith('test_'));r=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(not r.wasSuccessful())
