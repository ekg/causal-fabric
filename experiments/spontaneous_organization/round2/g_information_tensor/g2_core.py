"""Exact finite core for Round-2 Program G2 (representation / coarse-graining invariants).

All objects are finite and exact: `int`, `fractions.Fraction`, and exact
`log2`-prime dictionaries (unique factorization makes dict equality exact
equality of log2 expressions).  No floating point, randomness, wall clock,
metric, topology or physical/quantum lift is used.

Two presentations are distinguished explicitly:

* A **relation** C subset of prod_i Q_i (a nonempty finite support).
* An **observation frame** (C, Obs): the same finite state set C together with a
  declared finite family Obs = (o_1, ..., o_m) of deterministic observation maps
  o_j: C -> O_j (coordinate projections, block-summary clusters, etc.).

Persistence functionals relative to a frame (erasure side):

    D(C, Obs)      decodable up-set: S subseteq [m] with (o_j)_{j in S}
                   injective on C
    tau(C, Obs)    adversarial erasure tolerance = m - max{|S| : S not in D} - 1
                   (= min_{x != y} |{j : o_j(x) != o_j(y)}| - 1 when Obs
                   separates points and |C| >= 1)
    s(C, Obs, p)   i.i.d. erasure survival polynomial:
                   sum_{S in D} p^{m-|S|} (1-p)^{|S|}
    E(C, Obs, p)   expected rounds to extinction = 1 / (1 - s)

Class-level damage functional (site/observation frame only, G1):

    kappa_k(C, Obs)  number of connected components of the graph on the
                     observation-tuples with an edge when
                     1 <= #{j : o_j(x) != o_j(y)} <= k

For a relation C with its site frame Obs = coordinate projections:
    D(C) = {S : projection onto S is injective on C}
    tau(C) = d(C) - 1 where d(C) = min_{x != y} |supp(x - y)|.

Representation operations implemented here:

    permute_sites, relabel_symbols      bijective re-encoding (isomorphism)
    coarsen_observations                replace o_j by h_j o o_j on fixed C
    quotient_relation                   coordinatewise surjective state map
    condition_slice                     restrict C to a coordinate slice
    marginalize                         drop coordinates
    duplicate_coord                     copy a coordinate (redundant redundancy)
    union_relation                      merge two residual classes
    cluster_relation                    replace blocks by block-summary variables
"""
from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from typing import Callable, Dict, FrozenSet, Iterable, List, Sequence, Tuple

Relation = FrozenSet[Tuple[int, ...]]
Domains = Tuple[Tuple[int, ...], ...]

# ---------------------------------------------------------------------------
# Exact log2 arithmetic (canonical dict {prime: Fraction})
# ---------------------------------------------------------------------------

Log2Expr = Dict[int, Fraction]


def _factorize(n: int) -> Dict[int, int]:
    out: Dict[int, int] = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            out[d] = out.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def log2_int(n: int) -> Log2Expr:
    out: Log2Expr = {}
    for p, e in _factorize(n).items():
        out[p] = out.get(p, Fraction(0)) + Fraction(e)
    return out


def _add(a: Log2Expr, b: Log2Expr, sign: int = 1) -> Log2Expr:
    out = dict(a)
    for p, c in b.items():
        out[p] = out.get(p, Fraction(0)) + sign * c
        if out[p] == 0:
            del out[p]
    return out


def _scale(a: Log2Expr, c: Fraction) -> Log2Expr:
    return {p: c * v for p, v in a.items() if c * v != 0}


def entropy_from_counts(counts: Sequence[int], total: int) -> Log2Expr:
    """Shannon entropy (base 2) of the distribution with the given counts."""
    h = log2_int(total)
    acc: Log2Expr = {}
    for c in counts:
        if c:
            acc = _add(acc, _scale(log2_int(c), Fraction(c)), 1)
    acc = _scale(acc, Fraction(1, total))
    return _add(h, acc, -1)


def format_log2(expr: Log2Expr) -> str:
    if not expr:
        return "0"
    parts = []
    for p in sorted(expr):
        c = expr[p]
        if c.denominator == 1:
            parts.append(f"{c.numerator}*log2({p})")
        else:
            parts.append(f"({c.numerator}/{c.denominator})*log2({p})")
    return " + ".join(parts)


