"""Finite deterministic Mealy regions and finite-state feedback environments.

Model summary (all sets finite, all maps deterministic):

- A region R is a Mealy machine (S, X, Y, delta, lambda, s0):
  delta: S x X -> S and lambda: S x X -> Y.
- An environment E is (Q, Q0, U, omega, eta, zeta):
  omega: Q x U -> X      (input fed to R at the current step),
  eta:   Q x U x Y -> Q  (next environment state, may depend on R's output y),
  zeta:  Q x U x Y -> Z  (external observable written to the observer).
  One-step delay convention: y_t = lambda(s_t, omega(q_t, u_t)),
  q_{t+1} = eta(q_t, u_t, y_t).
  E is open-loop iff eta(q,u,y) does not depend on y (there exists eta0(q,u)).
- Reachable environment states Q_E are the closure of Q0 under eta(q,u,y) for
  all u in U and y in Y.  (A state in Q_E need not co-occur with every region
  state; the contextual congruence below quantifies over all q in Q_E and is
  therefore a conservative "all environment states" congruence.)
- E-congruence on region states: an equivalence ~ such that for every
  s ~ s', every q in Q_E and every u in U, writing x = omega(q,u):
      zeta(q,u,lambda(s,x)) = zeta(q,u,lambda(s',x)),
      eta(q,u,lambda(s,x))  = eta(q,u,lambda(s',x)),
      delta(s,x) ~ delta(s',x).
  The coarsest E-congruence ~_E exists (intersection of congruences) and is
  computed by partition refinement.  C_states(R|E) is the number of classes on
  the context-reachable states; C_bits(R|E) = ceil(log2 C_states).

The congruence condition only uses the one-step experiment response set
{(x, y -> (zeta(q,u,y), eta(q,u,y))) : q in Q_E, u in U}.  Consequently ~_E
depends on E only through its experiment profile: the active input set X_E
and, for each x, the join of the response partitions on Y.  This yields the
monotonicity theorem (profile refinement) and the profile-invariance theorem
(two environments with the same profile give the same C on every region).
The explicit eta component is a conservative exactness condition: the quotient
must reproduce the environment's next-state routing as well as its external
observation, not only the closed-loop z trace.  With raw eta equality the
quotient trace-preservation proof is immediate; weaker trace-equivalence
notions can have smaller costs and are discussed in notes.md.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil, log2
from typing import Any, Dict, Iterable, List, Mapping, Sequence, Set, Tuple


def ceil_log2_int(n: int) -> int:
    """ceil(log2(n)) as an integer; 0 for n == 1."""
    if n < 1:
        raise ValueError("n must be positive")
    return 0 if n == 1 else int(ceil(log2(n)))


@dataclass(frozen=True)
class Mealy:
    states: Tuple[Any, ...]
    inputs: Tuple[Any, ...]
    outputs: Tuple[Any, ...]
    delta: Mapping[Tuple[Any, Any], Any]
    lam: Mapping[Tuple[Any, Any], Any]
    initial: Any

    def step(self, s: Any, x: Any) -> Tuple[Any, Any]:
        return self.delta[(s, x)], self.lam[(s, x)]


@dataclass(frozen=True)
class Environment:
    states: Tuple[Any, ...]
    initial: Tuple[Any, ...]
    ext_inputs: Tuple[Any, ...]
    omega: Mapping[Tuple[Any, Any], Any]
    eta: Mapping[Tuple[Any, Any, Any], Any]
    zeta: Mapping[Tuple[Any, Any, Any], Any]

    def is_open_loop(self, outputs: Sequence[Any]) -> bool:
        """True iff eta ignores y (omega has no y argument by convention)."""
        for q in self.states:
            for u in self.ext_inputs:
                vals = {self.eta[(q, u, y)] for y in outputs}
                if len(vals) > 1:
                    return False
        return True


def reachable_env_states(env: Environment, outputs: Sequence[Any]) -> Tuple[Any, ...]:
    """Closure of initial states under eta(q,u,y) for all u, y."""
    seen = set(env.initial)
    stack = list(env.initial)
    while stack:
        q = stack.pop()
        for u in env.ext_inputs:
            for y in outputs:
                qn = env.eta[(q, u, y)]
                if qn not in seen:
                    seen.add(qn)
                    stack.append(qn)
    return tuple(sorted(seen, key=repr))


def active_inputs(machine: Mealy, env: Environment) -> Tuple[Any, ...]:
    qE = reachable_env_states(env, machine.outputs)
    xs = {env.omega[(q, u)] for q in qE for u in env.ext_inputs}
    return tuple(sorted(xs, key=repr))


def context_reachable_states(machine: Mealy, env: Environment) -> Tuple[Any, ...]:
    """States of R reachable from initial under inputs E can emit."""
    xs = active_inputs(machine, env)
    seen = {machine.initial}
    stack = [machine.initial]
    while stack:
        s = stack.pop()
        for x in xs:
            sn = machine.delta[(s, x)]
            if sn not in seen:
                seen.add(sn)
                stack.append(sn)
    return tuple(sorted(seen, key=repr))


def _canonical_partition(keys: Sequence[Any]) -> Tuple[int, ...]:
    """Normalize an assignment to first-occurrence block ids."""
    mapping: Dict[Any, int] = {}
    out: List[int] = []
    for k in keys:
        if k not in mapping:
            mapping[k] = len(mapping)
        out.append(mapping[k])
    return tuple(out)


def observation_partition(
    env: Environment, q: Any, u: Any, outputs: Sequence[Any]
) -> Tuple[int, ...]:
    """Canonical partition of Y induced by y -> (zeta(q,u,y), eta(q,u,y)).

    The next environment state is part of the experiment response: a quotient
    that changes the raw output y must not silently route a feedback
    environment into a different state (both would otherwise have to be
    proved equivalent in the product).
    """
    return _canonical_partition(
        [(env.zeta[(q, u, y)], env.eta[(q, u, y)]) for y in outputs]
    )


def partition_refines(
    fine: Tuple[int, ...], coarse: Tuple[int, ...]
) -> bool:
    """True iff every block of `fine` is contained in a block of `coarse`."""
    if len(fine) != len(coarse):
        raise ValueError("partition size mismatch")
    for i in range(len(fine)):
        for j in range(len(fine)):
            if fine[i] == fine[j] and coarse[i] != coarse[j]:
                return False
    return True


def join_partitions(
    parts: Iterable[Tuple[int, ...]], n: int
) -> Tuple[int, ...]:
    """Join (common refinement) of partitions of an n-element ordered set."""
    rows = [tuple(p) for p in parts]
    if not rows:
        return tuple(0 for _ in range(n))
    keys = [tuple(p[i] for p in rows) for i in range(n)]
    return _canonical_partition(keys)


def experiment_profile(
    machine: Mealy, env: Environment
) -> Tuple[Tuple[Any, Tuple[int, ...]], ...]:
    """Canonical profile: per active input, joined observation partition on Y."""
    qE = reachable_env_states(env, machine.outputs)
    ys = tuple(machine.outputs)
    per_x: Dict[Any, List[Tuple[int, ...]]] = {}
    for q in qE:
        for u in env.ext_inputs:
            x = env.omega[(q, u)]
            per_x.setdefault(x, []).append(
                observation_partition(env, q, u, ys)
            )
    profile = []
    for x in sorted(per_x, key=repr):
        profile.append((x, join_partitions(per_x[x], len(ys))))
    return tuple(profile)


def profile_refines(
    fine: Sequence[Tuple[Any, Tuple[int, ...]]],
    coarse: Sequence[Tuple[Any, Tuple[int, ...]]],
) -> bool:
    """True iff profile `fine` exposes at least every experiment of `coarse`.

    Requires every input active in `coarse` to be active in `fine`, and the
    observation partition for that input in `fine` to refine the one in
    `coarse`.  Extra active inputs in `fine` are allowed.
    """
    cmap = {x: p for x, p in coarse}
    fmap = {x: p for x, p in fine}
    for x, cpart in cmap.items():
        if x not in fmap:
            return False
        if not partition_refines(fmap[x], cpart):
            return False
    return True


@dataclass(frozen=True)
class ContextQuotient:
    blocks: Tuple[Tuple[Any, ...], ...]          # each block is a sorted state tuple
    block_of: Mapping[Any, int]
    states: Tuple[Any, ...]                      # context-reachable region states
    env_states: Tuple[Any, ...]                  # Q_E
    active_inputs: Tuple[Any, ...]
    profile: Tuple[Tuple[Any, Tuple[int, ...]], ...]
    c_states: int
    c_bits: int


def coarsest_congruence(machine: Mealy, env: Environment) -> ContextQuotient:
    """Partition refinement for the coarsest E-congruence on context-reachable states."""
    qE = reachable_env_states(env, machine.outputs)
    xs = active_inputs(machine, env)
    states = context_reachable_states(machine, env)
    ordered = tuple(states)  # already sorted by repr
    q_ordered = tuple(qE)
    u_ordered = tuple(sorted(env.ext_inputs, key=repr))

    block = {s: 0 for s in ordered}
    while True:
        sigs: Dict[Any, Tuple[Any, ...]] = {}
        for s in ordered:
            sig = []
            for q in q_ordered:
                for u in u_ordered:
                    x = env.omega[(q, u)]
                    y = machine.lam[(s, x)]
                    z = env.zeta[(q, u, y)]
                    qn = env.eta[(q, u, y)]
                    sn = machine.delta[(s, x)]
                    sig.append((repr(z), repr(qn), block[sn]))
            sigs[s] = tuple(sig)
        uniq = sorted({sigs[s] for s in ordered}, key=repr)
        new_block = {s: uniq.index(sigs[s]) for s in ordered}
        if all(new_block[s] == new_block[ordered[0]] for s in ordered) or _same_partition(block, new_block, ordered):
            block = new_block
            break
        block = new_block

    nclasses = len(set(block.values()))
    groups: Dict[int, List[Any]] = {}
    for s in ordered:
        groups.setdefault(block[s], []).append(s)
    blocks = tuple(tuple(groups[i]) for i in sorted(groups))
    return ContextQuotient(
        blocks=blocks,
        block_of=block,
        states=ordered,
        env_states=qE,
        active_inputs=xs,
        profile=experiment_profile(machine, env),
        c_states=nclasses,
        c_bits=ceil_log2_int(nclasses),
    )


def _same_partition(a: Mapping[Any, int], b: Mapping[Any, int], keys: Sequence[Any]) -> bool:
    # compare equality relations
    for i in keys:
        for j in keys:
            if (a[i] == a[j]) != (b[i] == b[j]):
                return False
    return True


def contextual_cost(machine: Mealy, env: Environment) -> Tuple[int, int]:
    q = coarsest_congruence(machine, env)
    return q.c_states, q.c_bits


def quotient_machine(machine: Mealy, env: Environment, cq: ContextQuotient | None = None) -> Mealy:
    """Construct an explicit Mealy quotient valid on active inputs.

    On active inputs x, congruence guarantees that every member of a class has
    the same successor class and produces the same observation zeta(q,u,.)
    for every experiment (q,u) with omega(q,u)=x.  The representative's raw
    output is used as lambda'(class,x); inactive inputs are copied from the
    first representative and never queried by E.
    """
    if cq is None:
        cq = coarsest_congruence(machine, env)
    active = set(cq.active_inputs)
    qE = cq.env_states
    states = tuple(range(cq.c_states))
    delta: Dict[Tuple[int, Any], int] = {}
    lam: Dict[Tuple[int, Any], Any] = {}
    for cls, members in enumerate(cq.blocks):
        rep = members[0]
        for x in machine.inputs:
            sn = machine.delta[(rep, x)]
            delta[(cls, x)] = cq.block_of[sn] if sn in cq.block_of else 0
            lam[(cls, x)] = machine.lam[(rep, x)]
            if x in active:
                for other in members:
                    so = machine.delta[(other, x)]
                    assert cq.block_of[so] == delta[(cls, x)], "delta not congruent"
                    for q in qE:
                        for u in env.ext_inputs:
                            if env.omega[(q, u)] != x:
                                continue
                            y_rep = machine.lam[(rep, x)]
                            y_other = machine.lam[(other, x)]
                            assert (
                                env.zeta[(q, u, y_other)]
                                == env.zeta[(q, u, y_rep)]
                            ), "observable output not congruent"
                            assert (
                                env.eta[(q, u, y_other)]
                                == env.eta[(q, u, y_rep)]
                            ), "environment update not congruent"
    return Mealy(
        states=states,
        inputs=tuple(machine.inputs),
        outputs=tuple(machine.outputs),
        delta=delta,
        lam=lam,
        initial=cq.block_of[machine.initial],
    )


def coupled_trace(
    machine: Mealy,
    env: Environment,
    state: Any,
    env_state: Any,
    u_word: Sequence[Any],
) -> Tuple[Any, ...]:
    s, q = state, env_state
    out: List[Any] = []
    for u in u_word:
        x = env.omega[(q, u)]
        y = machine.lam[(s, x)]
        out.append(env.zeta[(q, u, y)])
        s = machine.delta[(s, x)]
        q = env.eta[(q, u, y)]
    return tuple(out)


def all_u_words(alphabet: Sequence[Any], length: int) -> List[Tuple[Any, ...]]:
    if length == 0:
        return [()]
    words: List[Tuple[Any, ...]] = [()]
    for _ in range(length):
        words = [w + (u,) for w in words for u in alphabet]
    return words


def traces_match_up_to(
    m1: Mealy,
    s1: Any,
    m2: Mealy,
    s2: Any,
    env: Environment,
    max_len: int,
) -> bool:
    """Check all initial environment states and external words up to max_len."""
    for q0 in env.initial:
        for length in range(max_len + 1):
            for w in all_u_words(env.ext_inputs, length):
                if coupled_trace(m1, env, s1, q0, w) != coupled_trace(m2, env, s2, q0, w):
                    return False
    return True


def quotient_traces_match(machine: Mealy, env: Environment, max_len: int = 4) -> bool:
    cq = coarsest_congruence(machine, env)
    qm = quotient_machine(machine, env, cq)
    return traces_match_up_to(machine, machine.initial, qm, qm.initial, env, max_len)


def minimal_ordinary_mealy(machine: Mealy) -> int:
    """Ordinary Mealy minimization over states reachable from initial."""
    seen = {machine.initial}
    stack = [machine.initial]
    while stack:
        s = stack.pop()
        for x in machine.inputs:
            sn = machine.delta[(s, x)]
            if sn not in seen:
                seen.add(sn)
                stack.append(sn)
    states = tuple(sorted(seen, key=repr))
    block = {s: 0 for s in states}
    while True:
        sigs = {s: tuple((repr(machine.lam[(s, x)]), block[machine.delta[(s, x)]]) for x in machine.inputs) for s in states}
        uniq = sorted(set(sigs.values()), key=repr)
        new = {s: uniq.index(sigs[s]) for s in states}
        if _same_partition(block, new, states):
            return len(set(new.values()))
        block = new


# ---------------------------------------------------------------------------
# Composition constructions
# ---------------------------------------------------------------------------

def parallel_product(r1: Mealy, r2: Mealy) -> Mealy:
    """Synchronous product with input pair (x1,x2) and output pair (y1,y2)."""
    states = tuple((s1, s2) for s1 in r1.states for s2 in r2.states)
    inputs = tuple((x1, x2) for x1 in r1.inputs for x2 in r2.inputs)
    outputs = tuple((y1, y2) for y1 in r1.outputs for y2 in r2.outputs)
    delta = {}
    lam = {}
    for s1, s2 in states:
        for x1, x2 in inputs:
            delta[((s1, s2), (x1, x2))] = (
                r1.delta[(s1, x1)], r2.delta[(s2, x2)]
            )
            lam[((s1, s2), (x1, x2))] = (
                r1.lam[(s1, x1)], r2.lam[(s2, x2)]
            )
    return Mealy(
        states=states,
        inputs=inputs,
        outputs=outputs,
        delta=delta,
        lam=lam,
        initial=(r1.initial, r2.initial),
    )


def product_environment_typed(
    e1: Environment,
    e2: Environment,
    outputs1: Sequence[Any],
    outputs2: Sequence[Any],
) -> Environment:
    states = tuple((q1, q2) for q1 in e1.states for q2 in e2.states)
    initial = tuple((q1, q2) for q1 in e1.initial for q2 in e2.initial)
    ext_inputs = tuple((u1, u2) for u1 in e1.ext_inputs for u2 in e2.ext_inputs)
    omega = {}
    eta = {}
    zeta = {}
    for q1, q2 in states:
        for u1, u2 in ext_inputs:
            omega[((q1, q2), (u1, u2))] = (
                e1.omega[(q1, u1)], e2.omega[(q2, u2)]
            )
            for y1 in outputs1:
                for y2 in outputs2:
                    eta[((q1, q2), (u1, u2), (y1, y2))] = (
                        e1.eta[(q1, u1, y1)], e2.eta[(q2, u2, y2)]
                    )
                    zeta[((q1, q2), (u1, u2), (y1, y2))] = (
                        e1.zeta[(q1, u1, y1)], e2.zeta[(q2, u2, y2)]
                    )
    return Environment(
        states=states,
        initial=initial,
        ext_inputs=ext_inputs,
        omega=omega,
        eta=eta,
        zeta=zeta,
    )


def cascade_product(r1: Mealy, r2: Mealy) -> Mealy:
    """Serial cascade R1 -> R2: R1: X->A, R2: A->Y, composite X->Y."""
    if set(r1.outputs) != set(r2.inputs):
        raise ValueError("cascade requires R1.outputs == R2.inputs")
    states = tuple((s1, s2) for s1 in r1.states for s2 in r2.states)
    delta = {}
    lam = {}
    for s1, s2 in states:
        for x in r1.inputs:
            a = r1.lam[(s1, x)]
            delta[((s1, s2), x)] = (
                r1.delta[(s1, x)], r2.delta[(s2, a)]
            )
            lam[((s1, s2), x)] = r2.lam[(s2, a)]
    return Mealy(
        states=states,
        inputs=tuple(r1.inputs),
        outputs=tuple(r2.outputs),
        delta=delta,
        lam=lam,
        initial=(r1.initial, r2.initial),
    )


def induced_env_for_r1(
    e: Environment, r1: Mealy, r2: Mealy, expose_interface: bool = True
) -> Environment:
    """Environment seen by R1 with R2 folded into the context state.

    Context state is (q, s2); external input is E's u; R1's output a is turned
    into R2's output y2 and E's observation z.  If expose_interface is True the
    observable is (a, y2, z), otherwise only z.
    """
    if set(r1.outputs) != set(r2.inputs):
        raise ValueError("cascade interface mismatch")
    # reachable context pairs
    starts = tuple((q0, r2.initial) for q0 in e.initial)
    seen = set(starts)
    stack = list(starts)
    while stack:
        q, s2 = stack.pop()
        for u in e.ext_inputs:
            for a in r1.outputs:
                y2 = r2.lam[(s2, a)]
                qn = e.eta[(q, u, y2)]
                s2n = r2.delta[(s2, a)]
                pair = (qn, s2n)
                if pair not in seen:
                    seen.add(pair)
                    stack.append(pair)
    states = tuple(sorted(seen, key=repr))
    omega, eta, zeta = {}, {}, {}
    for q, s2 in states:
        for u in e.ext_inputs:
            x = e.omega[(q, u)]
            omega[((q, s2), u)] = x
            for a in r1.outputs:
                y2 = r2.lam[(s2, a)]
                z = e.zeta[(q, u, y2)]
                eta[((q, s2), u, a)] = (e.eta[(q, u, y2)], r2.delta[(s2, a)])
                zeta[((q, s2), u, a)] = (a, y2, z) if expose_interface else z
    return Environment(
        states=states,
        initial=starts,
        ext_inputs=tuple(e.ext_inputs),
        omega=omega,
        eta=eta,
        zeta=zeta,
    )


def induced_env_for_r2(
    e: Environment, r1: Mealy, r2: Mealy, expose_interface: bool = True
) -> Environment:
    """Environment seen by R2 with R1 folded into the context state.

    Context state is (q, s1); external input is E's u; R1 computes R2's input
    a = lambda1(s1, omega(q,u)); R2's output y2 is observed.
    """
    if set(r1.outputs) != set(r2.inputs):
        raise ValueError("cascade interface mismatch")
    starts = tuple((q0, r1.initial) for q0 in e.initial)
    seen = set(starts)
    stack = list(starts)
    while stack:
        q, s1 = stack.pop()
        for u in e.ext_inputs:
            x = e.omega[(q, u)]
            for y2 in r2.outputs:
                qn = e.eta[(q, u, y2)]
                s1n = r1.delta[(s1, x)]
                pair = (qn, s1n)
                if pair not in seen:
                    seen.add(pair)
                    stack.append(pair)
    states = tuple(sorted(seen, key=repr))
    omega, eta, zeta = {}, {}, {}
    for q, s1 in states:
        for u in e.ext_inputs:
            x = e.omega[(q, u)]
            a = r1.lam[(s1, x)]
            omega[((q, s1), u)] = a
            for y2 in r2.outputs:
                z = e.zeta[(q, u, y2)]
                eta[((q, s1), u, y2)] = (e.eta[(q, u, y2)], r1.delta[(s1, x)])
                zeta[((q, s1), u, y2)] = (y2, z) if expose_interface else z
    return Environment(
        states=states,
        initial=starts,
        ext_inputs=tuple(e.ext_inputs),
        omega=omega,
        eta=eta,
        zeta=zeta,
    )


def is_congruence_partition(
    machine: Mealy, env: Environment, block_of: Mapping[Any, int]
) -> bool:
    """Check whether block_of is an E-congruence on context-reachable states."""
    qE = reachable_env_states(env, machine.outputs)
    states = context_reachable_states(machine, env)
    for s in states:
        if s not in block_of:
            return False
    for s in states:
        for sp in states:
            if block_of[s] != block_of[sp]:
                continue
            for q in qE:
                for u in env.ext_inputs:
                    x = env.omega[(q, u)]
                    ys = machine.lam[(s, x)]
                    ysp = machine.lam[(sp, x)]
                    if env.zeta[(q, u, ys)] != env.zeta[(q, u, ysp)]:
                        return False
                    if env.eta[(q, u, ys)] != env.eta[(q, u, ysp)]:
                        return False
                    sn = machine.delta[(s, x)]
                    spn = machine.delta[(sp, x)]
                    if block_of[sn] != block_of[spn]:
                        return False
    return True


def full_induced_env_for_r1(
    e: Environment, r1: Mealy, r2: Mealy
) -> Environment:
    """Induced R1 context with the sibling's FULL state space.

    Context states are all (q, s2) in Q_E x S2 (initial set is all of them),
    so component contextual costs are evaluated for every sibling state; this
    is the hypothesis under which the cascade product bound is proved.
    """
    if set(r1.outputs) != set(r2.inputs):
        raise ValueError("cascade interface mismatch")
    qE = reachable_env_states(e, r1.outputs)
    states = tuple((q, s2) for q in qE for s2 in r2.states)
    initial = states
    omega, eta, zeta = {}, {}, {}
    for q, s2 in states:
        for u in e.ext_inputs:
            omega[((q, s2), u)] = e.omega[(q, u)]
            for a in r1.outputs:
                y2 = r2.lam[(s2, a)]
                z = e.zeta[(q, u, y2)]
                eta[((q, s2), u, a)] = (e.eta[(q, u, y2)], r2.delta[(s2, a)])
                zeta[((q, s2), u, a)] = (a, y2, z)
    return Environment(states, initial, tuple(e.ext_inputs), omega, eta, zeta)


def full_induced_env_for_r2(
    e: Environment, r1: Mealy, r2: Mealy
) -> Environment:
    """Induced R2 context with the sibling's FULL state space Q_E x S1."""
    if set(r1.outputs) != set(r2.inputs):
        raise ValueError("cascade interface mismatch")
    qE = reachable_env_states(e, r2.outputs)
    states = tuple((q, s1) for q in qE for s1 in r1.states)
    initial = states
    omega, eta, zeta = {}, {}, {}
    for q, s1 in states:
        for u in e.ext_inputs:
            x = e.omega[(q, u)]
            a = r1.lam[(s1, x)]
            omega[((q, s1), u)] = a
            for y2 in r2.outputs:
                z = e.zeta[(q, u, y2)]
                eta[((q, s1), u, y2)] = (e.eta[(q, u, y2)], r1.delta[(s1, x)])
                zeta[((q, s1), u, y2)] = (y2, z)
    return Environment(states, initial, tuple(e.ext_inputs), omega, eta, zeta)
