"""Run the portable LAB-CONNECT regressions in the official repository suite."""
import importlib.util
from pathlib import Path

def load_tests(loader, tests, pattern):
    path = Path(__file__).resolve().parents[1] / "skills/conectividad-local/tests/test_lab_connect.py"
    spec = importlib.util.spec_from_file_location("lab_connect_regressions", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return loader.loadTestsFromModule(module)
