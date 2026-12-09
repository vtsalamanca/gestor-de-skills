"""Routing boundary for chat-to-chat vs device transfer; not agent activation."""
import unittest
from test_catalog_route_examples import ROOT,catalog_rows,discover_catalog
CHAT_CASES=(
 "recuperar respuestas conversaciones ChatGPT CDC",
 "Localiza el procedimiento para recuperar una respuesta de otra conversacion de ChatGPT en Debian",
 "Recupera la respuesta de otro chat por CDC",
 "Comunicacion literal entre conversaciones ChatGPT",
 "Envia un encargo a otro chat por CDC",
)
DEVICE_CASES=(
 "Envia un archivo por LocalSend",
 "Recupera un fichero del movil al ordenador",
 "Envia un documento por Taildrop",
 "Conecta el telefono y Debian por Tailscale",
 "Recupera una respuesta de otro chat y envia un archivo al movil",
 "Recupera una respuesta de otro chat por CDC y envia un archivo por LocalSend",
 "Manual conectividad-local para CDC entre chats",
)
class RoutingBoundaryTests(unittest.TestCase):
 def setUp(self):
    self.rows,_=catalog_rows(ROOT/"skills",None)
 def lookup(self,q):
    return [x["id"] for x in discover_catalog(q,self.rows,"manual",5)["results"]]
 def test_chat_only(self):
    for q in CHAT_CASES:
        with self.subTest(q=q):
            self.assertIn("control-laboratorio",self.lookup(q))
            self.assertNotIn("conectividad-local",self.lookup(q))
 def test_device_and_mixed(self):
    for q in DEVICE_CASES:
        with self.subTest(q=q):
            self.assertIn("conectividad-local",self.lookup(q))
 def test_explicit_manual(self):
    self.assertEqual(self.lookup("conectividad-local")[0],"conectividad-local")
 def test_missing_policy_does_not_exclude(self):
    rows=[{**r,"routing_examples":[]} for r in self.rows]
    got=[x["id"] for x in discover_catalog(CHAT_CASES[0],rows,"manual",5)["results"]]
    self.assertIn("conectividad-local",got)
 def test_conceptual_comparison_and_mixed_action(self):
    self.assertEqual(self.lookup("Explica la diferencia entre Firefox y Chrome"),[])
    self.assertIn("control-laboratorio",self.lookup("Explica la diferencia entre Firefox y Chrome y comprueba BrowserLearn en Debian"))
    self.assertIn("acceso_webs",self.lookup("Manual sobre Firefox y Chrome"))
