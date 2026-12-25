from __future__ import annotations
from . import core
BASELINE="512b0ec"; PREFIX="R23ADV-"

def check_all():
    r=core.audit_all()
    return {"name":"round23_adversarial_audit","passed":bool(r["ok"]),"row":r,
            "note":"Independent hygiene/manifest scan, recomputation of C5/XOR/triangle/ZY/V8/clique witnesses, scope/cross-lane consistency, 5655 root claims (5612 historical rows preserved), and discrepancy ledger."}

def build_results():
    checks=[check_all()]
    passed=sum(1 for c in checks if c["passed"])
    return {"checks":{c["name"]:c for c in checks},"summary":{"check_count":len(checks),"checks_passed":passed,"failed_checks":[c["name"] for c in checks if not c["passed"]]}}
