"""Core definitions for Round-4 lane 6: composition and feedback invariance.

All structures are finite deterministic Mealy transducers/environments from
``experiments.contextual_composition.machines`` (Round-3 lane 5).  This module
extends that model with:

* exact full-interface behavior equality and observation-projected equality;
* environment-restricted behavior equality for replacement validity;
* a unified causal/algebraic feedback controller with explicit fixed-point
  solution sets, well-definedness test, deterministic closure machine, and
  set-valued traces for ill-defined/non-unique cases;
* rectangularly trimmed induced environments for the cascade product bound;
* constrained table-bit accounting and small exhaustive replacement helpers.

Every check in this package is exact integer/boolean computation on finite
tables; no floating point or numerical rank is used.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from itertools import product
from typing import Any, Dict, FrozenSet, Iterable, List, Mapping, Optional, Sequence, Set, Tuple

from experiments.contextual_composition.machines import (
    Environment,
    Mealy,
    active_inputs,
    cascade_product,
    ceil_log2_int,
    context_reachable_states,
    coupled_trace,
    reachable_env_states,
)


# ---------------------------------------------------------------------------
# Exact behavior equality
# ---------------------------------------------------------------------------

def behavior_equal(m1: Mealy, m2: Mealy) -> bool:
    """Exact full-interface behavior equality from initial states.

    Deterministic total Mealy machines: BFS over paired reachable states checks
    output equality on every input.  Equal on all finite input words iff equal
    on all infinite streams (a distinguishing word is found within the finite
    pair-state graph if one exists).
    """
    return behavior_witness(m1, m2) is None


def behavior_witness(m1: Mealy, m2: Mealy) -> Optional[Tuple[Any, ...]]:
    """Shortest input word on which outputs differ, or None if behavior-equal."""
    if tuple(m1.inputs) != tuple(m2.inputs):
        raise ValueError("behavior equality requires the same input alphabet")
    if tuple(m1.outputs) != tuple(m2.outputs):
        raise ValueError("behavior equality requires the same output alphabet")
    start = (m1.initial, m2.initial)
    seen = {start}
    queue: deque = deque([(start, ())])
    while queue:
        (s1, s2), word = queue.popleft()
        for x in m1.inputs:
            y1 = m1.lam[(s1, x)]
            y2 = m2.lam[(s2, x)]
            if y1 != y2:
                return word + (x,)
            nxt = (m1.delta[(s1, x)], m2.delta[(s2, x)])
            if nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, word + (x,)))
    return None


def state_behavior_equal(m1: Mealy, s1: Any, m2: Mealy, s2: Any) -> bool:
    """Full-interface residual behavior equality from two designated states."""
    if tuple(m1.inputs) != tuple(m2.inputs) or tuple(m1.outputs) != tuple(m2.outputs):
        raise ValueError("residual equality requires the same alphabets")
    start = (s1, s2)
    seen = {start}
    queue: deque = deque([start])
    while queue:
        a, b = queue.popleft()
        for x in m1.inputs:
            if m1.lam[(a, x)] != m2.lam[(b, x)]:
                return False
            nxt = (m1.delta[(a, x)], m2.delta[(b, x)])
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return True


def observed_behavior_equal(
    m1: Mealy,
    m2: Mealy,
    observation: Mapping[Any, Any],
) -> bool:
    """Equality of output streams after applying an output observation map."""
    if tuple(m1.inputs) != tuple(m2.inputs) or tuple(m1.outputs) != tuple(m2.outputs):
        raise ValueError("observed equality requires the same interface")
    start = (m1.initial, m2.initial)
    seen = {start}
    queue: deque = deque([start])
    while queue:
        s1, s2 = queue.popleft()
        for x in m1.inputs:
            o1 = observation[m1.lam[(s1, x)]]
            o2 = observation[m2.lam[(s2, x)]]
            if o1 != o2:
                return False
            nxt = (m1.delta[(s1, x)], m2.delta[(s2, x)])
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return True


def mealy_output_trace(machine: Mealy, word: Sequence[Any]) -> Tuple[Any, ...]:
    """Output trace of a Mealy machine from its initial state on ``word``."""
    state = machine.initial
    out: List[Any] = []
    for x in word:
        out.append(machine.lam[(state, x)])
        state = machine.delta[(state, x)]
    return tuple(out)


def reachable_mealy_states(machine: Mealy) -> Tuple[Any, ...]:
    """States of a Mealy machine reachable from its initial state under inputs."""
    seen = {machine.initial}
    stack = [machine.initial]
    while stack:
        s = stack.pop()
        for x in machine.inputs:
            sn = machine.delta[(s, x)]
            if sn not in seen:
                seen.add(sn)
                stack.append(sn)
    return tuple(sorted(seen, key=repr))


def env_behavior_equal(r1: Mealy, r2: Mealy, env: Environment) -> bool:
    """Exact equality of external observation streams in environment ``env``.

    This is the replacement-validity criterion: for every initial environment
    state and every finite external input word, the external ``zeta`` traces
    from ``r1`` and ``r2`` coincide.  The two runs may occupy different
    environment states after raw outputs differ, so the BFS pairs
    ``(s1, s2, q1, q2)``.
    """
    return env_behavior_witness(r1, r2, env) is None


def env_behavior_witness(
    r1: Mealy, r2: Mealy, env: Environment
) -> Optional[Tuple[Any, ...]]:
    """Shortest external input word with different ``zeta`` observations."""
    if tuple(r1.inputs) != tuple(r2.inputs) or tuple(r1.outputs) != tuple(r2.outputs):
        raise ValueError("environment behavior equality requires the same interface")
    starts = [
        (r1.initial, r2.initial, q0, q0) for q0 in env.initial
    ]
    seen = set(starts)
    queue: deque = deque([(st, ()) for st in starts])
    while queue:
        (s1, s2, q1, q2), word = queue.popleft()
        for u in env.ext_inputs:
            x1 = env.omega[(q1, u)]
            x2 = env.omega[(q2, u)]
            y1 = r1.lam[(s1, x1)]
            y2 = r2.lam[(s2, x2)]
            z1 = env.zeta[(q1, u, y1)]
            z2 = env.zeta[(q2, u, y2)]
            if z1 != z2:
                return word + (u,)
            nxt = (
                r1.delta[(s1, x1)],
                r2.delta[(s2, x2)],
                env.eta[(q1, u, y1)],
                env.eta[(q2, u, y2)],
            )
            if nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, word + (u,)))
    return None


# ---------------------------------------------------------------------------
# Unified feedback controller: delayed feedback is the special case where g
# does not depend on the region output b.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class FeedbackController:
    """Feedback wrapper with possibly zero-delay output dependence.

    One step from controller state ``q`` under external input ``u``:

    1. the region emits ``b = lambda(s, a)``;
    2. the controller requires ``a = g(q, u, b)`` (algebraic if ``g`` depends
       on ``b``, strictly causal/delayed if it does not);
    3. the external observation is ``zeta(q, u, b)`` and the next controller
       state is ``eta(q, u, b)``.

    A solution at ``(s, q, u)`` is a pair ``(a, b)`` satisfying both equations.
    """

    states: Tuple[Any, ...]
    initial: Tuple[Any, ...]
    ext_inputs: Tuple[Any, ...]
    g: Mapping[Tuple[Any, Any, Any], Any]
    eta: Mapping[Tuple[Any, Any, Any], Any]
    zeta: Mapping[Tuple[Any, Any, Any], Any]

    def is_strictly_causal(self, outputs: Sequence[Any]) -> bool:
        """True iff ``g(q, u, b)`` is independent of ``b`` for all q, u, b."""
        for q in self.states:
            for u in self.ext_inputs:
                values = {self.g[(q, u, b)] for b in outputs}
                if len(values) > 1:
                    return False
        return True


def delayed_controller(env: Environment, outputs: Sequence[Any]) -> FeedbackController:
    """Convert a Round-3 causal environment into the unified controller."""
    g = {
        (q, u, b): env.omega[(q, u)]
        for q in env.states
        for u in env.ext_inputs
        for b in outputs
    }
    return FeedbackController(
        states=tuple(env.states),
        initial=tuple(env.initial),
        ext_inputs=tuple(env.ext_inputs),
        g=g,
        eta=dict(env.eta),
        zeta=dict(env.zeta),
    )


def solution_set(
    region: Mealy,
    controller: FeedbackController,
    s: Any,
    q: Any,
    u: Any,
) -> Tuple[Tuple[Any, Any], ...]:
    """All pairs ``(a, b)`` solving ``b = lambda(s, a)`` and ``a = g(q, u, b)``."""
    input_set = set(region.inputs)
    found: Set[Tuple[Any, Any]] = set()
    for b in region.outputs:
        if (q, u, b) not in controller.g:
            continue
        a = controller.g[(q, u, b)]
        if a in input_set and region.lam[(s, a)] == b:
            found.add((a, b))
    return tuple(sorted(found, key=repr))


def feedback_solution_counts(
    region: Mealy, controller: FeedbackController
) -> Dict[Tuple[Any, Any, Any], int]:
    """Map every ``(state, controller_state, external_input)`` to solution count."""
    return {
        (s, q, u): len(solution_set(region, controller, s, q, u))
        for s in region.states
        for q in controller.states
        for u in controller.ext_inputs
    }


def feedback_well_defined(region: Mealy, controller: FeedbackController) -> bool:
    """True iff every ``(s, q, u)`` has exactly one algebraic-loop solution."""
    return all(
        count == 1
        for count in feedback_solution_counts(region, controller).values()
    )


def closure_machine(
    region: Mealy,
    controller: FeedbackController,
    q0: Any,
) -> Mealy:
    """Deterministic closed-loop Mealy machine under unique-solution feedback.

    External interface is ``controller.ext_inputs -> Z`` where ``Z`` is the
    set of values attained by ``controller.zeta`` on region outputs.
    """
    if not feedback_well_defined(region, controller):
        raise ValueError("algebraic feedback is not uniquely defined on all states")
    z_values = {
        controller.zeta[(q, u, b)]
        for q in controller.states
        for u in controller.ext_inputs
        for b in region.outputs
    }
    states = tuple((s, q) for s in region.states for q in controller.states)
    delta: Dict[Tuple[Any, Any], Any] = {}
    lam: Dict[Tuple[Any, Any], Any] = {}
    for s, q in states:
        for u in controller.ext_inputs:
            sols = solution_set(region, controller, s, q, u)
            assert len(sols) == 1
            a, b = sols[0]
            delta[((s, q), u)] = (
                region.delta[(s, a)],
                controller.eta[(q, u, b)],
            )
            lam[((s, q), u)] = controller.zeta[(q, u, b)]
    return Mealy(
        states=states,
        inputs=tuple(controller.ext_inputs),
        outputs=tuple(sorted(z_values, key=repr)),
        delta=delta,
        lam=lam,
        initial=(region.initial, q0),
    )


def possible_trace_set(
    region: Mealy,
    controller: FeedbackController,
    s: Any,
    q: Any,
    u_word: Tuple[Any, ...],
    memo: Optional[Dict[Tuple[Any, Any, Tuple[Any, ...]], FrozenSet[Tuple[Any, ...]]]] = None,
) -> FrozenSet[Tuple[Any, ...]]:
    """Set of external ``zeta`` traces compatible with ``u_word``.

    For unique-solution feedback this is a singleton; for ill-defined feedback
    it can be empty; for non-unique feedback it can contain several traces.
    """
    if memo is None:
        memo = {}
    key = (s, q, tuple(u_word))
    if key in memo:
        return memo[key]
    if not u_word:
        result: FrozenSet[Tuple[Any, ...]] = frozenset({()})
    else:
        u = u_word[0]
        rest = tuple(u_word[1:])
        traces: Set[Tuple[Any, ...]] = set()
        for a, b in solution_set(region, controller, s, q, u):
            z = controller.zeta[(q, u, b)]
            s_next = region.delta[(s, a)]
            q_next = controller.eta[(q, u, b)]
            for tail in possible_trace_set(region, controller, s_next, q_next, rest, memo):
                traces.add((z,) + tail)
        result = frozenset(traces)
    memo[key] = result
    return result


def possible_trace_family(
    region: Mealy,
    controller: FeedbackController,
    q0: Any,
    max_depth: int,
) -> Dict[Tuple[Any, ...], FrozenSet[Tuple[Any, ...]]]:
    """Set-valued external behavior for all external words of length <= max_depth."""
    words: List[Tuple[Any, ...]] = [()]
    for length in range(1, max_depth + 1):
        words.extend(product(controller.ext_inputs, repeat=length))
    memo: Dict[Tuple[Any, Any, Tuple[Any, ...]], FrozenSet[Tuple[Any, ...]]] = {}
    return {
        word: possible_trace_set(region, controller, region.initial, q0, word, memo)
        for word in words
    }


# ---------------------------------------------------------------------------
# Replacement classes and exact minimal arbitrary cost on small witnesses
# ---------------------------------------------------------------------------

def enumerate_one_state_replacements(
    inputs: Sequence[Any], outputs: Sequence[Any]
) -> List[Mealy]:
    """All one-state Mealy machines with the given interface alphabets."""
    machines: List[Mealy] = []
    for vals in product(outputs, repeat=len(inputs)):
        lam = {(0, x): vals[i] for i, x in enumerate(inputs)}
        delta = {(0, x): 0 for x in inputs}
        machines.append(
            Mealy(
                states=(0,),
                inputs=tuple(inputs),
                outputs=tuple(outputs),
                delta=delta,
                lam=lam,
                initial=0,
            )
        )
    return machines


def valid_one_state_replacements(region: Mealy, env: Environment) -> List[Mealy]:
    """All one-state replacements whose environment-restricted behavior matches."""
    return [
        candidate
        for candidate in enumerate_one_state_replacements(region.inputs, region.outputs)
        if env_behavior_equal(region, candidate, env)
    ]


def coupled_reachable_replacement_states(region: Mealy, env: Environment) -> Tuple[Any, ...]:
    """Region states appearing in the coupled product from declared initial pairs."""
    starts = [(region.initial, q0) for q0 in env.initial]
    seen = set(starts)
    stack = list(starts)
    while stack:
        s, q = stack.pop()
        for u in env.ext_inputs:
            x = env.omega[(q, u)]
            y = region.lam[(s, x)]
            nxt = (region.delta[(s, x)], env.eta[(q, u, y)])
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return tuple(sorted({s for s, _ in seen}, key=repr))


def minimal_arbitrary_cost_small(region: Mealy, env: Environment) -> Optional[Tuple[int, int]]:
    """Exact arbitrary-replacement cost when region has at most two states.

    A one-state replacement is checked exhaustively; if none is valid and the
    region itself has at most two states, the minimum state count is 2 (the
    region itself is a valid two-state replacement).  Returns None outside the
    supported small domain.
    """
    if len(region.states) == 1:
        return (1, 0)
    if len(region.states) != 2:
        return None
    if valid_one_state_replacements(region, env):
        return (1, 0)
    return (2, 1)


# ---------------------------------------------------------------------------
# Rectangularly trimmed cascade induced environments
# ---------------------------------------------------------------------------

def rectangular_trimmed_cascade_envs(
    env: Environment, r1: Mealy, r2: Mealy
) -> Tuple[Environment, Environment]:
    """Trimmed induced contexts that still support the cascade product bound.

    Round-3 lane 5's full-sibling contexts use every sibling state
    (``Q_E x S_sibling``).  A naive trim to coupled-reachable ``(q, sibling)``
    pairs fails (see witnesses).  The rectangular trim below closes the
    sibling projections only under the transitions needed by the congruence:

    * ``E1`` states: ``Q_E x S2_rect`` where ``S2_rect`` starts from sibling
      states appearing in context-reachable composite states and is closed
      under ``delta2(s2, a)`` for all ``a in r1.outputs`` (because the
      experiment response checks every raw output ``a``);
    * ``E2`` states: ``Q_E x S1_rect`` where ``S1_rect`` starts from component-1
      projections of context-reachable composite states and is closed under
      ``delta1(s1, x)`` for composite active inputs ``x in X_comp``.

    Both induced environments expose the interface signals in ``zeta`` as in
    the full-sibling construction and take all their states as initial states.
    """
    if set(r1.outputs) != set(r2.inputs):
        raise ValueError("cascade interface mismatch")
    comp = cascade_product(r1, r2)
    qE = reachable_env_states(env, r2.outputs)
    x_comp = active_inputs(comp, env)
    s_comp = context_reachable_states(comp, env)
    if not s_comp or not qE:
        raise ValueError("empty reachable context")
    s1_init = {s1 for (s1, _s2) in s_comp}
    s2_init = {s2 for (_s1, s2) in s_comp}

    s1_set = set(s1_init)
    changed = True
    while changed:
        changed = False
        for s1 in list(s1_set):
            for x in x_comp:
                sn = r1.delta[(s1, x)]
                if sn not in s1_set:
                    s1_set.add(sn)
                    changed = True

    s2_set = set(s2_init)
    changed = True
    while changed:
        changed = False
        for s2 in list(s2_set):
            for a in r1.outputs:
                sn = r2.delta[(s2, a)]
                if sn not in s2_set:
                    s2_set.add(sn)
                    changed = True

    s1_rect = tuple(sorted(s1_set, key=repr))
    s2_rect = tuple(sorted(s2_set, key=repr))

    e1_states = tuple((q, s2) for q in qE for s2 in s2_rect)
    omega1: Dict[Tuple[Any, Any], Any] = {}
    eta1: Dict[Tuple[Any, Any, Any], Any] = {}
    zeta1: Dict[Tuple[Any, Any, Any], Any] = {}
    for q, s2 in e1_states:
        for u in env.ext_inputs:
            x = env.omega[(q, u)]
            omega1[((q, s2), u)] = x
            for a in r1.outputs:
                y2 = r2.lam[(s2, a)]
                z = env.zeta[(q, u, y2)]
                eta1[((q, s2), u, a)] = (
                    env.eta[(q, u, y2)],
                    r2.delta[(s2, a)],
                )
                zeta1[((q, s2), u, a)] = (a, y2, z)
    e1 = Environment(
        states=e1_states,
        initial=e1_states,
        ext_inputs=tuple(env.ext_inputs),
        omega=omega1,
        eta=eta1,
        zeta=zeta1,
    )

    e2_states = tuple((q, s1) for q in qE for s1 in s1_rect)
    omega2: Dict[Tuple[Any, Any], Any] = {}
    eta2: Dict[Tuple[Any, Any, Any], Any] = {}
    zeta2: Dict[Tuple[Any, Any, Any], Any] = {}
    for q, s1 in e2_states:
        for u in env.ext_inputs:
            x = env.omega[(q, u)]
            a = r1.lam[(s1, x)]
            omega2[((q, s1), u)] = a
            for y2 in r2.outputs:
                eta2[((q, s1), u, y2)] = (
                    env.eta[(q, u, y2)],
                    r1.delta[(s1, x)],
                )
                zeta2[((q, s1), u, y2)] = (y2, env.zeta[(q, u, y2)])
    e2 = Environment(
        states=e2_states,
        initial=e2_states,
        ext_inputs=tuple(env.ext_inputs),
        omega=omega2,
        eta=eta2,
        zeta=zeta2,
    )
    return e1, e2


# ---------------------------------------------------------------------------
# Table-bit accounting audit
# ---------------------------------------------------------------------------

def table_bit_accounting_consistent(
    machine: Mealy,
    c: int,
    active_input_count: int,
    external_interface_map_bits: int = 0,
    charge_state_register: bool = True,
) -> Dict[str, int]:
    """Declared table-bit accounting with explicit state-register convention.

    * Full table bits: ``|S| |X| (ceil_log2|S| + ceil_log2|Y|)``.
    * State register bits (optional): ``ceil_log2|S|`` for the full machine.
    * Quotient runtime bits: ``ceil_log2 c`` (register/current-state index)
      plus ``c |X_a| (ceil_log2 c + ceil_log2|Y|)`` transition/output table
      bits on active inputs only.
    * State encoder ``P: S -> [c]`` bits: ``|S| ceil_log2 c`` when ``c != |S|``;
      ``0`` for an identity replacement ``c == |S|``.
    * External interface map table bits are reported separately and optional.
    """
    nS = len(machine.states)
    nY = len(machine.outputs)
    logS = ceil_log2_int(nS)
    logY = ceil_log2_int(nY)
    logc = ceil_log2_int(c)
    full_table_bits = nS * len(machine.inputs) * (logS + logY)
    full_total_bits = full_table_bits + (logS if charge_state_register else 0)
    quotient_runtime_bits = (
        logc
        + c * active_input_count * logc
        + c * active_input_count * logY
    )
    encoder_bits = 0 if c == nS else nS * logc
    quotient_total_bits = (
        quotient_runtime_bits + encoder_bits + external_interface_map_bits
    )
    return {
        "states": nS,
        "classes": c,
        "active_input_count": active_input_count,
        "full_table_bits": full_table_bits,
        "full_total_bits": full_total_bits,
        "quotient_runtime_bits": quotient_runtime_bits,
        "state_encoder_interface_bits": encoder_bits,
        "external_interface_map_bits": external_interface_map_bits,
        "quotient_total_bits": quotient_total_bits,
    }
