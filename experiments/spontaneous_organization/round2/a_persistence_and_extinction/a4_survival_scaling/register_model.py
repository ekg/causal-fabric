#!/usr/bin/env python3
"""Self-contained exact semantics for the Round-1 Lane-C symmetric register model.

This is a minimal reimplementation (for Round 2 Program A4 scaling work) of the
symmetric boundary-pathway / decay-maintenance world documented in
``experiments/spontaneous_organization/lanes/c_self_maintenance/c_world.py``.
It is used here only read-only as a finite reference world.  No prior lane file
is modified.

World data
----------
* ``n`` nodes (binary active/inactive) and a supplied undirected potential pair
  set ``pairs`` (complete or ring here).
* One edge register per potential pair with lifetime in ``0..L``.
* Events (one-site writes; rates not used; enabled-event selection is uniform):
    grow_{ij}: edge 0, exactly one endpoint active -> edge := 1
    conduct_{i->j}: i active, j inactive, edge > 0 -> j := 1
    renew_{ij}: both endpoints active, 1 <= edge < L -> edge := L
    decay_edge_{ij}: edge > 0 -> edge := edge - 1
    decay_node_i: i active -> i := 0

The all-inactive, all-zero-edge state is absorbing.  No global clock, metric,
lattice or privileged node is assumed: every rule is equivariant under the
automorphism group of the supplied potential pair set.

This module writes nothing and has no third-party dependencies.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

State = Tuple[int, ...]


def pairs_for(n: int, kind: str) -> Tuple[Tuple[int, int], ...]:
    if kind == "complete":
        return tuple((i, j) for i in range(n) for j in range(i + 1, n))
    if kind == "ring":
        out = {(min(i, (i + 1) % n), max(i, (i + 1) % n)) for i in range(n)}
        if n == 2:
            out = {(0, 1)}
        if n == 1:
            out = set()
        return tuple(sorted(out))
    if kind == "path":
        return tuple((i, i + 1) for i in range(n - 1))
    raise ValueError(f"unknown pair kind {kind!r}")


def pair_label(i: int, j: int) -> str:
    a, b = (i, j) if i <= j else (j, i)
    return f"{a}{b}"


@dataclass(frozen=True)
class RegisterWorld:
    n: int
    kind: str
    L: int
    seed: int = 0

    @property
    def pairs(self) -> Tuple[Tuple[int, int], ...]:
        return pairs_for(self.n, self.kind)

    @property
    def edge_site(self) -> Dict[Tuple[int, int], int]:
        return {p: self.n + k for k, p in enumerate(self.pairs)}

    @property
    def n_sites(self) -> int:
        return self.n + len(self.pairs)

    @property
    def initial(self) -> State:
        s = [0] * self.n_sites
        s[self.seed] = 1
        return tuple(s)

    @property
    def all_zero(self) -> State:
        return (0,) * self.n_sites

    def enabled_transitions(self, state: State) -> List[Tuple[str, State]]:
        """Return every enabled named event and its one-site successor."""
        n = self.n
        L = self.L
        es = self.edge_site
        out: List[Tuple[str, State]] = []
        for i, j in self.pairs:
            eidx = es[(i, j)]
            e = int(state[eidx])
            ai, aj = int(state[i]), int(state[j])
            label = pair_label(i, j)

            # grow: symmetric XOR boundary rule, only when edge absent
            if e == 0 and ai + aj == 1:
                ns = list(state)
                ns[eidx] = 1
                out.append((f"grow_{label}", tuple(ns)))
            # conduct in both directions
            if e > 0 and ai == 1 and aj == 0:
                ns = list(state)
                ns[j] = 1
                out.append((f"conduct_{i}_to_{j}", tuple(ns)))
            if e > 0 and aj == 1 and ai == 0:
                ns = list(state)
                ns[i] = 1
                out.append((f"conduct_{j}_to_{i}", tuple(ns)))
            # renew interior pathway
            if ai == 1 and aj == 1 and 1 <= e < L:
                ns = list(state)
                ns[eidx] = L
                out.append((f"renew_{label}", tuple(ns)))
            # local edge decay
            if e > 0:
                ns = list(state)
                ns[eidx] = e - 1
                out.append((f"decay_edge_{label}", tuple(ns)))
        for i in range(n):
            if int(state[i]) == 1:
                ns = list(state)
                ns[i] = 0
                out.append((f"decay_node_{i}", tuple(ns)))
        return out

    def all_states(self) -> Iterable[State]:
        node_vals = itertools.product((0, 1), repeat=self.n)
        edge_vals = list(itertools.product(range(self.L + 1), repeat=len(self.pairs)))
        for nodes in node_vals:
            for ed in edge_vals:
                yield tuple(nodes) + tuple(ed)

    def graph_automorphisms(self) -> List[Dict[int, int]]:
        pset = {(min(a, b), max(a, b)) for a, b in self.pairs}
        out: List[Dict[int, int]] = []
        for perm_tuple in itertools.permutations(range(self.n)):
            mapped = {
                (min(perm_tuple[a], perm_tuple[b]), max(perm_tuple[a], perm_tuple[b]))
                for a, b in pset
            }
            if mapped == pset:
                out.append({i: perm_tuple[i] for i in range(self.n)})
        out.sort(key=lambda d: tuple(d[i] for i in range(self.n)))
        return out

    def relabel(self, state: State, perm: Dict[int, int]) -> State:
        n = self.n
        out = [0] * self.n_sites
        for i in range(n):
            out[perm[i]] = int(state[i])
        for k, (a, b) in enumerate(self.pairs):
            x, y = sorted((perm[a], perm[b]))
            site = self.edge_site[(x, y)]
            out[site] = int(state[n + k])
        return tuple(out)

    def canonical(self, state: State, perms: Sequence[Dict[int, int]]) -> State:
        return min(self.relabel(state, p) for p in perms)

    def reachable(self, start: Optional[State] = None) -> List[State]:
        start = self.initial if start is None else tuple(start)
        seen = {start}
        stack = [start]
        while stack:
            s = stack.pop()
            for _, ns in self.enabled_transitions(s):
                if ns not in seen:
                    seen.add(ns)
                    stack.append(ns)
        return sorted(seen)

    def reachable_from_every_state_to_zero(self) -> Tuple[bool, int]:
        """Check whether all-zero is reachable from every reachable state.

        Returns ``(ok, number_of_failing_states)``.  Because edges can always
        decay and active nodes can always decay, this is a finite check for the
        declared small worlds; it is not needed for any asymptotic claim.
        """
        states = self.reachable()
        rev: Dict[State, List[State]] = {s: [] for s in states}
        for s in states:
            for _, ns in self.enabled_transitions(s):
                if ns in rev:
                    rev[ns].append(s)
        seen = {self.all_zero}
        stack = [self.all_zero]
        while stack:
            s = stack.pop()
            for prev in rev.get(s, []):
                if prev not in seen:
                    seen.add(prev)
                    stack.append(prev)
        failing = sum(1 for s in states if s not in seen)
        return failing == 0, failing

    def quotient_system(self):
        """Exact orbit-quotient first-step system for expected UES event count.

        Returns a dictionary with:
          reachable_count, orbits, transient, equations (list of dict
          {transient_index: Fraction coefficient}), rhs (all 1), initial_index,
          all_zero_index (None), quotient_checks.
        """
        from collections import deque
        from fractions import Fraction

        perms = self.graph_automorphisms()
        states = self.reachable()
        orbits: Dict[State, List[State]] = {}
        for s in states:
            c = self.canonical(s, perms)
            orbits.setdefault(c, []).append(s)
        reps = sorted(orbits)
        az = self.all_zero
        transient = [c for c in reps if c != az]
        tidx = {c: i for i, c in enumerate(transient)}
        M = len(transient)
        rows: List[Dict[int, Fraction]] = []
        rhs = [Fraction(1)] * M
        for c in transient:
            trans = self.enabled_transitions(c)
            d = len(trans)
            row: Dict[int, Fraction] = {tidx[c]: Fraction(1)}
            for _, ns in trans:
                oc = self.canonical(ns, perms)
                if oc == az:
                    continue
                j = tidx[oc]
                row[j] = row.get(j, Fraction(0)) - Fraction(1, d)
            rows.append({j: v for j, v in row.items() if v != 0})
        c0 = self.canonical(self.initial, perms)
        initial_index = tidx[c0]
        # Equivariance diagnostic: every representative of each orbit has the
        # same multiset of next-orbit multiplicities and enabled count.
        equivariant = True
        for c, members in orbits.items():
            if c == az:
                continue
            profiles = set()
            for s in members:
                prof: Dict[Optional[State], int] = {}
                for _, ns in self.enabled_transitions(s):
                    oc = self.canonical(ns, perms)
                    prof[oc] = prof.get(oc, 0) + 1
                profiles.add(tuple(sorted((k if k != az else (), v) for k, v in prof.items())))
            if len(profiles) != 1:
                equivariant = False
                break
        return {
            "reachable_count": len(states),
            "orbit_count": len(reps),
            "transient": transient,
            "orbit_members": orbits,
            "equations": rows,
            "rhs": rhs,
            "initial_index": initial_index,
            "equivariant_profiles": equivariant,
            "permutations_checked": len(perms),
        }
