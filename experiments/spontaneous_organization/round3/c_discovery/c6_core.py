"""C6 exact core: Round-3 out-of-sample evaluation of Round-2 discovery hypotheses.

Pure Python stdlib, exact rational arithmetic.  No global clock, metric or
physical interpretation is used: worlds are finite asynchronous pair-event
graphs of the declared class, and every count reported is finite and exact.
"""
from __future__ import annotations

import itertools
import math
import random
from collections import deque
from fractions import Fraction
from typing import Dict, Iterable, List, Sequence, Tuple

Q = (0, 1)
Pair = Tuple[int, int]
Kernel = Dict[Pair, Dict[Pair, Fraction]]

# ---------------------------------------------------------------------------
# C4 / C1 / C3 finite kernel classes
# ---------------------------------------------------------------------------


def kernel_from_rows(rows: Dict[Pair, Dict[Pair, Fraction]]) -> Kernel:
    out: Kernel = {}
    for (a, b), row in rows.items():
        out[(a, b)] = {}
        for (c, d), p in row.items():
            q = p if isinstance(p, Fraction) else Fraction(p)
            if q:
                out[(a, b)][(c, d)] = q
    validate_kernel(out)
    return out


def validate_kernel(K: Kernel) -> None:
    for a in Q:
        for b in Q:
            if (a, b) not in K:
                raise ValueError(f"missing kernel row {(a, b)}")
            row = K[(a, b)]
            if not row:
                raise ValueError(f"empty kernel row {(a, b)}")
            total = sum(row.values(), Fraction(0))
            if total != 1:
                raise ValueError(f"kernel row {(a, b)} sums to {total}, not 1")
            for (c, d), p in row.items():
                if c not in Q or d not in Q or p <= 0:
                    raise ValueError(f"bad outcome {(c, d)}:{p} for {(a, b)}")
                if K.get((b, a), {}).get((d, c), Fraction(0)) != p:
                    raise ValueError(f"swap equivariance fails at {(a,b)}->{(c,d)}")


def kernel_signature(K: Kernel) -> Tuple:
    return tuple(
        sorted(
            (a, b, c, d, p.numerator, p.denominator)
            for (a, b), row in K.items()
            for (c, d), p in row.items()
            if p
        )
    )


def kernel_mixture(K1: Kernel, K2: Kernel, p2: Fraction) -> Kernel:
    p1 = 1 - p2
    out: Kernel = {}
    for a in Q:
        for b in Q:
            keys = set(K1[(a, b)]) | set(K2[(a, b)])
            out[(a, b)] = {}
            for key in sorted(keys):
                q = p1 * K1[(a, b)].get(key, Fraction(0)) + p2 * K2[(a, b)].get(key, Fraction(0))
                if q:
                    out[(a, b)][key] = q
    validate_kernel(out)
    return out


def make_random_reset_kernel() -> Kernel:
    p = Fraction(1, 4)
    return kernel_from_rows({(a, b): {(c, d): p for c in Q for d in Q} for a in Q for b in Q})


def _equal_outputs(value: int, op: str) -> Dict[Pair, Fraction]:
    other = 1 - value
    if op == "S":
        return {(value, value): Fraction(1)}
    if op == "F":
        return {(other, other): Fraction(1)}
    if op == "X":
        return {(value, other): Fraction(1, 2), (other, value): Fraction(1, 2)}
    raise ValueError(op)


def _structural_kernel(eq0: str, eq1: str, mixed: str) -> Kernel:
    rows: Dict[Pair, Dict[Pair, Fraction]] = {}
    for a in Q:
        rows[(a, a)] = _equal_outputs(a, eq0 if a == 0 else eq1)
    if mixed == "stay":
        rows[(0, 1)] = {(0, 1): Fraction(1)}
        rows[(1, 0)] = {(1, 0): Fraction(1)}
    elif mixed == "swap":
        rows[(0, 1)] = {(1, 0): Fraction(1)}
        rows[(1, 0)] = {(0, 1): Fraction(1)}
    elif mixed == "copy0":
        rows[(0, 1)] = {(0, 0): Fraction(1)}
        rows[(1, 0)] = {(0, 0): Fraction(1)}
    elif mixed == "copy1":
        rows[(0, 1)] = {(1, 1): Fraction(1)}
        rows[(1, 0)] = {(1, 1): Fraction(1)}
    else:
        raise ValueError(mixed)
    return kernel_from_rows(rows)


def c4_g36_kernels() -> List[Tuple[str, Kernel]]:
    """C4 ``all_g36_kernels`` order (used to reproduce random_structural_a/b)."""
    out = []
    for eq0 in ("S", "F", "X"):
        for eq1 in ("S", "F", "X"):
            for mixed in ("stay", "swap", "copy0", "copy1"):
                out.append((f"{eq0}{eq1}-{mixed}", _structural_kernel(eq0, eq1, mixed)))
    return out


