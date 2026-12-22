"""Exact core bridges between the A, B and C model families.

Conventions
-----------
* Radius-one binary rule ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``.
* A block ``x`` of width ``w`` is an integer whose bit ``i`` is cell ``i``;
  boundary pair ``b = 2*L + R`` carries the left exterior cell ``L`` and right
  exterior cell ``R``.  This matches the Round-7B event interface convention.
* A periodic ring is a list/tuple of cells with indices modulo its length, or
  the packed integer with bit ``i`` = cell ``i``.
* Every computation is exact integer/Boolean/GF(2) arithmetic.  Bounded checks
  are certificates for the implemented finite instances, not asymptotic
  proofs; the general statements are proved in notes.md.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import permutations, product
from typing import Any, Iterable, Iterator, Sequence, Tuple


def ceil_log2(n: int) -> int:
    if n < 1:
        raise ValueError("ceil_log2 expects positive n")
    return 0 if n == 1 else (n - 1).bit_length()


def f_rule(rule: int, left: int, center: int, right: int) -> int:
    return (int(rule) >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def normalize_rules(rule_or_rules, width: int) -> Tuple[int, ...]:
    if isinstance(rule_or_rules, int):
        return (int(rule_or_rules),) * width
    rules = tuple(int(r) for r in rule_or_rules)
    if len(rules) != width:
        raise ValueError("rule tuple length must equal width")
    return rules


def block_step(rule_or_rules, width: int, x: int, boundary: int) -> int:
    """One synchronous update of a finite block under boundary pair b=2L+R."""
    if not 0 <= boundary <= 3:
        raise ValueError("boundary pair must be in 0..3")
    rules = normalize_rules(rule_or_rules, width)
    left_b = (boundary >> 1) & 1
    right_b = boundary & 1
    out = 0
    for i in range(width):
        left = left_b if i == 0 else ((x >> (i - 1)) & 1)
        center = (x >> i) & 1
        right = right_b if i == width - 1 else ((x >> (i + 1)) & 1)
        out |= f_rule(rules[i], left, center, right) << i
    return out


def endpoints_code(x: int, width: int) -> int:
    """Endpoint pair ``2*x_0 + x_{w-1}`` (cell 0 is bit 0)."""
    return ((x & 1) << 1) | ((x >> (width - 1)) & 1)


# ---------------------------------------------------------------------------
# List-based / packed ring dynamics
# ---------------------------------------------------------------------------

def ring_step_word(rule: int, word: Sequence[int]) -> Tuple[int, ...]:
    n = len(word)
    if n == 0:
        raise ValueError("empty ring")
    return tuple(
        f_rule(rule, word[(i - 1) % n], word[i], word[(i + 1) % n])
        for i in range(n)
    )


def ring_evolve_word(rule: int, word: Sequence[int], steps: int) -> Tuple[int, ...]:
    cur = tuple(int(v) for v in word)
    for _ in range(steps):
        cur = ring_step_word(rule, cur)
    return cur


def packed_to_word(g: int, n: int) -> Tuple[int, ...]:
    return tuple((int(g) >> i) & 1 for i in range(n))


def word_to_packed(word: Sequence[int]) -> int:
    out = 0
    for i, v in enumerate(word):
        out |= (int(v) & 1) << i
    return out


def packed_ring_step(rule_or_rules, n: int, g: int) -> int:
    rules = normalize_rules(rule_or_rules, n)
    out = 0
    for i in range(n):
        left = (g >> ((i - 1) % n)) & 1
        center = (g >> i) & 1
        right = (g >> ((i + 1) % n)) & 1
        out |= f_rule(rules[i], left, center, right) << i
    return out


def packed_ring_evolve(rule_or_rules, n: int, g: int, steps: int) -> int:
    cur = int(g)
    for _ in range(steps):
        cur = packed_ring_step(rule_or_rules, n, cur)
    return cur


def line_predict(rule: int, row: Sequence[int], i: int, t: int) -> int:
    """Exact zero-padded infinite-line prediction ``w_t[i]``."""
    if t < 0:
        raise ValueError("t >= 0")
    cur = [int(row[j]) if 0 <= j < len(row) else 0 for j in range(i - t, i + t + 1)]
    for _ in range(t):
        cur = [f_rule(rule, cur[j], cur[j + 1], cur[j + 2]) for j in range(len(cur) - 2)]
    return cur[0]


def ring_predict(rule: int, row: Sequence[int], i: int, t: int) -> int:
    """Exact periodic-ring prediction at cell ``i mod len(row)``."""
    return ring_evolve_word(rule, row, t)[i % len(row)]


# ---------------------------------------------------------------------------
# Bridge 1: CA block dynamics embeds in time-invariant interface processes
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CAInterface:
    rule: int
    width: int
    observation: str
    states: Tuple[int, ...]
    inputs: Tuple[int, ...]
    outputs: Tuple[int, ...]
    transition: dict[tuple[int, int], int]
    output: dict[tuple[int, int], int]
    initial: Tuple[int, ...]


def observation_value(x: int, width: int, observation: str) -> int:
    if observation == "endpoints":
        return endpoints_code(x, width)
    if observation == "cell0":
        return x & 1
    if observation == "cell_last":
        return (x >> (width - 1)) & 1
    if observation == "full":
        return x
    raise ValueError(f"unknown observation {observation!r}")


def ca_block_interface(rule: int, width: int, observation: str = "endpoints") -> CAInterface:
    """Construct the canonical CA block/interface transducer."""
    states = tuple(range(1 << width))
    inputs = (0, 1, 2, 3)
    outputs = tuple(sorted({observation_value(x, width, observation) for x in states}))
    transition = {(x, b): block_step(rule, width, x, b) for x in states for b in inputs}
    output = {(x, b): observation_value(x, width, observation) for x in states for b in inputs}
    return CAInterface(
        rule=int(rule),
        width=width,
        observation=observation,
        states=states,
        inputs=inputs,
        outputs=outputs,
        transition=transition,
        output=output,
        initial=states,
    )


def ca_interface_to_partial_events(rule: int, width: int, observation: str = "endpoints") -> dict[str, Any]:
    """Embed the CA block into the Round-7 partial interface event convention.

    Global/local events are pairs ``(boundary, observed_value)``; at state
    ``x`` exactly the events ``(b, obs(x))`` for ``b in {0,1,2,3}`` are
    enabled.  This is the open-loop-functional interface copy of the CA block.
    """
    iface = ca_block_interface(rule, width, observation)
    alphabet = tuple((b, o) for b in iface.inputs for o in iface.outputs)
    transition: dict[tuple[int, tuple[int, int]], int] = {}
    for x in iface.states:
        o = observation_value(x, width, observation)
        for b in iface.inputs:
            transition[(x, (b, o))] = iface.transition[(x, b)]
    return {
        "states": iface.states,
        "alphabet": alphabet,
        "transition": transition,
    }


def verify_ca_interface_embedding(rule: int, width: int, horizon: int, observation: str = "endpoints") -> dict[str, Any]:
    """Check isomorphism of CA block trajectories and interface trajectories.

    Enumerates every block state and every boundary word of length ``horizon``.
    """
    iface = ca_block_interface(rule, width, observation)
    state_checks = 0
    mismatches = 0
    if iface.states != tuple(range(1 << width)):
        mismatches += 1
    for x in iface.states:
        for b in iface.inputs:
            state_checks += 1
            if iface.transition[(x, b)] != block_step(rule, width, x, b):
                mismatches += 1
            if iface.output[(x, b)] != observation_value(x, width, observation):
                mismatches += 1
    trajectory_checks = 0
    iface_events = ca_interface_to_partial_events(rule, width, observation)
    for x0 in iface.states:
        for word in product(iface.inputs, repeat=horizon):
            x = x0
            ox = observation_value(x, width, observation)
            seen_obs = [ox]
            for b in word:
                x = block_step(rule, width, x, b)
                ox = observation_value(x, width, observation)
                seen_obs.append(ox)
            # Interface trajectory using only (boundary, observation) events.
            x_iface = x0
            obs_iface = [observation_value(x_iface, width, observation)]
            for b in word:
                o = observation_value(x_iface, width, observation)
                event = (b, o)
                key = (x_iface, event)
                trajectory_checks += 1
                if key not in iface_events["transition"]:
                    mismatches += 1
                    break
                x_iface = iface_events["transition"][key]
                obs_iface.append(observation_value(x_iface, width, observation))
            if tuple(obs_iface) != tuple(seen_obs):
                mismatches += 1
    return {
        "rule": rule,
        "width": width,
        "horizon": horizon,
        "observation": observation,
        "state_checks": state_checks,
        "trajectory_checks": trajectory_checks,
        "mismatches": mismatches,
    }


# ---------------------------------------------------------------------------
# Bridge 2: periodic ring CA = region/environment closed feedback bus
# ---------------------------------------------------------------------------

def ring_boundary_pair(q: int, m: int) -> int:
    if m < 1:
        raise ValueError("m >= 1")
    left = (q >> (m - 1)) & 1
    right = q & 1
    return (left << 1) | right


def ring_exterior_update(rule: int, width: int, m: int, e: int, q: int) -> int:
    """Update exterior cells w..w+m-1 using only endpoint event ``e`` and q."""
    if m < 1 or width < 2:
        raise ValueError("need width >= 2 and m >= 1")
    n = width + m
    x0 = (e >> 1) & 1
    xw1 = e & 1

    def bit_at(pos: int) -> int:
        if pos < width:
            if pos == 0:
                return x0
            if pos == width - 1:
                return xw1
            raise ValueError("endpoint event does not determine interior block cells")
        return (q >> (pos - width)) & 1

    out = 0
    for j in range(width, n):
        left = bit_at((j - 1) % n)
        center = (q >> (j - width)) & 1
        right = bit_at((j + 1) % n)
        out |= f_rule(rule, left, center, right) << (j - width)
    return out


def ring_event_round(rule: int, width: int, m: int, x: int, q: int) -> tuple[int, int, int, int]:
    """One feedback round: returns ``(x_next, q_next, b_emitted, e_emitted)``."""
    e = endpoints_code(x, width)
    b = ring_boundary_pair(q, m)
    x_next = block_step(rule, width, x, b)
    q_next = ring_exterior_update(rule, width, m, e, q)
    return x_next, q_next, b, e


def verify_ring_feedback_equivalence(rule: int, width: int, m: int, horizon: int) -> dict[str, Any]:
    """Check the exact state-trajectory isomorphism on all global ring states."""
    n = width + m
    checks = 0
    mismatches = 0
    for g0 in range(1 << n):
        x = g0 & ((1 << width) - 1)
        q = g0 >> width
        g = g0
        for _ in range(horizon):
            b_global = ((g >> (n - 1)) & 1) << 1 | ((g >> width) & 1)
            e_expected = endpoints_code(x, width)
            g_next = packed_ring_step(rule, n, g)
            x_next_expected = g_next & ((1 << width) - 1)
            q_next_expected = g_next >> width
            x_next, q_next, b_event, e_event = ring_event_round(rule, width, m, x, q)
            checks += 1
            if (
                b_event != b_global
                or e_event != e_expected
                or x_next != x_next_expected
                or q_next != q_next_expected
                or (x_next | (q_next << width)) != g_next
            ):
                mismatches += 1
            g = g_next
            x, q = x_next, q_next
    return {
        "rule": rule,
        "width": width,
        "exterior": m,
        "ring_size": n,
        "horizon": horizon,
        "initial_states": 1 << n,
        "checks": checks,
        "mismatches": mismatches,
    }


def ring_feedback_bus_processes(rule: int, width: int, m: int) -> dict[str, Any]:
    """Region and environment partial interface processes over bus events (b,e)."""
    bus = tuple((b, e) for b in range(4) for e in range(4))
    region_transition: dict[tuple[int, tuple[int, int]], int] = {}
    for x in range(1 << width):
        e = endpoints_code(x, width)
        for b in range(4):
            region_transition[(x, (b, e))] = block_step(rule, width, x, b)
    env_transition: dict[tuple[int, tuple[int, int]], int] = {}
    for q in range(1 << m):
        b = ring_boundary_pair(q, m)
        for e in range(4):
            env_transition[(q, (b, e))] = ring_exterior_update(rule, width, m, e, q)
    return {
        "bus": bus,
        "region_states": tuple(range(1 << width)),
        "environment_states": tuple(range(1 << m)),
        "region_transition": region_transition,
        "environment_transition": env_transition,
    }


def verify_ring_feedback_bus(rule: int, width: int, m: int, horizon: int) -> dict[str, Any]:
    """Check closed-bus semantics (synchronous projection + unique enabled event)."""
    data = ring_feedback_bus_processes(rule, width, m)
    bus = data["bus"]
    checks = 0
    mismatches = 0
    for x in data["region_states"]:
        for q in data["environment_states"]:
            enabled = []
            for event in bus:
                ok_region = (x, event) in data["region_transition"]
                ok_env = (q, event) in data["environment_transition"]
                if ok_region and ok_env:
                    enabled.append(event)
            checks += 1
            expected_e = endpoints_code(x, width)
            expected_b = ring_boundary_pair(q, m)
            if enabled != [(expected_b, expected_e)]:
                mismatches += 1
                continue
            b, e = enabled[0]
            x_next = data["region_transition"][(x, (b, e))]
            q_next = data["environment_transition"][(q, (b, e))]
            ex, eq, eb, ee = ring_event_round(rule, width, m, x, q)
            checks += 1
            if (b, e, x_next, q_next) != (eb, ee, ex, eq):
                mismatches += 1
    # Closed trace check from every global initial state.
    trace_checks = 0
    for g0 in range(1 << (width + m)):
        x = g0 & ((1 << width) - 1)
        q = g0 >> width
        g = g0
        for _ in range(horizon):
            # Unique enabled bus event at the current product state.
            enabled = []
            for event in bus:
                if (x, event) in data["region_transition"] and (q, event) in data["environment_transition"]:
                    enabled.append(event)
            if len(enabled) != 1:
                mismatches += 1
                break
            b, e = enabled[0]
            x = data["region_transition"][(x, (b, e))]
            q = data["environment_transition"][(q, (b, e))]
            g = packed_ring_step(rule, width + m, g)
            trace_checks += 1
            if x != (g & ((1 << width) - 1)) or q != (g >> width):
                mismatches += 1
    return {
        "rule": rule,
        "width": width,
        "exterior": m,
        "horizon": horizon,
        "checks": checks + trace_checks,
        "product_state_checks": checks,
        "trace_checks": trace_checks,
        "mismatches": mismatches,
    }


# ---------------------------------------------------------------------------
# Bridge 3: periodic repetition homomorphism
# ---------------------------------------------------------------------------

def rep_word(word: Sequence[int], k: int) -> Tuple[int, ...]:
    if k < 1:
        raise ValueError("k >= 1")
    return tuple(int(v) for v in word) * k


def verify_periodic_equivariance(
    rules: Iterable[int], ps: Sequence[int], k: int, max_t: int
) -> dict[str, Any]:
    """Check F_R(u^k) = F_R(u)^k and point predictions for all small rings."""
    checks = 0
    mismatches = 0
    rules_list = list(rules)
    for rule in rules_list:
        for p in ps:
            for u in product((0, 1), repeat=p):
                expanded = rep_word(u, k)
                for t in range(max_t + 1):
                    lhs = ring_evolve_word(rule, expanded, t)
                    rhs_u = ring_evolve_word(rule, u, t)
                    rhs = rep_word(rhs_u, k)
                    checks += 1
                    if lhs != rhs:
                        mismatches += 1
                    for j in range(k):
                        for r in range(p):
                            checks += 1
                            if lhs[j * p + r] != rhs_u[r]:
                                mismatches += 1
    return {
        "rules": len(rules_list),
        "periods": list(ps),
        "repeat": k,
        "max_t": max_t,
        "checks": checks,
        "mismatches": mismatches,
    }


# ---------------------------------------------------------------------------
# Bridge 4: window/line-ring equivalence, rule symmetries
# ---------------------------------------------------------------------------

def reflect_rule(rule: int) -> int:
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                val = f_rule(rule, h, c, l)
                out |= val << (4 * l + 2 * c + h)
    return out


def complement_rule(rule: int) -> int:
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                val = 1 - f_rule(rule, 1 - l, 1 - c, 1 - h)
                out |= val << (4 * l + 2 * c + h)
    return out


def verify_line_ring_and_symmetries(
    rules: Iterable[int], max_n: int, max_t: int
) -> dict[str, Any]:
    """Bounded exact check of window lemma, ring/line witnesses and symmetries."""
    rules_list = list(rules)
    predictions = 0
    nonwrap_checks = 0
    nonwrap_mismatches = 0
    symmetry_checks = 0
    symmetry_mismatches = 0
    boundary_witnesses: dict[str, dict[str, Any]] = {}

    for rule in rules_list:
        rr = reflect_rule(rule)
        rc = complement_rule(rule)
        for n in range(1, max_n + 1):
            for row in product((0, 1), repeat=n):
                rev_row = tuple(reversed(row))
                comp_row = tuple(1 - v for v in row)
                for t in range(max_t + 1):
                    for i in range(n):
                        rv = ring_predict(rule, row, i, t)
                        lv = line_predict(rule, row, i, t)
                        predictions += 2
                        if i - t >= 0 and i + t < n:
                            nonwrap_checks += 1
                            if rv != lv:
                                nonwrap_mismatches += 1
                        # Reflection and complement instance isomorphisms.
                        symmetry_checks += 2
                        if ring_predict(rr, rev_row, n - 1 - i, t) != rv:
                            symmetry_mismatches += 1
                        if ring_predict(rc, comp_row, i, t) != 1 - rv:
                            symmetry_mismatches += 1

    # Exact boundary witnesses (line vs ring differ).
    w170 = (1, 0, 0)
    w90 = (1, 0)
    boundary_witnesses["rule170_N3_T1_i2"] = {
        "rule": 170,
        "row": list(w170),
        "N": 3,
        "T": 1,
        "i": 2,
        "ring": ring_predict(170, w170, 2, 1),
        "line": line_predict(170, w170, 2, 1),
    }
    boundary_witnesses["rule90_N2_T1_i1"] = {
        "rule": 90,
        "row": list(w90),
        "N": 2,
        "T": 1,
        "i": 1,
        "ring": ring_predict(90, w90, 1, 1),
        "line": line_predict(90, w90, 1, 1),
    }
    return {
        "rules": len(rules_list),
        "max_n": max_n,
        "max_t": max_t,
        "predictions": predictions,
        "nonwrap_checks": nonwrap_checks,
        "nonwrap_mismatches": nonwrap_mismatches,
        "symmetry_checks": symmetry_checks,
        "symmetry_mismatches": symmetry_mismatches,
        "boundary_witnesses": boundary_witnesses,
    }


def verify_outside_cone_flips(rules: Iterable[int], n: int, t: int) -> dict[str, Any]:
    """Flip cells outside a non-wrapping cone and verify prediction invariance."""
    if 2 * t + 1 > n:
        raise ValueError("need n >= 2*t+1")
    checks = 0
    mismatches = 0
    i = n // 2
    cone = set(range(i - t, i + t + 1))
    rules_list = list(rules)
    for rule in rules_list:
        for row in product((0, 1), repeat=n):
            base = ring_predict(rule, row, i, t)
            for j in range(n):
                if j in cone:
                    continue
                flipped = list(row)
                flipped[j] ^= 1
                checks += 1
                if ring_predict(rule, flipped, i, t) != base:
                    mismatches += 1
    return {
        "n": n,
        "t": t,
        "target": i,
        "rules": len(rules_list),
        "checks": checks,
        "mismatches": mismatches,
    }


# ---------------------------------------------------------------------------
# Bridge 5: explicit -> SLP reduction and SLP point-query cost
# ---------------------------------------------------------------------------

class MiniSLPBuilder:
    """Small topological binary-concatenation SLP with hash-consing."""

    def __init__(self) -> None:
        self.nodes: list[tuple[Any, ...]] = []
        self._intern: dict[tuple[Any, ...], int] = {}
        self.root: int = -1

    def _add(self, node: tuple[Any, ...]) -> int:
        if node in self._intern:
            return self._intern[node]
        idx = len(self.nodes)
        self.nodes.append(node)
        self._intern[node] = idx
        return idx

    def bit(self, value: int) -> int:
        return self._add(("bit", int(value) & 1))

    def cat(self, left: int, right: int) -> int:
        if not (0 <= left < len(self.nodes) and 0 <= right < len(self.nodes)):
            raise ValueError("bad child ids")
        return self._add(("cat", int(left), int(right)))

    def from_word(self, word: Sequence[int]) -> int:
        if not word:
            raise ValueError("empty word")

        def build(lo: int, hi: int) -> int:
            if hi - lo == 1:
                return self.bit(word[lo])
            mid = (lo + hi) // 2
            return self.cat(build(lo, mid), build(mid, hi))

        self.root = build(0, len(word))
        return self.root


@dataclass(frozen=True)
class MiniSLP:
    nodes: Tuple[Tuple[Any, ...], ...]
    root: int

    @property
    def size(self) -> int:
        return len(self.nodes)

    def lengths(self) -> list[int]:
        """Topological length pass (DAG-safe, no exponential re-traversal)."""
        vals = [0] * len(self.nodes)
        for i, node in enumerate(self.nodes):
            if node[0] == "bit":
                vals[i] = 1
            else:
                vals[i] = vals[node[1]] + vals[node[2]]
        return vals

    def length(self) -> int:
        return self.lengths()[self.root]

    def depth(self) -> int:
        vals = [0] * len(self.nodes)
        for i, node in enumerate(self.nodes):
            if node[0] == "bit":
                vals[i] = 1
            else:
                vals[i] = 1 + max(vals[node[1]], vals[node[2]])
        return vals[self.root]

    def expand(self) -> Tuple[int, ...]:
        def rec(u: int) -> Tuple[int, ...]:
            node = self.nodes[u]
            if node[0] == "bit":
                return (node[1],)
            return rec(node[1]) + rec(node[2])

        return rec(self.root)

    def query(self, pos: int) -> tuple[int, int]:
        lengths = self.lengths()
        if not 0 <= pos < lengths[self.root]:
            raise IndexError(pos)
        u = self.root
        visits = 0
        while True:
            visits += 1
            node = self.nodes[u]
            if node[0] == "bit":
                return node[1], visits
            left, right = node[1], node[2]
            left_len = lengths[left]
            if pos < left_len:
                u = left
            else:
                pos -= left_len
                u = right


def slp_from_word(word: Sequence[int]) -> MiniSLP:
    builder = MiniSLPBuilder()
    root = builder.from_word(word)
    return MiniSLP(tuple(builder.nodes), root)


def slp_predict_ring(rule: int, slp: MiniSLP, i: int, t: int) -> tuple[int, int, int]:
    """Predict ring cell using point queries for every initial cell."""
    n = slp.length()
    if n != len(slp.expand()):
        raise AssertionError("SLP length mismatch")
    values = []
    visits = 0
    for pos in range(n):
        v, cnt = slp.query(pos)
        values.append(v)
        visits += cnt
    val = ring_evolve_word(rule, values, t)[i % n]
    return val, visits, n


def verify_explicit_to_slp_reduction(
    rules: Iterable[int], max_n: int, max_t: int
) -> dict[str, Any]:
    """Check prediction preservation and declared SLP size/depth bounds."""
    rules_list = list(rules)
    checks = 0
    mismatches = 0
    max_nodes_bound_violations = 0
    max_depth_bound_violations = 0
    query_bound_violations = 0
    max_nodes = 0
    max_depth = 0
    max_visits = 0
    for n in range(1, max_n + 1):
        for word in product((0, 1), repeat=n):
            slp = slp_from_word(word)
            if slp.expand() != tuple(word):
                mismatches += 1
            nodes = slp.size
            depth = slp.depth()
            max_nodes = max(max_nodes, nodes)
            max_depth = max(max_depth, depth)
            if nodes > 2 * n - 1:
                max_nodes_bound_violations += 1
            if depth > ceil_log2(n) + 1:
                max_depth_bound_violations += 1
            for pos in range(n):
                _, visits = slp.query(pos)
                max_visits = max(max_visits, visits)
                if visits > depth:
                    query_bound_violations += 1
            for rule in rules_list:
                for t in range(max_t + 1):
                    for i in range(n):
                        pred_slp, _, _ = slp_predict_ring(rule, slp, i, t)
                        pred_explicit = ring_predict(rule, word, i, t)
                        checks += 1
                        if pred_slp != pred_explicit:
                            mismatches += 1
    return {
        "rules": len(rules_list),
        "max_n": max_n,
        "max_t": max_t,
        "checks": checks,
        "mismatches": mismatches,
        "max_nodes_observed": max_nodes,
        "max_depth_observed": max_depth,
        "max_query_visits_observed": max_visits,
        "nodes_bound_violations": max_nodes_bound_violations,
        "depth_bound_violations": max_depth_bound_violations,
        "query_bound_violations": query_bound_violations,
    }


# ---------------------------------------------------------------------------
# Bridge 6: q-ary -> binary block-gadget constraints
# ---------------------------------------------------------------------------

def all_injective_encodings(q: int, b: int) -> Iterator[Tuple[Tuple[int, ...], ...]]:
    """All ordered injective codes e(0),...,e(q-1) in {0,1}^b (as ints)."""
    for code in permutations(range(1 << b), q):
        yield tuple(tuple((v >> j) & 1 for j in range(b)) for v in code)


def binary_block_next(rule_bin: int, b: int, left_bit: int, center_bits: Tuple[int, ...], right_bit: int) -> Tuple[int, ...]:
    """Next bits of one block under a binary radius-one rule with boundary bits."""
    x = 0
    for j, v in enumerate(center_bits):
        x |= (int(v) & 1) << j
    y = block_step(rule_bin, b, x, (int(left_bit) << 1) | int(right_bit))
    return tuple((y >> j) & 1 for j in range(b))


def block_simulation_holds_one_step(
    rule_bin: int,
    q_rule,
    encoding: Sequence[Sequence[int]],
    q: int,
    b: int,
) -> bool:
    """Check E(f(l,c,h)) = F_bin(E(c); last e(l), first e(h)) for all triples."""
    for l in range(q):
        for c in range(q):
            for h in range(q):
                target = encoding[q_rule(l, c, h)]
                got = binary_block_next(
                    rule_bin,
                    b,
                    encoding[l][-1],
                    tuple(encoding[c]),
                    encoding[h][0],
                )
                if tuple(got) != tuple(target):
                    return False
    return True


def find_one_step_block_simulators(q_rule, q: int, b: int) -> dict[str, Any]:
    """Exhaustively search ECA rules g and injective encodings for a 1-step simulator."""
    valid: list[dict[str, Any]] = []
    enc_count = 0
    triple_checks = 0
    for encoding in all_injective_encodings(q, b):
        enc_count += 1
        for g in range(256):
            triple_checks += q ** 3
            if block_simulation_holds_one_step(g, q_rule, encoding, q, b):
                valid.append({"binary_rule": g, "encoding": [list(e) for e in encoding]})
    return {
        "q": q,
        "block_width": b,
        "encodings_checked": enc_count,
        "triple_evaluations": triple_checks,
        "simulator_count": len(valid),
        "distinct_binary_rules": sorted({rec["binary_rule"] for rec in valid}),
        "examples": valid[:4],
    }


def time_dilation_window_table() -> dict[str, Any]:
    """Necessary bandwidth condition for a block simulation with time dilation s.

    After s binary radius-one steps, a target block sees at most min(b,s) bits
    of each neighbouring block.  If the q-ary rule is injective in one
    neighbour for fixed other two symbols, distinguishing all q neighbour
    symbols requires 2**min(b,s) >= q.
    """
    rows = []
    for q, b, s in [(2, 1, 1), (3, 2, 1), (3, 2, 2), (4, 2, 1), (4, 2, 2), (5, 3, 1), (5, 3, 2), (5, 3, 3)]:
        bits = min(b, s)
        rows.append(
            {
                "q": q,
                "block_width": b,
                "time_dilation": s,
                "neighbour_bits_visible": bits,
                "max_distinguishable": 1 << bits,
                "necessary_condition_holds": (1 << bits) >= q,
            }
        )
    return {"rows": rows}
