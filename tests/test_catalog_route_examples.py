"""Candidate retrieval tests: no model calls, no tool execution, original canonical policy."""
import json
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/bibliotecario-memoria/tools"))
from recuperacion_capacidades import catalog_rows,discover_catalog

NEW_CASES=[
 ("Arregla el script de copia de Debian y comprueba la regresión",["control-laboratorio","ingenieria-fiable","organizaciondeltrabajo"]),
 ("Retoma la incidencia de EducamosCLM y recupera su expediente",["bibliotecario-memoria","control-laboratorio"]),
 ("Quiero mover un documento de mi portátil al teléfono con Local Send",["conectividad-local"]),
 ("Comprueba el estado de una skill en la caché del cliente Codex",["integrar-skills"]),
 ("Busca un cargador USB en oferta y comprueba el historial de precios",["buscar-comparar-productos","organizaciondeltrabajo"]),
 ("Revisa licencias y permisos de las skills antes de instalarlas",["auditar-skills","organizaciondeltrabajo"]),
 ("Localiza el procedimiento de recuperación del túnel del laboratorio",["control-laboratorio","bibliotecario-memoria"]),
 ("Envía un fichero por Taildrop",["conectividad-local"]),
 ("Inventaría los complementos y habilidades disponibles",["inventariar-skills"]),
 ("¿Qué hace un router doméstico?",[]),
 ("Explica la diferencia entre Firefox y Chrome",[]),
 ("Traduce al francés: he comprado un libro",[]),
 ("¿Qué es una licencia de software?",[]),
 ("¿Qué significa un archivo comprimido?",[]),
]
def measure(rows,cases,k=5):
    out=[]
    for q,expected in cases:
        got=[x["id"] for x in discover_catalog(q,rows,"manual",k)["results"]]
        out.append({"query":q,"expected":expected,"actual":got,"missing":sorted(set(expected)-set(got))})
    n=sum(len(x["expected"]) for x in out);miss=sum(len(x["missing"]) for x in out)
    return {"required":n,"retrieved":n-miss,"negative_cases":sum(not x["expected"] for x in out),
            "negative_with_suggestions":sum(not x["expected"] and bool(x["actual"]) for x in out),"details":out}

class ContextRoutesTests(unittest.TestCase):
 def setUp(self):
    self.rows,_=catalog_rows(ROOT/"skills",None)
 def test_references_and_context_not_authority(self):
    r=discover_catalog("Retoma la incidencia de InfoJobs en Debian",self.rows,"manual",5)
    found={x["id"]:x for x in r["results"]}
    self.assertTrue({"acceso_webs","control-laboratorio","bibliotecario-memoria","organizaciondeltrabajo"}<=found.keys())
    for name in ("acceso_webs","organizaciondeltrabajo"):
        x=found[name];self.assertTrue(x.get("routing_refs"))
        self.assertFalse(x["authorization_granted"]);self.assertFalse(x["live_verified"])
    self.assertEqual(r["execution"],"disabled")
 def test_pure_explanation_and_explicit_manual(self):
    r=discover_catalog("¿Qué es Firefox?",self.rows,"manual")
    self.assertEqual(r["results"],[]);self.assertEqual(r["routing_hint"],"conceptual_only")
    self.assertIn("acceso_webs",[x["id"] for x in discover_catalog("Manual sobre Firefox",self.rows,"manual")["results"]])
 def test_mixed_request_not_suppressed(self):
    r=discover_catalog("Explícame qué es BrowserLearn y comprueba el emparejamiento",self.rows,"manual")
    self.assertIn("control-laboratorio",[x["id"] for x in r["results"]])
 def test_historical_retrieval_not_activation(self):
    cases=[(x["prompt"],x["expected_skills"]) for x in map(json.loads,(ROOT/"skills/control-laboratorio/references/eval_cases_v2.jsonl").read_text().splitlines())]
    r=measure(self.rows,cases)
    self.assertGreaterEqual(r["retrieved"],33)
    self.assertEqual(r["negative_with_suggestions"],0)
 def test_new_examples_no_regressions_for_core_routes(self):
    r=measure(self.rows,NEW_CASES)
    self.assertGreaterEqual(r["retrieved"],12)
    self.assertLessEqual(r["negative_with_suggestions"],1)
if __name__=="__main__":
    rows,_=catalog_rows(ROOT/"skills",None)
    print(json.dumps(measure(rows,NEW_CASES),ensure_ascii=False))
