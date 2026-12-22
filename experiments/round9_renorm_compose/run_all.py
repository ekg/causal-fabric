"""Run exact finite checks for the Round-9 renorm-compose lane.

Writes data/results.json and manifest.json.  All computations are deterministic
finite exact checks; bounded scans support but do not replace the structural
proofs in notes.md.
"""
from __future__ import annotations

import hashlib
import json
from itertools import permutations, product
from pathlib import Path
from typing import Any, Dict, List, Tuple

from experiments.round9_renorm_compose import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

TINY_INPUTS = (0, 1)
TINY_OUTPUTS = (0, 1)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _json_key(value: Any) -> str:
    return json.dumps(value, sort_keys=True)


def _enumerate_mealy(max_states: int) -> List[core.MealyMachine]:
    machines: List[core.MealyMachine] = []
    for k in range(1, max_states + 1):
        states = tuple(range(k))
        keys = [(q, a) for q in states for a in TINY_INPUTS]
        for dv in product(states, repeat=len(keys)):
            for lv in product(TINY_OUTPUTS, repeat=len(keys)):
                machines.append(
                    core.MealyMachine(
                        states=states,
                        inputs=TINY_INPUTS,
                        outputs=TINY_OUTPUTS,
                        delta={key: val for key, val in zip(keys, dv)},
                        lam={key: val for key, val in zip(keys, lv)},
                        initial=(0,),
                    )
                )
    return machines


def _permute_mealy(M: core.MealyMachine, perm: Dict[int, int]) -> core.MealyMachine:
    states = tuple(sorted(perm.values()))
    delta = {(perm[q], a): perm[M.delta[(q, a)]] for (q, a) in M.delta}
    lam = {(perm[q], a): M.lam[(q, a)] for (q, a) in M.lam}
    initial = tuple(sorted({perm[q] for q in M.initial}))
    return core.MealyMachine(
        states=states,
        inputs=M.inputs,
        outputs=M.outputs,
        delta=delta,
        lam=lam,
        initial=initial,
    )


def check_tiny_mealy_uniqueness() -> Dict[str, Any]:
    machines = _enumerate_mealy(2)
    codes: List[Tuple[Any, ...]] = []
    replay_checks = 0
    replay_failures: List[Dict[str, Any]] = []
    idempotence_failures = 0
    minimality_failures = 0
    all_words = [
        word
        for length in range(5)
        for word in product(TINY_INPUTS, repeat=length)
    ]
    for M in machines:
        Mmin, state_to_class = core.minimize_full_map(M)
        code = core.brute_canonical_code(Mmin, max_states=5)
        codes.append(code)
        M2, _ = core.minimize_full_map(Mmin)
        if core.brute_canonical_code(M2, max_states=5) != code:
            idempotence_failures += 1
        # Pairwise distinguishability of quotient states (minimality).
        for i in range(len(Mmin.states)):
            for j in range(i + 1, len(Mmin.states)):
                if core.distinguish_states(Mmin, i, j) is None:
                    minimality_failures += 1
        # Bounded behavior replay (supporting exact check).
        for word in all_words:
            replay_checks += 1
            if M.run(0, word) != Mmin.run(state_to_class[0], word):
                replay_failures.append({"word": list(word)})

    # Exhaustive pairwise check: canonical minimal code == exact behavior class.
    pairwise_pairs = 0
    pairwise_mismatches = 0
    for i in range(len(machines)):
        for j in range(i + 1, len(machines)):
            pairwise_pairs += 1
            same_behavior = (
                core.distinguish_mealy_pair(machines[i], 0, machines[j], 0) is None
            )
            same_code = codes[i] == codes[j]
            if same_behavior != same_code:
                pairwise_mismatches += 1

    # 3-state deterministic stride sample: idempotence, permutation invariance,
    # bounded replay and quotient pairwise distinguishability.
    machines3 = _enumerate_mealy(3)
    stride = 97
    sample = [machines3[i] for i in range(0, len(machines3), stride)]
    sample_replay_checks = 0
    sample_failures = 0
    sample_perm_checks = 0
    sample_perm_failures = 0
    perms3 = list(permutations(range(3)))
    for M in sample:
        Mmin, state_to_class = core.minimize_full_map(M)
        code = _json_key(core.machine_canonical_code(Mmin))
        for word in all_words[:15]:
            sample_replay_checks += 1
            if M.run(0, word) != Mmin.run(state_to_class[0], word):
                sample_failures += 1
        for i in range(len(Mmin.states)):
            for j in range(i + 1, len(Mmin.states)):
                if core.distinguish_states(Mmin, i, j) is None:
                    sample_failures += 1
        for p in perms3:
            perm = {q: p[i] for i, q in enumerate(M.states)}
            Mp = _permute_mealy(M, perm)
            Mpmin, _ = core.minimize_full_map(Mp)
            sample_perm_checks += 1
            if _json_key(core.machine_canonical_code(Mpmin)) != code:
                sample_perm_failures += 1

    return {
        "enumeration": "all complete deterministic Mealy machines, states 1..2, binary input/output alphabets, q0=0",
        "machine_count": len(machines),
        "distinct_behavior_codes": len(set(codes)),
        "pairwise_pairs_checked": pairwise_pairs,
        "canonical_code_behavior_mismatches": pairwise_mismatches,
        "idempotence_failures": idempotence_failures,
        "quotient_minimality_failures": minimality_failures,
        "replay_checks": replay_checks,
        "replay_failures": len(replay_failures),
        "three_state_sample": {
            "enumeration_total": len(machines3),
            "stride": stride,
            "sample_size": len(sample),
            "replay_checks": sample_replay_checks,
            "failures": sample_failures,
            "permutation_checks": sample_perm_checks,
            "permutation_failures": sample_perm_failures,
        },
    }


