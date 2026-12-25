from __future__ import annotations
from . import core
PREFIX="R24BRG-"; BASELINE="f92944e"; CAPS=core.CAPS
def build_results():
    return {"lane":"round24_cadence_bridge","owner":"round24-cadence-bridge","round":24,"prefix":PREFIX,**core.build_all()}
