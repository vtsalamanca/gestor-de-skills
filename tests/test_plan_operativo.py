import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"skills/ingenieria-fiable/tools"))
import plan_operativo as po
class PlanTests(unittest.TestCase):
 def test_dependencies(self):
  p=[dict(id="audit",depends_on=[]),dict(id="release",depends_on=["audit"]),dict(id="review",depends_on=[])]
  self.assertEqual(po.next_steps(p,{"audit":"unknown"})["ready"],["review"])
 def test_unknown_retry(self):
  a=dict(id="a",hypothesis="h",state="unknown",reconciled=False)
  self.assertEqual(po.decide([a],"new"),"reconcile")
 def test_unchanged_retry(self):
  a=dict(id="a",hypothesis="h",state="failed",reconciled=False)
  self.assertEqual(po.decide([a],"h"),"new_hypothesis_required")
 def test_unknown_cost(self):
  a=dict(kind="inspect",scope="lab",effect="read",cost="unknown")
  self.assertEqual(po.assess(a,{("inspect","lab","read")}),"cost_blocked")
 def test_external_needs_permission(self):
  a=dict(kind="send",scope="lab",effect="external",cost="zero")
  self.assertEqual(po.assess(a,set()),"explicit_authorization_required")
 def test_parallel_unknown_resource(self):
  tasks=[dict(id="a",depends_on=[],resource="r",effect="write"),dict(id="b",depends_on=[],resource="r",effect="read"),dict(id="c",depends_on=[],resource="s",effect="read")]
  self.assertEqual(po.batch(tasks,{"a":"unknown"},2)["selected"],["c"])
 def test_accounting_unknown(self):
  e=dict(id="a",tool="mcp",outcome="unknown",duration_ms=None,cost_micros=None)
  self.assertFalse(po.metrics([e])["cost_complete"])
 def test_acceptance_cycle(self):
  p=[dict(id="a",depends_on=["a"],criteria=[dict(id="c",evidence_type="test",required=True)])]
  with self.assertRaises(ValueError):po.validate(p)
 def test_running_dependencies(self):
  p=[dict(id="a",depends_on=[]),dict(id="b",depends_on=["a"])]
  with self.assertRaises(ValueError):po.next_steps(p,{"b":"running"})
 def test_later_uncertain_after_pass(self):
  a=[dict(id="a",hypothesis="h1",state="passed",reconciled=False),dict(id="b",hypothesis="h2",state="unknown",reconciled=False)]
  self.assertEqual(po.decide(a,"h3"),"reconcile")
 def test_mutation_held_on_uncertain(self):
  t=[dict(id="a",depends_on=[],resource="r",effect="write"),dict(id="b",depends_on=[],resource="r",effect="write")]
  result=po.batch(t,{"a":"unknown"},2)
  self.assertEqual(result["held_mutations"],["b"])
  self.assertEqual(result["manual_mutations"],[])
if __name__=="__main__":unittest.main()
