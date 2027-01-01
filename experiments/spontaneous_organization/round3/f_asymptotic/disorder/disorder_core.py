"""Exact finite-budget self-maintenance model with topology and quenched disorder.

The model is the symmetric, rootless local-event self-maintenance fabric of
Round 1 Lane C and Round 2 A1/A2, specialized to ``n`` nodes, a supplied
potential pair set ``P``, and edge-lifetime alphabet ``{0, ..., L}``:

* node sites ``a_i in {0, 1}`` (active/inactive);
* pair sites ``ell_p in {0, ..., L}`` for each potential pair ``p in P``;
* events (each reads declared sites and writes exactly one site):
  - ``decay_node_i``: ``a_i: 1 -> 0`` (spontaneous damage);
  - ``decay_edge_p``: ``ell_p > 0 -> ell_p - 1`` (spontaneous damage);
  - ``grow_p``: ``ell_p = 0`` and exactly one endpoint active -> ``1``;
  - ``conduct_i_to_j``: ``a_i = 1``, ``a_j = 0``, ``ell_ij > 0`` -> ``a_j = 1``;
  - ``renew_p``: both endpoints active and ``0 < ell_p < L`` -> ``L``.

Quenched variants are explicit finite potential-graph changes made once:

* quenched topology disorder: a fixed subset of potential pairs is absent
  (``disabled_pairs``), or a fixed node is removed with its incident pairs
  (``removed_nodes``);
* quenched damage from a formed organization: the same permanent deletion is
  applied to an already organized state (equivalently, restrict the state to
  the remaining nodes/pairs).

Process measures used here are declared specializations, not physical clocks:

* **budget**: number of applied local events (integer cost);
* **uniform enabled-event selection**: at each nonterminal state every enabled
  action has probability ``1 / #enabled``; the terminal all-inactive/all-zero
  state has no enabled action (absorbing).  All probabilities are exact
  ``fractions.Fraction`` values; no sampling or floating point is used.

The predicates separate operational organization levels:

* ``collective``: at least two active nodes connected by positive interior edges;
* ``closed_collective``: collective with no positive boundary/orphan edges;
* ``cycle_core``: closed collective where every active node has interior degree
  at least two;
* ``saturated_*``: additionally every positive edge register equals ``L``
  (fully renewed, not merely positive).

No global clock, metric, lattice, physical dimension, or physical lift is
assumed.  The supplied potential graph is an explicitly declared finite
specialization used to compare topologies.
"""
from __future__ import annotations

from collections import deque
from fractions import Fraction
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

Pair = Tuple[int, int]
State = Tuple[int, ...]
Goal = Callable[[State], bool]

CONSTRUCTIVE_KINDS = ("grow", "conduct", "renew")
DECAY_KINDS = ("decay_node", "decay_edge")


# ---------------------------------------------------------------------------
# Topology generators and state construction
# ---------------------------------------------------------------------------

def normalize_pairs(pairs: Iterable[Pair]) -> Tuple[Pair, ...]:
    """Return sorted, deduplicated undirected pairs ``(min, max)``."""
    return tuple(sorted({(min(int(a), int(b)), max(int(a), int(b))) for a, b in pairs}))


def pairs_for(n: int, kind: str) -> Tuple[Pair, ...]:
    """Named finite potential pair sets.  No topology is privileged."""
    n = int(n)
    if kind == "complete":
        return tuple((i, j) for i in range(n) for j in range(i + 1, n))
    if kind == "ring":
        out = {(i, (i + 1) % n) for i in range(n)}
        return normalize_pairs(out)
    if kind == "path":
        return tuple((i, i + 1) for i in range(n - 1))
    if kind == "star":
        return tuple((0, i) for i in range(1, n))
    if kind == "two_pairs":
        if n != 4:
            raise ValueError("two_pairs is defined for n=4")
        return ((0, 1), (2, 3))
    if kind == "grid2x3":
        if n != 6:
            raise ValueError("grid2x3 is defined for n=6")
        pairs = []
        for r in range(2):
            for c in range(3):
                i = 3 * r + c
                if c + 1 < 3:
                    pairs.append((i, i + 1))
                if r + 1 < 2:
                    pairs.append((i, i + 3))
        return normalize_pairs(pairs)
    raise ValueError(f"unknown topology kind: {kind}")


