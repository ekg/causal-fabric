"""Finite region and environment models for contextual observation and control.

Conventions
-----------
Region R is an open block of ``w`` cells of an elementary radius-one CA rule
``r``.  Internal state is ``x in {0,1}^w`` (bit ``i`` = cell ``i``).  The
boundary input at one synchronous step is a pair ``b = 2*L + R`` with
``L, R in {0,1}``.  One step is

    F(x, b)_i = f_r(left_i, x_i, right_i),
    f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1,

where ``left_i = L`` for ``i = 0`` and ``x_{i-1}`` otherwise, and
``right_i = R`` for ``i = w-1`` and ``x_{i+1}`` otherwise.

An environment E is a finite-state nondeterministic boundary generator.  It
has states ``q in Q``, initial states ``Q0``, and for each coupled state
``(x, q)`` a nonempty tuple of allowed pairs ``(b, q_next)``.  The coupled
step is ``(x, q) -> (F(x, b), q_next)``.  Environments used here include:

* ``free``: all four boundary pairs are allowed independently at every step;
* ``fixed0..fixed3``: one constant boundary pair;
* ``alphabet...``: a restricted time-independent boundary alphabet;
* ``ring1``, ``ring2``: periodic embedding of the block in a ring with one or
  two exterior cells (homogeneous rule or declared heterogeneous rules);
* ``swap``, ``copy``, ``parity``, ``xorend``: stateless feedback environments
  whose boundary input is a function of the region's current endpoint cells;
* ``delay_swap``, ``delay_copy``: one-step delayed endpoint feedback, with
  environment state storing previous endpoint bits.

The environment state is part of the environment interface, not of the region
replacement.  All enumerations are exact finite integer/bit computations.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product

from experiments.observability.linear import rule_bit


BOUNDARY_SYMBOLS: tuple[int, ...] = (0, 1, 2, 3)


def apply_block(rule: int, w: int, x: int, b: int) -> int:
    """One synchronous step of a width-w CA block with boundary pair b."""
    left_boundary = (b >> 1) & 1
    right_boundary = b & 1
    out = 0
    for i in range(w):
        left = left_boundary if i == 0 else ((x >> (i - 1)) & 1)
        center = (x >> i) & 1
        right = right_boundary if i == w - 1 else ((x >> (i + 1)) & 1)
        out |= rule_bit(rule, left, center, right) << i
    return out


def endpoint_pair(x: int, w: int) -> tuple[int, int]:
    """(left endpoint bit, right endpoint bit) of a block state."""
    return (x & 1, (x >> (w - 1)) & 1)


def sensor_projection(x: int, mask: int) -> int:
    """Packed bits of x on cells selected by mask, in increasing cell order."""
    out = 0
    pos = 0
    i = 0
    m = mask
    while m:
        if m & 1:
            if (x >> i) & 1:
                out |= 1 << pos
            pos += 1
        i += 1
        m >>= 1
    return out


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


@dataclass
class CoupledEnvironment:
    """Finite nondeterministic environment interface coupled to a block."""

    name: str
    rule: int
    w: int
    q_states: tuple[int, ...]
    q0: tuple[int, ...]
    transitions: dict[tuple[int, int], tuple[tuple[int, int], ...]]

    def q_after_step_count(self, x: int, q: int) -> int:
        return len(self.transitions[(x, q)])

    def out_degree(self, x: int, q: int) -> int:
        return len(self.transitions[(x, q)])


def _uniform_transitions(rule: int, w: int, allowed: tuple[tuple[int, int], ...]) -> dict:
    return {
        (x, q): allowed
        for q in (0,)
        for x in range(1 << w)
    }


def make_free_environment(rule: int, w: int) -> CoupledEnvironment:
    allowed = tuple((b, 0) for b in BOUNDARY_SYMBOLS)
    return CoupledEnvironment(
        name="free",
        rule=rule,
        w=w,
        q_states=(0,),
        q0=(0,),
        transitions=_uniform_transitions(rule, w, allowed),
    )


def make_fixed_environment(rule: int, w: int, b_const: int) -> CoupledEnvironment:
    if b_const not in BOUNDARY_SYMBOLS:
        raise ValueError("boundary symbol must be in 0..3")
    return CoupledEnvironment(
        name=f"fixed{b_const}",
        rule=rule,
        w=w,
        q_states=(0,),
        q0=(0,),
        transitions=_uniform_transitions(rule, w, ((b_const, 0),)),
    )


def make_alphabet_environment(
    rule: int, w: int, alphabet: tuple[int, ...], name: str | None = None
) -> CoupledEnvironment:
    if not alphabet or any(b not in BOUNDARY_SYMBOLS for b in alphabet):
        raise ValueError("alphabet must be a nonempty subset of 0..3")
    allowed = tuple((b, 0) for b in sorted(alphabet))
    label = name or "alphabet" + "".join(str(b) for b in sorted(alphabet))
    return CoupledEnvironment(
        name=label,
        rule=rule,
        w=w,
        q_states=(0,),
        q0=(0,),
        transitions=_uniform_transitions(rule, w, allowed),
    )


def make_pattern_environment(
    rule: int, w: int, pattern: tuple[int, ...]
) -> CoupledEnvironment:
    """Time-dependent deterministic boundary stream pattern."""
    horizon = len(pattern)
    transitions: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {}
    for t, b in enumerate(pattern):
        for x in range(1 << w):
            transitions[(x, t)] = ((b, t + 1),)
    return CoupledEnvironment(
        name="pattern" + "".join(str(b) for b in pattern),
        rule=rule,
        w=w,
        q_states=tuple(range(horizon + 1)),
        q0=(0,),
        transitions=transitions,
    )


def make_feedback_environment(
    rule: int, w: int, mode: str
) -> CoupledEnvironment:
    """Stateless or one-step delayed endpoint feedback environments."""
    transitions: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {}
    if mode in ("swap", "copy", "parity", "xorend"):
        for x in range(1 << w):
            left_end = x & 1
            right_end = (x >> (w - 1)) & 1
            if mode == "swap":
                b = 2 * right_end + left_end
            elif mode == "copy":
                b = 2 * left_end + right_end
            elif mode == "parity":
                p = x.bit_count() & 1
                b = 3 * p
            elif mode == "xorend":
                e = left_end ^ right_end
                b = 3 * e
            transitions[(x, 0)] = ((b, 0),)
        return CoupledEnvironment(
            name=mode,
            rule=rule,
            w=w,
            q_states=(0,),
            q0=(0,),
            transitions=transitions,
        )
    if mode in ("delay_swap", "delay_copy"):
        # q encodes previous endpoint pair (prev_left, prev_right) as 2*l+r.
        for q in range(4):
            prev_left = (q >> 1) & 1
            prev_right = q & 1
            if mode == "delay_swap":
                b = 2 * prev_right + prev_left
            else:
                b = 2 * prev_left + prev_right
            for x in range(1 << w):
                cur_left = x & 1
                cur_right = (x >> (w - 1)) & 1
                q_next = 2 * cur_left + cur_right
                transitions[(x, q)] = ((b, q_next),)
        return CoupledEnvironment(
            name=mode,
            rule=rule,
            w=w,
            q_states=(0, 1, 2, 3),
            q0=(0,),
            transitions=transitions,
        )
    raise ValueError(f"unknown feedback mode {mode!r}")


def make_ring_environment(
    rule: int,
    w: int,
    k: int,
    ext_rules: tuple[int, ...] | list[int] | None = None,
    q0_mode: str = "zero",
) -> CoupledEnvironment:
    """Embed the width-w block in a periodic ring with k exterior cells.

    Ring cells are block cells 0..w-1 followed by exterior cells w..w+k-1.
    Exterior cell j has state bit j of q; exterior rules default to the block
    rule (homogeneous ring).  The left neighbor of block cell 0 is exterior
    cell k-1; the right neighbor of block cell w-1 is exterior cell 0.
    """
    if k < 1:
        raise ValueError("ring embedding needs at least one exterior cell")
    rules = list(ext_rules) if ext_rules is not None else [rule] * k
    if len(rules) != k:
        raise ValueError("ext_rules length must equal k")
    transitions: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {}
    for q in range(1 << k):
        left_boundary = (q >> (k - 1)) & 1
        right_boundary = q & 1
        b = 2 * left_boundary + right_boundary
        for x in range(1 << w):
            q_next = 0
            for j in range(k):
                left = (
                    ((x >> (w - 1)) & 1)
                    if j == 0
                    else ((q >> (j - 1)) & 1)
                )
                center = (q >> j) & 1
                right = (
                    (x & 1)
                    if j == k - 1
                    else ((q >> (j + 1)) & 1)
                )
                q_next |= rule_bit(rules[j], left, center, right) << j
            transitions[(x, q)] = ((b, q_next),)
    q0 = tuple(range(1 << k)) if q0_mode == "all" else (0,)
    name = f"ring{k}" + ("_all" if q0_mode == "all" else "")
    return CoupledEnvironment(
        name=name,
        rule=rule,
        w=w,
        q_states=tuple(range(1 << k)),
        q0=q0,
        transitions=transitions,
    )


def make_named_environment(rule: int, w: int, name: str) -> CoupledEnvironment:
    """Construct a named environment used by the lane-4 experiments."""
    if name == "free":
        return make_free_environment(rule, w)
    if name.startswith("fixed") and len(name) == 6:
        return make_fixed_environment(rule, w, int(name[-1]))
    if name == "alphabet03":
        return make_alphabet_environment(rule, w, (0, 3))
    if name == "alphabet01":
        return make_alphabet_environment(rule, w, (0, 1))
    if name == "alphabet02":
        return make_alphabet_environment(rule, w, (0, 2))
    if name == "alphabet12":
        return make_alphabet_environment(rule, w, (1, 2))
    if name in ("swap", "copy", "parity", "xorend", "delay_swap", "delay_copy"):
        return make_feedback_environment(rule, w, name)
    if name in ("ring1", "ring2", "ring1_all", "ring2_all"):
        k = 1 if name.startswith("ring1") else 2
        q0_mode = "all" if name.endswith("_all") else "zero"
        return make_ring_environment(rule, w, k, q0_mode=q0_mode)
    raise ValueError(f"unknown environment name {name!r}")


DEFAULT_ENVIRONMENT_NAMES = (
    "fixed0",
    "fixed1",
    "fixed2",
    "fixed3",
    "free",
    "alphabet01",
    "alphabet02",
    "alphabet03",
    "alphabet12",
    "swap",
    "copy",
    "parity",
    "xorend",
    "delay_swap",
    "delay_copy",
    "ring1",
    "ring2",
)


def environment_interface_metrics(env: CoupledEnvironment) -> dict:
    """Explicit environment interface table size, kept separate from runtime.

    Encoding convention (counted only in this interface report): the
    transition table stores one record ``(b, q_next)`` per allowed coupled
    transition (2 bits for b + ceil_log2(|Q|) bits for q_next); the initial
    state table stores |Q0| q-state labels of ceil_log2(|Q|) bits.
    Full table over all ``(q, x)`` is reported, not just reachable entries.
    """
    q_bits = ceil_log2(len(env.q_states))
    transition_entries = sum(
        len(env.transitions[(x, q)])
        for q in env.q_states
        for x in range(1 << env.w)
        if (x, q) in env.transitions
    )
    transition_bits = transition_entries * (2 + q_bits)
    initial_entries = len(env.q0)
    initial_bits = initial_entries * q_bits
    return {
        "env_name": env.name,
        "env_states": len(env.q_states),
        "env_transition_entries": transition_entries,
        "env_transition_bits": transition_bits,
        "env_q_bits": q_bits,
        "env_initial_entries": initial_entries,
        "env_initial_bits": initial_bits,
        "env_interface_table_bits": transition_bits + initial_bits,
    }


def coupled_trajectories(
    env: CoupledEnvironment,
    horizon: int,
    initial_states: list[int] | tuple[int, ...] | None = None,
    max_trajectories: int = 1_000_000,
) -> list[dict]:
    """Enumerate all coupled trajectories from X0 x Q0 up to ``horizon``.

    Each returned trajectory is a dict with keys ``x0``, ``q0``, ``states``
    (tuple of region states x_0..x_horizon), ``qs`` (environment states),
    and ``boundaries`` (b_0..b_{horizon-1}).
    """
    if initial_states is None:
        initial_states = tuple(range(1 << env.w))
    trajectories: list[dict] = []
    for x0 in initial_states:
        for q0 in env.q0:
            stack = [(0, x0, q0, (x0,), (q0,), ())]
            while stack:
                t, x, q, xs, qs, bs = stack.pop()
                if t == horizon:
                    trajectories.append(
                        {
                            "x0": x0,
                            "q0": q0,
                            "states": xs,
                            "qs": qs,
                            "boundaries": bs,
                        }
                    )
                    if len(trajectories) > max_trajectories:
                        raise RuntimeError("trajectory enumeration exceeded cap")
                    continue
                for b, q_next in env.transitions[(x, q)]:
                    x_next = apply_block(env.rule, env.w, x, b)
                    stack.append(
                        (t + 1, x_next, q_next, xs + (x_next,), qs + (q_next,), bs + (b,))
                    )
    return trajectories


def reachable_coupled_layers(
    env: CoupledEnvironment,
    horizon: int,
    initial_states: list[int] | tuple[int, ...] | None = None,
) -> list[set[tuple[int, int]]]:
    """Reachable coupled state sets at layers 0..horizon."""
    if initial_states is None:
        initial_states = tuple(range(1 << env.w))
    layer = {(x, q) for x in initial_states for q in env.q0}
    layers = [layer]
    for _ in range(horizon):
        nxt: set[tuple[int, int]] = set()
        for x, q in layer:
            for b, q_next in env.transitions[(x, q)]:
                nxt.add((apply_block(env.rule, env.w, x, b), q_next))
        layers.append(nxt)
        layer = nxt
    return layers


def full_ring_step(ring_rules: list[int], x: int, n: int) -> int:
    """Modal-independent helper: one synchronous ring step for tests."""
    out = 0
    for i in range(n):
        left = (x >> ((i - 1) % n)) & 1
        center = (x >> i) & 1
        right = (x >> ((i + 1) % n)) & 1
        out |= rule_bit(ring_rules[i], left, center, right) << i
    return out


def ring_trajectory(
    rule: int, w: int, k: int, x0: int, q0: int, horizon: int,
    ext_rules: tuple[int, ...] | list[int] | None = None,
) -> tuple[list[int], list[int], list[int]]:
    """Verify ring embedding by evolving the full N=w+k ring directly.

    Returns (region states, exterior states, boundary symbols) with the same
    time indexing as ``coupled_trajectories``.  Used by tests to certify that
    ``make_ring_environment`` matches direct ring simulation.
    """
    n = w + k
    rules = [rule] * w + (list(ext_rules) if ext_rules is not None else [rule] * k)
    full = x0 | (q0 << w)
    region_states = []
    exterior_states = []
    boundaries = []
    for t in range(horizon + 1):
        x = full & ((1 << w) - 1)
        q = full >> w
        region_states.append(x)
        exterior_states.append(q)
        if t == horizon:
            break
        # Boundary pair seen by the block at time t.
        left_neighbor = (full >> (n - 1)) & 1
        right_neighbor = (full >> w) & 1
        boundaries.append(2 * left_neighbor + right_neighbor)
        full = full_ring_step(rules, full, n)
    return region_states, exterior_states, boundaries


def trajectories_match_ring(
    rule: int, w: int, k: int, horizon: int,
    ext_rules: tuple[int, ...] | list[int] | None = None,
    initial_states: list[int] | tuple[int, ...] | None = None,
) -> dict:
    """Exhaustive check that coupled ring environment equals direct ring sim."""
    env = make_ring_environment(rule, w, k, ext_rules=ext_rules, q0_mode="all")
    trajs = coupled_trajectories(env, horizon, initial_states=initial_states)
    checked = 0
    mismatches = []
    for tr in trajs:
        rx, rq, rb = ring_trajectory(
            rule, w, k, tr["x0"], tr["q0"], horizon, ext_rules=ext_rules
        )
        checked += 1
        if (
            list(tr["states"]) != rx
            or list(tr["qs"]) != rq
            or list(tr["boundaries"]) != rb
        ):
            mismatches.append(tr)
    return {
        "checked": checked,
        "mismatches": len(mismatches),
        "rule": rule,
        "w": w,
        "k": k,
        "horizon": horizon,
    }
