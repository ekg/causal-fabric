"""Deterministic runner for the Round-16 B4 `separations` lane.

Usage (from repo root):
    python3 -m experiments.round16_separations.run_all

Writes `data/results.json` (canonical sorted JSON, exact arithmetic only) and
`manifest.json` (SHA-256 of results and owned source files).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from . import core

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
RESULTS_FILE = LANE_DIR / "data" / "results.json"
MANIFEST_FILE = LANE_DIR / "manifest.json"

PROVENANCE_PATHS = [
    "ROUND16_BRIEF.md",
    "LANE_BOARD_ROUND16.md",
    "BRIEF.md",
    "sources/round16_findings.md",
    "experiments/round16_tensor_foundations/notes.md",
    "experiments/round16_euclidean_chart/notes.md",
    "experiments/round16_arithmetic_geom/notes.md",
    "experiments/geometry/notes.md",
]

OWNED_SOURCE_PATHS = [
    "experiments/round16_separations/__init__.py",
    "experiments/round16_separations/core.py",
    "experiments/round16_separations/run_all.py",
    "experiments/round16_separations/notes.md",
    "experiments/round16_separations/claims.tsv",
    "tests/test_round16_separations.py",
]

PARAMETERS = {
    "lane": "round16_separations",
    "owner": "round16-separations",
    "stage": "B",
    "round": 16,
    "exact_arithmetic": "int, fractions.Fraction, rational-distance planar exact geometry; no floating point, no randomness, no wall clock",
    "caps": {
        "exact_cut_matrix_n_max": 6,
        "w_family_rank_d_max": 8,
        "w_family_threshold_d_max": 64,
        "w_family_gram_d_max": 6,
        "w_family_power_samples": [[2, 2], [2, 3], [3, 2], [4, 2]],
        "normal_form_count_grid_e_g_max": 3,
        "tripod_family_t_max": 16,
    },
    "note": "bounded exact computation supports proofs only; it never proves an asymptotic or all-n statement",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def provenance_hashes(paths: List[str]) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for rel in paths:
        p = ROOT / rel
        if p.exists():
            out[rel] = sha256_file(p)
    return out


def owned_source_hashes() -> Dict[str, str]:
    out: Dict[str, str] = {}
    for rel in OWNED_SOURCE_PATHS:
        p = ROOT / rel
        out[rel] = sha256_file(p) if p.exists() else ""
    return out


def build_checks(results: Dict[str, Any]) -> List[Dict[str, Any]]:
    checks: List[Dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    ck = results["cut_kernel"]
    add("cut_kernel_n3", ck["rows"][0]["cut_matrix_rank"] == 3 and ck["rows"][0]["kernel_dim"] == 1
        and ck["rows"][0]["triple_relation_span_dim"] == 1,
        "n=3 rank 3, kernel 1 triple-generated")
    add("cut_kernel_n4", ck["rows"][1]["cut_matrix_rank"] == 7 and ck["rows"][1]["kernel_dim"] == 4
        and ck["rows"][1]["triple_relation_span_dim"] == 4,
        "n=4 rank 7, kernel 4 all triple-generated")
    add("cut_kernel_n5", ck["rows"][2]["cut_matrix_rank"] == 15 and ck["rows"][2]["kernel_dim"] == 11
        and ck["rows"][2]["triple_relation_span_dim"] == 10
        and ck["rows"][2]["extra_kernel_dim"] == 1,
        "n=5 rank 15, kernel 11, 1 extra relation")
    add("cut_kernel_n6", ck["rows"][3]["cut_matrix_rank"] == 31 and ck["rows"][3]["kernel_dim"] == 26
        and ck["rows"][3]["extra_kernel_dim"] == 6,
        "n=6 rank 31, kernel 26, 6 extra relations")
    ew = ck["extra_witnesses"]
    w5 = ew["n5"]
    w6 = ew["n6"]
    add("n5_extra_witness_cuts", w5.get("all_cut_counts_equal", False),
        "n=5 positive/negative supports have identical all-15 cut counts")
    add("n5_extra_witness_W", w5.get("W_orthogonal", False),
        "exact W dot v = 0 on rectangle+center 5-point set")
    add("n6_extra_witness_cuts", w6.get("all_cut_counts_equal", False),
        "n=6 positive/negative supports have identical all-31 cut counts")
    add("n6_extra_witness_W", w6.get("W_orthogonal", False),
        "exact W dot v = 0 on 6 collinear sites")

    cs = results["cut_span_collapse"]
    add("cut_span_consistent", cs["all_consistent"], "M^T a = W solvable on all certified configs")
    add("cut_span_residual_zero", cs["all_residual_zero"], "exact residual zero on all certified configs")
    add("cut_span_profile_prices", cs["all_profile_prices_match"],
        f"{cs['total_profile_price_checks']} products, 0 mismatches")
    rect = next(c for c in cs["configs"] if c["name"] == "rectangle_3x4")
    sep = rect["separable_support_solution"]
    add("rectangle_separable_support", sep["matches_mean_width"] and sep["nonnegative"]
        and sep["zero_cuts"] == [[0, 2]],
        "nonnegative separable-support solution zero on alternating pair cut")
    coll = next(c for c in cs["configs"] if c["name"] == "collinear_6")
    ug = coll["unit_gap_prefix_solution"]
    add("collinear_unit_gap_prefix", ug["matches_mean_width"] and ug["nonnegative"],
        "exact unit-gap prefix decomposition for collinear 6")

    wf = results["w_family_separation"]
    add("w_family_ranks", wf["all_rank_profiles_equal_d"],
        "all 3 party-cut flattening ranks equal d for d=2..8")
    add("w_family_upper_bound_certificate_threshold",
        wf["upper_bound_certificate_inequality_first_d"] == 25
        and wf["strict_inequality_first_d"] == 25
        and wf["strict_inequality_none_below_25"] and wf["strict_inequality_all_25_to_max"]
        and wf["separation_certificate"] == "ordinary_sum_upper_bound"
        and wf["certified_d_range"] == "d>=25",
        "upper-bound-certificate inequality d^3 > 27(d-1)^2 first true at d=25 (exact scan 2..64); certified separation range d>=25")
    add("w_family_actual_price_threshold_open",
        wf["actual_price_threshold_status"] == "open"
        and "d=3" in wf["actual_price_threshold_open_range"],
        "actual tensor-price separation threshold remains open for 2<=d<=24 including d=3")
    add("w_family_entropy_spectra_correction",
        wf["entropy_spectra_correction"]["factorization_checked_d_2_to_max"]
        and wf["entropy_spectra_correction"]["H_Y_strictly_gt_H_U_for_d_ge_2_except_d3"]
        and wf["entropy_spectra_correction"]["d2_witness"]["exact_inequality"] == "4*2^3 = 32 > 27 = 27*1^2 (27 < 32)",
        "H(Y_d)>H(U_d) for all d>=2 except equality at d=3; U_2=(1/3,2/3) entropy log2 3-2/3 < 1 = H(Y_2)")
    add("w_family_monotonicity", wf["proof_monotonicity"]["g25"] == 73
        and wf["proof_monotonicity"]["g_diff_at_25"] == 628,
        "g(25)=73 and g(d+1)-g(d)>0 for d >= 17")
    add("w_family_powers", all(r["equal_d_power_t"] for r in wf["power_rows"]),
        "ranks d^t equal for sampled powers")
    add("w_family_d25_powers", all(r["integer_ratio_gt_1"] for r in wf["d25_power_inequalities"]),
        "exact integer ratio > 1 for d=25, t=1..3")
    add("w_family_gram_formula", all(r["w_gram_matches_d_minus_1_then_twos"] for r in wf["gram_rows"]),
        "U_d party Gram diag(d-1,2,...,2); diag_d identity")

    nf = results["normal_form_tripod"]
    add("normal_form_gram_formula", nf["all_gram_formulas_ok"],
        "Gram = 2^{nonincident} I and flat normalized spectra on sampled counts")
    add("null_direction_algebra", nf["null_s_mismatches"] == 0
        and nf["null_euclidean_mismatches"] == 0 and nf["null_tripod_delta_mismatches"] == 0,
        f"{nf['null_direction_cases']} cases, zero mismatches")
    npair = results["null_pair_tensors"]
    add("null_pair_tensor_spectra", npair["all_spectra_equal_flat"],
        "Rule90 vs Rule102 at t=1,2 have equal flat spectra/ranks")
    tf = results["tripod_family_table"]
    add("tripod_family_table", tf["all_rank_profiles_equal"] and tf["all_euclidean_prices_equal"]
        and tf["all_tripod_gaps_2t_over_3"],
        "t=1..16 ranks/Euclidean equal, tripod gap 2t/3")
    cdet = results["cut_determined_price"]
    add("cut_determined_characterization", cdet["mismatches"] == 0,
        "linear normal-form price cut-determined iff c=3p/2")

    al = results["algorithm"]
    add("algorithm_grid", al["binary_grid_all_match"],
        f"{al['binary_grid_products_checked']} binary products match direct price")
    add("algorithm_decision_pair_triple", al["pair_vs_triple_decision"]["agree"]
        and al["pair_vs_triple_decision"]["sign"] == -1,
        "exact pair-vs-triple separator decision agrees and has sign -1")
    add("algorithm_identical", al["identical_product_difference"]["equal"],
        "identical products have zero difference")

    return checks


def build_results() -> Dict[str, Any]:
    results: Dict[str, Any] = {
        "lane": "round16_separations",
        "owner": "round16-separations",
        "stage": "B",
        "round": 16,
        "evidence_conventions": {
            "exact_arithmetic": "integers, fractions.Fraction, exact rational-distance planar geometry",
            "no_floating_point": True,
            "source_conditionality": "Euclidean Theorem 1.1/5.3 and ordinary-sum bound are cited Stage-A source results; W_d separation is conditional on them. Tripod contact D(1,1,1)=8/3 is an unverified preprint claim and all tripod separation statements are conditional on it; omega_F is symbolic.",
            "d25_correction": "d^3>27(d-1)^2 is only the sufficient ordinary-sum wire-upper-bound certificate inequality (first integer d=25, certified separation for all d>=25); the actual tensor-price separation threshold is open for 2<=d<=24, including d=3. The exact entropy/spectra direction is corrected: H(Y_d)>H(U_d) for every d>=2 except equality at d=3, with d=2 U_2=(1/3,2/3) entropy log2 3-2/3 < 1 = H(Y_2).",
            "bounded_computation": "finite exact checks support, never replace, proofs; caps are declared in parameters",
        },
        "baseline_definitions": core.baseline_definitions(),
        "cut_kernel": core.cut_kernel_checks(),
        "cut_span_collapse": core.cut_span_checks(),
        "w_family_separation": core.w_family_checks(),
        "normal_form_tripod": core.normal_form_checks(),
        "null_pair_tensors": core.null_pair_tensor_checks(),
        "tripod_family_table": core.tripod_family_table(16),
        "cut_determined_price": core.cut_determined_price_checks(),
        "algorithm": core.algorithm_checks(),
        "parameters": PARAMETERS,
        "provenance_sha256": provenance_hashes(PROVENANCE_PATHS),
    }
    checks = build_checks(results)
    results["checks"] = checks
    results["check_count"] = len(checks)
    results["check_failures"] = sum(1 for c in checks if not c["passed"])
    return results


def serialize_results(results: Dict[str, Any]) -> str:
    return json.dumps(results, sort_keys=True, indent=2, ensure_ascii=True) + "\n"


def write_results() -> Dict[str, Any]:
    results = build_results()
    text = serialize_results(results)
    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_FILE.write_text(text, encoding="utf-8")
    return results


def count_claims() -> int:
    claims = LANE_DIR / "claims.tsv"
    if not claims.exists():
        return 0
    lines = [ln for ln in claims.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return max(0, len(lines) - 1)


def write_manifest(results: Dict[str, Any]) -> Dict[str, Any]:
    raw = RESULTS_FILE.read_bytes()
    manifest = {
        "lane": "round16_separations",
        "owner": "round16-separations",
        "stage": "B",
        "round": 16,
        "command": "python3 -m experiments.round16_separations.run_all",
        "test_command": "python3 -m pytest -q tests/test_round16_separations.py",
        "results_file": "data/results.json",
        "results_sha256": sha256_bytes(raw),
        "results_bytes": len(raw),
        "check_count": int(results["check_count"]),
        "check_failures": int(results["check_failures"]),
        "claim_count": count_claims(),
        "claim_file": "claims.tsv",
        "parameters": PARAMETERS,
        "source_sha256": owned_source_hashes(),
        "evidence_type": "exact integer/Fraction/rational planar geometry; no floating point, no randomness, no wall clock",
    }
    MANIFEST_FILE.write_text(
        json.dumps(manifest, sort_keys=True, indent=1, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
    results = write_results()
    manifest = write_manifest(results)
    print(json.dumps({
        "results_file": "experiments/round16_separations/data/results.json",
        "results_sha256": manifest["results_sha256"],
        "results_bytes": manifest["results_bytes"],
        "check_count": manifest["check_count"],
        "check_failures": manifest["check_failures"],
        "claim_count": manifest["claim_count"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
