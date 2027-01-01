"""Exact finite core for Round-3 Program G6: representation and coarse-graining
invariants, exact blind pairs, and representation-invariant structural quantities.

All objects are finite and exact: sets of integer tuples, integers, Fractions,
and exact Q-linear combinations of log2(prime) stored as canonical dicts.
No floating point, randomness, wall clock or global clock is used.

A support relation is a finite nonempty set C subset of a product of finite
local alphabets Q_0 x ... x Q_{n-1}.  The only declared representation
operations here are finite set-theoretic operations on C; no physical metric,
dimension, geometry or ontology is assumed.
"""
from __future__ import annotations

from collections import deque
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
from math import lcm
from typing import Dict, FrozenSet, Iterable, List, Sequence, Tuple

Relation = FrozenSet[Tuple[int, ...]]
Log2Expr = Dict[int, Fraction]


# ---------------------------------------------------------------------------
# basic relation algebra
# ---------------------------------------------------------------------------

def arity(C: Relation) -> int:
    if not C:
        raise ValueError("empty relation has no arity")
    return len(next(iter(C)))


def sorted_tuples(C: Iterable[Tuple[int, ...]]) -> Tuple[Tuple[int, ...], ...]:
    return tuple(sorted(tuple(t) for t in C))


def projections(C: Relation, n: int | None = None) -> Tuple[FrozenSet[int], ...]:
    n = arity(C) if n is None else n
    return tuple(frozenset(t[i] for t in C) for i in range(n))


def alphabet_multiset(C: Relation, n: int | None = None) -> Tuple[int, ...]:
    n = arity(C) if n is None else n
    return tuple(sorted(len(p) for p in projections(C, n)))


def box_closure(C: Relation, n: int | None = None) -> Relation:
    n = arity(C) if n is None else n
    return frozenset(product(*projections(C, n)))


def box_size(C: Relation, n: int | None = None) -> int:
    n = arity(C) if n is None else n
    total = 1
    for p in projections(C, n):
        total *= len(p)
    return total


def projection_loss(C: Relation, n: int | None = None) -> int:
    """L_1(C) = |box(C)| - |C|; exact box-join loss."""
    return box_size(C, n) - len(C)


def rwise_closure(C: Relation, n: int | None = None, r: int = 1) -> Relation:
    """J_r(C): tuples whose every r-coordinate projection occurs in C."""
    n = arity(C) if n is None else n
    if r <= 1:
        return box_closure(C, n)
    if r >= n:
        return frozenset(C)
    allowed = {}
    for idx in combinations(range(n), r):
        allowed[idx] = {tuple(t[i] for i in idx) for t in C}
    out = []
    for t in product(*projections(C, n)):
        if all(tuple(t[i] for i in idx) in proj for idx, proj in allowed.items()):
            out.append(t)
    return frozenset(out)


def loss_profile(C: Relation, n: int | None = None) -> Dict[int, int]:
    n = arity(C) if n is None else n
    return {r: len(rwise_closure(C, n, r)) - len(C) for r in range(1, n + 1)}


# ---------------------------------------------------------------------------
# exact log2-prime entropy arithmetic
# ---------------------------------------------------------------------------

def _factorize(x: int) -> Dict[int, int]:
    f: Dict[int, int] = {}
    p = 2
    while p * p <= x:
        while x % p == 0:
            f[p] = f.get(p, 0) + 1
            x //= p
        p += 1
    if x > 1:
        f[x] = f.get(x, 0) + 1
    return f


def log2_int(x: int) -> Log2Expr:
    if x <= 0:
        raise ValueError("log2 of nonpositive integer")
    return {p: Fraction(e) for p, e in _factorize(x).items()}


def add_log2(a: Log2Expr, b: Log2Expr, sign: int = 1) -> Log2Expr:
    out = dict(a)
    for p, c in b.items():
        v = out.get(p, Fraction(0)) + sign * Fraction(c)
        if v:
            out[p] = v
        elif p in out:
            del out[p]
    return out


def scale_log2(a: Log2Expr, c: Fraction) -> Log2Expr:
    out = {}
    for p, v in a.items():
        w = Fraction(v) * Fraction(c)
        if w:
            out[p] = w
    return out


def entropy_from_counts(counts: Sequence[int]) -> Log2Expr:
    counts = [int(c) for c in counts if c]
    total = sum(counts)
    e = log2_int(total)
    for c in counts:
        e = add_log2(e, scale_log2(log2_int(c), Fraction(c, total)), -1)
    return {p: v for p, v in e.items() if v}


