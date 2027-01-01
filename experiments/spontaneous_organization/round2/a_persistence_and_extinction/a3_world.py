#!/usr/bin/env python3
"""Round 2/3 Program A3: exact symmetric self-maintenance register worlds.

Independent re-specification of the symmetric Lane-C boundary-pathway /
decay-maintenance register model (Round-1 lane C, ``c_world.py``; Round-2 A1
``extinction_model.py``; Round-2 A4 ``register_model.py``) specialised to
explicit small potential-pair sets and edge-lifetime caps ``L``.

Everything here is exact integer / ``fractions.Fraction`` arithmetic.  No
sampling, no floating point, no randomness.  No physical, quantum or
gravitational claim is made; no global clock, metric, lattice or privileged
site is assumed.  "Time" below is always the declared process measure: the
number of uniformly selected enabled one-site local events.

World
-----
``n`` nodes with binary activity ``a_i`` and one edge register ``l_p`` per
supplied potential pair ``p`` with lifetime in ``{0,...,L}``.  Events (each
reads a declared local tuple and writes one site):

    decay_node_i   : a_i = 1 -> 0
    decay_edge_p   : l_p > 0 -> l_p - 1
    grow_p         : l_p = 0 and exactly one endpoint active -> l_p = 1
    conduct_i_to_j : a_i = 1, a_j = 0, l_p > 0 -> a_j = 1 (both directions)
    renew_p        : both endpoints active and 0 < l_p < L -> l_p = L

``rank(state) = #active nodes + sum_p l_p``.  Every decay lowers rank by one;
grow/conduct raise rank by one; renew raises rank by ``L - l_p >= 1``.  The
all-inactive/all-zero state is the unique absorbing state.

Symmetry and exact lumping
--------------------------
``Aut(P)`` permutes nodes preserving the pair set.  Every event is equivariant:
mapping the read tuple through ``g`` maps the enabled events bijectively to the
enabled events at ``g·state``, hence the chain is exactly lumpable on
``Aut(P)``-orbits.  Consequently every *symmetric* observable (expected
extinction time, survival probabilities, and the Perron/quasi-stationary
eigenstructure, which is unique up to scale on the irreducible active class)
is computed exactly on the orbit quotient.  See ``a3_study``/``a3_exact`` for
the explicit verification of equivariant profiles and for full-state
cross-checks on small worlds.

Parity theorem (L <= 2)
-----------------------
For ``L <= 2`` every enabled event changes ``rank`` by exactly +-1 (renew sends
lifetime 1 to L=2).  Hence with ``D = diag((-1)^{rank})`` one has
``D Q D = -Q`` for the transient matrix ``Q``: the spectrum is symmetric about
0, ``-rho`` is an eigenvalue alongside the Perron root ``rho``, the active
class is bipartite of period two, and starting from the rank-1 single seed the
extinction time ``T`` is almost surely odd with
``P(T > 2m+1) = P(T > 2m+2)``.
"""
from __future__ import annotations

import itertools
from collections import deque
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

State = Tuple[int, ...]
Pair = Tuple[int, int]


def pairs_for(n: int, kind: str) -> Tuple[Pair, ...]:
    """Supplied potential pair set P for the finite symmetric model."""
    if kind == "complete":
        return tuple((i, j) for i in range(n) for j in range(i + 1, n))
    if kind == "ring":
        if n == 1:
            return ()
        if n == 2:
            return ((0, 1),)
        out = {(min(i, (i + 1) % n), max(i, (i + 1) % n)) for i in range(n)}
        return tuple(sorted(out))
    if kind == "path":
        return tuple((i, i + 1) for i in range(n - 1))
    if kind == "star":
        return tuple((0, i) for i in range(1, n))
    raise ValueError(f"unknown pair kind {kind!r}")


def pair_label(i: int, j: int) -> str:
    a, b = (i, j) if i <= j else (j, i)
    return f"{a}{b}"


