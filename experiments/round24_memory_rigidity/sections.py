from __future__ import annotations
from . import core

BASELINE = "f92944e"
PREFIX = "R24MEM-"
CAPS = core.CAPS

def build_results():
    body = core.build_all()
    return {"lane": "round24_memory_rigidity", "owner": "round24-memory-rigidity",
            "round": 24, "prefix": PREFIX, **body}
