"""Exact core for Round-2 Program G3: tensor/network/correlation geometry and persistence.

All objects are finite and exact. No floating point, randomness, wall clock or global
clock is used. A support relation C is a finite subset of a product of finite alphabets;
for the code examples alphabets are {0,1}. Entropies are exact Q-linear combinations of
log2(prime) kept as canonical dicts (unique factorization makes equality exact).
"""
from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from functools import lru_cache
from typing import Dict, FrozenSet, Iterable, List, Sequence, Tuple


# ---------------------------------------------------------------------------
# exact rational linear algebra
# ---------------------------------------------------------------------------

def rank_q(matrix: Sequence[Sequence[object]]) -> int:
    """Exact rank over Q by Gaussian elimination with Fractions."""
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
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        r += 1
        if r == m:
            break
    return r


# ---------------------------------------------------------------------------
# tensor geometry of an indicator tensor
# ---------------------------------------------------------------------------

def flatten_rank(C: Iterable[Tuple[int, ...]], n: int, S: Sequence[int]) -> int:
    """Rank over Q of the flattening of the indicator tensor of C across S | S^c."""
    C = frozenset(C)
    if not C:
        return 0
    S = tuple(sorted(S))
    Sc = tuple(i for i in range(n) if i not in S)
    rows = sorted({tuple(c[i] for i in S) for c in C})
    cols = sorted({tuple(c[i] for i in Sc) for c in C})
    ri = {a: i for i, a in enumerate(rows)}
    ci = {b: j for j, b in enumerate(cols)}
    M = [[0] * len(cols) for _ in rows]
    for c in C:
        M[ri[tuple(c[i] for i in S)]][ci[tuple(c[i] for i in Sc)]] = 1
    return rank_q(M)


def all_cut_ranks(C: Iterable[Tuple[int, ...]], n: int) -> Dict[str, int]:
    """All nonempty proper bipartition flattening ranks, canonical S | S^c keys."""
    C = frozenset(C)
    out: Dict[str, int] = {}
    for r in range(1, n):
        for S in combinations(range(n), r):
            Sc = tuple(i for i in range(n) if i not in S)
            # canonical orientation by lexicographic subset pair
            if S < Sc:
                key = "".join(map(str, S)) + "|" + "".join(map(str, Sc))
                out[key] = flatten_rank(C, n, S)
    return out


def mps_bond_profile(C: Iterable[Tuple[int, ...]], n: int) -> Tuple[int, ...]:
    """Contiguous-cut flattening ranks for site order 0..n-1 (minimal OBC-MPS bonds)."""
    C = frozenset(C)
    return tuple(flatten_rank(C, n, tuple(range(m))) for m in range(1, n))


# ---------------------------------------------------------------------------
# exact tensor-train (MPS) decomposition and contraction over Q
# ---------------------------------------------------------------------------

def _rref_row_factor(A: Sequence[Sequence[object]]) -> Tuple[List[List[Fraction]], List[List[Fraction]]]:
    """Exact A = U V with U full column rank and V the nonzero RREF rows."""
    M = [[Fraction(x) for x in row] for row in A]
    m, n = len(M), len(M[0])
    r = 0
    pivots: List[int] = []
    for c in range(n):
        piv = None
        for i in range(r, m):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = M[r][c]
        M[r] = [x / inv for x in M[r]]
        for i in range(m):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        pivots.append(c)
        r += 1
        if r == m:
            break
    V = M[:r]
    # coefficient of row a on RREF row j is A[a][pivots[j]]
    U = [[Fraction(A[a][pivots[j]]) for j in range(r)] for a in range(m)]
    return U, V


