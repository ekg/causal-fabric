#!/usr/bin/env python3
"""W11-J cross-disciplinary finite checks (stdlib only, deterministic).

Three independent finite checks used as corroboration in
notes/computation_as_spacetime/wave11/W11-J_cross-disciplinary_transfer.md:

1. Conway B3/S23 glider: exact period-4 diagonal translation, and failure of
   repair after a single-cell deletion (a five-cell particle persists by
   periodic motion; it is not a self-repairing organization).
2. Dijkstra's K-state token ring (1974) on N+1 machines under a central
   daemon: exhaustive finite-window check of self-stabilization for N<=4,
   K<=5, using exactly one enabled privilege as the legitimate-state test.
3. Dittrich-Speroni di Fenizio's four-species Example 2 algebraic chemistry:
   exact enumeration of closed/self-maintaining organizations, and the ODE
   fixed points, witnessing that every fixed point is an organization but an
   organization need not possess a fixed point.

No randomness, wall clock, external packages, or network access. Results are
written to results.json next to this file. These are finite checks, not
general proofs or biological/physical claims.
"""

from fractions import Fraction
from itertools import product
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
# 1. Conway Game of Life (B3/S23) glider
# ---------------------------------------------------------------------------
def life_step(cells):
    """cells: frozenset of (r,c). Returns next generation."""
    from collections import Counter

    counts = Counter()
    for (r, c) in cells:
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                counts[(r + dr, c + dc)] += 1
    return frozenset(
        p for p, n in counts.items() if n == 3 or (n == 2 and p in cells)
    )


def check_life():
    glider = frozenset({(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)})
    gens = [glider]
    g = glider
    for _ in range(4):
        g = life_step(g)
        gens.append(g)
    shifted = frozenset((r + 1, c + 1) for (r, c) in glider)
    period4_translation = (gens[4] == shifted) and all(
        len(x) == 5 for x in gens
    )
    # Single-cell deletion: remove the centre cell of the bottom row.
    damaged = glider - {(2, 1)}
    dgens = [damaged]
    d = damaged
    for _ in range(12):
        d = life_step(d)
        dgens.append(d)
    damaged_dies = dgens[-1] == frozenset()
    # A 2x2 block is a fixed still life (static persistence without motion).
    block = frozenset({(0, 0), (0, 1), (1, 0), (1, 1)})
    block_fixed = life_step(block) == block
    return {
        "glider_populations": [len(x) for x in gens],
        "glider_period4_translation": period4_translation,
        "glider_shift": [1, 1],
        "damaged_populations_first_6": [len(x) for x in dgens[:6]],
        "damaged_dies_out": damaged_dies,
        "block_is_fixed_still_life": block_fixed,
    }


# ---------------------------------------------------------------------------
# 2. Dijkstra K-state ring under a central daemon (literal 1974 construct)
# ---------------------------------------------------------------------------
def dijkstra_ring(N, K):
    """N+1 machines, indices 0..N; machine 0 is the bottom machine.

    bottom:       if L == S then S := (S+1) mod K
    other i:      if L != S then S := L
    Privileges present on a state are the enabled machine indices.
    A legitimate state has exactly one privilege present.

    Returns (n_states, n_nonlegit, has_nonlegit_cycle, legit_closed).
    """
    states = list(product(range(K), repeat=N + 1))

    def enabled(s):
        res = []
        if s[0] == s[N]:  # L of bottom is s[N]
            res.append(0)
        for i in range(1, N + 1):
            if s[i] != s[i - 1]:
                res.append(i)
        return res

    def move(s, v):
        lst = list(s)
        if v == 0:
            lst[0] = (s[0] + 1) % K
        else:
            lst[v] = s[v - 1]
        return tuple(lst)

    nonlegit = [s for s in states if len(enabled(s)) != 1]
    idx = {s: i for i, s in enumerate(nonlegit)}
    nxt = [set() for _ in nonlegit]
    for i, s in enumerate(nonlegit):
        for v in enabled(s):
            t = move(s, v)
            if len(enabled(t)) != 1:
                nxt[i].add(idx[t])

    color = [0] * len(nonlegit)
    has_cycle = [False]

    def dfs(u):
        color[u] = 1
        for w in nxt[u]:
            if color[w] == 1:
                has_cycle[0] = True
                return
            if color[w] == 0:
                dfs(w)
            if has_cycle[0]:
                return
        color[u] = 2

    for i in range(len(nonlegit)):
        if color[i] == 0:
            dfs(i)
        if has_cycle[0]:
            break

    legit_closed = True
    for s in states:
        en = enabled(s)
        if len(en) == 1:
            for v in en:
                if len(enabled(move(s, v))) != 1:
                    legit_closed = False

    return {
        "n_states": len(states),
        "n_nonlegit": len(nonlegit),
        "has_nonlegit_cycle": has_cycle[0],
        "legit_closed": legit_closed,
    }