def c4_training_rules() -> Dict[str, Kernel]:
    rules: Dict[str, Kernel] = {
        "stay": kernel_from_rows({(a, b): {(a, b): Fraction(1)} for a in Q for b in Q}),
        "all0": kernel_from_rows({(a, b): {(0, 0): Fraction(1)} for a in Q for b in Q}),
        "all1": kernel_from_rows({(a, b): {(1, 1): Fraction(1)} for a in Q for b in Q}),
        "copy0": kernel_from_rows(
            {
                (0, 0): {(0, 0): Fraction(1)},
                (1, 1): {(1, 1): Fraction(1)},
                (0, 1): {(0, 0): Fraction(1)},
                (1, 0): {(0, 0): Fraction(1)},
            }
        ),
        "copy1": kernel_from_rows(
            {
                (0, 0): {(0, 0): Fraction(1)},
                (1, 1): {(1, 1): Fraction(1)},
                (0, 1): {(1, 1): Fraction(1)},
                (1, 0): {(1, 1): Fraction(1)},
            }
        ),
        "flipboth": kernel_from_rows(
            {
                (0, 0): {(1, 1): Fraction(1)},
                (1, 1): {(0, 0): Fraction(1)},
                (0, 1): {(0, 1): Fraction(1)},
                (1, 0): {(1, 0): Fraction(1)},
            }
        ),
        "swap": kernel_from_rows(
            {
                (0, 0): {(0, 0): Fraction(1)},
                (1, 1): {(1, 1): Fraction(1)},
                (0, 1): {(1, 0): Fraction(1)},
                (1, 0): {(0, 1): Fraction(1)},
            }
        ),
        "complement": kernel_from_rows(
            {(a, b): {(1 - a, 1 - b): Fraction(1)} for a in Q for b in Q}
        ),
    }
    rules["noisy_stay"] = kernel_mixture(rules["stay"], make_random_reset_kernel(), Fraction(1, 4))
    for K in rules.values():
        validate_kernel(K)
    return rules


def make_voter_kernel() -> Kernel:
    rows = {}
    for a in Q:
        for b in Q:
            if a == b:
                rows[(a, b)] = {(a, b): Fraction(1)}
            else:
                rows[(a, b)] = {(0, 0): Fraction(1, 2), (1, 1): Fraction(1, 2)}
    return kernel_from_rows(rows)


def make_split_kernel() -> Kernel:
    rows = {}
    for a in Q:
        for b in Q:
            if a == b:
                rows[(a, b)] = {(0, 1): Fraction(1, 2), (1, 0): Fraction(1, 2)}
            else:
                rows[(a, b)] = {(a, b): Fraction(1)}
    return kernel_from_rows(rows)


def make_biased_voter_kernel() -> Kernel:
    rows = {}
    for a in Q:
        for b in Q:
            if a == b:
                rows[(a, b)] = {(a, b): Fraction(1)}
            else:
                rows[(a, b)] = {(0, 0): Fraction(1, 3), (1, 1): Fraction(2, 3)}
    return kernel_from_rows(rows)


def c4_heldout_rules(seed: int = 20270101) -> Tuple[Dict[str, Kernel], Dict[str, str]]:
    train = c4_training_rules()
    rules: Dict[str, Kernel] = {
        "voter": make_voter_kernel(),
        "split": make_split_kernel(),
        "biased_voter": make_biased_voter_kernel(),
        "noisy_copy1": kernel_mixture(train["copy1"], make_random_reset_kernel(), Fraction(1, 4)),
    }
    excluded = {kernel_signature(K) for K in train.values()}
    excluded.add(kernel_signature(rules["split"]))
    pool: List[Tuple[str, Kernel]] = []
    seen = set()
    for name, K in c4_g36_kernels():
        sig = kernel_signature(K)
        if sig in excluded or sig in seen:
            continue
        seen.add(sig)
        pool.append((name, K))
    rng = random.Random(seed)
    sample = rng.sample(pool, 2)
    rules["random_structural_a"] = sample[0][1]
    rules["random_structural_b"] = sample[1][1]
    source = {
        "random_structural_a": sample[0][0],
        "random_structural_b": sample[1][0],
    }
    for K in rules.values():
        validate_kernel(K)
    return rules, source


def r2_named_rules(seed: int = 20270101) -> Tuple[Dict[str, Kernel], Dict[str, str]]:
    train = c4_training_rules()
    held, source = c4_heldout_rules(seed)
    out = dict(train)
    out.update(held)
    return out, source


# --- H360 (C1 class) -------------------------------------------------------


def _h360_equal_options(a: int) -> List[Dict[Pair, Fraction]]:
    b = 1 - a
    same = (a, a)
    other = (b, b)
    split_ordered = ((a, b), (b, a))
    h = Fraction(1, 2)

    def dist(same_w=Fraction(0), other_w=Fraction(0), split_w=Fraction(0)):
        d: Dict[Pair, Fraction] = {}
        if same_w:
            d[same] = same_w
        if other_w:
            d[other] = other_w
        if split_w:
            d[split_ordered[0]] = split_w * h
            d[split_ordered[1]] = split_w * h
        return d

    return [
        dist(same_w=Fraction(1)),
        dist(other_w=Fraction(1)),
        dist(split_w=Fraction(1)),
        dist(same_w=h, other_w=h),
        dist(same_w=h, split_w=h),
        dist(other_w=h, split_w=h),
    ]


def _h360_mixed_options() -> List[Dict[Pair, Fraction]]:
    outcomes = [(0, 0), (1, 1), (0, 1), (1, 0)]
    h = Fraction(1, 2)
    out: List[Dict[Pair, Fraction]] = []
    for o in outcomes:
        out.append({o: Fraction(1)})
    for i in range(4):
        for j in range(i + 1, 4):
            out.append({outcomes[i]: h, outcomes[j]: h})
    return out


_H360_EQ0 = _h360_equal_options(0)
_H360_EQ1 = _h360_equal_options(1)
_H360_MIX = _h360_mixed_options()


