import json,pathlib,subprocess,sys,tempfile,unittest
TOOL=pathlib.Path(__file__).resolve().parents[1]/"skills/control-laboratorio/tools/evaluacion_operativa.py"
sys.path.insert(0,str(TOOL.parent))
import evaluacion_operativa as eo
H="a"*64
class OperationalTests(unittest.TestCase):
 def call(self,action,data):
  with tempfile.TemporaryDirectory() as td:
   p=pathlib.Path(td)/"input.json";p.write_text(json.dumps(data))
   return json.loads(subprocess.check_output([sys.executable,str(TOOL),action,"--input",str(p)]))
 def test_connector_discovery_not_execution(self):
  r=self.call("connector",{"contract":{"tool":"mcp","operation":"read","effect":"read","schema_sha":H},"receipt":None})
  self.assertEqual(r["state"],"unverified");self.assertFalse(r["replay"])
 def test_diagnose_missing_delivery(self):
  events=[dict(run="test",id=x,layer=x,state="passed",evidence_sha256=H) for x in ("connection","authorization","capability","execution","verification")]
  self.assertEqual(self.call("diagnose",{"events":events,"run":"test"})["first_unresolved"]["layer"],"delivery")
 def test_route_unverified_cost(self):
  r=eo.select({"capabilities":["analysis"],"permissions":[],"minimum":"tested","zero_extra_cost":True},[dict(id="local",availability="available",cost="unknown",capabilities={"analysis":"tested"},permissions=[],measured_ms=10)])
  self.assertEqual(r["state"],"blocked")
 def test_resource(self):
  self.assertEqual(self.call("resources",dict(available_mib=3000,cpus=2,requested_mib=4000,workers=1,reserve_mib=512))["state"],"blocked")
 def test_canary_fixture(self):
  self.assertEqual(eo.canary(["a"],[dict(id="a",status="pass",scope="fixture")])["state"],"insufficient_production_evidence")
 def test_delivery_unconfirmed(self):
  self.assertEqual(eo.delivery_state("r",[])["missing"],["collection","report","dispatch","receipt"])
 def test_capability_separate_surfaces(self):
  req=[dict(surface=x,capability="reading",minimum="tested",requires_zero_cost=True) for x in ("codex","chat")]
  r=eo.capabilities(req,[dict(surface="codex",capability="reading",level="tested",cost="included",evidence_sha256=H)])
  self.assertEqual(r["met"],1);self.assertFalse(r["all_met"])
 def test_configuration_no_delete(self):
  r=self.call("configuration",{"entries":[],"expected":[["read","local"]]})
  self.assertEqual(r["automatic_removals"],0);self.assertEqual(len(r["issues"]),1)
if __name__=="__main__":unittest.main()
