"""Exact finite semantics for homogeneous pair-event universes (Lane A prototype).

A universe U = (V, E, Q, K, pi_E, mu_0):
  * V is a finite set of n interchangeable components.
  * E is a declared supplied interaction-index set (subset of unordered pairs).
  * Q is a finite local state set.
  * K is a swap-equivariant local pair kernel on Q x Q.  No component name,
    site index, root, developmental order or role may occur in K.
  * pi_E is the event distribution on E (uniform unless explicitly declared).
  * mu_0 is an initial distribution on Q^V.

Time is the event index.  There is no global synchronous update and no primitive
physical clock.  Two event words differing by adjacent swaps of disjoint pairs
are causally equivalent (Mazurkiewicz trace) because disjoint pair updates
commute.

All probabilities are exact Fractions when enumerated (converted to float only
for dense linear algebra).  Nothing here assumes a target pattern or named roles.
"""

from __future__ import annotations

import itertools
import math
from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import networkx as nx
import numpy as np

State = Tuple[int, ...]
Edge = Tuple[int, int]
Kernel = Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]


# ---------------------------------------------------------------------------
# Kernels
# ---------------------------------------------------------------------------

def validate_kernel(Q: Sequence[int], K: Kernel) -> None:
    """Check row sums and swap equivariance K((a,b),(c,d))=K((b,a),(d,c))."""
    Q = tuple(Q)
    for a in Q:
        for b in Q:
            row = K.get((a, b), {})
            total = sum(row.values())
            if total != 1:
                raise ValueError(f"K({a},{b}) sums to {total}, not 1")
            for (c, d), p in row.items():
                if c not in Q or d not in Q or p < 0:
                    raise ValueError(f"bad output/probability in K({a},{b}): {(c,d)}:{p}")
                q = K.get((b, a), {}).get((d, c), Fraction(0))
                if q != p:
                    raise ValueError(
                        f"swap equivariance fails: K({a},{b})->({c},{d})={p} "
                        f"but K({b},{a})->({d},{c})={q}"
                    )


def structural_kernel(eq0: str, eq1: str, mixed: str, Q=(0, 1)) -> Kernel:
    """Binary symmetric pair kernel from the G36 structural family.

    eq0 in {S=stay, F=flip both, X=split by fair local coin}
    eq1 in {S, F, X}
    mixed in {stay, swap, copy0, copy1}
    """
    if tuple(Q) != (0, 1):
        raise ValueError("structural_kernel is binary")
    K: Kernel = {}

    def equal_outputs(value: int, op: str) -> Dict[Tuple[int, int], Fraction]:
        other = 1 - value
        if op == "S":
            return {(value, value): Fraction(1)}
        if op == "F":
            return {(other, other): Fraction(1)}
        if op == "X":
            return {(value, other): Fraction(1, 2), (other, value): Fraction(1, 2)}
        raise ValueError(op)

    for a in (0, 1):
        out = equal_outputs(a, eq0 if a == 0 else eq1)
        K[(a, a)] = out
    if mixed == "stay":
        K[(0, 1)] = {(0, 1): Fraction(1)}
        K[(1, 0)] = {(1, 0): Fraction(1)}
    elif mixed == "swap":
        K[(0, 1)] = {(1, 0): Fraction(1)}
        K[(1, 0)] = {(0, 1): Fraction(1)}
    elif mixed == "copy0":
        K[(0, 1)] = {(0, 0): Fraction(1)}
        K[(1, 0)] = {(0, 0): Fraction(1)}
    elif mixed == "copy1":
        K[(0, 1)] = {(1, 1): Fraction(1)}
        K[(1, 0)] = {(1, 1): Fraction(1)}
    else:
        raise ValueError(mixed)
    validate_kernel(Q, K)
    return K


def identity_kernel(Q: Sequence[int]) -> Kernel:
    Q = tuple(Q)
    return {(a, b): {(a, b): Fraction(1)} for a in Q for b in Q}


def random_reset_kernel(Q: Sequence[int]) -> Kernel:
    """Set selected pair to independent uniform states (no memory of input)."""
    Q = tuple(Q)
    p = Fraction(1, len(Q) ** 2)
    return {(a, b): {(c, d): p for c in Q for d in Q} for a in Q for b in Q}