def log2_json(expr: Log2Expr) -> Dict[str, object]:
    return {
        "expr": format_log2(expr),
        "terms": {str(p): f"{v.numerator}/{v.denominator}" for p, v in sorted(expr.items())},
    }


# ---------------------------------------------------------------------------
# Relation inventory and elementary distances
# ---------------------------------------------------------------------------

def all_nonempty_relations(domains: Domains) -> Iterable[Relation]:
    tuples = list(product(*domains))
    for mask in range(1, 1 << len(tuples)):
        yield frozenset(tuples[i] for i in range(len(tuples)) if (mask >> i) & 1)


def hamming_distance(x: Sequence[int], y: Sequence[int]) -> int:
    return sum(1 for a, b in zip(x, y) if a != b)


def difference_supports(C: Iterable[Tuple[int, ...]]) -> List[FrozenSet[int]]:
    states = sorted(set(C))
    n = len(states[0])
    return [
        frozenset(i for i in range(n) if a[i] != b[i])
        for a, b in combinations(states, 2)
    ]


def minimal_difference_supports(C: Iterable[Tuple[int, ...]]) -> Tuple[FrozenSet[int], ...]:
    diffs = difference_supports(C)
    minimal = [
        D for D in diffs if not any(E < D for E in diffs)
    ]
    return tuple(sorted(set(minimal), key=lambda s: (len(s), sorted(s))))


def code_distance(C: Iterable[Tuple[int, ...]]):
    diffs = difference_supports(C)
    if not diffs:
        return None
    return min(len(D) for D in diffs)


# ---------------------------------------------------------------------------
# Site-frame decodability and persistence functionals
# ---------------------------------------------------------------------------

def decodable_sets(C: Relation) -> FrozenSet[FrozenSet[int]]:
    """{S : projection onto S is injective on C}."""
    states = sorted(set(C))
    n = len(states[0])
    out = []
    for r in range(n + 1):
        for S in combinations(range(n), r):
            proj = {tuple(x[i] for i in S) for x in states}
            if len(proj) == len(states):
                out.append(frozenset(S))
    return frozenset(out)


def decodable_profile(C: Relation) -> Tuple[int, ...]:
    """Counts of decodable surviving sets by size |S| = 0..n."""
    states = sorted(set(C))
    n = len(states[0])
    counts = [0] * (n + 1)
    for S in decodable_sets(C):
        counts[len(S)] += 1
    return tuple(counts)


def adversarial_tolerance(C: Relation) -> int:
    states = sorted(set(C))
    n = len(states[0])
    D = decodable_sets(C)
    if len(states) == 1:
        return n
    # largest surviving set that is NOT decodable
    nondec = [len(S) for S in _all_subsets(n) if S not in D]
    return n - max(nondec) - 1


def _all_subsets(n: int) -> List[FrozenSet[int]]:
    out = []
    for r in range(n + 1):
        for S in combinations(range(n), r):
            out.append(frozenset(S))
    return out


def survival_probability(C: Relation, p: Fraction) -> Fraction:
    states = sorted(set(C))
    n = len(states[0])
    if not isinstance(p, Fraction):
        p = Fraction(p)
    total = Fraction(0)
    for S in decodable_sets(C):
        total += p ** (n - len(S)) * (1 - p) ** len(S)
    return total


def expected_rounds(C: Relation, p: Fraction):
    s = survival_probability(C, p)
    if s == 1:
        return None
    return Fraction(1, 1) / (1 - s)


def damage_components(C: Relation, k: int = 1) -> List[List[Tuple[int, ...]]]:
    states = sorted(set(C))
    n = len(states)
    parent = list(range(n))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for i in range(n):
        for j in range(i + 1, n):
            d = hamming_distance(states[i], states[j])
            if 1 <= d <= k:
                ri, rj = find(i), find(j)
                if ri != rj:
                    parent[rj] = ri
    groups: Dict[int, List[Tuple[int, ...]]] = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(states[i])
    return [sorted(v) for _, v in sorted(groups.items())]


def damage_capacity(C: Relation, k: int = 1) -> int:
    return len(damage_components(C, k=k))


# ---------------------------------------------------------------------------
# Round-1 / G1 / G3 comparison quantities (exact)
# ---------------------------------------------------------------------------

def projections(C: Relation) -> Tuple[FrozenSet[int], ...]:
    states = sorted(set(C))
    if not states:
        return tuple()
    n = len(states[0])
    return tuple(frozenset(x[i] for x in states) for i in range(n))


