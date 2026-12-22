"""Fresh bounded exact checkers for target A claims (Round-8 lane A5).

Every checker here uses the independent primitives in ``core.py``.  A
"failure" is an exact disagreement between a claimed property and a bounded
brute/exact computation; caps are explicit and deterministic.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from . import core as c


def _cap_push(rows: List[Dict[str, Any]], item: Dict[str, Any], cap: int = 12) -> None:
    if len(rows) < cap:
        rows.append(item)


def validate_reduction_spec(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Fresh encoding/model checker for a claimed hardness reduction (target A).

    Required declarations: fixed rule, binary time with polynomial bit length,
    matching boundary models, polytime uniformity, matching SLP size
    conventions, explicit reduction, polynomial output size.
    """
    errors: List[str] = []
    if spec.get("rule_policy") != "fixed":
        errors.append("rule_not_fixed")
    if spec.get("time_encoding") != "binary":
        errors.append("time_not_binary")
    else:
        deg = max(1, int(spec.get("poly_degree", 1)))
        inp = max(1, int(spec.get("input_bits", 1)))
        if int(spec.get("time_bits", 0)) > inp**deg:
            errors.append("time_bits_not_polynomial")
    if not spec.get("boundary_preserved", False):
        errors.append("boundary_not_preserved")
    if spec.get("source_boundary") != spec.get("target_boundary"):
        errors.append("boundary_model_mismatch")
    if spec.get("uniformity") != "polytime_uniform":
        errors.append("not_polytime_uniform")
    conv = spec.get("slp_size_convention")
    if conv != spec.get("source_slp_convention") or conv not in (
        "terminals_counted_reachable",
        "free_terminals",
        "total_nodes",
    ):
        errors.append("slp_size_convention_mismatch")
    if not spec.get("reduction_explicit", False):
        errors.append("reduction_not_explicit")
    deg = max(1, int(spec.get("poly_degree", 1)))
    inp = max(1, int(spec.get("input_bits", 1)))
    if int(spec.get("output_bits", 0)) > inp**deg:
        errors.append("output_not_polynomial")
    return {"valid": not errors, "errors": errors}


def run_algorithm_contract(
    name: str,
    fn: Callable[[c.SLP, int, int, int, str], Any],
    cases: Sequence[Tuple[c.SLP, int, int, int, str]],
    budget_fn: Optional[Callable[[Dict[str, Any]], bool]] = None,
) -> Dict[str, Any]:
    """Fresh correctness/cost contract checker for a claimed prediction algorithm.

    ``fn`` may return an int bit or a dict with ``bit`` and optional cost
    metrics; if ``budget_fn`` is given it is applied to dict results.
    """
    local_checks = 0
    local_failures: List[Dict[str, Any]] = []
    for slp, rule, T, i, model in cases:
        exp = c.query_brute(rule, slp.expand(max_len=5000), T, i, model)
        res = fn(slp, rule, T, i, model)
        bit = res["bit"] if isinstance(res, dict) else int(res)
        local_checks += 1
        if bit != exp:
            _cap_push(
                local_failures,
                {"rule": rule, "T": T, "i": i, "got": bit, "want": exp},
            )
        if budget_fn is not None and isinstance(res, dict) and not budget_fn(res):
            _cap_push(local_failures, {"kind": "cost_budget", "rule": rule, "T": T})
    return {"name": name, "checks": local_checks, "failures": local_failures}


