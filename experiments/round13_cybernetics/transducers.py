"""Exact finite transducers and Round-9/11 cybernetic channel definitions.

A declared boundary transducer is a finite Mealy machine ``(Q, U, delta, lam)``
with state set ``Q``, input alphabet ``U = {0,..,2**n_in - 1}`` (one bit per
input port), output alphabet ``Y subset {0,..,2**n_out - 1}`` and declared
initial set ``S subset Q`` (default all states).  ``delta(q, u)`` is the next
state and ``lam(q, u)`` the output emitted on the transition.  The output
trace on input word ``z_1..z_m`` from state ``q`` is
``[lam(q, z_1), lam(delta(q, z_1), z_2), ...]``.

Operational cybernetic notions (exact finite decisions over all finite input
words, Round-9 object theory D3):

- **Sensor channel** for input port ``p``: exists ``q in S``, inputs ``u, u'``
  differing only at port ``p`` and a finite common continuation ``w`` such that
  the output traces from ``(q, u w)`` and ``(q, u' w)`` differ.  Decided by a
  breadth-first search in the state-pair graph.  ``differ_step`` is the
  0-indexed output position of the first difference (0 = immediate output,
  >= 1 = delayed by that many continuation steps).
- **Actuator / state-controlled output port** ``p``: output bit ``p`` depends
  on the state (exists ``q != q'`` and ``u`` with different bit).  Output ports
  that depend on the input but never on the state are ``feedthrough``; ports
  depending on neither are ``constant``.
- **Memory beyond immediate I/O**: ``q_io`` = number of distinct one-step
  input->output signatures ``(lam(q, u))_{u in U}``; ``q_eventual`` = number of
  behavioural equivalence classes of the exact Mealy minimization.  Hidden
  memory iff ``q_eventual > q_io``.
- **Environmental dependency** of a declared accepting mode ``A`` under a
  background input ``b``: forward invariance of ``A`` under ``b``, per-port
  single-bit perturbations leaving ``A``, and the minimum Hamming weight of an
  input perturbation ``u XOR b`` pushing some state in ``A`` out of ``A``.

All arithmetic is exact finite enumeration / BFS; no floating point is used.
"""

from __future__ import annotations

from collections import deque
from itertools import product
from math import log2
from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple


def ceil_log2(q: int) -> int:
    if q <= 1:
        return 0
    n = 0
    while (1 << n) < q:
        n += 1
    return n


class Transducer:
    """Finite Mealy transducer with integer bit-mask input/output alphabets."""

    def __init__(
        self,
        states: Sequence[int],
        n_in_ports: int,
        n_out_ports: int,
        transition: Dict[Tuple[int, int], int],
        output: Dict[Tuple[int, int], int],
        initial: Optional[Iterable[int]] = None,
    ) -> None:
        self.states: Tuple[int, ...] = tuple(sorted(states))
        self.inputs: Tuple[int, ...] = tuple(range(1 << n_in_ports))
        self.n_in_ports = n_in_ports
        self.n_out_ports = n_out_ports
        self.transition = dict(transition)
        self.output = dict(output)
        self.initial: FrozenSet[int] = frozenset(
            self.states if initial is None else initial
        )
        for q in self.states:
            for u in self.inputs:
                if (q, u) not in self.transition:
                    raise ValueError(f"missing transition ({q},{u})")
                if (q, u) not in self.output:
                    raise ValueError(f"missing output ({q},{u})")
                if self.transition[(q, u)] not in self.states:
                    raise ValueError("transition leaves declared state set")

    def next_state(self, q: int, u: int) -> int:
        return self.transition[(q, u)]

    def emit(self, q: int, u: int) -> int:
        return self.output[(q, u)]

    def output_bit(self, y: int, port: int) -> int:
        return (y >> port) & 1


def mealy_from_moore(
    states: Sequence[int],
    n_in_ports: int,
    n_out_ports: int,
    transition: Dict[Tuple[int, int], int],
    readout: Dict[int, int],
    initial: Optional[Iterable[int]] = None,
) -> Transducer:
    """Mealy machine whose output on a transition is the current Moore readout."""
    inputs = range(1 << n_in_ports)
    output = {(q, u): readout[q] for q in states for u in inputs}
    return Transducer(states, n_in_ports, n_out_ports, transition, output, initial)


def trace(machine: Transducer, q: int, seq: Sequence[int]) -> List[int]:
    """Emitted output trace on the input sequence ``seq`` starting at ``q``."""
    tr: List[int] = []
    cur = q
    for z in seq:
        tr.append(machine.emit(cur, z))
        cur = machine.next_state(cur, z)
    return tr


# ---------------------------------------------------------------------------
# Canonical control transducers (Round-9 D3 examples)
# ---------------------------------------------------------------------------


