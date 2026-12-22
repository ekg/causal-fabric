"""Exact finite-state contextual transducer theory (Round 3, lane 1).

All objects are finite deterministic Mealy machines/environments and all
computations use exact finite tables, so results are exact (no floating point).
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Any, Hashable, Iterable, Mapping, Sequence


# ---------------------------------------------------------------------------
# Basic exact structures
# ---------------------------------------------------------------------------

def ceil_log2(n: int) -> int:
    """Smallest b >= 0 with 2**b >= n (n >= 1)."""
    if n < 1:
        raise ValueError("ceil_log2 expects a positive count")
    return 0 if n == 1 else (n - 1).bit_length()


@dataclass(frozen=True)
class MealyMachine:
    """Finite deterministic Mealy machine.

    transition[(s, a)] = s' and output[(s, a)] = b for every state s and input a.
    initial is a nonempty tuple of initial states.
    """

    name: str
    states: tuple[Hashable, ...]
    inputs: tuple[Hashable, ...]
    outputs: tuple[Hashable, ...]
    transition: Mapping[tuple[Hashable, Hashable], Hashable]
    output: Mapping[tuple[Hashable, Hashable], Hashable]
    initial: tuple[Hashable, ...]

    def step(self, state: Hashable, symbol: Hashable) -> tuple[Hashable, Hashable]:
        return self.transition[(state, symbol)], self.output[(state, symbol)]


@dataclass(frozen=True)
class Environment:
    """Finite deterministic environment with a shared interface and external port.

    Interface to R:
      interface_output[(q, i)] = a in interface_inputs   (omega)
    Update on the R output b:
      transition[(q, i, b)] = q'                       (eta)
    External observation:
      observation[(q, i, b)] = o in external_outputs    (nu)

    Timing is strictly causal: at a step, external input i is read first,
    the environment emits a = omega(q, i) into R, R emits b = lambda(s, a),
    then the environment emits o = nu(q, i, b) and moves to q' = eta(q, i, b).
    """

    name: str
    states: tuple[Hashable, ...]
    external_inputs: tuple[Hashable, ...]
    external_outputs: tuple[Hashable, ...]
    interface_inputs: tuple[Hashable, ...]
    interface_outputs: tuple[Hashable, ...]
    transition: Mapping[tuple[Hashable, Hashable, Hashable], Hashable]
    interface_output: Mapping[tuple[Hashable, Hashable], Hashable]
    observation: Mapping[tuple[Hashable, Hashable, Hashable], Hashable]
    initial: tuple[Hashable, ...]


def validate_machine(machine: MealyMachine) -> None:
    if not machine.states or not machine.inputs or not machine.outputs or not machine.initial:
        raise ValueError(f"{machine.name}: states, inputs, outputs and initial must be nonempty")
    states = set(machine.states)
    inputs = set(machine.inputs)
    outputs = set(machine.outputs)
    if len(states) != len(machine.states) or len(inputs) != len(machine.inputs):
        raise ValueError(f"{machine.name}: duplicate states or inputs")
    if not set(machine.initial) <= states:
        raise ValueError(f"{machine.name}: initial states must be in states")
    for s in machine.states:
        for a in machine.inputs:
            if (s, a) not in machine.transition or (s, a) not in machine.output:
                raise ValueError(f"{machine.name}: missing transition/output for ({s!r},{a!r})")
            if machine.transition[(s, a)] not in states:
                raise ValueError(f"{machine.name}: transition leaves state set")
            if machine.output[(s, a)] not in outputs:
                raise ValueError(f"{machine.name}: output leaves output alphabet")


def validate_environment(env: Environment) -> None:
    if (
        not env.states
        or not env.external_inputs
        or not env.external_outputs
        or not env.interface_inputs
        or not env.interface_outputs
        or not env.initial
    ):
        raise ValueError(f"{env.name}: all alphabets and initial sets must be nonempty")
    qs = set(env.states)
    iset = set(env.external_inputs)
    oset = set(env.external_outputs)
    aset = set(env.interface_inputs)
    bset = set(env.interface_outputs)
    if len(qs) != len(env.states) or len(iset) != len(env.external_inputs):
        raise ValueError(f"{env.name}: duplicate states or external inputs")
    if not set(env.initial) <= qs:
        raise ValueError(f"{env.name}: initial states must be in states")
    for q in env.states:
        for i in env.external_inputs:
            if (q, i) not in env.interface_output:
                raise ValueError(f"{env.name}: missing omega for ({q!r},{i!r})")
            if env.interface_output[(q, i)] not in aset:
                raise ValueError(f"{env.name}: omega leaves interface input alphabet")
            for b in env.interface_outputs:
                if (q, i, b) not in env.transition or (q, i, b) not in env.observation:
                    raise ValueError(f"{env.name}: missing eta/nu for ({q!r},{i!r},{b!r})")
                if env.transition[(q, i, b)] not in qs:
                    raise ValueError(f"{env.name}: eta leaves state set")
                if env.observation[(q, i, b)] not in oset:
                    raise ValueError(f"{env.name}: nu leaves external output alphabet")


def couple(region: MealyMachine, env: Environment) -> MealyMachine:
    """Synchronous product R x E exposed at the environment's external port."""
    validate_machine(region)
    validate_environment(env)
    if tuple(region.inputs) != tuple(env.interface_inputs):
        raise ValueError("region input alphabet differs from environment interface_inputs")
    if tuple(region.outputs) != tuple(env.interface_outputs):
        raise ValueError("region output alphabet differs from environment interface_outputs")
    states = tuple((s, q) for s in region.states for q in env.states)
    initial = tuple((s, q) for s in region.initial for q in env.initial)
    transition: dict[tuple[Hashable, Hashable], Hashable] = {}
    output: dict[tuple[Hashable, Hashable], Hashable] = {}
    for s in region.states:
        for q in env.states:
            for i in env.external_inputs:
                a = env.interface_output[(q, i)]
                b = region.output[(s, a)]
                s_next = region.transition[(s, a)]
                q_next = env.transition[(q, i, b)]
                transition[((s, q), i)] = (s_next, q_next)
                output[((s, q), i)] = env.observation[(q, i, b)]
    result = MealyMachine(
        name=f"{region.name}||{env.name}",
        states=states,
        inputs=tuple(env.external_inputs),
        outputs=tuple(env.external_outputs),
        transition=transition,
        output=output,
        initial=initial,
    )
    validate_machine(result)
    return result


# ---------------------------------------------------------------------------
# Reachability and residual behavior
# ---------------------------------------------------------------------------

