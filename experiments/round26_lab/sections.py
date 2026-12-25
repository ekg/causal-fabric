from __future__ import annotations
from . import core
PREFIX="R26LAB-"; CAPS=core.CAPS
def build_results(): return {"lane":"round26_lab","owner":"round26-lab","round":26,"prefix":PREFIX,**core.build_all()}
