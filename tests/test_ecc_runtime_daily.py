import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from ecc_pilot.runtime_daily_audit import housing_summary,transport_summary,inspect_housing
import tempfile,json,hashlib
class RuntimeDailyAuditTests(unittest.TestCase):
 def report(self):
  return {"schema":"viviendas-daily-1","finished":"2026-11-28T07:30:00+01:00","sources":{"a":{"state":"COMPLETE"},"b":{"state":"PENDING_NOT_HOMOLOGATED"}},"source_count":2,"completed_sources":["a"],"status":"partial","housing_verified":None}
 def test_partial(self):self.assertEqual(housing_summary(self.report(),"2026-11-28")["state"],"incomplete")
 def test_stale(self):self.assertFalse(housing_summary(self.report(),"2026-11-29")["fresh"])
 def test_count(self):
  r=self.report();r["source_count"]=1
  with self.assertRaises(ValueError):housing_summary(r,"2026-11-28")
 def test_completed_mismatch(self):
  r=self.report();r["completed_sources"]=["a","b"]
  with self.assertRaises(ValueError):housing_summary(r,"2026-11-28")
 def test_transport_record_not_receipt(self):
  r=transport_summary({"run_status":"completed","result_recorded":True,"failure":False,"delivery_status":"unknown","enabled":True})
  self.assertEqual(r["state"],"recorded_unconfirmed");self.assertFalse(r["recipient_confirmation"])
 def test_disabled(self):self.assertFalse(transport_summary({"enabled":False})["enabled"])
 def test_no_false_no_changes(self):self.assertFalse(housing_summary(self.report(),"2026-11-28")["no_changes_verified"])
 def test_matrix_integrity(self):
  with tempfile.TemporaryDirectory() as td:
   p=pathlib.Path(td);m=p/"matrix.json";m.write_text("{}")
   pointer=p/"active.json";h=hashlib.sha256(m.read_bytes()).hexdigest()
   pointer.write_text(json.dumps({"file":m.name,"sha256":h}))
   report=p/"report.json";r=self.report();r["matrix"]={"file":m.name,"sha256":h};report.write_text(json.dumps(r))
   self.assertTrue(inspect_housing(report,pointer,"2026-11-28")["matrix_matches_active"])
   m.write_text('{"changed":true}')
   self.assertFalse(inspect_housing(report,pointer,"2026-11-28")["matrix_matches_active"])
 def test_matrix_traversal(self):
  with tempfile.TemporaryDirectory() as td:
   p=pathlib.Path(td);r=p/"report.json";r.write_text(json.dumps(self.report()));a=p/"active.json";a.write_text(json.dumps({"file":"../outside"}))
   with self.assertRaises(ValueError):inspect_housing(r,a,"2026-11-28")
if __name__=="__main__":unittest.main()