def reach_layers(
    machine: MealyMachine,
    horizon: int | None,
    initial: Iterable[Hashable] | None = None,
) -> list[frozenset[Hashable]]:
    """Reachable state sets L_0, L_1, ...

    With horizon=None, returns BFS distance layers until no new states.
    With horizon=T, returns L_0,...,L_T under words of exactly length t
    (repeated states remain in later layers).
    """
    init = frozenset(machine.initial if initial is None else initial)
    if not init:
        return []
    layers: list[frozenset[Hashable]] = [init]
    if horizon is None:
        seen = set(init)
        frontier = set(init)
        while frontier:
            nxt = set()
            for x in frontier:
                for i in machine.inputs:
                    y = machine.transition[(x, i)]
                    if y not in seen:
                        seen.add(y)
                        nxt.add(y)
            frontier = nxt
            if frontier:
                layers.append(frozenset(frontier))
        return layers
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    for _ in range(horizon):
        prev = layers[-1]
        layers.append(frozenset(machine.transition[(x, i)] for x in prev for i in machine.inputs))
    return layers


def reachable_states(machine: MealyMachine) -> frozenset[Hashable]:
    return frozenset().union(*reach_layers(machine, None))


def reachable_projection(layers: Sequence[frozenset], index: int) -> frozenset:
    return frozenset(state[index] for state in frozenset().union(*layers))


def horizon_signature(
    machine: MealyMachine,
    state: Hashable,
    horizon: int,
    memo: dict[tuple[Hashable, int], Any] | None = None,
) -> Any:
    """Canonical rooted-tree signature of outputs for all input words length <= horizon."""
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    if memo is None:
        memo = {}
    key = (state, horizon)
    if key in memo:
        return memo[key]
    if horizon == 0:
        sig: Any = ()
    else:
        sig = tuple(
            (
                i,
                machine.output[(state, i)],
                horizon_signature(machine, machine.transition[(state, i)], horizon - 1, memo),
            )
            for i in machine.inputs
        )
    memo[key] = sig
    return sig


def signature_partition(
    machine: MealyMachine,
    states: Iterable[Hashable],
    horizon: int,
) -> tuple[list[frozenset[Hashable]], dict[Hashable, int]]:
    """Partition states by equality of horizon_signature (all words <= horizon)."""
    ordered = sorted(set(states), key=repr)
    memo: dict[tuple[Hashable, int], Any] = {}
    groups: dict[Any, int] = {}
    class_of: dict[Hashable, int] = {}
    members: list[list[Hashable]] = []
    for s in ordered:
        sig = horizon_signature(machine, s, horizon, memo)
        if sig not in groups:
            groups[sig] = len(members)
            members.append([])
        cid = groups[sig]
        class_of[s] = cid
        members[cid].append(s)
    classes = [frozenset(group) for group in members]
    return classes, class_of


def distinguishing_suffix_from_signatures(
    machine: MealyMachine,
    s1: Hashable,
    s2: Hashable,
    horizon: int,
) -> tuple[Hashable, ...]:
    """Shortest (lexicographic by machine.inputs order) word <= horizon separating states."""
    def rec(x: Hashable, y: Hashable, h: int, prefix: tuple[Hashable, ...]) -> tuple[Hashable, ...] | None:
        if h == 0:
            return None
        for i in machine.inputs:
            o1 = machine.output[(x, i)]
            o2 = machine.output[(y, i)]
            if o1 != o2:
                return prefix + (i,)
            sub = rec(machine.transition[(x, i)], machine.transition[(y, i)], h - 1, prefix + (i,))
            if sub is not None:
                return sub
        return None

    word = rec(s1, s2, horizon, ())
    if word is None:
        raise ValueError("states have equal signatures; no distinguishing suffix exists")
    return word


# ---------------------------------------------------------------------------
# Mealy minimization / exact infinite equivalence
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class MealyMinimization:
    state_count: int
    bits: int
    classes: tuple[frozenset, ...]
    class_of: Mapping[Hashable, int]
    quotient: MealyMachine


def minimize_mealy(
    machine: MealyMachine,
    initial: Iterable[Hashable] | None = None,
    restrict_reachable: bool = True,
) -> MealyMinimization:
    """Exact Mealy (Moore-style partition) minimization over finite states.

    Two states are equivalent iff they produce the same output word for every
    input word (all finite words, equivalently all infinite input streams).
    """
    validate_machine(machine)
    init = tuple(machine.initial if initial is None else initial)
    if restrict_reachable:
        domain = sorted(reachable_states(
            MealyMachine(machine.name, machine.states, machine.inputs, machine.outputs,
                         machine.transition, machine.output, init)
        ), key=repr)
    else:
        domain = sorted(machine.states, key=repr)

    block = {s: 0 for s in domain}
    while True:
        signatures: dict[Hashable, Any] = {}
        for s in domain:
            signatures[s] = (
                block[s],
                tuple(
                    (i, machine.output[(s, i)], block[machine.transition[(s, i)]])
                    for i in machine.inputs
                ),
            )
        idmap: dict[Any, int] = {}
        new_block: dict[Hashable, int] = {}
        for s in domain:
            sig = signatures[s]
            if sig not in idmap:
                idmap[sig] = len(idmap)
            new_block[s] = idmap[sig]
        # stop when no block split (refinement only, so compare block counts)
        if len(idmap) == len(set(block.values())):
            block = new_block
            break
        block = new_block

    # renumber classes canonically by first domain occurrence
    renumber: dict[int, int] = {}
    members: list[list[Hashable]] = []
    for s in domain:
        old = block[s]
        if old not in renumber:
            renumber[old] = len(members)
            members.append([])
        cid = renumber[old]
        block[s] = cid
        members[cid].append(s)
    classes = tuple(frozenset(group) for group in members)

    transitions: dict[tuple[int, Hashable], int] = {}
    outputs: dict[tuple[int, Hashable], Hashable] = {}
    for cid, group in enumerate(classes):
        s = group.__iter__().__next__()
        for a in machine.inputs:
            transitions[(cid, a)] = block[machine.transition[(s, a)]]
            outputs[(cid, a)] = machine.output[(s, a)]
    init_classes = tuple(sorted({block[s] for s in init}, key=repr))
    quotient = MealyMachine(
        name=f"{machine.name}/min",
        states=tuple(range(len(classes))),
        inputs=machine.inputs,
        outputs=machine.outputs,
        transition=transitions,
        output=outputs,
        initial=init_classes,
    )
    validate_machine(quotient)
    return MealyMinimization(
        state_count=len(classes),
        bits=ceil_log2(len(classes)),
        classes=classes,
        class_of=block,
        quotient=quotient,
    )


def check_machine_equivalence(
    m1: MealyMachine,
    m2: MealyMachine,
    initial_pairs: Iterable[tuple[Hashable, Hashable]],
    horizon: int | None = None,
) -> tuple[bool, tuple[Hashable, ...] | None]:
    """Compare two Mealy machines on declared initial pairs.

    With horizon=T checks all external input words of length <= T.
    With horizon=None checks all finite words (exact for finite machines).
    Returns (equivalent, shortest counterexample word or None).
    """
    validate_machine(m1)
    validate_machine(m2)
    if tuple(m1.inputs) != tuple(m2.inputs):
        raise ValueError("machines must share input alphabet/order")
    if tuple(m1.outputs) != tuple(m2.outputs):
        raise ValueError("machines must share output alphabet/order")
    if horizon is not None and horizon < 0:
        raise ValueError("horizon must be nonnegative")
    if horizon == 0:
        return True, None

    queue: deque[tuple[Hashable, Hashable, tuple[Hashable, ...]]] = deque()
    seen: set[tuple[Hashable, Hashable]] = set()
    for x, y in initial_pairs:
        if (x, y) not in seen:
            seen.add((x, y))
            queue.append((x, y, ()))
    while queue:
        x, y, word = queue.popleft()
        for i in m1.inputs:
            o1 = m1.output[(x, i)]
            o2 = m2.output[(y, i)]
            if o1 != o2:
                return False, word + (i,)
            if horizon is not None and len(word) + 1 >= horizon:
                continue
            nx = m1.transition[(x, i)]
            ny = m2.transition[(y, i)]
            if (nx, ny) not in seen:
                seen.add((nx, ny))
                queue.append((nx, ny, word + (i,)))
    return True, None


