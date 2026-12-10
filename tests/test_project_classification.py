"""Functional classification is explicit; transport URI and ownership are not types."""
import json,sqlite3
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
import unittest
import test_client_skill_catalog as fixtures
import recuperacion_capacidades as rc
import catalog_mcp_readonly as adapter

class ProjectClassificationTests(unittest.TestCase):
    setUp=fixtures.ClientSkillIndexTests.setUp
    manual=fixtures.ClientSkillIndexTests.manual
    snapshot=fixtures.ClientSkillIndexTests.snapshot
    query=fixtures.ClientSkillIndexTests.query
    def test_project_classification(self):
        uri="skill://user/"+"a"*32+"/fixture/SKILL.md"
        other="skill://user/"+"b"*32+"/general-private/SKILL.md"
        self.snapshot(self.entries+[{"uri":uri,"description":"Fixture project"},
                                    {"uri":other,"description":"Private unknown"}])
        db=self.path.parent/"proyectos_indice.sqlite3"
        with closing(sqlite3.connect(db)) as c,c:
            c.execute("CREATE TABLE files(path TEXT PRIMARY KEY, project TEXT, size INTEGER, mtime_ns INTEGER)")
            c.execute("INSERT INTO files VALUES('Fixture/manual.md','Fixture',1,1)")
        rc.bind_project_manuals(db,[{"uri":uri,"project_label":"Fixture","indexed_project":"Fixture"}])
        with patch("pathlib.Path.home",return_value=self.home):
            a=adapter.search({"query":uri,"kind":"manual","limit":1})
            b=adapter.search({"query":other,"kind":"manual","limit":1})
            c=adapter.search({"query":"control-laboratorio","kind":"manual","limit":1})
        self.assertEqual(a["counts"]["manual"],7)
        self.assertEqual(a["functional_counts"],{"general_skill":2,"project_manual":1,"unclassified_manual":4,"tool":0})
        self.assertEqual(a["results"][0]["functional_type"],"project_manual")
        self.assertEqual(a["results"][0]["project_ref"],{"label":"Fixture","index_state":"indexed"})
        self.assertFalse(a["results"][0]["authorization_granted"])
        self.assertEqual(b["results"][0]["functional_type"],"unclassified_manual")
        self.assertEqual(c["results"][0]["functional_type"],"general_skill")
        with closing(sqlite3.connect(db)) as c,c:c.execute("DELETE FROM files")
        with patch("pathlib.Path.home",return_value=self.home):
            a=adapter.search({"query":uri,"kind":"manual","limit":1})
        self.assertEqual(a["results"][0]["project_ref"]["index_state"],"not_currently_indexed")
    def test_explicit_scope_without_index_and_atomic_rejection(self):
        uri="skill://user/"+"a"*32+"/fixture/SKILL.md"
        db=self.path.parent/"proyectos_indice.sqlite3"
        with closing(sqlite3.connect(db)) as c,c:c.execute("CREATE TABLE files(path TEXT PRIMARY KEY,project TEXT,size INTEGER,mtime_ns INTEGER)")
        binding={"uri":uri,"project_label":"Private scope","indexed_project":None}
        self.assertEqual(rc.bind_project_manuals(db,[binding]),1)
        self.assertEqual(rc.bind_project_manuals(db,[binding]),0)
        with self.assertRaises(ValueError):
            rc.bind_project_manuals(db,[{**binding,"project_label":"different"}])
        with self.assertRaises(ValueError):
            rc.bind_project_manuals(db,[{**binding,"uri":"bad"}])
        self.assertEqual(rc.project_manual_bindings(db)[uri]["index_state"],"scope_only")
    def test_missing_index_does_not_infer_projects(self):
        r=self.query("CDC")
        self.assertEqual(r["functional_counts"]["project_manual"],0)
        self.assertEqual(r["classification"]["state"],"not_configured")
