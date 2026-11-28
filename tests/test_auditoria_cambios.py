import hashlib,json,pathlib,subprocess,sys,tempfile,unittest,zipfile
TOOL=pathlib.Path(__file__).resolve().parents[1]/"skills/ingenieria-fiable/tools/auditoria_cambios.py"
sys.path.insert(0,str(TOOL.parent))
import auditoria_cambios as ac
H="a"*64
class AuditTests(unittest.TestCase):
 def call(self,action,data,root=None):
  with tempfile.TemporaryDirectory() as td:
   p=pathlib.Path(td)/"request.json";p.write_text(json.dumps(data))
   cmd=[sys.executable,str(TOOL),action,"--input",str(p)]
   if root:cmd+=["--root",str(root)]
   return json.loads(subprocess.check_output(cmd))
 def test_scan_signals_only(self):
  r=self.call("scan",{"sources":{"example":"password = 'example-only'\nsubprocess.run([])"}})
  self.assertIn("secret_handling",r["example"]["signals"]);self.assertNotIn("example-only",json.dumps(r))
 def test_impact_dynamic(self):
  r=self.call("impact",{"sources":{"a":"import b","b":"import importlib\nimportlib.import_module('x')"},"changed":["b"]})
  self.assertEqual(r["affected"],["a","b"]);self.assertFalse(r["complete"])
 def test_research_partial(self):
  r=self.call("research",{"required":["source"],"observations":[dict(objective="source",source="s",method="m",evidence=H,state="partial")]})
  self.assertFalse(r["all_have_evidence"])
 def test_freshness_unknown(self):
  r=self.call("freshness",{"records":[dict(id="a",component="s",version="1",review_by=None,superseded_by=None)],"versions":{},"today":"2026-11-28"})
  self.assertEqual(r[0]["state"],"review_required")
 def test_release(self):
  with tempfile.TemporaryDirectory() as td:
   root=pathlib.Path(td);p=root/"a.zip"
   with zipfile.ZipFile(p,"w") as z:z.writestr("a.txt",b"proof")
   m={"commit":"a"*40,"files":{"a.txt":hashlib.sha256(b"proof").hexdigest()},"archive":{"sha256":hashlib.sha256(p.read_bytes()).hexdigest()},"file_count":1}
   r=self.call("release",{"path":"a.zip","manifest":m},root)
   self.assertEqual(r["state"],"integrity_verified");self.assertFalse(r["published"])
 def test_release_path_escape(self):
  with tempfile.TemporaryDirectory() as td:
   p=pathlib.Path(td)/"r.json";p.write_text(json.dumps({"path":"../escape.zip","manifest":{}}))
   r=subprocess.run([sys.executable,str(TOOL),"release","--input",str(p),"--root",td],capture_output=True,text=True)
   self.assertEqual(r.returncode,2)
 def test_regression_unscored(self):
  b=dict(suite_sha=H,source_sha="b"*64,outcome="pass");m=[dict(id="m",suite_sha=H,source_sha="c"*64,outcome="timeout")]
  self.assertEqual(self.call("regressions",{"baseline":b,"mutants":m})["mutants"][0]["state"],"unscored")
 def test_dashboard_not_certified(self):
  r=self.call("dashboard",{"rows":[dict(id="a",name="test",status="integrated")]})
  self.assertFalse(r["all_homologated"])
if __name__=="__main__":unittest.main()