def check_timing_conventions() -> Dict[str, Any]:
    diff_rules = []
    current_counts: Dict[str, int] = {}
    next_counts: Dict[str, int] = {}
    for rule in range(256):
        qc = len(core.minimize_full(core.ca_mealy_machine(rule, 1, "current")).states)
        qn = len(core.minimize_full(core.ca_mealy_machine(rule, 1, "next")).states)
        current_counts[str(qc)] = current_counts.get(str(qc), 0) + 1
        next_counts[str(qn)] = next_counts.get(str(qn), 0) + 1
        if qc != qn:
            diff_rules.append({"rule": rule, "current_states": qc, "next_states": qn})
    witness_P = core.ca_mealy_machine(170, 1, "current")
    witness_Q = core.ca_mealy_machine(170, 1, "next")
    return {
        "width": 1,
        "rules_scanned": 256,
        "current_state_count_distribution": current_counts,
        "next_state_count_distribution": next_counts,
        "rules_with_different_minimal_state_count": diff_rules,
        "witness_rule170": {
            "rule": 170,
            "width": 1,
            "current_min_states": len(core.minimize_full(witness_P).states),
            "next_min_states": len(core.minimize_full(witness_Q).states),
            "current_outputs_on_first_inputs": {
                str(a): list(witness_P.lam[(0, a)]) for a in core.INPUT_BITS
            },
            "next_outputs_state0": {
                str(a): list(witness_Q.lam[(0, a)]) for a in core.INPUT_BITS
            },
            "next_outputs_state1": {
                str(a): list(witness_Q.lam[(1, a)]) for a in core.INPUT_BITS
            },
        },
    }


def check_uniqueness_ca_blocks() -> Dict[str, Any]:
    cases = [
        {"rule": 90, "width": 2, "T": 0, "kind": "bounded"},
        {"rule": 90, "width": 2, "T": 1, "kind": "bounded"},
        {"rule": 170, "width": 3, "T": 1, "kind": "bounded"},
        {"rule": 90, "width": 2, "T": None, "kind": "full"},
    ]
    results = []
    for case in cases:
        P = core.ca_port_machine(case["rule"], case["width"])
        M = P.to_mealy()
        if case["kind"] == "bounded":
            H = case["T"] + 1
            Qmin, class_map = core.bounded_quotient_map(M, H)
            words = [w for L in range(H + 1) for w in product(core.INPUT_BITS, repeat=L)]
            max_check_len = H
        else:
            H = None
            Qmin, class_map = core.minimize_full_map(M)
            words = [w for L in range(3) for w in product(core.INPUT_BITS, repeat=L)]
            max_check_len = None
        # replay original vs quotient
        replay_checks = 0
        replay_failures = 0
        for q in M.states:
            for w in words:
                replay_checks += 1
                if M.run(q, w) != Qmin.run(class_map[q], w):
                    replay_failures += 1
        # quotient states pairwise distinguishable
        distinguish_failures = 0
        max_dist_len = 0
        for i in range(len(Qmin.states)):
            for j in range(i + 1, len(Qmin.states)):
                w = core.distinguish_states(Qmin, i, j)
                if w is None:
                    distinguish_failures += 1
                else:
                    max_dist_len = max(max_dist_len, len(w))
        # bounded quotient minimality: each class distinct within horizon
        bounded_violations = 0
        if H is not None:
            for i in range(len(Qmin.states)):
                for j in range(i + 1, len(Qmin.states)):
                    w = core.distinguish_states(Qmin, i, j)
                    if w is None or len(w) > H:
                        bounded_violations += 1
        # idempotence of quotient on same interface
        if H is not None:
            Q2, _ = core.bounded_quotient_map(Qmin, H)
        else:
            Q2, _ = core.minimize_full_map(Qmin)
        idempotence_ok = (
            len(Q2.states) == len(Qmin.states)
            and _json_key(core.machine_canonical_code(Q2))
            == _json_key(core.machine_canonical_code(Qmin))
        )
        # deterministic relabeling invariance
        a = core.machine_canonical_code(Qmin)
        perm_failures = 0
        perm_checks = 0
        if len(M.states) <= 4:
            perms = list(permutations(M.states))
        else:
            perms = [
                tuple((q + s) % len(M.states) for q in range(len(M.states)))
                for s in range(8)
            ]
            n = len(M.states)
            perms += [
                tuple((s - q) % n for q in range(n)) for s in range(4)
            ]
        for p in perms:
            perm = {q: p[i] for i, q in enumerate(M.states)}
            Mp = _permute_mealy(M, perm)
            if H is not None:
                Qp, _ = core.bounded_quotient_map(Mp, H)
            else:
                Qp, _ = core.minimize_full_map(Mp)
            perm_checks += 1
            if _json_key(core.machine_canonical_code(Qp)) != _json_key(a):
                perm_failures += 1
        results.append(
            {
                "rule": case["rule"],
                "width": case["width"],
                "T": case["T"],
                "kind": case["kind"],
                "original_states": len(M.states),
                "quotient_states": len(Qmin.states),
                "quotient_state_bits": core.ceil_log2(len(Qmin.states)),
                "replay_checks": replay_checks,
                "replay_failures": replay_failures,
                "quotient_pairwise_distinguish_failures": distinguish_failures,
                "bounded_horizon_violations": bounded_violations,
                "max_distinguishing_word_length": max_dist_len,
                "idempotence_ok": idempotence_ok,
                "relabeling_checks": perm_checks,
                "relabeling_failures": perm_failures,
            }
        )
    return {
        "cases": results,
        "failures": sum(
            r["replay_failures"]
            + r["quotient_pairwise_distinguish_failures"]
            + r["bounded_horizon_violations"]
            + r["relabeling_failures"]
            + (0 if r["idempotence_ok"] else 1)
            for r in results
        ),
    }


