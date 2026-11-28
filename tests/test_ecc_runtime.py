import hashlib,json,os,pathlib,sqlite3,sys,tempfile,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from ecc_pilot.codex_events import normalize,parse
from ecc_pilot.hook_observer import init,observe
from ecc_pilot.codex_trace import summarize
from ecc_pilot.delivery_audit import audit_ledger,delivery_state
KEY=b"k"*32
class EventsTest(unittest.TestCase):
 def payload(self,event="Stop"):
  return {"hook_event_name":event,"session_id":"session-1","turn_id":"turn-1","stop_hook_active":False,"last_assistant_message":"private fixture","tool_input":{"value":"private fixture"},"transcript_path":"/private/path"}
 def test_redaction(self):
  x=normalize(self.payload(),KEY);self.assertNotIn("private",json.dumps(x));self.assertNotIn("session-1",json.dumps(x))
 def test_stable(self):self.assertEqual(normalize(self.payload(),KEY),normalize(self.payload(),KEY))
 def test_keys_separate(self):self.assertNotEqual(normalize(self.payload(),KEY),normalize(self.payload(),b"j"*32))
 def test_invalid_key(self):
  with self.assertRaises(ValueError):normalize(self.payload(),b"short")
 def test_unknown_event(self):
  with self.assertRaises(ValueError):normalize(self.payload("Other"),KEY)
 def test_missing_stop_state(self):
  p=self.payload();del p["stop_hook_active"]
  with self.assertRaises(ValueError):normalize(p,KEY)
 def test_other_tool(self):
  p=self.payload("PostToolUse");p["tool_name"]="private_name";self.assertEqual(normalize(p,KEY)["tool"],"other")
 def test_known_tool(self):
  p=self.payload("PostToolUse");p["tool_name"]="Bash";self.assertEqual(normalize(p,KEY)["tool"],"Bash")
 def test_oversize(self):
  with self.assertRaises(ValueError):parse(b"x"*1000001,KEY)
 def test_persistence(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d).resolve()/"state";init(p);a=observe(p,json.dumps(self.payload()).encode());b=observe(p,json.dumps(self.payload()).encode())
   self.assertEqual(a,b);self.assertEqual(len((p/"events.jsonl").read_text().splitlines()),2);self.assertNotIn("private",(p/"events.jsonl").read_text())
   self.assertEqual((p/"events.jsonl").stat().st_mode&0o077,0)
 def test_symlink(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d).resolve()/"state";init(p);(p/"events.jsonl").symlink_to(p/"observer.key")
   with self.assertRaises(OSError):observe(p,json.dumps(self.payload()).encode())
 def test_no_key_overwrite(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d).resolve()/"state";init(p)
   with self.assertRaises(FileExistsError):init(p)
class TraceTest(unittest.TestCase):
 def trace(self,*events):return summarize([json.dumps(e) for e in events])
 def test_negative(self):
  r=self.trace({"type":"thread.started"},{"type":"item.completed","item":{"type":"agent_message","text":"private"}},{"type":"turn.completed"})
  self.assertEqual(r["coverage"],"complete_turn_events");self.assertFalse(r["skill_activation_verified"]);self.assertNotIn("private",str(r))
 def test_candidate(self):
  r=self.trace({"type":"item.completed","item":{"type":"command_execution","status":"completed","exit_code":0,"command":"cat /some/skills/auditar-skills/SKILL.md"}})
  self.assertEqual(r["candidate_skill_reads"],["auditar-skills"]);self.assertFalse(r["skill_activation_verified"])
 def test_failed_read(self):
  r=self.trace({"type":"item.completed","item":{"type":"command_execution","status":"completed","exit_code":1,"command":"cat /some/skills/auditar-skills/SKILL.md"}})
  self.assertEqual(r["candidate_skill_reads"],[])
 def test_missing_completion(self):self.assertEqual(self.trace({"type":"thread.started"})["coverage"],"incomplete")
 def test_malformed(self):self.assertEqual(summarize(["broken"])["parse_errors"],1)
 def test_unknown_type(self):self.assertEqual(self.trace({"type":"item.completed","item":{"type":"secret-tool"}})["completed_item_types"],{"other":1})
class DeliveryTest(unittest.TestCase):
 def test_db_read_only(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/"ledger.sqlite3"
   c=sqlite3.connect(p)
   try:
    with c:
     c.execute("create table operations(state text, proof_sha text, attempts integer)");c.executemany("insert into operations values(?,?,?)",[("succeeded","a"*64,1),("failed_effects_unknown",None,2),("succeeded",None,1)])
   finally:c.close()
   p.chmod(0o600);before=hashlib.sha256(p.read_bytes()).hexdigest();r=audit_ledger(p);self.assertEqual(before,hashlib.sha256(p.read_bytes()).hexdigest())
   self.assertEqual(r["successful_with_hash"],1);self.assertEqual(r["uncertain"],1);self.assertEqual(r["delivery_verified"],0)
 def test_incomplete_delivery(self):self.assertEqual(delivery_state("r",[])["state"],"unconfirmed")
 def test_wrong_run(self):
  with self.assertRaises(ValueError):delivery_state("r",[{"run":"other","stage":"collection"}])
 def test_wrong_kind(self):
  r=delivery_state("r",[{"run":"r","stage":"receipt","kind":"transport_receipt","status":"verified","sha256":"a"*64}])
  self.assertIn("receipt",r["missing"])
 def test_complete(self):
  st=[{"run":"r","stage":s,"kind":k,"status":"verified","sha256":"a"*64} for s,k in (("collection","source_coverage"),("report","artifact_readback"),("dispatch","transport_receipt"),("receipt","recipient_confirmation"))]
  self.assertEqual(delivery_state("r",st)["state"],"ready_for_independent_review")
if __name__=="__main__":unittest.main()