def feedthrough_machine() -> Transducer:
    """One state, output equals the single input bit (immediate sensing)."""
    transition = {(0, a): 0 for a in (0, 1)}
    output = {(0, a): a for a in (0, 1)}
    return Transducer([0], 1, 1, transition, output)


def delay2_memory_machine() -> Transducer:
    """States ``(v, h)``; ``y = v``; ``(v', h') = (h, a)`` (delay-2 memory)."""
    states = [0, 1, 2, 3]  # state int = v | (h << 1)
    transition: Dict[Tuple[int, int], int] = {}
    readout: Dict[int, int] = {}
    for s in states:
        v = s & 1
        h = (s >> 1) & 1
        readout[s] = v
        for a in (0, 1):
            transition[(s, a)] = h | (a << 1)
    return mealy_from_moore(states, 1, 1, transition, readout)


def latch_accumulator_machine() -> Transducer:
    """States ``s``; ``y = s``; ``s' = s OR a`` (delayed-1 sensor, no memory)."""
    states = [0, 1]
    transition = {(s, a): s | a for s in states for a in (0, 1)}
    readout = {s: s for s in states}
    return mealy_from_moore(states, 1, 1, transition, readout)


# ---------------------------------------------------------------------------
# Exact sensor / actuator / memory / environment reports
# ---------------------------------------------------------------------------


def sensor_channels(machine: Transducer) -> Dict[str, Dict[str, object]]:
    """Exact sensor decision per input port via BFS in the state-pair graph."""
    report: Dict[str, Dict[str, object]] = {}
    for port in range(machine.n_in_ports):
        bit = 1 << port
        best: Optional[Dict[str, object]] = None
        seeds: List[Tuple[int, int, int, int, Tuple[int, ...], Tuple[int, ...]]] = []
        for q in sorted(machine.initial):
            for u in machine.inputs:
                if u & bit:
                    continue
                u2 = u | bit
                if machine.emit(q, u) != machine.emit(q, u2):
                    candidate = {
                        "is_sensor": True,
                        "differ_step": 0,
                        "witness": {
                            "state": q,
                            "u": u,
                            "u_prime": u2,
                            "continuation": [],
                            "trace_u": trace(machine, q, [u]),
                            "trace_u_prime": trace(machine, q, [u2]),
                        },
                    }
                    if best is None or candidate["differ_step"] < best["differ_step"]:
                        best = candidate
                else:
                    seeds.append(
                        (
                            machine.next_state(q, u),
                            machine.next_state(q, u2),
                            q,
                            u,
                            (u,),
                            (u2,),
                        )
                    )
        if best is not None and best["differ_step"] == 0:
            report[str(port)] = best
            continue
        visited: Set[Tuple[int, int]] = set()
        queue: deque = deque()
        for q1, q2, q0, u, seq1, seq2 in seeds:
            if (q1, q2) not in visited:
                visited.add((q1, q2))
                queue.append((q1, q2, q0, seq1, seq2, 1))
        while queue:
            q1, q2, q0, seq1, seq2, depth = queue.popleft()
            if best is not None and depth > best["differ_step"]:
                break
            for z in machine.inputs:
                if machine.emit(q1, z) != machine.emit(q2, z):
                    s1 = list(seq1) + [z]
                    s2 = list(seq2) + [z]
                    candidate = {
                        "is_sensor": True,
                        "differ_step": depth,
                        "witness": {
                            "state": q0,
                            "u": s1[0],
                            "u_prime": s2[0],
                            "continuation": s1[1:],
                            "trace_u": trace(machine, q0, s1),
                            "trace_u_prime": trace(machine, q0, s2),
                        },
                    }
                    if best is None or candidate["differ_step"] < best["differ_step"]:
                        best = candidate
                else:
                    np = (machine.next_state(q1, z), machine.next_state(q2, z))
                    if np not in visited:
                        visited.add(np)
                        queue.append(
                            (
                                np[0],
                                np[1],
                                q0,
                                tuple(list(seq1) + [z]),
                                tuple(list(seq2) + [z]),
                                depth + 1,
                            )
                        )
        if best is None:
            best = {"is_sensor": False, "differ_step": None, "witness": None}
        report[str(port)] = best
    return report


