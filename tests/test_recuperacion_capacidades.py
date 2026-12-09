import pathlib
import sys
import unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/bibliotecario-memoria/tools"))
from contexto_operativo import digest
from recuperacion_capacidades import retrieve

def record(n,kind,text):
    e=dict(kind=kind,text=text)
    return dict(revision=n,ordinal=0,sha256=digest(e),**e)

def snap(w,*entries):
    return dict(work=w,revision=max(r["revision"] for r in entries),records=list(entries),pending_truncated=False)

class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.s=[snap("editor",record(1,"verified_result","Pegado Unicode comprobado")),
                snap("delivery",record(1,"verified_result","Entrega de archivo confirmada")),
                snap("backup",record(1,"verified_result","Restauración de copias validada")),
                snap("forms",record(1,"verified_result","Guardado de campos verificado")),
                snap("denied",record(2,"constraint","Escritura Unicode no permitida"))]
        self.scope={s["work"] for s in self.s}

    def test_cross_task_queries(self):
        cases=[("escritura Unicode","editor"),("redactar tildes","editor"),
               ("enviar documento","delivery"),("entregado fichero","delivery"),
               ("recuperar respaldo","backup"),("restaurar backup","backup"),
               ("guardar formulario","forms"),("persistencia campos","forms")]
        for query,w in cases:
            with self.subTest(query=query):
                r=retrieve(query,self.s,self.scope)
                self.assertEqual(r["result_refs"][0]["work"],w)
                self.assertTrue(r["result_refs"][0]["complete_match"])
                self.assertFalse(r["authorization_granted"])
                self.assertFalse(r["current_capability_verified"])

    def test_cautions_preserved(self):
        r=retrieve("escritura Unicode",self.s,self.scope)
        self.assertEqual(r["cautions"][0]["work"],"denied")
        self.assertEqual(r["cautions"][0]["kind"],"constraint")

    def test_scope_and_absence(self):
        self.assertEqual(retrieve("escritura Unicode",self.s,{"forms"})["result_refs"],[])
        self.assertEqual(retrieve("astronomia",self.s,self.scope)["result_refs"],[])
        with self.assertRaises(ValueError):retrieve("texto",self.s,set())
        with self.assertRaises(ValueError):retrieve("texto",self.s,{"missing"})

    def test_reference_only(self):
        r=retrieve("escritura Unicode",self.s,self.scope)["result_refs"][0]
        self.assertNotIn("text",r)
        self.assertEqual(r["sha256"],self.s[0]["records"][0]["sha256"])
        self.assertEqual(r["revision"],1)

    def test_revision_and_truncation(self):
        old=record(1,"verified_result","Pegado Unicode comprobado")
        new=record(2,"failure","Escritura Unicode fallida")
        s=snap("editor",old,new)
        s["pending_truncated"]=True
        r=retrieve("escritura Unicode",[s],{"editor"})
        self.assertEqual(r["result_refs"][0]["current_revision"],2)
        self.assertEqual(r["cautions"][0]["revision"],2)
        self.assertEqual(r["warnings"][0]["reason"],"pending_truncated")
        self.assertFalse(r["current_capability_verified"])

    def test_no_single_term_match_for_multi_concept(self):
        self.assertEqual(retrieve("escritura Unicode astronomia",[snap("a",record(1,"verified_result","Unicode"))],{"a"})["result_refs"],[])