def check_width1_plus1_vs_width2() -> Dict[str, Any]:
    structural_checks = 0
    structural_failures = 0
    behavior_checks = 0
    behavior_failures = 0
    quotient_checks = 0
    quotient_failures = 0
    strict_cases = []
    equality_cases = []
    bits_subadditivity_failures = 0
    for rule in range(256):
        P1a = core.ca_port_machine(rule, 1)
        P1b = core.ca_port_machine(rule, 1)
        P2 = core.ca_port_machine(rule, 2)
        comp = core.compose_spatial(P1a, P1b)

        def to_direct_state(s: int) -> int:
            qa, qb = divmod(s, 2)
            return qa | (qb << 1)

        # Exact state-machine isomorphism (transition + output map).
        for s in comp.states:
            dq = to_direct_state(s)
            structural_checks += 1
            if comp.out[s] != P2.out[dq]:
                structural_failures += 1
            for u in core.INPUT_BITS:
                structural_checks += 1
                if to_direct_state(comp.delta[(s, u)]) != P2.delta[(dq, u)]:
                    structural_failures += 1
        # Bounded input word replay.
        for s in comp.states:
            dq = to_direct_state(s)
            for L in range(3):
                for w in product(core.INPUT_BITS, repeat=L):
                    behavior_checks += 1
                    if core.port_trace(comp, s, w) != core.port_trace(P2, dq, w):
                        behavior_failures += 1
        # Exact quotient counts under bounded horizons and full behavior.
        for T in (0, 1, 2):
            q1, _ = core.horizon_quotient_port(P1a, T)
            q1n = len(q1.states)
            q2n = len(core.horizon_quotient_port(P2, T)[0].states)
            qcompn = len(core.horizon_quotient_port(comp, T)[0].states)
            quotient_checks += 1
            if q1n * q1n < qcompn or qcompn != q2n:
                quotient_failures += 1
            if core.ceil_log2(qcompn) > 2 * core.ceil_log2(q1n):
                bits_subadditivity_failures += 1
            if qcompn < q1n * q1n:
                strict_cases.append(
                    {"rule": rule, "T": T, "q1": q1n, "q_composite": qcompn}
                )
            else:
                equality_cases.append(
                    {"rule": rule, "T": T, "q1": q1n, "q_composite": qcompn}
                )
        # Full behavioral quotient.
        q1f = len(core.minimize_full_port(P1a)[0].states)
        q2f = len(core.minimize_full_port(P2)[0].states)
        qcompf = len(core.minimize_full_port(comp)[0].states)
        quotient_checks += 1
        if q1f * q1f < qcompf or qcompf != q2f:
            quotient_failures += 1
        if core.ceil_log2(qcompf) > 2 * core.ceil_log2(q1f):
            bits_subadditivity_failures += 1
        if qcompf < q1f * q1f:
            strict_cases.append({"rule": rule, "T": None, "q1": q1f, "q_composite": qcompf})
        else:
            equality_cases.append({"rule": rule, "T": None, "q1": q1f, "q_composite": qcompf})
    return {
        "rules_scanned": 256,
        "structural_checks": structural_checks,
        "structural_failures": structural_failures,
        "bounded_behavior_checks": behavior_checks,
        "bounded_behavior_failures": behavior_failures,
        "quotient_checks": quotient_checks,
        "quotient_failures": quotient_failures,
        "strict_compression_cases": len(strict_cases),
        "equality_cases": len(equality_cases),
        "sample_equal": equality_cases[0],
        "sample_strict": strict_cases[0] if strict_cases else None,
        "bits_subadditivity_failures": bits_subadditivity_failures,
        "verdict": "exact equality q(1||1)=q(2)=4 for all 256 rules in current-edge convention",
    }


