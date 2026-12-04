import os
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"tools"))
from retencion_informes import expiry_fields, purge_expired

class TestRetencion(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.now = 2000000000

    def file(self, path, age):
        p = self.root/path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("test")
        os.utime(p, (self.now-age, self.now-age))
        return p

    def test_expira_grupo_completo_y_no_archivos_ajenos(self):
        old = 8*86400
        a = self.file("amazon-search.abcdef/result.json", old)
        b = self.file("amazon-search.abcdef/log", old)
        os.utime(a.parent, (self.now-old, self.now-old))
        c = self.file("busqueda-20261126-193525.json", old)
        d = self.file("busqueda-20261126-193525.md", old)
        extra = self.file("manual.json", old)
        recent = self.file("amazon-search.ghijkl/result.json", 10)
        self.assertEqual(len(purge_expired(self.root,self.now)),4)
        self.assertTrue(a.exists())
        self.assertEqual(len(purge_expired(self.root,self.now,apply=True)),4)
        self.assertFalse(a.parent.exists())
        self.assertFalse(c.exists())
        self.assertFalse(d.exists())
        self.assertTrue(extra.exists())
        self.assertTrue(recent.exists())

    def test_proteger_grupo_y_enlaces(self):
        old = 8*86400
        a = self.file("amazon-search.abcdef/result.json", old)
        os.utime(a.parent, (self.now-old, self.now-old))
        b = self.file("amazon-search.ghijkl/result.json", old)
        (b.parent/"log").symlink_to(a)
        os.utime(b.parent, (self.now-old, self.now-old))
        self.assertEqual(purge_expired(self.root,self.now,[a.parent],apply=True),[])
        self.assertTrue(a.exists())
        self.assertTrue(b.exists())

    def test_fecha_caducidad_y_retencion(self):
        date = datetime(2026,12,4,12,tzinfo=timezone.utc)
        self.assertEqual(expiry_fields(date.isoformat(),date),{
            "catalogo_reutilizable_hasta_utc":"2026-12-06T12:00:00+00:00",
            "retencion_hasta_utc":"2026-12-11T12:00:00+00:00"})