def pair_label(i: int, j: int) -> str:
    a, b = (int(i), int(j)) if i < j else (int(j), int(i))
    return f"{a}{b}"


# ---------------------------------------------------------------------------
# Exact finite symmetric self-maintenance world
# ---------------------------------------------------------------------------

class SelfMaintenanceWorld:
    """Finite local-event world with optional quenched pair/node removal."""

    def __init__(
        self,
        n: int,
        pairs: Sequence[Pair],
        L: int = 2,
        disabled_pairs: Sequence[Pair] = (),
        removed_nodes: Sequence[int] = (),
    ):
        if int(n) < 1:
            raise ValueError("n must be positive")
        if int(L) < 1:
            raise ValueError("L must be positive")
        self.n = int(n)
        self.L = int(L)
        self.base_pairs = normalize_pairs(pairs)
        self.removed_nodes = frozenset(int(i) for i in removed_nodes)
        if any(i < 0 or i >= self.n for i in self.removed_nodes):
            raise ValueError("removed node out of range")
        self.disabled_pairs = frozenset(normalize_pairs(disabled_pairs))
        if not self.disabled_pairs.issubset(set(self.base_pairs)):
            raise ValueError("disabled pair is not in the base pair set")
        self.pairs: Tuple[Pair, ...] = tuple(
            p
            for p in self.base_pairs
            if p not in self.disabled_pairs
            and p[0] not in self.removed_nodes
            and p[1] not in self.removed_nodes
        )
        self.m = len(self.pairs)
        self.nominal_state_size = 2 ** self.n * (self.L + 1) ** self.m
        self.actions: Tuple[Tuple[str, int, Optional[Tuple[int, int]]], ...] = self._build_actions()
        self.action_index: Dict[str, int] = {
            self.action_name(a): k for k, a in enumerate(self.actions)
        }

    # ---- action encoding ------------------------------------------------

    def _build_actions(self) -> Tuple[Tuple[str, int, Optional[Tuple[int, int]]], ...]:
        acts: List[Tuple[str, int, Optional[Tuple[int, int]]]] = []
        for p, (i, j) in enumerate(self.pairs):
            acts.append(("grow", p, None))
            acts.append(("renew", p, None))
            acts.append(("decay_edge", p, None))
            acts.append(("conduct", p, (i, j)))
            acts.append(("conduct", p, (j, i)))
        for i in range(self.n):
            if i not in self.removed_nodes:
                acts.append(("decay_node", i, None))
        return tuple(sorted(acts, key=self.action_name))

    def action_name(self, action: Tuple[str, int, Optional[Tuple[int, int]]]) -> str:
        kind, p, extra = action
        if kind == "conduct":
            assert extra is not None
            return f"conduct_{extra[0]}_to_{extra[1]}"
        if kind == "decay_node":
            return f"decay_node_{p}"
        i, j = self.pairs[p]
        return f"{kind}_{pair_label(i, j)}"

    def action_by_name(self, name: str) -> Tuple[str, int, Optional[Tuple[int, int]]]:
        return self.actions[self.action_index[name]]

    # ---- states ---------------------------------------------------------

    def empty_state(self) -> State:
        return (0,) * (self.n + self.m)

    def seed_state(self, seed: int) -> State:
        if seed in self.removed_nodes or not (0 <= seed < self.n):
            raise ValueError("seed unavailable")
        s = [0] * (self.n + self.m)
        s[seed] = 1
        return tuple(s)

    def state_from(
        self,
        active_nodes: Sequence[int],
        edge_lifetimes: Optional[Dict[Pair, int]] = None,
    ) -> State:
        """Build a state in this world's layout; disabled pairs are absent."""
        s = [0] * (self.n + self.m)
        for i in active_nodes:
            if i in self.removed_nodes:
                raise ValueError(f"node {i} is removed")
            s[int(i)] = 1
        for pair, val in (edge_lifetimes or {}).items():
            p = (min(int(pair[0]), int(pair[1])), max(int(pair[0]), int(pair[1])))
            if p not in self.pairs:
                raise ValueError(f"pair {p} is not present in this world")
            if not (0 <= int(val) <= self.L):
                raise ValueError("edge lifetime out of range")
            s[self.n + self.pairs.index(p)] = int(val)
        return tuple(s)

    def node_active(self, state: Sequence[int], i: int) -> bool:
        return int(state[i]) == 1

    def edge_lifetime(self, state: Sequence[int], p: int) -> int:
        return int(state[self.n + p])

    def rank(self, state: Sequence[int]) -> int:
        """R = # active node bits + sum of edge lifetimes."""
        return int(sum(int(v) for v in state))

    def is_extinct(self, state: Sequence[int]) -> bool:
        return all(int(v) == 0 for v in state)

    # ---- event semantics ------------------------------------------------

    def is_enabled(
        self,
        state: Sequence[int],
        action: Tuple[str, int, Optional[Tuple[int, int]]],
    ) -> bool:
        kind, p, extra = action
        if kind == "decay_node":
            return p not in self.removed_nodes and int(state[p]) == 1
        if kind == "decay_edge":
            return self.edge_lifetime(state, p) > 0
        i, j = self.pairs[p]
        ell = self.edge_lifetime(state, p)
        if kind == "grow":
            return (
                ell == 0
                and int(state[i]) + int(state[j]) == 1
                and i not in self.removed_nodes
                and j not in self.removed_nodes
            )
        if kind == "renew":
            return (
                int(state[i]) == 1
                and int(state[j]) == 1
                and 0 < ell < self.L
            )
        if kind == "conduct":
            assert extra is not None
            src, tgt = extra
            return (
                int(state[src]) == 1
                and int(state[tgt]) == 0
                and ell > 0
                and tgt not in self.removed_nodes
            )
        raise ValueError(kind)

    def step(
        self,
        state: Sequence[int],
        action: Tuple[str, int, Optional[Tuple[int, int]]],
    ) -> Optional[State]:
        """Apply one enabled event (one-site write); ``None`` if disabled."""
        if not self.is_enabled(state, action):
            return None
        out = [int(v) for v in state]
        kind, p, extra = action
        if kind == "decay_node":
            out[p] = 0
        elif kind == "decay_edge":
            out[self.n + p] -= 1
        elif kind == "grow":
            out[self.n + p] = 1
        elif kind == "renew":
            out[self.n + p] = self.L
        elif kind == "conduct":
            assert extra is not None
            out[extra[1]] = 1
        else:  # pragma: no cover
            raise ValueError(kind)
        changed = [k for k, (a, b) in enumerate(zip(state, out)) if int(a) != int(b)]
        assert len(changed) == 1, "local events must write exactly one site"
        return tuple(out)

    def enabled_actions(
        self,
        state: Sequence[int],
        action_kind: str = "all",
    ) -> Tuple[Tuple[str, int, Optional[Tuple[int, int]]], ...]:
        if action_kind not in ("all", "constructive", "decay_only"):
            raise ValueError(action_kind)
        out = []
        for a in self.actions:
            if action_kind == "constructive" and a[0] not in CONSTRUCTIVE_KINDS:
                continue
            if action_kind == "decay_only" and a[0] not in DECAY_KINDS:
                continue
            if self.is_enabled(state, a):
                out.append(a)
        return tuple(out)

    def replay(
        self,
        start: Sequence[int],
        witness: Sequence[str],
    ) -> Optional[State]:
        cur: Optional[Tuple[int, ...]] = tuple(int(v) for v in start)
        for name in witness:
            if cur is None:
                return None
            cur = self.step(cur, self.action_by_name(name))
        return cur

    # ---- organization predicates ---------------------------------------

    def active_nodes(self, state: Sequence[int]) -> Tuple[int, ...]:
        return tuple(
            i for i in range(self.n)
            if i not in self.removed_nodes and int(state[i]) == 1
        )

    def edge_map(self, state: Sequence[int]) -> Dict[Pair, int]:
        return {p: self.edge_lifetime(state, k) for k, p in enumerate(self.pairs)}

    def boundary_edges(self, state: Sequence[int]) -> Tuple[Pair, ...]:
        return tuple(
            p
            for k, p in enumerate(self.pairs)
            if self.edge_lifetime(state, k) > 0
            and int(state[p[0]]) + int(state[p[1]]) == 1
        )

    def orphan_edges(self, state: Sequence[int]) -> Tuple[Pair, ...]:
        return tuple(
            p
            for k, p in enumerate(self.pairs)
            if self.edge_lifetime(state, k) > 0
            and int(state[p[0]]) + int(state[p[1]]) == 0
        )

    def interior_edges(self, state: Sequence[int]) -> Tuple[Pair, ...]:
        return tuple(
            p
            for k, p in enumerate(self.pairs)
            if self.edge_lifetime(state, k) > 0
            and int(state[p[0]]) == 1
            and int(state[p[1]]) == 1
        )

    def collective(self, state: Sequence[int]) -> bool:
        nodes = self.active_nodes(state)
        if len(nodes) < 2:
            return False
        adj: Dict[int, set] = {i: set() for i in nodes}
        for i, j in self.interior_edges(state):
            if i in adj and j in adj:
                adj[i].add(j)
                adj[j].add(i)
        seen = {nodes[0]}
        stack = [nodes[0]]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        return len(seen) == len(nodes)

    def closed_collective(self, state: Sequence[int]) -> bool:
        return (
            self.collective(state)
            and not self.boundary_edges(state)
            and not self.orphan_edges(state)
        )

    def cycle_core(self, state: Sequence[int]) -> bool:
        if not self.closed_collective(state):
            return False
        deg = {i: 0 for i in self.active_nodes(state)}
        for i, j in self.interior_edges(state):
            deg[i] += 1
            deg[j] += 1
        return all(v >= 2 for v in deg.values())

    def _all_positive_edges_saturated(self, state: Sequence[int]) -> bool:
        for k in range(self.m):
            ell = self.edge_lifetime(state, k)
            if ell > 0 and ell != self.L:
                return False
        return True

    def saturated_closed_collective(self, state: Sequence[int]) -> bool:
        return self.closed_collective(state) and self._all_positive_edges_saturated(state)

    def saturated_cycle_core(self, state: Sequence[int]) -> bool:
        return self.cycle_core(state) and self._all_positive_edges_saturated(state)

    # ---- exact search and finite-horizon laws --------------------------

    def bfs_min_events(
        self,
        start: State,
        goal: Goal,
        action_kind: str = "all",
        max_states: int = 500_000,
    ) -> Dict[str, object]:
        """Exact minimum number of events to any goal state via forward BFS.

        If the goal is unreachable, the BFS exhausts the reachable state set;
        ``search_exhausted`` is then True and ``states_explored`` is the exact
        reachable-state count, certifying unreachability in this finite world.
        """
        start = tuple(int(v) for v in start)
        if goal(start):
            return {
                "goal_reachable": True,
                "min_events": 0,
                "witness": [],
                "states_explored": 1,
                "search_exhausted": False,
            }
        seen: Dict[State, Optional[Tuple[State, Tuple[str, int, Optional[Tuple[int, int]]]]]] = {
            start: None
        }
        queue = deque([start])
        while queue:
            s = queue.popleft()
            for a in self.enabled_actions(s, action_kind):
                t = self.step(s, a)
                if t is None or t in seen:
                    continue
                seen[t] = (s, a)
                if goal(t):
                    path: List[str] = []
                    cur: State = t
                    while seen[cur] is not None:
                        prev, act = seen[cur]  # type: ignore[misc]
                        path.append(self.action_name(act))
                        cur = prev
                    path.reverse()
                    return {
                        "goal_reachable": True,
                        "min_events": len(path),
                        "witness": path,
                        "states_explored": len(seen),
                        "search_exhausted": False,
                    }
                queue.append(t)
            if len(seen) > max_states:
                raise RuntimeError("state-space cap exceeded")
        return {
            "goal_reachable": False,
            "min_events": None,
            "witness": None,
            "states_explored": len(seen),
            "search_exhausted": True,
        }

    def finite_horizon_laws(
        self,
        start: State,
        goal: Goal,
        horizons: Sequence[int],
        action_kind: str = "all",
    ) -> List[Dict[str, object]]:
        """Exact uniform-enabled finite-horizon laws by dynamic programming.

        Reports P(ever hit goal by h), P(in a goal state at h),
        P(all-zero extinct at h), and P(nonzero at h).  Grammars and
        probabilities are exact ``Fraction`` values.
        """
        hs = [int(h) for h in horizons]
        if hs != sorted(hs) or any(h < 1 for h in hs):
            raise ValueError("horizons must be distinct/increasing positive integers")
        dist: Dict[Tuple[State, bool], Fraction] = {
            (tuple(start), bool(goal(start))): Fraction(1)
        }
        zero = self.empty_state()
        out: List[Dict[str, object]] = []
        cache_en: Dict[State, Tuple] = {}
        cache_goal: Dict[State, bool] = {}
        max_h = max(hs)
        for h in range(1, max_h + 1):
            nxt: Dict[Tuple[State, bool], Fraction] = {}
            for (s, hit), p in dist.items():
                en = cache_en.get(s)
                if en is None:
                    en = self.enabled_actions(s, action_kind)
                    cache_en[s] = en
                if not en:
                    key = (s, hit)
                    nxt[key] = nxt.get(key, Fraction(0)) + p
                    continue
                share = p / len(en)
                for a in en:
                    t = self.step(s, a)
                    assert t is not None
                    g = cache_goal.get(t)
                    if g is None:
                        g = bool(goal(t))
                        cache_goal[t] = g
                    key = (t, hit or g)
                    nxt[key] = nxt.get(key, Fraction(0)) + share
            dist = nxt
            if h in hs:
                hit_p = sum((p for (s, hit), p in dist.items() if hit), Fraction(0))
                extinct_p = sum((p for (s, _hit), p in dist.items() if s == zero), Fraction(0))
                in_goal_p = sum((p for (s, _hit), p in dist.items() if goal(s)), Fraction(0))
                out.append(
                    {
                        "horizon": h,
                        "p_hit_goal_by_h": hit_p,
                        "p_in_goal_at_h": in_goal_p,
                        "p_extinct_by_h": extinct_p,
                        "p_nonzero_at_h": Fraction(1) - extinct_p,
                        "support_size": len(dist),
                    }
                )
        return out


