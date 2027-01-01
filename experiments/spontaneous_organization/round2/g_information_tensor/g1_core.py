"""Exact finite core for Round-2 Program G1 (information lower bounds & persistence).

All objects are finite and exact; no global clock, metric, topology or
probabilities except explicitly declared exact uniform-on-support entropies
(imported read-only from the committed Round-1 Lane G core).

Core object: a nonempty support relation E subset of a product of finite local
alphabets Q_1 x ... x Q_n.

Damage graphs (for k >= 1):
    G_k(E) has vertex set E and an edge x--y (x != y) iff
    1 <= d_H(x,y) <= k.
For single-site overwrite/erasure damage with the damage event known, two
states collide under some damage map iff d_H <= 1, hence G_1 (Hamming graph).
For an unknown single-site overwrite event, radius-1 ambiguity connects states
at distance <= 2, hence G_2.

Persistence capacity: maximum number of residual behavior classes into which
E can be partitioned so that every allowed damage map keeps classes separated
(Stage-1/2 retention-injectivity condition).  It equals the number of connected
components of the corresponding G_k(E).
"""
from __future__ import annotations

import sys
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from typing import Dict, FrozenSet, Iterable, List, Sequence, Tuple

# Read-only reuse of committed Round-1 Lane G exact relational / entropy
# arithmetic (no file under lanes/g_information is modified).
_REPO = Path(__file__).resolve().parents[4]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))
from experiments.spontaneous_organization.lanes.g_information import g_core as g1

Relation = FrozenSet[Tuple[int, ...]]
Domains = Tuple[Tuple[int, ...], ...]


# ---------------------------------------------------------------------------
# Hamming distance and damage graphs
# ---------------------------------------------------------------------------

def hamming_distance(x: Sequence[int], y: Sequence[int]) -> int:
    return sum(1 for a, b in zip(x, y) if a != b)


def damage_components(E: Iterable[Tuple[int, ...]], k: int = 1) -> List[List[Tuple[int, ...]]]:
    """Connected components of G_k(E): edges for Hamming distance in [1, k]."""
    verts = sorted(set(E))
    n = len(verts)
    parent = list(range(n))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for i in range(n):
        for j in range(i + 1, n):
            d = hamming_distance(verts[i], verts[j])
            if 1 <= d <= k:
                union(i, j)
    groups: Dict[int, List[Tuple[int, ...]]] = {}
    for i, v in enumerate(verts):
        groups.setdefault(find(i), []).append(v)
    return sorted(groups.values(), key=lambda g: (len(g), g[0]))


def capacity(E: Iterable[Tuple[int, ...]], k: int = 1) -> int:
    """Persistence capacity = number of connected components of G_k(E)."""
    if not E:
        return 0
    return len(damage_components(E, k))


def known_single_site_capacity(E: Iterable[Tuple[int, ...]]) -> int:
    return capacity(E, 1)


def unknown_single_site_overwrite_capacity(E: Iterable[Tuple[int, ...]]) -> int:
    return capacity(E, 2)


def is_connected(E: Iterable[Tuple[int, ...]], k: int = 1) -> bool:
    return capacity(E, k) == 1


# ---------------------------------------------------------------------------
# Box geometry / projection loss
# ---------------------------------------------------------------------------

def box_closure(E: Relation, domains: Domains) -> Relation:
    if not E:
        return frozenset()
    return g1.box_closure(E, domains)


def box_size(E: Iterable[Tuple[int, ...]]) -> int:
    E = list(E)
    if not E:
        return 0
    total = 1
    for i in range(len(E[0])):
        total *= len({t[i] for t in E})
    return total


def projection_loss_L1(E: Relation, domains: Domains) -> int:
    return g1.projection_loss(E, domains, 1)


def is_box(E: Relation, domains: Domains) -> bool:
    return bool(E) and frozenset(E) == box_closure(E, domains)


def coordinate_support(E: Iterable[Tuple[int, ...]], i: int) -> FrozenSet[int]:
    return frozenset(t[i] for t in E)


def box_support_disjoint_coords(A: Iterable[Tuple[int, ...]], B: Iterable[Tuple[int, ...]]) -> FrozenSet[int]:
    """Coordinates on which the coordinate projections of A and B are disjoint."""
    A = list(A); B = list(B)
    if not A or not B:
        return frozenset()
    n = len(A[0])
    return frozenset(
        i for i in range(n)
        if coordinate_support(A, i).isdisjoint(coordinate_support(B, i))
    )


def boxes_separated(A: Iterable[Tuple[int, ...]], B: Iterable[Tuple[int, ...]],
                    k: int = 1) -> bool:
    """Exact lemma (for nonempty Cartesian boxes A,B): no pair x in A,y in B has
    1 <= d_H(x,y) <= k  iff  the boxes have disjoint coordinate projections on
    at least k+1 coordinates."""
    return len(box_support_disjoint_coords(A, B)) >= k + 1


