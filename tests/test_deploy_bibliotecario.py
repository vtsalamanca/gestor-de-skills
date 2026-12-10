import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
src=ROOT/'skills/bibliotecario-memoria/tools'
spec=importlib.util.spec_from_file_location('deploy_local',src/'deploy_local_bibliotecario.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class TestDeploy(unittest.TestCase):
 def fixture(self,d):
  dst=Path(d)
  (dst/'interfaz_chat.py').write_text('import sys,json,uuid\ndef handle(req):\n action=req.get("action")\n if action=="resume":\n  return None\n')
  (dst/'resumen_trabajo.py').write_text('import recuperar_contexto\ndef brief(work,info):\n return {"latest_revision":info["job"]["revision"]}\n')
  return dst

 def test_existing_unchanged(self):
  with tempfile.TemporaryDirectory() as d:
   dst=self.fixture(d)
   first=m.plan(src,dst)
   self.assertEqual(len(first),10)
   self.assertEqual(first["importar_manual_personal.py"],(src/"resguardo_manual_personal.py").read_bytes())
   self.assertEqual(first["catalog_mcp_readonly.py"],(src/"catalog_mcp_readonly.py").read_bytes())
   self.assertIn(b"catalog_search",first["interfaz_chat.py"])
   self.assertIn("recuperacion_capacidades.py",first)
   self.assertIn("contexto_operativo.py",first)
   self.assertIn("ciclo_vida_contexto.py",first)
   self.assertIn(b"context_handoff",first["interfaz_chat.py"])
   self.assertIn(b"active_context",first["interfaz_chat.py"])
   applied=m.apply(src,dst,dst/'backups')
   self.assertEqual(applied['status'],'applied')
   self.assertEqual(m.plan(src,dst),{})
   self.assertTrue((Path(applied['backup_dir'])/'manifest.json').is_file())

 def test_failure_after_replacement_rolls_back(self):
  with tempfile.TemporaryDirectory() as d:
   dst=self.fixture(d)
   old={p.name:p.read_bytes() for p in dst.glob('*.py')}
   original=m.os.replace
   calls=[]
   def fail_second(a,b):
    if str(a).endswith(".new-ext"):
     calls.append(b)
     if len(calls)==2:raise OSError("simulated failure")
    return original(a,b)
   with patch.object(m.os,"replace",side_effect=fail_second):
    with self.assertRaisesRegex(RuntimeError,"deployment_failed_rolled_back"):
     m.apply(src,dst,dst/'backups')
   self.assertEqual({p.name:p.read_bytes() for p in dst.glob('*.py')},old)
   self.assertFalse(list(dst.glob('*.new-ext')))

 def test_unknown_version_rejected(self):
  with self.assertRaises(ValueError):m.patch_brief('no expected format')
  with self.assertRaises(ValueError):m.patch_interface('missing')

if __name__=='__main__':unittest.main()
