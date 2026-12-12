import sys,unittest,tempfile,copy,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio_server as s
import studio_workspace as w
class IdentityValidation(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.old=s.ROOT;s.ROOT=Path(self.tmp.name)
  self.report=s.dispatch('v13_analyze',{'texto':(s.BASE/'testes/lumina_tech.md').read_text(),'fontes':[]})
 def tearDown(self):s.ROOT=self.old;self.tmp.cleanup()
 def identity(self,name='',ref=''):return s.dispatch('v17_identity',{'nome':name,'referencia':ref})
 def commit(self,i,report=None):
  r=report or self.report;return s.dispatch('v16_commit',{'id':i,'tipo':'sac','rev':None,'dados':r['dados'],'fontes':r['fontes']})
 def test_name_from_markdown_and_plain(self):
  name='Lumina Tech Brasil Comércio e Tecnologia Ltda.';self.assertEqual(self.report['dados']['empresa']['nome'],name)
  r=s.dispatch('v13_analyze',{'texto':'1. Identidade e Contato\nNome da empresa: '+name+'\nCNPJ: fictício\nPagamento\nPIX: desconto de 5%','fontes':[]});self.assertEqual(r['dados']['empresa']['nome'],name);self.assertEqual(len(r['dados']['cadastro_detalhes']['politicas']),1)
 def test_document_only(self):
  r=s.dispatch('v13_analyze',{'texto':'','fontes':[{'nome':'empresa.txt','texto':'Razão social: Árvore & Cia.','sha256':'x','metodo':'TXT'}]});self.assertEqual(r['dados']['empresa']['nome'],'Árvore & Cia.')
 def test_slug_and_display(self):
  name=self.report['dados']['empresa']['nome'];i=self.identity(name);self.assertEqual(i['id'],'lumina-tech-brasil-comercio-e-tecnologia-ltda');self.assertEqual(i['nome'],name);self.assertFalse(s.path(i['id']).exists());self.assertEqual(self.commit(i['id'])['chat']['nome'],name)
 def test_collision_no_overwrite(self):
  i=self.identity('Lumina','lumina');self.commit(i['id']);n=self.identity('Lumina','LUMINA');self.assertEqual(n['id'],'lumina-2');self.assertTrue(n['colisao']);self.assertEqual(s.load('lumina')['rev'],1)
  with self.assertRaises(ValueError):self.commit('LUMINA')
 def test_reserved_long_unicode(self):
  for name in ('CON','PRN','AUX','LPT1','東京','x'*300,'../nome/empresa','Á & É'):
   i=self.identity(name)['id'];self.assertRegex(i,r'^[a-z0-9][a-z0-9-]{0,79}$');self.assertNotIn(i,w.WINDOWS_RESERVED)
 def test_manual_reference(self):self.assertEqual(self.identity('Empresa Real','REF cliente 1')['id'],'ref-cliente-1')
 def test_blank_invalid(self):
  for name in ('','   ','x'*301,'x\ny'):
   with self.assertRaises(ValueError):self.identity(name)
 def test_validation_without_mutation(self):
  for k,v in [('preco',-1),('tamanhos',[{'nome':'','preco':10}]),('nome','')]:
   r=copy.deepcopy(self.report);r['dados']['produtos'][0][k]=v
   with self.assertRaises(ValueError):self.commit('invalido',r)
   self.assertFalse(s.path('invalido').exists())
 def test_missing_name(self):
  r=copy.deepcopy(self.report);r['dados']['empresa']['nome']=' '
  with self.assertRaisesRegex(ValueError,'Empresa'):self.commit('invalido',r)
 def test_tabular_clipboard(self):
  r=s.dispatch('v13_analyze',{'texto':'Nome da empresa: Árvore & Cia.\nSKU\tProduto\tPreço\tGarantia\nSKU-1\tMouse sem fio\tR$ 49,90\t12 meses','fontes':[]});d=r['dados'];self.assertEqual(d['empresa']['nome'],'Árvore & Cia.');self.assertEqual(d['produtos'][0]['preco'],49.9);self.assertEqual(d['produtos'][0]['sku'],'SKU-1')
 def test_legacy_menu(self):
  r=s.dispatch('v13_analyze',{'texto':'Nome da empresa: Café da Praça\nCafé R$ 5,00','fontes':[]});self.assertEqual(r['dados']['empresa']['nome'],'Café da Praça');self.assertTrue(r['dados']['produtos'])
if __name__=='__main__':unittest.main(verbosity=2)
