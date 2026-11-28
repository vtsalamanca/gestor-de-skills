import unittest
import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from ecc_pilot.l4_observation import match_manifest
p="/tmp/cache/skills/one/SKILL.md";b=("# one\n"+"a"*100+"\n"+"b"*100+"\n"+"c"*100+"\n"+"d"*100+"\n").encode()
class Tests(unittest.TestCase):
 def test_full(self):self.assertTrue(match_manifest("cat "+p,b.decode(),{p:b})[0]["full_match"])
 def test_partial(self):
  r=match_manifest("sed -n '2,4p' "+p,"\n".join(b.decode().splitlines()[1:4]),{p:b})[0]
  self.assertEqual(r["kind"],"partial");self.assertFalse(r["full_match"])
 def test_pathless(self):self.assertEqual(match_manifest("cat other",b.decode(),{p:b})[0]["kind"],"full_content_path_unconfirmed")
 def test_mention(self):self.assertEqual(match_manifest("cat "+p,"unrelated",{p:b})[0]["kind"],"mention_only")
 def test_no_read(self):self.assertEqual(match_manifest("echo "+p,b.decode(),{p:b}),[])
