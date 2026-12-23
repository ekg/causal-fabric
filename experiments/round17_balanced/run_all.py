"""Deterministic runner for the Round-17 Wave-1 lane `balanced`.

Usage (from repo root):
    python3 -m experiments.round17_balanced.run_all

Writes ``data/results.json`` (canonical sorted JSON, exact arithmetic only)
and ``manifest.json`` with SHA-256 hashes of results and owned source files.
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
    "sources/round16_findings.md",
    "sources/round16_sources.md",
]

OWNED_SOURCE_PATHS = [
    "experiments/round17_balanced/__init__.py",
    "experiments/round17_balanced/core.py",
    "experiments/round17_balanced/run_all.py",
    "experiments/round17_balanced/notes.md",
    "experiments/round17_balanced/claims.tsv",
    "tests/test_round17_balanced.py",
]

PARAMETERS = {
    "lane": "round17_balanced",
    "owner": "round17-balanced",
    "round": 17,
    "wave": 1,
    "exact_arithmetic": "integers, fractions.Fraction, Q(sqrt(2),sqrt(3)), sparse polynomials over Q with phase relation c^2+s^2=1; no floating point, no randomness, no wall clock",
    "caps": {
        "tensor_local_dim_max": 4,
        "tensor_party_count_max": 4,
        "graph_state_n_max": 4,
        "charpoly_matrix_size_max": 16,
        "pencil_root_test_nvars": 1,
        "signed_support_permutation_count": 6,
    },
    "note": "bounded exact computation supports proofs only; it never proves an asymptotic or all-n statement; omega is kept symbolic and no unverified claimed lower bound is assumed",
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

    pb = results["profiles_and_balance"]
    classes = [sorted(c) for c in pb["equality_classes"]]
    add("profile_3qutrit_class", ["antisym_3", "delta_3", "w_tripartite_3"] in classes,
        "A_3, Delta_3, U_3 share identical complete labelled bipartition profiles")
    add("profile_4format_class", ["delta_4", "m2_triangle"] in classes,
        "Delta_4 and M_2 share identical complete labelled bipartition profiles")
    add("balance_flags",
        pb["delta3_balanced"] and pb["A3_balanced"] and pb["U3_balanced"]
        and pb["delta4_balanced"] and pb["m2_balanced"] and not pb["w3_balanced"],
        "balanced flags for Delta_2, Delta_3, U_3, A_3, Delta_4, M_2; W_3 unbalanced")

    fi = results["filtering_identity"]
    add("covariance_identities", fi["all_covariance_identities_hold"],
        f"{len(fi['covariance_identity_checks'])} exact partial-trace covariance checks")
    add("unitary_invariance",
        all(c["equal_profiles"] for c in fi["unitary_invariance_checks"]),
        "rational orthogonal filters preserve B(T) exactly")
    add("non_unitary_filter_changes_profile",
        not fi["non_unitary_filter_changes_profile"]["profiles_equal"],
        "diag(1,2,3) filter changes B(Delta_3)")

    gl = results["gl_orbit_prices"]
    add("gl_filter_inverse", gl["GL_filter_and_inverse_recover"],
        "explicit GL filter and inverse recover the tensor")
    add("gl_prices_equal_spectra_differ", gl["profiles_not_equal_but_price_equal"],
        "GL-equivalent tensors have different B but equal spectral-point values")
    add("rank_bounds", gl["rank_bounds"]["A_3_exact_rank"] == 5
        and gl["rank_bounds"]["Delta_3_exact_rank"] == 3
        and gl["rank_bounds"]["M_2_rank_lower_bound"] == 5,
        "A_3 rank 5, Delta_3 rank 3, M_2 rank >= 5")

    bn = results["bipartite_nogo"]
    add("bipartite_d2_d3",
        all(v["balanced"] for v in bn["d2_d3_checks"].values()),
        "Delta_d bipartite balanced for d=2,3")
    add("bipartite_criterion",
        bn["generic_2x2_not_balanced"] and bn["scaled_orthogonal_2x2_balanced"],
        "M M^T scalar I criterion for bipartite balance")

    tq = results["three_qubit"]
    add("hyperdet_scaling_law", tq["scaling_law"]["all_hold"],
        f"{len(tq['scaling_law']['checks'])} exact hyperdeterminant scaling checks")
    add("ghz_w_balance", tq["ghz_balanced"] and not tq["w_balanced"],
        "GHZ balanced, W unbalanced")
    add("lu_samples", tq["all_lu_samples_balanced"] and tq["all_lu_samples_same_hyperdet"],
        "rational local-unitary rotations of GHZ stay balanced with same hyperdeterminant")
    add("acin_balance_proof",
        tq["acin_proof"]["all_formulas_ok"] and tq["acin_proof"]["all_identities_ok"]
        and tq["acin_proof"]["ghz_balanced"],
        "Acin normal-form balance equations force GHZ")

    tqf = results["three_qutrit_family"]
    add("three_qutrit_profiles_identical", tqf["all_profiles_identical"],
        "Delta_3, U_3, A_3 complete profiles identical")
    add("A3_rank_5", tqf["antisym3_rank_certificates"]["rank_equals_5"],
        "A_3 exact rank 5: 5-term decomposition + no-rank-one slice-space lemma")
    add("U3_rank_bounds", tqf["u3_rank_certificates"]["rank_lower_bound"] == 4
        and tqf["u3_rank_certificates"]["rank_upper_bound"] == 6,
        "4 <= R(U_3) <= 6")
    add("M2_slice_block", tqf["m2_slice_block_certificate"]["block_structure_verified"],
        "M_2 party-A slice space is diag(Lambda,Lambda); even ranks only")

    qf = results["quantum_functional_blindness"]
    add("qf_pinned", qf["all_balanced_formats_pinned"],
        "all balanced formats have dimension-maximum quantum functional value")
    add("A3_support_oblique", qf["A3_support_is_antichain"]
        and qf["A3_uniform_marginals_flat_1_3"]
        and qf["A3_support_functional_value"] == 3,
        "A_3 oblique; support functional equals 3 for all theta")

    mr = results["m_region"]
    add("ghz_boundary_profiles", mr["ghz_boundary_all_rank2"] and mr["ghz_boundary_formula_ok"],
        "diag(t,1) filters of GHZ give rank-2 marginals with exact formula; limit p -> 1")
    add("product_profile_boundary", mr["product_profile_rank"] == 1,
        "pure product profile attained only in the closure")
    add("delta3_boundary", mr["delta3_boundary_ok"],
        "Delta_3 boundary family exact profiles")
    add("delta2_le_delta3", mr["restriction_delta2_le_delta3"],
        "explicit restriction Delta_2 <= Delta_3")
    add("A3_asymmetric_filter", mr["A3_filtered_profile_differs"],
        "asymmetric non-unitary filter changes the A_3 profile")

    mp = results["moment_polytope_separation"]
    ing = mp["independently_verified_ingredients"]
    add("P4_le_U4", ing["P4_le_U4_explicit_rational_maps"],
        "explicit rational restriction P_4 <= Delta_4")
    add("P4_prime_balanced", ing["P4_balanced_diagonal_scaling"],
        "P'_4 balanced in Q(sqrt(2),sqrt(3)); diagonal scaling from P_4")
    add("minrank_P4", ing["minrank_P4_equals_3"],
        "minrank(P_4)=3 exact")
    add("pencil_root", ing["pencil_det_quadratic_has_root_over_C"],
        "n=2 pencil determinant has a root over C")

    om = results["omega_equivalence"]
    add("M2_flattening_ranks", all(r == 4 for r in om["M2_party_flattening_ranks"].values()),
        "M_2 all party flattening ranks 4")
    add("M2_rank_ge5", om["M2_rank_lower_bound_5"],
        "M_2 rank >= 5")
    add("M2_subrank_le3", om["subrank_upper_bound_Q_M2"] == 3,
        "Q(M_2) <= 3")

    sb = results["simultaneous_balancing"]
    cf = sb["common_filter_D_diag_1_2_3"]
    add("common_filter_breaks_matching",
        cf["A3_stays_balanced"] and not cf["Delta3_becomes_balanced"]
        and not cf["profiles_still_equal"] and cf["A3_filtered_is_scalar_multiple_of_A3"],
        "common diag(1,2,3) filter breaks matching: A_3 stays balanced/invariant, Delta_3 unbalanced")
    add("common_unitary_preserves",
        sb["common_unitary_filter"]["profiles_equal_after_common_rotation"]
        and sb["common_unitary_filter"]["balanced_after_common_rotation"],
        "common rational orthogonal filter preserves profiles and balance")

    gs = results["graph_states_4q"]
    add("graph_state_lc_profiles",
        gs["profile_groups_equal_lc_orbits"] and gs["profile_group_count"] == gs["lc_orbit_count"],
        f"{gs['graph_count']} four-qubit graph states: 18 profile groups = 18 LC orbits")
    add("graph_state_balance",
        gs["balanced_iff_no_isolated_vertex_check"] and gs["balanced_graph_count"] == 41,
        "graph state balanced iff no isolated vertex (41 of 64)")
    add("star_path_differs",
        gs["star_balanced"] and gs["path_balanced"] and gs["star_path_profiles_differ"],
        "GHZ_4 (star) and cluster (path P4) exact profiles differ")

    return checks


def build_results() -> Dict[str, Any]:
    results: Dict[str, Any] = {
        "lane": "round17_balanced",
        "owner": "round17-balanced",
        "round": 17,
        "wave": 1,
        "evidence_conventions": {
            "exact_arithmetic": "integers, fractions.Fraction, Q(sqrt(2),sqrt(3)), sparse polynomials over Q; no floating point",
            "no_floating_point": True,
            "bounded_computation": "finite exact checks support, never replace, proofs; caps declared in parameters",
            "field_scope": "GIT/Kempf-Ness statements over C; exact tensor certificates over Q; P'_4 in Q(sqrt(2),sqrt(3))",
            "conditional_status": "omega is symbolic; the claimed unverified omega >= 9/4 of Round-16 sources is not used; moment-polytope separation p_4 not in Delta(M_2) is independently reconstructed conditional on cited GIT/pencil lemmas",
        },
        "definitions": {
            "tensor_profile_B": "B(T) = (Spec rho_A(T))_{empty != A proper subset [n]} encoded exactly by the monic rational characteristic polynomial of rho_A(T) for every labelled cut A (with dimensions and zero multiplicities)",
            "balanced": "nonzero T is balanced iff rho_i(T) = I_{d_i}/d_i for every party i; equivalently the trace-free one-party moment map mu(T) = (Tr_{i^c}|T><T| - (||T||^2/d_i) I)_{i=1}^n vanishes",
            "moment_polytope": "Delta(T) = Delta(closure(GL.T)) = {spec(mu(S)) : S in closure(GL.T) \\ {0}} (arXiv:2503.22633v1 Def 1.1)",
            "M_region": "M(T) = closure{ B((A_1 (x) ... (x) A_n)T) : A_i in GL(V_i) }",
            "spectral_point": "nonnegative, 1-normalised, restriction-monotone, multiplicative, direct-sum additive map; CVZ/Strassen",
            "geometric_price": "P_X(T;x) = W(X,S) log_2 F_S(T) with geometry length W(X,S) and spectral point F_S on the placed party set",
        },
        "profiles_and_balance": core.profiles_and_balance_results(),
        "filtering_identity": core.filtering_identity_results(),
        "gl_orbit_prices": core.gl_orbit_results(),
        "bipartite_nogo": core.bipartite_nogo_results(),
        "three_qubit": core.three_qubit_results(),
        "three_qutrit_family": core.three_qutrit_family_results(),
        "quantum_functional_blindness": core.quantum_functional_blindness_results(),
        "m_region": core.m_region_results(),
        "moment_polytope_separation": core.moment_polytope_separation_results(),
        "omega_equivalence": core.omega_equivalence_results(),
        "simultaneous_balancing": core.simultaneous_balancing_results(),
        "graph_states_4q": core.graph_state_4q_results(),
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
        "lane": "round17_balanced",
        "owner": "round17-balanced",
        "round": 17,
        "wave": 1,
        "command": "python3 -m experiments.round17_balanced.run_all",
        "test_command": "python3 -m pytest -q tests/test_round17_balanced.py",
        "results_file": "data/results.json",
        "results_sha256": sha256_bytes(raw),
        "results_bytes": len(raw),
        "check_count": int(results["check_count"]),
        "check_failures": int(results["check_failures"]),
        "claim_count": count_claims(),
        "claim_file": "claims.tsv",
        "parameters": PARAMETERS,
        "source_sha256": owned_source_hashes(),
        "evidence_type": "exact integer/Fraction/Q(sqrt2,sqrt3)/polynomial arithmetic; no floating point, no randomness, no wall clock",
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
        "results_file": "experiments/round17_balanced/data/results.json",
        "results_sha256": manifest["results_sha256"],
        "results_bytes": manifest["results_bytes"],
        "check_count": manifest["check_count"],
        "check_failures": manifest["check_failures"],
        "claim_count": manifest["claim_count"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
