"""Compatibility wrapper for canonical audit operations."""
from .static_scan import _module
verify=_module.verify_release
sha=_module.sha
