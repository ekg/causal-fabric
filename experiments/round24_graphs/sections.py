from __future__ import annotations
from . import core

BASELINE = "f92944e"
PREFIX = "R24GRF-"
CAPS = core.CAPS

def build_results():
    body = core.build_all()
    return {"lane": "round24_graphs", "owner": "round24-graphs",
            "round": 24, "prefix": PREFIX, **body}
