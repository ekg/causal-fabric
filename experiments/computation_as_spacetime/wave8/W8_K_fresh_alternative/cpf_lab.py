#!/usr/bin/env python3
"""W8-K fresh-alternative lab: catalytic production fabrics (CPF).

Deterministic stdlib-only exact computations over finite set-theoretic
reaction fabrics:
  - closure operator behavior (knockout/supply saturation),
  - closed and self-producing organizations,
  - interactional closure (source reactions ignored),
  - exhaustion/absorption and saturation bounds,
  - fiber witnesses where behavior is identical but renewal or direct
    construction structure differs,
  - bounded exhaustive scans on 2 and 4 distinction types.

No third-party imports, no randomness, no floating point.
Writes results.json next to this script and prints a short summary.
"""
from __future__ import annotations

import json
import os
from collections import Counter, defaultdict
from itertools import combinations

# ---------------------------------------------------------------------------
# Core set-theoretic definitions (exact over finite sets of strings)
# ---------------------------------------------------------------------------


def all_subsets(types):
    """All subsets of types as frozensets, in canonical (size, sorted) order."""
    types = sorted(types)
    return [
        frozenset(s)
        for k in range(len(types) + 1)
        for s in combinations(types, k)
    ]


def closure(types, reactions, seed):
    """Least superset of seed closed under all reactions (monotone saturation).

    reactions is an iterable of (reactants_frozenset, products_frozenset).
    """
    cur = set(seed)
    while True:
        add = set()
        for reactants, products in reactions:
            if reactants <= cur and not products <= cur:
                add |= products
        if not add:
            return frozenset(cur)
        cur |= add


def interactive_closure(types, reactions, seed):
    """Closure under non-source reactions only (reactants nonempty).

    Source reactions (empty reactant set) are excluded.  This models
    production that must be driven by at least one existing distinction.
    """
    cur = set(seed)
    while True:
        add = set()
        for reactants, products in reactions:
            if reactants and reactants <= cur and not products <= cur:
                add |= products
        if not add:
            return frozenset(cur)
        cur |= add


def is_closed(types, reactions, subset):
    return closure(types, reactions, subset) == frozenset(subset)


def is_self_producing(reactions, subset):
    """Every distinction in subset has a non-source producer inside subset."""
    subset = frozenset(subset)
    for x in subset:
        if not any(
            reactants and reactants <= subset and x in products
            for reactants, products in reactions
        ):
            return False
    return True


def self_producing_sets(types, reactions):
    return [
        s for s in all_subsets(types) if s and is_self_producing(reactions, s)
    ]


def organizations(types, reactions):
    """Nonempty closed and self-producing sets."""
    return [
        s
        for s in all_subsets(types)
        if s and is_closed(types, reactions, s) and is_self_producing(reactions, s)
    ]


def behavior_table(types, reactions):
    """Full closure operator on all subsets (canonical immutable form)."""
    return tuple(
        (tuple(sorted(s)), tuple(sorted(closure(types, reactions, s))))
        for s in all_subsets(types)
    )


def interactive_behavior_table(types, reactions):
    return tuple(
        (tuple(sorted(s)), tuple(sorted(interactive_closure(types, reactions, s))))
        for s in all_subsets(types)
    )


def dependency_edges(reactions):
    return {
        (x, y)
        for reactants, products in reactions
        for x in reactants
        for y in products
    }


def is_acyclic(types, edges):
    """Kahn topological sort over the type dependency digraph."""
    nodes = set(types)
    indeg = {x: 0 for x in nodes}
    for x, y in edges:
        if x in nodes and y in nodes:
            indeg[y] += 1
    queue = sorted(x for x in nodes if indeg[x] == 0)
    seen = 0
    while queue:
        x = queue.pop()
        seen += 1
        for a, b in edges:
            if a == x and b in indeg:
                indeg[b] -= 1
                if indeg[b] == 0:
                    queue.append(b)
    return seen == len(nodes)


