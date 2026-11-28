import hashlib,pathlib,sys,tempfile,unittest,zipfile
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from ecc_pilot.release_manifest import verify
from ecc_pilot.canary_guard import evaluate
from ecc_pilot.project_dashboard import summarize,render
from ecc_pilot.specialist_catalog import candidates
from ecc_pilot.resource_budget import assess
from ecc_pilot.acceptance_plan import validate
def sha(x):return hashlib.sha256(x).hexdigest()
class ReleaseTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=pathlib.Path(self.tmp.name)/"test.zip"
 def fixture(self,member="a.txt"):
  with zipfile.ZipFile(self.p,"w") as z:z.writestr(member,b"hello")
  return dict(commit="a"*40,files={member:sha(b"hello")},file_count=1,archive={"sha256":sha(self.p.read_bytes())})
 def test_good(self):self.assertEqual(verify(self.p,self.fixture())["state"],"integrity_verified")
 def test_tampered_archive(self):
  m=self.fixture();m["archive"]["sha256"]="b"*64
  self.assertIn("archive_digest",verify(self.p,m)["issues"])
 def test_tampered_manifest(self):
  m=self.fixture();m["files"]["a.txt"]="b"*64
  self.assertIn("file_digest",verify(self.p,m)["issues"])
 def test_traversal(self):self.assertIn("unsafe_or_duplicate_member",verify(self.p,self.fixture("../bad"))["issues"])
 def test_file_set(self):
  m=self.fixture();m["file_count"]=2
  self.assertIn("file_set",verify(self.p,m)["issues"])
class CanaryTests(unittest.TestCase):
 def c(self,status="pass",scope="production"):return dict(id="a",status=status,scope=scope)
 def test_pass(self):self.assertEqual(evaluate(["a"],[self.c()])["state"],"ready_for_review")
 def test_fixture(self):self.assertEqual(evaluate(["a"],[self.c(scope="fixture")])["state"],"insufficient_production_evidence")
 def test_fail(self):self.assertEqual(evaluate(["a"],[self.c(status="fail")])["state"],"investigate_failure")
 def test_missing(self):self.assertEqual(evaluate(["a","b"],[self.c()])["pending"],["b"])
 def test_no_rollback(self):self.assertFalse(evaluate(["a"],[self.c(status="fail")])["automatic_rollback"])
class DashboardTests(unittest.TestCase):
 def test_counts(self):self.assertEqual(summarize([dict(id="a",name="Pilot",status="pilot_tested")])["counts"],{"pilot_tested":1})
 def test_not_homologated(self):self.assertFalse(summarize([dict(id="a",name="Pilot",status="pilot_tested")])["all_homologated"])
 def test_escape(self):self.assertIn("&lt;script&gt;",render(summarize([dict(id="a",name="<script>",status="pending")])))
 def test_duplicate(self):
  x=dict(id="a",name="Pilot",status="pending")
  with self.assertRaises(ValueError):summarize([x,x])
class SpecialistTests(unittest.TestCase):
 def s(self,**kw):return dict(dict(id="a",capabilities=["web"],availability="available",cost="zero",review="reviewed"),**kw)
 def test_match(self):self.assertEqual(candidates(["web"],[self.s()])["candidates"][0]["state"],"candidate_for_review")
 def test_missing(self):self.assertEqual(candidates(["test"],[self.s()])["candidates"],[])
 def test_cost(self):self.assertIn("cost",candidates(["web"],[self.s(cost="unknown")])["candidates"][0]["blockers"])
 def test_review(self):self.assertIn("review",candidates(["web"],[self.s(review="unknown")])["candidates"][0]["blockers"])
 def test_no_install(self):self.assertFalse(candidates(["web"],[self.s()])["installed"])
class ResourceTests(unittest.TestCase):
 def test_good(self):self.assertEqual(assess(4000,2,1000,2)["state"],"candidate_for_review")
 def test_ram(self):self.assertIn("memory_budget",assess(1000,2,900,1)["reasons"])
 def test_cpu(self):self.assertIn("cpu_budget",assess(4000,2,1000,3)["reasons"])
 def test_no_start(self):self.assertFalse(assess(4000,2,1000,2)["started"])
class AcceptanceTests(unittest.TestCase):
 def p(self,i="a",dep=None,c="c",required=True):return dict(id=i,depends_on=dep or [],criteria=[dict(id=c,evidence_type="test",required=required)])
 def test_valid(self):self.assertEqual(validate([self.p(),self.p("b",["a"],"d")])["initial_ready"],["a"])
 def test_cycle(self):
  with self.assertRaises(ValueError):validate([self.p("a",["b"]),self.p("b",["a"],"d")])
 def test_duplicate_criteria(self):
  with self.assertRaises(ValueError):validate([self.p(),self.p("b")])
 def test_required(self):
  with self.assertRaises(ValueError):validate([self.p(required=False)])
 def test_not_completed(self):self.assertFalse(validate([self.p()])["completed"])
if __name__=="__main__":unittest.main()
