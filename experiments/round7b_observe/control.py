"""Event-based actuator policies and exact timed/free-clock baselines.

An actuator channel ``i`` accepts ``WRITE(i,v)`` events before a TICK event.
A policy is a machine over observed output events; it never receives a global
layer index.  Three policy classes are compared exactly:

* ``time_invariant`` controller with ``K`` internal states (persistent state
  bits ``ceil(log2 K)``; one fixed action/transition table);
* ``layered`` controller whose action table may depend on the epoch ``t``
  (a free clock phase; zero persistent bits, phase index uncharged in the
  timed baseline);
* ``clairvoyant`` open-loop plan that depends on the initial state and the
  complete future boundary word (the Round-4/context4_use plan-table
  baseline; not a causal event policy).

Observation is also an interface: ``END`` endpoint events (visible or
coarsened, zero READ events) or sensor READ events on declared channels.
All synthesized policies are exhaustively replayed on every declared
initial state and every allowed boundary event sequence (or every coupled
ring global initial state).  Event/read/write counts and persistent/table
bits are separate accounting fields.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from .core import (
    ALPHABET,
    EventRunRecord,
    ObservationRestriction,
    ceil_log2,
    endpoints_code,
    pin_step,
    project_cells,
    ring_boundary_pair,
    ring_exterior_update,
    simulate_event_protocol,
)

INF = 10 ** 9


# ---------------------------------------------------------------------------
# Observation maps as interface descriptions
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ObservationMap:
    name: str
    table: Tuple[int, ...]
    alphabet_size: int
    reads_per_epoch: int
    read_cells: Tuple[int, ...]
    uses_end_events: bool
    end_map: Optional[Tuple[int, int, int, int]]
    description: str

    def observe(self, x: int) -> int:
        return self.table[int(x)]

    def restriction(self, w: int) -> ObservationRestriction:
        return ObservationRestriction(
            visible_end=self.uses_end_events,
            end_map=self.end_map if self.end_map is not None else (0, 1, 2, 3),
            allowed_channels=(self.read_cells if self.read_cells else None),
        )


def observation_endpoints(w: int, end_map: Tuple[int, int, int, int] = (0, 1, 2, 3), name: str = "endpoints") -> ObservationMap:
    if len(end_map) != 4:
        raise ValueError("end_map must have length 4")
    table = tuple(int(end_map[endpoints_code(x, w)]) for x in range(1 << w))
    labels = sorted(set(table))
    remap = {lab: idx for idx, lab in enumerate(labels)}
    table = tuple(remap[v] for v in table)
    canonical_end_map = tuple(remap[int(end_map[i])] for i in range(4))
    return ObservationMap(
        name=name,
        table=table,
        alphabet_size=len(labels),
        reads_per_epoch=0,
        read_cells=(),
        uses_end_events=True,
        end_map=canonical_end_map,
        description=f"visible END event coarsened by {canonical_end_map}",
    )


def observation_full_reads(w: int, name: str = "full_reads") -> ObservationMap:
    return ObservationMap(
        name=name,
        table=tuple(range(1 << w)),
        alphabet_size=1 << w,
        reads_per_epoch=w,
        read_cells=tuple(range(w)),
        uses_end_events=False,
        end_map=None,
        description="READ every block cell each epoch",
    )


def observation_sensor_cells(w: int, cells: Sequence[int], name: Optional[str] = None) -> ObservationMap:
    cells_t = tuple(sorted(set(int(c) for c in cells)))
    mask = 0
    for c in cells_t:
        if not 0 <= c < w:
            raise ValueError(f"cell {c} out of range")
        mask |= 1 << c
    table = tuple(project_cells(x, mask) for x in range(1 << w))
    label = name or ("sensor_" + "_".join(str(c) for c in cells_t))
    return ObservationMap(
        name=label,
        table=table,
        alphabet_size=1 << len(cells_t),
        reads_per_epoch=len(cells_t),
        read_cells=cells_t,
        uses_end_events=False,
        end_map=None,
        description=f"READ cells {list(cells_t)} each epoch",
    )


# ---------------------------------------------------------------------------
# Control environment (free/fixed boundary event process or coupled ring feedback)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ControlEnvironment:
    kind: str  # "free", "fixed", "ring"
    rules: Tuple[int, ...]
    w: int
    h: int
    init_states: Tuple[int, ...]
    fixed_b: Optional[int] = None
    cell_rules: Optional[Tuple[int, ...]] = None

    @property
    def m(self) -> int:
        if self.kind != "ring":
            return 0
        return len(self.cell_rules) - self.w

    @property
    def block_mask(self) -> int:
        return (1 << self.w) - 1

    def initial_configs(self) -> Tuple[int, ...]:
        if self.kind in ("free", "fixed"):
            return self.init_states
        m = self.m
        return tuple(
            x0 | (q << self.w)
            for x0 in self.init_states
            for q in range(1 << m)
        )

    def block_state(self, cfg: int) -> int:
        if self.kind == "ring":
            return cfg & self.block_mask
        return cfg

    def is_target(self, cfg: int, target: int = 0) -> bool:
        return self.block_state(cfg) == target

    def boundary_values(self) -> Tuple[int, ...]:
        if self.kind == "free":
            return ALPHABET
        if self.kind == "fixed":
            return (int(self.fixed_b),)
        raise ValueError("ring environment has deterministic feedback boundary")

    def boundary_words(self) -> List[Tuple[int, ...]]:
        if self.kind == "free":
            return [tuple(w) for w in product(ALPHABET, repeat=self.h)]
        if self.kind == "fixed":
            return [(int(self.fixed_b),) * self.h]
        raise ValueError("ring environment trajectories are indexed by global states")

    def successors(self, cfg: int, actuator_mask: int, pattern: int) -> Tuple[int, ...]:
        if self.kind in ("free", "fixed"):
            x = cfg
            return tuple(
                pin_step(self.rules, self.w, x, b, actuator_mask, pattern)
                for b in self.boundary_values()
            )
        # Coupled ring feedback: exterior q receives the current endpoint event
        # and the boundary TICK event is computed from q; no layer index.
        x = cfg & self.block_mask
        q = cfg >> self.w
        m = self.m
        b = ring_boundary_pair(q, m)
        e = endpoints_code(x, self.w)
        x_next = pin_step(self.rules, self.w, x, b, actuator_mask, pattern)
        q_next = ring_exterior_update(self.cell_rules, self.w, e, q)
        return (x_next | (q_next << self.w),)

    def block_successors_by_b(self, x: int, actuator_mask: int, pattern: int) -> Tuple[int, ...]:
        return tuple(
            pin_step(self.rules, self.w, x, b, actuator_mask, pattern)
            for b in self.boundary_values()
        )


def all_control_patterns(actuator_mask: int) -> Tuple[int, ...]:
    k = actuator_mask.bit_count()
    return tuple(range(1 << k))


# ---------------------------------------------------------------------------
# Policies and cost accounting
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class LayeredPolicy:
    w: int
    h: int
    mask: int
    obs_map: ObservationMap
    actions: Tuple[Tuple[int, ...], ...]  # [t][obs] = override pattern


@dataclass(frozen=True)
class TransducerPolicy:
    w: int
    h: int
    mask: int
    obs_map: ObservationMap
    states: int
    actions: Tuple[Tuple[int, ...], ...]  # [state][obs]
    next_state: Tuple[Tuple[int, ...], ...]  # [state][obs]


def policy_cost(policy, env: ControlEnvironment) -> dict:
    patterns = all_control_patterns(policy.mask)
    action_bits = ceil_log2(len(patterns))
    obs = policy.obs_map
    if isinstance(policy, LayeredPolicy):
        table_entries = policy.h * obs.alphabet_size
        phase_labels = max(1, policy.h)
        phase_bits = ceil_log2(phase_labels)
        return {
            "policy_kind": "layered",
            "free_clock_phase": True,
            "persistent_state_bits": 0,
            "action_layers": policy.h,
            "phase_labels_for_action_layers": phase_labels,
            "internal_phase_counter_bits_for_actions": phase_bits,
            "phase_events_if_explicit_port": policy.h,
            "phase_bits_per_event_if_explicit_port": phase_bits,
            "phase_payload_bits_if_explicit_port": policy.h * phase_bits,
            "table_entries": table_entries,
            "table_bits": table_entries * action_bits,
            "clock_events_charged": 0,
            "time_invariant": False,
            "actuator_channels": policy.mask.bit_count(),
            "sensor_channels": obs.reads_per_epoch,
            "reads_per_epoch": obs.reads_per_epoch,
            "read_events_per_run": policy.h * obs.reads_per_epoch,
            "write_events_per_run": policy.h * policy.mask.bit_count(),
            "end_events_per_run": (policy.h + 1 if obs.uses_end_events else 0),
        }
    if isinstance(policy, TransducerPolicy):
        K = policy.states
        state_bits = ceil_log2(K)
        table_entries = K * obs.alphabet_size
        return {
            "policy_kind": "time_invariant",
            "free_clock_phase": False,
            "persistent_state_bits": state_bits,
            "phase_counter_bits_equivalent": state_bits,
            "table_entries": table_entries,
            "table_bits": table_entries * (state_bits + action_bits),
            "clock_events_charged": 0,
            "time_invariant": True,
            "controller_states": K,
            "actuator_channels": policy.mask.bit_count(),
            "sensor_channels": obs.reads_per_epoch,
            "reads_per_epoch": obs.reads_per_epoch,
            "read_events_per_run": policy.h * obs.reads_per_epoch,
            "write_events_per_run": policy.h * policy.mask.bit_count(),
            "end_events_per_run": (policy.h + 1 if obs.uses_end_events else 0),
        }
    raise TypeError(f"unknown policy type {type(policy)!r}")


# ---------------------------------------------------------------------------
# Layered (free-clock phase) policy synthesis and verification
# ---------------------------------------------------------------------------


def _full_state_backward(
    env: ControlEnvironment, actuator_mask: int, target: int
) -> Tuple[bool, Optional[List[Dict[int, int]]]]:
    """Exact backward winning sets for full-state layered policy (free/fixed env)."""
    w, h = env.w, env.h
    patterns = all_control_patterns(actuator_mask)
    boundary = env.boundary_values()
    winning = [set() for _ in range(h + 1)]
    winning[h] = {target}
    chosen: List[Dict[int, int]] = [dict() for _ in range(h)]
    for t in range(h - 1, -1, -1):
        for x in range(1 << w):
            for u in patterns:
                if all(
                    pin_step(env.rules, w, x, b, actuator_mask, u) in winning[t + 1]
                    for b in boundary
                ):
                    winning[t].add(x)
                    chosen[t][x] = u
                    break
    feasible = all(x in winning[0] for x in env.init_states)
    if not feasible:
        return False, None
    return True, chosen


def _is_full_state_obs(obs: ObservationMap, w: int) -> bool:
    return obs.alphabet_size == (1 << w) and obs.table == tuple(range(1 << w))


def synthesize_layered_policy(
    env: ControlEnvironment,
    obs: ObservationMap,
    actuator_mask: int,
    target: int = 0,
    max_layer_combos: int = 200000,
) -> dict:
    """Exact existence search for a layered policy action[t][obs].

    For a free/fixed environment with full-state observation this uses the
    exact backward winning sets.  Otherwise it searches all observation-wise
    action maps by reachable-set recursion with memoization.  Returns the
    deterministic first feasible policy in enumeration order.
    """
    w, h = env.w, env.h
    patterns = all_control_patterns(actuator_mask)
    if env.kind in ("free", "fixed") and _is_full_state_obs(obs, w):
        feasible, chosen = _full_state_backward(env, actuator_mask, target)
        if not feasible:
            return {"possible": False, "policy": None, "search": {"mode": "full_state_backward"}}
        actions = []
        for t in range(h):
            row = [0] * obs.alphabet_size
            for x, u in chosen[t].items():
                row[obs.observe(x)] = u
            actions.append(tuple(row))
        policy = LayeredPolicy(w, h, actuator_mask, obs, tuple(actions))
        return {
            "possible": True,
            "policy": policy,
            "search": {"mode": "full_state_backward", "layer_maps_enumerated": sum(len(c) for c in chosen)},
        }

    # Necessary full-information winning sets for pruning.
    if env.kind in ("free", "fixed"):
        _, chosen_full = _full_state_backward(env, actuator_mask, target)
        if chosen_full is None:
            return {"possible": False, "policy": None, "search": {"mode": "reachable_set_dfs", "pruned": True}}
        # Recompute winning sets for prune masks.
        winning = [set() for _ in range(h + 1)]
        winning[h] = {target}
        for t in range(h - 1, -1, -1):
            for x in range(1 << w):
                if any(all(pin_step(env.rules, w, x, b, actuator_mask, u) in winning[t + 1] for b in env.boundary_values()) for u in patterns):
                    winning[t].add(x)
        initial = set(env.initial_configs())
        if not initial <= winning[0]:
            return {"possible": False, "policy": None, "search": {"mode": "reachable_set_dfs", "pruned": True}}
    else:
        # Ring: deterministic full-configuration (exterior-aware) winning sets.
        configs = env.initial_configs()
        # Include all reachable configs from initial set under any pattern.
        all_cfgs = set(env.initial_configs())
        frontier = set(all_cfgs)
        for _ in range(h):
            nxt = set()
            for cfg in frontier:
                for u in patterns:
                    nxt.update(env.successors(cfg, actuator_mask, u))
            all_cfgs |= nxt
            frontier = nxt
        winning_cfg = [set() for _ in range(h + 1)]
        winning_cfg[h] = {cfg for cfg in all_cfgs if env.is_target(cfg, target)}
        for t in range(h - 1, -1, -1):
            for cfg in all_cfgs:
                if any(all(s in winning_cfg[t + 1] for s in env.successors(cfg, actuator_mask, u)) for u in patterns):
                    winning_cfg[t].add(cfg)
        initial = set(env.initial_configs())
        if not initial <= winning_cfg[0]:
            return {"possible": False, "policy": None, "search": {"mode": "reachable_set_dfs", "pruned": True}}
        winning = None

    def advance(configs: frozenset, amap: Dict[int, int]) -> frozenset:
        nxt = set()
        for cfg in configs:
            o = obs.observe(env.block_state(cfg))
            u = amap[o]
            nxt.update(env.successors(cfg, actuator_mask, u))
        return frozenset(nxt)

    layer_maps_enumerated = 0
    memo: Dict[Tuple[int, frozenset], Optional[Tuple[Tuple[int, ...], ...]]] = {}

    def rec(t: int, configs: frozenset) -> Optional[Tuple[Tuple[int, ...], ...]]:
        nonlocal layer_maps_enumerated
        if not configs:
            return None
        if t == h:
            if all(env.is_target(cfg, target) for cfg in configs):
                return tuple()
            return None
        key = (t, configs)
        if key in memo:
            return memo[key]
        # Prune by full-information or ring-global winning sets.
        if env.kind in ("free", "fixed"):
            if not all(cfg in winning[t] for cfg in configs):
                memo[key] = None
                return None
        else:
            if not all(cfg in winning_cfg[t] for cfg in configs):
                memo[key] = None
                return None
        present_obs = sorted({obs.observe(env.block_state(cfg)) for cfg in configs})
        if len(patterns) ** len(present_obs) > max_layer_combos:
            raise RuntimeError(f"layer map enumeration too large: {len(patterns)}^{len(present_obs)}")
        full_row = [0] * obs.alphabet_size
        for combo in product(patterns, repeat=len(present_obs)):
            layer_maps_enumerated += 1
            amap = {o: u for o, u in zip(present_obs, combo)}
            nxt = advance(configs, amap)
            if not nxt:
                continue
            suffix = rec(t + 1, nxt)
            if suffix is not None:
                row = list(full_row)
                for o, u in amap.items():
                    row[o] = u
                memo[key] = (tuple(row),) + suffix
                return memo[key]
        memo[key] = None
        return None

    root_configs = frozenset(env.initial_configs())
    suffix = rec(0, root_configs)
    if suffix is None:
        return {
            "possible": False,
            "policy": None,
            "search": {"mode": "reachable_set_dfs", "layer_maps_enumerated": layer_maps_enumerated},
        }
    policy = LayeredPolicy(w, h, actuator_mask, obs, suffix)
    return {
        "possible": True,
        "policy": policy,
        "search": {"mode": "reachable_set_dfs", "layer_maps_enumerated": layer_maps_enumerated},
    }


def verify_layered_policy(
    policy: LayeredPolicy, env: ControlEnvironment, target: int = 0
) -> dict:
    """Exhaustive replay on every declared initial configuration and event word."""
    runs = 0
    mismatches = 0
    boundary_words = env.boundary_words() if env.kind != "ring" else [None]
    if env.kind == "ring":
        configs = env.initial_configs()
        for cfg in configs:
            cur = cfg
            for t in range(env.h):
                x = env.block_state(cur)
                o = policy.obs_map.observe(x)
                u = policy.actions[t][o]
                cur = env.successors(cur, policy.mask, u)[0]
            runs += 1
            if not env.is_target(cur, target):
                mismatches += 1
    else:
        for x0 in env.init_states:
            for word in boundary_words:
                x = x0
                for t in range(env.h):
                    o = policy.obs_map.observe(x)
                    u = policy.actions[t][o]
                    x = pin_step(env.rules, env.w, x, word[t], policy.mask, u)
                runs += 1
                if x != target:
                    mismatches += 1
    return {
        "policy_kind": "layered",
        "runs_verified": runs,
        "mismatches": mismatches,
        "target": target,
        "horizon": env.h,
        "time_invariant_checked": False,
        "boundary_event_sequences": len(boundary_words) if env.kind != "ring" else len(env.initial_configs()),
    }


# ---------------------------------------------------------------------------
# Time-invariant finite-state transducer policy synthesis and verification
# ---------------------------------------------------------------------------


def validate_transducer_table(
    env: ControlEnvironment,
    obs: ObservationMap,
    actuator_mask: int,
    states: int,
    actions: Sequence[Sequence[int]],
    next_state: Sequence[Sequence[int]],
    target: int = 0,
) -> bool:
    """Exact reachable product-set check of a time-invariant controller."""
    frontier = {(cfg, 0) for cfg in env.initial_configs()}
    for _ in range(env.h):
        nxt = set()
        for cfg, s in frontier:
            o = obs.observe(env.block_state(cfg))
            u = int(actions[s][o])
            s2 = int(next_state[s][o])
            for cfg2 in env.successors(cfg, actuator_mask, u):
                nxt.add((cfg2, s2))
        frontier = nxt
    return all(env.is_target(cfg, target) for cfg, _ in frontier)


def synthesize_transducer_policy(
    env: ControlEnvironment,
    obs: ObservationMap,
    actuator_mask: int,
    max_states: int = 2,
    target: int = 0,
) -> dict:
    """Exact bounded synthesis over all time-invariant K-state controllers.

    Enumerates every action/next-state table for K = 1..max_states in a fixed
    deterministic order and validates by reachable product-set simulation.
    Search caps are explicit; the returned first feasible table is exact
    within the declared K cap.
    """
    patterns = all_control_patterns(actuator_mask)
    O = obs.alphabet_size
    tables_checked = 0
    for K in range(1, max_states + 1):
        total = (len(patterns) * K) ** (K * O)
        # Deterministic enumeration: for each (state, obs) pair choose (u, s').
        pairs = [(s, o) for s in range(K) for o in range(O)]
        for choice in product(product(patterns, range(K)), repeat=len(pairs)):
            tables_checked += 1
            actions = [[0] * O for _ in range(K)]
            nxt = [[0] * O for _ in range(K)]
            for (s, o), (u, s2) in zip(pairs, choice):
                actions[s][o] = u
                nxt[s][o] = s2
            if validate_transducer_table(
                env, obs, actuator_mask, K, actions, nxt, target
            ):
                policy = TransducerPolicy(
                    env.w, env.h, actuator_mask, obs, K,
                    tuple(tuple(r) for r in actions),
                    tuple(tuple(r) for r in nxt),
                )
                return {
                    "possible": True,
                    "policy": policy,
                    "search": {
                        "max_states": max_states,
                        "min_states_found": K,
                        "tables_checked": tables_checked,
                        "tables_per_K": total,
                    },
                }
    return {
        "possible": False,
        "policy": None,
        "search": {
            "max_states": max_states,
            "min_states_found": None,
            "tables_checked": tables_checked,
        },
    }


def verify_transducer_policy(
    policy: TransducerPolicy, env: ControlEnvironment, target: int = 0
) -> dict:
    """Exhaustive replay of a time-invariant policy on all configurations."""
    obs = policy.obs_map
    runs = 0
    mismatches = 0
    max_internal_state = 0
    if env.kind == "ring":
        for cfg in env.initial_configs():
            cur = cfg
            s = 0
            for t in range(env.h):
                x = env.block_state(cur)
                o = obs.observe(x)
                u = policy.actions[s][o]
                s = policy.next_state[s][o]
                max_internal_state = max(max_internal_state, s)
                cur = env.successors(cur, policy.mask, u)[0]
            runs += 1
            if not env.is_target(cur, target):
                mismatches += 1
    else:
        for x0 in env.init_states:
            for word in env.boundary_words():
                x = x0
                s = 0
                for t in range(env.h):
                    o = obs.observe(x)
                    u = policy.actions[s][o]
                    s = policy.next_state[s][o]
                    max_internal_state = max(max_internal_state, s)
                    x = pin_step(env.rules, env.w, x, word[t], policy.mask, u)
                runs += 1
                if x != target:
                    mismatches += 1
    return {
        "policy_kind": "time_invariant",
        "runs_verified": runs,
        "mismatches": mismatches,
        "target": target,
        "horizon": env.h,
        "time_invariant_checked": True,
        "controller_states_declared": policy.states,
        "max_internal_state_observed": max_internal_state,
    }


# ---------------------------------------------------------------------------
# Clairvoyant open-loop plan baseline (timed, uses future boundary word)
# ---------------------------------------------------------------------------


def _good_sets_for_word(
    rules, w: int, word: Sequence[int], actuator_mask: int, target: int = 0
) -> List[int]:
    patterns = all_control_patterns(actuator_mask)
    h = len(word)
    good = [0] * (h + 1)
    good[h] = 1 << target
    for t in range(h - 1, -1, -1):
        g_next = good[t + 1]
        g = 0
        b = int(word[t])
        for x in range(1 << w):
            for u in patterns:
                y = pin_step(rules, w, x, b, actuator_mask, u)
                if (g_next >> y) & 1:
                    g |= 1 << x
                    break
        good[t] = g
    return good


def clairvoyant_mask_evaluation(
    env: ControlEnvironment,
    actuator_mask: int,
    target: int = 0,
    want_plan: bool = False,
) -> dict:
    """Clairvoyant open-loop plan feasibility (depends on x0 and future word)."""
    if env.kind == "ring":
        raise ValueError("clairvoyant plan baseline uses free/fixed boundary words")
    words = env.boundary_words()
    init_states = list(env.init_states)
    patterns = all_control_patterns(actuator_mask)
    covered_pairs = 0
    total_pairs = len(init_states) * len(words)
    failing_words = 0
    plans: Dict[Tuple[int, Tuple[int, ...]], Tuple[int, ...]] = {}
    for word in words:
        good = _good_sets_for_word(env.rules, env.w, word, actuator_mask, target)
        init_mask = 0
        for x in init_states:
            init_mask |= 1 << x
        if (init_mask & ~good[0]) != 0:
            failing_words += 1
        for x0 in init_states:
            if (good[0] >> x0) & 1:
                covered_pairs += 1
                if want_plan:
                    x = x0
                    acts = []
                    for t in range(env.h):
                        for u in patterns:
                            y = pin_step(env.rules, env.w, x, word[t], actuator_mask, u)
                            if (good[t + 1] >> y) & 1:
                                acts.append(u)
                                x = y
                                break
                        else:
                            raise RuntimeError("plan reconstruction failed")
                    if x != target:
                        raise RuntimeError("plan reconstruction did not reach target")
                    plans[(x0, word)] = tuple(acts)
    feasible = covered_pairs == total_pairs
    return {
        "possible": feasible,
        "feasible": feasible,
        "covered_pairs": covered_pairs,
        "total_pairs": total_pairs,
        "failing_words": failing_words,
        "plan_table_bits": len(init_states) * len(words) * env.h * actuator_mask.bit_count(),
        "uses_future_boundary_word": True,
        "uses_initial_state": True,
        "causal_event_policy": False,
        "plans": plans if want_plan else None,
        "words": len(words),
        "initial_states": len(init_states),
    }


def find_plan_noncausality_witness(
    env: ControlEnvironment,
    obs: ObservationMap,
    actuator_mask: int,
    plans: Dict[Tuple[int, Tuple[int, ...]], Tuple[int, ...]],
    target: int = 0,
) -> dict:
    """Find plan entries with identical observation history but different actions."""
    groups: Dict[Tuple[int, Tuple[int, ...]], List[Tuple[int, Tuple[int, ...], int]]] = {}
    for (x0, word), acts in plans.items():
        x = x0
        obs_hist = []
        for t in range(env.h):
            obs_hist.append(obs.observe(x))
            key = (t, tuple(obs_hist))
            groups.setdefault(key, []).append((x0, word, int(acts[t])))
            x = pin_step(env.rules, env.w, x, word[t], actuator_mask, acts[t])
    conflicts = []
    for key, entries in groups.items():
        distinct = sorted({u for _, _, u in entries})
        if len(distinct) > 1:
            conflicts.append({
                "epoch": key[0],
                "observation_history": list(key[1]),
                "actions": distinct,
                "entries": [
                    {"x0": x0, "boundary_word": list(word), "action": u}
                    for x0, word, u in entries[:4]
                ],
            })
    conflicts.sort(key=lambda c: (c["epoch"], c["observation_history"]))
    return {
        "conflict_groups": len(conflicts),
        "first_conflict": conflicts[0] if conflicts else None,
        "all_groups_checked": len(groups),
    }


# ---------------------------------------------------------------------------
# Mask-level searches and event-record replay
# ---------------------------------------------------------------------------


def min_actuator_mask_layered(
    env: ControlEnvironment, obs: ObservationMap, target: int = 0
) -> dict:
    evaluations = {}
    best = None
    optimal_masks: List[int] = []
    pattern = None
    for mask in range(1 << env.w):
        res = synthesize_layered_policy(env, obs, mask, target)
        feasible = bool(res["possible"])
        evaluations[mask] = {
            "feasible": feasible,
            "actuator_count": mask.bit_count(),
            "search": res["search"],
        }
        if feasible:
            if best is None or mask.bit_count() < best:
                best = mask.bit_count()
                optimal_masks = [mask]
                pattern = res["policy"]
            elif mask.bit_count() == best:
                optimal_masks.append(mask)
    return {
        "min_actuator_count": best,
        "optimal_masks": optimal_masks,
        "witness_policy": pattern,
        "evaluations": {str(k): v for k, v in evaluations.items()},
        "obs_name": obs.name,
        "environment": env.kind,
    }


def min_actuator_mask_transducer_k1(
    env: ControlEnvironment, obs: ObservationMap, target: int = 0
) -> dict:
    evaluations = {}
    best = None
    optimal_masks: List[int] = []
    witness = None
    for mask in range(1 << env.w):
        res = synthesize_transducer_policy(env, obs, mask, max_states=1, target=target)
        feasible = bool(res["possible"])
        evaluations[mask] = {
            "feasible": feasible,
            "actuator_count": mask.bit_count(),
        }
        if feasible:
            if best is None or mask.bit_count() < best:
                best = mask.bit_count()
                optimal_masks = [mask]
                witness = res["policy"]
            elif mask.bit_count() == best:
                optimal_masks.append(mask)
    return {
        "min_actuator_count": best,
        "optimal_masks": optimal_masks,
        "witness_policy": witness,
        "evaluations": {str(k): v for k, v in evaluations.items()},
        "obs_name": obs.name,
        "environment": env.kind,
    }


def min_actuator_mask_clairvoyant(
    env: ControlEnvironment, target: int = 0
) -> dict:
    evaluations = {}
    best = None
    optimal_masks: List[int] = []
    for mask in range(1 << env.w):
        res = clairvoyant_mask_evaluation(env, mask, target)
        evaluations[mask] = {
            "feasible": res["feasible"],
            "actuator_count": mask.bit_count(),
        }
        if res["feasible"]:
            if best is None or mask.bit_count() < best:
                best = mask.bit_count()
                optimal_masks = [mask]
            elif mask.bit_count() == best:
                optimal_masks.append(mask)
    return {
        "min_actuator_count": best,
        "optimal_masks": optimal_masks,
        "evaluations": {str(k): v for k, v in evaluations.items()},
    }


def replay_policy_event_record(
    policy, env: ControlEnvironment, x0: int, boundary_word: Sequence[int],
    target: int = 0,
) -> EventRunRecord:
    """Run the declared event protocol under a policy for one configuration.

    Used for exact interface event accounting (reads, writes, END events,
    physical/observed counts) and to verify the event trace reaches ``target``.
    """
    obs = policy.obs_map
    w, h = env.w, env.h
    if isinstance(policy, LayeredPolicy):
        def select_action(t: int, x: int) -> int:
            return policy.actions[t][obs.observe(x)]
    elif isinstance(policy, TransducerPolicy):
        state = 0

        def select_action(t: int, x: int) -> int:
            nonlocal state
            o = obs.observe(x)
            u = policy.actions[state][o]
            state = policy.next_state[state][o]
            return u
    else:
        raise TypeError(f"unsupported policy type {type(policy)!r}")

    sensor_cells = obs.read_cells
    epoch_actions: List[List[Tuple]] = []
    x = x0
    for t in range(h):
        acts: List[Tuple] = []
        for c in sensor_cells:
            acts.append(("READ", c))
        u = select_action(t, x)
        # Emit one WRITE event per declared actuator pin (bits of pattern).
        pos = 0
        m = policy.mask
        cell = 0
        while m:
            if m & 1:
                bit = (int(u) >> pos) & 1
                acts.append(("WRITE", cell, bit))
                pos += 1
            m >>= 1
            cell += 1
        epoch_actions.append(acts)
        # Advance state using the same policy action (event protocol repeats it).
        x = pin_step(env.rules, w, x, int(boundary_word[t]), policy.mask, int(u))
    epoch_actions.append([])
    actuator_mask = policy.mask
    restriction = ObservationRestriction(
        visible_end=obs.uses_end_events,
        end_map=obs.end_map if obs.end_map is not None else (0, 1, 2, 3),
        allowed_channels=(tuple(sensor_cells) if sensor_cells else None),
    )
    return simulate_event_protocol(
        env.rules, w, x0, h, epoch_actions, boundary_word,
        actuator_mask=actuator_mask, restriction=restriction,
    )