def all_boxes_in_domain(domains: Domains, min_size: int = 1) -> List[Relation]:
    """All nonempty Cartesian boxes in a small finite product domain."""
    out = []

    def opts(d):
        return [frozenset(c) for r in range(1, len(d) + 1) for c in combinations(sorted(d), r)]

    for choice in product(*[opts(d) for d in domains]):
        B = frozenset(product(*choice))
        if len(B) >= min_size:
            out.append(B)
    return out


# ---------------------------------------------------------------------------
# Representation operations
# ---------------------------------------------------------------------------

def quotient_relation(E: Relation, maps: Sequence[Sequence[int]]) -> Relation:
    return frozenset(tuple(maps[i][t[i]] for i in range(len(t))) for t in E)


def marginalize_relation(E: Relation, keep: Sequence[int]) -> Relation:
    return frozenset(tuple(t[i] for i in keep) for t in E)


def restrict_coordinate(E: Relation, i: int, value: int) -> Relation:
    return frozenset(t for t in E if t[i] == value)


def duplicate_coord(E: Relation, i: int) -> Relation:
    return frozenset(t + (t[i],) for t in E)


def union_relation(E: Relation, F: Relation) -> Relation:
    return frozenset(set(E) | set(F))


# ---------------------------------------------------------------------------
# Exact flattening (Schmidt/bond) ranks over Q
# ---------------------------------------------------------------------------

