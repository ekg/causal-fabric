"""Round-18 reconciliation / consistency audit lane.

Text-only auditor of the committed Round-18 integration (goal
``my0rmxio-n1hkoc``).  Every external artifact is read as committed text,
JSON or TSV; nothing outside ``experiments/round18_reconciliation_audit/**``
and ``tests/test_round18_reconciliation_audit.py`` is imported or written.
"""

from . import core, sections  # noqa: F401

__all__ = ["core", "sections"]
