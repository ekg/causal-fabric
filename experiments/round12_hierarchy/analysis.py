"""Analysis and negative-control layer for Round-12 lane B4 (hierarchy-growth).

Assembles the composition DAGs, growth metrics, cap/equivalence sensitivity
tables and exact re-ID/aliasing counterexamples from the bounded closure-round
results.  Every reported verdict is explicitly scoped to the declared finite
caps and representative set.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from typing import Dict, List, Optional, Sequence

from experiments.round12_closure_model import core as cm_core

from . import closure_rounds as cr
from . import core as hcore


def manifest_checks() -> Dict:
    """Verify committed input hashes against the committed manifests."""
    prov = hcore.input_provenance()
    closure_results = hcore.load_committed_json(
        "experiments/round12_closure_model/data/results.json"
    )
    closure_manifest = hcore.load_committed_json(
        "experiments/round12_closure_model/manifest.json"
    )
    bench_results = hcore.load_committed_json(
        "experiments/round12_bench/data/results.json"
    )
    bench_manifest = hcore.load_committed_json(
        "experiments/round12_bench/manifest.json"
    )
    closure_sha = prov["experiments/round12_closure_model/data/results.json"]["sha256"]
    bench_sha = prov["experiments/round12_bench/data/results.json"]["sha256"]
    round11_source_checks = {}
    for rel, meta in closure_results["round11_reconciliation"]["source_files"].items():
        actual = hcore.sha256_file(hcore.ROOT / rel)
        round11_source_checks[rel] = {
            "recorded_sha256": meta["sha256"],
            "actual_sha256": actual,
            "match": actual == meta["sha256"],
        }
    checks = [
        closure_sha == closure_manifest["results_sha256"],
        bench_sha == bench_manifest["results_sha256"],
        all(v["match"] for v in round11_source_checks.values()),
    ]
    return {
        "input_provenance": prov,
        "closure_model_manifest_results_sha256": closure_manifest["results_sha256"],
        "closure_model_results_sha256": closure_sha,
        "closure_model_manifest_match": checks[0],
        "bench_manifest_results_sha256": bench_manifest["results_sha256"],
        "bench_results_sha256": bench_sha,
        "bench_manifest_match": checks[1],
        "round11_source_file_checks": round11_source_checks,
        "round11_source_files_match": checks[2],
        "closure_model_lane": closure_manifest["lane"],
        "bench_lane": bench_manifest["lane"],
    }


def _shape_cycle_key(shapes: Sequence[Sequence[int]]) -> tuple:
    tup = tuple(tuple(int(o) for o in sh) for sh in shapes)
    q = len(tup)
    return min(tup[r:] + tup[:r] for r in range(q))


def catalog_and_composition(ctx: Dict) -> Dict:
    recon = ctx["recon"]
    sp = recon["internal"]["species_by_canonical_id"]
    transducers = cr._rule110_catalog_transducers(recon)
    metrics = {
        sid: hcore.species_metrics(rep, transducer=transducers.get(sid))
        for sid, rep in sorted(sp.items())
    }
    catalog_rows = []
    for row in recon["public"]["mapping_table"]:
        catalog_rows.append(
            {
                "canonical_id": row["canonical_id"],
                "rule": row["rule"],
                "q": row["temporal_period_q"],
                "d": row["displacement_d"],
                "width": row["minimal_window_width"],
                "velocity": row["reduced_velocity"],
                "round11_catalog_ids": row.get("round11_catalog_ids", []),
                "round11_collision_ids": row.get("round11_collision_ids", []),
            }
        )
    by_rule = Counter(str(rep["rule"]) for rep in sp.values())

    # Committed Round-11 Rule-54 emergent species absent from the A1 mapping.
    collisions = recon["internal"]["collisions_data"]
    r54_emergent = collisions["rule54"]["collision_table"]["emergent_species"][0]
    r54_n01 = cm_core.canonicalize_species(
        rule=54,
        background=recon["internal"]["bg54"],
        q=r54_emergent["q"],
        d=r54_emergent["e"],
        shapes=r54_emergent["shapes"],
        steps=r54_emergent["steps"],
    )

    # Committed decomposable composites, canonicalized per rule/background.
    bg_map = {
        "rule54": (54, recon["internal"]["bg54"]),
        "rule184_alternating": (184, recon["internal"]["bg184_alt"]),
        "rule184_zero": (184, recon["internal"]["bg184_zero"]),
    }
    committed_removed: Dict[str, List[Dict]] = {}
    for rulekey, (rule, bg) in bg_map.items():
        records = collisions["species_discovery"][rulekey].get(
            "decomposable_species_removed", []
        )
        out = []
        for rec in records:
            s = rec["species"]
            rep = cm_core.canonicalize_species(
                rule=rule,
                background=bg,
                q=s["q"],
                d=s["e"],
                shapes=s["shapes"],
                steps=s["steps"],
            )
            out.append(
                {
                    "canonical_id": rep["id"],
                    "q": rep["temporal_period_q"],
                    "d": rep["displacement_d"],
                    "width": rep["minimal_window_width"],
                    "shape_cycle": rep["canonical_shape_cycle"],
                    "steps": rep["canonical_anchor_steps"],
                    "committed_decomposition": rec.get("decomposition"),
                }
            )
        committed_removed[rulekey] = out

    # Own decomposition scan per rule/background universe, absent cross-rule
    # isolation.  Build per-universe species sets including committed removed
    # composites.
    universes: Dict[str, Dict[str, Dict]] = {}
    for rulekey, (rule, bg) in bg_map.items():
        uni = {
            sid: rep
            for sid, rep in sp.items()
            if int(rep["rule"]) == rule
            and rep["background_orbit"]["canonical_sha256"] == bg["canonical_sha256"]
        }
        for rec in committed_removed[rulekey]:
            uni[rec["canonical_id"]] = cm_core.canonicalize_species(
                rule=rule,
                background=bg,
                q=rec["q"],
                d=rec["d"],
                shapes=rec["shape_cycle"],
                steps=rec["steps"],
            )
        universes[rulekey] = uni

    own_decomp = {
        rulekey: hcore.decomposable_scan(uni) for rulekey, uni in universes.items()
    }
    own_multi = {}
    for rulekey in ("rule54", "rule184_alternating", "rule184_zero"):
        uni = universes[rulekey]
        own_multi[rulekey] = {
            sid: hcore.multi_component_decomposition(uni, sid)
            for sid in sorted(uni)
        }

    # A1 decomposable_species refutation: it ignores rule/background identity.
    from experiments.round12_closure_model import language as cm_language

    a1_decomp = cm_language.decomposable_species(sp)
    own_decomp_23 = hcore.decomposable_scan(sp)

    # Round-11 committed three-body composition tests (arity 3 / 4).
    coll_to_canon = recon["public"]["collision_to_canonical"]
    three_body = []
    for exp in collisions["rule110"]["composition_tests"]["experiments"]:
        direct = exp["direct"]
        token = direct.get("outgoing_known_species_multiset", [])
        residual = direct.get("residual", {})
        three_body.append(
            {
                "name": exp["name"],
                "incoming_species_round11": exp["incoming_species"],
                "incoming_species_canonical": [
                    coll_to_canon.get(x, x) for x in exp["incoming_species"]
                ],
                "arity": len(exp["incoming_species"]),
                "pairwise_captured": exp["pairwise_captured"],
                "matches": exp.get("matches"),
                "pair_entries_used": exp.get("pair_entries_used"),
                "direct_tokens": exp.get("direct_tokens"),
                "direct_residual_kind": residual.get("kind"),
                "direct_emergent_q": residual.get("emergent_q"),
                "direct_emergent_d": residual.get("emergent_e"),
                "direct_emergent_width": residual.get("emergent_width"),
                "collision_onset_t": direct.get("collision_onset_t"),
                "uncatalogued_product": exp.get("direct_tokens") or [],
            }
        )

    return {
        "species_count": len(sp),
        "by_rule_counts": {k: int(v) for k, v in sorted(by_rule.items())},
        "mapping_table_rows": catalog_rows,
        "metrics_by_id": metrics,
        "committed_r54_n01_canonical_id": r54_n01["id"],
        "committed_r54_n01_absent_from_a1_mapping": r54_n01["id"] not in sp,
        "committed_decomposable_removed": committed_removed,
        "own_decomposition_by_universe": own_decomp,
        "own_multi_component_by_universe": own_multi,
        "a1_cross_rule_decomposable_on_23": a1_decomp,
        "own_decomposable_on_23": own_decomp_23,
        "rule110_three_body_and_arity4_composition_tests": three_body,
        "species_reps": sp,
    }


def bench_section(ctx: Dict) -> Dict:
    """Parse committed round-12 bench results as cross-lane comparison data."""
    bench = hcore.load_committed_json("experiments/round12_bench/data/results.json")
    recon = ctx["recon"]
    sp = recon["internal"]["species_by_canonical_id"]
    panel = {}
    for pr in bench["panel_results"]:
        rule = int(pr["rule"])
        if rule not in (110, 54, 184):
            continue
        closure = pr["closure"]
        rounds = pr["rounds"]
        species_records = pr["species_records"]
        panel[str(rule)] = {
            "species_count": len(closure["final_species_ids"]),
            "species_ids": closure["final_species_ids"],
            "closure_status": closure["status"],
            "rounds_executed": closure["rounds_executed"],
            "new_species_per_round": closure["new_species_per_round"],
            "max_width_per_round": closure["max_width_per_round"],
            "width_growth_events": closure["width_growth_events"],
            "unresolved_per_round": closure["unresolved_per_round"],
            "unresolved_total_final": closure["unresolved_total_final"],
            "foreign_total_final": closure["foreign_total_final"],
            "discovery_dedup_events": closure["discovery_dedup_events"],
            "conservation_per_round": [
                r.get("conservation", {}) for r in rounds
            ],
            "species_widths": {
                s["id"]: int(s["width"]) for s in species_records
            },
            "backgrounds": sorted({s["bg"] for s in species_records}),
        }

    # Cross-lane ID reconciliation for Rule 110 (exact shape-cycle cyclic match)
    # and Rule 184 (exact canonicalization from bench cycle + q,d).
    r110_records = next(
        pr["species_records"] for pr in bench["panel_results"] if int(pr["rule"]) == 110
    )
    r110_map = {}
    for s in r110_records:
        key = _shape_cycle_key([tuple(x[1]) for x in s["cycle"]])
        matches = [
            cid
            for cid, rep in sorted(sp.items())
            if int(rep["rule"]) == 110
            and _shape_cycle_key(rep["canonical_shape_cycle"]) == key
        ]
        r110_map[s["id"]] = {
            "bench_id": s["id"],
            "q": s["q"],
            "d": s["d"],
            "width": s["width"],
            "canonical_matches": matches,
        }
    r184_records = next(
        pr["species_records"] for pr in bench["panel_results"] if int(pr["rule"]) == 184
    )
    r184_map = {}
    for s in r184_records:
        shapes = [x[1] for x in s["cycle"]]
        rep = cm_core.canonicalize_species(
            rule=184,
            background=recon["internal"]["bg184_alt"],
            q=s["q"],
            d=s["d"],
            shapes=shapes,
            steps=[s["d"]] * s["q"],
        )
        r184_map[s["id"]] = {
            "bench_id": s["id"],
            "q": s["q"],
            "d": s["d"],
            "width": s["width"],
            "canonical_id": rep["id"],
            "canonical_width": rep["minimal_window_width"],
        }
    r54_records = next(
        pr["species_records"] for pr in bench["panel_results"] if int(pr["rule"]) == 54
    )
    return {
        "counts": {
            k: bench["counts"][k]
            for k in sorted(bench["counts"])
            if k
            in (
                "closure_status_counts",
                "collision_checks_total",
                "collision_detected_total",
                "collision_probes_total",
                "primary_discovery_dedup_events_total",
                "primary_seeds_accepted_total",
                "rounds_total",
                "rules_with_species",
                "seeds_accepted_total",
                "seeds_tested_total",
                "species_unique_total",
                "width_growth_events_total",
            )
        },
        "panel": panel,
        "cap_verdict_change": bench["failure_cases_and_controls"]["cap_verdict_change"],
        "rule_reflection_symmetry": bench["failure_cases_and_controls"][
            "rule_reflection_symmetry"
        ],
        "canonicalization_includes_reflection": bench["failure_cases_and_controls"][
            "canonicalization_includes_reflection"
        ],
        "no_particle_rules": bench["failure_cases_and_controls"]["no_particle_rules"],
        "rule90_light_cone_control": bench["failure_cases_and_controls"][
            "rule90_light_cone"
        ],
        "rule110_id_mapping": r110_map,
        "rule184_id_mapping": r184_map,
        "rule54_backgrounds": {
            "bench_backgrounds": sorted({s["bg"] for s in r54_records}),
            "bench_p": sorted({s["p"] for s in r54_records}),
            "bench_widths": sorted({int(s["width"]) for s in r54_records}),
            "bench_species_count": len(r54_records),
            "closure_model_background_words": recon["internal"]["bg54"][
                "canonical_words"
            ],
            "closure_model_p": recon["internal"]["bg54"]["p"],
            "closure_model_retained_species_count": len(
                [k for k in sp if k.startswith("R54-")]
            ),
        },
        "source_lane": bench["lane"],
        "source_results_sha256": hcore.sha256_file(
            hcore.ROOT / "experiments/round12_bench/data/results.json"
        ),
    }


def negative_controls(
    ctx: Dict,
    catalog: Dict,
    rule110_res: Dict,
    rule54_res: Dict,
    rule184_res: Dict,
    bench: Dict,
) -> Dict:
    recon = ctx["recon"]
    sp = recon["internal"]["species_by_canonical_id"]

    # ---- cap sensitivity -------------------------------------------------
    rule110_width_caps = rule110_res["width_cap_thresholds"]
    r110_round1 = rule110_width_caps["round1"]["by_width_cap"]
    r110_round2 = rule110_width_caps["round2"]["by_width_cap"]
    r110_qcaps_round2 = rule110_width_caps["round2"]["by_q_cap"]

    def compact_cap_map(m: Dict) -> Dict:
        out = {}
        for k in sorted(m, key=lambda x: int(x)):
            v = m[k]
            out[k] = {
                "accepted_species_count": v["accepted_species_count"],
                "foreign_species_count": v["foreign_species_count"],
                "accepted_keys": v["accepted_keys"],
                "foreign_keys": v["foreign_keys"],
                "total_emergent_keys": v["total_emergent_keys"],
                "accepted_species_ids": v["accepted_species_ids"],
                "foreign_species_ids": v["foreign_species_ids"],
            }
        return out

    # Rule-54 round-4 cap escapes.
    r54_min = rule54_res["minimized"]
    r54_foreign_total = 0
    r54_foreign_details = []
    for row in r54_min["rounds"]:
        for esc in row["cap_escape_entries"]:
            r54_foreign_total += 1
            r54_foreign_details.append(
                {
                    "round": row["round"],
                    "emergent_id": esc.get("emergent_id"),
                    "q": esc.get("q"),
                    "d": esc.get("d"),
                    "width": esc.get("width"),
                    "key": esc.get("key"),
                }
            )
    r54_round4_escapes = [e for e in r54_foreign_details if e["round"] == 4]

    cap_sensitivity = {
        "rule110_round1_width_cap_thresholds": compact_cap_map(r110_round1),
        "rule110_round2_width_cap_thresholds": compact_cap_map(r110_round2),
        "rule110_round2_q_cap_thresholds": compact_cap_map(r110_qcaps_round2),
        "rule110_round2_declared_width_cap": int(
            rule110_res["caps"]["width_max"]
        ),
        "rule54_cap_escape_total": r54_foreign_total,
        "rule54_round4_cap_escape_count": len(r54_round4_escapes),
        "rule54_round4_cap_escape_details": r54_round4_escapes[:20],
        "rule54_round4_max_foreign_width": (
            max(e["width"] for e in r54_round4_escapes)
            if r54_round4_escapes
            else None
        ),
        "rule54_round4_max_foreign_q": (
            max(e["q"] for e in r54_round4_escapes)
            if r54_round4_escapes
            else None
        ),
        "bench_cap_verdict_change": bench["cap_verdict_change"],
        "bench_no_particle_rules": bench["no_particle_rules"],
    }

    # ---- equivalence sensitivity ----------------------------------------
    r54_roots = {
        sid: rep for sid, rep in sp.items() if sid.startswith("R54-")
    }
    reflection_r54 = {
        sid: hcore.canonical_id_under_reflection(rep)
        for sid, rep in sorted(r54_roots.items())
    }
    r110_rep = sp["R110-d0db176d2662"]
    try:
        cm_core.canonicalize_species(
            rule=110,
            background=r110_rep["background_orbit"],
            q=r110_rep["temporal_period_q"],
            d=r110_rep["displacement_d"],
            shapes=r110_rep["canonical_shape_cycle"],
            steps=r110_rep["canonical_anchor_steps"],
            allow_reflection=True,
        )
        r110_reflection_rejected = False
    except ValueError:
        r110_reflection_rejected = True
    r54_merged_ids = sorted(set(v["id"] for v in reflection_r54.values()))

    # Coarse equivalence classes on the 23 canonical species, the 17 Rule-110
    # species and the 14 round-2 Rule-110 emergent species.
    r110_17 = {sid: rep for sid, rep in sp.items() if sid.startswith("R110-")}
    round2_new_reps = rule110_res["species"]["round2_relaxed"]
    round2_new_ids = sorted(
        set(round2_new_reps) - set(rule110_res["species"]["round1"])
    )
    round2_new = {sid: round2_new_reps[sid] for sid in round2_new_ids}
    coarse = {
        "all_23": {
            "q_d": hcore.coarse_classes(sp, ("q", "d")),
            "q_d_width": hcore.coarse_classes(sp, ("q", "d", "width")),
            "q_d_width_cells": hcore.coarse_classes(
                sp, ("q", "d", "width", "cells")
            ),
        },
        "rule110_17": {
            "q_d": hcore.coarse_classes(r110_17, ("q", "d")),
            "q_d_width": hcore.coarse_classes(r110_17, ("q", "d", "width")),
            "q_d_width_cells": hcore.coarse_classes(
                r110_17, ("q", "d", "width", "cells")
            ),
        },
        "rule110_round2_new": {
            "count": len(round2_new),
            "q_d": hcore.coarse_classes(round2_new, ("q", "d")),
            "q_d_width": hcore.coarse_classes(
                round2_new, ("q", "d", "width")
            ),
            "q_d_width_cells": hcore.coarse_classes(
                round2_new, ("q", "d", "width", "cells")
            ),
        },
    }

    # Re-presentation aliases.
    rep_typed = dict(sp["R110-d0db176d2662"])
    rep_typed["id"] = "R110-d0db176d2662"
    period_doubling = hcore.period_doubling_alias_id(rep_typed)
    phase_rotation = hcore.phase_rotation_alias_id(rep_typed)
    # Also test on a composite emergent species (N01).
    rep_n01 = dict(sp["R110-19f59f8ec126"])
    rep_n01["id"] = "R110-19f59f8ec126"
    period_doubling_n01 = hcore.period_doubling_alias_id(rep_n01)

    # Alignment / key dedup counts from committed Round-11 emergent records.
    collisions = recon["internal"]["collisions_data"]
    emergent_dedup = []
    for sp_rec in collisions["rule110"]["collision_table"]["emergent_species"]:
        rid = sp_rec["species_id"]
        cid = recon["public"]["collision_to_canonical"][rid]
        emergent_dedup.append(
            {
                "round11_id": rid,
                "canonical_id": cid,
                "alignment_count": sp_rec.get("alignment_count"),
                "discovered_in_key_count": len(sp_rec.get("discovered_in", [])),
                "canonical_species_count": 1,
                "width": sp_rec.get("defect_width"),
            }
        )

    # Round-0 boundary: R110-S02 (3b48) root under wider initial scan,
    # round-2 discovery under closure-model S0 = 7 table species.
    r110_s02 = recon["public"]["collision_to_canonical"]["R110-S02"]
    dag_a = rule110_res["dag_closure_round0"]
    dag_b = rule110_res["dag_initial_scan_round0"]
    round0_boundary = {
        "canonical_id": r110_s02,
        "in_round11_initial_scan_roots": r110_s02 in dag_b["roots"],
        "in_closure_model_round0_s0": r110_s02 in rule110_res["species"]["round0"],
        "closure_model_round0_depth": dag_a["depth_by_species"].get(r110_s02),
        "wider_initial_scan_depth": dag_b["depth_by_species"].get(r110_s02),
        "round2_accepted_new_count_closure_model": rule110_res[
            "direct_round2"
        ]["accepted_new_species_count"],
        "round2_accepted_new_count_wider_convention": len(
            set(rule110_res["direct_round2"]["accepted_new_species_ids"])
            - set(dag_b["roots"])
        ),
        "round2_relaxed_new_count_closure_model": rule110_res[
            "direct_round2"
        ]["relaxed_new_species_count"],
        "round2_relaxed_new_count_wider_convention": len(
            set(round2_new_ids) - set(dag_b["roots"])
        ),
    }

    # Cross-lane ID namespace aliasing.
    bench_r110 = bench["rule110_id_mapping"]
    bench_r184 = bench["rule184_id_mapping"]
    r110_closure_ids = {k for k in sp if k.startswith("R110-")}
    r110_mapped_ids = {
        m
        for v in bench_r110.values()
        for m in v["canonical_matches"]
    }
    cross_lane = {
        "rule110_bench_records": bench_r110,
        "rule110_closure_species_count": len(r110_closure_ids),
        "rule110_naive_union_species_count": len(r110_closure_ids)
        + len(bench_r110),
        "rule110_canonical_union_species_count": len(
            r110_closure_ids | r110_mapped_ids
        ),
        "all_rules_naive_union_species_count": len(sp) + len(bench_r110),
        "rule110_duplicate_species_under_union": [
            v["canonical_matches"] for v in bench_r110.values()
        ],
        "rule184_bench_records": bench_r184,
        "rule184_bench_canonical_ids": sorted(
            v["canonical_id"] for v in bench_r184.values()
        ),
        "rule184_naive_union_species_count_rule184_only": len(
            [k for k in sp if k.startswith("R184-")]
        )
        + len(bench_r184),
        "rule184_canonical_union_species_count": len(
            {k for k in sp if k.startswith("R184-")}
            | {v["canonical_id"] for v in bench_r184.values()}
        ),
        "rule54_backgrounds": bench["rule54_backgrounds"],
    }

    # Minimization choice sensitivity: Rule 54 minimized vs unminimized.
    def r54_branch_summary(branch: Dict) -> Dict:
        return {
            "minimize": branch["minimize"],
            "rounds_executed": len(branch["rounds"]),
            "species_counts": [r["species_after"] for r in branch["rounds"]],
            "new_species_counts": [r["new_species_count"] for r in branch["rounds"]],
            "new_species_width_max": [
                r["new_width_summary"]["max"] for r in branch["rounds"]
            ],
            "emergent_found_counts": [
                r["emergent_found_count"] for r in branch["rounds"]
            ],
            "removed_composite_counts": [
                r["removed_decomposable_count"] for r in branch["rounds"]
            ],
            "new_species_ids": [r["new_species_ids"] for r in branch["rounds"]],
            "new_hierarchical_depth_max": [
                r["new_hierarchical_depth"]["max"] for r in branch["rounds"]
            ],
            "unresolved_fractions": [r["unresolved_fraction"] for r in branch["rounds"]],
            "final_species_ids": branch["final_species_ids"],
        }

    minimization_choice = {
        "rule54_minimized": r54_branch_summary(rule54_res["minimized"]),
        "rule54_unminimized_2round_branch": r54_branch_summary(
            rule54_res["unminimized"]
        ),
        "rule54_committed_decomposable_removed": catalog[
            "committed_decomposable_removed"
        ]["rule54"],
    }

    # Rule-54 multi-component (>=3 component) decomposition of retained species.
    rule3_kept = (
        rule54_res["minimized"]["round_results"][2]["kept"]
        if len(rule54_res["minimized"]["round_results"]) >= 3
        else rule54_res["minimized"]["final_species"]
    )
    multi_component = {
        "rule54_round3_kept": {
            sid: {
                "q": rule3_kept[sid]["temporal_period_q"],
                "d": rule3_kept[sid]["displacement_d"],
                "width": rule3_kept[sid]["minimal_window_width"],
                "multi_component_decomposable": mc["decomposable"],
                "component_count": mc["component_count"],
                "components": mc["components"],
                "search_truncated": mc["search_truncated"],
            }
            for sid, mc in sorted(
                rule54_res["multi_component_round3_kept"].items()
            )
        },
        "rule54_pairwise_scan_round3_kept": rule54_res[
            "pairwise_scan_round3_kept"
        ],
        "rule54_final_retained": {
            sid: {
                "q": rule54_res["minimized"]["final_species"][sid][
                    "temporal_period_q"
                ],
                "d": rule54_res["minimized"]["final_species"][sid][
                    "displacement_d"
                ],
                "width": rule54_res["minimized"]["final_species"][sid][
                    "minimal_window_width"
                ],
                "multi_component_decomposable": mc["decomposable"],
                "component_count": mc["component_count"],
                "components": mc["components"],
                "search_truncated": mc["search_truncated"],
            }
            for sid, mc in sorted(rule54_res["multi_component_final"].items())
        },
    }

    # Exact re-ID / aliasing counterexamples.
    counterexamples = [
        {
            "id": "H-ALIAS-01",
            "kind": "cross_rule_decomposability_false_positive",
            "setup": "lane A1 language.decomposable_species over the 23-species set",
            "naive_verdict": (
                "R54-17802c6b1eaa and R54-8f61ae9554d1 are reported as decomposable "
                "into two width-1 Rule-184 particles"
            ),
            "canonical_verdict": (
                "rejected: components do not share rule and background orbit; "
                "own scan returns zero decompositions"
            ),
            "exact_witness": {
                "a1_result": catalog["a1_cross_rule_decomposable_on_23"],
                "own_result": catalog["own_decomposable_on_23"],
            },
        },
        {
            "id": "H-ALIAS-02",
            "kind": "temporal_period_doubling_re_presentation",
            "setup": "present the same trajectory with a doubled temporal cycle q->2q, d->2d",
            "naive_verdict": "counts as an additional species (one more growth event)",
            "canonical_verdict": "canonicalizes to the identical canonical ID after minimal-period reduction",
            "exact_witness": {
                "species": "R110-d0db176d2662",
                "doubling": period_doubling,
                "doubling_n01": period_doubling_n01,
            },
        },
        {
            "id": "H-ALIAS-03",
            "kind": "cyclic_phase_rotation_re_presentation",
            "setup": "cyclically rotate the shape/anchor-step cycle",
            "naive_verdict": "counts as a new species",
            "canonical_verdict": "canonicalizes to the identical canonical ID",
            "exact_witness": {"species": "R110-d0db176d2662", **phase_rotation},
        },
        {
            "id": "H-ALIAS-04",
            "kind": "coarse_equivalence_merge",
            "setup": "identify species by (q,d) or (q,d,width) instead of the canonical payload",
            "naive_verdict": "round-2 growth collapses; distinct canonical species are merged",
            "canonical_verdict": "canonical payload retains distinct shape/anchor-step cycles",
            "exact_witness": {
                "rule110_round2_new_count": coarse["rule110_round2_new"]["count"],
                "q_d_class_count": coarse["rule110_round2_new"]["q_d"][
                    "class_count"
                ],
                "q_d_width_class_count": coarse["rule110_round2_new"][
                    "q_d_width"
                ]["class_count"],
                "example_pair": [
                    "R110-07aa5c26bae2",
                    "R110-3b48b3036369",
                ],
                "all_23_q_d_class_count": coarse["all_23"]["q_d"]["class_count"],
                "all_23_q_d_width_class_count": coarse["all_23"]["q_d_width"][
                    "class_count"
                ],
            },
        },
        {
            "id": "H-ALIAS-05",
            "kind": "reflection_quotient_merges_directions",
            "setup": "declare allow_reflection=True for reflection-symmetric Rule 54",
            "naive_verdict": "3 retained Rule-54 species become 2; velocities -1 and +1 collapse",
            "canonical_verdict": (
                "default equivalence keeps directional species distinct; "
                "Rule-110 reflection is rejected (reflected_rule=124!=110)"
            ),
            "exact_witness": {
                "rule54_reflection_map": reflection_r54,
                "rule54_merged_ids": r54_merged_ids,
                "rule110_reflection_rejected": r110_reflection_rejected,
                "rule110_reflected_rule": hcore.reflected_rule(110),
                "rule54_reflected_rule": hcore.reflected_rule(54),
            },
        },
        {
            "id": "H-ALIAS-06",
            "kind": "alignment_count_as_species",
            "setup": "count each discovered alignment/placement as a separate species",
            "naive_verdict": "N01/N02/N03 count as 30/4/7 or 56/56/126 species respectively",
            "canonical_verdict": "all alignments canonicalize to 1 species each",
            "exact_witness": {"emergent_records": emergent_dedup},
        },
        {
            "id": "H-ALIAS-07",
            "kind": "round0_boundary_re_id",
            "setup": "choose round 0 = 7 committed table species vs 14 initial-scan species",
            "naive_verdict": "R110-S02 is a new round-2 species of depth 2",
            "canonical_verdict": "under the wider Round-11 initial scan it is a root of depth 0",
            "exact_witness": round0_boundary,
        },
        {
            "id": "H-ALIAS-08",
            "kind": "cross_lane_id_namespace_double_count",
            "setup": "union bench species IDs with closure-model canonical IDs",
            "naive_verdict": "same species counted twice under two deterministic ID schemes",
            "canonical_verdict": "exact shape/canonicalization mapping removes duplicates",
            "exact_witness": {
                "rule110_bench_mapping": bench_r110,
                "rule184_bench_mapping": bench_r184,
                "rule110_naive_union_species_count": cross_lane[
                    "rule110_naive_union_species_count"
                ],
                "rule184_naive_union_species_count": cross_lane[
                    "rule184_naive_union_species_count_rule184_only"
                ],
                "rule184_canonical_union_species_count": cross_lane[
                    "rule184_canonical_union_species_count"
                ],
            },
        },
        {
            "id": "H-ALIAS-09",
            "kind": "decomposable_cluster_regrowth",
            "setup": "keep same-kinematics shifted-union composites as species",
            "naive_verdict": "Rule-54 width grows 4->6->8... and Rule-184 has width-3 particles",
            "canonical_verdict": (
                "clusters are exact shifted unions of smaller same-kinematics species; "
                "minimization removes them each round"
            ),
            "exact_witness": {
                "rule54_removed_records": rule54_res["minimized"][
                    "removal_records"
                ],
                "rule54_committed_removed": catalog[
                    "committed_decomposable_removed"
                ]["rule54"],
                "rule184_committed_removed": catalog[
                    "committed_decomposable_removed"
                ]["rule184_alternating"]
                + catalog["committed_decomposable_removed"]["rule184_zero"],
            },
        },
        {
            "id": "H-ALIAS-10",
            "kind": "multi_component_minimization_gap",
            "setup": (
                "pairwise-only minimization vs multi-component shifted-union "
                "minimization at Rule-54 round 3"
            ),
            "naive_verdict": (
                "width-26 movers retained at round 3 are not pairwise decomposable "
                "and look like new wider species"
            ),
            "canonical_verdict": (
                "width-26 movers are exact disjoint unions of 4 width-2 solitons; "
                "a multi-component quotient removes them at round 3, and a "
                "pairwise scan without the width-sum prefilter only removes them "
                "at round 4 once intermediate width-10/14 clusters appear"
            ),
            "exact_witness": {
                "round3_kept": multi_component["rule54_round3_kept"],
                "pairwise_scan_round3_kept": multi_component[
                    "rule54_pairwise_scan_round3_kept"
                ],
            },
        },
    ]

    return {
        "cap_sensitivity": cap_sensitivity,
        "equivalence_sensitivity": {
            "reflection": {
                "rule54_map": reflection_r54,
                "rule54_merged_ids": r54_merged_ids,
                "rule110_reflection_rejected": r110_reflection_rejected,
                "rule110_reflected_rule": hcore.reflected_rule(110),
                "rule110_is_reflection_symmetric": bool(
                    cm_core.is_reflection_symmetric(110)
                ),
                "rule54_is_reflection_symmetric": bool(
                    cm_core.is_reflection_symmetric(54)
                ),
                "bench_rule_reflection_symmetry": bench[
                    "rule_reflection_symmetry"
                ],
                "bench_canonicalization_includes_reflection": bench[
                    "canonicalization_includes_reflection"
                ],
            },
            "coarse_equivalence_classes": coarse,
            "temporal_period_doubling": period_doubling,
            "temporal_period_doubling_n01": period_doubling_n01,
            "phase_rotation": phase_rotation,
            "alignment_dedup": emergent_dedup,
            "round0_boundary": round0_boundary,
            "cross_lane_namespace": cross_lane,
            "minimization_choice": minimization_choice,
            "multi_component_decomposition": multi_component,
            "decomposability_cross_rule": {
                "a1_result": catalog["a1_cross_rule_decomposable_on_23"],
                "own_result": catalog["own_decomposable_on_23"],
            },
        },
        "reid_aliasing_counterexamples": counterexamples,
    }


def growth_verdicts(
    rule110_res: Dict,
    rule54_res: Dict,
    rule184_res: Dict,
    bench: Dict,
) -> Dict:
    r0 = rule110_res["rounds"]["round0"]
    r1 = rule110_res["rounds"]["round1"]
    r2d = rule110_res["rounds"]["round2_declared_caps"]
    r2r = rule110_res["rounds"]["round2_relaxed_width_cap"]
    r2_direct = rule110_res["direct_round2"]
    r54_rows = rule54_res["minimized"]["rounds"]
    r54_width_max_seq = [row["new_width_summary"]["max"] for row in r54_rows]
    r54_depth_seq = [row["new_hierarchical_depth"]["max"] for row in r54_rows]
    r54_strict_width_streak = 0
    last = -1
    best = 0
    for w in r54_width_max_seq:
        if w is not None and w > last:
            r54_strict_width_streak += 1
            best = max(best, r54_strict_width_streak)
            last = w
        else:
            r54_strict_width_streak = 1
            last = w if w is not None else -1
    r54_foreign_rounds = [
        row["round"] for row in r54_rows if row["cap_escape_entries"]
    ]

    rule110_verdict = {
        "rule": 110,
        "bounded_declared_caps": {
            "caps": rule110_res["caps"],
            "round1_new_species_count": r1["new_species_count"],
            "round1_new_width_max": r1["new_width_summary"]["max"],
            "round2_accepted_new_species_count": r2d["new_species_count"],
            "round2_accepted_new_width_max": r2d["new_width_summary"]["max"],
            "round2_foreign_species_count": len(r2_direct["cap_exceeding_species"]),
            "round2_foreign_key_count": rule110_res["combined_declared_outcomes"].get(
                "foreign", 0
            ),
            "strict_width_increase_accepted": (
                r1["new_width_summary"]["max"] is not None
                and r2d["new_width_summary"]["max"] is not None
                and r2d["new_width_summary"]["max"] > r1["new_width_summary"]["max"]
            ),
            "hierarchical_depth_round1": r1["new_hierarchical_depth"]["max"],
            "hierarchical_depth_round2_accepted": r2d[
                "new_hierarchical_depth"
            ]["max"],
            "unresolved_fraction_round1": r1["unresolved_fraction"],
            "unresolved_fraction_round2": r2d["unresolved_fraction"],
            "conservation_nullity_round1": r1["conservation"]["nullity"],
            "conservation_nullity_round2": r2d["conservation"]["nullity"],
            "primary_status": "non_closure_bounded_cap_escape",
        },
        "bounded_relaxed_width_cap": {
            "round1_new_width_max": r1["new_width_summary"]["max"],
            "round2_new_species_count": r2r["new_species_count"],
            "round2_new_width_max": r2r["new_width_summary"]["max"],
            "strict_width_increase": (
                r2r["new_width_summary"]["max"] > r1["new_width_summary"]["max"]
            ),
            "hierarchical_depth_round2": r2r["new_hierarchical_depth"]["max"],
            "conservation_nullity_round2": r2r["conservation"]["nullity"],
            "primary_status": "hierarchy_bounded",
        },
        "labels": {
            "finite_rounds": "proved within declared caps and exact finite arithmetic",
            "unbounded_hierarchy": "conjectural / not proved (finite evidence only)",
        },
    }

    rule54_verdict = {
        "rule": 54,
        "minimized_iteration": {
            "max_rounds": rule54_res["minimized"]["max_rounds"],
            "round_new_species_counts": [r["new_species_count"] for r in r54_rows],
            "round_new_width_max": r54_width_max_seq,
            "round_new_depth_max": r54_depth_seq,
            "strict_width_increase_streak_length": best,
            "depth_strictly_increasing": all(
                r54_depth_seq[i] < r54_depth_seq[i + 1]
                for i in range(len(r54_depth_seq) - 1)
            ),
            "cap_escape_rounds": r54_foreign_rounds,
            "primary_status_rounds1to3": "hierarchy_bounded_no_cap_escape",
            "primary_status_through_round4": (
                "non_closure_bounded_cap_escape" if r54_foreign_rounds else "hierarchy_bounded"
            ),
            "unresolved_fractions": [r["unresolved_fraction"] for r in r54_rows],
            "conservation_nullity_kept": [
                r["conservation_kept"]["nullity"] for r in r54_rows
            ],
        },
        "unminimized_branch": {
            "rounds": 2,
            "new_species_counts": [
                r["new_species_count"] for r in rule54_res["unminimized"]["rounds"]
            ],
            "new_width_max": [
                r["new_width_summary"]["max"]
                for r in rule54_res["unminimized"]["rounds"]
            ],
            "note": "decomposable clusters retained; overcounts width growth",
        },
        "labels": {
            "finite_rounds": "proved within declared caps and exact finite arithmetic",
            "unbounded_hierarchy": "conjectural / not proved",
        },
    }

    rule184_verdict = {
        "rule": 184,
        "alternating_background": {
            "species_count_roots": len(rule184_res["alternating"]["final_species_ids"]),
            "new_species_per_round": [
                r["new_species_count"]
                for r in rule184_res["alternating"]["rounds"]
            ],
            "raw_outcomes_per_round": [
                r["raw_outcome_counts"] for r in rule184_res["alternating"]["rounds"]
            ],
            "width_growth": False,
            "decomposable_removed_committed_count": len(
                rule184_res["committed_decomposable_removed"][
                    "rule184_alternating"
                ]
            ),
            "status": "strong_closure_bounded_no_growth",
        },
        "zero_background": {
            "species_count_roots": len(
                rule184_res["zero_background"]["final_species_ids"]
            ),
            "new_species_per_round": [
                r["new_species_count"]
                for r in rule184_res["zero_background"]["rounds"]
            ],
            "width_growth": False,
            "decomposable_removed_committed_count": len(
                rule184_res["committed_decomposable_removed"]["rule184_zero"]
            ),
            "status": "strong_closure_bounded_no_growth",
        },
        "labels": {
            "finite_rounds": "proved within declared caps and exact finite arithmetic",
        },
    }

    return {
        "rule110": rule110_verdict,
        "rule54": rule54_verdict,
        "rule184": rule184_verdict,
        "bench_cross_lane": {
            "panel": bench["panel"],
            "note": (
                "bench uses its own caps and canonicalization; it finds a smaller "
                "Rule-110 species set (2) and a weak-closure fixed point, "
                "confirming cap/scan sensitivity rather than contradicting the "
                "closure-model tables"
            ),
        },
    }


def unbounded_hierarchy_conditions() -> Dict:
    return {
        "question": (
            "When does a CA universe admit an unbounded hierarchy of composite "
            "persistent species across closure rounds?"
        ),
        "what_finite_data_shows": {
            "rule110": (
                "Two growth rounds: round-1 max new width 38 (depth 1), round-2 "
                "relaxed max new width 45 (depth 2); under declared width_max=40 "
                "the width-41/45 products escape caps (3 species, 116 keys) and "
                "the accepted max width is 37.  Unresolved fraction rises from "
                "210/544 to 2098/3492."
            ),
            "rule54": (
                "Minimized trajectory grows composition depth 1->2->3->4 over "
                "four rounds and new widths 7,8,26,19 (strictly increasing through "
                "round 3, then non-monotone); round 4 has 10 cap-escaping keys. "
                "Decomposable clusters are re-discovered and removed each round."
            ),
            "rule184": "No species or width growth; composites are decomposable clusters.",
        },
        "sufficient_theorem_schema": [
            "Declare an infinite family of canonical species S_n with a computable "
            "width w_n -> infinity and an explicit embedding/formation rule from "
            "(S_j, S_k) collisions to S_{j+k} (or a renorm/induction operator).",
            "Prove the canonical equivalence quotients do not identify S_n with "
            "smaller species (e.g. exact shape/anchor-step invariants, minimal "
            "period/width lower bounds) and that same-kinematics shifted-union "
            "minimization does not remove S_n.",
            "Prove each round-n product persists and is rigid for all t (an "
            "inductive spacetime certificate, not a finite-horizon residual).",
            "Prove the closure operator Phi adds at least one genuinely new "
            "canonical species with strictly larger invariant in every round, or "
            "explicitly exhibit a cap-escape sequence defeating every declared cap.",
        ],
        "counterexample_or_obstruction_requirements": [
            "A finite round table cannot rule out eventual fixed points, deletion "
            "by a stronger minimization quotient, or re-identification under a "
            "different round-0 root set / background and caps.",
            "Concrete obstructions observed: Rule-110 round-2 products at width "
            "41/45 exceed the declared width cap; Rule-54 width growth breaks at "
            "round 4 while depth continues; Rule-54 multi-component minimization "
            "removes retained width-26 movers; Rule-184 has no growth; bench caps "
            "produce vacuous/strong/weak verdict changes.",
            "An unbounded-hierarchy claim must therefore include an explicit "
            "induction/invariant construction plus exact canonicalization and "
            "minimization conventions, or a certified infinite cap-escape family.",
        ],
        "finite_scope_note": (
            "All lane-B4 results are exact finite bounded evidence under declared "
            "caps; no unbounded-hierarchy or asymptotic closure claim is made."
        ),
        "status": "conjectural / open; finite obstructions proved",
    }


def conservation_sample_rows(
    entries: Dict[str, Dict], basis: Dict, limit: int = 8
) -> List[Dict]:
    """Deterministic sample of resolved rows for independent basis checks."""
    variables = set(basis.get("variables", []))
    rows = []
    for kstr in sorted(entries):
        entry = entries[kstr]
        if entry["outcome_kind"] not in (
            "annihilation",
            "resolved_known",
            "non_colliding",
            "emergent_resolved",
        ):
            continue
        if any(sid not in variables for sid in entry["incoming"]):
            continue
        if any(sid not in variables for sid in entry["outgoing_species"]):
            continue
        rows.append(
            {
                "key": kstr,
                "outcome_kind": entry["outcome_kind"],
                "incoming": list(entry["incoming"]),
                "outgoing_species": list(entry["outgoing_species"]),
            }
        )
        if len(rows) >= limit:
            break
    return rows