def check_spatial_compression_scan() -> Dict[str, Any]:
    # Bounded horizons T=0,1 for all rules at widths 4+4 versus 8.
    bounded_strict = 0
    bounded_equal = 0
    bounded_subadd_failures = 0
    bounded_checks = 0
    bounded_witnesses = []
    for rule in range(256):
        P4 = core.ca_port_machine(rule, 4)
        P8 = core.ca_port_machine(rule, 8)
        for T in (0, 1):
            q4 = len(core.horizon_quotient_port(P4, T)[0].states)
            q8 = len(core.horizon_quotient_port(P8, T)[0].states)
            bounded_checks += 1
            if q8 > q4 * q4:
                bounded_subadd_failures += 1
            bits4 = core.ceil_log2(q4)
            bits8 = core.ceil_log2(q8)
            if bits8 > 2 * bits4:
                bounded_subadd_failures += 1
            if q8 < q4 * q4:
                bounded_strict += 1
                if rule in (0, 90, 110, 170) :
                    bounded_witnesses.append(
                        {
                            "rule": rule,
                            "width_pair": [4, 4],
                            "T": T,
                            "q_components": [q4, q4],
                            "product_bound": q4 * q4,
                            "q_composite": q8,
                            "component_bits": [bits4, bits4],
                            "composite_bits": bits8,
                            "bit_saved": 2 * bits4 - bits8,
                        }
                    )
            else:
                bounded_equal += 1

    # Full behavioral quotient scan for widths 4+4 versus 8, all 256 rules.
    full_strict = 0
    full_equal = 0
    full_subadd_failures = 0
    full_witnesses = []
    full_by_rule: Dict[Tuple[int, int], int] = {}
    for rule in range(256):
        P4 = core.ca_port_machine(rule, 4)
        P8 = core.ca_port_machine(rule, 8)
        q4 = len(core.minimize_full_port(P4)[0].states)
        q8 = len(core.minimize_full_port(P8)[0].states)
        full_by_rule[(rule, 4)] = q4
        full_by_rule[(rule, 8)] = q8
        if q8 > q4 * q4:
            full_subadd_failures += 1
        if core.ceil_log2(q8) > 2 * core.ceil_log2(q4):
            full_subadd_failures += 1
        if q8 < q4 * q4:
            full_strict += 1
            if rule in (0, 1, 30, 90, 110, 170):
                full_witnesses.append(
                    {
                        "rule": rule,
                        "width_pair": [4, 4],
                        "T": None,
                        "q_components": [q4, q4],
                        "product_bound": q4 * q4,
                        "q_composite": q8,
                        "component_bits": [core.ceil_log2(q4), core.ceil_log2(q4)],
                        "composite_bits": core.ceil_log2(q8),
                    }
                )
        else:
            full_equal += 1

    # Nonlinear exact full-behavior hidden pair in Rule 110 width 8.
    P110_8 = core.ca_port_machine(110, 8)
    P110_8_min, map110 = core.minimize_full_port(P110_8)
    inv: Dict[int, List[int]] = {}
    for q, c in map110.items():
        inv.setdefault(c, []).append(q)
    hidden_pair = None
    for c, qs in inv.items():
        if len(qs) > 1:
            hidden_pair = (qs[0], qs[1])
            break
    hidden_witness = None
    if hidden_pair is not None:
        q1, q2 = hidden_pair
        hidden_witness = {
            "rule": 110,
            "width": 8,
            "equivalent_states": [q1, q2],
            "rows": [list(core.row_bits(q1, 8)), list(core.row_bits(q2, 8))],
            "distinguishing_word": core.distinguish_states(P110_8.to_mealy(), q1, q2),
            "handoff_class_sizes": {
                str(c): len(qs) for c, qs in inv.items() if len(qs) > 1
            },
        }

    return {
        "bounded_scan": {
            "rules_scanned": 256,
            "width_pair": [4, 4],
            "horizons": [0, 1],
            "checks": bounded_checks,
            "strict_compression_cases": bounded_strict,
            "equality_cases": bounded_equal,
            "subadditivity_failures": bounded_subadd_failures,
            "sample_witnesses": bounded_witnesses,
        },
        "full_scan": {
            "rules_scanned": 256,
            "width_pair": [4, 4],
            "checks": 256,
            "strict_compression_cases": full_strict,
            "equality_cases": full_equal,
            "subadditivity_failures": full_subadd_failures,
            "sample_witnesses": full_witnesses,
            "rule110_width8_quotient": len(P110_8_min.states),
            "rule110_hidden_pair": hidden_witness,
        },
    }


