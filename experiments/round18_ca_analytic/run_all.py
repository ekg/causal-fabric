"""Deterministic lane runner for `round18_ca_analytic`.

    python3 -m experiments.round18_ca_analytic.run_all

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

LANE = "round18_ca_analytic"
OWNER = "round18-ca-analytic"
ROUND = 18
PREFIX = "R18CAA-"
BASE_COMMIT = "30b6ffb"

HERE = os.path.dirname(os.path.abspath(__file__))
TEST_PATH = os.path.join(os.path.dirname(os.path.dirname(HERE)), "tests",
                         "test_round18_ca_analytic.py")

OWNED_FILES = ["__init__.py", "core.py", "sections.py", "run_all.py",
               "notes.md", "claims.tsv", "data/results.json", "manifest.json"]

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
    s_window = S.section_s_window()
    classification = S.section_classification()
    spectra = S.section_spectra()
    separation = S.section_separation()
    census = S.section_census()
    subadd = S.section_subadditivity()
    powers = S.section_powers()
    transducer = S.section_transducer()
    obstructions = S.section_obstructions()
    sources = S.section_sources()
    layout_witness = S.section_intrinsic_layout_witness()
    discipline = ast_discipline_report()

    checks = []

    def add(cid, name, passed, detail):
        checks.append({"id": cid, "name": name,
                       "passed": bool(passed), "detail": detail})

    add("C01", "declared conventions, relabeling groups and caps",
        conventions["no_floats_no_rng_no_clock_no_sibling_import"]
        and set(conventions["relabeling_groups"]) == {"D_n", "Aff_n", "S_n"},
        "conventions block present with three relabeling groups and caps")
    add("C02", "s-window inverse theorem certificates (R18CAA-02)",
        s_window["all_ok"],
        "%d (s,n) rows, 0 failures; %d Rule-150 intrinsic-radius rows"
        % (s_window["row_count"],
           len(s_window["rule150_intrinsic_radius_rows"])))
    add("C03", "intrinsic radius 0/1 classification (R18CAA-03)",
        classification["all_ok"],
        "exhaustive n<=12: R^*=0 iff monomial; R^*=1 iff Rule-150 orbit")
    add("C04", "matched labeled spectra certificates (R18CAA-04)",
        spectra["all_ok"],
        "exhaustive lambda equality n=5,7,8; sampled small-side cuts; "
        "exact Gram/charpoly spots; non-symmetric units fail labeled equality")
    add("C05", "intrinsic separation rows and degeneracies (R18CAA-05)",
        separation["all_rows_separate"] and separation["no_separation_at_n5"],
        "all rows with n>=7 separate intrinsically; n=5 ties; n=4 degenerate")
    add("C06", "layout-wise uncertainty and relabeling-robust bound (R18CAA-06)",
        census["all_ok"] and all(
            r["joint_range_star_equals_ceil_n_over_2"]
            for r in separation["rows"]),
        "%d (unit, layout) uncertainty checks, 0 violations; Lambda and "
        "sigma^*=ell^*-1 certificates 0 failures; joint intrinsic range "
        "Sigma^* equals ceil(n/2) exactly on every separation row"
        % census["uncertainty"]["checks"])
    add("C07", "composition: layout-wise subadditivity, intrinsic failure",
        subadd["all_ok"],
        "%d layout-wise checks 0 violations; %d intrinsic violations over full "
        "pairs n<=9 plus 4 explicit witnesses"
        % (subadd["layoutwise_checks"],
           subadd["intrinsic_subadditivity_violations"]))
    add("C08", "repeated execution powers (R18CAA-08)",
        powers["all_ok"] and powers["collapse_witness"]["is_decimation_of_P"],
        "matched at each power; P_11^4 is a decimation of P_11 "
        "(R^* collapse 4 -> 1)")
    add("C09", "streaming transducer memory certificates (R18CAA-09)",
        transducer["all_ok"],
        "exact window classes = 2^span for linear rules; sliding-window word "
        "checks 0 mismatches; nonlinear ECA rules 1/127/128/254 give 3 classes")
    add("C10", "intrinsic layout witness and no-float discipline",
        layout_witness["all_ok"] and all(d["ok"] for d in discipline),
        "Aff_n witness attains R^* for every listed n; owned sources contain "
        "no float literals and no forbidden/sibling imports")

    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "base_commit": BASE_COMMIT,
        "status": "proved"
                  if all(c["passed"] for c in checks) else "check-failures",
        "startup_web_search": {
            "response_ids": ["my0y8c7jf83miw"],
            "fetch_response_ids": ["my0y8h1zl3phgp"],
        },
        "conventions": conventions,
        "s_window_theorem": s_window,
        "classification": classification,
        "spectra": spectra,
        "intrinsic_separation": separation,
        "census": census,
        "composition": subadd,
        "powers": powers,
        "transducer": transducer,
        "intrinsic_layout_witness": layout_witness,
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

    # manifest: hashes of every owned source + the test file (if present)
    source_hashes = {}
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py",
                 "notes.md", "claims.tsv"):
        path = os.path.join(HERE, name)
        if os.path.exists(path):
            source_hashes[name] = sha256_file(path)
    if os.path.exists(TEST_PATH):
        source_hashes["tests/test_round18_ca_analytic.py"] = sha256_file(TEST_PATH)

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
        "command": "python3 -m experiments.round18_ca_analytic.run_all",
        "test_command": "python3 -m pytest -q tests/test_round18_ca_analytic.py",
        "results_file": "experiments/round18_ca_analytic/data/results.json",
        "results_sha256": sha256_bytes(rb),
        "results_bytes": len(rb),
        "source_sha256": source_hashes,
        "claim_count": len(claim_ids),
        "claim_ids": claim_ids,
        "check_count": len(checks),
        "failed_checks": results["failed_checks"],
        "caps": S.CAPS,
        "theorem_index": {
            "R18CAA-01": "declared model, relabeling groups, intrinsic "
                         "coordinates, bridges, degeneracies",
            "R18CAA-02": "s-window inverse theorem (all n, odd s)",
            "R18CAA-03": "intrinsic radius 0/1 classification",
            "R18CAA-04": "matched labeled spectra for symmetric units "
                         "(duality + flat spectrum)",
            "R18CAA-05": "relabeling-robust bound Lambda and intrinsic cost "
                         "coordinates; extensive separation",
            "R18CAA-06": "layout-wise inverse-pair width uncertainty (sharp)",
            "R18CAA-07": "composition: layout-wise subadditivity, intrinsic "
                         "non-subadditivity",
            "R18CAA-08": "repeated execution / powers",
            "R18CAA-09": "intrinsic streaming memory sigma^* = ell^*-1",
            "R18CAA-10": "obstruction and open-problem register",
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
