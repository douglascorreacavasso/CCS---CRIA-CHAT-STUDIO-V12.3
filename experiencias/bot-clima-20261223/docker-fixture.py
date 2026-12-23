import sys,os,pathlib,tempfile,copy,json
from unittest.mock import patch
root=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(root/'ccs'/'PROGRAMA_V1'))
import studio_weather_docker as W
w=json.loads((root/'proof'/'workflow-ccs-weather.json').read_bytes())
id_='ccsWeatherUi012345abcdef';checks=[]
def ck(k,b):
 assert b,k;checks.append(k)
def fails(k,fn):
 try:fn()
 except ValueError:checks.append(k);return
 raise AssertionError(k)
class Docker:
 def __init__(self,port=W.PORT_MAPPING,existing=False,alter=False,active=False):
  self.port=port;self.ids={'preserved'}|({id_} if existing else set());self.alter=alter;self.active=active;self.calls=[];self.input=None
 def run(self,*args,**kw):
  self.calls.append(args)
  if args[0]=='port':return self.port
  if args[2:]==('n8n','--version'):return W.N8N_VERSION
  if args[2:]==('n8n','list:workflow','--onlyId'):return '\n'.join(sorted(self.ids))
  if args[:4]==('exec','-i',W.CONTAINER,'tee'):
   assert args[4]=='/tmp/'+id_+'-in.json'
   self.input=json.loads(kw['stdin']);return ''
  if args[2:4]==('n8n','import:workflow'):
   assert args[4]=='--input=/tmp/'+id_+'-in.json';self.ids.add(self.input['id']);return ''
  if args[2:4]==('n8n','export:workflow'):return ''
  if args[0]=='cp':
   q=copy.deepcopy(self.input);q['active']=self.active
   if self.alter:q['nodes'][0]['name']='modified'
   pathlib.Path(args[2]).write_bytes(json.dumps([q],ensure_ascii=False).encode());return ''
  if args[2:]==('rm','-f','--','/tmp/'+id_+'-in.json','/tmp/'+id_+'-out.json'):return ''
  raise AssertionError('Unexpected CLI '+str(args))
def invoke(d,x=w):return W.import_fixed(x,root/'fixture-temp',run=d.run,make_id=lambda:id_)
ck('exact model allowlist',W.validate_weather(w)==w)
d=Docker(existing=True);fails('duplicate ID denied',lambda:invoke(d));ck('no import attempted',not any('import:workflow' in a for a in d.calls))
d=Docker(port='0.0.0.0:5679');fails('public bind denied',lambda:invoke(d));ck('no copy on wrong port',len(d.calls)==1)
d=Docker();r=invoke(d);ck('readback and original preserved',r['active'] is False and r['id']==id_ and 'preserved' in d.ids and r['same_nodes'])
ck('fixed temporary cleanup',d.calls[-1]==('exec',W.CONTAINER,'rm','-f','--','/tmp/'+id_+'-in.json','/tmp/'+id_+'-out.json'))
d=Docker(alter=True);fails('modified readback rejected',lambda:invoke(d))
d=Docker(active=True);fails('active readback rejected',lambda:invoke(d))
bad=copy.deepcopy(w);bad['nodes'][0]['credentials']={'key':'fixture'}
d=Docker();fails('credentials rejected before Docker',lambda:invoke(d,bad));ck('zero Docker commands on invalid workflow',not d.calls)
with patch.dict(os.environ,{'CCS_ENABLE_WEATHER_DOCKER':'0'}):
 fails('opt-in disabled',lambda:W.handle({'confirmed':True,'workflow':w}))
with patch.dict(os.environ,{'CCS_ENABLE_WEATHER_DOCKER':'1'}):
 fails('confirmation missing',lambda:W.handle({'confirmed':False,'workflow':w}))
print(json.dumps({'fixture_checks':checks,'passed':len(checks)},ensure_ascii=False))

