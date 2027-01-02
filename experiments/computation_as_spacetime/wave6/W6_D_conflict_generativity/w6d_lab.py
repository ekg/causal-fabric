#!/usr/bin/env python3
"""W6-D deterministic stdlib lab.

Finite combinatorial and syntactic checks supporting
notes/computation_as_spacetime/wave6/W6-D_conflict_generativity.md.

The lab checks ONLY finite combinatorial/syntactic facts.  It does not
compute Kolmogorov complexity, Martin-Lof randomness, or any infinite
limit.  Every infinite/complexity statement in the note is a hand proof
with primary sources; results.json records this boundary explicitly.
"""

from __future__ import annotations

import json
import os
from fractions import Fraction
from itertools import combinations, product

# ---------------------------------------------------------------------------
# Basic binary string / tree helpers
# ---------------------------------------------------------------------------

BITS = ("0", "1")


def prefixes(s):
    return [s[:i] for i in range(len(s) + 1)]


def is_prefix(u, v):
    return v.startswith(u)


def children(tree, sigma):
    return tuple(sigma + b for b in BITS if sigma + b in tree)


def make_chain_tree(nodes):
    """Downward-closed binary tree from an iterable of nodes."""
    T = set()
    for s in nodes:
        for p in prefixes(s):
            T.add(p)
    return T


def full_binary_tree(depth):
    T = {""}
    for _ in range(depth):
        T |= {s + b for s in list(T) if len(s) < depth for b in BITS}
    return T


def comb_tree(depth, spine="0"):
    """A path of length depth plus a dead side branch of length 2 at root."""
    T = make_chain_tree([spine * depth, "1" * 2])
    return T


# ---------------------------------------------------------------------------
# Rooted configuration-structure census (tree event structure and generic)
# ---------------------------------------------------------------------------

def tree_configurations(T):
    """Configurations of the tree event structure: empty and prefix chains."""
    confs = {frozenset()}
    for sigma in T:
        confs.add(frozenset(prefixes(sigma)))
    return confs


def configs_from_family(family):
    """family: iterable of iterables of event names -> set of frozensets."""
    return {frozenset(x) for x in family}


def maximal_configurations(confs):
    confs = list(confs)
    out = []
    for x in confs:
        if not any(x < y for y in confs):
            out.append(x)
    return out


def beta_map(confs, events):
    """Prime multiplicity beta(e): number of distinct least configurations
    [e]_x = least config y subset of x with e in y, over configs x containing e."""
    confs = list(confs)
    ans = {}
    for e in events:
        least = set()
        for x in confs:
            if e not in x:
                continue
            cands = [y for y in confs if e in y and y <= x]
            # least = intersection of all candidates (exists in examples)
            least.add(min(cands, key=lambda z: (len(z), sorted(z))))
        ans[e] = len(least)
    return ans


def incompatible(u, v):
    return not is_prefix(u, v) and not is_prefix(v, u)


