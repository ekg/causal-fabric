#!/usr/bin/env python3
"""Exact finite-state extinction obstruction, classification checks, and small
counterexamples for Round 2 Program A2.

Self-contained stdlib-only script.  All probabilities are exact ``Fraction``
objects.  The Markov process is discrete in *event applications*; no physical
clock, metric, or supplied spatial structure is used.

It does three things:
  1. Defines finite Markov chains, support SCCs, bottom classes, closed
     extinction sets, exact bottom-class entry probabilities, extinction /
     survival / recurrent-organisation probabilities, and exact expected
     hitting times.
  2. Exhaustively checks the finite-state classification theorem on all 216
     three-state kernels whose rows are half-integral distributions, all closed
     extinction sets E, all organization sets O disjoint from E, and all
     initial states.
  3. Verifies the named exact counterexamples, a one-site-write local-event
     encoding of every one of those 216 kernels, and a miniature Lane-C-style
     symmetric fabric with decay (exact rational mean extinction time).
"""
from __future__ import annotations

import json
from collections import deque
from fractions import Fraction
from itertools import product
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

State = int
Kernel = Dict[State, Dict[State, Fraction]]


# ---------------------------------------------------------------------------
# Exact linear algebra and finite Markov chains
# ---------------------------------------------------------------------------

def frac(x) -> Fraction:
    if isinstance(x, Fraction):
        return x
    if isinstance(x, tuple) and len(x) == 2:
        return Fraction(x[0], x[1])
    return Fraction(x)


