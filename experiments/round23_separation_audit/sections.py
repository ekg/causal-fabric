from __future__ import annotations
from . import core
BASELINE="512b0ec"; PREFIX="R23SEPA-"; CAPS={"independent_no_sibling_imports":True}

def check_independent_recompute():
    r=core.audit_all()
    return {"name":"independent_separation_recompute","passed":bool(r["ok"]),
            "row":r,
            "note":"Fresh no-sibling-import audit rechecks T/h Shannon vector, exact ZY linear-combination certificate 11H-28, 2048-state clique code and 28/11>5/2 gap."}

def build_results():
    checks=[check_independent_recompute()]
    passed=sum(1 for c in checks if c["passed"])
    return {"checks":{c["name"]:c for c in checks},"summary":{"check_count":len(checks),"checks_passed":passed,"failed_checks":[c["name"] for c in checks if not c["passed"]]}}
