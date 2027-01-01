#!/usr/bin/env python3
"""Deterministic G4 certificate generator.

Writes data/g4_results.json with exact finite witnesses for causal realization
complexity, structural lower bounds, same-behavior realization comparisons, and
scalar-proxy refutations.  No randomness or wall clock is used.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_REPO = HERE.parents[3]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

from experiments.spontaneous_organization.round2.g_information_tensor import g4_core as g4  # noqa: E402


def fraction_record(f):
    return {"numerator": f.numerator, "denominator": f.denominator}


def main() -> int:
    relay = [g4.relay_family_record(k) for k in range(0, 5)]
    padding = g4.padding_record()
    relabel = g4.relabel_record()
    activation = g4.activation_records()
    dependency = g4.xor_records()
    locality, locality_equivalences = g4.locality_records()

    codes = {name: g4.code_record(name, C) for name, C in g4.CODE_WITNESSES.items()}

    # Explicit refutation records: each compares exact witnesses with the same
    # value of a declared scalar proxy but different declared capability vectors.
    def cap(name):
        r = codes[name]
        return {
            "size": r["size"],
            "min_distance": r["min_distance"],
            "erasure_tolerance": r["erasure_tolerance"],
            "survival_p_half": f"{r['survival_p_half']['numerator']}/{r['survival_p_half']['denominator']}",
            "known_capacity": r["known_single_site_capacity"],
            "unknown_capacity": r["unknown_single_site_overwrite_capacity"],
            "repair_general_r2": r["repair_events_general_r2"],
            "repair_linear_r2": r["repair_events_linear_r2"],
        }

    refutations = [
        {
            "id": "R1_repair_profile_same_but_capability_differs",
            "proxy": "general repair-event profile (r=2)",
            "proxy_value": [1, 1, 1, 1],
            "witnesses": ["R4_repetition", "A2", "B4"],
            "capability": {n: cap(n) for n in ["R4_repetition", "A2", "B4"]},
            "statement": (
                "Identical repair-event profiles all 1 do not determine persistence capability: "
                "R4 has tolerance 3, survival 15/16, unknown capacity 2; B4 has tolerance 1, "
                "survival 1/2, known capacity 4, unknown capacity 1; A2 has known capacity 2, "
                "tolerance 1, survival 3/4, unknown capacity 1."
            ),
        },
        {
            "id": "R2_repair_profile_ordering_reverses",
            "proxy": "general repair-event profile (r=2)",
            "proxy_value_1": [1, 1, 1, 1],
            "proxy_value_2": [2, 2, 2, 2],
            "witnesses": ["R4_repetition", "P4_even_parity"],
            "capability": {n: cap(n) for n in ["R4_repetition", "P4_even_parity"]},
            "statement": (
                "Lower repair cost (R4=1 vs P4=2) goes with higher erasure tolerance (3 vs 1), "
                "higher survival (15/16 vs 5/16), and higher unknown-overwrite capacity (2 vs 1), "
                "but lower known-damage capacity (2 vs 8). The ordering reverses across declared "
                "capability coordinates; no single scalar order survives."
            ),
        },
        {
            "id": "R3_support_size_same_capability_differs",
            "proxy": "support size |C| and alphabet sum",
            "proxy_value": {"size": 2, "n": 4, "alphabet_sum": 8},
            "witnesses": ["A2", "R4_repetition"],
            "capability": {n: cap(n) for n in ["A2", "R4_repetition"]},
            "statement": (
                "A2 and R4 both have 2 states on 4 binary sites (alphabet sum 8), the same "
                "known capacity 2 and the same repair profile [1,1,1,1], yet tolerance 1 vs 3, "
                "survival 3/4 vs 15/16, and unknown capacity 1 vs 2."
            ),
        },
        {
            "id": "R4_alphabet_sum_same_capability_differs",
            "proxy": "total alphabet sum sum_i |Q_i|",
            "proxy_value": 8,
            "witnesses": ["R4_repetition", "P4_even_parity", "A2", "B4", "C3"],
            "capability": {n: cap(n) for n in ["R4_repetition", "P4_even_parity", "A2", "B4", "C3"]},
            "statement": (
                "All five witnesses use four binary sites (alphabet sum 8) yet exhibit different "
                "repair complexity and capability profiles; a resource count cannot order capability."
            ),
        },
        {
            "id": "R5_tensor_ranks_same_repair_and_capability_differ",
            "proxy": "complete set of cut flattening ranks and minimal MPS bond profile",
            "proxy_value": {"all_cut_ranks": codes["R4_repetition"]["all_cut_ranks"],
                            "mps_bond_profile": codes["R4_repetition"]["mps_bond_profile"]},
            "witnesses": ["R4_repetition", "P4_even_parity"],
            "capability": {n: cap(n) for n in ["R4_repetition", "P4_even_parity"]},
            "statement": (
                "R4 and P4 have identical all-cut flattening ranks (every cut rank 2) and identical "
                "minimal MPS bond profile [2,2,2], but repair profiles [1,1,1,1] vs [2,2,2,2], "
                "tolerances 3 vs 1, survival 15/16 vs 5/16, known capacities 2 vs 8, unknown "
                "capacities 2 vs 1. Tensor rank geometry is blind to causal realization cost and "
                "to persistence capability."
            ),
        },
        {
            "id": "R6_rule_vocabulary_changes_repair_cost",
            "proxy": "support relation C and erasure behavior (same C, same n)",
            "witnesses": ["C3"],
            "capability": {n: cap(n) for n in ["C3", "B4"]},
            "statement": (
                "For C3 the general Boolean fan-in-2 repair profile is [1,1,1,1] while the "
                "GF(2)-linear pair-read profile is [2,2,2,2]: a constant-1 write is available "
                "in the general rule class but not in the linear class. For B4, whose coordinate 0 "
                "is constant 0, both classes give [1,1,1,1] because the linear class permits "
                "a site to be read twice (a^a=0). Causal realization cost is relative to the "
                "declared event/rule class, not determined by the support relation alone."
            ),
        },
        {
            "id": "R7_behavior_residual_index_raw_states_and_cost",
            "proxy": "residual index, raw reachable state count, minimum enabled one-step action cost",
            "witnesses": ["relay_family_k0_to_k4"],
            "statement": (
                "For all k=0..4 the direct and relay chain realize the same behavior for every finite "
                "word, with residual index 4 and minimum enabled one-step action cost 1. Direct raw "
                "reachable states = 4; relay raw reachable states = 6 (constant for k>=1). Yet the "
                "pulse realization cost is 1 vs k+1 (1,2,3,4,5). Neither residual index, raw state "
                "count, nor minimum one-step cost determines realization cost."
            ),
        },
        {
            "id": "R8_site_count_padding",
            "proxy": "number of sites n",
            "witnesses": ["direct_k_k0_to_k4"],
            "statement": (
                "direct_world(k) has k inert hidden sites and n=k+2, but pulse cost remains 1 and "
                "behavior is unchanged for all k=0..4; site count is not a causal realization cost."
            ),
        },
        {
            "id": "R9_topology_diameter_degree",
            "proxy": "interaction-graph diameter and degree sequence",
            "witnesses": ["path4", "star_leaf_leaf", "star_hub_leaf", "complete4", "path4_q2"],
            "statement": (
                "star_leaf_leaf and star_hub_leaf are isomorphic K_{1,3} graphs (diameter 2, max "
                "degree 3, degree sequence [3,1,1,1]) yet the copy realization cost is 2 vs 1 for "
                "the declared endpoint pairs. Path4 and complete4 realize the same copy behavior "
                "with costs 3 vs 1. Diameter/degree alone do not determine realization cost; the "
                "pairwise distance and read-radius bound do."
            ),
        },
        {
            "id": "R10_realization_cost_varies_at_fixed_behavior",
            "proxy": "pulse realization cost",
            "witnesses": ["relay_family_k0_to_k4"],
            "statement": (
                "The pulse realization cost takes five values 1..5 across worlds behaviorally "
                "equivalent on every finite word; realization cost is not a behavior-determined "
                "capability scalar. Any capability defined from observable traces is identical "
                "across these worlds."
            ),
        },
    ]

    out = {
        "program": "Round-2 G4 causal realization complexity",
        "definitions": {
            "event_model": (
                "Inherited Stage-1 finite deterministic local-event world: a state assigns "
                "values to finitely many sites; each event reads declared sites plus its write "
                "site and writes exactly one site; disabled events return None."
            ),
            "behavior": (
                "For a world W, initial state s0 and interface (read_sites, actions), B(W,s0) "
                "maps every finite action word to its observation trace (initial observation, "
                "post-action observations, terminal disabled marker)."
            ),
            "behavior_equivalence": (
                "Two worlds are equivalent on an interface iff all finite action words produce "
                "identical observation traces/enabledness; checked by exact finite product BFS."
            ),
            "residual_index": (
                "Number of equivalence classes of reachable interface states under all-finite-word "
                "behavioral equivalence (finite Myhill-Nerode / deterministic causal-state index)."
            ),
            "realization_cost": (
                "Number of primitive one-site-write events in the expansion of an interface action "
                "(protocol); a declared cost layer, not an external clock."
            ),
            "causal_realization_complexity": (
                "For a behavior B and declared realization class C (one-site-write, read/fan-in "
                "bound, rule vocabulary, optional interaction graph), the vector over interface "
                "actions a of min cost_W(a) over W in C realizing B. A scalar summary (e.g. max "
                "over actions) is class- and task-relative; it is not a function of behavior alone."
            ),
            "capability_profile": (
                "Declared finite operational coordinates from G1/G3: persistence capacity under "
                "known single-site damage cc(G_1), under unknown single-site overwrite cc(G_2), "
                "adversarial erasure tolerance d_min-1, and one-round i.i.d.-erasure survival at "
                "p=1/2. These are declared exact coordinates, not a complete scalar measure."
            ),
        },
        "relay_family": {
            "actions": list(g4.RELAY_ACTIONS),
            "read_sites": list(g4.RELAY_READ_SITES),
            "records": relay,
            "summary": {
                "pulse_cost_sequence": [r["relay_pulse_cost"] for r in relay],
                "direct_pulse_costs": [r["direct_pulse_cost"] for r in relay],
                "equivalent_all_k": all(r["equivalent_all_words"] for r in relay),
                "residual_index_constant": sorted({r["relay_residual_index"] for r in relay}),
                "direct_reachable_constant": sorted({r["direct_n_reachable"] for r in relay}),
                "relay_reachable_sequence": [r["relay_n_reachable"] for r in relay],
                "min_one_step_cost_sequence": [r["min_enabled_one_step_cost_relay"] for r in relay],
            },
        },
        "hidden_padding": padding,
        "relabel_invariance": relabel,
        "structural_lower_bounds": {
            "state_residual": {
                "theorem": (
                    "Any realization of a finite interface behavior B has at least n_B residual "
                    "states; n_B is attained by the canonical behavioral quotient."
                ),
                "witness": {
                    "behavior": "relay/direct pulse-reset-toggle on read_sites (0,1)",
                    "residual_index": 4,
                    "direct_raw_reachable": 4,
                    "relay_raw_reachable_k_ge_1": 6,
                    "pulse_cost_sequence": [1, 2, 3, 4, 5],
                    "note": (
                        "Raw states exceed the residual lower bound (padding/relay) and do not "
                        "determine event cost."
                    ),
                },
            },
            "one_site_write_activation": {
                "theorem": (
                    "If an action must change k observable sites from a stated initial value to "
                    "stated new values on every state in a behavior family, any realization by "
                    "one-site-write events uses at least k primitive events."
                ),
                "records": activation,
            },
            "dependency_fan_in": {
                "theorem": (
                    "For a Boolean behavior family on d>=2 input sites whose output depends "
                    "essentially on every input coordinate, any one-site-write realization whose "
                    "events each depend on at most r>=2 site values uses at least "
                    "ceil((d-1)/(r-1)) events. Proof: the contributing sub-DAG with t gates of "
                    "indegree <= r has L leaves bounded by 1+t(r-1) via t+L-1 <= E <= r t. "
                    "Tight by grouping r inputs at the first gate and r-1 fresh inputs thereafter."
                ),
                "formula": "ceil((d-1)/(r-1))",
                "records": dependency,
            },
            "locality_radius": {
                "theorem": (
                    "With a declared interaction graph G and events whose new value depends only "
                    "on sites within graph distance q of the write site, an observable output at "
                    "target depending essentially on source input at distance L requires at least "
                    "ceil(L/q) events. Proof: after t events every site's dependency support lies "
                    "in its radius q*t ball."
                ),
                "records": locality,
                "behavior_equivalences": locality_equivalences,
                "topology_boundary": {
                    "same_graph_different_endpoints": {
                        "graph": "star K_{1,3}",
                        "diameter": 2,
                        "max_degree": 3,
                        "hub_to_leaf_send_cost": 1,
                        "leaf_to_leaf_send_cost": 2,
                    },
                    "same_behavior_geometric_vs_low_diameter": {
                        "path4_send_cost": 3,
                        "star_leaf_leaf_send_cost": 2,
                        "complete4_send_cost": 1,
                        "read_sites": [0, 3],
                        "all_equivalent_on_interface": True,
                    },
                },
            },
        },
        "code_witnesses": codes,
        "proxy_refutations": refutations,
    }

    out_path = HERE / "data" / "g4_results.json"
    out_path.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(f"wrote {out_path} ({out_path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