@dataclass(frozen=True)
class World:
    """One finite symmetric register world.

    ``seed`` is the initially active node of the single-seed initial condition
    (all edge registers start at 0).
    """

    n: int
    kind: str
    L: int
    seed: int = 0

    # -- structure ------------------------------------------------------
    @property
    def pairs(self) -> Tuple[Pair, ...]:
        return pairs_for(self.n, self.kind)

    @property
    def m(self) -> int:
        return len(self.pairs)

    @property
    def n_sites(self) -> int:
        return self.n + self.m

    @property
    def edge_site(self) -> Dict[Pair, int]:
        return {p: self.n + k for k, p in enumerate(self.pairs)}

    @property
    def initial(self) -> State:
        s = [0] * self.n_sites
        s[self.seed] = 1
        return tuple(s)

    @property
    def zero(self) -> State:
        return (0,) * self.n_sites

    @property
    def state_space_size(self) -> int:
        return 2 ** self.n * (self.L + 1) ** self.m

    def rank(self, state: State) -> int:
        return int(sum(int(v) for v in state))

    def active_count(self, state: State) -> int:
        return sum(1 for i in range(self.n) if int(state[i]) == 1)

    def edge_sum(self, state: State) -> int:
        return sum(int(state[self.n + k]) for k in range(self.m))

    def summary(self, state: State) -> Dict[str, int]:
        return {
            "rank": self.rank(state),
            "active_nodes": self.active_count(state),
            "positive_edges": sum(
                1 for k in range(self.m) if int(state[self.n + k]) > 0
            ),
            "edge_sum": self.edge_sum(state),
        }

    # -- local events (one-site writes) ---------------------------------
    def enabled_transitions(self, state: State) -> List[Tuple[str, State]]:
        n, L = self.n, self.L
        es = self.edge_site
        out: List[Tuple[str, State]] = []
        for i, j in self.pairs:
            eidx = es[(i, j)]
            e = int(state[eidx])
            a_i, a_j = int(state[i]), int(state[j])
            lab = pair_label(i, j)
            if e == 0 and a_i + a_j == 1:
                ns = list(state)
                ns[eidx] = 1
                out.append((f"grow_{lab}", tuple(ns)))
            if e > 0 and a_i == 1 and a_j == 0:
                ns = list(state)
                ns[j] = 1
                out.append((f"conduct_{i}_to_{j}", tuple(ns)))
            if e > 0 and a_j == 1 and a_i == 0:
                ns = list(state)
                ns[i] = 1
                out.append((f"conduct_{j}_to_{i}", tuple(ns)))
            if a_i == 1 and a_j == 1 and 1 <= e < L:
                ns = list(state)
                ns[eidx] = L
                out.append((f"renew_{lab}", tuple(ns)))
            if e > 0:
                ns = list(state)
                ns[eidx] = e - 1
                out.append((f"decay_edge_{lab}", tuple(ns)))
        for i in range(n):
            if int(state[i]) == 1:
                ns = list(state)
                ns[i] = 0
                out.append((f"decay_node_{i}", tuple(ns)))
        return out

    def enabled_count(self, state: State) -> int:
        return len(self.enabled_transitions(state))

    def all_states(self) -> Iterable[State]:
        edge_vals = list(itertools.product(range(self.L + 1), repeat=self.m))
        for nodes in itertools.product((0, 1), repeat=self.n):
            for ed in edge_vals:
                yield tuple(nodes) + tuple(ed)

    # -- automorphism group --------------------------------------------
    def automorphisms(self) -> List[Dict[int, int]]:
        pset = {(min(a, b), max(a, b)) for a, b in self.pairs}
        out: List[Dict[int, int]] = []
        for perm in itertools.permutations(range(self.n)):
            mapped = {
                (min(perm[a], perm[b]), max(perm[a], perm[b])) for a, b in pset
            }
            if mapped == pset:
                out.append({i: perm[i] for i in range(self.n)})
        out.sort(key=lambda d: tuple(d[i] for i in range(self.n)))
        return out

    def relabel(self, state: State, perm: Dict[int, int]) -> State:
        n = self.n
        out = [0] * self.n_sites
        es = self.edge_site
        for i in range(n):
            out[perm[i]] = int(state[i])
        for k, (a, b) in enumerate(self.pairs):
            x, y = sorted((perm[a], perm[b]))
            out[es[(x, y)]] = int(state[n + k])
        return tuple(out)

    def canonical(self, state: State, perms: Sequence[Dict[int, int]]) -> State:
        return min(self.relabel(state, p) for p in perms)

    # -- reachability ---------------------------------------------------
    def reachable_states(self) -> List[State]:
        start = self.initial
        seen = {start}
        stack = [start]
        while stack:
            s = stack.pop()
            for _, ns in self.enabled_transitions(s):
                if ns not in seen:
                    seen.add(ns)
                    stack.append(ns)
        return sorted(seen)

    def zero_reachable_from_all(self) -> Tuple[bool, int]:
        """Reverse-BFS check that every reachable state can reach ``zero``."""
        states = self.reachable_states()
        rev: Dict[State, List[State]] = {s: [] for s in states}
        for s in states:
            for _, ns in self.enabled_transitions(s):
                if ns in rev:
                    rev[ns].append(s)
        seen = {self.zero}
        stack = [self.zero]
        while stack:
            s = stack.pop()
            for prev in rev.get(s, []):
                if prev not in seen:
                    seen.add(prev)
                    stack.append(prev)
        failing = sum(1 for s in states if s not in seen)
        return failing == 0, failing


