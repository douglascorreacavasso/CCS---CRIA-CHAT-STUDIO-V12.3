import sys, unittest, tempfile, base64, io, json, zipfile, os, shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio_server as s, studio_feedback as f
from PIL import Image, ImageDraw, ImageFont
def fixture_font(size):
 # Local readable font first; no network/download or platform-specific assumption.
 candidates = [Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
               Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/'arial.ttf',
               Path('/System/Library/Fonts/Supplemental/Arial.ttf')]
 for candidate in candidates:
  if candidate.is_file():
   try:return ImageFont.truetype(str(candidate),size)
   except OSError:pass
 # FreeType-backed Pillow distributions include a scalable default.
 return ImageFont.load_default(size=size)

class T(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();s.ROOT=Path(self.tmp.name)
  self.p=s.dispatch('criar',{'id':'bella','tipo':'atendimento','dados':s.dispatch('analisar',{'texto':(s.BASE/'testes/bella_massa.txt').read_text(encoding='utf8')})})
 def tearDown(self):self.tmp.cleanup()
 def call(self,a,**kw):return s.dispatch(a,{'id':'bella','rev':self.p['rev'],**kw})
 def encoded(self,b):return base64.b64encode(b).decode()
 def test_text_and_csv(self):
  x=f.mine('dados.txt',self.encoded(b'Nome: Loja Aurora\nTelefone: 41999999999'));y=f.mine('precos.csv',self.encoded(b'Produto,Preco\nCafe,12.90'));r=f.analyze(s,'',[x,y]);self.assertEqual(r['dados']['empresa']['nome'],'Loja Aurora');self.assertEqual(len(r['fontes']),3)
 def test_pptx(self):
  out=io.BytesIO()
  with zipfile.ZipFile(out,'w') as z:z.writestr('ppt/slides/slide1.xml','<p:sld xmlns:p="p" xmlns:a="a"><a:t>Nome: Loja Aurora</a:t><a:t>Entrega: consultar</a:t></p:sld>')
  r=f.mine('folder.pptx',self.encoded(out.getvalue()));self.assertIn('Loja Aurora',r['texto'])
 @unittest.skipUnless(shutil.which('tesseract'),'Tesseract não disponível')
 def test_image_ocr(self):
  im=Image.new('RGB',(1300,450),'white');d=ImageDraw.Draw(im);font=fixture_font(64);d.text((35,45),'Nome: Loja Aurora\nTelefone: 41999999999',fill='black',font=font);b=io.BytesIO();im.save(b,format='PNG');r=f.mine('folder.png',self.encoded(b.getvalue()));self.assertIn('Aurora',r['texto']);print('OCR imagem:',repr(r['texto']))
 @unittest.skipUnless(shutil.which('tesseract'),'Tesseract não disponível')
 def test_scanned_pdf(self):
  im=Image.new('RGB',(1100,350),'white');d=ImageDraw.Draw(im);font=fixture_font(55);d.text((25,35),'Nome: Loja Aurora\\nTelefone: 41999999999',fill='black',font=font);out=io.BytesIO();im.save(out,format='PDF');r=f.mine('folder.pdf',self.encoded(out.getvalue()));self.assertIn('Aurora',r['texto']);self.assertIn('OCR',r['metodo'])
 def test_large_text(self):
  x=f.mine('grande.txt',self.encoded(('Texto comercial de exemplo.\n'*6000).encode()));self.assertGreater(len(x['texto']),100000)
 def test_learning_general_rule(self):
  s.dispatch('v13_learn',{'rotulo':'Prazo de garantia','pergunta':'Qual é o prazo de garantia?','confirmado':True});a=f.analyze(s,'Nome: Loja Aurora\nPrazo de garantia: 30 dias',[]);b=f.analyze(s,'Nome: Loja Norte\nPrazo de garantia: 90 dias',[]);self.assertTrue(any(x['resposta']=='30 dias' for x in a['dados']['faq']));self.assertTrue(any(x['resposta']=='90 dias' for x in b['dados']['faq']));self.assertNotIn('30 dias',str(f.rules(s)))
 def test_failed_source(self):
  d=f.analyze(s,'Nome: Loja Aurora',[{'nome':'folder.png','sha256':'não-verificado','texto':'','metodo':'Não identificado','erro':'OCR indisponível'}]);self.assertIn('folder.png: OCR indisponível',d['pendencias'])
 def test_sources(self):
  r=self.call('v13_sources',fontes=[{'nome':'dados.txt','texto':'exemplo'}],pendentes=['Garantia']);self.assertEqual(s.load('bella')['mineracao_v13']['pendentes'],['Garantia'])
 def test_catalog(self):
  cases=[f.scenario(i) for i in range(10000)];self.assertEqual(len({x['segmento'] for x in cases}),100);self.assertEqual(len({tuple(t['text'] for t in x['turns']) for x in cases}),10000);self.assertEqual(len(s.dispatch('v13_catalog',{})['casos']),50)
 def test_stress(self):
  r=self.call('v13_stress',ids=[0,1,5,6,7,8,9]);self.assertEqual(r['total'],7);self.assertEqual(len(r['results']),7);self.assertEqual(r['hash'],s.digest(self.p));self.assertTrue(all('responses' in t for c in r['results'] for t in c['turns']))
 def test_catalog_recognition_and_handoff(self):
  r=self.call('v13_stress',ids=[2,3,4,12,13,14]);self.assertEqual(r['passed'],6,r['results'])
 def test_stale_fix(self):
  with self.assertRaises(ValueError):self.call('v13_fix',hash='stale',ids=[0],sugestoes=[])
 def test_flow_auto_start(self):
  flow={'start':'inicio','trigger':'guia','auto_start':True,'nodes':[{'id':'inicio','type':'menu','text':'Olá, escolha.','options':[{'label':'Endereço','target':'fim'}]},{'id':'fim','type':'end','text':'Rua Exemplo','options':[]}]}
  p=self.call('v10_save',flow=flow);self.assertTrue(p['chat']['flow_v10']['auto_start']);import subprocess
  r=subprocess.run(['node','-e',"const m=require('./web/motor.js').criar(JSON.parse(process.argv[1]));let r=m.inicio();if(!r.respostas[0].texto.startsWith('Olá, escolha.')||!r.respostas[0].texto.includes('1. Endereço'))process.exit(1);let q=m.responder(r.estado,'Endereço');if(q.respostas[0].texto!=='Rua Exemplo')process.exit(2)",json.dumps(p['chat'])],cwd=s.BASE,capture_output=True);self.assertEqual(r.returncode,0,r.stderr)
if __name__=='__main__':unittest.main(verbosity=2)
