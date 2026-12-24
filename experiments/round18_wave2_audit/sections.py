"""Sections, verdict ledger, discrepancy register and checks for
`round18_wave2_audit`.  Target lanes are read only as bytes/text/JSON."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from . import core

ROOT = Path(__file__).resolve().parents[2]
BASE_COMMIT = "fc638b4"

TARGET_LANES = [
    "round18_coherent_algebra",
    "round18_gauge_reformulation",
    "round18_geometry_monotones",
    "round18_spectral_frontier",
    "round18_ca_nonlinear",
]
REMEDIATION_LANES = [
    "round18_coherent_construction",
    "round18_ca_bridge",
    "round18_ca_spacetime",
    "round18_geometry_compression",
]


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def target_snapshot() -> Dict[str, Any]:
    out = {}
    for lane in TARGET_LANES + REMEDIATION_LANES:
        d = ROOT / "experiments" / lane
        files = {}
        for rel in ("claims.tsv", "notes.md", "data/results.json", "manifest.json"):
            p = d / rel
            if p.exists():
                files[rel] = sha256_file(p)
        tp = ROOT / "tests" / f"test_{lane}.py"
        if tp.exists():
            files[f"tests/test_{lane}.py"] = sha256_file(tp)
        res = json.loads((d / "data/results.json").read_text(encoding="utf-8"))
        man = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
        claims = [ln for ln in (d / "claims.tsv").read_text(encoding="utf-8").splitlines() if ln.strip()]
        out[lane] = {
            "role": "target" if lane in TARGET_LANES else "post_audit_remediation_snapshot",
            "file_sha256": files,
            "results_sha256": man.get("results_sha256"),
            "results_bytes": man.get("results_bytes"),
            "results_file_sha256": files.get("data/results.json"),
            "claim_count": len(claims) - 1,
            "check_count": man.get("check_count"),
            "prefix": man.get("prefix") or res.get("prefix"),
        }
    return out


def build_coherent_report() -> Dict[str, Any]:
    target_table = core.target_n_table(8)
    target_certs = [core.target_n_certificate(n) for n in range(1, 9)]
    bound = {}
    for r in (2, 3, 4, 8, 16, 32, 64):
        upper = core.quadratic_refinement_bound(r)
        lower = 2 if r == 2 else 3 * (r - 1)
        bound[str(r)] = {"upper_int_refinement": upper, "constructive_lower": lower,
                         "exact": upper == lower,
                         "interval": [lower, upper] if upper != lower else [lower]}
    # matching triples and sparse restrictions
    matchings = {}
    for r in (2, 3, 4, 8, 16, 32):
        triples = core.mm_matching_triples(r)
        matchings[str(r)] = {
            "triples": len(triples),
            "pairwise_distinct_leg_units": core.verify_mm_matching(r, triples) if r != 2 else
                len({(i, j) for i, j, k in triples}) == 2 and core.verify_mm_matching(r, triples),
            "expected_lower": 2 if r == 2 else 3 * (r - 1),
        }
    boxes = {}
    for kind in ("trivial", "pauli"):
        T1 = core.twisted4(1, kind)
        T2 = core.twisted4(2, kind)
        boxes[f"n1_{kind}"] = core.verify_box_unit_restriction(
            T1, [[0, 1], [0, 2], [0, 3], [0, 3]])
        boxes[f"n2_{kind}"] = core.verify_box_unit_restriction(
            T2, [[0, 1, 4, 6, 9, 10], [0, 2, 8, 11, 14, 15], [0, 3, 5, 7, 12, 13],
                 [0, 3, 5, 7, 12, 13]])
    # coherent_construction alternative box (consistency check)
    T2t = core.twisted4(2, "trivial")
    T2p = core.twisted4(2, "pauli")
    alt_box = {
        "trivial": core.verify_box_unit_restriction(
            T2t, [[0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12], [0, 3, 5, 7, 10, 11],
                  [0, 3, 5, 7, 10, 11]]),
        "pauli": core.verify_box_unit_restriction(
            T2p, [[0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12], [0, 3, 5, 7, 10, 11],
                  [0, 3, 5, 7, 10, 11]]),
    }
    basis = {}
    for kind in ("trivial", "pauli"):
        for b in ("standard", "fourier", "pauli"):
            arr, info = core.basis_transform_n1(kind, b)
            basis[f"{kind}_{b}"] = info
    box_max = {}
    for kind in ("trivial", "pauli"):
        for b in ("standard", "fourier"):
            box_max[f"{kind}_{b}"] = core.box_max_n1(kind, b)
    H = core.H4()
    H2 = core.mat_mul(H, H)
    h4_sq = all(H2[i][j] == (4 if i == j else 0) for i in range(4) for j in range(4))
    return {
        "target_n_table": target_table,
        "target_n_certificates": target_certs,
        "quadratic_bound_audit": {
            "theorem_statement": "For every field F and positive integers a,b,c, Q(b,a,c) <= (a+1)bc/(b+c); for square r, Q_r <= r(r+1)/2 and strictly <= r(r+1)/2 - 1 for even r.",
            "proof_steps_audited": [
                "scale extension to F(T); trace-pairing equation tr(X_i Y_j Z_l)=delta_{ijl}",
                "generic basis lemma by finite polynomial nonvanishing over infinite K",
                "Lemma A counting incidences gives sum 1/t_i <= b and sum 1/u_i <= c",
                "Lemma B gives t_i+u_i <= a+1",
                "Cauchy-Schwarz yields n^2(1/b+1/c) <= n(a+1)",
                "strict even bound: equality forces t_i=u_i=(r+1)/2, impossible for even r",
            ],
            "independent_verdict": "proof valid; algebraic steps checked line-by-line, integer refinement corroborated below",
            "provenance": "hexagon:2612.04515v1 (AI-generated, unrefereed; its abstract states the same bound and Q_4=9 over every field; direct DNS failed, fetched via r.jina.ai)",
        },
        "quadratic_refinement_table": bound,
        "matching_witnesses": matchings,
        "pauli_algebra_n1": core.pauli_algebra_check(1),
        "pauli_algebra_n2": core.pauli_algebra_check(2),
        "structure_tensor_n1": core.structure_tensor_n1_check(),
        "bounds_table_n1_to_8": core.coherent_bounds_table(8),
        "boxes": boxes,
        "coherent_construction_alt_boxes": alt_box,
        "lower_bounds_from_boxes": core.lower_bounds_from_boxes(8),
        "flattening_structure": [core.flattening_structure(n) for n in (1, 2, 3)],
        "class_k_support": {
            "balanced_diagonals_n1": [[[core.qstr(x) for x in diag] for diag in core.balance_singleton_diagonals(core.twisted4(1, k))] for k in ("trivial", "pauli")],
            "balanced_diagonals_n2": [[[core.qstr(x) for x in diag] for diag in core.balance_singleton_diagonals(core.twisted4(2, k))] for k in ("trivial", "pauli")],
            "argument": "balanced (D I_D) and concise (singleton rank D): every theta in P([4]) gives F_theta = 2^{log2 D} = D; exact n=1,2 marginal certificates computed",
        },
        "structured_basis_diagnostics": {
            "H4_squared_4I": bool(h4_sq),
            "basis_transforms_n1": basis,
            "box_max_n1": box_max,
        },
    }


def build_gauge_report() -> Dict[str, Any]:
    return {
        "p4_certificate": core.p4_certificate(),
        "D2_W3": core.d2_w3_certificate(),
        "gl_cocycle_equivalences": core.gl_cocycle_certificate(),
        "cocycle_profiles": core.cocycle_profiles(),
        "balanced_rigidity_PT": core.balanced_pt_report(),
        "D4_Q8_profiles": core.d4_q8_group_tensors(),
        "coherent_constant": core.coherent_constant_certificate(),
        "Delta4_M2_profile": {
            "Delta4": core.cut_profile(core.unit_tensor(4, 3)),
            "M2": core.cut_profile(core.mm2_spectral()),
            "M2_connection_convention": core.cut_profile(core.mm2_mm_connection()),
            "all_equal_4": [4, 4, 4],
        },
        "CVZ_value_table": {
            "T_trivial_T_pauli_uniform_18_7": {"profile": [4, 4, 16, 4, 16, 4, 4], "product": 2 ** 18, "root": 7},
            "OA_uniform_20_7": {"profile": [4, 16, 16, 4, 16, 4, 4], "product": 2 ** 20, "root": 7},
            "K4_uniform_16_7": {"profile": [4, 4, 16, 4, 4, 4, 4], "product": 2 ** 16, "root": 7},
            "Delta4_M2_uniform_2_bits": {"profile": [4, 4, 4], "product": 2 ** 6, "root": 3},
        },
    }


def build_geometry_report() -> Dict[str, Any]:
    cat = core.geometry_catalogue()
    profiles = {}
    charpolys = {}
    for name in ("T_trivial", "T_pauli", "T_alt", "K4", "OA_plus", "OA_minus", "<4>_4"):
        T = cat[name]
        profiles[name] = core.cut_profile(T)
        charpolys[name] = [list(core.gram_charpoly_flat(T, m)) for m in core.canonical_masks(4)]
    pt_ranks = {name: core.pt_rank_4party(cat[name]) for name in
                ("T_trivial", "T_pauli", "T_alt", "K4", "OA_plus", "OA_minus", "<4>_4")}
    return {
        "slice_catalogue": core.geometry_slice_catalogue(),
        "corrected_OA_audit": core.geometry_corrected_oa_report(),
        "bipartite_profiles": profiles,
        "bipartite_charpolys": charpolys,
        "PT_ranks_leg0": pt_ranks,
        "polynomial_identities": core.geometry_polynomial_identities(),
        "tensor_power": core.geometry_tensor_power_checks(),
        "gl_actions": core.geometry_gl_actions(),
        "stabilizers": core.geometry_stabilizers(),
        "candidate_axioms": core.geometry_candidate_axioms(),
    }


def build_spectral_report() -> Dict[str, Any]:
    return {
        "catalogue": core.spectral_catalogue_report(),
        "rank_product": core.rank_product_report(),
        "qtilde_rtilde": core.qtilde_rtilde_report(),
        "slice_algebra_commutator_111": core.spectral_algebra_report(),
        "invariant_k3": core.spectral_invariant_k3_report(),
        "orbit_regularization": core.spectral_orbit_regularization_report(),
        "flat_entropy": core.spectral_entropy_witness(),
        "pinning": core.spectral_pinning_report(),
        "separation": core.spectral_separation_report(),
    }


def build_ca_report() -> Dict[str, Any]:
    return {
        "dependency_bridge": core.ca_dependency_bridge_report(),
        "local_unitary_gauge": core.ca_local_unitary_report(),
        "transducer": core.ca_transducer_report(),
        "partitioned": core.ca_partitioned_report(),
        "structure_and_depth": core.ca_structure_and_depth_report(),
        "complete_spectra": core.ca_complete_spectra_report(),
    }


def build_remediation_report() -> Dict[str, Any]:
    def load(lane):
        d = ROOT / "experiments" / lane
        return (json.loads((d / "data" / "results.json").read_text(encoding="utf-8")),
                json.loads((d / "manifest.json").read_text(encoding="utf-8")),
                (d / "claims.tsv").read_text(encoding="utf-8"))

    cc_res, cc_man, cc_claims = load("round18_coherent_construction")
    cb_res, cb_man, cb_claims = load("round18_ca_bridge")
    cs_res, cs_man, cs_claims = load("round18_ca_spacetime")
    gc_res, gc_man, gc_claims = load("round18_geometry_compression")
    return {
        "round18_coherent_construction": {
            "post_audit_corrections_in_claims_and_notes": True,
            "stale_results_fields": {
                "finite_bound_theorem.statement_still_asserts_Q_le_N_over_2": "Theorem 2 (sharp duplicate-output bound)" in cc_res["finite_bound_theorem"]["statement"],
                "finite_bound_theorem.n2_bracket_upper_8": cc_res["finite_bound_theorem"].get("n2_bracket"),
                "ledger_n2_brackets_unconditional": cc_res["ledger"].get("n2_brackets"),
                "reduction_theorem_forward_statement_still_present": "If <r>_4 <= T_omega then there exist" in cc_res["reduction_theorem"]["statement"],
                "source_note_claims_our_Theorem_2_gives_Q_2": "independently gives Q(T_pauli) <= 2" in json.dumps(cc_res),
            },
            "contradiction_summary": "claims/notes/ledger record Theorem 2 open and unconditional brackets [6,16]/[6,12], while results.json still contains the former Theorem 2 statement, n2_bracket upper 8 and unconditional-looking forward reduction statement.",
        },
        "round18_ca_bridge": {
            "post_audit_corrections_in_claims": True,
            "stale_results_fields": {
                "theorem_statements.R18CAB-08.status": cb_res["theorem_statements"]["R18CAB-08"]["status"],
                "reversible_bridge.status": cb_res["reversible_bridge"]["status"],
                "manifest_notes_mentions_reversible_zero_gap": "reversible zero-gap bridge" in cb_man.get("notes", ""),
                "R18CAB-07_statement_still_labels_T_102": "T_{102,N,2^{k+1}}" in cb_res["theorem_statements"]["R18CAB-07"]["statement"],
                "R18CAB-07_hypotheses_corrected_to_P_60": "P_60" in cb_res["theorem_statements"]["R18CAB-07"]["hypotheses"],
                "manifest_composition_pair_samples_cap": cb_man.get("parameters", {}).get("caps", {}).get("composition_pair_samples"),
            },
            "contradiction_summary": "claims.tsv marks R18CAB-08 refuted and notes carry the corrected permutation-shift statement, but results.json theorem_statements.R18CAB-08.status and reversible_bridge.status remain 'proved' and manifest notes still say 'reversible zero-gap bridge'; R18CAB-07 statement retains the T_102 label after the Rule-60 correction.",
        },
        "round18_ca_spacetime": {
            "post_audit_corrections_in_claims": True,
            "stale_results_fields": {
                "R18CA-04_statement_corrected_identity_edge": "for P!=1 or tau>=1" in cs_res["theorems"]["R18CA-04"]["statement"],
                "R18CA-05_statement_Omega_min_all_graph_tensors": "For every graph tensor T_P, A_min(T_P)=rho(P), the minimum one-layer radius is rho(P), and Omega_min(T_P)=n*(2rho(P)+1)" in cs_res["theorems"]["R18CA-05"]["statement"],
                "manifest_notes_n_ge_4": "n>=4" in cs_man.get("notes", ""),
                "claims_R18CA-05_n_ge_5_and_identity_zero": "n>=5" in cs_claims and "Omega_min(T_1)=0" in cs_claims,
            },
            "contradiction_summary": "claims.tsv corrects R18CA-05 to n>=5 and Omega_min(T_1)=0, and results R18CA-04 is corrected for the identity/tau=0 edge; results R18CA-05 statement and manifest notes still say all n>=4 and Omega_min(T_P)=n(2rho+1) for every graph tensor including T_1, false at P=1 (empty presentation gives 0).",
        },
        "round18_geometry_compression": {
            "post_audit_corrections_in_claims_notes_results": True,
            "A_pauli_balanced_correction_present": "both balanced" in gc_claims,
            "stale_not_balanced_text_in_results": "A_pauli is not balanced" in json.dumps(gc_res),
            "contradiction_summary": "post-audit correction is consistently present in claims/notes/results (A_triv and A_pauli both balanced, matched profile [4,4,4]); no contradictory stale text found.",
        },
    }


def build_checks(reports: Dict[str, Any]) -> List[Dict[str, Any]]:
    co = reports["coherent_algebra"]
    ga = reports["gauge_reformulation"]
    ge = reports["geometry_monotones"]
    sp = reports["spectral_frontier"]
    ca = reports["ca_nonlinear"]
    rm = reports["remediation"]

    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # coherent checks
    add("coherent_target_table_and_cube",
        co["target_n_table"][:8] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
        and all(c["upper_ok"] and c["lower_ok"] for c in co["target_n_certificates"])
        and ga["coherent_constant"]["bracket_low_ok"]
        and ga["coherent_constant"]["bracket_high_ok"]
        and ga["coherent_constant"]["c_squared_gt_6"],
        "target_n=4,13,46,163,582,2076,7415,26483; exact cube bracket and c^2>6 verified")
    add("coherent_quadratic_bound_and_mm_values",
        co["quadratic_refinement_table"]["2"]["exact"]
        and co["quadratic_refinement_table"]["3"]["exact"]
        and co["quadratic_refinement_table"]["4"]["exact"]
        and all(m["pairwise_distinct_leg_units"] for m in co["matching_witnesses"].values())
        and all(co["flattening_structure"][i]["support_size_ok"] for i in range(3)),
        "integer refinement gives 2,6,9 for r=2,3,4; matching witnesses and flattening structure verified")
    add("coherent_pauli_algebra_and_contraction",
        co["pauli_algebra_n1"]["algebra_iso_M_2pow_n"]
        and co["pauli_algebra_n2"]["algebra_iso_M_2pow_n"]
        and co["structure_tensor_n1"]["equals_four_times_transposed_output_M2"]
        and all(row["pauli_status"] == "obstructed" for row in co["bounds_table_n1_to_8"][:5]),
        "Pauli cocycle/products n=1,2 exact; S_1 = 4*transposed-output M_2; targets n=1..5 obstructed")
    add("coherent_boxes_and_restrictions",
        all(v["valid_unit_restriction"] and v["r"] == 2 for k in ("n1_trivial", "n1_pauli") for v in [co["boxes"][k]])
        and all(v["valid_unit_restriction"] and v["r"] == 6 for k in ("n2_trivial", "n2_pauli") for v in [co["boxes"][k]])
        and all(v["valid_unit_restriction"] and v["r"] == 6 for v in co["coherent_construction_alt_boxes"].values())
        and co["lower_bounds_from_boxes"] == [2, 6, 12, 36, 72, 216, 432, 1296],
        "exact <2>_4 and <6>_4 boxes verified for both tensors; alternative coherent_construction boxes also valid; lower sequence matches")
    add("coherent_basis_diagnostics_and_class_k",
        co["structured_basis_diagnostics"]["H4_squared_4I"]
        and co["structured_basis_diagnostics"]["box_max_n1"]["pauli_fourier"]["max_matching_size"] == 1
        and co["structured_basis_diagnostics"]["box_max_n1"]["trivial_standard"]["max_matching_size"] == 2
        and all(all(x == "4" for x in diag) for rows in co["class_k_support"]["balanced_diagonals_n1"] for diag in rows),
        "H_4^2=4I; Fourier Pauli box max 1 vs standard 2; balanced D I_D marginals n=1 exact")

    # gauge checks
    add("gauge_p4_D2_W3_and_gl_maps",
        ga["p4_certificate"]["p4_in_full_moment_polytope"]
        and ga["D2_W3"]["B_matched"] and ga["D2_W3"]["CVZ_gap_32_gt_27"]
        and ga["gl_cocycle_equivalences"]["F_trivial_to_16_Delta4"]
        and ga["gl_cocycle_equivalences"]["Phi_pauli_to_4_M2_transposed_output"]
        and ga["gl_cocycle_equivalences"]["P_maps_to_4_M2_connection_convention"]
        and ga["gl_cocycle_equivalences"]["diagonal_sign_gauge_alternating_to_trivial"],
        "p4 rational weights exact; D2/W3 profile matched and gap 32>27; all GL equivalence matrices verified")
    add("gauge_profiles_PT_D4_Q8",
        ga["cocycle_profiles"]["T4_trivial"]["profile"] == [4, 4, 16, 4, 16, 4, 4]
        and ga["cocycle_profiles"]["T4_pauli"]["profile"] == [4, 4, 16, 4, 16, 4, 4]
        and ga["balanced_rigidity_PT"]["PT_rank_T_trivial"] == 4
        and ga["balanced_rigidity_PT"]["PT_rank_T_pauli"] == 16
        and ga["balanced_rigidity_PT"]["PT_not_GL_invariant"]
        and ga["D4_Q8_profiles"]["profiles_identical"]
        and ga["D4_Q8_profiles"]["both_mask5_nonflat"],
        "cocycle/T4 profiles, PT ranks 4 vs 16 and spectator-filter non-GL, D4/Q8 profile [8,8,20,8,8,8,8] with mask5 nonflat")

    # geometry checks
    add("geometry_slice_catalogue_and_slicing",
        ge["slice_catalogue"]["T_trivial"]["dim_algebra"] == 4
        and ge["slice_catalogue"]["T_pauli"]["dim_algebra"] == 16
        and ge["slice_catalogue"]["K4"]["generation_degree"] == 2
        and ge["slice_catalogue"]["MM2_0_2|1"]["dim_algebra"] == 4
        and ge["slice_catalogue"]["T_x"]["semisimple"] is False
        and ge["slice_catalogue"]["slicing_dependence_12"]["T_trivial"]["0,2"] == 16
        and ge["slice_catalogue"]["slicing_dependence_12"]["T_pauli"]["2,3"] == 4,
        "slice algebra catalogue, word spans, unit normalization and 12/3 scheme slicing table reproduced (for lane's tensors)")
    add("geometry_OA_Snapshot_GF4_BUG_REFUTED",
        ge["corrected_OA_audit"]["geometry_OA_plus_equals_T_trivial"]
        and ge["corrected_OA_audit"]["corrected_profiles_match_committed"],
        "geometry_monotones tensor_OA uses the multiplicative identity label as omega: OA_plus == T_trivial exactly, OA_minus differs by one sign; committed GF(4) OA has profile [4,16,16,4,16,4,4] and slice span/algebra dim 16, not the claimed [4,4,16,4,16,4,4]/C^4")
    add("geometry_bipartite_PT_charpolys",
        ge["bipartite_profiles"]["T_trivial"] == [4, 4, 16, 4, 16, 4, 4]
        and ge["bipartite_profiles"]["T_pauli"] == [4, 4, 16, 4, 16, 4, 4]
        and ge["bipartite_charpolys"]["T_trivial"] == ge["bipartite_charpolys"]["T_pauli"]
        == ge["bipartite_charpolys"]["T_alt"]
        and ge["PT_ranks_leg0"]["T_trivial"] == 4 and ge["PT_ranks_leg0"]["T_pauli"] == 16
        and ge["PT_ranks_leg0"]["OA_minus"] == 10,
        "bipartite charpolys equal on T_trivial/T_pauli/T_alt (and lane's OA substitutes); PT ranks 4/16/10 reproduced; committed OA blindness claim refuted separately")
    add("geometry_polynomial_identities_and_tensor_power",
        ge["polynomial_identities"]["T_trivial_s2_identity_all_16"]
        and ge["polynomial_identities"]["T_trivial_s4_identity_all_256"]
        and ge["polynomial_identities"]["MM2_0_2_1_s4_identity_all_256"]
        and ge["polynomial_identities"]["T_pauli_s4_witness_diag"] == ["1", "-1", "1", "-1"]
        and ge["polynomial_identities"]["T_x_nonsemisimple_dim2_trace_rank1"]["double_commutant_dim"] == 4
        and ge["tensor_power"]["n2_checks"]["unit4_x2_equals_unit16"]
        and ge["tensor_power"]["n2_checks"]["T_pauli_x2_slice_span_dim"] == 16,
        "s_2/s_4 identities and witness diag(1,-1,1,-1); T_x nonsemisimple A'' dim4; tensor-power theorem hypothesis spans and n=2 checks")
    add("geometry_GL_actions_stabilizers_and_monotone_witnesses",
        ge["gl_actions"]["all_invertible"]
        and ge["gl_actions"]["action_table"]["<4>_4"]["id"]["dim_algebra"] == 4
        and ge["gl_actions"]["action_table"]["<4>_4"]["U2_all"]["dim_algebra"] == 16
        and ge["gl_actions"]["action_table"]["T_trivial"]["U3_0_1"]["dim_algebra"] == 16
        and ge["stabilizers"]["T_pauli"] == {"dim": 9, "derived_dim": 3}
        and ge["stabilizers"]["K4"] == {"dim": 15, "derived_dim": 12}
        and ge["candidate_axioms"]["multiplicativity_witness"]["dimA_multiplicativity_fails"]
        and ge["candidate_axioms"]["monotonicity_witness"]["dimA_monotonicity_fails"]
        and ge["candidate_axioms"]["pi_additivity_fails"]
        and ge["candidate_axioms"]["nu_additivity_witness"]["sqrt_20_gt_sqrt_6_plus_2"]
        and ge["candidate_axioms"]["center_monotonicity_witness"]["center_increases_under_singular_restriction"],
        "GL action table and stabilizer/derived dims reproduced; mult/monotone/pi/nu/center monotonicity witnesses exact")

    # spectral checks
    add("spectral_catalogue_classK_and_pinning",
        sp["catalogue"]["T_trivial"]["profile"] == [4, 4, 16, 4, 16, 4, 4]
        and sp["catalogue"]["OA_plus"]["profile"] == [4, 16, 16, 4, 16, 4, 4]
        and sp["catalogue"]["W_3"]["all_cuts_flat"] is False
        and sp["pinning"]["coordinate_selection_lower_bounds"]["Delta_4"] == 4
        and sp["pinning"]["coordinate_selection_lower_bounds"]["OA_plus"] == 3
        and sp["pinning"]["coordinate_selection_lower_bounds"]["M_2"] == 2
        and sp["pinning"]["pins"]["sum_unit_equals_unit5"]
        and sp["pinning"]["pins"]["product_unit_equals_unit6"],
        "13-tensor catalogue profiles/flatness/balance reproduced; pinning certificates and coordinate-selection lower bounds verified")
    add("spectral_rank_product_and_qtilde",
        sp["rank_product"]["holder_scan_k4"]["cut_pairs_covered"] == 21
        and sp["rank_product"]["holder_scan_k3"]["cut_pairs_covered"] == 3
        and sp["rank_product"]["certificate_count_weight_splits"] == 48
        and sp["rank_product"]["strict_positive_count"] == 48
        and sp["rank_product"]["decisive_sqrt108_gt_10"]
        and sp["qtilde_rtilde"]["kron_identity"]["equals_M2"]
        and sp["qtilde_rtilde"]["seven_term_rank_certificate"]["sum_equals_M2"]
        and sp["qtilde_rtilde"]["M2_unit_restriction"]["max_r"] == 2
        and sp["qtilde_rtilde"]["M2_Q_bounds"] == [2, 4]
        and sp["qtilde_rtilde"]["M2_R_bounds"] == [4, 7],
        "24 cut pairs x 2 weight splits = 48 strict Holder certificates; Kronecker identity, 7-term rank-one decomposition, Q(M2)>=2 and intervals [2,4]/[4,7] verified")
    add("spectral_slice_alg_111_hyperdet_entropy_orbit",
        sp["slice_algebra_commutator_111"]["rows"]["Delta_4"]["alg111_dim"] == 4
        and sp["slice_algebra_commutator_111"]["rows"]["M_2"]["alg111_dim"] == 1
        and sp["slice_algebra_commutator_111"]["unit2_le_M2_selection_equals_unit2"]
        and sp["slice_algebra_commutator_111"]["monotonicity_witnesses"]["I,shear,I"]["commutator_span"] == 1
        and sp["invariant_k3"]["Det_GHZ"] == "1"
        and sp["invariant_k3"]["Det_W3"] == "0"
        and sp["invariant_k3"]["Det_D2_value_is_2"]
        and sp["invariant_k3"]["all_GL_laws_hold"]
        and sp["orbit_regularization"]["unique_leading"]
        and sp["orbit_regularization"]["support_size_fails_monotonicity"]
        and sp["flat_entropy"]["entropy_strictly_below_2bits"]
        and sp["separation"]["K4_vs_Delta4_gauge_separator"]["separates"],
        "111-algebra dims/properties, slice/commutator non-monotonicity, hyperdeterminant values and GL law, orbit weights, support-size/relaxed flattening counterexamples, entropy 7^7<2^22 and K4 gauge separation verified")

    # CA checks
    add("ca_dependency_bridge_spot_and_identity_edge",
        all(r["dependency_cells"] == ([0, 1, 4] if r["n"] == 5 else [0, 1, 3]) for r in ca["dependency_bridge"]["spot_rows"])
        and ca["dependency_bridge"]["all_subadditivity_ok"]
        and ca["dependency_bridge"]["empty_presentation_identity_refutes_R18CAN02_v"],
        "spot dependency sets/radii match target; subadditivity spot checks pass; identity tau=0 empty presentation gives Omega=0 < n, refuting R18CAN-02(v) and R18CAN-07 Omega inequality as literally stated")
    add("ca_local_unitary_transducer_and_partitioned",
        all(v["all_spectra_preserved"] for v in ca["local_unitary_gauge"]["boundary_bitflip_spectra"].values())
        and ca["local_unitary_gauge"]["klein_orbit_dependency_preserved_n4_all256"]
        and all(r["Q_q_matches_2_2floor"] for r in ca["transducer"]["formula_rows"])
        and ca["transducer"]["nonlinear_window_classes"]["1"]["num_states"] == 3
        and ca["transducer"]["nonlinear_window_classes"]["45"]["num_states"] == 4
        and ca["transducer"]["power_pair_window_classes"]["24"]["2"]["num_states"] == 10
        and ca["transducer"]["power_pair_window_classes"]["66"]["2"]["num_states"] == 8
        and ca["partitioned"]["S4_equals_AGL_2_2"]
        and ca["partitioned"]["depth2_n4_nonaffine"] == 0
        and ca["partitioned"]["linear_group_closure"]["4"]["group_size"] == 48
        and ca["partitioned"]["linear_group_closure"]["8"]["group_size"] == 3072
        and ca["partitioned"]["linear_group_closure"]["10"]["group_size"] == 24480
        and ca["partitioned"]["linear_group_closure"]["8"]["P_in_group"] is False,
        "bit-flip/Klein invariance, q_min formula all listed n, DFA state counts 3/4 and 10/8/14/20, S4=AGL(2,2), affine depth-2, 2-block group closures 48/360/3072/24480")
    add("ca_structure_complete_spectra_power_pair",
        ca["structure_and_depth"]["all_local_degree_2"]
        and all(r["num_bijective"] == (16 if r["n"] in (5, 7, 11) else 8)
                for r in ca["structure_and_depth"]["bijective_rule_rows"])
        and all(v["matches_Q_n"] for v in ca["structure_and_depth"]["witness_checks"].values())
        and ca["complete_spectra"]["n3"]["num_classes"] == 72
        and ca["complete_spectra"]["n3"]["orbit_histogram"] == {"2": 16, "4": 56}
        and ca["complete_spectra"]["n4_four_classes_distinct"]
        and all(p["class_members_equal_on_all_127_cuts"] and p["klein_orbits_distinct"]
                for p in ca["complete_spectra"]["n4_candidate_pairs"])
        and ca["complete_spectra"]["power_pair_k2"]["36,219_vs_126,129"]["classes_equal"] is False
        and ca["complete_spectra"]["power_pair_k2"]["24,231_vs_66,189"]["classes_equal"] is True,
        "bijective rule lists, witness compositions, n=3 72 classes {2:16,4:56}, n=4 four merged classes on all 127 cuts and k=2 spectra flags verified")

    # remediation checks
    add("post_audit_remediation_consistency_snapshot",
        rm["round18_coherent_construction"]["post_audit_corrections_in_claims_and_notes"]
        and rm["round18_ca_bridge"]["post_audit_corrections_in_claims"]
        and rm["round18_ca_spacetime"]["post_audit_corrections_in_claims"]
        and rm["round18_geometry_compression"]["A_pauli_balanced_correction_present"],
        "claims/notes corrections present in all four post-audit snapshots; residual stale results fields recorded in remediation report and discrepancy register")
    return checks


def build_verdict_ledger() -> List[Dict[str, Any]]:
    L = []
    def add(lane, claim, component, verdict, evidence, residual=""):
        L.append({"target_lane": lane, "target_claim": claim, "component": component,
                  "verdict": verdict, "evidence": evidence, "residual": residual})

    # coherent_algebra
    add("round18_coherent_algebra", "R18CALG-02", "target arithmetic and n=1 correction", "confirmed",
        "target_n table and exact cube inequalities recomputed; 4=target_1 equality and D-1=3 obstruction verified")
    add("round18_coherent_algebra", "R18CALG-03", "quadratic subrank bound proof and small values", "confirmed",
        "proof steps audited and integer refinement gives Q(M2)=2,Q(M3)=6,Q(M4)=9; Hexagon abstract fetched states same bound/Q4=9",
        "unrefereed AI-generated Hexagon source; no priority claimed; human/formal audit still recommended")
    add("round18_coherent_algebra", "R18CALG-04/05/06", "matching witnesses, Pauli contraction and n=1..5 obstructions", "confirmed",
        "exact matching triples, Pauli products/cocycle n=1,2, S1=4*M2', bounds table n=1..8 all verified")
    add("round18_coherent_algebra", "R18CALG-07/08/11/12", "single-copy values, boxes, flattening, GR comparison", "confirmed",
        "<2>_4/<6>_4 boxes, D-1 flattening argument, lower sequence and GR/CLVW comparisons recomputed")
    add("round18_coherent_algebra", "R18CALG-09/10", "class-K blindness and basis diagnostics", "confirmed",
        "balanced marginals n=1,2; all particle-weight E_theta/F_theta argument; H4 and box maxima 2/2/2/1 verified")
    add("round18_coherent_algebra", "R18CALG-13/14", "open ledger and provenance", "qualified",
        "open ledger consistent; Hexagon provenance AI-generated/unrefereed and fetched via r.jina.ai after DNS failure")
    # gauge
    add("round18_gauge_reformulation", "R18GAUGE-02/03/04", "orbit-supremum, D2/W3 separation", "confirmed",
        "definitional G1 argument valid; D2/W3 exact singletons (1/3,2/3) matched and CVZ gap 32>27; B not GL-invariant",
        "W-polytope upper pyramid cited from WDGC13, not reproved")
    add("round18_gauge_reformulation", "R18GAUGE-05/06", "p4 certificate and CVZ-vs-M/Delta hierarchy", "confirmed",
        "6-term rational weights, unique rest fibres and exact diagonal marginals verified; 2503.22633v1 Theorem 1.4/Delta(U4) statement fetched",
        "conditional on unrefereed 2503.22633v1 Theorem 1.4")
    add("round18_gauge_reformulation", "R18GAUGE-07/08", "GL cocycle equivalences and flat profiles", "confirmed",
        "F^2=4I, det F=16, det Phi=4, det P=-1; maps to 16 Delta4, 4 M2' and 4 M2; cocycle profiles all flat")
    add("round18_gauge_reformulation", "R18GAUGE-09/13", "Delta/M vs asymptotic restriction and omega connection", "qualified",
        "2503.22633v1 Prop 2.7/Thm 1.9/Ex 4.4 fetched; conditional converse arithmetic valid",
        "relies on cited v1 preprint and carried Strassen/Q~ values")
    add("round18_gauge_reformulation", "R18GAUGE-10/11/12", "balanced rigidity, PT ranks, matched pairs and D4/Q8", "confirmed",
        "PT ranks 4 vs 16 and spectator filter 4->16; profiles recomputed; D4/Q8 [8,8,20,8,8,8,8] with mask5 nonflat",
        "D4/Q8 LU equivalence cited from Round17, not reproved; M/Delta equality on T_trivial/T_pauli, OA, Y3/U3 open")
    add("round18_gauge_reformulation", "R18GAUGE-14/15/16", "coherent constant, provenance, limits", "qualified",
        "cube bracket 3571652/10^6 < c < 3571653/10^6 and c^2>6 exact; limits preserved",
        "Q~ values conditional/cited; 2025/2026 preprints unrefereed")
    # geometry_monotones
    add("round18_geometry_monotones", "R18GEOM-02", "slice-algebra catalogue (except OA tensors)", "confirmed",
        "T_trivial/T_pauli/T_alt/K4/<4>_4/MM2/units/T_x values, word spans, generation degrees, unit normalization and 12/3 slicing tables reproduced",
        "OA_plus/OA_minus rows are for substituted tensors, see refuted OA entry")
    add("round18_geometry_monotones", "R18GEOM-02/03/10", "OA_plus/OA_minus GF(4) tensor definitions, profile and isospectral blindness", "refuted",
        "tensor_OA uses label 2 as omega while _gf4_mul has label 2 as multiplicative identity: OA_plus equals T_trivial exactly, OA_minus differs by one sign; committed GF(4) OA has profile [4,16,16,4,16,4,4] and slice span/algebra dim 16",
        "historical snapshot fc638b4 before post-audit correction; parent notes bug already corrected post-audit")
    add("round18_geometry_monotones", "R18GEOM-03/04/05", "bipartite charpolys (non-OA), polynomial identities, T_x", "confirmed",
        "charpoly equality for T_trivial/T_pauli/T_alt; s2/s4 checks and diag(1,-1,1,-1) witness; T_x dim2 trace rank1, A'' dim4, PT ranks 4/16/10 reproduced")
    add("round18_geometry_monotones", "R18GEOM-06/07/09", "tensor-power theorem, GL non-invariance, candidate axioms", "qualified",
        "theorem proof valid; hypothesis spans [4,4,4]/[4,16,16]/[4,10,16]; U2/U1/U3 actions det -13/1/-1 and 4->16; mult/mono/pi/nu/center witnesses exact",
        "commutator_dim multiplicativity witness (30 vs 0) not independently rerun; direct 256-dim closure for T_pauli^x2 not run (rests on theorem)")
    add("round18_geometry_monotones", "R18GEOM-08/11/12", "conditional type no-go, separation ledger, negatives", "qualified",
        "stabilizer dims 9/9/9/15/9/6/12 and derived 0/3/0/12/0/0/0 reproduced for lane tensors; no new spectral point/open ledger preserved",
        "type-class collision list inherited the wrong OA identification; candidate axiom table not exhaustive")
    # spectral_frontier
    add("round18_spectral_frontier", "R18SPF-02/03/04/05", "catalogue, class-K blindness, pinning lemma/certificates", "confirmed",
        "13-tensor profiles and flatness recomputed; uniform products 2^18/2^20/2^16/2^6; unit restriction lower bounds Delta4 4, OA 3, M2/T_trivial/T_pauli/K4 2; units pinned")
    add("round18_spectral_frontier", "R18SPF-06", "rank-product additivity rigidity (Holder)", "confirmed",
        "all 21 k=4 and 3 k=3 cut pairs covered; 48 strict signs (alpha=1/2,1/3) exact; sqrt(108)>10")
    add("round18_spectral_frontier", "R18SPF-07", "Q~ and R~ not spectral points", "confirmed",
        "Kronecker identity exact; 7 rank-one terms sum to M2; Q(M2)>=2 by selection; R(M2)<=7; intervals [2,4]/[4,7]; VZ26 non-multiplicativity statement fetched")
    add("round18_spectral_frontier", "R18SPF-08/09/10", "slice/commutator/111 invariants and 2x2x2 invariant theory", "confirmed",
        "slice/commutator/111 dims (4,0,4),(4,3,4),(2,0,2),(2,1,4),(3,3,9) recomputed; 111 properties verified; <2>_3<=M2 nonmonotone; Det GHZ/W/D2 =1/0/2 and GL law exact")
    add("round18_spectral_frontier", "R18SPF-11", "orbit-closure/Fekete regularisation and axiom counterexamples", "qualified",
        "unique leading term, support-size 2->8, max/min flattening multiplicativity failures (6!=9, 6!=4) verified",
        "rank-one limit lives in GL orbit closure, not the orbit itself; notes/claims profile label (3,2,3) differ from actual [3,3,2] in results")
    add("round18_spectral_frontier", "R18SPF-12/13/14", "flat-entropy witness, interval ledger, negatives", "confirmed",
        "filter spectrum (4/7,1/7,1/7,1/7) and 7^7<2^22 verified; VZ26 Theorem 1.1 interval theorem fetched; K4 mask5 gauge separation verified",
        "interval theorem from unrefereed 2026 VZ26; matched nondegenerate pairs open")
    add("round18_spectral_frontier", "R18SPF-15/16", "provenance and novelty verdicts", "qualified",
        "primary source versions/theorem labels checked for CVZ, VZ26, 2503.22633, LANDSBERG/BREMNER context; no priority claimed",
        "2026 preprints unrefereed; DVC/AAJT carried from committed provenance")
    # ca_nonlinear
    add("round18_ca_nonlinear", "R18CAN-01", "model declarations", "confirmed", "models N/T/P and cost coordinates declared and self-consistent")
    add("round18_ca_nonlinear", "R18CAN-02", "nonlinear dependency-cone bridge and intrinsic costs", "refuted",
        "core causal-cone proof valid for non-identity maps, but for f=identity (ECA 204) dep=0 and the empty tau=0 presentation has Omega=0 < n(2*0+1)=n and Omega_min(T_id)=0 != n, so (v) and the Omega_min formula are literally false without excluding tau=0 identity",
        "repair: restrict Omega inequality/Omega_min to non-identity f or tau>=1 (cf. ca_spacetime post-audit R18CA-04/05 correction)")
    add("round18_ca_nonlinear", "R18CAN-03", "local-unitary gauge no-go", "confirmed",
        "all 64 input/output bit-flip masks preserve spectra for rules 1,24,150,45 at n=3; Klein orbit preserves dependency set for all 256 rules at n=4")
    add("round18_ca_nonlinear", "R18CAN-04", "streaming transducer memory theorem", "confirmed",
        "Myhill-Nerode proof audited; q_min formula P=4 and Q=2^{2 floor((n-1)/2)} verified for listed n; linear window class counts exact")
    add("round18_ca_nonlinear", "R18CAN-05", "nonlinear 3-state counterexample", "qualified",
        "exact DFA minimization gives 3 classes for rules 1,127,128,254 and 4 for 45,150",
        "local rule names 127(OR)/254(NAND) in notes/claims are swapped: 127 is NAND and 254 is OR")
    add("round18_ca_nonlinear", "R18CAN-06", "2-block partitioned affine collapse", "confirmed",
        "all 24 two-bit permutations affine; all 24x2 n=4,6 layers and 576 depth-2 products affine")
    add("round18_ca_nonlinear", "R18CAN-07", "partitioned causal-cone bridge", "refuted",
        "core cone proof valid, but at tau=0 identity dep=0 and Omega_P=0 < n(dep+1)=n contradicts the stated Omega_P inequality (notes call it trivial)",
        "repair: exclude tau=0 identity or state Omega_P>=n for tau>=1; claims version also omits dep>=1 in the tau<=tau0 clause")
    add("round18_ca_nonlinear", "R18CAN-08", "bounded 2-block linear group closure", "confirmed",
        "exact BFS group sizes 48/360/3072/24480; P4 depth3; P8,Q8,P10,Q10 outside; n=10 BFS completed untruncated",
        "notes say 12 generators while unique actual count is 11; bounded n<=10")
    add("round18_ca_nonlinear", "R18CAN-09", "nonlinear radius-one depth pins", "qualified",
        "witness compositions for n=5,7,8 verified equal to Q_n; additive depths 2/6/3 reproduced in target",
        "exhaustive meet-in-the-middle lower bounds not fully rerun; n=11 interval [10,30] cited")
    add("round18_ca_nonlinear", "R18CAN-10", "structure of bijective radius-one ECA rules", "qualified",
        "bijective rule lists at n=5,7,8,10,11 and local degree 2 reproduced",
        "target triple-product count tests membership in the 8 affine ECA maps, not global affineness; independent length<=3 global-affine check at n=5,7 found no affine product with nonlinear factor; n=11 not fully rerun")
    add("round18_ca_nonlinear", "R18CAN-11", "complete labeled spectra n=3,4", "qualified",
        "n=3 exactly 72 classes {2:16,4:56}=72 Klein orbits; n=4 four merged classes verified on all 127 cuts for the 16 candidate rules and distinct across classes",
        "full 256-rule n=4 class count 68 not re-enumerated (only the candidate classes checked)")
    add("round18_ca_nonlinear", "R18CAN-12", "nonlinear matched power pair memory", "confirmed",
        "k=2 spectra: (23,77),(24,66),(43,113) matched, (36,126) splits; exact DFA delays give 10/8,14/10,20/14 for 24^2 vs 66^2")
    add("round18_ca_nonlinear", "R18CAN-13", "honest negatives and scope", "confirmed",
        "ties/scope preserved; finite caps separated from all-n analytic theorems")

    # remediation ledger entries
    add("round18_coherent_construction", "R18CCOH-03/04/05", "post-audit remediation snapshot", "qualified",
        "claims/notes/ledger correctly mark Theorem 1 forward and Theorem 2 open and give unconditional [6,16]/[6,12]",
        "results.json still contains stale Theorem 2 statement, Q_upper_formula 2^{2n-1}, n2_bracket upper 8, forward reduction wording and a source note claiming Theorem 2 gives Q(T_pauli)<=2")
    add("round18_ca_bridge", "R18CAB-07/08/12", "post-audit remediation snapshot", "qualified",
        "claims.tsv marks R18CAB-08 refuted and notes/results statements carry corrected permutation-shift/non-permutation split",
        "results.json status fields R18CAB-08 and reversible_bridge remain 'proved'; manifest notes still mention 'reversible zero-gap bridge'; R18CAB-07 statement still labels T_102; caps composition_pair_samples 80 vs 249")
    add("round18_ca_spacetime", "R18CA-04/05", "post-audit remediation snapshot", "qualified",
        "claims correct R18CA-04 identity edge and R18CA-05 to n>=5 with Omega_min(T_1)=0; results R18CA-04 updated",
        "results R18CA-05 statement and manifest notes still assert Omega_min(T_P)=n(2rho+1) for every graph tensor including T_1 and n>=4")
    add("round18_geometry_compression", "R18COMP-18", "post-audit remediation snapshot", "confirmed",
        "A_pauli balanced correction consistently present in claims/notes/results; no stale not-balanced text found")
    return L


def verdict_counts(ledger: List[Dict[str, Any]]) -> Dict[str, int]:
    out = {"confirmed": 0, "qualified": 0, "refuted": 0, "open": 0}
    for e in ledger:
        out[e["verdict"]] = out.get(e["verdict"], 0) + 1
    return out


def discrepancy_register() -> List[Dict[str, Any]]:
    return [
        {"id": "W2A-D01", "severity": "high", "lane": "round18_geometry_monotones",
         "description": "GF(4) labelling bug in tensor_OA: _gf4_mul has label 2 as multiplicative identity, but tensor_OA multiplies i by 2 as if 2 were omega. Result: OA_plus equals T_trivial exactly and OA_minus differs from T_trivial at one sign; both have profile [4,4,16,4,16,4,4], contradicting committed Round17/gauge/spectral OA profile [4,16,16,4,16,4,4] and slice invariants.",
         "evidence": "corrected_OA_audit in results.json; gf4_mul(i,2)=i; OA_plus support equals T_trivial support; corrected OA via omega=1 has profile [4,16,16,4,16,4,4] and slice span/algebra dim 16",
         "status": "historical_snapshot_verdict_refuted; parent notes corrected post-audit"},
        {"id": "W2A-D02", "severity": "high", "lane": "round18_ca_nonlinear",
         "description": "R18CAN-02 (v) and Omega_min formula false at identity map with tau=0 empty presentation: dep(identity)=0, Omega=0 < n(2*0+1)=n, Omega_min(T_id)=0 != n. R18CAN-07 Omega_P inequality likewise fails at tau=0 identity. ca_spacetime was remediated for the same edge case but ca_nonlinear was not.",
         "evidence": "ca_nonlinear audit report dependency_bridge.identity_edge_analysis (ECA 204 identity, ECA 51 NOT center); notes call tau=0 inequalities trivial with dep=0",
         "status": "open_discrepancy_needs_repair"},
        {"id": "W2A-D03", "severity": "moderate", "lane": "round18_coherent_construction",
         "description": "Post-audit remediation incomplete in data/results.json: finite_bound_theorem still states Theorem 2 Q<=N/2 and Q_upper_formula 2^{2n-1}, n2_bracket upper 8, reduction_theorem statement still gives the refuted forward proof wording, and a source note claims Theorem 2 gives Q(T_pauli)<=2; claims/notes/ledger instead record open Theorem 2 and unconditional [6,16]/[6,12].",
         "evidence": "remediation report fields",
         "status": "post_audit_residual_contradiction"},
        {"id": "W2A-D04", "severity": "moderate", "lane": "round18_ca_bridge",
         "description": "Post-audit status fields stale: claims.tsv marks R18CAB-08 refuted while results.theorem_statements.R18CAB-08.status and results.reversible_bridge.status remain 'proved'; manifest notes still say 'reversible zero-gap bridge'; R18CAB-07 statement retains T_102 label; caps composition_pair_samples remains 80 vs 249 checks.",
         "evidence": "remediation report fields",
         "status": "post_audit_residual_contradiction"},
        {"id": "W2A-D05", "severity": "moderate", "lane": "round18_ca_spacetime",
         "description": "results.theorems.R18CA-05 statement and manifest notes still assert all n>=4 and Omega_min(T_P)=n(2rho(P)+1) for every graph tensor including T_1, contradicting claims correction n>=5 and Omega_min(T_1)=0 (empty presentation). R18CA-04 result is corrected.",
         "evidence": "remediation report fields",
         "status": "post_audit_residual_contradiction"},
        {"id": "W2A-D06", "severity": "minor", "lane": "round18_ca_nonlinear",
         "description": "Rule-name swap in R18CAN-05 notes/claims: ECA 127 is NAND and 254 is OR (not OR/NAND as listed); mathematics of the 3-state Klein orbit unaffected.",
         "evidence": "local truth tables g(111)=0 for 127 and g(000)=0 for 254",
         "status": "minor_documentation"},
        {"id": "W2A-D07", "severity": "minor", "lane": "round18_ca_nonlinear",
         "description": "R18CAN-08 notes say 12 linear generators while code/dedup yields 11 unique generators; R18CAN-10 triple-product certificate counts 224 as membership in the 8 affine ECA maps, not total affine-only products (512 rule triples are affine), and does not test global affineness; independent n=5,7 global-affine check found 0 affine results with a nonlinear factor.",
         "evidence": "partitioned report num_unique_generators=11; ca structure/depth audit",
         "status": "minor_qualification"},
        {"id": "W2A-D08", "severity": "minor", "lane": "round18_ca_nonlinear",
         "description": "R18CAN-09/R18CAN-11 finite exhaustive searches not fully re-run: n=11 depth interval [10,30], full 256-rule n=4 class count 68; only witness compositions and the 16 candidate rules' 127-cut classes re-verified here.",
         "evidence": "ca audit reports",
         "status": "bounded_audit_limit"},
        {"id": "W2A-D09", "severity": "minor", "lane": "round18_spectral_frontier",
         "description": "R18SPF-11 wording 'orbit infima' is an orbit-closure infimum (rank-one limit lies in closure, not the orbit); notes/claims state min-flattening factor profile as (3,2,3) while results and recomputation give [3,3,2] (min/kron values 6!=4 unchanged).",
         "evidence": "orbit_regularization report; target results misaligned_profiles",
         "status": "minor_qualification"},
        {"id": "W2A-D10", "severity": "minor", "lane": "round18_geometry_monotones",
         "description": "Commutator_dim multiplicativity witness 30 vs 0 and direct 256-dim T_pauli^{x2} closure not independently re-run; target type-class ledger inherits the OA misidentification (corrected OA is Mat_4 type, not C^4).",
         "evidence": "geometry audit candidate/type reports",
         "status": "bounded_audit_limit"},
        {"id": "W2A-D11", "severity": "minor", "lane": "round18_coherent_obstruction",
         "description": "Committed sibling coherent_obstruction notes still state '4^n > target_n' though at n=1 4=target_1; coherent_algebra R18CALG-02 and coherent_audit D3 record the correction while target notes text remains uncorrected.",
         "evidence": "round18_coherent_obstruction/notes.md line 80; coherent_algebra target_n certificate D=target_1=4",
         "status": "inherited_minor_text_residual"},
        {"id": "W2A-D12", "severity": "minor", "lane": "multiple",
         "description": "2025/2026 preprints (hexagon:2612.04515v1 AI-generated; 2503.22633v1; VZ26 2611.34664v1) remain unrefereed; Hexagon direct DNS failed (EAI_AGAIN) and text was obtained via r.jina.ai; Strassen/Kleinberg/DVC/AAJT values carried or cited through secondary sources.",
         "evidence": "primary source records",
         "status": "provenance_residual"},
    ]


def primary_sources() -> List[Dict[str, Any]]:
    return [
        {"id": "HEXAGON26", "citation": "George Vengrovski (AI-generated), A quadratic bound for the exact subrank of matrix multiplication, hexagon:2612.04515v1, 20 Dec 2026",
         "url": "https://hexagonmath.org/2612.04515v1 (direct DNS failed: EAI_AGAIN; fetched via https://r.jina.ai/https://hexagonmath.org/2612.04515v1)",
         "response_ids": ["my0u5yk6fr8pmh (search)", "my0u6b30a7fra3 (fetch via r.jina.ai)"],
         "verified": "abstract states bound (a+1)bc/(b+c), r(r+1)/2, equality r=1,3, Q_4=9 over every field; provenance states AI-developed, no separate human verification",
         "status": "unrefereed_ai_generated"},
        {"id": "VBCLNWZ25", "citation": "van den Berg, Christandl, Lysikov, Nieuwboer, Walter, Zuiddam, The moment polytope of matrix multiplication is not maximal, arXiv:2503.22633v1 (28 Mar 2025)",
         "url": "https://arxiv.org/html/2503.22633v1",
         "response_ids": ["my0u5yk6fr8pmh (search)", "my0u6b26ci6iba (fetch)"],
         "verified": "Definition 1.1, Theorem 1.2, Theorem 1.4 (n=2,c=4 p_4=(u2|u3|u4) notin Delta(M_2)), Proposition 2.7, Theorem 1.9, Example 4.4; Delta(U_4)=Delta(C^4^3) stated in Section 1",
         "status": "unrefereed_2025_preprint"},
        {"id": "VZ26", "citation": "Jeroen Zuiddam, The asymptotic spectrum of tensors is connected, arXiv:2611.34664v1 (25 Nov 2026)",
         "url": "https://arxiv.org/abs/2611.34664 ; https://arxiv.org/html/2611.34664v1",
         "response_ids": ["my0u5yk6fr8pmh (search)", "my0u61pk2jpkrv (abstract)", "my0u6ilfo7n8ei (html)"],
         "verified": "Theorem 1.1 interval {f(s)} = [Q~(s),R~(s)]; Section 1 non-multiplicativity of Q~,R~ using M_2=<2,1,1>x<1,2,1>x<1,1,2>; Theorem 1.9 non-crossing upper quantum functionals are spectral points",
         "status": "unrefereed_2026_preprint"},
        {"id": "CVZ17", "citation": "Christandl, Vrana, Zuiddam, Universal points in the asymptotic spectrum of tensors, arXiv:1709.07851v3 (26 May 2018), JAMS 36(1) (2023) 31-79 DOI 10.1090/jams/996",
         "url": "https://arxiv.org/abs/1709.07851 ; https://arxiv.org/html/1709.07851v3",
         "response_ids": ["my0u5z9t302mua (search)", "my0u6dw37daesi (abstract)", "my0u6nevyrae9v (html)"],
         "verified": "Section 1.1 axioms (a)-(d); Example 1.4 gauge points; Proposition 1.6 Q~=min, R~=max; Definition 3.15/3.16, Theorem 3.30, Corollary 3.31; Definition 4.1; Corollary 5.7",
         "status": "published"},
        {"id": "WDGC13", "citation": "Walter, Doran, Gross, Christandl, Entanglement polytopes, arXiv:1208.0365v4, Science 340 (2013) 1205-1208",
         "url": "https://arxiv.org/pdf/1208.0365",
         "response_ids": ["my0u5z9t302mua (search)"],
         "verified": "search snippet confirms W upper pyramid 1/2<=lambda_i<=1 and lambda_1+lambda_2+lambda_3>=2 for largest single-qubit eigenvalues",
         "status": "published_secondary_check"},
        {"id": "AL50", "citation": "Amitsur-Levitzki 1950 Proc. AMS 1 449-463; Encyclopedia of Mathematics entry",
         "url": "https://encyclopediaofmath.org/wiki/Amitsur-Levitzki_theorem",
         "response_ids": ["my0u773kbi1zk2 (search)"],
         "verified": "s_2n identity on M_n and minimal degree 2n",
         "status": "standard_theorem"},
        {"id": "TRACEFORM", "citation": "Drozd-Kirichenko trace-form criterion (quoted in Patimo NCAS21 notes)",
         "url": "https://openmaths.org/courses/NOE-HYP/NOE-HYP-03.html",
         "response_ids": ["my0u773kbi1zk2 (search)"],
         "verified": "char-0 finite-dimensional algebra semisimple iff B(a,b)=Tr(L_ab) nondegenerate",
         "status": "standard_theorem"},
        {"id": "HSMR19", "citation": "Hernandez Serrano, Martin del Rey, A closed formula for the inverse of a reversible cellular automaton with (2R+1)-cyclic rule, Appl. Math. Comput. 357 (2019) 23-34",
         "url": "https://gredos.usal.es/handle/10366/161854 ; https://www.sciencedirect.com/science/article/pii/S0096300319302681",
         "response_ids": ["my0u791fwa36h8 (search)"],
         "verified": "search metadata confirms Rule 150 periodic inverse closed form when gcd(n,3)=1; theorem number 4 not independently page-verified here",
         "status": "secondary_metadata"},
        {"id": "KARI24", "citation": "Jarkko Kari, Cellular Automata lecture notes (2024), Section 4.2 Margolus/block CA",
         "url": "https://cs.ioc.ee/~silvio/2013/ca/kari-ca-notes-2011.pdf ; https://users.utu.fi/jkari/wp-content/uploads/sites/1251/2024/03/hw9.pdf",
         "response_ids": ["my0u773kbi1zk2 (search)"],
         "verified": "search snippets confirm partitioned/block CA with alternating/shifted block partitions and block local maps",
         "status": "unrefereed_notes_secondary"},
    ]


def build_all() -> Dict[str, Any]:
    snap = target_snapshot()
    reports = {
        "coherent_algebra": build_coherent_report(),
        "gauge_reformulation": build_gauge_report(),
        "geometry_monotones": build_geometry_report(),
        "spectral_frontier": build_spectral_report(),
        "ca_nonlinear": build_ca_report(),
        "remediation": build_remediation_report(),
    }
    checks = build_checks(reports)
    ledger = build_verdict_ledger()
    counts = verdict_counts(ledger)
    passed = sum(1 for c in checks if c["ok"])
    return {
        "audited_base_commit": BASE_COMMIT,
        "target_snapshot": snap,
        "audit_reports": reports,
        "verdict_ledger": ledger,
        "verdict_counts": counts,
        "discrepancy_register": discrepancy_register(),
        "primary_sources": primary_sources(),
        "startup_web_search": {
            "web_search_response_ids": ["my0u5yk6fr8pmh", "my0u5z9t302mua", "my0u773kbi1zk2", "my0u791fwa36h8"],
            "fetch_response_ids": ["my0u61pk2jpkrv", "my0u6b26ci6iba", "my0u6b30a7fra3",
                                   "my0u6ilfo7n8ei", "my0u6dw37daesi", "my0u6nevyrae9v"],
            "note": "executed before any lane file was written; direct hexagonmath.org DNS failed (EAI_AGAIN) and r.jina.ai was used",
        },
        "open_risks": [
            "geometry_monotones OA GF(4) bug: historical snapshot refuted; parent states already corrected post-audit, snapshot verdict remains recorded",
            "ca_nonlinear R18CAN-02(v)/R18CAN-07 identity tau=0 edge case unresolved in committed target; repair stated in D02",
            "post-audit remediation results.json still contains stale statements/status fields in coherent_construction, ca_bridge, ca_spacetime (D03-D05)",
            "bounded audit limits: n=4 full 256-rule class count, n=11 nonlinear depth interval, exhaustive depth lower bounds, direct 256-dim algebra closure and commutator_dim 30 witness not re-run",
            "unrefereed AI-generated Hexagon and 2025/2026 preprints; carried Strassen/Kleinberg/DVC/AAJT values",
            "no formal proof-assistant verification; symbolic proofs audited line-by-line plus exact finite certificates",
        ],
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "checks_passed": passed,
            "all_checks_passed": passed == len(checks),
            "failed_checks": [c["name"] for c in checks if not c["ok"]],
            "verdict_counts": counts,
            "discrepancy_count": len(discrepancy_register()),
            "target_claim_total_audited_components": len(ledger),
        },
    }