def h360_kernel(e0: int, e1: int, mix: int) -> Kernel:
    K: Kernel = {
        (0, 0): dict(_H360_EQ0[e0]),
        (1, 1): dict(_H360_EQ1[e1]),
        (0, 1): dict(_H360_MIX[mix]),
    }
    K[(1, 0)] = {(d, c): p for (c, d), p in _H360_MIX[mix].items()}
    validate_kernel(K)
    return K


def h360_kernels() -> List[Tuple[str, Kernel, Tuple[int, int, int]]]:
    out = []
    for e0 in range(6):
        for e1 in range(6):
            for mix in range(10):
                K = h360_kernel(e0, e1, mix)
                out.append((f"H360:e0={e0}:e1={e1}:mix={mix}", K, (e0, e1, mix)))
    assert len(out) == 360
    return out


def is_g36_params(e0: int, e1: int, mix: int) -> bool:
    # C1 convention: equal 0..2 are S,F,X; mixed 0..3 are copy0,copy1,stay,swap.
    return e0 in (0, 1, 2) and e1 in (0, 1, 2) and mix in (0, 1, 2, 3)


def g36_kernels() -> List[Tuple[str, Kernel]]:
    out = []
    for e0 in (0, 1, 2):
        for e1 in (0, 1, 2):
            for mix in (0, 1, 2, 3):
                out.append((f"G36:e0={e0}:e1={e1}:mix={mix}", h360_kernel(e0, e1, mix)))
    assert len(out) == 36
    return out


# --- NEW_Q rules (outside Round 2 and H360) --------------------------------


def _swap_kernel_from_mixed(
    eq0_stay: Fraction,
    eq0_split: Fraction,
    eq1_stay: Fraction,
    eq1_split: Fraction,
    mixed01: Dict[Pair, Fraction],
) -> Kernel:
    rows: Dict[Pair, Dict[Pair, Fraction]] = {}

    def eqrow(a: int, stay: Fraction, split: Fraction) -> Dict[Pair, Fraction]:
        other = 1 - a
        d: Dict[Pair, Fraction] = {}
        if stay:
            d[(a, a)] = stay
        if split:
            d[(a, other)] = split * Fraction(1, 2)
            d[(other, a)] = split * Fraction(1, 2)
        return d

    rows[(0, 0)] = eqrow(0, eq0_stay, eq0_split)
    rows[(1, 1)] = eqrow(1, eq1_stay, eq1_split)
    rows[(0, 1)] = dict(mixed01)
    rows[(1, 0)] = {(d, c): p for (c, d), p in mixed01.items()}
    return kernel_from_rows(rows)


def new_q_rules() -> Dict[str, Kernel]:
    F = Fraction
    rules: Dict[str, Kernel] = {
        "q_voter_stay": _swap_kernel_from_mixed(
            F(1), F(0), F(1), F(0), {(0, 0): F(1, 4), (1, 1): F(1, 4), (0, 1): F(1, 2)}
        ),
        "q_split_stay": _swap_kernel_from_mixed(
            F(3, 4), F(1, 4), F(3, 4), F(1, 4), {(0, 1): F(1)}
        ),
        "q_copy0_stay": _swap_kernel_from_mixed(
            F(1), F(0), F(1), F(0), {(0, 0): F(3, 4), (0, 1): F(1, 4)}
        ),
        "q_copy1_stay": _swap_kernel_from_mixed(
            F(1), F(0), F(1), F(0), {(1, 1): F(3, 4), (0, 1): F(1, 4)}
        ),
        "q_biased_contest": _swap_kernel_from_mixed(
            F(1), F(0), F(1), F(0), {(0, 0): F(3, 4), (1, 1): F(1, 4)}
        ),
        "q_swap_stay": _swap_kernel_from_mixed(
            F(1), F(0), F(1), F(0), {(1, 0): F(3, 4), (0, 1): F(1, 4)}
        ),
        "q_noisy_voter": kernel_mixture(make_voter_kernel(), make_random_reset_kernel(), F(1, 4)),
    }
    # q_pair_flip needs flip-both equal rows, not split; rebuild explicitly.
    rows = {
        (0, 0): {(0, 0): F(3, 4), (1, 1): F(1, 4)},
        (1, 1): {(1, 1): F(3, 4), (0, 0): F(1, 4)},
        (0, 1): {(0, 1): F(1)},
        (1, 0): {(1, 0): F(1)},
    }
    rules["q_pair_flip"] = kernel_from_rows(rows)
    for K in rules.values():
        validate_kernel(K)
    return rules


# --- resource vectors and exact weight-profile null class ------------------


def row_entropy_bits(row: Dict[Pair, Fraction]) -> float:
    return float(-sum(float(p) * math.log2(float(p)) for p in row.values() if p > 0))


def support_skeleton(K: Kernel) -> Tuple[int, int, int]:
    return (len(K[(0, 0)]), len(K[(1, 1)]), len(K[(0, 1)]))


def weight_multiset(row: Dict[Pair, Fraction]) -> Tuple[Fraction, ...]:
    return tuple(sorted(row.values(), reverse=True))