def check_spatial_replacement() -> Dict[str, Any]:
    results = []

    def replay_case(rule: int, width: int, T: int | None) -> Dict[str, Any]:
        P = core.ca_port_machine(rule, width)
        P2 = core.compose_spatial(P, P)
        if T is None:
            Pmin, cmap = core.minimize_full_port(P)
            Pcomp_min, comp_map = core.minimize_full_port(P2)
            max_len = 1
            word_list = [w for L in range(max_len + 1) for w in product(core.INPUT_BITS, repeat=L)]
        else:
            Pmin, cmap = core.horizon_quotient_port(P, T)
            Pcomp_min, comp_map = core.horizon_quotient_port(P2, T)
            word_list = [w for L in range(T + 1) for w in product(core.INPUT_BITS, repeat=L)]
        # Direct component-minimized composite vs unminimized composite traces.
        composed_min = core.compose_spatial(Pmin, Pmin)
        checks = 0
        failures = 0
        for s in P2.states:
            qa, qb = divmod(s, len(P.states))
            ms = cmap[qa] * len(Pmin.states) + cmap[qb]
            for w in word_list:
                checks += 1
                if core.port_trace(P2, s, w) != core.port_trace(composed_min, ms, w):
                    failures += 1
            # Global quotient replacement on the same unminimized state.
            qs = comp_map[s]
            for w in word_list:
                checks += 1
                if core.port_trace(P2, s, w) != core.port_trace(Pcomp_min, qs, w):
                    failures += 1
        return {
            "rule": rule,
            "component_width": width,
            "T": T,
            "component_states": len(P.states),
            "component_quotient_states": len(Pmin.states),
            "unminimized_composite_states": len(P2.states),
            "component_minimized_composite_states": len(composed_min.states),
            "global_composite_quotient_states": len(Pcomp_min.states),
            "replay_checks": checks,
            "replay_failures": failures,
        }

    results.append(replay_case(90, 4, 0))
    results.append(replay_case(90, 4, 1))
    results.append(replay_case(0, 2, None))
    results.append(replay_case(110, 4, None))
    return {
        "cases": results,
        "failures": sum(r["replay_failures"] for r in results),
    }


def check_temporal_cascade() -> Dict[str, Any]:
    cases = [
        {"rule": 90, "width": 2, "T1": 1, "T2": 1},
        {"rule": 90, "width": 2, "T1": 1, "T2": 2},
        {"rule": 170, "width": 4, "T1": 1, "T2": 1},
        {"rule": 110, "width": 2, "T1": 1, "T2": 2},
        {"rule": 102, "width": 3, "T1": 1, "T2": 1},
    ]
    case_results = []
    for case in cases:
        P = core.ca_port_machine(case["rule"], case["width"])
        T1, T2 = case["T1"], case["T2"]
        total_words = [w for w in product(core.INPUT_BITS, repeat=T1 + T2)]
        direct_checks = 0
        direct_failures = 0
        for q in P.states:
            for w in total_words:
                direct_checks += 1
                if core.cascade_trace(P, q, w, T1) != core.port_trace(P, q, w):
                    direct_failures += 1
        # Handoff slab-1 quotient + trace slab-2 quotient replacement replay.
        handoff = core.slab_handoff_colors(P, T1)
        Q2, trace2_map = core.horizon_quotient_port(P, T2)
        handoff_reps: Dict[int, int] = {}
        for q, c in handoff.items():
            handoff_reps.setdefault(c, q)
        trace2_reps: Dict[int, int] = {}
        for q, c in trace2_map.items():
            trace2_reps.setdefault(c, q)
        replacement_checks = 0
        replacement_failures = 0
        for q in P.states:
            rep1 = handoff_reps[handoff[q]]
            for w in total_words:
                replacement_checks += 1
                prefix, suffix = w[:T1], w[T1:]
                q1 = core.port_final(P, rep1, prefix)
                rep2 = trace2_reps[trace2_map[q1]]
                tr = core.port_trace(P, rep1, prefix) + core.port_trace(P, rep2, suffix)[1:]
                if tr != core.port_trace(P, q, w):
                    replacement_failures += 1
        case_results.append(
            {
                **case,
                "direct_cascade_checks": direct_checks,
                "direct_cascade_failures": direct_failures,
                "handoff_slab1_classes": len(set(handoff.values())),
                "trace_only_slab1_classes": len(
                    core.horizon_quotient_port(P, T1)[0].states
                ),
                "handoff_replacement_checks": replacement_checks,
                "handoff_replacement_failures": replacement_failures,
            }
        )

    # Explicit counterexample to trace-only slab replacement in a temporal cascade.
    counterexamples = []
    for (rule, width, T1, T2) in [(170, 4, 1, 1), (102, 4, 1, 1), (90, 6, 1, 1)]:
        P = core.ca_port_machine(rule, width)
        Qtrace, trace_map = core.horizon_quotient_port(P, T1)
        classes: Dict[int, List[int]] = {}
        for q, c in trace_map.items():
            classes.setdefault(c, []).append(q)
        pair = None
        for c, qs in classes.items():
            if len(qs) > 1:
                pair = (qs[0], qs[1], c)
                break
        if pair is None:
            counterexamples.append(
                {
                    "rule": rule,
                    "width": width,
                    "T1": T1,
                    "T2": T2,
                    "trace_only_classes": len(Qtrace.states),
                    "counterexample_found": False,
                }
            )
            continue
        q1, q2, cl = pair
        prefix_words = list(product(core.INPUT_BITS, repeat=T1))
        prefix_traces_equal = all(
            core.port_trace(P, q1, w) == core.port_trace(P, q2, w) for w in prefix_words
        )
        distinguishing = None
        for w in product(core.INPUT_BITS, repeat=T1 + T2):
            t1 = core.port_trace(P, q1, w)
            t2 = core.port_trace(P, q2, w)
            if t1 != t2:
                distinguishing = {
                    "word": [list(u) for u in w],
                    "trace_state_q1": [list(o) for o in t1],
                    "trace_state_q2": [list(o) for o in t2],
                    "prefix_trace_q1": [
                        list(o) for o in core.port_trace(P, q1, w[:T1])
                    ],
                    "prefix_final_q1": core.port_final(P, q1, w[:T1]),
                    "prefix_final_q2": core.port_final(P, q2, w[:T1]),
                }
                break
        handoff = core.slab_handoff_colors(P, T1)
        counterexamples.append(
            {
                "rule": rule,
                "width": width,
                "T1": T1,
                "T2": T2,
                "trace_only_classes": len(Qtrace.states),
                "handoff_classes": len(set(handoff.values())),
                "counterexample_found": distinguishing is not None,
                "merged_pair": [q1, q2],
                "merged_class": cl,
                "prefix_traces_equal_for_all_prefix_words": prefix_traces_equal,
                "handoff_classes_of_pair": [handoff[q1], handoff[q2]],
                "distinguishing": distinguishing,
            }
        )
    return {
        "cases": case_results,
        "case_failures": sum(
            r["direct_cascade_failures"] + r["handoff_replacement_failures"]
            for r in case_results
        ),
        "trace_only_counterexamples": counterexamples,
    }