def tree_census(tree):
    """Exact census of the rooted tree event structure of a finite tree."""
    T = set(tree)
    events = sorted(T, key=lambda s: (len(s), s))
    confs = tree_configurations(T)
    maxconfs = maximal_configurations(confs)
    nonempty_events = [e for e in events if e != ""]

    # literal minimal non-faces of the rooted family: singletons {e}, e != root
    lit_nf = []
    for e in nonempty_events:
        F = frozenset([e])
        if F not in confs:
            proper = [frozenset()]  # only proper subset of a singleton
            if all(p in confs for p in proper):
                lit_nf.append(F)

    # hereditary closure and its minimal non-faces of size <= 2
    her = set()
    for c in confs:
        elems = sorted(c)
        for r in range(len(elems) + 1):
            for sub in combinations(elems, r):
                her.add(frozenset(sub))
    her_nf2 = []
    for u, v in combinations(events, 2):
        F = frozenset([u, v])
        if F not in her and frozenset([u]) in her and frozenset([v]) in her:
            her_nf2.append(F)

    # verify no size-1 non-face in hereditary closure
    her_nf1 = [frozenset([e]) for e in events if frozenset([e]) not in her]

    # dead ends / finite maximal histories: nodes with no children in T
    dead_ends = [sigma for sigma in events if len(children(T, sigma)) == 0]
    # every maximal configuration of a finite tree ends at a leaf (dead end);
    # for a truncated infinite tree, depth-boundary leaves are not true dead ends.
    beta = beta_map(confs, events)
    incomparable_pairs = [
        frozenset([u, v])
        for u, v in combinations(events, 2)
        if incompatible(u, v)
    ]
    return {
        "n_events": len(events),
        "n_configurations": len(confs),
        "n_maximal_configurations": len(maxconfs),
        "maximal_sizes": sorted({len(x) for x in maxconfs}),
        "n_dead_ends": len(dead_ends),
        "dead_ends": sorted(dead_ends),
        "beta_values": sorted(set(beta.values())),
        "beta_all_one": all(v == 1 for v in beta.values()),
        "literal_nf_sizes": sorted({len(f) for f in lit_nf}),
        "literal_nf_count": len(lit_nf),
        "hereditary_nf1_count": len(her_nf1),
        "hereditary_nf2_count": len(her_nf2),
        "hereditary_nf2_equals_incomparable_pairs": (
            {tuple(sorted(f)) for f in her_nf2}
            == {tuple(sorted(f)) for f in incomparable_pairs}
        ),
        "rho_literal": max((len(f) for f in lit_nf), default=0),
        "rho_hereditary_lower_bound": 2 if her_nf2 else 0,
        "n_incomparable_pairs": len(incomparable_pairs),
    }


def winskel_census():
    """Recompute the Winskel disjunctive-cause example: beta(2)=2."""
    events = ["0", "1", "2"]
    confs = configs_from_family(
        [(), ("0",), ("1",), ("0", "1"), ("0", "2"), ("1", "2")]
    )
    beta = beta_map(confs, events)
    maxc = maximal_configurations(confs)
    return {
        "n_configurations": len(confs),
        "n_maximal": len(maxc),
        "beta": beta,
        "maximal": sorted(sorted(c) for c in maxc),
    }


# ---------------------------------------------------------------------------
# Complement-of-c.e.-open tree construction
# ---------------------------------------------------------------------------

def build_complement_tree(S_stages, depth):
    """T_N = {sigma : |sigma|<=depth and no prefix tau of sigma has
    stage(tau) <= |sigma|}, where S_stages maps prefixes to enumeration stages.
    """
    T = set()
    for n in range(depth + 1):
        for bits in product(BITS, repeat=n):
            sigma = "".join(bits)
            ok = True
            for p in prefixes(sigma):
                if p in S_stages and S_stages[p] <= n:
                    ok = False
                    break
            if ok:
                T.add(sigma)
    return T


def semantic_complement_paths(S_stages, depth):
    """Paths of length depth avoiding U = union_{tau in S} [tau]."""
    P = set()
    for bits in product(BITS, repeat=depth):
        p = "".join(bits)
        if not any(is_prefix(tau, p) for tau in S_stages):
            P.add(p)
    return P


