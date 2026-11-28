import pathlib,sys,unittest,tempfile,subprocess,json
TOOL=pathlib.Path(__file__).resolve().parents[1]/"skills/acceso_webs/tools/comparar_snapshots.py"
sys.path.insert(0,str(TOOL.parent))
from comparar_snapshots import delta
class SnapshotTests(unittest.TestCase):
 def s(self,items,day=1,coverage="complete",scope="area"):
  return dict(source="portal",scope=scope,schema="v1",coverage=coverage,items=items,captured_at=f"2026-11-{day:02d}T10:00:00+01:00")
 def test_partial(self):
  r=delta(self.s({"a":{"price":1}}),self.s({},2,"partial"))
  self.assertEqual(r["unconfirmed_absence"],["a"]);self.assertFalse(r["no_changes_verified"])
 def test_declared_complete(self):
  r=delta(self.s({"a":1}),self.s({},2));self.assertEqual(r["absent_in_complete_snapshot"],["a"])
 def test_scope(self):
  with self.assertRaises(ValueError):delta(self.s({}),self.s({},2,scope="other"))
 def test_cli_no_independent_verification(self):
  with tempfile.TemporaryDirectory() as td:
   f=pathlib.Path(td)/"request.json";f.write_text(json.dumps({"old":self.s({}),"new":self.s({},2)}))
   r=json.loads(subprocess.check_output([sys.executable,str(TOOL),"--input",str(f)]))
   self.assertTrue(r["no_changes_under_declared_coverage"]);self.assertFalse(r["source_coverage_independently_verified"])
   self.assertNotIn("no_changes_verified",r)
if __name__=="__main__":unittest.main()
