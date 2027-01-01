"""B1 world definitions, canonical states and matched-cost parameter sets.

All worlds share: n=4 sites, binary site state, 6 link registers (same memory),
the same local event alphabet and cost vector.  They differ only in:
  * allowed link pairs (fixed topology T vs all pairs),
  * target predicate (functional O_common vs strict fixed-intact),
  * optional matched cap on simultaneous active links.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

import b1_core as core
from b1_core import World, Costs, bits_of, org_state_for_links


def worlds() -> Dict[str, World]:
    """Primary suite plus non-rootless and disconnected controls."""
    T_ring = core.ring_links()
    T_star0 = core.star_links(0)
    T_path = core.path_links()
    T_match = core.matching_links()
    T_all = core.complete_links()

    out: Dict[str, World] = {
        # Rootless adaptive world: all six pairs formable, S4-equivariant rules,
        # no initial structure and no privileged site.  Target is functional
        # 2-hop organization O_common.
        "A": World("A", T_all, fixed_links=None, target="common",
                   adaptive=True),
        # Rootless fixed ring C4 (vertex-transitive, D4 automorphisms); only
        # ring pairs formable; O_common forces all four ring links active.
        "F_C4": World("F_C4", T_ring, fixed_links=T_ring, target="common"),
        # Rootless fixed complete K4 under strict fixed-intact predicate: all
        # six declared links must remain active.
        "F_K4_strict": World("F_K4_strict", T_all, fixed_links=T_all,
                             target="fixed_intact"),
        # Event-system control identical to A under O_common (all six pairs
        # formable, functional target).  Included to make explicit that full
        # fixed potentiality is not a different event system from A.
        "F_K4_common": World("F_K4_common", T_all, fixed_links=None,
                             target="common", adaptive=False),
        # Non-rootless fixed controls (privileged hub / boundary sites).
        "F_star0": World("F_star0", T_star0, fixed_links=T_star0,
                         target="common"),
        "F_path0": World("F_path0", T_path, fixed_links=T_path,
                         target="common"),
        # Rootless fixed matching 2K2: vertex-transitive but disconnected, so
        # O_common is unreachable (negative control).
        "F_2K2": World("F_2K2", T_match, fixed_links=T_match,
                       target="common"),
    }
    return out


def cap_worlds(cap: int = 3) -> Dict[str, World]:
    """Matched active-link cap variants.  Memory remains 6 registers in all."""
    base = worlds()
    out: Dict[str, World] = {}
    for name in ("A", "F_C4", "F_K4_strict", "F_K4_common", "F_star0", "F_path0", "F_2K2"):
        w = base[name]
        out[name + f"_cap{cap}"] = World(name + f"_cap{cap}", w.allowed_links,
                                        fixed_links=w.fixed_links, target=w.target,
                                        max_active_links=cap, adaptive=w.adaptive)
    return out


# Cost vectors (nucleate, form, propagate, damage, break_link).
# Positive integers; identical in fixed and adaptive worlds.
COST_VECTORS: Dict[str, Costs] = {
    "high_nucleation": (10, 1, 1, 5, 1),
    "high_formation": (1, 10, 1, 5, 1),
    "high_communication": (10, 1, 10, 5, 1),
    "balanced": (2, 3, 5, 2, 2),
}

# Declared stochastic rate scenarios: rates per enabled event kind
# (nucleate, form, propagate, damage, break_link).  Rates are proportional to
# 1/cost for the named cost vector; scaled to small integers.
RATE_SCENARIOS: Dict[str, Dict[str, object]] = {
    "high_nucleation": {
        "costs": (10, 1, 1, 5, 1),
        "rates": (1, 10, 10, 2, 10),   # = 10 / costs
    },
    "high_formation": {
        "costs": (1, 10, 1, 5, 1),
        "rates": (10, 1, 10, 2, 10),
    },
    "high_communication": {
        "costs": (10, 1, 10, 5, 1),
        "rates": (1, 10, 1, 2, 10),
    },
    "balanced": {
        "costs": (2, 3, 5, 2, 2),
        "rates": (15, 10, 6, 15, 15),  # proportional to 1/cost, scaled by 30
    },
}


def canonical_states() -> Dict[str, Dict[str, int]]:
    """Canonical organization states used for repair and lifetime comparisons.

    All worlds start from the same all-vacant, all-links-off rootless state
    state_id(0,0) for accessibility.  For repair/lifetime we use both fixed
    canonical states and the adaptive topology ladder.
    """
    w = worlds()
    out: Dict[str, Dict[str, int]] = {}

    # Fixed worlds: their declared topology fully active on all 4 sites.
    for name in ("F_C4", "F_K4_strict", "F_star0", "F_path0", "F_2K2"):
        out[name] = {"canonical": core.canonical_fixed_state(w[name])}

    # Adaptive world: minimal O_common star plus denser O_common topologies.
    out["A"] = {}
    for label, links in core.canonical_adaptive_topologies().items():
        out["A"][label] = org_state_for_links(links)
    return out


def matched_budget_statement() -> Dict[str, object]:
    """Machine-readable statement of the matched budgets used across worlds."""
    return {
        "sites": core.N,
        "site_alphabet": 2,
        "link_registers_memory": core.N_PAIRS,  # 6 for every world
        "link_alphabet": 2,
        "event_word_one_site_write": True,
        "formation_cost_symbol": "c_f",
        "maintenance_cost_symbol": "c_m (= c_f for local-event runs; kept symbolic in round-cost identity)",
        "communication_cost_symbol": "c_c",
        "nucleation_cost_symbol": "c_n",
        "cost_vectors": {k: list(v) for k, v in COST_VECTORS.items()},
        "rate_scenarios": RATE_SCENARIOS,
        "initial_state": "all sites vacant, all link registers off",
        "no_privileged_site_definition": "fixed allowed-link topologies are rootless iff vertex-transitive; adaptive rules are S4-equivariant and initial state is S4-invariant",
    }
