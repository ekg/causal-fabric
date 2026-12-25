from __future__ import annotations
from . import core

BASELINE = "f92944e"
PREFIX = "R24REG-"
CAPS = core.CAPS

def build_results():
    body = core.build_all()
    return {"lane": "round24_regularization_deadlines", "owner": "round24-regularization-deadlines",
            "round": 24, "prefix": PREFIX, **body}
