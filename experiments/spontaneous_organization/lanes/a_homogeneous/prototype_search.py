"""Exhaustive finite prototype search over the G36 homogeneous pair-rule family.

Search space (G36):
  * Q = {0,1}.
  * Swap-equivariant pair kernels where an equal input pair (00 or 11) has one
    of three structural actions: S = stay, F = flip both, X = split by a fair
    local coin (one of the two interchangeable sites becomes the other state);
    a mixed input pair (01) has one of four actions: stay, swap, copy0, copy1.
  * 3 x 3 x 4 = 36 rules; the deterministic subset (no X) has 16 rules.
  * Declared interaction sets: complete K_n (full S_n symmetry, no geometry) and
    ring C_n (vertex-transitive D_n symmetry, declared 1D specialization).
  * Symmetric pure initial state: all-0 (site-uniform; may break a state-swap
    symmetry of the law).  We also report all-1 symmetry partners where relevant.

No target pattern, target site set, root, or preassigned role is used anywhere.
Classification is a multi-entry profile, not a single success score.
"""

from __future__ import annotations

import json
import math
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Sequence

import networkx as nx
import numpy as np

import homogeneous_universe as hu

Q = (0, 1)
DATA = Path(__file__).parent / "data"


def reachable_from(P: np.ndarray, start: int) -> set:
    G = hu.positive_transition_graph(P)
    return set(nx.descendants(G, start)) | {start}


def model_profile(
    n: int, kind: str, K: hu.Kernel, name: str, compute_absorption: bool = True
) -> Dict:
    E = hu.make_edges(n, kind)
    P, states = hu.build_transition_matrix(n, E, Q, K)
    idx = {x: i for i, x in enumerate(states)}
    s0 = idx[(0,) * n]
    allrc = hu.recurrent_classes(P)
    reach = reachable_from(P, s0)
    rc = [C for C in allrc if C[0] in reach]
    static = bool(abs(P[s0, s0] - 1.0) < 1e-12)

    class_summaries = []
    for C in allrc:
        means = hu.recurrent_class_means(P, states, C, Q, E)
        frozen = hu.is_frozen_on_class(P, C)
        consensus = all(hu.state_diversity(states[i], Q) == 1 for i in C)
        orbit_sizes = None
        if kind == "cycle" and n <= 6:
            orbit_sizes = sorted(set(hu.orbit_size(states[i], "cycle", n, Q, K) for i in C))
        elif kind == "complete" and n <= 5:
            orbit_sizes = sorted(set(orbit_size_complete(states[i], n, Q, K) for i in C))
        class_summaries.append(
            {
                "size": len(C),
                "reachable_from_all0": C[0] in reach,
                "frozen": bool(frozen),
                "all_consensus": bool(consensus),
                "means": means,
                "orbit_sizes": orbit_sizes,
                "example_state": list(states[C[0]]),
            }
        )

    reachable_classes = [c for c in class_summaries if c["reachable_from_all0"]]
    probs = None
    if compute_absorption and not static:
        try:
            ps = hu.absorption_probabilities(P, s0, allrc)
            probs = [
                {"class_index": i, "probability": round(float(p), 12), "size": len(allrc[i])}
                for i, p in enumerate(ps)
                if abs(p) > 1e-12
            ]
        except np.linalg.LinAlgError:
            probs = None

    def clean(x: float) -> float:
        return round(float(x), 12)

    profile = {
        "rule": name,
        "n": n,
        "interaction": kind,
        "static_from_all0": static,
        "num_all_recurrent_classes": len(allrc),
        "num_reachable_classes": len(reachable_classes),
        "reachable_class_sizes": [c["size"] for c in reachable_classes],
        "reachable_frozen": [c["frozen"] for c in reachable_classes],
        "reachable_all_consensus": all(c["all_consensus"] for c in reachable_classes)
        if reachable_classes
        else None,
        "any_heterogeneous_recurrent": any(
            not c["all_consensus"] for c in reachable_classes
        ),
        "any_active_recurrent": any(not c["frozen"] for c in reachable_classes),
        "max_mean_spatial_order": max(
            (c["means"]["mean_spatial_order"] for c in reachable_classes), default=0.0
        ),
        "min_mean_spatial_order": min(
            (c["means"]["mean_spatial_order"] for c in reachable_classes), default=0.0
        ),
        "mean_composition_entropy_over_reachable": (
            sum(c["means"]["mean_composition_entropy"] for c in reachable_classes)
            / len(reachable_classes)
            if reachable_classes
            else 0.0
        ),
        "absorption_from_all0": probs,
        "classes": class_summaries,
        "law_group_size": hu.law_group_size(n, kind, Q, K),
        "state_symmetry_size": len(hu.state_relabel_symmetries(Q, K)),
        "deterministic": hu.is_deterministic(K),
    }
    for key in (
        "max_mean_spatial_order",
        "min_mean_spatial_order",
        "mean_composition_entropy_over_reachable",
    ):
        profile[key] = clean(profile[key])
    return profile