def check_complement_identity(S_stages, depth):
    T = build_complement_tree(S_stages, depth)
    # downward closed?
    downward_closed = all(
        all(p in T for p in prefixes(sigma)) for sigma in T
    )
    P = semantic_complement_paths(S_stages, depth)
    # every semantic path has all prefixes in T
    paths_in_tree = {
        p for p in P if all(p[:k] in T for k in range(depth + 1))
    }
    # any depth-d string whose prefixes are all in T is a semantic path,
    # provided every S stage is <= depth (true in our tests)
    all_stages_le_depth = all(s <= depth for s in S_stages.values())
    tree_paths = set()
    if all_stages_le_depth:
        for bits in product(BITS, repeat=depth):
            p = "".join(bits)
            if all(p[:k] in T for k in range(depth + 1)):
                tree_paths.add(p)
    interior_dead_ends = sorted(
        s for s in T if len(s) < depth and len(children(T, s)) == 0
    )
    boundary_leaves = sorted(
        s for s in T if len(s) == depth and len(children(T, s)) == 0
    )
    return {
        "downward_closed": downward_closed,
        "n_tree_nodes": len(T),
        "n_semantic_paths": len(P),
        "semantic_paths_all_in_tree": P == paths_in_tree,
        "tree_depth_paths_equal_semantic": (
            tree_paths == P if all_stages_le_depth else None
        ),
        "interior_dead_ends": interior_dead_ends,
        "n_interior_dead_ends": len(interior_dead_ends),
        "n_boundary_leaves": len(boundary_leaves),
    }


def measure_of_open(S_antichain):
    """Exact measure of union of cylinders over a prefix-free antichain."""
    total = Fraction(0)
    for t in S_antichain:
        total += Fraction(1, 2 ** len(t))
    return total


# ---------------------------------------------------------------------------
# Trace encoding and parser
# ---------------------------------------------------------------------------

def encode_type(prefix):
    """Self-delimiting unary-length encoding of a finite binary prefix."""
    return "1" * len(prefix) + "0" + prefix


def encode_trace_prefix(p, n):
    """T_n = e(p|1) e(p|2) ... e(p|n)."""
    return "".join(encode_type(p[:k]) for k in range(1, n + 1))


def parse_trace(s):
    """Parse concatenation of encode_type blocks; return list of prefixes
    or None if malformed/trailing bits remain."""
    out = []
    i = 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == "1":
            j += 1
        if j >= len(s) or s[j] != "0":
            return None
        n = j - i
        start = j + 1
        end = start + n
        if end > len(s):
            return None
        out.append(s[start:end])
        i = end
    return out


def trace_encoding_checks(max_n=10):
    injective_at_each_n = True
    parser_ok = True
    last_prefix_recovered = True
    length_formula_ok = True
    for n in range(1, max_n + 1):
        seen = set()
        for bits in product(BITS, repeat=n):
            p = "".join(bits)
            s = encode_trace_prefix(p, n)
            seen.add(s)
            parsed = parse_trace(s)
            if parsed is None or parsed != [p[:k] for k in range(1, n + 1)]:
                parser_ok = False
            else:
                if parsed[-1] != p[:n]:
                    last_prefix_recovered = False
            if len(s) != n * (n + 2):
                length_formula_ok = False
        if len(seen) != 2 ** n:
            injective_at_each_n = False
    return {
        "max_n_tested": max_n,
        "parser_ok": parser_ok,
        "last_prefix_recovered": last_prefix_recovered,
        "injective_at_each_n": injective_at_each_n,
        "length_formula_ok": length_formula_ok,
    }


# ---------------------------------------------------------------------------
# Finite dead-end / greedy path check
# ---------------------------------------------------------------------------

def all_downward_closed_binary_trees(depth):
    """Enumerate all downward-closed sets of binary strings of length <= depth
    that contain the root ''."""
    levels = [[("".join(b)) for b in product(BITS, repeat=k)] for k in range(depth + 1)]
    nonroot = levels[1] + levels[2] + levels[3] if depth >= 3 else sum(levels[1:], [])
    for mask in range(1 << len(nonroot)):
        T = {""}
        ok = True
        for i, s in enumerate(nonroot):
            if (mask >> i) & 1:
                T.add(s)
        for s in list(T):
            if s != "" and s[:-1] not in T:
                ok = False
                break
        if ok:
            yield T


def greedy_path(T, depth):
    sigma = ""
    for _ in range(depth):
        ch = children(T, sigma)
        if not ch:
            return None
        sigma = ch[0]
    return sigma


