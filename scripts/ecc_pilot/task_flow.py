"""Compatibility wrapper for canonical planning tool."""
import importlib.util
from pathlib import Path
_source=Path(__file__).resolve().parents[2]/"skills/ingenieria-fiable/tools/plan_operativo.py"
_spec=importlib.util.spec_from_file_location("_ecc_plan_canonical",_source)
_module=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
next_steps=_module.next_steps
metrics=_module.metrics
