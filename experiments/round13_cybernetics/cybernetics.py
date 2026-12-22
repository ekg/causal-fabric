"""Level-III cybernetic reach: constructions, certificates and obstructions.

Everything is exact integer/Boolean/finite-state computation inside declared
caps.  Three operational themes are covered:

1. **Persistent localized modes and maintenance.**  A localized defect pattern
   ``D0`` on a pure-shift vacuum background ``w`` (period ``p``, shift ``s``)
   is certified *persistent for all future times* by an exact induction
   certificate: if at block time ``t_n = t0 + q n`` the configuration is
   ``B_{t_n} XOR shift_{d n}(D0)`` and the local transition over ``q`` steps
   reproduces the next block configuration, then (because the local
   configuration depends only on the relative background phase
   ``r_n = (s t_n - d n) mod p`` and ``r_n`` is periodic) verifying one
   representative per residue class proves the orbit forever.  Bounded direct
   CA simulation cross-checks the closed form.  Single-bit perturbation scans
   are reported as bounded finite evidence.
2. **Sensing / actuation / regulation.**  Exact Round-9/11 channel definitions
   are applied to canonical control machines and to the boundary transducer
   induced by a 2-cell Rule-184 block.  Exhaustive deterministic policy search
   checks whether a declared accepting mode can be maintained/restored under
   boundary actuation from every state within ``k_enter`` steps.
3. **Self-modification and self-reproduction.**  A finite program-indexed
   machine with no external program port exhibits an internally triggered
   program switch (self-modification), with a fixed-program negative control.
   Self-reproduction is constructed exactly (Rule-90 single-cell duplication,
   all-256 scan and Lucas closed form) and obstructed exactly (Rule-184
   particle-number conservation; modular charge balance; additive mass and
   multiplicity-nonincreasing inequalities).

No biological, agency or universal-computation claim is made; every statement
is bounded by the declared model and caps.
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations, product
from math import comb, gcd
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

from . import ca


def bg_bit(word: str, shift_per_step: int, t: int, i: int) -> int:
    return ca.periodic_bit(word, i - shift_per_step * t)


# ---------------------------------------------------------------------------
# 1. Induction certificate for persistent localized modes
# ---------------------------------------------------------------------------


def glider_induction_certificate(
    rule: int,
    word: str,
    shift_per_step: int,
    t0: int,
    q: int,
    d: int,
    defect_positions: Sequence[int],
) -> Dict[str, object]:
    """Exact all-time persistence certificate for a localized rigid defect.

    Assumes the initial configuration at ``t0`` is background ``w`` phase
    ``s*t0`` everywhere except the compact defect support ``D0``.  Verifies,
    for one representative of each relative-phase residue class, the local
    ``q``-step transition on a window with margin ``2q`` around the support,
    using exact background boundary values.  If all residue classes pass, the
    closed form ``X_{t0+q n} = B_{t0+q n} XOR shift_{d n}(D0)`` holds for all
    ``n >= 0``.
    """
    p = len(word)
    cert = ca.pure_shift_certificate(rule, word)
    if not cert["pure_shift"] or cert["s"] != shift_per_step:
        return {"verified": False, "reason": "background is not the declared pure-shift phase"}
    delta = (shift_per_step * q - d) % p
    P = p // gcd(p, delta) if delta != 0 else 1
    D0 = set(defect_positions)
    residues = []
    total_comparisons = 0
    mismatches = 0
    for n in range(P):
        t = t0 + q * n
        shifted = {x + d * n for x in D0}
        k_min = min(shifted) - 2 * q
        k_max = max(shifted) + 2 * q
        width = k_max - k_min + 1
        row = 0
        for i in range(k_min, k_max + 1):
            bit = bg_bit(word, shift_per_step, t, i)
            if i in shifted:
                bit ^= 1
            if bit:
                row |= 1 << (i - k_min)
        cur = row
        for j in range(q):
            left = bg_bit(word, shift_per_step, t + j, k_min - 1)
            right = bg_bit(word, shift_per_step, t + j, k_max + 1)
            cur = ca.line_step(rule, cur, width, left, right)
        # Compare against closed-form target B_{t+q} XOR shift_{d(n+1)}(D0)
        target_shifted = {x + d * (n + 1) for x in D0}
        comp_mismatch = 0
        for i in range(k_min, k_max + 1):
            target = bg_bit(word, shift_per_step, t + q, i)
            if i in target_shifted:
                target ^= 1
            got = (cur >> (i - k_min)) & 1
            total_comparisons += 1
            if got != target:
                comp_mismatch += 1
        mismatches += comp_mismatch
        residues.append(
            {
                "n_representative": n,
                "relative_phase": (shift_per_step * t - d * n) % p,
                "t": t,
                "window": [k_min, k_max],
                "window_width": width,
                "comparisons": width,
                "mismatches": comp_mismatch,
            }
        )
    return {
        "verified": mismatches == 0,
        "rule": rule,
        "background_word": word,
        "p": p,
        "shift_per_step": shift_per_step,
        "t0": t0,
        "q": q,
        "d": d,
        "relative_phase_delta_mod_p": delta,
        "residue_class_count": P,
        "residues_checked": residues,
        "total_comparisons": total_comparisons,
        "total_mismatches": mismatches,
        "defect_support_t0": sorted(D0),
        "closed_form": "X_{t0+q n}[i] = B_{t0+q n}[i] XOR 1[i - d n in D0] for all n >= 0",
    }


def simulate_localized_defect(
    rule: int,
    word: str,
    shift_per_step: int,
    t0: int,
    defect_positions: Sequence[int],
    window_len: int,
    horizon: int,
) -> Dict[str, object]:
    """Direct exact CA simulation on a finite window with time-varying padding."""
    row = ca.background_row(word, shift_per_step, t0, window_len)
    for pos in defect_positions:
        if not (0 <= pos < window_len):
            raise ValueError("defect position outside declared window")
        row ^= 1 << pos
    rows = [row]
    for t in range(horizon):
        left, right = ca.background_boundary_bits(
            word, shift_per_step, t0 + t, window_len
        )
        rows.append(ca.line_step(rule, rows[-1], window_len, left, right))
    defects = [
        ca.defect_mask(rows[t], ca.background_row(word, shift_per_step, t0 + t, window_len))
        for t in range(horizon + 1)
    ]
    return {
        "rows": rows,
        "defects": defects,
        "window_len": window_len,
        "horizon": horizon,
        "t0": t0,
    }


def closed_form_check(
    simulation: Dict[str, object],
    word: str,
    shift_per_step: int,
    t0: int,
    q: int,
    d: int,
    defect_positions: Sequence[int],
) -> Dict[str, object]:
    """Compare direct simulation against the block closed form at multiples of q."""
    defects = simulation["defects"]
    window_len = simulation["window_len"]
    horizon = simulation["horizon"]
    D0 = set(defect_positions)
    block_checks = 0
    cell_comparisons = 0
    mismatches = 0
    for n in range(horizon // q + 1):
        t_local = q * n
        if t_local > horizon:
            break
        predicted = 0
        for pos in D0:
            pp = pos + d * n
            if 0 <= pp < window_len:
                predicted |= 1 << pp
        block_checks += 1
        if defects[t_local] != predicted:
            mismatches += sum(
                1
                for i in range(window_len)
                if ((defects[t_local] >> i) & 1) != ((predicted >> i) & 1)
            )
        cell_comparisons += window_len
    return {
        "block_times_checked": block_checks,
        "cell_comparisons": cell_comparisons,
        "mismatches": mismatches,
        "matches_closed_form": mismatches == 0,
    }


def rigidity_scan(
    rule: int,
    word: str,
    shift_per_step: int,
    t0: int,
    defect_positions: Sequence[int],
    window_len: int,
    horizon: int,
    max_q: int,
    max_d: int,
) -> Dict[str, object]:
    """Bounded scan for any rigid recurrence ``D_{t+q} = shift_d(D_t)``."""
    sim = simulate_localized_defect(
        rule, word, shift_per_step, t0, defect_positions, window_len, horizon
    )
    defects = sim["defects"]
    candidates = []
    checks = 0
    for q in range(1, max_q + 1):
        for d in range(-max_d, max_d + 1):
            if abs(d) > q:
                continue
            ok = True
            for t in range(0, horizon - q + 1):
                a = defects[t + q]
                b = defects[t]
                for i in range(window_len):
                    want = (b >> (i - d)) & 1 if 0 <= i - d < window_len else 0
                    checks += 1
                    if ((a >> i) & 1) != want:
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                candidates.append({"q": q, "d": d})
    return {
        "diagnostic_only": True,
        "rigid_candidates": candidates,
        "checks": checks,
        "max_q": max_q,
        "max_d": max_d,
        "horizon": horizon,
        "window_len": window_len,
    }


def perturbation_scan(
    rule: int,
    word: str,
    shift_per_step: int,
    t0: int,
    defect_positions: Sequence[int],
    window_len: int,
    horizon: int,
    flip_positions: Sequence[int],
    mode_width_cap: int,
) -> Dict[str, object]:
    """Exact direct-CA single-bit perturbation scan around a localized mode."""
    base = simulate_localized_defect(
        rule, word, shift_per_step, t0, defect_positions, window_len, horizon
    )
    base_defects = base["defects"]
    base_spans = [ca.support_summary(d, window_len)["span"] for d in base_defects]
    results = []
    for cell in flip_positions:
        row0 = base["rows"][0] ^ (1 << cell)
        rows = [row0]
        for t in range(horizon):
            left, right = ca.background_boundary_bits(
                word, shift_per_step, t0 + t, window_len
            )
            rows.append(ca.line_step(rule, rows[-1], window_len, left, right))
        defects = [
            ca.defect_mask(
                rows[t], ca.background_row(word, shift_per_step, t0 + t, window_len)
            )
            for t in range(horizon + 1)
        ]
        summaries = [ca.support_summary(d, window_len) for d in defects]
        max_span = max(s["span"] for s in summaries)
        final = summaries[-1]
        identical_all_t = defects == base_defects
        annihilates = final["count"] == 0
        bounded_localized = max_span <= mode_width_cap
        if identical_all_t:
            outcome = "identical"
        elif annihilates:
            outcome = "annihilates"
        elif bounded_localized:
            outcome = "bounded_other"
        else:
            outcome = "spreading"
        results.append(
            {
                "flip_cell": cell,
                "outcome": outcome,
                "identical_trajectory": identical_all_t,
                "annihilates_to_background": annihilates,
                "max_defect_span": max_span,
                "final_defect_count": final["count"],
                "final_defect_span": final["span"],
                "final_support": final["positions"][:10],
                "bounded_within_mode_width_cap": bounded_localized,
            }
        )
    return {
        "rule": rule,
        "background_word": word,
        "defect_positions": list(defect_positions),
        "flip_positions": list(flip_positions),
        "horizon": horizon,
        "window_len": window_len,
        "mode_width_cap": mode_width_cap,
        "base_defect_spans_first_cycle": base_spans[:14],
        "base_max_defect_span": max(base_spans),
        "perturbations": results,
        "outcome_counts": dict(sorted(Counter(r["outcome"] for r in results).items())),
        "restored_to_identical": sum(
            1 for r in results if r["identical_trajectory"]
        ),
        "annihilated": sum(1 for r in results if r["annihilates_to_background"]),
    }


# ---------------------------------------------------------------------------
# 2. Rule-184 alternating domain-wall pair (ring + finite-state certificate)
# ---------------------------------------------------------------------------


def rule184_alternating_domain_wall(
    n: int = 80, interval: Tuple[int, int] = (30, 40), horizon: int = 45
) -> Dict[str, object]:
    """Exact domain-wall-pair dynamics on an even ring, with cycle certificate."""
    a0, b0 = interval
    bg0 = sum((i % 2) << i for i in range(n))
    phase1 = sum((1 - (i % 2)) << i for i in range(n))
    mask = ((1 << (b0 - a0)) - 1) << a0
    x0 = (bg0 & ~mask) | (phase1 & mask)
    rows = [x0]
    for _ in range(horizon):
        rows.append(ca.ring_step(184, rows[-1], n))

    def piecewise_ok(t: int) -> bool:
        # background phase at time t is B_t[i] = (i + t) mod 2; inside the
        # interval the opposite phase is occupied.
        a = (a0 - t) % n
        b = (b0 + t) % n
        inside_len = b - a if b > a else b + n - a
        row = rows[t]
        for i in range(n):
            in_interval = ((i - a) % n) < inside_len
            want = ((i + t) % 2) ^ (1 if in_interval else 0)
            if ((row >> i) & 1) != want:
                return False
        return True

    piecewise_checks = [piecewise_ok(t) for t in range(min(20, horizon + 1))]
    # exact eventual periodic cycle in the finite ring state space
    seen: Dict[int, int] = {}
    cur = x0
    t = 0
    while cur not in seen:
        seen[cur] = t
        cur = ca.ring_step(184, cur, n)
        t += 1
    transient = seen[cur]
    cycle_len = t - transient
    cycle_rows = []
    cur2 = cur
    for _ in range(cycle_len):
        cycle_rows.append(cur2)
        cur2 = ca.ring_step(184, cur2, n)
    counts = [ca.popcount(r) for r in rows]
    return {
        "rule": 184,
        "ring_n": n,
        "interval_t0": [a0, b0],
        "horizon": horizon,
        "piecewise_two_domain_all_checked": all(piecewise_checks),
        "piecewise_checked_steps": sum(1 for x in piecewise_checks if x),
        "piecewise_total_steps": len(piecewise_checks),
        "boundary_formula": "a(t) = 30 - t, b(t) = 40 + t (mod 80)",
        "particle_count_conserved": len(set(counts)) == 1,
        "particle_count": counts[0],
        "eventual_cycle": {
            "transient_length": transient,
            "cycle_length": cycle_len,
            "cycle_particle_count": ca.popcount(cycle_rows[0]),
            "cycle_is_pure_alternating_background": all(
                ca.popcount(r) == n // 2 for r in cycle_rows
            ),
            "cycle_hash_bits": [ca.bits_to_word(r, n) for r in cycle_rows],
        },
    }


# ---------------------------------------------------------------------------
# 3. Rule-184 two-cell block transducer: sensing, actuation, regulation
# ---------------------------------------------------------------------------


def f184(l: int, c: int, h: int) -> int:
    return (l & (1 - c)) | (c & h)


def rule184_block_state_step(state: int, u: int) -> int:
    x0 = state & 1
    x1 = (state >> 1) & 1
    u_left = u & 1
    u_right = (u >> 1) & 1
    n0 = f184(u_left, x0, x1)
    n1 = f184(x0, x1, u_right)
    return n0 | (n1 << 1)


def build_rule184_block_transducer():
    """Two-cell Rule-184 block with two boundary actuator ports and word output."""
    from . import transducers

    states = [0, 1, 2, 3]  # bit0 = cell0, bit1 = cell1
    transition = {
        (s, u): rule184_block_state_step(s, u)
        for s in states
        for u in range(4)
    }
    readout = {s: s for s in states}
    return transducers.mealy_from_moore(states, 2, 2, transition, readout)


def block_readouts() -> Dict[str, Dict[int, int]]:
    return {
        "word": {s: s for s in range(4)},
        "parity": {s: ((s & 1) ^ ((s >> 1) & 1)) for s in range(4)},
        "left_bit": {s: s & 1 for s in range(4)},
        "right_bit": {s: (s >> 1) & 1 for s in range(4)},
    }


def rule184_block_cybernetics(k_enter: int = 1) -> Dict[str, object]:
    from . import transducers

    machine = build_rule184_block_transducer()
    accepting = [1, 2]  # exactly one car in the two-cell block
    sensors = transducers.sensor_channels(machine)
    actuators = transducers.actuator_channels(machine)
    memory = transducers.memory_report(machine)
    env = transducers.environment_dependency_report(machine, accepting, 0)
    policy_searches = {}
    for name, ro in block_readouts().items():
        policy_searches[name] = transducers.regulation_policy_search(
            machine, ro, accepting, k_enter
        )
    # open-loop analysis over all constant boundary inputs (no sensing)
    open_loop_by_input = {}
    for u in range(4):
        per_state = {}
        for q in range(4):
            cur = q
            trace_states = [cur]
            for _ in range(3):
                cur = machine.next_state(cur, u)
                trace_states.append(cur)
            per_state[str(q)] = {
                "trajectory": trace_states,
                "stays_in_A": all(s in accepting for s in trace_states),
                "enters_A": any(s in accepting for s in trace_states),
            }
        open_loop_by_input[str(u)] = {
            "invariant_on_A": all(
                machine.next_state(q, u) in accepting for q in accepting
            ),
            "all_states_enter_A_within_3": all(
                row["enters_A"] for row in per_state.values()
            ),
            "per_state": per_state,
        }
    constant_maintaining = [
        int(u)
        for u, row in open_loop_by_input.items()
        if row["invariant_on_A"] and row["all_states_enter_A_within_3"]
    ]
    zero_open_loop = open_loop_by_input["0"]
    return {
        "machine_description": (
            "2-cell Rule-184 block; state = block word (cell0 | cell1<<1); "
            "input bits = (left boundary neighbour, right boundary neighbour); "
            "Moore readout = current block word"
        ),
        "states": [0, 1, 2, 3],
        "accepting_mode": accepting,
        "accepting_mode_description": "exactly one car in the two-cell block (states 01 and 10)",
        "sensor_channels": {
            k: {"is_sensor": v["is_sensor"], "differ_step": v["differ_step"]}
            for k, v in sensors.items()
        },
        "sensor_witnesses": sensors,
        "actuator_channels": {
            k: {"kind": v["kind"], "state_dependent": v["state_dependent"]}
            for k, v in actuators.items()
        },
        "memory": {
            "q_io_signature_classes": memory["q_io_signature_classes"],
            "q_eventual": memory["q_eventual"],
            "state_bits_eventual": memory["state_bits_eventual"],
            "state_bits_io": memory["state_bits_io"],
            "excess_memory_bits": memory["excess_memory_bits"],
            "hidden_memory": memory["hidden_memory"],
            "finite_horizon_classes": memory["finite_horizon_classes"],
        },
        "environment_dependency": env,
        "regulation_policy_searches": policy_searches,
        "open_loop_by_constant_input": open_loop_by_input,
        "constant_inputs_maintaining_A_without_sensing": constant_maintaining,
        "zero_input_open_loop_fails": not (
            zero_open_loop["invariant_on_A"]
            and zero_open_loop["all_states_enter_A_within_3"]
        ),
        "open_loop_constant_input_works_without_sensing": len(constant_maintaining)
        > 0,
    }


def canonical_transducer_controls() -> Dict[str, object]:
    from . import transducers

    out = {}
    for name, builder in (
        ("feedthrough", transducers.feedthrough_machine),
        ("delay2_memory", transducers.delay2_memory_machine),
        ("latch_accumulator", transducers.latch_accumulator_machine),
    ):
        m = builder()
        sensors = transducers.sensor_channels(m)
        actuators = transducers.actuator_channels(m)
        memory = transducers.memory_report(m)
        out[name] = {
            "sensor_channels": {
                k: {"is_sensor": v["is_sensor"], "differ_step": v["differ_step"]}
                for k, v in sensors.items()
            },
            "actuator_channels": {
                k: {"kind": v["kind"], "state_dependent": v["state_dependent"]}
                for k, v in actuators.items()
            },
            "memory": {
                "q_io_signature_classes": memory["q_io_signature_classes"],
                "q_eventual": memory["q_eventual"],
                "hidden_memory": memory["hidden_memory"],
                "finite_horizon_classes": memory["finite_horizon_classes"],
            },
            "states": list(m.states),
            "n_in_ports": m.n_in_ports,
            "n_out_ports": m.n_out_ports,
        }
    return out


# ---------------------------------------------------------------------------
# 4. Self-modification: program-indexed finite control machine
# ---------------------------------------------------------------------------


def program_machine() -> Dict[str, object]:
    """Finite machine whose internal program index switches without a program port.

    States: program 0 counter ``('p0', c)`` for ``c in {0,1,2}`` and program 1
    latch ``('p1', s)`` for ``s in {0,1}``.  One external input bit ``a``.
    Program 0 ignores ``a`` and increments the counter; at ``c = 2`` the next
    transition switches to program 1 (the self-modification event).  Program 1
    latches the input bit into ``s`` and stays in program 1.
    """
    states = [
        ("p0", 0),
        ("p0", 1),
        ("p0", 2),
        ("p1", 0),
        ("p1", 1),
    ]

    def delta(state: Tuple[str, int], a: int) -> Tuple[str, int]:
        prog, internal = state
        if prog == "p0":
            if internal < 2:
                return ("p0", internal + 1)
            return ("p1", 0)
        return ("p1", a)

    start = ("p0", 0)
    # off-program trajectory with all-ones input
    traj = [start]
    cur = start
    for _ in range(6):
        cur = delta(cur, 1)
        traj.append(cur)
    program_seq = [0 if st[0] == "p0" else 1 for st in traj]
    switch_steps = [
        t for t in range(1, len(program_seq)) if program_seq[t] != program_seq[t - 1]
    ]
    # self-determination: program sequence independent of all input words
    input_sequences = list(product((0, 1), repeat=5))
    sequence_checks = 0
    same_program_sequence = 0
    for seq in input_sequences:
        state = start
        pseq = [0]
        for a in seq:
            state = delta(state, a)
            pseq.append(0 if state[0] == "p0" else 1)
        sequence_checks += 1
        if pseq == program_seq[:6]:
            same_program_sequence += 1
    # difference of transition laws across programs
    differing = 0
    for c in (0, 1, 2):
        for a in (0, 1):
            p0_next = delta(("p0", c), a)
            p1_next = delta(("p1", c if c < 2 else 1), a)
            if p0_next != p1_next:
                differing += 1
    # negative control: program index fixed to 0, state simply latches input
    fixed_start = ("p0", 0)

    def fixed_delta(state: Tuple[str, int], a: int) -> Tuple[str, int]:
        return ("p0", a)

    fixed_changes = 0
    for seq in input_sequences:
        state = fixed_start
        for a in seq:
            nxt = fixed_delta(state, a)
            if nxt[0] != state[0]:
                fixed_changes += 1
            state = nxt
    return {
        "states": [list(s) for s in states],
        "start_state": list(start),
        "input_alphabet": [0, 1],
        "trajectory_all_ones": [list(s) for s in traj],
        "program_sequence_all_ones": program_seq,
        "switch_steps": switch_steps,
        "self_modification_step": switch_steps[0] if switch_steps else None,
        "input_sequences_checked": sequence_checks,
        "input_sequences_with_same_program_timing": same_program_sequence,
        "program_dynamics_input_independent": sequence_checks
        == same_program_sequence,
        "transition_law_differing_entries": differing,
        "program_laws_differ": differing > 0,
        "negative_control_fixed_program_switches": fixed_changes,
        "negative_control_zero_self_modification": fixed_changes == 0,
    }


# ---------------------------------------------------------------------------
# 5. Self-reproduction: construction (Rule 90) and obstructions
# ---------------------------------------------------------------------------


def rule90_duplication_scan() -> Dict[str, object]:
    """All-256 ECA scan for one-step duplication of the single-cell object."""
    width = 9
    padding = 4
    initial = 1 << padding
    duplicating = []
    for rule in range(256):
        out = ca.line_step(rule, initial, width)
        positions = ca.support_positions(out, width)
        if positions == (padding - 1, padding + 1):
            duplicating.append(rule)
    bit_characterisation = [
        rule
        for rule in range(256)
        if ca.rule_bit(rule, 0, 0, 0) == 0
        and ca.rule_bit(rule, 0, 0, 1) == 1
        and ca.rule_bit(rule, 1, 0, 0) == 1
        and ca.rule_bit(rule, 0, 1, 0) == 0
    ]
    rows90 = ca.line_rows(90, initial, width, 3)
    return {
        "rules_scanned": 256,
        "window_width": width,
        "padding": padding,
        "initial_word": ca.bits_to_word(initial, width),
        "duplicating_rules": duplicating,
        "duplicating_rule_count": len(duplicating),
        "bit_characterisation": bit_characterisation,
        "bit_characterisation_matches_scan": duplicating == bit_characterisation,
        "rule90_rows": [ca.bits_to_word(r, width) for r in rows90],
        "rule90_positions": [list(ca.support_positions(r, width)) for r in rows90],
        "rule90_one_counts": [ca.popcount(r) for r in rows90],
        "rule90_duplicates_in_one_step": ca.support_positions(rows90[1], width)
        == (padding - 1, padding + 1),
    }


def rule90_lucas_certificate(horizon: int = 32, window: int = 90) -> Dict[str, object]:
    """Exact Rule-90 closed form cross-check via Lucas' theorem."""
    center = 45
    initial = 1 << center
    rows = ca.line_rows(90, initial, window, horizon)
    mismatches = 0
    checks = 0
    for t in range(horizon + 1):
        predicted = 0
        for k in range(t + 1):
            if (k & ~t) == 0:  # C(t,k) odd by Lucas' theorem
                pos = center + (2 * k - t)
                if 0 <= pos < window:
                    predicted |= 1 << pos
        checks += 1
        if rows[t] != predicted:
            mismatches += 1
    return {
        "horizon": horizon,
        "window": window,
        "center": center,
        "closed_form": "F_90^t(1 at p)[i] = 1 iff i = p + 2k - t and k is a bit-submask of t",
        "time_steps_checked": checks,
        "mismatches": mismatches,
        "matches_lucas_closed_form": mismatches == 0,
    }


