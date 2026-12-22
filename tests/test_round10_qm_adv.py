"""Tests for Round-10 lane qm-adv (independent adversarial replication).

All re-derivations are exact and deterministic.  The tests exercise the fresh
core implementation, enforce that no wave-1 target lane module is imported
(AST check), verify the committed results/manifest/claims artefacts, and check
the cross-check verdicts.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round10_qm_adv import core

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round10_qm_adv"


def _target(lane: str):
    return json.loads(
        (ROOT / "experiments" / lane / "data" / "results.json").read_text()
    )


def test_independence_ast_no_target_lane_imports():
    res = core.check_independence()
    assert res["checks"] == 3
    assert res["failures"] == []
    assert res["target_lanes_checked"] == [
        "round10_qm_hilbert_born",
        "round10_qm_stabilizer_clifford",
        "round10_qca_entanglement_geometry",
        "round10_qca_nosignal",
        "round10_qca_model",
    ]
    # no source file of this lane imports a target lane module
    for mods in res["imported_modules_by_file"].values():
        for m in mods:
            assert not m.startswith("experiments.round10_qm_hilbert_born")
            assert not m.startswith("experiments.round10_qm_stabilizer_clifford")
            assert not m.startswith("experiments.round10_qca_entanglement_geometry")
            assert not m.startswith("experiments.round10_qca_nosignal")
            assert not m.startswith("experiments.round10_qca_model")


def test_field_arithmetic_and_inverse_fast():
    samples = [
        core.F4(core.F(1, 2), core.F(-1, 3), core.F(2, 5), core.F(7, 4)),
        core.F4(core.F(-3, 7), core.F(5, 2), core.F(-1, 6), core.F(11, 3)),
        core.F4(0, 1, 0, -1),
        core.F4(2, 0, -3, 0),
        core.ZETA8,
    ]
    # no recursive __truediv__ left: every nonzero sample is exactly invertible
    for x in samples:
        assert not x.is_zero()
        inv = x.inverse()
        assert x * inv == core.C1
        assert inv * x == core.C1
        assert x.abs2().is_positive_real()
        assert x.field_norm().is_positive_real()
        assert x.field_norm().is_real()
        assert x.field_norm().b == 0 and x.field_norm().c == 0 and x.field_norm().d == 0
    assert core.SQRT2 * core.SQRT2 == core.F4(2)
    assert core.ZETA8 ** 4 == -core.C1
    res = core.check_arithmetic()
    assert res["checks"] == 63
    assert res["failures"] == []


def test_hilbert_path_sum_replicates_target_and_encoding():
    res = core.check_hilbert_path_sum()
    assert res["checks"] == 278
    assert res["failures"] == []
    assert res["path_sum_checks"] == 192
    assert res["local_product_path_checks"] == 64
    assert res["final_state_norm_sq"] == "1"
    assert res["boundary_outcome_probabilities"] == {
        "00": "1/4", "01": "1/4", "10": "1/4", "11": "1/4"
    }
    assert res["boundary_X_outcome_probabilities"] == {
        "++": "0", "+-": "0", "-+": "1/2", "--": "1/2"
    }
    # exact cross-check against the target lane final amplitudes (site-0-MSB)
    tgt = _target("round10_qm_hilbert_born")["sections"]["path_sum_qca"]
    mine_amps = res["final_state_amplitudes_site0_msb"]
    assert len(mine_amps) == len(tgt["final_state_amplitudes"]) == 8
    for a, b in zip(mine_amps, tgt["final_state_amplitudes"]):
        assert core.parse_target_f4(a) == core.parse_target_f4(b)
    assert res["computational_probabilities_site0_msb"] == tgt["computational_probabilities"]
    # digit-reversed LSB ordering is a genuine alternative encoding
    assert mine_amps != res["final_state_amplitudes_site0_lsb"]
    assert sorted(mine_amps) == sorted(res["final_state_amplitudes_site0_lsb"])


def test_nonuniqueness_gleason_magic_order():
    nu = core.check_nonuniqueness_and_gleason()
    assert nu["checks"] == 44
    assert nu["failures"] == []
    assert nu["witness_B"]["born_state_0"] == ["1/2", "1/4", "1/4"]
    assert nu["witness_B"]["born_maximally_mixed"] == ["1/4", "1/4", "1/2"]
    assert nu["witness_A"]["born_on_state_0"]["X"] == ["1/2", "1/2"]
    assert nu["gleason_dim2"]["implied_rz_values"] == ["16/25", "16/25", "144/169"]
    ms = core.check_magic_square()
    assert ms["checks"] == 32 and ms["failures"] == []
    assert ms["row_product_signs"] == [1, 1, 1]
    assert ms["column_product_signs"] == [1, 1, -1]
    assert ms["noncontextual_assignments_satisfying_all_six"] == 0
    assert ms["quantum_expectations_phi_plus"] == [
        ["0", "0", "1"], ["0", "0", "1"], ["0", "0", "-1"]
    ]
    oe = core.check_order_effects()
    assert oe["checks"] == 10 and oe["failures"] == []
    assert oe["Z_then_X_joint"] == [["1/4", "1/4"], ["1/4", "1/4"]]
    assert oe["X_then_Z_joint"] == [["1/2", "1/2"], ["0", "0"]]
    assert oe["nonprojective_probs_on_plus"] == ["1/2", "1/4", "1/4"]


def test_complex_vs_real_obstruction():
    res = core.check_complex_vs_real()
    assert res["checks"] == 173
    assert res["failures"] == []
    dims = res["tensor_factorisation_obstruction"]["real_dimensions"]
    assert dims == {
        "R(C^2)": 4,
        "R(C^4)": 8,
        "R(C^2)⊗_R R(C^2)": 16,
        "R^2⊗_R R^2": 4,
    }
    witness = res["tensor_factorisation_obstruction"]["witness_state_complex_phase_msb_order"]
    tgt = _target("round10_qm_hilbert_born")["sections"]["complex_vs_real"][
        "tensor_factorisation_obstruction"]["witness_state_complex_phase"]
    for a, b in zip(witness, tgt):
        assert core.parse_target_f4(a) == core.parse_target_f4(b)


def test_no_signaling_and_superluminal_witness():
    ns = core.check_no_signaling_hb()
    assert ns["checks"] == 71 and ns["failures"] == []
    assert ns["qca_nosignal_witness"]["site0_invariant"] is True
    assert ns["qca_nosignal_witness"]["site3_marginal_changed"] is True
    sup = core.check_superluminal_witness()
    assert sup["checks"] == 14 and sup["failures"] == []
    w = sup["signaling_witness"]
    assert w["probability_A1_without_X3"] == "16/25"
    assert w["probability_A1_with_X3"] == "9/25"
    assert w["probability_delta"] == "-7/25"
    assert w["local_circuit_probability_without_X3"] == "337/625"
    assert w["local_circuit_probability_with_X3"] == "337/625"
    assert w["signals"] is True and w["local_circuit_signals"] is False
    assert sup["nonlocal_swap"]["exact_support"] == [3]
    assert sup["nonlocal_cnot_0_3"]["exact_support"] == [0, 3]
    # target comparison
    tgt = _target("round10_qca_nosignal")["sections"]["superluminal_counterexamples"][
        "signaling_witness"]
    for key in ("probability_A1_without_X3", "probability_A1_with_X3",
                "probability_delta", "local_circuit_probability_without_X3"):
        assert w[key] == tgt[key]


def test_model_conventions_crosscheck():
    res = core.check_model_conventions()
    assert res["checks"] == 42 and res["failures"] == []
    assert res["path_sum_rows"] == {"N2_open": "-7/50", "N3_ring": "21/100+168/625*i"}
    assert res["rational_walk_symbol"]["1"]["trace"] == "6/5"
    assert res["rational_walk_symbol"]["1"]["eigenvalues"] == ["3/5+4/5*i", "3/5-4/5*i"]
    assert res["rational_walk_symbol"]["i"]["eigenvalues"] == ["i", "-i"]
    mo = _target("round10_qca_model")
    rows = {r["name"]: r for r in mo["exact_checks"]["path_sum"]["rows"]}
    assert core.parse_target_f4(res["path_sum_rows"]["N2_open"]) == core.F4(
        core.F(rows["N2_open"]["direct"]["re"]),
        core.F(rows["N2_open"]["direct"]["im"]),
    )


def test_clifford_symplectic_and_lightcone_convention():
    res = core.check_clifford_symplectic()
    assert res["checks"] == 246 and res["failures"] == []
    assert res["derived_gate_images"]["H"] == [2, 1]
    assert res["derived_gate_images"]["S"] == [3, 2]
    assert res["derived_gate_images"]["CNOT"] == [3, 2, 4, 12]
    assert res["derived_gate_images"]["CZ"] == [9, 6, 4, 8]
    assert res["derived_gate_images"]["SWAP"] == [2, 1, 8, 4]
    assert res["encoding_invariance"]["qubit_reversal"] is True
    assert res["encoding_invariance"]["local_clifford_gauge"] is True
    lc = core.check_lightcone_convention()
    assert lc["checks"] == 7 and lc["failures"] == []
    fwd = lc["forward_conjugation_target_convention"]
    assert fwd["total_tests"] == 594
    assert fwd["containment_failures"] == 0
    assert fwd["saturated"] == 230 and fwd["strict"] == 364
    assert fwd["max_exact_support"] == 6 and fwd["max_structural_support"] == 6
    pull = lc["heisenberg_pullback_convention"]
    assert pull["containment_failures_vs_chronological_structural"] == 80
    assert pull["containment_failures_vs_reversed_structural"] == 0
    assert pull["saturated_vs_reversed_structural"] == 230
    assert pull["strict_vs_reversed_structural"] == 364


def test_stabilizer_states_and_nonclifford():
    res = core.check_stabilizer_states()
    assert res["checks"] == 176 and res["failures"] == []
    tri = {r["case"]: r["ours"] for r in res["tripartite_reports"]}
    assert tri["star4"]["s"] == [1, 1, 1] and tri["star4"]["l"] == [0, 0, 1]
    assert tri["cluster_ring6"]["e_AB"] == 1 and tri["cluster_ring6"]["e_AC"] == 1
    assert tri["path6"]["e_AC"] == 0 and tri["path6"]["s"] == [1, 2, 1]
    assert res["cluster_formula_checks"] == 525
    assert all(res["cluster_qca_graph_matches"].values())
    nc = core.check_non_clifford_contrast()
    assert nc["checks"] == 21 and nc["failures"] == []
    assert nc["T_circuit"]["purity"] == "3/4"
    assert nc["T_circuit"]["stabilizers"]["distinct_strings"] == 1
    assert nc["clifford"]["stabilizers"]["distinct_strings"] == 3
    assert nc["tolerance_crosscheck"]["passed"] is True
    assert nc["tolerance_crosscheck"]["entropy_abs_diff"] < 1e-12


def test_area_law_graph_tensor_and_quotient():
    aw = core.check_area_law_witnesses()
    assert aw["checks"] == 29 and aw["failures"] == []
    assert len(aw["equality_witnesses"]) == 10
    gt = core.check_ca_graph_tensor_link()
    assert gt["checks"] == 303 and gt["failures"] == []
    for rule in ("90", "102", "170"):
        sel = gt["selected_rules"][rule]
        assert (sel["r_A"], sel["r_R"], sel["lambda"], sel["flattening_rank_Q"]) == (2, 3, 2, 4)
        assert sel["party_A_outcomes"] == 4
        assert sel["party_A_outcome_probabilities"] == {
            "(0,)": "1/4", "(1,)": "1/4", "(2,)": "1/4", "(3,)": "1/4"
        }
    r9 = core.check_round9_quotient()
    assert r9["checks"] == 235 and r9["failures"] == []
    assert r9["quotient_rows"] == 144
    assert len(r9["quotient_sample"]) == 12
    assert len(r9["relation_table_links"]) == 6


def test_additive_rank_frobenius():
    res = core.check_additive_rank_frobenius()
    assert res["checks"] == 781 and res["failures"] == []
    assert res["additive_rank_checks"] == 448
    assert res["frobenius_checks"] == 320
    assert res["singular_parts_singular_all_rings"] is True
    table = res["periodic_invertibility_table"]
    assert table["(1,1,1)"] == [True, False, True, True, False, True, True, False]
    r150 = {r["N"]: r for r in res["rule150_rows"] if r["invertible"]}
    assert r150[14]["x_action_max_radius"] == 6
    assert r150[13]["x_action_max_radius"] == 6
    assert r150[2]["x_action_max_radius"] == 0


def test_entanglement_profiles_counts():
    res = core.check_entanglement_profiles()
    assert res["failures"] == []
    assert res["entropy_checks"] == 174
    assert res["bound_checks"] == 1518
    assert res["cluster_boundary_checks"] == 176
    rep = res["reports"]["cluster_ring_N8"]["entropy_tables"]
    assert rep[0]["start0_profile_by_ell"] == [1, 2, 2, 2, 2, 2, 1]
    assert rep[1]["start0_profile_by_ell"] == [1, 2, 3, 4, 3, 2, 1]
    assert rep[2]["start0_profile_by_ell"] == [1, 2, 2, 2, 2, 2, 1]
    h12 = res["reports"]["hadamard_cnot_ring_N12"]["entropy_tables"]
    assert h12[2]["start0_profile_by_ell"] == [1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1]


def test_entanglement_bounds_full_and_qualifications():
    res = core.check_entanglement_bounds()
    assert res["failures"] == []
    table = {r["gate"]: r for r in res["gate_table"]}
    assert table["CNOT"]["operator_schmidt_rank"] == 2
    assert table["SWAP"]["operator_schmidt_rank"] == 4
    assert table["DENSE2"]["purity"] == "2915932952323458161/9100814500969140625"
    assert len(res["clifford_circuits"]) == 33
    assert all(r["state_tight"] and r["operator_tight"] for r in res["clifford_circuits"])
    assert len(res["dense_circuits_state"]) == 22
    assert sum(1 for r in res["dense_circuits_state"] if r["flat_spectrum"]) == 7
    assert sum(1 for r in res["dense_circuits_state"]
               if r["rank_tight_with_cut_rank_bound"]) == 11
    assert len(res["dense_circuits_operator"]) == 9
    assert all(r["rank_tight_with_cut_rank_bound"]
               for r in res["dense_circuits_operator"])
    ce = res["counterexamples"]
    assert ce["nonlocal_clifford"]["schmidt_rank"] == 4
    assert ce["nonlocal_clifford"]["entropy_bits"] == 2
    assert ce["nonlocal_rational"]["purity"] == "113569/390625"
    assert ce["nonlocal_rational"]["purity_lt_1_over_2"] is True
    assert ce["single_multiqubit_gate"]["operator_schmidt_rank"] == 4
    assert ce["factor_of_two_slack"]["DENSE2_on_00_state_rank"] == 2
    assert ce["factor_of_two_slack"]["DENSE2_operator_rank"] == 4
    assert ce["odd_ring_matchings"]["3"]["perfect_matching_exists"] is False
    bb = res["boundary_bridge"]
    assert bb["rank_formula_scan_checks"] == 1440
    assert bb["cone_scan_rows"] == 384
    assert bb["cone_strict_rows"] == 104 and bb["cone_equal_rows"] == 280
    assert bb["flattening_checks"] == 96
    scaled = {(r["t"], r["rule"]): r for r in bb["scaled_three_party"]}
    assert scaled[(1, 90)]["party_entropies"] == [2, 2, 2]
    assert scaled[(2, 90)]["party_entropies"] == [4, 4, 4]
    assert all(r["all_maximal"] for r in bb["scaled_three_party"])

    sq = core.check_structural_qualifications()
    assert sq["failures"] == []
    aff = sq["operator_rows_algebraically_forced"]
    assert aff["single_crossing_rows"] == 6
    assert aff["single_crossing_rows_equal_DENSE2_purity"] == 6
    assert abs(sq["nonlocal_rational_entropy_lower_bound"]["negative_log2_purity"]
               - 1.782215) < 1e-6


def test_manifest_results_and_verdicts():
    results_path = LANE / "data" / "results.json"
    manifest_path = LANE / "manifest.json"
    claims_path = LANE / "claims.tsv"
    assert results_path.exists() and manifest_path.exists() and claims_path.exists()
    results = json.loads(results_path.read_text())
    manifest = json.loads(manifest_path.read_text())
    assert results["lane"] == "round10-qm-adv"
    assert results["totals"]["total_failures"] == 0
    assert results["totals"]["failures"] == []
    assert results["totals"]["total_checks"] == 6679
    # manifest integrity
    assert manifest["lane"] == "round10-qm-adv"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round10_qm_adv.run_all"
    actual_sha = hashlib.sha256(results_path.read_bytes()).hexdigest()
    assert manifest["results_sha256"] == actual_sha
    for rel, sha in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), f"missing source file {rel}"
        assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
    for rel in ("experiments/round10_qm_adv/core.py",
                "experiments/round10_qm_adv/run_all.py",
                "experiments/round10_qm_adv/notes.md",
                "experiments/round10_qm_adv/claims.tsv",
                "tests/test_round10_qm_adv.py"):
        assert rel in manifest["source_sha256"]
    # cross-check verdicts
    cc = results["target_crosscheck"]
    assert cc["verdict_summary"]["refuted"] == 0
    assert cc["verdict_summary"]["qualified"] == 3
    assert cc["verdict_summary"]["replicated"] >= 25
    v = cc["verdicts"]
    assert v["HB02"] == "replicated"
    assert v["EG09"] == "qualified"
    assert v["EG05"] == "qualified"
    assert v["EG06"] == "qualified"
    assert v["S11"] == "replicated"
    assert cc["verdict_summary"]["total_claims"] == len(v)
    # claims.tsv exact 9 columns and ownership
    lines = claims_path.read_text().strip().splitlines()
    assert lines[0] == ("id\tclaim\tstatus\tevidence\tsource\tassumptions\t"
                        "strongest_objection\towner\tround")
    assert len(lines) > 5
    seen = set()
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, f"bad column count in {line[:60]}"
        assert cols[0] not in seen
        seen.add(cols[0])
        assert cols[7] == "round10-qm-adv"
        assert cols[8] == "10"
        assert cols[2] in ("proved", "independently reproduced",
                           "numerically supported", "conjectural", "refuted")