def orbit_size_complete(state, n, Q, K):
    """Orbit under S_n x G_Q for small n (<=5)."""
    import itertools

    orbit = set()
    for sigma in itertools.permutations(range(n)):
        for tau in hu.state_relabel_symmetries(Q, K):
            orbit.add(hu.apply_action(state, sigma, tau))
    return len(orbit)


def profile_tag(p: Dict) -> str:
    if p["static_from_all0"]:
        return "static_from_all0"
    if p["any_active_recurrent"]:
        if p["max_mean_spatial_order"] > 1e-9:
            return "active_spatial_order"
        if p["min_mean_spatial_order"] < -1e-9:
            return "active_spatial_clustering"
        if p["any_heterogeneous_recurrent"]:
            return "active_heterogeneous_no_spatial_order"
        return "active_homogeneous"
    # frozen
    if p["any_heterogeneous_recurrent"]:
        if p["max_mean_spatial_order"] > 1e-9:
            return "frozen_spatial_order"
        return "frozen_heterogeneous_no_spatial_order"
    return "frozen_homogeneous"


def run_search(ns=(4, 5, 6), write=True):
    rules = hu.structural_rules()
    results = []
    for name, K in rules:
        for n in ns:
            for kind in ("cycle", "complete"):
                p = model_profile(n, kind, K, name, compute_absorption=(n <= 6))
                p["profile_tag"] = profile_tag(p)
                results.append(p)

    tags = {}
    for p in results:
        key = f"{p['interaction']}|{p['profile_tag']}"
        tags[key] = tags.get(key, 0) + 1

    summary = {
        "family": "G36",
        "num_rules": len(rules),
        "num_deterministic_rules": sum(hu.is_deterministic(K) for _, K in rules),
        "ns": list(ns),
        "interactions": ["cycle", "complete"],
        "profile_counts": tags,
        "rules_with_state_swap_symmetry": [
            name for name, K in rules if len(hu.state_relabel_symmetries(Q, K)) == 2
        ],
        "static_rules_from_all0": sorted(
            set(
                p["rule"]
                for p in results
                if p["interaction"] == "cycle" and p["static_from_all0"]
            )
        ),
        "cycle_nontrivial_rules": sorted(
            set(
                p["rule"]
                for p in results
                if p["interaction"] == "cycle"
                and not p["static_from_all0"]
            )
        ),
        "results": results,
    }
    if write:
        DATA.mkdir(parents=True, exist_ok=True)
        (DATA / "search_results.json").write_text(json.dumps(summary, indent=2))
    return summary


def scaling_selected(ns=range(4, 11)):
    """Exact recurrent-class scaling for selected representative G36 rules."""
    rules = dict(hu.structural_rules())
    selected = ["SS-stay", "SS-swap", "FF-stay", "XX-stay", "XS-stay", "FS-stay", "XX-copy1"]
    out = []
    for name in selected:
        K = rules[name]
        for n in ns:
            for kind in ("cycle", "complete"):
                # complete graph state count 2^n; restrict exact full-state
                # analysis to n<=8; cycle up to 10.
                if kind == "complete" and n > 8:
                    continue
                E = hu.make_edges(n, kind)
                P, states = hu.build_transition_matrix(n, E, Q, K)
                s0 = states.index((0,) * n)
                allrc = hu.recurrent_classes(P)
                reach = reachable_from(P, s0)
                rc = [C for C in allrc if C[0] in reach]
                means = [hu.recurrent_class_means(P, states, C, Q, E) for C in rc]
                entry = {
                    "rule": name,
                    "n": n,
                    "interaction": kind,
                    "static_from_all0": bool(abs(P[s0, s0] - 1.0) < 1e-12),
                    "reachable_classes": len(rc),
                    "class_sizes": [len(C) for C in rc],
                    "all_frozen": all(hu.is_frozen_on_class(P, C) for C in rc),
                    "mean_spatial_order": round(
                        sum(m["mean_spatial_order"] for m in means) / len(means), 12
                    )
                    if means
                    else 0.0,
                    "mean_composition_entropy": round(
                        sum(m["mean_composition_entropy"] for m in means) / len(means), 12
                    )
                    if means
                    else 0.0,
                }
                if not entry["static_from_all0"]:
                    ps = hu.absorption_probabilities(P, s0, allrc)
                    entry["absorption_into_reachable"] = [
                        {
                            "size": len(allrc[i]),
                            "probability": round(float(p), 12),
                        }
                        for i, p in enumerate(ps)
                        if abs(p) > 1e-12
                    ]
                out.append(entry)
    return out


if __name__ == "__main__":
    summary = run_search()
    print("G36 rules:", summary["num_rules"], "deterministic:", summary["num_deterministic_rules"])
    print("Profile counts:", json.dumps(summary["profile_counts"], indent=2))
    print("State-swap-symmetric rules:", summary["rules_with_state_swap_symmetry"])
    print("Static from all-0 on cycle:", summary["static_rules_from_all0"])
    scaling = scaling_selected()
    (DATA / "scaling_results.json").write_text(json.dumps(scaling, indent=2))
    print("Scaling rows:", len(scaling))
    print("Wrote", DATA / "search_results.json", "and scaling_results.json")