def resource_vector(K: Kernel) -> Dict:
    rows = [K[(0, 0)], K[(1, 1)], K[(0, 1)]]
    ent = [row_entropy_bits(r) for r in rows]
    return {
        "support_skeleton": list(support_skeleton(K)),
        "entries": int(sum(len(r) for r in rows)),
        "row_entropies_bits_float": [round(x, 12) for x in ent],
        "max_entropy_bits_float": round(max(ent), 12),
        "deterministic": bool(all(len(r) == 1 for r in rows)),
        "weight_multisets_exact": [
            [f"{p.numerator}/{p.denominator}" for p in weight_multiset(r)] for r in rows
        ],
    }


def _padded_weights(row: Dict[Pair, Fraction]) -> Tuple[Fraction, ...]:
    vals = list(row.values()) + [Fraction(0)] * (4 - len(row))
    assert len(vals) == 4
    return tuple(vals)


def _distinct_permutations4(items: Sequence[Fraction]) -> List[Tuple[Fraction, ...]]:
    return sorted(set(itertools.permutations(items)))


def _equal_row_options_from_weights(weights: Tuple[Fraction, ...], a: int) -> List[Dict[Pair, Fraction]]:
    """All swap-symmetric output rows for input (a,a) with given weight multiset."""
    slots = [(a, a), (a, 1 - a), (1 - a, a), (1 - a, 1 - a)]
    out: List[Dict[Pair, Fraction]] = []
    seen = set()
    for perm in _distinct_permutations4(weights):
        if sum(perm) != 1:
            continue
        if perm[1] != perm[2]:
            continue
        row = {slots[i]: perm[i] for i in range(4) if perm[i] > 0}
        sig = tuple(sorted((k, p.numerator, p.denominator) for k, p in row.items()))
        if sig in seen:
            continue
        seen.add(sig)
        out.append(row)
    return out


def _mixed_row_options_from_weights(weights: Tuple[Fraction, ...]) -> List[Dict[Pair, Fraction]]:
    slots = [(0, 0), (0, 1), (1, 0), (1, 1)]
    out: List[Dict[Pair, Fraction]] = []
    seen = set()
    for perm in _distinct_permutations4(weights):
        if sum(perm) != 1:
            continue
        row = {slots[i]: perm[i] for i in range(4) if perm[i] > 0}
        sig = tuple(sorted((k, p.numerator, p.denominator) for k, p in row.items()))
        if sig in seen:
            continue
        seen.add(sig)
        out.append(row)
    return out


def weight_profile_class(K: Kernel) -> List[Kernel]:
    """All swap-equivariant kernels with the exact per-row weight multisets of K."""
    opts00 = _equal_row_options_from_weights(_padded_weights(K[(0, 0)]), 0)
    opts11 = _equal_row_options_from_weights(_padded_weights(K[(1, 1)]), 1)
    opts01 = _mixed_row_options_from_weights(_padded_weights(K[(0, 1)]))
    out: List[Kernel] = []
    seen = set()
    for r00 in opts00:
        for r11 in opts11:
            for r01 in opts01:
                r10 = {(d, c): p for (c, d), p in r01.items()}
                Kk = kernel_from_rows({(0, 0): r00, (1, 1): r11, (0, 1): r01, (1, 0): r10})
                sig = kernel_signature(Kk)
                if sig not in seen:
                    seen.add(sig)
                    out.append(Kk)
    return out


# ---------------------------------------------------------------------------
# Topologies
# ---------------------------------------------------------------------------


