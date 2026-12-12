"""Language preference contract, independent of any customer."""
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio_server as s

class Language(unittest.TestCase):
 def test_default_persistence_and_validation(self):
  original=s.ROOT
  try:
   with tempfile.TemporaryDirectory() as d:
    s.ROOT=Path(d)
    self.assertEqual(s.dispatch('ui_language_get',{}),{'language':'pt-BR'})
    self.assertEqual(s.dispatch('ui_language_save',{'language':'en'}),{'language':'en'})
    self.assertEqual(s.dispatch('ui_language_get',{}),{'language':'en'})
    for invalid in ('fr',None,[],{},True):
     with self.subTest(invalid=invalid),self.assertRaises(ValueError):
      s.dispatch('ui_language_save',{'language':invalid})
    self.assertEqual(s.dispatch('ui_language_get',{}),{'language':'en'})
    self.assertEqual(s.dispatch('meta',{})['clientes'],[])
    self.assertEqual(s.dispatch('ui_language_save',{'language':'pt-BR'}),{'language':'pt-BR'})
  finally:s.ROOT=original

if __name__=='__main__':unittest.main()
