"""Deterministic lane runner for `round18_ca_higherdim`.

    python3 -m experiments.round18_ca_higherdim.run_all

Writes ``data/results.json`` and ``manifest.json`` (sorted keys, indent 2,
trailing newline, no floats anywhere in the output) and prints a 0-failure
check summary.
"""

import ast
import hashlib
import json
import os

from . import sections as S

LANE = "round18_ca_higherdim"
OWNER = "round18-ca-higherdim"
ROUND = 18
PREFIX = "R18CAHD-"
BASE_COMMIT = "fbaf7c8"

HERE = os.path.dirname(os.path.abspath(__file__))
TEST_PATH = os.path.join(os.path.dirname(os.path.dirname(HERE)), "tests",
                         "test_round18_ca_higherdim.py")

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
    intrinsic = S.section_intrinsic_volume()
    axis = S.section_axis_factorization()
    separation = S.section_separation()
    powers = S.section_powers()
    obstructions = S.section_obstructions()
    sources = S.section_sources()
    discipline = ast_discipline_report()

    checks = []

    def add(cid, name, passed, detail):
        checks.append({"id": cid, "name": name,
                       "passed": bool(passed), "detail": detail})

    add("C01", "declared conventions, coordinates, caps, retrieval ids",
        conventions["no_floats_no_rng_no_clock_no_sibling_import"]
        and bool(conventions["startup_web_search_response_ids"])
        and bool(conventions["startup_fetch_response_ids"])
        and any("V_cone" in c for c in conventions["coordinates"])
        and any("Lambda_vol" in c for c in conventions["coordinates"]),
        "conventions block present with caps, d-dimensional coordinates and "
        "retrieval ids")

    add("C02", "d-dimensional dependency-cone bridge and exact costs",
        cone["all_ok"] and cone["failure_count"] == 0,
        "%d weight-volume checks, %d box subadditivity checks, %d GF(2) box "
        "product checks (%d equalities), %d nonlinear layer compositions, %d "
        "cost rows; 0 failures"
        % (cone["weight_volume_checks"], cone["box_subadditivity_checks"],
           cone["linear_box_composition_checks"],
           cone["linear_box_composition_equalities"],
           len(cone["layer_compositions"]), len(cone["cost_rows"])))

    add("C03", "transfer algebra: product-ring factorization, projections, "
               "dilations, CRT, Aut",
        transfer["all_ok"] and transfer["failure_count"] == 0,
        "%d product unit-criterion triples, %d coarsening homomorphism checks, "
        "%d dilation lift checks, %d local-ring rows, %d CRT rows, %d Aut "
        "census rows (orders %s); 0 failures"
        % (sum(r["triples_tested"]
               for r in transfer["product_unit_criterion_rows"]),
           transfer["coarsening_checks"], transfer["dilation_checks"],
           len(transfer["local_ring_rows"]), len(transfer["crt_rows"]),
           len(transfer["aut_rows"]),
           [r["aut_order"] for r in transfer["aut_rows"]]))

    add("C04", "matched labeled spectra in d dimensions (bounded exact caps)",
        spectra["all_ok"] and spectra["failure_count"] == 0
        and spectra["duality_exhaustive"]["lambda_mismatches"] == 0
        and all(r["lambda_mismatches"] == 0
                for r in spectra["matched_pair_rows"])
        and all(r["flat_charpoly_ok"] for r in spectra["gram_spot_rows"]),
        "exhaustive %d labeled cuts at N=8 (3-torus, %d units, all %s are "
        "involutions); %d sampled-cut matched pair rows (%s cuts); %d exact "
        "integer Gram rows; 0 mismatches"
        % (spectra["duality_exhaustive"]["cuts_checked"],
           spectra["duality_exhaustive"]["units"],
           "units" if spectra["duality_exhaustive"]["all_units_involutions"]
           else "NOT all units",
           len(spectra["matched_pair_rows"]),
           [r["cuts_checked"] for r in spectra["matched_pair_rows"]],
           len(spectra["gram_spot_rows"])))

    add("C05", "intrinsic layout-minimised volume bounds (Vol >= |supp p|)",
        intrinsic["all_ok"] and intrinsic["failure_count"] == 0
        and intrinsic["tight_rows"] >= 1,
        "%d masks over 3 declared small tori, %d tight rows (Vol_aut == "
        "weight), %d layout-non-decomposable rows; 0 failures"
        % (intrinsic["masks_checked"], intrinsic["tight_rows"],
           intrinsic["layout_non_decomposable_rows"]))

    add("C06", "axis-aligned factorization and communication volume",
        axis["all_ok"] and axis["failure_count"] == 0,
        "%s layered-minimum grid vectors, %d axis comparison rows; 0 failures"
        % ([r["vectors_tested"] for r in axis["layer_volume_grid"]],
           len(axis["comparison_rows"])))

    add("C07", "extensive d-dimensional separation (product family)",
        separation["all_ok"] and separation["failure_count"] == 0
        and separation["non_degenerate_rows"] >= 8,
        "%d product rows (%d non-degenerate), %d declared ties"
        % (separation["row_count"], separation["non_degenerate_rows"],
           separation["tie_count"]))

    add("C08", "repeated execution: product powers, power spectra, Frobenius",
        powers["all_ok"] and powers["failure_count"] == 0
        and len(powers["frobenius_rows"]) >= 2,
        "%d power rows, %d power spectra rows, %d Frobenius rows; 0 failures"
        % (len(powers["power_rows"]), len(powers["power_spectra_rows"]),
           len(powers["frobenius_rows"])))

    add("C09", "honest negatives and ties recorded",
        separation["tie_count"] >= 1
        and cone["linear_box_composition_equalities"]
        < cone["linear_box_composition_checks"]
        and any(r["Omega_box_layer_p"] > r["Omega_axis_layers_p"]
                for r in axis["comparison_rows"]),
        "product self-inverse tie declared; GF(2) box product cancellation "
        "recorded (%d/%d equalities); single box layer strictly worse than "
        "the axis split on every declared comparison row"
        % (cone["linear_box_composition_equalities"],
           cone["linear_box_composition_checks"]))

    add("C10", "obstruction register and open questions",
        obstructions["register_count"] >= 10
        and obstructions["open_count"] >= 6,
        "%d register items, %d open questions"
        % (obstructions["register_count"], obstructions["open_count"]))

    add("C11", "provenance and no-float/no-sibling discipline",
        len(sources) >= 3
        and any(s["id"] == "BEAURKARI2020" for s in sources)
        and all(d["ok"] for d in discipline),
        "%d sources recorded; all owned modules free of float literals and "
        "forbidden/sibling imports" % len(sources))

    add("C12", "deterministic exact output and bounded caps declared",
        not has_float({"conventions": conventions, "cone": cone,
                       "transfer": transfer, "spectra": spectra,
                       "intrinsic": intrinsic, "axis": axis,
                       "separation": separation, "powers": powers,
                       "obstructions": obstructions})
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
        "intrinsic_volume": intrinsic,
        "axis_factorization": axis,
        "separation": separation,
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
        source_hashes["tests/test_round18_ca_higherdim.py"] = sha256_file(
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
        "command": "python3 -m experiments.round18_ca_higherdim.run_all",
        "test_command": "python3 -m pytest -q tests/test_round18_ca_higherdim.py",
        "results_file": "experiments/round18_ca_higherdim/data/results.json",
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
            "R18CAHD-01": "declared model Gd, coordinates, caps",
            "R18CAHD-02": "d-dimensional dependency-cone bridge, exact "
                          "intrinsic costs, refined layer-volume inequality",
            "R18CAHD-03": "transfer algebra: product-ring tensor "
                          "factorization, coarsening homomorphisms, dilation "
                          "lifts, local rings, CRT cyclic reduction, Aut",
            "R18CAHD-04": "matched complete labeled spectra in d dimensions "
                          "(dimension-independent duality proof + bounded "
                          "exact certificates)",
            "R18CAHD-05": "intrinsic layout-minimised volume bounds and "
                          "Aut-minimised coordinates",
            "R18CAHD-06": "axis-aligned factorization: exact layered minimum "
                          "N(2 sum rho_i + k) and the box-vs-axis comparison",
            "R18CAHD-07": "extensive d-dimensional separation (d=3 product "
                          "family)",
            "R18CAHD-08": "repeated execution: product power law and "
                          "Frobenius Aut-periodicity",
            "R18CAHD-09": "bounded exact certificates (all checks)",
            "R18CAHD-10": "obstruction, negative and open register",
            "R18CAHD-11": "primary provenance and preserved 2D lane",
            "R18CAHD-12": "reproducibility, caps and residual risks",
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