def check_dijkstra():
    rows = []
    stabilizing = []
    for N in range(1, 5):
        for K in range(2, 6):
            r = dijkstra_ring(N, K)
            r.update({"N": N, "K": K})
            # self-stabilizing in this finite check iff no nonlegit cycle
            # and legitimate states are closed
            r["stabilizes_finite_check"] = (
                not r["has_nonlegit_cycle"] and r["legit_closed"]
            )
            rows.append(r)
            if r["stabilizes_finite_check"]:
                stabilizing.append((N, K))
    # Observed threshold in the window: stabilizes iff K >= N
    threshold_observed = all(
        r["stabilizes_finite_check"] == (r["K"] >= r["N"]) for r in rows
    )
    return {
        "rows": rows,
        "stabilizing_pairs": stabilizing,
        "threshold_K_ge_N_in_window": threshold_observed,
    }


# ---------------------------------------------------------------------------
# 3. Dittrich-Speroni di Fenizio Example 2 (two species)
# ---------------------------------------------------------------------------
def check_chemistry():
    """Algebraic chemistry from DS2005 Example 2.

    M = {a,b}; reactions:
      r0: a -> 2a     (net +a)
      r1: b -> 2b     (net +b)
      r2: a+b -> a    (net -b)
      r3: a -> 0      (net -a)
      r4: b -> 0      (net -b)
    """
    species = ["a", "b"]
    # reactions: (name, reactants set, net stoichiometry dict)
    reactions = [
        ("a->2a", {"a"}, {"a": 1}),
        ("b->2b", {"b"}, {"b": 1}),
        ("a+b->a", {"a", "b"}, {"b": -1}),
        ("a->0", {"a"}, {"a": -1}),
        ("b->0", {"b"}, {"b": -1}),
    ]

    def is_closed(C):
        for _, react, _ in reactions:
            if react <= C:
                # all products of an allowed reaction are in C; here net
                # stoichiometry plus reactants determines products.
                # For these reactions products are: 2a, 2b, a, nothing, nothing.
                pass
        # explicit closure check
        products = {
            "a->2a": {"a"},
            "b->2b": {"b"},
            "a+b->a": {"a"},
            "a->0": set(),
            "b->0": set(),
        }
        for name, react, _ in reactions:
            if react <= C and not products[name] <= C:
                return False
        return True

    def flux_witness(C):
        """Return a positive rational flux vector on reactions with reactants
        in C (zero elsewhere) with net production >= 0 for species in C, or
        None if no such witness is supplied/needed. For this example we check
        an explicit witness per subset."""
        allowed = [name for name, react, _ in reactions if react <= C]
        # explicit rational witnesses for this tiny example
        witnesses = {
            frozenset(): {},
            frozenset({"a"}): {"a->2a": Fraction(1), "a->0": Fraction(1)},
            frozenset({"b"}): {"b->2b": Fraction(1), "b->0": Fraction(1)},
            frozenset({"a", "b"}): {
                "a->2a": Fraction(3),
                "b->2b": Fraction(3),
                "a+b->a": Fraction(1),
                "a->0": Fraction(1),
                "b->0": Fraction(1),
            },
        }
        w = witnesses.get(C, {})
        if set(w) != set(allowed):
            return None
        # all allowed reaction fluxes must be > 0; net production >= 0
        if any(v <= 0 for v in w.values()):
            return None
        net = {s: Fraction(0) for s in species}
        for name, _, stoich in reactions:
            v = w.get(name, Fraction(0))
            for s, coeff in stoich.items():
                net[s] += v * coeff
        ok = all(net[s] >= 0 for s in C)
        return w if ok else None

    orgs = []
    subsets = [frozenset(), frozenset({"a"}), frozenset({"b"}),
               frozenset({"a", "b"})]
    org_table = {}
    for C in subsets:
        closed = is_closed(C)
        w = flux_witness(C) if closed else None
        selfmaint = w is not None
        org = closed and selfmaint
        org_table["".join(sorted(C)) or "empty"] = {
            "closed": closed,
            "self_maintaining": selfmaint,
            "organization": org,
            "flux_witness": {k: str(v) for k, v in (w or {}).items()},
        }
        if org:
            orgs.append(C)

    # ODE from DS2005 Example 2:
    # x1' = x1 - x1^2 ; x2' = x2 - x2^2 - x1*x2
    # fixed points: solve x1(1-x1)=0 and x2(1-x2-x1)=0.
    fixed_points = []
    for x1 in (Fraction(0), Fraction(1)):
        if x1 == 1:
            x2s = [Fraction(0)]
        else:
            x2s = [Fraction(0), Fraction(1)]
        for x2 in x2s:
            # verify equations exactly
            f1 = x1 - x1 * x1
            f2 = x2 - x2 * x2 - x1 * x2
            if f1 == 0 and f2 == 0:
                fixed_points.append((x1, x2))
    org_ab_has_fixed_point = any(x1 > 0 and x2 > 0 for x1, x2 in fixed_points)
    all_fixed_are_orgs = True
    for x1, x2 in fixed_points:
        supp = frozenset(
            s for s, val in zip(species, (x1, x2)) if val > 0
        )
        if supp not in orgs:
            all_fixed_are_orgs = False
    return {
        "organizations": sorted("".join(sorted(C)) or "empty" for C in orgs),
        "table": org_table,
        "ode_fixed_points": [[str(x), str(y)] for x, y in fixed_points],
        "all_fixed_points_are_organizations": all_fixed_are_orgs,
        "organization_ab_has_fixed_point_with_both_positive": org_ab_has_fixed_point,
    }