# ---------------------------------------------------------------------------
# Layered / free-clock transducers
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class LayeredTransducer:
    """Finite layered Mealy transducer with a free clock (layer index).

    layers[t] is the tuple of states at layer t, t = 0..horizon.
    transition[(t, u, i)] in layers[t+1] and output[(t, u, i)] for t < horizon.
    """

    name: str
    inputs: tuple[Hashable, ...]
    outputs: tuple[Hashable, ...]
    layers: tuple[tuple[Hashable, ...], ...]
    transition: Mapping[tuple[int, Hashable, Hashable], Hashable]
    output: Mapping[tuple[int, Hashable, Hashable], Hashable]
    initial: tuple[Hashable, ...]

    @property
    def horizon(self) -> int:
        return len(self.layers) - 1


def validate_layered(transducer: LayeredTransducer) -> None:
    T = transducer.horizon
    if T < 0 or not transducer.inputs or not transducer.outputs:
        raise ValueError("layered transducer needs layers, inputs, outputs")
    if not transducer.initial:
        raise ValueError("layered transducer needs nonempty initial set")
    layer_sets = [set(layer) for layer in transducer.layers]
    if not set(transducer.initial) <= layer_sets[0]:
        raise ValueError("initial must lie in layer 0")
    for t in range(T):
        for u in transducer.layers[t]:
            for i in transducer.inputs:
                if (t, u, i) not in transducer.transition or (t, u, i) not in transducer.output:
                    raise ValueError(f"missing layered transition/output at ({t},{u!r},{i!r})")
                if transducer.transition[(t, u, i)] not in layer_sets[t + 1]:
                    raise ValueError("layered transition leaves next layer")
                if transducer.output[(t, u, i)] not in set(transducer.outputs):
                    raise ValueError("layered output leaves output alphabet")


def layered_cost(
    transducer: LayeredTransducer,
    initial_map: Mapping[Hashable, Hashable] | None = None,
) -> dict[str, Any]:
    """Reachable layer sizes and free-clock persistent bits.

    If initial_map maps each original initial state to a layer-0 state, only
    those layer-0 states are counted; otherwise transducer.initial is used.
    Reachability is under all external input words of length t (standalone).
    """
    validate_layered(transducer)
    T = transducer.horizon
    if initial_map is None:
        layer_init = set(transducer.initial)
    else:
        layer_init = set(initial_map.values())
    counts = []
    current = frozenset(layer_init)
    for t in range(T + 1):
        counts.append(len(current))
        if t == T:
            break
        current = frozenset(
            transducer.transition[(t, u, i)]
            for u in current
            for i in transducer.inputs
        )
    max_count = max(counts) if counts else 0
    return {
        "layer_counts": counts,
        "max_layer_states": max_count,
        "persistent_bits": ceil_log2(max_count) if max_count > 1 else 0,
        "table_states": sum(counts),
    }


def check_layered_equivalence(
    machine: MealyMachine,
    layered: LayeredTransducer,
    initial_map: Mapping[Hashable, Hashable],
    horizon: int | None = None,
) -> tuple[bool, tuple[Hashable, ...] | None]:
    """Check a layered transducer realizes machine from declared initial map.

    horizon defaults to layered.horizon and must be <= layered.horizon.
    """
    validate_machine(machine)
    validate_layered(layered)
    T = layered.horizon if horizon is None else horizon
    if T < 0 or T > layered.horizon:
        raise ValueError("invalid comparison horizon")
    if tuple(machine.inputs) != tuple(layered.inputs) or tuple(machine.outputs) != tuple(layered.outputs):
        raise ValueError("machine and layered transducer must share external alphabets")
    if T == 0:
        return True, None

    # Depth-first/queue over (layer, machine state, layered state, word)
    queue: deque[tuple[int, Hashable, Hashable, tuple[Hashable, ...]]] = deque()
    seen: set[tuple[int, Hashable, Hashable]] = set()
    for x0 in machine.initial:
        if x0 not in initial_map:
            raise ValueError("initial_map must cover every machine initial state")
        u0 = initial_map[x0]
        if (0, x0, u0) not in seen:
            seen.add((0, x0, u0))
            queue.append((0, x0, u0, ()))
    while queue:
        t, x, u, word = queue.popleft()
        if t >= T:
            continue
        for i in machine.inputs:
            o1 = machine.output[(x, i)]
            o2 = layered.output[(t, u, i)]
            if o1 != o2:
                return False, word + (i,)
            if t + 1 >= T:
                continue
            nx = machine.transition[(x, i)]
            nu = layered.transition[(t, u, i)]
            key = (t + 1, nx, nu)
            if key not in seen:
                seen.add(key)
                queue.append((t + 1, nx, nu, word + (i,)))
    return True, None


def layered_residual_realization(
    machine: MealyMachine,
    horizon: int,
) -> tuple[LayeredTransducer, dict[int, list[frozenset]], dict[Hashable, Hashable]]:
    """Exact minimal layered realization of a finite-horizon Mealy behavior.

    Layer t states are equality classes of reachable states under
    horizon_signature(..., horizon - t).  Layer horizon is a single terminal
    sink.  Returns (transducer, layer_classes, initial_map).
    """
    validate_machine(machine)
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    layers_reach = reach_layers(machine, horizon)
    # For each t <= horizon, classes of Reach_t by residual behavior horizon-t
    layer_classes: dict[int, list[frozenset]] = {}
    class_of_layer: dict[int, dict[Hashable, int]] = {}
    for t in range(horizon + 1):
        if t == horizon:
            # no outputs remain; all reachable states share one terminal class
            layer_classes[t] = [frozenset(layers_reach[t])] if layers_reach[t] else []
            class_of_layer[t] = {x: 0 for x in layers_reach[t]}
        else:
            # canonical ordering: states sorted by repr, class ids by first
            # occurrence of the residual signature tree
            ordered = sorted(set(layers_reach[t]), key=repr)
            memo: dict[tuple[Hashable, int], Any] = {}
            sig_to_id: dict[Any, int] = {}
            classes2: list[list[Hashable]] = []
            class_of2: dict[Hashable, int] = {}
            for s in ordered:
                sig = horizon_signature(machine, s, horizon - t, memo)
                if sig not in sig_to_id:
                    sig_to_id[sig] = len(classes2)
                    classes2.append([])
                cid = sig_to_id[sig]
                class_of2[s] = cid
                classes2[cid].append(s)
            layer_classes[t] = [frozenset(g) for g in classes2]
            class_of_layer[t] = class_of2
    layers_states = tuple(tuple(range(len(layer_classes[t]))) for t in range(horizon + 1))
    transition: dict[tuple[int, int, Hashable], int] = {}
    output: dict[tuple[int, int, Hashable], Hashable] = {}
    for t in range(horizon):
        for cid, group in enumerate(layer_classes[t]):
            rep = group.__iter__().__next__()
            for i in machine.inputs:
                transition[(t, cid, i)] = class_of_layer[t + 1][machine.transition[(rep, i)]]
                output[(t, cid, i)] = machine.output[(rep, i)]
    init_map = {x: class_of_layer[0][x] for x in machine.initial}
    initial_states = tuple(sorted(set(init_map.values())))
    trans = LayeredTransducer(
        name=f"{machine.name}/layered-min-{horizon}",
        inputs=machine.inputs,
        outputs=machine.outputs,
        layers=layers_states,
        transition=transition,
        output=output,
        initial=initial_states,
    )
    validate_layered(trans)
    return trans, layer_classes, init_map