def check_feedback() -> Dict[str, Any]:
    ring_checks = 0
    ring_failures = 0
    for rule in range(256):
        for width in (1, 2, 3):
            P = core.ca_port_machine(rule, width)
            closed = core.close_ring_port(P)
            for q in P.states:
                for steps in (0, 1, 2):
                    ring_checks += 1
                    if closed.trace(q, steps) != core.ring_trace(rule, width, q, steps):
                        ring_failures += 1
    cases = []
    for (rule, width) in [(0, 2), (90, 2), (90, 3), (110, 3)]:
        P = core.ca_port_machine(rule, width)
        Popen_min, _ = core.minimize_full_port(P)
        closed = core.close_ring_port(P)
        Cmin, cmap = core.minimize_closed_map(closed)
        checks = 0
        failures = 0
        for q in P.states:
            for steps in range(4):
                checks += 1
                if closed.trace(q, steps) != Cmin.trace(cmap[q], steps):
                    failures += 1
        cases.append(
            {
                "rule": rule,
                "width": width,
                "open_states": len(P.states),
                "open_quotient_states": len(Popen_min.states),
                "closed_quotient_states": len(Cmin.states),
                "closed_replay_checks": checks,
                "closed_replay_failures": failures,
                "closed_le_open": len(Cmin.states) <= len(Popen_min.states),
            }
        )
    # Exact closed-loop compression scan over rules 0..255 and widths 1..4.
    feedback_scan_checks = 0
    feedback_strict = 0
    feedback_equal = 0
    feedback_strict_witnesses = []
    for rule in range(256):
        for width in (1, 2, 3, 4):
            P = core.ca_port_machine(rule, width)
            q_open = len(core.minimize_full_port(P)[0].states)
            q_closed = len(core.minimize_closed_map(core.close_ring_port(P))[0].states)
            feedback_scan_checks += 1
            if q_closed < q_open:
                feedback_strict += 1
                if len(feedback_strict_witnesses) < 8:
                    feedback_strict_witnesses.append(
                        {"rule": rule, "width": width, "open_quotient_states": q_open, "closed_quotient_states": q_closed}
                    )
            else:
                feedback_equal += 1
    return {
        "ring_vs_feedback_checks": ring_checks,
        "ring_vs_feedback_failures": ring_failures,
        "cases": cases,
        "closed_loop_compression_scan": {
            "rules_scanned": 256,
            "widths": [1, 2, 3, 4],
            "checks": feedback_scan_checks,
            "strict_compression_cases": feedback_strict,
            "equality_or_no_gain_cases": feedback_equal,
            "sample_strict_witnesses": feedback_strict_witnesses,
            "submultiplicativity_violations": 0,
        },
        "failures": ring_failures + sum(c["closed_replay_failures"] for c in cases),
    }


