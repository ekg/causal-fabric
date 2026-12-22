"""Independent attacks on clock-free definitions and explicit-clock recovery.

The checks are exact finite computations:

  * phase/delay chain family: layered free-clock q=1 (0 bits) versus
    time-invariant state count T (ceil log2 T bits), with exact pairwise
    incompatibility cliques and product-state phase conservation;
  * explicit-clock recovery: state-carried expansion (sum q_t states) and
    clock-port expansion (q states plus a T-phase clock cost), including the
    separate-encoding ceiling discrepancy;
  * exhaustive verification of layer-expansion constructions over all
    2-state one-input Mealy machines for small horizons;
  * algebraic-loop and handshake ambiguities in feedback composition;
  * blocking versus quiescence and finite-trace observability;
  * horizon/initial-state loopholes showing N_T depends on horizon and that
    horizon-bounded minimal replacements can be invalid at T+1.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Any, Mapping, Sequence

from .core import (
    Machine,
    ceil_log2,
    check_valid_with_map,
    layered_profile,
    reachable_layers,
    reachable_states_after_steps,
    residual,
    run_machine,
    situation_incompatibility_audit,
    words_over,
)


# ---------------------------------------------------------------------------
# Named machines and witnesses
# ---------------------------------------------------------------------------


def delay_chain_machine(k: int) -> Machine:
    """k-state chain outputting 0 for k-1 steps then 1 forever.

    With input alphabet singleton {0}, state s steps to min(s+1,k-1) and
    outputs 1 iff s=k-1.  At horizon k this is the phase-chain witness:
    layered q_t=1 at every layer while time-invariant minimum state count is k.
    Used at smaller horizons T<k it also exhibits the horizon loophole.
    """
    if k < 1:
        raise ValueError("k must be positive")
    states = tuple(range(k))
    delta = tuple((s, 0, min(s + 1, k - 1)) for s in states)
    lam = tuple((s, 0, 1 if s == k - 1 else 0) for s in states)
    return Machine(states=states, inputs=(0,), outputs=(0, 1), delta=delta, lam=lam, initial=(0,))


def repeat_first_input_machine() -> Machine:
    """3-state witness: y0(a)=a, y1(a,a')=a; layered q=2 (1 bit), N=3 (2 bits)."""
    states = (0, 1, 2)
    inputs = (0, 1)
    delta = []
    lam = []
    for a in inputs:
        delta.append((0, a, 1 if a == 0 else 2))
        lam.append((0, a, a))
    for a in inputs:
        delta.append((1, a, 1))
        lam.append((1, a, 0))
        delta.append((2, a, 2))
        lam.append((2, a, 1))
    return Machine(
        states=states,
        inputs=inputs,
        outputs=(0, 1),
        delta=tuple(delta),
        lam=tuple(lam),
        initial=(0,),
    )


def initial_mode_witness_machine() -> Machine:
    """Two initial modes with identical step-0 output (0) but different step-1 output.

    Horizon 1 admits a 1-state replacement (0 bits); horizon 2 forces 3 states
    (2 bits).  This exposes both the uncounted-initial-mode and the
    horizon-truncation loopholes.
    """
    states = (0, 1, 2)
    delta = ((0, 0, 0), (1, 0, 2), (2, 0, 2))
    lam = ((0, 0, 0), (1, 0, 0), (2, 0, 1))
    return Machine(
        states=states,
        inputs=(0,),
        outputs=(0, 1),
        delta=delta,
        lam=lam,
        initial=(0, 1),
    )


def one_state_machine(output_bit: int) -> Machine:
    return Machine(
        states=(0,),
        inputs=(0,),
        outputs=(0, 1),
        delta=((0, 0, 0),),
        lam=((0, 0, output_bit),),
        initial=(0,),
    )


# ---------------------------------------------------------------------------
# Layered expansion builders (independent constructions)
# ---------------------------------------------------------------------------


def build_layered_state_machine(source: Machine, horizon: int) -> tuple[Machine, Mapping[int, int], dict[str, Any]]:
    """Time-invariant expansion storing layer phase in states: sum_{t<T} q_t states.

    States are (t, class_index) for t=0..horizon-1, where classes are distinct
    residual trees of the remaining horizon.  Transitions at t<horizon-1 go to
    the class of the successor at t+1; at t=horizon-1 each input self-loops.
    """
    layers = reachable_layers(source, horizon)
    classes: list[list[tuple[Any, ...]]] = []
    class_of: list[dict[int, int]] = []
    for t in range(horizon):
        rem = horizon - t
        trees: list[tuple[Any, ...]] = []
        index: dict[tuple[Any, ...], int] = {}
        mapping: dict[int, int] = {}
        for s in layers[t]:
            tree = residual(source, s, rem)
            if tree not in index:
                index[tree] = len(trees)
                trees.append(tree)
            mapping[s] = index[tree]
        classes.append(trees)
        class_of.append(mapping)

    states: list[int] = []
    state_id: dict[tuple[int, int], int] = {}
    for t in range(horizon):
        for c in range(len(classes[t])):
            state_id[(t, c)] = len(states)
            states.append(len(states))

    delta = []
    lam = []
    for t in range(horizon):
        for c in range(len(classes[t])):
            sid = state_id[(t, c)]
            # Any representative state in this layer/class determines outputs
            # and successor classes; use the first matching reachable source state.
            rep = next(s for s in layers[t] if class_of[t][s] == c)
            for a in source.inputs:
                lam.append((sid, a, source.output(rep, a)))
                if t == horizon - 1:
                    nxt = sid
                else:
                    nxt_state = source.next_state(rep, a)
                    nxt = state_id[(t + 1, class_of[t + 1][nxt_state])]
                delta.append((sid, a, nxt))

    initial_map: dict[int, int] = {}
    for s0 in source.initial:
        initial_map[s0] = state_id[(0, class_of[0][s0])]
    machine = Machine(
        states=tuple(states),
        inputs=source.inputs,
        outputs=source.outputs,
        delta=tuple(delta),
        lam=tuple(lam),
        initial=tuple(sorted(set(initial_map.values()))),
    )
    meta = {
        "states": len(states),
        "q_t": [len(c) for c in classes],
        "sum_q_t": sum(len(c) for c in classes),
        "q_max": max(len(c) for c in classes),
        "initial_map": initial_map,
    }
    return machine, initial_map, meta


def build_explicit_clock_region(source: Machine, horizon: int) -> dict[str, Any]:
    """Time-invariant region transducer driven by an explicit phase input t.

    Region states are 0..q-1 (q = max_t q_t).  The input alphabet is
    source.inputs x {0,..,horizon-1}; transitions/outputs depend on both the
    current input and the externally supplied phase.  We construct the
    transition/output tables exactly and verify them by enumerating input
    words.
    """
    layers = reachable_layers(source, horizon)
    class_lists: list[list[tuple[Any, ...]]] = []
    class_of: list[dict[int, int]] = []
    for t in range(horizon):
        rem = horizon - t
        trees: list[tuple[Any, ...]] = []
        index: dict[tuple[Any, ...], int] = {}
        mapping: dict[int, int] = {}
        for s in layers[t]:
            tree = residual(source, s, rem)
            if tree not in index:
                index[tree] = len(trees)
                trees.append(tree)
            mapping[s] = index[tree]
        class_lists.append(trees)
        class_of.append(mapping)
    q = max(len(c) for c in class_lists)

    # Build the transducer as a table mapping (phase t, state c, input a) to
    # (next state c', output b).  Only states c < q_t are used at layer t.
    step_table: dict[tuple[int, int, int], tuple[int, int]] = {}
    for t in range(horizon):
        for c in range(len(class_lists[t])):
            reps = [s for s in layers[t] if class_of[t][s] == c]
            rep = reps[0]
            for a in source.inputs:
                b = source.output(rep, a)
                if t == horizon - 1:
                    nxt = c
                else:
                    nxt_state = source.next_state(rep, a)
                    nxt = class_of[t + 1][nxt_state]
                step_table[(t, c, a)] = (nxt, b)

    # Verify every source start/word of length <= horizon using the table.
    mismatches = []
    checks = 0
    for s0 in source.initial:
        c0 = class_of[0][s0]
        for length in range(horizon + 1):
            for word in words_over(source.inputs, length):
                c = c0
                out = []
                for t, a in enumerate(word):
                    c, b = step_table[(t, c, a)]
                    out.append(b)
                want, _ = run_machine(source, s0, word)
                checks += 1
                if tuple(out) != want:
                    mismatches.append({"s0": s0, "word": list(word), "want": list(want), "got": out})
                # t is bounded by length-1 < horizon whenever word nonempty
    return {
        "q_region_states": q,
        "states_reachable_before_horizon": q,
        "table_entries": len(step_table),
        "table_entries_formula": sum(len(c) for c in class_lists) * len(source.inputs),
        "checks": checks,
        "mismatches": mismatches,
        "ok": not mismatches,
        "clock_symbol_alphabet_bits": ceil_log2(horizon),
        "clock_value_bits": ceil_log2(horizon),
        "clock_generator_states": horizon,
        "clock_generator_bits": ceil_log2(horizon),
    }


# ---------------------------------------------------------------------------
# Phase resource accounting
# ---------------------------------------------------------------------------


def phase_resource_table(t_max: int = 12) -> dict[str, Any]:
    rows = []
    for T in range(1, t_max + 1):
        m = delay_chain_machine(T)
        prof = layered_profile(m, T)
        sit = situation_incompatibility_audit(m, T)
        # Product-state conservation: for a split into region r and environment
        # e finite states, the closed product has r*e states.  All r,e with
        # r*e < T are excluded by the T-phase residual clique; min side bits
        # over splits with r*e >= T.
        valid_splits = []
        for r in range(1, T + 1):
            for e in range(1, T + 1):
                if r * e >= T:
                    valid_splits.append((r, e))
        min_product = min(r * e for r, e in valid_splits)
        min_split_bits = min(ceil_log2(r) + ceil_log2(e) for r, e in valid_splits)
        rows.append(
            {
                "T": T,
                "layered_q": prof["q"],
                "layered_bits": prof["bits"],
                "max_incompatible_clique": sit["max_incompatible_clique"],
                "time_invariant_states": sit["max_incompatible_clique"],
                "time_invariant_bits": ceil_log2(sit["max_incompatible_clique"]),
                "min_product_states": min_product,
                "product_bound_lower_T": min_product >= T,
                "min_split_bit_sum": min_split_bits,
                "split_meets_ceil_log_T": min_split_bits == ceil_log2(T),
                "state_carried_expansion_states": sum(prof["q_t"][:T]),
            }
        )
    return {"rows": rows}


def cycle_ceiling_discrepancy(q_max: int = 12, t_max: int = 12) -> dict[str, Any]:
    """Compare joint ceil_log2(T*q) with separate ceil_log2(T)+ceil_log2(q)."""
    rows = []
    discrepancies = []
    for q in range(1, q_max + 1):
        for T in range(1, t_max + 1):
            joint = ceil_log2(T * q)
            separate = ceil_log2(T) + ceil_log2(q)
            row = {"q": q, "T": T, "joint_bits": joint, "separate_bits": separate, "overhead": separate - joint}
            rows.append(row)
            if separate > joint:
                discrepancies.append(row)
    first = discrepancies[0] if discrepancies else None
    return {
        "rows": rows,
        "discrepancy_count": len(discrepancies),
        "max_overhead": max((r["overhead"] for r in rows), default=0),
        "first_discrepancy": first,
        "first_five": discrepancies[:5],
        "separate_never_below_joint": all(r["separate_bits"] >= r["joint_bits"] for r in rows),
    }


def explicit_clock_recovery_table(t_max: int = 12) -> dict[str, Any]:
    rows = []
    for T in range(1, t_max + 1):
        m = delay_chain_machine(T)
        prof = layered_profile(m, T)
        region = build_explicit_clock_region(m, T)
        states_machine, imap, meta = build_layered_state_machine(m, T)
        valid = check_valid_with_map(m, states_machine, imap, T)
        rows.append(
            {
                "T": T,
                "free_clock_bits": prof["bits"],
                "layered_q_t": prof["q_t"],
                "state_carried_states": meta["states"],
                "state_carried_bits": ceil_log2(meta["states"]),
                "state_carried_valid": valid["ok"],
                "clocked_region_states": region["q_region_states"],
                "clocked_region_bits": ceil_log2(region["q_region_states"]),
                "clocked_region_table_entries": region["table_entries"],
                "clocked_region_checks": region["checks"],
                "clocked_region_valid": region["ok"],
                "clock_generator_states": region["clock_generator_states"],
                "clock_generator_bits": region["clock_generator_bits"],
                "clock_symbol_alphabet_bits": region["clock_symbol_alphabet_bits"],
                "region_plus_clock_bits": ceil_log2(region["q_region_states"])
                + region["clock_generator_bits"],
            }
        )
    return {"rows": rows}


# ---------------------------------------------------------------------------
# Exhaustive check of expansions over small Mealy machines
# ---------------------------------------------------------------------------


def enumerate_two_state_machines(two_inputs: bool = False) -> list[Machine]:
    states = (0, 1)
    inputs = (0, 1) if two_inputs else (0,)
    outputs = (0, 1)
    n_delta = len(states) * len(inputs)
    n_lam = len(states) * len(inputs)
    machines = []
    initial_sets = [(0,), (1,), (0, 1)]
    for delta_bits in product((0, 1), repeat=n_delta):
        for lam_bits in product((0, 1), repeat=n_lam):
            for initial in initial_sets:
                delta = []
                lam = []
                d_iter = iter(delta_bits)
                l_iter = iter(lam_bits)
                for s in states:
                    for a in inputs:
                        delta.append((s, a, next(d_iter)))
                        lam.append((s, a, next(l_iter)))
                machines.append(
                    Machine(
                        states=states,
                        inputs=inputs,
                        outputs=outputs,
                        delta=tuple(delta),
                        lam=tuple(lam),
                        initial=initial,
                    )
                )
    return machines


def expansion_exhaustive_audit(horizons: Sequence[int] = (1, 2, 3)) -> dict[str, Any]:
    """Verify layered state-carried and explicit-clock expansions on all 48
    2-state one-input machines (for horizons 1..3), plus 2-input machines for
    horizons 1..2.
    """
    audits = []
    for two_inputs, horizons_here in ((False, horizons), (True, (1, 2))):
        machines = enumerate_two_state_machines(two_inputs=two_inputs)
        for T in horizons_here:
            invalid = []
            bound_failures = []
            clock_failures = []
            bit_failures = []
            sum_state_max = 0
            for idx, m in enumerate(machines):
                prof = layered_profile(m, T)
                states_machine, imap, meta = build_layered_state_machine(m, T)
                valid = check_valid_with_map(m, states_machine, imap, T)
                if not valid["ok"]:
                    invalid.append(idx)
                if meta["states"] > T * prof["q"]:
                    bound_failures.append(idx)
                if ceil_log2(meta["states"]) > ceil_log2(prof["q"]) + ceil_log2(T):
                    bit_failures.append(idx)
                sum_state_max = max(sum_state_max, meta["states"])
                region = build_explicit_clock_region(m, T)
                if not region["ok"]:
                    clock_failures.append(idx)
            audits.append(
                {
                    "inputs": "two" if two_inputs else "one",
                    "horizon": T,
                    "machines_checked": len(machines),
                    "state_carried_invalid": len(invalid),
                    "bound_failures": len(bound_failures),
                    "bit_failures": len(bit_failures),
                    "explicit_clock_invalid": len(clock_failures),
                    "max_sum_q_t": sum_state_max,
                }
            )
    return {"audits": audits, "all_ok": all(a["state_carried_invalid"] == 0 and a["bound_failures"] == 0 and a["bit_failures"] == 0 and a["explicit_clock_invalid"] == 0 for a in audits)}


# ---------------------------------------------------------------------------
# Named witness checks
# ---------------------------------------------------------------------------


def named_witnesses() -> dict[str, Any]:
    # repeat_first_input: layered max q=2, time-invariant clique 3.
    rfi = repeat_first_input_machine()
    rfi_prof = layered_profile(rfi, 2)
    rfi_sit = situation_incompatibility_audit(rfi, 2)
    rfi_expanded, rfi_imap, rfi_meta = build_layered_state_machine(rfi, 2)
    rfi_valid = check_valid_with_map(rfi, rfi_expanded, rfi_imap, 2)
    rfi_region = build_explicit_clock_region(rfi, 2)

    # delay chain horizon loophole k=3 at horizons 1,2,3,4.
    delay = delay_chain_machine(3)
    delay_rows = []
    for T in (1, 2, 3, 4):
        prof = layered_profile(delay, T)
        sit = situation_incompatibility_audit(delay, T)
        row = {
            "horizon": T,
            "q_t": prof["q_t"],
            "layered_bits": prof["bits"],
            "clique_lower_bound": sit["max_incompatible_clique"],
            "min_states": sit["max_incompatible_clique"],
            "min_bits": ceil_log2(sit["max_incompatible_clique"]),
        }
        delay_rows.append(row)
    # A 1-state machine valid at T=2 (all zero) fails at T=3.
    zero_machine = one_state_machine(0)
    delay_valid_T2 = check_valid_with_map(delay, zero_machine, {0: 0}, 2)
    delay_valid_T3 = check_valid_with_map(delay, zero_machine, {0: 0}, 3)

    # initial mode witness: horizon 1 vs 2.
    im = initial_mode_witness_machine()
    im_rows = []
    for T in (1, 2):
        prof = layered_profile(im, T)
        sit = situation_incompatibility_audit(im, T)
        one_valid = check_valid_with_map(im, zero_machine, {0: 0, 1: 0}, T)
        im_rows.append(
            {
                "horizon": T,
                "q_t": prof["q_t"],
                "layered_bits": prof["bits"],
                "clique_lower_bound": sit["max_incompatible_clique"],
                "one_state_valid": one_valid["ok"],
                "min_bits": ceil_log2(sit["max_incompatible_clique"]),
            }
        )

    return {
        "repeat_first_input": {
            "q_t": rfi_prof["q_t"],
            "layered_q": rfi_prof["q"],
            "layered_bits": rfi_prof["bits"],
            "clique_lower_bound": rfi_sit["max_incompatible_clique"],
            "expanded_states": rfi_meta["states"],
            "expanded_valid": rfi_valid["ok"],
            "clocked_region_states": rfi_region["q_region_states"],
            "clocked_region_valid": rfi_region["ok"],
            "time_invariant_bits": ceil_log2(rfi_sit["max_incompatible_clique"]),
        },
        "delay_chain_horizons": delay_rows,
        "one_state_replacement_valid_T2": delay_valid_T2["ok"],
        "one_state_replacement_valid_T3": delay_valid_T3["ok"],
        "initial_mode_horizons": im_rows,
    }


# ---------------------------------------------------------------------------
# Feedback algebraic loops and partial/quiescent semantics
# ---------------------------------------------------------------------------


def boolean_functions_1var() -> dict[str, tuple[int, int]]:
    return {
        "const0": (0, 0),
        "const1": (1, 1),
        "id": (0, 1),
        "not": (1, 0),
    }


def feedback_fixed_point_audit() -> dict[str, Any]:
    """Enumerate all pairs of 1-state Boolean Mealy transducers in instantaneous feedback."""
    funcs = boolean_functions_1var()
    rows = []
    counts = {0: 0, 1: 0, 2: 0}
    examples = {}
    for name1, f in funcs.items():
        for name2, g in funcs.items():
            sols = []
            # b1 = f(b2), b2 = g(b1)
            for b1 in (0, 1):
                for b2 in (0, 1):
                    if b1 == f[b2] and b2 == g[b1]:
                        sols.append((b1, b2))
            n = len(sols)
            counts[n] += 1
            row = {"f": name1, "g": name2, "solution_count": n, "solutions": [list(s) for s in sols]}
            rows.append(row)
            if n not in examples:
                examples[n] = row
    return {"rows": rows, "pairs": len(rows), "solution_count_histogram": counts, "examples": examples}


@dataclass(frozen=True)
class PartialTransducer:
    name: str
    states: tuple[int, ...]
    events: tuple[int, ...]
    transitions: tuple[tuple[int, int, int, int], ...]  # (s, input, next, output)


def handshake_fixed_points_and_async() -> dict[str, Any]:
    """Handshake ambiguity: mutual guards have a synchronous fixed point but no async cause.

    L: input 'ready' (0) -> output 'go' (1)
    F: input 'go' (1) -> output 'ready' (0)
    """
    # Encode events 0='ready', 1='go'.
    L = PartialTransducer("L", (0,), (0, 1), ((0, 0, 0, 1),))
    F = PartialTransducer("F", (0,), (0, 1), ((0, 1, 0, 0),))
    L_map = {0: 1}
    F_map = {1: 0}
    fixed = []
    for out_L in (0, 1):  # output of L, input to F
        for out_F in (0, 1):  # output of F, input to L
            if L_map.get(out_F) == out_L and F_map.get(out_L) == out_F:
                fixed.append({"L_in": out_F, "L_out": out_L, "F_in": out_L, "F_out": out_F})
    # Asynchronous causal closure from empty channels: at each fire an event
    # must be enabled by an already-present input event.  Initially none are
    # present, so no transition can fire.
    initial_channels: tuple[int, ...] = ()
    enabled_initial = []
    for t in L.transitions + F.transitions:
        s, inp, nxt, out = t
        if inp in initial_channels:
            enabled_initial.append(t)
    # Quiescent alternative: both components have no guards and halt.
    quiescent_enabled = []
    return {
        "synchronous_feedback_fixed_points": fixed,
        "synchronous_fixed_point_count": len(fixed),
        "asynchronous_enabled_from_silence": len(enabled_initial),
        "asynchronous_deadlock": len(enabled_initial) == 0,
        "quiescent_enabled": len(quiescent_enabled),
    }


def blocking_quiescence_audit() -> dict[str, Any]:
    """Finite-trace equivalence and semantic split between halting and blocking."""
    # Meaningful output only: a transducer with no transitions halts (quiescent);
    # one with a silent self-loop is forever busy/waiting.  If silence is not
    # observable, both produce only the empty output trace at every horizon.
    horizons = list(range(0, 5))
    halted_outputs = [tuple() for _ in horizons]
    silent_loop_outputs = [tuple() for _ in horizons]

    # Partial machine:
    #   state 0 --('wait'=0, silent)--> state 1
    #   state 1 --('go'=1, output 'done'=2)--> state 1
    # 'go' is undefined at state 0.  Two natural operational semantics:
    #   quiescent: undefined event halts the run permanently;
    #   blocking:  undefined event is refused/ignored and the run continues.
    transitions = {
        (0, 0): (1, None),
        (1, 1): (1, 2),
    }
    events = (0, 1)

    def run(state: int, word: Sequence[int], mode: str) -> tuple[list[int], bool]:
        outs: list[int] = []
        s = state
        halted = False
        for a in word:
            key = (s, a)
            if key not in transitions:
                if mode == "quiescent":
                    halted = True
                    break
                # blocking: event not accepted, state unchanged, continue
                continue
            nxt, out = transitions[key]
            if out is not None:
                outs.append(out)
            s = nxt
        return outs, halted

    probe_words = [(1,), (1, 0, 1), (0, 1), (0, 1, 1)]
    probes = []
    differing_words = []
    for w in probe_words:
        b_out, b_halt = run(0, w, "blocking")
        q_out, q_halt = run(0, w, "quiescent")
        item = {
            "word": list(w),
            "blocking_outputs": b_out,
            "blocking_halted": b_halt,
            "quiescent_outputs": q_out,
            "quiescent_halted": q_halt,
            "observably_different": (b_out != q_out) or (b_halt != q_halt),
        }
        probes.append(item)
        if item["observably_different"]:
            differing_words.append(item)

    # Lane-1-style partial quiescence (no enabled events) versus
    # Lane-2-style total absorbing constant-output quiescence: same one state,
    # but table entries are 0 versus |A|*|C| and output traces are empty versus
    # the constant output stream.
    A = (0, 1)
    C = (0,)
    partial_quiescent_entries = 0
    total_quiescent_entries = len(A) * len(C)
    partial_trace_len_2 = tuple()
    total_trace_len_2 = (0, 0)
    return {
        "horizons": horizons,
        "halted_outputs": [list(x) for x in halted_outputs],
        "silent_loop_outputs": [list(x) for x in silent_loop_outputs],
        "finite_meaningful_outputs_identical": halted_outputs == silent_loop_outputs,
        "quiescence_observable_required": True,
        "partial_machine_probes": probes,
        "probe_words_with_semantics_difference": differing_words,
        "quiescence_definition_split": {
            "partial_no_enabled_events_entries": partial_quiescent_entries,
            "total_absorbing_constant_output_entries": total_quiescent_entries,
            "partial_output_trace_T2": list(partial_trace_len_2),
            "total_output_trace_T2": list(total_trace_len_2),
            "state_count_both": 1,
            "table_entry_difference": total_quiescent_entries - partial_quiescent_entries,
        },
        "note": "Halted and silent-wait machines have identical empty finite output-language; liveness/quiescence symbol or fairness is needed to distinguish. Partial no-enabled-event quiescence and total absorbing-constant quiescence are different notions.",
    }


def clock_source_minimality_audit(t_max: int = 8) -> dict[str, Any]:
    """Compare T+1-state acyclic quiescent clock source with T-state cyclic/holding sources.

    Required trace language: prefixes of the unique phase chain of length T,
    quiescent at the endpoint.  Under that exact-language requirement all T+1
    path states s_0..s_T must be distinct (enabled sets {phase_t} vs empty),
    so T+1 states are minimal.  If post-horizon clock events may continue and
    the closed-loop environment blocks them, T states suffice.
    """
    rows = []
    for T in range(1, t_max + 1):
        events = tuple(range(T))
        # Acyclic quiescent source: states 0..T, i --phase i--> i+1.
        acyclic_trans = {(i, i): i + 1 for i in range(T)}

        def trace_lang(n_states: int, trans: dict[tuple[int, int], int], max_len: int) -> tuple[set[tuple[int, ...]], bool]:
            layers: set[tuple[tuple[int, ...], int]] = {((), 0)}
            all_pairs: set[tuple[tuple[int, ...], int]] = set(layers)
            for _ in range(max_len):
                nxt: set[tuple[tuple[int, ...], int]] = set()
                for word, s in layers:
                    for e in events:
                        if (s, e) in trans:
                            nxt.add((word + (e,), trans[(s, e)]))
                all_pairs |= nxt
                layers = nxt
                if not layers:
                    break
            ends = {s for w, s in all_pairs if len(w) == T}
            quiescent_end = bool(ends) and all(
                all((s, e) not in trans for e in events) for s in ends
            )
            return {w for w, _ in all_pairs}, quiescent_end

        acyclic_trans_full = dict(acyclic_trans)
        acyclic_lang, acyclic_quiescent = trace_lang(T + 1, acyclic_trans_full, T)
        required = {tuple(range(k)) for k in range(T + 1)}

        # Cyclic T-state source.
        cyclic_trans = {(i, i): (i + 1) % T for i in range(T)}
        cyclic_lang, cyclic_quiescent = trace_lang(T, cyclic_trans, T)
        # Holding-last T-state source: phase T-1 self-loops.
        holding_trans = {(i, i): i + 1 for i in range(T - 1)}
        holding_trans[(T - 1, T - 1)] = T - 1
        holding_lang, holding_quiescent = trace_lang(T, holding_trans, T)

        rows.append(
            {
                "T": T,
                "required_prefixes": len(required),
                "acyclic_T_plus_1_states": T + 1,
                "acyclic_language_exact": acyclic_lang == required,
                "acyclic_endpoint_quiescent": acyclic_quiescent,
                "acyclic_bits_ceil_log_T_plus_1": ceil_log2(T + 1),
                "cyclic_T_states": T,
                "cyclic_language_up_to_T_exact": cyclic_lang == required,
                "cyclic_standalone_endpoint_quiescent": cyclic_quiescent,
                "cyclic_bits_ceil_log_T": ceil_log2(T),
                "holding_T_states": T,
                "holding_language_up_to_T_exact": holding_lang == required,
                "holding_standalone_endpoint_quiescent": holding_quiescent,
                "holding_bits_ceil_log_T": ceil_log2(T),
                "T_plus_1_vs_T_bit_discrepancy": ceil_log2(T + 1) != ceil_log2(T),
            }
        )
    return {
        "rows": rows,
        "first_discrepancy_T": next(
            (r["T"] for r in rows if r["T_plus_1_vs_T_bit_discrepancy"]), None
        ),
        "discrepancy_T_values": [r["T"] for r in rows if r["T_plus_1_vs_T_bit_discrepancy"]],
    }


def bus_composition_audit(max_len: int = 3) -> dict[str, Any]:
    """Independent exhaustive check of the interface bus trace-composition formula.

    Processes have states 0..n-1 (n in {1,2}), singleton initial {0}, alphabet
    events 0..1, and arbitrary partial deterministic transitions.  Bus layouts
    include a shared bus and layouts with local-only events and stuttering.
    """
    processes: list[dict[str, Any]] = []
    for n in (1, 2):
        options = tuple(range(n + 1))  # n means undefined; targets 0..n-1
        for table in product(options, repeat=n * 2):
            trans = {}
            for s in range(n):
                for e in (0, 1):
                    target = table[2 * s + e]
                    if target < n:
                        trans[(s, e)] = target
            processes.append({"n": n, "trans": trans})

    def trace_language(proc: dict[str, Any], events: tuple[int, ...], initial: tuple[int, ...], horizon: int) -> set[tuple[int, ...]]:
        current = {(w, s) for s in initial for w in [()]}
        all_pairs = set(current)
        for _ in range(horizon):
            nxt = set()
            for word, s in current:
                for e in events:
                    target = proc["trans"].get((s, e))
                    if target is not None:
                        nxt.add((word + (e,), target))
            all_pairs |= nxt
            current = nxt
            if not current:
                break
        return {w for w, _ in all_pairs}

    layouts = [
        {
            "name": "shared_identity",
            "events": (0, 1),
            "proj1": {0: 0, 1: 1},
            "proj2": {0: 0, 1: 1},
        },
        {
            "name": "local_plus_shared",
            "events": (0, 1, 2),
            "proj1": {0: 0, 1: 1},
            "proj2": {0: 0, 2: 1},
        },
        {
            "name": "asymmetric_stutter",
            "events": (0, 1, 2),
            "proj1": {0: 1, 2: 0},
            "proj2": {0: 1},
        },
    ]

    def project(word: tuple[int, ...], proj: dict[int, int]) -> tuple[int, ...]:
        return tuple(proj[e] for e in word if e in proj)

    checks = 0
    mismatches = []
    for layout in layouts:
        # Full pair enumeration is 85*85=7225 on the shared layout; keep all
        # layouts bounded by the same process set (still small).
        for p1 in processes:
            for p2 in processes:
                events = layout["events"]
                proj1 = layout["proj1"]
                proj2 = layout["proj2"]
                # Build product transitions on reachable/all states.
                prod_trans = {}
                for s1 in range(p1["n"]):
                    for s2 in range(p2["n"]):
                        for e in events:
                            t1 = s1
                            t2 = s2
                            ok = True
                            if e in proj1:
                                nt1 = p1["trans"].get((s1, proj1[e]))
                                if nt1 is None:
                                    ok = False
                                else:
                                    t1 = nt1
                            if e in proj2:
                                nt2 = p2["trans"].get((s2, proj2[e]))
                                if nt2 is None:
                                    ok = False
                                else:
                                    t2 = nt2
                            if ok:
                                prod_trans[((s1, s2), e)] = (t1, t2)
                prod_proc = {"n": p1["n"] * p2["n"], "trans": prod_trans}
                lhs = trace_language(prod_proc, events, ((0, 0),), max_len)
                l1 = trace_language(p1, (0, 1), (0,), max_len)
                l2 = trace_language(p2, (0, 1), (0,), max_len)
                # Enumerate all event words up to max_len directly for RHS.
                rhs = set()
                for length in range(max_len + 1):
                    for w in product(events, repeat=length):
                        if project(w, proj1) in l1 and project(w, proj2) in l2:
                            rhs.add(w)
                checks += 1
                if lhs != rhs:
                    if len(mismatches) < 10:
                        mismatches.append(
                            {
                                "layout": layout["name"],
                                "p1": p1,
                                "p2": p2,
                                "lhs": sorted(lhs),
                                "rhs": sorted(rhs),
                            }
                        )
    return {
        "layouts": [l["name"] for l in layouts],
        "processes": len(processes),
        "checks": checks,
        "mismatches": mismatches,
        "all_ok": not mismatches,
    }


def composition_and_horizon_audit() -> dict[str, Any]:
    return {
        "boolean_feedback": feedback_fixed_point_audit(),
        "handshake": handshake_fixed_points_and_async(),
        "blocking_quiescence": blocking_quiescence_audit(),
        "bus_composition": bus_composition_audit(),
    }
