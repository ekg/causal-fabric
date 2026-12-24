"""Deterministic lane runner for `round18_ca_composition4`.

    python3 -m experiments.round18_ca_composition4.run_all

Writes ``data/results.json`` and ``manifest.json`` (sorted keys, indent 2,
trailing newline, no floats anywhere in the output) and prints a 0-failure
check summary.
"""

import ast
import hashlib
import json
import os

from . import sections as S

LANE = "round18_ca_composition4"
OWNER = "round18-ca-composition4"
ROUND = 18
PREFIX = "R18CC4-"
BASE_COMMIT = "e64e0f4"

HERE = os.path.dirname(os.path.abspath(__file__))
TEST_PATH = os.path.join(os.path.dirname(os.path.dirname(HERE)), "tests",
                         "test_round18_ca_composition4.py")

FORBIDDEN_IMPORTS = {"numpy", "scipy", "random", "sympy", "time", "datetime",
                     "secrets", "statistics", "cmath", "decimal"}
SIBLING_PREFIX = "experiments.round18_"


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    with open(path, "rb") as fh:
        return sha256_bytes(fh.read())


def ast_discipline_report():
    """Static discipline scan of every owned module (no floats/RNG/clock)."""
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
    core = S.section_core_identities()
    comp = S.section_word_metric_composition()
    powers = S.section_word_metric_powers()
    linear = S.section_linear_defect_family()
    incompat = S.section_layout_incompatibility()
    bounds = S.section_defect_bounds()
    reach = S.section_reachability()
    twod_vol = S.section_two_d_volume()
    twod_comp = S.section_two_d_composition()
    obstructions = S.section_obstructions()
    sources = S.section_sources()
    discipline = ast_discipline_report()

    checks = []

    def add(cid, name, passed, detail):
        checks.append({"id": cid, "name": name,
                       "passed": bool(passed), "detail": detail})

    add("C01", "declared conventions, coordinates, caps, startup web ids",
        conventions["exact_arithmetic"]["no_float_literals"]
        and conventions["exact_arithmetic"]["no_sibling_lane_import"]
        and bool(conventions["startup_web_search_response_ids"])
        and bool(conventions["startup_fetch_response_ids"])
        and "R_tw" in " ".join(str(v) for v in conventions.values())
        and "R_circ" in " ".join(str(v) for v in conventions.values())
        and bool(conventions["caps"]),
        "conventions block with caps, coordinates and startup response ids")

    add("C02", "core identities: Rule 150 unit criterion, inverse support, "
        "G_n canonical forms, D1 formula vs BFS",
        core["all_ok"] and core["failure_count"] == 0,
        "%d Rule-150 rows, %d order rows, %d BFS rows; 0 failures"
        % (len(core["rule150_rows"]), len(core["order_rows"]),
           len(core["d1_bfs_rows"])))

    add("C03", "exact radius-one word-metric composition law and maximum "
        "defect",
        comp["all_ok"] and comp["failure_count"] == 0,
        "%d n rows, %d ordered pairs examined; 0 failures"
        % (len(comp["rows"]),
           sum(r["ordered_pairs"] for r in comp["rows"])))

    add("C04", "word-metric repeated execution, periodicity, matched power "
        "gap",
        powers["all_ok"] and powers["failure_count"] == 0,
        "%d n rows, %d power checks, %d Rule-150 gap rows; 0 failures"
        % (len(powers["rows"]),
           sum(r["power_checks"] for r in powers["rows"]),
           len(powers["rule150_gap_rows"])))

    add("C05", "linear subadditivity defect family (Rule-150 decimation "
        "products)",
        linear["all_ok"] and linear["failure_count"] == 0,
        "%d rows n divisible by 4 up to 100 (3 not dividing n); 0 failures"
        % len(linear["rows"]))

    add("C06", "twist-optimal vs tensor-orbit-optimal layout incompatibility",
        incompat["all_ok"] and incompat["failure_count"] == 0,
        "%d odd rows up to 101 (3 not dividing n); 0 failures"
        % len(incompat["rows"]))

    add("C07", "optimal defect bounds: layout-wise rho_m/Omega_m, sharp "
        "R_circ bound, full pair census n<=14",
        bounds["all_ok"] and bounds["failure_count"] == 0,
        "%d monomial rows, %d sharpness rows, %d full-pair rows; 0 failures"
        % (len(bounds["monomial_rows"]),
           len(bounds["r_circ_sharp_rows"]),
           len(bounds["r_circ_full_pair_rows"])))

    add("C08", "reachability vs layout tradeoff: exact D_n cap, orbit of "
        "linear witness disjoint from G_n",
        reach["all_ok"] and reach["failure_count"] == 0,
        "%d decimation rows (%d skipped), %d linear witness rows, %d odd "
        "witness rows; 0 failures"
        % (len(reach["decimation_rows"]), len(reach["skipped"]),
           len(reach["linear_witness_rows"]),
           len(reach["odd_witness_rows"])))

    add("C09", "2D product relabeling-robust volume bound attained for all "
        "declared tori",
        twod_vol["all_ok"] and twod_vol["failure_count"] == 0,
        "%d tori, Vol_aut(Q)=weight and Vol_aut(P)=9; 0 failures"
        % len(twod_vol["rows"]))

    add("C10", "2D product composition defect, Omega identity, linear-regime "
        "powers",
        twod_comp["all_ok"] and twod_comp["failure_count"] == 0,
        "%d bmul rows, %d Omega rows, %d defect rows, %d power rows; "
        "0 failures"
        % (len(twod_comp["bmul_rows"]), len(twod_comp["omega_rows"]),
           len(twod_comp["defect_rows"]), len(twod_comp["power_rows"])))

    add("C11", "obstruction register and open questions",
        obstructions["register_count"] >= 10
        and len(obstructions["open_questions"]) >= 6,
        "%d register items, %d open questions"
        % (obstructions["register_count"],
           len(obstructions["open_questions"])))

    add("C12", "primary provenance and no-float/no-sibling discipline",
        len([s for s in sources if s.get("id") in ("HSMR2019", "DELREY2013")])
        == 2
        and any(s["id"] == "HSMR2019" for s in sources)
        and any(s["id"] == "DELREY2013" for s in sources)
        and all(d["ok"] for d in discipline),
        "%d source records including both primary PDFs; all owned modules "
        "free of float literals and forbidden/sibling imports" % len(sources))

    add("C13", "deterministic exact output and bounded caps declared",
        not has_float({"conventions": conventions, "core": core,
                       "composition": comp, "powers": powers,
                       "linear": linear, "incompat": incompat,
                       "bounds": bounds, "reach": reach,
                       "twod_vol": twod_vol, "twod_comp": twod_comp,
                       "obstructions": obstructions, "sources": sources})
        and bool(S.CAPS),
        "results contain no floating-point value; caps block present")

    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "base_commit": BASE_COMMIT,
        "status": ("proved+certified" if all(c["passed"] for c in checks)
                   else "check-failures"),
        "startup_web_search_response_ids":
            conventions["startup_web_search_response_ids"],
        "startup_fetch_response_ids":
            conventions["startup_fetch_response_ids"],
        "conventions": conventions,
        "core_identities": core,
        "word_metric_composition": comp,
        "word_metric_powers": powers,
        "linear_defect_family": linear,
        "layout_incompatibility": incompat,
        "defect_bounds": bounds,
        "reachability": reach,
        "two_d_volume": twod_vol,
        "two_d_composition": twod_comp,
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
    results_path = os.path.join(data_dir, "results.json")
    payload = json.dumps(results, sort_keys=True, indent=2) + "\n"
    with open(results_path, "w", encoding="utf-8") as fh:
        fh.write(payload)
    rb = payload.encode("utf-8")

    source_hashes = {}
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py",
                 "notes.md", "claims.tsv"):
        path = os.path.join(HERE, name)
        if os.path.exists(path):
            source_hashes[name] = sha256_file(path)
    if os.path.exists(TEST_PATH):
        source_hashes["tests/test_round18_ca_composition4.py"] = sha256_file(
            TEST_PATH)

    claim_ids = []
    claims_path = os.path.join(HERE, "claims.tsv")
    if os.path.exists(claims_path):
        with open(claims_path, "r", encoding="utf-8") as fh:
            lines = [ln.rstrip("\n") for ln in fh if ln.strip()]
        for ln in lines[1:]:
            claim_ids.append(ln.split("\t")[0])

    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "base_commit": BASE_COMMIT,
        "command": "python3 -m experiments.round18_ca_composition4.run_all",
        "test_command": ("python3 -m pytest -q "
                         "tests/test_round18_ca_composition4.py"),
        "results_file": ("experiments/round18_ca_composition4/data/"
                         "results.json"),
        "results_sha256": sha256_bytes(rb),
        "results_bytes": len(rb),
        "source_sha256": source_hashes,
        "claim_count": len(claim_ids),
        "claim_ids": claim_ids,
        "check_count": len(checks),
        "failed_checks": results["failed_checks"],
        "caps": S.CAPS,
        "theorem_index": {
            "R18CC4-01": "declared conventions, coordinates, caps",
            "R18CC4-02": "core identities: Rule 150, inverse support, G_n, D1",
            "R18CC4-03": "exact word-metric composition law and defect",
            "R18CC4-04": "word-metric repeated execution and matched powers",
            "R18CC4-05": "linear subadditivity defect family",
            "R18CC4-06": "layout incompatibility (R_tw vs R_circ optima)",
            "R18CC4-07": "optimal defect bounds and R_circ census",
            "R18CC4-08": "reachability vs layout tradeoff",
            "R18CC4-09": "2D relabeling-robust volume bound attainment",
            "R18CC4-10": "2D product composition and linear-regime powers",
            "R18CC4-11": "obstruction, negative and open register",
            "R18CC4-12": "primary provenance",
            "R18CC4-13": "reproducibility, caps and discipline",
        },
    }
    manifest_path = os.path.join(HERE, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(manifest, sort_keys=True, indent=2) + "\n")

    print("lane=%s checks=%d failed=%s results_sha256=%s bytes=%d"
          % (LANE, len(checks), results["failed_checks"],
             manifest["results_sha256"], len(rb)))
    for c in checks:
        print("  %s %-4s %s" % (c["id"], "ok" if c["passed"] else "FAIL",
                                c["name"]))
    if results["failed_checks"]:
        raise SystemExit(1)
    return results


if __name__ == "__main__":
    run()
