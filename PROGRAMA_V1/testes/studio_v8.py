import unittest,copy
from studio_v3 import Studio,s
import studio_evolution as e
from emissor import dados_publicos
class V8(Studio):
 def test_profiles(self):self.assertEqual(len({x['id'] for x in e.PROFILES}),100)
 def test_partition(self):
  sets=[{e.normalized(t['text']) for c in e.cases(self.p['chat'],k,100,2) for t in c['turns']} for k in e.BANK];self.assertFalse(sets[0]&sets[1] or sets[0]&sets[2] or sets[1]&sets[2])
 def test_deterministic(self):self.assertEqual(e.cases(self.p['chat'],'train',100,2),e.cases(self.p['chat'],'train',100,2))
 def test_multiturn(self):self.assertTrue(any(len(c['turns'])>1 for c in e.cases(self.p['chat'],'test',200,0)))
 def test_unique(self):
  cs=e.cases(self.p['chat'],'test',5000,0);self.assertEqual(len(cs),len({tuple(e.normalized(t['text']) for t in c['turns']) for c in cs}))
 def test_evaluation(self):
  self.do('v8_evaluate',count=500,seed=0);r=self.p['evolution']['report'];print('V8 BENCH', {k:{x:y for x,y in v.items() if x not in ('failures','regressions')} for k,v in r['comparisons'].items()},'actual',r['actual'],'eligible',r['eligible'],'regressions',len(r['regressions']));self.assertNotIn('inteligencia_v8',self.p['chat']);self.assertTrue(r['actual']['test']>0)
 def test_block(self):
  with self.assertRaises(ValueError):self.do('v8_promote')
 def test_stale(self):
  self.do('v8_evaluate');self.do('ensinar',frase='nova frase',fala='horario')
  with self.assertRaises(ValueError):self.do('v8_promote')
 def test_quarantine(self):
  self.do('ensinar',frase='nova frase',fala='horario');self.do('v8_quarantine',phrase='nova frase');self.assertNotIn('nova frase',self.p['chat']['frases_aprendidas']);self.do('ensinar',frase='outra frase',fala='horario');self.assertNotIn('nova frase',self.p['chat']['frases_aprendidas']);self.do('v8_restore',phrase='nova frase');self.assertEqual(self.p['chat']['frases_aprendidas']['nova frase'],'horario')
 def test_graph(self):
  d=s.dispatch('v8_graph',{'id':'bella','rev':self.p['rev']});self.assertIn('graph',d)
 def test_export_flag(self):
  self.p['chat']['inteligencia_v8']=True;self.assertTrue(dados_publicos(self.p['chat'],{})['inteligencia_v8'])
 def test_promote(self):
  self.do('v8_evaluate',count=500,seed=0);self.assertTrue(self.p['evolution']['report']['eligible']);self.do('v8_promote');self.assertTrue(self.p['chat']['inteligencia_v8']);self.assertIsNone(self.p['provas'])
 def test_review(self):
  with self.assertRaises(ValueError):self.do('v8_formal_review',name='x',checks={})
  self.do('v8_formal_review',name=self.p['chat']['nome'],checks={'nome':True,'diferencas':True,'caminhos_sem_prova':True});self.assertFalse(self.p['evolution']['formal_review']['local_review_passed'])
 def test_bounds(self):
  with self.assertRaises(ValueError):self.do('v8_evaluate',count=5001)
if __name__=='__main__':
 r=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(V8(n) for n in V8.__dict__ if n.startswith('test_')));raise SystemExit(not r.wasSuccessful())
