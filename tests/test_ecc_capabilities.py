import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from ecc_pilot.capability_matrix import assess
class CapabilityTests(unittest.TestCase):
 def req(self,surface="Codex",minimum="tested"):
  return {"surface":surface,"capability":"hooks","minimum":minimum,"requires_zero_cost":True}
 def obs(self,surface="Codex",level="tested",cost="zero"):
  return {"surface":surface,"capability":"hooks","level":level,"cost":cost,"evidence_sha256":"a"*64}
 def test_tested(self):self.assertTrue(assess([self.req()],[self.obs()])["all_met"])
 def test_discovery_not_execution(self):self.assertFalse(assess([self.req()],[self.obs(level="discovered")])["all_met"])
 def test_no_cross_surface_inheritance(self):
  r=assess([self.req(),self.req("ChatGPT")],[self.obs()]);self.assertEqual(r["met"],1)
 def test_unknown_cost(self):self.assertFalse(assess([self.req()],[self.obs(cost="unknown")])["all_met"])
 def test_paid_cost(self):self.assertFalse(assess([self.req()],[self.obs(cost="paid")])["all_met"])
 def test_included_cost(self):self.assertTrue(assess([self.req()],[self.obs(cost="included")])["all_met"])
 def test_missing_digest(self):
  a=self.obs();del a["evidence_sha256"]
  with self.assertRaises(ValueError):assess([self.req()],[a])
 def test_duplicate(self):
  with self.assertRaises(ValueError):assess([self.req()],[self.obs(),self.obs()])
 def test_unknown_surface(self):
  with self.assertRaises(ValueError):assess([self.req()],[self.obs("Other")])
 def test_e2e_required(self):self.assertFalse(assess([self.req(minimum="validated_e2e")],[self.obs()])["all_met"])
if __name__=="__main__":unittest.main()