def mixture_kernel(K1: Kernel, K2: Kernel, eps: Fraction) -> Kernel:
    """With probability 1-eps apply K1, with probability eps apply K2."""
    if not (0 <= eps <= 1):
        raise ValueError(eps)
    out: Kernel = {}
    for key in K1:
        keys = set(K1[key]) | set(K2[key])
        out[key] = {}
        for out_pair in keys:
            p = (1 - eps) * K1[key].get(out_pair, Fraction(0)) + eps * K2[key].get(
                out_pair, Fraction(0)
            )
            if p:
                out[key][out_pair] = p
    return out


def voter_kernel(Q=(0, 1)) -> Kernel:
    """Classic two-site voter rule: mixed pair copies one state uniformly."""
    if tuple(Q) != (0, 1):
        raise ValueError
    return {
        (0, 0): {(0, 0): Fraction(1)},
        (1, 1): {(1, 1): Fraction(1)},
        (0, 1): {(0, 0): Fraction(1, 2), (1, 1): Fraction(1, 2)},
        (1, 0): {(0, 0): Fraction(1, 2), (1, 1): Fraction(1, 2)},
    }


def flipboth_kernel() -> Kernel:
    return structural_kernel("F", "F", "stay")


def split_kernel() -> Kernel:
    return structural_kernel("X", "X", "stay")


def cyclic_dominance_kernel() -> Kernel:
    """Ternary cyclic dominance: 0 beats 1, 1 beats 2, 2 beats 0.

    Equal pairs stay.  Law state symmetry is C_3 (cyclic relabelings), not S_3.
    """
    Q = (0, 1, 2)
    beats = {(0, 1): 0, (1, 2): 1, (2, 0): 2}
    K: Kernel = {}
    for a in Q:
        for b in Q:
            if a == b:
                K[(a, b)] = {(a, b): Fraction(1)}
            else:
                if (a, b) in beats:
                    w = beats[(a, b)]
                else:
                    w = beats[(b, a)]
                K[(a, b)] = {(w, w): Fraction(1)}
    validate_kernel(Q, K)
    return K


def structural_rules() -> List[Tuple[str, Kernel]]:
    """Enumerate G36: all binary equivariant structural pair rules.

    Equal-input actions {S,F,X} for (0,0) and (1,1); mixed-input actions
    {stay,swap,copy0,copy1}.  The deterministic subset (no X) has size 16.
    """
    rules = []
    for eq0 in ("S", "F", "X"):
        for eq1 in ("S", "F", "X"):
            for mixed in ("stay", "swap", "copy0", "copy1"):
                name = f"{eq0}{eq1}-{mixed}"
                rules.append((name, structural_kernel(eq0, eq1, mixed)))
    return rules


def is_deterministic(K: Kernel) -> bool:
    return all(len(row) == 1 and next(iter(row.values())) == 1 for row in K.values())


# ---------------------------------------------------------------------------
# Graphs / declared interaction-index sets
# ---------------------------------------------------------------------------

def make_edges(n: int, kind: str) -> List[Edge]:
    if kind == "complete":
        return [(i, j) for i in range(n) for j in range(i + 1, n)]
    if kind == "cycle":
        if n < 3:
            raise ValueError("cycle needs n>=3")
        return [tuple(sorted((i, (i + 1) % n))) for i in range(n)]
    if kind == "path":
        return [(i, i + 1) for i in range(n - 1)]
    raise ValueError(kind)


def edges_set(E: Iterable[Edge]) -> frozenset:
    return frozenset(tuple(sorted(e)) for e in E)


def preserves_graph(sigma: Sequence[int], E: Iterable[Edge]) -> bool:
    S = edges_set(E)
    for i, j in S:
        if tuple(sorted((sigma[i], sigma[j]))) not in S:
            return False
    return True


def graph_automorphisms(n: int, E: Iterable[Edge]) -> List[Tuple[int, ...]]:
    """Brute-force Aut(E).  Use only for small n (<=6 in this prototype)."""
    if n > 7:
        raise ValueError("brute-force automorphism enumeration limited to n<=7")
    return [p for p in itertools.permutations(range(n)) if preserves_graph(p, E)]


