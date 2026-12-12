import unittest,zipfile
from studio_v3 import Studio,s
from studio_final import verify_backup,restore_backup
from studio_v10 import F
from unittest.mock import patch
from studio_connect import public_target, read_vault
class V12(Studio):
 def test_academy(self):
  self.assertEqual(s.dispatch('v12_academy',{})['xp'],0)
  self.assertFalse(s.dispatch('v12_exercise',{'lesson':1,'answer':'25'})['ok'])
  self.assertEqual(s.dispatch('v12_exercise',{'lesson':1,'answer':'2500'})['xp'],100)
  self.assertEqual(s.dispatch('v12_exercise',{'lesson':1,'answer':'2500'})['xp'],100)
 def test_practice_engine(self):self.assertTrue(s.dispatch('v12_exercise',{'lesson':3,'answer':'horario'})['ok'])
 def test_invalid(self):self.assertRaises(ValueError,s.dispatch,'v12_exercise',{'lesson':99,'answer':'x'})
 def test_full_backup(self):
  s.dispatch('v11_ledger_add',{'id':'bella','rev':self.p['rev'],'kind':'receita','amount':'12.50','description':'teste'})
  b=s.dispatch('v12_full_backup',{});self.assertEqual(verify_backup(b['arquivo']),b['arquivos'])
  with zipfile.ZipFile(b['arquivo']) as z:self.assertIn('operacoes.sqlite3',z.namelist());self.assertIn('bella.json',z.namelist())
 def test_restore_new(self):
  b=s.dispatch('v12_full_backup',{});dest=s.ROOT/'restored';restore_backup(b['arquivo'],dest);self.assertTrue((dest/'bella.json').exists());self.assertRaises(ValueError,restore_backup,b['arquivo'],dest)
 def test_segment(self):
  self.do('v10_save',flow=F);r=s.dispatch('v12_segment_proofs',{'id':'bella'});self.assertGreater(r['total'],0);self.assertEqual(r['total'],r['aprovados'])
 def test_vault(self):
  b={'id':'bella','password':'senha-ficticia-forte','name':'token','value':'segredo-ficticio'};self.assertEqual(s.dispatch('v12_vault_save',b)['names'],['token']);self.assertNotIn('segredo-ficticio',(s.ROOT/'cofre_v12/bella.json').read_text());self.assertEqual(read_vault(s,'bella',b['password'])['token'],b['value']);self.assertRaises(ValueError,read_vault,s,'bella','senha-errada-forte');self.assertEqual(s.dispatch('v12_vault_delete',b)['names'],[])
 def test_public_target(self):
  import socket
  with patch('studio_connect.socket.getaddrinfo',return_value=[(socket.AF_INET,socket.SOCK_STREAM,6,'',('127.0.0.1',443))]):self.assertRaises(ValueError,public_target,'https://example.com')
  with patch('studio_connect.socket.getaddrinfo',return_value=[(socket.AF_INET,socket.SOCK_STREAM,6,'',('93.184.215.14',443))]):self.assertEqual(public_target('https://example.com/path')[2],'/path')
  self.assertRaises(ValueError,public_target,'http://example.com')
 def test_url_import(self):
  with patch('studio_connect.fetch_public',return_value=b'<html><body>Empresa: Loja</body></html>'):self.assertIn('Loja',s.dispatch('v12_url_import',{'url':'https://example.com'})['texto'])
 def test_connector(self):
  with patch('studio_connect.fetch_public',return_value=b'{"ok":true}'):self.assertTrue(s.dispatch('v12_connector_test',{'url':'https://example.com'})['preview']['ok'])
 def test_conditional(self):
  import subprocess,json
  f={'start':'inicio','trigger':'guia de atendimento','nodes':[{'id':'inicio','type':'menu','text':'Escolha','options':[{'label':'Sim','target':'menu','set':{'var':'vip','value':'sim'}},{'label':'Não','target':'menu','set':{'var':'vip','value':'nao'}}]},{'id':'menu','type':'menu','text':'Opções','options':[{'label':'Especial','target':'vip','when':{'var':'vip','equals':'sim'}},{'label':'Normal','target':'fim'}]},{'id':'vip','type':'end','text':'Especial','options':[]},{'id':'fim','type':'end','text':'Normal','options':[]}]}
  self.do('v10_save',flow=f);self.do('provas');self.assertEqual(self.p['provas']['aprovados'],self.p['provas']['total'])
  js="""const m=require('./web/motor.js').criar(JSON.parse(process.argv[1])),a=require('assert');let e=m.inicio().estado;m.responder(e,'#v10start');let r=m.responder(e,'#v10:1');a.equal(r.respostas[0].opcoes.length,1);a(m.responder(e,'#v10:0').respostas[0].texto.includes('indisponível'));m.responder(e,'#v10start');r=m.responder(e,'#v10:0');a.equal(r.respostas[0].opcoes.length,2);a.equal(m.responder(e,'#v10:0').respostas[0].fala,'v10_vip');"""
  subprocess.run(['node','-e',js,json.dumps(self.p['chat'])],cwd=s.BASE,check=True)
 def test_transaction_safety(self):
  import subprocess,json
  js="""const m=require('./web/motor.js').criar(JSON.parse(process.argv[1])),a=require('assert');let e=m.inicio().estado;let id=JSON.parse(process.argv[1]).dados.produtos[0].id;m.responder(e,'#add:'+id);m.responder(e,'#acao:confirmar_pedido');m.responder(e,'sim e nao');a.equal(e.etapa,'confirmar');m.responder(e,'sim');m.responder(e,'qual horario');a.equal(e.etapa,'endereco');m.responder(e,'Rua Exemplo 10 Centro');a.equal(e.etapa,'pagamento');m.responder(e,'qual horario');a.equal(e.etapa,'pagamento');a(!e.finalizado);m.responder(e,'Pix ou dinheiro');a(!e.finalizado);m.responder(e,'Pix');a(e.finalizado);let r=m.responder(e,'cancelar');a(e.finalizado);a(!r.respostas.some(x=>x.resultado));e=m.inicio().estado;m.responder(e,'nao quero Margherita');a.equal(e.pedido.length,0);m.responder(e,'#add:'+id);m.responder(e,'cancelar');a.equal(e.pedido.length,0);"""
  subprocess.run(['node','-e',js,json.dumps(self.p['chat'])],cwd=s.BASE,check=True)
 def test_price(self):
  v=s.dispatch('v12_price_get',{})['settings'];v.update(hora=100,horas=5,acrescimo=20);self.assertEqual(s.dispatch('v12_price_set',{'settings':v})['estimate']['preco'],'600.00');self.assertEqual(s.dispatch('v12_price_get',{})['settings']['hora'],100)
 def test_sector_training(self):
  self.do('v9_review',segmento='cafeteria',respostas={'tipos de café':'Espresso e coado'});self.do('v12_sector_train',topic='tipos de café',confirmed=True);r=self.p['sector_candidate_v12'];self.assertTrue(r['eligible'],r);self.do('v12_sector_promote');self.assertEqual(len(self.p['chat']['faq_aliases_v12']),3);self.assertIsNone(self.p['provas'])
 def test_visual(self):
  self.do('v12_visual',visual={'theme':'escuro','radius':20,'width':400,'avatar':'🤖'});self.assertEqual(self.p['chat']['visual']['theme'],'escuro');self.assertIsNone(self.p['provas'])
if __name__=='__main__':
 r=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(V12(n) for n in V12.__dict__ if n.startswith('test_')));raise SystemExit(not r.wasSuccessful())
