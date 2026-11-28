"""Compatibility wrapper for the canonical evidence tool."""
import importlib.util
from pathlib import Path
_source=Path(__file__).resolve().parents[2]/"skills/ingenieria-fiable/tools/control_evidencias.py"
_spec=importlib.util.spec_from_file_location("_ecc_evidence_canonical",_source)
_module=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
valid_id=_module.valid_id
file_sha=_module.file_sha
evaluate=_module.evaluate
aggregate=_module.aggregate
