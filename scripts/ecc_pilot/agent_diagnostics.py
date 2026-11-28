"""Compatibility wrapper for canonical operational assessment."""
import importlib.util
from pathlib import Path
_source=Path(__file__).resolve().parents[2]/"skills/control-laboratorio/tools/evaluacion_operativa.py"
_spec=importlib.util.spec_from_file_location("_ecc_operational",_source)
_module=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
diagnose=_module.diagnose
