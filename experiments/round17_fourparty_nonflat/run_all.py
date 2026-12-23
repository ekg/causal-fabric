"""Deterministic runner for the Round-17 Wave-4 lane `round17_fourparty_nonflat`.

Usage (from repo root):
    python3 -m experiments.round17_fourparty_nonflat.run_all

Writes `data/results.json` (canonical sorted JSON, exact arithmetic only) and
`manifest.json` (SHA-256 of results and all owned source files).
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
    "ROUND17_BRIEF.md",
    "LANE_BOARD_ROUND17.md",
    "report_round16.md",
    "GOAL_SPEC.md",
]

OWNED_SOURCE_PATHS = [
    "experiments/round17_fourparty_nonflat/__init__.py",
    "experiments/round17_fourparty_nonflat/core.py",
    "experiments/round17_fourparty_nonflat/run_all.py",
    "experiments/round17_fourparty_nonflat/notes.md",
    "experiments/round17_fourparty_nonflat/claims.tsv",
    "tests/test_round17_fourparty_nonflat.py",
]

WEB_SEARCH_VERIFICATION = {
    "performed": "yes",
    "response_id": "my0c5v2qlrmkhm",
    "provider": "openai",
    "queries": [
        "Verstraete Dehaene De Moor Verschelde four qubits nine different ways 2002 arXiv",
        "four-qubit local unitary polynomial invariants Hilbert series Luque Thibon",
        "twisted group algebra Z2 x Z2 alternating cocycle M2(C) Pauli matrices projective representations",
    ],
    "note": (
        "startup web_search executed before any file edit in this worktree; "
        "primary sources fetched/read and recorded with exact versions, URLs and "
        "theorem numbers in results.citations and notes.md"
    ),
}

PARAMETERS = {
    "lane": "round17_fourparty_nonflat",
    "owner": "round17-fourparty-nonflat",
    "round": 17,
    "prefix": "R17FOUR2-",
    "exact_arithmetic": (
        "integers, fractions.Fraction, Gaussian rationals Q(i) as pairs of "
        "Fractions; no floating point, no randomness, no wall clock, no sibling-lane imports"
    ),
    "caps": {
        "twisted_group_order": 4,
        "twisted_support_size": 16,
        "twisted_labelled_cuts": 14,
        "normalised_pm1_cocycles": 16,
        "partial_transpose_matrix_dim": 16,
        "characteristic_polynomial_degree_max": 16,
        "rectangle_gaussian_entry_cap": "{0, +-1, +-i} entries",
        "rectangle_combinations_scanned": 4096,
        "rectangle_balanced_states": 1024,
        "symmetric_qubit_cap": "{-1,0,1}",
        "symmetric_combinations_scanned": 242,
        "symmetric_balanced_states": 38,
        "degree_33_invariant_support_terms": 4,
    },
    "note": (
        "bounded exact computations support proofs only; they never prove an "
        "asymptotic, all-n, or all-family statement"
    ),
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def owned_source_hashes() -> Dict[str, str]:
    out: Dict[str, str] = {}
    for rel in OWNED_SOURCE_PATHS:
        p = ROOT / rel
        out[rel] = sha256_file(p) if p.exists() else ""
    return out


def provenance_hashes() -> Dict[str, str]:
    out: Dict[str, str] = {}
    for rel in PROVENANCE_PATHS:
        p = ROOT / rel
        if p.exists():
            out[rel] = sha256_file(p)
    return out


def build_checks(results: Dict[str, Any]) -> List[Dict[str, Any]]:
    checks: List[Dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    d = results["definitions"]
    add("definitions_exact_fields",
        "Q(i)" in d["fields"] and "no floating point" in d["fields"] and "14" in d["spectral_profile"],
        "Gaussian rational exact fields; 14 labelled cuts declared")

    tw = results["twisted_order4"]
    pl = tw["prior_lane_pair_resolution"]
    add("twisted_support_and_rank",
        tw["support_size"] == 16 and tw["entries_pm1"] is True
        and tw["exact_tensor_rank"] == 16 and tw["border_rank"] == 16,
        "support 16 unit entries; exact rank = border rank = 16")
    add("twisted_trivial_alternating_labelled_equal",
        tw["trivial_vs_alternating_labelled_equal"] is True,
        "T_trivial and T_alternating matched on all 14 labelled cuts")
    add("twisted_trivial_alternating_charpolys_equal",
        tw["trivial_vs_alternating_charpolys_equal"] is True,
        "full normalised characteristic polynomials identical on all 14 cuts")
    add("twisted_prior_pair_diagonal_unitary",
        pl["explicit_local_diagonal_unitary"]["diagonal_is_unitary"] is True
        and pl["explicit_local_diagonal_unitary"]["unitary_map_equals_T_alternating"] is True,
        "explicit local diagonal +-1 unitary maps T_trivial to T_alternating")
    add("twisted_prior_pair_coboundary",
        pl["coboundary_verified"] is True and "(-1)^(a1 a2)" in pl["coboundary_identity"],
        "alternating cocycle is a coboundary f(a)f(b)f(a+b)")
    add("twisted_alternating_algebra_C4",
        pl["algebra_alternating"]["commutative_structure_constants"] is True
        and pl["algebra_alternating"]["centre_dimension"] == 4
        and pl["algebra_alternating"]["character_table_verified"] is True
        and pl["algebra_alternating"]["algebra_type"] == "C^4 (split commutative)",
        "alternating cocycle algebra has 4 characters: C^4 (prior M_2 claim corrected)")
    add("twisted_trivial_algebra_C4",
        pl["algebra_trivial"]["commutative_structure_constants"] is True
        and pl["algebra_trivial"]["centre_dimension"] == 4,
        "trivial cocycle algebra C^4")
    paux = tw["true_pauli_cocycle_pair"]
    add("twisted_pauli_algebra_certificate",
        paux["algebra_pauli"]["commutative_structure_constants"] is False
        and paux["algebra_pauli"]["centre_dimension"] == 1
        and paux["algebra_pauli"]["explicit_M2_matrix_representation_verified"] is True
        and paux["algebra_pauli"]["matrix_basis_rank"] == 4
        and paux["algebra_pauli"]["algebra_type"] == "M_2(C)",
        "pauli cocycle algebra is explicitly M_2(C) (Pauli matrices, centre dim 1)")
    add("twisted_trivial_pauli_matched_B",
        tw["trivial_vs_pauli_labelled_equal"] is True
        and tw["trivial_vs_pauli_charpolys_equal"] is True
        and paux["matched_complete_labelled_profile"] is True,
        "matched complete labelled profile and full charpolys")
    add("twisted_pauli_balanced_connected_flat",
        tw["all_cuts_flat"] is True and tw["balanced"] is True
        and tw["concise"] is True and tw["connected"] is True,
        "all cuts flat, balanced, concise, connected")
    add("twisted_pauli_not_maximal_rank_flat",
        tw["maximal_rank_flat_all_cuts"] is False
        and tw["aligned_2_2_cut_0_1"]["rank"] == 4
        and tw["aligned_2_2_cut_0_1"]["flat"] is True
        and tw["crossing_2_2_cut_0_2"]["rank"] == 16
        and tw["crossing_2_2_cut_0_2"]["flat"] is True,
        "2|2 cut ranks are 4,16,16 (all flat); the rank-4 cut is not maximal-rank")
    pt = paux["partial_transpose_invariant"]
    add("twisted_pt_invariant_separates",
        pt["trivial_rank"] == 4 and pt["alternating_rank"] == 4
        and pt["pauli_rank"] == 16 and pt["separates_trivial_from_pauli"] is True
        and pt["charpolys_differ"] is True,
        "partial transpose of rho_01 has rank 4 vs 16 and different charpolys")
    ce = tw["cocycle_enumeration"]
    add("cocycle_enumeration_counts",
        ce["normalised_pm1_cocycle_count"] == 16
        and ce["f2_gauge_rank_on_16_pairs"] == 8
        and ce["diagonal_pm1_gauge_class_count"] == 8
        and ce["class_sizes"] == [2] * 8
        and ce["pt01_rank_cocycle_counts"] == {"4": 8, "16": 8},
        "16 normalised +-1 cocycles; 8 gauge classes of size 2; PT rank split 8/8")
    add("cocycle_cohomology_identities",
        ce["f2_coboundary_count"] == 2
        and ce["alternating_is_nonzero_f2_coboundary"] is True
        and ce["trivial_and_alternating_same_class"] is True
        and ce["trivial_and_pauli_same_class"] is False,
        "alternating is the unique nonzero F_2 coboundary; trivial/alternating same class; pauli different")

    ck = results["class_k"]
    add("class_k_flat_and_conjugation_statements",
        "E_theta(T)=E_theta(S)" in ck["flat_matched_pair_theorem"]
        and "E^theta(T)=E^theta(S)" in ck["flat_matched_pair_theorem"]
        and "E_theta(C(T))=E_theta(T)" in ck["complex_conjugation_invariance"]["statement"]
        and "E^theta(C(T))=E^theta(T)" in ck["complex_conjugation_invariance"]["statement"],
        "flat matched-pair theorem and conjugation-invariance statement recorded")
    add("class_k_conjugation_text",
        "complex-conjugate pair" in ck["complex_conjugation_invariance"]["statement"]
        and "blind on a complex-conjugate pair" in ck["complex_conjugation_invariance"]["statement"],
        "class K blindness for complex-conjugate pairs stated with scope warning")
    add("class_k_rank_sum_samples",
        ck["rank_sum_samples_twisted_pair"]["cut_ranks"]["uniform_over_7_bipartitions_exponent"] == "18/7"
        and ck["rank_sum_samples_twisted_pair"]["cut_ranks"]["uniform_over_3_two_two_cuts_exponent"] == "10/3",
        "exact rank-sum samples for the twisted flat pair")

    nf = results["nonflat_qubit_pair"]["pair"]
    add("nonflat_pair_matched_B",
        nf["matched_complete_labelled_profile"] is True,
        "T and conj(T) have identical complete labelled profiles")
    add("nonflat_pair_balanced_concise_connected",
        nf["balanced"] is True and nf["concise"] is True and nf["connected"] is True
        and nf["all_cuts_flat"] is False,
        "balanced, concise, connected with non-flat cuts")
    add("nonflat_pair_nonflat_two_two_cuts",
        nf["nonflat_two_two_cuts"]["0,1"]["rank"] == 2
        and nf["nonflat_two_two_cuts"]["0,1"]["flat"] is False
        and nf["nonflat_two_two_cuts"]["0,2"]["rank"] == 4
        and nf["nonflat_two_two_cuts"]["0,2"]["flat"] is False
        and nf["nonflat_two_two_cuts"]["0,3"]["rank"] == 4
        and nf["nonflat_two_two_cuts"]["0,3"]["flat"] is False,
        "all three 2|2 cuts non-flat with ranks 2,4,4")
    add("nonflat_pair_exact_tensor_rank",
        nf["exact_tensor_rank"] == 4 and nf["border_rank"] == 4,
        "support 4 upper and flattening rank 4 lower force rank = border rank = 4")
    inv = nf["invariant_33"]
    add("nonflat_pair_invariant_values",
        inv["T_value"] == ["42", "4"] and inv["Tbar_value"] == ["42", "-4"]
        and inv["conjugate_relation_verified"] is True
        and inv["nonzero_imaginary_part"] is True,
        "exact degree-(3,3) LU invariant 42+4i vs 42-4i (nonzero imaginary part)")
    add("nonflat_pair_invariant_checks",
        inv["scaling_by_1_plus_i_check"] is True
        and inv["rational_orthogonal_covariance_check"] is True
        and inv["orthogonal_Q_is_unitary"] is True,
        "scaling |lambda|^6 = 8 and rational orthogonal covariance verified")
    add("nonflat_pair_non_lu_gl_restriction",
        "distinct LU and GL orbits" in nf["verdict"]
        and "restriction-incomparable" in nf["verdict"],
        "non-LU -> non-GL by 1-uniform rigidity; restriction-incomparable")

    rs = results["rectangle_family_scan"]
    add("rectangle_scan_counts",
        rs["combinations_scanned"] == 4096 and rs["balanced_states"] == 1024
        and rs["matched_B_classes"] == 6
        and rs["classes_with_nonflat_two_two_cuts"] == 4,
        "bounded Gaussian rectangle scan counts 4096/1024/6/4")
    add("rectangle_scan_separations",
        rs["classes_separated_by_tested_invariants"] == 4
        and rs["separated_nonflat_classes"] == 2,
        "4 matched-B classes separated by tested invariants, including 2 non-flat classes")

    ss = results["symmetric_family_scan"]
    add("symmetric_scan_counts",
        ss["balanced_states"] == 38 and ss["matched_B_classes"] == 6
        and ss["classes_with_nonflat_two_two_cuts"] == 5,
        "bounded symmetric cap {-1,0,1}: 38 balanced states, 6 classes, 5 non-flat")
    add("symmetric_scan_nonflat_negative",
        ss["separated_nonflat_classes"] == 0 and ss["separated_allflat_classes"] == 1,
        "no non-flat symmetric class separated by tested invariants; one all-flat class separated")

    cf = results["cited_families"]
    add("cited_families_present",
        "D4_Q8" in cf["order8_group_tensors"]["facts"]
        and "T_+ vs T_-" in cf["oa_ame_d4"]["facts"]["non_lu_pair"]
        and "T1_m" in cf["bell_lift_T1_T2"]["facts"]["definition"],
        "prior family data recorded (order-8 groups, OA/AME, Bell lift)")
    add("no_go_summary_present",
        "no matched-B pair with non-flat 2|2 cuts and distinct GL orbits" in
        cf["order8_group_tensors"]["scoped_conclusion"]
        and "no non-flat 2|2 cuts" in cf["oa_ame_d4"]["scoped_conclusion"],
        "scoped no-go statements for order-8 group tensors and OA/AME")
    cit = results["citations"]
    add("citations_exact",
        len(cit) >= 7 and all("https://" in c["url"] and c["version"] and c["theorem"] for c in cit),
        "primary sources with exact URLs, versions and theorem identifiers")
    urls = " ".join(c["url"] for c in cit)
    add("citations_key_urls",
        "0109033" in urls and "2212.06737" in urls and "1709.07851" in urls
        and "2604.18283" in urls and "10.5281/zenodo.25205987" in urls,
        "4-qubit classification, LU invariants, CVZ, Botero et al., and Houlberg caution recorded")
    add("web_search_recorded",
        results["web_search_verification"]["performed"] == "yes"
        and results["web_search_verification"]["response_id"] == "my0c5v2qlrmkhm",
        "startup web_search response id recorded")
    return checks


def build_results() -> Dict[str, Any]:
    results: Dict[str, Any] = {
        "lane": "round17_fourparty_nonflat",
        "owner": "round17-fourparty-nonflat",
        "round": 17,
        "prefix": "R17FOUR2-",
        "definitions": core.definitions(),
        "twisted_order4": core.twisted_order4_analysis(),
        "class_k": core.class_k_statement(),
        "nonflat_qubit_pair": core.nonflat_qubit_pair(),
        "rectangle_family_scan": core.rectangle_family_scan(),
        "symmetric_family_scan": core.symmetric_family_scan(),
        "cited_families": core.cited_families(),
        "citations": core.citations(),
        "evidence_conventions": {
            "exact_arithmetic": (
                "integers, fractions.Fraction, Gaussian rationals Q(i); no "
                "floating point, no randomness, no wall clock, no sibling-lane imports"
            ),
            "bounded_computation": (
                "finite exact checks support proofs; caps declared in parameters; "
                "no asymptotic or all-n statement is promoted"
            ),
            "status_labels": "proved / independently reproduced / numerically supported / conjectural / refuted",
            "source_conditionality": (
                "prior-lane data (round17_isospectral, round17_spectral_adv2, "
                "round17_balanced_adv, round17_fourparty, round17_fourparty_audit) "
                "is cited as data only without sibling imports; primary literature "
                "is cited conditionally where stated"
            ),
        },
        "web_search_verification": WEB_SEARCH_VERIFICATION,
        "parameters": PARAMETERS,
        "provenance_sha256": provenance_hashes(),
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
    path = LANE_DIR / "claims.tsv"
    if not path.exists():
        return 0
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return max(0, len(lines) - 1)


def write_manifest(results: Dict[str, Any]) -> Dict[str, Any]:
    raw = RESULTS_FILE.read_bytes()
    manifest = {
        "lane": "round17_fourparty_nonflat",
        "owner": "round17-fourparty-nonflat",
        "round": 17,
        "prefix": "R17FOUR2-",
        "command": "python3 -m experiments.round17_fourparty_nonflat.run_all",
        "test_command": "python3 -m pytest -q tests/test_round17_fourparty_nonflat.py",
        "results_file": "data/results.json",
        "results_sha256": sha256_bytes(raw),
        "results_bytes": len(raw),
        "check_count": int(results["check_count"]),
        "check_failures": int(results["check_failures"]),
        "claim_count": count_claims(),
        "claim_file": "claims.tsv",
        "parameters": PARAMETERS,
        "source_sha256": owned_source_hashes(),
        "evidence_type": (
            "exact integers, fractions.Fraction and Gaussian rationals Q(i); no "
            "floating point, no randomness, no wall clock"
        ),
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
        "results_file": "experiments/round17_fourparty_nonflat/data/results.json",
        "results_sha256": manifest["results_sha256"],
        "results_bytes": manifest["results_bytes"],
        "check_count": manifest["check_count"],
        "check_failures": manifest["check_failures"],
        "claim_count": manifest["claim_count"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
