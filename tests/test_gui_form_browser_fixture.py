import unittest
from gui_form_browser_fixture import classify,STARTUP_DEADLINE_SECONDS

class FixtureRegression(unittest.TestCase):
 def test_budget(self):
  self.assertEqual(STARTUP_DEADLINE_SECONDS,25)
 def test_diagnostics(self):
  for obs,page,rc,state in [(None,False,None,'startup_timeout'),(None,True,None,'submission_timeout'),(None,False,1,'browser_exited'),({},True,None,'readback_mismatch'),({'a':1},True,None,'verified')]:
   self.assertEqual(classify(obs,{'a':1},page,rc),state)
