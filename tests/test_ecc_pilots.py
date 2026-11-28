from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import tempfile, pathlib, hashlib, unittest
from ecc_pilot.quality_gate import evaluate
from ecc_pilot.learning_candidates import aggregate
class PilotTest(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.tmp.name)
  self.plan={"task":"T1","criteria":[{"id":"test","required":True,"evidence_types":["test"]},{"id":"delivery","required":True,"evidence_types":["readback"]}]}
 def tearDown(self): self.tmp.cleanup()
 def artifact(self,name,content):
  (self.root/name).write_text(content)
  return hashlib.sha256((self.root/name).read_bytes()).hexdigest()
 def receipt(self,i="test",kind="test",state="passed"):
  return {"task":"T1","criterion":i,"type":kind,"state":state,"artifact":i+".txt","sha256":self.artifact(i+".txt","fixture "+i)}
 def event(self,i,scope="project",outcome="supports",incident=None):
  name=f"ev{i}.txt"
  return {"event_id":f"ev{i}","scope":scope,"pattern_id":"p1","incident_id":incident or f"in{i}","rule":"Verify final result before declaring success","outcome":outcome,"artifact":name,"sha256":self.artifact(name,f"fixture evidence {i}"),"review":"reviewed"}
 def test_missing(self): self.assertEqual(evaluate(self.plan,[],self.root)["state"],"not_ready")
 def test_pass(self): self.assertEqual(evaluate(self.plan,[self.receipt(),self.receipt("delivery","readback")],self.root)["state"],"ready_for_review")
 def test_partial(self): self.assertEqual(evaluate(self.plan,[self.receipt()],self.root)["blockers"][0]["criterion"],"delivery")
 def test_fail(self): self.assertEqual(evaluate(self.plan,[self.receipt(state="failed")],self.root)["criteria"][0]["state"],"failed")
 def test_wrong_type(self): self.assertEqual(evaluate(self.plan,[self.receipt(kind="review")],self.root)["criteria"][0]["state"],"invalid_evidence")
 def test_tampered(self):
  r=self.receipt();(self.root/"test.txt").write_text("tampered")
  self.assertEqual(evaluate(self.plan,[r],self.root)["criteria"][0]["state"],"invalid_evidence")
 def test_traversal(self):
  r=self.receipt();r["artifact"]="../test.txt"
  self.assertEqual(evaluate(self.plan,[r],self.root)["criteria"][0]["state"],"invalid_evidence")
 def test_symlink(self):
  r=self.receipt();(self.root/"link").symlink_to(self.root/"test.txt");r["artifact"]="link"
  self.assertEqual(evaluate(self.plan,[r],self.root)["criteria"][0]["state"],"invalid_evidence")
 def test_duplicate_receipt(self):
  r=self.receipt();self.assertTrue(evaluate(self.plan,[r,r],self.root)["errors"])
 def test_empty_plan(self):
  with self.assertRaises(ValueError): evaluate({"task":"T1","criteria":[]},[],self.root)
 def test_learning_threshold(self):
  self.assertEqual(aggregate([self.event(i) for i in range(3)],self.root)["candidates"][0]["state"],"review_candidate")
 def test_learning_one(self):
  self.assertEqual(aggregate([self.event(1)],self.root)["candidates"][0]["state"],"needs_evidence")
 def test_learning_dedup(self):
  r=self.event(1);self.assertEqual(aggregate([r,r],self.root)["candidates"][0]["support"],1)
 def test_incident_dedup(self):
  self.assertEqual(aggregate([self.event(1,incident="same"),self.event(2,incident="same")],self.root)["candidates"][0]["support"],1)
 def test_conflict(self):
  self.assertEqual(aggregate([self.event(1,incident="same"),self.event(2,outcome="contradicts",incident="same")],self.root)["candidates"][0]["contradict"],1)
 def test_negative(self):
  x=aggregate([self.event(i) for i in range(3)]+[self.event(4,outcome="contradicts")],self.root)["candidates"][0]
  self.assertEqual(x["state"],"needs_evidence");self.assertFalse(x["automatic_promotion"])
 def test_scope(self):
  self.assertEqual(len(aggregate([self.event(1),self.event(2,scope="other")],self.root)["candidates"]),2)
 def test_event_conflict(self):
  a=self.event(1);b=dict(a,outcome="contradicts")
  with self.assertRaises(ValueError): aggregate([a,b],self.root)
 def test_invalid_artifact(self):
  a=self.event(1);a["sha256"]="wrong";self.assertEqual(aggregate([a],self.root)["rejected"],["ev1"])
 def test_unreviewed(self):
  a=self.event(1);a["review"]="self_report"
  with self.assertRaises(ValueError): aggregate([a],self.root)
 def test_secret(self):
  a=self.event(1);a["rule"]="Send password to the agent"
  with self.assertRaises(ValueError): aggregate([a],self.root)
 def test_malformed_criterion(self):
  r=self.receipt();r["criterion"]=[]
  self.assertEqual(evaluate(self.plan,[r],self.root)["state"],"not_ready")
 def test_same_evidence_multiple_incidents(self):
  a=self.event(1);b=dict(a,event_id="ev2",incident_id="in2")
  with self.assertRaises(ValueError): aggregate([a,b],self.root)
if __name__=="__main__": unittest.main()
