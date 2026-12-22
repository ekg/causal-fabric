"""Track C red-team: clock-free partial-observation/feedback realization claims."""

from __future__ import annotations

from itertools import combinations, product
from typing import Any, Iterable, Sequence

from . import core


# ---------------------------------------------------------------------------
# Clock accounting and convention splits
# ---------------------------------------------------------------------------


def _min_clique_cover(n: int, compatible: list[list[bool]]) -> int:
    """Exact minimum number of pairwise-compatible blocks covering n situations."""
    clique_masks: list[int] = []
    for mask in range(1, 1 << n):
        members = [i for i in range(n) if (mask >> i) & 1]
        if all(compatible[i][j] for a, i in enumerate(members) for j in members[a + 1 :]):
            clique_masks.append(mask)
    coverable: dict[int, int] = {0: 0}
    for mask in sorted(clique_masks, key=lambda m: m.bit_count()):
        pass

    INF = 10**9
    best = [INF] * (1 << n)
    best[0] = 0
    for mask in range(1, 1 << n):
        # pick lowest uncovered bit to avoid permutations
        low = (mask & -mask).bit_length() - 1
        for cm in clique_masks:
            if (cm >> low) & 1 and (cm & mask) == cm:
                cand = best[mask ^ cm] + 1
                if cand < best[mask]:
                    best[mask] = cand
    return best[(1 << n) - 1]


