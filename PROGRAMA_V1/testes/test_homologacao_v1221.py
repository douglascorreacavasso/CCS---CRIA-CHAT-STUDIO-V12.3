import sys, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio_deployment as d
class Stop(unittest.TestCase):
 def test_drift(self):
  with patch.object(d,'local'),patch.object(d,'inspect_container',return_value={'Config':{'Image':'other'}}),patch.object(d,'docker') as m:
   with self.assertRaises(ValueError):d.stop()
   m.assert_not_called()
 def test_owned(self):
  obj={'Config':{'Image':d.IMAGE+':4.0.0'},'HostConfig':{'PortBindings':{'1880/tcp':[{'HostIp':'127.0.0.1','HostPort':'1881'}]}},'Mounts':[{'Type':'volume','Name':d.VOLUME,'Destination':'/data'}]}
  with patch.object(d,'local'),patch.object(d,'inspect_container',return_value=obj),patch.object(d,'docker') as m:
   d.stop();m.assert_called_once_with('stop',d.NAME,timeout=60)
if __name__=='__main__':unittest.main()
