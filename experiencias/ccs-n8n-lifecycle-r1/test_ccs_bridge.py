import os,sys,unittest
from pathlib import Path
try:
    from test_ccs_n8n_lifecycle import Mock,A
except ModuleNotFoundError:
    from test_lifecycle import Mock,A
import studio_n8n_lifecycle as C
ROOT=Path(__file__).resolve().parent
SRC=Path(os.environ.get("CCS_NEW_API_SOURCE",str(ROOT.parent/"newapi-r3/programa/candidato/server.py")))
LIFE=Path(os.environ.get("CCS_NEW_API_LIFECYCLE_SOURCE",str(ROOT/"ccs_n8n_lifecycle.py")))
class Bridge(unittest.TestCase):
    def do(self,action,body,driver=None,src=LIFE):
        return C.handle(action,body,api_source=SRC,lifecycle_source=src,driver=driver)
    def test_real_ccs_http_read_apply(self):
        d=Mock("exited")
        pre=self.do("v21_lifecycle_preflight",{"id":C.PROJECT},d)
        self.assertEqual(pre["next_action"],"start_existing");self.assertEqual(pre["new_api_status"],"completed");self.assertFalse(d.calls)
        res=self.do("v21_lifecycle_apply",{"id":C.PROJECT,"confirmed":True,"digest":pre["digest"],"action":"start_existing"},d)
        self.assertEqual(res["status"],"healthy");self.assertEqual(d.calls,[("start",A)])
    def test_other_client_blocked(self):
        with self.assertRaises(ValueError):self.do("v21_lifecycle_preflight",{"id":"other"},Mock())
    def test_arbitrary_arguments_blocked(self):
        with self.assertRaises(ValueError):self.do("v21_lifecycle_preflight",{"id":C.PROJECT,"host":"remote"},Mock())
    def test_bad_source_blob_blocked(self):
        with self.assertRaises(ValueError):self.do("v21_lifecycle_preflight",{"id":C.PROJECT},Mock(),src=SRC)
    def test_unconfirmed_action_blocked(self):
        with self.assertRaises(ValueError):self.do("v21_lifecycle_apply",{"id":C.PROJECT,"confirmed":False,"digest":"0"*64,"action":"create_and_start"},Mock())
    def test_linux_actual_install_probe_no_docker(self):
        pre=self.do("v21_lifecycle_preflight",{"id":C.PROJECT})
        self.assertFalse(pre["installed"]);self.assertEqual(pre["next_action"],"blocked")
if __name__=="__main__":unittest.main(verbosity=2)