def graph_symmetry_order(n: int, kind: str) -> int:
    if kind == "complete":
        return math.factorial(n)
    if kind == "cycle":
        return 2 * n if n >= 3 else 1
    if kind == "path":
        return 2 if n >= 2 else 1
    raise ValueError(kind)


def random_graph_automorphism(n: int, kind: str, rng: np.random.Generator) -> Tuple[int, ...]:
    if kind == "complete":
        perm = list(range(n))
        rng.shuffle(perm)
        return tuple(perm)
    if kind == "cycle":
        r = int(rng.integers(n))
        refl = bool(rng.integers(2))
        if refl:
            return tuple((r - i) % n for i in range(n))
        return tuple((r + i) % n for i in range(n))
    if kind == "path":
        return tuple(range(n)) if not rng.integers(2) else tuple(range(n - 1, -1, -1))
    raise ValueError(kind)


# ---------------------------------------------------------------------------
# State symmetries: law, initial, realization, distribution
# ---------------------------------------------------------------------------

def state_relabel_symmetries(Q: Sequence[int], K: Kernel) -> List[Tuple[int, ...]]:
    """Permutations tau of Q preserving K (applied to both inputs/outputs)."""
    Q = tuple(Q)
    out = []
    for tau in itertools.permutations(Q):
        T = dict(zip(Q, tau))
        ok = True
        for (a, b), row in K.items():
            for (c, d), p in row.items():
                q = K[(T[a], T[b])].get((T[c], T[d]), Fraction(0))
                if q != p:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            out.append(tau)
    return out


def law_group_size(n: int, kind: str, Q: Sequence[int], K: Kernel) -> int:
    return graph_symmetry_order(n, kind) * len(state_relabel_symmetries(Q, K))


def apply_action(
    state: State, sigma: Sequence[int], tau: Optional[Sequence[int]] = None
) -> State:
    """(sigma,tau).x: component v's state moved to sigma[v] and relabelled tau."""
    n = len(state)
    if tau is None:
        tau = tuple(range(max(state) + 1)) if state else ()
    y = [None] * n
    for v in range(n):
        y[sigma[v]] = tau[state[v]]
    return tuple(y)


def inverse_perm(p: Sequence[int]) -> Tuple[int, ...]:
    q = [0] * len(p)
    for i, v in enumerate(p):
        q[v] = i
    return tuple(q)


def state_stabilizer_size(
    state: State,
    graph_kind: str,
    n: int,
    Q: Sequence[int],
    K: Kernel,
    v_perms: Optional[Sequence[Tuple[int, ...]]] = None,
) -> int:
    """|{g in G_law : g.x = x}| for small n."""
    if v_perms is None:
        if graph_kind == "complete":
            v_perms = list(itertools.permutations(range(n)))
        elif graph_kind == "cycle":
            v_perms = [tuple((r + i) % n for i in range(n)) for r in range(n)]
            v_perms += [tuple((r - i) % n for i in range(n)) for r in range(n)]
        else:
            raise ValueError("provide v_perms for this graph")
    q_perms = state_relabel_symmetries(Q, K)
    count = 0
    for sigma in v_perms:
        for tau in q_perms:
            if apply_action(state, sigma, tau) == state:
                count += 1
    return count


def orbit_size(
    state: State,
    graph_kind: str,
    n: int,
    Q: Sequence[int],
    K: Kernel,
) -> int:
    if graph_kind != "cycle" or n > 10:
        raise ValueError("orbit_size implemented for cycles in prototype")
    v_perms = []
    for r in range(n):
        v_perms.append(tuple((r + i) % n for i in range(n)))
        v_perms.append(tuple((r - i) % n for i in range(n)))
    q_perms = state_relabel_symmetries(Q, K)
    orbit = set()
    for sigma in v_perms:
        for tau in q_perms:
            orbit.add(apply_action(state, sigma, tau))
    return len(orbit)


# ---------------------------------------------------------------------------
# Exact transition matrix
# ---------------------------------------------------------------------------

def all_states(n: int, Q=(0, 1)) -> List[State]:
    return list(itertools.product(Q, repeat=n))