def verify_layered_minimality_certificate(
    machine: MealyMachine,
    layered: LayeredTransducer,
    layer_classes: Mapping[int, Sequence[frozenset]],
    horizon: int,
) -> dict[str, Any]:
    """Certify that every pair of distinct residual classes has a separator."""
    separators: list[dict[str, Any]] = []
    for t in range(horizon):
        classes = list(layer_classes[t])
        for i in range(len(classes)):
            for j in range(i + 1, len(classes)):
                s1 = next(iter(classes[i]))
                s2 = next(iter(classes[j]))
                word = distinguishing_suffix_from_signatures(machine, s1, s2, horizon - t)
                separators.append({
                    "layer": t,
                    "class_a": i,
                    "class_b": j,
                    "word": word,
                    "output_a": simulate_output_word(machine, s1, word),
                    "output_b": simulate_output_word(machine, s2, word),
                })
    return {
        "horizon": horizon,
        "layer_class_counts": [len(layer_classes[t]) for t in range(horizon + 1)],
        "max_class_count": max(len(layer_classes[t]) for t in range(horizon + 1)),
        "separator_count": len(separators),
        "separators": separators,
    }


def simulate_output_word(
    machine: MealyMachine,
    state: Hashable,
    word: Sequence[Hashable],
) -> tuple[Hashable, ...]:
    out = []
    x = state
    for i in word:
        out.append(machine.output[(x, i)])
        x = machine.transition[(x, i)]
    return tuple(out)


# ---------------------------------------------------------------------------
# Environment refinement simulation order
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class RefinementWitness:
    input_embedding: Mapping[Hashable, Hashable]   # iota: I1 -> I2 (injective)
    output_map: Mapping[Hashable, Hashable]        # d: O2 -> O1 (total)
    relation: tuple[tuple[Hashable, Hashable], ...]  # sigma subset Q1 x Q2


def find_environment_refinement(
    e1: Environment,
    e2: Environment,
) -> RefinementWitness | None:
    """Exact search for E1 <= E2 (E2 exposes at least as much as E1).

    Requirements:
      * interface alphabets match;
      * an injective embedding iota: I1 -> I2 (E2 has a lift for every E1 input);
      * a total decoding map d: O2 -> O1 (E2 observations determine E1's);
      * a simulation relation sigma with total coverage of Q1 (every q1 has a
        related q2) and initial coverage (every q1_0 has a related q2_0 in Q2_0);
      * for every (q1,q2) in sigma and i1 in I1, with i2 = iota(i1):
          omega1(q1,i1) = omega2(q2,i2),
          d(nu2(q2,i2,b)) = nu1(q1,i1,b)  for all b in B,
          (eta1(q1,i1,b), eta2(q2,i2,b)) in sigma for all b in B.

    Injectivity of iota makes the monotonicity proof robust under feedback: the
    same lifted external input word can be used for two different R
    trajectories with different interface outputs.  The search is exact and
    finite (small environments only).
    """
    validate_environment(e1)
    validate_environment(e2)
    if tuple(e1.interface_inputs) != tuple(e2.interface_inputs):
        raise ValueError("environments must share interface_inputs")
    if tuple(e1.interface_outputs) != tuple(e2.interface_outputs):
        raise ValueError("environments must share interface_outputs")
    I1, I2 = e1.external_inputs, e2.external_inputs
    O1, O2 = e1.external_outputs, e2.external_outputs
    if len(I2) < len(I1) or len(O1) < 1:
        return None

    from itertools import permutations, product

    # iterate over all injective embeddings iota: I1 -> I2
    for iota_values in permutations(I2, len(I1)):
        iota = dict(zip(I1, iota_values))
        for d_values in product(O1, repeat=len(O2)):
            d = dict(zip(O2, d_values))
            # greatest simulation fixpoint on Q1 x Q2
            rel = {(q1, q2) for q1 in e1.states for q2 in e2.states}
            changed = True
            while changed:
                changed = False
                bad = set()
                for (q1, q2) in rel:
                    ok_pair = True
                    for i1 in I1:
                        i2 = iota[i1]
                        if e1.interface_output[(q1, i1)] != e2.interface_output[(q2, i2)]:
                            ok_pair = False
                            break
                        for b in e1.interface_outputs:
                            if d[e2.observation[(q2, i2, b)]] != e1.observation[(q1, i1, b)]:
                                ok_pair = False
                                break
                            if (e1.transition[(q1, i1, b)], e2.transition[(q2, i2, b)]) not in rel:
                                ok_pair = False
                                break
                        if not ok_pair:
                            break
                    if not ok_pair:
                        bad.add((q1, q2))
                if bad:
                    rel -= bad
                    changed = True
            if not all(any((q1, q2) in rel for q2 in e2.states) for q1 in e1.states):
                continue
            if not all(any((q1, q2) in rel for q2 in e2.initial) for q1 in e1.initial):
                continue
            return RefinementWitness(
                input_embedding=iota,
                output_map=d,
                relation=tuple(sorted(rel, key=repr)),
            )
    return None


# ---------------------------------------------------------------------------
# Contextual residual profiles (state-indexed) and paired lower bounds
# ---------------------------------------------------------------------------