def uniform_tc_exact(C: Relation, n: int | None = None) -> Log2Expr:
    """Exact TC = sum_i H(p_i) - log2|C| for the uniform law on C."""
    n = arity(C) if n is None else n
    e: Log2Expr = {}
    for i in range(n):
        counts: Dict[int, int] = {}
        for t in C:
            counts[t[i]] = counts.get(t[i], 0) + 1
        e = add_log2(e, entropy_from_counts(list(counts.values())))
    return add_log2(e, log2_int(len(C)), -1)


def format_log2(e: Log2Expr) -> str:
    items = {p: Fraction(v) for p, v in e.items() if Fraction(v) != 0}
    if not items:
        return "0"
    parts = []
    for p in sorted(k for k in items if k != 2):
        c = items[p]
        sign = "+" if c > 0 else "-"
        mag = abs(c)
        parts.append((sign, f"log2({p})" if mag == 1 else f"{mag}*log2({p})"))
    const = items.get(2, Fraction(0))
    if const:
        parts.append(("+" if const > 0 else "-", str(abs(const))))
    out = ""
    for sign, body in parts:
        out = (body if sign == "+" else "-" + body) if not out else out + f" {sign} {body}"
    return out


def log2_dict(e: Log2Expr) -> Dict[str, object]:
    return {
        "form": format_log2(e),
        "coeffs": {str(p): str(Fraction(v)) for p, v in sorted(e.items())},
    }


def log2_sign(e: Log2Expr) -> int:
    """Exact sign of sum_p e[p] * log2(p).

    Multiply by the common denominator L to obtain integers a_p and compare
    R = prod p^{a_p} with 1 (R is a positive rational computed exactly).
    """
    items = {p: Fraction(v) for p, v in e.items() if Fraction(v) != 0}
    if not items:
        return 0
    L = 1
    for c in items.values():
        L = lcm(L, c.denominator)
    R = Fraction(1)
    for p, c in items.items():
        a = int(c * L)
        if a > 0:
            R *= Fraction(p) ** a
        elif a < 0:
            R *= Fraction(1, p ** (-a))
    return 1 if R > 1 else (-1 if R < 1 else 0)


def log2_cmp(a: Log2Expr, b: Log2Expr) -> int:
    """Exact sign of (a - b): +1 means a>b, 0 equal, -1 a<b."""
    return log2_sign(add_log2(a, b, -1))


# ---------------------------------------------------------------------------
# exact linear algebra over Q: cut flattening ranks / tensor geometry
# ---------------------------------------------------------------------------

def rank_q(matrix: Sequence[Sequence[object]]) -> int:
    if not matrix:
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
                A[i] = [x - f * y for x, y in zip(A[i], A[r])]
        r += 1
        if r == m:
            break
    return r


def flatten_rank(C: Relation, n: int | None, S: Sequence[int]) -> int:
    n = arity(C) if n is None else n
    S = tuple(sorted(S))
    Sc = tuple(i for i in range(n) if i not in S)
    rows = sorted({tuple(t[i] for i in S) for t in C})
    cols = sorted({tuple(t[i] for i in Sc) for t in C})
    ri = {a: i for i, a in enumerate(rows)}
    ci = {b: j for j, b in enumerate(cols)}
    M = [[0] * len(cols) for _ in rows]
    for t in C:
        M[ri[tuple(t[i] for i in S)]][ci[tuple(t[i] for i in Sc)]] = 1
    return rank_q(M)


def all_cut_ranks(C: Relation, n: int | None = None) -> Dict[str, int]:
    n = arity(C) if n is None else n
    out: Dict[str, int] = {}
    for r in range(1, n):
        for S in combinations(range(n), r):
            Sc = tuple(i for i in range(n) if i not in S)
            if S < Sc:
                key = "".join(map(str, S)) + "|" + "".join(map(str, Sc))
                out[key] = flatten_rank(C, n, S)
    return out


# ---------------------------------------------------------------------------
# exact Boolean rank / box cover number
# ---------------------------------------------------------------------------

def maximal_boxes(C: Relation, n: int | None = None) -> List[FrozenSet[Tuple[int, ...]]]:
    n = arity(C) if n is None else n
    proj = projections(C, n)
    opts = []
    for i in range(n):
        vals = sorted(proj[i])
        choices = []
        for s in range(1, len(vals) + 1):
            for comb in combinations(vals, s):
                choices.append(frozenset(comb))
        opts.append(choices)
    boxes = []
    for choice in product(*opts):
        box = frozenset(product(*choice))
        if box <= C:
            boxes.append(box)
    maximal = [b for b in boxes if not any(b < c for c in boxes)]
    uniq = {tuple(sorted(b)): b for b in maximal}
    return [uniq[k] for k in sorted(uniq)]


