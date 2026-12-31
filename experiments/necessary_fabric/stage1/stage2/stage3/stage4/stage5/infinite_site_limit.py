"""Stage-5 infinite-site limit boundary beyond finite line nonuniformity."""
from __future__ import annotations
from typing import Any, Dict, List


def build_study() -> Dict[str, Any]:
    finite_rows = [
        {"n": n, "min_events_to_far_role": n - 1, "formula": True}
        for n in range(1, 15)
    ]
    return {
        "study": "infinite_site_limit_and_uniformity_assumptions",
        "finite_line_rows": finite_rows,
        "finite_formula": "For line W_n sites 0..n-1 with local event inc_forward: i->i+1 enabled when site i active, min events to activate site n-1 from site0 = n-1.",
        "infinite_limit": {
            "model": "W_infinity has sites Nat, initial active site0 only, local events prop_i: read site i, write site i+1 set1 if site i=1; each event one-site write.",
            "symbolic_properties": {
                "each_target_reachable": "For every k in Nat, word prop_0,...,prop_{k-1} of length k activates site k.",
                "no_single_finite_word_activates_all": "A word of length L can write at most L sites and cannot affect sites beyond L from source; all Nat sites are infinitely many, so no finite word activates all sites.",
                "no_uniform_finite_budget": "For every B choose target k=B+1; min events k>B.",
                "infinite_history_scope": "An infinite sequence of events/roles requires infinite history and limit organization notions; finite-word/resource theorems do not automatically extend.",
            },
        },
        "required_assumptions_for_infinite_site_claims": [
            "explicit finite site bound n or bounded-support target organization",
            "uniform finite budget/repair horizon bound across family",
            "or explicit compactness/finiteness assumptions plus limit topology/observation model",
            "no primitive global clock/metric introduced by any of these assumptions",
        ],
        "disposition": "Partial resolution/scoped: symbolic infinite-site limit shows per-target reachability without any finite uniform budget or finite word activating all sites; general infinite-site organization theory remains open and requires explicit uniformity/finiteness assumptions.",
        "scope": "Exact symbolic infinite-path model with finite-support one-site events; not a general infinite-network theory.",
    }
