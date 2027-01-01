"""Independent verification pass for Round 3 C7 outputs."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import c7_eval as E
import c7_observers as O


def main() -> None:
    workspace = Path(__file__).resolve().parent
    data_dir = workspace / "data"
    source_dir = workspace.parents[2] / "round2" / "c_autonomous_discovery" / "c2_blinded_observer_evaluator" / "data"
    source = E.load_source(source_dir)
    validation = json.loads((data_dir / "validation.json").read_text())
    commitment = json.loads((data_dir / "commitment.json").read_text())
    stored_bundle = json.loads((data_dir / "pure_predictions.json").read_text())
    # C2 committed sensitivity report for cross-validation
    c2_sens = json.loads((source_dir / "sensitivity_report.json").read_text())

    checks = []

    def add(cid: str, passed: bool, details: object) -> None:
        checks.append({"id": cid, "passed": bool(passed), "details": details})

    # 1. stored bundle hash matches commitment and recomputation
    stored_sha = O.hash_predictions(stored_bundle)
    add(
        "V01_bundle_hash_matches_commitment",
        stored_sha == commitment["bundle_sha256"],
        {"stored_sha": stored_sha, "commitment_sha": commitment["bundle_sha256"]},
    )

    # 2. all public-only procedures agree with primary and C2 truth
    recomputed = O.pure_observer_bundle(source["query_worlds"])
    add(
        "V02_recomputed_bundle_equals_stored",
        E.canonical_bytes(recomputed) == E.canonical_bytes(stored_bundle),
        {"recomputed_sha": O.hash_predictions(recomputed), "stored_sha": stored_sha},
    )
    # 3. primary predictions exact vs committed C2 truth (independent of stored score)
    primary_mismatch = 0
    primary_fields = 0
    for rec in stored_bundle["worlds"]:
        tid = rec["id"]
        truth = source["query_truth"][tid]["truth"]
        for f in O.PRIMARY_FIELDS:
            primary_fields += 1
            if rec["primary"].get(f) != truth.get(f):
                primary_mismatch += 1
    add(
        "V03_primary_exact_vs_committed_truth",
        primary_mismatch == 0 and primary_fields == 132 * len(O.PRIMARY_FIELDS),
        {"field_checks": primary_fields, "mismatches": primary_mismatch},
    )

    # 4. overlapping definition variants reproduce C2 committed sensitivity counts
    c2_persist_map = {
        "persistent_core_any": "core_any",
        "persistent_core_at_least_2": "core_at_least_2",
        "persistent_core_at_least_half": "core_at_least_half",
        "persistent_union_support_any": "union_support_any",
        "persistent_recurrent_activity_any": "recurrent_activity_any",
        "persistent_singleton_terminal_active": "singleton_terminal_active",
        "persistent_multistate_terminal_active": "multistate_terminal_active",
        "persistent_core_singleton_terminal": "core_singleton_terminal",
        "persistent_core_multistate_terminal": "core_multistate_terminal",
    }
    c2_gen_map = {
        "generative_primary": "core_plus_extension_gt_initial",
        "generative_union_plus_extension_gt_initial": "union_plus_extension_gt_initial",
        "generative_activity_gt_initial": "activity_gt_initial",
        "generative_core_gt_initial": "core_gt_initial",
        "generative_core_plus_extension_ge_initial_2": "core_plus_extension_ge_initial_2",
        "generative_activity_ge_initial_2": "activity_ge_initial_2",
        "generative_union_plus_extension_ge_initial_2": "union_plus_extension_ge_initial_2",
    }
    def_checks = {}
    def_mismatches = 0
    for ours, theirs in c2_persist_map.items():
        ok = validation["scoring"]["definition_variants"][ours]["flip_count"] == c2_sens["persistence_variant_flip_counts"][theirs]["flip_count"]
        def_checks[ours] = ok
        def_mismatches += int(not ok)
    for ours, theirs in c2_gen_map.items():
        ok = validation["scoring"]["definition_variants"][ours]["flip_count"] == c2_sens["generativity_variant_flip_counts"][theirs]["flip_count"]
        def_checks[ours] = ok
        def_mismatches += int(not ok)
    add(
        "V04_definition_flips_match_C2_committed",
        def_mismatches == 0,
        {"checked": len(def_checks), "mismatches": def_mismatches, "details": def_checks},
    )

    # 5. horizon flips reproduce C2 committed sensitivity
    h_checks = {}
    for h in ("0", "1", "2", "3"):
        ours = validation["scoring"]["horizons"][h]
        c2 = c2_sens["horizon_truncation"][h]
        ok = (
            ours["persistent_flips"]["flip_count"] == c2["persistent_org"]["flip_count"]
            and ours["generative_flips"]["flip_count"] == c2["generative"]["flip_count"]
            and ours["class_flips"]["flip_count"] == c2["organization_class_change_count"]
        )
        h_checks[h] = ok
    add(
        "V05_horizon_flips_match_C2_committed",
        all(h_checks.values()),
        h_checks,
    )

    # 6. coarse weight projection matches C2 committed coarse-graining counts
    coarse = c2_sens["coarse_graining"]
    weight = validation["scoring"]["weight"]
    ok_weight = (
        (132 - weight["recurrent_activity_accuracy"]) == coarse["activity_mismatch_vs_recurrent_activity"]["flip_count"]
        and weight["persistent_has_positive_flips"]["flip_count"] == coarse["persistent_mismatch_vs_lumped_activity"]["flip_count"]
        and weight["worlds_with_lumped_absorbing_zero"] == coarse["worlds_with_lumped_absorbing_zero"]
    )
    add(
        "V06_weight_projection_matches_C2_committed",
        ok_weight,
        {
            "activity_mismatch": 132 - weight["recurrent_activity_accuracy"],
            "persistent_mismatch": weight["persistent_has_positive_flips"]["flip_count"],
            "absorbing_zero": weight["worlds_with_lumped_absorbing_zero"],
        },
    )

    # 7. descriptor conflicts / lookup / oracle ceilings match C2 committed L12
    c2_l12 = None
    # Read C2 leakage report for exact reference
    c2_leak = json.loads((source_dir / "leakage_report.json").read_text())
    for c in c2_leak["checks"]:
        if c["id"] == "L12_public_descriptors_do_not_determine_outcomes":
            c2_l12 = c["details"]
    dg = validation["impoverished_baselines"]["descriptor_groups"]
    baselines = validation["impoverished_baselines"]["targets"]
    ok_desc = (
        c2_l12 is not None
        and dg["conflicting_groups"] == c2_l12["conflicting_groups"]
        and dg["oracle_group_majority_ceiling_correct"] == {
            "persistent_org": 126, "generative": 126, "organization_class": 120
        }
        and baselines["persistent_org"]["descriptor_majority_lookup_correct"] == c2_l12["descriptor_majority_lookup_correct"]["persistent_org"]
        and baselines["generative"]["descriptor_majority_lookup_correct"] == c2_l12["descriptor_majority_lookup_correct"]["generative"]
        and baselines["organization_class"]["descriptor_majority_lookup_correct"] == c2_l12["descriptor_majority_lookup_correct"]["organization_class"]
    )
    add(
        "V07_descriptor_conflicts_and_lookup_match_C2_committed",
        ok_desc,
        {
            "conflicting_groups": dg["conflicting_groups"],
            "oracle_correct": dg["oracle_group_majority_ceiling_correct"],
            "lookup_correct": {
                t: baselines[t]["descriptor_majority_lookup_correct"] for t in baselines
            },
        },
    )
    # core threshold sweep cross-check
    sweep = validation["scoring"]["core_threshold_sweep"]
    ok_sweep = all(
        sweep[t]["true_count"] == c2_sens["core_threshold_sweep"][t]["true_count"]
        and sweep[t]["flip_count_vs_threshold_1"] == c2_sens["core_threshold_sweep"][t]["flip_count_vs_threshold_1"]
        for t in c2_sens["core_threshold_sweep"]
    )
    add("V07b_core_threshold_sweep_matches_C2_committed", ok_sweep, {"levels": len(c2_sens["core_threshold_sweep"])})
    # action union exact fields
    au = validation["scoring"]["action_union"]
    add(
        "V07c_action_union_exact_fields",
        au["all_fields_exact"] and au["exact_field_matches"] == au["exact_field_checks"],
        {"matches": au["exact_field_matches"], "checks": au["exact_field_checks"]},
    )

    # 8. procedure invariance recomputed directly
    proc_mismatch = 0
    for rec in stored_bundle["worlds"]:
        for p in O.EXACT_PROCEDURES:
            for f in O.PRIMARY_FIELDS:
                if rec["procedures"][p].get(f) != rec["primary"].get(f):
                    proc_mismatch += 1
    add("V08_procedure_invariance_recomputed", proc_mismatch == 0, {"mismatches": proc_mismatch})

    # 9. full-site and max-depth controls recomputed
    full_site_mismatch = 0
    max_depth_mismatch = 0
    for rec in stored_bundle["worlds"]:
        k = str(rec["primary"]["n_sites"])
        for f in O.PRIMARY_FIELDS:
            if rec["site_prefix"][k]["profile"].get(f) != rec["primary"].get(f):
                full_site_mismatch += 1
        max_h = str(max(int(x) for x in rec["horizons"].keys()))
        for f in O.PRIMARY_FIELDS:
            if rec["horizons"][max_h].get(f) != rec["primary"].get(f):
                max_depth_mismatch += 1
    add(
        "V09_full_site_and_full_depth_controls",
        full_site_mismatch == 0 and max_depth_mismatch == 0,
        {"full_site_field_mismatches": full_site_mismatch, "full_depth_field_mismatches": max_depth_mismatch},
    )

    # 10. graph-only and initial-oblivious structural fields exact against truth
    go = validation["scoring"]["graph_only"]
    io = validation["scoring"]["initial_oblivious"]
    add(
        "V10_structural_observers_exact_against_truth",
        go["all_exact"] and io["structural_all_exact"],
        {"graph_only": go["structural_field_matches"], "initial_oblivious": io["structural_field_matches"]},
    )

    # 11. leakage / invariance probe statuses
    decoys = validation["decoy_invariance"]
    ok_decoy = all(v.get("ignored") for v in decoys.values() if isinstance(v, dict) and "ignored" in v)
    relabel = validation["relabel_invariance"]
    ok_relabel = all(v.get("all_fields_exact") for v in relabel.values() if isinstance(v, dict) and "all_fields_exact" in v)
    id_order = validation["id_order_salt"]
    ok_id = bool(id_order.get("order_and_id_blind"))
    token = validation["token_scan"]
    ok_token = token["total_provenance_token_hits"] == 0 and token["world_key_violation_count"] == 0
    add(
        "V11_leakage_invariance_probes",
        ok_decoy and ok_relabel and ok_id and ok_token,
        {
            "decoys_ignored": ok_decoy,
            "relabel_exact": ok_relabel,
            "id_order_blind": ok_id,
            "token_scan_clean": ok_token,
        },
    )

    # 12. sandbox reproduction matches commitment
    sb = validation["sandbox"]
    ok_sb = sb["static"]["bundle_sha256_matches_commitment"] and sb["decoy_static"]["bundle_sha256_matches_commitment"]
    add("V12_sandbox_reproduction", ok_sb, {"static": sb["static"]["bundle_sha256_matches_commitment"], "decoy": sb["decoy_static"]["bundle_sha256_matches_commitment"]})

    # 13. public input hashes and phase order
    stored_public_hashes = {
        name: E.sha256_file(source_dir / "public" / name)
        for name in ("train.json", "queries.json", "measurement_schema.json")
    }
    events = [e["event"] for e in validation["phase_log"]]
    ok_phase = events.index("observer_commitment_written") < events.index("private_truth_revealed")
    ok_inputs = validation["commitment"]["public_input_sha256"] == stored_public_hashes
    add("V13_phase_order_and_public_hashes", ok_phase and ok_inputs, {"events": events, "public_hashes": stored_public_hashes})

    # 14. headline validation pass and verification summary
    add(
        "V14_validation_pass",
        bool(validation["summary"]["validation_pass"]),
        validation["summary"]["pass_criteria"],
    )

    passed = sum(1 for c in checks if c["passed"])
    report = {
        "status": "PASS" if passed == len(checks) else "FAIL",
        "checks_passed": passed,
        "check_count": len(checks),
        "checks": checks,
        "workspace": str(workspace),
        "source_data_dir": str(source_dir),
        "recomputed_bundle_sha256": O.hash_predictions(recomputed),
    }
    (data_dir / "verification.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "checks_passed": passed, "check_count": len(checks)}, indent=2))
    if report["status"] != "PASS":
        sys.exit(1)


if __name__ == "__main__":
    main()
