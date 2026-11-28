"""Compatibility wrapper for canonical audit operations."""
from .static_scan import _module
verify=_module.verify_supply
compare=_module.compare_supply