def actuator_channels(machine: Transducer) -> Dict[str, Dict[str, object]]:
    """Exact classification of each output port (state/feedthrough/constant)."""
    report: Dict[str, Dict[str, object]] = {}
    for port in range(machine.n_out_ports):
        state_witness = None
        for q in sorted(machine.initial):
            for q2 in sorted(machine.initial):
                if q == q2:
                    continue
                for u in machine.inputs:
                    if machine.output_bit(machine.emit(q, u), port) != machine.output_bit(
                        machine.emit(q2, u), port
                    ):
                        state_witness = {"q": q, "q_prime": q2, "u": u}
                        break
                if state_witness:
                    break
            if state_witness:
                break
        input_witness = None
        for q in sorted(machine.initial):
            for u in machine.inputs:
                for u2 in machine.inputs:
                    if machine.output_bit(machine.emit(q, u), port) != machine.output_bit(
                        machine.emit(q, u2), port
                    ):
                        input_witness = {"q": q, "u": u, "u_prime": u2}
                        break
                if input_witness:
                    break
            if input_witness:
                break
        if state_witness:
            kind = "state_controlled"
        elif input_witness:
            kind = "feedthrough"
        else:
            kind = "constant"
        report[str(port)] = {
            "kind": kind,
            "state_dependent": state_witness is not None,
            "input_dependent": input_witness is not None,
            "state_witness": state_witness,
            "input_witness": input_witness,
        }
    return report


def minimize_mealy(machine: Transducer) -> Dict[str, object]:
    """Exact behavioural minimization of a finite Mealy machine."""
    # initial partition by one-step output signature
    sig_to_block: Dict[Tuple[int, ...], int] = {}
    block_of: Dict[int, int] = {}
    for q in machine.states:
        sig = tuple(machine.emit(q, u) for u in machine.inputs)
        if sig not in sig_to_block:
            sig_to_block[sig] = len(sig_to_block)
        block_of[q] = sig_to_block[sig]
    while True:
        new_sig_to_block: Dict[Tuple, int] = {}
        new_block_of: Dict[int, int] = {}
        for q in machine.states:
            sig = (
                tuple(machine.emit(q, u) for u in machine.inputs),
                tuple(block_of[machine.next_state(q, u)] for u in machine.inputs),
            )
            if sig not in new_sig_to_block:
                new_sig_to_block[sig] = len(new_sig_to_block)
            new_block_of[q] = new_sig_to_block[sig]
        if len(new_sig_to_block) == len(sig_to_block):
            block_of = new_block_of
            break
        block_of = new_block_of
        sig_to_block = new_sig_to_block
    classes: Dict[int, List[int]] = {}
    for q, b in block_of.items():
        classes.setdefault(b, []).append(q)
    return {
        "class_of": block_of,
        "classes": {str(b): sorted(v) for b, v in sorted(classes.items())},
        "q_eventual": len(classes),
        "blocks_are_contiguous": sorted(classes.keys()) == list(range(len(classes))),
    }


def _trace_signature_horizon(
    machine: Transducer, q: int, horizon: int, cache: Dict[Tuple[int, int], Tuple]
) -> Tuple:
    """Signature of output traces of all input words of length <= horizon."""
    if horizon <= 0:
        return ()
    key = (q, horizon)
    if key in cache:
        return cache[key]
    sig = tuple(
        (
            machine.emit(q, u),
            _trace_signature_horizon(
                machine, machine.next_state(q, u), horizon - 1, cache
            ),
        )
        for u in machine.inputs
    )
    cache[key] = sig
    return sig


def memory_report(machine: Transducer, horizon_cap: int = 3) -> Dict[str, object]:
    """q_io vs q_eventual plus finite-horizon class counts."""
    io_sigs = {
        q: tuple(machine.emit(q, u) for u in machine.inputs) for q in machine.states
    }
    q_io = len(set(io_sigs.values()))
    minimization = minimize_mealy(machine)
    q_eventual = minimization["q_eventual"]
    finite_horizon: Dict[str, int] = {}
    cache: Dict[Tuple[int, int], Tuple] = {}
    for h in range(1, horizon_cap + 1):
        sigs = {
            _trace_signature_horizon(machine, q, h, cache) for q in machine.states
        }
        finite_horizon[str(h)] = len(sigs)
    return {
        "q_io_signature_classes": q_io,
        "q_eventual": q_eventual,
        "state_bits_eventual": ceil_log2(q_eventual),
        "state_bits_io": ceil_log2(q_io),
        "excess_memory_bits": ceil_log2(q_eventual) - ceil_log2(q_io),
        "hidden_memory": q_eventual > q_io,
        "finite_horizon_classes": finite_horizon,
        "minimization": minimization,
    }