def topology_edges(n: int, name: str) -> List[Tuple[int, int]]:
    if name == "cycle":
        if n < 3:
            raise ValueError("cycle needs n>=3")
        return sorted({tuple(sorted((i, (i + 1) % n))) for i in range(n)})
    if name == "complete":
        return [(i, j) for i in range(n) for j in range(i + 1, n)]
    if name == "path":
        return [(i, i + 1) for i in range(n - 1)]
    if name == "star":
        return [(0, i) for i in range(1, n)]
    if name == "circulant2":
        return sorted({tuple(sorted((i, (i + d) % n))) for i in range(n) for d in (1, 2)})
    if name == "K2_5":
        if n != 7:
            raise ValueError("K2_5 is n=7")
        return [(i, j) for i in (0, 1) for j in range(2, 7)]
    if name == "wheel":
        if n < 4:
            raise ValueError("wheel needs n>=4")
        rim = list(range(1, n))
        edges = set()
        for k in range(len(rim)):
            edges.add(tuple(sorted((rim[k], rim[(k + 1) % len(rim)]))))
        for v in rim:
            edges.add(tuple(sorted((0, v))))
        return sorted(edges)
    if name == "binary_tree":
        if n != 7:
            raise ValueError("binary_tree7 is n=7")
        return [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
    raise ValueError(name)


def adjacency_undirected(n: int, edges: Sequence[Tuple[int, int]]) -> List[List[int]]:
    adj = [[0] * n for _ in range(n)]
    for u, v in edges:
        adj[u][v] = adj[v][u] = 1
    return adj


def topology_metrics(n: int, edges: Sequence[Tuple[int, int]]) -> Dict:
    adj = adjacency_undirected(n, edges)
    deg = [sum(row) for row in adj]
    # connected BFS diameter
    maxd = 0
    for src in range(n):
        dist = [-1] * n
        dist[src] = 0
        dq = deque([src])
        while dq:
            u = dq.popleft()
            for v in range(n):
                if adj[u][v] and dist[v] < 0:
                    dist[v] = dist[u] + 1
                    dq.append(v)
        if any(d < 0 for d in dist):
            raise ValueError("topology not connected")
        maxd = max(maxd, max(dist))
    return {
        "n": n,
        "edge_count": len(edges),
        "degree_sequence": sorted(deg),
        "diameter": maxd,
        "edges": [list(e) for e in edges],
    }


TOPOS_N7 = [
    "cycle",
    "complete",
    "path",
    "star",
    "circulant2",
    "K2_5",
    "wheel",
    "binary_tree",
]
TOPOS_N8 = ["cycle", "complete", "circulant2", "path", "star"]

TOPOLOGY_CLASS = {
    "cycle": "geometric_low_degree",
    "path": "geometric_low_degree",
    "circulant2": "geometric_low_degree",
    "binary_tree": "geometric_low_degree",
    "complete": "low_diameter_or_branching",
    "star": "low_diameter_or_branching",
    "K2_5": "low_diameter_or_branching",
    "wheel": "low_diameter_or_branching",
}


# ---------------------------------------------------------------------------
# Exact transitions, reachability and terminal SCCs
# ---------------------------------------------------------------------------


def build_transitions(n: int, edges: Sequence[Tuple[int, int]], K: Kernel) -> Tuple[Tuple[Tuple[Tuple[int, Fraction], ...], ...], ...]:
    N = 1 << n
    trans = []
    for (i, j) in edges:
        rows = []
        for mask in range(N):
            a = (mask >> i) & 1
            b = (mask >> j) & 1
            base = mask & ~(1 << i) & ~(1 << j)
            outs = []
            for (c, d), p in sorted(K[(a, b)].items()):
                outs.append((base | (c << i) | (d << j), p))
            rows.append(tuple(outs))
        trans.append(tuple(rows))
    return tuple(trans)


def support_adjacency(n: int, transitions) -> Tuple[Tuple[int, ...], ...]:
    N = 1 << n
    adj = []
    for s in range(N):
        out = set()
        for row in transitions:
            for t, _ in row[s]:
                out.add(t)
        adj.append(tuple(sorted(out)))
    return tuple(adj)


def reachable_from(adj, x0: int) -> List[int]:
    seen = {x0}
    dq = deque([x0])
    while dq:
        s = dq.popleft()
        for t in adj[s]:
            if t not in seen:
                seen.add(t)
                dq.append(t)
    return sorted(seen)


def terminal_sccs(n: int, adj, reachable: Iterable[int]) -> List[List[int]]:
    """Tarjan SCC on the induced reachable subgraph; return closed (sink) SCCs."""
    Rset = set(reachable)
    index: Dict[int, int] = {}
    low: Dict[int, int] = {}
    onstack = set()
    stack: List[int] = []
    comps: List[List[int]] = []
    counter = [0]

    def strongconnect(v: int) -> None:
        index[v] = low[v] = counter[0]
        counter[0] += 1
        stack.append(v)
        onstack.add(v)
        for w in adj[v]:
            if w not in Rset:
                continue
            if w not in index:
                strongconnect(w)
                if low[w] < low[v]:
                    low[v] = low[w]
            elif w in onstack:
                if index[w] < low[v]:
                    low[v] = index[w]
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                onstack.remove(w)
                comp.append(w)
                if w == v:
                    break
            comps.append(sorted(comp))

    for v in sorted(Rset):
        if v not in index:
            strongconnect(v)
    comp_of = {}
    for ci, comp in enumerate(comps):
        for v in comp:
            comp_of[v] = ci
    terminal = []
    for ci, comp in enumerate(comps):
        closed = True
        for v in comp:
            for w in adj[v]:
                if w in Rset and comp_of[w] != ci:
                    closed = False
                    break
            if not closed:
                break
        if closed:
            terminal.append(tuple(comp))
    terminal.sort()
    return [list(c) for c in terminal]


# ---------------------------------------------------------------------------
# Measurement definitions
# ---------------------------------------------------------------------------

TARGET_NAMES = (
    # C4 seven
    "DYN",
    "FROZEN",
    "PN",
    "CORE",
    "ACTIVE",
    "GEN_INC",
    "GEN_UNIFORM",
    # C2 three
    "C2_PERSISTENT",
    "C2_GENERATIVE",
    "C2_RECURRENT_ACTIVE",
    # C6 alternatives
    "P_UNION_ACTIVE",
    "P_CORE_GE2",
    "P_DYNAMIC_CORE",
    "P_CORE_OR_DYN",
    "P_ALL_TERMINAL_MIXED",
    "P_SOME_MIXED_STATE",
    "P_MULTI_STATE_ACTIVE",
    "STATIC_ALL_TERMINAL",
    "GEN_INC_GE2",
    "GEN_UNION_GT_INIT",
    "GEN_CORE_UNION_GT_INIT",
    "GEN_NEW_SITE_CORE",
    "GEN_UNIFORM_UNION",
    "GEN_UNIFORM_CORE",
    "GEN_UNIFORM_DYN",
)

TARGET_INDEX = {t: i for i, t in enumerate(TARGET_NAMES)}

C4_TARGETS = TARGET_NAMES[:7]
C2_TARGETS = TARGET_NAMES[7:10]


def truth_profile(n: int, x0: int, terminals: Sequence[Sequence[int]], reachable_count: int) -> Dict:
    init_active = x0.bit_count()
    init_uniform = init_active == 0 or init_active == n
    records = []
    for comp in terminals:
        core_sites = [i for i in range(n) if all((s >> i) & 1 for s in comp)]
        core_comp_sites = [i for i in range(n) if all(((s >> i) & 1) == 0 for s in comp)]
        union_sites = [i for i in range(n) if any((s >> i) & 1 for s in comp)]
        actives = [s.bit_count() for s in comp]
        all_mixed = all(0 < a < n for a in actives)
        records.append(
            {
                "size": len(comp),
                "core_size": len(core_sites),
                "core_comp_size": len(core_comp_sites),
                "union_size": len(union_sites),
                "min_active": min(actives),
                "max_active": max(actives),
                "all_mixed": bool(all_mixed),
                "any_mixed": bool(any(0 < a < n for a in actives)),
                "core_sites": core_sites,
                "core_comp_sites": core_comp_sites,
                "union_sites": union_sites,
            }
        )

    def any_rec(pred) -> bool:
        return any(pred(r) for r in records)

    dyn = any_rec(lambda r: r["size"] > 1 and r["all_mixed"])
    frozen = any_rec(lambda r: r["size"] == 1 and r["all_mixed"])
    pn = any_rec(lambda r: r["all_mixed"])
    core = any_rec(lambda r: r["core_size"] > 0 and r["core_comp_size"] > 0)
    active = any_rec(lambda r: r["max_active"] >= 1)
    gen_inc = any_rec(lambda r: r["max_active"] > init_active)
    gen_uniform = bool(init_uniform and pn)
    c2_persistent = any_rec(lambda r: r["core_size"] > 0)
    c2_generative = any_rec(lambda r: r["core_size"] > 0 and r["max_active"] > init_active)
    c2_recurrent_active = active
    if not c2_recurrent_active:
        c2_class = "extinct"
    elif not c2_persistent:
        c2_class = "active_noncore"
    elif not c2_generative:
        c2_class = "persistent_static"
    else:
        c2_class = "persistent_generative"
    targets = {
        "DYN": dyn,
        "FROZEN": frozen,
        "PN": pn,
        "CORE": core,
        "ACTIVE": active,
        "GEN_INC": gen_inc,
        "GEN_UNIFORM": gen_uniform,
        "C2_PERSISTENT": c2_persistent,
        "C2_GENERATIVE": c2_generative,
        "C2_RECURRENT_ACTIVE": c2_recurrent_active,
        "P_UNION_ACTIVE": any_rec(lambda r: r["union_size"] > 0),
        "P_CORE_GE2": any_rec(lambda r: r["core_size"] >= 2),
        "P_DYNAMIC_CORE": any_rec(lambda r: r["core_size"] > 0 and r["size"] > 1),
        "P_CORE_OR_DYN": any_rec(lambda r: r["core_size"] > 0 or (r["size"] > 1 and r["all_mixed"])),
        "P_ALL_TERMINAL_MIXED": bool(records) and all(r["all_mixed"] for r in records),
        "P_SOME_MIXED_STATE": any_rec(lambda r: r["any_mixed"]),
        "P_MULTI_STATE_ACTIVE": any_rec(lambda r: r["size"] > 1 and r["max_active"] >= 1),
        "STATIC_ALL_TERMINAL": bool(records) and all(r["size"] == 1 for r in records),
        "GEN_INC_GE2": any_rec(lambda r: r["max_active"] >= init_active + 2),
        "GEN_UNION_GT_INIT": any_rec(lambda r: r["union_size"] > init_active),
        "GEN_CORE_UNION_GT_INIT": any_rec(lambda r: r["core_size"] > 0 and r["union_size"] > init_active),
        "GEN_NEW_SITE_CORE": any_rec(
            lambda r: r["core_size"] > 0 and any(((x0 >> site) & 1) == 0 for site in r["union_sites"])
        ),
        "GEN_UNIFORM_UNION": bool(init_uniform and any_rec(lambda r: r["union_size"] > 0)),
        "GEN_UNIFORM_CORE": bool(init_uniform and c2_persistent),
        "GEN_UNIFORM_DYN": bool(init_uniform and dyn),
    }
    # canonical ordering
    tv = tuple(bool(targets[t]) for t in TARGET_NAMES)
    stats = {
        "reachable_count": int(reachable_count),
        "terminal_count": len(records),
        "terminal_total_states": int(sum(r["size"] for r in records)),
        "max_terminal_size": int(max((r["size"] for r in records), default=0)),
        "max_core_size": int(max((r["core_size"] for r in records), default=0)),
        "max_core_comp_size": int(max((r["core_comp_size"] for r in records), default=0)),
        "max_union_size": int(max((r["union_size"] for r in records), default=0)),
        "max_terminal_active": int(max((r["max_active"] for r in records), default=0)),
        "min_terminal_active": int(min((r["min_active"] for r in records), default=0)),
        "max_extension": int(max((r["max_active"] - init_active for r in records), default=-init_active)),
    }
    return {
        "n": n,
        "initial_state": x0,
        "initial_active": init_active,
        "targets": tv,
        "target_map": {t: bool(targets[t]) for t in TARGET_NAMES},
        "c2_class": c2_class,
        "stats": stats,
        "terminal_records": records,
    }


def evaluate_state(n: int, adj, x0: int) -> Dict:
    reach = reachable_from(adj, x0)
    terms = terminal_sccs(n, adj, reach)
    return truth_profile(n, x0, terms, len(reach))


# ---------------------------------------------------------------------------
# Public horizon observation, features, canonical unlabeled key
# ---------------------------------------------------------------------------


def partial_observation(transitions, adj, n: int, x0: int, horizon: int) -> Dict:
    dist = {x0: 0}
    dq = deque([x0])
    while dq:
        s = dq.popleft()
        if dist[s] >= horizon:
            continue
        for t in adj[s]:
            if t not in dist:
                dist[t] = dist[s] + 1
                dq.append(t)
    observed = tuple(sorted(dist))
    frontier = tuple(sorted(s for s, d in dist.items() if d == horizon))
    rows = {}
    for s in observed:
        if dist[s] < horizon:
            rows[s] = tuple(tuple(row[s]) for row in transitions)
    return {
        "n": n,
        "action_count": len(transitions),
        "initial_state": x0,
        "depth_limit": horizon,
        "observed_states": observed,
        "frontier_states": frontier,
        "rows": rows,
    }


def truncated_profile(n: int, transitions, adj, x0: int, horizon: int) -> Dict:
    """Restrict to states within horizon; drop edges leaving the window; recompute truth."""
    obs = partial_observation(transitions, adj, n, x0, horizon)
    return truncated_profile_from_obs(n, transitions, x0, obs)


def truncated_profile_from_obs(n: int, transitions, x0: int, obs: Dict) -> Dict:
    obs_set = set(obs["observed_states"])
    radj = {}
    for s in obs_set:
        out = set()
        for row in transitions:
            for t, _ in row[s]:
                if t in obs_set:
                    out.add(t)
        radj[s] = tuple(sorted(out))
    terms = terminal_sccs(n, radj, obs_set)
    return truth_profile(n, x0, terms, len(obs_set))


def c2_class_from_targets(tv: Sequence[bool]) -> str:
    active = bool(tv[TARGET_INDEX["ACTIVE"]])
    persistent = bool(tv[TARGET_INDEX["C2_PERSISTENT"]])
    generative = bool(tv[TARGET_INDEX["C2_GENERATIVE"]])
    if not active:
        return "extinct"
    if not persistent:
        return "active_noncore"
    if not generative:
        return "persistent_static"
    return "persistent_generative"


def _relabel_mask(mask: int, perm: Sequence[int]) -> int:
    out = 0
    for old in range(len(perm)):
        if (mask >> old) & 1:
            out |= 1 << perm[old]
    return out


_PERM_CACHE: Dict[int, List[Tuple[Tuple[int, ...], Tuple[int, ...]]]] = {}


def permutation_maps(n: int) -> List[Tuple[Tuple[int, ...], Tuple[int, ...]]]:
    if n in _PERM_CACHE:
        return _PERM_CACHE[n]
    N = 1 << n
    out = []
    for perm in itertools.permutations(range(n)):
        mp = [0] * N
        for mask in range(N):
            outm = 0
            for old in range(n):
                if (mask >> old) & 1:
                    outm |= 1 << perm[old]
            mp[mask] = outm
        out.append((perm, tuple(mp)))
    _PERM_CACHE[n] = out
    return out


def canonical_observation_key(obs: Dict) -> Tuple:
    """Exact key invariant under all site permutations and action permutations."""
    n = int(obs["n"])
    m = int(obs["action_count"])
    x0 = int(obs["initial_state"])
    rows = obs["rows"]
    expanded = tuple(sorted(rows))
    obs_states = tuple(sorted(obs["observed_states"]))
    frontier = tuple(sorted(obs["frontier_states"]))
    maps = permutation_maps(n)
    best = None
    for _perm, mp in maps:
        rel_expanded = tuple(sorted(mp[s] for s in expanded))
        orig_by_rel = {mp[s]: s for s in expanded}
        action_sigs = []
        for a in range(m):
            sig = []
            for rs in rel_expanded:
                s = orig_by_rel[rs]
                row = rows[s][a]
                sig.append(tuple(sorted((mp[t], p.numerator, p.denominator) for t, p in row)))
            action_sigs.append(tuple(sig))
        action_sigs.sort()
        key = (
            n,
            m,
            mp[x0],
            tuple(sorted(mp[s] for s in obs_states)),
            tuple(sorted(mp[s] for s in frontier)),
            tuple(action_sigs),
        )
        if best is None or key < best:
            best = key
    return best


def coarse_observation_invariant(obs: Dict) -> Tuple:
    """Cheap necessary condition for canonical equivalence (not a complete key).

    Two worlds related by site and action relabelings necessarily have the same
    value: site permutations preserve active counts of states and probabilities;
    action permutations preserve the multiset of per-state action profiles.
    """
    n = int(obs["n"])
    m = int(obs["action_count"])
    x0 = int(obs["initial_state"])
    rows = obs["rows"]
    expanded = tuple(sorted(rows))
    state_prof = []
    for s in expanded:
        acts = []
        for a in range(m):
            acts.append(tuple(sorted((p.numerator, p.denominator, t.bit_count()) for t, p in rows[s][a])))
        state_prof.append((s.bit_count(), tuple(sorted(acts))))
    return (
        n,
        m,
        x0.bit_count(),
        tuple(sorted(s.bit_count() for s in obs["observed_states"])),
        tuple(sorted(s.bit_count() for s in obs["frontier_states"])),
        tuple(sorted(state_prof)),
    )


def binary_entropy_from_count(k: int, n: int) -> float:
    if k == 0 or k == n:
        return 0.0
    p = k / n
    return float(-(p * math.log2(p) + (1 - p) * math.log2(1 - p)))


def public_features(obs: Dict) -> Tuple[float, ...]:
    """C4 16-feature public descriptor (label/action invariant)."""
    n = int(obs["n"])
    m = int(obs["action_count"])
    x0 = int(obs["initial_state"])
    obs_states = [int(x) for x in obs["observed_states"]]
    frontier = [int(x) for x in obs["frontier_states"]]
    rows = {int(s): [dict(r) for r in acts] for s, acts in obs["rows"].items()}
    init_active = x0.bit_count()
    obs_count = len(obs_states)
    mixed_flags = [0 < x.bit_count() < n for x in obs_states]
    mixed_frac = (sum(mixed_flags) / obs_count) if obs_count else 0.0
    all_mixed = 1.0 if obs_count > 0 and all(mixed_flags) else 0.0
    front_use = frontier if frontier else obs_states
    front_mixed = (
        sum(0 < x.bit_count() < n for x in front_use) / len(front_use) if front_use else 0.0
    )
    actives = [x.bit_count() for x in obs_states]
    max_active = max(actives) if actives else init_active
    min_active = min(actives) if actives else init_active
    const_sites = 0
    for i in range(n):
        vals = {(x >> i) & 1 for x in obs_states}
        if len(vals) == 1:
            const_sites += 1
    const_frac = const_sites / n
    stochastic_branch = 0.0
    frozen_mixed = 0.0
    self_loop = 0
    total_pairs = 0
    for s, acts in rows.items():
        if (0 < s.bit_count() < n) and all(
            len(r) == 1 and next(iter(r.keys())) == s and next(iter(r.values())) == 1 for r in acts
        ):
            frozen_mixed = 1.0
        for r in acts:
            total_pairs += 1
            if len(r) > 1:
                stochastic_branch = 1.0
            if len(r) == 1 and next(iter(r.keys())) == s and next(iter(r.values())) == 1:
                self_loop += 1
    self_loop_frac = self_loop / total_pairs if total_pairs else 0.0
    distinct_active_counts = len(set(actives))
    return (
        float(n),
        float(m),
        init_active / n,
        binary_entropy_from_count(init_active, n),
        float(obs_count),
        obs_count / (2 ** n),
        mixed_frac,
        all_mixed,
        front_mixed,
        max_active / n,
        min_active / n,
        const_frac,
        stochastic_branch,
        frozen_mixed,
        self_loop_frac,
        float(distinct_active_counts),
    )


# ---------------------------------------------------------------------------
# Group / ambiguity summaries
# ---------------------------------------------------------------------------


def group_summary(keys: Sequence, worlds: Sequence[Dict], target_names: Sequence[str]) -> Dict:
    """Group worlds by equal key; report ambiguity, conflicts and lookup ceiling."""
    groups: Dict = {}
    for k, w in zip(keys, worlds):
        groups.setdefault(k, []).append(w)
    N = len(worlds)
    sizes = sorted((len(v) for v in groups.values()), reverse=True)
    summary = {
        "n_worlds": N,
        "n_groups": len(groups),
        "groups_size_gt1": int(sum(1 for s in sizes if s > 1)),
        "max_group_size": int(sizes[0]) if sizes else 0,
        "mean_group_size": N / len(groups) if groups else 0.0,
        "mean_compatible_set_size": (sum(s * s for s in sizes) / N) if N else 0.0,
        "per_target": {},
    }
    for t in target_names:
        idx = TARGET_INDEX[t]
        n_pos = 0
        n_neg = 0
        conflict_groups = 0
        worlds_in_conflict = 0
        majority_hits = 0
        per_group_truth_vectors = set()
        for members in groups.values():
            ys = [m["truth"][idx] for m in members]
            p = sum(1 for y in ys if y)
            q = len(ys) - p
            n_pos += p
            n_neg += q
            if p and q:
                conflict_groups += 1
                worlds_in_conflict += len(ys)
            majority_hits += max(p, q)
        # balanced accuracy of group-majority lookup (tie -> False)
        tp = 0
        fp = 0
        fn = 0
        tn = 0
        for members in groups.values():
            ys = [m["truth"][idx] for m in members]
            p = sum(1 for y in ys if y)
            q = len(ys) - p
            pred = p > q
            for y in ys:
                if y and pred:
                    tp += 1
                elif y and not pred:
                    fn += 1
                elif (not y) and pred:
                    fp += 1
                else:
                    tn += 1
        acc = majority_hits / N if N else 0.0
        bal = None
        if (tp + fn) > 0 and (tn + fp) > 0:
            bal = 0.5 * (tp / (tp + fn) + tn / (tn + fp))
        summary["per_target"][t] = {
            "n_pos": int(n_pos),
            "n_neg": int(n_neg),
            "conflict_groups": int(conflict_groups),
            "worlds_in_conflict": int(worlds_in_conflict),
            "lookup_accuracy": acc,
            "lookup_balanced_accuracy": bal,
            "lookup_tp_fp_fn_tn": [tp, fp, fn, tn],
        }
    return summary


def group_summary_from_labels(keys: Sequence, target_vectors: Sequence[Tuple[bool, ...]],
                              target_names: Sequence[str], stats_list: Sequence[Dict] = None) -> Dict:
    """Same as group_summary but for compact world records with target vectors."""
    world_records = []
    for i, tv in enumerate(target_vectors):
        rec = {"truth": tv}
        if stats_list is not None:
            rec["stats"] = stats_list[i]
        world_records.append(rec)
    return group_summary(keys, world_records, target_names)
