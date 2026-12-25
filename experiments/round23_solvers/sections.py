from __future__ import annotations
from . import core
BASELINE="512b0ec"; PREFIX="R23SOLV-"; CAPS=core.CAPS

def check_differential():
    r=core.hypergraph_differential_cases()
    return {"name":"independent_primal_dual_lp_differential","passed":bool(r["ok"]),"row":r,
            "note":"Solver A primal active-set vertex enumeration and Solver B dual packing differential; 12 bounded cases with independently verified primal/dual witnesses and exact equality."}

def check_negative():
    r=core.negative_feasibility_cases()
    return {"name":"coverage_feasibility_negative_witnesses","passed":bool(r["ok"]),"row":r,
            "note":"Exact positive/negative coordinate feasibility cases with explicit indistinguishable state pair witnesses."}

def check_metamorphic():
    r=core.metamorphic_checks()
    return {"name":"metamorphic_lp_checks","passed":bool(r["ok"]),"row":r,
            "note":"Relabel invariant, weight scaling linear, duplicate edge/isolated observer invariant, adding constraint monotone."}

def check_catalogue():
    r=core.catalogue_extended()
    return {"name":"bounded_catalogue_CAT_01_10","passed":bool(r["ok"]),"row":r,
            "note":"10 bounded instances with tiered cut/Shannon/non-Shannon/operational/upper columns; CAT-05 integral cut marked failed, CAT-07 exact C_infty open with explicit upper3; no '?' placeholders."}

def check_finite_operational_differential():
    r=core.finite_operational_cases()
    return {"name":"finite_operational_solver_differential","passed":bool(r["ok"]),"row":r,
            "note":"Solver A canonical partition enumeration vs Solver B labeled-map enumeration over XOR/side-info/two-demand/weighted/infeasible cases."}

def check_polymatroid_matroid():
    r=core.polymatroid_and_matroid_solver()
    return {"name":"entropic_polymatroid_and_matroid_certificate_solver","passed":bool(r["ok"]),"row":r,
            "note":"Exact 4-variable Shannon polymatroid/ ZY=-1 and V8 matroid/Ingleton=-1 solver checks."}

def build_results():
    checks=[check_differential(),check_negative(),check_metamorphic(),check_catalogue(),
            check_finite_operational_differential(),check_polymatroid_matroid()]
    passed=sum(1 for c in checks if c["passed"])
    return {"checks":{c["name"]:c for c in checks},"summary":{"check_count":len(checks),"checks_passed":passed,"failed_checks":[c["name"] for c in checks if not c["passed"]]}}
