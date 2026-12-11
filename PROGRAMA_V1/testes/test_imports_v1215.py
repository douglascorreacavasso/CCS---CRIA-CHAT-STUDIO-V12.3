import sys, unittest, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from studio_imports import parse_dify

class Imports(unittest.TestCase):
    def test_valid(self):
        d=json.loads(parse_dify("kind: app\napp:\n  name: Teste\nworkflow:\n  graph:\n    nodes: []\n    edges: []\n")["json"])
        self.assertEqual(d["app"]["name"],"Teste")
    def test_invalid(self):
        for s in ("kind: app\nkind: app","kind: app\nx: &a [1]\ny: *a","kind: app\nx: !!python/object:bad {}","kind: app\nx: .nan","kind: app\nx: 9007199254740993","kind: app\nx: 2020-01-01","kind: app\n1: x","kind: app\nconstructor: x","kind: app\nx: [","kind: app\nx: "+"["*45+"0"+"]"*45):
            with self.subTest(s=s):
                with self.assertRaises(ValueError): parse_dify(s)
if __name__=="__main__": unittest.main()