def build_transition_matrix(
    n: int,
    E: Sequence[Edge],
    Q: Sequence[int],
    K: Kernel,
    event_weights: Optional[Sequence[Fraction]] = None,
) -> Tuple[np.ndarray, List[State]]:
    """Dense row-stochastic transition matrix (float) and state ordering."""
    Q = tuple(Q)
    states = all_states(n, Q)
    idx = {x: i for i, x in enumerate(states)}
    if event_weights is None:
        event_weights = [Fraction(1, len(E))] * len(E)
    if len(event_weights) != len(E):
        raise ValueError("event_weights length mismatch")
    if sum(event_weights) != 1:
        raise ValueError("event_weights must sum to 1")
    N = len(states)
    P = np.zeros((N, N), dtype=float)
    for si, x in enumerate(states):
        for e, w in zip(E, event_weights):
            u, v = e
            row = K[(x[u], x[v])]
            for (c, d), p in row.items():
                y = list(x)
                y[u] = c
                y[v] = d
                P[si, idx[tuple(y)]] += float(w * p)
    # sanity
    rs = P.sum(axis=1)
    if not np.allclose(rs, 1.0, atol=1e-12):
        raise AssertionError("transition matrix rows do not sum to 1")
    return P, states


def build_transition_fractions(
    n: int, E: Sequence[Edge], Q: Sequence[int], K: Kernel
) -> Tuple[Dict[Tuple[int, ...], Dict[Tuple[int, ...], Fraction]], List[State]]:
    """Exact sparse Fractions (small n); for exact invariance/equivariance checks."""
    Q = tuple(Q)
    states = all_states(n, Q)
    w = Fraction(1, len(E))
    P: Dict[Tuple[int, ...], Dict[Tuple[int, ...], Fraction]] = {}
    for x in states:
        row: Dict[Tuple[int, ...], Fraction] = {}
        for u, v in E:
            for (c, d), p in K[(x[u], x[v])].items():
                y = list(x)
                y[u] = c
                y[v] = d
                yt = tuple(y)
                row[yt] = row.get(yt, Fraction(0)) + w * p
        P[x] = row
    return P, states


def transition_probability(
    x: State, y: State, E: Sequence[Edge], K: Kernel
) -> Fraction:
    p = Fraction(0)
    w = Fraction(1, len(E))
    for u, v in E:
        for (c, d), q in K[(x[u], x[v])].items():
            z = list(x)
            z[u] = c
            z[v] = d
            if tuple(z) == y:
                p += w * q
    return p


# ---------------------------------------------------------------------------
# Recurrent classes, absorption, stationary
# ---------------------------------------------------------------------------

def positive_transition_graph(P: np.ndarray, tol: float = 1e-15) -> nx.DiGraph:
    N = P.shape[0]
    G = nx.DiGraph()
    G.add_nodes_from(range(N))
    rows, cols = np.where(P > tol)
    for i, j in zip(rows, cols):
        G.add_edge(int(i), int(j))
    return G


def recurrent_classes(P: np.ndarray) -> List[List[int]]:
    """Sink strongly connected components of the positive transition graph."""
    G = positive_transition_graph(P)
    comps = list(nx.strongly_connected_components(G))
    comp_id = {}
    for k, C in enumerate(comps):
        for v in C:
            comp_id[v] = k
    sink = []
    for k, C in enumerate(comps):
        out = False
        for v in C:
            for w in G.successors(v):
                if comp_id[w] != k:
                    out = True
                    break
            if out:
                break
        if not out:
            sink.append(sorted(C))
    return sink


def is_frozen_on_class(P: np.ndarray, C: Sequence[int], tol: float = 1e-15) -> bool:
    Cset = set(C)
    for i in C:
        if abs(P[i, i] - 1.0) > 1e-12:
            return False
        for j in np.nonzero(P[i] > tol)[0]:
            if int(j) not in Cset:
                return False
            if int(j) != i:
                return False
    return True


