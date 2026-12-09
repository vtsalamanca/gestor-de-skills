"""Offline regression for official exports: no actual personal material."""
import sys, tempfile, zipfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/bibliotecario-memoria/tools"))
from resguardo_manual_personal import import_archive,sha
class PersonalExportTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.archive=self.root/"sample.zip"
        self.store=self.root/"private"
    def build(self,extra=()):
        with zipfile.ZipFile(self.archive,"w") as z:
            z.writestr("sample/SKILL.md","---\nname: sample\n---\n# Test\n")
            for name,data in extra:z.writestr(name,data)
    def test_exact_export_and_no_overwrite(self):
        self.build([("sample/scripts/test.py","raise Exception()"),("sample/references/example.md","# Reference")])
        r=import_archive(self.archive,self.store)
        f=self.store/"sample"
        self.assertEqual((f/"original.zip").read_bytes(),self.archive.read_bytes())
        self.assertEqual(sha((f/"SKILL.md").read_bytes()),r["manual_sha256"])
        self.assertFalse((f/"scripts/test.py").exists())
        self.assertTrue((f/"references/example.md").is_file())
        self.assertEqual(f.stat().st_mode&0o777,0o700)
        with self.assertRaises(FileExistsError):import_archive(self.archive,self.store)
    def test_traversal_and_alias_rejected(self):
        for extra in [("sample/../escape.md","x"),("sample/./SKILL.md","y")]:
            self.build([extra])
            with self.assertRaises(ValueError):import_archive(self.archive,self.store)
            self.assertFalse((self.store/"sample").exists())
            self.assertFalse((self.root/"escape.md").exists())
if __name__=="__main__":unittest.main()
