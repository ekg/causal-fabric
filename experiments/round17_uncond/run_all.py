"""Deterministic runner for the Round-17 remediation lane `uncond`.

Usage (from repo root):
    python3 -m experiments.round17_uncond.run_all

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
    "report_round17.md",
    "GOAL_SPEC.md",
    "sources/round17_findings.md",
    "experiments/round16_tensor_foundations/notes.md",
]

OWNED_SOURCE_PATHS = [
    "experiments/round17_uncond/__init__.py",
    "experiments/round17_uncond/core.py",
    "experiments/round17_uncond/run_all.py",
    "experiments/round17_uncond/notes.md",
    "experiments/round17_uncond/claims.tsv",
    "tests/test_round17_uncond.py",
]

PARAMETERS = {
    "lane": "round17_uncond",
    "owner": "round17-uncond",
    "round": 17,
    "wave": "remediation",
    "exact_arithmetic": "integers, fractions.Fraction, real quadratic field Q(sqrt2); no floating point, no randomness, no wall clock",
    "caps": core.caps(),
    "note": "bounded exact checks certify finite witnesses/samples only. Central claims are symbolic/algebraic or cite named published theorems (CVZ arXiv:1709.07851v3/JAMS 2023; SWK arXiv:1207.3849v3/J.Phys.A 2013; DVC PRA 2000; Acin PRL 2000). No unverified OpenAI preprint is used.",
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

    pc = results["pair_core"]
    add("pair_B_equal", pc["B_equal"] and pc["one_body_grams_identical"],
        "D_2 and U_2 have identical one-body Grams diag(1,2) and identical complete labeled profile")
    add("pair_charpoly",
        all(pc["T"]["b_profile"][str(p)]["normalized_charpoly"] == ["1", "-1", "2/9"] for p in range(3))
        and all(pc["S"]["b_profile"][str(p)]["normalized_charpoly"] == ["1", "-1", "2/9"] for p in range(3)),
        "normalized charpoly x^2 - x + 2/9 on all three labeled cuts")
    rc = pc["rank_certificates"]
    add("T_rank_two", rc["T_decomposition_rebuilds_T"] and rc["T_rank_exact"] == 2,
        "D_2 has rank 2")
    add("S_rank_three", rc["S_decomposition_rebuilds_S"] and rc["S_rank_exact"] == 3,
        "W=U_2 has rank 3 via unique rank-one slice line argument")
    sa = rc["slice_space_analysis"]
    add("slice_unique_rank_one_line", sa["unique_rank_one_line"] and sa["two_independent_rank_one_matrices_impossible"],
        "slice space of U_2 has a unique rank-one line; no 2-term rank decomposition")
    hd = pc["hyperdet"]
    add("hyperdet_values", hd["Det_T_nonzero"] and hd["Det_S_zero"] and hd["gl_inequivalent_by_Det"],
        "Det(D_2)=2 != 0, Det(U_2)=0 -> not GL/SLOCC equivalent")
    add("hyperdet_scaling_law", hd["scaling_law_all_hold"],
        f"{len(hd['scaling_law_checks'])} exact relative-invariance checks")
    gl = pc["gl_equivalence_T_to_diag2"]
    add("GL_equivalence_to_diag2", gl["identity_holds"] and gl["output_is_scalar_multiple_of_diag2"],
        "diag(2^(1/6),1)^{otimes 3} D_2 = sqrt(2)<2>")
    add("restriction_incomparable", pc["restriction_incomparability"]["incomparable_both_directions"],
        "equal full flattening ranks force invertible maps; Det separates")

    qf = results["quantum_functionals"]
    add("CVZ_citations", all(k in qf["citations"] for k in ("CVZ", "SWK", "SLOCC", "Strassen support", "Round16 spectral space")),
        "exact primary citations/statements recorded")
    add("entropy_identity", qf["entropy_identities"]["identity_holds"],
        "H(1/3,2/(3q)xq) = log2 3 - 2/3 + (2/3) log2 q exactly")
    add("h_of_third_lt_one", qf["pair_values"]["S"]["E_uniform_lt_1"] and qf["pair_values"]["S"]["E_uniform_exact_cmp_to_1"] == -1,
        "h(1/3) < 1 exactly (27 < 32)")
    sep = qf["pair_values"]["separation"]
    add("F_uniform_separates_pair", sep["strict_separation"] and sep["ratio_cubed"] == "32/27" and sep["exact_comparison_log2F_T_vs_log2F_S"] == 1,
        "F_uniform(D_2)=2 > 3*2^(-2/3)=F_uniform(U_2); ratio cubed 32/27 > 1")
    pp = qf["entanglement_polytope_proof"]
    add("psi_XW_inequality_equivalence", pp["barycentric_to_inequalities_verified_on_grid"] and pp["inequalities_to_barycentric_verified_on_grid"],
        "Psi(X_W) = conv{0,B1,B2,B3} = {x_i<=x_j+x_k, sum<=1} verified on rational grid")
    add("entropy_Jensen_boundary", pp["boundary_sample"]["strictly_below_h_of_third"],
        "boundary sample (1/2,1/4,1/4) average entropy 5/3-(1/2)log2 3 < h(1/3); 3^9 > 2^14")
    du = qf["D_d_U_d"]
    add("Dd_Ud_symbolic_identity", du["polynomial_identity_verified"] and du["lhs_poly_coeffs_0_to_3"] == du["rhs_poly_coeffs_0_to_3"],
        "4d^3-27(d-1)^2=(d-3)^2(4d-3) exact polynomial identity")
    add("Dd_Ud_table", du["first_strict_d"] == 2 and du["table_d_2_to_12"][1]["compare_F_D_vs_F_U"] == 0
        and all(r["compare_F_D_vs_F_U"] == 1 for i, r in enumerate(du["table_d_2_to_12"]) if i != 1),
        "F_uniform(D_d)>F_uniform(U_d) for all listed d != 3; equality exactly d=3")
    cc = qf["compactness_certificate"]
    add("compactness_certificate", cc["rank_invariance_of_one_body_flattenings"]["sample_holds"]
        and cc["balanced_implies_hyperdet_nonzero"]["Det_GHZ_3_nonzero"]
        and cc["conclusion"] == "E_uniform(S)<1",
        "independent strict bound E_uniform(W)<1 via compactness + Det")
    add("bipartite_normalization_rank", all(
        v["rank"] == v["normalized_pair_spectral_point_value"]
        for v in qf["bipartite_normalization_lemma"]["samples"].values()),
        "F_theta^{1/(theta_i+theta_j)} = rank on pair placements (sample ranks)")
    add("level_II_asymptotic", "NOT restrictable from" in qf["level_II_asymptotic_spectrum"]["contrapositive"],
        "universal spectral point gives Level-II asymptotic-spectrum obstruction: D_2 not asymptotically restrictable from U_2")

    ss = results["spectral_space"]
    add("spectral_space_all_axioms", ss["all_axioms_hold"] and len(ss["instances"]) == 2,
        "finite 3-point spectral-space axioms verified for uniform and weighted theta")
    add("spectral_wires", all(
        all(w["matches_distance_times_logq"] for w in inst["wire_checks"]) for inst in ss["instances"]),
        "binary/q-ary wire price equals distance*log2 q")
    add("spectral_delta_equals_W", all(inst["delta_equals_half_perimeter"] for inst in ss["instances"]),
        "delta(K_theta) equals half-perimeter (mean width of the triangle)")
    add("spectral_rank_point", all(inst["pair_normalized_spectral_point_is_rank"] for inst in ss["instances"]),
        "normalized restriction to two sites is the rank spectral point")
    add("spectral_transport", all(inst["transport_inequality_sample"]["holds"] for inst in ss["instances"]),
        "transport inequality sample holds on K_theta")

    gp = results["geometric_price_counterexample"]
    add("geometric_price_counterexample", gp["prices"]["positive"] and gp["B_equal"] and gp["unconditional"],
        "B(T)=B(S) but H_{theta,e}(T;x) != H_{theta,e}(S;x): (5/3)-log2 3 > 0")
    add("geometric_price_exact_witness", "32 > 27" in gp["prices"]["exact_positive_witness"],
        "exact positive witness 2^(5/3) > 3 <=> 32 > 27")

    det = results["determination"]
    bs = det["bipartite_theorem"]["sample"]
    add("bipartite_determination_sample", bs["B_equal"] and bs["U_orthogonal"] and bs["V_orthogonal"] and bs["rank_M"] == bs["rank_M2"],
        "same B + rational orthogonal local unitaries map")
    swk = det["three_qubit_dichotomy"]["swk_kirwan_coordinates"]
    add("SWK_coordinates", swk["in_interior_of_full_Kirwan_polytope"] and swk["p_equals_reconstruction"]
        and swk["p_is_on_boundary_face_sum_eq_one_of_Psi_X_W"] and swk["barycentric_sum_is_one"],
        "p=(1/3,1/3,1/3) on face of Psi(X_W), interior of full Kirwan polytope")
    deg = det["three_qubit_dichotomy"]["degenerate_marginal_sample"]
    add("degenerate_marginal_sample", deg["B_equal"] and deg["local_X_on_party_A_maps_T1_to_T2"]
        and deg["marginal_flattening_ranks_T1"] == [1, 2, 2],
        "rank (1,2,2) sample: B determines LU orbit")
    ghz = det["three_qubit_dichotomy"]["ghz_orbit_sample"]
    add("ghz_orbit_sample", ghz["equals_8_000_plus_111"] and ghz["hyperdet_source"] == "1" and ghz["hyperdet_image"] == "64",
        "diag(2,1)^{otimes 3} <2> = 8|000>+|111>; Det scales 1 -> 64")
    add("determination_theorem_statement", "SWK Thm 2" in det["three_qubit_dichotomy"]["statement"]
        and "proved conditional" in det["three_qubit_dichotomy"]["status"],
        "3-qubit B-fiber determination/separation dichotomy with explicit cited hypotheses")

    eo = results["elementary_other_pairs"]
    f3 = eo["three_qutrit_balanced_family"]
    add("three_qutrit_blind", f3["all_balanced"] and f3["identical_complete_B"] and f3["all_CVZ_quantum_functionals_equal_3"]
        and f3["flattening_rank_spectral_points_equal_3"],
        "Delta_3, U_3, A_3 blind to CVZ quantum/support functionals and flattening ranks")
    f4 = eo["balanced_444_Delta4_M2"]
    add("balanced_444_blind", f4["all_balanced"] and f4["identical_complete_B"] and f4["all_CVZ_quantum_functionals_equal_4"],
        "Delta_4, M_2 blind to CVZ quantum functionals")
    add("omega_equivalence", "omega > 2" in f4["omega_equivalence"]["statement"] and f4["omega_equivalence"]["unverified_9_4_not_used"],
        "any spectral point separator of Delta_4/M_2 iff omega>2 (symbolic)")
    g48 = eo["four_party_D4_Q8"]
    add("D4_Q8_group_tensors", g48["D4_group_axioms"]["associative"] and g48["Q8_group_axioms"]["associative"]
        and g48["both_support_512"] and g48["both_one_body_flat_1_over_8"],
        "D_4, Q_8 order-8 groups; support 512; one-body marginals flat 1/8")
    oa = eo["four_party_OA_AME44"]
    add("OA_AME44_isospectral", oa["oa_strength_2_verified"] and oa["B_equal"] and oa["ranks_match_expected_4_16_4"]
        and oa["all_14_labeled_cuts_flat_T_plus"] and oa["all_14_labeled_cuts_flat_T_minus"]
        and oa["both_balanced"],
        "GF(4) OA(16,4,4,2) phase pair: all 14 cuts flat, B equal, balanced")
    add("elementary_negatives", "no known universal spectral point" in f3["negative"]
        and "no elementary spectral point" in g48["negative"]
        and "no spectral-point" in oa["negative"],
        "honest negatives preserved for balanced/AME families")

    obs = results["obstructions_open"]
    add("tripod_compatibility", all(s["D_star_le_delta"] and s["cauchy_ge_9"] for s in obs["tripod_samples"])
        and obs["tripod_uniform_Dstar_lt_e"],
        "tripod lower bound D_*(a) <= e=delta(K_theta): no obstruction to continuum extension, remains open")
    add("blocker_statements_present", all(k in obs["blocker_statements"] for k in
        ("finite_vs_continuum", "no_tripod_contradiction", "euclidean_price_separation", "unverified_preprints")),
        "explicit blocker/scope statements recorded")
    add("open_questions_listed", len(obs["open_questions"]) >= 5,
        f"{len(obs['open_questions'])} open questions recorded")

    return checks


def build_results() -> Dict[str, Any]:
    results: Dict[str, Any] = {
        "lane": "round17_uncond",
        "owner": "round17-uncond",
        "round": 17,
        "wave": "remediation",
        "evidence_conventions": {
            "exact_arithmetic": "integers, fractions.Fraction, Q(sqrt(2)); no floating point",
            "no_floating_point": True,
            "bounded_computation": "finite exact checks support or certify witnesses only; caps declared in parameters",
            "field_scope": "tensors over Q and Q(sqrt(2)) subset R subset C; CVZ quantum functionals over C; spectral-space geometry finite metric space K_theta",
            "conditional_status": "no unverified OpenAI preprint used; CVZ (JAMS 2023), SWK (J.Phys.A 2013), DVC (PRA 2000), Acin et al. (PRL 2000) are published inputs; omega symbolic",
        },
        "definitions": {
            "B_profile": "B(T)=(Spec rho_A(T)) over all nonempty proper labeled cuts A; rho_A(T)=Tr_{A^c}|T><T|/<T,T>; normalized squared Schmidt eigenvalues with multiplicities and labels",
            "spectral_point": "nonnegative map with F(0)=0, F(1)=1, restriction-monotone, multiplicative under tensor product, additive under direct sum, normalized F(<n>)=n (Strassen; CVZ Sec 1.2)",
            "spectral_space_Round16": "metric space K with prices H(T;x) for all finite placements over k, compatible under trivial slots, binary wire price equal to distance, and on each finite S of positive diameter H(T;x)=delta(S) log2 F_S(T) for one spectral point F_S on S (experiments/round16_tensor_foundations/notes.md Sec 1.1)",
            "admissible_geometric_price_in_this_lane": "the price H(T;x) of a spectral space as defined above; finite metric geometries are admitted by that definition",
            "CVZ_quantum_functional": "F_theta(t)=2^{E_theta(t)}, E_theta(t)=sup_{g_i in GL} sum_i theta_i H(Tr_i((g_1,...,g_k).t)); universal spectral point for theta in P_s(B) (CVZ Def 3.15-3.16, Cor 3.31)",
            "restriction_preorder": "S <= T iff S=(tensor_i A_i)T for local linear maps; GL/SLOCC equivalence = mutual restriction by invertible maps",
            "naming": "T=D_2=|000>+sqrt(2)|111>; S=U_2=|011>+|101>+|110> (W state, CW_1); <2>=|000>+|111>",
        },
        "pair_core": core.pair_core_results(),
        "quantum_functionals": core.quantum_functionals_results(),
        "spectral_space": core.spectral_space_certificates(),
        "geometric_price_counterexample": core.geometric_price_counterexample_results(),
        "determination": core.determination_results(),
        "elementary_other_pairs": core.elementary_other_pairs_results(),
        "obstructions_open": core.obstacles_results(),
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
        "lane": "round17_uncond",
        "owner": "round17-uncond",
        "round": 17,
        "wave": "remediation",
        "command": "python3 -m experiments.round17_uncond.run_all",
        "test_command": "python3 -m pytest -q tests/test_round17_uncond.py",
        "results_file": "data/results.json",
        "results_sha256": sha256_bytes(raw),
        "results_bytes": len(raw),
        "check_count": int(results["check_count"]),
        "check_failures": int(results["check_failures"]),
        "claim_count": count_claims(),
        "claim_file": "claims.tsv",
        "parameters": PARAMETERS,
        "source_sha256": owned_source_hashes(),
        "evidence_type": "exact integer/Fraction/Q(sqrt2) arithmetic; no floating point, no randomness, no wall clock",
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
        "results_file": "experiments/round17_uncond/data/results.json",
        "results_sha256": manifest["results_sha256"],
        "results_bytes": manifest["results_bytes"],
        "check_count": manifest["check_count"],
        "check_failures": manifest["check_failures"],
        "claim_count": manifest["claim_count"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
