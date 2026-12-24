"""Deterministic lane runner for ``round18_ca_characterization``."""

import ast
import hashlib
import json
import os
import sys

from . import sections as S

LANE = "round18_ca_characterization"
OWNER = "round18-ca-characterization"
ROUND = 18
PREFIX = "R18CACH-"
BASE_COMMIT = "c90de8a"

HERE = os.path.dirname(os.path.abspath(__file__))
TEST_PATH = os.path.join(os.path.dirname(os.path.dirname(HERE)), "tests",
                         "test_round18_ca_characterization.py")

FORBIDDEN_IMPORTS = {"numpy", "scipy", "random", "sympy", "time", "datetime",
                     "secrets", "statistics", "cmath", "decimal"}
SIBLING_PREFIX = "experiments.round18_"


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    with open(path, "rb") as fh:
        return sha256_bytes(fh.read())


def ast_discipline_report():
    out = []
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py"):
        path = os.path.join(HERE, name)
        with open(path, "r", encoding="utf-8") as fh:
            src = fh.read()
        tree = ast.parse(src)
        float_literals = 0
        bad_imports = []
        sibling_imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                float_literals += 1
            if isinstance(node, ast.Import):
                for al in node.names:
                    root = al.name.split(".")[0]
                    if root in FORBIDDEN_IMPORTS:
                        bad_imports.append(al.name)
                    if al.name.startswith(SIBLING_PREFIX):
                        sibling_imports.append(al.name)
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                root = mod.split(".")[0]
                if root in FORBIDDEN_IMPORTS:
                    bad_imports.append(mod)
                if mod.startswith(SIBLING_PREFIX):
                    sibling_imports.append(mod)
        out.append({
            "file": name,
            "float_literals": float_literals,
            "forbidden_imports": bad_imports,
            "sibling_imports": sibling_imports,
            "ok": float_literals == 0 and not bad_imports and not sibling_imports,
        })
    return out


def has_float(obj):
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(has_float(v) for v in obj.values())
    if isinstance(obj, (list, tuple)):
        return any(has_float(v) for v in obj)
    return False


