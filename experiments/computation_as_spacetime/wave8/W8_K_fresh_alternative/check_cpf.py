#!/usr/bin/env python3
"""Independent checker for the W8-K CPF lab.

Does not import cpf_lab.py.  Re-implements all semantics with different
algorithms where practical:
  - closure by intersecting all closed supersets (brute force),
  - interactive closure by the same brute-force definition,
  - acyclicity by DFS colouring,
  - x=4 minimal-basis scan by strongly-connected reachability,
  - full n=2 scan and asynchronous terminal-state check independently.

Reads results.json and verifies the recorded claims by recomputation.
Exits 0 iff every check passes.
"""
from __future__ import annotations

import json
import os
import sys
from itertools import combinations
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))


def all_subsets(types):
    types = sorted(types)
    return [
        frozenset(s)
        for k in range(len(types) + 1)
        for s in combinations(types, k)
    ]


def brute_closure(types, reactions, seed):
    """Intersection of every closed superset of seed."""
    seed = frozenset(seed)
    closed_supersets = []
    for t in all_subsets(types):
        if not seed <= t:
            continue
        ok = True
        for a, b in reactions:
            if a <= t and not b <= t:
                ok = False
                break
        if ok:
            closed_supersets.append(t)
    assert closed_supersets
    out = set(types)
    for t in closed_supersets:
        out &= t
    return frozenset(out)


def brute_interactive_closure(types, reactions, seed):
    seed = frozenset(seed)
    closed_supersets = []
    for t in all_subsets(types):
        if not seed <= t:
            continue
        ok = True
        for a, b in reactions:
            if a and a <= t and not b <= t:
                ok = False
                break
        if ok:
            closed_supersets.append(t)
    assert closed_supersets
    out = set(types)
    for t in closed_supersets:
        out &= t
    return frozenset(out)


def brute_self_producing(reactions, subset):
    subset = frozenset(subset)
    for x in subset:
        found = False
        for a, b in reactions:
            if a and a <= subset and x in b:
                found = True
                break
        if not found:
            return False
    return True


def brute_orgs(types, reactions):
    return [
        s for s in all_subsets(types)
        if s and brute_closure(types, reactions, s) == s
        and brute_self_producing(reactions, s)
    ]


def brute_sp_sets(types, reactions):
    return [s for s in all_subsets(types) if s and brute_self_producing(reactions, s)]


def brute_table(types, reactions, interactive=False):
    f = brute_interactive_closure if interactive else brute_closure
    return tuple(
        (tuple(sorted(s)), tuple(sorted(f(types, reactions, s))))
        for s in all_subsets(types)
    )


def brute_generative(types, reactions):
    for s in brute_sp_sets(types, reactions):
        if brute_interactive_closure(types, reactions, s) > s:
            return True
    return False


def dep_edges(reactions):
    return {(x, y) for a, b in reactions for x in a for y in b}


def acyclic_dfs(types, edges):
    color = {x: 0 for x in types}  # 0 white, 1 grey, 2 black

    def visit(u):
        color[u] = 1
        for a, b in edges:
            if a == u and b in color:
                if color[b] == 1:
                    return False
                if color[b] == 0 and not visit(b):
                    return False
        color[u] = 2
        return True

    return all(color[u] != 0 or visit(u) for u in sorted(types))


def parse_reactions(obj):
    return [
        (frozenset(r["reactants"]), frozenset(r["products"]))
        for r in obj
    ]


def terminal_states(types, reactions, seed):
    start = frozenset(seed)
    seen = {start}
    stack = [start]
    terminals = set()
    while stack:
        cur = stack.pop()
        nxts = set()
        for a, b in reactions:
            if a <= cur and not b <= cur:
                nxts.add(cur | b)
        if not nxts:
            terminals.add(cur)
        for t in nxts:
            if t not in seen:
                seen.add(t)
                stack.append(t)
    return terminals


def rounds_to_closure(types, reactions, seed):
    cur = set(seed)
    r = 0
    while True:
        add = set()
        for a, b in reactions:
            if a <= cur and not b <= cur:
                add |= b
        if not add:
            return r
        cur |= add
        r += 1


