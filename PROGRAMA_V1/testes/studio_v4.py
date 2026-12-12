import unittest,copy,json
from studio_v3 import Studio,s
class V4(Studio):
 def test_history_create(self): self.assertEqual(self.p['historico'][0]['rev'],1)
 def test_history_change(self):
  d=copy.deepcopy(self.d);d['empresa']['nome']='Nova';self.do('dados',dados=d);self.assertEqual(len(self.p['historico']),2);self.assertEqual(self.p['historico'][0]['estado']['chat']['nome'],self.d['empresa']['nome'])
 def test_history_provas(self):
  self.do('provas');self.assertEqual(len(self.p['historico']),1)
 def test_compare(self):
  self.do('ensinar',frase='teste exclusivo',fala='horario');q=s.dispatch('comparar',{'id':'bella','rev':self.p['rev'],'historico_rev':1});self.assertIn('grafo',q);self.assertIn('chat',q)
 def test_restore(self):
  self.do('ensinar',frase='teste exclusivo',fala='horario');self.do('provas');self.do('restaurar',historico_rev=1);self.assertNotIn('frases_aprendidas',self.p['chat']);self.assertIsNone(self.p['provas']);self.assertEqual(self.p['rev'],4);self.assertEqual(self.p['chat']['versao_atual'],3)
 def test_missing_history(self):
  with self.assertRaises(ValueError):self.do('restaurar',historico_rev=999)
 def test_legacy_history(self):
  p=s.load('bella');p.pop('historico');s.path('bella').write_text(json.dumps(p));self.do('ensinar',frase='teste antigo',fala='horario');self.assertEqual(self.p['historico'][0]['motivo'],'Importação V3')
 def test_faq_validation(self):
  d=copy.deepcopy(self.d);d['faq']=[{'pergunta':'x','resposta':''}];
  with self.assertRaises(ValueError):self.do('dados',dados=d)
 def test_audit(self):
  self.do('provas');q=self.p['provas'];self.assertGreater(q['auditoria']['estados'],0);self.assertGreater(len(q['auditoria']['arestas']),0);self.assertFalse(q['formal']['pronto'])
 def test_scenario_distinct(self):
  for _ in range(2):self.do('cenario',cenario={'nome':'horario','turnos':['horario'],'esperado':'horario'})
  self.do('provas');self.assertEqual(self.p['provas']['cenarios_distintos'],1)
if __name__=='__main__':
 suite=unittest.TestSuite(V4(n) for n in V4.__dict__ if n.startswith('test_'));r=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(not r.wasSuccessful())
