"""Regression tests for the unified manual index; no real client or account data."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/bibliotecario-memoria/tools"))
from recuperacion_capacidades import catalog_query, merge_client_skills
import catalog_mcp_readonly as adapter

class ClientSkillIndexTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home=Path(self.temp.name)
        self.main=self.home/"proyectos/gestor-de-skills/skills"
        self.cdc=self.home/"proyectos/comunicacion-chats/skills"
        self.manual(self.main,"control-laboratorio","Abre conversaciones ChatGPT", "0.2.31")
        self.manual(self.cdc,"comunicacion-chats","CDC comunicación entre asistentes, enviar encargos", "0.4.4")
        ref=self.main/"control-laboratorio/references/20-indice-operativo.md"
        ref.parent.mkdir(parents=True)
        ref.write_text("## Enrutamiento obligatorio por intención\n"
            "| abre otro chat | `control-laboratorio` | `comunicacion-chats` |\n"
            "| enviar encargo a otro chat | `comunicacion-chats` | `control-laboratorio` |\n"
            "| coordinar varios buzones CDC | `cdc-laboratorio/coordinador-cdc` | `comunicacion-chats` |\n")
        self.path=self.home/"bibliotecario-piloto/skills_cliente_observadas.json"
        self.path.parent.mkdir()
        self.entries=[
          {"uri":"skills://plugins/gestor-de-skills/control-laboratorio","description":"Control del laboratorio","version":"0.2.29"},
          {"uri":"skills://plugins/cdc-laboratorio/comunicacion-chats","description":"Comunica chats CDC","version":"0.4.2"},
          {"uri":"skills://plugins/cdc-laboratorio/coordinador-cdc","description":"Coordina varios buzones CDC","version":"0.1.0"},
          {"uri":"skills://plugins/example-a/deploy","description":"Deploy projects"},
          {"uri":"skills://plugins/example-b/deploy","description":"Deploy other projects"}]
        self.snapshot(self.entries)
    def test_personal_skill_uri(self):
        uri = "skill://user/" + "a" * 32 + "/sample/SKILL.md"
        self.snapshot([{"uri": uri, "description": "Sample manual"}])
        rows = []
        merge_client_skills(rows, self.path)
        self.assertEqual((rows[0]["id"], rows[0]["ref"]), ("user/sample", uri))

    def manual(self,root,name,desc,version):
        path=root/name/"SKILL.md"
        path.parent.mkdir(parents=True)
        path.write_text(f"---\nname: {name}\ndescription: {desc}\nversion: {version}\n---\n# {name}\n")
    def snapshot(self,entries):
        self.path.write_text(json.dumps({"scope":"single_client_observation","observed_at":"2026-12-09","skills":entries}))
    def query(self,s):
        with patch("pathlib.Path.home",return_value=self.home):
            return catalog_query(s,"manual",5)
    def test_exact_uri_and_distinct_versions(self):
        for row in self.entries:
            r=self.query(row["uri"])
            self.assertEqual(r["counts"]["manual"],5)
            self.assertEqual(r["results"][0]["skill_uri"],row["uri"])
            self.assertEqual(r["client_catalog"]["plugin_count"],4)
            self.assertEqual(r["client_catalog"]["matched_local"],2)
            self.assertFalse(r["results"][0]["authorization_granted"])
        c=self.query("CDC")["results"][0]
        self.assertEqual((c["id"],c["version"],c["observed_version"]),("comunicacion-chats","0.4.4","0.4.2"))
    def test_routes_across_plugins(self):
        for query,want in [("abre otro chat","control-laboratorio"),
                           ("enviar encargo a otro chat","comunicacion-chats"),
                           ("coordinar varios buzones CDC","cdc-laboratorio/coordinador-cdc")]:
            self.assertEqual(self.query(query)["results"][0]["id"],want)
    def test_duplicate_or_traversal_rejected_without_partial_merge(self):
        for extra in [self.entries[0],{"uri":"skills://plugins/example/../bad","description":"invalid"}]:
            self.snapshot(self.entries+[extra])
            rows=[]
            with self.assertRaises(ValueError):
                merge_client_skills(rows,self.path)
            self.assertEqual(rows,[])
            r=self.query("CDC")
            self.assertEqual(r["client_catalog"]["status"],"unavailable")
            self.assertFalse(r["complete_selected_sources"])
    def test_mcp_projection_and_observation_scope(self):
        with patch("pathlib.Path.home",return_value=self.home):
            r=adapter.search({"query":self.entries[-1]["uri"],"kind":"manual","limit":1})
        row=r["results"][0]
        self.assertEqual(row["skill_uri"],self.entries[-1]["uri"])
        self.assertEqual(r["client_catalog"]["observed_count"],5)
        self.assertIsNone(row["observed_version"])
        self.assertFalse(row["live_verified"])
        self.assertFalse(row["authorization_granted"])
        self.assertNotIn("description",row)

if __name__=="__main__":
    unittest.main()
