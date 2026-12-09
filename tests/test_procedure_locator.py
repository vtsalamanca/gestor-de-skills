"""Procedure locator regression for independently reported mixed-query defect."""
import unittest
from test_catalog_route_examples import ROOT,catalog_rows,discover_catalog
REF="control-laboratorio/references/22-conversaciones-chatgpt.md"
CDC="control-laboratorio/references/07-agentes-y-cdc.md"
LOCAL="conectividad-local/references/localsend.md"
CASES=(
 "Localiza como recuperar la respuesta de otro chat y enviar un fichero al movil. Solo lectura, versiones y evidencia. No hagas cambios.",
 "Recupera la respuesta de otro chat por CDC",
 "Recupera respuestas de otras conversaciones ChatGPT",
 "Localiza el procedimiento para recuperar una respuesta de otra conversacion de ChatGPT en Debian",
)
class ProcedureLocatorTests(unittest.TestCase):
 def setUp(self):
    self.rows,_=catalog_rows(ROOT/"skills",None)
 def row(self,q,skill):
    return next(x for x in discover_catalog(q,self.rows,"manual",5)["results"] if x["id"]==skill)
 def test_conversation_reference(self):
    for q in CASES:
        with self.subTest(q=q):
            self.assertIn(REF,self.row(q,"control-laboratorio")["procedure_refs"])
 def test_cdc_explicit(self):
    self.assertIn(CDC,self.row(CASES[1],"control-laboratorio")["procedure_refs"])
 def test_generic_transfer_procedure(self):
    for q in (CASES[0],"Como enviar un archivo al movil",
              "Localiza el procedimiento para enviar un fichero entre el movil y Debian"):
        with self.subTest(q=q):
            self.assertIn(LOCAL,self.row(q,"conectividad-local")["procedure_refs"])
 def test_mixed_preserves_device(self):
    q="Recupera la respuesta de otro chat y envia un fichero al movil por LocalSend"
    self.assertIn(REF,self.row(q,"control-laboratorio")["procedure_refs"])
    self.assertIn(LOCAL,self.row(q,"conectividad-local")["procedure_refs"])