def contextual_profile_classes(
    region: MealyMachine,
    env: Environment,
    horizon: int | None,
) -> dict[str, Any]:
    """State-indexed contextual residual profiles.

    Infinite (horizon=None):
      For each reachable region state s, profile(s) is the tuple of residual
      Mealy equivalence-class ids of product states (s,q) over q in Q_reach
      (reachable environment states in the coupled product).  Profiles are
      grouped by equality.

    Finite horizon T (layered/free clock):
      For each layer t = 0..T, over S_t = projected reachable region states
      and Q_t = projected reachable env states, profile_t(s) is the tuple of
      horizon_signature(product, (s,q), T-t) over q in Q_t.  Profiles are
      grouped per layer; persistent bits = ceil(log2(max_t class count)).
    """
    product = couple(region, env)
    if horizon is None:
        layers = reach_layers(product, None)
        reach = frozenset().union(*layers)
        min_prod = minimize_mealy(product, initial=product.initial, restrict_reachable=True)
        # Profiles may inspect cross pairs (s,q) that are not jointly reachable;
        # use the equivalence partition over all product states for their ids.
        all_prod = minimize_mealy(product, initial=product.initial, restrict_reachable=False)
        S_reach = sorted({s for (s, q) in reach}, key=repr)
        Q_reach = sorted({q for (s, q) in reach}, key=repr)
        profiles: dict[Hashable, tuple[int, ...]] = {}
        for s in S_reach:
            profiles[s] = tuple(all_prod.class_of[(s, q)] for q in Q_reach)
        groups: dict[tuple[int, ...], list[Hashable]] = {}
        for s in S_reach:
            groups.setdefault(profiles[s], []).append(s)
        classes = [tuple(v) for v in groups.values()]
        return {
            "mode": "infinite",
            "state_classes": len(classes),
            "bits": ceil_log2(len(classes)) if classes else 0,
            "classes": classes,
            "profiles": profiles,
            "reachable_region_states": S_reach,
            "reachable_environment_states": Q_reach,
            "product_min_classes": min_prod.state_count,
            "product_min_bits": min_prod.bits,
        }

    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    T = horizon
    product_layers = reach_layers(product, T)
    min_prod = None
    if T == 0:
        # zero outputs: everything is equivalent for free clock horizon 0
        return {
            "mode": "finite",
            "horizon": 0,
            "layer_class_counts": [1],
            "max_layer_classes": 1,
            "bits": 0,
            "layer_classes": {0: []},
            "layer_profiles": {0: {}},
        }
    layer_counts: list[int] = []
    layer_classes_out: dict[int, list[tuple[Hashable, ...]]] = {}
    layer_profiles_out: dict[int, dict[Hashable, tuple[Any, ...]]] = {}
    for t in range(T + 1):
        reach_t = product_layers[t]
        S_t = sorted({s for (s, q) in reach_t}, key=repr)
        Q_t = sorted({q for (s, q) in reach_t}, key=repr)
        if t == T:
            layer_classes_out[t] = [tuple(S_t)] if S_t else []
            layer_profiles_out[t] = {s: () for s in S_t}
            layer_counts.append(len(layer_classes_out[t]))
            continue
        h = T - t
        memo: dict[tuple[Hashable, int], Any] = {}
        profiles_t: dict[Hashable, tuple[Any, ...]] = {}
        for s in S_t:
            profiles_t[s] = tuple(
                horizon_signature(product, (s, q), h, memo) for q in Q_t
            )
        groups: dict[tuple[Any, ...], list[Hashable]] = {}
        for s in S_t:
            groups.setdefault(profiles_t[s], []).append(s)
        classes = [tuple(v) for v in groups.values()]
        layer_classes_out[t] = classes
        layer_profiles_out[t] = profiles_t
        layer_counts.append(len(classes))
    max_count = max(layer_counts) if layer_counts else 0
    return {
        "mode": "finite",
        "horizon": T,
        "layer_class_counts": layer_counts,
        "max_layer_classes": max_count,
        "bits": ceil_log2(max_count) if max_count > 1 else 0,
        "layer_classes": layer_classes_out,
        "layer_profiles": layer_profiles_out,
        "product_min_classes": None,
    }


def paired_environment_lower_bound(
    region: MealyMachine,
    env: Environment,
    horizon: int | None,
) -> dict[str, Any]:
    """Fixed-environment-state lower bound on replacement states.

    For each environment state q at layer t (or in the infinite reachable
    product), count distinct residual behaviors among reachable pairs (s,q).
    In a feedback-free environment (eta independent of b) the environment state
    trajectory is independent of the replacement, so any replacement needs at
    least max_q count distinct states at that layer.  The value is a lower bound
    on arbitrary replacement size for every environment, and exact for
    singleton-Q full contexts.
    """
    product = couple(region, env)
    if horizon is None:
        reach = reachable_states(product)
        min_prod = minimize_mealy(product, initial=product.initial, restrict_reachable=True)
        per_q: dict[Hashable, set[int]] = {}
        for (s, q) in reach:
            per_q.setdefault(q, set()).add(min_prod.class_of[(s, q)])
        counts = {q: len(classes) for q, classes in per_q.items()}
        m = max(counts.values()) if counts else 0
        return {
            "mode": "infinite",
            "per_environment_state": counts,
            "max_classes": m,
            "lower_bound_states": m,
            "lower_bound_bits": ceil_log2(m) if m > 1 else 0,
        }
    T = horizon
    if T < 0:
        raise ValueError("horizon must be nonnegative")
    product_layers = reach_layers(product, T)
    per_layer: dict[int, dict[Hashable, int]] = {}
    max_counts = []
    for t in range(T + 1):
        reach_t = product_layers[t]
        if t == T:
            counts = {q: 1 for (_, q) in reach_t}
            per_layer[t] = counts
            max_counts.append(1 if reach_t else 0)
            continue
        h = T - t
        memo: dict[tuple[Hashable, int], Any] = {}
        by_q: dict[Hashable, dict[Any, set]] = {}
        for (s, q) in reach_t:
            sig = horizon_signature(product, (s, q), h, memo)
            by_q.setdefault(q, {}).setdefault(sig, set()).add(s)
        counts = {q: len(sigmap) for q, sigmap in by_q.items()}
        per_layer[t] = counts
        max_counts.append(max(counts.values()) if counts else 0)
    m = max(max_counts) if max_counts else 0
    return {
        "mode": "finite",
        "horizon": T,
        "per_layer_per_environment_state": per_layer,
        "per_layer_max": max_counts,
        "lower_bound_states": m,
        "lower_bound_bits": ceil_log2(m) if m > 1 else 0,
    }


# ---------------------------------------------------------------------------
# Replacements and quotient enumeration
# ---------------------------------------------------------------------------

def check_stationary_replacement(
    region: MealyMachine,
    env: Environment,
    replacement: MealyMachine,
    initial_map: Mapping[Hashable, Hashable],
    horizon: int | None = None,
) -> tuple[bool, tuple[Hashable, ...] | None]:
    """Check R' realizes R in E from all initial (s0,q0) pairs.

    initial_map maps every s0 in region.initial to an initial state of R'.
    horizon=None checks infinite/reachable behavior; horizon=T checks words <= T.
    """
    if replacement.inputs != region.inputs or replacement.outputs != region.outputs:
        raise ValueError("replacement must share interface alphabets/order")
    for s0 in region.initial:
        if s0 not in initial_map:
            raise ValueError("initial_map must cover region initial states")
        if initial_map[s0] not in replacement.initial:
            raise ValueError("initial_map must land in replacement.initial")
    prod = couple(region, env)
    repprod = couple(replacement, env)
    pairs = [
        ((s0, q0), (initial_map[s0], q0))
        for s0 in region.initial
        for q0 in env.initial
    ]
    return check_machine_equivalence(prod, repprod, pairs, horizon=horizon)


