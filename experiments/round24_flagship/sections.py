from __future__ import annotations
from . import core

BASELINE = "f92944e"
PREFIX = "R24FLG-"
CAPS = core.CAPS

def build_results():
    body = core.build_all()
    return {"lane": "round24_flagship", "owner": "round24-flagship",
            "round": 24, "prefix": PREFIX, **body}