def dead_end_greedy_checks(depth=3):
    total = 0
    no_dead_end = 0
    greedy_always_succeeds = True
    for T in all_downward_closed_binary_trees(depth):
        total += 1
        internal = [s for s in T if len(s) < depth]
        if all(len(children(T, s)) >= 1 for s in internal):
            no_dead_end += 1
            if greedy_path(T, depth) is None:
                greedy_always_succeeds = False
    return {
        "depth": depth,
        "total_trees": total,
        "no_dead_end_trees": no_dead_end,
        "greedy_succeeds_on_all_no_dead_end_trees": greedy_always_succeeds,
    }


# ---------------------------------------------------------------------------
# Normal-form lemma for finite equivalence relations
# ---------------------------------------------------------------------------

def partitions_rgs(n):
    """Restricted growth strings representing all set partitions of [n]."""
    if n == 0:
        yield ()
        return
    a = [0] * n
    yield from _rgs_rec(a, 1, 0)

def _rgs_rec(a, i, mx):
    if i == len(a):
        yield tuple(a)
        return
    for v in range(mx + 2):
        a[i] = v
        yield from _rgs_rec(a, i + 1, max(mx, v))


def normal_form_checks(n=4):
    count = 0
    ok = True
    for part in partitions_rgs(n):
        count += 1
        # equivalence: same block label
        def eq(c, c2):
            return part[c] == part[c2]
        nf = {}
        for c in range(n):
            nf[c] = min(x for x in range(n) if eq(x, c))
        if not all(eq(nf[c], c) for c in range(n)):
            ok = False
        for c in range(n):
            for c2 in range(n):
                if (eq(c, c2) != (nf[c] == nf[c2])):
                    ok = False
        if sorted(set(nf.values())) != [c for c in range(n) if nf[c] == c]:
            ok = False
    return {"n": n, "partitions_checked": count, "normal_form_properties_ok": ok}


# ---------------------------------------------------------------------------
# Finite check of the interval-parity core of Becher-Grigorieff Thm 7.6
# ---------------------------------------------------------------------------

def interval_parity_step(state, A_next, R_hit):
    """One finite step of the interval construction.

    state: list of (a,b) intervals for x=0..t
    A_next: set of x whose parity bit is 1 at the next stage
    R_hit: None or least x<=t with R(x, next-prefix) true

    Returns new list of intervals for x=0..t+1 following the paper's proof.
    """
    t = len(state) - 1

    def bit(x):
        return A_next.get(x, 0)

    if R_hit is None:
        new = []
        for x in range(t + 1):
            a, b = state[x]
            old_par = (b - a) & 1
            new_b = b + (bit(x) - old_par)
            new.append((a, new_b))
        a_new = new[t][1] + 2
        b_new = a_new + (2 - bit(t + 1))
        new.append((a_new, b_new))
        return new

    xhat = R_hit
    new = []
    for x in range(t + 1):
        a, b = state[x]
        old_par = (b - a) & 1
        if x < xhat:
            new.append((a, b + (bit(x) - old_par)))
        elif x == xhat:
            a0 = a
            # cover intervals xhat..t; adjust parity to bit(xhat)
            b0 = state[t][1]
            if (b0 - a0) % 2 != bit(xhat):
                b0 += 1
            new.append((a0, b0))
        # x > xhat dropped and rebuilt below
    # rebuild z = xhat+1 .. t+1
    for z in range(xhat + 1, t + 2):
        a_z = new[-1][1] + 3
        b_z = a_z + bit(z)
        new.append((a_z, b_z))
    return new


