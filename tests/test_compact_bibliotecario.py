"""Structural regression for progressive disclosure; not an agent behavior score."""
import re
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/"skills/bibliotecario-memoria"

class CompactManualTests(unittest.TestCase):
    def setUp(self):
        self.manual=(SKILL/"SKILL.md").read_text()
        self.ops=(SKILL/"references/contexto-operativo.md").read_text()
        self.life=(SKILL/"references/ciclo-vida-contexto.md").read_text()
    def test_core_stays_visible(self):
        for required in ("autorización expresa específica previa","REGISTRO_NO_VERIFICADO",
                         "RESGUARDO_PENDIENTE_AUTORIZACION","CATALOGACION_PENDIENTE_AUTORIZACION",
                         "No repetir efectos inciertos","No mezclar proyectos",
                         "pending_knowledge/knowledge_pending","find/brief",
                         "record_and_brief","control-laboratorio","acceso_webs",
                         "No prometer ejecución posterior","no delegan permisos"):
            self.assertIn(required,self.manual)
        self.assertLess(len(self.manual.encode()),8000)
    def test_moved_contracts_and_permissions(self):
        for required in ("knowledge_transition","historical_unreviewed","checkpoint posterior del mismo expediente",
                         "write.status=saved","context.latest_revision","readback_confirmed","FTS5",
                         "autorización previa","tools/knowledge_status.py"):
            self.assertIn(required,self.ops)
        for required in ("related_manual_refs","routing_hint:conceptual_only","procedure_scan_truncated",
                         "--operational",
                         "No ejecuta acciones","debian_bibliotecario_catalog_search"):
            self.assertIn(required,self.life)
    def test_links_resolve(self):
        for f in (SKILL/"SKILL.md",SKILL/"references/contexto-operativo.md",
                  SKILL/"references/ciclo-vida-contexto.md"):
            for target in re.findall(r"\[[^\]\n]+\]\(([^)\s]+)\)",f.read_text()):
                if target.startswith(("https://","http://","#")):continue
                with self.subTest(file=f.name,target=target):
                    self.assertTrue((f.parent/target.split("#",1)[0]).is_file())
    def test_index_matches_candidate(self):
        version=re.search(r"(?m)^version: (\d+\.\d+\.\d+)$",self.manual)[1]
        self.assertIn(f"| `bibliotecario-memoria` | {version} |",
                      (ROOT/"skills/control-laboratorio/references/20-indice-operativo.md").read_text())