def run():
    conventions = S.section_conventions()
    cost = S.section_cost_theorem()
    sep = S.section_separation()
    trans = S.section_transducer()
    alg = S.section_algebraic()
    ledger = S.section_ledger()
    obstructions = S.section_obstructions()
    sources = S.section_sources()
    discipline = ast_discipline_report()

    checks = []

    def add(cid, name, passed, detail):
        checks.append({"id": cid, "name": name, "passed": bool(passed),
                       "detail": detail})

    add("C01", "declared conventions, models, coordinates, caps",
        conventions["no_floats_no_rng_no_clock_no_sibling_import"]
        and conventions["startup_web_search_response_id"]
        and bool(conventions["startup_fetch_response_ids"])
        and "dep(f)" in conventions["models"]["G_cyc"]
        and "R_circ" in conventions["coordinates"],
        "conventions block declared with models G_cyc/G_d/T_rule/boundary, "
        "layout groups, caps, startup web ids")
    add("C02", "cost-determination theorem certificates (cyclic/dD/Pareto)",
        cost["cyclic_ok"] and cost["order_census"]["all_ok"]
        and cost["dd_all_ok"] and cost["axis_all_ok"]
        and cost["aut_all_ok"] and cost["cone_checks"]["all_ok"]
        and cost["range_capped_ok"],
        "Rule-150 cyclic rows %d, order census %d units, 2D/3D product rows, "
        "Aut rows, cone/boolean checks, range-capped rows"
        % (len(cost["cyclic_rows"]), cost["order_census"]["unit_count"]))
    add("C03", "sharp boundary-vs-causal separation (B/PT/LU profile)",
        sep["all_ok"],
        "Rule-150 rows n<=64: B/lambda equality, PT ranks equal, tensors "
        "distinct, costs and streaming diverge unboundedly")
    add("C04", "transducer memory characterization and all-width families",
        trans["all_ok"],
        "all 256 rules on [0,2]: profile=Mealy; %d counterexample pairs; "
        "AND/OR-shift q=W+1, left-permutive q=2^W, threshold formula W<=%d"
        % (trans["counterexample_pair_count"], S.CAPS["family_width_max"]))
    add("C05", "algebraic boundary-data characterization",
        alg["all_ok"],
        "tau=rev(inv) dual code census n<=8, graph-code recovery, support "
        "orbit invariance, weight and slice-multiset counterexamples")
    add("C06", "cut-rank lambda and partial-transpose certificates",
        sep["cut_rank_ok"] and sep["pt_rank_ok"],
        "exhaustive lambda equality n=5,7; sampled n=8,10,11,13; exact "
        "rational PT ranks on 4 declared subsets at n=5,7")
    add("C07", "characterization ledger",
        ledger["law_count"] >= 8 and ledger["obstruction_count"] >= 6
        and ledger["open_count"] >= 5,
        "%d determination laws, %d obstructions, %d open conjectures"
        % (ledger["law_count"], ledger["obstruction_count"],
           ledger["open_count"]))
    add("C08", "dD block and layout/permutation caveats preserved",
        len(obstructions["prior_caveats_preserved"]) == 5
        and any(r.get("self_inverse_P_eq_Q") for r in cost["cyclic_rows"]),
        "n=4 edge, layout scope, nonlinear orientation asymmetry, 2D/higher-d "
        "blocks, bounded caps all explicitly recorded")
    add("C09", "primary provenance",
        any(s["id"] == "CULIK1987" for s in sources)
        and any(s["id"] == "WEBSEARCH_CONTEXT" for s in sources),
        "Culik 1987 fetched (Theorems 2/3) and search context recorded; no "
        "theorem imported beyond own proofs")
    add("C10", "obstruction and open register machine-readable",
        len(obstructions["register"]) >= 6
        and len(obstructions["open_questions"]) >= 5,
        "%d obstruction items, %d open questions"
        % (len(obstructions["register"]), len(obstructions["open_questions"])))
    add("C11", "AST discipline: no floats/RNG/clock/third-party/sibling import",
        all(d["ok"] for d in discipline),
        "; ".join("%s float=%d bad=%d sib=%d"
                  % (d["file"], d["float_literals"],
                     len(d["forbidden_imports"]), len(d["sibling_imports"]))
                  for d in discipline))
    add("C12", "no floats in results and machine-readable ledger shape",
        not has_float(cost) and not has_float(sep) and not has_float(trans)
        and not has_float(alg) and ledger["law_count"] >= 1,
        "recursive no-float walk on all sections; ledger keys present")

    results = {
        "lane": LANE, "owner": OWNER, "round": ROUND, "prefix": PREFIX,
        "base_commit": BASE_COMMIT,
        "status": "proved" if all(c["passed"] for c in checks) else "check-failures",
        "startup_web_search": {
            "response_ids": [conventions["startup_web_search_response_id"]],
            "fetch_response_ids": conventions["startup_fetch_response_ids"],
        },
        "conventions": conventions,
        "cost_theorem": cost,
        "separation": sep,
        "transducer": trans,
        "algebraic": alg,
        "characterization_ledger": ledger,
        "obstructions": obstructions,
        "sources": sources,
        "discipline_scan": discipline,
        "checks": checks,
        "check_count": len(checks),
        "failed_checks": [c["id"] for c in checks if not c["passed"]],
    }
    if has_float(results):
        raise AssertionError("results contains a floating-point value")

    data_dir = os.path.join(HERE, "data")
    os.makedirs(data_dir, exist_ok=True)
    payload = json.dumps(results, sort_keys=True, indent=2) + "\n"
    with open(os.path.join(data_dir, "results.json"), "w", encoding="utf-8") as fh:
        fh.write(payload)
    rb = payload.encode("utf-8")

    source_hashes = {}
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py",
                 "notes.md", "claims.tsv"):
        path = os.path.join(HERE, name)
        if os.path.exists(path):
            source_hashes[name] = sha256_file(path)
    if os.path.exists(TEST_PATH):
        source_hashes["tests/test_round18_ca_characterization.py"] = sha256_file(TEST_PATH)

    claim_ids = []
    claims_path = os.path.join(HERE, "claims.tsv")
    if os.path.exists(claims_path):
        with open(claims_path, "r", encoding="utf-8") as fh:
            lines = [ln.rstrip("\n") for ln in fh if ln.strip()]
        for ln in lines[1:]:
            claim_ids.append(ln.split("\t")[0])

    manifest = {
        "lane": LANE, "owner": OWNER, "round": ROUND, "prefix": PREFIX,
        "base_commit": BASE_COMMIT,
        "command": "python3 -m experiments.round18_ca_characterization.run_all",
        "test_command": "python3 -m pytest -q tests/test_round18_ca_characterization.py",
        "results_file": "experiments/round18_ca_characterization/data/results.json",
        "results_sha256": sha256_bytes(rb),
        "results_bytes": len(rb),
        "source_sha256": source_hashes,
        "claim_count": len(claim_ids),
        "claim_ids": claim_ids,
        "check_count": len(checks),
        "failed_checks": results["failed_checks"],
        "caps": S.CAPS,
        "theorem_index": {
            "R18CACH-01": "declared conventions, models, caps",
            "R18CACH-02": "cost-determination theorem (cyclic/dD/Pareto)",
            "R18CACH-03": "boundary-vs-causal separation theorem",
            "R18CACH-04": "transducer memory characterization and families",
            "R18CACH-05": "algebraic boundary-data characterization",
            "R18CACH-06": "characterization ledger and open conjectures",
            "R18CACH-07": "provenance, discipline, reproducibility",
            "R18CACH-08": "refuted naive conjectures (tau weight, weight/slice determination, n=5 separation)",
            "R18CACH-09": "independent reproduction of Rule-150 family tables",
        },
        "no_floats_no_rng_no_clock_no_sibling_import": True,
    }
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(manifest, sort_keys=True, indent=2) + "\n")

    passed = sum(1 for c in checks if c["passed"])
    print("lane %s: %d/%d checks passed" % (LANE, passed, len(checks)))
    for c in checks:
        print("  [%s] %s - %s" % ("ok" if c["passed"] else "FAIL", c["id"], c["name"]))
    print("results_sha256=%s bytes=%d" % (manifest["results_sha256"], len(rb)))
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(run())
