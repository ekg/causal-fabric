from __future__ import annotations
from . import core
PREFIX="R24LAB-"; BASELINE="f92944e"; CAPS=core.CAPS
def build_results(): return {"lane":"round24_causal_lab","owner":"round24-causal-lab","round":24,"prefix":PREFIX,**core.build_all()}
