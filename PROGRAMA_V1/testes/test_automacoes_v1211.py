import sys, unittest, json
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio_automation as a

class Automation(unittest.TestCase):
    def test_confirmation(self):
        for action in ("v21_install","v21_stop","v21_import"):
            with self.assertRaises(ValueError): a.handle(action,{})
    def test_bad_version(self):
        for v in ("latest","1.2.3;ls","../test","",None):
            with self.assertRaises(ValueError): a.handle("v21_install",{"confirmed":True,"version":v})
    def test_remote_port(self):
        for port in (80,443,8000,"5678"):
            with self.assertRaises(ValueError): a.import_local(port,"abc123456",{})
    def test_invalid_workflow(self):
        for w in ({},{"active":True,"nodes":[]},{"active":False,"nodes":[{"type":"unknown"}]},{"active":False,"nodes":[{"type":"n8n-nodes-base.code","credentials":{}}]}):
            with self.assertRaises(ValueError): a.check_workflow(w)
    def test_valid_workflow(self):
        w={"name":"demo","nodes":[{"type":"n8n-nodes-base.code"}],"connections":{},"settings":{},"active":False}
        self.assertEqual(json.loads(a.check_workflow(w))["name"],"demo")
    def test_no_replacement(self):
        with patch.object(a,"local_docker"),patch.object(a,"owned_container",return_value=True),patch.object(a,"docker",return_value="wrong") as d:
            with self.assertRaises(ValueError): a.install("3.5.6")
            self.assertEqual(d.call_count,1)
    def test_stop_unmanaged(self):
        with patch.object(a,"local_docker"),patch.object(a,"owned_container",return_value=False),patch.object(a,"docker") as d:
            with self.assertRaises(ValueError): a.stop()
            d.assert_not_called()
    def test_remote_context(self):
        with patch.dict(a.os.environ,{"DOCKER_HOST":"tcp://example.com:2375"}),patch.object(a,"docker") as d:
            with self.assertRaises(ValueError): a.local_docker()
            d.assert_not_called()
    def test_occupied(self):
        with patch.object(a,"local_docker"),patch.object(a,"owned_container",return_value=False),patch.object(a,"occupied",return_value=True),patch.object(a,"owned_volume") as v:
            with self.assertRaises(ValueError): a.install("3.5.6")
            v.assert_not_called()
if __name__=="__main__": unittest.main()