def replacement_coupled_state_counts(
    region: MealyMachine,
    env: Environment,
    replacement: MealyMachine,
    initial_map: Mapping[Hashable, Hashable],
) -> dict[str, int]:
    """Count replacement states reachable in the coupled product (cost support)."""
    repprod = couple(replacement, env)
    layers = reach_layers(repprod, None)
    reach = frozenset().union(*layers)
    replacement_states = {u for (u, q) in reach}
    env_states = {q for (u, q) in reach}
    n = len(replacement_states)
    return {
        "replacement_states_reachable": n,
        "persistent_bits": ceil_log2(n) if n > 1 else 0,
        "environment_states_reachable": len(env_states),
        "product_states_reachable": len(reach),
    }


def check_layered_replacement_in_environment(
    region: MealyMachine,
    env: Environment,
    replacement: LayeredTransducer,
    initial_map: Mapping[Hashable, Hashable],
    horizon: int | None = None,
) -> tuple[bool, tuple[Hashable, ...] | None]:
    """Check a layered transducer R' realizes R coupled to E from initial sets.

    horizon defaults to replacement.horizon and must be <= replacement.horizon.
    """
    if replacement.inputs != region.inputs or replacement.outputs != region.outputs:
        raise ValueError("layered replacement must share interface alphabets/order")
    for s0 in region.initial:
        if s0 not in initial_map:
            raise ValueError("initial_map must cover region initial states")
        if initial_map[s0] not in replacement.initial:
            raise ValueError("initial_map must land in layer-0 initial states")
    validate_environment(env)
    validate_layered(replacement)
    T = replacement.horizon if horizon is None else horizon
    if T > replacement.horizon:
        raise ValueError("horizon exceeds layered replacement horizon")
    if T == 0:
        return True, None
    queue: deque[tuple[int, tuple[Hashable, Hashable], Hashable, Hashable, tuple[Hashable, ...]]] = deque()
    seen: set[tuple[int, tuple[Hashable, Hashable], Hashable, Hashable]] = set()
    for s0 in region.initial:
        for q0 in env.initial:
            u0 = initial_map[s0]
            state = (0, (s0, q0), u0, q0)
            if state not in seen:
                seen.add(state)
                queue.append((0, (s0, q0), u0, q0, ()))
    while queue:
        t, (s, q_r), u, q_rp, word = queue.popleft()
        if t >= T:
            continue
        for i in env.external_inputs:
            # original coupled step
            a_r = env.interface_output[(q_r, i)]
            b_r = region.output[(s, a_r)]
            out_r = env.observation[(q_r, i, b_r)]
            s_next = region.transition[(s, a_r)]
            q_next = env.transition[(q_r, i, b_r)]
            # replacement coupled step
            a_p = env.interface_output[(q_rp, i)]
            if a_r != a_p:
                # same external input and same q would give same a; kept explicit
                return False, word + (i,)
            b_p = replacement.output[(t, u, a_p)]
            out_p = env.observation[(q_rp, i, b_p)]
            if out_r != out_p:
                return False, word + (i,)
            if t + 1 >= T:
                continue
            u_next = replacement.transition[(t, u, a_p)]
            q_p_next = env.transition[(q_rp, i, b_p)]
            key = (t + 1, (s_next, q_next), u_next, q_p_next)
            if key not in seen:
                seen.add(key)
                queue.append((t + 1, (s_next, q_next), u_next, q_p_next, word + (i,)))
    return True, None


def _all_partitions(items: Sequence[Hashable]) -> list[tuple[int, ...]]:
    """All set partitions as restricted growth strings."""
    n = len(items)
    result: list[tuple[int, ...]] = []
    labels = [0] * n

    def rec(i: int, max_label: int) -> None:
        if i == n:
            result.append(tuple(labels))
            return
        for value in range(max_label + 1):
            labels[i] = value
            rec(i + 1, max_label if value < max_label else max_label + 1)

    if n == 0:
        return [()]
    labels[0] = 0
    rec(1, 1)
    return result


def enumerate_mealy_quotients(
    region: MealyMachine,
    env: Environment | None = None,
    horizon: int | None = None,
) -> list[dict[str, Any]]:
    """Enumerate all Mealy congruences (homomorphic quotients) of a tiny region.

    A partition pi of region.states is a congruence iff s ~ s' implies
    lambda(s,a)=lambda(s',a) and delta(s,a) ~ delta(s',a) for every a in A.
    If env is supplied, each quotient is tested for validity in env (horizon
    or infinite) and its cost counts quotient states reachable in the coupled
    product with env; otherwise cost counts quotient states reachable from
    initial under all interface inputs (ordinary machine size).
    """
    validate_machine(region)
    states = list(region.states)
    n = len(states)
    index = {s: k for k, s in enumerate(states)}
    results: list[dict[str, Any]] = []
    for rgs in _all_partitions(states):
        # canonical class ids 0..c-1 in order of first appearance
        blocks: dict[int, list[Hashable]] = {}
        for k, s in enumerate(states):
            blocks.setdefault(rgs[k], []).append(s)
        class_of = {s: rgs[k] for k, s in enumerate(states)}
        # check congruence
        congruent = True
        for i in range(n):
            for j in range(i + 1, n):
                if rgs[i] != rgs[j]:
                    continue
                s, t = states[i], states[j]
                for a in region.inputs:
                    if region.output[(s, a)] != region.output[(t, a)]:
                        congruent = False
                        break
                    if class_of[region.transition[(s, a)]] != class_of[region.transition[(t, a)]]:
                        congruent = False
                        break
                if not congruent:
                    break
            if not congruent:
                break
        if not congruent:
            continue
        # build quotient
        ids = sorted(blocks.keys())
        remap = {old: new for new, old in enumerate(ids)}
        member_lists = [blocks[old] for old in ids]
        qmap = {s: remap[rgs[index[s]]] for s in states}
        trans: dict[tuple[int, Hashable], int] = {}
        outs: dict[tuple[int, Hashable], Hashable] = {}
        for cid, group in enumerate(member_lists):
            rep = group[0]
            for a in region.inputs:
                trans[(cid, a)] = qmap[region.transition[(rep, a)]]
                outs[(cid, a)] = region.output[(rep, a)]
        init_classes = tuple(sorted({qmap[s] for s in region.initial}))
        quotient = MealyMachine(
            name=f"{region.name}/quotient-{len(results)}",
            states=tuple(range(len(member_lists))),
            inputs=region.inputs,
            outputs=region.outputs,
            transition=trans,
            output=outs,
            initial=init_classes,
        )
        validate_machine(quotient)
        initial_map = {s0: qmap[s0] for s0 in region.initial}
        if env is None:
            reachable = reachable_states(quotient)
            count = len(reachable)
            bits = ceil_log2(count) if count > 1 else 0
            valid = True
            counterexample = None
            reachable_env = None
        else:
            valid, counterexample = check_stationary_replacement(
                region, env, quotient, initial_map, horizon=horizon
            )
            counts = replacement_coupled_state_counts(region, env, quotient, initial_map)
            count = counts["replacement_states_reachable"]
            bits = counts["persistent_bits"]
            reachable_env = counts["environment_states_reachable"]
        results.append({
            "partition": tuple(remap[rgs[k]] for k in range(n)),
            "class_count": len(member_lists),
            "valid_in_environment": valid,
            "counterexample": counterexample,
            "reachable_coupled_states": count,
            "persistent_bits": bits,
            "environment_states_reachable": reachable_env,
            "quotient": quotient,
            "initial_map": initial_map,
        })
    return results