def main():
    with open(os.path.join(HERE, "results.json"), encoding="utf-8") as f:
        res = json.load(f)

    failures = []
    checks = 0

    def check(cond, msg):
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(msg)

    # 1. Recompute every named case from its stored definition.
    cases = {}
    for name, spec in sorted(res["cases"].items()):
        types = spec["types"]
        reactions = parse_reactions(spec["reactions"])
        cases[name] = (types, reactions)
        recomputed_table = [
            {"seed": list(s), "closure": list(c)}
            for s, c in brute_table(types, reactions)
        ]
        check(recomputed_table == spec["behavior_table"], f"{name}: behavior table")
        recomputed_itable = [
            {"seed": list(s), "closure": list(c)}
            for s, c in brute_table(types, reactions, interactive=True)
        ]
        check(
            recomputed_itable == spec["interactive_behavior_table"],
            f"{name}: interactive behavior table",
        )
        recomputed_orgs = [sorted(o) for o in brute_orgs(types, reactions)]
        check(recomputed_orgs == spec["organizations"], f"{name}: organizations")
        recomputed_sp = [sorted(o) for o in brute_sp_sets(types, reactions)]
        check(recomputed_sp == spec["self_producing_sets"], f"{name}: self-producing sets")
        check(
            brute_generative(types, reactions) == spec["interactionally_generative"],
            f"{name}: interactional generativity",
        )
        edges = dep_edges(reactions)
        check(
            acyclic_dfs(types, edges) == spec["dependency_acyclic"],
            f"{name}: acyclicity",
        )
        check(
            sorted([list(e) for e in edges]) == spec["dependency_edges"],
            f"{name}: dependency edges",
        )
        maxr = max(rounds_to_closure(types, reactions, s) for s in all_subsets(types))
        check(
            maxr == spec["max_closure_rounds_all_seeds"] and maxr <= len(types),
            f"{name}: saturation rounds bound",
        )

    # 2. Exact theorem/counterexample assertions.
    t0, r0 = cases["F0_passive"]
    t1, r1 = cases["F1_active"]
    check(brute_table(t0, r0) == brute_table(t1, r1), "R1: same closure behavior")
    check(brute_orgs(t0, r0) == [] and brute_orgs(t1, r1) == [frozenset("a")],
          "R1: organization differs")
    ts, rs = cases["Fsustain"]
    check(brute_orgs(ts, rs) == [frozenset("a")] and not brute_generative(ts, rs),
          "taxonomy: sustained but not generative")
    te, re = cases["Fexpand"]
    check(brute_generative(te, re), "taxonomy: expansion generative")
    check([sorted(o) for o in brute_orgs(te, re)] == [["a", "b"]],
          "taxonomy: Fexpand organization")
    ta, ra = cases["acyclic_no_org"]
    check(acyclic_dfs(ta, dep_edges(ra)) and brute_orgs(ta, ra) == [],
          "R2 witness acyclic no organization")
    sm1, smr1 = cases["source_masked_F1"]
    sm2, smr2 = cases["source_masked_F2"]
    check(brute_table(sm1, smr1) == brute_table(sm2, smr2),
          "source masking: same full closure behavior")
    check(brute_table(sm1, smr1, interactive=True)
          != brute_table(sm2, smr2, interactive=True),
          "source masking: different interactive closure")
    check(brute_orgs(sm1, smr1) == [] and brute_orgs(sm2, smr2) == [],
          "source masking: no nonempty organizations in either")
    tc, rc = cases["cycle_but_no_org"]
    check((not acyclic_dfs(tc, dep_edges(rc))) and brute_orgs(tc, rc) == [],
          "R2 sharpness: cycle without organization")
    t3, r3 = cases["cycle3"]
    tc3, rc3 = cases["complete3"]
    check(brute_table(t3, r3) == brute_table(tc3, rc3),
          "R4 n=3 pair same behavior")
    check([sorted(o) for o in brute_orgs(t3, r3)]
          == [sorted(o) for o in brute_orgs(tc3, rc3)],
          "R4 n=3 pair same organizations")
    check(len(r3) == 3 and len(rc3) == 6,
          "R4 n=3 direct reaction sets differ in size")
    t4, r4 = cases["cycle4"]
    t24, r24 = cases["two_cycles4"]
    check(brute_table(t4, r4) == brute_table(t24, r24),
          "R4 n=4 witnesses same behavior")
    check([sorted(o) for o in brute_orgs(t4, r4)]
          == [sorted(o) for o in brute_orgs(t24, r24)],
          "R4 n=4 witnesses same organizations")
    check(len(r4) == 4 and len(r24) == 5,
          "R4 n=4 witnesses different base sizes")

    # 3. n=2 exhaustive scan, independent recomputation.
    types2 = ["a", "b"]
    subsets2 = [s for s in all_subsets(types2) if s]
    products2 = [frozenset()] + subsets2
    universe2 = [(a, b) for a in subsets2 for b in products2]
    check(len(universe2) == res["n2_scan"]["num_reactions_universe"], "n2 universe size")
    behaviors = Counter()
    fibers = defaultdict(list)
    acyclic_org = 0
    cyclic_no_org = 0
    max_rounds = 0
    term_ok = True
    term_pairs = 0
    seed_closure_not_org = 0
    for mask in range(1 << len(universe2)):
        reactions = [universe2[i] for i in range(len(universe2)) if (mask >> i) & 1]
        table = brute_table(types2, reactions)
        orgs = tuple(tuple(sorted(o)) for o in brute_orgs(types2, reactions))
        behaviors[table] += 1
        fibers[table].append(orgs)
        ac = acyclic_dfs(types2, dep_edges(reactions))
        if ac and orgs:
            acyclic_org += 1
        if (not ac) and (not orgs):
            cyclic_no_org += 1
        org_set = set(orgs)
        for seed in brute_sp_sets(types2, reactions):
            cs = tuple(sorted(brute_closure(types2, reactions, seed)))
            if cs not in org_set:
                seed_closure_not_org += 1
        for seed in all_subsets(types2):
            max_rounds = max(max_rounds, rounds_to_closure(types2, reactions, seed))
            term_pairs += 1
            if terminal_states(types2, reactions, seed) != {brute_closure(types2, reactions, seed)}:
                term_ok = False
    var = sum(1 for lst in fibers.values() if len(set(lst)) > 1)
    n2 = res["n2_scan"]
    check(len(behaviors) == n2["num_distinct_behaviors"], "n2 distinct behaviors")
    check(max(behaviors.values()) == n2["max_fiber_size"], "n2 max fiber")
    check(var == n2["fibers_with_organization_variation"], "n2 fiber variation")
    check(acyclic_org == n2["acyclic_with_nonempty_organization"] == 0,
          "n2 acyclic implies no organization (necessity)")
    check(cyclic_no_org == n2["cyclic_without_nonempty_organization"],
          "n2 cyclic not sufficient count")
    check(max_rounds == n2["max_saturation_rounds"] and max_rounds <= 2,
          "n2 saturation bound")
    check(term_ok is True and n2["all_terminal_saturations_unique"] is True,
          "n2 asynchronous confluence")
    check(term_pairs == n2["terminal_fabric_seed_pairs_checked"], "n2 terminal pairs count")
    check(
        seed_closure_not_org == n2["self_producing_seed_closure_not_organization"] == 0,
        "n2 self-producing seed closures are organizations",
    )

    # 4. x=4 minimal-basis scan by reachability in singleton-edge digraphs.
    x4 = ["a", "b", "c", "d"]
    edges4 = [(x, y) for x in x4 for y in x4 if x != y]

    def reach_set(edge_set, start):
        seen = {start}
        stack = [start]
        while stack:
            u = stack.pop()
            for a, b in edge_set:
                if a == u and b not in seen:
                    seen.add(b)
                    stack.append(b)
        return seen

    def strongly_connected(edge_set):
        return all(reach_set(edge_set, x) == set(x4) for x in x4)

    def behavior_ok(edge_set):
        # All nonempty subsets saturate to X iff strongly connected spanning.
        return strongly_connected(edge_set)

    solutions = []
    for mask in range(1 << len(edges4)):
        es = frozenset(edges4[i] for i in range(len(edges4)) if (mask >> i) & 1)
        if behavior_ok(es):
            solutions.append(es)
    minimal = [
        es for es in solutions
        if not any(other < es for other in solutions)
    ]
    sizes = Counter(len(es) for es in minimal)
    x4res = res["x4_minimal_basis_scan"]
    check(len(solutions) == x4res["num_solutions"], "x4 solution count")
    check(len(minimal) == x4res["num_inclusion_minimal_bases"], "x4 minimal count")
    check(
        {str(k): v for k, v in sorted(sizes.items())} == x4res["minimal_basis_size_counts"],
        "x4 minimal size counts",
    )
    w4 = frozenset(tuple(e) for e in x4res["witness_cycle4_edges"])
    w24 = frozenset(tuple(e) for e in x4res["witness_two_cycles4_edges"])
    check(w4 in minimal and w24 in minimal, "x4 witnesses are minimal bases")
    check(behavior_ok(w4) and behavior_ok(w24), "x4 witnesses same all->X behavior")
    check(len(w4) == 4 and len(w24) == 5, "x4 witness base sizes 4 vs 5")
    check(
        brute_orgs(x4, [(frozenset([a]), frozenset([b])) for a, b in w4])
        == brute_orgs(x4, [(frozenset([a]), frozenset([b])) for a, b in w24]),
        "x4 witnesses same organizations",
    )

    # 5. Spectator checks recomputed.
    sp = res["spectator_checks"]
    base_types = sp["base_types"]
    base_r = parse_reactions(sp["base_reactions"])
    latent_r = parse_reactions(sp["latent_spectator_reactions"])
    noise_r = parse_reactions(sp["noise_spectator_reactions"])
    lat_types = ["a", "z"]
    noise_types = ["a", "z"]
    check(not brute_generative(base_types, base_r), "spectator: base nongenerative")
    check(
        brute_table(["a"], base_r, interactive=True)
        == brute_table(["a"], latent_r, interactive=True)
        == brute_table(["a"], noise_r, interactive=True),
        "spectator: interactive behavior on old types invariant",
    )
    check(
        brute_table(["a"], base_r) == brute_table(["a"], latent_r),
        "spectator: latent full behavior on old types invariant",
    )
    check(
        sorted(brute_closure(noise_types, noise_r, [])) == ["z"]
        and brute_interactive_closure(noise_types, noise_r, []) == frozenset(),
        "spectator: noise source creates from nothing but not interactively",
    )
    check(
        sorted(brute_closure(noise_types, noise_r, ["a"])) == ["a", "z"],
        "spectator: noise full closure of {a} includes z",
    )
    check(
        not brute_generative(lat_types, latent_r)
        and not brute_generative(noise_types, noise_r),
        "spectator: cannot manufacture interactional generativity",
    )
    check(brute_generative(["a", "b"], parse_reactions(res["cases"]["Fexpand"]["reactions"])),
          "generativity witness nonvacuous")
    check(
        brute_generative(["a", "b", "z"], parse_reactions(res["cases"]["Fexpand"]["reactions"])
                         + [ (frozenset(["z"]), frozenset(["z"])) ]),
        "spectator: generativity witness survives latent spectator",
    )
    # Separable generative spectator component: global predicate true, but
    # X-relative behavior unchanged.
    gen_r = base_r + [
        (frozenset(["z"]), frozenset(["z"])),
        (frozenset(["z"]), frozenset(["w"])),
    ]
    check(brute_generative(["a", "z", "w"], gen_r),
          "spectator: generative spectator yields separable global witness")
    check(brute_self_producing(gen_r, ["z"])
          and sorted(brute_interactive_closure(["a", "z", "w"], gen_r, ["z"])) == ["w", "z"],
          "spectator: Z-supported witness z->{z,w} is separable")
    check(
        brute_table(["a"], base_r, interactive=True)
        == tuple(
            (tuple(sorted(s)), tuple(sorted(brute_interactive_closure(["a", "z", "w"], gen_r, s))))
            for s in all_subsets(["a"])
        ),
        "spectator: X-relative behavior unchanged by generative spectator",
    )

    if failures:
        print(f"FAILED: {len(failures)} failed checks (of {checks})")
        for m in failures:
            print(" -", m)
        sys.exit(1)
    print(f"ALL CHECKS PASSED ({checks} independent checks)")
    print("n2 recomputed:", {
        "distinct_behaviors": len(behaviors),
        "max_fiber": max(behaviors.values()),
        "fiber_variation": var,
        "acyclic_with_org": acyclic_org,
        "cyclic_without_org": cyclic_no_org,
        "max_rounds": max_rounds,
        "terminal_pairs_checked": term_pairs,
        "all_terminal_saturations_unique": term_ok,
    })
    print("x4 recomputed:", {
        "solutions": len(solutions),
        "minimal_bases": len(minimal),
        "size_counts": dict(sorted(sizes.items())),
    })


if __name__ == "__main__":
    main()
