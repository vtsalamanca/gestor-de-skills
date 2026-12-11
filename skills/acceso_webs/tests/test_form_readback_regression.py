import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'control-laboratorio/tools'))
from gui_form_plan import verify,review_outcome
class ReadbackRegression(unittest.TestCase):
 def test_empty_fields(self):
  self.assertFalse(verify({'a':'alpha','b':'beta'},{'a':'','b':''})['verified'])
 def test_no_retry(self):
  for p,s in [('allowed','reconcile'),('denied','security_denied')]:
   r=review_outcome(transport='ok',contract='valid',permission=p,effect='possible',readback='mismatch')
   self.assertEqual(r['state'],s);self.assertFalse(r['automatic_retry']);self.assertFalse(r['authorization_granted'])
