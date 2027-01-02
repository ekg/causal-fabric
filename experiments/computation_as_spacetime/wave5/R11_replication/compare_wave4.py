"""Compare R11 independent replication outputs to stored Wave-4 results.

This script is deliberately separate from replicate_wave4.py: the replication
is generated without reading Wave-4 results, and this comparison is performed
afterwards.  Writes comparison.json and exits nonzero on any field mismatch.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
W4 = ROOT / "experiments" / "computation_as_spacetime" / "wave4"


def load(path):
    return json.loads(path.read_text())


def main():
    ours = load(HERE / "results.json")
    r1w = load(W4 / "R1_contextual_boundary" / "results.json")
    r7w = load(W4 / "R7_conflict_coverings" / "results.json")
    r8w = load(W4 / "R8_factorization" / "results.json")

    checks = []

    def check(name, got, want):
        ok = got == want
        checks.append({"name": name, "match": ok, "ours": got, "wave4": want})
        return ok

    # ---------------- R1 ----------------
    o1 = ours["R1"]
    w1 = r1w["classical_models"]
    for model in ("parity_triangle", "mermin_square"):
        wm = w1[model]
        om = o1[model]
        check(f"R1.{model}.global_sections", om["global_sections"],
              wm["global_section_count"])
        check(f"R1.{model}.local_sections", om["local_sections_per_context"],
              wm["local_section_counts"])
        check(f"R1.{model}.gf2_rank_coefficients", om["gf2_rank_coefficients"],
              wm["gf2"]["coefficient_rank"])
        check(f"R1.{model}.gf2_rank_augmented", om["gf2_rank_augmented"],
              wm["gf2"]["augmented_rank"])
    ws = r1w["parity_stochastic_diagonal_obstruction"]
    os = o1["parity_stochastic"]
    check("R1.parity_stochastic.n_constraints", os["n_equations"],
          ws["n_constraints"])
    check("R1.parity_stochastic.rank_coeff", os["coefficient_rank"],
          ws["coefficient_rank"])
    check("R1.parity_stochastic.rank_aug", os["augmented_rank"],
          ws["augmented_rank"])
    check("R1.parity_stochastic.free_dimension", os["free_dimension"],
          ws["linear_solution_free_dimension"])
    check("R1.parity_stochastic.nonnegative_joint_exists",
          os["nonnegative_joint_exists"], ws["nonnegative_joint_exists"])
    check("R1.parity_stochastic.bounds", os["free_parameter_bounds"],
          [ws["lower_bound_on_free_parameter"],
           ws["upper_bound_on_free_parameter"]])
    pm = r1w["process_matrix"]
    for label, key in (("protocol_ocb", "ocb_process"),
                       ("protocol_pinched", "pinched_process")):
        og = o1["ocb"][label]
        wg = pm[key]["game"]
        for field in ("all_outcome_probabilities_normalized",):
            check(f"R1.{label}.{field}", og[field], wg[field])
        check(f"R1.{label}.violates_causal_inequality",
              og["violates_causal_bound_3_4"],
              wg["violates_causal_inequality"])
        for field in ("P_x_eq_b_given_bprime0",
                      "P_y_eq_a_given_bprime1", "p_succ", "violation_margin"):
            check(f"R1.{label}.{field}", og[field], wg[field]["exact"])
    check("R1.ocb.T1_squared_identity", o1["ocb"]["algebra"]["T1_squared_identity"],
          pm["ocb_process"]["psd_proof"]["T1_squared_identity"])
    check("R1.ocb.T2_squared_identity", o1["ocb"]["algebra"]["T2_squared_identity"],
          pm["ocb_process"]["psd_proof"]["T2_squared_identity"])
    check("R1.ocb.anticommute", o1["ocb"]["algebra"]["T1_T2_anticommute"],
          pm["ocb_process"]["psd_proof"]["T1_T2_anticommute"])
    check("R1.ocb.trace", o1["ocb"]["algebra"]["trace_W"],
          pm["ocb_process"]["trace"]["exact"])
    check("R1.ocb.Pplus_trace", o1["ocb"]["algebra"]["trace_Pplus"],
          pm["ocb_process"]["psd_proof"]["P_plus_trace"]["exact"])

    # ---------------- R7 ----------------
    o7 = ours["R7"]
    w7 = r7w["prime_conflict_fabrics"]
    check("R7.fabric_counts",
          {str(k): v for k, v in o7["conflict_fabric_counts_on_k_events"].items()},
          w7["minimum_base_past_view_fibration"]["cover_2"]["fabrics_tested_by_size"])
    check("R7.diamond_base.configurations", o7["diamond_base"]["configurations"],
          w7["base"]["num_configurations"])
    for s in ("2", "3"):
        oc = o7["covers"][s]
        wc = w7["covers"][s]
        fc = wc["fibration_checks"]
        check(f"R7.cover{s}.events", oc["events"], wc["num_events"])
        check(f"R7.cover{s}.configurations", oc["configurations"],
              wc["num_configurations_sym_conflict"])
        check(f"R7.cover{s}.order_components", oc["order_components"],
              wc["order_disconnected_components"])
        check(f"R7.cover{s}.order_fibration", oc["order_fibration"],
              fc["is_order_fibration"])
        check(f"R7.cover{s}.weak_conflict_fibration",
              oc["weak_conflict_fibration"], fc["is_weak_conflict_fibration"])
        check(f"R7.cover{s}.strong_conflict_fibration",
              oc["strong_conflict_fibration"], fc["is_strong_conflict_fibration"])
        check(f"R7.cover{s}.intra_fibre_pairs",
              oc["intra_fibre_ordered_conflict_pairs"],
              fc["intra_fibre_conflict_pairs"])
        check(f"R7.cover{s}.past_views_equal", oc["all_past_views_equal_base_image"],
              wc["all_past_views_equal_base_image"])
    omb = o7["minimum_base_enumeration"]
    for s in ("2", "3"):
        ow = w7["minimum_base_past_view_fibration"][f"cover_{s}"]
        check(f"R7.minbase F{s}.tested_by_size",
              omb[f"F_{s}"]["fabrics_tested_by_size"],
              ow["fabrics_tested_by_size"])
        check(f"R7.minbase F{s}.admitting_by_size",
              {k: v["admitting"] for k, v in omb[f"F_{s}"]["admitting_by_size"].items()},
              {k: v["admitting"] for k, v in ow["admitting_by_size"].items()})
        check(f"R7.minbase F{s}.admitting_count",
              omb[f"F_{s}"]["admitting_fabric_count"],
              ow["admitting_fabric_count"])
        check(f"R7.minbase F{s}.iso_classes",
              omb[f"F_{s}"]["admitting_isomorphism_classes"],
              ow["admitting_isomorphism_classes"])
        check(f"R7.minbase F{s}.minimum_size",
              omb[f"F_{s}"]["minimum_size"], ow["minimum_size"])
    # Poset event structures B/P/V
    for name in ("B", "P", "V"):
        of = o7["structures"][name]
        wf = r7w["poset_event_structures"][name]
        check(f"R7.{name}.events", of["events"], len(wf["events"]))
        check(f"R7.{name}.configurations", of["configurations"],
              wf["num_configurations"])
        if "maximal_configurations" in wf:
            check(f"R7.{name}.maximal_configurations",
                  of["maximal_configurations"], len(wf["maximal_configurations"]))
        check(f"R7.{name}.event_set_family_hereditary",
              of["event_set_family_hereditary"],
              wf["family_properties"]["event_set_family_hereditary"])
        check(f"R7.{name}.prefix_closed", of["prefix_closed"],
              wf["family_properties"]["prefix_closed"])
        check(f"R7.{name}.coherent", of["coherent"],
              wf["family_properties"]["coherent"])
    for name in ("B", "P", "V"):
        od = o7["structures"][name]
        wd = r7w["poset_event_structures"][name]["derived_conflict"]
        check(f"R7.{name}.derived_conflict_pairs",
              od["derived_conflict_ordered_pairs"], wd["num_pairs"])
        check(f"R7.{name}.derived_conflict_hereditary",
              od["derived_conflict_hereditary"],
              wd["hereditary_wrt_union_of_local_orders"])
    op = o7["P_to_B"]
    wpt = r7w["poset_event_structures"]["p_to_B"]
    check("R7.P_to_B.all_fibres_2", op["all_fibres_size_2"],
          all(v == 2 for v in wpt["fibre_sizes"].values()))
    check("R7.P_to_B.cooccurrence_connected",
          op["cooccurrence_graph_connected"],
          r7w["poset_event_structures"]["P"]["cooccurrence_graph"]["connected"])
    check("R7.P_to_B.sheet_swap_automorphism",
          op["sheet_swap_automorphism"],
          r7w["independent_checks"]["P_sheet_swap_automorphism"])
    check("R7.P_to_B.proper_hist_match", op["proper_hist_profile_match"],
          r7w["independent_checks"]["P_to_B_proper_base_non_none"])
    ov = o7["V_partition"]
    wv = r7w["poset_event_structures"]["p_to_V"]
    check("R7.V_partition.weak_unlabelled_valid",
          ov["weak_unlabelled_valid"], wv["weak_set_unlabelled"])
    check("R7.V_partition.weak_labelled_valid",
          ov["weak_labelled_valid"], wv["weak_set_labelled"])
    check("R7.V_partition.poset_unlabelled_valid",
          ov["poset_unlabelled_valid"], wv["poset_unlabelled"])
    check("R7.V_partition.poset_labelled_valid",
          ov["poset_labelled_valid"], wv["poset_labelled"])
    check("R7.R6_oriented_caveat.symmetric",
          o7["R6_oriented_caveat"]["stored_relation_symmetric"],
          w7["covers"]["2"]["stored_orientation"]["is_symmetric"])
    check("R7.R6_oriented_caveat.orientation_closed",
          o7["R6_oriented_caveat"]["orientation_closed"],
          w7["covers"]["2"]["stored_orientation"]["oriented_hereditary"])
    check("R7.R6_oriented_caveat.sym_hereditary",
          o7["R6_oriented_caveat"]["symmetrization_hereditary"],
          w7["covers"]["2"]["symmetrized_conflict"]["symmetric_hereditary"])
    check("R7.R6_oriented_caveat.sym_equals_derived",
          o7["R6_oriented_caveat"]["symmetrization_equals_derived_conflict"],
          w7["covers"]["2"]["symmetrized_conflict"]["equals_derived_conflict"])
    # Minimum-base iso tables for P
    wb = r7w["minimum_base_enumeration"]["P"]
    for mode in ("weak_unlabelled", "weak_labelled", "poset_unlabelled",
                 "poset_unlabelled_hist", "proper_labelled"):
        if mode in wb:
            check(f"R7.P.base.{mode}.iso",
                  o7["base_counts"]["P"][mode]["iso_classes_by_size"],
                  wb[mode]["iso_classes_by_size"])
            check(f"R7.P.base.{mode}.valid_count",
                  o7["base_counts"]["P"][mode]["valid_partition_count"],
                  wb[mode]["valid_partition_count"])

    # ---------------- R8 ----------------
    o8 = ours["R8"]
    w8f = r8w["factorization_invariants"]
    wor = w8f["rows"]
    oor = o8["factorization_table"]
    check("R8.factorization.number_of_rows", len(oor), len(wor))
    for a, b in zip(oor, wor):
        key = f"R8.factorization.n{a['n']}.A{a['A']}"
        check(key + ".exhaustive", a["exhaustive"], b["exhaustive_partitions"])
        check(key + ".partitions_checked", a["partitions_checked"],
              b["n_partitions_checked"])
        check(key + ".min_m", a["min_m"], b["min_m"])
        check(key + ".ord", a["ord_min"], b["ord_min"])
        check(key + ".beta", a["beta_min"], b["beta_min"])
        check(key + ".matches", a["matches"], b["matches_theorem_A"])
    ocs = o8["single_corner"]
    wcs = w8f["single_corner_E5"]
    check("R8.E5.A1_join_loss", ocs["A1_join_loss"],
          wcs["A1_two_component"]["join_loss"])
    check("R8.E5.A1_ord", ocs["A1_ord"], wcs["A1_two_component"]["ord"])
    check("R8.E5.A2_join_loss", ocs["A2_join_loss"],
          wcs["A2_one_block"]["join_loss"])
    check("R8.E5.A2_ord", ocs["A2_ord"], wcs["A2_one_block"]["ord"])
    oj = o8["join_loss_identity_350"]
    wj = r8w["join_loss_support_intersections"]["exhaustive_small_2x2"]
    check("R8.join.checked", oj["realizations_checked"],
          wj["realizations_checked"])
    check("R8.join.identity_holds", oj["identity_holds_count"],
          wj["identity_holds_count"])
    check("R8.join.lossless_iff", oj["lossless_iff_L1_L2_count"],
          wj["lossless_iff_L1_L2_count"])
    check("R8.join.lossless_realizations", oj["lossless_realizations"],
          wj["lossless_realizations"])
    oprem = o8["premium"]
    w2 = r8w["lossless_premium"]["exhaustive_small_specs_Q2"]
    w3 = r8w["lossless_premium"]["exhaustive_small_specs_Q3"]
    oq = {row["Q_size"]: row for row in oprem["exhaustive_Q_le_3"]}
    for q, wq in ((2, w2), (3, w3)):
        check(f"R8.premium.Q{q}.specs", oq[q]["specs"], wq["specs_checked"])
        check(f"R8.premium.Q{q}.positive", oq[q]["positive_premium"],
              wq["positive_premium_specs"])
        check(f"R8.premium.Q{q}.max", oq[q]["max_premium"],
              wq["max_premium"])
    wcaf = r8w["lossless_premium"]["complete_availability_family"]["rows"]
    check("R8.complete.premium_sequence",
          oprem["complete_availability_premium_m_1_to_8"],
          [row["premium_formula"] for row in wcaf])
    check("R8.complete.exhaustive_peaks_m_le_3",
          {k: oprem["complete_availability_exhaustive_min_peak_m_le_3"][k]
           for k in ("1", "2", "3")},
          {str(row["m"]): row["exhaustive_min_peak_m_le_3"]
           for row in wcaf[:3]})

    mismatches = [c for c in checks if not c["match"]]
    out = {
        "schema": "computation_as_spacetime_wave5_R11_comparison_v1",
        "total_checks": len(checks),
        "matches": len(checks) - len(mismatches),
        "mismatches": len(mismatches),
        "all_match": not mismatches,
        "mismatch_details": mismatches,
        "checks": checks,
    }
    (HERE / "comparison.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: out[k] for k in
                      ("total_checks", "matches", "mismatches", "all_match")},
                     indent=2))
    if mismatches:
        for m in mismatches:
            print("MISMATCH", m["name"], "ours=", m["ours"], "wave4=", m["wave4"])
    raise SystemExit(0 if not mismatches else 1)


if __name__ == "__main__":
    main()