def audit_slp_size_and_canonical_shape() -> Dict[str, Any]:
    """SLP size vs expanded N, hash-consing, program bits, dyadic blow-up."""
    # 1. Bounded exhaustive enumeration of hash-consed reachable SLPs.
    enum_rows: List[Dict[str, Any]] = []
    enum_checks = 0
    enum_failures: List[Dict[str, Any]] = []
    for g in range(1, 6):
        count = 0
        max_len = 0
        tight = 0
        canonical_count = 0
        canonical_node_violations = 0
        for slp in c.enumerate_hashconsed_slps(g):
            if len(slp.reachable()) != g:
                continue
            count += 1
            n = slp.length
            max_len = max(max_len, n)
            if n == 1 << (g - 1):
                tight += 1
            depth = slp.depth()
            exp = slp.expand()
            for pos in range(n):
                bit, visits = slp.access(pos)
                enum_checks += 1
                if bit != exp[pos] or visits > depth or visits > g:
                    _cap_push(
                        enum_failures,
                        {
                            "kind": "access_bound",
                            "g": g,
                            "pos": pos,
                            "visits": visits,
                            "depth": depth,
                        },
                    )
            if n > 1 << (g - 1):
                _cap_push(enum_failures, {"kind": "length_bound", "g": g, "N": n})
            if slp.canonical_dyadic():
                canonical_count += 1
                h = slp.root_height()
                if h is None or g < h + 1:
                    canonical_node_violations += 1
                if depth != h + 1:
                    _cap_push(
                        enum_failures,
                        {"kind": "canonical_depth", "g": g, "H": h, "depth": depth},
                    )
        enum_rows.append(
            {
                "g": g,
                "grammars": count,
                "max_length": max_len,
                "length_bound_2_pow_g_minus_1": 1 << (g - 1),
                "tight_grammars": tight,
                "canonical_dyadic_grammars": canonical_count,
                "canonical_node_violations": canonical_node_violations,
            }
        )

    # 2. Free-terminal convention: g_cat cat rules above one free terminal.
    free_rows = []
    for g_cat in range(1, 7):
        slp = c.SLP()
        cur = slp.bit(0)
        for _ in range(g_cat):
            cur = slp.cat(cur, cur)
        slp.root = cur
        free_rows.append(
            {
                "counted_cat_rules": g_cat,
                "counted_total_nodes": g_cat + 1,
                "length": slp.length,
                "equals_2_pow_g_cat": slp.length == (1 << g_cat),
                "equals_counted_bound": slp.length == (1 << (g_cat + 1 - 1)),
            }
        )

    # 3. Unused rules / non-last root: total g is not tight.
    slp = c.SLP()
    b0 = slp.bit(0)
    b1 = slp.bit(1)
    short_root = slp.cat(b0, b1)
    unused_cur = short_root
    for _ in range(5):
        unused_cur = slp.cat(unused_cur, unused_cur)
    slp.root = short_root
    unused_witness = {
        "total_nodes": len(slp.nodes),
        "reachable_nodes": len(slp.reachable()),
        "root_length": slp.length,
        "bound_from_total_g": 1 << (len(slp.nodes) - 1),
        "bound_from_reachable_k": 1 << (len(slp.reachable()) - 1),
        "total_g_bound_tight": slp.length == (1 << (len(slp.nodes) - 1)),
    }

    # 4. Declared program bits vs explicit row bits (dyadic delta grammar).
    program_rows = []
    first_win: Optional[int] = None
    for H in range(1, 17):
        s = c.slp_dyadic_delta(H, H // 2)
        pb = c.program_bits(s)
        row = {
            "H": H,
            "N": 1 << H,
            "nodes": pb["reachable_nodes"],
            "program_bits": pb["program_bits"],
            "explicit_bits": pb["explicit_bits"],
            "program_beats_explicit": pb["program_bits"] < pb["explicit_bits"],
        }
        program_rows.append(row)
        if row["program_beats_explicit"] and first_win is None:
            first_win = H

    # 5. Canonical dyadic blow-up on Fibonacci words padded to 2^H.
    fib_rows = []
    for k in range(3, 19):
        s = c.slp_fibonacci_padded(k)
        n = s.length
        row: Dict[str, Any] = {
            "k": k,
            "N": n,
            "reachable_nodes": len(s.reachable()),
            "program_bits": c.program_bits(s)["program_bits"],
        }
        if n <= 16384:
            word = s.expand(max_len=20000)
            blocks = c.distinct_aligned_dyadic_blocks(word)
            builder_nodes = len(c.slp_from_word(word).reachable())
            row.update(
                {
                    "distinct_aligned_blocks": blocks["total_distinct_aligned_blocks"],
                    "canonical_builder_nodes": builder_nodes,
                    "blocks_equal_canonical_builder": (
                        blocks["total_distinct_aligned_blocks"] == builder_nodes
                    ),
                    "blowup_ratio_pair": [
                        blocks["total_distinct_aligned_blocks"],
                        len(s.reachable()),
                    ],
                }
            )
        fib_rows.append(row)

    # 6. Balanced but deliberately non-dyadic grammar on a power-of-two N.
    word8 = (1, 0, 1, 1, 0, 1, 0, 0)
    nd = c.slp_balanced_nondyadic(word8)
    nondyadic_witness = {
        "N": nd.length,
        "nodes": len(nd.reachable()),
        "depth": nd.depth(),
        "canonical_dyadic": nd.canonical_dyadic(),
        "matches_expansion": nd.expand() == word8,
    }

    failure_count = len(enum_failures)
    return {
        "enumeration": {
            "class": "hash-consed reachable binary SLP, terminals prefix ordered 0<1, root last",
            "rows": enum_rows,
            "checks": enum_checks,
            "failures": enum_failures,
        },
        "free_terminal_off_by_one": free_rows,
        "unused_rule_witness": unused_witness,
        "program_bits_rows": program_rows,
        "first_H_program_bits_beats_explicit": first_win,
        "fibonacci_padded_blowup": fib_rows,
        "balanced_nondyadic_witness": nondyadic_witness,
        "failure_count": failure_count,
    }


def _words_by_height() -> Dict[int, List[Tuple[int, ...]]]:
    rows: Dict[int, List[Tuple[int, ...]]] = {}
    rows[0] = [(0,), (1,)]
    rows[1] = [tuple((x >> k) & 1 for k in range(2)) for x in range(4)]
    rows[2] = [tuple((x >> k) & 1 for k in range(4)) for x in range(16)]
    rows[3] = [
        tuple((j * 5 + 1) & 1 for j in range(8)),
        tuple(1 if j == 0 else 0 for j in range(8)),
        tuple(1 if j == 7 else 0 for j in range(8)),
        tuple(j % 2 for j in range(8)),
    ]
    rows[4] = [
        tuple((j * 7 + 3) & 1 for j in range(16)),
        tuple(1 if j == 0 else 0 for j in range(16)),
        tuple(1 for _ in range(16)),
    ]
    return rows


def audit_dyadic_contraction() -> Dict[str, Any]:
    """Fresh checker of the canonical-dyadic 4x4 matrix contraction claim."""
    words_by_h = _words_by_height()
    checks = 0
    failures: List[Dict[str, Any]] = []
    cost_violations: List[Dict[str, Any]] = []
    cost_samples: List[Dict[str, Any]] = []
    shortcut_rows = 0
    nonzero_rows = 0
    for H in range(0, 5):
        N = 1 << H
        T_list = [0, 1, 2, 3, 4, 5, 7, 8, 9, 15, 16, 17, 31, 33]
        if H == 3:
            T_list = [0, 1, 2, 3, 5, 7, 8, 15, 16, 17, 33]
        elif H >= 4:
            T_list = [0, 1, 2, 3, 5, 8, 17]
        for word in words_by_h[H]:
            slp = c.slp_from_word(word)
            for rule in c.AFFINE_RULES:
                for T in T_list:
                    ring_state = c.evolve_ring(rule, word, T)
                    lo, hi = -N - 2, 2 * N + 2
                    inf_state = c.evolve_infinite_window(rule, word, T, lo, hi)
                    # ring all cells
                    for i in range(N):
                        res = c.dyadic_query(slp, rule, T, i, "ring")
                        checks += 1
                        if res["bit"] != ring_state[i % N]:
                            _cap_push(
                                failures,
                                {
                                    "model": "ring",
                                    "H": H,
                                    "rule": rule,
                                    "T": T,
                                    "i": i,
                                    "got": res["bit"],
                                    "want": ring_state[i % N],
                                },
                            )
                    # infinite near targets
                    if H <= 2:
                        inf_targets = list(range(lo, hi + 1))
                    else:
                        inf_targets = sorted(
                            {
                                lo,
                                lo + 1,
                                -N - 1,
                                -N,
                                -N + 1,
                                -1,
                                0,
                                1,
                                N - 1,
                                N,
                                N + 1,
                                N + 2,
                                hi - 1,
                                hi,
                            }
                        )
                    for i in inf_targets:
                        res = c.dyadic_query(slp, rule, T, i, "infinite")
                        checks += 1
                        want = inf_state[i - lo]
                        if res["bit"] != want:
                            _cap_push(
                                failures,
                                {
                                    "model": "infinite",
                                    "H": H,
                                    "rule": rule,
                                    "T": T,
                                    "i": i,
                                    "got": res["bit"],
                                    "want": want,
                                },
                            )
                    # far targets via exact support formula (for small T)
                    if T <= 33:
                        D = c.polynomial_terms(rule)
                        support = tuple(
                            sorted(c.frobenius_support(D, T, max_terms=10000))
                        )
                        const = c.affine_constant_bit(rule, T, D)
                        for i in (10**12, -10**12, 10**12 + 7):
                            res = c.dyadic_query(slp, rule, T, i, "infinite")
                            want = (
                                c.support_output_from_support(support, word, i, "infinite")
                                ^ const
                            )
                            checks += 1
                            if res["bit"] != want:
                                _cap_push(
                                    failures,
                                    {
                                        "model": "infinite-far",
                                        "H": H,
                                        "rule": rule,
                                        "T": T,
                                        "i": i,
                                        "got": res["bit"],
                                        "want": want,
                                    },
                                )
                    # Metrics checks (on one representative query per row)
                    rep = c.dyadic_query(slp, rule, T, 0, "ring")
                    if rep["shortcut_zero"]:
                        shortcut_rows += 1
                        if rep["node_evals"] != 0 or rep["matrix_muls"] != 0:
                            _cap_push(
                                cost_violations,
                                {"kind": "shortcut_nonzero_work", "H": H, "rule": rule, "T": T},
                            )
                        if rep["declared_memory_bits"] != 32 * H + 16:
                            _cap_push(
                                cost_violations,
                                {"kind": "shortcut_memory", "H": H, "rule": rule, "T": T},
                            )
                    else:
                        nonzero_rows += 1
                        cat_nodes = c.program_bits(slp)["cat_nodes"]
                        if rep["node_evals"] != len(slp.reachable()):
                            _cap_push(
                                cost_violations,
                                {"kind": "node_evals", "H": H, "rule": rule, "T": T},
                            )
                        if rep["matrix_muls"] != 2 * cat_nodes:
                            _cap_push(
                                cost_violations,
                                {"kind": "matrix_muls", "H": H, "rule": rule, "T": T},
                            )
                        if rep["declared_memory_bits"] != 16 * len(slp.reachable()) + 32 * H + 16:
                            _cap_push(
                                cost_violations,
                                {"kind": "memory_formula", "H": H, "rule": rule, "T": T},
                            )
                    if rep["transition_levels"] != H:
                        _cap_push(
                            cost_violations,
                            {"kind": "transition_levels", "H": H, "rule": rule, "T": T},
                        )
                    if rep["high_levels"] != 0:
                        _cap_push(
                            cost_violations,
                            {"kind": "ring_high_levels", "H": H, "rule": rule, "T": T},
                        )
                    if len(cost_samples) < 8:
                        cost_samples.append(
                            {
                                "H": H,
                                "N": N,
                                "g": len(slp.reachable()),
                                "rule": rule,
                                "T_bits": max(1, T.bit_length()),
                                "node_evals": rep["node_evals"],
                                "matrix_muls": rep["matrix_muls"],
                                "transition_levels": rep["transition_levels"],
                                "declared_memory_bits": rep["declared_memory_bits"],
                                "shortcut_zero": rep["shortcut_zero"],
                            }
                        )

    # Cost independence of numeric T at fixed bit length (non-shortcut range).
    indep_rows = []
    slp10 = c.slp_from_word(tuple((j * 3 + 1) & 1 for j in range(1024)))
    for T in (513, 515, 1021, 1023):
        r = c.dyadic_query(slp10, 90, T, 0, "ring")
        indep_rows.append(
            {
                "T": T,
                "T_bits": T.bit_length(),
                "shortcut": r["shortcut_zero"],
                "node_evals": r["node_evals"],
                "matrix_muls": r["matrix_muls"],
                "transition_levels": r["transition_levels"],
            }
        )

    # Infinite-line index bit-length dependence (claimed O(g+H+logT) at any i).
    index_rows = []
    small = c.slp_dyadic_constant(1, 1)
    for i in (0, 2**10, 2**100, -(2**100)):
        r = c.dyadic_query(small, 90, 1, i, "infinite")
        index_rows.append(
            {
                "g": len(small.reachable()),
                "H": 1,
                "T_bits": 1,
                "i_bit_length": abs(i).bit_length(),
                "high_levels": r["high_levels"],
                "g_plus_H_plus_logT": len(small.reachable()) + 1 + 1,
                "shortcut_zero": r["shortcut_zero"],
            }
        )
    index_overclaim = any(
        row["high_levels"]
        > 4 * (row["g"] + row["H"] + row["T_bits"] + 4)
        for row in index_rows
    )

    # Exponential explicit-term baseline vs dyadic fast path.
    H12 = 12
    N12 = 1 << H12
    delta12 = c.slp_dyadic_delta(H12, 0)
    T12 = (1 << 10) - 1
    i12 = T12
    r12 = c.dyadic_query(delta12, 90, T12, i12, "ring")
    expected12 = c.scalar_coefficient_ring_dyadic(c.polynomial_terms(90), T12, i12, N12)
    support12 = len(c.frobenius_support(c.polynomial_terms(90), T12, modulus=N12))
    terms12 = c.predict_terms(delta12, 90, T12, i12, "ring", max_len=5000)
    fast_vs_terms = {
        "H": H12,
        "N": N12,
        "grammar_nodes": len(delta12.reachable()),
        "program_bits": c.program_bits(delta12)["program_bits"],
        "T": T12,
        "T_bits": T12.bit_length(),
        "support_size": support12,
        "scalar_expected": expected12,
        "dyadic_bit": r12["bit"],
        "dyadic_node_evals": r12["node_evals"],
        "dyadic_matrix_muls": r12["matrix_muls"],
        "terms_bit": terms12["bit"],
        "terms_slp_point_queries": terms12["slp_point_queries"],
        "dyadic_beats_terms_in_queries": r12["node_evals"] < terms12["slp_point_queries"],
    }

    H21 = 21
    N21 = 1 << H21
    delta21 = c.slp_dyadic_delta(H21, 0)
    T21 = (1 << 20) - 1
    i21 = T21
    r21 = c.dyadic_query(delta21, 90, T21, i21, "ring")
    expected21 = c.scalar_coefficient_ring_dyadic(
        c.polynomial_terms(90), T21, i21, N21
    )
    cap_raised = False
    try:
        c.frobenius_support(
            c.polynomial_terms(90),
            T21,
            modulus=1 << 30,
            max_terms=4096,
            max_updates=100_000,
        )
    except c.ResourceLimitError:
        cap_raised = True
    huge_binary_T = {
        "H": H21,
        "N": N21,
        "grammar_nodes": len(delta21.reachable()),
        "program_bits": c.program_bits(delta21)["program_bits"],
        "explicit_row_bits": N21,
        "T": T21,
        "T_bits": T21.bit_length(),
        "promised_support_2_pow_popcount": 1 << bin(T21).count("1"),
        "scalar_expected": expected21,
        "dyadic_bit": r21["bit"],
        "dyadic_node_evals": r21["node_evals"],
        "dyadic_matrix_muls": r21["matrix_muls"],
        "transition_levels": r21["transition_levels"],
        "declared_memory_bits": r21["declared_memory_bits"],
        "explicit_term_cap_raised": cap_raised,
        "agree": r21["bit"] == expected21,
    }

    # A plausible but wrong algorithm: pad non-dyadic ring rows to a power of
    # two and use the dyadic ring algorithm.
    def padded_ring_candidate(word: Sequence[int], rule: int, T: int, i: int) -> int:
        n = len(word)
        if n & (n - 1) == 0:
            padded = tuple(word)
        else:
            np = 1 << (n - 1).bit_length()
            padded = tuple(word) + (0,) * (np - n)
        s = c.slp_from_word(padded)
        return c.dyadic_query(s, rule, T, i % s.length, "ring")["bit"]

    padded_first: Optional[Dict[str, Any]] = None
    padded_mismatches = 0
    for n in range(1, 5):
        for x in range(1 << n):
            word = tuple((x >> k) & 1 for k in range(n))
            for rule in c.AFFINE_RULES:
                for T in range(0, 4):
                    ring_state = c.evolve_ring(rule, word, T)
                    for i in range(n):
                        got = padded_ring_candidate(word, rule, T, i)
                        if got != ring_state[i]:
                            padded_mismatches += 1
                            if padded_first is None:
                                padded_first = {
                                    "N": n,
                                    "word": list(word),
                                    "rule": rule,
                                    "T": T,
                                    "i": i,
                                    "ring_want": ring_state[i],
                                    "padded_got": got,
                                }

    failure_count = len(failures) + len(cost_violations)
    return {
        "checks": checks,
        "failures": failures,
        "cost_violations": cost_violations,
        "cost_samples": cost_samples,
        "shortcut_rows": shortcut_rows,
        "nonzero_rows": nonzero_rows,
        "fixed_bitlength_cost_rows": indep_rows,
        "infinite_index_bitlength_rows": index_rows,
        "infinite_index_bitlength_overclaim": index_overclaim,
        "fast_vs_terms_H12": fast_vs_terms,
        "huge_binary_T_H21": huge_binary_T,
        "padded_ring_candidate": {
            "mismatch_count": padded_mismatches,
            "first_mismatch": padded_first,
        },
        "failure_count": failure_count,
    }


def audit_round7_reference_adapter() -> Dict[str, Any]:
    """Apply the fresh checker to the existing Round-7 dyadic implementation."""
    try:
        from experiments.round7_slp_algorithms import core as r7
    except Exception as exc:  # pragma: no cover - only if sibling is absent
        return {"available": False, "error": str(exc), "checks": 0, "failures": []}

    checks = 0
    failures: List[Dict[str, Any]] = []
    costs = []
    for H in range(0, 4):
        N = 1 << H
        words = (
            [tuple((x >> k) & 1 for k in range(N)) for x in range(1 << N)]
            if N <= 4
            else [tuple((j * 5 + 1) & 1 for j in range(N)), tuple(1 if j == 0 else 0 for j in range(N))]
        )
        for word in words:
            s7 = r7.canonical_dyadic_from_word(word)
            s = c.slp_from_word(word)
            for rule in c.AFFINE_RULES:
                for T in [0, 1, 2, 3, 5, 7, 8, 16, 17]:
                    ring_state = c.evolve_ring(rule, word, T)
                    for i in range(N):
                        want = ring_state[i]
                        got7 = r7.predict_dyadic(s7, rule, T, i, model="ring")["bit"]
                        got = c.dyadic_query(s, rule, T, i, "ring")["bit"]
                        checks += 2
                        if got7 != want or got != want:
                            _cap_push(
                                failures,
                                {"model": "ring", "H": H, "rule": rule, "T": T, "i": i,
                                 "r7": got7, "fresh": got, "want": want},
                            )
                    if N <= 8:
                        lo, hi = -2, N + 2
                        inf_state = c.evolve_infinite_window(rule, word, T, lo, hi)
                        for i in range(lo, hi + 1):
                            want = inf_state[i - lo]
                            got7 = r7.predict_dyadic(s7, rule, T, i, model="infinite")["bit"]
                            got = c.dyadic_query(s, rule, T, i, "infinite")["bit"]
                            checks += 2
                            if got7 != want or got != want:
                                _cap_push(
                                    failures,
                                    {"model": "infinite", "H": H, "rule": rule, "T": T,
                                     "i": i, "r7": got7, "fresh": got, "want": want},
                                )
                    if len(costs) < 12:
                        r7res = r7.predict_dyadic(s7, rule, T, 0, model="infinite")
                        fresh = c.dyadic_query(s, rule, T, 0, "infinite")
                        costs.append(
                            {
                                "H": H,
                                "rule": rule,
                                "T": T,
                                "r7_high_levels": r7res["high_levels_processed"],
                                "fresh_high_levels": fresh["high_levels"],
                                "r7_node_evals": r7res["node_evaluations"],
                                "fresh_node_evals": fresh["node_evals"],
                            }
                        )
    return {
        "available": True,
        "checks": checks,
        "failures": failures,
        "cost_samples": costs,
        "failure_count": len(failures),
    }


def audit_binary_time_and_high_bits() -> Dict[str, Any]:
    """Binary T, high-time-bit collapse, index-bit dependence, edge N=1."""
    checks = 0
    failures: List[Dict[str, Any]] = []

    # Large binary T against independent ring matrix exponentiation.
    matrix_rows = []
    huge_T_values = [0, 1, 2, 3, 5, 7, 16, 2**20 - 1, 2**20, 2**20 + 1]
    for N in (2, 4, 8):
        words = [tuple((j * 5 + 1) & 1 for j in range(N)), tuple(1 if j == 0 else 0 for j in range(N))]
        slp = None
        for word in words:
            slp = c.slp_from_word(word)
            for rule in c.AFFINE_RULES:
                for T in huge_T_values:
                    got_m = c.ring_matrix_power_query(rule, word, T, 0)
                    got_d = c.dyadic_query(slp, rule, T, 0, "ring")["bit"]
                    want = got_m  # matrix exponentiation is the reference
                    checks += 2
                    if got_m != got_d:
                        _cap_push(
                            failures,
                            {"kind": "huge_T_matrix_vs_dyadic", "N": N, "rule": rule,
                             "T": T, "matrix": got_m, "dyadic": got_d},
                        )
    # 100-bit T on small dyadic rings.
    for N in (2, 4):
        word = tuple((j * 3 + 1) & 1 for j in range(N))
        slp = c.slp_from_word(word)
        for rule in c.ADDITIVE_RULES:
            for T in (2**100 + 7, (1 << 100) - 1):
                got_m = c.ring_matrix_power_query(rule, word, T, 0)
                got_d = c.dyadic_query(slp, rule, T, 0, "ring")["bit"]
                checks += 2
                if got_m != got_d:
                    _cap_push(
                        failures,
                        {"kind": "100bit_T_matrix_vs_dyadic", "N": N, "rule": rule,
                         "T_bits": T.bit_length(), "matrix": got_m, "dyadic": got_d},
                    )
    matrix_rows.append({"huge_T_values": huge_T_values, "N_checked": [2, 4, 8]})

    # High-time-bit collapse claims on dyadic rings.
    high_bit_rows = []
    for N in (1, 2, 4, 8, 16):
        H = N.bit_length() - 1
        for rule in c.ADDITIVE_RULES:
            D = c.polynomial_terms(rule)
            m = len(D) & 1
            for T in (N, N + 1, 2 * N, 2**20 - 1, 2**20, 2**20 + 1):
                s_hi = c.frobenius_support(D, T, modulus=N)
                if m == 0:
                    claim_zero = (T >> H) != 0
                    if claim_zero:
                        checks += 1
                        if s_hi:
                            _cap_push(
                                failures,
                                {"kind": "dyadic_even_high_nonzero", "N": N, "rule": rule,
                                 "T": T, "support": sorted(s_hi)},
                            )
                    if not claim_zero:
                        s_mod = c.frobenius_support(D, T, modulus=N)
                        checks += 1
                        if s_mod != s_hi:
                            _cap_push(failures, {"kind": "even_low_mismatch", "N": N, "rule": rule, "T": T})
                else:
                    # odd |D|: high bits act as identity, so map depends on T mod N
                    s_mod = c.frobenius_support(D, T % N, modulus=N)
                    checks += 1
                    if s_hi != s_mod:
                        _cap_push(
                            failures,
                            {"kind": "odd_high_not_identity", "N": N, "rule": rule, "T": T,
                             "support_hi": sorted(s_hi), "support_mod": sorted(s_mod)},
                        )
                high_bit_rows.append(
                    {
                        "N": N,
                        "rule": rule,
                        "T": T,
                        "support_size": len(s_hi),
                    }
                ) if len(high_bit_rows) < 16 else None

    # Exhaustive even-rule zero-map check over all rows for small N and high T.
    even_high_zero_checks = 0
    even_high_zero_mismatches = 0
    for N in (1, 2, 4):
        for x in range(1 << N):
            word = tuple((x >> k) & 1 for k in range(N))
            for rule in (0, 60, 90, 102):
                for T in (N, 2 * N, 2**20):
                    if T <= 2 * N:
                        out = c.evolve_ring(rule, word, T)
                        bits = out
                    else:
                        bits = tuple(
                            c.ring_matrix_power_query(rule, word, T, i)
                            for i in range(N)
                        )
                    want = tuple(0 for _ in bits)
                    even_high_zero_checks += 1
                    if bits != want:
                        even_high_zero_mismatches += 1
                        _cap_push(
                            failures,
                            {"kind": "even_high_all_rows", "N": N, "rule": rule, "T": T,
                             "word": list(word), "bits": list(bits)},
                        )

    # Non-dyadic ring: literal dyadic high-bit shortcut is false.
    nondyadic_first: Optional[Dict[str, Any]] = None
    for N in range(2, 13):
        if N & (N - 1) == 0:
            continue
        Hc = (N - 1).bit_length()
        for rule in c.ADDITIVE_RULES:
            D = c.polynomial_terms(rule)
            if len(D) & 1:
                continue
            for T in range(1, 33):
                if (T >> Hc) == 0:
                    continue
                supp = c.frobenius_support(D, T, modulus=N)
                if supp:
                    word = (1,) + (0,) * (N - 1)
                    out = c.evolve_ring(rule, word, T)
                    if any(out):
                        if nondyadic_first is None:
                            nondyadic_first = {
                                "N": N,
                                "rule": rule,
                                "T": T,
                                "ceil_log2_N": Hc,
                                "support": sorted(supp),
                                "word": list(word),
                                "output": list(out),
                            }
                        break
            if nondyadic_first is not None:
                break
        if nondyadic_first is not None:
            break

    # N=1 literal N/2 formula edge case.
    n1_rows = []
    for rule in c.ADDITIVE_RULES:
        D = c.polynomial_terms(rule)
        first_zero = None
        for T in range(1, 65):
            if not c.frobenius_support(D, T, modulus=1):
                first_zero = T
                break
        n1_rows.append(
            {
                "rule": rule,
                "D_size": len(D),
                "first_T_map_zero": first_zero,
                "N_over_2_literal": "non-integer (N=1)",
            }
        )

    # Rule 150 has no simple 2^popcount support formula; fast path handles huge T.
    H15 = 21
    N15 = 1 << H15
    delta15 = c.slp_dyadic_delta(H15, 0)
    T15 = (1 << 20) - 1
    i15 = 0
    coeff15 = c.scalar_coefficient_ring_dyadic(
        c.polynomial_terms(150), T15, i15, N15
    )
    r15 = c.dyadic_query(delta15, 150, T15, i15, "ring")
    cap150 = False
    try:
        c.frobenius_support(
            c.polynomial_terms(150), T15, modulus=N15, max_terms=4096, max_updates=200_000
        )
    except c.ResourceLimitError:
        cap150 = True
    rule150_big_T = {
        "H": H15,
        "T": T15,
        "T_bits": T15.bit_length(),
        "grammar_nodes": len(delta15.reachable()),
        "scalar_expected": coeff15,
        "dyadic_bit": r15["bit"],
        "agree": r15["bit"] == coeff15,
        "node_evals": r15["node_evals"],
        "matrix_muls": r15["matrix_muls"],
        "explicit_term_cap_raised": cap150,
    }

    failure_count = len(failures)
    return {
        "checks": checks,
        "failures": failures,
        "even_high_zero_all_rows": {
            "checks": even_high_zero_checks,
            "mismatches": even_high_zero_mismatches,
        },
        "matrix_rows": matrix_rows,
        "high_bit_rows_sample": high_bit_rows,
        "nondyadic_high_bit_counterexample": nondyadic_first,
        "N1_rows": n1_rows,
        "rule150_big_binary_T": rule150_big_T,
        "failure_count": failure_count,
    }


def audit_boundaries() -> Dict[str, Any]:
    """Ring vs infinite vs open boundaries; affine constant; naive truncation."""
    checks = 0
    failures: List[Dict[str, Any]] = []
    ring_inf_first: Optional[Dict[str, Any]] = None
    open_inf_first: Optional[Dict[str, Any]] = None
    open_inf_outside_first: Optional[Dict[str, Any]] = None
    open_ring_first: Optional[Dict[str, Any]] = None
    interior_checks = 0
    interior_mismatches = 0
    affine_checks = 0
    affine_mismatches = 0
    open_nonuniform_first: Optional[Dict[str, Any]] = None

    for N in range(1, 5):
        words = [tuple((x >> k) & 1 for k in range(N)) for x in range(1 << N)]
        for word in words:
            for rule in c.AFFINE_RULES:
                D = c.polynomial_terms(rule)
                for T in range(0, 5):
                    ring_state = c.evolve_ring(rule, word, T)
                    open_state = c.evolve_open(rule, word, T)
                    lin_rule = next(
                        r for r in c.ADDITIVE_RULES
                        if c.affine_coefficients(r)[:3]
                        == c.affine_coefficients(rule)[:3]
                    )
                    ring_lin = c.evolve_ring(lin_rule, word, T)
                    # affine constant uniformity on ring
                    want_const = c.affine_constant_bit(rule, T, D)
                    for i in range(N):
                        affine_checks += 1
                        got_const = ring_state[i] ^ ring_lin[i]
                        if got_const != want_const:
                            affine_mismatches += 1
                    # ring targets
                    lo, hi = -N - 2, N + 2
                    inf_state = c.evolve_infinite_window(rule, word, T, lo, hi)
                    for i in range(N):
                        checks += 1
                        if ring_state[i] != inf_state[i - lo]:
                            if ring_inf_first is None:
                                ring_inf_first = {
                                    "N": N,
                                    "word": list(word),
                                    "rule": rule,
                                    "T": T,
                                    "i": i,
                                    "ring": ring_state[i],
                                    "infinite": inf_state[i - lo],
                                }
                        if T <= i <= N - 1 - T:
                            interior_checks += 1
                            if ring_state[i] != inf_state[i - lo]:
                                interior_mismatches += 1
                                _cap_push(
                                    failures,
                                    {"kind": "interior_ring_inf", "N": N, "rule": rule, "T": T, "i": i},
                                )
                    # open targets (-1..N)
                    for i in range(-1, N + 1):
                        checks += 1
                        open_val = open_state[i] if 0 <= i < N else 0
                        inf_val = inf_state[i - lo]
                        if open_val != inf_val:
                            row = {
                                "N": N,
                                "word": list(word),
                                "rule": rule,
                                "T": T,
                                "i": i,
                                "open": open_val,
                                "infinite": inf_val,
                            }
                            if 0 <= i < N and open_inf_first is None:
                                open_inf_first = row
                            if not (0 <= i < N) and open_inf_outside_first is None:
                                open_inf_outside_first = row
                        if 0 <= i < N and open_val != ring_state[i]:
                            if open_ring_first is None:
                                open_ring_first = {
                                    "N": N,
                                    "word": list(word),
                                    "rule": rule,
                                    "T": T,
                                    "i": i,
                                    "open": open_val,
                                    "ring": ring_state[i],
                                }
                    # affine constant nonuniformity on open
                    if c.affine_coefficients(rule)[3] == 1 and T >= 1 and N >= 2:
                        vals = {open_state[i] ^ c.evolve_open(lin_rule, word, T)[i] for i in range(N)}
                        if len(vals) > 1 and open_nonuniform_first is None:
                            open_nonuniform_first = {
                                "N": N,
                                "word": list(word),
                                "rule": rule,
                                "T": T,
                                "open_constant_bits": sorted(vals),
                            }

    # Open-boundary naive Frobenius truncation.
    naive_total = 0
    naive_mismatch = 0
    naive_first: Optional[Dict[str, Any]] = None
    for rule in c.ADDITIVE_RULES:
        D = c.polynomial_terms(rule)
        for N in range(1, 8):
            for T in range(0, 6):
                support = tuple(sorted(c.frobenius_support(D, T)))
                for x in range(1 << N):
                    word = tuple((x >> k) & 1 for k in range(N))
                    exact = c.evolve_open(rule, word, T)
                    for i in range(N):
                        got = 0
                        for exp in support:
                            pos = i - exp
                            if 0 <= pos < N:
                                got ^= word[pos]
                        naive_total += 1
                        if got != exact[i]:
                            naive_mismatch += 1
                            if naive_first is None:
                                naive_first = {
                                    "rule": rule,
                                    "N": N,
                                    "T": T,
                                    "x": x,
                                    "i": i,
                                    "exact": exact[i],
                                    "naive_truncated": got,
                                }

    # Fast path must reject open and non-dyadic ring grammars.
    slp8 = c.slp_from_word((1, 0, 1, 1, 0, 1, 0, 0))
    reject_open = False
    try:
        c.dyadic_query(slp8, 90, 1, 0, "open")
    except c.ModelError:
        reject_open = True
    slp3 = c.slp_from_word((1, 0, 1))
    reject_nondyadic = False
    try:
        c.dyadic_query(slp3, 90, 1, 0, "ring")
    except ValueError:
        reject_nondyadic = True

    # Affine constant on infinite line matches uniform formula for all affine
    # rules, small words, targets including outside support.
    inf_affine_checks = 0
    inf_affine_mismatches = 0
    for N in (1, 2, 4):
        word = tuple((j * 3 + 1) & 1 for j in range(N))
        for rule in c.AFFINE_RULES:
            D = c.polynomial_terms(rule)
            lin_rule = next(
                r for r in c.ADDITIVE_RULES
                if c.affine_coefficients(r)[:3] == c.affine_coefficients(rule)[:3]
            )
            for T in range(0, 5):
                const = c.affine_constant_bit(rule, T, D)
                lo, hi = -N - 2, N + 2
                a = c.evolve_infinite_window(rule, word, T, lo, hi)
                b = c.evolve_infinite_window(lin_rule, word, T, lo, hi)
                for got_a, got_b in zip(a, b):
                    inf_affine_checks += 1
                    if (got_a ^ got_b) != const:
                        inf_affine_mismatches += 1

    return {
        "checks": checks,
        "failures": failures,
        "ring_infinite_first_difference": ring_inf_first,
        "open_infinite_first_difference_inside": open_inf_first,
        "open_infinite_first_difference_outside": open_inf_outside_first,
        "open_ring_first_difference": open_ring_first,
        "interior_agreement": {
            "checks": interior_checks,
            "mismatches": interior_mismatches,
        },
        "affine_constant_ring": {
            "checks": affine_checks,
            "mismatches": affine_mismatches,
        },
        "affine_constant_open_nonuniform_first": open_nonuniform_first,
        "affine_constant_infinite": {
            "checks": inf_affine_checks,
            "mismatches": inf_affine_mismatches,
        },
        "open_naive_frobenius_truncation": {
            "checks": naive_total,
            "mismatches": naive_mismatch,
            "first_counterexample": naive_first,
        },
        "rejects_open": reject_open,
        "rejects_nondyadic_ring": reject_nondyadic,
        "failure_count": len(failures) + affine_mismatches + interior_mismatches + inf_affine_mismatches,
    }


def audit_cyclic_offsets() -> Dict[str, Any]:
    """Exact cyclic-offset support, wrap collisions, nilpotency/period tables."""
    checks = 0
    failures: List[Dict[str, Any]] = []
    support_rows = []
    # Exhaustive small rings for all additive rules.
    for rule in c.ADDITIVE_RULES:
        D = c.polynomial_terms(rule)
        for N in range(1, 9):
            T_list = list(range(0, 11)) if N <= 6 else [0, 1, 2, 3, 4, 5, 7, 8, 9, 10]
            for T in T_list:
                support = tuple(sorted(c.frobenius_support(D, T, modulus=N)))
                if len(support) > min(N, 2 * T + 1):
                    _cap_push(
                        failures,
                        {"kind": "support_exceeds_cone", "N": N, "rule": rule, "T": T,
                         "support_size": len(support)},
                    )
                words = (
                    [tuple((x >> k) & 1 for k in range(N)) for x in range(1 << N)]
                    if N <= 5
                    else [tuple((j * 7 + x) & 1 for j in range(N)) for x in range(6)]
                )
                for word in words:
                    want = c.evolve_ring(rule, word, T)
                    # Rebuild whole output row from support.
                    rebuilt = tuple(
                        c.support_output_from_support(support, word, i, "ring")
                        for i in range(N)
                    )
                    checks += 1
                    if rebuilt != want:
                        _cap_push(
                            failures,
                            {"kind": "ring_support_mismatch", "N": N, "rule": rule,
                             "T": T, "word": list(word)},
                        )

    # Wide-ring 2^popcount formula for rules 60/90/102; wrap failures.
    wide_formula_checks = 0
    wide_formula_mismatches = 0
    first_wrap_failure: Optional[Dict[str, Any]] = None
    no_wide_failure = True
    for T in range(0, 64):
        Nwide = 1 << (max(1, 2 * T + 1)).bit_length()
        for rule in (60, 90, 102):
            D = c.polynomial_terms(rule)
            support = c.frobenius_support(D, T, modulus=Nwide)
            expected = 1 << bin(T).count("1")
            wide_formula_checks += 1
            if len(support) != expected or 2 * T >= Nwide:
                wide_formula_mismatches += 1
                no_wide_failure = False
                _cap_push(failures, {"kind": "wide_support_formula", "rule": rule, "T": T})
    for N in range(2, 17):
        for T in range(1, 17):
            for rule in (60, 90, 102):
                D = c.polynomial_terms(rule)
                support = c.frobenius_support(D, T, modulus=N)
                expected = 1 << bin(T).count("1")
                if len(support) != expected and first_wrap_failure is None:
                    first_wrap_failure = {
                        "N": N,
                        "T": T,
                        "rule": rule,
                        "support_size": len(support),
                        "2_pow_popcount": expected,
                        "2T_lt_N": 2 * T < N,
                    }
                if len(support) != expected and 2 * T < N:
                    _cap_push(
                        failures,
                        {"kind": "formula_failed_despite_2T_lt_N", "N": N, "T": T,
                         "rule": rule, "support": len(support)},
                    )

    # Rule 150 support vs T+1 and cone width.
    rule150_support_rows = []
    first_gt_T_plus_1 = None
    for T in (1, 2, 3, 7, 15, 31):
        D = c.polynomial_terms(150)
        support = c.frobenius_support(D, T)
        row = {
            "rule": 150,
            "T": T,
            "support_size": len(support),
            "T_plus_1": T + 1,
            "cone_width_2T_plus_1": 2 * T + 1,
            "exceeds_T_plus_1": len(support) > T + 1,
            "within_cone": len(support) <= 2 * T + 1,
        }
        rule150_support_rows.append(row)
        if row["exceeds_T_plus_1"] and first_gt_T_plus_1 is None:
            first_gt_T_plus_1 = row

    # Nilpotency / period tables on dyadic rings.
    nilpotence_rows = []
    for N in (1, 2, 4, 8, 16):
        row: Dict[str, Any] = {"N": N}
        for rule in (90, 102, 150, 170, 204, 240):
            D = c.polynomial_terms(rule)
            if rule == 150:
                period = None
                for T in range(1, 4 * N + 8):
                    s = c.frobenius_support(D, T, modulus=N)
                    if s == {0: 1}:
                        period = T
                        break
                row["rule150_period"] = period
            else:
                index = None
                for T in range(1, 4 * N + 8):
                    if not c.frobenius_support(D, T, modulus=N):
                        index = T
                        break
                row[f"rule{rule}_nilpotency_index"] = index
            row[f"rule{rule}_T1_support_size"] = len(
                c.frobenius_support(D, 1, modulus=N)
            )
        nilpotence_rows.append(row)

    # Non-dyadic high-bit shortcut minimal witness.
    nondyadic_first: Optional[Dict[str, Any]] = None
    for N in range(2, 13):
        if N & (N - 1) == 0:
            continue
        Hc = (N - 1).bit_length()
        for T in range(1, 65):
            if (T >> Hc) == 0:
                continue
            for rule in (0, 60, 90, 102):
                D = c.polynomial_terms(rule)
                supp = c.frobenius_support(D, T, modulus=N)
                if supp:
                    nondyadic_first = {
                        "N": N,
                        "T": T,
                        "rule": rule,
                        "ceil_log2_N": Hc,
                        "support": sorted(supp),
                    }
                    break
            if nondyadic_first:
                break
        if nondyadic_first:
            break

    return {
        "checks": checks,
        "failures": failures,
        "wide_formula_checks": wide_formula_checks,
        "wide_formula_mismatches": wide_formula_mismatches,
        "first_wrap_failure": first_wrap_failure,
        "rule150_support_rows": rule150_support_rows,
        "first_support_gt_T_plus_1": first_gt_T_plus_1,
        "nilpotence_period_rows": nilpotence_rows,
        "nondyadic_high_bit_counterexample": nondyadic_first,
        "failure_count": len(failures) + wide_formula_mismatches,
    }


def audit_automatic_kernel_assumptions() -> Dict[str, Any]:
    """Carry automaton, scalar coefficients, offset multiplicity obstruction."""
    checks = 0
    failures: List[Dict[str, Any]] = []
    carry_sets = {}
    # Reachable carry closure for each additive rule, over arbitrary bit pairs.
    for rule in c.ADDITIVE_RULES:
        D = c.polynomial_terms(rule)
        reachable = {0}
        changed = True
        while changed:
            changed = False
            for cur in list(reachable):
                for Tbit in (0, 1):
                    digits = D if Tbit else (0,)
                    for xbit in (0, 1):
                        for d in digits:
                            if ((cur + d - xbit) & 1) == 0:
                                c2 = (cur + d - xbit) // 2
                                if c2 in (-1, 0):
                                    if c2 not in reachable:
                                        reachable.add(c2)
                                        changed = True
                                else:
                                    _cap_push(
                                        failures,
                                        {"kind": "carry_out_of_set", "rule": rule,
                                         "c": cur, "d": d, "xbit": xbit, "c2": c2},
                                    )
        carry_sets[str(rule)] = sorted(reachable)
        if not reachable.issubset({-1, 0}):
            _cap_push(failures, {"kind": "carry_closure", "rule": rule})

    # Scalar coefficient infinite vs exact support.
    scalar_inf_checks = 0
    scalar_inf_mismatches = 0
    for rule in c.ADDITIVE_RULES:
        D = c.polynomial_terms(rule)
        for T in range(0, 64):
            support = c.frobenius_support(D, T)
            for x in range(-24, 25):
                want = 1 if x in support else 0
                got = c.scalar_coefficient_infinite(D, T, x)
                scalar_inf_checks += 1
                if got != want:
                    scalar_inf_mismatches += 1
                    _cap_push(
                        failures,
                        {"kind": "scalar_coeff_infinite", "rule": rule, "T": T,
                         "x": x, "got": got, "want": want},
                    )

    scalar_ring_checks = 0
    scalar_ring_mismatches = 0
    for rule in c.ADDITIVE_RULES:
        D = c.polynomial_terms(rule)
        for N in (1, 2, 4, 8, 16):
            for T in range(0, 32):
                support = c.frobenius_support(D, T, modulus=N)
                for x in range(N):
                    want = 1 if x in support else 0
                    got = c.scalar_coefficient_ring_dyadic(D, T, x, N)
                    scalar_ring_checks += 1
                    if got != want:
                        scalar_ring_mismatches += 1
                        _cap_push(
                            failures,
                            {"kind": "scalar_coeff_ring", "rule": rule, "N": N,
                             "T": T, "x": x, "got": got, "want": want},
                        )

    # Offset-sensitive witness: same node u occurs at offsets 0 and 3 in an
    # N=8 dyadic ring word; its exact contribution differs between offsets.
    slp = c.SLP()
    u = slp.cat(slp.bit(1), slp.cat(slp.bit(1), slp.bit(0)))  # "110", length 3
    z2 = slp.cat(slp.bit(0), slp.bit(0))
    slp.root = slp.cat(u, slp.cat(u, z2))  # 3 + 3 + 2 = 8
    word = slp.expand()
    support = c.frobenius_support(c.polynomial_terms(90), 1, modulus=8)
    i = 0
    # Enumerate exact offsets of node u by a small tree walk.
    offsets: List[int] = []
    stack = [(slp.root, 0)]
    while stack:
        node_id, off = stack.pop()
        if node_id == u:
            offsets.append(off)
        node = slp.nodes[node_id]
        if node.op == "cat":
            stack.append((node.right, off + slp.nodes[node.left].length))
            stack.append((node.left, off))
    offsets.sort()
    contribs = {}
    for off in offsets:
        contrib = 0
        for exp in support:
            j = (i - exp) % 8
            if off <= j < off + 3:
                contrib ^= word[j]
        contribs[str(off)] = contrib
    offset_witness = {
        "word": list(word),
        "N": len(word),
        "grammar_nodes": len(slp.reachable()),
        "reused_node": u,
        "reused_node_expansion": list(word[0:3]),
        "offsets": offsets,
        "offset_contributions": contribs,
        "contributions_differ": len(set(contribs.values())) > 1,
        "query": {"rule": 90, "T": 1, "i": i, "support": sorted(support)},
        "brute_ring_bit": c.query_brute(90, word, 1, i, "ring"),
        "occurrence_offsets": c.occurrence_offset_counts(slp),
        "canonical_dyadic": slp.canonical_dyadic(),
    }

    # Distinct (node,offset) keys on the doubling chain vs node-only keys.
    offset_count_rows = []
    for g in range(2, 11):
        s = c.slp_dyadic_constant(g - 1, 1)
        oc = c.occurrence_offset_counts(s, max_occurrences=2**12)
        offset_count_rows.append(
            {
                "g": g,
                "N": s.length,
                "distinct_node_offset_pairs": oc["pairs"],
                "formula_2_pow_g_minus_1": 2**g - 1,
                "node_ids": oc["nodes"],
                "pair_formula_matches": oc["pairs"] == 2**g - 1,
                "pairs_equal_2N_minus_1": oc["pairs"] == 2 * s.length - 1,
            }
        )

    return {
        "checks": scalar_inf_checks + scalar_ring_checks,
        "failures": failures,
        "carry_sets_by_rule": carry_sets,
        "scalar_infinite": {
            "checks": scalar_inf_checks,
            "mismatches": scalar_inf_mismatches,
        },
        "scalar_ring": {
            "checks": scalar_ring_checks,
            "mismatches": scalar_ring_mismatches,
        },
        "offset_sensitive_witness": offset_witness,
        "doubling_offset_count_rows": offset_count_rows,
        "failure_count": len(failures),
    }


def audit_lower_bounds_and_reductions() -> Dict[str, Any]:
    """Decision-tree lower bounds, model lifting, reduction-validity checker."""
    failures: List[Dict[str, Any]] = []
    # 1. Exact base-cell decision-tree complexity on small rings.
    dt_checks = 0
    dt_mismatches = 0
    dt_rows = []
    for N in (2, 3, 4):
        for T in range(0, 4):
            for i in (0,):
                for rule in c.AFFINE_RULES:
                    table = []
                    for x in range(1 << N):
                        word = tuple((x >> k) & 1 for k in range(N))
                        table.append(c.evolve_ring(rule, word, T)[i])
                    dt = c.decision_tree_complexity(table, N)
                    D = c.polynomial_terms(rule)
                    support = c.frobenius_support(D, T, modulus=N)
                    expected = len(support)
                    dt_checks += 1
                    if dt != expected:
                        dt_mismatches += 1
                        _cap_push(
                            failures,
                            {"kind": "dt_additive", "N": N, "rule": rule, "T": T,
                             "dt": dt, "support": expected},
                        )
                for rule in (128, 254):
                    table = []
                    for x in range(1 << N):
                        word = tuple((x >> k) & 1 for k in range(N))
                        table.append(c.evolve_ring(rule, word, T)[i])
                    dt = c.decision_tree_complexity(table, N)
                    expected = min(N, 2 * T + 1)
                    dt_checks += 1
                    if dt != expected:
                        dt_mismatches += 1
                        _cap_push(
                            failures,
                            {"kind": "dt_and_or", "N": N, "rule": rule, "T": T,
                             "dt": dt, "expected": expected},
                        )
                    if N == 4 and T in (1, 2):
                        dt_rows.append({"N": N, "rule": rule, "T": T, "dt": dt})

    # 2. Base-oracle lower bound does not lift to SLP record scans.
    s32 = c.slp_dyadic_constant(5, 1)  # g=6, N=32
    g32 = len(s32.reachable())
    T15 = 15
    B = min(32, 2 * T15 + 1)
    lifting = {
        "rule": 128,
        "N": 32,
        "g": g32,
        "T": T15,
        "base_oracle_lower_bound_B": B,
        "whole_grammar_scan_record_reads": g32,
        "B_greater_than_g": B > g32,
        "grammar_word_all_ones_answer": 1,
    }

    # 3. Additive support-size lower bound is model-specific (dyadic fast path).
    H = 12
    N = 1 << H
    delta = c.slp_dyadic_delta(H, 0)
    T = (1 << 10) - 1
    i = T
    fast = c.dyadic_query(delta, 90, T, i, "ring")
    support_size = len(c.frobenius_support(c.polynomial_terms(90), T, modulus=N))
    support_lifting = {
        "rule": 90,
        "H": H,
        "N": N,
        "g": len(delta.reachable()),
        "T": T,
        "support_size_base_cell_lower_bound": support_size,
        "dyadic_fast_node_evals": fast["node_evals"],
        "dyadic_fast_matrix_muls": fast["matrix_muls"],
        "dyadic_bit": fast["bit"],
        "fast_evals_less_than_support": fast["node_evals"] < support_size,
    }

    # 4. Reduction-spec model checker (self-tested on toy valid/invalid specs).
    base_spec = {
        "rule_policy": "fixed",
        "time_encoding": "binary",
        "poly_degree": 3,
        "input_bits": 100,
        "time_bits": 1000,
        "boundary_preserved": True,
        "source_boundary": "ring",
        "target_boundary": "ring",
        "uniformity": "polytime_uniform",
        "slp_size_convention": "terminals_counted_reachable",
        "source_slp_convention": "terminals_counted_reachable",
        "reduction_explicit": True,
        "output_bits": 1000,
    }
    specs = {
        "valid_toy": dict(base_spec),
        "varying_rule": dict(base_spec, rule_policy="varies"),
        "unary_time": dict(base_spec, time_encoding="unary"),
        "time_bits_nonpoly": dict(base_spec, time_bits=10**7),
        "boundary_mismatch": dict(base_spec, source_boundary="ring", target_boundary="open",
                                   boundary_preserved=False),
        "per_horizon_advice": dict(base_spec, uniformity="per_horizon_advice"),
        "size_convention_mismatch": dict(base_spec, source_slp_convention="free_terminals"),
        "not_explicit": dict(base_spec, reduction_explicit=False),
        "output_nonpoly": dict(base_spec, output_bits=10**7),
    }
    reduction_selftest = {
        name: validate_reduction_spec(spec) for name, spec in specs.items()
    }
    expected_invalid = {
        "varying_rule",
        "unary_time",
        "time_bits_nonpoly",
        "boundary_mismatch",
        "per_horizon_advice",
        "size_convention_mismatch",
        "not_explicit",
        "output_nonpoly",
    }
    for name in expected_invalid:
        if reduction_selftest[name]["valid"]:
            _cap_push(failures, {"kind": "reduction_checker_miss", "case": name})
    if not reduction_selftest["valid_toy"]["valid"]:
        _cap_push(failures, {"kind": "reduction_checker_false_positive"})

    # 5. Generic algorithm-contract checker, self-tested on deliberately wrong
    # and correct toy algorithms plus cost-budget enforcement.
    s4 = c.slp_from_word((1, 0, 1, 1))
    toy_cases = [(s4, 90, 1, 0, "ring"), (s4, 150, 2, 1, "ring")]
    contract_selftest = {
        "wrong_zero_algorithm": run_algorithm_contract("wrong_zero", lambda *args: 0, toy_cases),
        "correct_dyadic": run_algorithm_contract(
            "dyadic",
            lambda slp, rule, T, i, model: c.dyadic_query(slp, rule, T, i, model),
            toy_cases,
        ),
    }
    if len(contract_selftest["wrong_zero_algorithm"]["failures"]) == 0:
        _cap_push(failures, {"kind": "algorithm_checker_miss"})
    if contract_selftest["correct_dyadic"]["failures"]:
        _cap_push(failures, {"kind": "algorithm_checker_false_positive"})

    return {
        "decision_tree": {
            "checks": dt_checks,
            "mismatches": dt_mismatches,
            "sample_rows": dt_rows,
        },
        "base_oracle_bound_does_not_lift": lifting,
        "support_bound_model_specific": support_lifting,
        "reduction_spec_selftest": reduction_selftest,
        "algorithm_contract_selftest": contract_selftest,
        "failures": failures,
        "failure_count": len(failures) + dt_mismatches,
    }


def audit_small_counterexamples() -> Dict[str, Any]:
    """Collect minimal exact counterexamples to natural overbroad readings."""
    counterexamples: List[Dict[str, Any]] = []

    # Minimal support > T+1 on the infinite line.
    found = None
    for T in range(0, 17):
        if found:
            break
        for rule in c.ADDITIVE_RULES:
            D = c.polynomial_terms(rule)
            supp = c.frobenius_support(D, T)
            if len(supp) > T + 1:
                found = {
                    "name": "support_exceeds_T_plus_1",
                    "rule": rule,
                    "T": T,
                    "support_size": len(supp),
                    "T_plus_1": T + 1,
                    "offsets": sorted(supp),
                }
                break
    if found:
        counterexamples.append(found)

    # Minimal ring vs infinite difference.
    found = None
    for N in range(1, 4):
        if found:
            break
        for x in range(1 << N):
            if found:
                break
            word = tuple((x >> k) & 1 for k in range(N))
            for rule in c.AFFINE_RULES:
                if found:
                    break
                for T in range(0, 4):
                    if found:
                        break
                    for i in range(N):
                        rb = c.query_brute(rule, word, T, i, "ring")
                        ib = c.query_brute(rule, word, T, i, "infinite")
                        if rb != ib:
                            found = {
                                "name": "ring_vs_infinite",
                                "N": N,
                                "word": list(word),
                                "rule": rule,
                                "T": T,
                                "i": i,
                                "ring": rb,
                                "infinite": ib,
                            }
                            break
    if found:
        counterexamples.append(found)

    # Minimal open vs infinite difference.
    found = None
    for N in range(1, 4):
        if found:
            break
        for x in range(1 << N):
            if found:
                break
            word = tuple((x >> k) & 1 for k in range(N))
            for rule in c.AFFINE_RULES:
                if found:
                    break
                for T in range(0, 5):
                    if found:
                        break
                    for i in range(N):
                        ob = c.query_brute(rule, word, T, i, "open")
                        ib = c.query_brute(rule, word, T, i, "infinite")
                        if ob != ib:
                            found = {
                                "name": "open_vs_infinite",
                                "N": N,
                                "word": list(word),
                                "rule": rule,
                                "T": T,
                                "i": i,
                                "open": ob,
                                "infinite": ib,
                            }
                            break
    if found:
        counterexamples.append(found)

    # Minimal wrap failure of 2^popcount support formula (60/90/102), N>=2.
    found = None
    for N in range(2, 10):
        if found:
            break
        for T in range(1, 10):
            if found:
                break
            for rule in (60, 90, 102):
                D = c.polynomial_terms(rule)
                supp = c.frobenius_support(D, T, modulus=N)
                expected = 1 << bin(T).count("1")
                if len(supp) != expected:
                    found = {
                        "name": "wrap_2_pow_popcount_failure",
                        "N": N,
                        "T": T,
                        "rule": rule,
                        "support_size": len(supp),
                        "2_pow_popcount": expected,
                        "2T_lt_N": 2 * T < N,
                    }
                    break
    if found:
        counterexamples.append(found)

    # Non-dyadic ring dyadic high-bit shortcut failure.
    found = None
    for N in range(2, 10):
        if N & (N - 1) == 0:
            continue
        if found:
            break
        Hc = (N - 1).bit_length()
        for T in range(1, 33):
            if found:
                break
            if (T >> Hc) == 0:
                continue
            for rule in (60, 90, 102, 0):
                D = c.polynomial_terms(rule)
                supp = c.frobenius_support(D, T, modulus=N)
                if supp:
                    found = {
                        "name": "nondyadic_high_bit_shortcut",
                        "N": N,
                        "T": T,
                        "rule": rule,
                        "support": sorted(supp),
                    }
                    break
    if found:
        counterexamples.append(found)

    # Padded-to-next-power-of-two ring candidate failure.
    found = None
    for N in range(2, 4):
        if found:
            break
        for x in range(1 << N):
            if found:
                break
            word = tuple((x >> k) & 1 for k in range(N))
            if N & (N - 1) == 0:
                continue
            Np = 1 << (N - 1).bit_length()
            padded = tuple(word) + (0,) * (Np - N)
            sp = c.slp_from_word(padded)
            for rule in c.AFFINE_RULES:
                if found:
                    break
                for T in range(0, 4):
                    if found:
                        break
                    ring = c.evolve_ring(rule, word, T)
                    for i in range(N):
                        got = c.dyadic_query(sp, rule, T, i % Np, "ring")["bit"]
                        if got != ring[i]:
                            found = {
                                "name": "padded_ring_candidate",
                                "N": N,
                                "word": list(word),
                                "rule": rule,
                                "T": T,
                                "i": i,
                                "ring": ring[i],
                                "padded": got,
                            }
                            break
    if found:
        counterexamples.append(found)

    # N=1 literal N/2 nilpotency formula edge.
    row90 = []
    for T in range(0, 4):
        row90.append({"T": T, "support_size": len(c.frobenius_support(c.polynomial_terms(90), T, modulus=1))})
    counterexamples.append(
        {
            "name": "N1_rule90_N_over_2_edge",
            "N": 1,
            "rule": 90,
            "support_by_T": row90,
            "nilpotency_index": 1,
            "N_over_2": "non-integer",
            "note": "literal N/2 formula requires N>=2",
        }
    )

    return {"counterexamples": counterexamples, "failure_count": 0}