# ---------------------------------------------------------------------------
# Quenched topology-disorder scan
# ---------------------------------------------------------------------------

def quenched_subgraph_scan(
    n: int,
    base_pairs: Sequence[Pair],
    L: int,
    seed: int,
    goal_name: str,
    action_kind: str = "all",
    keep_probability: Fraction = Fraction(1, 2),
) -> Dict[str, object]:
    """Enumerate all fixed potential subgraphs of ``base_pairs`` exactly.

    Each pair is retained with probability ``keep_probability`` independently;
    the realization is then fixed (quenched) for the whole run.  Every labelled
    realization is evaluated by exact BFS from the single seed.
    """
    base = normalize_pairs(base_pairs)
    m = len(base)
    p_keep = Fraction(keep_probability)
    if not (0 <= p_keep <= 1):
        raise ValueError("keep_probability must be in [0,1]")

    total = 0
    success = 0
    hist: Dict[Optional[int], int] = {}
    prob_mass: Dict[Optional[int], Fraction] = {}
    by_missing: Dict[int, Dict[str, object]] = {}
    examples: Dict[str, Dict[str, object]] = {}

    for mask in range(1 << m):
        kept = [base[k] for k in range(m) if (mask >> k) & 1]
        removed = [base[k] for k in range(m) if not ((mask >> k) & 1)]
        weight = (p_keep ** len(kept)) * ((Fraction(1) - p_keep) ** len(removed))
        world = SelfMaintenanceWorld(n, base, L=L, disabled_pairs=removed)
        if not hasattr(world, goal_name):
            raise ValueError(f"unknown goal predicate: {goal_name}")
        goal_fn = getattr(world, goal_name)
        start = world.seed_state(seed)
        res = world.bfs_min_events(start, goal_fn, action_kind=action_kind)
        budget = res["min_events"]
        total += 1
        hist[budget] = hist.get(budget, 0) + 1
        prob_mass[budget] = prob_mass.get(budget, Fraction(0)) + weight
        if budget is not None:
            success += 1
        miss = len(removed)
        row = by_missing.setdefault(
            miss,
            {"total": 0, "success_count": 0, "budget_histogram": {}},
        )
        row["total"] = int(row["total"]) + 1
        if budget is not None:
            row["success_count"] = int(row["success_count"]) + 1
        bh = row["budget_histogram"]
        key = "unreachable" if budget is None else str(budget)
        bh[key] = bh.get(key, 0) + 1
        label = "unreachable" if budget is None else str(budget)
        if label not in examples:
            examples[label] = {
                "kept_pairs": [list(p) for p in kept],
                "removed_pairs": [list(p) for p in removed],
                "min_events": budget,
                "witness": res["witness"],
                "states_explored": res["states_explored"],
                "search_exhausted": res["search_exhausted"],
            }

    finite_budgets = [b for b in hist if b is not None]
    conditional_mean = None
    if finite_budgets:
        conditional_mean = (
            sum(Fraction(b) * hist[b] for b in finite_budgets) / sum(hist[b] for b in finite_budgets)
        )
    by_missing_out = {}
    for miss in sorted(by_missing):
        row = by_missing[miss]
        row = dict(row)
        row["budget_histogram"] = {
            k: row["budget_histogram"][k] for k in sorted(row["budget_histogram"])
        }
        row["success_probability"] = Fraction(row["success_count"], row["total"])
        by_missing_out[str(miss)] = row

    return {
        "n": n,
        "base_pairs": [list(p) for p in base],
        "L": L,
        "seed": seed,
        "goal": goal_name,
        "action_kind": action_kind,
        "keep_probability": p_keep,
        "total_realizations": total,
        "success_count": success,
        "success_probability": Fraction(success, total),
        "failure_count": total - success,
        "failure_probability": Fraction(total - success, total),
        "budget_histogram": {
            ("unreachable" if b is None else str(b)): hist[b]
            for b in sorted(hist, key=lambda x: (x is None, x if x is not None else 0))
        },
        "budget_probabilities": {
            ("unreachable" if b is None else str(b)): prob_mass[b]
            for b in sorted(prob_mass, key=lambda x: (x is None, x if x is not None else 0))
        },
        "conditional_mean_successful_budget": conditional_mean,
        "by_missing_edge_count": by_missing_out,
        "examples": examples,
    }


