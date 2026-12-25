from __future__ import annotations
from . import core
PREFIX="R25MEM-"; CAPS=core.CAPS
def build_results(): return {"lane":"round25_memory","owner":"round25-memory","round":25,"prefix":PREFIX,**core.build_all()}
