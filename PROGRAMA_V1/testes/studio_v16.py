import sys,unittest,tempfile,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio_server as s
import studio_workspace as w
class TestWorkspace(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();s.ROOT=Path(self.tmp.name);self.report=s.dispatch('v13_analyze',{'texto':(s.BASE/'testes/lumina_tech.md').read_text(),'fontes':[]})
 def tearDown(self):self.tmp.cleanup()
 def commit(self):return s.dispatch('v16_commit',{'id':'lumina','tipo':'sac','rev':None,**{k:self.report[k] for k in ('dados','fontes')}})
 def test_catalog(self):
  d=self.report['dados'];self.assertEqual([x['preco'] for x in d['produtos']],[69.9,349.9,219,189.5]);self.assertEqual([x['sku'] for x in d['produtos']],['LUM-001','LUM-002','LUM-003','LUM-004']);self.assertEqual(d['produtos'][1]['garantia'],'24 meses')
 def test_policies(self):
  d=self.report['dados'];self.assertEqual(len(d['cadastro_detalhes']['politicas']),9);self.assertEqual(len(d['faq']),9);self.assertEqual(d['extras']['taxa_entrega'],'');self.assertIn('299,00',next(x['resposta'] for x in d['faq'] if 'Frete grátis' in x['pergunta']));self.assertEqual(d['nao_entendido'],[])
 def test_identity(self):
  d=self.report['dados'];self.assertTrue(d['empresa']['nome'].startswith('Lumina Tech'));self.assertEqual(d['empresa']['cidade'],'Curitiba/PR');self.assertEqual(d['contatos']['telefone'],'(41) 99999-0000');self.assertEqual(d['horarios'][0]['fecha'],'18:00');self.assertEqual(d['cadastro_detalhes']['pessoas'],[])
 def test_merge_conflicts(self):
  d=self.report['dados'];n=copy.deepcopy(d);n['produtos'][0]['preco']=77;n['produtos'].append({'id':'p1','nome':'Mouse','preco':49.9,'categoria':'Geral','descricao':''});n['contatos']['site']='https://example.com';r=w.merge(d,n);self.assertEqual(r['dados']['produtos'][0]['preco'],69.9);self.assertEqual(len(r['dados']['produtos']),5);self.assertEqual(len({x['id'] for x in r['dados']['produtos']}),5);self.assertEqual(r['adicionados']['produtos'],1);self.assertEqual(r['adicionados']['contatos'],1);self.assertTrue(r['conflitos'])
 def test_atomic_commit(self):
  self.assertFalse(s.path('lumina').exists());p=self.commit();self.assertEqual(p['mineracao_v13']['fontes'],self.report['fontes']);self.assertEqual(p['rev'],1)
  with self.assertRaises(ValueError):self.commit()
  self.assertEqual(s.load('lumina')['rev'],1)
 def test_flow_atomic(self):
  p=self.commit();f={'start':'inicio','trigger':'guia','nodes':[{'id':'inicio','type':'menu','text':'Olá','options':[{'label':'Garantia','target':'fim'}]},{'id':'fim','type':'end','text':'Consulte a garantia do produto','options':[]}]};r=s.dispatch('v16_flow',{'id':'lumina','rev':p['rev'],'flow':f,'layout':{'inicio':[40,20],'fim':[260,20]}});self.assertEqual(r['rev'],2);self.assertEqual(r['layout_v11']['fim'],[260,20]);self.assertEqual(r['chat']['flow_v10'],f)
  with self.assertRaises(ValueError):s.dispatch('v16_flow',{'id':'lumina','rev':r['rev'],'flow':f,'layout':{'inexistente':[0,0]}})
  self.assertEqual(s.load('lumina')['rev'],2)
if __name__=='__main__':unittest.main(verbosity=2)
