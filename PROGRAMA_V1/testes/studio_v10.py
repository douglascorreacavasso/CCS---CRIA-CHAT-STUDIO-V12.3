import unittest,copy,json,subprocess,io,zipfile,base64
from pathlib import Path
from studio_v3 import Studio,s
import studio_construction as v
from emissor import dados_publicos
F={'start':'inicio','trigger':'guia de atendimento','nodes':[{'id':'inicio','type':'menu','text':'Escolha','options':[{'label':'Café','target':'fim'}]},{'id':'fim','type':'end','text':'Espresso disponível','options':[]}]}
class V10(Studio):
 def test_save(self):
  self.do('provas');self.do('v10_save',flow=F);self.assertIsNone(self.p['provas']);self.assertEqual(self.p['chat']['flow_v10'],F)
 def test_cycle(self):
  f=copy.deepcopy(F);f['nodes'][0]['options'][0]['target']='inicio';self.assertRaises(ValueError,v.check_flow,f)
 def test_missing(self):
  f=copy.deepcopy(F);f['nodes'][0]['options'][0]['target']='ausente';self.assertRaises(ValueError,v.check_flow,f)
 def test_unreachable(self):
  f=copy.deepcopy(F);f['nodes'].append({'id':'outro','type':'end','text':'x','options':[]});self.assertRaises(ValueError,v.check_flow,f)
 def test_duplicate(self):
  f=copy.deepcopy(F);f['nodes'].append(f['nodes'][0]);self.assertRaises(ValueError,v.check_flow,f)
 def test_draft(self):
  self.do('v9_review',segmento='cafeteria',respostas={'tipos de café':'Espresso'});f=v.draft(self.p);self.assertEqual(f['nodes'][1]['text'],'Espresso')
 def test_export(self):
  self.do('v10_save',flow=F);self.assertEqual(dados_publicos(self.p['chat'],{})['flow_v10'],F)
 def test_provas(self):
  self.do('v10_save',flow=F);self.do('provas');r=self.p['provas']['resultados'];self.assertEqual(sum(x['ok'] for x in r if x['nome'].startswith('Fluxo V10')),2)
 def test_settings(self):
  self.do('v10_settings',tone='formal',context=True);self.assertTrue(self.p['chat']['context_v10']);self.assertEqual(self.p['chat']['tone_v10'],'formal')
 def test_disable(self):
  self.do('v10_save',flow=F);self.do('v10_disable');self.assertNotIn('flow_v10',self.p['chat'])
 def test_runtime(self):
  self.do('v10_save',flow=F);self.do('v10_settings',tone='formal',context=True)
  js="""const M=require('./web/motor.js'),c=JSON.parse(process.argv[1]),m=M.criar(c),e=m.inicio().estado;const a=require('assert');a(m.responder(e,'#v10:0').respostas[0].texto.includes('indisponível'));a(m.responder(e,'#v10start').respostas[0].fala==='v10_inicio');a(m.responder(e,'#v10:0').respostas[0].fala==='v10_fim');a(e.pedido.length===0);m.responder(e,'horario');a(m.responder(e,'pode repetir').respostas[0].acao==='mostrar_horario');e.etapa='confirmar';a(m.responder(e,'#v10start').respostas[0].texto.includes('indisponível'));a(e.etapa==='confirmar');"""
  subprocess.run(['node','-e',js,json.dumps(self.p['chat'])],cwd=s.BASE,check=True)
 def test_segment(self):
  self.do('v9_review',segmento='cafeteria',respostas={});r=s.dispatch('v10_segment_tests',{'id':'bella','rev':self.p['rev']});self.assertGreaterEqual(len(r['cenarios']),3)
 def archive(self,files):
  b=io.BytesIO()
  with zipfile.ZipFile(b,'w') as z:
   for n,d in files.items():z.writestr(n,d)
  return base64.b64encode(b.getvalue()).decode()
 def test_site_zip(self):
  self.do('provas');html='<html><body>Teste</body></html>';z=self.archive({'index.html':html,'pages/contato.html':html,'assets/style.css':'body{}'});r=s.dispatch('v10_site_zip',{'id':'bella','rev':self.p['rev'],'conteudo':z})
  with zipfile.ZipFile(r['arquivo']) as out:
   self.assertIn(b'../criachat-bella.js',out.read('pages/contato.html'));self.assertEqual(out.read('assets/style.css'),b'body{}');self.assertIn('criachat-bella.js',out.namelist())
 def test_zip_traversal(self):
  z=self.archive({'index.html':'<body></body>','../escape.txt':'x'});self.assertRaises(ValueError,v.integrate_zip,self.p['chat'],z,Path(self.tmp.name)/'out.zip')
 def test_site_proof_required(self):
  z=self.archive({'index.html':'<body></body>'});self.assertRaises(ValueError,s.dispatch,'v10_site_zip',{'id':'bella','rev':self.p['rev'],'conteudo':z})
if __name__=='__main__':
 r=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(V10(n) for n in V10.__dict__ if n.startswith('test_')));raise SystemExit(not r.wasSuccessful())