# ---------------------------------------------------------------------------
# Orbit quotient (exact lumping)
# ---------------------------------------------------------------------------


@dataclass
class Quotient:
    """Exact ``Aut(P)``-orbit quotient of the reachable transient chain."""

    world: World
    reps: List[State]                     # orbit representatives (BFS order)
    index: Dict[State, int]               # rep -> orbit index
    counts: List[Dict[int, int]]          # orbit i -> {orbit j | -1(zero): #events}
    enabled: List[int]                    # enabled event count d_i at rep i
    zero_orbit: Optional[int]             # orbit index of zero state (None if absent)
    initial_orbit: int
    n_perms: int
    active: List[bool]                    # orbit has >= 1 active node
    world_reachable_state_count: int
    canonical_states_seen: int

    # -- index sets -----------------------------------------------------
    @property
    def a_orbits(self) -> List[int]:
        """Orbit indices of the transient active class (>= 1 active node)."""
        return [i for i in range(len(self.reps)) if self.active[i]]

    @property
    def d_orbits(self) -> List[int]:
        """Orbit indices of the transient doomed class (0 active, nonzero edges)."""
        return [i for i in range(len(self.reps)) if not self.active[i]]

    @property
    def transient_orbits(self) -> List[int]:
        return list(range(len(self.reps)))

    @property
    def absorbed_index(self) -> int:
        """Sentinel index used for the absorbing all-zero orbit."""
        return len(self.reps)

    def to_zero_prob(self, i: int) -> Fraction:
        """One-step probability of hitting the absorbing zero orbit."""
        c = self.counts[i].get(-1, 0)
        return Fraction(c, self.enabled[i]) if self.enabled[i] else Fraction(0)


def build_quotient(world: World, time_box_states: Optional[int] = None) -> Quotient:
    """BFS the orbit quotient from the single-seed initial orbit.

    Transitions are computed from orbit representatives only.  Exact lumpability
    follows from the group-equivariance of every local event (see module
    docstring); ``a3_exact.verify_equivariant_profiles`` additionally checks it
    by explicit enumeration on small worlds.
    """
    perms = world.automorphisms()
    zero = world.zero
    cache: Dict[State, State] = {}

    def canon(s: State) -> State:
        c = cache.get(s)
        if c is None:
            c = world.canonical(s, perms)
            cache[s] = c
        return c

    c0 = canon(world.initial)
    reps: List[State] = [c0]
    index: Dict[State, int] = {c0: 0}
    counts: List[Dict[int, int]] = []
    enabled: List[int] = []
    dq = deque([c0])
    while dq:
        r = dq.popleft()
        trans = world.enabled_transitions(r)
        cnt: Dict[int, int] = {}
        for _, ns in trans:
            c = canon(ns)
            if c == zero:
                j = -1
            else:
                j = index.get(c)
                if j is None:
                    j = len(reps)
                    index[c] = j
                    reps.append(c)
                    dq.append(c)
            cnt[j] = cnt.get(j, 0) + 1
        counts.append(cnt)
        enabled.append(len(trans))
        if time_box_states is not None and len(reps) > time_box_states:
            raise RuntimeError("orbit quotient exceeded declared time box")
    zero_orbit = index.get(zero)
    active = [world.active_count(r) > 0 for r in reps]
    return Quotient(
        world=world,
        reps=reps,
        index=index,
        counts=counts,
        enabled=enabled,
        zero_orbit=zero_orbit,
        initial_orbit=0,
        n_perms=len(perms),
        active=active,
        world_reachable_state_count=len(world.reachable_states()),
        canonical_states_seen=len(cache),
    )


# ---------------------------------------------------------------------------
# Rational sparse matrices assembled from the quotient
# ---------------------------------------------------------------------------


def _orbit_indices(q: Quotient, orbits: Sequence[int]) -> Dict[int, int]:
    return {o: k for k, o in enumerate(orbits)}


def rational_block(
    q: Quotient, rows_orbits: Sequence[int], col_orbits: Sequence[int]
) -> List[Dict[int, Fraction]]:
    """Exact rational transition block rows_orbits x col_orbits.

    Entries are ``Q[i][j] = #events rep_i -> orbit j / d_i``; transitions to
    orbits outside ``col_orbits`` (zero, D class, other parity) are dropped.
    """
    cidx = _orbit_indices(q, col_orbits)
    out: List[Dict[int, Fraction]] = []
    for ro in rows_orbits:
        d = q.enabled[ro]
        row: Dict[int, Fraction] = {}
        if d:
            for jo, c in q.counts[ro].items():
                if jo in cidx:
                    row[cidx[jo]] = Fraction(c, d)
        out.append(row)
    return out


