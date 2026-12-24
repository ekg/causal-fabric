"""Deterministic lane runner for `round18_ca_intrinsic2`.

    python3 -m experiments.round18_ca_intrinsic2.run_all

Writes ``data/results.json`` and ``manifest.json`` (sorted keys, indent 2,
trailing newline, no floats / Fraction objects anywhere in the output) and
prints an 0-failure check summary.
"""

import ast
import hashlib
import json
import os
import sys

from . import sections as S

LANE = "round18_ca_intrinsic2"
OWNER = "round18-ca-intrinsic2"
ROUND = 18
PREFIX = "R18CI2-"
BASE_COMMIT = "47a5794"

HERE = os.path.dirname(os.path.abspath(__file__))
TEST_PATH = os.path.join(os.path.dirname(os.path.dirname(HERE)), "tests",
                         "test_round18_ca_intrinsic2.py")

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
    coordinates = S.section_coordinates()
    s_window = S.section_s_window()
    dilation = S.section_dilation()
    radius1 = S.section_radius1()
    uncertainty = S.section_uncertainty()
    composition = S.section_composition()
    powers = S.section_powers()
    range_capped = S.section_range_capped()
    obstructions = S.section_obstructions()
    sources = S.section_sources()
    discipline = ast_discipline_report()

    checks = []

    def add(cid, name, passed, detail):
        checks.append({"id": cid, "name": name,
                       "passed": bool(passed), "detail": detail})

    add("C01", "declared conventions, refined coordinates and caps",
        conventions["no_floats_no_rng_no_clock_no_sibling_import"]
        and conventions["startup_web_search_response_id"]
        and conventions["startup_fetch_response_id"]
        and set(conventions["coordinates"]).__contains__("R_circ")
        and set(conventions["coordinates"]).__contains__("R_tw"),
        "conventions block present with R_circ/R_tw/caps/startup web ids")
    add("C02", "coordinate census: Lambda <= R_tw <= R_circ <= rho",
        coordinates["all_ok"],
        "all units n<=10: order, twist formula, monomial R_circ=gcd(t,n), "
        "R_tw=0; difference counts recorded")
    add("C03", "s-window / AP-arc inverse certificates and R_circ=R_tw",
        s_window["all_ok"],
        "%d (s,n) rows s in {3,5,7}, n<=40, 0 failures; Rule-150 16 rows 0 "
        "failures" % s_window["row_count"])
    add("C04", "dilation functor: embedded pairs, Sigma^* scaling, spectra",
        dilation["all_ok"],
        "%d (n,d) dilation rows n<=60, %d general-s rows, %d spectra rows; "
        "Sigma^*_n = M*Sigma^*_d and equality iff d even"
        % (len(dilation["rows"]), len(dilation["general_s_rows"]),
           len(dilation["spectra_rows"])))
    add("C05", "intrinsic radius 1 classification and inverse radius",
        radius1["all_ok"],
        "n<=12: R_circ=1 = {1+S^m+S^-m}, R_tw=1 = translates; inverse radius "
        "floor((n-1)/3); no 1-1 pair for n>=6")
    add("C06", "exact minimum common-layout uncertainty table n<=24",
        uncertainty["all_ok"],
        "exact min over all non-monomial inverse pairs of Sigma^* for "
        "n=4..24; failures (gap 1) at n=%s"
        % uncertainty["failures"])
    add("C07", "communication-volume uncertainty and dilation equality rows",
        uncertainty["all_ok"] and uncertainty["violations"] == 0,
        "%d layout checks 0 violations of Omega_m(p)+Omega_m(q) >= "
        "n(2ceil(n/2)+2); %d dilation equality rows all attain ceil(n/2)"
        % (uncertainty["communication_volume_checks"],
           len(uncertainty["dilation_equality_rows"])))
    add("C08", "composition: non-subadditivity and positive Lambda bounds",
        composition["all_ok"],
        "%d Lambda support-product checks 0 failures; %d layout-wise checks "
        "0 violations; R_circ, R_tw, Lambda, sigma, Omega all have exact "
        "non-subadditivity witnesses"
        % (composition["positive_bound_checks"],
           composition["layoutwise_checks"]))
    add("C09", "repeated execution: Frobenius-power formula and tables",
        powers["all_ok"],
        "all-n formula R(P_n^{2^a}) checked on declared n list, a<=6; "
        "odd-n Q invariance; P_11^4 decimation collapse")
    add("C10", "range-capped coordinates and capped separation",
        range_capped["all_ok"],
        "16 Rule-150 rows: uncapped ties; capped R0=1 lower bounds separate "
        "(P exact, Q lower bound open attainment)")
    add("C11", "primary provenance and no-float/no-sibling discipline",
        len(sources) >= 4
        and any(s["id"] == "HSMR2019" for s in sources)
        and all(d["ok"] for d in discipline),
        "HSMR2019 Theorem 1 prior-art correction recorded; all owned sources "
        "free of float literals and forbidden/sibling imports")
    add("C12", "obstruction register and open questions",
        len(obstructions["register"]) >= 8
        and len(obstructions["open_questions"]) >= 5,
        "%d register items, %d open questions"
        % (len(obstructions["register"]),
           len(obstructions["open_questions"])))

    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "base_commit": BASE_COMMIT,
        "status": "proved"
                  if all(c["passed"] for c in checks) else "check-failures",
        "startup_web_search": {
            "response_ids": ["my0zfjuy5h6hbh"],
            "fetch_response_ids": ["my0zfpf0cs3dw8"],
        },
        "conventions": conventions,
        "coordinates": coordinates,
        "s_window": s_window,
        "dilation": dilation,
        "radius1": radius1,
        "uncertainty": uncertainty,
        "composition": composition,
        "powers": powers,
        "range_capped": range_capped,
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
        source_hashes["tests/test_round18_ca_intrinsic2.py"] = sha256_file(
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
        "command": "python3 -m experiments.round18_ca_intrinsic2.run_all",
        "test_command":
            "python3 -m pytest -q tests/test_round18_ca_intrinsic2.py",
        "results_file":
            "experiments/round18_ca_intrinsic2/data/results.json",
        "results_sha256": sha256_bytes(rb),
        "results_bytes": len(rb),
        "source_sha256": source_hashes,
        "claim_count": len(claim_ids),
        "claim_ids": claim_ids,
        "check_count": len(checks),
        "failed_checks": results["failed_checks"],
        "caps": S.CAPS,
        "theorem_index": {
            "R18CI2-01": "declarations, refined R_circ/R_tw coordinates, caps",
            "R18CI2-02": "coordinate census, Lambda <= R_tw <= R_circ <= rho, "
                         "monomial formulas",
            "R18CI2-03": "s-window / AP-arc inverse certificates and "
                         "R_circ=R_tw coincidence",
            "R18CI2-04": "dilation functor, embedded s-window pairs, "
                         "Sigma^* scaling, sampled matched spectra",
            "R18CI2-05": "intrinsic radius 1 classification and inverse radius",
            "R18CI2-06": "width uncertainty sharpness census and "
                         "communication-volume uncertainty",
            "R18CI2-07": "composition non-subadditivity and positive "
                         "support-product bounds",
            "R18CI2-08": "repeated execution: Frobenius-power formula",
            "R18CI2-09": "range-capped intrinsic coordinates and capped "
                         "separation",
            "R18CI2-10": "range-capped intrinsic coordinates and capped "
                         "separation",
            "R18CI2-11": "corrections/clarifications to committed R18CAA text",
            "R18CI2-12": "primary provenance and HSMR2019 Theorem 1 prior-art "
                         "correction",
            "R18CI2-13": "bounded exact certificates, caps, reproducibility",
            "R18CI2-14": "obstruction and open-problem register",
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