def rank_q(matrix: Sequence[Sequence[object]]) -> int:
    if not matrix or not matrix[0]:
        return 0
    A = [[Fraction(x) for x in row] for row in matrix]
    m, n = len(A), len(A[0])
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = A[r][c]
        A[r] = [x / inv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        r += 1
    return r


def flattening_rank(E: Relation, keep: Sequence[int], k: int) -> int:
    """Rank over Q of the 0/1 flattening of the support indicator tensor across
    the bipartition keep | complement."""
    E = list(E)
    if not E:
        return 0
    keep = list(keep)
    rest = [i for i in range(k) if i not in keep]
    rows = sorted({tuple(t[i] for i in keep) for t in E})
    cols = sorted({tuple(t[i] for i in rest) for t in E})
    ri = {r: i for i, r in enumerate(rows)}
    ci = {c: i for i, c in enumerate(cols)}
    M = [[0] * len(cols) for _ in rows]
    for t in E:
        M[ri[tuple(t[i] for i in keep)]][ci[tuple(t[i] for i in rest)]] = 1
    return rank_q(M)


def all_bipartition_ranks(E: Relation, k: int) -> Dict[int, int]:
    """For small k, ranks for cuts with first side of size r=1..k-1."""
    out = {}
    for r in range(1, k):
        out[r] = flattening_rank(E, list(range(r)), k)
    return out


# ---------------------------------------------------------------------------
# Entropies (read-only import wrappers)
# ---------------------------------------------------------------------------

def uniform_tc(E: Relation, domains: Domains):
    return g1.uniform_total_correlation_exact(E, domains)


def tc_json(E: Relation, domains: Domains) -> Dict[str, object]:
    expr = g1.uniform_total_correlation_exact(E, domains)
    return {
        "exact": g1.log2_expr_json(expr),
        "decimal_12dp": g1.log2_expr_decimal(expr),
    }


# ---------------------------------------------------------------------------
# Structured gadget families (binary sites)
# ---------------------------------------------------------------------------

def lshape_candidates(n: int) -> List[Relation]:
    """All 3-point connected subsets (L-shapes) of {0,1}^n.

    A connected 3-state subset of the Hamming graph must be a 2-coordinate
    L-shape: states (a,b), (a+1,b), (a,b+1) on two active coordinates, with
    the remaining n-2 coordinates fixed.
    """
    out = []
    for active in combinations(range(n), 2):
        others = [i for i in range(n) if i not in active]
        for bits in product((0, 1), repeat=len(others)):
            base = [0] * n
            for i, b in zip(others, bits):
                base[i] = b
            pts = []
            for a, b in ((0, 0), (1, 0), (0, 1)):
                t = list(base)
                t[active[0]] = a
                t[active[1]] = b
                pts.append(tuple(t))
            out.append(frozenset(pts))
    return sorted(set(out), key=lambda s: sorted(s))


def box4_candidates(n: int) -> List[Relation]:
    """All 2x2 Cartesian boxes (4 states) in {0,1}^n."""
    out = []
    for active in combinations(range(n), 2):
        others = [i for i in range(n) if i not in active]
        for bits in product((0, 1), repeat=len(others)):
            base = [0] * n
            for i, b in zip(others, bits):
                base[i] = b
            pts = []
            for a, b in product((0, 1), repeat=2):
                t = list(base)
                t[active[0]] = a
                t[active[1]] = b
                pts.append(tuple(t))
            out.append(frozenset(pts))
    return sorted(set(out), key=lambda s: sorted(s))


def separated_fibers(A: Relation, B: Relation, k: int = 1) -> bool:
    """No pair x in A, y in B has Hamming distance in [1,k]."""
    return all(
        not (1 <= hamming_distance(x, y) <= k)
        for x in A for y in B
    )


def max_separated_clique(candidates: Sequence[Relation], k: int = 1):
    """Exact maximum set of pairwise k-Hamming-separated candidate fibers.

    Returns (size, witness candidate indices). Exact branch-and-bound maximum
    clique on the compatibility graph (fed with the complement adjacency).
    """
    N = len(candidates)
    compat = [set() for _ in range(N)]
    for i in range(N):
        for j in range(i + 1, N):
            if separated_fibers(candidates[i], candidates[j], k):
                compat[i].add(j)
                compat[j].add(i)
    best: List[int] = []

    def bk(R: List[int], P: set) -> None:
        nonlocal best
        if not P:
            if len(R) > len(best):
                best = R[:]
            return
        if len(R) + len(P) <= len(best):
            return
        u = max(P, key=lambda x: len(compat[x] & P))
        for v in list(P - compat[u]):
            bk(R + [v], P & compat[v])
            P.remove(v)

    if N:
        bk([], set(range(N)))
    return len(best), best


# ---------------------------------------------------------------------------
# Exhaustive census helpers
# ---------------------------------------------------------------------------

def all_nonempty_relations(domains: Domains) -> Iterable[Relation]:
    verts = list(product(*domains))
    for mask in range(1, 1 << len(verts)):
        yield frozenset(verts[i] for i in range(len(verts)) if (mask >> i) & 1)


def exhaustive_min_L1_by_capacity(domains: Domains, k: int = 1) -> Dict[int, int]:
    """Minimum L_1(E) over nonempty relations with given G_k capacity."""
    mins: Dict[int, int] = {}
    kdim = len(domains)
    for E in all_nonempty_relations(domains):
        c = capacity(E, k)
        L = box_size(E) - len(E)
        if c not in mins or L < mins[c]:
            mins[c] = L
    return dict(sorted(mins.items()))


def exact_alpha_hamming(profile: Sequence[int]) -> int:
    """Exact independence number of the Hamming graph on product of complete
    graphs K_{q_1} x ... x K_{q_n} (maximum code with minimum distance >=2)."""
    V = list(product(*[range(q) for q in profile]))
    N = len(V)
    compat = [set() for _ in range(N)]
    for i in range(N):
        for j in range(i + 1, N):
            if hamming_distance(V[i], V[j]) >= 2:
                compat[i].add(j)
                compat[j].add(i)
    best: List[int] = []

    def bk(R: List[int], P: set) -> None:
        nonlocal best
        if not P:
            if len(R) > len(best):
                best = R[:]
            return
        if len(R) + len(P) <= len(best):
            return
        u = max(P, key=lambda x: len(compat[x] & P))
        for v in list(P - compat[u]):
            bk(R + [v], P & compat[v])
            P.remove(v)

    if N:
        bk([], set(range(N)))
    return len(best)


# ---------------------------------------------------------------------------
# Concrete codes used as exact persistence witnesses
# ---------------------------------------------------------------------------

def parity_code(n: int) -> Relation:
    return frozenset(t for t in product((0, 1), repeat=n) if sum(t) % 2 == 0)


def hamming_7_4_3_code() -> Relation:
    """Binary [7,4,3] Hamming code: parity-check columns binary 1..7."""
    H = [[(i >> b) & 1 for i in range(1, 8)] for b in range(3)]
    return frozenset(
        bits for bits in product((0, 1), repeat=7)
        if all(sum(H[r][i] * bits[i] for i in range(7)) % 2 == 0 for r in range(3))
    )


def shortened_hamming_6_3_3() -> Relation:
    """[6,3,3] code by shortening [7,4,3] on coordinate 0 and deleting it."""
    return frozenset(t[1:] for t in hamming_7_4_3_code() if t[0] == 0)


def code_5_2_3() -> Relation:
    """Exact [5,2,3] binary code, size 4, minimum distance 3."""
    return frozenset({
        (0, 0, 0, 0, 0),
        (1, 1, 1, 0, 0),
        (1, 0, 0, 1, 1),
        (0, 1, 1, 1, 1),
    })


def repetition_3_code() -> Relation:
    return frozenset({(0, 0, 0), (1, 1, 1)})


def min_distance(E: Iterable[Tuple[int, ...]]) -> int:
    verts = sorted(set(E))
    if len(verts) < 2:
        return 10 ** 9
    return min(hamming_distance(x, y) for x, y in combinations(verts, 2))


# ---------------------------------------------------------------------------
# Small sanity checks
# ---------------------------------------------------------------------------

def _self_check() -> None:
    assert capacity([(0, 0), (1, 1)], 1) == 2
    assert capacity([(0, 0), (1, 0)], 1) == 1
    assert capacity([(0, 0), (1, 1)], 2) == 1
    assert min_distance(hamming_7_4_3_code()) == 3
    assert len(hamming_7_4_3_code()) == 16


if __name__ == "__main__":
    _self_check()
    print("g1_core self-check PASS")
