"""Deterministic lane runner for `round18_ca_2d`.

    python3 -m experiments.round18_ca_2d.run_all

Writes ``data/results.json`` and ``manifest.json`` (sorted keys, indent 2,
trailing newline, no floats anywhere in the output) and prints a 0-failure
check summary.
"""

import ast
import hashlib
import json
import os

from . import sections as S

LANE = "round18_ca_2d"
OWNER = "round18-ca-2d"
ROUND = 18
PREFIX = "R18CA2D-"
BASE_COMMIT = "4718877"

HERE = os.path.dirname(os.path.abspath(__file__))
TEST_PATH = os.path.join(os.path.dirname(os.path.dirname(HERE)), "tests",
                         "test_round18_ca_2d.py")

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
    cone = S.section_cone_bridge()
    transfer = S.section_transfer_algebra()
    spectra = S.section_matched_spectra()
    uncertainty = S.section_uncertainty()
    separation = S.section_separation()
    dichotomy = S.section_dichotomy()
    powers = S.section_powers()
    obstructions = S.section_obstructions()
    sources = S.section_sources()
    discipline = ast_discipline_report()

    checks = []

    def add(cid, name, passed, detail):
        checks.append({"id": cid, "name": name,
                       "passed": bool(passed), "detail": detail})

    add("C01", "declared conventions, coordinates, caps, startup web ids",
        conventions["no_floats_no_rng_no_clock_no_sibling_import"]
        and bool(conventions["startup_web_search_response_ids"])
        and bool(conventions["startup_fetch_response_ids"])
        and "rho_rows" in conventions["coordinates"][9]
        and "Lambda_vol" in " ".join(conventions["coordinates"]),
        "conventions block present with caps, coordinates and startup response "
        "ids")

    add("C02", "2D dependency-cone bridge, exact costs, weight-volume bound",
        cone["all_ok"] and cone["failure_count"] == 0,
        "%d weight-volume checks, %d unit-pair cone checks, %d light-mask cone "
        "checks, %d cost rows; 0 failures"
        % (cone["weight_volume_checks"], cone["cone_unit_pair_checks"],
           cone["cone_all_mask_pair_checks"], len(cone["cost_rows"])))

    add("C03", "transfer algebra: product, projection, dilation, Aut, CRT",
        transfer["all_ok"],
        "%d product unit-criterion rows, %d projected units, %d dilation rows, "
        "%d Aut rows, %d CRT rows; 0 failures"
        % (len(transfer["product_unit_criterion_rows"]),
           transfer["projection_census"]["units_checked"],
           len(transfer["dilation_rows"]), len(transfer["aut_rows"]),
           len(transfer["crt_rows"])))

    add("C04", "matched complete labeled spectra in 2D (duality + flat spectrum)",
        spectra["all_ok"],
        "exhaustive duality at N=8 on %d genuinely 2D units; %d sampled-cut "
        "rows; %d Gram/charpoly rows; 0 mismatches"
        % (len(spectra["duality_exhaustive_rows"]),
           len(spectra["matched_pair_sampled_cuts"]),
           len(spectra["gram_spot_rows"])))

    add("C05", "2D width uncertainty (fixed layout), sharpness, non-implication",
        uncertainty["all_ok"],
        "%d unit checks, %d sharp layout-fixed units, %d product sharpness "
        "rows; Aut-variant counterexamples recorded"
        % (uncertainty["unit_checks"], uncertainty["sharp_layout_fixed_units"],
           len(uncertainty["product_sharpness_rows"])))

    add("C06", "extensive 2D separation and layout-invariant coordinates",
        separation["all_ok"],
        "%d product rows, %d Aut-minimised rows; ties recorded (depth 1, "
        "spacetime volume N, peak memory 0)"
        % (len(separation["product_rows"]), len(separation["aut_min_rows"])))

    add("C07", "2D dimension dichotomy: 1D-reducible vs genuinely 2D",
        dichotomy["all_ok"],
        "%d lifted rows, %d diagonal Aut-equivalence rows, %d irreducibility "
        "rows, %d strength rows; 0 failures"
        % (len(dichotomy["lifted_rows"]), len(dichotomy["diagonal_rows"]),
           len(dichotomy["irreducibility_rows"]),
           len(dichotomy["strength_rows"])))

    add("C08", "repeated execution: product powers, power spectra, Frobenius",
        powers["all_ok"],
        "%d power rows, %d power spectra rows, %d Frobenius rows; 0 failures"
        % (len(powers["power_rows"]), len(powers["power_spectra_rows"]),
           len(powers["frobenius_rows"])))

    add("C09", "honest ties recorded (uncapped depth/volume/memory)",
        len(separation["ties"]) == 3
        and all(r["degenerate_self_inverse"]
                or r["Omega_ratio"] != [1, 1]
                for r in separation["product_rows"])
        and sum(1 for r in separation["product_rows"]
                if not r["degenerate_self_inverse"]) >= 10,
        "three ties declared; every non-degenerate product row has a strict "
        "Omega separation; (4,4) marked as the self-inverse degeneracy")

    add("C10", "obstruction register and open questions",
        obstructions["register_count"] >= 10
        and len(obstructions["open_questions"]) >= 6,
        "%d register items, %d open questions"
        % (obstructions["register_count"],
           len(obstructions["open_questions"])))

    add("C11", "primary provenance and no-float/no-sibling discipline",
        len(sources) >= 4
        and any(s["id"] == "HSMR2019" for s in sources)
        and any(s["id"] == "BEAURKARI2020" for s in sources)
        and all(d["ok"] for d in discipline),
        "%d sources recorded; all owned modules free of float literals and "
        "forbidden/sibling imports" % len(sources))

    add("C12", "deterministic exact output and bounded caps declared",
        not has_float({"conventions": conventions, "cone": cone,
                       "transfer": transfer, "spectra": spectra,
                       "uncertainty": uncertainty, "separation": separation,
                       "dichotomy": dichotomy, "powers": powers})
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
        "cone_bridge": cone,
        "transfer_algebra": transfer,
        "matched_spectra": spectra,
        "uncertainty": uncertainty,
        "separation": separation,
        "dichotomy": dichotomy,
        "powers": powers,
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
        source_hashes["tests/test_round18_ca_2d.py"] = sha256_file(TEST_PATH)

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
        "command": "python3 -m experiments.round18_ca_2d.run_all",
        "test_command": "python3 -m pytest -q tests/test_round18_ca_2d.py",
        "results_file": "experiments/round18_ca_2d/data/results.json",
        "results_sha256": sha256_bytes(rb),
        "results_bytes": len(rb),
        "source_sha256": source_hashes,
        "claim_count": len(claim_ids),
        "claim_ids": claim_ids,
        "check_count": len(checks),
        "failed_checks": results["failed_checks"],
        "caps": S.CAPS,
        "coordinates": conventions["coordinates"],
        "theorem_index": {
            "R18CA2D-01": "declared model G2, coordinates, caps",
            "R18CA2D-02": "2D dependency-cone bridge, exact intrinsic costs, "
                          "relabeling-robust weight bound",
            "R18CA2D-03": "transfer algebra: tensor product, projection, "
                          "dilation, Aut equivariance, CRT cyclic reduction",
            "R18CA2D-04": "matched complete labeled boundary spectra in 2D",
            "R18CA2D-05": "2D width uncertainty (fixed layout) and sharpness",
            "R18CA2D-06": "extensive 2D separation and layout-invariant "
                          "Aut-minimised coordinates",
            "R18CA2D-07": "2D dimension dichotomy: 1D-reducible vs genuinely "
                          "2-dimensional rules",
            "R18CA2D-08": "repeated execution: product power law and "
                          "Frobenius-power intrinsic periodicity",
            "R18CA2D-09": "bounded exact certificates (all checks)",
            "R18CA2D-10": "obstruction, negative and open register",
            "R18CA2D-11": "primary provenance",
            "R18CA2D-12": "reproducibility and caps",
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
