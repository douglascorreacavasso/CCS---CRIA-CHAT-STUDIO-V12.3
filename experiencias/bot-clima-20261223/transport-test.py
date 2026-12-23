"""Mock only HTTP transport; never contacts real n8n or requests credentials."""
import json,sys,pathlib
from unittest.mock import patch
ROOT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'ccs'/'PROGRAMA_V1'))
import studio_automation as A
workflow=json.loads((ROOT/'proof'/'workflow-ccs-weather.json').read_text(encoding='utf-8'))
class Response:
 status=201
 def __init__(self,active=False):self.active=active
 def read(self,*a):return json.dumps({'id':'fixture-id','name':workflow['name'],'active':self.active}).encode()
class Transport:
 calls=[]
 active=False
 def __init__(self,host,port,timeout):
  assert host=='127.0.0.1' and port==5679 and timeout==15
 def request(self,method,path,body,headers):
  assert method=='POST' and path=='/api/v1/workflows'
  assert headers['X-N8N-API-KEY']=='fixture_test_only'
  payload=json.loads(body)
  assert payload=={k:workflow[k] for k in ('name','nodes','connections','settings')}
  assert not any('credentials' in n for n in payload['nodes'])
  self.calls.append(True)
 def getresponse(self):return Response(self.active)
 def close(self):pass
def denied(fn):
 try:fn()
 except ValueError:return
 raise AssertionError('expected denial')
with patch.object(A.http.client,'HTTPConnection',Transport):
 payload={'port':5679,'key':'fixture_test_only','workflow':workflow}
 denied(lambda:A.handle('v21_import',payload))
 assert not Transport.calls
 denied(lambda:A.handle('v21_import',{**payload,'confirmed':True,'port':1234}))
 assert not Transport.calls
 denied(lambda:A.handle('v21_import',{**payload,'confirmed':True,'workflow':{**workflow,'active':True}}))
 assert not Transport.calls
 result=A.handle('v21_import',{**payload,'confirmed':True})
 assert result['created'] and result['id']=='fixture-id' and result['active'] is False
 Transport.active=True
 denied(lambda:A.handle('v21_import',{**payload,'confirmed':True}))
 assert len(Transport.calls)==2
print('10 transport assertions passed; fixture only, n8n untouched')
