import hashlib,pathlib,sys,tempfile,unittest,json,os
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"skills/ingenieria-fiable/tools"))
import control_evidencias as ce
class EvidenceTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.p=pathlib.Path(self.tmp.name);(self.p/"a").write_bytes(b"proof")
  self.plan={"task":"t","criteria":[{"id":"read","required":True,"evidence_types":["readback"]}]}
 def receipt(self,**kw):return dict(dict(task="t",criterion="read",type="readback",state="passed",artifact="a",sha256=hashlib.sha256(b"proof").hexdigest()),**kw)
 def event(self,i=1,**kw):return dict(dict(event_id="e"+str(i),scope="s",pattern_id="p",incident_id="i"+str(i),rule="Comprobar el resultado antes de cerrar",outcome="supports",artifact="a",sha256=ce.file_sha(self.p,"a"),review="reviewed"),**kw)
 def test_regular(self):self.assertEqual(ce.evaluate(self.plan,[self.receipt()],self.p)["state"],"ready_for_review")
 def test_no_mandatory(self):
  self.plan['criteria'][0]['required']=False
  with self.assertRaises(ValueError):ce.evaluate(self.plan,[],self.p)
 def test_missing(self):self.assertEqual(ce.evaluate(self.plan,[],self.p)["state"],"not_ready")
 def test_tampered(self):
  (self.p/"a").write_text("alterado");self.assertEqual(ce.evaluate(self.plan,[self.receipt()],self.p)["criteria"][0]["state"],"invalid_evidence")
 def test_symlink_dir(self):
  (self.p/"d").symlink_to(self.p,target_is_directory=True)
  self.assertEqual(ce.evaluate(self.plan,[self.receipt(artifact="d/a")],self.p)["state"],"not_ready")
 def test_fifo(self):
  os.mkfifo(self.p/"fifo")
  self.assertEqual(ce.evaluate(self.plan,[self.receipt(artifact="fifo")],self.p)["state"],"not_ready")
 def test_backslash(self):
  with self.assertRaises(ValueError):ce.file_sha(self.p,"a\\x")
 def test_duplicate(self):self.assertEqual(ce.evaluate(self.plan,[self.receipt(),self.receipt()],self.p)["state"],"not_ready")
 def test_learning_held(self):
  r=ce.aggregate([self.event()],self.p)["candidates"][0]
  self.assertEqual(r["state"],"needs_evidence");self.assertFalse(r["automatic_promotion"])
 def test_same_evidence(self):
  with self.assertRaises(ValueError):ce.aggregate([self.event(1),self.event(2)],self.p)
 def test_no_secret_rule(self):
  with self.assertRaises(ValueError):ce.aggregate([self.event(rule="token: ficticio")],self.p)
 def test_propose_duplicate(self):
  rule="Comprobar el resultado antes de cerrar"
  c=dict(scope="s",pattern_id="p",rule=rule,state="review_candidate",support=3,contradict=0,automatic_promotion=False)
  inv=[dict(name="engineering",sha256="a"*64,description=rule,known_rules=[rule])]
  self.assertEqual(ce.propose([c],inv,"s")[0]["status"],"possible_duplicate")
 def test_propose_insufficient(self):
  c=dict(scope="s",pattern_id="p",rule="Comprobar el resultado antes de cerrar",state="needs_evidence",support=1,contradict=0,automatic_promotion=False)
  self.assertEqual(ce.propose([c],[],"s")[0]["status"],"insufficient_evidence")
if __name__=="__main__":unittest.main()
