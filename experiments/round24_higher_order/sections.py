from __future__ import annotations
from . import core

BASELINE = "f92944e"
PREFIX = "R24HOR-"
CAPS = core.CAPS

def build_results():
    body = core.build_all()
    return {"lane": "round24_higher_order", "owner": "round24-higher-order",
            "round": 24, "prefix": PREFIX, **body}
