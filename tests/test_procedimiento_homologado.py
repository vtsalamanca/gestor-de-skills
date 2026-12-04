import pathlib, sys, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/ingenieria-fiable/tools"))
import plan_operativo as po

class RecoveryGate(unittest.TestCase):
 def setUp(self):
  ids=["recuperar","contrastar","probar","diagnosticar","cambiar"]
  self.plan=[dict(id=k,depends_on=ids[i-1:i] if i else []) for i,k in enumerate(ids)]
 def test_recover_before_change(self):
  self.assertEqual(po.next_steps(self.plan,{})["ready"],["recuperar"])
  with self.assertRaises(ValueError):
   po.next_steps(self.plan,{"cambiar":"running"})
 def test_missing_or_denied(self):
  for state in ("unknown","blocked","failed"):
   self.assertEqual(po.next_steps(self.plan,{"recuperar":state})["ready"],[])
 def test_successful_baseline(self):
  states={"recuperar":"passed","contrastar":"passed","probar":"passed"}
  self.assertEqual(po.next_steps(self.plan,states)["ready"],["diagnosticar"])
 def test_rules_linked(self):
  for skill in ("organizaciondeltrabajo","control-laboratorio","acceso_webs"):
   self.assertIn("25-recuperar-procedimiento.md",(ROOT/"skills"/skill/"SKILL.md").read_text())

sys.path.insert(0,str(ROOT/'skills/control-laboratorio/tools'))
from gui_click_plan import click_step
class ClickContract(unittest.TestCase):
 def test_scaled_click(self):
  self.assertEqual(click_step(505,491,1200,537,1366,611),dict(kind='click',x=575,y=559,button=1))
 def test_reject_outside(self):
  for args in ((1200,1,1200,537,1366,611),(1,1,0,537,1366,611)):
   with self.assertRaises(ValueError):click_step(*args)
