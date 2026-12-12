import unittest,base64,io,zipfile
from studio_v3 import Studio,s
import studio_specialization as v
class V9(Studio):
 def test_catalog(self):self.assertEqual(len(v.CAT),100);self.assertTrue(all(len(q)>=3 for q in v.CAT.values()))
 def test_preview(self):
  r=v.review('cafeteria',{'tipos de café':'Espresso R$ 8,00'});self.assertIn('pagamentos',r['pendentes']);self.assertEqual(r['fluxo'][0]['id'],'inicio')
 def test_save(self):self.do('v9_review',segmento='cafeteria',respostas={'tipos de café':'espresso'});self.assertEqual(s.load('bella')['specialization']['entrevista']['segmento'],'cafeteria')
 def test_faq(self):
  self.do('provas');self.do('v9_faq',pergunta='Tem café?',resposta='Sim',origem='cadastro');self.assertIsNone(self.p['provas']);self.assertEqual(self.p['chat']['dados']['faq'][-1]['resposta'],'Sim')
  with self.assertRaises(ValueError):self.do('v9_faq',pergunta='Tem cafe?',resposta='Não',origem='outra')
 def test_html(self):self.assertNotIn('segredo',v.extract('site.html',base64.b64encode(b'<p>Cafe</p><script>segredo</script>').decode())['texto'])
 def test_csv(self):self.assertIn('Cafe | 8',v.extract('a.csv',base64.b64encode(b'Cafe,8').decode())['texto'])
 def test_docx(self):
  b=io.BytesIO();
  with zipfile.ZipFile(b,'w') as z:z.writestr('word/document.xml','<document><p><r><t>Cafe</t></r></p></document>')
  self.assertEqual(v.extract('a.docx',base64.b64encode(b.getvalue()).decode())['texto'],'Cafe')
 def test_xlsx(self):
  b=io.BytesIO();
  with zipfile.ZipFile(b,'w') as z:z.writestr('xl/worksheets/sheet1.xml','<worksheet><row><c t="inlineStr"><is><t>Cafe</t></is></c><c><v>8</v></c></row></worksheet>')
  self.assertEqual(v.extract('a.xlsx',base64.b64encode(b.getvalue()).decode())['texto'],'Cafe | 8')
 def test_reject(self):
  with self.assertRaises(ValueError):v.extract('a.exe',base64.b64encode(b'abc').decode())
 def test_invalid_sector(self):
  with self.assertRaises(ValueError):v.review('unknown',{})
 def test_pdf(self):
  from reportlab.pdfgen import canvas
  b=io.BytesIO();c=canvas.Canvas(b);c.drawString(50,700,'Cafe 8 reais');c.save()
  self.assertIn('Cafe 8 reais',v.extract('a.pdf',base64.b64encode(b.getvalue()).decode())['texto'])
 def test_checks(self):
  self.do('v9_review',segmento='cafeteria',respostas={});r=s.dispatch('v9_checks',{'id':'bella','rev':self.p['rev']});self.assertIn('Informação pendente: pagamentos',r['alertas'])
if __name__=='__main__':
 r=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(V9(n) for n in V9.__dict__ if n.startswith('test_')));raise SystemExit(not r.wasSuccessful())
