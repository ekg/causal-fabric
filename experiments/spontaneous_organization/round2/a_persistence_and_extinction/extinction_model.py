"""Independent finite-state specification of the Lane-C symmetric model.

Round-2 Program A (persistence and extinction), task A1.

The model is the rootless, symmetric local-event self-maintenance model of
Round-1 lane C (see
``experiments/spontaneous_organization/lanes/c_self_maintenance/c_world.py``),
specialized to a finite node set ``Fin n``, a supplied potential pair set
``P`` and edge-lifetime alphabet ``{0, ..., L}``.

This module is written independently from ``c_world.py`` so that the transition
rules can be checked against the frozen Round-1 implementation transition by
transition on the full finite state space.  All arithmetic is exact integer or
``fractions.Fraction`` arithmetic; no sampling or floating point is used.

State layout (same as the frozen model):
  sites 0 .. n-1      : node activity bits a_i in {0,1}
  site n+k            : lifetime l_{p_k} in {0,...,L} for pair p_k in P

Every event reads a declared local tuple and writes exactly one site:

  decay_node_i   : a_i = 1 -> 0
  decay_edge_p   : l_p > 0 -> l_p - 1
  grow_p         : l_p = 0 and exactly one endpoint active -> 1
  conduct_i_to_j : a_i = 1, a_j = 0, l_{ij} > 0 -> a_j = 1
  renew_p        : both endpoints active and 0 < l_p < L -> L

The decay events are the "spontaneous damage" events.  The model's rank
function is

  R(state) = number of active nodes + sum_p l_p.

Every decay event lowers R by exactly 1; every constructive event raises R by
at least 1.  The all-inactive/all-zero state is the unique state with R = 0 and
the unique state with no enabled event.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from pathlib import Path
from typing import Dict, Iterable, Iterator, List, Optional, Sequence, Tuple

Pair = Tuple[int, int]


def pairs_for(n: int, kind: str) -> Tuple[Pair, ...]:
    """Supplied potential pair set P for the finite symmetric model."""
    if kind == "complete":
        return tuple((i, j) for i in range(n) for j in range(i + 1, n))
    if kind == "ring":
        out = {(i, (i + 1) % n) for i in range(n)}
        return tuple(sorted((min(a, b), max(a, b)) for a, b in out))
    if kind == "path":
        return tuple((i, i + 1) for i in range(n - 1))
    if kind == "two_pairs":
        if n != 4:
            raise ValueError("two_pairs defined for n=4")
        return ((0, 1), (2, 3))
    raise ValueError(kind)


def pair_label(i: int, j: int) -> str:
    a, b = (i, j) if i < j else (j, i)
    return f"{a}{b}"


@dataclass(frozen=True)
class Action:
    """One named local event of the symmetric model."""

    name: str
    kind: str  # decay_node | decay_edge | grow | conduct | renew
    pair_index: Optional[int] = None
    node: Optional[int] = None
    source: Optional[int] = None
    target: Optional[int] = None

    @property
    def is_decay(self) -> bool:
        return self.kind in ("decay_node", "decay_edge")


class SymmetricModel:
    """Finite symmetric model on n nodes and supplied potential pairs P."""

    def __init__(self, n: int, kind: str, L: int):
        if n < 1:
            raise ValueError("n must be positive")
        if L < 1:
            raise ValueError("L must be positive")
        self.n = int(n)
        self.kind = kind
        self.L = int(L)
        self.pairs: Tuple[Pair, ...] = pairs_for(n, kind)
        self.m = len(self.pairs)
        self.state_size = 2 ** self.n * (self.L + 1) ** self.m
        self.zero_state: Tuple[int, ...] = (0,) * (self.n + self.m)
        self.initial_state: Tuple[int, ...] = self.single_seed_state(0)
        self.actions: Tuple[Action, ...] = self._build_actions()
        self.action_index: Dict[str, int] = {
            a.name: k for k, a in enumerate(self.actions)
        }
        self._pairs_by_node: Tuple[Tuple[int, ...], ...] = self._build_incident_pairs()

    # ---- construction -------------------------------------------------

    def _build_actions(self) -> Tuple[Action, ...]:
        actions: List[Action] = []
        for p, (i, j) in enumerate(self.pairs):
            label = pair_label(i, j)
            actions.append(Action(f"grow_{label}", "grow", pair_index=p))
            actions.append(Action(f"renew_{label}", "renew", pair_index=p))
            actions.append(Action(f"decay_edge_{label}", "decay_edge", pair_index=p))
            actions.append(Action(f"conduct_{i}_to_{j}", "conduct", pair_index=p, source=i, target=j))
            actions.append(Action(f"conduct_{j}_to_{i}", "conduct", pair_index=p, source=j, target=i))
        for i in range(self.n):
            actions.append(Action(f"decay_node_{i}", "decay_node", node=i))
        # Canonical name order matches c_world's sorted action-names order.
        return tuple(sorted(actions, key=lambda a: a.name))

    def _build_incident_pairs(self) -> Tuple[Tuple[int, ...], ...]:
        out: List[List[int]] = [[] for _ in range(self.n)]
        for p, (i, j) in enumerate(self.pairs):
            out[i].append(p)
            out[j].append(p)
        return tuple(tuple(sorted(v)) for v in out)

    def single_seed_state(self, seed: int) -> Tuple[int, ...]:
        if not (0 <= seed < self.n):
            raise ValueError("seed out of range")
        s = [0] * (self.n + self.m)
        s[seed] = 1
        return tuple(s)

    def all_inactive_state(self) -> Tuple[int, ...]:
        return self.zero_state

    # ---- state helpers ------------------------------------------------

    def node_active(self, state: Sequence[int], i: int) -> bool:
        return int(state[i]) == 1

    def edge_lifetime(self, state: Sequence[int], p: int) -> int:
        return int(state[self.n + p])

    def rank(self, state: Sequence[int]) -> int:
        """R(state) = # active nodes + sum of edge lifetimes."""
        return int(sum(int(x) for x in state))

    def is_extinction(self, state: Sequence[int]) -> bool:
        return all(int(x) == 0 for x in state)

    def is_zero_state(self, state: Sequence[int]) -> bool:
        return self.rank(state) == 0

    def state_summary(self, state: Sequence[int]) -> Dict[str, int]:
        return {
            "rank": self.rank(state),
            "active_nodes": sum(1 for i in range(self.n) if state[i] == 1),
            "positive_edges": sum(
                1 for p in range(self.m) if self.edge_lifetime(state, p) > 0
            ),
            "edge_lifetime_sum": sum(
                self.edge_lifetime(state, p) for p in range(self.m)
            ),
        }

    # ---- energy / rules ------------------------------------------------

    def is_enabled(self, state: Sequence[int], action: Action) -> bool:
        """Enabled predicate, independently specified from the local event rules."""
        k = action.kind
        if k == "decay_node":
            assert action.node is not None
            return int(state[action.node]) == 1
        if k == "decay_edge":
            assert action.pair_index is not None
            return self.edge_lifetime(state, action.pair_index) > 0
        if k == "grow":
            assert action.pair_index is not None
            i, j = self.pairs[action.pair_index]
            return (
                self.edge_lifetime(state, action.pair_index) == 0
                and int(state[i]) + int(state[j]) == 1
            )
        if k == "renew":
            assert action.pair_index is not None
            i, j = self.pairs[action.pair_index]
            ell = self.edge_lifetime(state, action.pair_index)
            return int(state[i]) == 1 and int(state[j]) == 1 and 0 < ell < self.L
        if k == "conduct":
            assert action.pair_index is not None
            assert action.source is not None and action.target is not None
            return (
                int(state[action.source]) == 1
                and int(state[action.target]) == 0
                and self.edge_lifetime(state, action.pair_index) > 0
            )
        raise ValueError(k)

    def step(self, state: Sequence[int], action: Action) -> Optional[Tuple[int, ...]]:
        """Apply one enabled event (one-site write); return None if disabled."""
        if not self.is_enabled(state, action):
            return None
        out = list(int(v) for v in state)
        k = action.kind
        if k == "decay_node":
            assert action.node is not None
            out[action.node] = 0
        elif k == "decay_edge":
            assert action.pair_index is not None
            site = self.n + action.pair_index
            out[site] = out[site] - 1
        elif k == "grow":
            assert action.pair_index is not None
            out[self.n + action.pair_index] = 1
        elif k == "renew":
            assert action.pair_index is not None
            out[self.n + action.pair_index] = self.L
        elif k == "conduct":
            assert action.target is not None
            out[action.target] = 1
        else:  # pragma: no cover - exhaustive by construction
            raise ValueError(k)
        return tuple(out)

    # ---- enumeration --------------------------------------------------

    def all_states(self) -> Iterator[Tuple[int, ...]]:
        """Enumerate the full finite state space in a deterministic order."""
        for nodes in product((0, 1), repeat=self.n):
            for edges in product(range(self.L + 1), repeat=self.m):
                yield tuple(nodes) + tuple(edges)

    def enabled_actions(
        self, state: Sequence[int], decay_only: bool = False
    ) -> Tuple[int, ...]:
        """Indices of enabled actions (optionally restricted to decay events)."""
        out: List[int] = []
        for k, action in enumerate(self.actions):
            if decay_only and not action.is_decay:
                continue
            if self.is_enabled(state, action):
                out.append(k)
        return tuple(out)

    def all_decay_word(self, state: Sequence[int]) -> Tuple[str, ...]:
        """Canonical one-site-write all-active-decay sequence to extinction.

        First decay every active node, then decay every positive edge register
        to zero.  The word length equals rank(state).
        """
        word: List[str] = []
        for i in range(self.n):
            if int(state[i]) == 1:
                word.append(f"decay_node_{i}")
        for p in range(self.m):
            ell = self.edge_lifetime(state, p)
            label = pair_label(*self.pairs[p])
            word.extend([f"decay_edge_{label}"] * ell)
        return tuple(word)

    def run_action_names(
        self, state: Sequence[int], word: Sequence[str]
    ) -> Optional[Tuple[int, ...]]:
        cur: Optional[Tuple[int, ...]] = tuple(int(v) for v in state)
        for name in word:
            if cur is None:
                return None
            cur = self.step(cur, self.actions[self.action_index[name]])
        return cur

    # ---- exact quantities --------------------------------------------

    def uniform_enabled_distribution(
        self, state: Sequence[int]
    ) -> Tuple[Fraction, Dict[int, Fraction]]:
        """Uniform distribution over enabled actions (or empty if none)."""
        enabled = self.enabled_actions(state)
        if not enabled:
            return Fraction(0), {}
        share = Fraction(1, len(enabled))
        return share, {k: share for k in enabled}


def load_round1_c_world():
    """Import the frozen Round-1 lane-C module for cross-checking (read-only)."""
    import sys

    here = Path(__file__).resolve()
    root = next(p for p in here.parents if (p / ".git").exists())
    lane = root / "experiments" / "spontaneous_organization" / "lanes" / "c_self_maintenance"
    ao = root / "experiments" / "autonomous_organization"
    for p in (str(lane), str(ao)):
        if p not in sys.path:
            sys.path.append(p)
    import c_world  # type: ignore

    return c_world