def main():
    life = check_life()
    dijk = check_dijkstra()
    chem = check_chemistry()
    checks = {
        "glider_period4_translation": life["glider_period4_translation"],
        "glider_damage_dies_out": life["damaged_dies_out"],
        "block_still_life_fixed": life["block_is_fixed_still_life"],
        "dijkstra_legit_closed_all_rows": all(
            r["legit_closed"] for r in dijk["rows"]
        ),
        "dijkstra_threshold_K_ge_N_in_window": dijk[
            "threshold_K_ge_N_in_window"
        ],
        "chem_all_subsets_organizations": len(chem["organizations"]) == 4,
        "chem_all_fixed_points_orgs": chem[
            "all_fixed_points_are_organizations"
        ],
        "chem_org_ab_no_fixed_point": not chem[
            "organization_ab_has_fixed_point_with_both_positive"
        ],
    }
    out = {
        "lane": "W11-J",
        "note": "Finite stdlib checks; not general proofs, not biological/physical claims.",
        "checks": checks,
        "all_checks_pass": all(checks.values()),
        "life": life,
        "dijkstra_ring": dijk,
        "chemistry_example2": chem,
    }
    path = os.path.join(HERE, "results.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, sort_keys=True)
        f.write("\n")
    print("ALL_CHECKS_PASS:", out["all_checks_pass"])
    for k, v in checks.items():
        print(" ", k, v)
    print("wrote", path)


if __name__ == "__main__":
    main()