def is_interactionally_generative(types, reactions):
    """Exists self-producing seed whose interactive closure strictly expands."""
    for s in self_producing_sets(types, reactions):
        if interactive_closure(types, reactions, s) > s:
            return True
    return False


def closure_rounds(types, reactions, seed):
    """Number of parallel saturation rounds to reach closure."""
    cur = set(seed)
    rounds = 0
    while True:
        add = set()
        for reactants, products in reactions:
            if reactants <= cur and not products <= cur:
                add |= products
        if not add:
            return rounds
        cur |= add
        rounds += 1


def terminal_states(types, reactions, seed):
    """All saturated states reachable by arbitrary one-reaction-at-a-time firing."""
    start = frozenset(seed)
    seen = {start}
    stack = [start]
    terminals = set()
    while stack:
        cur = stack.pop()
        nxt = set()
        for reactants, products in reactions:
            if reactants <= cur and not products <= cur:
                nxt.add(cur | products)
        nxt = {s for s in nxt if s != cur}
        if not nxt:
            terminals.add(cur)
        for s in nxt:
            if s not in seen:
                seen.add(s)
                stack.append(s)
    return terminals


# ---------------------------------------------------------------------------
# Canonical case definitions
# ---------------------------------------------------------------------------


def R(pairs):
    return [(frozenset(a), frozenset(b)) for a, b in pairs]


CASES = {
    "F0_passive": {
        "types": ["a"],
        "reactions": R([(("a",), ())]),
    },
    "F1_active": {
        "types": ["a"],
        "reactions": R([(("a",), ("a",)), (("a",), ())]),
    },
    "Fsustain": {
        "types": ["a"],
        "reactions": R([(("a",), ("a",)), (("a",), ())]),
    },
    "Fexpand": {
        "types": ["a", "b"],
        "reactions": R([(("a",), ("a",)), (("a",), ("b",))]),
    },
    "acyclic_no_org": {
        "types": ["a", "b"],
        "reactions": R([(("a",), ("b",)), (("b",), ())]),
    },
    "cycle_but_no_org": {
        "types": ["a", "b"],
        "reactions": R([(("a", "b"), ("a",)), (("b",), ())]),
    },
    "source_masked_F1": {
        "types": ["a", "b"],
        "reactions": R([((), ("b",))]),
    },
    "source_masked_F2": {
        "types": ["a", "b"],
        "reactions": R([((), ("b",)), (("a",), ("b",))]),
    },
    "cycle3": {
        "types": ["a", "b", "c"],
        "reactions": R([(("a",), ("b",)), (("b",), ("c",)), (("c",), ("a",))]),
    },
    "complete3": {
        "types": ["a", "b", "c"],
        "reactions": R(
            [(("a",), ("b",)), (("a",), ("c",)), (("b",), ("a",)),
             (("b",), ("c",)), (("c",), ("a",)), (("c",), ("b",))]
        ),
    },
    "cycle4": {
        "types": ["a", "b", "c", "d"],
        "reactions": R(
            [(("a",), ("b",)), (("b",), ("c",)), (("c",), ("d",)), (("d",), ("a",))]
        ),
    },
    "two_cycles4": {
        "types": ["a", "b", "c", "d"],
        "reactions": R(
            [(("a",), ("b",)), (("b",), ("a",)), (("a",), ("c",)),
             (("c",), ("d",)), (("d",), ("a",))]
        ),
    },
}