def tensor_to_mps(
    C: Iterable[Tuple[int, ...]], n: int, order: Sequence[int] | None = None
) -> Tuple[List[List[List[Fraction]]], List[int]]:
    """Construct an exact rational OBC-MPS (TT cores) whose contraction is the indicator.

    Cores[k] has shape (D_k, 2, D_{k+1}) in the declared site order.
    """
    C = frozenset(C)
    if order is None:
        order = tuple(range(n))
    order = tuple(order)
    # full tensor in declared order as nested dict flat vector
    tensor: Dict[Tuple[int, ...], Fraction] = {}
    for t in product((0, 1), repeat=n):
        tup = tuple(t[i] for i in order)
        tensor[tup] = Fraction(1 if tup in C else 0)

    cores: List[List[List[Fraction]]] = []
    left_dim = 1
    # rem maps (virtual_left, i_k, ..., i_{n-1}) -> value; initially virtual_left=0
    rem = {(0,) + t: v for t, v in tensor.items()}
    for k in range(n):
        # matrix rows = (left_index, current site i), cols = remaining sites
        rows = [(a, b) for a in range(left_dim) for b in (0, 1)]
        rest = n - k - 1
        cols = list(product((0, 1), repeat=rest))
        M = [[Fraction(0) for _ in cols] for _ in rows]
        for a in range(left_dim):
            for b in (0, 1):
                for ci, ctail in enumerate(cols):
                    key = (a, b) + ctail
                    M[rows.index((a, b))][ci] = rem.get(key, Fraction(0))
        U, V = _rref_row_factor(M)
        r = len(V)
        core = [[[Fraction(0) for _ in range(r)] for _ in range(2)] for _ in range(left_dim)]
        for idx, (a, b) in enumerate(rows):
            for j in range(r):
                core[a][b][j] = U[idx][j]
        cores.append(core)
        # new rem keyed by (virtual_j,) + remaining sites; V rows indexed j, cols rest
        new_rem: Dict[Tuple[int, ...], Fraction] = {}
        for j in range(r):
            for ci, ctail in enumerate(cols):
                new_rem[(j,) + ctail] = V[j][ci]
        rem = new_rem
        left_dim = r
    bonds = [len(core[0][0]) for core in cores[:-1]]
    return cores, bonds


def contract_mps(cores: Sequence[Sequence[Sequence[Fraction]]]) -> Dict[Tuple[int, ...], Fraction]:
    """Contract OBC-MPS cores into a sparse tensor dict on basis tuples."""
    n = len(cores)
    out: Dict[Tuple[int, ...], Fraction] = {}
    for bits in product((0, 1), repeat=n):
        vec = cores[0][0][bits[0]] if False else None
        # first core shape (1,2,r1)
        if len(cores[0]) != 1:
            raise ValueError("first core must have left dimension 1")
        v = [cores[0][0][bits[0]][j] for j in range(len(cores[0][0][bits[0]]))]
        for k in range(1, n):
            core = cores[k]  # (Dk,2,Dk+1)
            nv = [Fraction(0) for _ in range(len(core[0][bits[k]]))]
            for a, va in enumerate(v):
                if va == 0:
                    continue
                for b, val in enumerate(core[a][bits[k]]):
                    nv[b] += va * val
            v = nv
        if len(v) != 1:
            raise ValueError("last core must have right dimension 1")
        out[bits] = v[0]
    return out


# ---------------------------------------------------------------------------
# relational / correlation geometry
# ---------------------------------------------------------------------------

def projections(C: Iterable[Tuple[int, ...]], n: int) -> Tuple[FrozenSet[int], ...]:
    C = frozenset(C)
    return tuple(frozenset(t[i] for t in C) for i in range(n))


def box_closure(C: Iterable[Tuple[int, ...]], n: int) -> FrozenSet[Tuple[int, ...]]:
    C = frozenset(C)
    if not C:
        return frozenset()
    proj = projections(C, n)
    return frozenset(product(*proj))


def projection_loss(C: Iterable[Tuple[int, ...]], n: int) -> int:
    C = frozenset(C)
    return len(box_closure(C, n)) - len(C)


def rwise_closure(C: Iterable[Tuple[int, ...]], n: int, r: int) -> FrozenSet[Tuple[int, ...]]:
    C = frozenset(C)
    if not C:
        return frozenset()
    if r >= n:
        return C
    if r <= 1:
        return box_closure(C, n)
    allowed = {}
    for idx in combinations(range(n), r):
        allowed[idx] = {tuple(t[i] for i in idx) for t in C}
    out = []
    for t in product(*projections(C, n)):
        if all(tuple(t[i] for i in idx) in proj for idx, proj in allowed.items()):
            out.append(t)
    return frozenset(out)


def loss_profile(C: Iterable[Tuple[int, ...]], n: int) -> Dict[int, int]:
    C = frozenset(C)
    return {r: len(rwise_closure(C, n, r)) - len(C) for r in range(1, n + 1)}


def _maximal_boxes(C: FrozenSet[Tuple[int, ...]], n: int) -> List[FrozenSet[Tuple[int, ...]]]:
    if not C:
        return []
    proj = projections(C, n)
    opts = []
    for i in range(n):
        vals = sorted(proj[i])
        choices = []
        for s in range(1, len(vals) + 1):
            for c in combinations(vals, s):
                choices.append(frozenset(c))
        opts.append(choices)
    boxes = []
    for choice in product(*opts):
        box = frozenset(product(*choice))
        if box <= C:
            boxes.append(box)
    maximal = [b for b in boxes if not any(b < c for c in boxes)]
    uniq = {tuple(sorted(b)): b for b in maximal}
    return [uniq[k] for k in sorted(uniq)]


