import sys, unittest, tempfile, copy, sqlite3, json
from contextlib import closing
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio_server as s
from studio_construction import check_flow

class CAIN24(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.old=s.ROOT;s.ROOT=Path(self.tmp.name)
  d=s.dispatch('analisar',{'texto':'Empresa: QA\\nProduto: Caneca R$ 10,00'});d['empresa']['nome']='QA'
  self.a=s.dispatch('criar',{'id':'a','tipo':'sac','dados':d});self.b=s.dispatch('criar',{'id':'b','tipo':'sac','dados':d})
  self.flow={'start':'i','trigger':'guia','nodes':[{'id':'i','type':'menu','text':'Escolha','options':[{'label':'Informacoes','target':'m'}]},{'id':'m','type':'menu','text':'Informacoes','options':[{'label':'Horario','target':'h'},{'label':'Local','target':'l'}]},{'id':'h','type':'end','text':'9h','options':[]},{'id':'l','type':'end','text':'Rua Exemplo','options':[]}]}
 def tearDown(self):s.ROOT=self.old;self.tmp.cleanup()
 def propose(self,p,flow=None,authorized=True):
  return s.dispatch('cain24_propose',{'id':p['chat']['id'],'rev':p['rev'],'flow':flow or self.flow,'authorized':authorized})
 def feedback(self,p,a,ok):
  return s.dispatch('cain24_feedback',{'id':p['chat']['id'],'rev':p['rev'],'receipt':a['receipt'],'accepted':ok})
 def test_real_r24_and_graph(self):
  before=s.path('a').read_bytes();r=self.propose(self.a);self.assertEqual(len(r['alternatives']),2);x,y=r['alternatives']
  self.assertTrue(all(a['proof']['passed']==a['proof']['total']>0 for a in [x,y]))
  for a in r['alternatives']:
   f=copy.deepcopy(a['flow']);f['nodes'][0]['options'].pop();self.assertEqual(f,check_flow(self.flow))
  with self.assertRaises(ValueError):self.feedback(self.b,x,True)
  self.feedback(self.a,x,False);self.feedback(self.a,y,True)
  with self.assertRaises(ValueError):self.feedback(self.a,y,True)
  self.assertEqual(self.propose(self.a)['alternatives'][0]['target'],y['target'])
  self.assertEqual(self.propose(self.b)['alternatives'][0]['target'],x['target'])
  self.assertEqual(s.path('a').read_bytes(),before)
  with closing(sqlite3.connect(s.ROOT/'cain24'/'experience.sqlite')) as db:
   self.assertEqual(db.execute('pragma integrity_check').fetchone()[0],'ok')
   state=json.loads(db.execute('select state from graphs').fetchone()[0]);self.assertEqual(sum(e['acertos'] for e in state['arestas'].values()),1)
   self.assertEqual(sum(e['erros'] for e in state['arestas'].values()),1)
 def test_abstains_and_optin(self):
  with self.assertRaises(ValueError):self.propose(self.a,authorized=False)
  direct=copy.deepcopy(self.flow);direct['nodes'][0]['options'].extend([{'label':'Horario','target':'h'},{'label':'Local','target':'l'}]);self.assertEqual(self.propose(self.a,direct)['status'],'abstain')
  guarded=copy.deepcopy(self.flow);guarded['nodes'][1]['options'][0]['when']={'var':'role','equals':'required'};self.assertEqual(self.propose(self.a,guarded)['status'],'abstain')
  cycle=copy.deepcopy(self.flow);cycle['nodes'][1]['options'][0]['target']='i'
  with self.assertRaises(ValueError):self.propose(self.a,cycle)
if __name__=='__main__':unittest.main(verbosity=2)