def case_summary(name, spec):
    types = spec["types"]
    reactions = spec["reactions"]
    edges = dependency_edges(reactions)
    return {
        "types": sorted(types),
        "reactions": [
            {"reactants": sorted(a), "products": sorted(b)}
            for a, b in reactions
        ],
        "behavior_table": [
            {"seed": list(s), "closure": list(c)}
            for s, c in behavior_table(types, reactions)
        ],
        "interactive_behavior_table": [
            {"seed": list(s), "closure": list(c)}
            for s, c in interactive_behavior_table(types, reactions)
        ],
        "self_producing_sets": [sorted(s) for s in self_producing_sets(types, reactions)],
        "organizations": [sorted(s) for s in organizations(types, reactions)],
        "dependency_edges": sorted([list(e) for e in edges]),
        "dependency_acyclic": is_acyclic(types, edges),
        "interactionally_generative": is_interactionally_generative(types, reactions),
        "max_closure_rounds_all_seeds": max(
            closure_rounds(types, reactions, s) for s in all_subsets(types)
        ),
    }


# ---------------------------------------------------------------------------
# Bounded exhaustive n=2 scan (source-free reactions only)
# ---------------------------------------------------------------------------


def n2_scan():
    types = ["a", "b"]
    subsets = [s for s in all_subsets(types) if s]
    products = [frozenset()] + subsets
    all_reactions = [(a, b) for a in subsets for b in products]
    n_reactions = len(all_reactions)
    n_fabrics = 1 << n_reactions

    behavior_count = Counter()
    fibers = defaultdict(list)
    acyclic_with_org = 0
    cyclic_without_org = 0
    max_rounds = 0
    terminal_all_unique = True
    terminal_pairs_checked = 0
    seed_closure_not_org = 0

    for mask in range(n_fabrics):
        reactions = [
            all_reactions[i]
            for i in range(n_reactions)
            if (mask >> i) & 1
        ]
        table = behavior_table(types, reactions)
        orgs = tuple(tuple(sorted(o)) for o in organizations(types, reactions))
        behavior_count[table] += 1
        fibers[table].append(orgs)

        edges = dependency_edges(reactions)
        ac = is_acyclic(types, edges)
        if ac and orgs:
            acyclic_with_org += 1
        if (not ac) and (not orgs):
            cyclic_without_org += 1
        org_set = set(orgs)
        for seed in self_producing_sets(types, reactions):
            closed_seed = closure(types, reactions, seed)
            if tuple(sorted(closed_seed)) not in org_set:
                seed_closure_not_org += 1

        for seed in all_subsets(types):
            rounds = closure_rounds(types, reactions, seed)
            max_rounds = max(max_rounds, rounds)
            terminals = terminal_states(types, reactions, seed)
            terminal_pairs_checked += 1
            if terminals != {closure(types, reactions, seed)}:
                terminal_all_unique = False

    fibers_with_org_variation = 0
    for table, org_lists in fibers.items():
        if len(set(org_lists)) > 1:
            fibers_with_org_variation += 1

    return {
        "num_reactions_universe": n_reactions,
        "num_fabrics": n_fabrics,
        "num_distinct_behaviors": len(behavior_count),
        "max_fiber_size": max(behavior_count.values()),
        "fiber_size_histogram": dict(sorted(Counter(behavior_count.values()).items())),
        "fibers_with_organization_variation": fibers_with_org_variation,
        "acyclic_with_nonempty_organization": acyclic_with_org,
        "cyclic_without_nonempty_organization": cyclic_without_org,
        "max_saturation_rounds": max_rounds,
        "all_terminal_saturations_unique": terminal_all_unique,
        "terminal_fabric_seed_pairs_checked": terminal_pairs_checked,
        "self_producing_seed_closure_not_organization": seed_closure_not_org,
    }


# ---------------------------------------------------------------------------
# Bounded exhaustive x=4 minimal construction-basis scan
# ---------------------------------------------------------------------------


