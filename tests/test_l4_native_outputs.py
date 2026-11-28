import unittest,json
import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"skills/ingenieria-fiable/tools"))
from observacion_codex import classify
P="/fixture/skills/one/SKILL.md";B=b"# one\nThis is a synthetic skill manifest.\n";M={P:B}
class NativeTests(unittest.TestCase):
 def test_function(self):
  r=classify({"type":"functionCallOutput","output":[{"type":"input_text","text":json.dumps({"contents":B.decode()})}]},M)
  self.assertEqual(r[0]["skill"],"one");self.assertFalse(r[0]["path_confirmed"])
 def test_command(self):
  r=classify({"type":"commandExecution","exitCode":0,"command":"cat "+P,"aggregatedOutput":B.decode()},M)
  self.assertTrue(r[0]["path_confirmed"])
 def test_no_agent_answer(self):self.assertEqual(classify({"type":"agentMessage","text":B.decode()},M),[])
 def test_failure(self):self.assertEqual(classify({"type":"commandExecution","exitCode":1,"aggregatedOutput":B.decode()},M),[])
 def test_nested_dynamic(self):
  r=classify({"type":"dynamicToolCall","success":True,"arguments":{"path":P},"contentItems":[{"type":"inputText","text":B.decode()}]},M)
  self.assertTrue(r[0]["path_confirmed"])
 def test_partial(self):self.assertEqual(classify({"type":"functionCallOutput","output":[{"text":"# one"}]},M),[])
