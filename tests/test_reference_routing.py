"""Regression of reference discovery and unknown identifiers; no external calls."""
import pathlib,sys,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/bibliotecario-memoria/tools"))
from recuperacion_capacidades import catalog_rows,discover_catalog
REF="bibliotecario-memoria/references/ciclo-vida-contexto.md"
class ReferenceRoutingTests(unittest.TestCase):
    def setUp(self):
        self.rows,_=catalog_rows(ROOT/"skills",None)
    def lookup(self,q,rows=None):
        return discover_catalog(q,self.rows if rows is None else rows,"manual",5)["results"]
    def test_composio_reference(self):
        for q in ("Composio","descubrimiento dinamico de herramientas","busca contratos MCP bajo demanda"):
            with self.subTest(q=q):
                r=self.lookup(q)
                self.assertTrue(r)
                self.assertEqual(r[0]["id"],"bibliotecario-memoria")
                self.assertIn(REF,r[0]["procedure_refs"])
                self.assertNotIn("buscar-comparar-productos",[x["id"] for x in r])
                self.assertFalse(r[0]["authorization_granted"])
    def test_mixed_purchase_preserved(self):
        r=self.lookup("descubrimiento dinamico de herramientas y busca oferta en Amazon")
        self.assertIn("buscar-comparar-productos",[x["id"] for x in r])
        self.assertIn("bibliotecario-memoria",[x["id"] for x in r])
    def test_unknown_structured_id(self):
        tool={"kind":"tool","id":"fixture-no-existe","title":"fixture-no-existe","description":"No existe un resultado","source":"mcp_inventory","ref":"fixture-no-existe"}
        for k,rows in (("manual",self.rows),("tool",[tool])):
            self.assertEqual(discover_catalog("zzqv-no-existe-7139",rows,k,5)["results"],[])
        self.assertEqual(discover_catalog("fixture-no-existe",[tool],"tool",1)["results"][0]["id"],tool["id"])
    def test_generic_reference_not_keyword_special_case(self):
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d)
            skill=root/"fixturemanual";ref=skill/"references";ref.mkdir(parents=True)
            (skill/"SKILL.md").write_text("---\nname: fixturemanual\ndescription: tareas de prueba\nversion: 1.0.0\n---\n# Manual\n[Guia](references/guia.md)\n")
            (ref/"guia.md").write_text("# Guia\n## Verificar integridad recibos helios\nTexto de prueba.\n")
            (ref/"no-enlazada.md").write_text("## Fantasmaunico\n")
            rows,_=catalog_rows(root,None)
            r=self.lookup("integridad recibos helios",rows)
            self.assertEqual(r[0]["id"],"fixturemanual")
            self.assertIn("fixturemanual/references/guia.md",r[0]["procedure_refs"])
            self.assertEqual(self.lookup("Fantasmaunico",rows),[])
            (ref/"guia.md").unlink()
            outside=root/"outside.md";outside.write_text("## Helios\n")
            (ref/"guia.md").symlink_to(outside)
            self.assertEqual(self.lookup("Helios",rows),[])
    def test_explicit_primary_beats_indirect_heading(self):
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d)
            for name in ("principal","secundaria"):
                p=root/name;p.mkdir()
                (p/"SKILL.md").write_text("---\nname: "+name+"\ndescription: tareas de prueba\n---\n# Manual\n[Guia](references/guia.md)\n")
                (p/"references").mkdir()
            (root/"secundaria/references/guia.md").write_text("## Recibos helios\n")
            rows,_=catalog_rows(root,None)
            p=next(x for x in rows if x["id"]=="principal")
            p["routing_examples"]=[{"example":"recibos helios","role":"primary","ref":"principal/SKILL.md:1"}]
            self.assertEqual(self.lookup("recibos helios",rows)[0]["id"],"principal")
    def test_negative_conceptual(self):
        for q in ("qzxvflorb","Que es la fotosintesis","Que es Composio"):
            self.assertEqual(self.lookup(q),[])
