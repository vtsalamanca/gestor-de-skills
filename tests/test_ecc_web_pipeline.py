import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from ecc_pilot.config_health import audit
from ecc_pilot.research_plan import assess
from ecc_pilot.web_coverage import coverage
from ecc_pilot.connector_contract import check
from ecc_pilot.incremental_cache import delta
from ecc_pilot.parallel_plan import batch
H="a"*64
class ConfigTests(unittest.TestCase):
 def e(self,**kw):return dict(dict(id="a",capability="read",target="x",enabled=True,permission="read",verified=True),**kw)
 def test_clean(self):self.assertEqual(audit([self.e()],[("read","x")])["issues"],[])
 def test_duplicate(self):self.assertIn((["a","b"],"possible_duplicate"),audit([self.e(),self.e(id="b")],[])["issues"])
 def test_unverified(self):self.assertIn(("a","enabled_unverified"),audit([self.e(verified=False)],[])["issues"])
 def test_admin(self):self.assertIn(("a","permission_review"),audit([self.e(permission="admin")],[])["issues"])
 def test_disabled(self):self.assertIn((["read","x"],"missing_enabled_capability"),audit([self.e(enabled=False)],[("read","x")])["issues"])
class ResearchTests(unittest.TestCase):
 def r(self,**kw):return dict(dict(objective="price",source="s",method="http",state="confirmed",evidence=H),**kw)
 def test_partial(self):self.assertFalse(assess(["price"],[self.r(state="partial")])["all_have_evidence"])
 def test_missing(self):self.assertFalse(assess(["price","stock"],[self.r()])["all_have_evidence"])
 def test_distinct(self):self.assertEqual(assess(["price"],[self.r(),self.r(method="visual")])["objectives"][0]["confirmed_sources"],1)
 def test_duplicate(self):
  with self.assertRaises(ValueError):assess(["price"],[self.r(),self.r()])
class CoverageTests(unittest.TestCase):
 def page(self,n=1,ids=None,state="verified"):return dict(page=n,state=state,ids=["a"] if ids is None else ids,evidence=H)
 def test_complete(self):self.assertEqual(coverage(2,2,[self.page(),self.page(2,["b"])])["state"],"ready_for_coverage_review")
 def test_missing(self):self.assertEqual(coverage(2,2,[self.page()])["missing_pages"],[2])
 def test_duplicates(self):self.assertEqual(coverage(2,1,[self.page(),self.page(2)])["state"],"incomplete")
 def test_blocked(self):self.assertEqual(coverage(1,1,[self.page(state="blocked")])["state"],"incomplete")
 def test_empty(self):self.assertEqual(coverage(1,0,[self.page(ids=[])])["state"],"ready_for_coverage_review")
 def test_wrong_count(self):self.assertEqual(coverage(1,2,[self.page()])["state"],"incomplete")
class ConnectorTests(unittest.TestCase):
 def c(self,effect="read"):return dict(tool="mcp",operation="status",effect=effect,schema_sha=H)
 def r(self,**kw):return dict(dict(tool="mcp",operation="status",schema_sha=H,transport="ok",result="ok",readback="verified",evidence=H),**kw)
 def test_discovery(self):self.assertEqual(check(self.c(),None)["state"],"unverified")
 def test_complete(self):self.assertEqual(check(self.c(),self.r())["state"],"ready_for_review")
 def test_readback(self):self.assertEqual(check(self.c(),self.r(readback="unknown"))["state"],"readback_missing")
 def test_write_uncertain(self):self.assertEqual(check(self.c("write"),self.r(transport="timeout"))["state"],"reconcile")
 def test_schema_change(self):self.assertEqual(check(self.c(),self.r(schema_sha="b"*64))["state"],"contract_mismatch")
class CacheTests(unittest.TestCase):
 def setUp(self):self.seq=0
 def s(self,items,**kw):
  self.seq+=1
  return dict(dict(source="s",scope="zone",schema="v1",coverage="complete",items=items,captured_at=f"2026-11-28T12:00:{self.seq:02d}+00:00"),**kw)
 def test_changes(self):
  r=delta(self.s({"a":{"price":1},"b":{} }),self.s({"a":{"price":2},"c":{}}))
  self.assertEqual((r["added"],r["changed"],r["absent_in_complete_snapshot"]),(["c"],["a"],["b"]))
 def test_partial_absence(self):
  r=delta(self.s({"a":{}}),self.s({},coverage="partial"));self.assertEqual(r["unconfirmed_absence"],["a"]);self.assertFalse(r["no_changes_verified"])
 def test_partial_empty(self):self.assertFalse(delta(self.s({}),self.s({},coverage="partial"))["no_changes_verified"])
 def test_same(self):self.assertTrue(delta(self.s({"a":{"x":1,"y":2}}),self.s({"a":{"y":2,"x":1}}))["no_changes_verified"])
 def test_scope(self):
  with self.assertRaises(ValueError):delta(self.s({}),self.s({},scope="other"))
 def test_replayed_snapshot(self):
  a=self.s({})
  with self.assertRaises(ValueError):delta(a,a)
class ParallelTests(unittest.TestCase):
 def t(self,id,resource="x",effect="read",deps=None):return dict(id=id,resource=resource,effect=effect,depends_on=deps or [])
 def test_capacity(self):self.assertEqual(batch([self.t("a"),self.t("b","y"),self.t("c","z")],{},2)["selected"],["a","b"])
 def test_resource(self):self.assertEqual(batch([self.t("a"),self.t("b")],{},2)["selected"],["a"])
 def test_dependency(self):self.assertEqual(batch([self.t("a"),self.t("b","y",deps=["a"])],{},2)["selected"],["a"])
 def test_mutation(self):self.assertEqual(batch([self.t("a",effect="write"),self.t("b","y")],{},2)["manual_mutations"],["a"])
 def test_exclusive(self):self.assertEqual(batch([self.t("a",effect="write"),self.t("b","y")],{"a":"running"},2)["state"],"wait_exclusive")
 def test_uncertain(self):self.assertEqual(batch([self.t("a"),self.t("b","y")],{"a":"unknown"},2)["reconcile"],["a"])
 def test_uncertain_resource(self):self.assertEqual(batch([self.t("a"),self.t("b"),self.t("c","y")],{"a":"unknown"},2)["selected"],["c"])
if __name__=="__main__":unittest.main()
