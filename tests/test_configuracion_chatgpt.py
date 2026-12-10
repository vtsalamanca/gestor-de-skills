"""Routing and architecture acceptance for the ChatGPT configuration specialist."""
import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/bibliotecario-memoria/tools"))
from recuperacion_capacidades import catalog_rows,discover_catalog
class ConfigurationSkillTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows,_=catalog_rows(ROOT/"skills",None)
    def lookup(self,q,limit=3):
        return discover_catalog(q,self.rows,"manual",limit)["results"]
    def test_specialist_routes(self):
        for q,ref in [
            ("modifica la personalizacion de ChatGPT","personalizacion.md"),
            ("actualiza herramientas MCP en ChatGPT","plugins-mcp.md"),
            ("conecta un plugin en ChatGPT","plugins-mcp.md"),
            ("configura ChatGPT Free para el laboratorio portatil","laboratorio-portatil.md"),
            ("no aparecen las nuevas herramientas MCP en ChatGPT","plugins-mcp.md"),
            ("comprueba las instrucciones personalizadas de ChatGPT","personalizacion.md"),
        ]:
            with self.subTest(q=q):
                r=self.lookup(q)
                self.assertEqual(r[0]["id"],"configuracion-chatgpt")
                self.assertIn("configuracion-chatgpt/references/"+ref,r[0]["procedure_refs"])
                self.assertFalse(r[0]["authorization_granted"])
    def test_composite_auth_route(self):
        for q in ["autenticar un portal y separar su configuracion del conocimiento general",
                  "Localiza el procedimiento vigente para autenticar un portal y separar su configuracion del conocimiento general. Solo manuales, no abrir portales."]:
            r=self.lookup(q)
            self.assertEqual(r[0]["id"],"acceso_webs")
            self.assertNotEqual(r[0]["id"],"configuracion-chatgpt")
    def test_existing_boundaries(self):
        self.assertEqual(self.lookup("Que es un CAPTCHA y para que sirve? Responde en dos frases."),[])
        self.assertEqual(self.lookup("Que es ChatGPT"),[])
        self.assertEqual(self.lookup("actualiza el complemento")[0]["id"],"control-laboratorio")
        self.assertEqual(self.lookup("publica el plugin sin ZIP manual")[0]["id"],"ingenieria-fiable")
        self.assertEqual(self.lookup("envia archivo por LocalSend")[0]["id"],"conectividad-local")
    def test_specialist_is_documentation_only(self):
        p=ROOT/"skills/configuracion-chatgpt"
        self.assertTrue((p/"SKILL.md").is_file())
        self.assertTrue(all(f.suffix==".md" for f in p.rglob("*") if f.is_file()))
        text=(p/"SKILL.md").read_text()
        for word in ("especialista","control-laboratorio","0 €","autorización"):
            self.assertIn(word,text)
