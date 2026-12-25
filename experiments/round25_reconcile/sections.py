from __future__ import annotations
from . import core
PREFIX="R25REC-"; CAPS=core.CAPS
def build_results(): return {"lane":"round25_reconcile","owner":"round25-reconcile","round":25,"prefix":PREFIX,**core.build_all()}
