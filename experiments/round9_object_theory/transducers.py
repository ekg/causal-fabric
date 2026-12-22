"""Exact finite deterministic Mealy transducers, minimization, and cost profiles.

Conventions
-----------
A Mealy transducer ``T`` has:
  - states ``0 .. n_states-1``;
  - input ports ``input_ports`` length ``n_in``; input symbols are ints ``u``
    with port ``i`` bit ``(u >> i) & 1``;
  - output ports ``output_ports`` length ``n_out``; output symbols are ints
    ``y`` with port ``i`` bit ``(y >> i) & 1``;
  - ``delta[q][u] -> q'`` and ``lam[q][u] -> y`` (output emitted on the
    transition consuming ``u``);
  - declared initial-state set ``initial`` (subset of states, default all).

Finite-horizon behavior: for ``h >= 0`` define ``~_h`` on states by
``q ~_0 q'`` always, and ``q ~_h q'`` iff for all inputs ``u``:
``lam(q,u) == lam(q',u)`` and ``delta(q,u) ~_{h-1} delta(q',u)``.
The eventual behavior ``~_inf`` is the stable partition under this refinement
(computed in finitely many steps; finite deterministic Mealy machines).

All computations are exact integer/Boolean arithmetic.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


def ceil_log2(n: int) -> int:
    """Exact ceil(log2(n)) for integer n >= 1 (0 for n <= 1)."""
    if n <= 1:
        return 0
    return (n - 1).bit_length()


@dataclass(frozen=True)
class Mealy:
    n_states: int
    input_ports: Tuple[str, ...]
    output_ports: Tuple[str, ...]
    delta: Tuple[Tuple[int, ...], ...]
    lam: Tuple[Tuple[int, ...], ...]
    initial: Tuple[int, ...]

    @property
    def n_in(self) -> int:
        return len(self.input_ports)

    @property
    def n_out(self) -> int:
        return len(self.output_ports)

    @property
    def n_inputs(self) -> int:
        return 1 << self.n_in


def make_mealy(
    n_states: int,
    input_ports: Sequence[str],
    output_ports: Sequence[str],
    delta: Sequence[Sequence[int]],
    lam: Sequence[Sequence[int]],
    initial: Optional[Iterable[int]] = None,
) -> Mealy:
    n_inputs = 1 << len(input_ports)
    d = tuple(tuple(int(x) for x in row) for row in delta)
    l = tuple(tuple(int(x) for x in row) for row in lam)
    if len(d) != n_states or len(l) != n_states:
        raise ValueError("delta/lam row count must equal n_states")
    for row in d:
        if len(row) != n_inputs:
            raise ValueError("delta row length must equal 2**n_in")
        if any(not (0 <= x < n_states) for x in row):
            raise ValueError("delta target out of range")
    for row in l:
        if len(row) != n_inputs:
            raise ValueError("lam row length must equal 2**n_in")
        if any(x < 0 for x in row):
            raise ValueError("negative output symbol")
    if initial is None:
        init = tuple(range(n_states))
    else:
        seen = set()
        ordered: List[int] = []
        for x in initial:
            xi = int(x)
            if xi not in seen:
                seen.add(xi)
                ordered.append(xi)
        init = tuple(ordered)
        if any(not (0 <= x < n_states) for x in init):
            raise ValueError("initial state out of range")
    return Mealy(
        n_states=n_states,
        input_ports=tuple(input_ports),
        output_ports=tuple(output_ports),
        delta=d,
        lam=l,
        initial=init,
    )


def _canonical_partition(signatures: Sequence[Any]) -> Tuple[int, ...]:
    mapping: Dict[Any, int] = {}
    out: List[int] = []
    for sig in signatures:
        if sig not in mapping:
            mapping[sig] = len(mapping)
        out.append(mapping[sig])
    return tuple(out)


def num_classes(partition: Sequence[int]) -> int:
    return len(set(partition))


def refine_once(T: Mealy, classes: Sequence[int]) -> Tuple[int, ...]:
    sigs = []
    U = T.n_inputs
    for q in range(T.n_states):
        lam_sig = tuple(T.lam[q][u] for u in range(U))
        nxt_sig = tuple(classes[T.delta[q][u]] for u in range(U))
        sigs.append((lam_sig, nxt_sig))
    return _canonical_partition(sigs)


def partition_at_depth(T: Mealy, horizon: int) -> Tuple[Tuple[int, ...], int]:
    """Return (~_horizon partition, depth at which it stabilized <= horizon)."""
    if horizon < 0:
        raise ValueError("horizon >= 0 required")
    classes = tuple(0 for _ in range(T.n_states))
    depth = 0
    while depth < horizon:
        new = refine_once(T, classes)
        depth += 1
        if num_classes(new) == num_classes(classes):
            return new, depth
        classes = new
    return classes, depth


def eventual_partition(T: Mealy) -> Tuple[Tuple[int, ...], int]:
    """Stable ~_inf partition and number of refinement rounds used."""
    classes = tuple(0 for _ in range(T.n_states))
    rounds = 0
    while rounds <= T.n_states:
        new = refine_once(T, classes)
        rounds += 1
        if num_classes(new) == num_classes(classes):
            return new, rounds
        classes = new
    raise RuntimeError("refinement did not stabilize")


def quotient_machine(T: Mealy, partition: Sequence[int]) -> Mealy:
    """Behavioral quotient for a congruence partition (e.g. eventual partition)."""
    k = num_classes(partition)
    reps: List[int] = []
    for c in range(k):
        reps.append(min(q for q in range(T.n_states) if partition[q] == c))
    U = T.n_inputs
    delta = []
    lam = []
    for c, q in enumerate(reps):
        drow = []
        lrow = []
        for u in range(U):
            q2 = T.delta[q][u]
            for qq in range(T.n_states):
                if partition[qq] == c:
                    if partition[T.delta[qq][u]] != partition[q2]:
                        raise ValueError("partition is not a transition congruence")
                    if T.lam[qq][u] != T.lam[q][u]:
                        raise ValueError("partition is not an output congruence")
            drow.append(partition[q2])
            lrow.append(T.lam[q][u])
        delta.append(drow)
        lam.append(lrow)
    init = tuple(sorted({partition[q] for q in T.initial}))
    return make_mealy(k, T.input_ports, T.output_ports, delta, lam, init)


def output_is_state_only(T: Mealy) -> bool:
    U = T.n_inputs
    return all(len(set(T.lam[q])) == 1 for q in range(T.n_states))


def trace(T: Mealy, q: int, word: Sequence[int]) -> List[int]:
    out: List[int] = []
    s = q
    for u in word:
        out.append(T.lam[s][u])
        s = T.delta[s][u]
    return out


def behavior_tree(T: Mealy, q: int, horizon: int) -> Tuple[Any, ...]:
    """Canonical depth-horizon response tree for Mealy state q."""
    memo: Dict[Tuple[int, int], Tuple[Any, ...]] = {}

    def rec(s: int, h: int) -> Tuple[Any, ...]:
        if h == 0:
            return ()
        key = (s, h)
        if key in memo:
            return memo[key]
        res = tuple(
            (T.lam[s][u], rec(T.delta[s][u], h - 1))
            for u in range(T.n_inputs)
        )
        memo[key] = res
        return res

    return rec(q, horizon)


def behavior_trees(T: Mealy, horizon: int) -> Tuple[Tuple[Any, ...], ...]:
    return tuple(behavior_tree(T, q, horizon) for q in T.initial)


def behavioral_equivalent(
    T1: Mealy,
    T2: Mealy,
    horizon: Optional[int] = None,
    mode: str = "set",
) -> bool:
    """Exact finite-horizon behavioral equality.

    mode="set": set of response trees over declared initial states (unindexed).
    mode="indexed": ordered tuple of response trees over declared initial states.
    Default horizon = n1 + n2 + 1 is a sufficient distinguishing bound for
    finite deterministic Mealy machines.
    """
    if T1.n_in != T2.n_in or T1.n_out != T2.n_out:
        return False
    if horizon is None:
        horizon = T1.n_states + T2.n_states + 1
    trees1 = behavior_trees(T1, horizon)
    trees2 = behavior_trees(T2, horizon)
    if mode == "set":
        return set(trees1) == set(trees2)
    if mode == "indexed":
        return trees1 == trees2
    raise ValueError("mode must be 'set' or 'indexed'")


def distinguishing_word(T: Mealy, q: int, q2: int) -> Dict[str, Any]:
    """Shortest input word distinguishing Mealy states q and q2 (exact BFS)."""
    if q == q2:
        return {"distinguishable": False, "word": None}
    U = T.n_inputs
    for u in range(U):
        if T.lam[q][u] != T.lam[q2][u]:
            word = (u,)
            return {
                "distinguishable": True,
                "word": [u],
                "outputs_a": trace(T, q, word),
                "outputs_b": trace(T, q2, word),
            }
    seen = {(q, q2)}
    queue: deque = deque([(q, q2, ())])
    while queue:
        a, b, w = queue.popleft()
        for u in range(U):
            if T.lam[a][u] != T.lam[b][u]:
                word = w + (u,)
                return {
                    "distinguishable": True,
                    "word": list(word),
                    "outputs_a": trace(T, q, word),
                    "outputs_b": trace(T, q2, word),
                }
        for u in range(U):
            na, nb = T.delta[a][u], T.delta[b][u]
            if (na, nb) not in seen:
                seen.add((na, nb))
                queue.append((na, nb, w + (u,)))
    return {"distinguishable": False, "word": None}


PROFILE_COMPONENTS = (
    "q",
    "state_bits",
    "clock_bits",
    "input_bits_per_step",
    "output_bits_per_step",
    "transition_entries",
    "program_bits",
)


def cost_profile(
    T: Mealy,
    horizon: Optional[int] = None,
    clock_bits: int = 0,
) -> Dict[str, Any]:
    """Exact cost tuple of the minimized realization under a declared encoding.

    Encoding: state-indexed transition table of q * 2**n_in target state
    indices of ceil(log2 q) bits each; outputs stored per state when the output
    is state-only (Moore readout), else per (state, input) table entry.
    No scalar total is collapsed; compare componentwise.
    """
    if horizon is None:
        part, rounds = eventual_partition(T)
        part_kind = "eventual"
    else:
        part, _ = partition_at_depth(T, horizon)
        rounds = horizon
        part_kind = horizon
    q = num_classes(part)
    state_bits = ceil_log2(q)
    entries = q * T.n_inputs
    state_only = output_is_state_only(T)
    if state_only:
        out_table_bits = q * T.n_out
        out_encoding = "state"
    else:
        out_table_bits = entries * T.n_out
        out_encoding = "transition"
    program_bits = entries * state_bits + out_table_bits
    return {
        "partition": part_kind,
        "refinement_rounds": rounds,
        "q": q,
        "state_bits": state_bits,
        "clock_bits": int(clock_bits),
        "input_bits_per_step": T.n_in,
        "output_bits_per_step": T.n_out,
        "interface_bits_per_step": T.n_in + T.n_out,
        "transition_entries": entries,
        "output_table_bits": out_table_bits,
        "output_encoding": out_encoding,
        "program_bits": program_bits,
    }


def compare_profiles(p1: Dict[str, Any], p2: Dict[str, Any]) -> str:
    """Componentwise comparison of two declared economy profiles."""
    v1 = [p1[k] for k in PROFILE_COMPONENTS]
    v2 = [p2[k] for k in PROFILE_COMPONENTS]
    le12 = all(a <= b for a, b in zip(v1, v2))
    le21 = all(b <= a for a, b in zip(v1, v2))
    strict12 = le12 and any(a < b for a, b in zip(v1, v2))
    strict21 = le21 and any(b < a for a, b in zip(v1, v2))
    if strict12 and not strict21:
        return "p1_dominates"
    if strict21 and not strict12:
        return "p2_dominates"
    if le12 and le21:
        return "equal"
    return "incomparable"


def pareto_minimal_indices(profiles: Sequence[Dict[str, Any]]) -> List[int]:
    """Indices not strictly dominated componentwise by any other profile."""
    keep: List[int] = []
    for i, pi in enumerate(profiles):
        dominated = False
        for j, pj in enumerate(profiles):
            if i == j:
                continue
            if compare_profiles(pj, pi) == "p1_dominates":
                dominated = True
                break
        if not dominated:
            keep.append(i)
    return keep


def layered_cost(
    layers: Sequence[Dict[str, Any]],
    clock_bits: Optional[int] = None,
) -> Dict[str, Any]:
    """Exact backward minimization and cost for a finite-horizon layered system.

    Each layer t has keys:
      states: iterable of hashable state ids
      out: dict state -> output symbol at time t
      trans: dict state -> dict input_symbol -> next_state (partial allowed)
      input_bits: declared interface input bits at time t
      output_bits: declared output bits observed at time t
    Behavioral equivalence at layer t compares output, input availability, and
    successor class for the same continuation input symbol.  The declared
    replacement class is phase-indexed with a clock of ceil(log2 h) bits
    unless clock_bits is given.
    """
    h = len(layers)
    if h == 0:
        raise ValueError("at least one layer required")
    cls_next: Optional[Dict[Any, int]] = None
    class_maps: List[Dict[Any, int]] = [{} for _ in range(h)]
    q_by_layer = [0] * h
    for t in reversed(range(h)):
        L = layers[t]
        states = list(L["states"])
        U = 1 << L["input_bits"]
        trans = L.get("trans", {})
        sigs = []
        for s in states:
            if t == h - 1:
                sigs.append((L["out"][s],))
            else:
                tr = trans.get(s, {})
                tail = []
                for u in range(U):
                    if u in tr:
                        tail.append(cls_next[tr[u]])
                    else:
                        tail.append(-1)
                sigs.append((L["out"][s], tuple(tail)))
        cmap = _canonical_partition(sigs)
        class_maps[t] = {s: c for s, c in zip(states, cmap)}
        q_by_layer[t] = num_classes(cmap)
        cls_next = class_maps[t]
    q_max = max(q_by_layer)
    state_bits = ceil_log2(q_max)
    if clock_bits is None:
        clock_bits = ceil_log2(h) if h > 1 else 0
    entries_by_layer = [
        q_by_layer[t] * (1 << layers[t]["input_bits"]) for t in range(h)
    ]
    out_table_bits_by_layer = [
        q_by_layer[t] * layers[t]["output_bits"] for t in range(h)
    ]
    transition_entries = sum(entries_by_layer)
    out_table_bits = sum(out_table_bits_by_layer)
    program_bits = (
        sum(entries_by_layer[t] * state_bits for t in range(h)) + out_table_bits
    )
    return {
        "q_by_layer": q_by_layer,
        "q_max": q_max,
        "state_bits": state_bits,
        "clock_bits": int(clock_bits),
        "input_bits_by_layer": [L["input_bits"] for L in layers],
        "output_bits_by_layer": [L["output_bits"] for L in layers],
        "transition_entries_by_layer": entries_by_layer,
        "output_table_bits_by_layer": out_table_bits_by_layer,
        "transition_entries": transition_entries,
        "output_table_bits": out_table_bits,
        "program_bits": program_bits,
        "num_layers": h,
    }


def layered_profile_fields(cost: Dict[str, Any]) -> Dict[str, Any]:
    """Project a layered_cost result onto PROFILE_COMPONENTS keys."""
    return {
        "q": cost["q_max"],
        "state_bits": cost["state_bits"],
        "clock_bits": cost["clock_bits"],
        "input_bits_per_step": max(cost["input_bits_by_layer"]),
        "output_bits_per_step": max(cost["output_bits_by_layer"]),
        "transition_entries": cost["transition_entries"],
        "program_bits": cost["program_bits"],
    }


def sensor_channels(T: Mealy, initial: Optional[Sequence[int]] = None) -> Dict[str, Any]:
    """Exact sensor-channel extraction over all finite input words.

    Input port p is a sensor for declared initial set S iff there exist
    q in S and inputs u, u' differing only at p, and a finite continuation w
    such that the output traces of (q, u w) and (q, u' w) differ.
    Decided by exact BFS in the state-pair product (finite, exact).
    """
    S = tuple(T.initial if initial is None else sorted(set(initial)))
    U = T.n_inputs
    report: Dict[str, Any] = {}
    for p in range(T.n_in):
        found: Optional[Dict[str, Any]] = None
        for q in S:
            for u in range(U):
                u2 = u ^ (1 << p)
                if T.lam[q][u] != T.lam[q][u2]:
                    found = {
                        "initial_state": q,
                        "u": u,
                        "u_prime": u2,
                        "continuation": [],
                        "differ_step": 0,
                        "outputs_a": [T.lam[q][u]],
                        "outputs_b": [T.lam[q][u2]],
                        "immediate": True,
                    }
                    break
                a, b = T.delta[q][u], T.delta[q][u2]
                seen = {(a, b)}
                queue: deque = deque([(a, b, ())])
                while queue and found is None:
                    x, y, w = queue.popleft()
                    for v in range(U):
                        if T.lam[x][v] != T.lam[y][v]:
                            word = w + (v,)
                            wa = (u,) + word
                            wb = (u2,) + word
                            found = {
                                "initial_state": q,
                                "u": u,
                                "u_prime": u2,
                                "continuation": list(word),
                                "differ_step": len(word),
                                "outputs_a": trace(T, q, wa),
                                "outputs_b": trace(T, q, wb),
                                "immediate": False,
                            }
                            break
                    if found is not None:
                        break
                    for v in range(U):
                        nx, ny = T.delta[x][v], T.delta[y][v]
                        if (nx, ny) not in seen:
                            seen.add((nx, ny))
                            queue.append((nx, ny, w + (v,)))
                if found is not None:
                    break
            if found is not None:
                break
        report[T.input_ports[p]] = {
            "port_index": p,
            "is_sensor": found is not None,
            "witness": found,
        }
    return report


def _output_bit(T: Mealy, q: int, u: int, p: int) -> int:
    return (T.lam[q][u] >> p) & 1


def actuator_channels(T: Mealy, initial: Optional[Sequence[int]] = None) -> Dict[str, Any]:
    """Exact output-port classification: state_controlled / feedthrough / constant.

    Port p is state-controlled (an actuator under the declared definition) iff
    some q, q' in S and input u give different output bit p.  It is
    feedthrough iff the bit depends on u but never on q; constant otherwise.
    """
    S = tuple(T.initial if initial is None else sorted(set(initial)))
    U = T.n_inputs
    report: Dict[str, Any] = {}
    for p in range(T.n_out):
        state_witness = None
        for q in S:
            for q2 in S:
                for u in range(U):
                    if _output_bit(T, q, u, p) != _output_bit(T, q2, u, p):
                        state_witness = {"q": q, "q_prime": q2, "u": u}
                        break
                if state_witness is not None:
                    break
            if state_witness is not None:
                break
        input_witness = None
        for q in S:
            for u in range(U):
                for u2 in range(U):
                    if _output_bit(T, q, u, p) != _output_bit(T, q, u2, p):
                        input_witness = {"q": q, "u": u, "u_prime": u2}
                        break
                if input_witness is not None:
                    break
            if input_witness is not None:
                break
        dep_state = state_witness is not None
        dep_input = input_witness is not None
        if dep_state:
            cls = "state_controlled"
        elif dep_input:
            cls = "feedthrough"
        else:
            cls = "constant"
        report[T.output_ports[p]] = {
            "port_index": p,
            "classification": cls,
            "is_actuator": dep_state,
            "depends_on_state": dep_state,
            "depends_on_input": dep_input,
            "state_witness": state_witness,
            "input_witness": input_witness,
        }
    return report


def memory_report(
    T: Mealy,
    initial: Optional[Sequence[int]] = None,
    max_finite: int = 4,
) -> Dict[str, Any]:
    """Exact memory extraction: residual classes beyond immediate I/O.

    Immediate I/O signature of state q is the one-step input->output map
    (lambda(q,u))_{u in U}; its classes equal the ~_1 partition.  Memory
    beyond immediate I/O exists iff the eventual partition strictly refines
    ~_1; the witness pair shares the immediate I/O signature but has a finite
    distinguishing continuation.
    """
    S = tuple(T.initial if initial is None else sorted(set(initial)))
    U = T.n_inputs
    part_inf, rounds = eventual_partition(T)
    q_inf = num_classes(part_inf)
    io_sigs = [tuple(T.lam[q][u] for u in range(U)) for q in range(T.n_states)]
    q_io = len(set(io_sigs))
    witness = None
    S_sorted = sorted(S)
    for i, q in enumerate(S_sorted):
        for q2 in S_sorted[i + 1:]:
            if io_sigs[q] == io_sigs[q2] and part_inf[q] != part_inf[q2]:
                d = distinguishing_word(T, q, q2)
                witness = {
                    "q": q,
                    "q_prime": q2,
                    "same_io_signature": True,
                    "different_eventual_class": True,
                    "distinguishing_word": d["word"],
                    "outputs_a": d.get("outputs_a"),
                    "outputs_b": d.get("outputs_b"),
                }
                break
        if witness is not None:
            break
    finite = []
    for h in range(1, max_finite + 1):
        p, _ = partition_at_depth(T, h)
        finite.append({"horizon": h, "q": num_classes(p)})
    return {
        "q_io_signature_classes": q_io,
        "q_eventual": q_inf,
        "refinement_rounds": rounds,
        "state_bits_io": ceil_log2(q_io),
        "state_bits_eventual": ceil_log2(q_inf),
        "excess_memory_bits": ceil_log2(q_inf) - ceil_log2(q_io),
        "memory_beyond_io": witness is not None,
        "witness": witness,
        "q_by_horizon": finite,
    }


def periodic_classes(Tq: Mealy, input_symbol: int) -> List[int]:
    """States of a quotient machine lying on cycles under a fixed input."""
    n = Tq.n_states
    f = [Tq.delta[c][input_symbol] for c in range(n)]
    color = [0] * n
    on_cycle = set()
    for start in range(n):
        if color[start] != 0:
            continue
        path: List[int] = []
        pos: Dict[int, int] = {}
        x = start
        while color[x] == 0:
            color[x] = 1
            pos[x] = len(path)
            path.append(x)
            x = f[x]
        if color[x] == 1 and x in pos:
            for y in path[pos[x]:]:
                on_cycle.add(y)
        for y in path:
            color[y] = 2
    return sorted(on_cycle)


def persistent_report(
    T: Mealy,
    background_input: int = 0,
    zero_output: int = 0,
) -> Dict[str, Any]:
    """Exact persistent-mode classification under a fixed background input."""
    part, _ = eventual_partition(T)
    Tq = quotient_machine(T, part)
    cyc = periodic_classes(Tq, background_input)
    outputs = {str(c): Tq.lam[c][background_input] for c in cyc}
    nontrivial = any(Tq.lam[c][background_input] != zero_output for c in cyc)
    return {
        "background_input": background_input,
        "zero_output": zero_output,
        "q_eventual": Tq.n_states,
        "periodic_classes": cyc,
        "periodic_class_outputs": outputs,
        "nontrivial_persistent_mode": nontrivial,
    }


def environment_dependency_report(
    Tq: Mealy,
    accepting_classes: Sequence[int],
    background_input: int = 0,
) -> Dict[str, Any]:
    """Exact environmental-dependency extraction for a quotient machine.

    Accepting set A is a declared union of quotient classes (the persistent /
    object mode states).  Under background input b, report:
      - whether A is invariant under b;
      - which single input ports can individually push some q in A out of A;
      - the minimum Hamming weight of a boundary perturbation u xor b that
        pushes some q in A out of A, with witness.
    """
    A = set(int(c) for c in accepting_classes)
    U = Tq.n_inputs
    preserves = all(Tq.delta[c][background_input] in A for c in A)
    single: Dict[str, Any] = {}
    for p in range(Tq.n_in):
        witness = None
        u = background_input ^ (1 << p)
        for c in sorted(A):
            nxt = Tq.delta[c][u]
            if nxt not in A:
                witness = {"class": c, "u": u, "next_class": nxt}
                break
        single[Tq.input_ports[p]] = {
            "port_index": p,
            "is_essential_single_port": witness is not None,
            "witness": witness,
        }
    min_d = None
    min_witness = None
    for u in range(U):
        d = (u ^ background_input).bit_count()
        for c in sorted(A):
            nxt = Tq.delta[c][u]
            if nxt not in A:
                if min_d is None or d < min_d:
                    min_d = d
                    min_witness = {
                        "class": c,
                        "u": u,
                        "next_class": nxt,
                        "hamming_distance_from_background": d,
                        "changed_ports": [
                            Tq.input_ports[p]
                            for p in range(Tq.n_in)
                            if ((u ^ background_input) >> p) & 1
                        ],
                    }
                break
    return {
        "background_input": background_input,
        "accepting_classes": sorted(A),
        "background_preserves_mode": preserves,
        "single_port_tests": single,
        "single_port_essential_ports": [
            name for name, info in single.items() if info["is_essential_single_port"]
        ],
        "min_disrupting_hamming_distance": min_d,
        "min_disrupting_witness": min_witness,
    }
