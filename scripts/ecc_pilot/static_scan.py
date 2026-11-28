"""Compatibility wrapper for canonical audit operations."""
import importlib.util
from pathlib import Path
_source=Path(__file__).resolve().parents[2]/"skills/ingenieria-fiable/tools/auditoria_cambios.py"
_spec=importlib.util.spec_from_file_location("_ecc_audit",_source)
_module=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
RULES=_module.RULES
scan=_module.scan
