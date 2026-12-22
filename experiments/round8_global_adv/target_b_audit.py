"""Track B red-team: unconditional Rule-110 hardness claims and ring lifts."""

from __future__ import annotations

from typing import Any

from . import core

ETHER = (0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 1)


def _reflect_row(row: tuple[int, ...]) -> tuple[int, ...]:
    n = len(row)
    return tuple(row[(n - i) % n] for i in range(n))


def _complement_row(row: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(1 - b for b in row)


def rule110_basics_audit() -> dict[str, Any]:
    """Exact local, orbit, conjugacy and ether facts for Rule 110."""
    anf = core.anf_coefficients(110)

    def permutive(which: str) -> bool:
        # A rule is left/right/center permutive iff changing that input flips output for every fixing.
        if which == "left":
            pairs = [((0, c, h), (1, c, h)) for c in (0, 1) for h in (0, 1)]
        elif which == "center":
            pairs = [((l, 0, h), (l, 1, h)) for l in (0, 1) for h in (0, 1)]
        else:
            pairs = [((l, c, 0), (l, c, 1)) for l in (0, 1) for c in (0, 1)]
        return all(core.rule_bit(110, *a) != core.rule_bit(110, *b) for a, b in pairs)

    triples = [(l, c, h) for l in (0, 1) for c in (0, 1) for h in (0, 1)]
    monotone = all(
        core.rule_bit(110, *a) <= core.rule_bit(110, *b)
        for a in triples
        for b in triples
        if all(x <= y for x, y in zip(a, b))
    )

    # Symmetry conjugacy checks on small rings.
    group = [
        ("id", ()),
        ("reflect", ("R",)),
        ("complement", ("C",)),
        ("reflect_complement", ("R", "C")),
    ]
    conjugacy_checks = 0
    conjugacy_mismatches: list[dict[str, Any]] = []
    group_rules: dict[str, int] = {}
    for name, ops in group:
        r = 110
        for op in ops:
            r = core.reflect_rule(r) if op == "R" else core.complement_rule(r)
        group_rules[name] = r
        for n in range(2, 6):
            for bits in range(1 << n):
                row = tuple((bits >> i) & 1 for i in range(n))
                xrow = row
                for op in ops:
                    xrow = _reflect_row(xrow) if op == "R" else _complement_row(xrow)
                for T in range(0, 4):
                    lhs = core.evolve_ring(xrow, r, T)
                    rhs_row = core.evolve_ring(row, 110, T)
                    for op in ops:
                        rhs_row = _reflect_row(rhs_row) if op == "R" else _complement_row(rhs_row)
                    conjugacy_checks += 1
                    if lhs != rhs_row:
                        conjugacy_mismatches.append(
                            {"group": name, "N": n, "T": T, "row": list(row)}
                        )

    orbit110 = core.rule_orbit(110)
    orbit30 = core.rule_orbit(30)

    # Ether cycle statistics.
    pre110, per110 = core.ring_cycle_stats(ETHER, 110)
    pre30, per30 = core.ring_cycle_stats(ETHER, 30)
    one_step_110 = core.evolve_ring(ETHER, 110, 1)
    rotation_shift = next(
        k for k in range(len(ETHER)) if one_step_110 == ETHER[k:] + ETHER[:k]
    )

    return {
        "truth_table": list(core.truth_table(110)),
        "anf": list(anf),
        "degree": core.algebraic_degree(110),
        "linear": core.is_linear_rule(110),
        "affine": core.is_affine_rule(110),
        "left_permutive": permutive("left"),
        "center_permutive": permutive("center"),
        "right_permutive": permutive("right"),
        "monotone": monotone,
        "zero_preserving": core.rule_bit(110, 0, 0, 0) == 0,
        "one_preserving": core.rule_bit(110, 1, 1, 1) == 1,
        "orbit_110": orbit110,
        "orbit_30": orbit30,
        "orbits_disjoint": set(orbit110).isdisjoint(orbit30),
        "group_rules": group_rules,
        "conjugacy": {
            "checks": conjugacy_checks,
            "mismatch_count": len(conjugacy_mismatches),
            "mismatches": conjugacy_mismatches[:10],
        },
        "ether": {
            "block": list(ETHER),
            "length": len(ETHER),
            "rule110_preperiod": pre110,
            "rule110_period": per110,
            "rule110_shift_one_step": rotation_shift,
            "rule30_preperiod": pre30,
            "rule30_period": per30,
            "state_space_bound": 1 << len(ETHER),
            "both_within_bound": pre110 + per110 <= (1 << len(ETHER))
            and pre30 + per30 <= (1 << len(ETHER)),
        },
    }


def periodic_collapse_audit() -> dict[str, Any]:
    """Pure periodic rows collapse to p-ring dynamics for all translation-invariant rules."""
    rules = (110, 30)
    checks = 0
    mismatches: list[dict[str, Any]] = []
    for rule in rules:
        for p in range(1, 5):
            for bits in range(1 << p):
                block = tuple((bits >> i) & 1 for i in range(p))
                for m in range(1, 5):
                    wide = core.repeat_row(block, m)
                    for T in range(0, 9):
                        want = core.evolve_ring(wide, rule, T)
                        fast = core.repeat_row(core.evolve_ring(block, rule, T), m)
                        checks += 1
                        if want != fast:
                            mismatches.append(
                                {"rule": rule, "p": p, "block": list(block), "m": m, "T": T}
                            )

    cycle_rows: list[dict[str, Any]] = []
    for p in range(1, 7):
        max_pre = max_per = max_total = 0
        for bits in range(1 << p):
            block = tuple((bits >> i) & 1 for i in range(p))
            pre, per = core.ring_cycle_stats(block, 110)
            max_pre = max(max_pre, pre)
            max_per = max(max_per, per)
            max_total = max(max_total, pre + per)
        cycle_rows.append(
            {
                "p": p,
                "patterns": 1 << p,
                "max_preperiod": max_pre,
                "max_period": max_per,
                "max_preperiod_plus_period": max_total,
                "state_space_bound": 1 << p,
                "within_bound": max_total <= (1 << p),
            }
        )

    # Huge binary T for the 14-cell ether, exact via cycle reduction.
    T_huge = (1 << 40) + 12345
    pre, per = core.ring_cycle_stats(ETHER, 110)
    cycle_pred = core.cycle_reduce(ETHER, 110, T_huge, 0)
    direct_steps = pre + (T_huge - pre) % per if T_huge >= pre else T_huge
    direct = core.evolve_ring(ETHER, 110, direct_steps)[0]

    # Pure periodic-block SLP compression witness (M5).
    block2 = (1, 0)
    slp2 = core.SLP.periodic_block_repeat(block2, 10)
    pre2, per2 = core.ring_cycle_stats(block2, 110)
    T_big = 1 << 20
    slp2_pred = core.cycle_reduce(block2, 110, T_big, 1)
    slp2_direct = core.evolve_ring(block2, 110, pre2 + (T_big - pre2) % per2 if T_big >= pre2 else T_big)[1]
    slp2_witness = {
        "block": list(block2),
        "doublings": 10,
        "g": slp2.nodes,
        "N": slp2.length,
        "program_bits": slp2.program_bits(),
        "preperiod": pre2,
        "period": per2,
        "T_example": str(T_big),
        "T_binary_bits": T_big.bit_length(),
        "predicted_index1_bit": slp2_pred,
        "direct_bit": slp2_direct,
        "matches": slp2_pred == slp2_direct,
    }

    # H1-style periodic block + explicit seed SLP size check.
    block3 = (0, 1, 0)
    seed = (1, 1, 0, 1)
    rep = core.SLP.periodic_block_repeat(block3, 10)
    rules_list = list(rep.rules)
    root = rep.root
    seed_root = None
    for i, b in enumerate(seed):
        rules_list.append(core.SLPRule("bit", bit=b))
        node = len(rules_list) - 1
        if seed_root is None:
            seed_root = node
        else:
            rules_list.append(core.SLPRule("cat", left=seed_root, right=node))
            seed_root = len(rules_list) - 1
    rules_list.append(core.SLPRule("cat", left=root, right=seed_root))
    root = len(rules_list) - 1
    mixed = core.SLP(rules_list, root=root)
    mixed_expected = core.repeat_row(block3, 1 << 10) + seed
    mixed_audit = {
        "block": list(block3),
        "seed": list(seed),
        "g": mixed.nodes,
        "N": mixed.length,
        "program_bits": mixed.program_bits(),
        "matches_expected_expansion": mixed.expand() == mixed_expected,
        "first_access": list(mixed.access(0)),
        "last_access": list(mixed.access(mixed.length - 1)),
    }

    return {
        "periodic_collapse": {
            "rules": list(rules),
            "checks": checks,
            "mismatch_count": len(mismatches),
            "mismatches": mismatches[:10],
        },
        "rule110_small_period_cycles": cycle_rows,
        "ether_huge_T": {
            "preperiod": pre,
            "period": per,
            "T": str(T_huge),
            "T_binary_bits": T_huge.bit_length(),
            "cycle_reduced_bit": cycle_pred,
            "direct_reduced_steps_bit": direct,
            "matches": cycle_pred == direct,
        },
        "periodic_slp_witness": slp2_witness,
        "block_seed_slp_witness": mixed_audit,
    }


def boundary_wrap_audit() -> dict[str, Any]:
    """Ring wrap-around versus zero-background line/open boundary for Rule 110."""
    minimal_ring = core.evolve_ring((1,), 110, 1)
    minimal_open = core.evolve_open((1,), 110, 1)
    minimal_line = core.evolve_line_zero((1,), 110, 1)

    diff_rows: list[dict[str, Any]] = []
    for n in range(1, 5):
        for T in range(1, 5):
            diff_ring_line = 0
            diff_ring_open = 0
            total = 1 << n
            first = None
            for bits in range(total):
                row = tuple((bits >> i) & 1 for i in range(n))
                r = core.evolve_ring(row, 110, T)
                l = core.evolve_line_zero(row, 110, T)
                o = core.evolve_open(row, 110, T)
                if r != l:
                    diff_ring_line += 1
                    if first is None:
                        first = {"row": list(row), "ring": list(r), "line": list(l)}
                if r != o:
                    diff_ring_open += 1
            diff_rows.append(
                {
                    "N": n,
                    "T": T,
                    "rows": total,
                    "ring_vs_line_differences": diff_ring_line,
                    "ring_vs_open_differences": diff_ring_open,
                    "first": first if n <= 2 and T == 1 else None,
                }
            )

    # Exact window lemma: if the light cone does not wrap, ring == zero-background line.
    window_checks = 0
    window_mismatches: list[dict[str, Any]] = []
    for n in range(3, 8):
        for T in range(0, 3):
            for i in range(T, n - T):
                for bits in range(1 << n):
                    row = tuple((bits >> i2) & 1 for i2 in range(n))
                    r = core.evolve_ring(row, 110, T)[i]
                    l = core.evolve_line_zero(row, 110, T)[i]
                    window_checks += 1
                    if r != l:
                        window_mismatches.append({"N": n, "T": T, "i": i, "row": list(row)})

    return {
        "minimal_wrap_counterexample": {
            "rule": 110,
            "N": 1,
            "T": 1,
            "row": [1],
            "ring": list(minimal_ring),
            "open_fixed_zero": list(minimal_open),
            "infinite_zero_background": list(minimal_line),
            "ring_differs": minimal_ring != minimal_open,
        },
        "ring_vs_boundary_counts": diff_rows,
        "window_lemma_no_wrap": {
            "checks": window_checks,
            "mismatch_count": len(window_mismatches),
            "mismatches": window_mismatches[:10],
        },
    }


def hardness_model_audit() -> dict[str, Any]:
    """Audit the M1-M6 upper bounds, H1 premises and internal documentation conflicts."""
    # Cone count formula vs exact backward layer expansion.
    cone_checks = 0
    cone_mismatches: list[dict[str, Any]] = []
    for n in range(1, 9):
        for T in range(0, 7):
            layers = [set([0])]
            for _ in range(T):
                nxt = set()
                for p in layers[-1]:
                    nxt.add((p - 1) % n)
                    nxt.add(p)
                    nxt.add((p + 1) % n)
                layers.append(nxt)
            I = len(layers[-1])
            E = sum(len(layers[j]) for j in range(T))
            formula_E = sum(min(n, 2 * j + 1) for j in range(T))
            formula_I = min(n, 2 * T + 1)
            cone_checks += 1
            if (I, E) != (formula_I, formula_E):
                cone_mismatches.append(
                    {"N": n, "T": T, "got_E": E, "want_E": formula_E, "got_I": I, "want_I": formula_I}
                )

    # T encoding table.
    encoding_rows = []
    for T in (1, 2, 4, 8, 16, 1 << 20):
        encoding_rows.append(
            {
                "T": str(T),
                "binary_bits": T.bit_length(),
                "unary_length": T,
                "binary_poly_in_T_bits": True,
            }
        )

    # Model arithmetic: max N from SLP size g, max T from binary bits b.
    model_rows = []
    for g in (1, 4, 8, 10):
        for b in (4, 8, 20):
            N = 1 << (g - 1)
            T = 1 << b
            model_rows.append(
                {
                    "g": g,
                    "b_T": b,
                    "max_N": str(N),
                    "max_T": str(T),
                    "direct_sim_ops": str(N * T),
                    "config_space_bits": str(N),
                }
            )

    # Uniformity/advice toy: layered horizon-2 can output (0,1), one-state cannot.
    one_state_traces = []
    for out in (0, 1):
        one_state_traces.append(
            {"output": out, "trace_words_len2": [out, out]}
        )
    layered_trace = (0, 1)
    one_state_matches_layered = any(
        m["trace_words_len2"] == list(layered_trace) for m in one_state_traces
    )
    uniformity_toy = {
        "singleton_input": True,
        "one_state_machines": 2,
        "one_state_possible_traces_len2": [m["trace_words_len2"] for m in one_state_traces],
        "layered_trace_len2": list(layered_trace),
        "one_state_matches_layered": one_state_matches_layered,
        "two_layer_one_state_min_stationary_states": 2,
        "two_layer_one_state_min_stationary_bits": 1,
    }

    # H1 scaling arithmetic: T_M = 2^{p(n)} steps, T_CA = T_M^c, explicit window 2*T_CA+1.
    h1_scaling = []
    for n in range(1, 6):
        p_n = n * n
        c = 4
        log2_T_M = p_n
        log2_T_CA = c * p_n
        T_CA_bits = log2_T_CA + 1
        window_bits = log2_T_CA + 2
        slp_nodes_bound = 3 * n + 2 + log2_T_CA
        h1_scaling.append(
            {
                "n": n,
                "log2_T_M": log2_T_M,
                "log2_T_CA": log2_T_CA,
                "T_CA_binary_bits": T_CA_bits,
                "window_length_binary_bits": window_bits,
                "slp_nodes_poly_bound": slp_nodes_bound,
                "poly_in_n": slp_nodes_bound <= 5 * n * n + 10,
            }
        )

    # Rule 110 T=2^20 ring outputs for reference.
    huge = {
        "T_binary_bits": 21,
        "T_numeric": str(1 << 20),
        "rule90_width4_coeffs": list(core.ring_poly(90, 4, 1 << 20)),
        "rule150_width4_coeffs": list(core.ring_poly(150, 4, 1 << 20)),
    }

    # Documentation/claim-ledger conflicts relevant to the frontier targets.
    documentation_conflicts = [
        {
            "topic": "M3 explicit-row binary-T Rule 110 hardness",
            "claim_documents": [
                "report_round7.md section 3.4: 'with binary T and explicit row, standard finite CA prediction is PSPACE-complete in the usual setup'",
                "GOAL_SPEC.md g2: 'Rule 110 has P-complete unary-T prediction and PSPACE-complete binary-T prediction in the ordinary explicit-row setting'",
                "COUNTEREXAMPLES.md: 'Explicit-row Rule 110 prediction is P-complete for unary T and PSPACE-complete for binary T (external literature; source audit needed)'",
            ],
            "contradicting_documents": [
                "experiments/round7_hardness/claims.tsv R7H-07: M3 is in PSPACE and P-hard; PSPACE-hardness open, requires H_space",
                "sources/round7_findings.md B4: no primary theorem classifying fixed-T CA prediction with binary T was found",
            ],
            "audit_status": "unsupported citation in synthesis documents; lane claim and source audit are consistent with each other",
        },
        {
            "topic": "H1/unconditional Rule 110 EXPTIME hardness",
            "claim_documents": [
                "ROUND8_BRIEF.md target B says 'make ... unconditional by verifying the H1/H110-ring lift' (target, not result)",
            ],
            "contradicting_documents": [
                "experiments/round7_hardness/claims.tsv R7H-09 labels H1 conjectural/unverified and R7H-08 conditional",
            ],
            "audit_status": "conditional only; no unconditional claim is currently substantiated",
        },
        {
            "topic": "Clock source exact state/bit cost",
            "claim_documents": [
                "report_round7.md sections 2.2/7 quotes T+1 states and ceil(log2(T+1)) bits for acyclic convention",
            ],
            "contradicting_documents": [
                "experiments/round7_adversarial/claims.tsv L9R7-C4: T+1 vs T convention split; discrepancy at T=1,2,4,8",
            ],
            "audit_status": "convention-dependent; unqualified exact value refuted",
        },
    ]

    return {
        "cone_formula": {"checks": cone_checks, "mismatches": cone_mismatches},
        "time_encoding_rows": encoding_rows,
        "model_arithmetic_rows": model_rows,
        "uniformity_toy": uniformity_toy,
        "h1_scaling_arithmetic": h1_scaling,
        "huge_time_reference": huge,
        "h1_parts_status": [
            {"part": 1, "content": "O(1) periodic blocks plus poly-size seed, repetition counts binary, window/ring embedding", "status": "unverified_by_X1"},
            {"part": 2, "content": "binary i(t), T_CA(t) computable in poly(|M|,|x|,log t) bit operations", "status": "unverified_by_X1"},
            {"part": 3, "content": "prediction equals TM acceptance within t steps", "status": "unverified_by_X1"},
        ],
        "theorem_L_status": "implication proved in R7H-08; applies only if H1 holds",
        "documentation_conflicts": documentation_conflicts,
    }


def finite_ring_extrapolation_audit() -> dict[str, Any]:
    """Finite-vs-infinite extrapolation check: local spatial constancy vs small rings."""
    def local_constant_map(rule: int, T: int) -> bool:
        # Evaluate the T-step local map on the 2T+1-cell cone (5 cells at T=2).
        width = 2 * T + 1
        values = set()
        for bits in range(1 << width):
            row = tuple((bits >> i) & 1 for i in range(width))
            # center cell after T steps on a zero-background/open window
            out = core.evolve_open(row, rule, T)[T]
            values.add(out)
        return len(values) == 1

    local_t2 = [r for r in range(256) if local_constant_map(r, 2)]
    local_t1 = [r for r in range(256) if local_constant_map(r, 1)]

    def ring_const_config(rule: int, n: int, T: int) -> bool:
        # For every row, the T-step output configuration is spatially constant.
        for bits in range(1 << n):
            row = tuple((bits >> i) & 1 for i in range(n))
            out = core.evolve_ring(row, rule, T)
            if len(set(out)) != 1:
                return False
        return True

    ring_rows = []
    for n in range(2, 9):
        t2 = [r for r in range(256) if ring_const_config(r, n, 2)]
        ring_rows.append(
            {
                "N": n,
                "rules_count": len(t2),
                "extras_over_local_six": sorted(set(t2) - set(local_t2)),
                "missing_from_local_six": sorted(set(local_t2) - set(t2)),
            }
        )

    return {
        "local_cone_T1_constant_rules": local_t1,
        "local_cone_T2_constant_rules": local_t2,
        "local_T2_count": len(local_t2),
        "ring_T2_rows": ring_rows,
        "unqualified_six_rule_claim_fails_small_rings": any(
            row["extras_over_local_six"] for row in ring_rows
        ),
        "holds_for_N_ge_6": all(
            row["rules_count"] == 6 and not row["extras_over_local_six"]
            for row in ring_rows
            if row["N"] >= 6
        ),
    }