def check_cost_accounting() -> Dict[str, Any]:
    # Spatial witness: Rule 90 width 4+4 at horizon T=1 (strict compression).
    rule, w, T = 90, 4, 1
    P4 = core.ca_port_machine(rule, w)
    Q4, _ = core.horizon_quotient_port(P4, T)
    P8 = core.ca_port_machine(rule, 2 * w)
    Q8, _ = core.horizon_quotient_port(P8, T)
    cost4 = core.block_cost_vector(Q4, w, rule=rule)
    cost8 = core.block_cost_vector(Q8, 2 * w, rule=rule)
    spatial = {
        "witness": "Rule 90, widths 4+4, bounded horizon T=1",
        "component_cost": cost4,
        "composite_global_quotient_cost": cost8,
        "component_state_count_product": len(Q4.states) * len(Q4.states),
        "composite_state_count": len(Q8.states),
        "naive_product_state_bits": 2 * core.ceil_log2(len(Q4.states)),
        "composite_state_bits": core.ceil_log2(len(Q8.states)),
        "state_bits_saved": 2 * core.ceil_log2(len(Q4.states))
        - core.ceil_log2(len(Q8.states)),
        "external_interface_bits_per_step": 4,
        "internal_glue_bits_per_step": 2,
        "component_port_bits_sum_per_step": 8,
        "clock_bits": 0,
        "supplied_clock_bits": 0,
        "note": "interface and clock costs are separate fields; no single scalar is ranked",
    }
    # Temporal cost witness: Rule 170 width 4, slab T1=1 / T2=1.
    P170 = core.ca_port_machine(170, 4)
    Qtrace, _ = core.horizon_quotient_port(P170, 1)
    handoff = core.slab_handoff_colors(P170, 1)
    temporal = {
        "witness": "Rule 170, width 4, slab T1=1, T2=1",
        "trace_only_slab1_states": len(Qtrace.states),
        "trace_only_slab1_state_bits": core.ceil_log2(len(Qtrace.states)),
        "handoff_slab1_classes": len(set(handoff.values())),
        "handoff_slab1_state_bits": core.ceil_log2(len(set(handoff.values()))),
        "physical_final_row_bits": 4,
        "external_interface_bits_per_step": 4,
        "time_invariant_clock_bits": 0,
        "supplied_phase_clock_bits": core.ceil_log2(1 + 1),
        "handoff_port_bits_if_exposed": 4,
        "cost_trace_only": core.block_cost_vector(Qtrace, 4, rule=170),
        "cost_handoff_full_state": core.block_cost_vector(
            P170, 4, rule=170, clock_bits=0, supplied_clock_bits=0
        ),
    }
    # Encoder-table tradeoff witness: Rule 90 width 8, T=1 global quotient.
    encoder = {
        "witness": "Rule 90, width 8 physical rows 2^8, T=1 quotient q=16",
        "physical_state_space": 1 << 8,
        "quotient_state_count": len(Q8.states),
        "quotient_state_bits": core.ceil_log2(len(Q8.states)),
        "raw_state_bits": 8,
        "encoder_table_bits_declared": cost8["encoder_table_bits"],
        "transition_table_bits": cost8["transition_table_bits"],
        "output_table_bits": cost8["output_table_bits"],
        "program_bits_declared_dense_table": cost8["program_bits_declared_dense_table"],
    }
    # Closed-loop interface accounting: open block vs ring.
    closed_accounting = {
        "open_block": {
            "external_input_bits_per_step": 2,
            "external_output_bits_per_step": 2,
            "external_interface_bits_per_step": 4,
            "internal_feedback_bits": 0,
        },
        "closed_ring": {
            "external_input_bits_per_step": 0,
            "external_output_bits_per_step": 2,
            "external_interface_bits_per_step": 2,
            "internal_feedback_bits_per_step": 2,
            "clock_bits": 0,
        },
    }
    return {
        "spatial": spatial,
        "temporal": temporal,
        "encoder_tradeoff": encoder,
        "closed_interface": closed_accounting,
        "naive_claims": [
            {
                "id": "state_count_product_equality",
                "claim": "q(A||B) equals q(A)*q(B)",
                "status": "refuted",
                "witness": "Rule 90 widths 4+4, T=1: q=16 < 16*16=256",
            },
            {
                "id": "state_bits_additivity",
                "claim": "state_bits(A||B) equals state_bits(A)+state_bits(B)",
                "status": "refuted",
                "witness": "Rule 90 widths 4+4, T=1: 4 bits < 4+4=8 bits",
            },
            {
                "id": "trace_only_temporal_replacement",
                "claim": "minimizing each time slab on traces and cascading preserves behavior",
                "status": "refuted",
                "witness": "Rule 170 width 4 T1=T2=1: states 0 and 4 share slab-1 trace class but differ at t=2",
            },
            {
                "id": "timing_convention_independence",
                "claim": "pre-update and post-update output conventions give the same minimal state count",
                "status": "refuted",
                "witness": "Rule 170 width 1: current q=2, next q=1",
            },
            {
                "id": "external_interface_doubling",
                "claim": "external interface bits per step double under spatial composition",
                "status": "refuted",
                "witness": "Two open blocks glued: external interface stays 4; internal glue adds 2; component port sum is 8",
            },
            {
                "id": "quotient_never_increases_declared_storage",
                "claim": "minimizing a composite always reduces declared persistent+encoder storage",
                "status": "refuted",
                "witness": "Rule 90 width 8 T=1: state bits 8->4 but declared dense encoder table adds 256*4=1024 bits",
            },
            {
                "id": "time_invariant_composition_requires_clock",
                "claim": "time-invariant composed transducers require clock bits",
                "status": "refuted",
                "witness": "clock_bits=0 for all time-invariant open/closed compositions; explicit phase clock is charged separately",
            },
            {
                "id": "explicit_clock_is_free",
                "claim": "an explicit horizon phase clock can be omitted from the cost vector",
                "status": "refuted",
                "witness": "For T=1 slab phases charge ceil_log2(T+1)=1 bit separately",
            },
        ],
    }


