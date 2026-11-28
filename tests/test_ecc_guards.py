import pathlib,sys,unittest,tempfile,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from ecc_pilot.retry_guard import decide
from ecc_pilot.action_policy import assess as policy
from ecc_pilot.supply_chain import verify,compare
from ecc_pilot.change_impact import impact
from ecc_pilot.knowledge_freshness import check
from ecc_pilot.regression_evidence import assess
class RetryTests(unittest.TestCase):
 def a(self,id="a",state="failed",h="h",reconciled=False):return dict(id=id,state=state,hypothesis=h,reconciled=reconciled)
 def test_new(self):self.assertEqual(decide([],"h"),"eligible_for_review")
 def test_same(self):self.assertEqual(decide([self.a()],"h"),"new_hypothesis_required")
 def test_uncertain(self):self.assertEqual(decide([self.a(state="unknown")],"other"),"reconcile")
 def test_pass(self):self.assertEqual(decide([self.a(state="passed")],"other"),"already_passed")
 def test_budget(self):self.assertEqual(decide([self.a()],"other",1),"budget_exhausted")
 def test_reconciled(self):self.assertEqual(decide([self.a(state="unknown",reconciled=True)],"other"),"eligible_for_review")
class PolicyTests(unittest.TestCase):
 def a(self,**kw):return dict(dict(kind="inspect",scope="p",effect="read",cost="zero"),**kw)
 def test_allow(self):self.assertEqual(policy(self.a(),{("inspect","p","read")}),"eligible_for_review")
 def test_scope(self):self.assertEqual(policy(self.a(scope="q"),{("inspect","p","read")}),"not_allowlisted")
 def test_destructive(self):self.assertEqual(policy(self.a(effect="destructive"),{("inspect","p","destructive")}),"explicit_authorization_required")
 def test_external(self):self.assertEqual(policy(self.a(effect="external"),set()),"explicit_authorization_required")
 def test_unknown_cost(self):self.assertEqual(policy(self.a(cost="unknown"),set()),"cost_blocked")
class SupplyTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=pathlib.Path(self.tmp.name);(self.root/"a").write_text("original");self.e=dict(id="a",origin="https://example.org/repo",commit="a"*40,artifact="a",sha256=hashlib.sha256(b"original").hexdigest())
 def test_match(self):self.assertTrue(verify([self.e],self.root)["integrity_complete"])
 def test_mismatch(self):
  (self.root/"a").write_text("changed");self.assertEqual(verify([self.e],self.root)["entries"][0]["state"],"digest_mismatch")
 def test_unpinned(self):self.assertEqual(verify([dict(self.e,commit="main")],self.root)["entries"][0]["state"],"unpinned")
 def test_traversal(self):self.assertFalse(verify([dict(self.e,artifact="../a")],self.root)["integrity_complete"])
 def test_origin(self):self.assertEqual(compare([self.e],[dict(self.e,origin="https://other.org")])["origin_changed"],["a"])
class ImpactTests(unittest.TestCase):
 def test_transitive(self):self.assertEqual(impact({"p.a":"from .b import x","p.b":"from .c import y","p.c":"y=1"},["p.c"])["affected"],["p.a","p.b","p.c"])
 def test_dynamic(self):self.assertEqual(impact({"a":"importlib.import_module(name)","b":"x=1"},["b"])["dynamic_uncertainty"],["a"])
 def test_independent(self):self.assertEqual(impact({"a":"import math","b":"x=1"},["b"])["affected"],["b"])
class FreshTests(unittest.TestCase):
 def r(self,**kw):return dict(dict(id="a",component="p",version="1",review_by=None,superseded_by=None),**kw)
 def test_version(self):self.assertIn("version_differs",check([self.r()],{"p":"2"},"2026-11-28")[0]["signals"])
 def test_expiry(self):self.assertIn("review_overdue",check([self.r(review_by="2026-01-01")],{"p":"1"},"2026-11-28")[0]["signals"])
 def test_unknown(self):self.assertIn("current_version_unknown",check([self.r()],{},"2026-11-28")[0]["signals"])
 def test_no_delete(self):self.assertFalse(check([self.r()],{"p":"1"},"2026-11-28")[0]["automatic_invalidation"])
 def test_cross_scope(self):self.assertIn("invalid_supersession",check([self.r(superseded_by="b"),self.r(id="b",component="q")],{},"2026-11-28")[0]["signals"])
class MutationTests(unittest.TestCase):
 def setUp(self):self.b=dict(suite_sha="a"*64,source_sha="b"*64,outcome="pass");self.m=dict(id="m",suite_sha="a"*64,source_sha="c"*64,outcome="fail")
 def test_killed(self):self.assertEqual(assess(self.b,[self.m])["detected"],1)
 def test_survived(self):self.assertEqual(assess(self.b,[dict(self.m,outcome="pass")])["mutants"][0]["state"],"survived")
 def test_timeout(self):self.assertEqual(assess(self.b,[dict(self.m,outcome="timeout")])["detected"],0)
 def test_wrong_suite(self):
  with self.assertRaises(ValueError):assess(self.b,[dict(self.m,suite_sha="d"*64)])
 def test_red_baseline(self):self.assertEqual(assess(dict(self.b,outcome="fail"),[self.m])["detected"],0)
if __name__=="__main__":unittest.main()
