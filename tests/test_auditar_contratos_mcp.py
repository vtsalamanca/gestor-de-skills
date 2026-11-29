import tempfile,pathlib,unittest
import sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"skills/control-laboratorio/tools"))
from auditar_contratos_mcp import load,compare
A='a'*64;B='b'*64
class Audit(unittest.TestCase):
 def test_same(self):
  r=compare({'tool_a':A},{'tool_a':A});self.assertFalse(r['review_required']);self.assertFalse(r['operational_verified'])
 def test_contract_change(self):self.assertEqual(compare({'tool_a':A},{'tool_a':B})['descriptor_changed'],['tool_a'])
 def test_add_remove(self):
  r=compare({'tool_a':A},{'tool_b':B});self.assertEqual(r['added'],['tool_b']);self.assertEqual(r['removed'],['tool_a']);self.assertTrue(r['review_required'])
 def test_malformed(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'test.tsv'
   for s in ('tool_a\tbad\n',f'tool_a\t{A}\ntool_a\t{A}\n',''):
    p.write_text(s)
    with self.assertRaises(ValueError):load(p)
 def test_symlink(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'data';p.write_text(f'tool_a\t{A}\n');q=p.with_suffix('.link');q.symlink_to(p)
   with self.assertRaises(ValueError):load(q)
 def test_no_automatic_authorization(self):self.assertFalse(compare({}, {'tool_a':A})['authorization_granted'])
if __name__=='__main__':unittest.main()
