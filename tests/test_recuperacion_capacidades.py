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