def minimal_basis_scan():
    """Minimal singleton->singleton reaction bases for behavior all-nonempty->X.

    Bounded exhaustive scan over all 2^12 reaction subsets on 4 types.
    """
    types = ["a", "b", "c", "d"]
    edges = [(x, y) for x in types for y in types if x != y]
    target = tuple(
        (tuple(sorted(s)), tuple(sorted(frozenset(types) if s else frozenset())))
        for s in all_subsets(types)
    )
    solutions = []
    for mask in range(1 << len(edges)):
        reactions = [
            (frozenset([x]), frozenset([y]))
            for i, (x, y) in enumerate(edges)
            if (mask >> i) & 1
        ]
        if behavior_table(types, reactions) == target:
            solutions.append((mask, reactions))
    minimal = []
    for mask, reactions in solutions:
        if not any(
            (m2 & mask) == m2 and m2 != mask for m2, _ in solutions
        ):
            minimal.append((mask, reactions))

    def edge_list(reactions):
        return sorted(
            (sorted(a)[0], sorted(b)[0]) for a, b in reactions
        )

    witness_cycle4 = R(
        [(("a",), ("b",)), (("b",), ("c",)), (("c",), ("d",)), (("d",), ("a",))]
    )
    witness_two_cycles4 = R(
        [(("a",), ("b",)), (("b",), ("a",)), (("a",), ("c",)),
         (("c",), ("d",)), (("d",), ("a",))]
    )

    def in_minimal(reactions):
        es = set(edge_list(reactions))
        for _, rr in minimal:
            if set(edge_list(rr)) == es:
                return True
        return False

    sizes = Counter(len(rr) for _, rr in minimal)
    return {
        "num_types": 4,
        "num_single_edge_reactions_universe": len(edges),
        "num_fabrics_scanned": 1 << len(edges),
        "behavior": "closure(S)=X for all nonempty S, closure(empty)=empty",
        "num_solutions": len(solutions),
        "num_inclusion_minimal_bases": len(minimal),
        "minimal_basis_size_counts": {str(k): v for k, v in sorted(sizes.items())},
        "witness_cycle4_edges": edge_list(witness_cycle4),
        "witness_cycle4_is_minimal_basis": in_minimal(witness_cycle4),
        "witness_two_cycles4_edges": edge_list(witness_two_cycles4),
        "witness_two_cycles4_is_minimal_basis": in_minimal(witness_two_cycles4),
        "witness_cycle4_table_matches_target": behavior_table(types, witness_cycle4) == target,
        "witness_two_cycles4_table_matches_target": behavior_table(types, witness_two_cycles4) == target,
        "witness_same_behavior": behavior_table(types, witness_cycle4)
        == behavior_table(types, witness_two_cycles4),
        "witness_same_organizations": [
            sorted(o) for o in organizations(types, witness_cycle4)
        ]
        == [sorted(o) for o in organizations(types, witness_two_cycles4)],
    }


# ---------------------------------------------------------------------------
# Spectator / source checks
# ---------------------------------------------------------------------------