def interval_parity_checks():
    """Exhaustive finite-horizon check of the invariants of the interval
    construction for small mock R and mock A_t (monotone)."""
    ok = True
    steps = 0
    # mock monotone approximations A_t: bit x enters at stage enter[x] or never
    enter = {0: 0, 1: 1, 2: 2}  # x enters A at stage enter[x]
    # build states for all binary prefixes u up to depth 3 with a mock R
    # R(x,u) is true iff x==1 and last bit of u is 1
    def A_at(t):
        return {x: (1 if enter.get(x, 10 ** 9) <= t else 0) for x in range(5)}

    def R_hit(prefix):
        # least x <= |prefix|-1 such that R(x,prefix) true
        t = len(prefix) - 1
        for x in range(t + 1):
            if x == 1 and prefix.endswith("1"):
                return x
        return None

    # initial state at t=0: [0, A_0(0)]
    init = [(0, A_at(0)[0])]
    # DFS over prefixes up to depth 3
    states = {"": init}
    frontier = [""]
    for t in range(1, 4):
        new_frontier = []
        for u in frontier:
            state = states[u]
            assert len(state) == t  # t intervals at level t-1? check below
            for b in BITS:
                v = u + b
                nxt = interval_parity_step(state, A_at(len(v)), R_hit(v))
                states[v] = nxt
                new_frontier.append(v)
                steps += 1
        frontier = new_frontier
    # verify invariants at every node
    for u, st in states.items():
        lev = len(u)
        # at node u of depth lev, there should be lev+1 intervals x=0..lev
        if len(st) != lev + 1:
            ok = False
            continue
        for x in range(len(st)):
            a, b = st[x]
            if a > b:
                ok = False
            if (b - a) % 2 != A_at(lev).get(x, 0):
                ok = False
            if x + 1 < len(st):
                if st[x + 1][0] - b < 2 - A_at(lev).get(x, 0):
                    ok = False
    return {"nodes_checked": len(states), "steps": steps, "invariants_ok": ok}


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    out = {}

    # 1. Tree fabric census examples
    T_single = make_chain_tree(["000"])
    T_full3 = full_binary_tree(3)
    T_comb = comb_tree(3)
    S_toy = {"00": 1, "01": 1}
    T_comp4 = build_complement_tree(S_toy, 4)

    out["tree_census"] = {
        "singleton_chain_depth3": tree_census(T_single),
        "full_binary_depth3": tree_census(T_full3),
        "comb_depth3": tree_census(T_comb),
        "toy_complement_depth4": tree_census(T_comp4),
        "winskel": winskel_census(),
    }

    # 2. Complement construction identity checks
    tests = []
    S1 = {"00": 1, "01": 1}
    tests.append({"S": S1, "depth": 5, **check_complement_identity(S1, 5)})
    S2 = {"000": 2, "11": 1}
    tests.append({"S": S2, "depth": 6, **check_complement_identity(S2, 6)})
    S3 = {"010": 1, "011": 1, "10": 3}
    tests.append({"S": S3, "depth": 6, **check_complement_identity(S3, 6)})
    out["complement_construction"] = {
        "checks": tests,
        "measure_S1": str(1 - measure_of_open(list(S1))),
        "measure_S2": str(1 - measure_of_open(list(S2))),
        "measure_S3": str(1 - measure_of_open(list(S3))),
    }

    # 3. Trace encoding
    out["trace_encoding"] = trace_encoding_checks(10)

    # 4. Dead-end / greedy finite check
    out["dead_end_greedy"] = dead_end_greedy_checks(3)

    # 5. Normal form finite check
    out["normal_form"] = normal_form_checks(4)

    # 6. Interval parity construction check
    out["interval_parity_core"] = interval_parity_checks()

    # 7. Meta / non-claims
    out["scope"] = {
        "kolmogorov_complexity_computed": False,
        "randomness_computed": False,
        "infinite_limits_computed": False,
        "statement": (
            "Finite verification only: tree/config census, complement-tree "
            "identity, delimiter parser, greedy-path lemma, finite normal form, "
            "and finite interval-parity invariants. All complexity/randomness/"
            "index-set results in the note are hand proofs with primary sources."
        ),
    }

    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "results.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, sort_keys=True)
        f.write("\n")
    print("wrote", path)
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