def class_stationary(P: np.ndarray, C: Sequence[int]) -> np.ndarray:
    """Stationary distribution on a closed recurrent class (dense linear solve)."""
    C = list(C)
    k = len(C)
    if k == 1:
        return np.array([1.0])
    PC = P[np.ix_(C, C)].astype(float)
    # Solve (PC^T - I) pi = 0 with sum pi = 1.
    A = PC.T - np.eye(k)
    A[-1, :] = 1.0
    b = np.zeros(k)
    b[-1] = 1.0
    try:
        pi = np.linalg.solve(A, b)
    except np.linalg.LinAlgError:
        # power iteration fallback
        pi = np.ones(k) / k
        for _ in range(200000):
            new = pi @ PC
            new = new / new.sum()
            if np.max(np.abs(new - pi)) < 1e-14:
                pi = new
                break
            pi = new
    pi = np.maximum(pi, 0.0)
    pi = pi / pi.sum()
    return pi


def class_stationary_fractions(P: np.ndarray, C: Sequence[int]) -> np.ndarray:
    return class_stationary(P, C)


def absorption_probabilities(
    P: np.ndarray, start: int, classes: Sequence[Sequence[int]]
) -> List[float]:
    """Exact-by-linear-solve absorption probabilities from start into classes."""
    N = P.shape[0]
    cls_of = {}
    for k, C in enumerate(classes):
        for v in C:
            cls_of[v] = k
    recurrent = set(cls_of)
    transient = [i for i in range(N) if i not in recurrent]
    # Solve h_i = sum_j P_ij h_j with boundary h=1 for target class k.
    probs = []
    if not transient:
        # start recurrent
        for k, C in enumerate(classes):
            probs.append(1.0 if start in C else 0.0)
        return probs
    Qmat = P[np.ix_(transient, transient)].astype(float)
    t_index = {s: i for i, s in enumerate(transient)}
    for k, C in enumerate(classes):
        Cset = set(C)
        r = np.zeros(len(transient))
        for i, s in enumerate(transient):
            r[i] = P[s, list(Cset)].sum()
        if start in Cset:
            probs.append(1.0)
        elif start in t_index:
            h = np.linalg.solve(np.eye(len(transient)) - Qmat, r)
            probs.append(float(h[t_index[start]]))
        else:
            probs.append(0.0)
    return probs


def expected_absorption_time(P: np.ndarray, start: int, classes: Sequence[Sequence[int]]) -> float:
    N = P.shape[0]
    recurrent = set(v for C in classes for v in C)
    transient = [i for i in range(N) if i not in recurrent]
    if start in recurrent:
        return 0.0
    if not transient:
        return 0.0
    Qmat = P[np.ix_(transient, transient)].astype(float)
    t_index = {s: i for i, s in enumerate(transient)}
    ones = np.ones(len(transient))
    t = np.linalg.solve(np.eye(len(transient)) - Qmat, ones)
    return float(t[t_index[start]])


# ---------------------------------------------------------------------------
# Operational, relabeling-invariant measures (no target sites/roles)
# ---------------------------------------------------------------------------

def counts(state: State, Q: Sequence[int]) -> Dict[int, int]:
    return {q: sum(1 for v in state if v == q) for q in Q}


def composition_entropy(state: State, Q: Sequence[int]) -> float:
    """Shannon entropy (bits) of the empirical local-state distribution."""
    n = len(state)
    c = counts(state, Q)
    h = 0.0
    for q in Q:
        if c[q] > 0:
            p = c[q] / n
            h -= p * math.log2(p)
    return h


def state_diversity(state: State, Q: Sequence[int]) -> int:
    c = counts(state, Q)
    return sum(1 for q in Q if c[q] > 0)


def equal_edge_count(state: State, E: Sequence[Edge]) -> int:
    return sum(1 for u, v in E if state[u] == state[v])


def disagreement_fraction(state: State, E: Sequence[Edge]) -> float:
    return sum(1 for u, v in E if state[u] != state[v]) / len(E)


def baseline_disagreement(state: State, n: int) -> float:
    """Probability two distinct uniformly sampled components differ (hypergeometric)."""
    if n < 2:
        return 0.0
    vals = list(state)
    diff = 0
    tot = 0
    for i in range(n):
        for j in range(i + 1, n):
            tot += 1
            if vals[i] != vals[j]:
                diff += 1
    return diff / tot


def spatial_order(state: State, E: Sequence[Edge]) -> float:
    """Edge disagreement minus finite-size hypergeometric baseline.

    Identically 0 on the complete interaction set for every state (no supplied
    geometry -> no spatial structure); positive for anti-correlated neighbours
    (alternation), negative for clustered neighbours.  Invariant under all
    component permutations and under any bijection of state labels.
    """
    return disagreement_fraction(state, E) - baseline_disagreement(state, len(state))