def minimal_quotient_cost(
    region: MealyMachine,
    env: Environment,
    horizon: int | None = None,
) -> dict[str, Any]:
    """Minimum over valid Mealy quotients of R of coupled-reachable state bits."""
    all_q = enumerate_mealy_quotients(region, env=env, horizon=horizon)
    valid = [q for q in all_q if q["valid_in_environment"]]
    if not valid:
        raise ValueError("no valid quotient found (identity quotient should always be valid)")
    best_states = min(q["reachable_coupled_states"] for q in valid)
    best_bits = min(q["persistent_bits"] for q in valid)
    best = [q for q in valid if q["persistent_bits"] == best_bits and q["reachable_coupled_states"] == best_states]
    return {
        "quotient_count": len(all_q),
        "valid_count": len(valid),
        "min_reachable_states": best_states,
        "min_bits": best_bits,
        "best_partitions": [q["partition"] for q in best],
    }


def find_one_state_replacements(
    region: MealyMachine,
    env: Environment,
    horizon: int | None = None,
) -> dict[str, Any]:
    """Enumerate all 1-state deterministic replacements R' and test validity.

    A 1-state Mealy machine with interface A,B has a self-loop on every input
    and one output lambda(a) in B per input a, so there are |B|^|A| candidates.
    """
    from itertools import product

    validate_machine(region)
    validate_environment(env)
    A = region.inputs
    B = region.outputs
    valid: list[dict[Hashable, Hashable]] = []
    checked = 0
    counterexamples: list[tuple[Hashable, ...] | None] = []
    for values in product(B, repeat=len(A)):
        checked += 1
        lam = dict(zip(A, values))
        trans = {(0, a): 0 for a in A}
        outs = {(0, a): lam[a] for a in A}
        cand = MealyMachine(
            name="one-state",
            states=(0,),
            inputs=A,
            outputs=B,
            transition=trans,
            output=outs,
            initial=(0,),
        )
        initial_map = {s0: 0 for s0 in region.initial}
        ok, cex = check_stationary_replacement(region, env, cand, initial_map, horizon=horizon)
        counterexamples.append(cex)
        if ok:
            valid.append(lam)
    return {
        "checked": checked,
        "valid_count": len(valid),
        "valid_output_maps": valid,
        "exact_zero_bits": len(valid) > 0,
    }


# ---------------------------------------------------------------------------
# Composition helpers
# ---------------------------------------------------------------------------

def product_region(r1: MealyMachine, r2: MealyMachine) -> MealyMachine:
    """Synchronous product of two independent regions (disjoint interfaces)."""
    validate_machine(r1)
    validate_machine(r2)
    states = tuple((s1, s2) for s1 in r1.states for s2 in r2.states)
    inputs = tuple((a1, a2) for a1 in r1.inputs for a2 in r2.inputs)
    outputs = tuple((b1, b2) for b1 in r1.outputs for b2 in r2.outputs)
    transition: dict[tuple[Hashable, Hashable], Hashable] = {}
    output: dict[tuple[Hashable, Hashable], Hashable] = {}
    for s1 in r1.states:
        for s2 in r2.states:
            for a1 in r1.inputs:
                for a2 in r2.inputs:
                    transition[((s1, s2), (a1, a2))] = (
                        r1.transition[(s1, a1)],
                        r2.transition[(s2, a2)],
                    )
                    output[((s1, s2), (a1, a2))] = (
                        r1.output[(s1, a1)],
                        r2.output[(s2, a2)],
                    )
    init = tuple((s1, s2) for s1 in r1.initial for s2 in r2.initial)
    m = MealyMachine(
        name=f"{r1.name}x{r2.name}",
        states=states,
        inputs=inputs,
        outputs=outputs,
        transition=transition,
        output=output,
        initial=init,
    )
    validate_machine(m)
    return m


def product_environment(e1: Environment, e2: Environment) -> Environment:
    """Factored environment E1 x E2 (independent external ports and states)."""
    validate_environment(e1)
    validate_environment(e2)
    states = tuple((q1, q2) for q1 in e1.states for q2 in e2.states)
    ext_in = tuple((i1, i2) for i1 in e1.external_inputs for i2 in e2.external_inputs)
    ext_out = tuple((o1, o2) for o1 in e1.external_outputs for o2 in e2.external_outputs)
    int_in = tuple((a1, a2) for a1 in e1.interface_inputs for a2 in e2.interface_inputs)
    int_out = tuple((b1, b2) for b1 in e1.interface_outputs for b2 in e2.interface_outputs)
    transition: dict[tuple[Hashable, Hashable, Hashable], Hashable] = {}
    interface_output: dict[tuple[Hashable, Hashable], Hashable] = {}
    observation: dict[tuple[Hashable, Hashable, Hashable], Hashable] = {}
    for q1 in e1.states:
        for q2 in e2.states:
            for i1 in e1.external_inputs:
                for i2 in e2.external_inputs:
                    interface_output[((q1, q2), (i1, i2))] = (
                        e1.interface_output[(q1, i1)],
                        e2.interface_output[(q2, i2)],
                    )
                    for b1 in e1.interface_outputs:
                        for b2 in e2.interface_outputs:
                            transition[((q1, q2), (i1, i2), (b1, b2))] = (
                                e1.transition[(q1, i1, b1)],
                                e2.transition[(q2, i2, b2)],
                            )
                            observation[((q1, q2), (i1, i2), (b1, b2))] = (
                                e1.observation[(q1, i1, b1)],
                                e2.observation[(q2, i2, b2)],
                            )
    init = tuple((q1, q2) for q1 in e1.initial for q2 in e2.initial)
    env = Environment(
        name=f"{e1.name}x{e2.name}",
        states=states,
        external_inputs=ext_in,
        external_outputs=ext_out,
        interface_inputs=int_in,
        interface_outputs=int_out,
        transition=transition,
        interface_output=interface_output,
        observation=observation,
        initial=init,
    )
    validate_environment(env)
    return env