def _residual_profile(
    delta: Sequence[int],
    lam: Sequence[int],
    initial: Sequence[int],
    horizon: int,
) -> dict[str, Any]:
    """Exact horizon profile for a singleton-input total machine.

    For time-invariant minimization with partial observation at horizon T, each
    reachable situation (t, state) needs a state whose output suffix agrees on
    every continuation word of length at most min(remaining horizons).  For the
    singleton input alphabet, the residual of a state with ``rem`` steps left is
    the output sequence of length ``rem``.  Two situations are compatible iff
    those sequences agree on their common prefix.
    """
    layers: list[list[int]] = [sorted(set(initial))]
    for _ in range(horizon):
        layers.append(sorted({delta[s] for s in layers[-1]}))
    situations = []
    for t in range(horizon):
        rem = horizon - t
        for s in layers[t]:
            seq = []
            cur = s
            for _ in range(rem):
                seq.append(lam[cur])
                cur = delta[cur]
            situations.append({"layer": t, "state": s, "remaining": rem, "seq": tuple(seq)})
    n = len(situations)
    compatible = [[True] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            rem = min(situations[i]["remaining"], situations[j]["remaining"])
            compatible[i][j] = situations[i]["seq"][:rem] == situations[j]["seq"][:rem]
    min_states = _min_clique_cover(n, compatible)
    bits = core.ceil_log2(min_states)
    return {
        "horizon": horizon,
        "layers": layers[:horizon],
        "n_situations": n,
        "situations": [
            {"layer": s["layer"], "state": s["state"], "remaining": s["remaining"], "seq": list(s["seq"])}
            for s in situations
        ],
        "min_states": min_states,
        "min_bits": bits,
    }


def clock_accounting_audit() -> dict[str, Any]:
    """Independent checks of delay-chain costs, clock conventions and bit ceilings."""
    # Fixed 3-state transient chain: outputs 0,0,1,1,... from state 0.
    delta_chain = (1, 2, 2)
    lam_chain = (0, 0, 1)
    chain_profiles = [
        _residual_profile(delta_chain, lam_chain, (0,), T) for T in range(1, 5)
    ]
    one_state = {
        "state_count": 1,
        "possible_traces_len2": [[0, 0], [1, 1]],
        "valid_T2": True,
        "valid_T3": False,
    }
    # Initial-mode witness: states 0 and 1 identical at step 0, divergent at step 1.
    delta_mode = (0, 2, 2)
    lam_mode = (0, 0, 1)
    mode_profiles = [
        _residual_profile(delta_mode, lam_mode, (0, 1), T) for T in (1, 2)
    ]

    # Acyclic vs cyclic vs holding-last phase source trace languages up to T.
    clock_rows: list[dict[str, Any]] = []
    for T in range(1, 9):
        acyclic_enabled = [frozenset({k}) if k < T else frozenset() for k in range(T + 1)]
        cyclic_enabled = [frozenset({k}) for k in range(T)]
        holding_enabled = [frozenset({k}) if k < T - 1 else frozenset({T - 1}) for k in range(T)]

        # Explicit transition definitions for the three source styles.
        def lang(kind: str, limit: int) -> set[tuple[int, ...]]:
            out = {()}
            state = 0
            tr: tuple[int, ...] = ()
            for step in range(limit):
                if kind == "acyclic":
                    if state >= T:
                        break
                    ev = state
                    state = state + 1
                elif kind == "cyclic":
                    ev = state
                    state = (state + 1) % T
                else:
                    ev = state
                    state = min(state + 1, T - 1)
                tr = tr + (ev,)
                out.add(tr)
            return out

        acyclic_traces = lang("acyclic", T)
        cyclic_traces = lang("cyclic", T)
        holding_traces = lang("holding", T)
        expected = {tuple(range(k)) for k in range(T + 1)}
        clock_rows.append(
            {
                "T": T,
                "acyclic_states": T + 1,
                "acyclic_bits": core.ceil_log2(T + 1),
                "acyclic_entries": T,
                "distinct_acyclic_enabled_sets": len(set(acyclic_enabled)),
                "acyclic_endpoint_quiescent": len(acyclic_enabled[-1]) == 0,
                "cyclic_states": T,
                "cyclic_bits": core.ceil_log2(T),
                "holding_states": T,
                "acyclic_trace_language_exact": acyclic_traces == expected,
                "cyclic_language_up_to_T_exact": cyclic_traces == expected,
                "holding_language_up_to_T_exact": holding_traces == expected,
                "bit_discrepancy": core.ceil_log2(T + 1) != core.ceil_log2(T),
            }
        )

    # Separate modular vs joint bit accounting over q,T<=12.
    discrepancy_pairs = []
    max_overhead = 0
    for q in range(1, 13):
        for T in range(1, 13):
            joint = core.ceil_log2(q * T)
            separate = core.ceil_log2(q) + core.ceil_log2(T)
            max_overhead = max(max_overhead, separate - joint)
            if separate > joint:
                discrepancy_pairs.append(
                    {
                        "q": q,
                        "T": T,
                        "joint_bits": joint,
                        "separate_bits": separate,
                        "overhead": separate - joint,
                    }
                )
    first_discrepancy = min(discrepancy_pairs, key=lambda r: (r["q"] + r["T"], r["q"], r["T"]))

    # Product phase split arithmetic for T<=8.
    split_rows = []
    for T in range(1, 9):
        splits = [(r, e) for r in range(1, T + 1) for e in range(1, T + 1)]
        under = [p for p in splits if p[0] * p[1] < T]
        meeting = [p for p in splits if p[0] * p[1] >= T]
        min_product = min(r * e for r, e in meeting)
        exact = [p for p in splits if p[0] * p[1] == T]
        min_sep_bits = min(core.ceil_log2(r) + core.ceil_log2(e) for r, e in meeting)
        split_rows.append(
            {
                "T": T,
                "splits_total": len(splits),
                "splits_product_below_T": len(under),
                "min_product_ge_T": min_product,
                "splits_product_exactly_T": len(exact),
                "min_separate_bits_ge_T": min_sep_bits,
                "one_sided_bits": core.ceil_log2(T),
            }
        )

    # Layered/free/stationary/explicit-clock cost vectors for the T-step chain.
    cost_rows = []
    for T in range(1, 9):
        cost_rows.append(
            {
                "T": T,
                "free_clock_q_t": [1] * T,
                "free_clock_bits": 0,
                "free_clock_entries": T,
                "stationary_states": T,
                "stationary_bits": core.ceil_log2(T),
                "stationary_entries": T,
                "acyclic_clock_states": T + 1,
                "acyclic_clock_bits": core.ceil_log2(T + 1),
                "acyclic_clock_entries": T,
                "joint_product_states": T + 1,
                "joint_product_bits": core.ceil_log2(T + 1),
            }
        )

    return {
        "delay_chain_profiles": chain_profiles,
        "one_state_replacement": one_state,
        "initial_mode_profiles": mode_profiles,
        "clock_source_rows": clock_rows,
        "bit_ceiling": {
            "discrepancy_pairs_count": len(discrepancy_pairs),
            "max_overhead": max_overhead,
            "first_discrepancy": first_discrepancy,
        },
        "product_split_rows": split_rows,
        "cost_vector_rows": cost_rows,
    }


# ---------------------------------------------------------------------------
# Feedback well-definedness and partial-observation non-congruence witnesses
# ---------------------------------------------------------------------------


def _bool_feedback_1state() -> dict[str, Any]:
    funcs = list(product((0, 1), repeat=2))  # tuple indexed by input
    names = {(0, 0): "const0", (0, 1): "id", (1, 0): "not", (1, 1): "const1"}
    hist: dict[int, int] = {}
    examples: dict[int, list[dict[str, Any]]] = {}
    for f in funcs:
        for g in funcs:
            sols = [
                (o1, o2)
                for o1 in (0, 1)
                for o2 in (0, 1)
                if o1 == f[o2] and o2 == g[o1]
            ]
            hist[len(sols)] = hist.get(len(sols), 0) + 1
            examples.setdefault(len(sols), []).append(
                {
                    "f": names[f],
                    "g": names[g],
                    "solutions": [list(s) for s in sols],
                }
            )
    return {
        "histogram": {str(k): hist[k] for k in sorted(hist)},
        "examples": {str(k): examples[k] for k in sorted(examples)},
    }


def _mealy_machines(n_states: int) -> list[dict[str, Any]]:
    """All deterministic total 1-input 1-output Mealy machines over {0,1}."""
    out = []
    for vals in product(product(range(n_states), (0, 1)), repeat=2 * n_states):
        delta = tuple(tuple(vals[s * 2 + a][0] for a in (0, 1)) for s in range(n_states))
        lam = tuple(tuple(vals[s * 2 + a][1] for a in (0, 1)) for s in range(n_states))
        out.append({"n": n_states, "delta": delta, "lam": lam})
    return out


def _feedback_2state() -> dict[str, Any]:
    machines = _mealy_machines(2)

    def sols(m1: dict[str, Any], m2: dict[str, Any], s1: int, s2: int) -> list[tuple[int, int]]:
        out = []
        for a in (0, 1):
            for b in (0, 1):
                if a == m1["lam"][s1][b] and b == m2["lam"][s2][a]:
                    out.append((a, b))
        return out

    pairs = 0
    well_all = 0
    some_zero = 0
    some_two = 0
    max_fp = 0
    init_well = 0
    init_zero = 0
    init_two = 0
    zero_example = None
    for m1 in machines:
        for m2 in machines:
            pairs += 1
            all_well = True
            z = t = False
            for s1 in (0, 1):
                for s2 in (0, 1):
                    n = len(sols(m1, m2, s1, s2))
                    max_fp = max(max_fp, n)
                    if n == 0:
                        z = True
                        all_well = False
                    if n == 2:
                        t = True
                        all_well = False
            if all_well:
                well_all += 1
            if z:
                some_zero += 1
            if t:
                some_two += 1
            # reachable from declared initial pair (0,0)
            cur = (0, 0)
            seen = set()
            ok = True
            z0 = t0 = False
            while cur not in seen:
                seen.add(cur)
                ss = sols(m1, m2, cur[0], cur[1])
                if len(ss) == 0:
                    ok = False
                    z0 = True
                    break
                if len(ss) == 2:
                    ok = False
                    t0 = True
                    break
                a, b = ss[0]
                cur = (m1["delta"][cur[0]][b], m2["delta"][cur[1]][a])
            if ok:
                init_well += 1
            if z0:
                init_zero += 1
            if t0:
                init_two += 1
            if z and zero_example is None:
                zero_example = {
                    "m1_delta": [list(r) for r in m1["delta"]],
                    "m1_lam": [list(r) for r in m1["lam"]],
                    "m2_delta": [list(r) for r in m2["delta"]],
                    "m2_lam": [list(r) for r in m2["lam"]],
                }
    return {
        "machine_count": len(machines),
        "pair_count": pairs,
        "well_defined_all_state_pairs": well_all,
        "some_state_pair_zero_solutions": some_zero,
        "some_state_pair_two_solutions": some_two,
        "max_output_fixed_points": max_fp,
        "well_defined_from_initial_reachable": init_well,
        "initial_reachable_zero_solutions": init_zero,
        "initial_reachable_two_solutions": init_two,
        "zero_example": zero_example,
    }


def feedback_ambiguity_audit() -> dict[str, Any]:
    """Exact feedback equations, handshake deadlock and non-congruence witnesses."""
    one_state = _bool_feedback_1state()
    two_state = _feedback_2state()

    # Handshake equations on Boolean signals: L: g = r, F: r = g.
    handshake_solutions = [
        (g, r) for g in (0, 1) for r in (0, 1) if g == r and r == g
    ]
    # Asynchronous two-process product with projections over shared events.
    # L enables only 'ready' initially; F enables only 'go' initially.
    enabled_L = frozenset({"ready"})
    enabled_F = frozenset({"go"})
    async_enabled = enabled_L & enabled_F
    handshake = {
        "instantaneous_fixed_points": [list(s) for s in handshake_solutions],
        "instantaneous_fixed_point_count": len(handshake_solutions),
        "requires_liveness_to_select_nontrivial_fixed_point": True,
        "asynchronous_enabled_from_silence": sorted(async_enabled),
        "asynchronous_deadlock": len(async_enabled) == 0,
    }

    # Hidden-output feedback non-congruence witness (1 state each).
    # Region M1: visible v=0, hidden y=x.  Region M2: visible v=0, hidden y=0.
    # Context reads hidden y, feeds x=y, and emits visible z=y with unit delay.
    def run_hidden(which: str, horizon: int = 4) -> list[int]:
        x = 1
        zs = []
        for _ in range(horizon):
            y = x if which == "M1" else 0
            zs.append(y)
            x = y
        return zs

    hidden_traces = {"M1_z": run_hidden("M1"), "M2_z": run_hidden("M2")}
    open_visible_words = []
    for L in range(0, 4):
        for word in product((0, 1), repeat=L):
            open_visible_words.append({"input_word": list(word), "visible_trace": [0] * L})
    hidden_witness = {
        "M1": {"state_count": 1, "visible_output": 0, "hidden_output": "input x"},
        "M2": {"state_count": 1, "visible_output": 0, "hidden_output": 0},
        "open_loop_visible_identical": True,
        "closed_loop_visible_traces": hidden_traces,
        "closed_loop_traces_differ": hidden_traces["M1_z"] != hidden_traces["M2_z"],
    }

    # Input-restriction feedback witness: identical on allowed open-loop input a,
    # different on disallowed input b which feedback can supply.
    def run_input_restricted(which: str, horizon: int = 4) -> list[int]:
        inputs = ["a"] + ["b"] * (horizon - 1)
        outs = []
        for a in inputs:
            if a == "a":
                outs.append(0)
            else:
                outs.append(0 if which == "M1" else 1)
        return outs

    input_restriction = {
        "open_loop_allowed_inputs": ["a"],
        "open_loop_outputs_on_a": {"M1": [0], "M2": [0]},
        "on_disallowed_input_b": {"M1": 0, "M2": 1},
        "feedback_external_traces": {
            "M1": run_input_restricted("M1"),
            "M2": run_input_restricted("M2"),
        },
        "traces_differ": run_input_restricted("M1") != run_input_restricted("M2"),
    }

    # Free-DC refinement feedback witness (1-state region and replacement).
    # Region R: inputs a,b; raw outputs 0,1,2 with mu(2)=DC/unobserved.
    # Spec: a -> DC, b -> 0.  Replacement R': a -> raw1 (obs 1), b -> raw0 (obs0).
    def run_dc(which: str, horizon: int = 4) -> list[int | None]:
        # context: start input a; next input = a if last observed label == 1 else b
        x = "a"
        trace: list[int | None] = []
        for _ in range(horizon):
            if which == "R":
                raw = 2 if x == "a" else 0
            else:
                raw = 1 if x == "a" else 0
            obs = None if raw == 2 else raw
            trace.append(obs)
            x = "a" if obs == 1 else "b"
        return trace

    dc_traces = {"R": run_dc("R"), "R_prime": run_dc("R_prime")}
    # Open-loop compatibility of R' with spec S for all words length<=3.
    compat_ok = True
    for L in range(0, 4):
        for word in product(("a", "b"), repeat=L):
            for a in word:
                spec_out = "DC" if a == "a" else 0
                repl_obs = None if (a == "a") else 0  # R' on a emits raw1 -> obs1; but spec DC unconstrained
                if spec_out != "DC" and repl_obs != spec_out:
                    compat_ok = False
    dc_witness = {
        "spec": {"a": "DC", "b": 0},
        "region_R_raw": {"a": 2, "b": 0},
        "replacement_R_prime_raw": {"a": 1, "b": 0},
        "observation_map": {"0": 0, "1": 1, "2": "DC/unobserved"},
        "open_loop_replacement_compatible": compat_ok,
        "closed_loop_observed_traces": {
            "R": ["None" if v is None else v for v in dc_traces["R"]],
            "R_prime": ["None" if v is None else v for v in dc_traces["R_prime"]],
        },
        "closed_loop_traces_differ": dc_traces["R"] != dc_traces["R_prime"],
    }

    return {
        "one_state_boolean_feedback": one_state,
        "two_state_boolean_feedback": two_state,
        "handshake": handshake,
        "hidden_output_feedback": hidden_witness,
        "open_loop_visible_words": open_visible_words,
        "input_restriction_feedback": input_restriction,
        "free_dc_refinement_feedback": dc_witness,
    }


# ---------------------------------------------------------------------------
# Round-4 replacement classes and cost-vector witnesses
# ---------------------------------------------------------------------------


def _compatibility_fixpoint(
    states: Sequence[int],
    delta: dict[tuple[int, str], int],
    output: dict[tuple[int, str], Any],
    inputs: Sequence[str],
) -> dict[tuple[int, int], bool]:
    rel = {(i, j): True for i in states for j in states}
    changed = True
    while changed:
        changed = False
        for i, j in list(rel):
            if not rel[(i, j)]:
                continue
            ok = True
            for a in inputs:
                oi, oj = output[(i, a)], output[(j, a)]
                if oi != "DC" and oj != "DC" and oi != oj:
                    ok = False
                    break
                ti, tj = delta[(i, a)], delta[(j, a)]
                if ti != "DC" and tj != "DC" and not rel.get((ti, tj), True):
                    ok = False
                    break
            if not ok:
                rel[(i, j)] = False
                changed = True
    return rel


def replacement_classes_audit() -> dict[str, Any]:
    """Independent S3 re-derivation, feedback failure, quiescence and cost vectors."""
    states = (0, 1, 2)
    inputs = ("a",)
    delta = {(0, "a"): 0, (1, "a"): 2, (2, "a"): 1}
    output = {(0, "a"): "DC", (1, "a"): 0, (2, "a"): 1}
    rel = _compatibility_fixpoint(states, delta, output, inputs)
    compat_pairs = sorted([(i, j) for (i, j), v in rel.items() if v and i <= j])
    incompatible_pairs = sorted([(i, j) for (i, j), v in rel.items() if not v and i < j])

    # Enumerate closed covers (blocks are pairwise-compatible subsets).
    all_blocks = []
    for r in range(1, 4):
        for block in combinations(states, r):
            if all(rel[(i, j)] for i in block for j in block):
                all_blocks.append(block)

    covers: list[tuple[tuple[int, ...], ...]] = []
    for k in range(1, 4):
        for combo in combinations(all_blocks, k):
            union = set()
            for b in combo:
                union.update(b)
            if union != set(states):
                continue
            closed = True
            for block in combo:
                for a in inputs:
                    targets = {delta[(s, a)] for s in block}
                    if not any(targets <= set(b2) for b2 in combo):
                        closed = False
                        break
                if not closed:
                    break
            if closed:
                covers.append(tuple(sorted(combo)))
    min_cover_size = min(len(c) for c in covers)
    min_covers = [c for c in covers if len(c) == min_cover_size]

    # Partitions of the 3 states and congruence check.
    partitions = [
        ((0, 1, 2),),
        ((0, 1), (2,)),
        ((0, 2), (1,)),
        ((0,), (1, 2)),
        ((0,), (1,), (2,)),
    ]
    partition_results = []
    for part in partitions:
        cliques_ok = all(all(rel[(i, j)] for i in block for j in block) for block in part)
        congruence_ok = True
        for block in part:
            for a in inputs:
                targets = {delta[(s, a)] for s in block}
                if not any(targets <= set(b) for b in part):
                    congruence_ok = False
        partition_results.append(
            {
                "partition": [list(b) for b in part],
                "blocks_pairwise_compatible": cliques_ok,
                "congruence": cliques_ok and congruence_ok,
            }
        )
    min_partition_size = min(
        len(p["partition"]) for p in partition_results if p["congruence"]
    )

    # Validate the explicit 2-state cover replacement against the spec.
    def simulate_T(which: str, word: Sequence[str]) -> list[Any]:
        if which == "spec":
            s = 0
            outs = []
            for a in word:
                outs.append(output[(s, a)])
                s = delta[(s, a)]
            return outs
        # replacement T: A=0 -> B=1 output 0; B=1 -> A=0 output 1
        s = 0
        outs2 = []
        for _ in word:
            outs2.append(0 if s == 0 else 1)
            s = 1 - s
        return outs2

    replacement_checks = 0
    replacement_failures = []
    # initial spec states 0 and 1 both map to T state 0
    for initial_state in (0, 1):
        for L in range(0, 5):
            for word in product(inputs, repeat=L):
                spec_outs = []
                s = initial_state
                for a in word:
                    spec_outs.append(output[(s, a)])
                    s = delta[(s, a)]
                t_outs = simulate_T("T", word)
                replacement_checks += 1
                for so, to in zip(spec_outs, t_outs):
                    if so != "DC" and so != to:
                        replacement_failures.append(
                            {"initial": initial_state, "word": list(word), "spec": spec_outs, "T": t_outs}
                        )
                        break

    # Full-interface quotient of R3: raw outputs 2,0,1 are distinct on the only input.
    raw_outputs = {0: 2, 1: 0, 2: 1}
    raw_partitions = []
    for part in partitions:
        raw_respecting = all(len({raw_outputs[s] for s in block}) == 1 for block in part)
        congruence_ok = True
        for block in part:
            for a in inputs:
                targets = {delta[(s, a)] for s in block}
                if not any(targets <= set(b) for b in part):
                    congruence_ok = False
        raw_partitions.append(
            {"partition": [list(b) for b in part], "raw_respecting": raw_respecting, "congruence": raw_respecting and congruence_ok}
        )
    min_raw_quotient = min(len(p["partition"]) for p in raw_partitions if p["congruence"])

    # 2-input extension S3b: open-loop cover and observed feedback traces differ.
    delta_b = lambda s, a: delta[(s, "a")]  # noqa: E731
    output_b = lambda s, a: ("DC", 0, 1)[s]  # noqa: E731
    rel_b = _compatibility_fixpoint(states, {(s, a): delta_b(s, a) for s in states for a in ("a", "b")}, {(s, a): output_b(s, a) for s in states for a in ("a", "b")}, ("a", "b"))
    cover_b = min_covers  # same cover structure for both inputs
    b_blocks = [tuple(b) for b in cover_b[0]]
    b_closed = all(
        any({delta_b(s, a) for s in block} <= set(b2) for b2 in b_blocks)
        for block in b_blocks
        for a in ("a", "b")
    )
    # Observed traces from initial state 0 (R3b) vs T state A.
    r3b_trace = ["DC"] * 4

    def t_trace(horizon: int = 4) -> list[Any]:
        out = []
        s = 0
        for _ in range(horizon):
            out.append(0 if s == 0 else 1)
            s = 1 - s
        return out

    s3b_feedback = {
        "cover_blocks": [list(b) for b in b_blocks],
        "cover_closed_on_both_inputs": b_closed,
        "compatibility_relation_as_S3": [list(p) for p in sorted([(i, j) for (i, j), v in rel_b.items() if v and i <= j])],
        "from_initial_state_0": {
            "R3b_observed_trace": r3b_trace,
            "T_observed_trace": t_trace(),
            "differ": r3b_trace != t_trace(),
        },
    }

    # Quiescence/silent cost-vector witness: same observed empty traces, 0 vs 2 entries.
    quiescence = {
        "partial_quiescent": {
            "states": 1,
            "bits": 0,
            "entries": 0,
            "used_events": 0,
            "input_alphabet_size": 2,
            "enabled_events": [],
        },
        "total_silent": {
            "states": 1,
            "bits": 0,
            "entries": 2,
            "used_events": 2,
            "input_alphabet_size": 2,
            "enabled_events": ["a", "b"],
            "visible_output_projection": "silent symbol hidden",
        },
        "observed_trace_language_equal_at_all_finite_horizons": True,
        "cost_vector_differs": True,
    }

    # Fixed 3-state chain cost vectors across representations.
    chain_cost = []
    for T in (1, 2, 3, 4, 5, 8):
        chain_cost.append(
            {
                "T": T,
                "layered_free_clock": {"max_q": 1, "bits": 0, "entries": T},
                "stationary_time_invariant": {"states": T, "bits": core.ceil_log2(T), "entries": T},
                "explicit_acyclic_clock": {
                    "region_states": T,
                    "region_bits": core.ceil_log2(T),
                    "clock_states": T + 1,
                    "clock_bits": core.ceil_log2(T + 1),
                    "clock_entries": T,
                },
            }
        )

    return {
        "s3": {
            "compatible_pairs": [list(p) for p in compat_pairs],
            "incompatible_pairs": [list(p) for p in incompatible_pairs],
            "min_closed_cover_size": min_cover_size,
            "min_closed_covers": [[list(b) for b in cover] for cover in min_covers],
            "min_partition_quotient_size": min_partition_size,
            "partition_results": partition_results,
            "min_full_interface_quotient_size": min_raw_quotient,
            "replacement": {
                "states": 2,
                "initial_map": {"0": "A", "1": "A"},
                "checks": replacement_checks,
                "failures": replacement_failures[:5],
                "valid": len(replacement_failures) == 0,
                "reachable_states": 2,
                "persistent_bits": 1,
            },
        },
        "s3b_feedback": s3b_feedback,
        "quiescence_cost_witness": quiescence,
        "chain_cost_vectors": chain_cost,
    }


# ---------------------------------------------------------------------------
# Partial-observation quotient enumeration and causal feedback congruence
# ---------------------------------------------------------------------------


def _enumerate_total_mealy(max_states: int = 2) -> list[dict[str, Any]]:
    out = []
    for n in range(1, max_states + 1):
        for vals in product(product(range(n), (0, 1)), repeat=2 * n):
            delta = tuple(tuple(vals[s * 2 + a][0] for a in (0, 1)) for s in range(n))
            lam = tuple(tuple(vals[s * 2 + a][1] for a in (0, 1)) for s in range(n))
            out.append({"n": n, "delta": delta, "lam": lam})
    return out


def _obs_signature(machine: dict[str, Any], mu: tuple[int, int], horizon: int = 4) -> tuple[Any, ...]:
    n = machine["n"]
    delta, lam = machine["delta"], machine["lam"]
    sig = []
    # canonical BFS over all input words up to horizon by breadth-first expansion
    stack: list[tuple[int, tuple[int, ...], tuple[int, ...]]] = [(0, (), ())]
    while stack:
        state, word, outs = stack.pop()
        if len(word) == horizon:
            sig.append((word, outs))
            continue
        for a in (0, 1):
            stack.append(
                (
                    delta[state][a],
                    word + (a,),
                    outs + (mu[lam[state][a]],),
                )
            )
    sig.sort()
    return tuple(sig)


def _enumerate_contexts(obs_alphabet: Sequence[int], max_states: int = 2) -> list[dict[str, Any]]:
    """Causal transducers reading one observed symbol and emitting next input in {0,1}."""
    out = []
    k = len(obs_alphabet)
    for n in range(1, max_states + 1):
        for vals in product(product(range(n), (0, 1)), repeat=n * k):
            delta = tuple(tuple(vals[s * k + j][0] for j in range(k)) for s in range(n))
            lam = tuple(tuple(vals[s * k + j][1] for j in range(k)) for s in range(n))
            out.append({"n": n, "delta": delta, "lam": lam})
    return out


def _closed_loop_obs_trace(
    machine: dict[str, Any],
    ctx: dict[str, Any],
    mu: tuple[int, int],
    obs_alphabet: Sequence[int],
    horizon: int,
    initial_input: int = 0,
) -> tuple[int, ...]:
    ms = 0
    cs = 0
    x = initial_input
    out = []
    for _ in range(horizon):
        raw = machine["lam"][ms][x]
        obs = mu[raw]
        out.append(obs)
        j = list(obs_alphabet).index(obs)
        next_x = ctx["lam"][cs][j]
        cs = ctx["delta"][cs][j]
        ms = machine["delta"][ms][x]
        x = next_x
    return tuple(out)


def partial_observation_quotients_audit() -> dict[str, Any]:
    """Bounded quotient enumeration and causal-feedback congruence certificate."""
    machines = _enumerate_total_mealy(2)
    obs_maps = [("identity", (0, 1)), ("constant0", (0, 0))]
    summary_rows = []
    total_congruence_runs = 0
    total_mismatches: list[dict[str, Any]] = []
    for name, mu in obs_maps:
        groups: dict[tuple[Any, ...], list[dict[str, Any]]] = {}
        for m in machines:
            groups.setdefault(_obs_signature(m, mu, 4), []).append(m)
        obs_alphabet = sorted(set(mu))
        contexts = _enumerate_contexts(obs_alphabet, 2)
        class_sizes = sorted((len(v) for v in groups.values()), reverse=True)
        reduce_2to1 = 0
        group_details = []
        for sig, members in groups.items():
            min_n = min(m["n"] for m in members)
            two_state_members = sum(1 for m in members if m["n"] == 2)
            if min_n == 1:
                reduce_2to1 += two_state_members
            canonical = members[0]
            # canonical vs every member across all contexts; all pairs if small class
            pairs_to_check = [(canonical, m) for m in members[1:]]
            if len(members) <= 8:
                for i in range(1, len(members)):
                    for j in range(i + 1, len(members)):
                        pairs_to_check.append((members[i], members[j]))
            for m1, m2 in pairs_to_check:
                for ctx in contexts:
                    t1 = _closed_loop_obs_trace(m1, ctx, mu, obs_alphabet, 4)
                    t2 = _closed_loop_obs_trace(m2, ctx, mu, obs_alphabet, 4)
                    total_congruence_runs += 1
                    if t1 != t2:
                        total_mismatches.append(
                            {"obs_map": name, "trace1": list(t1), "trace2": list(t2)}
                        )
            group_details.append(
                {
                    "class_size": len(members),
                    "min_states": min_n,
                    "two_state_members": two_state_members,
                }
            )
        summary_rows.append(
            {
                "obs_map": name,
                "mu": list(mu),
                "observed_alphabet": obs_alphabet,
                "machines": len(machines),
                "equivalence_classes": len(groups),
                "class_size_histogram": {
                    str(s): class_sizes.count(s) for s in sorted(set(class_sizes))
                },
                "two_state_machines_reducing_to_one_state_behavior": reduce_2to1,
                "context_count": len(contexts),
                "group_details_largest": sorted(group_details, key=lambda g: -g["class_size"])[:8],
            }
        )
    return {
        "machine_count": len(machines),
        "observation_summaries": summary_rows,
        "causal_feedback_congruence": {
            "runs": total_congruence_runs,
            "mismatch_count": len(total_mismatches),
            "mismatches": total_mismatches[:5],
            "semantics": "exact observed-trace equivalence over feedback-visible outputs; unit-delay causal context",
        },
    }
