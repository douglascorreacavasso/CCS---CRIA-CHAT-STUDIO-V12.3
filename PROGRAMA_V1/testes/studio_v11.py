import json, unittest
from studio_v3 import Studio,s
from studio_v10 import F
class V11(Studio):
 def req(self,a,**kw):return s.dispatch(a,dict(id='bella',rev=self.p['rev'],**kw))
 def test_backup(self):
  n=self.req('v11_backup')['backup'];self.assertIn(n,self.req('v11_backups')['backups'])
 def test_restore(self):
  n=self.req('v11_backup')['backup'];self.do('ensinar',frase='novo horario',fala='horario');self.do('provas');r=self.p['rev'];self.do('v11_restore',backup=n);self.assertEqual(self.p['rev'],r+1);self.assertIsNone(self.p['provas']);self.assertNotIn('novo horario',self.p['chat'].get('frases_aprendidas',{}));self.assertEqual(len(self.req('v11_backups')['backups']),2)
 def test_tamper(self):
  n=self.req('v11_backup')['backup'];f=s.ROOT/'backups_v11/bella'/ (n+'.json');v=json.loads(f.read_text());v['data']['chat']['nome']='alterado';f.write_text(json.dumps(v));self.assertRaises(ValueError,self.req,'v11_restore',backup=n)
 def test_traversal(self):self.assertRaises(ValueError,self.req,'v11_restore',backup='../x')
 def test_ledger(self):
  self.req('v11_ledger_add',kind='receita',amount='100.10',description='Venda');self.req('v11_ledger_add',kind='despesa',amount='20.05',description='Custo');self.assertEqual(self.req('v11_ledger')['saldo'],8005)
 def test_money(self):
  for x in ('NaN','Infinity','-1','1.001',True):self.assertRaises(ValueError,self.req,'v11_ledger_add',kind='receita',amount=x,description='Teste')
 def test_isolation(self):
  self.req('v11_ledger_add',kind='receita',amount='10',description='Venda');n=self.req('v11_backup')['backup'];other=s.dispatch('criar',{'id':'outro','tipo':'atendimento','dados':self.d});self.assertEqual(s.dispatch('v11_ledger',{'id':'outro','rev':other['rev']})['saldo'],0);self.assertNotIn(n,s.dispatch('v11_backups',{'id':'outro','rev':other['rev']})['backups'])
 def test_layout(self):
  self.do('v10_save',flow=F);self.do('provas');h=self.p['provas']['hash'];self.do('v11_layout',layout={'inicio':[1,2]});self.assertEqual(self.p['layout_v11']['inicio'],[1,2]);self.assertEqual(self.p['provas']['hash'],h)
 def test_layout_invalid(self):self.assertRaises(ValueError,self.req,'v11_layout',layout={'inexistente':[1,2]})
 def test_diagnostics(self):
  self.assertFalse(self.req('v11_diagnostics')['provas_atuais']);self.do('provas');self.assertTrue(self.req('v11_diagnostics')['provas_atuais'])
if __name__=='__main__':
 r=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(V11(n) for n in V11.__dict__ if n.startswith('test_')));raise SystemExit(not r.wasSuccessful())
