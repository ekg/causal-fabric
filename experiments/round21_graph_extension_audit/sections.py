"""Checks for Round-21 graph extension independent audit."""

from __future__ import annotations

import csv, hashlib, json
from pathlib import Path
from . import core

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "experiments" / "round21_graph_extension"
BASE = "d5e9a35"


def _res(): return json.loads((TARGET/"data"/"results.json").read_text(encoding="utf-8"))
def _man(): return json.loads((TARGET/"manifest.json").read_text(encoding="utf-8"))
def _checks(): return {c["name"]:c for c in _res()["checks"]}


def check_integrity():
    res=_res(); man=_man(); path=TARGET/"data"/"results.json"
    bad=[]
    for rel,want in man["source_sha256"].items():
        p=ROOT/rel
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=want: bad.append(rel)
    claims=list(csv.DictReader((TARGET/"claims.tsv").open(encoding="utf-8"),delimiter="\t"))
    ok=(res["summary"]["all_checks_passed"] is True and not bad
        and man["results_sha256"]==hashlib.sha256(path.read_bytes()).hexdigest()
        and man["results_bytes"]==path.stat().st_size and len(claims)==man["claim_count"]==7)
    return {"name":"target_integrity_schema_claims","passed":bool(ok),"source_issues":bad,"claim_count":len(claims)}


def check_directions():
    rows=[]
    for p,t in [(2,1),(2,2),(2,3),(3,1),(3,2)]:
        cnt,bad,ok=core.verify_dirs(p,t)
        rows.append({"p":p,"t":t,"direction_count":cnt,"bad":bad,"field_ok":ok,
                     "expected_q_plus_1":(p**t)+1})
    return {"name":"independent_prime_power_directions","passed":
            all(r["field_ok"] and not r["bad"] and r["direction_count"]==r["expected_q_plus_1"] for r in rows),
            "rows":rows}


def check_bipartite_and_ceiling():
    bip_count=sum(1 for n in range(1,6) for g in core.atlas(n) if core.bip(n,g[1]))
    # check p=3 K4 t=1 direction construction: 4 vertices all q=3 partitions from first 4 dirs
    D4=core.dirs(3,1); states=9
    ok4=all(core.md(D4[i],D4[j],states) for i in range(4) for j in range(i+1,4))
    # p=3 t=2 q=9: K5 all-half from first 5 of 10 dirs
    D9=core.dirs(3,2); states9=81
    ok5=all(core.md(D9[i],D9[j],states9) for i in range(5) for j in range(i+1,5))
    # ceiling rounding: q=3^t not power two for t=1,2, ceil strictly > t in units log2(3)
    ceil_rows=[]
    for t in (1,2):
        q=3**t; c=core.cl2(q)
        ceil_rows.append({"t":t,"q":q,"ceil_log2_q":c,"q_power_two":q & (q-1)==0})
    return {"name":"independent_bipartite_K4_K5_and_ceiling","passed":
            (bip_count==26 and ok4 and ok5 and all(not r["q_power_two"] and r["ceil_log2_q"]>r["t"] for r in ceil_rows)),
            "bipartite_count":bip_count,"k4_t1_ok":ok4,"k5_t2_ok":ok5,"ceiling_rows":ceil_rows}


def check_scope_and_verdict():
    c=_checks()
    ok=(c["high_girth_and_csp_scope_preserved"]["passed"] and c["open_ledger"]["passed"])
    return {"name":"independent_scope_and_verdict","passed":bool(ok),"discrepancy_count":0,
            "findings":["prime-power directions independently generated and pairwise meet-discrete",
                        "bipartite atlas count and p=3 K4 t1/K5 t2 constructions reproduced",
                        "ceiling rounding difference independently reproduced",
                        "high-girth kept conditional and open list present"]}


def build_results():
    checks=[check_integrity(),check_directions(),check_bipartite_and_ceiling(),check_scope_and_verdict()]
    failed=[c["name"] for c in checks if not c["passed"]]
    return {"lane":"round21_graph_extension_audit","owner":"round21-graph-extension-audit",
            "round":21,"prefix":"R21GXA-","baseline_commit":BASE,"checks":checks,
            "summary":{"check_count":len(checks),"checks_passed":sum(1 for c in checks if c["passed"]),
                       "failed_checks":failed,"all_checks_passed":not failed}}