def product_layered_transducers(
    l1: LayeredTransducer,
    l2: LayeredTransducer,
) -> LayeredTransducer:
    """Layerwise product of two layered transducers with the same horizon."""
    validate_layered(l1)
    validate_layered(l2)
    if l1.horizon != l2.horizon:
        raise ValueError("layered transducers must share horizon")
    T = l1.horizon
    layers = tuple(
        tuple((u1, u2) for u1 in l1.layers[t] for u2 in l2.layers[t])
        for t in range(T + 1)
    )
    inputs = tuple((a1, a2) for a1 in l1.inputs for a2 in l2.inputs)
    outputs = tuple((b1, b2) for b1 in l1.outputs for b2 in l2.outputs)
    transition: dict[tuple[int, Hashable, Hashable], Hashable] = {}
    output: dict[tuple[int, Hashable, Hashable], Hashable] = {}
    for t in range(T):
        for u1 in l1.layers[t]:
            for u2 in l2.layers[t]:
                for a1 in l1.inputs:
                    for a2 in l2.inputs:
                        transition[(t, (u1, u2), (a1, a2))] = (
                            l1.transition[(t, u1, a1)],
                            l2.transition[(t, u2, a2)],
                        )
                        output[(t, (u1, u2), (a1, a2))] = (
                            l1.output[(t, u1, a1)],
                            l2.output[(t, u2, a2)],
                        )
    init = tuple((u1, u2) for u1 in l1.initial for u2 in l2.initial)
    trans = LayeredTransducer(
        name=f"{l1.name}x{l2.name}",
        inputs=inputs,
        outputs=outputs,
        layers=layers,
        transition=transition,
        output=output,
        initial=init,
    )
    validate_layered(trans)
    return trans


def replacement_from_singleton_state_quotient(
    region: MealyMachine,
    env: Environment,
) -> tuple[MealyMachine, dict[Hashable, Hashable]]:
    """Build an explicit arbitrary replacement R' from the product quotient.

    For a 1-state environment E (Q={q0}), every product state has the form
    (s,q0).  Minimize the coupled product M=R x E over its reachable states
    and use its quotient classes as R' states.  On an emitted interface input
    a=omega(q0,i) choose the interface output of a representative R state; on
    unemitted interface inputs choose arbitrary defined transitions/outputs.
    This constructs the minimal arbitrary replacement when Q is a singleton
    (see notes.md Theorem 4).
    """
    validate_machine(region)
    validate_environment(env)
    if len(env.states) != 1:
        raise ValueError("singleton-state quotient construction needs |Q|=1")
    q0 = env.states[0]
    if tuple(env.initial) != (q0,):
        raise ValueError("singleton environment must be initial in its only state")
    product = couple(region, env)
    minim = minimize_mealy(product, initial=product.initial, restrict_reachable=True)
    class_of = minim.class_of
    # reachable product states per class
    representative: dict[int, Hashable] = {}
    for (s, q), cid in class_of.items():
        if q == q0 and cid not in representative:
            representative[cid] = s
    # map each interface input a to one external input lifting it (if any)
    lift: dict[Hashable, Hashable] = {}
    for i in env.external_inputs:
        a = env.interface_output[(q0, i)]
        lift.setdefault(a, i)
    transitions: dict[tuple[int, Hashable], int] = {}
    outputs: dict[tuple[int, Hashable], Hashable] = {}
    for cid in range(minim.state_count):
        s_rep = representative[cid]
        for a in region.inputs:
            if a in lift:
                i = lift[a]
                b = region.output[(s_rep, a)]
                outputs[(cid, a)] = b
                s_next = region.transition[(s_rep, a)]
                q_next = env.transition[(q0, i, b)]
                if (s_next, q_next) in class_of:
                    transitions[(cid, a)] = class_of[(s_next, q_next)]
                else:
                    transitions[(cid, a)] = 0
            else:
                # unemitted interface input: arbitrary total extension
                outputs[(cid, a)] = region.output[(s_rep, a)]
                transitions[(cid, a)] = 0
    init_map = {s0: class_of[(s0, q0)] for s0 in region.initial}
    initial_states = tuple(sorted(set(init_map.values())))
    replacement = MealyMachine(
        name=f"{region.name}/singleton-context-quotient",
        states=tuple(range(minim.state_count)),
        inputs=region.inputs,
        outputs=region.outputs,
        transition=transitions,
        output=outputs,
        initial=initial_states,
    )
    validate_machine(replacement)
    return replacement, init_map


def layered_replacement_coupled_counts(
    region: MealyMachine,
    env: Environment,
    replacement: LayeredTransducer,
    initial_map: Mapping[Hashable, Hashable],
) -> dict[str, Any]:
    """Coupled-reachable replacement state counts per layer and persistent bits."""
    validate_machine(region)
    validate_environment(env)
    validate_layered(replacement)
    for s0 in region.initial:
        if s0 not in initial_map:
            raise ValueError("initial_map must cover region initial states")
    T = replacement.horizon
    # BFS over (layer, layered_state, env_state); region state is not needed
    # for R' transition, only environment response to R' output b.
    current: set[tuple[Hashable, Hashable]] = set()
    for s0 in region.initial:
        u0 = initial_map[s0]
        for q0 in env.initial:
            current.add((u0, q0))
    counts: list[int] = []
    for t in range(T + 1):
        counts.append(len({u for (u, q) in current}))
        if t == T:
            break
        nxt: set[tuple[Hashable, Hashable]] = set()
        for (u, q) in current:
            for i in env.external_inputs:
                a = env.interface_output[(q, i)]
                b = replacement.output[(t, u, a)]
                u_next = replacement.transition[(t, u, a)]
                q_next = env.transition[(q, i, b)]
                nxt.add((u_next, q_next))
        current = nxt
    max_count = max(counts) if counts else 0
    return {
        "layer_counts": counts,
        "max_layer_states": max_count,
        "persistent_bits": ceil_log2(max_count) if max_count > 1 else 0,
        "table_states": sum(counts),
    }


def layered_from_stationary_replacement(
    region: MealyMachine,
    replacement: MealyMachine,
    horizon: int,
) -> LayeredTransducer:
    """View a stationary replacement R' as a horizon-T layered transducer.

    Layers 0..T-1 have the states of replacement; layer T is one terminal sink.
    """
    if replacement.inputs != region.inputs or replacement.outputs != region.outputs:
        raise ValueError("replacement must share interface alphabets/order")
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    sink = "__terminal__"
    layers = tuple(
        (tuple(replacement.states) if t < horizon else (sink,))
        for t in range(horizon + 1)
    )
    layers = tuple(tuple(layer) for layer in layers)
    transitions: dict[tuple[int, Hashable, Hashable], Hashable] = {}
    outputs: dict[tuple[int, Hashable, Hashable], Hashable] = {}
    for t in range(horizon):
        for u in replacement.states:
            for a in replacement.inputs:
                outputs[(t, u, a)] = replacement.output[(u, a)]
                transitions[(t, u, a)] = (
                    replacement.transition[(u, a)] if t + 1 < horizon else sink
                )
    trans = LayeredTransducer(
        name=f"{replacement.name}/as-layered-{horizon}",
        inputs=replacement.inputs,
        outputs=replacement.outputs,
        layers=layers,
        transition=transitions,
        output=outputs,
        initial=tuple(replacement.initial),
    )
    validate_layered(trans)
    return trans