class CanonicalRoutingRegression(unittest.TestCase):
    """Real canonical manual metadata, independent of the private tool inventory."""

    def test_existing_manuals_for_known_operations(self):
        from recuperacion_capacidades import catalog_rows, discover_catalog
        rows, _ = catalog_rows(ROOT / "skills", None)
        cases = [
            ("LocalSend enviar archivo", "conectividad-local"),
            ("salud conexion host", "control-laboratorio"),
            ("transferir archivos entre dispositivos", "conectividad-local"),
            ("recepción automática LocalSend", "conectividad-local"),
            ("acceso InfoJobs", "acceso_webs"),
            ("comprar cable Amazon", "buscar-comparar-productos"),
            ("recuperar expediente pendiente", "bibliotecario-memoria"),
        ]
        for query, skill in cases:
            with self.subTest(query=query):
                r = discover_catalog(query, rows, "manual", limit=3)
                self.assertIn(skill, [x["id"] for x in r["results"]])
                self.assertFalse(r["authorization_granted"])
        self.assertEqual(discover_catalog("xyzzyflorb", rows, "manual")["results"], [])

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.rows=[
          dict(kind="manual",id="acceso_webs",title="Acceso web",description="navegacion y extraccion",ref="acceso_webs/SKILL.md"),
          dict(kind="tool",id="host_connection_health",title="host_connection_health",description="read-only diagnostics",group="host"),
          dict(kind="tool",id="write_file",title="write_file",description="write document",group="files"),
          dict(kind="tool",id="read_file",title="read_file",description="read file",group="files")]
    def test_selective_catalog(self):
        from recuperacion_capacidades import discover_catalog as f
        self.assertEqual(f("salud conexion host",self.rows,"tool")["results"][0]["id"],"host_connection_health")
        self.assertEqual(f("acceso web",self.rows,"manual")["results"][0]["id"],"acceso_webs")
        self.assertEqual(f("leer fichero",self.rows,"tool",group="files")["results"][0]["id"],"read_file")
        self.assertEqual(f("xyzzyflorb",self.rows)["results"],[])
        self.assertEqual(f("leer fichero",self.rows,"manual")["results"],[])
    def test_structured_catalog_and_explicit_manual_link(self):
        import tempfile
        from recuperacion_capacidades import catalog_rows, discover_catalog
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp)
            skill=root/"skills"/"conectividad-local"
            skill.mkdir(parents=True)
            (skill/"SKILL.md").write_text(
                "---\nname: conectividad-local\ndescription: LocalSend enviar archivo\n"
                "version: 0.1.2\n---\n# Conectividad\n\n**Resumen:** elegir canal.\n",
                encoding="utf-8")
            tool=root/"catalog.md"
            tool.write_text("- LAB-CONNECT | lab_connect.py; conectividad-local 0.1.2 | Canal autorizado\n"
                            "- Esto es una nota sin estructura\n",encoding="utf-8")
            rows,_=catalog_rows(root/"skills",None,(tool,))
            rows.append(dict(kind="tool",id="read_file",title="read_file",
                             description="read file",source="mcp_inventory"))
            self.assertEqual(len(rows),3)
            self.assertEqual(discover_catalog("LocalSend",rows,"manual")["results"][0]["id"],
                             "conectividad-local")
            hit=discover_catalog("LocalSend enviar archivo",rows,"tool")["results"][0]
            self.assertEqual(hit["title"],"LAB-CONNECT")
            self.assertEqual(hit["related_manual_refs"],["conectividad-local/SKILL.md"])
            self.assertFalse(hit["authorization_granted"])
            self.assertFalse(hit["live_verified"])
            self.assertEqual(discover_catalog("LocalSend",rows,"tool",source="mcp_inventory")["results"],[])

    def test_scope_and_no_execution(self):
        from recuperacion_capacidades import discover_catalog as f
        r=f("write_file",self.rows,"tool",1)
        self.assertEqual(r["results"][0]["id"],"write_file")
        self.assertFalse(r["authorization_granted"])
        self.assertFalse(r["results"][0]["live_verified"])
        self.assertEqual(r["execution"],"disabled")
        for kind,limit in (("bad",5),("all",0),("all",11)):
            with self.assertRaises(ValueError):f("file",self.rows,kind,limit)

    def test_existing_indexes_and_partial_coverage(self):
        import json,tempfile
        from unittest.mock import patch
        from recuperacion_capacidades import catalog_query
        with tempfile.TemporaryDirectory() as tmp:
            home=pathlib.Path(tmp)
            skill=home/"proyectos/gestor-de-skills/skills/acceso_webs"
            skill.mkdir(parents=True)
            (skill/"SKILL.md").write_text("---\nname: acceso_webs\ndescription: Acceso web\nversion: 1.0.0\n---\n# Acceso web\n")
            inv=home/"utilidades/control-laboratorio/inventario-mcp.json"
            inv.parent.mkdir(parents=True)
            inv.write_text(json.dumps({"total":1,"tools":[{"name":"read_file","description":"read file"}]}))
            with patch("pathlib.Path.home",return_value=home):
                r=catalog_query("acceso web")
                self.assertEqual(r["manuals"]["results"][0]["id"],"acceso_webs")
                self.assertFalse(r["complete_selected_sources"])
                self.assertEqual(r["counts"],{"manual":1,"tool":1})
                r=catalog_query("leer archivo","tool",source="mcp_inventory")
                self.assertEqual(r["results"][0]["id"],"read_file")
                self.assertTrue(r["complete_selected_sources"])
                inv.unlink()
                r=catalog_query("acceso web","manual")
                self.assertTrue(r["complete_selected_sources"])
                self.assertEqual(r["results"][0]["id"],"acceso_webs")
                self.assertEqual(catalog_query("read file","tool",source="mcp_inventory")["results"],[])
                self.assertFalse(catalog_query("read file","tool",source="mcp_inventory")["complete_selected_sources"])