def spectator_checks():
    base_types = ["a"]
    base_reactions = R([(("a",), ("a",)), (("a",), ())])  # Fsustain

    # Latent disjoint spectator: z -> z, no input, no cross reactions.
    latent_types = ["a", "z"]
    latent_reactions = base_reactions + R([(("z",), ("z",))])

    # Noise-source spectator: empty -> z, z -> z, no cross reactions.
    noise_types = ["a", "z"]
    noise_reactions = base_reactions + R([((), ("z",)), (("z",), ("z",))])

    def restrict_interactive(types, reactions):
        return tuple(
            (tuple(sorted(s)), tuple(sorted(interactive_closure(types, reactions, s))))
            for s in all_subsets(["a"])
        )

    base_inter = restrict_interactive(base_types, base_reactions)
    latent_inter = restrict_interactive(latent_types, latent_reactions)
    noise_inter = restrict_interactive(noise_types, noise_reactions)

    # Base expansion case plus spectators, to check generativity invariance.
    exp_types = ["a", "b"]
    exp_reactions = R([(("a",), ("a",)), (("a",), ("b",))])
    exp_latent_types = ["a", "b", "z"]
    exp_latent_reactions = exp_reactions + R([(("z",), ("z",))])

    # A spectator component that is itself interactionally generative:
    # this shows the separable-witness caveat of Theorem 4(3)-(5).
    gen_types = ["a", "z", "w"]
    gen_reactions = base_reactions + R([(("z",), ("z",)), (("z",), ("w",))])
    gen_interactive_z = interactive_closure(gen_types, gen_reactions, ["z"])

    return {
        "base_types": base_types,
        "base_reactions": [
            {"reactants": sorted(a), "products": sorted(b)}
            for a, b in base_reactions
        ],
        "base_organizations": [sorted(o) for o in organizations(base_types, base_reactions)],
        "base_interactionally_generative": is_interactionally_generative(
            base_types, base_reactions
        ),
        "latent_spectator_reactions": [
            {"reactants": sorted(a), "products": sorted(b)}
            for a, b in latent_reactions
        ],
        "latent_spectator_organizations": [
            sorted(o) for o in organizations(latent_types, latent_reactions)
        ],
        "latent_spectator_interactionally_generative": is_interactionally_generative(
            latent_types, latent_reactions
        ),
        "latent_interactive_behavior_on_old_types_equals_base": base_inter == latent_inter,
        "latent_full_behavior_on_old_subsets_equals_base": tuple(
            (tuple(sorted(s)), tuple(sorted(closure(latent_types, latent_reactions, s))))
            for s in all_subsets(["a"])
        )
        == tuple(
            (tuple(sorted(s)), tuple(sorted(closure(base_types, base_reactions, s))))
            for s in all_subsets(["a"])
        ),
        "noise_spectator_reactions": [
            {"reactants": sorted(a), "products": sorted(b)}
            for a, b in noise_reactions
        ],
        "noise_full_closure_empty": sorted(closure(noise_types, noise_reactions, [])),
        "noise_interactive_closure_empty": sorted(
            interactive_closure(noise_types, noise_reactions, [])
        ),
        "noise_full_closure_a": sorted(closure(noise_types, noise_reactions, ["a"])),
        "noise_organizations": [sorted(o) for o in organizations(noise_types, noise_reactions)],
        "noise_interactionally_generative": is_interactionally_generative(
            noise_types, noise_reactions
        ),
        "noise_interactive_behavior_on_old_types_equals_base": base_inter == noise_inter,
        "expand_interactionally_generative": is_interactionally_generative(
            exp_types, exp_reactions
        ),
        "expand_plus_latent_interactionally_generative": is_interactionally_generative(
            exp_latent_types, exp_latent_reactions
        ),
        "generative_spectator_whole_fabric_generative": is_interactionally_generative(
            gen_types, gen_reactions
        ),
        "generative_spectator_seed_z_self_producing": is_self_producing(
            gen_reactions, ["z"]
        ),
        "generative_spectator_interactive_closure_z": sorted(gen_interactive_z),
        "generative_spectator_organizations": [
            sorted(o) for o in organizations(gen_types, gen_reactions)
        ],
        "generative_spectator_x_relative_interactive_behavior_unchanged": tuple(
            (tuple(sorted(s)), tuple(sorted(interactive_closure(gen_types, gen_reactions, s))))
            for s in all_subsets(["a"])
        )
        == base_inter,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    result = {
        "framework": "catalytic production fabrics: set-theoretic closure/self-production",
        "cases": {
            name: case_summary(name, spec) for name, spec in sorted(CASES.items())
        },
        "n2_scan": n2_scan(),
        "x4_minimal_basis_scan": minimal_basis_scan(),
        "spectator_checks": spectator_checks(),
    }

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")

    print("W8-K CPF lab complete")
    print("cases:", len(result["cases"]))
    print("n2:", json.dumps(result["n2_scan"], sort_keys=True))
    print("x4:", json.dumps(result["x4_minimal_basis_scan"], sort_keys=True))
    print("spectator:", json.dumps(result["spectator_checks"], sort_keys=True))
    print("wrote", out_path)


if __name__ == "__main__":
    main()
