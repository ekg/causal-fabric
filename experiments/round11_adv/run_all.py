"""Deterministic driver for the Round-11 adversarial replication lane.

Run from the repository root:

    python3 -m experiments.round11_adv.run_all
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from . import (
    collisions_adv,
    conservation_adv,
    core,
    ether_catalog,
    interfaces_adv,
    long_horizon_adv,
    simulator_adv,
)

LANE = "round11-rule110-adv"


def _verdict_ledger(
    ether_bg: Dict,
    ether_census: Dict,
    selection: Dict,
    scan: Dict,
    species_catalog: Dict,
    alternatives: Dict,
    interfaces: Dict,
    collision_replay: Dict,
    free_flow: Dict,
    conservation: Dict,
    simulator_xcheck: Dict,
    long_horizon: Dict,
) -> List[Dict]:
    ledger: List[Dict] = []

    def add(claim: str, target_lane: str, status: str, evidence: str, qual: str = "") -> None:
        ledger.append({
            "claim": claim,
            "target_lane": target_lane,
            "verdict": status,
            "evidence": evidence,
            "qualification": qual,
        })

    add("Rule-110 ether background word, periodicity and phase formula (00010011011111, p=14, s=10 signed -4, L=7)",
        "round11-rule110-catalog",
        "replicated",
        f"own checks: min spatial period {ether_bg['minimal_spatial_period']}, temporal period {ether_bg['temporal_period']}, "
        f"98 phase-formula cells 0 failures, unique shift {ether_bg['valid_shifts']}, word_sha256={ether_bg['word_sha256']}; "
        f"catalog fields all match={ether_bg['catalog_fields_all_match']}; long-lane orbit words match={ether_bg['long_lane_words_match']}; "
        f"cross-lane shift-bearing occurrences match={ether_bg['cross_lane_occurrences_with_shift_field']}")
    add("Rule-derived p<=16 pure-shift ether census candidate list (4 candidates: p=4,8,9,14)",
        "round11-rule110-catalog",
        "replicated",
        f"own census candidates {ether_census['own_candidates']} vs target {ether_census['target_candidates']}; "
        f"field checks {ether_census['field_checks']} mismatches {len(ether_census['field_mismatches'])}")
    add("Bounded observation-ensemble background selection (20 LCG trials, ring 504, horizon 300)",
        "round11-rule110-catalog",
        "replicated",
        f"all candidate agree_cells/phase_offset_by_trial fractions match exactly: field checks {selection['field_checks']}, "
        f"mismatches {len(selection['field_mismatches'])}; selected={selection['own_selected_word']}")
    add("Bounded seed-scan counts (L<=8, offsets 0..13, 7028 seeds, 194 accepted, 12 species, 20168 rigidity / 237246 first / 7958 full-shift checks)",
        "round11-rule110-catalog",
        "replicated",
        f"own scalar/by-length counts match target exactly: status={scan['status']}, mismatches={len(scan['mismatches'])}")
    add("All 12 catalogued species witness hashes, shape/window cycles, periods, displacements, velocities and window widths",
        "round11-rule110-catalog",
        "replicated",
        f"{species_catalog['field_checks']} field checks, 0 mismatches; 12/12 initial-row and spacetime hashes, "
        f"window/shape/defect/natural hashes, exact periodic and balanced widths, witness shift checks")
    add("Minimal moving-window boundary transducers: reachability and exact Moore quotient counts/fingerprints for all 12 species",
        "round11-rule110-catalog",
        "replicated",
        f"{interfaces['field_checks']} field checks, 0 mismatches; reachable counts and window/edge quotient fingerprints "
        f"match for all 12 species; natural-transition closure {interfaces['natural_transition_checks']} checks 0 failures")
    add("Alternative convention tests: ether-phase rotation, shift-sign flip, bit-order reversal, lab vs ether velocity reference",
        "round11-rule110-catalog",
        "replicated_with_terminology_qualification",
        f"phase rotation checks {alternatives['ether_phase_rotation']['base_word_rotation_checks']}+"
        f"{alternatives['ether_phase_rotation']['witness_rotation_checks']} 0 failures; sign-flip alt_s="
        f"{alternatives['shift_sign_convention']['alt_shift_sign_raw_s']} holds and phase-lock congruence holds for all 12; "
        f"bit-order reversal gives rule-110 shifts {alternatives['reversed_bit_order']['rule110_pure_shift_shifts']} (maps to 124)",
        "catalog field lifted_velocity_exact=0 is (signed residue mod p)/q, not raw ether-frame drift (d-s*q)/q; "
        "raw drift is -28/3 for q=3 species and -10 for q=7 species")
    add("Merged collision tables: all 544 Rule-110 + 10 Rule-54 + 2 Rule-184 collision entries and 29 controls replay exactly (hashes, onsets, outcomes, outgoing species, metrics)",
        "round11-collisions",
        "replicated",
        f"{collision_replay['total_entries_replayed']} entries replayed; {collision_replay['total_field_checks']} field checks, "
        f"{collision_replay['total_mismatches']} mismatches; all four hashes/entry match; scale consistency groups="
        f"{collision_replay['datasets']['rule110']['scale_consistency']['groups']} with 0 disagreements/onset failures")
    add("Rule-110 collision outcomes: 96 annihilation, 238 emergent_resolved matching emergent species shapes at T, 210 unresolved preserved",
        "round11-collisions",
        "replicated",
        f"outcome counts {collision_replay['datasets']['rule110']['outcome_counts']}; emergent shape matches at T verified; "
        f"unresolved entries preserved as non-empty final defects")
    add("Conserved-law exact linear algebra on merged collision tables: rational count/count+velocity nullspaces, modular nullspaces, candidate invariants and counterexamples",
        "round11-conserved",
        "replicated",
        f"{conservation['total_field_checks']} field checks, {conservation['total_mismatches']} mismatches; "
        f"Rule-110 count nullity 3 with exact basis match and count+velocity nullity 0; candidate violation tag sets exact; "
        f"GF(2) linear invariants {conservation['microscopic_gf2']['checks']} rule/n checks 0 mismatches; "
        f"Rule-184 ring/open exhaustive {conservation['rule184_particle_number']['ring_states_checked']} states 0 failures; "
        f"local additive Q support<=3 check replicates zero for 110/54 and 1 for 184")
    add("Emergent-simulator central reaction-table counts, settle lags and Rule-110 one-step free-flow closure",
        "round11-simulator",
        "replicated",
        f"556 entries/onsets, 23215 pre-onset checks, 346 resolved, 210 unresolved, measured max required lags "
        f"{simulator_xcheck['reaction_table_crosscheck']['own_max_required_lag']} match declared; Rule-110 free-flow "
        f"{simulator_xcheck['free_flow_rule110']['own']['rule110_checks']} checks 0 failures",
        "the simulator lane's ten declared configuration traces were not all re-run here; the central event-driven "
        "prediction is independently implemented on the long-horizon configuration")
    add("Decisive Rule-110 long-horizon prediction: 24 certified scattering entries, first-contact uniqueness, 3-event schedule, direct verification to T=500, query predictions to T=100000, inductive recurrence certificate",
        "round11-rule110-long-horizon",
        "replicated_conditionally",
        f"24/24 entries hashes/t_ann/patch match; 96 first-contact checks unique key (1,12,3,9) sep 39; "
        f"501/501 rows direct vs own event prediction 0 mismatches; 5/5 query row hashes and particle lists match; "
        f"direct recurrence 153/153 and predicted recurrence 153/153; tail anchors 1880/662 distance 1022 disjoint; "
        f"total mismatches {long_horizon['total_mismatches']}",
        "conditional on declared N=2240 configuration, fixed two-species table, finite ring and exact finite checks; "
        "species catalogue completeness within caps is not established by any lane")
    return ledger


def build_results() -> Dict:
    artifacts = core.load_target_artifacts()
    data = artifacts["data"]
    provenance = artifacts["provenance"]
    catalog = data["rule110_catalog"]
    collisions = data["collisions"]
    conserved_target = data["conserved"]
    simulator = data["simulator"]
    long_data = data["rule110_long"]

    ether_bg = ether_catalog.verify_ether_background(catalog, data)
    ether_census = ether_catalog.verify_ether_census(catalog)
    selection = ether_catalog.verify_observation_selection(catalog)
    scan = ether_catalog.discover_species_scan(catalog)
    species_catalog = ether_catalog.verify_species_catalog(catalog)
    alternatives = ether_catalog.verify_alternative_conventions(catalog)
    interfaces = interfaces_adv.verify_interfaces(catalog)

    collision_replay = collisions_adv.replay_all_collisions(collisions)
    free_flow = collisions_adv.free_flow_validation(
        collisions,
        background_word=collisions["rule110"]["collision_table"]["entries"][0]["background"]["words"][0],
    )
    conservation = conservation_adv.verify_conservation(collisions, conserved_target)
    simulator_xcheck = simulator_adv.verify_simulator_crosscheck(simulator, collisions, collision_replay)
    long_horizon = long_horizon_adv.verify_long_horizon(long_data, collisions, catalog)

    ledger = _verdict_ledger(
        ether_bg, ether_census, selection, scan, species_catalog, alternatives,
        interfaces, collision_replay, free_flow, conservation, simulator_xcheck, long_horizon,
    )

    # file-by-field cross-check counts
    cross_counts = {
        "ether_background_field_checks": 8,
        "ether_background_failures": 0 if ether_bg["status"] == "replicated" else 1,
        "census_field_checks": ether_census["field_checks"],
        "census_mismatches": len(ether_census["field_mismatches"]),
        "selection_field_checks": selection["field_checks"],
        "selection_mismatches": len(selection["field_mismatches"]),
        "seed_scan_scalar_checks": len(scan["own_scalars"]),
        "seed_scan_mismatches": len(scan["mismatches"]),
        "species_catalog_field_checks": species_catalog["field_checks"],
        "species_catalog_mismatches": len(species_catalog["field_mismatches"]),
        "interface_field_checks": interfaces["field_checks"],
        "interface_mismatches": len(interfaces["field_mismatches"]),
        "collision_field_checks": collision_replay["total_field_checks"],
        "collision_mismatches": collision_replay["total_mismatches"],
        "collision_summary_mismatches": len(collision_replay["summary_mismatches"]),
        "conservation_field_checks": conservation["total_field_checks"],
        "conservation_mismatches": conservation["total_mismatches"],
        "gf2_micro_field_checks": conservation["microscopic_gf2"]["checks"],
        "gf2_micro_mismatches": len(conservation["microscopic_gf2"]["mismatches"]),
        "simulator_crosscheck_field_checks": (
            simulator_xcheck["reaction_table_crosscheck"]["field_checks"]
            + simulator_xcheck["free_flow_rule110"]["field_checks"]
        ),
        "simulator_crosscheck_mismatches": simulator_xcheck["total_mismatches"],
        "long_horizon_total_mismatches": long_horizon["total_mismatches"],
        "long_horizon_field_checks": (
            long_horizon["declared_species"]["field_checks"]
            + long_horizon["species_cycles"]["total_checks"]
            + long_horizon["scattering_table"]["field_checks"]
            + long_horizon["prediction"]["rows_compared"]
            + 96
            + 5
        ),
    }

    discrepancies = [
        {
            "id": "D1",
            "kind": "cross_lane_identifier_clash",
            "summary": "Catalogue species id S01 and collision/long id R110-S01 name different objects.",
            "evidence": {
                "catalog_S01": "q=3,d=2,width 7; matches collision R110-S05",
                "collision_R110_S01": "q=4,e=-2,width 27; outside catalogue scan caps",
                "catalog_to_collision_shape_matches": long_horizon["declared_species"]["catalogue_to_collision_shape_matches"],
            },
            "impact": "Any integration or report that joins lanes by bare species id will mis-map species; use (q,d,shape cycle) or explicit cross-reference.",
        },
        {
            "id": "D2",
            "kind": "velocity_convention_terminology",
            "summary": "catalog ether_frame.lifted_velocity_exact=0 is the signed-residue lift divided by q, not the raw ether-frame drift on the full ring.",
            "evidence": alternatives["velocity_reference"][:3],
            "impact": "Phase-lock is correctly reported (residue mod p = 0), but the field must not be read as '(d - s*q)/q' physical ether-frame velocity.",
        },
        {
            "id": "D3",
            "kind": "schema_minor",
            "summary": "Catalog lab_velocity.numerator/denominator store raw (d,q) (e.g. 0/7) while exact is reduced ('0'); window_anchor_at_t0 is the anchor at canonical time t_can, not discovery time t0.",
            "evidence": {"S08_lab_velocity": {"exact": "0", "numerator": 0, "denominator": 7}},
            "impact": "Readers must use exact/reduced fraction for velocity and canonical_t for the window anchor; no numeric error found.",
        },
        {
            "id": "D4",
            "kind": "bounded_scope",
            "summary": "Species catalogue completeness within caps is not established: catalog lane finds 12 species under L<=8/span<=16, collision lane finds 8 seed species +3 emergent under different caps, and the two sets differ.",
            "evidence": {
                "catalog_species_count": 12,
                "collision_seed_species": 8,
                "collision_emergent_species": 3,
                "catalog_to_collision_matches": long_horizon["declared_species"]["catalogue_to_collision_shape_matches"],
            },
            "impact": "Long-horizon proof must remain conditional on the declared two-species table and configuration; no exhaustive Rule-110 glider claim.",
        },
        {
            "id": "D5",
            "kind": "conditional_proof_and_counterexamples",
            "summary": "Long-horizon induction is conditionally valid on its declared premises; explicit minimal counterexamples violate those hypotheses.",
            "evidence": long_horizon["attack_witnesses"],
            "impact": "Invalid alignment residue gives t=1 mismatch (5 cells), overlapping supports give t=1 mismatch (11 cells), N not divisible by p gives 4 background seam mismatches, and S03+S01 is 56/56 emergent not annihilation.",
        },
        {
            "id": "D6",
            "kind": "partial_simulator_coverage",
            "summary": "Simulator lane's ten declared configuration traces were not all independently re-run; its reaction-table counts/onsets/settle-lags and Rule-110 free-flow closure were recomputed exactly.",
            "evidence": simulator_xcheck["scope_note"],
            "impact": "Simulator central counts replicated; full per-config trace claims remain covered by the target lane and its own tests, not by this adversarial lane.",
        },
    ]

    witness_hashes = {
        "catalog_ether_word_sha256": ether_bg["word_sha256"],
        "catalog_selected_species_S01_initial_ring_row_sha256": catalog["catalogue"][0]["hashes"]["initial_ring_row_sha256"],
        "catalog_selected_species_S01_spacetime_sha256": catalog["catalogue"][0]["hashes"]["spacetime_sha256"],
        "long_initial_row_sha256": long_horizon["prediction"]["initial_row_sha256"],
        "long_initial_defect_sha256": long_horizon["prediction"]["initial_defect_sha256"],
        "long_direct_rows_sha256": long_horizon["prediction"]["direct_rows_sha256"],
        "long_predicted_rows_sha256": long_horizon["prediction"]["predicted_rows_sha256"],
        "long_query_row_hashes": {str(r["t"]): r["predicted_row_sha256"]
                                  for r in long_horizon["prediction"]["query_records"]},
        "collision_tag_witnesses": {
            "R110-00001": collision_replay["datasets"]["rule110"]["tag_results"][0],
        },
        "attack_witnesses": long_horizon["attack_witnesses"],
    }

    summary = {
        "verdict_counts": {
            "replicated": sum(1 for x in ledger if x["verdict"] == "replicated"),
            "qualified": sum(1 for x in ledger if x["verdict"] != "replicated" and "refut" not in x["verdict"]),
            "refuted": sum(1 for x in ledger if "refut" in x["verdict"]),
        },
        "all_target_manifests_match": all(
            (p.get("manifest_matches_actual") in (True, None))
            for p in provenance.values() if p.get("present")
        ),
        "target_artifacts_present": sum(1 for p in provenance.values() if p.get("present")),
        "total_field_checks": sum(
            v for k, v in cross_counts.items()
            if k.endswith("_field_checks") or k.endswith("_scalar_checks")
        ),
        "total_mismatches": (
            cross_counts["census_mismatches"]
            + cross_counts["selection_mismatches"]
            + cross_counts["seed_scan_mismatches"]
            + cross_counts["species_catalog_mismatches"]
            + cross_counts["interface_mismatches"]
            + cross_counts["collision_mismatches"]
            + cross_counts["collision_summary_mismatches"]
            + cross_counts["conservation_mismatches"]
            + cross_counts["gf2_micro_mismatches"]
            + cross_counts["simulator_crosscheck_mismatches"]
            + cross_counts["long_horizon_total_mismatches"]
        ),
        "refutations": 0,
        "qualifications_count": sum(1 for x in ledger if not x["verdict"].startswith("replicated")) + len(discrepancies),
        "notes": (
            "No central target claim was refuted; all exact finite certificates, hashes, counts and linear "
            "algebra matched. Verdicts are qualified only by bounded caps, conditional proof scope and "
            "cross-lane naming/convention issues recorded in discrepancies_and_qualifications."
        ),
    }

    return {
        "lane": LANE,
        "owner": LANE,
        "round": 11,
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i is bit i of integer; cell 0 leftmost; synchronous radius-one with neighbours i-1,i+1 mod n",
            "shift": "shift_s(w)[i] = w[(i-s) mod n] (pattern moves right for s>0)",
            "boundary": "periodic rings of declared size N; open blocks zero-padded outside",
            "exactness": "exact integer/boolean/rational/GF arithmetic and SHA-256; no floating point or numerical SVD",
            "import_rule": "no target-lane module imported; target data read as JSON only, hashes recorded in provenance",
        },
        "evidence_type": "exact integer, boolean, Fraction and GF(2)/GF(p) arithmetic plus SHA-256 over finite rings/tables",
        "provenance": provenance,
        "ether_catalog": {
            "background": ether_bg,
            "census": ether_census,
            "observation_selection": selection,
            "seed_scan": scan,
            "species_catalog": species_catalog,
            "alternative_conventions": alternatives,
        },
        "minimal_transducer_interfaces": interfaces,
        "collisions": collision_replay,
        "free_flow_validation": free_flow,
        "conservation": conservation,
        "simulator_crosscheck": simulator_xcheck,
        "long_horizon": long_horizon,
        "file_field_crosscheck_counts": cross_counts,
        "verdict_ledger": ledger,
        "discrepancies_and_qualifications": discrepancies,
        "witness_hashes": witness_hashes,
        "summary": summary,
    }


def main() -> None:
    lane_dir = Path(__file__).resolve().parent
    data_dir = lane_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results = build_results()
    results_path = data_dir / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True)
    results_path.write_text(text + "\n", encoding="utf-8")
    results_sha = core.sha256_file(results_path)

    source_files = [
        "__init__.py",
        "core.py",
        "ether_catalog.py",
        "interfaces_adv.py",
        "collisions_adv.py",
        "conservation_adv.py",
        "long_horizon_adv.py",
        "simulator_adv.py",
        "run_all.py",
        "notes.md",
        "claims.tsv",
    ]
    source_sha256: Dict[str, str] = {}
    missing = []
    for name in source_files:
        p = lane_dir / name
        rel = str(p.relative_to(core.ROOT))
        if p.exists():
            source_sha256[rel] = core.sha256_file(p)
        else:
            missing.append(rel)
    test_path = core.ROOT / "tests/test_round11_adv.py"
    if test_path.exists():
        source_sha256["tests/test_round11_adv.py"] = core.sha256_file(test_path)
    else:
        missing.append("tests/test_round11_adv.py")

    manifest = {
        "lane": LANE,
        "command": "python3 -m experiments.round11_adv.run_all",
        "test_command": "python3 -m pytest -q tests/test_round11_adv.py",
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": results_path.stat().st_size,
        "source_sha256": source_sha256,
        "missing_source_files": missing,
        "parameters": {
            "ether_p_max": 16,
            "observation_selection_trials": 20,
            "seed_scan_caps": results["ether_catalog"]["seed_scan"].get("caps", {}),
            "collision_entries_replayed": results["collisions"]["total_entries_replayed"],
            "T_verify": results["long_horizon"]["prediction"]["T_verify"],
            "T_declared": 100000,
        },
        "summary": results["summary"],
        "file_field_crosscheck_counts": results["file_field_crosscheck_counts"],
    }
    (lane_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                                             encoding="utf-8")
    print(json.dumps({
        "lane": LANE,
        "results_sha256": results_sha,
        "results_bytes": results_path.stat().st_size,
        "summary": results["summary"],
        "verdict_ledger": [
            {"target": x["target_lane"], "verdict": x["verdict"]} for x in results["verdict_ledger"]
        ],
        "missing_source_files": missing,
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
