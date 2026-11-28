"""Compatibility adapter for canonical read-only daily audit."""
import sys,importlib.util
from pathlib import Path
_source=Path(__file__).resolve().parents[2]/"skills/control-laboratorio/tools/auditoria_diaria.py"
sys.path.insert(0,str(_source.parent))
_spec=importlib.util.spec_from_file_location("_ecc_daily",_source)
_module=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
housing_summary=_module.housing_summary
transport_summary=_module.transport_summary
inspect_housing=_module.inspect_housing
check_reports=_module.check_reports
