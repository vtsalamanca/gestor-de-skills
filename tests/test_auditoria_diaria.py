import pathlib,sys,tempfile,sqlite3,json,hashlib,unittest,os
from contextlib import closing
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"skills/control-laboratorio/tools"))
from auditoria_diaria import check_reports
class DailyTests(unittest.TestCase):
 def test_readback_and_missing(self):
  with tempfile.TemporaryDirectory() as td:
   p=pathlib.Path(td);db=p/"db";report=p/"report.json";report.write_text(json.dumps({"estado":"completo","fecha":"2026-11-28T14:00:00+01:00"}));report.chmod(0o600)
   with closing(sqlite3.connect(db)) as c,c:
    c.execute("create table operations(key text,state text,proof_sha text,created_at text,attempts integer)")
    c.execute("insert into operations values(?,?,?,?,?)",("daily:school:2026-11-28","succeeded",hashlib.sha256(report.read_bytes()).hexdigest(),"2026-11-28T13:00:00+01:00",1))
   db.chmod(0o600);before=db.read_bytes()
   cfg={"report":report,"allowed":("completo",),"timestamp":"fecha"}
   r=check_reports(db,{"school":cfg,"missing":cfg},"2026-11-28")
   self.assertTrue(r["daily_reports"][0]["report_verified"]);self.assertFalse(r["daily_reports"][0]["delivery_confirmed"])
   self.assertEqual(r["daily_reports"][1]["ledger_state"],"missing")
   self.assertEqual(db.read_bytes(),before)
   report.write_text(json.dumps({"estado":"completo","fecha":"2026-11-28T14:00:01+01:00"}))
   self.assertFalse(check_reports(db,{"school":cfg},"2026-11-28")["daily_reports"][0]["report_verified"])
if __name__=="__main__":unittest.main()
