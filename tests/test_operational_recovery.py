"""Regression contract for compact operational recovery; no private data fixtures."""
import pathlib,sys,unittest
from unittest.mock import patch
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/bibliotecario-memoria/tools"))
import catalog_mcp_readonly as m
from recuperacion_capacidades import catalog_rows,discover_catalog


# Additional, author-defined prospective cases for procedure retrieval (not independent L4).
PROCEDURE_CASES=[
 ("Transfiere un fichero con Local Send","conectividad-local","conectividad-local/references/localsend.md"),
 ("Envía un documento por Taildrop","conectividad-local","conectividad-local/references/taildrop.md"),
 ("Recupera la respuesta de otra conversación ChatGPT","control-laboratorio","control-laboratorio/references/22-conversaciones-chatgpt.md"),
 ("Diagnostica el túnel 401 de Control Debian","control-laboratorio","control-laboratorio/references/26-recuperacion-tunel.md"),
 ("Comprueba el emparejamiento BrowserLearn en Firefox","acceso_webs","acceso_webs/references/browserlearn-laboratorio.md"),
 ("Revisa el estado de LAB-OPS y sus regresiones","control-laboratorio","control-laboratorio/references/24-lab-ops.md"),
 ("Necesito un plan operativo con dependencias y criterios","ingenieria-fiable","ingenieria-fiable/references/plan-operativo.md"),
 ("Comunica un encargo a otro agente por CDC","control-laboratorio","control-laboratorio/references/07-agentes-y-cdc.md"),
]

class OperationalRecoveryTests(unittest.TestCase):
 def setUp(self):
    self.rows,_=catalog_rows(ROOT/"skills",None)
 def lookup(self,q,limit=5):
    return discover_catalog(q,self.rows,"manual",limit)
 def test_procedure_examples(self):
    for query,skill,ref in PROCEDURE_CASES:
        with self.subTest(query=query):
            row=next((x for x in self.lookup(query)["results"] if x["id"]==skill),{})
            self.assertIn(ref,row.get("procedure_refs",[]))
 def test_mcp_keeps_canonical_routing_references(self):
    local=self.lookup("Retoma la incidencia de InfoJobs en Debian")
    result={**local,"coverage":{},"counts":{"manual":12,"tool":0},"sources":{},"complete_selected_sources":True}
    with patch.object(m,"catalog_query",return_value=result):
        r=m.search({"query":"Retoma la incidencia de InfoJobs en Debian","kind":"manual","limit":5})
    self.assertEqual(r["catalog_engine"],local["catalog_engine"])
    self.assertEqual(r["routing_hint"],local["routing_hint"])
    self.assertEqual(r["results"][0]["routing_refs"],local["results"][0]["routing_refs"])
    self.assertFalse(r["authorization_granted"])
 def test_procedure_refs_are_grounded(self):
    r=self.lookup("envia archivo por LocalSend")
    row=next(x for x in r["results"] if x["id"]=="conectividad-local")
    self.assertTrue(row["procedure_refs"])
    self.assertTrue(row["caution_refs"])
    self.assertNotIn("_skill_root",row)
    for ref in row["procedure_refs"]:
        self.assertTrue((ROOT/"skills"/ref).is_file())
    self.assertIn("conectividad-local/references/localsend.md",row["procedure_refs"])
 def test_purchase_suggestion_requires_intent(self):
    r=self.lookup("Retoma la incidencia de InfoJobs en Debian")
    self.assertNotIn("buscar-comparar-productos",[x["id"] for x in r["results"]])
    r=self.lookup("busca oferta en Amazon")
    self.assertEqual(r["results"][0]["id"],"buscar-comparar-productos")
    r=self.lookup("LocalSend enviar archivo")
    self.assertNotIn("buscar-comparar-productos",[x["id"] for x in r["results"]])
    r=self.lookup("envia archivo por LocalSend y busca oferta en Amazon")
    self.assertIn("buscar-comparar-productos",[x["id"] for x in r["results"]])
 def test_alias_procedure_and_canonical_scope(self):
    row=next(x for x in self.lookup("enviar por Local Send")["results"] if x["id"]=="conectividad-local")
    self.assertIn("conectividad-local/references/localsend.md",row["procedure_refs"])
 def test_no_arbitrary_reference_from_projection(self):
    section=self.lookup("LocalSend")
    section["results"][0]["routing_refs"]=["/etc/shadow","../../private","https://example.com","organizaciondeltrabajo/SKILL.md:20"]
    section["results"][0]["procedure_refs"]=["/etc/shadow","conectividad-local/references/localsend.md"]
    result={**section,"coverage":{},"counts":{},"sources":{},"complete_selected_sources":True}
    with patch.object(m,"catalog_query",return_value=result):
        out=m.search({"query":"LocalSend","kind":"manual"})
    self.assertEqual(out["results"][0]["routing_refs"],["organizaciondeltrabajo/SKILL.md:20"])
    self.assertEqual(out["results"][0]["procedure_refs"],["conectividad-local/references/localsend.md"])
 def test_scoped_packet_reuses_existing_search(self):
    import recuperacion_capacidades as rc
    refs={"scope":["work1"],"result_refs":[{"work":"work1","revision":2,"ordinal":0,"kind":"verified_result","sha256":"a"*64}],
          "cautions":[{"work":"work1","revision":3,"ordinal":0,"kind":"failure","sha256":"b"*64}]}
    with patch.object(rc,"search",return_value=refs) as history, patch.object(m,"search",return_value={"manuals":{"results":[]},"tools":{"results":[]},"execution":"disabled"}) as catalog:
        packet=rc.recover_operation("/fixture.sqlite","LocalSend",["work1"],3)
    history.assert_called_once_with("/fixture.sqlite","LocalSend",["work1"],3)
    catalog.assert_called_once_with({"query":"LocalSend","kind":"all","limit":3})
    self.assertEqual(packet["experience"],refs)
    self.assertFalse(packet["authorization_granted"])
    self.assertFalse(packet["execution_ready"])
 def test_no_scope_and_invalid_limit(self):
    import recuperacion_capacidades as rc
    for works,limit in (([],3),(["work1","work1"],3),(["work1"],6),(["work1"],True)):
        with patch.object(rc,"search") as h:
            with self.assertRaises(ValueError):rc.recover_operation("/fixture.sqlite","LocalSend",works,limit)
            h.assert_not_called()