def environment_dependency_report(
    machine: Transducer,
    accepting_states: Iterable[int],
    background_input: int,
) -> Dict[str, object]:
    """Invariance and minimum boundary perturbation out of a declared mode."""
    A = set(accepting_states)
    inv_violations = [
        {"state": q, "next_state": machine.next_state(q, background_input)}
        for q in sorted(A)
        if machine.next_state(q, background_input) not in A
    ]
    single_port_reports: Dict[str, Dict[str, object]] = {}
    for port in range(machine.n_in_ports):
        u = background_input ^ (1 << port)
        witnesses = [
            {
                "state": q,
                "input": u,
                "next_state": machine.next_state(q, u),
                "changed_ports": [port],
            }
            for q in sorted(A)
            if machine.next_state(q, u) not in A
        ]
        single_port_reports[str(port)] = {
            "input": u,
            "pushes_out": len(witnesses) > 0,
            "witnesses": witnesses[:2],
        }
    min_weight = None
    min_witnesses: List[Dict[str, object]] = []
    for u in machine.inputs:
        w = bin(u ^ background_input).count("1")
        witnesses = [
            q for q in sorted(A) if machine.next_state(q, u) not in A
        ]
        if witnesses:
            if min_weight is None or w < min_weight:
                min_weight = w
                min_witnesses = [
                    {
                        "state": q,
                        "input": u,
                        "next_state": machine.next_state(q, u),
                        "changed_ports": [
                            p
                            for p in range(machine.n_in_ports)
                            if ((u ^ background_input) >> p) & 1
                        ],
                    }
                    for q in witnesses
                ]
            elif w == min_weight:
                for q in witnesses:
                    min_witnesses.append(
                        {
                            "state": q,
                            "input": u,
                            "next_state": machine.next_state(q, u),
                            "changed_ports": [
                                p
                                for p in range(machine.n_in_ports)
                                if ((u ^ background_input) >> p) & 1
                            ],
                        }
                    )
    return {
        "accepting_states": sorted(A),
        "background_input": background_input,
        "invariant_under_background": len(inv_violations) == 0,
        "invariance_violations": inv_violations,
        "single_port_perturbations": single_port_reports,
        "min_perturbation_hamming_weight": min_weight,
        "min_perturbation_witnesses": min_witnesses[:4],
        "min_perturbation_witness_count": len(min_witnesses),
    }


def regulation_policy_search(
    machine: Transducer,
    readout: Dict[int, int],
    accepting_states: Iterable[int],
    k_enter: int,
    policy_cap: int = 100000,
) -> Dict[str, object]:
    """Exhaustive deterministic policy search over output->input controllers.

    The controller observes ``y = readout(q)`` and applies ``u = pi(y)``.  A
    policy is valid iff (i) the accepting mode ``A`` is forward invariant under
    the closed loop and (ii) every state enters ``A`` within ``k_enter`` closed
    loop steps.
    """
    outputs = sorted(set(readout.values()))
    inputs = machine.inputs
    A = set(accepting_states)
    states = list(machine.states)
    space_size = len(inputs) ** len(outputs)
    valid_policies: List[Tuple[int, ...]] = []
    enumerated = 0
    if space_size <= policy_cap:
        for pi in product(inputs, repeat=len(outputs)):
            enumerated += 1
            pmap = dict(zip(outputs, pi))
            ok = True
            for q in A:
                if machine.next_state(q, pmap[readout[q]]) not in A:
                    ok = False
                    break
            if not ok:
                continue
            for q in states:
                cur = q
                for _ in range(k_enter):
                    if cur in A:
                        break
                    cur = machine.next_state(cur, pmap[readout[cur]])
                if cur not in A:
                    ok = False
                    break
            if ok:
                valid_policies.append(tuple(pi))
    first = valid_policies[0] if valid_policies else None
    certificate = None
    if first is not None:
        pmap = dict(zip(outputs, first))
        state_table = {}
        for q in states:
            cur = q
            steps = 0
            while cur not in A and steps <= k_enter:
                cur = machine.next_state(cur, pmap[readout[cur]])
                steps += 1
            state_table[str(q)] = {
                "readout": readout[q],
                "input": pmap[readout[q]],
                "next_state": machine.next_state(q, pmap[readout[q]]),
                "enters_A_in_steps": steps if cur in A else None,
            }
        invariant_checks = [
            {
                "state": q,
                "next_state": machine.next_state(q, pmap[readout[q]]),
                "in_A": machine.next_state(q, pmap[readout[q]]) in A,
            }
            for q in sorted(A)
        ]
        certificate = {
            "policy_outputs": outputs,
            "policy_inputs": list(first),
            "policy_map": {str(y): u for y, u in zip(outputs, first)},
            "state_table": state_table,
            "invariance_checks": invariant_checks,
            "all_invariant": all(c["in_A"] for c in invariant_checks),
            "all_enter_within_k": all(
                row["enters_A_in_steps"] is not None for row in state_table.values()
            ),
        }
    constant_valid = [
        u
        for u in inputs
        if tuple([u] * len(outputs)) in valid_policies
    ]
    return {
        "output_space": outputs,
        "input_space": list(inputs),
        "policy_space_size": space_size,
        "policy_cap": policy_cap,
        "policies_enumerated": enumerated,
        "valid_policy_count": len(valid_policies),
        "valid_constant_inputs_without_sensing": constant_valid,
        "first_valid_policy": certificate,
        "search_exhaustive": space_size <= policy_cap,
    }
