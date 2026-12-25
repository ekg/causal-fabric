from __future__ import annotations
from . import core
PREFIX="R26REC-"; CAPS={"base":core.BASE,"cadence_commit":core.CADENCE_COMMIT}
def build_results(): return {"lane":"round26_reconcile","owner":"round26-reconcile","round":26,"prefix":PREFIX,**core.build_all()}
