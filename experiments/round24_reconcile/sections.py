from __future__ import annotations
from . import core

BASELINE = "f92944e"
PREFIX = "R24REC-"
CAPS = core.CAPS

def build_results():
    body = core.build_all()
    return {"lane": "round24_reconcile", "owner": "round24-reconcile",
            "round": 24, "prefix": PREFIX, **body}