def boolean_rank(C: Relation, n: int | None = None) -> int:
    """Minimum number of Cartesian boxes covering C exactly."""
    n = arity(C) if n is None else n
    if not C:
        return 0
    boxes = maximal_boxes(C, n)
    boxes.sort(key=lambda b: (-len(b), tuple(sorted(b))))

    @lru_cache(maxsize=None)
    def solve(remaining: FrozenSet[Tuple[int, ...]]) -> int:
        if not remaining:
            return 0
        best_elem = None
        best_cover = None
        for e in sorted(remaining):
            cover = [i for i, b in enumerate(boxes) if e in b and (b & remaining)]
            if best_cover is None or len(cover) < len(best_cover):
                best_elem, best_cover = e, cover
                if len(cover) <= 1:
                    break
        best = 10 ** 9
        assert best_cover
        for i in best_cover:
            sub = solve(frozenset(remaining - boxes[i]))
            if 1 + sub < best:
                best = 1 + sub
        return best

    return solve(frozenset(C))


# ---------------------------------------------------------------------------
# Hamming geometry, difference supports, erasure persistence and capacities
# ---------------------------------------------------------------------------

def hamming_support_diff(x: Sequence[int], y: Sequence[int]) -> int:
    m = 0
    for i, (a, b) in enumerate(zip(x, y)):
        if a != b:
            m |= 1 << i
    return m


def difference_supports(C: Relation) -> FrozenSet[int]:
    verts = sorted(C)
    out = set()
    for i in range(len(verts)):
        for j in range(i + 1, len(verts)):
            out.add(hamming_support_diff(verts[i], verts[j]))
    return frozenset(out)


def min_distance(C: Relation) -> int | None:
    if len(C) < 2:
        return None
    return min(bin(D).count("1") for D in difference_supports(C))


def hamming_distance_multiset(C: Relation, n: int | None = None) -> Tuple[int, ...]:
    """Counts of unordered state pairs at each Hamming distance d=1..n."""
    n = arity(C) if n is None else n
    counts = [0] * (n + 1)
    verts = sorted(C)
    for i in range(len(verts)):
        for j in range(i + 1, len(verts)):
            d = sum(a != b for a, b in zip(verts[i], verts[j]))
            counts[d] += 1
    return tuple(counts[1:])


def decodable_erasure_subsets(C: Relation, n: int | None = None) -> List[int]:
    """Erasure masks E for which projection onto E^c is injective on C."""
    n = arity(C) if n is None else n
    deltas = difference_supports(C)
    return [E for E in range(1 << n) if all((D & E) != D for D in deltas)]


def decodable_size_profile(C: Relation, n: int | None = None) -> Tuple[int, ...]:
    n = arity(C) if n is None else n
    prof = [0] * (n + 1)
    for E in decodable_erasure_subsets(C, n):
        prof[bin(E).count("1")] += 1
    return tuple(prof)


def survival_probability(C: Relation, n: int | None = None, p: Fraction = Fraction(1, 2)) -> Fraction:
    """Exact one-round survival under i.i.d. site erasure with per-site prob p."""
    n = arity(C) if n is None else n
    p = Fraction(p)
    q = 1 - p
    total = Fraction(0)
    for E in decodable_erasure_subsets(C, n):
        k = bin(E).count("1")
        total += (p ** k) * (q ** (n - k))
    return total


def expected_extinction_rounds(C: Relation, n: int | None = None, p: Fraction = Fraction(1, 2)) -> Fraction:
    s = survival_probability(C, n, p)
    if s >= 1:
        raise ValueError("survival=1: extinction not almost sure")
    return Fraction(1, 1) / (1 - s)


def damage_components(C: Relation, k: int = 1) -> List[List[Tuple[int, ...]]]:
    """Connected components of G_k(C): Hamming distance in [1,k]."""
    verts = sorted(C)
    m = len(verts)
    parent = list(range(m))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for i in range(m):
        for j in range(i + 1, m):
            d = sum(a != b for a, b in zip(verts[i], verts[j]))
            if 1 <= d <= k:
                union(i, j)
    groups: Dict[int, List[Tuple[int, ...]]] = {}
    for i, v in enumerate(verts):
        groups.setdefault(find(i), []).append(v)
    return sorted(groups.values(), key=lambda g: (len(g), g[0]))


def capacity(C: Relation, k: int = 1) -> int:
    return len(damage_components(C, k))


def component_size_profile(C: Relation, k: int = 1) -> Tuple[int, ...]:
    return tuple(sorted(len(g) for g in damage_components(C, k)))


