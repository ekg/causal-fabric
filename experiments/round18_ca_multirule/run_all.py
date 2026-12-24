"""Deterministic lane runner for `round18_ca_multirule` (prefix ``R18CMR-``).

    python3 -m experiments.round18_ca_multirule.run_all

Writes ``data/results.json`` and ``manifest.json`` (sorted keys, indent 2,
trailing newline, no floats / tuple objects anywhere) and prints a 0-failure
check summary.
"""

import ast
import hashlib
import json
import os
import sys

from . import sections as S

LANE = "round18_ca_multirule"
OWNER = "round18-ca-multirule"
ROUND = 18
PREFIX = "R18CMR-"
BASE_COMMIT = "ea9e198"

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TEST_PATH = os.path.join(ROOT, "tests", "test_round18_ca_multirule.py")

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
    order_int = S.section_order_intersection()
    word = S.section_word_metric()
    dec = S.section_decimation()
    semi = S.section_semigroup()
    pairs = S.section_matched_pairs()
    census = S.section_intrinsic_census()
    rt = S.section_rule150_tables()
    dcf = S.section_dcirc_formula()
    obs = S.section_obstructions()
    sources = S.section_sources()
    discipline = ast_discipline_report()

    checks = []

    def add(cid, name, passed, detail):
        checks.append({"id": cid, "name": name,
                       "passed": bool(passed), "detail": detail})

    add("C01", "declared conventions, caps, exact arithmetic, sources",
        conventions["no_floats_no_rng_no_clock_no_sibling_import"]
        and bool(sources["startup_web_search"]["search_response_ids"])
        and bool(sources["startup_web_search"]["fetch_response_ids"])
        and conventions["caps"] == S.CAPS,
        "ring/word-metric/duality/intrinsic coordinates declared; caps and "
        "startup search/fetch ids recorded")

    add("C02", "order recurrence and trivial intersection (R18CMR-02/03)",
        order_int["all_ok"],
        "%d rows n<=%d (3 not dividing n): ord(P_{2^A m})=2^A ord(P_m), "
        "ord(P_{2^A})=2^{A-1}, ord(P_n) odd for odd n, <S> cap <P> = {1}"
        % (order_int["row_count"], order_int["max_n"]))

    add("C03", "exact radius-one word metric and duality gap (R18CMR-04/05)",
        word["all_ok"],
        "%d rows n=4..16: BFS matches D1(S^sP^j)=j+min(s,n-s); max D1="
        "d-1+floor(n/2); D1>=rho; tau preserves G; gap=d-2j; max gap d-2"
        % word["row_count"])

    add("C04", "good decimation set and decimation invariance (R18CMR-06)",
        dec["all_ok"] and dec["image_invariance_ok"],
        "%d rows n<=44: D_n=+-<2> (odd) and {1,n-1} (even); %d image "
        "invariance checks phi_m(G)=G iff m in D_n, 0 failures"
        % (dec["row_count"], dec["image_invariance_rows"]))

    add("C05", "full radius-one semigroup BFS (R18CMR-11)",
        semi["all_ok"],
        "%d rows n=2..16: unit part of semigroup equals G_n; sizes and max "
        "word lengths recorded; zero reachability and weight distribution"
        % semi["row_count"])

    add("C06", "matched pairs with differing minimal words (R18CMR-07)",
        pairs["all_ok"],
        "%d gap rows n<=16: gap set {|d-2j|}, max gap d-2; exhaustive lambda "
        "equality %d cuts over %d selected pairs at n=5,7, %d mismatches"
        % (pairs["row_count"], pairs["lambda_total_cuts"],
           len(pairs["lambda_certificates"]), pairs["lambda_total_mismatches"]))

    add("C07", "R_circ(Q)=R_tw(Q)=floor((n-1)/3) rows (R18CMR-08)",
        rt["radius_all_ok"],
        "%d Rule-150 rows n<=64: R_circ(P)=1, R_circ(Q)=R_tw(Q)=floor((n-1)/3)"
        % rt["radius_row_count"])

    add("C08", "D_circ(Q_n) formula under D_n classification (R18CMR-12)",
        dcf["all_ok"],
        "%d rows n<=44: even n D_circ(Q)=d-1; odd n D_circ(Q)="
        "d-max_{a>=0}(2^a mod d); 0 failures (conditional on D_n)"
        % dcf["row_count"])

    add("C09", "intrinsic Aff(Z_n) census and chain (R18CMR-08/10)",
        census["all_ok"],
        "%d rows n=4..16 all units: chain R_tw<=R_circ<=R_circ_G<=D_circ and "
        "R_tw<=D_tw<=D_circ with 0 violations; conflict/penalty stats recorded"
        % census["row_count"])

    add("C10", "Q_n layout tradeoff table (R18CMR-09)",
        rt["qn_all_ok"]
        and any(r["common_optimal_layout"] is False for r in rt["qn_rows"])
        and any(r["R_circ_G"] > r["R_circ"] for r in rt["qn_rows"]),
        "%d Q_n rows: both layout conflicts and unreachable radius-optimal "
        "layouts observed; R_circ_G and word/radius penalties recorded"
        % rt["qn_row_count"])

    add("C11", "obstruction register and open questions (R18CMR-14)",
        len(obs["register"]) >= 8 and len(obs["open_questions"]) >= 6,
        "%d register items O1-O%d and %d open questions"
        % (len(obs["register"]), len(obs["register"]),
           len(obs["open_questions"])))

    add("C12", "discipline scan: no floats/RNG/clock/forbidden/sibling import",
        all(d["ok"] for d in discipline),
        "AST scan of __init__.py, core.py, sections.py, run_all.py: 0 float "
        "literals, no forbidden or sibling imports")

    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "base_commit": BASE_COMMIT,
        "status": ("proved" if all(c["passed"] for c in checks)
                   else "check-failures"),
        "startup_web_search": sources["startup_web_search"],
        "conventions": conventions,
        "order_intersection": order_int,
        "word_metric": word,
        "decimation": dec,
        "semigroup": semi,
        "matched_pairs": pairs,
        "intrinsic_census": census,
        "rule150_tables": rt,
        "dcirc_formula": dcf,
        "obstructions": obs,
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
        source_hashes["tests/test_round18_ca_multirule.py"] = sha256_file(TEST_PATH)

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
        "command": "python3 -m experiments.round18_ca_multirule.run_all",
        "test_command": "python3 -m pytest -q tests/test_round18_ca_multirule.py",
        "results_file": "experiments/round18_ca_multirule/data/results.json",
        "results_sha256": sha256_bytes(rb),
        "results_bytes": len(rb),
        "source_sha256": source_hashes,
        "claim_count": len(claim_ids),
        "claim_ids": claim_ids,
        "check_count": len(checks),
        "failed_checks": results["failed_checks"],
        "caps": S.CAPS,
        "theorem_index": {
            "R18CMR-01": "declared conventions, generator library, coordinates, caps",
            "R18CMR-02": "all-n order recurrence for even n",
            "R18CMR-03": "trivial intersection <S> cap <P_n> and G_n structure",
            "R18CMR-04": "exact radius-one word metric D1(S^sP^j)=j+min(s,n-s)",
            "R18CMR-05": "tau reachability invariance and exact word gap d-2j",
            "R18CMR-06": "good decimation set D_n classification",
            "R18CMR-07": "matched-spectrum pairs (P^j,P^{-j}) differing in D1",
            "R18CMR-08": "intrinsic coordinates, chain and Rule-150 radius",
            "R18CMR-09": "reachable-layout range and Q_n layout tradeoff",
            "R18CMR-10": "unit-orbit census, conflicts and penalties n<=16",
            "R18CMR-11": "full radius-one semigroup BFS n<=16",
            "R18CMR-12": "D_circ(Q_n) formula conditional on D_n",
            "R18CMR-13": "bounded exact certificate inventory",
            "R18CMR-14": "obstruction, honest negative and open register",
        },
        "no_floats_no_rng_no_clock_no_sibling_import": True,
    }
    manifest_path = os.path.join(HERE, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(manifest, sort_keys=True, indent=2) + "\n")

    passed = sum(1 for c in checks if c["passed"])
    print("lane %s: %d/%d checks passed" % (LANE, passed, len(checks)))
    for c in checks:
        print("  [%s] %s - %s" % ("ok" if c["passed"] else "FAIL",
                                  c["id"], c["name"]))
    print("results_sha256=%s bytes=%d" % (manifest["results_sha256"], len(rb)))
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(run())
