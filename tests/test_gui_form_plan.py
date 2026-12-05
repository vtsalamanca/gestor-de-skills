import pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/control-laboratorio/tools"))
from gui_form_plan import prepare,verify,review_outcome

class FormPlanTests(unittest.TestCase):
 def field(self,k,v,kind="text",sensitive=False):
  return dict(id=k,kind=kind,value=v,sensitive=sensitive)
 def test_unicode_and_fields(self):
  fs=[self.field("body","Información: ñ, € y ☀. "*100),self.field("category","service","select"),self.field("check",False,"checkbox"),self.field("date","2026-12-04","date")]
  draft=prepare(fs)
  self.assertTrue(verify(draft,draft)["verified"])
  self.assertFalse(verify(draft,draft)["submitted"])
 def test_reject_sensitive_duplicate_and_bad_date(self):
  for fs in ([self.field("private","test",sensitive=True)],[self.field("a","x"),self.field("a","y")],[self.field("d","2026-02-31","date")]):
   with self.assertRaises(ValueError):prepare(fs)
 def test_readback(self):
  r=verify({"a":"x","b":False},{"a":"y","b":0,"c":"z"})
  self.assertEqual(r["mismatch"],["a","b"])
  self.assertEqual(r["extra"],["c"])
  self.assertFalse(r["verified"])
 def outcome(self,**changes):
  d=dict(transport="ok",contract="valid",permission="allowed",effect="confirmed",readback="verified");d.update(changes)
  r=review_outcome(**d)
  self.assertFalse(r["automatic_retry"])
  self.assertFalse(r["authorization_granted"])
  return r["state"]
 def test_diagnostics(self):
  self.assertEqual(self.outcome(),"verified_effect")
  self.assertEqual(self.outcome(permission="denied"),"security_denied")
  self.assertEqual(self.outcome(transport="unknown",readback="unknown"),"reconcile")
  self.assertEqual(self.outcome(contract="invalid",effect="none"),"invalid_contract")
  self.assertEqual(self.outcome(contract="unsupported",effect="none"),"unsupported")
 def test_attachment_metadata(self):
  a=dict(name='fixture.txt',size=1,sha256='a'*64)
  d=prepare([self.field('file',a,'attachment')]);self.assertTrue(verify(d,d)['verified'])
  self.assertFalse(verify(d,{'file':dict(a,size=True)})['verified'])
  with self.assertRaises(ValueError):prepare([self.field('file',dict(a,name='../private'),'attachment')])