def quench_edge_loss_profile(
    n: int,
    base_pairs: Sequence[Pair],
    L: int,
    seed: int,
    goal_name: str,
    action_kind: str = "all",
) -> Dict[str, object]:
    """Exact quenched-damage profile by number of permanently missing edges.

    Every subset of ``base_pairs`` of size ``k`` is removed; counts and
    budgets are over the ``C(m,k)`` equiprobable labelled removal sets.
    """
    scan = quenched_subgraph_scan(
        n, base_pairs, L, seed, goal_name, action_kind=action_kind, keep_probability=Fraction(1, 2)
    )
    return {
        "n": n,
        "base_pairs": [list(p) for p in normalize_pairs(base_pairs)],
        "L": L,
        "seed": seed,
        "goal": goal_name,
        "action_kind": action_kind,
        "by_missing_edge_count": scan["by_missing_edge_count"],
        "note": "unconditional subsets grouped by number of missing pairs; each row is an exact removal-set census",
    }


def witness_ok(world: SelfMaintenanceWorld, start: State, goal: Goal, witness: Sequence[str]) -> bool:
    """Replay a witness and test goal; returns False if any event is disabled."""
    end = world.replay(start, witness)
    return end is not None and bool(goal(end))


def state_summary(world: SelfMaintenanceWorld, state: Sequence[int]) -> Dict[str, object]:
    return {
        "state": [int(v) for v in state],
        "rank": world.rank(state),
        "active_nodes": list(world.active_nodes(state)),
        "edge_lifetimes": {pair_label(*p): v for p, v in world.edge_map(state).items()},
        "boundary_edges": [pair_label(*p) for p in world.boundary_edges(state)],
        "orphan_edges": [pair_label(*p) for p in world.orphan_edges(state)],
        "interior_edges": [pair_label(*p) for p in world.interior_edges(state)],
        "collective": world.collective(state),
        "closed_collective": world.closed_collective(state),
        "cycle_core": world.cycle_core(state),
        "saturated_closed_collective": world.saturated_closed_collective(state),
        "saturated_cycle_core": world.saturated_cycle_core(state),
    }


def serializable(obj):
    """Recursively convert Fractions/tuples for deterministic JSON output."""
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, dict):
        return {str(k): serializable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [serializable(v) for v in obj]
    if isinstance(obj, set):
        return sorted(serializable(v) for v in obj)
    return obj