# ---------------------------------------------------------------------------
# read arity (minimal number of survivor sites determining an erased site)
# ---------------------------------------------------------------------------

def read_arity_from_deltas(deltas: FrozenSet[int], n: int, i: int) -> int | None:
    """Minimum |S|, S subset of sites != i, such that x_i is determined by x_S.

    Returns None iff some pair differs only at site i (erasure not decodable).
    For a pair with difference support D containing i, the survivor set S must
    intersect D\\{i}.  So min |S| is a hitting-set number of {D\\{i} : i in D}.
    """
    bit = 1 << i
    if bit in deltas:
        return None
    family = [D & ~bit for D in deltas if D & bit]
    if not family:
        return 0
    others = [j for j in range(n) if j != i]
    for r in range(1, n):
        for S in combinations(others, r):
            mask = sum(1 << j for j in S)
            if all(D & mask for D in family):
                return r
    return n - 1


def read_arity_profile(C: Relation, n: int | None = None) -> Tuple[int | None, ...]:
    n = arity(C) if n is None else n
    deltas = difference_supports(C)
    return tuple(read_arity_from_deltas(deltas, n, i) for i in range(n))


def read_arity_bruteforce(C: Relation, n: int | None = None) -> Tuple[int | None, ...]:
    """Direct definition (used by independent checks, not by profile above)."""
    n = arity(C) if n is None else n
    out: List[int | None] = []
    for i in range(n):
        others = [j for j in range(n) if j != i]
        best = None
        for r in range(0, n):
            found = False
            for S in combinations(others, r):
                table: Dict[Tuple[int, ...], int] = {}
                good = True
                for t in C:
                    key = tuple(t[j] for j in S)
                    if key in table and table[key] != t[i]:
                        good = False
                        break
                    table[key] = t[i]
                if good:
                    found = True
                    break
            if found:
                best = r
                break
        out.append(best)
    return tuple(out)


# ---------------------------------------------------------------------------
# canonical relabeling form and standard measurement vector
# ---------------------------------------------------------------------------

def canonical_relabel_form(C: Relation) -> Tuple[Tuple[int, ...], ...]:
    """Canonical form under coordinate permutations and local symbol bijections.

    Brute force is used only on small finite relations (n<=5 binary or small
    alphabets).  For each coordinate permutation and each local relabeling of
    the used symbols, map the tuple set to a sorted tuple and take the minimum.
    """
    n = arity(C)
    used = [sorted({t[i] for t in C}) for i in range(n)]
    # enumerate local bijections used[i] -> 0..m_i-1
    value_maps = []
    for i in range(n):
        maps = []
        for p in permutations(range(len(used[i]))):
            maps.append({v: p[k] for k, v in enumerate(used[i])})
        value_maps.append(maps)
    best = None
    for perm in permutations(range(n)):
        for maps in product(*value_maps):
            T = tuple(sorted(tuple(maps[perm[j]][t[perm[j]]] for j in range(n)) for t in C))
            if best is None or T < best:
                best = T
    assert best is not None
    return best


def are_relabel_equivalent(C1: Relation, C2: Relation) -> bool:
    if len(C1) != len(C2) or arity(C1) != arity(C2):
        return False
    return canonical_relabel_form(C1) == canonical_relabel_form(C2)


def marginal_profile_1(C: Relation, n: int | None = None) -> Tuple[Tuple[int, ...], ...]:
    """Multiset over sites of sorted value-count profiles (relabel-invariant)."""
    n = arity(C) if n is None else n
    cols = []
    for i in range(n):
        counts: Dict[int, int] = {}
        for t in C:
            counts[t[i]] = counts.get(t[i], 0) + 1
        cols.append(tuple(sorted(counts.values())))
    return tuple(sorted(cols))


def canonical_pair_marginal_multiset(C: Relation, n: int | None = None) -> Tuple[Tuple[int, ...], ...]:
    """Multiset over unordered site pairs of 2-marginal count tables, each
    canonicalized under independent row/column symbol permutations and transpose.
    """
    n = arity(C) if n is None else n
    pairs_can = []
    for i, j in combinations(range(n), 2):
        vals_i = sorted({t[i] for t in C})
        vals_j = sorted({t[j] for t in C})
        # count matrix
        mat = [[0] * len(vals_j) for _ in vals_i]
        pi = {v: k for k, v in enumerate(vals_i)}
        pj = {v: k for k, v in enumerate(vals_j)}
        for t in C:
            mat[pi[t[i]]][pj[t[j]]] += 1
        best = None
        for rp in permutations(range(len(vals_i))):
            for cp in permutations(range(len(vals_j))):
                flat = tuple(mat[rp[a]][cp[b]] for a in range(len(vals_i)) for b in range(len(vals_j)))
                if best is None or flat < best:
                    best = flat
                # transpose orientation (only meaningful when shapes allow)
        # transpose
        matT = [list(row) for row in zip(*mat)]
        for rp in permutations(range(len(vals_j))):
            for cp in permutations(range(len(vals_i))):
                flat = tuple(matT[rp[a]][cp[b]] for a in range(len(vals_j)) for b in range(len(vals_i)))
                if best is None or flat < best:
                    best = flat
        assert best is not None
        pairs_can.append(best)
    return tuple(sorted(pairs_can))


