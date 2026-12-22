"""Exact finite-horizon contextual quotients for elementary radius-one CA blocks.

Time and observation convention (open block)
--------------------------------------------
Local rule: ``f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1``.

Block width ``w``, horizon ``h``.  State at time ``t`` is ``x^t`` in
``{0,1}^w``, bit ``i`` of the integer is cell ``i`` (cell 0 leftmost).
The boundary pair at step ``t`` is ``b_t = 2*L_t + R_t``.

At each step ``t = 0..h-1``:
1. the block emits its current endpoint trace pair ``(x^t_0, x^t_{w-1})``
   (under the full trace+final observation convention);
2. it reads ``b_t = (L_t, R_t)`` and updates synchronously to ``x^(t+1)``
   with ``L_t`` left of cell 0 and ``R_t`` right of cell ``w-1``;
3. after ``h`` updates the terminal output is the final interior ``x^h``.

Thus the full behavior of initial state ``x`` on stream ``b_0..b_{h-1}`` is
``((x^0_0,x^0_{w-1}), ..., (x^{h-1}_0,x^{h-1}_{w-1}), x^h)``.  This matches
the open-rectangle relation ports ``LT_t=x^t_0``, ``RT_t=x^t_{w-1}`` for
``t=0..h-1`` and ``F=x^h``.  It is *not* the post-update endpoint emission
convention used in some earlier lanes; changing output timing changes the
task and the class counts.

A context ``E`` is represented by the set of block trajectories it realizes
(list of ``(states, inputs)`` with ``states`` of length ``h+1`` and ``inputs``
of length ``h``).  For an uncoupled boundary environment the trajectories
enumerate the allowed initial states crossed with the allowed boundary
alphabet at each time.  For a coupled ring/feedback environment they are the
projections of the exact joint environment trajectories.

A layer-wise quotient ``P`` maps reachable block states at each layer to
class labels, with constant observation on classes, and has a deterministic
transition table on every ``(class, input)`` pair exercised by ``E``.  It is
admissible iff for every exercised transition ``(x,b)->x'`` and every
exercised ``(y,b)->y'`` with ``P(x)=P(y)``, one has ``P(x')=P(y')``.  The
coarsest admissible quotient is unique when every reachable state exercises
the same input alphabet at each layer (standard back-refinement).  For
partial state-dependent input availability the minimum is found by an exact
dynamic program over all output-respecting partitions of the reachable
states (state count <= 8 in this lane).
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

# ---------------------------------------------------------------------------
# Rule, block step, observations
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def bit(x: int, i: int) -> int:
    return (x >> i) & 1


def bits_of(x: int, n: int) -> Tuple[int, ...]:
    return tuple((x >> i) & 1 for i in range(n))


def int_of(bits: Sequence[int]) -> int:
    value = 0
    for i, b in enumerate(bits):
        value |= (int(b) & 1) << i
    return value


def block_step(rule: int, w: int, x: int, b: int) -> int:
    """One synchronous open-block update with boundary pair code b=2*L+R."""
    L = (b >> 1) & 1
    R = b & 1
    y = 0
    for i in range(w):
        left = L if i == 0 else bit(x, i - 1)
        center = bit(x, i)
        right = R if i == w - 1 else bit(x, i + 1)
        y |= rule_bit(rule, left, center, right) << i
    return y


def endpoint_pair_code(x: int, w: int) -> int:
    """(left endpoint << 1) | right endpoint; for w=1 both bits are x_0."""
    return (bit(x, 0) << 1) | bit(x, w - 1)


def trace_label(x: int, w: int, mode: str) -> int:
    if mode == "pair":
        return endpoint_pair_code(x, w)
    if mode == "left":
        return bit(x, 0)
    if mode == "right":
        return bit(x, w - 1)
    if mode == "parity":
        return bit(x, 0) ^ bit(x, w - 1)
    if mode == "none":
        return 0
    raise KeyError(f"unknown trace observation mode {mode!r}")


def final_label(x: int, w: int, mode: str) -> int:
    if mode == "full":
        return x
    if mode == "parity":
        return x.bit_count() & 1
    if mode == "site0":
        return bit(x, 0)
    if mode == "siteR":
        return bit(x, w - 1)
    if mode == "none":
        return 0
    raise KeyError(f"unknown final observation mode {mode!r}")


def ring_observation(x: int, N: int, mode: str) -> int:
    if mode == "full":
        return x
    if mode == "parity":
        return x.bit_count() & 1
    if mode == "site0":
        return bit(x, 0)
    if mode == "ends":
        return (bit(x, 0) << 1) | bit(x, N - 1)
    if mode == "none":
        return 0
    raise KeyError(f"unknown ring observation mode {mode!r}")


def ceil_log2(n: int) -> int:
    if n <= 0:
        raise ValueError("n must be positive")
    return (n - 1).bit_length()


# ---------------------------------------------------------------------------
# Trajectory representation and builders
# ---------------------------------------------------------------------------

# A block trajectory is (states_tuple length h+1, inputs_tuple length h).
Trajectory = Tuple[Tuple[int, ...], Tuple[int, ...]]


@dataclass(frozen=True)
class EnvironmentTrajectories:
    model: str
    rule: int
    width: int  # block width w (closed ring: ring size N)
    horizon: int
    trajectories: Tuple[Trajectory, ...]
    description: dict


def traj_states_layers(
    trajectories: Sequence[Trajectory], h: int
) -> List[List[int]]:
    layers: List[Set[int]] = [set() for _ in range(h + 1)]
    for states, _ in trajectories:
        for t in range(h + 1):
            layers[t].add(states[t])
    return [sorted(s) for s in layers]


def exercised_transitions(
    trajectories: Sequence[Trajectory], h: int
) -> List[Set[Tuple[int, int, int]]]:
    out: List[Set[Tuple[int, int, int]]] = [set() for _ in range(h)]
    for states, inputs in trajectories:
        for t in range(h):
            out[t].add((states[t], inputs[t], states[t + 1]))
    return out


def build_open_trajectories(
    rule: int,
    w: int,
    h: int,
    initial_states: Sequence[int],
    allowed_inputs_by_time: Sequence[Sequence[int]],
) -> Tuple[Trajectory, ...]:
    """Cartesian uncoupled environment: init states x allowed inputs by time."""
    if len(allowed_inputs_by_time) != h:
        raise ValueError("allowed_inputs_by_time must have length h")
    alphabets = [tuple(sorted(set(int(b) for b in a))) for a in allowed_inputs_by_time]
    for a in alphabets:
        if not a:
            raise ValueError("empty boundary alphabet")
        if any(b < 0 or b > 3 for b in a):
            raise ValueError("boundary code must be in 0..3")
    trajs: List[Trajectory] = []
    for x0 in sorted(set(int(x) for x in initial_states)):
        for stream in product(*alphabets):
            states = [x0]
            x = x0
            for b in stream:
                x = block_step(rule, w, x, b)
                states.append(x)
            trajs.append((tuple(states), tuple(stream)))
    # Deduplicate identical block trajectories (possible for degenerate rules).
    return tuple(sorted(set(trajs)))


def build_open_env(
    rule: int,
    w: int,
    h: int,
    initial_states: Sequence[int],
    allowed_inputs_by_time: Sequence[Sequence[int]],
    family: str,
    name: str,
    params: Optional[dict] = None,
) -> EnvironmentTrajectories:
    trajs = build_open_trajectories(
        rule, w, h, initial_states, allowed_inputs_by_time
    )
    desc = {
        "family": family,
        "name": name,
        "init_mode": (
            "all"
            if tuple(sorted(set(initial_states))) == tuple(range(1 << w))
            else ("zero" if tuple(sorted(set(initial_states))) == (0,) else "custom")
        ),
        "initial_states": sorted(set(int(x) for x in initial_states)),
        "allowed_inputs_by_time": [
            sorted(set(int(b) for b in a)) for a in allowed_inputs_by_time
        ],
    }
    if params:
        desc["params"] = dict(params)
    return EnvironmentTrajectories("open_block", rule, w, h, trajs, desc)


# ---------------------------------------------------------------------------
# Ring and feedback coupled environments
# ---------------------------------------------------------------------------


def ring_step_global(
    g: int,
    N: int,
    cell_rules: Sequence[int],
    block_positions: Set[int],
    freeze_exterior: bool = False,
) -> int:
    ng = 0
    for c in range(N):
        if freeze_exterior and c not in block_positions:
            y = bit(g, c)
        else:
            l = bit(g, (c - 1) % N)
            cc = bit(g, c)
            r = bit(g, (c + 1) % N)
            y = rule_bit(cell_rules[c], l, cc, r)
        ng |= y << c
    return ng


def extract_positions(g: int, positions: Sequence[int]) -> int:
    x = 0
    for i, p in enumerate(positions):
        x |= bit(g, p) << i
    return x


def ring_initial_globals(
    N: int,
    block_positions: Sequence[int],
    initial_mode: str,
) -> List[int]:
    block_set = set(block_positions)
    ext_positions = [i for i in range(N) if i not in block_set]
    if initial_mode == "all":
        return list(range(1 << N))
    if initial_mode == "zero":
        return [0]
    if initial_mode == "block_zero_ext_all":
        out = []
        for e in range(1 << len(ext_positions)):
            g = 0
            for i, p in enumerate(ext_positions):
                g |= ((e >> i) & 1) << p
            out.append(g)
        return out
    if initial_mode == "ext_zero":
        out = []
        for x in range(1 << len(block_positions)):
            g = 0
            for i, p in enumerate(block_positions):
                g |= ((x >> i) & 1) << p
            out.append(g)
        return out
    raise KeyError(f"unknown initial_mode {initial_mode!r}")


def build_ring_env(
    rule: int,
    w: int,
    h: int,
    N: int,
    pos: int = 0,
    exterior_rules: Optional[Sequence[int]] = None,
    initial_mode: str = "all",
    freeze_exterior: bool = False,
    family: str = "periodic_ring",
    name: str = "ring",
) -> EnvironmentTrajectories:
    """Embed a width-w block at ring position pos; exterior cells form E.

    If ``exterior_rules`` is None the exterior cells use ``rule`` as well
    (homogeneous ring).  Otherwise exterior cells are listed in cyclic order
    after the block: pos+w, pos+w+1, ..., and the block cells use ``rule``.
    Boundary inputs are ``b_t = 2*L_t + R_t`` with ``L_t`` the cell before the
    block and ``R_t`` the cell after it (same cell when N-w=1).
    """
    if N <= w:
        raise ValueError("ring needs at least one exterior cell")
    block_positions = [((pos + i) % N) for i in range(w)]
    block_set = set(block_positions)
    ext_positions = [((pos + w + k) % N) for k in range(N - w)]
    rules = [rule] * N
    if exterior_rules is not None:
        if len(exterior_rules) != N - w:
            raise ValueError("exterior_rules must have length N-w")
        for p, r in zip(ext_positions, exterior_rules):
            rules[p] = r
    # else homogeneous: all cells already have rule
    initial_globals = ring_initial_globals(N, block_positions, initial_mode)
    trajs: List[Trajectory] = []
    for g0 in initial_globals:
        states = []
        inputs = []
        g = g0
        for t in range(h + 1):
            states.append(extract_positions(g, block_positions))
            if t < h:
                L = bit(g, (pos - 1) % N)
                R = bit(g, (pos + w) % N)
                inputs.append((L << 1) | R)
                g = ring_step_global(
                    g, N, rules, block_set, freeze_exterior=freeze_exterior
                )
        trajs.append((tuple(states), tuple(inputs)))
    # Deduplicate block projections (different global states can project
    # identically on the block trajectory; multiplicities do not change the
    # support relation or the contextual quotient).
    unique = tuple(sorted(set(trajs)))
    desc = {
        "family": family,
        "name": name,
        "N": N,
        "pos": pos,
        "block_positions": block_positions,
        "cell_rules": list(rules),
        "homogeneous": exterior_rules is None,
        "initial_mode": initial_mode,
        "freeze_exterior": freeze_exterior,
        "joint_initial_count": len(initial_globals),
        "unique_block_trajectories": len(unique),
    }
    return EnvironmentTrajectories("periodic_ring", rule, w, h, unique, desc)


FEEDBACK_ENV_NAMES = (
    "delay_right_to_left",
    "parity_same_memory",
    "memoryless_left_to_right",
    "memoryless_parity_same",
    "memoryless_cross",
)


def feedback_step(
    env_name: str, rule: int, w: int, x: int, q: int
) -> Tuple[int, int, int]:
    """Return (b, x_next, q_next) for one synchronous feedback step.

    The environment observes only the current endpoint trace pair
    ``(x_0, x_{w-1})``.  Block and environment update synchronously from the
    current pair (x^t, q^t).
    """
    left = bit(x, 0)
    right = bit(x, w - 1)
    if env_name == "delay_right_to_left":
        # q_t is arbitrary initial bit; b_t=(q_t,0); q_{t+1}=right endpoint.
        b = (q << 1) | 0
        q_next = right
    elif env_name == "parity_same_memory":
        # q_t is memory bit; b_t=(q_t,q_t); q_{t+1}=left xor right.
        b = 3 * q
        q_next = left ^ right
    elif env_name == "memoryless_left_to_right":
        # no memory (q=0); b_t=(0, left endpoint) = (L=0, R=x_0).
        b = left
        q_next = 0
    elif env_name == "memoryless_parity_same":
        p = left ^ right
        b = 3 * p
        q_next = 0
    elif env_name == "memoryless_cross":
        b = (right << 1) | left
        q_next = 0
    else:
        raise KeyError(f"unknown feedback environment {env_name!r}")
    x_next = block_step(rule, w, x, b)
    return b, x_next, q_next


def build_feedback_env(
    rule: int,
    w: int,
    h: int,
    env_name: str,
    initial_mode: str = "all",
) -> EnvironmentTrajectories:
    if env_name not in FEEDBACK_ENV_NAMES:
        raise KeyError(env_name)
    memory_env = env_name in ("delay_right_to_left", "parity_same_memory")
    if initial_mode == "all":
        x0_set = list(range(1 << w))
    elif initial_mode == "zero":
        x0_set = [0]
    else:
        raise KeyError(initial_mode)
    q0_set = [0, 1] if memory_env else [0]
    trajs: List[Trajectory] = []
    for x0 in x0_set:
        for q0 in q0_set:
            x, q = x0, q0
            states = [x]
            inputs = []
            for _ in range(h):
                b, x, q = feedback_step(env_name, rule, w, x, q)
                inputs.append(b)
                states.append(x)
            trajs.append((tuple(states), tuple(inputs)))
    unique = tuple(sorted(set(trajs)))
    desc = {
        "family": "simple_feedback",
        "name": env_name,
        "initial_mode": initial_mode,
        "memory_bits": 1 if memory_env else 0,
        "observes": "current endpoint trace pair (x_0, x_{w-1}) only",
        "joint_initial_count": len(x0_set) * len(q0_set),
        "unique_block_trajectories": len(unique),
    }
    return EnvironmentTrajectories("feedback", rule, w, h, unique, desc)


def build_closed_ring_trajectories(
    rule: int,
    N: int,
    h: int,
    initial_mode: str = "all",
) -> Tuple[Trajectory, ...]:
    """Closed autonomous ring; dummy input code 0 carries the state transition."""
    if initial_mode == "all":
        inits = list(range(1 << N))
    elif initial_mode == "zero":
        inits = [0]
    else:
        raise KeyError(initial_mode)
    cell_rules = [rule] * N
    block_set = set(range(N))
    trajs: List[Trajectory] = []
    for g0 in inits:
        g = g0
        states = [g]
        inputs = []
        for _ in range(h):
            g = ring_step_global(g, N, cell_rules, block_set, freeze_exterior=False)
            states.append(g)
            inputs.append(0)
        trajs.append((tuple(states), tuple(inputs)))
    return tuple(sorted(set(trajs)))


# ---------------------------------------------------------------------------
# Exact layer-wise contextual quotient
# ---------------------------------------------------------------------------


@lru_cache(maxsize=None)
def set_partitions(n: int) -> Tuple[Tuple[int, ...], ...]:
    """All set partitions of {0,...,n-1} as restricted-growth tuples."""
    out: List[Tuple[int, ...]] = []
    a = [0] * n

    def rec(i: int, max_label: int) -> None:
        if i == n:
            out.append(tuple(a))
            return
        for v in range(max_label + 1):
            a[i] = v
            rec(i + 1, max(max_label, v + 1))

    if n == 0:
        return ((),)
    rec(1, 1)
    return tuple(out)


def _canonical_partition(cls: Sequence[int]) -> Tuple[int, ...]:
    remap: Dict[int, int] = {}
    out = []
    for c in cls:
        if c not in remap:
            remap[c] = len(remap)
        out.append(remap[c])
    return tuple(out)


def _label_partition(labels: Sequence[int]) -> Tuple[int, ...]:
    return _canonical_partition(tuple(labels))


_REFINEMENT_CACHE: Dict[Tuple[int, ...], Tuple[Tuple[int, ...], ...]] = {}


def _refinements_of_labels(labels: Sequence[int]) -> List[Tuple[int, ...]]:
    """All partitions refining equality of labels, canonicalized."""
    key = tuple(int(x) for x in labels)
    if key in _REFINEMENT_CACHE:
        return list(_REFINEMENT_CACHE[key])
    n = len(labels)
    groups: List[List[int]] = []
    seen: Dict[int, int] = {}
    for idx, lab in enumerate(labels):
        if lab not in seen:
            seen[lab] = len(groups)
            groups.append([])
        groups[seen[lab]].append(idx)
    # For each group generate all partitions of its members.
    choices = [set_partitions(len(g)) for g in groups]
    out: List[Tuple[int, ...]] = []
    for combo in product(*choices):
        cls = [0] * n
        next_id = 0
        for g, pat in zip(groups, combo):
            base = next_id
            for local_idx, state_idx in enumerate(g):
                cls[state_idx] = base + pat[local_idx]
            next_id += (max(pat) + 1) if pat else 0
        out.append(_canonical_partition(cls))
    # Deduplicate (should not occur) and sort for deterministic order.
    result = tuple(sorted(set(out)))
    _REFINEMENT_CACHE[key] = result
    return list(result)


def _partition_block_masks(cls: Sequence[int]) -> Tuple[int, ...]:
    k = max(cls) + 1 if cls else 0
    masks = [0] * k
    for i, c in enumerate(cls):
        masks[c] |= 1 << i
    return tuple(masks)


def _class_members_from_cls(cls: Sequence[int]) -> List[List[int]]:
    k = max(cls) + 1 if cls else 0
    members: List[List[int]] = [[] for _ in range(k)]
    for i, c in enumerate(cls):
        members[c].append(i)
    return members


def _total_transitions_by_layer(
    S: Sequence[Sequence[int]],
    trans: Sequence[Set[Tuple[int, int, int]]],
    h: int,
) -> Optional[List[List[int]]]:
    """Return common exercised input set per layer if transitions are univalent-
    total over that set, else None.

    Total here means: for every state x in S_t and every exercised boundary
    code b at layer t, (x,b) occurs in some exercised transition.  The
    successor is then uniquely determined by (x,b).
    """
    if h == 0:
        return []
    alphabets: List[List[int]] = []
    for t in range(h):
        by_xb: Dict[Tuple[int, int], int] = {}
        for x, b, xn in trans[t]:
            key = (x, b)
            if key in by_xb and by_xb[key] != xn:
                raise AssertionError("block transition not deterministic")
            by_xb[key] = xn
        B = sorted({b for (_, b) in by_xb})
        if not B:
            return None
        for x in S[t]:
            for b in B:
                if (x, b) not in by_xb:
                    return None
        alphabets.append(B)
    return alphabets


def min_contextual_quotient(
    trajectories: Sequence[Trajectory],
    h: int,
    trace_modes_by_time: Sequence[str],
    final_mode: str,
    w: int,
    *,
    trace_label_fn=None,
    final_label_fn=None,
    trace_obs_label_override: Optional[List[Dict[int, int]]] = None,
    final_obs_label_override: Optional[Dict[int, int]] = None,
) -> dict:
    """Exact minimum layer-wise contextual quotient for environment trajectories.

    ``trace_modes_by_time`` length h, or pass observation label overrides.  For
    closed-ring trajectories the same function is used with ring label
    functions and dummy input code 0.
    """
    if len(trace_modes_by_time) != h:
        raise ValueError("need one trace mode per step")
    if trace_label_fn is None:
        trace_label_fn = lambda x, mode: trace_label(x, w, mode)
    if final_label_fn is None:
        final_label_fn = lambda x, mode: final_label(x, w, mode)
    S = traj_states_layers(trajectories, h)
    trans = exercised_transitions(trajectories, h)
    if any(len(s) == 0 for s in S):
        raise ValueError("empty reachable layer")

    if trace_obs_label_override is not None:
        trace_labels = trace_obs_label_override
    else:
        trace_labels = [
            {x: trace_label_fn(x, trace_modes_by_time[t]) for x in S[t]}
            for t in range(h)
        ]
    if final_obs_label_override is not None:
        final_labels = final_obs_label_override
    else:
        final_labels = {x: final_label_fn(x, final_mode) for x in S[h]}

    # Exact fast path: if every observed label at every layer is constant,
    # the unique optimal quotient has one class at every layer (0 bits).
    trace_const = all(
        len({trace_labels[t][x] for x in S[t]}) <= 1 for t in range(h)
    )
    final_const = len({final_labels[x] for x in S[h]}) <= 1
    if trace_const and final_const:
        return _trivial_constant_quotient(S, trans, trace_labels, final_labels, h)

    total_alphabets = _total_transitions_by_layer(S, trans, h)
    method = "unique_coarsest_refinement" if total_alphabets is not None else "exact_partition_dp"
    if total_alphabets is not None:
        return _quotient_total(
            S,
            trans,
            trace_labels,
            final_labels,
            h,
            total_alphabets,
            method=method,
        )
    return _quotient_partial_dp(S, trans, trace_labels, final_labels, h, method=method)


def _trivial_constant_quotient(
    S: Sequence[Sequence[int]],
    trans: Sequence[Set[Tuple[int, int, int]]],
    trace_labels: Sequence[Dict[int, int]],
    final_labels: Dict[int, int],
    h: int,
) -> dict:
    """One-class-per-layer exact optimum when all observed labels are constant."""
    class_of: List[Dict[int, int]] = []
    classes: List[List[List[int]]] = []
    for t in range(h + 1):
        class_of.append({x: 0 for x in S[t]})
        classes.append([list(S[t])])
    trace_class_labels = [
        [trace_labels[t][S[t][0]]] for t in range(h)
    ]
    final_class_labels = [final_labels[S[h][0]]]
    transition_table: List[List[Dict[int, int]]] = []
    for t in range(h):
        row: Dict[int, int] = {}
        for _, b, _ in trans[t]:
            row[int(b)] = 0
        transition_table.append([row])
    return {
        "method": "trivial_constant_observation",
        "total_transitions": False,
        "alphabet_by_time": [
            sorted({b for (_, b, _) in trans[t]}) for t in range(h)
        ],
        "reachable_states": [list(s) for s in S],
        "class_counts": [1] * (h + 1),
        "max_class_count": 1,
        "persistent_bits": 0,
        "class_of": class_of,
        "classes": classes,
        "trace_class_labels": trace_class_labels,
        "final_class_labels": final_class_labels,
        "transition_table": transition_table,
        "optimal_sequence_count": 1,
        "optimization_objective": "(max_class_count, sum_class_counts, class_count_profile)",
    }


def _quotient_total(
    S: Sequence[Sequence[int]],
    trans: Sequence[Set[Tuple[int, int, int]]],
    trace_labels: Sequence[Dict[int, int]],
    final_labels: Dict[int, int],
    h: int,
    alphabets: Sequence[Sequence[int]],
    method: str,
) -> dict:
    by_xb: List[Dict[Tuple[int, int], int]] = []
    for t in range(h):
        m: Dict[Tuple[int, int], int] = {}
        for x, b, xn in trans[t]:
            m[(x, b)] = xn
        by_xb.append(m)

    class_of: List[Dict[int, int]] = [{} for _ in range(h + 1)]
    classes: List[List[List[int]]] = [[] for _ in range(h + 1)]
    # Terminal partition by final observation labels.
    groups: Dict[int, List[int]] = {}
    for x in S[h]:
        groups.setdefault(final_labels[x], []).append(x)
    ordered_groups = sorted(groups.values(), key=lambda g: min(g))
    for cid, members in enumerate(ordered_groups):
        classes[h].append(sorted(members))
        for x in members:
            class_of[h][x] = cid
    for t in range(h - 1, -1, -1):
        groups_t: Dict[tuple, List[int]] = {}
        for x in S[t]:
            sig = (
                trace_labels[t][x],
                tuple(class_of[t + 1][by_xb[t][(x, b)]] for b in alphabets[t]),
            )
            groups_t.setdefault(sig, []).append(x)
        ordered = sorted(groups_t.values(), key=lambda g: min(g))
        classes[t] = [sorted(members) for members in ordered]
        class_of[t] = {}
        for cid, members in enumerate(classes[t]):
            for x in members:
                class_of[t][x] = cid

    # Output label maps per class.
    trace_class_labels = []
    for t in range(h):
        trace_class_labels.append(
            [trace_labels[t][classes[t][cid][0]] for cid in range(len(classes[t]))]
        )
    final_class_labels = [
        final_labels[classes[h][cid][0]] for cid in range(len(classes[h]))
    ]
    transition_table: List[List[Dict[int, int]]] = []
    for t in range(h):
        layer_table: List[Dict[int, int]] = []
        for cid, members in enumerate(classes[t]):
            row: Dict[int, int] = {}
            for b in alphabets[t]:
                next_ids = {class_of[t + 1][by_xb[t][(x, b)]] for x in members}
                if len(next_ids) != 1:
                    raise AssertionError("refinement failed to make transition well-defined")
                row[b] = next(iter(next_ids))
            layer_table.append(row)
        transition_table.append(layer_table)
    class_counts = [len(c) for c in classes]
    max_classes = max(class_counts)
    return {
        "method": method,
        "total_transitions": True,
        "alphabet_by_time": [list(a) for a in alphabets],
        "reachable_states": [list(s) for s in S],
        "class_counts": class_counts,
        "max_class_count": max_classes,
        "persistent_bits": ceil_log2(max_classes),
        "class_of": class_of,
        "classes": classes,
        "trace_class_labels": trace_class_labels,
        "final_class_labels": final_class_labels,
        "transition_table": transition_table,
        "optimal_sequence_count": 1,
    }


def _quotient_partial_dp(
    S: Sequence[Sequence[int]],
    trans: Sequence[Set[Tuple[int, int, int]]],
    trace_labels: Sequence[Dict[int, int]],
    final_labels: Dict[int, int],
    h: int,
    method: str,
) -> dict:
    """Exact minimum over all layer-wise admissible partitions (partial E)."""
    n_layers = h + 1
    # State indices per layer.
    idx_of = [{x: i for i, x in enumerate(S[t])} for t in range(n_layers)]
    # Exercised transitions as (source index, b, successor index).
    tr_idx: List[List[Tuple[int, int, int]]] = []
    for t in range(h):
        lst = []
        for x, b, xn in sorted(trans[t]):
            lst.append((idx_of[t][x], b, idx_of[t + 1][xn]))
        tr_idx.append(lst)

    labels_idx = []
    for t in range(h):
        labels_idx.append([trace_labels[t][x] for x in S[t]])
    final_labels_idx = [final_labels[x] for x in S[h]]
    term_key = _label_partition(final_labels_idx)
    k_term = max(term_key) + 1 if term_key else 0
    dp: Dict[Tuple[int, ...], Tuple[tuple, int, Optional[Tuple[int, ...]]]] = {
        term_key: ((k_term, k_term, (k_term,)), 1, None)
    }

    # Cache candidate partitions per layer.
    candidates: List[List[Tuple[int, ...]]] = [
        _refinements_of_labels(labels_idx[t]) for t in range(h)
    ]
    # Precompute transition successor sets by (source state index, b).
    succ_map: List[Dict[Tuple[int, int], int]] = []
    for t in range(h):
        m: Dict[Tuple[int, int], int] = {}
        for i, b, j in tr_idx[t]:
            key = (i, b)
            if key in m and m[key] != j:
                raise AssertionError("non-deterministic block transition")
            m[key] = j
        succ_map.append(m)

    choices: List[Dict[Tuple[int, ...], Tuple[int, ...]]] = [
        {} for _ in range(h)
    ]
    for t in range(h - 1, -1, -1):
        n_next = len(S[t + 1])
        if t + 1 < h:
            next_output_labels = [trace_labels[t + 1][x] for x in S[t + 1]]
        else:
            next_output_labels = final_labels_idx
        dp_cur: Dict[Tuple[int, ...], Tuple[tuple, int, Optional[Tuple[int, ...]]]] = {}
        # Precompute masks for successor partition candidates.
        dp_items = [
            (next_key, next_cost, next_count, _partition_block_masks(next_key))
            for next_key, (next_cost, next_count, _) in dp.items()
        ]
        req_best_cache: Dict[Tuple[Tuple[int, ...], int], Tuple[Optional[tuple], int, Optional[Tuple[int, ...]]]] = {}
        # Precompute per-candidate semantics independent of dp.
        # For speed, build exercised transition grouping incrementally.
        for cls_t in candidates[t]:
            k_t = max(cls_t) + 1
            groups_succ: Dict[Tuple[int, int], Set[int]] = {}
            for i, b, j in tr_idx[t]:
                groups_succ.setdefault((cls_t[i], b), set()).add(j)
            # Required equality closure on layer t+1 via union-find on bitmasks.
            req_masks_by_root: Dict[int, int] = {j: 1 << j for j in range(n_next)}
            parent = list(range(n_next))

            def find(a: int) -> int:
                while parent[a] != a:
                    parent[a] = parent[parent[a]]
                    a = parent[a]
                return a

            def union(a: int, b_: int) -> None:
                ra, rb = find(a), find(b_)
                if ra != rb:
                    if ra < rb:
                        parent[rb] = ra
                    else:
                        parent[ra] = rb

            for succs in groups_succ.values():
                if len(succs) > 1:
                    it = iter(sorted(succs))
                    first = next(it)
                    for j in it:
                        union(first, j)
            blocks: Dict[int, int] = {}
            for j in range(n_next):
                r = find(j)
                blocks[r] = blocks.get(r, 0) | (1 << j)
            req_masks_list = []
            feasible = True
            for mask in blocks.values():
                # Output label consistency: all bits in mask share a label.
                first_bit = (mask & -mask).bit_length() - 1
                lab = next_output_labels[first_bit]
                mm = mask & ~(1 << first_bit)
                while mm:
                    lb = mm & -mm
                    if next_output_labels[lb.bit_length() - 1] != lab:
                        feasible = False
                        break
                    mm ^= lb
                if not feasible:
                    break
                req_masks_list.append(mask)
            if not feasible:
                continue
            req_key = tuple(sorted(req_masks_list))
            cache_key = (req_key, k_t)
            cached = req_best_cache.get(cache_key)
            if cached is None:
                best_cost = None
                best_count = 0
                best_next_key = None
                for next_key, next_cost, next_count, pmasks in dp_items:
                    ok = True
                    for rmask in req_key:
                        # Find a block of the successor partition containing
                        # every bit of rmask.
                        contained = False
                        for pm in pmasks:
                            if (rmask & ~pm) == 0:
                                contained = True
                                break
                        if not contained:
                            ok = False
                            break
                    if not ok:
                        continue
                    max_next, sum_next, prof_next = next_cost
                    combined = (
                        max(k_t, max_next),
                        k_t + sum_next,
                        (k_t,) + prof_next,
                    )
                    if best_cost is None or combined < best_cost:
                        best_cost = combined
                        best_count = next_count
                        best_next_key = next_key
                    elif combined == best_cost:
                        best_count += next_count
                        if next_key < best_next_key:
                            best_next_key = next_key
                cached = (best_cost, best_count, best_next_key)
                req_best_cache[cache_key] = cached
            best_cost, best_count, best_next_key = cached
            if best_cost is None:
                continue
            dp_cur[cls_t] = (best_cost, best_count, best_next_key)
            choices[t][cls_t] = best_next_key
        dp = dp_cur
        if not dp:
            raise ValueError("no admissible contextual quotient partition exists")

    # Pick globally optimal starting partition (lexicographic cost).
    best_start = None
    best_cost = None
    total_opt_count = 0
    for key, (cost, count, _) in dp.items():
        if best_cost is None or cost < best_cost:
            best_cost = cost
            best_start = key
            total_opt_count = count
        elif cost == best_cost:
            total_opt_count += count
            if key < best_start:
                best_start = key

    # Reconstruct sequence.
    seq: List[Tuple[int, ...]] = []
    cur = best_start
    for t in range(h):
        seq.append(cur)
        cur = choices[t][cur]
    seq.append(cur)

    class_of: List[Dict[int, int]] = []
    classes: List[List[List[int]]] = []
    for t in range(n_layers):
        key = seq[t]
        k = max(key) + 1
        members: List[List[int]] = [[] for _ in range(k)]
        for i, c in enumerate(key):
            members[c].append(S[t][i])
        classes.append([sorted(m) for m in members])
        class_of.append(
            {S[t][i]: key[i] for i in range(len(S[t]))}
        )
    trace_class_labels = [
        [trace_labels[t][classes[t][cid][0]] for cid in range(len(classes[t]))]
        for t in range(h)
    ]
    final_class_labels = [
        final_labels[classes[h][cid][0]] for cid in range(len(classes[h]))
    ]
    transition_table: List[List[Dict[int, int]]] = []
    for t in range(h):
        layer: List[Dict[int, int]] = []
        for cid, members in enumerate(classes[t]):
            row: Dict[int, int] = {}
            for x in members:
                i = idx_of[t][x]
                for b in range(4):
                    if (i, b) in succ_map[t]:
                        j = succ_map[t][(i, b)]
                        xn = S[t + 1][j]
                        nc = class_of[t + 1][xn]
                        if b in row and row[b] != nc:
                            raise AssertionError("chosen partition violates congruence")
                        row[b] = nc
            layer.append(row)
        transition_table.append(layer)
    class_counts = [len(c) for c in classes]
    max_classes = max(class_counts)
    return {
        "method": method,
        "total_transitions": False,
        "alphabet_by_time": [
            sorted({b for (_, b, _) in trans[t]}) for t in range(h)
        ],
        "reachable_states": [list(s) for s in S],
        "class_counts": class_counts,
        "max_class_count": max_classes,
        "persistent_bits": ceil_log2(max_classes),
        "class_of": class_of,
        "classes": classes,
        "trace_class_labels": trace_class_labels,
        "final_class_labels": final_class_labels,
        "transition_table": transition_table,
        "optimal_sequence_count": total_opt_count,
        "optimization_objective": "(max_class_count, sum_class_counts, class_count_profile)",
    }


def verify_contextual_quotient(
    quot: dict,
    trajectories: Sequence[Trajectory],
    h: int,
    trace_labels: Optional[Sequence[Dict[int, int]]] = None,
    final_labels: Optional[Dict[int, int]] = None,
) -> dict:
    """Check class output constancy, transition tables and full rollouts."""
    errors: List[str] = []
    class_of = quot["class_of"]
    classes = quot["classes"]
    # Class partition consistency.
    for t in range(h + 1):
        seen = set()
        for cid, members in enumerate(classes[t]):
            for x in members:
                if class_of[t].get(x) != cid:
                    errors.append(f"layer {t}: state {x} class mismatch")
                if x in seen:
                    errors.append(f"layer {t}: state {x} in two classes")
                seen.add(x)
        if seen != set(class_of[t]):
            errors.append(f"layer {t}: class_of keys differ from classes")
    # Rollout on every realized trajectory.
    for states, inputs in trajectories:
        if len(states) != h + 1 or len(inputs) != h:
            errors.append("bad trajectory shape")
            continue
        for t in range(h + 1):
            if states[t] not in class_of[t]:
                errors.append(f"t={t}: state {states[t]} not reachable/classified")
                break
        for t in range(h):
            cid = class_of[t][states[t]]
            b = inputs[t]
            row = quot["transition_table"][t][cid]
            if b not in row:
                errors.append(f"t={t}: input {b} not in transition table for class {cid}")
                break
            if row[b] != class_of[t + 1][states[t + 1]]:
                errors.append(
                    f"t={t}: transition mismatch state {states[t]} input {b}"
                )
                break
            if trace_labels is not None:
                if trace_labels[t][states[t]] != quot["trace_class_labels"][t][cid]:
                    errors.append(f"t={t}: trace label mismatch for class {cid}")
                    break
        if final_labels is not None:
            cid_h = class_of[h][states[h]]
            if final_labels[states[h]] != quot["final_class_labels"][cid_h]:
                errors.append(f"t=h: final label mismatch for class {cid_h}")
    return {"ok": not errors, "errors": errors[:10]}


# ---------------------------------------------------------------------------
# Compositional (infinite-horizon) quotient check for Rule 90 reproduction
# ---------------------------------------------------------------------------


def compositional_quotient_counts(
    rule: int,
    w: int,
    output_mode: str = "traces+final",
) -> dict:
    """Reproduce the lane-8 open-block compositional quotient condition.

    A partition P must satisfy, for all states x,x' with P(x)=P(x') and all
    four boundary inputs u:
      output factorization O(x,u)=O'(P(x),u), and
      transition congruence P(delta_u(x))=G_u(P(x)).
    For ``traces+final``: O(x,u)=(endpoints(x), delta_u(x)).
    For ``traces``: O(x,u)=endpoints(x); congruence is separate.
    For ``final``: O(x,u)=delta_u(x).

    Counts cover partitions with class count c in 2..(2^w - 1).
    """
    n_states = 1 << w
    actions = [
        tuple(block_step(rule, w, x, b) for b in (0, 1, 2, 3))
        for x in range(n_states)
    ]
    endpoints = [endpoint_pair_code(x, w) for x in range(n_states)]
    counts: Dict[int, int] = {}
    min_implied: Dict[int, int] = {}
    valid_partitions: List[Tuple[int, ...]] = []
    for part in set_partitions(n_states):
        c = max(part) + 1
        if c < 2 or c >= n_states:
            continue
        ok = True
        # Cache class behavior checks.
        for x in range(n_states):
            if not ok:
                break
            for y in range(x + 1, n_states):
                if part[x] != part[y]:
                    continue
                if output_mode in ("traces", "traces+final"):
                    if endpoints[x] != endpoints[y]:
                        ok = False
                        break
                if output_mode in ("traces",):
                    # Transition congruence.
                    if any(part[actions[x][b]] != part[actions[y][b]] for b in range(4)):
                        ok = False
                        break
                elif output_mode == "traces+final":
                    if actions[x] != actions[y]:
                        ok = False
                        break
                elif output_mode == "final":
                    if actions[x] != actions[y]:
                        ok = False
                        break
                else:
                    raise KeyError(output_mode)
        if ok:
            counts[c] = counts.get(c, 0) + 1
            valid_partitions.append(part)
    return {
        "rule": rule,
        "w": w,
        "output_mode": output_mode,
        "proper_nontrivial_count": sum(counts.values()),
        "counts_by_classes": {str(k): counts[k] for k in sorted(counts)},
        "minimum_class_count": min(counts) if counts else None,
        "valid_partitions_sample": [list(p) for p in valid_partitions[:5]],
    }


# ---------------------------------------------------------------------------
# Projected-alphabet relaxations for coupled environments
# ---------------------------------------------------------------------------


def projected_alphabet_contexts(
    env: EnvironmentTrajectories,
) -> Tuple[EnvironmentTrajectories, EnvironmentTrajectories]:
    """Build time-dependent and time-independent projected alphabet contexts.

    The projected contexts keep the same initial block states as the coupled
    environment and allow any boundary code observed at layer t (time-
    dependent) or anywhere (time-independent union), recombining streams that
    may not be jointly realizable.  Both are sound relaxations: their exact
    contextual quotients upper-bound the exact coupled quotient (fewer or
    equal classes) because they expose at least the coupled trajectories.
    """
    h = env.horizon
    S = traj_states_layers(env.trajectories, h)
    trans = exercised_transitions(env.trajectories, h)
    init_states = S[0]
    by_time: List[List[int]] = []
    for t in range(h):
        bs = sorted({b for (_, b, _) in trans[t]})
        by_time.append(bs if bs else [0])
    union = sorted({b for bs in by_time for b in bs})
    union = union if union else [0]
    td = build_open_env(
        env.rule,
        env.width,
        h,
        init_states,
        by_time,
        family="projected_time_dependent_alphabet",
        name=env.description.get("name", "coupled") + "_projected_td",
        params={"source_env": env.description},
    )
    ti = build_open_env(
        env.rule,
        env.width,
        h,
        init_states,
        [union] * h,
        family="projected_time_independent_union_alphabet",
        name=env.description.get("name", "coupled") + "_projected_ti",
        params={"source_env": env.description},
    )
    return td, ti