def boolean_rank(C: Iterable[Tuple[int, ...]], n: int) -> int:
    """Exact minimum number of Cartesian boxes covering C (Boolean rank)."""
    C = frozenset(C)
    if not C:
        return 0
    boxes = _maximal_boxes(C, n)
    boxes.sort(key=lambda b: (-len(b), tuple(sorted(b))))

    @lru_cache(maxsize=None)
    def solve(remaining: FrozenSet[Tuple[int, ...]]) -> int:
        if not remaining:
            return 0
        # first uncovered element with fewest covering boxes
        best_elem, best_cover = None, None
        for e in sorted(remaining):
            cover = [i for i, b in enumerate(boxes) if e in b and (b & remaining)]
            if best_cover is None or len(cover) < len(best_cover):
                best_elem, best_cover = e, cover
                if len(cover) <= 1:
                    break
        best = 10 ** 9
        for i in best_cover:
            sub = solve(frozenset(remaining - boxes[i]))
            if 1 + sub < best:
                best = 1 + sub
        return best

    return solve(C)


# ---------------------------------------------------------------------------
# exact log2-prime entropy / total correlation
# ---------------------------------------------------------------------------

def _factorize(n: int) -> Dict[int, int]:
    f: Dict[int, int] = {}
    x, p = n, 2
    while p * p <= x:
        while x % p == 0:
            f[p] = f.get(p, 0) + 1
            x //= p
        p += 1
    if x > 1:
        f[x] = f.get(x, 0) + 1
    return f


def _log2_int(n: int) -> Dict[int, Fraction]:
    return {p: Fraction(e) for p, e in _factorize(n).items()}


def _add(a: Dict[int, Fraction], b: Dict[int, Fraction], sign: int = 1) -> Dict[int, Fraction]:
    out = dict(a)
    for p, c in b.items():
        v = out.get(p, Fraction(0)) + sign * Fraction(c)
        if v:
            out[p] = v
        elif p in out:
            del out[p]
    return out


def _scale(a: Dict[int, Fraction], c: Fraction) -> Dict[int, Fraction]:
    c = Fraction(c)
    return {p: Fraction(v) * c for p, v in a.items() if Fraction(v) * c}


def _entropy_from_counts(counts: Sequence[int]) -> Dict[int, Fraction]:
    counts = [c for c in counts if c]
    total = sum(counts)
    e = _log2_int(total)
    for c in counts:
        e = _add(e, _scale(_log2_int(c), Fraction(c, total)), -1)
    return e


def uniform_tc_exact(C: Iterable[Tuple[int, ...]], n: int) -> Dict[int, Fraction]:
    """Exact TC = sum_i H(p_i) - log2|C| for uniform law on support C."""
    C = frozenset(C)
    if not C:
        raise ValueError("uniform TC undefined on empty support")
    e: Dict[int, Fraction] = {}
    for i in range(n):
        cnt: Dict[int, int] = {}
        for t in C:
            cnt[t[i]] = cnt.get(t[i], 0) + 1
        e = _add(e, _entropy_from_counts(list(cnt.values())))
    return _add(e, _log2_int(len(C)), -1)


def format_log2(e: Dict[int, Fraction]) -> str:
    items = {p: Fraction(c) for p, c in e.items() if Fraction(c) != 0}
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


def log2_dict(e: Dict[int, Fraction]) -> Dict[str, str]:
    return {"form": format_log2(e), "coeffs": {str(p): str(Fraction(c)) for p, c in sorted(e.items())}}


# ---------------------------------------------------------------------------
# code geometry: distance, erasure tolerance and survival
# ---------------------------------------------------------------------------

def hamming_support_diff(x: Tuple[int, ...], y: Tuple[int, ...]) -> int:
    """Bitmask of coordinates where x and y differ."""
    m = 0
    for i, (a, b) in enumerate(zip(x, y)):
        if a != b:
            m |= 1 << i
    return m


def difference_supports(C: Iterable[Tuple[int, ...]]) -> FrozenSet[int]:
    C = sorted(set(C))
    out = set()
    for i in range(len(C)):
        for j in range(i + 1, len(C)):
            out.add(hamming_support_diff(C[i], C[j]))
    return frozenset(out)


def code_distance(C: Iterable[Tuple[int, ...]]) -> int:
    C = list(dict.fromkeys(C))
    if len(C) < 2:
        return 0
    best = None
    for i in range(len(C)):
        for j in range(i + 1, len(C)):
            d = sum(a != b for a, b in zip(C[i], C[j]))
            if best is None or d < best:
                best = d
    return int(best) if best is not None else 0


