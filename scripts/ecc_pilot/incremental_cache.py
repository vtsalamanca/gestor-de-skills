"""Compatibility wrapper for canonical snapshot comparison."""
import importlib.util
from pathlib import Path
_source=Path(__file__).resolve().parents[2]/"skills/acceso_webs/tools/comparar_snapshots.py"
_spec=importlib.util.spec_from_file_location("_ecc_snapshots_canonical",_source)
_module=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
digest=_module.digest
delta=_module.delta