def spatial_order_generic(state: State, E: Sequence[Edge]) -> float:
    return spatial_order(state, E)


def behavioral_partition_histories(state_sequence: Sequence[State]) -> List[Tuple[int, ...]]:
    """Component histories over a trajectory; one tuple per component."""
    n = len(state_sequence[0])
    return [tuple(x[i] for x in state_sequence) for i in range(n)]


def partition_entropy(labels: Sequence) -> float:
    n = len(labels)
    if n == 0:
        return 0.0
    counts_l: Dict = {}
    for a in labels:
        counts_l[a] = counts_l.get(a, 0) + 1
    h = 0.0
    for k in counts_l.values():
        p = k / n
        h -= p * math.log2(p)
    return h


def behavioral_partition_entropy(state_sequence: Sequence[State]) -> float:
    hist = behavioral_partition_histories(state_sequence)
    return partition_entropy(hist)


def adjusted_rand_index(labels1: Sequence, labels2: Sequence) -> float:
    """Adjusted Rand index between two partitions (relabeling-invariant)."""
    n = len(labels1)
    if n != len(labels2) or n < 2:
        return 1.0 if list(labels1) == list(labels2) else 0.0
    from collections import Counter

    c1 = Counter(labels1)
    c2 = Counter(labels2)
    pairs = Counter(zip(labels1, labels2))
    sum_comb = sum(v * (v - 1) / 2 for v in pairs.values())
    sum_a = sum(v * (v - 1) / 2 for v in c1.values())
    sum_b = sum(v * (v - 1) / 2 for v in c2.values())
    total = n * (n - 1) / 2
    expected = sum_a * sum_b / total if total else 0.0
    max_index = 0.5 * (sum_a + sum_b)
    denom = max_index - expected
    if abs(denom) < 1e-15:
        return 1.0 if sum_comb == expected else 0.0
    return (sum_comb - expected) / denom


def behavioral_partition_stability(
    states_t: Sequence[State], states_t_plus: Sequence[State]
) -> float:
    h1 = behavioral_partition_histories(states_t)
    h2 = behavioral_partition_histories(states_t_plus)
    return adjusted_rand_index(h1, h2)


# ---------------------------------------------------------------------------
# Traces / causal equivalence of event words
# ---------------------------------------------------------------------------

def independent_events(e1: Edge, e2: Edge) -> bool:
    return set(e1).isdisjoint(set(e2))


def trace_equivalence_class(word: Sequence[int], E: Sequence[Edge]) -> List[Tuple[int, ...]]:
    """All words reachable by adjacent swaps of independent events."""
    start = tuple(word)
    seen = {start}
    frontier = [start]
    while frontier:
        w = frontier.pop()
        for i in range(len(w) - 1):
            if independent_events(E[w[i]], E[w[i + 1]]):
                nw = list(w)
                nw[i], nw[i + 1] = nw[i + 1], nw[i]
                nwt = tuple(nw)
                if nwt not in seen:
                    seen.add(nwt)
                    frontier.append(nwt)
    return sorted(seen)


# ---------------------------------------------------------------------------
# Structural summaries
# ---------------------------------------------------------------------------

def recurrent_class_means(
    P: np.ndarray,
    states: Sequence[State],
    C: Sequence[int],
    Q: Sequence[int],
    E: Sequence[Edge],
) -> Dict[str, float]:
    pi = class_stationary(P, C)
    hq = sum(pi[i] * composition_entropy(states[C[i]], Q) for i in range(len(C)))
    so = sum(pi[i] * spatial_order(states[C[i]], E) for i in range(len(C)))
    dfs = sum(pi[i] * disagreement_fraction(states[C[i]], E) for i in range(len(C)))
    return {
        "class_size": len(C),
        "mean_composition_entropy": float(hq),
        "mean_spatial_order": float(so),
        "mean_disagreement_fraction": float(dfs),
    }


def is_state_symmetric(state: State, graph_kind: str, n: int, Q, K) -> bool:
    G = law_group_size(n, graph_kind, Q, K)
    return state_stabilizer_size(state, graph_kind, n, Q, K) == G
