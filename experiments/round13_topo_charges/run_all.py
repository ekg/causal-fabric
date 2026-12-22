"""Deterministic driver for Round-13 lane A5 (topo-charges)."""

from __future__ import annotations

import json
from pathlib import Path

from . import analysis, core

LANE = "round13_topo_charges"
OWNER = "round13-topo-charges"
ROOT = Path(__file__).resolve().parents[2]
BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
RESULTS_PATH = DATA / "results.json"
MANIFEST_PATH = BASE / "manifest.json"


def build_results() -> dict:
    collisions, conserved = analysis.load_inputs()
    table_comparison = analysis.table_charge_comparison(collisions, conserved)
    micro = analysis.microscopic_searches()
    bridges = analysis.bridge_and_obstruction_summary(table_comparison, micro)
    phase_groups = analysis.phase_group_and_gauge_tests()
    algebra = core.exhaustive_charge_algebra([2, 3, 4, 5, 7, 14], 5)
    r110_witness = core.rule110_ring1120_witness()
    r184_witness = core.rule184_alternating_domain_witness()
    r54_pure_negative = core.rule54_pure_shift_domain_wall_negative()
    nucleation = core.rule110_single_bit_nucleation_witness()
    ambiguity = core.phase_ambiguity_interface_witness()
    three_domain = core.three_domain_static_telescoping_witness()
    phase_id = core.phase_identification_profile("00010011011111", 14)

    winding_examples = {
        "rule110_phase6_domain_pair": core.lift_loop_charges([0, 6], 14),
        "rule110_phase12_domain_pair": core.lift_loop_charges([0, 12], 14),
        "rule184_alternating_phase1_pair": core.lift_loop_charges([0, 1], 2),
        "rule54_pure_shift_phase1_pair": core.lift_loop_charges([0, 1], 4),
        "rule110_three_domain_charges_6_4_4": three_domain,
        "rule110_phase6_walk_balanced": core.lifted_phase_walk([0, 6], 14, "balanced"),
        "rule110_phase6_walk_raw": core.lifted_phase_walk([0, 6], 14, "raw"),
        "rule110_three_domain_walk_balanced": core.lifted_phase_walk(
            [0, 6, 10], 14, "balanced"
        ),
        "phase_fraction_example_phi6_p14": core.phase_fraction(6, 14),
    }

    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": 13,
        "evidence_type": (
            "exact integer/GF(2)/rational arithmetic, exhaustive finite checks, "
            "deterministic SHA-256 certificates; no floating point"
        ),
        "status_labels": [
            "proved",
            "independently reproduced",
            "numerically supported",
            "conjectural",
            "refuted",
        ],
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": (
                "cell i is bit i, cell 0 leftmost; neighbours i-1,i+1 mod N; "
                "ring size declared and a multiple of background spatial period p"
            ),
            "shift": "shift_s(w)[i] = w[(i - s) mod p]; pattern moves right for s>0",
            "background": (
                "periodic word w minimal spatial period p with F_R(w)=shift_s(w); "
                "B_t[i]=w[(i-s*t) mod p], L=p/gcd(p,s)"
            ),
            "domain_phase": (
                "phi in Z_p such that at time t the domain row is "
                "w[(i - s*t + phi) mod p]"
            ),
            "charge": "Q(p: A->B) = phi_right - phi_left (mod p)",
            "open_blocks": "zero-padded outside; open-block loss formula declared where used",
            "equivalence": (
                "gauge: global spatial translation, temporal-origin shift, reference "
                "background phase rename; reflection not used (Rule-110 reflection is "
                "not a symmetry, Round 11)"
            ),
        },
        "caps": {
            "algebra_moduli": [2, 3, 4, 5, 7, 14],
            "algebra_max_sequence_length": 5,
            "rule110_ring1120": {
                "ring_size": 1120,
                "horizon": 420,
                "sampled_times": [0, 84, 168, 252, 336, 420],
                "initial_interval": [281, 302],
                "delta_phase": 6,
            },
            "rule184_alternating_domain_witness": {
                "ring_size": 80,
                "interval": [30, 40],
                "delta_phase": 1,
                "clean_horizon": 19,
                "particle_count_horizon": 40,
            },
            "rule54_pure_shift_domain_wall_negative": {
                "ring_size": 60,
                "interval": [20, 32],
                "delta_phase": 1,
                "t_max": 6,
            },
            "rule110_single_bit_nucleation": {
                "ring_size": 1120,
                "seed_site": 500,
                "t_values": [50, 100, 200, 420],
            },
            "pure_shift_background_enumeration": {
                "rules": [54, 110],
                "p_max": 4,
            },
            "microscopic_searches": {
                "rules": [184, 54, 110],
                "gf2_n_min": 3,
                "gf2_n_max": 12,
                "q_support_k_min": 1,
                "q_support_k_max": 6,
                "ring_crosscheck_n": 8,
                "ring_crosscheck_k_max": 3,
                "transfer_graph_k_max": 3,
                "rule184_exhaustive_n_min": 1,
                "rule184_exhaustive_n_max": 12,
            },
            "table_comparison": {
                "rules": ["rule110", "rule54", "rule184_alternating", "rule184_zero"],
                "modular_primes": [2, 3, 5, 7],
                "round13_moduli": [2, 4, 14],
                "rule110_resolved_entries": 334,
                "rule110_controls": 19,
                "rule54_entries": 10,
                "rule54_controls": 6,
                "rule184_alternating_entries": 2,
                "rule184_alternating_controls": 3,
                "rule184_zero_controls": 1,
            },
        },
        "input_provenance": analysis.input_provenance(),
        "phase_charge_theory": {
            "definitions": {
                "phase_group": (
                    "For a background cycle B_0..B_{L-1} with spatial period p, "
                    "phases are equivalence classes of (a,d) in Z_L x Z_p modulo "
                    "the exact symmetry subgroup H fixing the cycle."
                ),
                "Q_defined_conditions": (
                    "Q is well-defined when (i) the background cycle and phase "
                    "coordinate are declared, (ii) each domain phase is unambiguous "
                    "(local identification length or global segmentation), (iii) "
                    "left/right domains lie on that common orbit so their phases are "
                    "compared in one abelian group. For pure-shift orbits the phase "
                    "quotient is Z_p and Q = phi_right - phi_left mod p. For general "
                    "orbits Q lives in the quotient group; a scalar mod-p charge "
                    "requires an additional declared homomorphism."
                ),
                "Q_conserved_conditions": (
                    "Algebraic endpoint-compatibility theorem: for composable, "
                    "endpoint-compatible morphisms p:A->B, q:B->C in a common phase "
                    "group, Q(q o p)=Q(q)+Q(p) mod p; around a closed ring the sum "
                    "of all interface charges telescopes to 0 mod p. No microscopic "
                    "conservation law is implied."
                ),
            },
            "exhaustive_charge_algebra": algebra,
            "phase_groups_gauge_and_noncompatibility": phase_groups,
            "winding_lift_examples": winding_examples,
        },
        "domain_wall_and_interface_witnesses": {
            "rule110_ring1120": r110_witness,
            "rule184_alternating": r184_witness,
            "rule54_pure_shift_negative": r54_pure_negative,
            "rule110_single_bit_nucleation": nucleation,
            "phase_identification_ambiguity": phase_id,
            "phase_ambiguity_interface_witness": ambiguity,
            "three_domain_static_telescoping": three_domain,
        },
        "collision_table_comparison": table_comparison,
        "microscopic_searches": micro,
        "bridges_and_obstructions": bridges,
        "sausedo_solorio_access": analysis.sausedo_solorio_access_record(),
        "summary": {
            "phase_charge_theorem_algebra_checks": algebra["total_checks"],
            "phase_charge_theorem_algebra_failures": algebra["total_failures"],
            "rule110_ring1120_piecewise_exact_all_t": r110_witness[
                "piecewise_exact_all_t"
            ],
            "rule110_ring1120_charges_sum_mod_14": r110_witness["charges"][
                "sum_mod_p"
            ],
            "rule184_bridge_holds": bridges["rule184_bridge_proved"]["bridge_holds"],
            "rule110_table_count_nullity": table_comparison["datasets"]["rule110"][
                "count_system"
            ]["nullity"],
            "rule110_table_count_velocity_nullity": table_comparison["datasets"][
                "rule110"
            ]["count_velocity_system"]["nullity"],
            "rule110_mod14_module_equals_rational_basis_span": table_comparison[
                "rule110_mod14_charge_module"
            ]["mod14_solution_module_equals_reduced_rational_basis_span"],
            "rule54_mod4_solution_count": table_comparison[
                "rule54_mod4_charge_module"
            ]["solution_count"],
            "rule54_mod4_all_in_q_basis_span": table_comparison[
                "rule54_mod4_charge_module"
            ]["all_solutions_in_q_basis_span_mod4"],
            "microscopic_gf2_rule110_nullities": micro["gf2_linear_invariants"]["110"][
                "nullity_sequence"
            ],
            "microscopic_q_rule110_nontrivial_dims": micro[
                "q_coboundary_additive_charges"
            ]["110"]["nontrivial_dimensions"],
            "microscopic_gf2_rule54_nullities": micro["gf2_linear_invariants"]["54"][
                "nullity_sequence"
            ],
            "microscopic_q_rule54_nontrivial_dims": micro[
                "q_coboundary_additive_charges"
            ]["54"]["nontrivial_dimensions"],
            "sausedo_full_text_status": "abstract_only_full_text_paywalled_not_obtained",
        },
    }
    return results


def write_outputs(results: dict) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    RESULTS_PATH.write_text(text, encoding="utf-8")
    results_sha = core.sha256_file(RESULTS_PATH)
    source_files = [
        "experiments/round13_topo_charges/__init__.py",
        "experiments/round13_topo_charges/core.py",
        "experiments/round13_topo_charges/analysis.py",
        "experiments/round13_topo_charges/run_all.py",
        "experiments/round13_topo_charges/notes.md",
        "experiments/round13_topo_charges/claims.tsv",
        "tests/test_round13_topo_charges.py",
    ]
    source_sha = {}
    for rel in source_files:
        p = ROOT / rel
        if p.exists():
            source_sha[rel] = core.sha256_file(p)
    manifest = {
        "lane": LANE,
        "command": "python3 -m experiments.round13_topo_charges.run_all",
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": RESULTS_PATH.stat().st_size,
        "parameters": results["caps"],
        "source_sha256": source_sha,
    }
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def main() -> None:
    results = build_results()
    write_outputs(results)
    print(json.dumps(results["summary"], indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
