import json,pathlib,subprocess,sys,unittest
TOOL=pathlib.Path(__file__).resolve().parents[1]/"skills/ingenieria-fiable/tools/observacion_codex.py"
class ObservationTests(unittest.TestCase):
 def call(self,mode,raw):
  return json.loads(subprocess.check_output([sys.executable,str(TOOL),mode],input=raw))
 def test_hook_redacted(self):
  r=self.call("hook_fixture",json.dumps({"hook_event_name":"PostToolUse","session_id":"test-session","tool_name":"Bash","tool_input":{"secret":"example-only"},"tool_response":"private fixture"}).encode())
  self.assertEqual(r["event"],"PostToolUse");self.assertNotIn("example-only",json.dumps(r));self.assertNotIn("test-session",json.dumps(r))
 def test_trace_no_activation_claim(self):
  r=self.call("trace",b'{"type":"thread.started"}\n{"type":"turn.completed"}\n')
  self.assertTrue(r["turn_completed"]);self.assertFalse(r["skill_activation_verified"])
 def test_incomplete(self):
  r=self.call("trace",b'{"type":"thread.started"}\n')
  self.assertEqual(r["coverage"],"incomplete")
if __name__=="__main__":unittest.main()