def box_closure(C: Relation) -> Relation:
    proj = projections(C)
    if not proj:
        return frozenset()
    return frozenset(product(*proj))


def projection_loss_L1(C: Relation) -> int:
    return len(box_closure(C)) - len(set(C))


def uniform_tc_exact(C: Relation) -> Log2Expr:
    """Exact uniform-on-support total correlation sum_i H(X_i) - log2|C|."""
    proj = projections(C)
    N = len(set(C))
    total: Log2Expr = {}
    for i, vals in enumerate(proj):
        counts = [sum(1 for x in C if x[i] == v) for v in sorted(vals)]
        total = _add(total, entropy_from_counts(counts, N), 1)
    return _add(total, log2_int(N), -1)


def rank_q(matrix: Sequence[Sequence[object]]) -> int:
    """Exact rank over Q (Fractions) by Gauss elimination."""
    if not matrix:
        return 0
    rows = [[Fraction(v) for v in row] for row in matrix]
    nr, nc = len(rows), len(rows[0])
    r = 0
    for c in range(nc):
        piv = None
        for i in range(r, nr):
            if rows[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        pv = rows[r][c]
        rows[r] = [v / pv for v in rows[r]]
        for i in range(nr):
            if i != r and rows[i][c] != 0:
                f = rows[i][c]
                rows[i] = [a - f * b for a, b in zip(rows[i], rows[r])]
        r += 1
        if r == nr:
            break
    return r


def flattening_rank(C: Relation, S: Sequence[int]) -> int:
    """Rank over Q of the bipartition flattening of the 0/1 indicator tensor."""
    states = sorted(set(C))
    n = len(states[0])
    Sset = sorted(S)
    Tset = [i for i in range(n) if i not in Sset]
    rows = sorted({tuple(x[i] for i in Sset) for x in states})
    cols = sorted({tuple(x[i] for i in Tset) for x in states})
    ridx = {r: i for i, r in enumerate(rows)}
    cidx = {c: j for j, c in enumerate(cols)}
    mat = [[0] * len(cols) for _ in rows]
    for x in states:
        mat[ridx[tuple(x[i] for i in Sset)]][cidx[tuple(x[i] for i in Tset)]] = 1
    return rank_q(mat)


def cut_rank_spectrum(C: Relation) -> Tuple[int, ...]:
    """Multiset of bipartition flattening ranks over all proper nonempty cuts."""
    states = sorted(set(C))
    n = len(states[0])
    ranks = []
    for r in range(1, n):
        for S in combinations(range(n), r):
            ranks.append(flattening_rank(C, S))
    return tuple(sorted(ranks))


# ---------------------------------------------------------------------------
# Representation operations
# ---------------------------------------------------------------------------

def permute_sites(C: Relation, perm: Sequence[int]) -> Relation:
    """New tuple at position i is old coordinate perm[i]."""
    return frozenset(tuple(x[i] for i in perm) for x in C)


def relabel_symbols(C: Relation, maps: Sequence[Sequence[int]]) -> Relation:
    return frozenset(tuple(maps[i][x[i]] for i in range(len(x))) for x in C)


def quotient_relation(C: Relation, maps: Sequence[Sequence[int]]) -> Relation:
    return frozenset(tuple(maps[i][x[i]] for i in range(len(x))) for x in C)


def condition_slice(C: Relation, i: int, value: int) -> Relation:
    return frozenset(x for x in C if x[i] == value)


def marginalize(C: Relation, keep: Sequence[int]) -> Relation:
    keep = tuple(keep)
    return frozenset(tuple(x[i] for i in keep) for x in C)


def duplicate_coord(C: Relation, i: int) -> Relation:
    return frozenset(x[:i + 1] + (x[i],) + x[i + 1:] for x in C)


def union_relation(C: Relation, F: Relation) -> Relation:
    return frozenset(set(C) | set(F))


def cluster_relation(
    C: Relation,
    blocks: Sequence[Sequence[int]],
    summaries: Sequence[Callable[[Tuple[int, ...]], int]],
) -> Relation:
    """Replace each block of sites by one declared summary variable.

    `blocks` partitions [n] (each site in exactly one block, ordered).  The
    block coordinate at position b is summaries[b](x restricted to blocks[b]).
    """
    out = set()
    for x in C:
        out.add(tuple(summaries[b](tuple(x[i] for i in blocks[b])) for b in range(len(blocks))))
    return frozenset(out)


# ---------------------------------------------------------------------------
# Observation frames: arbitrary declared observation families
# ---------------------------------------------------------------------------

def decodable_sets_obs(C: Relation, obs: Sequence[Callable[[Tuple[int, ...]], object]]) -> FrozenSet[FrozenSet[int]]:
    states = sorted(set(C))
    m = len(obs)
    out = []
    for r in range(m + 1):
        for S in combinations(range(m), r):
            proj = {tuple(obs[j](x) for j in S) for x in states}
            if len(proj) == len(states):
                out.append(frozenset(S))
    return frozenset(out)


def tau_obs(C: Relation, obs: Sequence[Callable[[Tuple[int, ...]], object]]) -> int:
    states = sorted(set(C))
    m = len(obs)
    if len(states) == 1:
        return m
    D = decodable_sets_obs(C, obs)
    nondec = [len(S) for S in _all_subsets(m) if S not in D]
    return m - max(nondec) - 1


def survival_obs(C: Relation, obs: Sequence[Callable[[Tuple[int, ...]], object]], p: Fraction) -> Fraction:
    states = sorted(set(C))
    m = len(obs)
    total = Fraction(0)
    for S in decodable_sets_obs(C, obs):
        total += p ** (m - len(S)) * (1 - p) ** len(S)
    return total


def obs_distance_count(x: Tuple[int, ...], y: Tuple[int, ...], obs) -> int:
    return sum(1 for o in obs if o(x) != o(y))


def obs_component_count(C: Relation, obs, k: int = 1) -> int:
    states = sorted(set(C))
    n = len(states)
    parent = list(range(n))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for i in range(n):
        for j in range(i + 1, n):
            d = obs_distance_count(states[i], states[j], obs)
            if 1 <= d <= k:
                ri, rj = find(i), find(j)
                if ri != rj:
                    parent[rj] = ri
    return len({find(i) for i in range(n)})


# ---------------------------------------------------------------------------
# Observation coarsening / refinement and clustering helpers
# ---------------------------------------------------------------------------

def site_obs(n: int):
    return [lambda x, i=i: x[i] for i in range(n)]


def coarsen_obs(obs, maps: Sequence[Sequence[int]]):
    """Return obs' with o'_j = maps[j] o o_j (coarsening if maps[j] non-injective)."""
    return [
        lambda x, j=j: maps[j][obs[j](x)]
        for j in range(len(obs))
    ]


def block_summary_obs(n: int, blocks: Sequence[Sequence[int]], summaries: Sequence[Callable]):
    """Frame observations: one summary per block (blocks partition [n])."""
    return [
        lambda x, b=b: summaries[b](tuple(x[i] for i in blocks[b]))
        for b in range(len(blocks))
    ]


# ---------------------------------------------------------------------------
# Small exact self-check
# ---------------------------------------------------------------------------

def _self_check() -> None:
    C = frozenset([(0, 0), (1, 1)])
    assert code_distance(C) == 2
    assert adversarial_tolerance(C) == 1
    assert survival_probability(C, Fraction(1, 2)) == Fraction(3, 4)
    assert expected_rounds(C, Fraction(1, 2)) == 4
    assert damage_capacity(C, 1) == 2
    assert damage_capacity(C, 2) == 1
    assert minimal_difference_supports(C) == (frozenset({0, 1}),)
    assert projection_loss_L1(C) == 2
    assert uniform_tc_exact(C) == {2: Fraction(1)}
    assert cut_rank_spectrum(C) == (2, 2)
    # duplication identity: s_dup(p) = p*s(p) + s^{(i)}(p)
    for i in range(2):
        D = duplicate_coord(C, i)
        for p in (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)):
            s = survival_probability(C, p)
            s_i = sum(
                p ** (2 - len(S)) * (1 - p) ** len(S)
                for S in decodable_sets(C) if i in S
            )
            assert survival_probability(D, p) == p * s + s_i
    # observation coarsening on a fixed state set
    E = frozenset([(0, 0, 0), (0, 0, 1), (1, 1, 2)])
    obs = site_obs(3)
    coarse = coarsen_obs(obs, [[0, 1], [0, 1], [0, 0, 1]])
    assert decodable_sets_obs(E, coarse) <= decodable_sets_obs(E, obs)
    print("g2_core self-check PASS")


if __name__ == "__main__":
    _self_check()
