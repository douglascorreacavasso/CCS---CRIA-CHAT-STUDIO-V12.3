import unittest,tempfile,sys,json,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio_server as s
# Read the actual frontend contract, rather than freezing the old V12.9 limits.
ACADEMY=Path(__file__).resolve().parents[1]/'studio'/'tutorial.js'
QUIZ,COURSE,GUIDE=json.loads(subprocess.check_output(['node','-e',
 'global.window={};require(process.argv[1]);const a=window.CriaAula;console.log(JSON.stringify([a.lessons.length,a.course.length,a.guide.length]))',str(ACADEMY)],text=True))
class Academy(unittest.TestCase):
 def setUp(self):
  self.old=s.ROOT;self.tmp=tempfile.TemporaryDirectory();s.ROOT=Path(self.tmp.name)
 def tearDown(self):s.ROOT=self.old;self.tmp.cleanup()
 def save(self,**kw):return s.dispatch('aula_salvar',kw)
 def test_legacy(self):self.assertEqual(self.save(index=7,completed=[0,0,7]),{'index':7,'completed':[0,7]})
 def test_new(self):
  d=self.save(index=23,completed=[23,8,8],guide={'index':20,'completed':[20]},course={'index':15,'completed':[15,0,15]});self.assertEqual(d['completed'],[8,23]);self.assertEqual(d['course'],{'index':15,'completed':[0,15]});self.assertEqual(s.dispatch('aula_ler',{}),d)
 def test_preserve(self):
  self.save(index=1,completed=[0],guide={'index':4,'completed':[1]},course={'index':3,'completed':[1]});d=self.save(index=2,completed=[0,1]);self.assertEqual(d['guide']['index'],4);self.assertEqual(d['course']['index'],3)
 def test_invalid(self):
  for b in [dict(index=QUIZ),dict(completed=[QUIZ]),dict(course={'index':COURSE}),dict(course={'completed':[COURSE]}),dict(course={'completed':[True]}),dict(course='bad'),dict(guide={'index':GUIDE}),dict(guide={'completed':[GUIDE]})]:
   with self.subTest(b=b),self.assertRaises(ValueError):self.save(**b)
 def test_current_boundaries(self):
  d=self.save(index=QUIZ-1,completed=[QUIZ-1,23],course={'index':COURSE-1,'completed':[COURSE-1,15]},guide={'index':GUIDE-1,'completed':[GUIDE-1]})
  self.assertEqual(d['index'],QUIZ-1);self.assertEqual(d['course']['index'],COURSE-1);self.assertEqual(d['guide']['index'],GUIDE-1)
  self.assertEqual(s.dispatch('aula_ler',{}),d)
 def test_no_write_on_invalid(self):
  old=self.save(index=1,completed=[0],course={'index':0,'completed':[0]})
  with self.assertRaises(ValueError):self.save(index=3,completed=[1],course={'index':-1})
  self.assertEqual(s.dispatch('aula_ler',{}),old)
 def test_no_client_creation(self):
  self.save(index=10,completed=[0,8],course={'index':5,'completed':[0,5]});self.assertEqual(s.dispatch('meta',{})['clientes'],[])
if __name__=='__main__':unittest.main(verbosity=2)
