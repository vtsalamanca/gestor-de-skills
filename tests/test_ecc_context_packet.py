from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import json, unittest
from ecc_pilot.context_packet import build_context
class PacketTest(unittest.TestCase):
 def rec(self,n,kind="verified_result",project="A",text="result",reviewed=True):
  return {"project":project,"revision":1,"ordinal":n,"kind":kind,"text":text,"reviewed":reviewed}
 def test_scope(self): self.assertEqual(len(build_context("A",1,[self.rec(1),self.rec(2,project="B")])["records"]),1)
 def test_priority(self): self.assertEqual(build_context("A",1,[self.rec(1),self.rec(2,"constraint")])["records"][0]["kind"],"constraint")
 def test_budget(self):
  p=build_context("A",1,[self.rec(i,text="a"*100) for i in range(10)],500)
  self.assertLessEqual(len(json.dumps(p,ensure_ascii=False)),500);self.assertGreater(p["omitted"],0)
 def test_essential_omitted(self): self.assertEqual(build_context("A",1,[self.rec(1,"open",text="x"*800)],500)["state"],"incomplete")
 def test_credential(self): self.assertEqual(build_context("A",1,[self.rec(1,text="token: fixture")])["excluded"],1)
 def test_unreviewed(self): self.assertEqual(build_context("A",1,[self.rec(1,reviewed=False)])["excluded"],1)
 def test_conflict(self):
  with self.assertRaises(ValueError): build_context("A",1,[self.rec(1),self.rec(1,text="other")])
 def test_duplicate(self):
  r=self.rec(1);self.assertEqual(len(build_context("A",1,[r,r])["records"]),1)
 def test_excluded_essential(self):
  self.assertEqual(build_context("A",1,[self.rec(1,"constraint",reviewed=False)])["state"],"incomplete")
if __name__=="__main__": unittest.main()
