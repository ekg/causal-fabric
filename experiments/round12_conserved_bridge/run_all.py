"""Deterministic driver for Round-12 lane B2 (conservation-bridge).

Writes ``data/results.json`` and ``manifest.json`` in this lane directory.
All arithmetic is exact integer/GF(p)/rational; results are deterministic.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict

from . import analysis

LANE = "round12-conservation-bridge"
OWNER = "round12-conservation-bridge"
COMMAND = "python3 -m experiments.round12_conserved_bridge.run_all"
LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]

SOURCE_FILES = [
    "experiments/round12_conserved_bridge/__init__.py",
    "experiments/round12_conserved_bridge/core.py",
    "experiments/round12_conserved_bridge/analysis.py",
    "experiments/round12_conserved_bridge/run_all.py",
    "experiments/round12_conserved_bridge/notes.md",
    "experiments/round12_conserved_bridge/claims.tsv",
    "tests/test_round12_conserved_bridge.py",
]


def _sha256_rel(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def _stage_a_crosscheck() -> Dict:
    data = analysis.load_inputs()
    cm = data["round12_closure_model"]
    bench = data["round12_bench"]
    return {
        "round12_closure_model": {
            "lane": cm.get("lane"),
            "round": cm.get("round"),
            "species_count": cm["checks_summary"].get("registry_species_count"),
            "mapping_table_rows": cm["checks_summary"].get("mapping_table_rows"),
            "total_failures": cm["checks_summary"].get("total_failures"),
            "conservation_validation": {
                "committed_rank": cm["round11_real_data"]["conservation_validation"].get("committed_rank"),
                "committed_nullity": cm["round11_real_data"]["conservation_validation"].get("committed_nullity"),
                "basis_space_equal_to_committed": cm["round11_real_data"]["conservation_validation"].get("basis_space_equal_to_committed"),
                "checks": cm["round11_real_data"]["conservation_validation"]["committed_vectors_satisfy_all_our_resolved_rows"].get("checks"),
                "failures": cm["round11_real_data"]["conservation_validation"]["committed_vectors_satisfy_all_our_resolved_rows"].get("failures"),
            },
        },
        "round12_bench": {
            "rules_total": bench["counts"].get("rules_total"),
            "species_unique_total": bench["counts"].get("species_unique_total"),
            "closure_status_counts": bench["counts"].get("closure_status_counts"),
            "collision_checks_total": bench["counts"].get("collision_checks_total"),
            "background_census_failures_total": bench["counts"].get("background_census_failures_total"),
        },
        "missing_stage_a_directories": analysis.STAGE_A_ABSENT,
        "absent_at_lane_start": analysis.STAGE_A_ABSENT_AT_LANE_START,
        "note": "At lane start (pre-integration worktree) only closure-model and bench Stage-A outputs were present and rule110-closure/panel-closure were absent; after integration all Stage-A lanes are present (historical snapshot in absent_at_lane_start). No sibling-lane code is imported.",
    }


def _micro_summary(rule: str, micro: Dict) -> Dict:
    loc = micro["local_additive_charges_Q"][rule]
    stag = micro["staggered_local_additive_charges_Q"][rule]
    raw = micro["raw_spin_linear_invariants"]["rules"][rule]
    return {
        "local_additive_Q_nontrivial_dims_by_k": {
            str(x["support_k"]): x["nontrivial_dim"] for x in loc["by_k"]
        },
        "staggered_local_additive_Q_nontrivial_dims_by_k": {
            str(x["support_k"]): x["nontrivial_dim"] for x in stag["by_k"]
        },
        "raw_spin_linear_nullity_by_n": raw["nullity_by_n"],
        "open_block_constant_only": {
            str(r["open_size"]) + "_k" + str(r["support_k"]): r["constant_density_only"]
            for r in micro["open_block_local_additive_charges_Q"]["records"]
            if r["rule"] == int(rule)
        },
    }


def build_results() -> Dict:
    datasets = analysis.parse_datasets()
    micro = analysis.microscopic_invariants()
    linsys = analysis.collision_linear_algebra_all()
    maps = analysis.all_species_charge_maps()
    replays = analysis.micro_replays()
    bridges = analysis.particle_microscopic_bridges()
    rule54_audit = analysis.rule54_klobas_prosen_audit()
    sausedo = analysis.sausedo_solorio_audit()
    naive_tables = analysis.naive_table_candidates()

    # Attach microscopic summaries to the bridge sections.
    bridges["rule54"]["microscopic_search_summary"] = _micro_summary("54", micro)
    bridges["rule110"]["microscopic_search_summary"] = _micro_summary("110", micro)
    bridges["rule54"]["species_charge_map_summary"] = {
        k: {
            "alignment_independent_nontrivial_dim": v["alignment_independent_nontrivial_dim"],
            "alignment_independent_species_image_rank": v["alignment_independent_species_image_rank"],
            "target_checks": v["target_checks"],
        }
        for k, v in maps["by_dataset"]["rule54"].items()
    }
    bridges["rule110"]["species_charge_map_summary"] = {
        k: {
            "alignment_independent_nontrivial_dim": v["alignment_independent_nontrivial_dim"],
            "alignment_independent_species_image_rank": v["alignment_independent_species_image_rank"],
            "unconstrained_species_map_rank": v["unconstrained_species_map_rank"],
            "target_checks": {
                tn: {
                    "unconstrained_solvable": tv["unconstrained_solvable"],
                    "alignment_independent_solvable": tv["alignment_independent_solvable"],
                }
                for tn, tv in v["target_checks"].items()
            },
        }
        for k, v in maps["by_dataset"]["rule110"].items()
    }
    bridges["rule54"]["literature_audit"] = rule54_audit

    # Aggregate exact check/failure counts.
    cur = micro["rule184_rule170_currents"]
    loc_meta = micro["local_additive_charges_Q"]["_meta"]
    stag_meta = micro["staggered_local_additive_charges_Q"]["_meta"]
    open_rec = micro["open_block_local_additive_charges_Q"]
    raw_states = 0
    for rule_rec in micro["raw_spin_linear_invariants"]["rules"].values():
        for row in rule_rec["by_n"]:
            raw_states += row["states_enumerated"]
    committed_basis_checks = 0
    committed_basis_failures = 0
    linsys_verify_checks = 0
    linsys_verify_failures = 0
    for v in linsys.values():
        if "committed_comparison" in v:
            committed_basis_checks += v["committed_comparison"]["committed_basis_checks"]
            committed_basis_failures += v["committed_comparison"]["committed_basis_failures"]
        linsys_verify_checks += v["count_system"]["verification"]["checks"]
        linsys_verify_failures += v["count_system"]["verification"]["failures"]
        linsys_verify_checks += v["count_velocity_system"]["verification"]["checks"]
        linsys_verify_failures += v["count_velocity_system"]["verification"]["failures"]
        linsys_verify_checks += v["mod2_lifting"]["verification"]["checks"]
        linsys_verify_failures += v["mod2_lifting"]["verification"]["failures"]

    summary = {
        "rule184_particle_number": {
            "local_continuity_failures": cur["local_continuity_failures"],
            "ring_states_checked": cur["rule184_ring_exhaustive"]["states_checked"],
            "ring_failures": cur["rule184_ring_exhaustive"]["failures"],
            "open_states_checked": cur["rule184_open_exhaustive"]["states_checked"],
            "open_failures": cur["rule184_open_exhaustive"]["failures"],
            "superposition_states_checked": bridges["rule184"]["alternating_background"]["superposition_scan"]["states_checked"],
            "superposition_state_time_checks": bridges["rule184"]["alternating_background"]["superposition_scan"]["state_time_checks"],
            "superposition_failures": bridges["rule184"]["alternating_background"]["superposition_scan"]["failures"],
        },
        "raw_spin_linear": {
            "states_enumerated_total": raw_states,
            "rules": len(micro["raw_spin_linear_invariants"]["rules"]),
        },
        "local_additive_Q": {
            "coboundary_crosscheck_checks": loc_meta["coboundary_crosscheck"]["checks"],
            "coboundary_crosscheck_failures": loc_meta["coboundary_crosscheck"]["failures"],
            "ring_crosscheck_checks": loc_meta["ring_crosscheck"]["checks"],
            "ring_crosscheck_failures": loc_meta["ring_crosscheck"]["failures"],
            "modular_certificates_true": sum(
                1
                for rule in analysis.CAPS["local_additive_target_rules"]
                for row in micro["local_additive_charges_Q"][str(rule)]["by_k"]
                if "modular_rank_crosscheck" in row
                and row["modular_rank_crosscheck"]["exact_nonexistence_certificate"]
            ),
        },
        "staggered_local_additive_Q": {
            "ring_crosscheck_checks": stag_meta["ring_crosscheck"]["checks"],
            "ring_crosscheck_failures": stag_meta["ring_crosscheck"]["failures"],
        },
        "open_block": {"checks": open_rec["checks"], "failures": open_rec["failures"]},
        "collision_table_linear_algebra": {
            "count_and_velocity_verification_checks": linsys_verify_checks,
            "verification_failures": linsys_verify_failures,
            "committed_basis_checks": committed_basis_checks,
            "committed_basis_failures": committed_basis_failures,
        },
        "micro_replays": {"failures": replays["failures"]},
        "species_charge_maps": {
            "round11_crosscheck_checks": maps["round11_number_change_crosscheck"]["checks"],
            "round11_crosscheck_failures": maps["round11_number_change_crosscheck"]["failures"],
        },
        "naive_table_candidates": {
            name: {
                "particle_number": v["particle_number"]["total_violations"],
                "lab_velocity_sum": v["lab_velocity_sum"]["total_violations"],
                "net_mover_count": v["net_mover_count"]["total_violations"],
            }
            for name, v in naive_tables.items()
        },
        "rule110": {
            "count_nullity": linsys["rule110"]["count_system"]["nullity"],
            "count_velocity_nullity": linsys["rule110"]["count_velocity_system"]["nullity"],
            "unresolved_entries": linsys["rule110"]["excluded_unresolved_entries"],
            "composition_testable": bridges["rule110"]["composition_checks"]["testable_with_count_basis"],
            "composition_conserved": bridges["rule110"]["composition_checks"]["conserved_on_testable"],
            "composition_unregistered": bridges["rule110"]["composition_checks"]["untestable_unregistered"],
        },
        "rule54": {
            "count_nullity": linsys["rule54"]["count_system"]["nullity"],
            "count_velocity_nullity": linsys["rule54"]["count_velocity_system"]["nullity"],
            "mod2_nullity": linsys["rule54"]["modular_nullspace"]["2"]["nullity"],
            "torsion_only_vectors": len(linsys["rule54"]["mod2_lifting"]["torsion_only_vectors"]),
        },
        "sausedo_solorio_2010": {
            "relations": sausedo["declared_data"]["table2_relation_count"],
            "consistent_76_nullity": sausedo["exact_verification"]["consistent_76_subsystem"]["nullity"],
            "all_80_non_special_nullity": sausedo["exact_verification"]["all_80_non_special_system"]["nullity"],
            "all_83_with_alpha_nullity": sausedo["exact_verification"]["all_83_with_alpha_system"]["nullity"],
            "extra_inconsistent_relations": len(sausedo["exact_verification"]["additional_inconsistent_non_special_relations"]),
            "velocity_moment_violations": sausedo["exact_verification"]["velocity_moment_audit"]["violations_for_table3"],
            "count_plus_moment_nullity": sausedo["exact_verification"]["velocity_moment_audit"]["count_plus_moment_nullity"],
        },
    }

    return {
        "lane": LANE,
        "owner": OWNER,
        "round": 12,
        "evidence_type": "exact integer / GF(2) / GF(p) / rational (fractions.Fraction) arithmetic plus SHA-256 on declared finite rings/tables; no floating point, sampling or wall-clock dependence",
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i is bit i, cell 0 leftmost; neighbours i-1,i+1 mod N; shift_s(w)[i]=w[(i-s) mod p] moves right for s>0",
            "open_block": "cells 0..N-1 with zero padding outside",
            "local_density": "Q_phi(x)=sum_i phi(x_i..x_{i+k-1}); window encoded with leftmost bit most significant",
            "trivial_local_density": "constant density plus total difference g(prefix)-g(suffix) on a ring",
            "staggered_local_density": "Q_phi(x)=sum_i (-1)^i phi(x_i..x_{i+k-1}) on an even ring; trivial: constant and g(prefix)+g(suffix)",
            "table_charge": "exact rational nullspace of count stoichiometry n_out-n_in=0 over the resolved subtable only; count+moment adds velocity-weighted equations",
            "defect_charge": "delta_s(phi)=Q_phi(B XOR template_s)-Q_phi(B) on the periodic background words[0]",
        },
        "caps": analysis.CAPS,
        "input_provenance": analysis.input_provenance(),
        "stage_a_crosscheck": _stage_a_crosscheck(),
        "microscopic_invariants": micro,
        "collision_table_linear_algebra": linsys,
        "species_charge_maps": maps,
        "micro_replays": replays,
        "particle_microscopic_bridges": bridges,
        "naive_table_candidates": naive_tables,
        "rule54_literature_charge_audit": rule54_audit,
        "sausedo_solorio_2010": sausedo,
        "negative_results": [
            "No nontrivial Q-valued translation-invariant local additive density exists for binary ECA54 or ECA110 for support k<=8 (exact Q nullspace; k=7,8 also have exact rank_mod=2^k-triv certificates); no nontrivial staggered density exists for k<=6.",
            "No nonzero raw-spin linear invariant over GF(2), GF(3), GF(5), GF(7), or Q exists for ECA110 for n=3..12; ECA54 has only the n=4 GF(2)-only even/odd parity artifact, not Q-valued.",
            "Rule-110 resolved-table count charges (nullity 3) are killed by velocity-moment equations (nullity 0); they are not represented by any alignment-independent local additive density of support <=6 (image rank 0), and at k=4 unconstrained fits exist but are alignment-dependent and not conserved.",
            "The naive zero-extension of Rule-110 unresolved residuals fails b1/b2/b3 on 168/42/210 of the 210 unresolved entries; composition experiment 5 emits unregistered EMERGENT(q=7,e=0,w=46).",
            "Binary ECA54 is non-injective (n=3 witness 100,010 -> 111) and not the 3-state reversible staggered RCA54; the single-species restriction Q1 of Klobas-Prosen Eq. (24) changes 2->0 on N=6 word 110000->001001, so the 3-state charges do not descend to binary ECA54 raw spins.",
            "Rule-54 table charge [1,0,1,0] requires the alignment-less emergent R54-N01; no nontrivial microscopic additive charge exists in caps and total ones changes (1000->1101).",
            "Sausedo-Solorio (2010) Table 3 satisfies only 76/83 printed relations with zero residual; 3 relations use alpha=14 as stated, and 4 additional printed relations have residuals +4,+14,-14,-14; the full 83+alpha system has nullity 0.",
            "Sausedo-Solorio count+moment nullity is 0 (69/74 velocity-moment violations); under the kinematic-class correspondence the unique Round-11 option matching A, C multiset and the B pair is c=(-1,1,-2), giving -3 on N01 (xi_E) and disagreeing with xi_Ebar=-7; a simultaneous match is impossible.",
        ],
        "status_labels": ["proved", "independently reproduced", "numerically supported", "conjectural", "refuted"],
        "summary": summary,
    }


def write_manifest(results_bytes: bytes) -> Dict:
    missing = [rel for rel in SOURCE_FILES if not (ROOT / rel).exists()]
    if missing:
        raise RuntimeError(f"manifest source files missing: {missing}")
    return {
        "lane": LANE,
        "command": COMMAND,
        "results_file": "data/results.json",
        "results_sha256": hashlib.sha256(results_bytes).hexdigest(),
        "results_bytes": len(results_bytes),
        "parameters": analysis.CAPS,
        "source_sha256": {rel: _sha256_rel(rel) for rel in SOURCE_FILES},
    }


def main() -> None:
    results = build_results()
    raw = (json.dumps(results, sort_keys=True, indent=1) + "\n").encode("utf-8")
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "results.json").write_bytes(raw)
    manifest = write_manifest(raw)
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=1) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
