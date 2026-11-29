import json,hashlib,unittest,tempfile,os
from pathlib import Path
from unittest.mock import patch
import importlib.util
root=Path(__file__).resolve().parent
p=root/'doctor27-stage.py'
if not p.exists():p=root.parent/'skills/control-laboratorio/tools/laboratorio_doctor.py'
spec=importlib.util.spec_from_file_location('doctor27',p);doctor=importlib.util.module_from_spec(spec);spec.loader.exec_module(doctor)
class Integrity(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.home=Path(t.name);self.rel='fixture.py';self.p=self.home/self.rel;self.p.write_bytes(b'fixture');self.p.chmod(0o600)
  self.m=self.home/'utilidades/control-laboratorio/integridad-despliegue.json';self.m.parent.mkdir(parents=True)
  self.rows=[{'path':self.rel,'sha256':hashlib.sha256(b'fixture').hexdigest(),'mode':0o600}]
  self.write();ctx=patch.object(doctor,'DEPLOYMENT_PATHS',{self.rel});ctx.start();self.addCleanup(ctx.stop)
 def write(self):self.m.write_text(json.dumps({'schema':1,'rows':self.rows}));self.m.chmod(0o600)
 def check(self):return doctor.check_deployed_integrity(self.home)['status']
 def test_ok(self):self.assertEqual(self.check(),'ok')
 def test_changed(self):self.p.write_bytes(b'changed');self.assertEqual(self.check(),'error')
 def test_permissions(self):self.p.chmod(0o664);self.assertEqual(self.check(),'error')
 def test_wrong_path(self):self.rows[0]['path']='other';self.write();self.assertEqual(self.check(),'error')
 def test_symlink(self):self.p.unlink();self.p.symlink_to(self.m);self.assertEqual(self.check(),'error')
 def test_missing(self):self.m.unlink();self.assertEqual(self.check(),'unknown')
 def test_duplicate(self):self.rows*=2;self.write();self.assertEqual(self.check(),'error')
 def test_public_manifest(self):self.m.chmod(0o644);self.assertEqual(self.check(),'error')
