import importlib.util
import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TOOLS=ROOT/'skills/control-laboratorio/tools'
def load(n):
    s=importlib.util.spec_from_file_location(n,TOOLS/(n+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
class Corrections(unittest.TestCase):
    def test_new_bank_and_old_bank_are_separate(self):
        m=load('eval_skill_routing');r=ROOT/'skills/control-laboratorio/references';old=m.load_cases(r/'eval_cases.jsonl');new=m.load_cases(r/'eval_cases_v2.jsonl')
        self.assertEqual(len(old),26);self.assertEqual(len(new),30)
        v={x['id']:x for x in new}
        self.assertEqual(v['inventario']['expected_skills'],['inventariar-skills'])
        self.assertIn('auditar-skills',v['auditoria_mixta']['expected_skills'])
        self.assertIn('control-laboratorio',v['navegador_ff']['expected_skills'])
        self.assertIn('buscar-comparar-productos',v['historico_producto']['expected_skills'])
        self.assertEqual(v['compra_general']['expected_skills'],[])
        self.assertEqual(v['browserlearn_conceptual']['optional_skills'],[])
        self.assertEqual(m.score(new,[])['status'],'not_evaluated')
    def test_roles_and_transport_without_rewriting_history(self):
        m=load('eval_skill_routing')
        c=[{'id':'p','expected_skills':['x','y'],'optional_skills':['o']},{'id':'n','expected_skills':[]}]
        r=m.score(c,[{'id':'p','selected_skills':['x','o','z'],'evidence':'synthetic fixture','transport_state':'blocked'},{'id':'n','selected_skills':[],'evidence':'synthetic fixture'}])
        self.assertEqual((r['TP'],r['FP'],r['FN']),(1,2,1))
        a=r['role_aware'];self.assertEqual((a['optional_selected'],a['unexpected_selected'],a['required_missing'],a['blocked_expected_missing']),(1,1,1,1))
        self.assertEqual(a['transport_blocked_cases'],['p']);self.assertFalse(r['independent_l4_validated'])
    def test_roles_conflict_rejected(self):
        m=load('eval_skill_routing')
        for c in ([{'id':'a','expected_skills':['x'],'optional_skills':['x']}],[{'id':'a','expected_skills':[],'optional_skills':['x']}]):
            with self.assertRaises(ValueError):m.score(c,[])
    def test_session_classification_and_one_read_retry(self):
        m=load('mcp_sesion_diagnostico')
        self.assertEqual(m.classify(True,'not-initialized'),'client_or_transport_suspected')
        cases=[(('not-initialized','unknown','read_only','unknown',0),'probe_health_once'),(('not-initialized','returned','read_only','unknown',0),'retry_verified_read_once'),(('not-initialized','returned','read_only','unknown',1),'retry_limit_reached'),(('not-initialized','returned','effectful','unknown',0),'reconcile_effect_no_automatic_replay'),(('not-initialized','returned','unknown','not_applied',0),'reconcile_effect_no_automatic_replay'),(('timeout','returned','effectful','confirmed',0),'effect_confirmed_do_not_replay'),(('not-initialized','unavailable','read_only','unknown',0),'client_transport_blocked'),(('denied','returned','read_only','unknown',0),'review_scope_no_retry')]
        for args,want in cases:
            with self.subTest(args=args):
                r=m.recovery_decision(*args);self.assertEqual(r['decision'],want);self.assertFalse(r['automatic_execution']);self.assertFalse(r['automatic_write_retry'])
    def test_manifest_activation_contracts(self):
        paths=ROOT/'skills'
        self.assertIn('históricos',(paths/'buscar-comparar-productos/SKILL.md').read_text().split('---',2)[1])
        self.assertIn('Esta dependencia es obligatoria',(paths/'acceso_webs/SKILL.md').read_text())
        self.assertIn('no abrirla solo por la palabra auditoría',(paths/'inventariar-skills/SKILL.md').read_text().lower())
    def test_receipt_roles_preserve_denominator_and_no_native_claim(self):
        m=load('eval_skill_routing')
        cases=[{'id':'p','expected_skills':['x','y'],'optional_skills':['o']},{'id':'n','expected_skills':[],'optional_skills':[]},{'id':'q','expected_skills':['z'],'optional_skills':[]}]
        subs=[{'id':'p','conversation':'11111111-1111-1111-1111-111111111111','state':'response_completed_partial','protocol':'explicit_receipt','transport_state':'blocked'},{'id':'n','conversation':'22222222-2222-2222-2222-222222222222','state':'response_completed','protocol':'explicit_receipt'}]
        r=m.score_marker_receipts(cases,subs,{'p':['x','o']});a=r['role_aware']
        self.assertEqual((r['remaining'],a['required_observed'],a['required_missing'],a['required_not_observed_in_bank'],a['optional_selected'],a['unexpected_selected']),(1,1,1,2,1,0))
        self.assertEqual(a['blocked_expected_missing'],1);self.assertEqual(a['coverage_against_bank'],.333);self.assertFalse(r['native_activation_verified'])
        self.assertEqual(r['negative_with_receipts'],0)
        self.assertEqual(m.score_marker_receipts(cases,subs,{'n':['z']})['negative_with_receipts'],1)
        for bad in (subs+[subs[0]], [{**subs[0],'protocol':'original'}], [subs[0],{**subs[1],'conversation':subs[0]['conversation']}]):
            with self.assertRaises(ValueError):m.score_marker_receipts(cases,bad,{})
        with self.assertRaises(ValueError):m.score_marker_receipts(cases,subs,{'q':['z']})
if __name__=='__main__':unittest.main()
