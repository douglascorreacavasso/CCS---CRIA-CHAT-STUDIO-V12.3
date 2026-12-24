import unittest
from pathlib import Path
from test_n8n_target import DRAFT,ANCHOR,digest,graph,Fake
import studio_n8n_targets as bridge
import studio_project_newapi as B
import hashlib
HERE=Path(__file__).parent
PROJECT={"chat":{"id":"project-test"},"rev":3}
PROFILE={"id":"project-test","runtime":"npm","base":"http://127.0.0.1:45678","anchor_id":"anchor","anchor_sha":digest(graph(ANCHOR))}
def compiler():
    c={"revision":3,"workflow":DRAFT,"config":{}}
    return {**c,"digest":hashlib.sha256(B.canonical(c)).hexdigest()}
class Bridge(unittest.TestCase):
    def setUp(self):self.f=Fake();self.f.health="ok"
    def call(self,action,body,project=PROJECT,compile_func=compiler,target=HERE/"ccs_n8n_target.py"):
        return bridge.handle(action,body,project,compile_func,HERE/"server.py",target,PROFILE,"fixture-key",transport_factory=lambda _:self.f)
    def test_project_probe_and_export(self):
        body={"id":"project-test","revision":3}
        p=self.call("probe",body)
        self.assertTrue(p["connection_verified"])
        self.assertFalse(p["ready_for_telegram"])
        r=self.call("export",{**body,"confirmed":True,"expected_digest":p["digest"]})
        self.assertEqual(r["workflow"],DRAFT);self.assertEqual(r["deployment"],"not_sent")
        self.assertEqual(r["revision"],3)
    def test_wrong_project_or_revision(self):
        for body in ({"id":"other","revision":3},{"id":"project-test","revision":2},{"id":"project-test","revision":3,"key":"not_allowed"}):
            with self.assertRaises(ValueError):self.call("probe",body)
    def test_digest_changed_or_compiler_changed(self):
        body={"id":"project-test","revision":3}
        p=self.call("probe",body)
        with self.assertRaises(ValueError):self.call("export",{**body,"confirmed":True,"expected_digest":"0"*64})
        with self.assertRaises(ValueError):self.call("export",{**body,"confirmed":True,"expected_digest":p["digest"]},compile_func=lambda:{**compiler(),"digest":"0"*64})
    def test_source_pin(self):
        with self.assertRaises(ValueError):self.call("probe",{"id":"project-test","revision":3},target=HERE/"server.py")
if __name__=="__main__":unittest.main(verbosity=2)