def integer_block(
    q: Quotient, rows_orbits: Sequence[int], col_orbits: Sequence[int]
) -> Tuple[List[Dict[int, int]], List[int]]:
    """Integer transition-count block ``(M, d)``: ``Q = diag(d)^{-1} M``."""
    cidx = _orbit_indices(q, col_orbits)
    out: List[Dict[int, int]] = []
    ds: List[int] = []
    for ro in rows_orbits:
        d = q.enabled[ro]
        row: Dict[int, int] = {}
        if d:
            for jo, c in q.counts[ro].items():
                if jo in cidx:
                    row[cidx[jo]] = c
        out.append(row)
        ds.append(d)
    return out, ds


def dense_block_from_sparse(
    rows: Sequence[Dict[int, Fraction]], n_rows: int, n_cols: int
) -> List[List[Fraction]]:
    out = [[Fraction(0)] * n_cols for _ in range(n_rows)]
    for i, row in enumerate(rows):
        for j, v in row.items():
            out[i][j] = v
    return out


# ---------------------------------------------------------------------------
# Exact finite-horizon survival (quotient and full state graph)
# ---------------------------------------------------------------------------


def survival_quotient(q: Quotient, horizons: Sequence[int]) -> List[Fraction]:
    """Exact ``P(T > h)`` under uniform enabled-event selection, on the quotient."""
    hmax = max(horizons)
    hset = set(horizons)
    absorbed = q.absorbed_index
    dist: Dict[int, Fraction] = {q.initial_orbit: Fraction(1)}
    out: List[Fraction] = []
    for h in range(hmax + 1):
        if h in hset:
            out.append(
                sum((p for o, p in dist.items() if o != absorbed), Fraction(0))
            )
        if h == hmax:
            break
        nxt: Dict[int, Fraction] = {}
        for o, p in dist.items():
            if o == absorbed:
                nxt[o] = nxt.get(o, Fraction(0)) + p
                continue
            d = q.enabled[o]
            share = p / d
            for jo, c in q.counts[o].items():
                jj = absorbed if jo == -1 else jo
                nxt[jj] = nxt.get(jj, Fraction(0)) + share * c
        dist = nxt
    return out


def survival_full(world: World, horizons: Sequence[int]) -> List[Fraction]:
    """Exact ``P(T > h)`` on the full labelled state graph (no lumping)."""
    hmax = max(horizons)
    hset = set(horizons)
    zero = world.zero
    dist: Dict[State, Fraction] = {world.initial: Fraction(1)}
    out: List[Fraction] = []
    for h in range(hmax + 1):
        if h in hset:
            out.append(sum((p for s, p in dist.items() if s != zero), Fraction(0)))
        if h == hmax:
            break
        nxt: Dict[State, Fraction] = {}
        for s, p in dist.items():
            trans = world.enabled_transitions(s)
            if not trans:
                nxt[s] = nxt.get(s, Fraction(0)) + p
                continue
            share = p / len(trans)
            for _, ns in trans:
                nxt[ns] = nxt.get(ns, Fraction(0)) + share
        dist = nxt
    return out


# ---------------------------------------------------------------------------
# Exact structural identities
# ---------------------------------------------------------------------------


def rank_step_parity_ok(world: World) -> Tuple[bool, Optional[int]]:
    """Verify every enabled event changes rank by +-1 on all *reachable* states.

    For ``L <= 2`` this always holds (proof in module docstring); for ``L >= 3``
    ``renew`` can jump by more than 1 and this returns ``(False, witness_rank)``.
    Checked on the orbit quotient representatives (rank is orbit invariant) and
    independently on the full state graph for small worlds in ``a3_exact``.
    """
    q = build_quotient(world)
    for r in q.reps:
        rk = world.rank(r)
        for _, ns in world.enabled_transitions(r):
            d = world.rank(ns) - rk
            if abs(d) != 1:
                return False, rk
    return True, None


def bipartite_sign_matrix_checks(q: Quotient, orbits: Sequence[int]) -> bool:
    """Exact check ``D Q D = -Q`` on the given orbit block (D=(-1)^rank)."""
    idx = _orbit_indices(q, orbits)
    for ro in orbits:
        d = q.enabled[ro]
        sr = 1 if q.world.rank(q.reps[ro]) % 2 == 0 else -1
        for jo, c in q.counts[ro].items():
            if jo not in idx:
                continue
            sj = 1 if q.world.rank(q.reps[jo]) % 2 == 0 else -1
            # D Q D entry = sr * Q[ro,jo] * sj ; must equal -Q[ro,jo] -> sr*sj = -1
            if sr * sj != -1:
                return False
        if d == 0:
            return False
    return True
