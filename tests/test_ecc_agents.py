import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from ecc_pilot.context_budget import budget_status,compact
from ecc_pilot.agent_diagnostics import diagnose
from ecc_pilot.agent_benchmark import benchmark
from ecc_pilot.agent_review import review
from ecc_pilot.agent_router import select
H="a"*64;J="b"*64
class BudgetTest(unittest.TestCase):
 def test_native(self):self.assertEqual(budget_status(used=90,window=100,reserved=20)["state"],"compact_or_stop")
 def test_native_safe(self):self.assertEqual(budget_status(used=70,window=100,reserved=20)["remaining"],30)
 def test_chars(self):self.assertIsNone(budget_status(chars=150,char_limit=100)["token_headroom"])
 def test_unknown(self):self.assertEqual(budget_status(used=3)["state"],"unknown")
 def test_invalid(self):
  with self.assertRaises(ValueError):budget_status(used=-1)
 def test_missing_essential(self):
  r={"project":"p","revision":1,"ordinal":0,"kind":"constraint","text":"x"*1200,"reviewed":True}
  self.assertEqual(compact("p",1,[r],500)["action"],"recover_essential_before_continuing")
class DiagnosticTest(unittest.TestCase):
 def ev(self,i,layer,state="passed"):return {"run":"r","id":i,"layer":layer,"state":state,"evidence_sha256":H}
 def test_missing(self):self.assertEqual(diagnose([],"r")["first_unresolved"]["layer"],"connection")
 def test_blocked(self):self.assertEqual(diagnose([self.ev("a","connection"),self.ev("b","authorization","blocked")],"r")["first_unresolved"]["state"],"blocked")
 def test_conflict(self):self.assertEqual(diagnose([self.ev("a","connection"),self.ev("b","connection","failed")],"r")["first_unresolved"]["state"],"conflicting")
 def test_no_retry(self):self.assertFalse(diagnose([],"r")["automatic_retry"])
 def test_wrong_run(self):
  with self.assertRaises(ValueError):diagnose([self.ev("a","connection")],"other")
 def test_duplicate_conflict(self):
  with self.assertRaises(ValueError):diagnose([self.ev("a","connection"),self.ev("a","connection","failed")],"r")
 def test_all(self):
  layers=("connection","authorization","capability","execution","verification","delivery")
  self.assertEqual(diagnose([self.ev(str(i),l) for i,l in enumerate(layers)],"r")["state"],"ready_for_review")
class BenchmarkTest(unittest.TestCase):
 def runrow(self,a="codex",c="one",out="pass",cost=None):return {"agent":a,"case":c,"fixture_sha256":H,"outcome":out,"duration_ms":20,"cost_micros":cost,"evidence_sha256":J}
 def test_incomplete(self):
  b=benchmark({"one":H,"two":H},["codex","goose"],[self.runrow()])
  self.assertFalse(b["ranking_ready"]);self.assertEqual(b["agents"][0]["coverage"],.5);self.assertIsNone(b["agents"][1]["accuracy_scored"])
 def test_unknown_cost(self):
  a=benchmark({"one":H},["codex"],[self.runrow()])["agents"][0]
  self.assertEqual(a["unknown_costs"],1);self.assertIsNone(a["cost_micros"]);self.assertFalse(a["cost_complete"])
 def test_not_attempted_metrics(self):
  a=benchmark({"one":H},["codex"],[])["agents"][0]
  self.assertIsNone(a["measured_ms"]);self.assertIsNone(a["cost_micros"]);self.assertFalse(a["cost_complete"])
 def test_timeout(self):self.assertEqual(benchmark({"one":H},["codex"],[self.runrow(out="timeout")])["agents"][0]["scored"],0)
 def test_same_fixture(self):
  with self.assertRaises(ValueError):benchmark({"one":J},["codex"],[self.runrow()])
 def test_duplicate(self):
  with self.assertRaises(ValueError):benchmark({"one":H},["codex"],[self.runrow(),self.runrow()])
 def test_full(self):self.assertTrue(benchmark({"one":H},["codex","goose"],[self.runrow(),self.runrow("goose",out="fail")])["ranking_ready"])
class ReviewTest(unittest.TestCase):
 def row(self,who="a",group="g1",artifact=H,verdict="pass"):return {"reviewer":who,"source_group":group,"artifact_sha256":artifact,"subject_sha256":H,"verdicts":{"criterion":verdict}}
 def test_single(self):self.assertEqual(review(H,["criterion"],[self.row()])["state"],"unresolved")
 def test_same_group(self):self.assertEqual(review(H,["criterion"],[self.row(),self.row("b",artifact=J)])["state"],"unresolved")
 def test_disagree(self):self.assertEqual(review(H,["criterion"],[self.row(),self.row("b","g2",J,"fail")])["disagreements"],["criterion"])
 def test_consensus(self):
  r=review(H,["criterion"],[self.row(),self.row("b","g2",J)])
  self.assertEqual(r["state"],"ready_for_independent_review");self.assertFalse(r["independence_attested"]);self.assertFalse(r["automatic_approval"])
 def test_reused_artifact(self):
  with self.assertRaises(ValueError):review(H,["criterion"],[self.row(),self.row("b","g2")])
class RouterTest(unittest.TestCase):
 def req(self):return {"capabilities":["code_review"],"permissions":["read"],"minimum":"tested","zero_extra_cost":True}
 def agent(self,id="a",availability="available",cost="zero",level="tested",permissions=None,ms=10):
  return {"id":id,"availability":availability,"cost":cost,"capabilities":{"code_review":level},"permissions":["read"] if permissions is None else permissions,"measured_ms":ms}
 def test_order(self):self.assertEqual(select(self.req(),[self.agent(ms=20),self.agent("b",ms=5)])["candidates"],["b","a"])
 def test_unavailable(self):self.assertEqual(select(self.req(),[self.agent(availability="inactive")])["state"],"blocked")
 def test_unknown_cost(self):self.assertEqual(select(self.req(),[self.agent(cost="unknown")])["state"],"blocked")
 def test_capability(self):self.assertEqual(select(self.req(),[self.agent(level="discovered")])["state"],"blocked")
 def test_permission(self):self.assertEqual(select(self.req(),[self.agent(permissions=[])])["state"],"blocked")
 def test_no_execution(self):self.assertFalse(select(self.req(),[self.agent()])["executed"])
 def test_unknown_latency(self):self.assertEqual(select(self.req(),[self.agent(ms=None),self.agent("b",ms=0)])["candidates"],["b","a"])
if __name__=="__main__":unittest.main()