def solve_linear(A: Sequence[Sequence[Fraction]], b: Sequence[Fraction]) -> List[Fraction]:
    """Exact Gauss-Jordan solve A x = b.  Raises on singular A."""
    n = len(b)
    if n == 0:
        return []
    M = [[frac(A[i][j]) for j in range(n)] + [frac(b[i])] for i in range(n)]
    for col in range(n):
        pivot = None
        for r in range(col, n):
            if M[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            raise ValueError("singular matrix")
        if pivot != col:
            M[col], M[pivot] = M[pivot], M[col]
        pv = M[col][col]
        M[col] = [v / pv for v in M[col]]
        for r in range(n):
            if r == col:
                continue
            factor = M[r][col]
            if factor != 0:
                M[r] = [M[r][j] - factor * M[col][j] for j in range(n + 1)]
    return [M[i][n] for i in range(n)]


class Chain:
    def __init__(self, states: Sequence[State], kernel: Kernel):
        self.states = tuple(states)
        self.kernel = {s: {t: frac(p) for t, p in kernel[s].items()} for s in self.states}
        for s in self.states:
            assert set(self.kernel[s]).issubset(set(self.states)), "unknown target"
            assert all(p >= 0 for p in self.kernel[s].values()), "negative probability"
            assert sum(self.kernel[s].values(), Fraction(0)) == 1, f"row {s} does not sum to 1"
        self.index = {s: i for i, s in enumerate(self.states)}

    def succ(self, s: State) -> List[State]:
        return [t for t, p in self.kernel[s].items() if p > 0]

    def reachable(self, starts: Iterable[State]) -> List[State]:
        starts = list(starts)
        seen = set(starts)
        q = deque(starts)
        while q:
            s = q.popleft()
            for t in self.succ(s):
                if t not in seen:
                    seen.add(t)
                    q.append(t)
        return [s for s in self.states if s in seen]

    def sccs(self) -> List[Tuple[State, ...]]:
        """Tarjan SCCs of the positive-probability support graph."""
        index: Dict[State, int] = {}
        low: Dict[State, int] = {}
        onstack: Dict[State, bool] = {}
        stack: List[State] = []
        out: List[Tuple[State, ...]] = []
        counter = [0]

        def strongconnect(v: State) -> None:
            index[v] = low[v] = counter[0]
            counter[0] += 1
            stack.append(v)
            onstack[v] = True
            for w in self.succ(v):
                if w not in index:
                    strongconnect(w)
                    low[v] = min(low[v], low[w])
                elif onstack.get(w, False):
                    low[v] = min(low[v], index[w])
            if low[v] == index[v]:
                comp: List[State] = []
                while True:
                    w = stack.pop()
                    onstack[w] = False
                    comp.append(w)
                    if w == v:
                        break
                out.append(tuple(sorted(comp)))

        for v in self.states:
            if v not in index:
                strongconnect(v)
        out.sort()
        return out

    def bottom_sccs(self) -> List[Tuple[State, ...]]:
        bottoms = []
        for comp in self.sccs():
            comp_set = set(comp)
            closed = all(t in comp_set for s in comp for t in self.succ(s))
            if closed:
                bottoms.append(comp)
        bottoms.sort()
        return bottoms

    def bottom_reachable(self, starts: Iterable[State]) -> List[Tuple[State, ...]]:
        R = set(self.reachable(starts))
        return [C for C in self.bottom_sccs() if set(C).issubset(R)]

    def entry_probabilities(self) -> List[Tuple[Tuple[State, ...], Dict[State, Fraction]]]:
        """For each global bottom SCC C return h_C(x)=P_x(enter C eventually).

        Boundary h_C=1 on C and 0 on other bottom classes; harmonic on the
        transient states.  Exact because the transient block I-Q_T is invertible.
        """
        bottoms = self.bottom_sccs()
        bottom_index = {}
        for k, C in enumerate(bottoms):
            for s in C:
                bottom_index[s] = k
        transient = [s for s in self.states if s not in bottom_index]
        pos = {s: i for i, s in enumerate(transient)}
        result = []
        for k, C in enumerate(bottoms):
            h: Dict[State, Fraction] = {}
            for j, Cj in enumerate(bottoms):
                for s in Cj:
                    h[s] = Fraction(1) if j == k else Fraction(0)
            if transient:
                A = [[Fraction(0) for _ in transient] for _ in transient]
                b = [Fraction(0) for _ in transient]
                for s in transient:
                    i = pos[s]
                    A[i][i] = Fraction(1)
                    for t, p in self.kernel[s].items():
                        if t in pos:
                            A[i][pos[t]] -= p
                        else:
                            b[i] += p * h[t]
                x = solve_linear(A, b)
                for s in transient:
                    h[s] = x[pos[s]]
            result.append((C, h))
        return result

    def class_probs(self, mu: Dict[State, Fraction]) -> List[Tuple[Tuple[State, ...], Fraction]]:
        total = sum(mu.values(), Fraction(0))
        assert total == 1, "initial distribution does not sum to 1"
        out = []
        for C, h in self.entry_probabilities():
            out.append((C, sum(mu.get(s, Fraction(0)) * h[s] for s in self.states)))
        return out


# ---------------------------------------------------------------------------
# Classification certificate / exact checks
# ---------------------------------------------------------------------------

def is_closed(K: Kernel, states: Sequence[State], E: Iterable[State]) -> bool:
    Eset = set(E)
    return all(t in Eset for s in Eset for t, p in K[s].items() if p > 0)


def closed_subsets(chain: Chain) -> List[Tuple[State, ...]]:
    out = []
    for bits in product([False, True], repeat=len(chain.states)):
        E = tuple(s for s, b in zip(chain.states, bits) if b)
        if not E:
            continue
        if is_closed(chain.kernel, chain.states, E):
            out.append(E)
    return out


def mass_of(mu: Dict[State, Fraction], subset: Iterable[State]) -> Fraction:
    s = set(subset)
    return sum((p for x, p in mu.items() if x in s), Fraction(0))


def finite_classification(chain: Chain, E: Sequence[State], O: Sequence[State], mu: Dict[State, Fraction]):
    """Return exact probabilities and graph-theoretic criteria (E must be closed)."""
    assert is_closed(chain.kernel, chain.states, E), "E must be irreversible (closed)"
    starts = [s for s, p in mu.items() if p > 0]
    BR = chain.bottom_reachable(starts)
    cps = chain.class_probs(mu)
    q = sum((p for C, p in cps if set(C).issubset(set(E))), Fraction(0))
    surv = Fraction(1) - q
    # closed E means each bottom C meeting E is contained in E, so q also equals sum over C meeting E
    q_alt = sum((p for C, p in cps if set(C) & set(E)), Fraction(0))
    assert q == q_alt
    r_O = sum((p for C, p in cps if set(C) & set(O)), Fraction(0))
    persist_O = sum((p for C, p in cps if set(C).issubset(set(O))), Fraction(0))
    criteria = {
        "extinct_as": all(set(C).issubset(set(E)) for C in BR),
        "positive_survival": any(not (set(C) & set(E)) for C in BR),
        "almost_sure_survival": all(not (set(C) & set(E)) for C in BR),
        "positive_recurrent_O": any(bool(set(C) & set(O)) for C in BR),
        "as_recurrent_O": all(bool(set(C) & set(O)) for C in BR),
        "as_persistent_O": all(set(C).issubset(set(O)) for C in BR),
    }
    return {
        "q": q,
        "survival": surv,
        "r_O": r_O,
        "persist_O": persist_O,
        "reachable_bottom": BR,
        "criteria": criteria,
    }


def hitting_probability(E: Sequence[State], chain: Chain) -> Dict[State, Fraction]:
    """Exact P_x(hit E ever).  E need not be closed (first-hitting semantics)."""
    Eset = set(E)
    T = [s for s in chain.states if s not in Eset]
    pos = {s: i for i, s in enumerate(T)}
    h: Dict[State, Fraction] = {s: Fraction(1) for s in Eset}
    if T:
        A = [[Fraction(0) for _ in T] for _ in T]
        b = [Fraction(0) for _ in T]
        for s in T:
            i = pos[s]
            A[i][i] = Fraction(1)
            for t, p in chain.kernel[s].items():
                if t in pos:
                    A[i][pos[t]] -= p
                else:
                    b[i] += p * h[t]
        x = solve_linear(A, b)
        for s in T:
            h[s] = x[pos[s]]
    return h


def expected_hitting(E: Sequence[State], chain: Chain, starts: Iterable[State]) -> Optional[Dict[State, Fraction]]:
    """Exact minimal mean hitting times on the reachable set, or None if not a.s. hit."""
    R = chain.reachable(starts)
    Eset = set(E)
    if any(not (set(C) & Eset) for C in chain.bottom_sccs() if set(C).issubset(set(R))):
        return None
    T = [s for s in R if s not in Eset]
    pos = {s: i for i, s in enumerate(T)}
    k = {s: Fraction(0) for s in Eset}
    if T:
        A = [[Fraction(0) for _ in T] for _ in T]
        b = [Fraction(1) for _ in T]
        for s in T:
            i = pos[s]
            A[i][i] = Fraction(1)
            for t, p in chain.kernel[s].items():
                if t in pos:
                    A[i][pos[t]] -= p
                # transitions into E contribute 0
        x = solve_linear(A, b)
        for s in T:
            k[s] = x[pos[s]]
    return k


# ---------------------------------------------------------------------------
# Local-event systems (finite, one-site writes) and uniform enabled selection
# ---------------------------------------------------------------------------

class Event:
    def __init__(self, name: str, guard, target: State):
        self.name = name
        self.guard = guard
        self.target = target

    def enabled(self, s: State) -> bool:
        return bool(self.guard(s))


class OneSiteLocalEventWorld:
    """One site whose alphabet is the whole finite state set (containment encoding).

    Every event reads the one site and writes that one site; hence all events
    are one-site-write local events.  Uniform enabled-event selection is used.
    """

    def __init__(self, states: Sequence[State], events: Sequence[Event]):
        self.states = tuple(states)
        self.events = tuple(events)

    def enabled(self, s: State) -> List[Event]:
        return [e for e in self.events if e.enabled(s)]

    def kernel(self) -> Kernel:
        K: Kernel = {}
        for s in self.states:
            en = self.enabled(s)
            if not en:
                K[s] = {s: Fraction(1)}  # terminal completion by absorbing stutter
            else:
                row: Dict[State, Fraction] = {}
                p = Fraction(1, len(en))
                for e in en:
                    row[e.target] = row.get(e.target, Fraction(0)) + p
                K[s] = row
        return K


def encode_half_integral_kernel(rows: Sequence[Sequence[Fraction]]) -> Tuple[OneSiteLocalEventWorld, Kernel]:
    """Realize any rational 3-state K with denominator 2 as duplicated uniform one-site events."""
    states = (0, 1, 2)
    events: List[Event] = []
    D = 2
    for x in states:
        for y in states:
            mult = int(rows[x][y] * D)
            for r in range(mult):
                events.append(Event(f"e_{x}_{y}_{r}", lambda s, x=x: s == x, y))
    world = OneSiteLocalEventWorld(states, events)
    return world, world.kernel()


# ---------------------------------------------------------------------------
# Miniature symmetric self-maintaining fabric (Lane-C-style) with decay
# ---------------------------------------------------------------------------

def build_mini_symmetric_fabric(n: int = 2, L: int = 2):
    """Two-node complete potential pair, edge lifetime 0..L, one-site-write events.

    Events:
      grow (XOR boundary -> edge 1), conduct in both directions,
      renew (both endpoints active, 0<edge<L -> L),
      decay_edge, decay_node_i.
    State = (node0,...,node_{n-1}, edge_lifetimes...).  For n=2 there is m=1 pair.
    """
    assert n == 2, "miniature is written for n=2 (one potential pair)"
    states = [tuple(bits) for bits in product([0, 1], [0, 1], range(L + 1))]

    def ev_grow(s):
        n0, n1, e = s
        return e == 0 and (n0 + n1 == 1)

    def ev_conduct01(s):
        n0, n1, e = s
        return n0 == 1 and n1 == 0 and e > 0

    def ev_conduct10(s):
        n0, n1, e = s
        return n1 == 1 and n0 == 0 and e > 0

    def ev_renew(s):
        n0, n1, e = s
        return n0 == 1 and n1 == 1 and 1 <= e < L

    def ev_decay_edge(s):
        return s[2] > 0

    def ev_decay_n0(s):
        return s[0] == 1

    def ev_decay_n1(s):
        return s[1] == 1

    # Each entry gives (name, guard, one-site write target); every target
    # changes exactly one of the three coordinates.
    event_defs = [
        ("grow", ev_grow, lambda s: (s[0], s[1], 1)),
        ("conduct_0_to_1", ev_conduct01, lambda s: (s[0], 1, s[2])),
        ("conduct_1_to_0", ev_conduct10, lambda s: (1, s[1], s[2])),
        ("renew", ev_renew, lambda s: (s[0], s[1], L)),
        ("decay_edge", ev_decay_edge, lambda s: (s[0], s[1], s[2] - 1)),
        ("decay_node_0", ev_decay_n0, lambda s: (0, s[1], s[2])),
        ("decay_node_1", ev_decay_n1, lambda s: (s[0], 0, s[2])),
    ]

    class MiniWorld:
        def __init__(self):
            self.states = tuple(states)
            self.event_defs = event_defs

        def enabled_names(self, s):
            return [name for name, guard, _ in self.event_defs if guard(s)]

        def kernel(self):
            K: Kernel = {}
            for s in self.states:
                en = [(name, target) for name, guard, target in self.event_defs if guard(s)]
                if not en:
                    K[s] = {s: Fraction(1)}
                else:
                    row = {}
                    p = Fraction(1, len(en))
                    for _name, target in en:
                        t = target(s)
                        row[t] = row.get(t, Fraction(0)) + p
                    K[s] = row
            return K

    return MiniWorld()


# ---------------------------------------------------------------------------
# Named exact counterexamples / positive examples
# ---------------------------------------------------------------------------

def examples():
    F = Fraction
    out = {}

    # Example 1: accessible E from the start is not enough for a.s. extinction;
    # mixed extinction and positive survival, and recurrent O on survival branch.
    K1 = {
        0: {1: F(1, 2), 2: F(1, 2)},
        1: {1: F(1)},
        2: {2: F(1)},
    }
    c1 = Chain((0, 1, 2), K1)
    fc1 = finite_classification(c1, (1,), (2,), {0: F(1)})
    assert fc1["q"] == F(1, 2) and fc1["survival"] == F(1, 2)
    assert fc1["r_O"] == F(1, 2) and fc1["persist_O"] == F(1, 2)
    assert fc1["criteria"]["extinct_as"] is False
    assert fc1["criteria"]["positive_survival"] is True
    assert fc1["criteria"]["positive_recurrent_O"] is True
    out["example1_mixed_extinction_survival"] = {
        "X": [0, 1, 2], "E": [1], "O": [2], "mu": {"0": "1"},
        "q_E": str(fc1["q"]), "survival": str(fc1["survival"]),
        "r_O": str(fc1["r_O"]), "persist_O": str(fc1["persist_O"]),
        "reachable_bottom": [list(C) for C in fc1["reachable_bottom"]],
    }

    # Example 2: terminal deadlock outside E, unreachable E-bottom; survival=1
    # without recurrent organisation (O visited only at n=0).
    K2 = {
        0: {1: F(1)},
        1: {1: F(1)},
        2: {2: F(1)},
    }
    c2 = Chain((0, 1, 2), K2)
    fc2 = finite_classification(c2, (2,), (0,), {0: F(1)})
    assert fc2["q"] == 0 and fc2["survival"] == 1
    assert fc2["r_O"] == 0 and fc2["persist_O"] == 0
    assert fc2["criteria"]["almost_sure_survival"] is True
    assert fc2["criteria"]["positive_recurrent_O"] is False
    # unqualified "all bottom SCCs meet E" check would look at {2} in E and miss {1}
    out["example2_survival_without_recurrent_organization"] = {
        "X": [0, 1, 2], "E": [2], "O": [0], "mu": {"0": "1"},
        "q_E": str(fc2["q"]), "survival": str(fc2["survival"]),
        "r_O": str(fc2["r_O"]), "persist_O": str(fc2["persist_O"]),
        "all_global_bottom": [[1], [2]],
        "reachable_bottom": [[1]],
    }

    # Example 3: E not closed; hitting E a.s. is not permanent extinction.
    K3 = {
        0: {0: F(1, 2), 1: F(1, 2)},
        1: {0: F(1, 2), 1: F(1, 2)},
    }
    c3 = Chain((0, 1), K3)
    # hitting probability solves h0=1/2 h0+1/2*1, h1=1 -> h0=h1=1
    h3 = hitting_probability((1,), c3)
    h0, h1 = h3[0], h3[1]
    assert h0 == 1 and h1 == 1
    bottom3 = c3.bottom_sccs()
    assert bottom3 == [(0, 1)]
    # eventual stay in E={1}: bottom class not subset E => 0
    persist_in_E = Fraction(0)
    r_O3 = Fraction(1)  # O={0} intersects unique bottom class {0,1}
    out["example3_hitting_without_irreversibility"] = {
        "X": [0, 1], "E_nonclosed": [1], "O": [0],
        "P_hit_E_from_0": str(h0), "P_hit_E_from_1": str(h1),
        "bottom": [list(bottom3[0])],
        "P_eventually_stay_in_E": str(persist_in_E),
        "r_O": str(r_O3),
    }

    # Example 4: recurrent visit to O a.s. but not eventual persistence.
    K4 = {
        0: {1: F(1)},
        1: {0: F(1)},
        2: {2: F(1)},
    }
    c4 = Chain((0, 1, 2), K4)
    fc4 = finite_classification(c4, (2,), (0,), {0: F(1)})
    assert fc4["q"] == 0 and fc4["survival"] == 1
    assert fc4["r_O"] == 1 and fc4["persist_O"] == 0
    out["example4_recurrent_not_persistent"] = {
        "X": [0, 1, 2], "E": [2], "O": [0], "mu": {"0": "1"},
        "q_E": str(fc4["q"]), "survival": str(fc4["survival"]),
        "r_O": str(fc4["r_O"]), "persist_O": str(fc4["persist_O"]),
        "reachable_bottom": [list(C) for C in fc4["reachable_bottom"]],
    }

    # Example 5: canonical a.s. absorption with exact rational expected time,
    # spectral radius and primitive transient block (QSD uniform 1/2,1/2).
    K5 = {
        0: {0: F(1, 4), 1: F(1, 2), 2: F(1, 4)},
        1: {0: F(1, 2), 1: F(1, 4), 2: F(1, 4)},
        2: {2: F(1)},
    }
    c5 = Chain((0, 1, 2), K5)
    fc5 = finite_classification(c5, (2,), (0, 1), {0: F(1)})
    k5 = expected_hitting((2,), c5, [0, 1, 2])
    assert fc5["q"] == 1 and fc5["survival"] == 0 and fc5["r_O"] == 0
    assert k5 == {2: Fraction(0), 0: Fraction(4), 1: Fraction(4)}
    # Q on transient states 0,1 has all row sums 3/4; Q is primitive (Q^2 > 0).
    Q = [[K5[s][t] for t in (0, 1)] for s in (0, 1)]
    Q2 = [[sum(Q[i][k] * Q[k][j] for k in (0, 1)) for j in (0, 1)] for i in (0, 1)]
    assert all(Q[i][0] + Q[i][1] == F(3, 4) for i in (0, 1))
    assert all(Q2[i][j] > 0 for i in (0, 1) for j in (0, 1))
    # tails from both starts equal (3/4)^n for n=0..8 (row sums equal 3/4)
    tails = []
    for n in range(9):
        tails.append(str(F(3, 4) ** n))
    out["example5_a_s_absorption_exact"] = {
        "X": [0, 1, 2], "E": [2], "O": [0, 1], "mu": {"0": "1"},
        "q_E": str(fc5["q"]), "survival": str(fc5["survival"]),
        "r_O": str(fc5["r_O"]),
        "mean_tau_from_0": str(k5[0]), "mean_tau_from_1": str(k5[1]),
        "tail_P_tau_gt_n_start0_n0_to_8": tails,
        "Q_row_sum": str(F(3, 4)), "Q_squared_positive": True,
        "QSD": ["1/2", "1/2"],
    }

    # Infinite-state boundary: biased random walk on {0,1,2,...}, 0 absorbing E.
    # From every i>=1, E is accessible (i down-steps each prob 1/3), but
    # P_i(hit 0) = (q/p)^i = (1/2)^i < 1.  Exact harmonic check at i=1..5.
    p_up, q_down = F(2, 3), F(1, 3)
    h = {i: (q_down / p_up) ** i for i in range(6)}
    h[0] = Fraction(1)
    assert h[1] == F(1, 2)
    for i in range(1, 5):
        assert h[i] == p_up * h[i + 1] + q_down * h[i - 1]
    out["infinite_biased_walk_boundary"] = {
        "states": "0,1,2,...", "E": [0],
        "p_up": str(p_up), "q_down": str(q_down),
        "P_i_hit_0": {str(i): str(h[i]) for i in range(1, 6)},
        "escape_probability_from_1": str(1 - h[1]),
        "E_accessible_from_every_state": True,
        "P_hit_0_from_every_state_is_1": False,
    }

    return out


# ---------------------------------------------------------------------------
# Exhaustive 3-state verification and local-event containment check
# ---------------------------------------------------------------------------

def exhaustive_3state():
    F = Fraction
    rows = [
        (F(1), F(0), F(0)),
        (F(0), F(1), F(0)),
        (F(0), F(0), F(1)),
        (F(1, 2), F(1, 2), F(0)),
        (F(1, 2), F(0), F(1, 2)),
        (F(0), F(1, 2), F(1, 2)),
    ]
    states = (0, 1, 2)
    kernels = 0
    closed_E_cases = 0
    closed_E_O_cases = 0
    initial_checks = 0
    assert_checks = 0
    encoded = 0
    for row_tuple in product(rows, repeat=3):
        kernels += 1
        K = {s: {t: row_tuple[s][t] for t in states if row_tuple[s][t] > 0} for s in states}
        chain = Chain(states, K)
        # every state's bottom-entry probabilities sum to 1
        for s in states:
            cp = chain.class_probs({s: F(1)})
            assert sum((p for _, p in cp), F(0)) == 1
            assert_checks += 1
        # local-event encoding by duplicated uniform one-site events
        world, K_encoded = encode_half_integral_kernel(row_tuple)
        assert all(K_encoded[s].get(t, F(0)) == row_tuple[s][t] for s in states for t in states)
        encoded += 1
        for E in closed_subsets(chain):
            closed_E_cases += 1
            outside = [s for s in states if s not in E]
            for mask in product([False, True], repeat=len(outside)):
                O = tuple(s for s, b in zip(outside, mask) if b)
                closed_E_O_cases += 1
                for start in states:
                    mu = {start: F(1)}
                    res = finite_classification(chain, E, O, mu)
                    BR = res["reachable_bottom"]
                    q, surv = res["q"], res["survival"]
                    rO, pO = res["r_O"], res["persist_O"]
                    crit = res["criteria"]
                    # Exact equivalences of the classification theorem
                    assert (q == 1) == crit["extinct_as"]
                    assert (surv > 0) == crit["positive_survival"]
                    assert (surv == 1) == crit["almost_sure_survival"]
                    assert (rO > 0) == crit["positive_recurrent_O"]
                    assert (rO == 1) == crit["as_recurrent_O"]
                    assert (pO == 1) == crit["as_persistent_O"]
                    # q + survival == 1
                    assert q + surv == 1
                    # E closed and O disjoint E implications
                    if rO == 1:
                        assert q == 0
                    if rO > 0:
                        assert surv > 0
                    # persistence implies recurrence (if O nonempty?)
                    assert pO <= rO
                    # mean hitting time finite iff extinction a.s. from all reachable states
                    k = expected_hitting(E, chain, [start])
                    if q == 1:
                        assert k is not None and all(v >= 0 for v in k.values())
                    else:
                        assert k is None
                    assert_checks += 10
                    initial_checks += 1
    return {
        "kernels": kernels,
        "closed_E_cases": closed_E_cases,
        "closed_E_O_cases": closed_E_O_cases,
        "initial_state_checks": initial_checks,
        "assert_checks": assert_checks,
        "failures": 0,
        "local_event_encoded_kernels": encoded,
    }


def mini_fabric_check():
    F = Fraction
    world = build_mini_symmetric_fabric(n=2, L=2)
    K = world.kernel()
    chain = Chain(world.states, K)
    E = [(0, 0, 0)]
    assert is_closed(K, world.states, E)
    bottoms = chain.bottom_sccs()
    assert bottoms == [((0, 0, 0),)], bottoms
    # V = node sum + edge lifetime; V=0 iff E; every non-E state has an enabled
    # decay event lowering V.
    def V(s):
        return s[0] + s[1] + s[2]

    for s in world.states:
        if s in E:
            assert V(s) == 0
            continue
        decays = [n for n in world.enabled_names(s) if n.startswith("decay_")]
        assert decays, s
        V_after = []
        for name in decays:
            # apply named event by reconstructing via kernel support is not enough;
            # compute manually from known rule
            n0, n1, e = s
            if name == "decay_edge":
                t = (n0, n1, e - 1)
            elif name == "decay_node_0":
                t = (0, n1, e)
            elif name == "decay_node_1":
                t = (n0, 0, e)
            else:
                raise AssertionError(name)
            V_after.append(V(t))
        assert any(v < V(s) for v in V_after)
    init = (1, 0, 0)
    reach = chain.reachable([init])
    k = expected_hitting(E, chain, [init])
    assert k is not None and k[init] > 0
    # all bottom classes reachable from init are E
    BR = chain.bottom_reachable([init])
    assert all(set(C).issubset(set(E)) for C in BR)
    # exact extinction probability from initial state
    fc = finite_classification(chain, E, (), {init: F(1)})
    assert fc["q"] == 1 and fc["survival"] == 0
    # M = n + m L = 2 + 2 = 4; |Ev| = n + 5m = 7; bound E tau <= M * |Ev|^M
    M = 2 + 1 * 2
    Emax = 2 + 5 * 1
    bound = M * (Emax ** M)

    def duration_condition_holds():
        for s in world.states:
            if s in E:
                continue
            ok = False
            n0, n1, e = s
            for name in world.enabled_names(s):
                if name == "decay_edge":
                    t = (n0, n1, e - 1)
                elif name == "decay_node_0":
                    t = (0, n1, e)
                elif name == "decay_node_1":
                    t = (n0, 0, e)
                else:
                    continue
                if V(t) < V(s):
                    ok = True
                    break
            if not ok:
                return False
        return True

    return {
        "n": 2, "L": 2, "m": 1,
        "state_space": len(world.states),
        "events": len(world.event_defs),
        "starting_state": list(init),
        "reachable_states": len(reach),
        "bottom_sccs": [list(C) for C in bottoms],
        "extinction_probability": str(fc["q"]),
        "exact_mean_extinction_time_from_start": str(k[init]),
        "rank_M": M,
        "event_count_Emax": Emax,
        "geometric_block_bound_M_times_Emax_pow_M": bound,
        "decay_rank_descent_condition_holds": duration_condition_holds(),
    }


def main():
    ex = examples()
    exh = exhaustive_3state()
    mini = mini_fabric_check()
    summary = {
        "model": "finite event-step Markov chains / local-event systems",
        "examples_and_exact_values": ex,
        "exhaustive_three_state_half_integral_kernels": exh,
        "miniature_symmetric_fabric": mini,
        "all_assertions_passed": True,
    }
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
