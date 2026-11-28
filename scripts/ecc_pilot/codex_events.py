"""Compatibility wrapper for canonical observation tool."""
import importlib.util
from pathlib import Path
_source=Path(__file__).resolve().parents[2]/"skills/ingenieria-fiable/tools/observacion_codex.py"
_spec=importlib.util.spec_from_file_location("_ecc_observe",_source)
_module=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
EVENTS=_module.EVENTS
TOOLS=_module.TOOLS
pseudonym=_module.pseudonym
normalize=_module.normalize
parse=_module.parse
observe_cli=_module.observe_cli
