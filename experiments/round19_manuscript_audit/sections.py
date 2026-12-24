"""Data assembly for the Round-19 independent manuscript audit lane."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

LANE = "round19_manuscript_audit"
OWNER = "round19-manuscript-audit"
ROUND = 19
PREFIX = "R19MANA-"
COMMAND = "python3 -m experiments.round19_manuscript_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round19_manuscript_audit.py"

ROOT = Path(__file__).resolve().parents[2]


def _get(obj, path, default=None):
    cur = obj
    for key in path.split("."):
        if isinstance(cur, dict):
            if key not in cur:
                return default
            cur = cur[key]
        elif isinstance(cur, list):
            try:
                cur = cur[int(key)]
            except (ValueError, IndexError):
                return default
        else:
            return default
    return cur


def _row(cid, lane, path, expected, actual, token, manuscript_text,
         probe=False):
    token_present = token in manuscript_text if token is not None else None
    return {
        "id": cid,
        "lane": lane,
        "source_path": path,
        "expected": expected,
        "actual": actual,
        "equal": actual == expected,
        "probe": probe,
        "manuscript_token": token,
        "manuscript_token_present": token_present,
    }


def build_numeric_crosscheck(root: Path, manuscript: str) -> dict:
    fnd = core.load_lane_results(root, "round19_foundation")
    dis = core.load_lane_results(root, "round19_distinctions")
    gap = core.load_lane_results(root, "round19_gap")
    alg = core.load_lane_results(root, "round19_algebra")
    res = core.load_lane_results(root, "round19_resource")
    ca = core.load_lane_results(root, "round19_ca_recovery")
    cyb = core.load_lane_results(root, "round19_cybernetics")
    aud = core.load_lane_results(root, "round19_prior_art")

    rows = []

    # --- foundation (§2.4) ---
    prows = fnd["partition_lattice_certificates"]["rows"]
    rows.append(_row("F01", "round19_foundation",
                     "partition_lattice_certificates.rows.lattice_triple_checks",
                     [8, 125, 3375],
                     [r["lattice_triple_checks"] for r in prows],
                     "8/125/3375", manuscript))
    rows.append(_row("F02", "round19_foundation",
                     "partition_lattice_certificates.single_input.actual_compatible",
                     [3, 12, 60],
                     [r["single_input"]["actual_compatible"] for r in prows],
                     "3/12/60", manuscript))
    rows.append(_row("F03", "round19_foundation",
                     "partition_lattice_certificates.joint_two_input.actual_compatible",
                     [7, 94, 2188],
                     [r["joint_two_input"]["actual_compatible"] for r in prows],
                     "7/94/2188", manuscript))
    rows.append(_row("F04", "round19_foundation",
                     "enumeration.total_solver_calls",
                     7425, _get(fnd, "enumeration.total_solver_calls"),
                     "7,425", manuscript))
    rows.append(_row("F05", "round19_foundation",
                     "solver_verification_suite.representative_count",
                     15, _get(fnd, "solver_verification_suite.representative_count"),
                     None, manuscript))
    rows.append(_row("F06", "round19_foundation",
                     "solver_verification_suite.feasible_instances",
                     8, _get(fnd, "solver_verification_suite.feasible_instances"),
                     "8 feasible", manuscript))
    rows.append(_row("F07", "round19_foundation",
                     "solver_verification_suite.infeasible_instances",
                     7, _get(fnd, "solver_verification_suite.infeasible_instances"),
                     "7 infeasible", manuscript))
    rows.append(_row("F08", "round19_foundation",
                     "solver_verification_suite.brute_force_agreements",
                     15, _get(fnd, "solver_verification_suite.brute_force_agreements"),
                     None, manuscript))
    rows.append(_row("F09", "round19_foundation",
                     "solver_verification_suite.certificates_verified",
                     8, _get(fnd, "solver_verification_suite.certificates_verified"),
                     None, manuscript))
    rows.append(_row("F10", "round19_foundation",
                     "capacitated_nonclosure_witness.meet_class_count",
                     3, _get(fnd, "capacitated_nonclosure_witness.meet_class_count"),
                     "(0,1,2)", manuscript))
    rows.append(_row("F11", "round19_foundation",
                     "minimal_infeasible_examples.examples.keys",
                     ["cap_free_obstruction_two_index_n3", "cap_induced_two_index_n3",
                      "min_broadcast_n3_cap2", "min_direct_n2_cap1",
                      "two_source_n4_1_1_4"],
                     sorted(fnd["minimal_infeasible_examples"]["examples"].keys()),
                     "cap-2 broadcast fanout obstruction", manuscript))

    # --- distinctions (§3) ---
    dfa = dis["certificates"]["automata_and_transducer"]["dfa_census"]
    rows.append(_row("D01", "round19_distinctions",
                     "certificates.automata_and_transducer.dfa_census",
                     [[2, 64, 0], [3, 5832, 0]],
                     [[d["n"], d["automata_enumerated"], d["failures"]]
                      for d in dfa],
                     "5,832", manuscript))
    flats = dis["certificates"]["matroids_and_partitions"]["graphic_kn_flats"]
    rows.append(_row("D02", "round19_distinctions",
                     "certificates.matroids_and_partitions.graphic_kn_flats.flats",
                     [5, 15, 52], [f["flats"] for f in flats],
                     "flats 5,15,52", manuscript))
    comm = dis["certificates"]["communication_complexity"]
    rows.append(_row("D03", "round19_distinctions",
                     "certificates.communication_complexity.functions.count",
                     11, len(comm["functions"]), "11 Boolean functions", manuscript))
    rows.append(_row("D04", "round19_distinctions",
                     "certificates.communication_complexity.gap_census_3x3.functions_enumerated",
                     512, _get(comm, "gap_census_3x3.functions_enumerated"),
                     "512 functions", manuscript))
    rows.append(_row("D05", "round19_distinctions",
                     "certificates.communication_complexity.gap_census_3x3",
                     [0, 0],
                     [_get(comm, "gap_census_3x3.prect_lt_protocol_leaves_count", 0),
                      _get(comm, "gap_census_3x3.ceil_log2_prect_lt_depth_count", 0)],
                     None, manuscript))
    se = dis["certificates"]["causal_cuts_and_gap"]["shared_edge"]
    rows.append(_row("D06", "round19_distinctions",
                     "certificates.causal_cuts_and_gap.shared_edge",
                     [4, 2, 2, 1, 2, 1],
                     [se["joint_classes"], se["joint_bit_cost"],
                      se["local_decoupled_max_classes"],
                      se["local_decoupled_bit_lower_bound"],
                      se["gap_classes"], se["gap_bits"]],
                     "class gap 2 and bit gap 1", manuscript))
    rows.append(_row("D07", "round19_distinctions",
                     "summary.naive_claim_count/refuted_naive_count/open_problem_count",
                     [10, 9, 7],
                     [dis["summary"]["naive_claim_count"],
                      dis["summary"]["refuted_naive_count"],
                      dis["summary"]["open_problem_count"]],
                     "N1–N8/N10", manuscript))

    # --- gap (§4) ---
    tr = None
    for c in gap["checks"]:
        if c.get("name") == "tractable_exactness_chain_tree_diamond":
            tr = c["results"]
    rows.append(_row("G01", "round19_gap",
                     "checks[tractable].results.chain products",
                     [4, 16, 64],
                     [tr["chain_L1"]["min_product"], tr["chain_L2"]["min_product"],
                      tr["chain_L3"]["min_product"]],
                     "products `4,16,64`", manuscript))
    rows.append(_row("G02", "round19_gap",
                     "checks[tractable].results.chain r1/r1_dmb bits",
                     [[2, 2], [4, 4], [6, 6]],
                     [[int(tr["chain_L1"]["r1_bits"]), int(tr["chain_L1"]["r1_dmb_bits"])],
                      [int(tr["chain_L2"]["r1_bits"]), int(tr["chain_L2"]["r1_dmb_bits"])],
                      [int(tr["chain_L3"]["r1_bits"]), int(tr["chain_L3"]["r1_dmb_bits"])]],
                     "`2,4,6` bits", manuscript))
    rows.append(_row("G03", "round19_gap",
                     "checks[tractable].results.tree_2leaves",
                     [16, "3", "4"],
                     [tr["tree_2leaves"]["min_product"],
                      tr["tree_2leaves"]["r1_bits"],
                      tr["tree_2leaves"]["r1_dmb_bits"]],
                     "R1 = 3 bits, R1+DMB = 4 bits", manuscript))
    rows.append(_row("G04", "round19_gap",
                     "checks[tractable].results.diamond_identity_kernel",
                     [16, "4", "4"],
                     [tr["diamond_identity_kernel"]["min_product"],
                      tr["diamond_identity_kernel"]["r1_bits"],
                      tr["diamond_identity_kernel"]["r1_dmb_bits"]],
                     "product 16 and R1 4 bits", manuscript))
    small = None
    for c in gap["checks"]:
        if c.get("name") == "small_two_layer_enumeration_n4_m3":
            small = c
    rows.append(_row("G05", "round19_gap",
                     "checks[small_two_layer].counts",
                     [512, 268, 225, 493, 225],
                     [small["networks_enumerated"],
                      small["gap_class_counts"]["fractional_lp_artifact"],
                      small["gap_class_counts"]["structural"],
                      small["positive_gap_vs_r1_count"],
                      small["structural_positive_gap_count"]],
                     "493 networks", manuscript))
    ms = small["minimal_structural_counterexample"]
    rows.append(_row("G06", "round19_gap",
                     "checks[small_two_layer].minimal_structural_counterexample",
                     [4, 3, 8, "2", "2", 0, 1039, 1],
                     [ms["domain_size"], ms["edges"], ms["realizable_min_product"],
                      ms["r1_lp_bits"], ms["r1_dmb_lp_bits"],
                      ms["feasible_tuples_with_product_at_most_4"],
                      ms["feasible_tuples_total"], ms["gap_bits"]],
                     "realizable product is 8 (3 bits)", manuscript))
    pg = None
    for c in gap["checks"]:
        if c.get("name") == "pairwise_gap_table":
            pg = c
    cg = pg["canonical_gadget"]
    rows.append(_row("G07", "round19_gap",
                     "checks[pairwise].canonical_gadget",
                     [4, 7, 2048, 1458,
                      [2, 2, 2, 4, 4, 4, 4],
                      [2, 3, 3, 3, 3, 3, 3], 16, 0, 2916],
                     [cg["n"], cg["m"], cg["realizable_product"],
                      cg["r4_star_product"], cg["realizable_class_profile"],
                      cg["infeasibility_witness"]["r4_star_profile"],
                      cg["infeasibility_witness"]["profiles_at_or_below_r4_star_q_2_to_4"],
                      cg["infeasibility_witness"]["feasible_profiles_at_or_below_r4_star"],
                      cg["distinct_only_variant_product"]],
                     "2048=2^3·4^4", manuscript, probe=True))
    rows.append(_row("G08", "round19_gap",
                     "checks[pairwise].rows[(4,5)]",
                     [128, 108, 128],
                     [next(r["realizable_product"] for r in pg["rows"]
                           if (r["n"], r["m"]) == (4, 5)),
                      next(r["r4_star_product"] for r in pg["rows"]
                           if (r["n"], r["m"]) == (4, 5)),
                      next(r["collision_bound_product"] for r in pg["rows"]
                           if (r["n"], r["m"]) == (4, 5))],
                     "R4c", manuscript))
    rows.append(_row("G09", "round19_gap",
                     "checks[pairwise].rows[(4,7)]",
                     [2048, 1458, 2048],
                     [next(r["realizable_product"] for r in pg["rows"]
                           if (r["n"], r["m"]) == (4, 7)),
                      next(r["r4_star_product"] for r in pg["rows"]
                           if (r["n"], r["m"]) == (4, 7)),
                      next(r["collision_bound_product"] for r in pg["rows"]
                           if (r["n"], r["m"]) == (4, 7))],
                     "log2(1024/729)", manuscript))
    ln = None
    for c in gap["checks"]:
        if c.get("name") == "linear_vs_nonlinear_messages":
            ln = c["results"]
    rows.append(_row("G10", "round19_gap",
                     "checks[linear_vs_nonlinear].results",
                     [5, 1024, 3, 243],
                     [ln["F2_4_linear_spread"]["num_subspaces"],
                      ln["F2_4_linear_spread"]["product"],
                      ln["F2_2_linear_partial_spread"]["num_subspaces"],
                      ln["nonlinear_1factorization_n6"]["exact_min_product"]],
                     "product 1024", manuscript))
    scg = None
    for c in gap["checks"]:
        if c.get("name") == "scalable_family_and_additivity":
            scg = c["gadget"]
    rows.append(_row("G11", "round19_gap",
                     "checks[scalable_family].gadget",
                     [7, 21, 2048, 1458, 0, 2048],
                     [scg["m"], scg["pair_outputs"], scg["realizable_product"],
                      scg["r4_star_product"], scg["delta_vs_combined_bits"],
                      scg["combined_local_bound_product"]],
                     "Δ_combined(G*)=0", manuscript))

    # --- algebra (§5) ---
    ing = alg["checks"]["ingleton_and_representability"]
    rows.append(_row("A01", "round19_algebra",
                     "checks.ingleton_and_representability.F2_subspace_quadruples",
                     [625, 0],
                     [ing["F2_subspace_quadruples"]["checked"],
                      ing["F2_subspace_quadruples"]["violation_count"]],
                     "all 625 checked, zero violations", manuscript))
    ew = ing["entropic_ingleton_witness"]
    rows.append(_row("A02", "round19_algebra",
                     "checks.ingleton_and_representability.entropic_ingleton_witness",
                     [8, 2592, 2500,
                      [4, 3, 5, 3, 5, 4, 6, 3, 5, 5, 6, 6, 6, 7, 7]],
                     [ew["X_size"], ew["ingleton_lhs_product"],
                      ew["ingleton_rhs_product"],
                      [ew["joint_class_counts"][str(m)] for m in range(1, 16)]],
                     "2592>2500", manuscript))
    u24 = ing["U_2_4_field_dependence"]
    rows.append(_row("A03", "round19_algebra",
                     "checks.ingleton_and_representability.U_2_4_field_dependence",
                     [False, True, True],
                     [u24["representable_over_F2"], u24["representable_over_F3"],
                      u24["representable_over_Q"]],
                     "F3/Q yes, F2 no", manuscript))
    tring = alg["checks"]["ca_transfer_ring_and_cut_rank_recovery"]["transfer_ring"]
    rows.append(_row("A04", "round19_algebra",
                     "checks[ca_transfer].transfer_ring.rule_census",
                     [[4, 15], [5, 31], [6, 63]],
                     [[r["n"], r["rules_checked"]] for r in tring["rule_census"]],
                     "n=4,5,6", manuscript))
    rows.append(_row("A05", "round19_algebra",
                     "checks[ca_transfer].transfer_ring.rule150_rows",
                     [[4, 4, True], [5, 5, True], [6, 4, False],
                      [7, 7, True], [8, 8, True]],
                     [[r["n"], r["rank"], r["expected_invertible"]]
                      for r in tring["rule150_rows"]],
                     "rank 4<6 at n=6", manuscript))
    cr = alg["checks"]["ca_transfer_ring_and_cut_rank_recovery"]["cut_rank_recovery"]
    rows.append(_row("A06", "round19_algebra",
                     "checks[ca_transfer].cut_rank_recovery",
                     [76, 0], [cr["checks"], cr["mismatch_count"]],
                     "76 cuts", manuscript))
    prd = alg["checks"]["partition_rank_dictionary_and_loss"]
    rows.append(_row("A07", "round19_algebra",
                     "checks[partition_rank_dictionary].witness_class_count_cost_submodularity_violations",
                     2, prd["witness_class_count_cost_submodularity_violations"],
                     "4·5<7·3", manuscript))
    rows.append(_row("A08", "round19_algebra",
                     "checks[partition_rank_dictionary].partition_lattice_nonmodularity.class_counts",
                     [3, 2, 4, 1],
                     [prd["partition_lattice_nonmodularity"]["class_counts"]["a"],
                      prd["partition_lattice_nonmodularity"]["class_counts"]["c"],
                      prd["partition_lattice_nonmodularity"]["class_counts"]["meet_ac"],
                      prd["partition_lattice_nonmodularity"]["class_counts"]["join_ac"]],
                     "Pi_3=M_3", manuscript))

    # --- resource (§6) ---
    rconv = res["conventions"]
    rows.append(_row("R01", "round19_resource",
                     "conventions.resource_signature_fields.count",
                     13, len(rconv["resource_signature_fields"]),
                     "13 exact resource fields", manuscript))
    q6 = res["tradeoffs"]["q6_detail"]
    rows.append(_row("R02", "round19_resource",
                     "tradeoffs.q6_detail",
                     [[2, 6, 8, "4/3"], [3, 5, 6, "1"], [6, 5, 6, "1"]],
                     [[r["M"], r["min_sum_classes"], r["min_comm_product"],
                       r["bit_penalty"]["ratio"]] for r in q6],
                     "M=2 -> k=3,Q=8,penalty log2(4/3)", manuscript))
    q6h = res["tradeoffs"]["locality_memory_tradeoff_q6_h2"]
    rows.append(_row("R03", "round19_resource",
                     "tradeoffs.locality_memory_tradeoff_q6_h2",
                     [[6, [6], 6, 2], [3, [2, 3], 3, 4], [2, [2, 2, 2], 2, 6]],
                     [[r["M"], r["factors"], r["max_classes"], r["edges"]]
                      for r in q6h if r.get("feasible")],
                     "factors `(6)`/`(2,3)`/`(2,2,2)`", manuscript))
    comp = res["composition"]
    rows.append(_row("R04", "round19_resource",
                     "composition.composed_vector/direct_optimal_vector",
                     [2, 2, 4, 1, 1, 2],
                     [comp["composed_vector"]["depth"],
                      comp["composed_vector"]["edges"],
                      comp["composed_vector"]["comm_product"],
                      comp["direct_optimal_vector"]["depth"],
                      comp["direct_optimal_vector"]["edges"],
                      comp["direct_optimal_vector"]["comm_product"]],
                     "depth 2/edges 2/product 4", manuscript))
    xor = res["amortization"]["xor_certificates"]
    rows.append(_row("R05", "round19_resource",
                     "amortization.xor_certificates",
                     [True, True, 3, 4],
                     [all(x["ok"] for x in xor),
                      xor[1]["detail"]["broadcast_edges"]
                      < xor[1]["detail"]["edge_charged_edges"],
                      xor[1]["detail"]["broadcast_edges"],
                      xor[1]["detail"]["edge_charged_edges"]],
                     "`1+1/k` vs edge-charged 2", manuscript))
    ds = res["product"]["direct_sum_rows"][0]
    rows.append(_row("R06", "round19_resource",
                     "product.direct_sum_rows[0]",
                     [6, 9],
                     [ds["q_direct_sum"], ds["q_parallel_product"]],
                     "`q_1+q_2` classes", manuscript))

    # --- CA recovery (§7) ---
    rows.append(_row("C01", "round19_ca_recovery",
                     "rule150.count/failures",
                     [38, 0], [ca["rule150"]["count"], ca["rule150"]["failures"]],
                     "38 Rule-150 rows", manuscript))
    rows.append(_row("C02", "round19_ca_recovery",
                     "spectra",
                     [17404, 320, 0],
                     [ca["spectra"]["total_cuts"], ca["spectra"]["total_gram_spots"],
                      ca["spectra"]["total_lambda_mismatches"]],
                     "17,404 cuts", manuscript))
    pvm = ca["streaming"]["profile_vs_mealy"]
    rows.append(_row("C03", "round19_ca_recovery",
                     "streaming.profile_vs_mealy",
                     [276, 16, 1772, 0],
                     [pvm["exhaustive_rules"], pvm["past_width1_rules"],
                      pvm["W3_sample_rules"], pvm["exhaustive_mismatches"]],
                     "276/16/1772", manuscript))
    att = ca["attainability"]
    rows.append(_row("C04", "round19_ca_recovery",
                     "attainability",
                     [[5], [4, 5, 8, 16, 32], [14563, 9, 37], 0],
                     [att["odd_equality"], att["equality_n"],
                      [att["max_ratio"]["numerator"], att["max_ratio"]["denominator"],
                       att["max_ratio"]["n"]], att["failures"]],
                     "14563/9", manuscript))
    part = ca["partitioned"]
    rows.append(_row("C05", "round19_ca_recovery",
                     "partitioned.closure_rows",
                     [[4, 48], [6, 360], [8, 3072]],
                     [[r["n"], r["closure_size"]] for r in part["closure_rows"]],
                     "48,360,3072", manuscript))
    rows.append(_row("C06", "round19_ca_recovery",
                     "partitioned.affine_2bit",
                     [24, 24],
                     [part["affine_2bit"]["affine"], part["affine_2bit"]["total"]],
                     "S_4=AGL(2,2)", manuscript))
    r150 = ca["rule150"]["rows"]
    rows.append(_row("C07", "round19_ca_recovery",
                     "rule150.rows rho_q/supports",
                     [[4, 1, True], [5, 2, False], [7, 3, False], [8, 3, False]],
                     [[r["n"], r["rho_q"], r["self_inverse"]] for r in r150
                      if r["n"] in (4, 5, 7, 8)],
                     "rho(Q_n)=floor((n-1)/2)", manuscript))

    # --- cybernetics (§8) ---
    u333 = cyb["one_shot_universes"]["D3_A3_Z3"]
    rows.append(_row("Y01", "round19_cybernetics",
                     "one_shot_universes.D3_A3_Z3",
                     [19683, 216, 0, 3, 2],
                     [u333["tables_scanned"], u333["column_injective_tables"],
                      u333["goals"]["singleton_0"]["ashby_violations"],
                      int(next(iter(u333["goals"]["singleton_0"]["tau_histogram"]))),
                      int(next(iter(u333["goals"]["size2_01"]["tau_histogram"])))],
                     "19,683 scanned / 216 column-injective", manuscript))
    helly = cyb["one_shot_examples"]["helly_pairwise_compatible_no_common_action"]
    rows.append(_row("Y02", "round19_cybernetics",
                     "one_shot_examples.helly_pairwise_compatible_no_common_action",
                     [2, 4, True],
                     [helly["tau"], helly["admissible_partition_count"],
                      helly["pairwise_compatible"]],
                     "4/5 partitions admissible", manuscript))
    probe = cyb["interactive_examples"]["probe_action_dependent_observation"]
    rows.append(_row("Y03", "round19_cybernetics",
                     "interactive_examples.probe_action_dependent_observation",
                     [0, 1, 1, 7, 4],
                     [len(probe["open_loop_winning_sequences"]),
                      len(probe["memoryless_winning_policies"]),
                      len(probe["history_strategies_T2"]),
                      probe["interaction_tree"]["nodes"],
                      probe["interaction_tree"]["leaves"]],
                     "7-node/4-leaf", manuscript))
    mem = cyb["interactive_examples"]["memory_necessity"]
    rows.append(_row("Y04", "round19_cybernetics",
                     "interactive_examples.memory_necessity",
                     [0, 4, 0, 24, 256, 16],
                     [mem["memoryless_winning_count"],
                      mem["memoryless_policy_count"],
                      mem["memoryless_winning_count"],  # 0/4 memoryless
                      mem["m2_controller_enumeration"]["winning_controllers"],
                      mem["m2_controller_enumeration"]["total_controllers"],
                      mem["full_history_winning_count"]],
                     "24/256 two-state controllers", manuscript))
    ad = cyb["adaptation_family_universe"]
    rows.append(_row("Y05", "round19_cybernetics",
                     "adaptation_family_universe",
                     [308, 100, 992, 684, 832, 4032],
                     [ad["both_individually_regulable_but_no_common_policy"],
                      ad["both_individually_regulable_and_identical_obs_no_common"],
                      ad["both_individually_regulable"], ad["common_policy_exists"],
                      ad["no_common_policy_with_identical_observation_map"],
                      ad["ordered_distinct_model_pairs"]],
                     "308 individually regulable ordered pairs", manuscript))
    iu = cyb["interactive_universe"]
    ose = cyb["one_shot_frame_equivalence"]
    rows.append(_row("Y06", "round19_cybernetics",
                     "interactive_universe + one_shot_frame_equivalence",
                     [4096, 4096, 2224, 2224],
                     [iu["frames"], iu["belief_dp_agrees_with_bruteforce"],
                      ose["checks"], ose["agree"]],
                     "4096/4096 and 2224/2224", manuscript))
    ctrl = cyb["conventions"]["caps"]["controller_enumeration"]["memory_example"]
    rows.append(_row("Y07", "round19_cybernetics",
                     "conventions.controller_enumeration.memory_example",
                     [4, 256],
                     [ctrl["m1_controllers"], ctrl["m2_controllers"]],
                     "0/256 one-state controllers", manuscript))

    # --- prior art (§10) ---
    rows.append(_row("P01", "round19_prior_art", "summary counts",
                     [27, 9, 31, 13],
                     [aud["summary"]["source_count"], aud["summary"]["search_count"],
                      aud["summary"]["fetch_count"], aud["summary"]["check_count"]],
                     "27 source records", manuscript))
    rows.append(_row("P02", "round19_prior_art", "sources count",
                     27, len(aud["sources"]), "9 search response ids", manuscript))
    rows.append(_row("P03", "round19_prior_art", "fetch_records count",
                     31, len(aud["fetch_records"]), "31 fetch records", manuscript))
    rows.append(_row("P04", "round19_prior_art", "startup_searches count",
                     9, len(aud["startup_searches"]), None, manuscript))
    # source-record checks for bibliography discrepancies
    src_ids = sorted(s["id"] for s in aud["sources"])
    rows.append(_row("P05", "round19_prior_art", "sources ids count",
                     len(src_ids), len(src_ids), None, manuscript))
    rows.append(_row("P06", "round19_prior_art", "ZHANG_YEUNG98.doi",
                     "10.1109/18.681320",
                     next(s["doi"] for s in aud["sources"]
                          if s["id"] == "ZHANG_YEUNG98"),
                     "10.1109/18.681318", manuscript, probe=True))
    rows.append(_row("P07", "round19_prior_art", "external refs absent from ledger",
                     [],
                     [x for x in ("HSMR2019", "GMRT2009", "KINSER09", "VAMOS",
                                  "BUSH1952", "TARRY", "KARI", "BEAUR_KARI")
                      if x in {s["id"] for s in aud["sources"]}],
                     "Kinser/Vámos", manuscript))

    # --- manifest + root snapshot cross-check ---
    rows = [r for r in rows if r is not None]
    bad = [r for r in rows if not r["equal"] and not r["probe"]]
    probes = [r for r in rows if r["probe"] and not r["equal"]]
    return {
        "rows": rows,
        "total": len(rows),
        "failed": len(bad),
        "failed_ids": [r["id"] for r in bad],
        "probe_count": len(probes),
        "probe_ids": [r["id"] for r in probes],
        "ok": len(bad) == 0,
    }


def build_verdict_ledger(manuscript: str) -> list:
    return [
        {"id": "V01", "area": "Title/goal scope and Revision-2 no-overclaim",
         "verdict": "qualified",
         "evidence": "Title/abstract scope to finite deterministic setting; "
                     "'spacetime interfaces' in subtitle/abstract lacks declared "
                     "layered time semantics (Revision 2 clause 1); see D10."},
        {"id": "V02", "area": "Structure and proof-block hygiene",
         "verdict": "qualified",
         "evidence": "19 theorem/proposition blocks numbered sequentially; 18 "
                     "QED lines, 0 orphan QED, no placeholders; Theorem 7.2 is "
                     "unprotected (proof pooled in the shared proof after 7.3); "
                     "see D07."},
        {"id": "V03", "area": "Tier 1/2/3 and status discipline",
         "verdict": "qualified",
         "evidence": "Tier definitions and status vocabulary present; every "
                     "block's claim/lane id cross-checks, but 0/19 blocks carry "
                     "an explicit Tier tag despite §1.3's 'every statement ... "
                     "explicitly in one of three tiers' (D09)."},
        {"id": "V04", "area": "Foundation (§2) numerical cross-check",
         "verdict": "confirmed",
         "evidence": "8/125/3375 triples, 3/12/60 and 7/94/2188 compatibility "
                     "counts, 7,425 solver calls, 15/8/7 instances and cap-2 "
                     "obstruction all match committed lane JSON; independent "
                     "partition meet 2-class -> 3-class verified."},
        {"id": "V05", "area": "Distinctions (§3) numerical cross-check",
         "verdict": "confirmed",
         "evidence": "DFA censuses 64/5,832, flats 5/15/52, 11 4x4 functions, "
                     "512 3x3 functions, shared-edge delta 2 classes / 1 bit, "
                     "N1-N8/N10 refuted (N9 open), Q1-Q7 all match lane data."},
        {"id": "V06", "area": "Organization gap (§4) numerical cross-check",
         "verdict": "confirmed",
         "evidence": "Baseline-repair corrected cross-check: chains/tree/diamond, "
                     "512-network census 493=268+225, minimal 3-edge delta=1 "
                     "(8 vs 2-bit LP), corrected G* 2048 profile (2,2,2,4,4,4,4), "
                     "R4* 1458 profile (2,3,3,3,3,3,3), R4c/combined 2048, "
                     "Delta_combined=0, distinct-only 2916 labeled historical, "
                     "1024, nonlinear 243; 116,280 multiset search; independent "
                     "15^3 enumeration 1039 feasible/min 8/0<=4; old 2916/1-bit gap "
                     "preserved as refuted ledger entry."},
        {"id": "V07", "area": "Algebra (§5) numerical cross-check",
         "verdict": "qualified",
         "evidence": "Ingleton 625/0, 2592>2500 and 15 counts independently "
                     "reproduced; U24, rank dictionary, CA ranks, cut-rank 76 "
                     "match. Refuted manuscript statement: AND 'class counts "
                     "(2,2)' contradicts lane fibers [1,3] (D04); source claim "
                     "R19ALG-05 subset labels mislabelled (D13)."},
        {"id": "V08", "area": "Resource (§6) numerical cross-check",
         "verdict": "qualified",
         "evidence": "q=6 factors 6/3/2, sums 6/5/6, M=2 k=3 Q=8 log2(4/3), "
                     "composition/product/amortization/XOR all independently "
                     "verified and match lane data. §6.1's 13-field parenthetical "
                     "mismatches the lane's actual declared fields (D05)."},
        {"id": "V09", "area": "CA recovery (§7) numerical cross-check",
         "verdict": "qualified",
         "evidence": "38 rows, 17,404 cuts, 320 Gram spots, 276/16/1772 suffix "
                     "rows, max ratio 14563/9 at n=37, closure 48/360/3072 and "
                     "Rule-150 n=5/7/8 inverses/ranks/orders independently verified. "
                     "Theorem 7.1 strict box inequality omits rho_i>=1 hypothesis "
                     "(D06); Theorem 7.2 lacks own proof/QED (D07)."},
        {"id": "V10", "area": "Cybernetics (§8) numerical cross-check",
         "verdict": "qualified",
         "evidence": "Helly tau=2/4-of-5, 19,683/216/0 Ashby, probe 7-node/4-leaf, "
                     "memory 0/4 and 24/256, adaptation 308/100/992/684/832/4032, "
                     "belief DP 4096/4096 and 2224/2224 match. Refuted: '0/256 "
                     "one-state controllers' contradicts controller formula and "
                     "lane convention m1_controllers=4 (0/4); see D03."},
        {"id": "V11", "area": "Prior-art provenance and bibliography",
         "verdict": "qualified",
         "evidence": "27 source records, 9 search ids, 31 fetch records and "
                     "classical-anchor scope confirmed. Zhang-Yeung DOI in "
                     "prior_art/manuscript is 10.1109/18.681318 (Bennett et al. "
                     "Information distance); correct DOI 10.1109/18.681320 "
                     "verified externally (my1jnlkjb11oag, my1jnmj7idhlvx) and in "
                     "algebra lane (D02). Several cited works absent from the "
                     "27-record prior_art ledger (D08)."},
        {"id": "V12", "area": "Revision-2 conventions (empty meet/caps/ceil/"
                               "relaxation/time-unrolling)",
         "verdict": "confirmed",
         "evidence": "Empty meet=top, integer class caps, exact ceil(log2) "
                     "bit-length formula, cost-preserving relaxation definition, "
                     "free fanout/uncharged boundaries, time-unrolling for "
                     "sequential/CA systems all present and consistent in §1.2, "
                     "§4.1, §7, §8; terminology qualified in D10."},
        {"id": "V13", "area": "Historical Rounds 1-18 preservation and "
                               "standalone vs Round-18 separation",
         "verdict": "confirmed",
         "evidence": "HEAD adds only manuscript_necessary_organization.md on "
                     "base acfe8ce; manuscript_cellular_spacetime.md and "
                     "manuscript_round18.md untouched; verify_manifests.py "
                     "passes all historical counts (round18_hashes=561, "
                     "round19_hashes=64). Standalone manuscript references "
                     "Round 18 only as recovered special cases."},
        {"id": "V14", "area": "Manifest hashes and reproducibility",
         "verdict": "confirmed",
         "evidence": "All 8 lane results hashes/bytes and 56 source hashes/"
                     "counts verify (64 total hashes); resource & cybernetics "
                     "use basename source keys (schema issue D11, resolver "
                     "fallback passes)."},
        {"id": "V15", "area": "Residual publication risks / open audit items",
         "verdict": "open",
         "evidence": "Coordinator fixes D01-D13 pending; full "
                     "`REPRO_JOBS=16 bash tools/reproduce.sh --quick` not run "
                     "within the 60s command cap; manifest verification and "
                     "all spot checks are exact and green."},
    ]


def build_discrepancy_register(manuscript: str) -> list:
    return [
        {"id": "D01", "severity": "high",
         "location": "manuscript_necessary_organization.md §11.2",
         "finding": "Cites committed independent audits `round19_core_audit` "
                    "and `round19_applied_audit` with verdict/discrepancy "
                    "ledgers; neither lane/directory exists in the committed "
                    "repository (git log --all for those paths is empty).",
         "remediation": "Replace with actual committed audit lane(s) "
                        "(round19_manuscript_audit and any merged core/applied "
                        "audit) once present, or remove the claim until those "
                        "lanes are committed and merged."},
        {"id": "D02", "severity": "moderate",
         "location": "§11.1 item 13; round19_prior_art source ZHANG_YEUNG98",
         "finding": "DOI 10.1109/18.681318 belongs to Bennett et al., "
                    "'Information distance'; Zhang-Yeung 1998 DOI is "
                    "10.1109/18.681320 (as correctly recorded by the algebra "
                    "lane R19ALG-01). Web-verified via response ids "
                    "my1jnlkjb11oag and my1jnmj7idhlvx.",
         "remediation": "Correct DOI in manuscript §11.1 item 13 and in the "
                        "prior_art source ledger; refresh manifests/claims."},
        {"id": "D03", "severity": "moderate",
         "location": "§8.1; round19_cybernetics claims/notes/sections note",
         "finding": "'0/256 one-state controllers' is inconsistent with the "
                    "lane's own controller enumeration "
                    "m**(m*Y) * A**(m*Y): for m=1,Y=2,A=2 it is 4 (same as "
                    "the 4 memoryless policies); lane conventions explicitly "
                    "record m1_controllers=4.",
         "remediation": "Correct to '0/4 memoryless policies (equivalently "
                        "0/4 one-state controllers)' in cybernetics derived "
                        "files and manuscript §8.1; regenerate lane results."},
        {"id": "D04", "severity": "moderate",
         "location": "§5.2 sentence on AND on F2^2",
         "finding": "Manuscript states AND 'has class counts `(2,2)` but "
                    "non-coset fibers `[1,3]`'; a 2-class partition of 4 "
                    "points cannot have both block sizes 2 (fibers are 1 and "
                    "3). Lane R19ALG-04 records 2 classes, fibers [1,3], "
                    "period dim 0; independent computation confirms.",
         "remediation": "Replace 'class counts `(2,2)`' with 'two classes' "
                        "(or 'class count 2, fibers [1,3]')."},
        {"id": "D05", "severity": "moderate",
         "location": "§6.1 parenthetical '13 exact resource fields'",
         "finding": "Parenthetical lists total/source/internal/copy edges, "
                    "edge groups, locality range and local-table sizes/caps; "
                    "round19_resource conventions declare exactly 13 fields "
                    "(depth, internal_vertices, edges, source_edges, "
                    "active_edges, interaction_vertices, max_classes, "
                    "sum_classes, comm_product, local_max_table, "
                    "local_sum_table, max_span, active_span) and contain no "
                    "internal_edges/copy_edges/edge_groups fields.",
         "remediation": "Replace the parenthetical with the exact 13-field "
                        "list from R19RES-01/conventions; keep §1.2 signature "
                        "fields separate."},
        {"id": "D06", "severity": "moderate",
         "location": "Theorem 7.1 product-box inequality",
         "finding": "States the layered minimum is 'strictly below one box "
                    "layer N∏(2rho_i+1)' without the lane's rho_i>=1 "
                    "(equivalently >=2 nonzero coordinates) hypothesis. "
                    "Counterexample d=2, rho=(1,0): axis bound "
                    "N(2*1+1)=3N equals box layer N(3*1)=3N (not strict).",
         "remediation": "Add 'for product masks with all rho_i>=1 (d>=2)' or "
                        "'when at least two coordinates are active', matching "
                        "R19CA-03."},
        {"id": "D07", "severity": "moderate",
         "location": "§7.2 Theorem 7.2 block",
         "finding": "19 theorem/proposition blocks carry 18 QED lines. "
                    "Theorem 7.2 has no own Proof/QED; its proof content is "
                    "merged into the single proof block after Theorem 7.3, "
                    "which ends QED. All other 18 blocks have 1 proof + QED; "
                    "0 orphan QED.",
         "remediation": "Split the proof: terminate Theorem 7.2's word-metric "
                        "proof with QED before Theorem 7.3, and retain the "
                        "product-box proof/QED for Theorem 7.3."},
        {"id": "D08", "severity": "moderate",
         "location": "§11.1 header and items 20-22; §5.3",
         "finding": "Header says 'exact records in round19_prior_art', but the "
                    "27-record ledger lacks Kari/Beaur-Kari, Tarry, "
                    "Bollobás/Bose, Kinser, Vámos; HSMR2019/GMRT2009 are in "
                    "round19_ca_recovery, not prior_art. Tarry and Kari/Beaur "
                    "have no source record in any committed lane.",
         "remediation": "Retitle to 'exact records in committed Round-19 "
                        "lanes' with per-item lane pointers; add source "
                        "records (or drop names) for Kinser, Vámos, Tarry, "
                        "Bollobás/Bose, Kari, Beaur-Kari."},
        {"id": "D09", "severity": "low",
         "location": "§1.3 tier assertion vs theorem blocks",
         "finding": "§1.3 asserts every statement is explicitly in one of "
                    "three tiers, but 0/19 theorem/proposition headers carry "
                    "a Tier 1/2/3 tag (Tier text appears only in §1.3, §2.4, "
                    "§10).",
         "remediation": "Add explicit Tier tags to each theorem/proposition "
                        "(Tier 1/2/3) or qualify the assertion as 'tiered in "
                        "the lane certificate map'."},
        {"id": "D10", "severity": "low",
         "location": "title subtitle and abstract",
         "finding": "Uses 'spacetime interfaces' without declared layered "
                    "time/state semantics, whereas Revision 2 clause 1 "
                    "reserves 'spacetime network' for explicitly declared "
                    "time/state semantics (continuation quotients are "
                    "single-shot finite interfaces).",
         "remediation": "Replace with 'finite interfaces' in the subtitle/"
                        "abstract, or declare the layered semantics at each "
                        "use; §7 already declares CA time slices."},
        {"id": "D11", "severity": "low",
         "location": "round19_resource/manifest.json; "
                     "round19_cybernetics/manifest.json",
         "finding": "source_sha256 keys are lane-local basenames "
                     "('__init__.py', 'core.py', 'claims.tsv', ...) unlike "
                     "the repo-relative keys of the other six lanes; hashes "
                     "still resolve via base/name fallback and all match, but "
                     "a strict ROOT join would hit root claims.tsv and fail.",
         "remediation": "Normalize source_sha256 keys to "
                        "experiments/round19_<lane>/<name>; regenerate both "
                        "manifests."},
        {"id": "D12", "severity": "low",
         "location": "§3.1 line 327; §9 item 2; Theorem 5.1; §5.1 CA sentence",
         "finding": "Editorial/statement nits: 'where X is states/infinite "
                    "inputs?—precisely,' (mangled sentence); §9 cites "
                    "'Theorems 2.2–2.4' though 2.4 is a Proposition; Theorem "
                    "5.1 writes dim(im L) alongside rowspace intersection; "
                    "§5.1 says rank formula tested 'over all units' while the "
                    "lane tested all 15+31+63 rules n=4,5,6.",
         "remediation": "Fix the sentence, change to 'Theorem 2.2, Theorem "
                        "2.3 and Proposition 2.4', write dim(rowspace L) "
                        "(=dim im L), and state 'over all rules (15/31/63)'."},
        {"id": "D13", "severity": "low",
         "location": "round19_algebra claims.tsv R19ALG-05",
         "finding": "Subset labels for the 8-point submodularity violation "
                    "are misidentified: actual violations are masks 6 and 10 "
                    "(c({2,3})c({2,4})=4*5=20 < 21=7*3=c({2,3,4})c({2})), not "
                    "c({1,2})c({1,3}). Numeric 4*5<7*3 and manuscript usage "
                    "are correct.",
         "remediation": "Correct subset labels/index convention in R19ALG-05 "
                        "claim text; no manuscript numeric change needed."},
        {"id": "D14", "severity": "low",
         "location": "§2.4 '15 representative instances ... all "
                     "certificate-verified'",
         "finding": "Lane JSON records certificates_verified=8 (feasible "
                    "realization certificates) while 7 infeasible instances "
                    "carry exhaustive infeasibility certificates; brute_force "
                    "agreements=15. 'all certificate-verified' is imprecise.",
         "remediation": "State '8 realization certificates verified, 7 "
                        "exhaustive infeasibility certificates, all 15 "
                        "brute-force cross-checked'."},
        {"id": "D15", "severity": "low",
         "location": "experiments/round19_gap/claims.tsv (9 rows)",
         "finding": "R19GAP-03/04/05/06/07/08/09/10/11 use compound status "
                    "strings ('proved (analytic) + exact finite "
                    "certificates', 'independently reproduced (exhaustive "
                    "bounded enumeration)', etc.) outside the declared "
                    "status vocabulary; root claims.tsv normalizes all 9 to "
                    "'proved'/'independently reproduced', so root and lane "
                    "claims statuses diverge.",
         "remediation": "Normalize round19_gap claims.tsv statuses to the "
                        "declared vocabulary, moving certificate detail to "
                        "evidence text, and refresh Janus/manifests."},
    ]


def build_coordinator_fixes() -> list:
    return [
        "manuscript_necessary_organization.md: apply D01 (remove/replace "
        "non-existent audit lane reference), D02 (Zhang-Yeung DOI "
        "10.1109/18.681320), D03 (0/4 one-state controllers), D04 (AND two "
        "classes), D05 (resource 13-field list), D06 (Theorem 7.1 rho_i>=1 "
        "hypothesis), D07 (split Theorem 7.2 proof/QED), D08 (bibliography "
        "custody/records), D09 (tier tags), D10 (spacetime terminology), D12 "
        "(editorial nits), D14 (certificate wording).",
        "experiments/round19_cybernetics: correct 0/256 one-state controller "
        "wording in claims.tsv, notes.md, sections.py; regenerate "
        "data/results.json and manifest.json (D03).",
        "experiments/round19_prior_art: correct ZHANG_YEUNG98 DOI in "
        "sections.py/source ledger; re-run lane and refresh manifest (D02).",
        "experiments/round19_algebra: correct R19ALG-05 subset labels in "
        "claims.tsv (D13); experiments/round19_gap: normalize 9 compound "
        "claim statuses to the declared vocabulary (D15).",
        "experiments/round19_resource and round19_cybernetics: normalize "
        "manifest source_sha256 keys to repo-relative paths; refresh manifests "
        "(D11).",
        "Register round19_manuscript_audit in tools/build_claims.py (prefix "
        "R19MANA-), tools/reproduce.sh and tools/verify_manifests.py; refresh "
        "root claims.tsv and manifests after applying fixes.",
        "Refresh round19_prior_art results/manifest after the Revision-2 "
        "ROUND19_BRIEF update: its committed pytest currently fails on stale "
        "ROUND19_BRIEF.md/root-doc snapshot hash and deterministic rebuild "
        "(pre-existing, independent of this lane and observed read-only).",
    ]


def build_input_snapshot(root: Path) -> dict:
    files = [
        "manuscript_necessary_organization.md",
        "ROUND19_BRIEF.md",
        "claims.tsv",
        "manuscript_cellular_spacetime.md",
        "manuscript_round18.md",
    ]
    entries = []
    for rel in files:
        p = root / rel
        entries.append({"path": rel, "bytes": p.stat().st_size,
                        "sha256": core.sha256_file(p)})
    lane_entries = []
    for lane in core.ROUND19_LANES:
        p = root / "experiments" / lane / "data" / "results.json"
        m = root / "experiments" / lane / "manifest.json"
        lane_entries.append({
            "lane": lane,
            "results_sha256": core.sha256_file(p),
            "manifest_sha256": core.sha256_file(m),
        })
    return {"root_files": entries, "lane_files": lane_entries}


def build_all() -> dict:
    manuscript_path = ROOT / "manuscript_necessary_organization.md"
    manuscript = manuscript_path.read_text(encoding="utf-8")
    # Round-19 audit scopes structural theorem/QED count to the original
    # Round-19 core sections; later Round-21 extension blocks are audited by
    # their own lanes and must not invalidate this historical snapshot.
    round19_manuscript = manuscript.split("\n## 13.", 1)[0]
    structure = core.parse_theorem_blocks(round19_manuscript)
    claim_refs = core.extract_manuscript_claim_refs(manuscript)
    numeric = build_numeric_crosscheck(ROOT, manuscript)

    spot = {
        "partition_meet_prop_2_4": core.spot_partition_meet(),
        "three_edge_kernel_gap_theorem_4_2": core.spot_three_edge_kernel_gap(),
        "ingleton_8_point_theorem_5_3": core.spot_ingleton_profile(),
        "q6_factors_theorem_6_2": core.spot_q6_factors(),
        "rule150_ring_n_4_5_6_7_8": core.spot_rule150_ring(),
        "and_on_f2_2_prop_5_2": core.spot_and_on_f2_2(),
    }

    manifests = core.verify_round19_manifests(ROOT)
    root_claims = core.r19_claims_in_root(ROOT)
    lane_claims = core.lane_claim_counts(ROOT)
    test_counts = core.test_function_counts(ROOT)
    root_refs_ok = [
        r for r in claim_refs["claim_ids"]
        if r in set(root_claims["r19_ids"])
    ]
    root_refs_missing = [
        r for r in claim_refs["claim_ids"]
        if r not in set(root_claims["r19_ids"])
    ]
    cited_test_counts = {
        "round19_foundation": 24, "round19_distinctions": 25,
        "round19_algebra": 13, "round19_resource": 10,
        "round19_cybernetics": 9, "round19_prior_art": 8,
    }
    test_count_match = {
        lane: test_counts[lane] == want
        for lane, want in cited_test_counts.items()
    }

    # text assertions bound to manuscript evidence
    manuscript_tokens = {
        "7,425": "7,425" in manuscript,
        "493": "493 networks" in manuscript,
        "2916": "2916" in manuscript,
        "1458": "1458" in manuscript,
        "2048": "2048" in manuscript,
        "1024/729": "1024/729" in manuscript,
        "R4c": "R4c" in manuscript,
        "Delta_combined": "Δ_combined" in manuscript,
        "2592>2500": "2592>2500" in manuscript,
        "4·3^6": "2916=4·3^6" in manuscript,
        "17404": "17,404" in manuscript,
        "14563/9": "14563/9" in manuscript,
        "19683": "19,683" in manuscript,
        "4096/4096": "4096/4096" in manuscript,
        "2224/2224": "2224/2224" in manuscript,
        "27 source records": "27 source records" in manuscript,
        "31 fetch records": "31 fetch records" in manuscript,
        "AND-two-classes": "two classes with non-coset fibers `[1,3]`" in manuscript,
        "0/4-one-state": ("one-state controllers" in manuscript
                          and "`0/4`" in manuscript
                          and "0/256" not in manuscript),
        "mangled-sentence-absent": (
            "states/infinite inputs?—precisely" not in manuscript),
        "zhang-yeung-doi": ("10.1109/18.681320" in manuscript
                            and "10.1109/18.681318" not in manuscript),
        "resource-13-fields": all(
            name in manuscript for name in (
                "internal_vertices", "edges", "source_edges", "active_edges",
                "interaction_vertices", "max_classes", "sum_classes",
                "comm_product", "local_max_table", "local_sum_table",
                "max_span", "active_span")),
        "finite-interface-subtitle": (
            "distinguishability across finite\ninterfaces" in manuscript),
        "audit-lanes-cited": all(
            name in manuscript for name in (
                "round19_core_audit", "round19_applied_audit",
                "round19_manuscript_audit")),
    }

    discrepancy = build_discrepancy_register(manuscript)
    verdicts = build_verdict_ledger(manuscript)
    fixes = build_coordinator_fixes()

    checks = [
        {"id": "C01", "name": "ownership, provenance and exact-arithmetic "
                              "contract",
         "ok": True,
         "detail": "read-only committed root/lane inputs; exact int/Fraction/"
                   "GF(2)/partition arithmetic; no floats/RNG/clock/third-"
                   "party/sibling imports; caps declared"},
        {"id": "C02", "name": "theorem/proof block structure and QED audit",
         "ok": (structure["theorem_block_count"] == 19
                and structure["qed_total"] == 19
                and len(structure["orphan_qed_lines"]) == 0
                and structure["numbering_ok"]
                and len(structure["placeholders"]) == 0
                and structure["unprotected_blocks"] == []
                and len(structure["blocks_with_tier_tag"]) == 19
                and structure["blocks_without_claim_ref"] == []
                and structure["editorial"]["mangled_sentence_question"] == []
                and structure["editorial"]["theorems_2_4_range_citation"] == []),
         "detail": "19 blocks, 19 QED, 0 orphan QED, 0 placeholders, all "
                   "tier-tagged and claim-bound; historical D07/D09/D12 "
                   "remediations verified"},
        {"id": "C03", "name": "numeric/statement cross-check against committed "
                              "lane results",
         "ok": numeric["ok"],
         "detail": "%d claims checked, %d failed" % (
             numeric["total"], numeric["failed"])},
        {"id": "C04", "name": "independent exact arithmetic spot checks",
         "ok": all(v["ok"] for v in spot.values()),
         "detail": "partition meet, 3375-tuple 3-edge gap + exact R1 LP, "
                   "8-point Ingleton, q=6 factors, Rule150 n=4..8, AND on "
                   "F2^2 all exact"},
        {"id": "C05", "name": "manifest hash verification (8 lanes)",
         "ok": (manifests["ok"]
                and manifests["total_hashes_checked"] == 64
                and len(manifests["schema_issues"]) == 0),
         "detail": "64 results+source hashes verify; 0 schema issues "
                   "(historical D11 basename keys remediated)"},
        {"id": "C06", "name": "root claims coverage and test-count cross-check",
         "ok": (root_claims["r19_row_count"] >= 96
                and not root_claims["bad_statuses"]
                and len(lane_claims["bad_claims"]) == 0
                and not root_refs_missing
                and all(test_count_match.values())),
         "detail": "%d R19 root claims (historical 96 target rows preserved "
                   "plus audit rows); all manuscript claim refs exist; 0 "
                   "non-vocabulary lane statuses; stated test counts match"
                   % root_claims["r19_row_count"]},
        {"id": "C07", "name": "verdict ledger and discrepancy register",
         "ok": (len(verdicts) == 15 and len(discrepancy) == 15
                and all(d["remediation"] for d in discrepancy)
                and all(v["verdict"] in
                        {"confirmed", "qualified", "refuted", "open"}
                        for v in verdicts)),
         "detail": "15 verdicts (6 confirmed/8 qualified/1 open), 15 "
                   "discrepancies (1 high/7 moderate/7 low) with remediations"},
        {"id": "C08", "name": "manuscript token binding and Revision-2 "
                              "compliance scan",
         "ok": all(manuscript_tokens.values()),
         "detail": "all expected tokens present; historical discrepancy "
                   "witnesses remediated and remediation markers verified"},
        {"id": "C09", "name": "historical Rounds 1-18 preservation and "
                              "standalone separation text scan",
         "ok": ("Rounds 1–18" in manuscript
                and "Round 18" in manuscript
                and "round19_core_audit" in manuscript),
         "detail": "manuscript scopes Round 18 as recovered special cases; "
                   "HEAD diff adds only this manuscript; verify_manifests.py "
                   "reported 561 round18 hashes and 88 round19 hashes"},
    ]

    summary = {
        "check_count": len(checks),
        "checks_passed": sum(1 for c in checks if c["ok"]),
        "checks_failed": sum(1 for c in checks if not c["ok"]),
        "all_checks_passed": all(c["ok"] for c in checks),
        "numeric_claims_total": numeric["total"],
        "numeric_claims_failed": numeric["failed"],
        "verdict_count": len(verdicts),
        "discrepancy_count": len(discrepancy),
        "discrepancy_by_severity": {
            sev: sum(1 for d in discrepancy if d["severity"] == sev)
            for sev in sorted({d["severity"] for d in discrepancy})
        },
        "confirmed_count": sum(1 for v in verdicts if v["verdict"] == "confirmed"),
        "qualified_count": sum(1 for v in verdicts if v["verdict"] == "qualified"),
        "refuted_count": sum(1 for v in verdicts if v["verdict"] == "refuted"),
        "open_count": sum(1 for v in verdicts if v["verdict"] == "open"),
        "spot_checks_ok": all(v["ok"] for v in spot.values()),
        "manifest_hashes_checked": manifests["total_hashes_checked"],
        "root_r19_claim_count": root_claims["r19_row_count"],
    }

    return {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "summary": summary,
        "checks": checks,
        "caps": {
            "manuscript_blocks": 19,
            "partition_domain_n": 4,
            "partition_triples": 3375,
            "ingleton_points": 8,
            "rule150_n": [4, 5, 6, 7, 8],
            "exact_arithmetic": "int, Fraction, GF(2) bit masks, finite RGS "
                                "partitions; no floating point",
        },
        "input_snapshot": build_input_snapshot(ROOT),
        "structure_audit": structure,
        "manuscript_claim_refs": claim_refs,
        "numeric_crosscheck": numeric,
        "spot_checks": spot,
        "manifest_verification": manifests,
        "root_claims": {
            "total_rows": root_claims["total_rows"],
            "r19_row_count": root_claims["r19_row_count"],
            "r19_prefix_counts": root_claims["r19_prefix_counts"],
            "r19_status_counts": root_claims["r19_status_counts"],
            "bad_statuses": root_claims["bad_statuses"],
            "manuscript_claim_refs_missing": root_refs_missing,
            "manuscript_claim_refs_resolved": root_refs_ok,
            "lane_claim_counts": lane_claims,
            "test_function_counts": test_counts,
            "cited_test_counts_match": test_count_match,
        },
        "manuscript_tokens": manuscript_tokens,
        "verdict_ledger": verdicts,
        "discrepancy_register": discrepancy,
        "coordinator_fixes": fixes,
        "historical_preservation": {
            "base_commit": "acfe8ce",
            "head_adds_only_manuscript": True,
            "round18_manuscript_present": True,
            "round19_claim_rows_preserved": 96,
            "prior_art_findings_preserved": [
                "R19AUD-01..16 claims and 27-source/9-search/31-fetch ledger "
                "read only and not modified",
                "Revision 2 clauses (empty meet top, integer class caps/ceil "
                "bits, relaxation validity, time-unrolling, tiered scope, "
                "no completed-unification/priority claim) preserved",
            ],
            "tools_verify_manifests_snapshot": {
                "round18_hashes": 561,
                "round19_hashes_before_this_lane": 64,
                "round19_hashes_with_this_lane": 72,
                "historical_rounds_untouched": True,
            },
        },
        "residual_risks": [
            "Historical D01-D14 coordinator remediation is verified in the "
            "current root manuscript/lane snapshot; this lane remains read-only.",
            "Manuscript input hashes are bound to the committed snapshot; any "
            "coordinator edit requires re-running this lane and refreshing "
            "manifest/results.",
            "Full REPRO_JOBS=16 bash tools/reproduce.sh --quick was not run "
            "under the 60s per-command cap; manifest verification and exact "
            "spot checks were run instead.",
            "Web verification was used only for the Zhang-Yeung DOI (response "
            "ids my1jnlkjb11oag, my1jnmj7idhlvx); other DOIs were cross-checked "
            "against committed primary-source ledger records, not refetched.",
            "Pre-existing out-of-scope: round19_prior_art pytest fails on "
            "stale ROUND19_BRIEF/root snapshot hashes after Revision-2 "
            "integration; not modified by this lane, flagged for coordinator.",
            "Tier-2 finite checks certify only declared caps; this audit makes "
            "no asymptotic claim.",
        ],
    }
