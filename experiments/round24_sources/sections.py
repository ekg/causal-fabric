from __future__ import annotations
from . import core
PREFIX="R24SRC-"; BASELINE="f92944e"; CAPS=core.CAPS
def build_results(): return {"lane":"round24_sources","owner":"round24-sources","round":24,"prefix":PREFIX,**core.build_all()}
