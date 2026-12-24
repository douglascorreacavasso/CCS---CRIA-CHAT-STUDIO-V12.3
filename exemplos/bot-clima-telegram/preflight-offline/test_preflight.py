import copy, json, pathlib, subprocess, sys, unittest
from preflight import inspect, TELE
FIX=pathlib.Path(__file__).with_name("fixture.json")
def seed(): return json.loads(FIX.read_text(encoding="utf-8"))
def node(w,name): return next(x for x in w["nodes"] if x["name"]==name)
def local(w):
    for n in TELE: node(w,n)["credentials"]={"telegramApi":{"id":"fixture-reference-not-a-token","name":"Fictício"}}
    return w
def ready(w): return inspect(w,"local",True,True,True,True)
def codes(report): return {x["code"] for x in report["issues"]}
class Preflight(unittest.TestCase):
    def test_delivery(self): self.assertTrue(inspect(seed())["offline_gate"])
    def test_ready_declared_not_live(self):
        r=ready(local(seed()));self.assertTrue(r["offline_gate"]);self.assertFalse(r["live_verified"]);self.assertEqual(r["external_calls"],0)
    def test_unbound(self): self.assertTrue({"TELE_REF_1","TELE_REF_2","TELE_REF_3","SAME_TELE"}<=codes(ready(seed())))
    def test_mismatch(self):
        w=local(seed());node(w,TELE[2])["credentials"]["telegramApi"]["id"]="other-fixture-ref";self.assertIn("SAME_TELE",codes(ready(w)))
    def test_delivery_no_refs(self): self.assertIn("TELE_REF_1",codes(inspect(local(seed()))))
    def test_missing_manual_checks(self):
        r=inspect(local(seed()),"local"); self.assertTrue({"DEDICATED","ENV_ATTESTATION","ENV_ACCESS_ATTESTATION","WEBHOOK_ATTESTATION"}<=codes(r))
    def test_appid_literal(self):
        w=seed();p=node(w,"HTTP - Geocodificar")["parameters"]["queryParameters"]["parameters"]; p[-1]["value"]="a"*32;r=inspect(w);self.assertIn("HTTP_1",codes(r));self.assertIn("SECRET_SIGNAL",codes(r));self.assertNotIn("a"*32,json.dumps(r))
    def test_token_literal(self):
        w=seed();canary="123456789:"+("X"*30);node(w,TELE[0])["parameters"]["accessToken"]=canary;r=inspect(w);self.assertIn("SECRET_SIGNAL",codes(r));self.assertNotIn(canary,json.dumps(r))
    def test_wrong_recipient(self):
        w=seed();node(w,TELE[1])["parameters"]["chatId"]="12345";self.assertIn("CHAT_PAIR_2",codes(inspect(w)))
    def test_webhook_id_missing(self):
        w=seed();node(w,TELE[0]).pop("webhookId");self.assertIn("TRIGGER",codes(inspect(w)))
    def test_wrong_branch(self):
        w=seed();w["connections"]["Resposta válida?"]["main"].reverse();self.assertIn("GRAPH",codes(inspect(w)))
    def test_broken_edge(self):
        w=seed();w["connections"]["Telegram Trigger"]["main"][0][0]["node"]="not-a-node";self.assertIn("GRAPH",codes(inspect(w)))
    def test_duplicate_nodes(self):
        w=seed();w["nodes"].append(copy.deepcopy(w["nodes"][0]));self.assertIn("NODES",codes(inspect(w)))
    def test_duplicate_ids(self):
        w=seed();w["nodes"][1]["id"]=w["nodes"][0]["id"];self.assertIn("IDS",codes(inspect(w)))
    def test_pinned_data(self):
        w=seed();w["pinData"]={"synthetic":[{"json":{"fixture":123}}]};self.assertIn("PIN_DATA",codes(inspect(w)))
    def test_active(self):
        w=seed();w["active"]=True;self.assertIn("INACTIVE",codes(inspect(w)))
    def test_disabled(self):
        w=seed();w["nodes"][0]["disabled"]=True;self.assertIn("TYPES",codes(inspect(w)))
    def test_wrong_http_host(self):
        w=seed();node(w,"HTTP - Geocodificar")["parameters"]["url"]="https://invalid.example";self.assertIn("HTTP_1",codes(inspect(w)))
    def test_http_duplicate(self):
        w=seed();p=node(w,"HTTP - Geocodificar")["parameters"]["queryParameters"]["parameters"];p.append(copy.deepcopy(p[0]));self.assertIn("HTTP_1",codes(inspect(w)))
    def test_http_extra_authorization(self):
        w=seed();node(w,"HTTP - Geocodificar")["parameters"]["authentication"]="unexpected";self.assertIn("HTTP_1",codes(inspect(w)))
    def test_malformed_credentials(self):
        w=seed();node(w,TELE[0])["credentials"]=["fictitious"];self.assertIn("TELE_REF_1",codes(inspect(w)))
    def test_cli_exit_codes(self):
        p=pathlib.Path(__file__).with_name("preflight.py")
        for mode,expected in [("delivery",0),("local",2)]:
            r=subprocess.run([sys.executable,str(p),str(FIX),"--mode",mode],capture_output=True,text=True,check=False,timeout=4);self.assertEqual(r.returncode,expected);self.assertFalse(json.loads(r.stdout)["live_verified"])
if __name__=="__main__": unittest.main()

