"""Deterministic runner for the Round-17 `isospectral` lane.

Usage (from repo root):
    python3 -m experiments.round17_isospectral.run_all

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
    "ROUND17_BRIEF.md",
    "LANE_BOARD_ROUND17.md",
    "report_round16.md",
    "GOAL_SPEC.md",
    "experiments/round16_separations/notes.md",
    "experiments/round16_tensor_foundations/notes.md",
]

OWNED_SOURCE_PATHS = [
    "experiments/round17_isospectral/__init__.py",
    "experiments/round17_isospectral/core.py",
    "experiments/round17_isospectral/run_all.py",
    "experiments/round17_isospectral/notes.md",
    "experiments/round17_isospectral/claims.tsv",
    "tests/test_round17_isospectral.py",
]

PARAMETERS = {
    "lane": "round17_isospectral",
    "owner": "round17-isospectral",
    "round": 17,
    "exact_arithmetic": "integers, fractions.Fraction, exact cyclotomic ring Q[z]/(z^4+1); no floating point, no randomness, no wall clock",
    "caps": {
        "group_orders": [8],
        "group_profile_labelled_cuts": 14,
        "twisted_group_order": 4,
        "oa_orders": [3, 4],
        "oa_support_sizes": [9, 16],
        "lu_invariant_degree": 4,
        "lu_invariant_support_size": 16,
        "main_effect_rank_rows": 16,
        "three_party_algebra_dim": 4,
        "fourier_cyclotomic_tuples": 4096,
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
    add("definitions_exact", "no floating point" in d["fields"] and "14" in d["flattening"],
        "fields exact; labelled 4-party cuts declared")

    gt = results["group_tensors"]
    for name in ("Z8", "D4", "Q8"):
        g = gt["groups"][name]
        add(f"group_axioms_{name}", g["group_axioms_ok"], "group axioms exact")
        add(f"group_support_{name}", g["support_size"] == 512 and g["all_entries_one"],
            "support 8^3 and all coefficients 1")
        add(f"direct_indecomposable_{name}", g["direct_indecomposable"]["directly_indecomposable"],
            "no nontrivial direct product decomposition")
        add(f"rank_lemma_{name}", g["rank_lower_bound_lemma"]["fibre_counts_constant_d"]
            and g["rank_lower_bound_lemma"]["identity_mismatches"] == 0,
            "R(T_G) >= R(C[G]) certificate")
    add("D4_Q8_isospectral", gt["D4_vs_Q8_labelled_equal"],
        "all 14 labelled cuts identical for D4 and Q8 group tensors")
    add("abelian_nonabelian_not_isospectral",
        not gt["abelian_vs_nonabelian_labelled_equal"]["D4"]
        and not gt["abelian_vs_nonabelian_labelled_equal"]["Q8"],
        "Z8 vs D4/Q8 differ on crossing 2|2 cuts")
    z8p = gt["groups"]["Z8"]["labelled_profile"]
    d4p = gt["groups"]["D4"]["labelled_profile"]
    add("crossing_cut_rank_nonabelian", d4p["0,2"]["rank"] == 20 and d4p["0,2"]["flat"] is False
        and z8p["0,2"]["rank"] == 8 and z8p["0,2"]["flat"] is True,
        "crossing 2|2 cut rank 20 non-flat (D4) vs rank 8 flat (Z8)")
    add("D4_Q8_algebra_data",
        gt["groups"]["D4"]["commutator_conjugacy"]["irrep_degrees"] == [1, 1, 1, 1, 2]
        and gt["groups"]["Q8"]["commutator_conjugacy"]["irrep_degrees"] == [1, 1, 1, 1, 2]
        and gt["groups"]["D4"]["commutator_conjugacy"]["conjugacy_class_count"] == 5
        and gt["groups"]["Q8"]["commutator_conjugacy"]["conjugacy_class_count"] == 5
        and gt["groups"]["Z8"]["commutator_conjugacy"]["irrep_degrees"] == [1] * 8,
        "irrep degrees 1,1,1,1,2 and t=5 for D4,Q8; abelian Z8 eight degree-one")

    rk = results["ranks"]
    add("z8_fourier_certificate", rk["z8_fourier"]["mismatches"] == 0,
        "Z8 Fourier decomposition exact over Q(zeta_8)")
    add("rank_T_Z8_exact", rk["abelian_group_tensor_rank"]["T_Z8_rank"] == 8
        and rk["group_tensor_rank_bounds"]["R_T_D4_lower"] == 11
        and rk["group_tensor_rank_bounds"]["R_T_Q8_lower"] == 11,
        "R(T_Z8)=8; R(T_D4),R(T_Q8)>=11")
    add("alder_strassen_numbers",
        rk["alder_strassen_applicability"]["alder_strassen_lower_bound"] == 11
        and rk["alder_strassen_applicability"]["rank_C_D4"] == 11,
        "Alder-Strassen 2*8-5=11 matches upper 4+7=11")
    add("rank_separation_obstruction",
        "not achieved" in rk["group_tensor_rank_bounds"]["matched_B_rank_separation_status"],
        "no 4-party matched-B rank separation in group family")

    oa = results["oa_ame"]
    for dd in ("d3", "d4"):
        add(f"oa_certificate_{dd}", oa[dd]["oa"]["is_IrOA_d2_4_d_2"],
            "IrOA(d^2,4,d,2) pairwise bijective columns")
    add("oa_d3_gauge_full", oa["d3"]["main_effect_gauge"]["main_effect_rank"] == 9
        and oa["d3"]["main_effect_gauge"]["full_gauge"] is True,
        "d=3 all phases are local diagonal gauge (rank 9 = 9 rows)")
    d4 = oa["d4"]
    add("oa_d4_isospectral_all_cuts", d4["profiles_equal_all_labelled_cuts"],
        "all-plus and single-row sign flip complete labelled spectra identical")
    add("oa_d4_flat_maximal",
        tuple(d4["canonical_profile_plus"]["0"]) == (4, True, "1/4", 0, 4)
        and tuple(d4["canonical_profile_plus"]["0,1"]) == (16, True, "1/16", 0, 16),
        "1|3 flat 1/4 rank 4; 2|2 flat 1/16 rank 16")
    add("oa_d4_rank_constant", d4["exact_tensor_rank"] == 16 and d4["border_rank"] == 16
        and d4["flattening_rank_balanced_cut"] == 16,
        "support 16 and balanced rank 16 force exact/border rank 16")
    add("oa_d4_gauge_flip_outside",
        d4["main_effect_gauge"]["main_effect_rank"] == 13
        and d4["single_row_flip_in_gauge"] is False
        and d4["gauge_rank_augmented"] == 14,
        "d=4 main-effect rank 13 < 16; flip outside gauge")
    add("oa_d4_lu_invariant",
        d4["lu_invariant_eq21_unit_scale_plus"] == 256
        and d4["lu_invariant_eq21_unit_scale_flip"] == 208
        and d4["lu_invariant_normalized_plus"] == "1/256"
        and d4["lu_invariant_normalized_flip"] == "13/4096"
        and d4["lu_inequivalent_certified"] is True,
        "Eq.(21) invariant 256 vs 208 (1/256 vs 13/4096): non-LU")
    poly = d4["lu_invariant_eq21_polynomial_unit_scale"]["polynomial"]
    add("oa_d4_invariant_polynomial",
        poly.get("0,0") == 183 and poly.get("1,0") == 12 and poly.get("0,1") == 12
        and poly.get("1,1") == 48 and poly.get("4,4") == 1,
        "exact Laurent polynomial; on |alpha|=1 reduces to 232+12(alpha+conj alpha)")

    tw = results["twisted_family"]
    add("twisted_isospectral", tw["complete_labelled_profiles_equal"] is True,
        "trivial and nondegenerate cocycle complete labelled spectra equal")
    add("twisted_rank_constant", tw["exact_tensor_rank"] == 16
        and tw["trivial_max_cut_rank"] == 16 and tw["cocycle_max_cut_rank"] == 16,
        "crossing-cut flattening rank 16 = support size forces rank 16")
    add("twisted_eq21_negative", tw["eq21_separates"] is False,
        "Eq.(21) invariant does not separate trivial and cocycle phases")

    tf = results["three_to_four_obstruction"]
    add("three_party_pair_isospectral", tf["three_party_pair"]["complete_B_equal"] is True
        and tf["three_party_pair"]["exact_ranks"] == {"C4": 4, "M2": 7},
        "3-party M_{C^4} vs M_{M_2}: matched B, ranks 4 vs 7")
    add("split_extension_fails", tf["split_party3_extension"]["isospectral"] is False
        and tf["split_party3_extension"]["cut_0_2_rank_C4"] == 4
        and tf["split_party3_extension"]["cut_0_2_rank_M2"] == 2
        and tf["split_party3_extension"]["cut_0_3_rank_M2"] == 8,
        "party split breaks isospectrality (ranks 4 vs 2/8)")
    add("duplicate_extension_fails", tf["duplicate_output_extension"]["isospectral"] is False
        and tf["duplicate_output_extension"]["cut_0_2_rank_C4"] == 16
        and tf["duplicate_output_extension"]["cut_0_2_rank_M2"] == 8,
        "output duplication breaks isospectrality in matrix-unit basis")

    rr = results["restriction"]
    add("restriction_rigidity_stated", "1-uniform restriction rigidity" in rr["lemma"]
        and "scalar times a unitary" in rr["statement"],
        "restriction rigidity lemma and proof sketch recorded")
    ob = results["obstructions"]
    add("negative_findings_count", len(ob["negative_findings"]) >= 9,
        "negative/obstruction findings preserved")
    add("geometric_price_open", any("geometric price" in x.lower() for x in ob["negative_findings"]),
        "geometric price separation explicitly open")
    cit = results["citations"]["literature"]
    add("citations_present", len(cit) >= 5 and all("https://" in c["url"] and c["theorem"] for c in cit),
        "primary sources with URLs and theorem numbers recorded")
    return checks


def build_results() -> Dict[str, Any]:
    results = core.build_all()
    results["lane"] = "round17_isospectral"
    results["owner"] = "round17-isospectral"
    results["round"] = 17
    results["evidence_conventions"] = {
        "exact_arithmetic": "integers, fractions.Fraction, cyclotomic Q[z]/(z^4+1); no floating point, no randomness, no wall clock",
        "bounded_computation": "finite exact checks support proofs; caps are declared in parameters",
        "status_labels": "proved / independently reproduced / numerically supported / conjectural / refuted",
        "source_conditionality": "Alder-Strassen, Strassen/Winograd rank(M_2), OA/AME and LU-invariant completeness are cited classical/primary results used conditionally where stated; all other claims are exact lane certificates",
    }
    results["parameters"] = PARAMETERS
    results["provenance_sha256"] = provenance_hashes()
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
        "lane": "round17_isospectral",
        "owner": "round17-isospectral",
        "round": 17,
        "command": "python3 -m experiments.round17_isospectral.run_all",
        "test_command": "python3 -m pytest -q tests/test_round17_isospectral.py",
        "results_file": "data/results.json",
        "results_sha256": sha256_bytes(raw),
        "results_bytes": len(raw),
        "check_count": int(results["check_count"]),
        "check_failures": int(results["check_failures"]),
        "claim_count": count_claims(),
        "claim_file": "claims.tsv",
        "parameters": PARAMETERS,
        "source_sha256": owned_source_hashes(),
        "evidence_type": "exact rational and cyclotomic arithmetic; no floating point, no randomness, no wall clock",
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
        "results_file": "experiments/round17_isospectral/data/results.json",
        "results_sha256": manifest["results_sha256"],
        "results_bytes": manifest["results_bytes"],
        "check_count": manifest["check_count"],
        "check_failures": manifest["check_failures"],
        "claim_count": manifest["claim_count"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
