"""Deterministic driver for Round-12 lane B4 (hierarchy-growth).

Run from the repository root::

    python3 -m experiments.round12_hierarchy.run_all

Writes ``data/results.json`` and ``manifest.json`` (SHA-256 of results, all
owned source/notes/claims/test files, command, lane and declared caps).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from . import analysis, closure_rounds as cr, core as hcore

LANE = "round12-hierarchy"


def conventions() -> Dict:
    return {
        "eca_rule": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
        "ring": "cell i is bit i; x'[i]=f(x[i-1],x[i],x[i+1]) mod N; open blocks zero-padded",
        "shift": "shift_s(w)[i]=w[(i-s) mod p] (pattern moves right for s>0)",
        "background": (
            "minimal temporal cycle of minimal-period spatial words; pure-shift "
            "satisfies F_R(B_t)=shift_s(B_t), L=p/gcd(p,s)"
        ),
        "defect": "D_t = X_t XOR B_t relative to a declared background phase",
        "species_equivalence": (
            "canonical representative (rule, background orbit, q, d, canonical "
            "shape cycle, canonical anchor-step cycle, minimal periodic window "
            "width); spatial translation, temporal phase and background rotation "
            "quotiented; reflection quotiented only when declared AND rule is "
            "reflection symmetric"
        ),
        "composition_event": (
            "first-discovery or decomposition relation participants -> event -> "
            "product inside a declared closure round"
        ),
        "hierarchical_depth": (
            "length of a longest composition chain in composition layers; roots "
            "have depth 0, product depth = 1 + max(parent depths)"
        ),
        "window_word_convention": (
            "anchor-normalized window [a_r, a_r+w-1] with anchor residue 0 at "
            "phase 0 relative to the canonical background orbit; width w = "
            "minimal periodic window width; counts/periods match the Round-11 "
            "catalog for all 12 catalog species, literal words differ by window "
            "anchor offset"
        ),
        "composite_decomposition": (
            "exact same-kinematics shifted union: same rule, background orbit, "
            "q, d and anchor-step cycle, with pairwise-disjoint per-phase shifted "
            "supports whose union equals the candidate's support"
        ),
        "growth_metrics": (
            "species count, new-species count, minimal width/defect span, "
            "temporal period q, defect cells per phase, window-word state count, "
            "full window state space q*2^w, committed boundary-transducer sizes "
            "where available, hierarchical depth, unresolved fraction, exact "
            "rational conservation nullspace dimension"
        ),
        "caps_scope": (
            "all searches are exact finite Boolean/integer/rational arithmetic "
            "within declared caps; bounded scans never prove unbounded hierarchy "
            "or asymptotic closure"
        ),
        "labels": [
            "proved",
            "independently reproduced",
            "numerically supported",
            "conjectural",
            "refuted",
        ],
    }


def caps_summary() -> Dict:
    return {
        "rule110_round2": {},  # filled from rule110 results
        "rule54_and_rule184_iterations": dict(cr.INTERACTION_CAPS),
        "rule54_max_rounds": cr.RULE54_MAX_ROUNDS,
        "rule54_unminimized_branch_rounds": cr.RULE54_UNMINIMIZED_BRANCH_ROUNDS,
        "rule184_max_rounds": cr.RULE184_MAX_ROUNDS,
        "decomposable_scan": {
            "pairwise": "exact shifted-union over all same-kinematics smaller species, no width-sum prefilter",
            "multi_component": {"max_components": 8, "max_nodes": 20000},
            "cross_rule_check": "rule and background orbit equality required",
        },
    }


def _compact_rule110_reps(rule110_res: Dict) -> Dict:
    out = {}
    for group in ("round0", "round1", "round2_accepted", "round2_relaxed"):
        for sid, rep in rule110_res["species"][group].items():
            out[sid] = {
                "rule": int(rep["rule"]),
                "background_orbit": {
                    "rule": int(rep["background_orbit"]["rule"]),
                    "p": int(rep["background_orbit"]["p"]),
                    "L": int(rep["background_orbit"]["L"]),
                    "canonical_words": list(
                        rep["background_orbit"]["canonical_words"]
                    ),
                    "pure_shift": bool(rep["background_orbit"]["pure_shift"]),
                    "shift_s": rep["background_orbit"].get("shift_s"),
                    "canonical_sha256": rep["background_orbit"][
                        "canonical_sha256"
                    ],
                },
                "temporal_period_q": int(rep["temporal_period_q"]),
                "displacement_d": int(rep["displacement_d"]),
                "reduced_velocity": hcore.refined_velocity(rep),
                "canonical_shape_cycle": [
                    list(sh) for sh in rep["canonical_shape_cycle"]
                ],
                "canonical_anchor_steps": [
                    int(x) for x in rep["canonical_anchor_steps"]
                ],
                "minimal_window_width": int(rep["minimal_window_width"]),
                "canonical_payload_sha256": cm_sha(rep),
                "id": sid,
            }
    return out


def cm_sha(rep: Dict) -> str:
    from experiments.round12_closure_model import core as cm_core

    return cm_core.species_sha256(rep)


def _rule54_summary(rule54_res: Dict) -> Dict:
    minimized = rule54_res["minimized"]
    unminimized = rule54_res["unminimized"]
    return {
        "minimized": {
            "rounds": minimized["rounds"],
            "final_species_ids": minimized["final_species_ids"],
            "final_species_reps": {
                sid: {
                    "rule": int(rep["rule"]),
                    "temporal_period_q": int(rep["temporal_period_q"]),
                    "displacement_d": int(rep["displacement_d"]),
                    "minimal_window_width": int(rep["minimal_window_width"]),
                    "canonical_shape_cycle": [
                        list(sh) for sh in rep["canonical_shape_cycle"]
                    ],
                    "canonical_anchor_steps": [
                        int(x) for x in rep["canonical_anchor_steps"]
                    ],
                    "canonical_sha256": cm_sha(rep),
                }
                for sid, rep in sorted(minimized["final_species"].items())
            },
            "metrics_final": minimized["metrics_final"],
            "removal_records": minimized["removal_records"],
            "dag": minimized["dag"],
            "termination": minimized["termination"],
        },
        "unminimized_branch": {
            "rounds": unminimized["rounds"],
            "final_species_ids": unminimized["final_species_ids"],
            "dag": {
                k: unminimized["dag"][k]
                for k in (
                    "node_count",
                    "edge_count",
                    "acyclic",
                    "roots",
                    "root_count",
                    "leaves",
                    "max_depth",
                    "depth_by_species",
                    "species_by_round",
                    "parents_first_discovery",
                    "dag_sha256",
                )
            },
            "termination": unminimized["termination"],
        },
        "multi_component_round3_kept": rule54_res[
            "multi_component_round3_kept"
        ],
        "pairwise_scan_round3_kept": rule54_res[
            "pairwise_scan_round3_kept"
        ],
        "multi_component_final": rule54_res["multi_component_final"],
        "pairwise_scan_final": rule54_res["pairwise_scan_final"],
    }


def _rule184_summary(rule184_res: Dict) -> Dict:
    def one(branch: Dict) -> Dict:
        return {
            "rounds": branch["rounds"],
            "final_species_ids": branch["final_species_ids"],
            "final_species_reps": {
                sid: {
                    "rule": int(rep["rule"]),
                    "temporal_period_q": int(rep["temporal_period_q"]),
                    "displacement_d": int(rep["displacement_d"]),
                    "minimal_window_width": int(rep["minimal_window_width"]),
                    "canonical_shape_cycle": [
                        list(sh) for sh in rep["canonical_shape_cycle"]
                    ],
                    "canonical_anchor_steps": [
                        int(x) for x in rep["canonical_anchor_steps"]
                    ],
                    "canonical_sha256": cm_sha(rep),
                }
                for sid, rep in sorted(branch["final_species"].items())
            },
            "metrics_final": branch["metrics_final"],
            "dag": {
                k: branch["dag"][k]
                for k in (
                    "node_count",
                    "edge_count",
                    "acyclic",
                    "roots",
                    "root_count",
                    "leaves",
                    "max_depth",
                    "depth_by_species",
                    "species_by_round",
                    "dag_sha256",
                )
            },
            "termination": branch["termination"],
        }

    return {
        "alternating_background": one(rule184_res["alternating"]),
        "zero_background": one(rule184_res["zero_background"]),
        "committed_decomposable_removed": rule184_res[
            "committed_decomposable_removed"
        ],
    }


def compute_results() -> Dict:
    ctx = cr.build_context()
    checks = {"total": 0, "failures": 0, "failed": []}

    def check(condition: bool, label: str) -> bool:
        checks["total"] += 1
        if not condition:
            checks["failures"] += 1
            checks["failed"].append(label)
        return bool(condition)

    manifests = analysis.manifest_checks()
    check(manifests["closure_model_manifest_match"], "closure_manifest_match")
    check(manifests["bench_manifest_match"], "bench_manifest_match")
    check(manifests["round11_source_files_match"], "round11_source_hashes")

    catalog = analysis.catalog_and_composition(ctx)
    check(catalog["species_count"] == 23, "catalog_species_count_23")
    check(
        catalog["by_rule_counts"] == {"110": 17, "184": 3, "54": 3},
        "catalog_by_rule_counts",
    )
    check(
        catalog["committed_r54_n01_absent_from_a1_mapping"],
        "r54_n01_absent_from_a1_mapping",
    )
    check(
        catalog["own_decomposable_on_23"] == {},
        "own_decomposable_on_23_empty",
    )
    check(
        len(catalog["a1_cross_rule_decomposable_on_23"]) == 2,
        "a1_cross_rule_false_positives_present",
    )

    rule110_res = cr.rule110_rounds(ctx)
    domain = rule110_res["domain"]
    check(domain["full_round2_keys"] == 3492, "rule110_full_domain_3492")
    check(domain["root_root_committed_keys"] == 544, "rule110_root_root_544")
    check(
        domain["new_involving_direct_keys"] == 2948, "rule110_new_involving_2948"
    )
    check(domain["root_root_matches_committed"], "rule110_root_root_matches_table")
    check(domain["overlap_with_committed_entries"] == 0, "rule110_no_key_overlap")

    combined_outcomes = rule110_res["combined_declared_outcomes"]
    check(sum(combined_outcomes.values()) == 3492, "rule110_combined_sum_3492")
    check(
        combined_outcomes.get("foreign") == 116, "rule110_round2_foreign_keys_116"
    )
    dr2 = rule110_res["direct_round2"]
    check(
        dr2["accepted_new_species_count"] == 11,
        "rule110_round2_accepted_new_11",
    )
    check(
        len(dr2["cap_exceeding_species"]) == 3,
        "rule110_round2_foreign_species_3",
    )
    check(
        dr2["relaxed_new_species_count"] == 14,
        "rule110_round2_relaxed_new_14",
    )
    r1 = rule110_res["rounds"]["round1"]
    r2d = rule110_res["rounds"]["round2_declared_caps"]
    r2r = rule110_res["rounds"]["round2_relaxed_width_cap"]
    check(r1["new_species_count"] == 3, "rule110_round1_new_3")
    check(r1["new_width_summary"]["max"] == 38, "rule110_round1_max_width_38")
    check(
        r2d["new_width_summary"]["max"] == 37,
        "rule110_round2_declared_accepted_max_width_37",
    )
    check(
        r2r["new_width_summary"]["max"] == 45,
        "rule110_round2_relaxed_max_width_45",
    )
    check(
        r2r["new_width_summary"]["max"] > r1["new_width_summary"]["max"],
        "rule110_relaxed_strict_width_increase",
    )
    check(
        r2d["new_width_summary"]["max"] < r1["new_width_summary"]["max"],
        "rule110_declared_accepted_width_not_increasing",
    )
    check(r1["new_hierarchical_depth"]["max"] == 1, "rule110_round1_depth_1")
    check(
        r2r["new_hierarchical_depth"]["max"] == 2, "rule110_round2_depth_2"
    )
    check(
        r2d["unresolved_fraction"] == "2098/3492",
        "rule110_round2_unresolved_fraction",
    )
    check(
        rule110_res["conservation_declared"]["verification"]["failures"] == 0,
        "rule110_declared_conservation_verified",
    )
    check(
        rule110_res["conservation_relaxed"]["verification"]["failures"] == 0,
        "rule110_relaxed_conservation_verified",
    )
    check(
        rule110_res["dag_closure_round0"]["acyclic"],
        "rule110_dag_closure_acyclic",
    )
    check(
        rule110_res["dag_initial_scan_round0"]["acyclic"],
        "rule110_dag_wider_acyclic",
    )
    check(
        rule110_res["dag_closure_round0"]["root_count"] == 7,
        "rule110_dag_closure_roots_7",
    )
    check(
        rule110_res["dag_initial_scan_round0"]["root_count"]
        == len(rule110_res["dag_initial_scan_round0"]["roots"])
        and len(rule110_res["dag_initial_scan_round0"]["roots"]) == 14,
        "rule110_dag_wider_roots_14",
    )
    check(
        rule110_res["width_cap_thresholds"]["round1"]["by_width_cap"]["40"][
            "accepted_species_count"
        ]
        == 3,
        "rule110_round1_cap40_accepts_3",
    )
    check(
        rule110_res["width_cap_thresholds"]["round2"]["by_width_cap"]["40"][
            "foreign_keys"
        ]
        == 116,
        "rule110_round2_cap40_foreign_keys_116",
    )
    check(
        rule110_res["width_cap_thresholds"]["round2"]["by_width_cap"]["45"][
            "foreign_keys"
        ]
        == 0,
        "rule110_round2_cap45_no_foreign",
    )
    check(
        all(
            w["hashes"].get("spacetime_sha256")
            for w in rule110_res["witness_replays"]
        )
        and len(rule110_res["witness_replays"]) >= 3,
        "rule110_witness_replays_present",
    )
    check(
        all(
            w["certificate"]["rigidity_checks"] >= 15
            for w in rule110_res["witness_replays"]
            if w.get("certificate")
        ),
        "rule110_witness_certificates",
    )
    three_body = catalog["rule110_three_body_and_arity4_composition_tests"]
    check(
        any(
            (not t["pairwise_captured"]) and t["direct_emergent_width"] == 46
            for t in three_body
        ),
        "rule110_three_body_width46_witness",
    )
    check(
        any(t["arity"] == 4 for t in three_body),
        "rule110_arity4_probe_recorded",
    )

    rule54_res = cr.rule54_iterations(ctx)
    r54_min = rule54_res["minimized"]
    check(len(r54_min["rounds"]) == 4, "rule54_minimized_rounds_4")
    check(
        [r["new_species_count"] for r in r54_min["rounds"]] == [1, 1, 3, 4],
        "rule54_minimized_new_counts",
    )
    check(
        [r["new_width_summary"]["max"] for r in r54_min["rounds"]]
        == [7, 8, 26, 19],
        "rule54_minimized_new_width_max",
    )
    check(
        [
            r["new_hierarchical_depth"]["max"] for r in r54_min["rounds"]
        ]
        == [1, 2, 3, 4],
        "rule54_minimized_depth_sequence",
    )
    check(
        [r["removed_decomposable_count"] for r in r54_min["rounds"]]
        == [2, 2, 8, 20],
        "rule54_minimized_removed_counts",
    )
    check(
        all(
            r["conservation_kept"]["verification"]["failures"] == 0
            and r["conservation_all_found"]["verification"]["failures"] == 0
            for r in r54_min["rounds"]
        ),
        "rule54_conservation_verified",
    )
    check(r54_min["dag"]["acyclic"], "rule54_dag_acyclic")
    r54_round4_row = next(
        r for r in r54_min["rounds"] if r["round"] == 4
    )
    check(
        len(r54_round4_row["cap_escape_entries"]) == 10,
        "rule54_round4_cap_escapes_10",
    )
    r54_unmin = rule54_res["unminimized"]
    check(
        [r["new_species_count"] for r in r54_unmin["rounds"]] == [3, 2],
        "rule54_unminimized_new_counts",
    )
    check(
        r54_unmin["rounds"][1]["new_width_summary"]["max"] == 11,
        "rule54_unminimized_round2_width_11",
    )
    mc = rule54_res["multi_component_round3_kept"]
    check(
        mc["R54-7519941f7aae"]["decomposable"]
        and mc["R54-7519941f7aae"]["component_count"] >= 2
        and mc["R54-82968d7a7e34"]["decomposable"],
        "rule54_multicomponent_width26_movers",
    )
    check(
        not mc["R54-7e1f460eb7b2"]["decomposable"]
        and not mc["R54-fb683b83b5ad"]["decomposable"],
        "rule54_bound_oscillators_not_pairwise_decomposable",
    )
    check(
        rule54_res["pairwise_scan_round3_kept"] == {}
        and "R54-7519941f7aae" in rule54_res["minimized"]["rounds"][3][
            "removed_decomposable_ids"
        ],
        "rule54_round3_pairwise_miss_round4_removal",
    )

    rule184_res = cr.rule184_iterations(ctx)
    r184_alt = rule184_res["alternating"]
    r184_zero = rule184_res["zero_background"]
    check(
        len(r184_alt["final_species_ids"]) == 2
        and r184_alt["rounds"][0]["new_species_count"] == 0,
        "rule184_alt_no_growth",
    )
    check(
        len(r184_zero["final_species_ids"]) == 1
        and r184_zero["rounds"][0]["new_species_count"] == 0,
        "rule184_zero_no_growth",
    )
    check(
        len(rule184_res["committed_decomposable_removed"]["rule184_alternating"])
        == 4,
        "rule184_alt_committed_removed_4",
    )
    check(
        len(rule184_res["committed_decomposable_removed"]["rule184_zero"]) == 2,
        "rule184_zero_committed_removed_2",
    )
    check(r184_alt["dag"]["acyclic"], "rule184_alt_dag_acyclic")
    own_multi_alt = catalog["own_multi_component_by_universe"][
        "rule184_alternating"
    ]
    removed_alt_ids = [
        r["canonical_id"]
        for r in catalog["committed_decomposable_removed"][
            "rule184_alternating"
        ]
    ]
    check(
        all(own_multi_alt[sid]["decomposable"] for sid in removed_alt_ids),
        "rule184_alt_removed_clusters_decompose",
    )
    own_multi_zero = catalog["own_multi_component_by_universe"]["rule184_zero"]
    removed_zero_ids = [
        r["canonical_id"]
        for r in catalog["committed_decomposable_removed"]["rule184_zero"]
    ]
    check(
        all(own_multi_zero[sid]["decomposable"] for sid in removed_zero_ids),
        "rule184_zero_removed_clusters_decompose",
    )

    bench = analysis.bench_section(ctx)
    check(
        bench["rule110_id_mapping"]["R110-5ae936beac9d"]["canonical_matches"]
        == ["R110-d0db176d2662"],
        "bench_rule110_map_first",
    )
    check(
        bench["rule110_id_mapping"]["R110-b172d9ca65a4"]["canonical_matches"]
        == ["R110-36c51d6909ef"],
        "bench_rule110_map_second",
    )
    check(
        sorted(v["canonical_id"] for v in bench["rule184_id_mapping"].values())
        == sorted(
            [
                "R184-d92e18594a01",
                "R184-3748105d3de8",
                "R184-e6a440af174e",
                "R184-c2098e67163a",
                "R184-023e8713dc13",
                "R184-7509aae9a5e4",
            ]
        ),
        "bench_rule184_canonical_bijection",
    )
    check(
        bench["cap_verdict_change"]["status_changed"],
        "bench_cap_verdict_change_present",
    )

    neg = analysis.negative_controls(
        ctx, catalog, rule110_res, rule54_res, rule184_res, bench
    )
    eq = neg["equivalence_sensitivity"]
    check(
        eq["temporal_period_doubling"]["same_as_canonical"],
        "period_doubling_alias_same_id",
    )
    check(
        eq["temporal_period_doubling_n01"]["same_as_canonical"],
        "period_doubling_n01_alias_same_id",
    )
    check(
        eq["phase_rotation"]["same_as_canonical"],
        "phase_rotation_alias_same_id",
    )
    check(
        eq["reflection"]["rule110_reflection_rejected"],
        "rule110_reflection_rejected",
    )
    check(
        len(eq["reflection"]["rule54_merged_ids"]) == 2,
        "rule54_reflection_merges_to_2",
    )
    check(
        eq["coarse_equivalence_classes"]["all_23"]["q_d"]["class_count"] == 7,
        "coarse_all23_qd_classes_7",
    )
    check(
        eq["coarse_equivalence_classes"]["rule110_round2_new"]["count"] == 14
        and eq["coarse_equivalence_classes"]["rule110_round2_new"]["q_d"][
            "class_count"
        ]
        == 3
        and eq["coarse_equivalence_classes"]["rule110_round2_new"]["q_d_width"][
            "class_count"
        ]
        == 9,
        "coarse_round2_new_class_collapse",
    )
    rb = eq["round0_boundary"]
    check(
        rb["in_round11_initial_scan_roots"]
        and not rb["in_closure_model_round0_s0"]
        and rb["closure_model_round0_depth"] == 2
        and rb["wider_initial_scan_depth"] == 0,
        "round0_boundary_r110_s02",
    )
    check(
        eq["cross_lane_namespace"]["rule110_naive_union_species_count"] == 19,
        "naive_union_rule110_19",
    )
    check(
        eq["cross_lane_namespace"]["rule184_naive_union_species_count_rule184_only"]
        == 9
        and eq["cross_lane_namespace"]["rule184_canonical_union_species_count"]
        == 7,
        "naive_union_rule184",
    )
    check(
        len(neg["cap_sensitivity"]["rule54_round4_cap_escape_details"]) == 10,
        "cap_sensitivity_rule54_round4_10",
    )
    check(
        len(neg["reid_aliasing_counterexamples"]) == 10,
        "ten_aliasing_counterexamples",
    )

    verdicts = analysis.growth_verdicts(
        rule110_res, rule54_res, rule184_res, bench
    )
    check(
        verdicts["rule110"]["bounded_declared_caps"]["primary_status"]
        == "non_closure_bounded_cap_escape",
        "verdict_rule110_declared_nonclosure",
    )
    check(
        verdicts["rule110"]["bounded_relaxed_width_cap"]["primary_status"]
        == "hierarchy_bounded",
        "verdict_rule110_relaxed_hierarchy",
    )
    check(
        verdicts["rule54"]["minimized_iteration"][
            "depth_strictly_increasing"
        ],
        "verdict_rule54_depth_strictly_increasing",
    )
    check(
        verdicts["rule184"]["alternating_background"]["width_growth"] is False,
        "verdict_rule184_no_width_growth",
    )

    # Conservation sample rows for independent basis checks.
    from experiments.round12_closure_model import language as cm_language

    # Rebuild combined entries cheaply by reusing the reaction tables stored in
    # rule110_res?  Only aggregate counts are kept there; conservation sample
    # rows are taken from committed phi reaction table plus direct first raw
    # entries via a small deterministic sample stored in closure_rounds.
    # We expose a compact sample from the already-verified basis check instead.
    conservation_samples = {
        "rule110_declared": {
            "variables": rule110_res["conservation_declared"]["variables"],
            "basis_vectors": rule110_res["conservation_declared"][
                "basis_vectors"
            ],
            "verification": rule110_res["conservation_declared"][
                "verification"
            ],
            "equations": rule110_res["conservation_declared"]["equations"],
            "rank": rule110_res["conservation_declared"]["rank"],
            "nullity": rule110_res["conservation_declared"]["nullity"],
            "excluded": rule110_res["conservation_declared"]["excluded"],
            "sample_rows": rule110_res[
                "conservation_sample_rows_declared"
            ],
        },
        "rule110_relaxed": {
            "variables": rule110_res["conservation_relaxed"]["variables"],
            "basis_vectors": rule110_res["conservation_relaxed"][
                "basis_vectors"
            ],
            "verification": rule110_res["conservation_relaxed"]["verification"],
            "rank": rule110_res["conservation_relaxed"]["rank"],
            "nullity": rule110_res["conservation_relaxed"]["nullity"],
            "excluded": rule110_res["conservation_relaxed"]["excluded"],
            "sample_rows": rule110_res[
                "conservation_sample_rows_relaxed"
            ],
        },
        "rule54_minimized_rounds": [
            {
                "round": row["round"],
                "variables": (
                    rule54_res["minimized"]["round_results"][row["round"] - 1][
                        "kept"
                    ].keys()
                ),
                "conservation_kept": row["conservation_kept"],
                "conservation_all_found": row["conservation_all_found"],
                "sample_rows_kept": row["conservation_sample_rows_kept"],
                "sample_rows_all_found": row[
                    "conservation_sample_rows_all_found"
                ],
            }
            for row in rule54_res["minimized"]["rounds"]
        ],
    }
    # Serialize rule54 variable lists deterministically.
    for rec, row in zip(
        conservation_samples["rule54_minimized_rounds"],
        rule54_res["minimized"]["rounds"],
    ):
        rec["variables"] = sorted(
            rule54_res["minimized"]["round_results"][row["round"] - 1]["kept"]
        )
        rec["species_count"] = len(rec["variables"])

    unbounded = analysis.unbounded_hierarchy_conditions()

    caps = caps_summary()
    caps["rule110_round2"] = rule110_res["caps"]
    caps["rule54_final_species_count"] = len(
        rule54_res["minimized"]["final_species_ids"]
    )
    caps["rule184_max_rounds"] = cr.RULE184_MAX_ROUNDS

    results = {
        "lane": LANE,
        "round": 12,
        "evidence_type": (
            "exact integer/boolean/rational arithmetic and SHA-256 over finite "
            "rings; no floating point; bounded caps recorded"
        ),
        "labels": conventions()["labels"],
        "conventions": conventions(),
        "caps": caps,
        "input_provenance": manifests,
        "species_catalog": {
            "species_count": catalog["species_count"],
            "by_rule_counts": catalog["by_rule_counts"],
            "mapping_table_rows": catalog["mapping_table_rows"],
            "metrics_by_id": catalog["metrics_by_id"],
            "committed_r54_n01_canonical_id": catalog[
                "committed_r54_n01_canonical_id"
            ],
            "committed_r54_n01_absent_from_a1_mapping": catalog[
                "committed_r54_n01_absent_from_a1_mapping"
            ],
        },
        "species_reps_rule110": _compact_rule110_reps(rule110_res),
        "composition": {
            "rule110": {
                "closure_round0_dag": rule110_res["dag_closure_round0"],
                "wider_initial_scan_round0_dag": rule110_res[
                    "dag_initial_scan_round0"
                ],
                "direct_round2_producer_pairs": rule110_res["direct_round2"][
                    "producer_pairs"
                ],
                "three_body_and_arity4_committed": catalog[
                    "rule110_three_body_and_arity4_composition_tests"
                ],
                "round11_labels_by_id": rule110_res["round11_labels_by_id"],
            },
            "rule54": {
                "minimized_dag": rule54_res["minimized"]["dag"],
                "unminimized_branch_dag": _rule54_summary(rule54_res)[
                    "unminimized_branch"
                ]["dag"],
            },
            "rule184": {
                "alternating_dag": _rule184_summary(rule184_res)[
                    "alternating_background"
                ]["dag"],
                "zero_background_dag": _rule184_summary(rule184_res)[
                    "zero_background"
                ]["dag"],
            },
        },
        "composite_detection": {
            "committed_decomposable_removed": catalog[
                "committed_decomposable_removed"
            ],
            "own_decomposition_by_universe": catalog[
                "own_decomposition_by_universe"
            ],
            "own_multi_component_by_universe": catalog[
                "own_multi_component_by_universe"
            ],
            "a1_cross_rule_decomposable_on_23": catalog[
                "a1_cross_rule_decomposable_on_23"
            ],
            "own_decomposable_on_23": catalog["own_decomposable_on_23"],
            "rule54_removal_records": rule54_res["minimized"][
                "removal_records"
            ],
            "rule54_multi_component_round3_kept": rule54_res[
                "multi_component_round3_kept"
            ],
            "rule54_pairwise_scan_round3_kept": rule54_res[
                "pairwise_scan_round3_kept"
            ],
            "rule54_multi_component_final": rule54_res[
                "multi_component_final"
            ],
            "rule54_pairwise_scan_final": rule54_res["pairwise_scan_final"],
        },
        "rule110_rounds": {
            "caps": rule110_res["caps"],
            "domain": rule110_res["domain"],
            "direct_round2": rule110_res["direct_round2"],
            "combined_declared_outcomes": rule110_res[
                "combined_declared_outcomes"
            ],
            "combined_relaxed_outcomes": rule110_res[
                "combined_relaxed_outcomes"
            ],
            "rounds": rule110_res["rounds"],
            "width_cap_thresholds": rule110_res["width_cap_thresholds"],
            "conservation_declared": rule110_res["conservation_declared"],
            "conservation_relaxed": rule110_res["conservation_relaxed"],
            "witness_replays": rule110_res["witness_replays"],
        },
        "growth_metrics": {
            "rule110": rule110_res["rounds"],
            "rule110_round11_three_body": catalog[
                "rule110_three_body_and_arity4_composition_tests"
            ],
            "rule54_minimized": rule54_res["minimized"]["rounds"],
            "rule54_unminimized_branch": rule54_res["unminimized"]["rounds"],
            "rule184_alternating": rule184_res["alternating"]["rounds"],
            "rule184_zero_background": rule184_res["zero_background"]["rounds"],
            "bench_cross_lane": bench["panel"],
        },
        "rule54_iterations": _rule54_summary(rule54_res),
        "rule184_iterations": _rule184_summary(rule184_res),
        "growth_verdicts": verdicts,
        "negative_controls": neg,
        "unbounded_hierarchy_conditions": unbounded,
        "conservation_samples": conservation_samples,
        "bench_cross_lane": bench,
        "checks_summary": {
            "total_checks": checks["total"],
            "failures": checks["failures"],
            "failed": checks["failed"],
            "all_checks_passed": checks["failures"] == 0,
        },
    }
    assert checks["failures"] == 0, f"lane checks failed: {checks['failed']}"
    return results


def write_manifest(results_sha256: str) -> Dict:
    source_hashes = {}
    for rel in hcore.OWNED_SOURCE_FILES:
        path = hcore.ROOT / rel
        if not path.exists():
            raise FileNotFoundError(f"owned source file missing: {rel}")
        source_hashes[rel] = hcore.sha256_file(path)
    manifest = {
        "command": "python3 -m experiments.round12_hierarchy.run_all",
        "lane": LANE,
        "parameters": {
            "rule110_round2_caps": dict(cr.RULE110_ROUND2_CAPS),
            "interaction_caps": dict(cr.INTERACTION_CAPS),
            "rule54_max_rounds": cr.RULE54_MAX_ROUNDS,
            "rule54_unminimized_branch_rounds": cr.RULE54_UNMINIMIZED_BRANCH_ROUNDS,
            "rule184_max_rounds": cr.RULE184_MAX_ROUNDS,
        },
        "results_file": "data/results.json",
        "results_sha256": results_sha256,
        "source_sha256": source_hashes,
    }
    (hcore.LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    results = compute_results()
    out_dir = hcore.LANE_DIR / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    results_path = out_dir / "results.json"
    results_path.write_text(
        json.dumps(results, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    results_sha = hcore.sha256_file(results_path)
    manifest = write_manifest(results_sha)
    cs = results["checks_summary"]
    print(
        f"lane={LANE} checks={cs['total_checks']} failures={cs['failures']} "
        f"all_checks_passed={cs['all_checks_passed']} "
        f"results_sha256={manifest['results_sha256']}"
    )


if __name__ == "__main__":
    main()
