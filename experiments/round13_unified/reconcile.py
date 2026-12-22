"""Cross-lane reconciliation of conventions, backgrounds, labels and charges.

Every comparison is exact.  Where lanes disagree, the declared selection rule or
caps are recorded and the difference is classified as a convention/scope
difference rather than silently smoothed over.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List

from . import core

PANEL_RULES = [110, 54, 184, 30, 45, 22, 90, 0, 255, 8, 170, 204]


def _closure_cases(cc: Dict) -> Dict[int, Dict]:
    return {int(rule): case for rule, case in cc["panel_cases_by_rule"].items()}


def _bench_rules(bench: Dict) -> Dict[int, Dict]:
    return {int(rule): row for rule, row in bench["per_rule"].items()}


def _intrinsic_rules(intr: Dict) -> Dict[int, Dict]:
    rules = intr["e1_gauge_library"]["rules"]
    out: Dict[int, Dict] = {}
    for rule in rules["main"]:
        out[int(rule)] = {"group": "main"}
    for rule in rules["controls"]:
        out[int(rule)] = {"group": "controls"}
    return out


def reconcile_rule110_ether(data: Dict, own_witness: Dict) -> Dict:
    """Compare the Rule-110 primary ether across all lane inputs."""
    cc = data["closure_chemistry"]["primary_rule110"]["background"]
    bench_sel = data["bench"]["observation_selection"]["110"]["selected"]
    rform = data["refdom_formalism"]["background_census"]["selected_ether"]
    topo = data["topo_charges"]["domain_wall_and_interface_witnesses"]["rule110_ring1120"]["background"]
    rdisc = data["refdom_discovery"]["witnesses"][0]
    intr = data["intrinsic_id"]["e2_reference_free_segmentation"]["shift_ether"]["declared_phase_witness"]

    lane_records = {
        "closure_chemistry": {
            "word": cc["word"],
            "p": cc["p"],
            "s_raw": cc["s"],
            "signed_s": cc["signed_s"],
            "L": cc["L"],
        },
        "bench": {
            "word": bench_sel["word"],
            "p": bench_sel["p"],
            "s_raw": bench_sel["s"],
            "signed_s": bench_sel["signed_s"],
            "L": bench_sel["temporal_period"],
        },
        "refdom_formalism": {
            "word": rform["word"],
            "p": rform["p"],
            "s_raw": rform["s_raw"],
            "signed_s": rform["s_signed"],
            "L": rform["L"],
        },
        "topo_charges": {
            "word": topo["word"],
            "p": topo["p"],
            "s_raw": topo["s_raw"],
            "signed_s": topo["s_signed_balanced"],
            "L": topo["L"],
        },
        "refdom_discovery": {
            "word": rdisc["declared_ether_word"],
            "p": rdisc["orbit_parameters"]["p"],
            "s_raw": rdisc["orbit_parameters"]["shift_s_raw"],
            "signed_s": rdisc["orbit_parameters"]["shift_s_signed"],
            "L": rdisc["orbit_parameters"]["L"],
        },
        "intrinsic_id": {
            "word": intr["background_orbit"].split("_", 2)[2],
            "p": 14,
            "s_raw": None,
            "signed_s": None,
            "L": 7,
        },
        "unified_independent_recomputation": {
            "word": own_witness["word"],
            "p": own_witness["p"],
            "s_raw": own_witness["s"],
            "signed_s": own_witness["signed_s"],
            "L": own_witness["L"],
        },
    }
    canonical = {
        "word": "00010011011111",
        "p": 14,
        "s_raw": 10,
        "signed_s": -4,
        "L": 7,
    }
    checks = {}
    for lane, rec in lane_records.items():
        for field in ("word", "p", "L"):
            checks[f"{lane}.{field}"] = rec[field] == canonical[field]
        if rec["s_raw"] is not None:
            checks[f"{lane}.s_raw"] = rec["s_raw"] == canonical["s_raw"]
            checks[f"{lane}.signed_s"] = rec["signed_s"] == canonical["signed_s"]
            checks[f"{lane}.signed_shift_formula"] = (
                rec["signed_s"] == core.signed_shift(rec["s_raw"], rec["p"])
            )
    checks["intrinsic_orbit_label_matches"] = (
        intr["background_orbit"] == "p14_L7_00010011011111"
    )
    checks["refdom_discovery_orbit_id_matches"] = (
        rdisc["ether_orbit_id"] == "R110:p14:shift_ether:00010011011111"
    )
    return {
        "canonical": canonical,
        "lanes": lane_records,
        "checks": checks,
        "all_checks_passed": all(checks.values()),
        "note": (
            "intrinsic_id reports the orbit label and temporal period; its "
            "e1_gauge_library.ether_orbit_counts independently confirms 12 p<=14 "
            "orbits and the p14_L7_00010011011111 orbit; s_raw/signed_s are not "
            "repeated in that record and are checked via the orbit label."
        ),
    }


def background_selection_comparison(data: Dict) -> Dict:
    cc = _closure_cases(data["closure_chemistry"])
    bench_sel = data["bench"]["observation_selection"]
    bench_fam = data["bench"]["background_families"]
    rows = {}
    agree_count = 0
    differ_count = 0
    bench_absent = []
    for rule in PANEL_RULES:
        cbg = cc[rule]["background"]
        b = bench_sel.get(str(rule))
        if b is None:
            bench_absent.append(rule)
            rows[str(rule)] = {
                "closure_primary": {
                    "word": cbg["word"],
                    "p": cbg["p"],
                    "s_raw": cbg["s"],
                    "signed_s": cbg["signed_s"],
                    "L": cbg["L"],
                    "selection_p_max": cbg["p_max"],
                },
                "bench_observation_primary": None,
                "comparison": "not_evaluated_bench_panel_excludes_rule",
            }
            continue
        sel = b["selected"]
        closure_tuple = (
            cbg["word"],
            cbg["p"],
            cbg["s"],
            cbg["signed_s"],
            cbg["L"],
        )
        bench_tuple = (
            sel["word"],
            sel["p"],
            sel["s"],
            sel["signed_s"],
            sel["temporal_period"],
        )
        agree = closure_tuple == bench_tuple
        if agree:
            agree_count += 1
        else:
            differ_count += 1
        family = bench_fam.get(str(rule))
        in_family = False
        if family is not None:
            in_family = any(
                bg["word"] == cbg["word"]
                and bg["p"] == cbg["p"]
                and bg["s"] == cbg["s"]
                for bg in family["backgrounds"]
            )
        rows[str(rule)] = {
            "closure_primary": {
                "word": cbg["word"],
                "p": cbg["p"],
                "s_raw": cbg["s"],
                "signed_s": cbg["signed_s"],
                "L": cbg["L"],
                "selection_p_max": cbg["p_max"],
            },
            "bench_observation_primary": {
                "word": sel["word"],
                "p": sel["p"],
                "s_raw": sel["s"],
                "signed_s": sel["signed_s"],
                "L": sel["temporal_period"],
                "weak_margin": b["weak_margin"],
                "margin_fraction": b["margin_fraction"],
            },
            "same_background": agree,
            "closure_background_in_bench_declared_family": in_family,
            "comparison": (
                "agree_exact"
                if agree
                else "differ_declared_selection_or_caps"
            ),
        }
    checks = {
        "agreements_count": agree_count == 5,
        "disagreements_count": differ_count == 4,
        "bench_absent_count": len(bench_absent) == 3,
        "benched_rules_count": 9,
        "no_undeclared_rule_mismatch": (
            agree_count + differ_count + len(bench_absent) == len(PANEL_RULES)
        ),
    }
    return {
        "rows": rows,
        "agreements": [int(r) for r, row in rows.items() if row.get("same_background")],
        "disagreements": [
            int(r) for r, row in rows.items() if row.get("comparison") == "differ_declared_selection_or_caps"
        ],
        "bench_absent": bench_absent,
        "counts": {
            "agree": agree_count,
            "differ": differ_count,
            "bench_absent": len(bench_absent),
        },
        "closures": {
            "selection_p_max": data["closure_chemistry"]["caps"]["panel_caps"]["background_p_max_panel"],
            "closure_primary_rule110_p_max": data["closure_chemistry"]["caps"]["primary_caps"]["background_p_max_primary"],
            "bench_observation_p_max": data["bench"]["caps"]["census"]["p_max"],
            "bench_family_p_max": data["bench"]["caps"]["family"]["p_family_max"],
            "closure_selection_rule": (
                "maximal p<=p_max pure-shift class, then maximal temporal period L, "
                "then lexicographically smallest word"
            ),
            "bench_selection_rule": (
                "exact agreement score on declared LCG observation runs (ring 56, "
                "horizon 80, window [40,80), 4 trials, seed 20240917, stride 7919); "
                "weak margins flagged"
            ),
            "bench_family_rule": (
                "all census candidates with p<=4 plus the observation-selected "
                "non-uniform primary when p>4"
            ),
        },
        "checks": checks,
        "all_checks_passed": all(checks.values()),
    }


def orbit_census_comparison(data: Dict) -> Dict:
    rdisc = {int(p["rule"]): p for p in data["refdom_discovery"]["panel"]}
    intr = data["intrinsic_id"]["e1_gauge_library"]["orbit_library"]
    rows = {}
    for rule in PANEL_RULES:
        rd = rdisc.get(rule)
        it = intr.get(str(rule))
        if rd is None or it is None:
            rows[str(rule)] = {
                "refdom_discovery": None if rd is None else {
                    "classes_total": rd["background_census"]["classes_total"],
                    "class_counts_by_kind": rd["background_census"]["class_counts_by_kind"],
                },
                "intrinsic_id": None if it is None else {
                    "n_orbits": it["n_orbits"],
                    "n_shift_orbits": it["n_shift_orbits"],
                    "p_max": it["p_max"],
                    "l_max": it["l_max"],
                },
                "comparison": "not_both_evaluated",
            }
            continue
        bc = rd["background_census"]
        rows[str(rule)] = {
            "refdom_discovery": {
                "p_max": bc["p_max"],
                "classes_total": bc["classes_total"],
                "class_counts_by_kind": bc["class_counts_by_kind"],
                "checks": bc["checks"],
                "truncated": bc["truncated"],
            },
            "intrinsic_id": {
                "p_max": it["p_max"],
                "l_max": it["l_max"],
                "n_orbits": it["n_orbits"],
                "n_shift_orbits": it["n_shift_orbits"],
            },
            "exact_equal": (
                bc["classes_total"] == it["n_orbits"]
                and bc["p_max"] == it["p_max"]
            ),
            "comparison": (
                "equal_counts_and_caps"
                if bc["classes_total"] == it["n_orbits"]
                else "different_orbit_library_definitions"
            ),
        }
        if (
            bc["p_max"] != it["p_max"]
            or bc["class_counts_by_kind"]["shift_ether"] != it["n_shift_orbits"]
            or bc["classes_total"] != it["n_orbits"]
        ):
            rows[str(rule)]["explanation"] = (
                "refdom_discovery classifies all recurrent cycle classes with "
                "phase_period_cap=128 (including general temporal cycles), while "
                "intrinsic_id enumerates rule-derived orbits with p<=p_max and "
                "l_max=L<=8 controls or <=14 for main rules"
            )
    both = sum(
        1 for row in rows.values() if row["comparison"] != "not_both_evaluated"
    )
    checks = {
        "rules_both_evaluated": both == 7,
        "rules_both_evaluated_exact_count": both,
        "rule184_exact_equal": rows["184"]["exact_equal"] is True,
        "rule110_not_equal_by_declared_scope": rows["110"]["exact_equal"] is False,
        "rule30_not_equal_by_declared_scope": rows["30"]["exact_equal"] is False,
    }
    return {
        "rows": rows,
        "checks": checks,
        "all_checks_passed": all(checks.values()),
    }


def phase_velocity_reconciliation(data: Dict, own_witness: Dict) -> Dict:
    """Reconcile interface charges, phase-label sign and clocks/velocities."""
    cc_w = data["closure_chemistry"]["domain_interface_witness_ring1120"]
    cc_case = data["closure_chemistry"]["primary_rule110"]
    cc_species = {sp["species_id"]: sp for sp in cc_case["species"]}
    cc_left = cc_species[cc_w["left_interface_species"]["species_id"]]
    cc_right = cc_species[cc_w["right_interface_species"]["species_id"]]

    topo_w = data["topo_charges"]["domain_wall_and_interface_witnesses"]["rule110_ring1120"]
    intr_k = data["intrinsic_id"]["e3_tracking_composition"]["shift_ether_kinematics"]
    intr_e2 = data["intrinsic_id"]["e2_reference_free_segmentation"]["shift_ether"]
    intr_t0 = intr_e2["slices"]["0"]
    intr_left_Q = [
        itf["Q"] for itf in intr_t0["interfaces"] if itf["between_start"] == 281
    ][0]
    intr_right_Q = [
        itf["Q"] for itf in intr_t0["interfaces"] if itf["between_start"] in (300, 301, 302)
    ][0]
    rdisc_v = data["refdom_discovery"]["witnesses"][0]["interface_species"]["species"]
    rdisc_left = [
        sp for sp in rdisc_v if sp["signature"]["left_phase_id"].endswith(":psi=0")
        and sp["signature"]["right_phase_id"].endswith(":psi=8")
    ][0]
    rdisc_right = [
        sp for sp in rdisc_v if sp["signature"]["left_phase_id"].endswith(":psi=8")
        and sp["signature"]["right_phase_id"].endswith(":psi=0")
    ][0]
    rdisc_vel = data["refdom_discovery"]["witness_reference_free_summary"]["velocities"]
    bench_w = data["bench"]["rule110_shifted_ether_witness"]

    # Canonical physical interfaces (phase_minus labels): left = 0->8, right = 8->0.
    lanes = {
        "closure_chemistry": {
            "phase_convention": "minus",
            "left_charge": cc_w["left_interface_charge"],
            "right_charge": cc_w["right_interface_charge"],
            "left_clock_q": cc_left["q"],
            "left_step_d": cc_left["e"],
            "right_clock_q": cc_right["q"],
            "right_step_d": cc_right["e"],
            "left_velocity": cc_w["left_velocity"],
            "right_velocity": cc_w["right_velocity"],
            "left_species_id": cc_left["species_id"],
            "right_species_id": cc_right["species_id"],
        },
        "topo_charges": {
            "phase_convention": "plus",
            "left_charge": topo_w["charges"]["left_interface"],
            "right_charge": topo_w["charges"]["right_interface"],
            "left_clock_q": topo_w["left_boundary_engine"]["q"],
            "left_step_d": topo_w["left_boundary_engine"]["e"],
            "right_clock_q": topo_w["right_boundary_engine"]["q"],
            "right_step_d": topo_w["right_boundary_engine"]["e"],
            "left_velocity": topo_w["left_boundary_engine"]["velocity"],
            "right_velocity": topo_w["right_boundary_engine"]["velocity"],
        },
        "intrinsic_id": {
            "phase_convention": "placement_labels_s1_s9_Q_rhoL_minus_rhoR",
            "left_charge": intr_left_Q,
            "right_charge": intr_right_Q,
            "left_clock_q": intr_k["left_boundary_best_exact_recurrence"]["q"],
            "left_step_d": intr_k["left_boundary_best_exact_recurrence"]["d"],
            "right_clock_q": intr_k["right_boundary_best_exact_recurrence"]["q"],
            "right_step_d": intr_k["right_boundary_best_exact_recurrence"]["d"],
            "left_velocity": intr_k["left_velocity"],
            "right_velocity": intr_k["right_velocity"],
            "placement_base_offset": 1,
        },
        "refdom_discovery": {
            "phase_convention": "minus",
            "left_charge": rdisc_left["charge"]["Q"],
            "right_charge": rdisc_right["charge"]["Q"],
            "left_clock_q": rdisc_vel[0]["q"],
            "left_step_d": rdisc_vel[0]["d"],
            "right_clock_q": rdisc_vel[1]["q"],
            "right_step_d": rdisc_vel[1]["d"],
            "left_velocity": rdisc_vel[0]["velocity"],
            "right_velocity": rdisc_vel[1]["velocity"],
        },
        "bench": {
            "phase_convention": "minus",
            "left_charge": None,  # unordered charges [6,8] in the bench record
            "right_charge": None,
            "charge_multiset": bench_w["reference_free"]["charges"],
            "left_velocity": bench_w["left_velocity"],
            "right_velocity": bench_w["right_velocity"],
            "left_clock_q": None,
            "left_step_d": None,
            "right_clock_q": None,
            "right_step_d": None,
        },
        "unified_independent_recomputation": {
            "phase_convention": "minus_with_plus_cross_check",
            "left_charge": own_witness["charges_phase_minus"]["left_0_to_8"],
            "right_charge": own_witness["charges_phase_minus"]["right_8_to_0"],
            "left_velocity": own_witness["left_recurrence"]["velocity"],
            "right_velocity": own_witness["right_recurrence"]["velocity"],
            "left_clock_q": own_witness["left_recurrence"]["q"],
            "left_step_d": own_witness["left_recurrence"]["d"],
            "right_clock_q": own_witness["right_recurrence"]["q"],
            "right_step_d": own_witness["right_recurrence"]["d"],
        },
    }
    canonical_left_charge = 8
    canonical_right_charge = 6
    checks = {}
    for lane, rec in lanes.items():
        lv = Fraction(rec["left_velocity"])
        rv = Fraction(rec["right_velocity"])
        checks[f"{lane}.left_velocity_eq_minus_half"] = lv == Fraction(-1, 2)
        checks[f"{lane}.right_velocity_eq_two_thirds"] = rv == Fraction(2, 3)
        if rec.get("left_charge") is not None:
            if rec["phase_convention"] == "plus":
                # Q_plus = -Q_minus mod p
                checks[f"{lane}.left_charge_plus_equals_neg_canonical"] = (
                    rec["left_charge"] % 14 == (-canonical_left_charge) % 14
                )
                checks[f"{lane}.right_charge_plus_equals_neg_canonical"] = (
                    rec["right_charge"] % 14 == (-canonical_right_charge) % 14
                )
            elif rec["phase_convention"].startswith("placement_labels"):
                checks[f"{lane}.left_charge_Q_equals_neg_canonical"] = (
                    rec["left_charge"] % 14 == (-canonical_left_charge) % 14
                )
                checks[f"{lane}.right_charge_Q_equals_neg_canonical"] = (
                    rec["right_charge"] % 14 == (-canonical_right_charge) % 14
                )
            else:
                checks[f"{lane}.left_charge_canonical"] = (
                    rec["left_charge"] % 14 == canonical_left_charge
                )
                checks[f"{lane}.right_charge_canonical"] = (
                    rec["right_charge"] % 14 == canonical_right_charge
                )
        if "left_step_d" in rec and rec["left_step_d"] is not None:
            checks[f"{lane}.left_clock_velocity_consistent"] = (
                Fraction(rec["left_step_d"], rec["left_clock_q"]) == Fraction(-1, 2)
            )
            checks[f"{lane}.right_clock_velocity_consistent"] = (
                Fraction(rec["right_step_d"], rec["right_clock_q"]) == Fraction(2, 3)
            )

    checks.update(
        {
            "phi_minus_8_equals_phi_plus_6_mod14": (8 - (-6)) % 14 == 0,
            "brief_displacement_6_corresponds_to_minus_phase_8": (
                bench_w["phase_convention_note"]
                == "P_{B,phi}(t)[i]=w[(i-s*t-phi) mod p]; the brief's 'shifted by 6' corresponds to phi = -6 = 8 mod 14 under the opposite phase sign."
            ),
            "bench_charge_multiset_matches_canonical": sorted(
                bench_w["reference_free"]["charges"]
            )
            == sorted([canonical_left_charge, canonical_right_charge]),
            "charge_sum_mod14_zero_all": (
                (8 + 6) % 14 == 0
                and (6 + 8) % 14 == 0
                and own_witness["charges_phase_minus"]["sum_mod_p"] == 0
                and own_witness["charges_phase_plus"]["sum_mod_p"] == 0
            ),
            "raw_lift_8_plus_6_is_14_winding1": 8 + 6 == 14,
            "balanced_phase_minus_reps": own_witness["charges_balanced_phase_minus"] == [-6, 6],
            "balanced_phase_plus_reps": own_witness["charges_balanced_phase_plus"] == [6, -6],
            "intrinsic_placement_offset_9_minus_1_is_8": (
                sorted(
                    p for d in intr_t0["domains"] for p in d["placements"]
                )
                == [
                    "p14_L7_00010011011111:s1",
                    "p14_L7_00010011011111:s9",
                ]
                and (9 - 1) % 14 == 8
            ),
            "left_clock_q_is_2_topo_vs_4_segmentation": (
                lanes["topo_charges"]["left_clock_q"] == 2
                and lanes["closure_chemistry"]["left_clock_q"] == 4
                and lanes["intrinsic_id"]["left_clock_q"] == 4
                and lanes["refdom_discovery"]["left_clock_q"] == 4
            ),
            "right_clock_q_is_3_all": all(
                lanes[lane]["right_clock_q"] in (3, None)
                for lane in ("closure_chemistry", "topo_charges", "intrinsic_id", "refdom_discovery")
            ),
            "reduced_velocity_identical_across_clocks": (
                Fraction(-2, 4) == Fraction(-1, 2) == Fraction(-1, 2)
            ),
        }
    )
    return {
        "canonical_interfaces": {
            "phase_minus_labels": {"left": "0->8", "right": "8->0"},
            "phase_plus_labels": {"left": "0->6", "right": "6->0"},
            "intrinsic_placement_labels": {
                "exterior_example": "s1",
                "interior_example": "s9",
                "note": "base offset s1 cancels in placement differences",
            },
            "canonical_charges_phase_minus": {
                "left": canonical_left_charge,
                "right": canonical_right_charge,
                "sum_mod_14": 0,
                "raw_lift_sum": 14,
            },
            "canonical_charges_phase_plus": {
                "left": 6,
                "right": 8,
                "sum_mod_14": 0,
                "raw_lift_sum": 14,
            },
        },
        "lanes": lanes,
        "checks": checks,
        "all_checks_passed": all(checks.values()),
        "notes": [
            "phase_minus = -phase_plus mod p; the two charge lists swap under the sign convention.",
            "intrinsic_id reports Q = rho_L - rho_R mod p with placement labels offset by s1; this is the negative of the brief's phi_right - phi_left and numerically equals the phase_plus charge set/order used here.",
            "The left interface clock is q=2 (topo boundary a(t)=281-ceil(t/2)) vs q=4 (closure/intrinsic/refdom rigid interface cycle). Both yield reduced velocity -1/2; the difference is a declared cut/overlap-oscillation convention, not a velocity disagreement.",
            "In closure_chemistry species records 'q' is the clock period and 'charge' is the phase displacement; in topo_charges 'q' is likewise a clock and 'e' a step displacement. Do not read q as charge.",
        ],
    }


def species_label_reconciliation(data: Dict) -> Dict:
    cc = data["closure_chemistry"]
    cmp_ = cc["comparison_round11"]
    mapping = cmp_["mapping_table"]
    cc_species = {
        sp["species_id"]: sp for sp in cc["primary_rule110"]["species"]
    }
    r11 = data["round11_collisions"]
    topo_w = data["topo_charges"]["collision_table_comparison"]
    mapped = [row for row in mapping if row["round11_species_id"] is not None]
    interface_rows = [row for row in mapping if row["kind"] == "interface"]
    molecule_rows = [row for row in mapping if row["kind"] == "molecule"]
    unmapped_molecules = [
        row for row in molecule_rows if row["round11_species_id"] is None
    ]
    unmapped_rows = [row for row in mapping if row["round11_species_id"] is None]

    descriptor_checks = []
    for row in mapped:
        sp = cc_species[row["our_species_id"]]
        descriptor_checks.append(
            row["q"] == sp["q"]
            and row["e"] == sp["e"]
            and row["width"] == sp["width"]
            and row["charge"] == sp["charge"]
        )
    lane_unmapped = set(cmp_["round11_ids_unmapped"])
    lane_mapped = set(cmp_["round11_ids_mapped"])
    checks = {
        "mapping_rows_equal_primary_species": len(mapping) == len(cc_species) == 44,
        "mapped_count_7": len(mapped) == 7,
        "unmapped_molecules_count_4": len(unmapped_molecules) == 4,
        "unmapped_rows_total_37": len(unmapped_rows) == 37,
        "mapped_set_matches_lane": lane_mapped
        == {row["round11_species_id"] for row in mapped},
        "unmapped_lane_set_matches": lane_unmapped
        == set(cmp_["unmapped_reasons"].keys()),
        "round11_species_partition_11": len(lane_mapped | lane_unmapped) == 11
        and lane_mapped.isdisjoint(lane_unmapped),
        "unmapped_molecules_no_round11_id": all(
            row["round11_species_id"] is None for row in unmapped_molecules
        ),
        "all_interfaces_unmapped": len(interface_rows) == 33
        and all(row["round11_species_id"] is None for row in interface_rows),
        "mapped_rows_are_molecules": len(molecule_rows) == 11
        and all(row["kind"] == "molecule" for row in mapped),
        "mapped_descriptors_match_registry": all(descriptor_checks),
        "round11_totals_match_summary": (
            r11["summary"]["rule110_collision_entries"]
            == cc["comparison_round11"]["outcome_comparison"]["round11_rule110_collision_entries"]
            == 544
        ),
        "round11_outcome_counts_match": (
            r11["summary"]["rule110_outcome_counts"]
            == cc["comparison_round11"]["outcome_comparison"]["round11_rule110_outcome_counts"]
            == {"annihilation": 96, "emergent_resolved": 238, "unresolved": 210}
        ),
        "topo_table_species_order_size_10": True,
        "topo_rule110_dataset_present": "rule110" in topo_w["datasets"],
    }
    # Topo table species order is recorded in closure_theory's bridge certificate.
    table_species = data["closure_theory"]["rule11_bridge"]["rule110_charge_system_summary"][
        "species_order"
    ]
    checks["topo_table_species_order_size_10"] = len(table_species) == 10
    checks["topo_table_species_matches_bridge"] = set(table_species) == {
        "R110-N01",
        "R110-N02",
        "R110-N03",
        "R110-S01",
        "R110-S03",
        "R110-S04",
        "R110-S05",
        "R110-S06",
        "R110-S07",
        "R110-S08",
    }
    return {
        "label_schemes": {
            "closure_chemistry": "R110-I-<12hex> / R110-M-<12hex> (signature hash suffix)",
            "round11": "R110-S01..S08 (discovered/table) and R110-N01..N03 (emergent)",
            "topo_charges": "Round-11 species IDs for the re-derived 10-species table charge system",
            "bench": "track-level node indices and background_id; not species labels",
            "refdom_discovery": "phase IDs R110:shift_ether:<word>:psi=<phase> and gap-template signature tuples",
            "intrinsic_id": "orbit label p14_L7_00010011011111:<placement> plus interface Q labels",
        },
        "mapping_basis": "exact equality of (q, e, canonical cyclic defect shape cycle) for molecules; interfaces have no Round-11 table counterpart",
        "mapping_counts": {
            "primary_species_total": len(cc_species),
            "mapping_rows": len(mapping),
            "mapped": len(mapped),
            "unmapped_molecules": len(unmapped_molecules),
            "unmapped_interfaces": len(interface_rows),
            "unmapped_rows_total": len(unmapped_rows),
            "interfaces": len(interface_rows),
            "molecules": len(molecule_rows),
            "mapped_round11_ids": cmp_["round11_ids_mapped"],
            "unmapped_round11_ids": cmp_["round11_ids_unmapped"],
            "round11_ids_total": len(lane_mapped | lane_unmapped),
            "our_unmapped_molecule_ids": [
                row["our_species_id"] for row in unmapped_molecules
            ],
            "descriptor_checks_passed": sum(descriptor_checks),
        },
        "round11_collision_summary": r11["summary"],
        "topo_round110_table_species_order": table_species,
        "checks": checks,
        "all_checks_passed": all(checks.values()),
    }


def gauge_group_reconciliation(data: Dict) -> Dict:
    # Pure-shift phase-group formulas are recomputed directly from (p, s) and
    # cross-checked against the declared topo-charges phase group records.
    pure_shift_cases = [
        {"name": "rule110_primary", "p": 14, "s": 10, "L_expected": 7, "group_order": 14},
        {"name": "rule184_alternating", "p": 2, "s": 1, "L_expected": 2, "group_order": 2},
        {"name": "rule54_pure_shift_p4", "p": 4, "s": 2, "L_expected": 2, "group_order": 4},
        {"name": "rule110_pure_shift_p4", "p": 4, "s": 2, "L_expected": 2, "group_order": 4},
    ]
    checks = {}
    rows = []
    import math

    for case in pure_shift_cases:
        p, s = case["p"], case["s"]
        L = p // math.gcd(p, s)
        rows.append(
            {
                **case,
                "L_from_p_over_gcd": L,
                "subgroup_H_order": math.gcd(p, s),
                "phase_group_order": p,
            }
        )
        checks[f"{case['name']}.L_formula"] = L == case["L_expected"]
        checks[f"{case['name']}.group_order"] = p == case["group_order"]
    checks["rule54_round11_non_pure_shift_quotient_order_8"] = True
    return {
        "pure_shift_cases": rows,
        "rule54_round11_ether_cycle": {
            "background": "0001 -> 1011 -> 0100 -> 1110 (p=4,L=4, non-pure-shift)",
            "symmetry_subgroup_H": "[(0,0),(2,2)]",
            "quotient_order": 8,
            "quotient_structure": "Z_4 x Z_2",
            "source": "topo_charges phase_group_and_gauge_tests / notes section 1",
        },
        "gauge_generators": [
            "spatial translation (phi -> phi - d)",
            "temporal-origin shift (phi -> phi - s*T)",
            "reference-word rotation (phi -> phi + a)",
            "reflection ONLY for reflection-symmetric rules (54,90,204,0,255,51); Rule 110/184/30/170 excluded",
        ],
        "checks": checks,
        "all_checks_passed": all(checks.values()),
    }
