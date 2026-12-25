from __future__ import annotations
from . import core

BASELINE = "f92944e"
PREFIX = "R24FND-"
CAPS = core.CAPS

def build_results():
    body = core.build_all()
    return {"lane": "round24_foundations", "owner": "round24-foundations",
            "round": 24, "prefix": PREFIX, **body}