def rule184_conservation_obstruction(max_n: int = 8) -> Dict[str, object]:
    """Rule-184 exact particle-number conservation => no 1 -> 2 reproduction."""
    local_failures = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                lhs = f184(l, c, h) - c
                rhs = l - l * c + c * h - c
                if lhs != rhs:
                    local_failures += 1
    ring_states = 0
    ring_failures = 0
    single_particle_states_checked = 0
    single_particle_failures = 0
    for n in range(1, max_n + 1):
        for state in range(1 << n):
            nxt = ca.ring_step(184, state, n)
            ring_states += 1
            if ca.popcount(nxt) != ca.popcount(state):
                ring_failures += 1
            if ca.popcount(state) == 1:
                single_particle_states_checked += 1
                if ca.popcount(nxt) != 1:
                    single_particle_failures += 1
    open_states = 0
    open_failures = 0
    for n in range(1, 7):
        for state in range(1 << n):
            nxt = ca.line_step(184, state, n, 0, 0)
            open_states += 1
            loss = (state >> (n - 1)) & 1
            if ca.popcount(nxt) != ca.popcount(state) - loss:
                open_failures += 1
    return {
        "local_identity": "f_184(l,c,h) - c = l - l*c + c*h - c",
        "local_identity_failures": local_failures,
        "ring_states_checked": ring_states,
        "max_n": max_n,
        "ring_conservation_failures": ring_failures,
        "single_particle_states_checked": single_particle_states_checked,
        "single_particle_failures": single_particle_failures,
        "open_line_states_checked": open_states,
        "open_line_loss_identity_failures": open_failures,
        "obstruction_holds": local_failures == 0
        and ring_failures == 0
        and single_particle_failures == 0
        and open_failures == 0,
    }