def standard_invariant(C: Relation) -> Dict[str, object]:
    """Declared standard measure vector S(C).  Everything here is invariant
    under coordinate permutations and local symbol bijections."""
    n = arity(C)
    return {
        "arity": n,
        "alphabet_multiset": alphabet_multiset(C, n),
        "size": len(C),
        "marginal_profile_1": marginal_profile_1(C, n),
        "pair_marginal_canonical_multiset": canonical_pair_marginal_multiset(C, n),
        "rwise_loss_profile": tuple(loss_profile(C, n)[r] for r in range(1, n + 1)),
        "uniform_TC": uniform_tc_exact(C, n),
        "cut_rank_multiset": tuple(sorted(all_cut_ranks(C, n).values())),
        "boolean_rank": boolean_rank(C, n),
        "min_distance": min_distance(C),
        "hamming_distance_multiset": hamming_distance_multiset(C, n),
    }


def standard_invariant_json(C: Relation) -> Dict[str, object]:
    s = standard_invariant(C)
    out = dict(s)
    out["uniform_TC"] = log2_dict(s["uniform_TC"])  # type: ignore[arg-type]
    return {k: (list(v) if isinstance(v, tuple) else v) for k, v in out.items()}


def standard_vector_equal(C1: Relation, C2: Relation) -> bool:
    return standard_invariant(C1) == standard_invariant(C2)


def differing_standard_fields(C1: Relation, C2: Relation) -> List[str]:
    a = standard_invariant(C1)
    b = standard_invariant(C2)
    return sorted(k for k in a if a[k] != b[k])


# ---------------------------------------------------------------------------
# representation operations
# ---------------------------------------------------------------------------

def permute_sites(C: Relation, perm: Sequence[int], value_maps: Sequence[Dict[int, int]] | None = None) -> Relation:
    """New site j reads old site perm[j]; optional symbol bijections applied."""
    n = len(perm)
    if value_maps is None:
        value_maps = [{v: v for v in {t[perm[j]] for t in C}} for j in range(n)]
    return frozenset(tuple(value_maps[j][t[perm[j]]] for j in range(n)) for t in C)


def quotient_site(C: Relation, site: int, q: Dict[int, int]) -> Relation:
    return frozenset(t[:site] + (q[t[site]],) + t[site + 1:] for t in C)


def marginalize_site(C: Relation, site: int) -> Relation:
    return frozenset(t[:site] + t[site + 1:] for t in C)


def condition_site(C: Relation, site: int, value: int) -> Relation:
    return frozenset(t for t in C if t[site] == value)


def duplicate_site(C: Relation, site: int) -> Relation:
    return frozenset(t[:site + 1] + (t[site],) + t[site + 1:] for t in C)


def union_relations(C1: Relation, C2: Relation) -> Relation:
    return frozenset(set(C1) | set(C2))


# ---------------------------------------------------------------------------
# GF(2)-linear pair-read repair feasibility (G3 event model boundary)
# ---------------------------------------------------------------------------

def linear_form_repair_possible(C: Relation, i: int, n: int | None = None) -> bool:
    """Whether there is a homogeneous GF(2)-linear form of the survivor sites
    equal to x_i on every state of C.

    This is the feasibility condition for the Round-2 G3 pair-read one-site-write
    GF(2)-linear repair model (cost 1 means one such event; higher costs are
    counted by search in G3, not here).  It is representation-relative: it is
    not invariant under arbitrary local symbol bijections.
    """
    n = arity(C) if n is None else n
    surv = [j for j in range(n) if j != i]
    pos = {j: k for k, j in enumerate(surv)}
    for l in range(1 << len(surv)):
        ok = True
        for t in C:
            parity = 0
            for j in surv:
                if (l >> pos[j]) & 1:
                    parity ^= t[j]
            if parity != t[i]:
                ok = False
                break
        if ok:
            return True
    return False