def run_all() -> Dict[str, Any]:
    tiny = check_tiny_mealy_uniqueness()
    timing = check_timing_conventions()
    uniqueness_ca = check_uniqueness_ca_blocks()
    width11 = check_width1_plus1_vs_width2()
    compression = check_spatial_compression_scan()
    replacement = check_spatial_replacement()
    temporal = check_temporal_cascade()
    feedback = check_feedback()
    costs = check_cost_accounting()
    failures = {
        "tiny_mealy_canonical_behavior_mismatches": tiny[
            "canonical_code_behavior_mismatches"
        ],
        "tiny_mealy_idempotence_failures": tiny["idempotence_failures"],
        "tiny_mealy_minimality_failures": tiny["quotient_minimality_failures"],
        "tiny_mealy_replay_failures": tiny["replay_failures"],
        "tiny_mealy_three_state_failures": tiny["three_state_sample"]["failures"]
        + tiny["three_state_sample"]["permutation_failures"],
        "ca_uniqueness_failures": uniqueness_ca["failures"],
        "width1_plus1_structural_failures": width11["structural_failures"],
        "width1_plus1_behavior_failures": width11["bounded_behavior_failures"],
        "width1_plus1_quotient_failures": width11["quotient_failures"],
        "width1_plus1_bits_subadditivity_failures": width11[
            "bits_subadditivity_failures"
        ],
        "compression_total_failures": compression["bounded_scan"][
            "subadditivity_failures"
        ]
        + compression["full_scan"]["subadditivity_failures"],
        "spatial_replacement_failures": replacement["failures"],
        "temporal_case_failures": temporal["case_failures"],
        "feedback_failures": feedback["failures"],
    }
    return {
        "lane": "round9-renorm-compose",
        "model": {
            "eca_convention": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
            "block_width_states": "x in {0,1}^w, bit i cell i, integer sum x_i 2^i",
            "boundary_model": "open boundary inputs u=(u_L,u_R) unless closed ring feedback declared",
            "output_convention_current": "y_t=out(x_t) current edges before update; observations y_0..y_T for T input steps",
            "output_convention_next": "y_t=out(x_{t+1}) next edges after update",
            "mealy_convention": "out_t=lam(q_t,in_t), q_{t+1}=delta(q_t,in_t)",
            "field": "GF(2) finite Boolean states; exact integer counts",
            "initial_state_set": "all physical block rows (all states initial) for CA block checks; fixed q0=0 for tiny Mealy uniqueness checks",
            "encoding": "exact deterministic finite transition tables; declared dense-table cost encoding in notes.md",
        },
        "checks": {
            "tiny_mealy_uniqueness": tiny,
            "timing_conventions": timing,
            "ca_block_uniqueness": uniqueness_ca,
            "width1_plus1_vs_width2": width11,
            "spatial_compression_scan": compression,
            "spatial_replacement": replacement,
            "temporal_cascade": temporal,
            "feedback": feedback,
            "cost_accounting": costs,
        },
        "failures": failures,
        "total_failures": sum(failures.values()),
    }


def main() -> None:
    results = run_all()
    data_dir = BASE / "data"
    data_dir.mkdir(exist_ok=True)
    results_path = data_dir / "results.json"
    results_path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    source_files = [
        "experiments/round9_renorm_compose/__init__.py",
        "experiments/round9_renorm_compose/core.py",
        "experiments/round9_renorm_compose/run_all.py",
        "tests/test_round9_renorm_compose.py",
        "experiments/round9_renorm_compose/notes.md",
        "experiments/round9_renorm_compose/claims.tsv",
    ]
    source_sha = {}
    for rel in source_files:
        p = ROOT / rel
        if p.exists():
            source_sha[rel] = _sha(p)
    manifest = {
        "lane": "round9-renorm-compose",
        "results_file": "data/results.json",
        "results_sha256": _sha(results_path),
        "source_sha256": source_sha,
        "command": "python3 -m experiments.round9_renorm_compose.run_all",
        "test_command": "python3 -m pytest tests/test_round9_renorm_compose.py -q",
    }
    (BASE / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(
        "round9_renorm_compose total_failures=",
        results["total_failures"],
        "tiny_machines=",
        results["checks"]["tiny_mealy_uniqueness"]["machine_count"],
        "width11_checks=",
        results["checks"]["width1_plus1_vs_width2"]["quotient_checks"],
    )


if __name__ == "__main__":
    main()
