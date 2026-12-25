from __future__ import annotations
from . import core

BASELINE = "f92944e"
PREFIX = "R24SPA-"
CAPS = core.CAPS

def build_results():
    body = core.build_all()
    return {"lane": "round24_spatial_geometry", "owner": "round24-spatial-geometry",
            "round": 24, "prefix": PREFIX, **body}