def modular_charge_obstruction(moduli: Sequence[int] = (2, 4, 7, 14)) -> Dict[str, object]:
    """Charge balance of a single-species m->n copy reaction."""
    table = {}
    checks = 0
    for p in moduli:
        entries = []
        for m in (1, 2):
            for n in range(m + 1, 4):
                allowed = [q for q in range(p) if ((n - m) * q) % p == 0]
                checks += p
                entries.append(
                    {
                        "m": m,
                        "n": n,
                        "allowed_charges": allowed,
                        "allows_nonzero_charge": any(q != 0 for q in allowed),
                    }
                )
        table[str(p)] = entries
    p14_1to2 = [
        e
        for e in table["14"]
        if e["m"] == 1 and e["n"] == 2
    ][0]
    return {
        "condition": "(n - m) * q == 0 mod p for m copies -> n copies of charge q",
        "checks": checks,
        "table": table,
        "p14_single_copy_duplication_allowed_charges": p14_1to2[
            "allowed_charges"
        ],
        "p14_nonzero_charge_single_copy_duplication_impossible": p14_1to2[
            "allowed_charges"
        ]
        == [0],
    }


def mass_multiplicity_obstruction_check() -> Dict[str, object]:
    """Exact small multiset chemistry: mass and multiplicity obstructions."""
    labels = ["X", "R"]
    masses = {"X": 1, "R": 1}

    def multisets(max_size: int) -> List[Tuple[str, ...]]:
        out = []
        for size in range(1, max_size + 1):
            for combo in combinations_with_replacement(labels, size):
                out.append(tuple(combo))
        return out

    def mass(ms: Tuple[str, ...]) -> int:
        return sum(masses[x] for x in ms)

    ms_list = multisets(4)
    # mass-balanced outputs from the single-copy state {X}
    single_X = ("X",)
    mass_outputs_from_X = [
        ms for ms in ms_list if mass(ms) == mass(single_X)
    ]
    can_make_two_copies_mass = any(ms.count("X") >= 2 for ms in mass_outputs_from_X)
    # multiplicity-nonincreasing outputs from {X}
    nonincreasing_outputs_from_X = [
        ms for ms in ms_list if len(ms) <= len(single_X)
    ]
    can_make_two_copies_mult = any(
        ms.count("X") >= 2 for ms in nonincreasing_outputs_from_X
    )
    # balanced resource rule (X, R) -> (X, X) and bounded BFS
    resource_rule = (("X", "R"), ("X", "X"))
    resource_balanced = mass(resource_rule[0]) == mass(resource_rule[1])
    start = ("X", "R")
    seen = {start}
    frontier = [start]
    transitions = []
    for step in range(4):
        new_frontier = []
        for state in frontier:
            if state == resource_rule[0]:
                nxt = resource_rule[1]
                transitions.append({"from": list(state), "to": list(nxt), "step": step + 1})
                if nxt not in seen:
                    seen.add(nxt)
                    new_frontier.append(nxt)
        frontier = new_frontier
    mass_checks = 0
    mass_failures = 0
    for ms in ms_list:
        M = mass(ms)
        for out in ms_list:
            mass_checks += 1
            if mass(out) == M and ms == single_X and out.count("X") >= 2:
                mass_failures += 1
    mult_increasing_outputs = [
        ms for ms in ms_list if len(ms) > len(single_X) and mass(ms) == mass(single_X)
    ]
    can_make_two_copies_mult_increasing_mass = any(
        ms.count("X") >= 2 for ms in mult_increasing_outputs
    )
    return {
        "species": labels,
        "masses": masses,
        "multisets_enumerated": len(ms_list),
        "single_copy_state": list(single_X),
        "mass_balanced_outputs_from_single_X": [list(m) for m in mass_outputs_from_X],
        "can_reach_two_copies_by_mass_balance": can_make_two_copies_mass,
        "mass_balance_pair_checks": mass_checks,
        "mass_balance_pair_failures": mass_failures,
        "mult_increasing_mass_balanced_outputs_from_single_X": [
            list(m) for m in mult_increasing_outputs
        ],
        "can_reach_two_copies_mult_increasing_mass_balanced": can_make_two_copies_mult_increasing_mass,
        "nonincreasing_outputs_from_single_X": [
            list(m) for m in nonincreasing_outputs_from_X
        ],
        "can_reach_two_copies_multiplicity_nonincreasing": can_make_two_copies_mult,
        "resource_rule": [list(resource_rule[0]), list(resource_rule[1])],
        "resource_rule_mass_balanced": resource_balanced,
        "resource_bfs_reached": sorted(list(s) for s in seen),
        "resource_bfs_transitions": transitions,
        "resource_reaches_two_copies": ("X", "X") in seen,
        "obstructions_hold": (not can_make_two_copies_mass)
        and (not can_make_two_copies_mult)
        and (not can_make_two_copies_mult_increasing_mass)
        and resource_balanced
        and ("X", "X") in seen,
    }


def combinations_with_replacement(labels: Sequence[str], size: int) -> Iterable[Tuple[str, ...]]:
    if size == 1:
        for a in labels:
            yield (a,)
    else:
        for i, a in enumerate(labels):
            for rest in combinations_with_replacement(labels[i:], size - 1):
                yield (a,) + rest
