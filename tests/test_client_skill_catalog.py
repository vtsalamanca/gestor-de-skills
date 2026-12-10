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
    def test_natural_project_recovery_routes(self):
        self.manual(self.main,"bibliotecario-memoria","Recupera expedientes y estado", "0.3.26")
        self.manual(self.main,"buscar-comparar-productos","Busca productos", "0.1.0")
        ref=self.main/"control-laboratorio/references/20-indice-operativo.md"
        with ref.open("a") as f:
            f.write("| busca curro | `user/busqueda-de-empleo-personal` | `control-laboratorio` |\n"
                    "| recupera pendientes del proyecto | `bibliotecario-memoria` | `control-laboratorio` |\n")
        self.snapshot(self.entries+[
            {"uri":"skill://user/"+"b"*32+"/busqueda-de-empleo-personal/SKILL.md","description":"Ofertas y candidaturas"},
            {"uri":"skills://plugins/example-a/project-kickoff","description":"Recupera pendientes del proyecto y busca curro; genera una plantilla"}])
        with patch("pathlib.Path.home",return_value=self.home):
            for query,want in [("busca curro","user/busqueda-de-empleo-personal"),("recupera pendientes del proyecto","bibliotecario-memoria")]:
                self.assertEqual(adapter.search({"query":query,"kind":"manual","limit":1})["results"][0]["id"],want)
    def test_personal_skill_uri(self):
        uri = "skill://user/" + "a" * 32 + "/sample/SKILL.md"
        self.snapshot([{"uri": uri, "description": "Sample manual"}])
        rows = []
        merge_client_skills(rows, self.path)
        self.assertEqual((rows[0]["id"], rows[0]["ref"]), ("user/sample", uri))

    def test_personal_metadata_has_existing_canonical_fallback(self):
        names=("consulta-educamos","busqueda-empleo","autenticarse","otro-manual")
        self.snapshot([{"uri":"skill://user/"+str(i)*32+"/"+name+"/SKILL.md",
                        "description":"Manual personal de prueba"}
                       for i,name in enumerate(names,1)])
        refs=self.main/"control-laboratorio/references"
        for name in ("16-procedimientos-especializados.md","09-rutas-y-fuentes.md","04-lab-auth.md"):
            (refs/name).write_text("# Procedimiento de prueba")
        self.manual(self.main,"acceso_webs","Navegación autorizada","0.1.0")
        a=self.main/"acceso_webs/references"
        a.mkdir()
        (a/"lab-auth.md").write_text("# Referencia de prueba")
        for name in names:
            with patch("pathlib.Path.home",return_value=self.home):
                out=adapter.search({"query":name,"kind":"manual","limit":1})
            row=out["results"][0]
            self.assertEqual(row["native_read_state"],"observed_only")
            self.assertFalse(row["live_verified"])
            self.assertFalse(row["authorization_granted"])
            self.assertEqual(len(row["fallback_refs"]),0 if name=="otro-manual" else 3)
            for ref in row["fallback_refs"]:
                self.assertTrue((self.main/ref).is_file())
        (refs/"09-rutas-y-fuentes.md").unlink()
        (refs/"09-rutas-y-fuentes.md").symlink_to(self.path)
        with patch("pathlib.Path.home",return_value=self.home):
            out=adapter.search({"query":"consulta-educamos","kind":"manual","limit":1})
        self.assertEqual(len(out["results"][0]["fallback_refs"]),2)

    def test_private_export_is_exact_and_never_grants_native_access(self):
        import hashlib, zipfile
        name="sample"
        self.snapshot([{"uri":"skill://user/"+"a"*32+"/"+name+"/SKILL.md","description":"Personal sample"}])
        root=self.path.parent/"manuales-personales"
        root.mkdir(mode=0o700)
        folder=root/name;folder.mkdir(mode=0o700)
        manual=folder/"SKILL.md"
        manual.write_text("---\nname: sample\n---\n# Original")
        archive=folder/"original.zip"
        with zipfile.ZipFile(archive,"w") as z:z.write(manual,name+"/SKILL.md")
        sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
        meta=folder/"manifest.json"
        meta.write_text(json.dumps({"schema":1,"name":name,"source":"official_user_export","archive_sha256":sha(archive),"files":{"SKILL.md":sha(manual)}}))
        for p in (manual,archive,meta):p.chmod(0o600)
        def lookup():
            with patch("pathlib.Path.home",return_value=self.home):
                return adapter.search({"query":name,"kind":"manual","limit":1})["results"][0]
        row=lookup()
        self.assertEqual(row["private_export"]["manual_sha256"],sha(manual))
        self.assertFalse(row["live_verified"])
        self.assertFalse(row["authorization_granted"])
        self.assertEqual(row["native_read_state"],"observed_only")
        manual.write_text("changed")
        self.assertNotIn("private_export",lookup())
        manual.unlink();manual.symlink_to(meta)
        self.assertNotIn("private_export",lookup())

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