def decodable_erasure_subsets(C: Iterable[Tuple[int, ...]], n: int) -> List[int]:
    """All erasure masks E whose complement projection is injective on C."""
    C = frozenset(C)
    deltas = difference_supports(C)
    out = []
    for E in range(1 << n):
        if all((D & E) != D for D in deltas):
            out.append(E)
    return out


def decodable_size_profile(C: Iterable[Tuple[int, ...]], n: int) -> List[int]:
    prof = [0] * (n + 1)
    for E in decodable_erasure_subsets(C, n):
        prof[bin(E).count("1")] += 1
    return prof


def survival_probability(C: Iterable[Tuple[int, ...]], n: int, p: Fraction) -> Fraction:
    """Exact one-round survival under independent site erasure (prob p per site)."""
    p = Fraction(p)
    q = 1 - p
    total = Fraction(0)
    for E in decodable_erasure_subsets(C, n):
        k = bin(E).count("1")
        total += (p ** k) * (q ** (n - k))
    return total


def expected_rounds_to_extinction(C: Iterable[Tuple[int, ...]], n: int, p: Fraction) -> Fraction:
    s = survival_probability(C, n, p)
    if s >= 1:
        raise ValueError("survival=1: extinction not almost sure under model")
    return Fraction(1, 1) / (1 - s)


def adversarial_erasure_tolerance(C: Iterable[Tuple[int, ...]], n: int) -> int:
    """Largest t such that every erasure set of size <=t is uniquely decodable."""
    bad = difference_supports(C)
    if not bad:
        return n
    return min(bin(D).count("1") for D in bad) - 1


# ---------------------------------------------------------------------------
# local causal repair event complexity (declared pair-read one-site-write model)
# ---------------------------------------------------------------------------

def _valid_repair_linear_forms(C: FrozenSet[Tuple[int, ...]], n: int, i: int) -> FrozenSet[int]:
    """Bitmasks over survivors (all coords except i) of linear forms equal to x_i on C.

    Forms are represented as bitmasks over survivor positions 0..n-2 in index order.
    """
    surv = [j for j in range(n) if j != i]
    pos = {j: k for k, j in enumerate(surv)}
    # linear form l (bitmask) must satisfy parity(l & survivorbits) == c_i for each c
    valid = set()
    for l in range(1 << len(surv)):
        ok = True
        for c in C:
            parity = 0
            for j in surv:
                if (l >> pos[j]) & 1:
                    parity ^= c[j]
            if parity != c[i]:
                ok = False
                break
        if ok:
            valid.add(l)
    return frozenset(valid)


def minimal_repair_events_bfs(C: Iterable[Tuple[int, ...]], n: int, i: int) -> int:
    """Exact BFS for minimum pair-read one-site-write GF(2)-linear repair events.

    Sites j != i start holding basis forms (one per survivor); site i starts undefined.
    Each event reads at most two defined sites and writes one site with a copy or XOR.
    Goal: site i holds a linear form validly equal to x_i on all codewords in C.
    """
    C = frozenset(C)
    surv = [j for j in range(n) if j != i]
    pos = {j: k for k, j in enumerate(surv)}
    target = _valid_repair_linear_forms(C, n, i)
    # state: tuple of n entries; -1 for undefined, else bitmask over r survivors
    init: List[int] = []
    for j in range(n):
        init.append(-1 if j == i else (1 << pos[j]))
    start = tuple(init)
    if start[i] in target:
        return 0

    from collections import deque

    dq = deque([(start, 0)])
    seen = {start}
    while dq:
        state, d = dq.popleft()
        defined = [j for j, v in enumerate(state) if v != -1]
        # candidate values for write: copies of one defined site or xor of two
        candidates = set()
        for a in defined:
            candidates.add(state[a])
        for a_idx in range(len(defined)):
            for b_idx in range(a_idx, len(defined)):
                candidates.add(state[defined[a_idx]] ^ state[defined[b_idx]])
        for w in range(n):
            for val in candidates:
                if state[w] == val:
                    continue
                ns = list(state)
                ns[w] = val
                nst = tuple(ns)
                if nst[i] in target:
                    return d + 1
                if nst not in seen:
                    seen.add(nst)
                    dq.append((nst, d + 1))
    raise ValueError("no repair found")


# ---------------------------------------------------------------------------
# canonical example families
# ---------------------------------------------------------------------------

def repetition_code(n: int) -> FrozenSet[Tuple[int, ...]]:
    return frozenset({tuple([0] * n), tuple([1] * n)})


def even_parity_code(n: int) -> FrozenSet[Tuple[int, ...]]:
    return frozenset(t for t in product((0, 1), repeat=n) if sum(t) % 2 == 0)


def diagonal_matching(m: int) -> FrozenSet[Tuple[int, ...]]:
    return frozenset((i, i) for i in range(m))
