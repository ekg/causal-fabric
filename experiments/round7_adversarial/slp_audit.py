"""Independent audit of SLP query algorithms, exact bounds and encoding edge cases.

Parts:
  * SLP encoding/expansion maxima (terminal-counted vs free-terminal conventions,
    unused rules, non-last root, pointer-access exact visit counts, exhaustive
    small-grammar access checks, program bit size Theta(g log g));
  * exact additive-CA Frobenius offsets and ring/open-boundary verification on
    exhaustive small rows, degenerate widths N=1,2, non-dyadic times, wrap
    collisions (Rule 90 on N=8 has F^8=0; Rule 150 has F^8=I);
  * support/query-count scaling showing the explicit Frobenius monomial
    expansion is exponential in popcount(T) (hence in log T), and huge binary T
    on small rings handled via ring polynomial exponentiation/cycle period;
  * generic causal-cone query counts for rules 30/90/110/150 compared against
    exact memoized recursion.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Sequence

from .core import (
    SLP,
    SLPRule,
    additive_rules,
    anf_coefficients,
    ceil_log2,
    evolve_open_zero,
    evolve_ring,
    frobenius_offsets,
    frobenius_offsets_ring,
    frobenius_poly_pow_ring,
    is_linear_rule,
    linear_taps,
    max_slp_expansion,
    ring_linear_result,
    rule_truth_table,
)


# ---------------------------------------------------------------------------
# SLP encoding and random access
# ---------------------------------------------------------------------------


def enumerate_slps_up_to(g_max: int):
    """All SLPs with 1..g_max symbols (rules reference earlier symbols), root last."""

    def options(i: int) -> list[SLPRule]:
        opts = [SLPRule("bit", bit=0), SLPRule("bit", bit=1)]
        if i >= 1:
            for a in range(i):
                for b in range(i):
                    opts.append(SLPRule("cat", left=a, right=b))
        return opts

    def rec(rules: list[SLPRule], g: int):
        if len(rules) == g:
            yield SLP(rules, root=g - 1)
            return
        i = len(rules)
        for opt in options(i):
            rules.append(opt)
            yield from rec(rules, g)
            rules.pop()

    for g in range(1, g_max + 1):
        yield from rec([], g)


def slp_encoding_audit(g_max: int = 8) -> dict[str, Any]:
    # Max length and tight doubling chain.
    max_rows = []
    for g in range(1, g_max + 1):
        chain = SLP.doubling_chain(g, terminal_bit=0)
        visits = [chain.access(i)[1] for i in range(min(chain.length, 512))]
        max_rows.append(
            {
                "g": g,
                "formula_2_pow_g_minus_1": max_slp_expansion(g),
                "chain_length": chain.length,
                "tight": chain.length == max_slp_expansion(g),
                "min_visits": min(visits),
                "max_visits": max(visits),
                "all_visits_eq_g": all(v == g for v in visits),
                "program_bits": chain.program_bits()["program_bits"],
                "program_bits_per_symbol": chain.program_bits()["bits_per_symbol"],
            }
        )

    # Free-terminal convention: if g concatenation rules reference one free
    # terminal symbol, length can reach 2^g, i.e. 2^(g'-1) with g'=g+1 counted
    # symbols.  Off-by-one factor of 2.
    free_terminal_checks = []
    for g_cat in range(1, 7):
        rules = [SLPRule("bit", bit=0)]
        # X0 is a free terminal; counted grammar has g_cat cat rules above it.
        for i in range(1, g_cat + 1):
            rules.append(SLPRule("cat", left=i - 1, right=i - 1))
        counted = SLP(rules, root=g_cat)
        free_terminal_checks.append(
            {
                "counted_cat_symbols": g_cat,
                "counted_total_symbols": g_cat + 1,
                "length": counted.length,
                "equals_2_pow_g_cat": counted.length == (1 << g_cat),
                "equals_counted_max": counted.length == max_slp_expansion(g_cat + 1),
                "free_terminal_max_formula_2_pow_g": 1 << g_cat,
            }
        )

    # Unused rules / non-last root: size is total g, active size k.
    rules = [
        SLPRule("bit", bit=0),
        SLPRule("bit", bit=1),
        SLPRule("cat", left=0, right=1),  # root candidate length 2
    ]
    for i in range(3, 8):
        # irrelevant extra rules including a separate doubling chain
        if i == 3:
            rules.append(SLPRule("cat", left=2, right=2))
        else:
            rules.append(SLPRule("cat", left=i - 1, right=i - 1))
    unused = SLP(rules, root=2)
    unused_info = {
        "total_symbols_g": len(unused.rules),
        "reachable_symbols": len(unused.reachable_nodes()),
        "root_length": unused.length,
        "max_possible_with_total_g": max_slp_expansion(len(unused.rules)),
        "max_possible_with_reachable_k": max_slp_expansion(len(unused.reachable_nodes())),
        "total_g_bound_not_tight": unused.length < max_slp_expansion(len(unused.rules)),
    }

    # Exhaustive access check for all grammars up to g=4.
    checks = 0
    mismatches: list[dict[str, Any]] = []
    max_visits_seen = 0
    for g_max_small in (4,):
        for slp in enumerate_slps_up_to(g_max_small):
            bits = slp.expand()
            # structural node depth (terminal = 1)
            depths = [0] * len(slp.rules)
            for i, rule in enumerate(slp.rules):
                if rule.op == "bit":
                    depths[i] = 1
                else:
                    depths[i] = 1 + max(depths[rule.left], depths[rule.right])
            root_depth = depths[slp.root]
            for pos, want in enumerate(bits):
                got, visits = slp.access(pos)
                checks += 1
                max_visits_seen = max(max_visits_seen, visits)
                if got != want or visits > g_max_small or visits > root_depth:
                    mismatches.append(
                        {
                            "rules": [(r.op, r.bit, r.left, r.right) for r in slp.rules],
                            "pos": pos,
                            "want": want,
                            "got": got,
                            "visits": visits,
                            "root_depth": root_depth,
                        }
                    )

    # Large chain query without expansion.
    big = SLP.doubling_chain(20, terminal_bit=1)
    big_info = {
        "g": 20,
        "length": big.length,
        "first_access": big.access(0),
        "last_access": big.access(big.length - 1),
        "expansion_refused": False,
    }
    try:
        big.expand(max_len=10)
    except ValueError:
        big_info["expansion_refused"] = True

    # Left-fold vs dyadic grammar on a 16-bit word: same string, different depth.
    word = [0, 1] * 8
    left = SLP.from_bits(word)
    dyadic = SLP.dyadic_from_bits(word)
    full = dyadic.expand()
    visits_left = [left.access(i) for i in range(len(word))]
    visits_dyadic = [dyadic.access(i) for i in range(len(word))]
    compare = {
        "left_nodes": len(left.rules),
        "left_max_visits": max(v for _, v in visits_left),
        "dyadic_nodes": len(dyadic.rules),
        "dyadic_max_visits": max(v for _, v in visits_dyadic),
        "same_expansion": left.expand() == dyadic.expand(),
        "visits_below_node_count": max(v for _, v in visits_dyadic) < len(dyadic.rules),
    }

    return {
        "max_length_rows": max_rows,
        "free_terminal_off_by_one": free_terminal_checks,
        "unused_rule_audit": unused_info,
        "exhaustive_access": {
            "grammars": sum(1 for _ in enumerate_slps_up_to(4)),
            "checks": checks,
            "mismatches": mismatches,
            "max_visits": max_visits_seen,
        },
        "large_doubling_chain": big_info,
        "left_fold_vs_dyadic": compare,
        "program_bits_not_bounded_by_g": all(r["program_bits"] > r["g"] for r in max_rows if r["g"] >= 2),
    }


# ---------------------------------------------------------------------------
# Additive CA exact verification and boundaries
# ---------------------------------------------------------------------------


def _apply_coeff_map(coeff: dict[int, int], x: int, width: int) -> int:
    y = 0
    for out_pos in range(width):
        bit = 0
        for off in coeff:
            bit ^= (x >> ((out_pos + off) % width)) & 1
        if bit:
            y |= 1 << out_pos
    return y


def _apply_open_coeffs(offsets: dict[int, int], x: int, width: int) -> int:
    y = 0
    for out_pos in range(width):
        bit = 0
        for off in offsets:
            src = out_pos + off
            if 0 <= src < width:
                bit ^= (x >> src) & 1
        if bit:
            y |= 1 << out_pos
    return y


def additive_formula_audit() -> dict[str, Any]:
    rules = additive_rules()
    # Exhaustive all rows for small widths; deterministic row samples above.
    exhaustive_widths = list(range(1, 9))
    times = list(range(0, 13))
    checks = 0
    mismatches: list[dict[str, Any]] = []
    for rule in rules:
        for N in exhaustive_widths:
            for T in times:
                coeff_map = frobenius_offsets_ring(rule, T, N)
                for x in range(1 << N):
                    want = evolve_ring(rule, x, N, T)
                    got = _apply_coeff_map(coeff_map, x, N)
                    checks += 1
                    if got != want:
                        mismatches.append(
                            {"rule": rule, "N": N, "T": T, "x": x, "want": want, "got": got}
                        )

    # Wider rings deterministic structured rows, times up to 20.
    wide_checks = 0
    wide_mismatches: list[dict[str, Any]] = []
    for rule in rules:
        for N in (9, 11, 13, 16):
            rows = [0, (1 << N) - 1]
            rows += [1 << i for i in range(N)]
            # alternating patterns
            alt = 0
            for i in range(N):
                if i % 2:
                    alt |= 1 << i
            rows.append(alt)
            rows.append(alt ^ ((1 << N) - 1))
            for T in (0, 1, 2, 3, 4, 5, 7, 8, 11, 16, 20):
                coeff_map = frobenius_offsets_ring(rule, T, N)
                for x in rows:
                    want = evolve_ring(rule, x, N, T)
                    got = _apply_coeff_map(coeff_map, x, N)
                    wide_checks += 1
                    if got != want:
                        wide_mismatches.append(
                            {"rule": rule, "N": N, "T": T, "x": x, "want": want, "got": got}
                        )

    # Open boundary (fixed 0 outside): the naive rule of dropping out-of-range
    # final Frobenius offsets fails because finite-boundary shifts do not
    # commute.  Count all mismatches and retain a bounded sample.
    open_checks = 0
    open_mismatch_count = 0
    open_mismatches: list[dict[str, Any]] = []
    for rule in rules:
        for N in range(1, 9):
            for T in range(0, 7):
                offsets = frobenius_offsets(rule, T)
                for x in range(1 << N):
                    want = evolve_open_zero(rule, x, N, T)
                    got = _apply_open_coeffs(offsets, x, N)
                    open_checks += 1
                    if got != want:
                        open_mismatch_count += 1
                        if len(open_mismatches) < 64:
                            open_mismatches.append(
                                {"rule": rule, "N": N, "T": T, "x": x, "want": want, "got": got}
                            )

    # Degenerate rings N=1,2.
    degenerate = []
    for N in (1, 2):
        for rule in rules:
            row = []
            for T in range(0, 9):
                cm = frobenius_offsets_ring(rule, T, N)
                row.append((T, sorted(cm.keys())))
            degenerate.append({"N": N, "rule": rule, "maps": row})

    # Ring collision/cancellation table at dyadic time T=8, width 8.
    collision_table = []
    for rule in rules:
        T = 8
        cm = frobenius_offsets_ring(rule, T, 8)
        direct_zero = all(evolve_ring(rule, x, 8, T) == 0 for x in range(256))
        direct_identity = all(evolve_ring(rule, x, 8, T) == x for x in range(256))
        collision_table.append(
            {
                "rule": rule,
                "N": 8,
                "T": T,
                "coefficient_map": sorted(cm.keys()),
                "is_zero_map": direct_zero,
                "is_identity_map": direct_identity,
                "raw_frobenius_term_count": 0
                if T == 0
                else len(linear_taps(rule)) ** bin(T).count("1"),
            }
        )

    # Non-dyadic/boundary support counts on a wide ring N=256 > 2T for T<=31.
    support_rows = []
    for T in range(0, 32):
        offs = frobenius_offsets_ring(90, T, 256)
        support_rows.append(
            {
                "T": T,
                "popcount": bin(T).count("1"),
                "binary_length": max(1, T.bit_length()),
                "formula_2_pow_popcount": 1 << bin(T).count("1"),
                "ring_support": len(offs),
            }
        )

    # All-ones times T=2^L-1 give support T+1=2^L on wide ring.
    all_ones_rows = []
    for L in range(1, 13):
        T = (1 << L) - 1
        N = 1 << (L + 2)  # > 2T
        offs = frobenius_offsets_ring(90, T, N)
        all_ones_rows.append(
            {
                "L": L,
                "T": T,
                "N": N,
                "binary_length_of_T": T.bit_length(),
                "support": len(offs),
                "equals_2_pow_L": len(offs) == (1 << L),
                "equals_T_plus_1": len(offs) == T + 1,
            }
        )

    return {
        "additive_rules": rules,
        "exhaustive": {
            "widths": exhaustive_widths,
            "times": times,
            "checks": checks,
            "mismatches": mismatches,
        },
        "wide_structured": {"checks": wide_checks, "mismatches": wide_mismatches},
        "open_boundary_naive_truncation": {
            "checks": open_checks,
            "mismatches_sample": open_mismatches,
            "mismatch_count": open_mismatch_count,
            "first_counterexample": open_mismatches[0] if open_mismatches else None,
            "note": "Dropping out-of-range final offsets fails for a fixed-zero open boundary: finite shifts do not commute at the edge, so Frobenius factorization (L+R)^(2^k)=L^(2^k)+R^(2^k) fails. Ring modulo shifts commute and were verified separately.",
        },
        "degenerate_rings": degenerate,
        "ring_collision_at_N8_T8": collision_table,
        "rule90_support_N256_T0_31": support_rows,
        "rule90_all_ones_T_support": all_ones_rows,
    }


def huge_binary_time_audit() -> dict[str, Any]:
    """Handle T with large binary value on small rings via polynomial exponentiation."""
    rows = []
    for rule in additive_rules():
        for N in (3, 4, 5, 6, 8):
            for T in (1 << 20, (1 << 20) - 1, (1 << 20) + 1, 3 * (1 << 20)):
                coeffs = frobenius_poly_pow_ring(rule, T, N)
                # Check on structured rows against direct cycle reduction of the
                # finite linear map (state space 2^N <= 256).
                rows_sample = [0, (1 << N) - 1] + [1 << i for i in range(N)]
                # Compute exact cycle period from the identity state by direct
                # evolution; linear rule orbit length divides global period.
                # Build global map orbit over all 2^N states for period/offset.
                # For each row, reduce T using the map's own orbit cycle.
                ok = True
                for x in rows_sample:
                    got = _apply_coeff_map(coeffs, x, N)
                    # direct orbit detection on this specific x
                    seen = {}
                    cur = x
                    t = 0
                    while cur not in seen:
                        seen[cur] = t
                        cur = evolve_ring(rule, cur, N, 1)
                        t += 1
                    cycle_start = seen[cur]
                    cycle_len = t - cycle_start
                    if T < cycle_start:
                        steps = T
                    else:
                        steps = cycle_start + (T - cycle_start) % cycle_len
                    want = x
                    for _ in range(steps):
                        want = evolve_ring(rule, want, N, 1)
                    if got != want:
                        ok = False
                        break
                rows.append(
                    {
                        "rule": rule,
                        "N": N,
                        "T": str(T),
                        "T_binary_bits": T.bit_length(),
                        "support": len(coeffs),
                        "coefficients": sorted(coeffs.keys()),
                        "ok": ok,
                    }
                )
    return {"rows": rows, "mismatches": [r for r in rows if not r["ok"]]}


# ---------------------------------------------------------------------------
# Query counts, generic cone and Frobenius support scaling
# ---------------------------------------------------------------------------


def periodic_grammar(block: Sequence[int], doublings: int) -> SLP:
    base = SLP.from_bits(block)
    rules = list(base.rules)
    root = base.root
    for _ in range(doublings):
        rules.append(SLPRule("cat", left=root, right=root))
        root = len(rules) - 1
    return SLP(rules, root=root)


def frobenius_slp_query_audit() -> dict[str, Any]:
    """Exact access/visit counts when evaluating Rule 90 through its offsets."""
    rows = []
    # Periodic (01) grammar of lengths 2^m for m=3..10.
    for m in range(3, 11):
        slp = periodic_grammar((0, 1), m - 1)  # length 2^m
        N = slp.length
        word = slp.expand()
        # Witness times: dyadic, non-dyadic, all-ones.
        for T in (0, 1, 2, 3, 5, 7, 15, 31):
            offs = frobenius_offsets_ring(90, T, N)
            base_queries = len(offs)
            # Evaluate cell i=0 and 17 (in range) via independent access calls;
            # query algorithm evaluates every offset term.
            visited_by_pos = {}
            mismatch = 0
            for i in (0, min(17, N - 1)):
                val = 0
                total_visits = 0
                for off in offs:
                    p = (i + off) % N
                    bit, visits = slp.access(p)
                    val ^= bit
                    total_visits += visits
                want = (evolve_ring(90, sum(b << k for k, b in enumerate(word)), N, T) >> i) & 1
                if val != want:
                    mismatch += 1
                visited_by_pos[f"i{i}"] = {"value": val, "total_visits": total_visits}
            rows.append(
                {
                    "m": m,
                    "N": N,
                    "g": len(slp.rules),
                    "T": T,
                    "binary_length_T": max(1, T.bit_length()),
                    "popcount_T": bin(T).count("1"),
                    "base_access_queries": base_queries,
                    "expected_2_pow_popcount": 1 << bin(T).count("1"),
                    "mismatches": mismatch,
                    "positions": visited_by_pos,
                }
            )

    # Support scaling at wide ring N=4096 for T=2^L-1, fixed grammar length.
    scaling = []
    for L in range(1, 11):
        T = (1 << L) - 1
        offs = frobenius_offsets_ring(90, T, 4096)
        scaling.append(
            {
                "L": L,
                "T": T,
                "binary_length_T": L,
                "support": len(offs),
                "support_times_L": len(offs) * L,
                "equals_2_pow_L": len(offs) == (1 << L),
            }
        )

    # Minimum gap between support offsets for sparse-bit T (barrier to a small
    # interval/prefix-parity decomposition).  Wide ring avoids collisions.
    sparse_gap_rows = []
    for bits in ([0, 4, 8], [0, 5, 10], [0, 1, 4, 8]):
        T = sum(1 << b for b in bits)
        offs = sorted(frobenius_offsets(90, T))
        gaps = [offs[i + 1] - offs[i] for i in range(len(offs) - 1)]
        sparse_gap_rows.append(
            {
                "set_bits": bits,
                "T": T,
                "support": len(offs),
                "offsets": offs,
                "min_abs_gap": min(gaps) if gaps else None,
                "span": offs[-1] - offs[0] if offs else 0,
                "described_as_affine_progression": len(set(gaps)) <= 1,
            }
        )

    return {"rows": rows, "support_scaling": scaling, "sparse_gap_rows": sparse_gap_rows}


def boundary_model_audit() -> dict[str, Any]:
    """Infinite zero-background line vs finite fixed-zero open block.

    Rule 15 (affine complement of the left shift) maps an all-zero infinite
    line to all ones in one step and back to all zeros in two steps; a finite
    fixed-zero open block instead has fixed outside zeros, so its cell 0 stays
    one.  This is a minimal exact separation of two boundary conventions that
    both look like 'zero outside the initial row'.
    """
    rule = 15
    open_rows = []
    for T in range(0, 5):
        state = evolve_open_zero(rule, 0, 1, T)
        open_rows.append({"T": T, "cell0": state & 1})
    inf_rows = []
    for T in range(0, 5):
        # Exact shrinking light cone around target 0 from an infinite zero row.
        arr = [0] * (2 * T + 1)
        for _ in range(T):
            arr = [
                (rule >> (4 * arr[k - 1] + 2 * arr[k] + arr[k + 1])) & 1
                for k in range(1, len(arr) - 1)
            ]
        inf_rows.append({"T": T, "cell0": arr[0]})
    mismatch_ps = []
    for a, b in zip(open_rows, inf_rows):
        if a["cell0"] != b["cell0"]:
            mismatch_ps.append({"T": a["T"], "open_fixed_zero": a["cell0"], "infinite_zero_bg": b["cell0"]})
    return {
        "rule": rule,
        "word_N1": [0],
        "open_fixed_zero_rows": open_rows,
        "infinite_zero_background_rows": inf_rows,
        "first_difference": mismatch_ps[0] if mismatch_ps else None,
        "differences": mismatch_ps,
        "not_same_boundary": bool(mismatch_ps),
    }


def closed_form_and_support_audit() -> dict[str, Any]:
    """Verify trivial closed forms and the all-ones dense-additive support family."""
    closed_rows = []
    closed_checks = 0
    closed_mismatches: list[dict[str, Any]] = []
    for N in range(1, 9):
        mask = (1 << N) - 1
        for x in range(1 << N):
            for T in range(0, 9):
                for rule in (0, 51, 128, 170, 204, 240, 255):
                    y = evolve_ring(rule, x, N, T)
                    for i in range(N):
                        got = (y >> i) & 1
                        if rule == 0:
                            want = ((x >> i) & 1) if T == 0 else 0
                        elif rule == 255:
                            want = ((x >> i) & 1) if T == 0 else 1
                        elif rule == 51:
                            want = ((x >> i) & 1) ^ (T & 1)
                        elif rule == 170:
                            want = (x >> ((i + T) % N)) & 1
                        elif rule == 204:
                            want = (x >> i) & 1
                        elif rule == 240:
                            want = (x >> ((i - T) % N)) & 1
                        else:  # rule 128 AND-cone
                            if 2 * T + 1 >= N:
                                want = 1 if x == mask else 0
                            else:
                                want = 1
                                for d in range(-T, T + 1):
                                    if not ((x >> ((i + d) % N)) & 1):
                                        want = 0
                                        break
                        closed_checks += 1
                        if got != want:
                            if len(closed_mismatches) < 32:
                                closed_mismatches.append(
                                    {"rule": rule, "N": N, "T": T, "x": x, "i": i, "want": want, "got": got}
                                )
    # rule128 all-ones and all-zero states are both fixed: not nilpotent.
    rule128_fixed = {
        "all_zero_fixed": all(evolve_ring(128, 0, N, 1) == 0 for N in range(1, 9)),
        "all_one_fixed": all(evolve_ring(128, (1 << N) - 1, N, 1) == (1 << N) - 1 for N in range(1, 9)),
    }

    dense_rows = []
    expected_150 = [3, 5, 11, 21, 43, 85, 171, 341, 683, 1365]
    for k in range(1, 11):
        N = 3 * (1 << k)
        T = (1 << k) - 1
        row = {"k": k, "N": N, "T": T, "2T_less_N": 2 * T < N}
        for rule in (60, 90, 102, 150):
            offs = frobenius_offsets_ring(rule, T, N)
            row[f"rule{rule}_support"] = len(offs)
        row["expected_2_pow_k"] = 1 << k
        row["rules_60_90_102_eq_T_plus_1"] = all(
            row[f"rule{r}_support"] == T + 1 for r in (60, 90, 102)
        )
        row["rule150_matches_sequence"] = row["rule150_support"] == expected_150[k - 1]
        dense_rows.append(row)

    return {
        "closed_form": {
            "rules": [0, 51, 128, 170, 204, 240, 255],
            "widths": list(range(1, 9)),
            "times": list(range(0, 9)),
            "checks": closed_checks,
            "mismatches": closed_mismatches,
        },
        "rule128_fixed_states": rule128_fixed,
        "rule128_not_nilpotent": rule128_fixed["all_one_fixed"],
        "dense_support_family": {
            "rows": dense_rows,
            "all_60_90_102_T_plus_1": all(r["rules_60_90_102_eq_T_plus_1"] for r in dense_rows),
            "rule150_expected_sequence": expected_150,
            "all_rule150_match": all(r["rule150_matches_sequence"] for r in dense_rows),
        },
    }


def causal_cone_all_rules_audit() -> dict[str, Any]:
    """Memorized cone base-query/rule-eval counts and values for all 256 rules."""
    rows_checked = 0
    mismatches = []
    for N in range(1, 7):
        for rule in range(256):
            for T in range(0, 4):
                for target in range(N):
                    memo: set[tuple[int, int]] = set()
                    rule_evals = 0

                    def rec(time: int, pos: int) -> None:
                        nonlocal rule_evals
                        key = (time, pos % N)
                        if key in memo:
                            return
                        memo.add(key)
                        if time == 0:
                            return
                        rule_evals += 1
                        for d in (-1, 0, 1):
                            rec(time - 1, pos + d)

                    rec(T, target)
                    base_positions = {pos for (time, pos) in memo if time == 0}
                    expect_base = min(N, 2 * T + 1)
                    expect_evals = sum(min(N, 2 * r + 1) for r in range(T))
                    # Verify count formulas and values on every input row for N<=4,
                    # and on zero/all-one/single-one rows for larger N.
                    sample_rows = (
                        list(range(1 << N))
                        if N <= 4
                        else [0, (1 << N) - 1] + [1 << j for j in range(N)]
                    )
                    for x in sample_rows:
                        val_memo: dict[tuple[int, int], int] = {}

                        def value(time: int, pos: int) -> int:
                            key = (time, pos % N)
                            if key in val_memo:
                                return val_memo[key]
                            if time == 0:
                                res = (x >> (pos % N)) & 1
                            else:
                                res = rule_bit_from_table(
                                    rule,
                                    value(time - 1, pos - 1),
                                    value(time - 1, pos),
                                    value(time - 1, pos + 1),
                                )
                            val_memo[key] = res
                            return res

                        got = value(T, target)
                        want = (evolve_ring(rule, x, N, T) >> target) & 1
                        if got != want:
                            mismatches.append(
                                {"N": N, "rule": rule, "T": T, "target": target, "x": x, "got": got, "want": want}
                            )
                            break
                    if (
                        len(base_positions) != expect_base
                        or rule_evals != expect_evals
                    ):
                        mismatches.append(
                            {
                                "N": N,
                                "rule": rule,
                                "T": T,
                                "target": target,
                                "base": len(base_positions),
                                "expected_base": expect_base,
                                "evals": rule_evals,
                                "expected_evals": expect_evals,
                            }
                        )
                    rows_checked += 1
    return {
        "rows_checked": rows_checked,
        "mismatches": mismatches,
        "all_ok": not mismatches,
    }


def rule_bit_from_table(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def causal_cone_audit() -> dict[str, Any]:
    """Exact base-query and rule-evaluation counts for memoized cone recursion."""
    rows = []
    for N in (8, 16):
        for rule in (30, 90, 110, 150):
            for T in range(1, 8):
                # Count distinct memoized (time, position) evaluations needed for
                # target i=0 by symbolic backward recursion.
                memo = set()
                rule_evals = 0

                def rec(time: int, pos: int) -> None:
                    nonlocal rule_evals
                    key = (time, pos % N)
                    if key in memo:
                        return
                    memo.add(key)
                    if time == 0:
                        return
                    rule_evals += 1
                    for d in (-1, 0, 1):
                        rec(time - 1, pos + d)

                rec(T, 0)
                base_positions = {pos for (time, pos) in memo if time == 0}
                expect_base = min(N, 2 * T + 1)
                expect_evals = sum(min(N, 2 * r + 1) for r in range(T))
                # Value cross-check against explicit simulation for deterministic
                # sample rows (all ring rows for N=8).
                value_ok = True
                for x in (range(1 << N) if N == 8 else [0, 1, (1 << N) - 1, 0xAAAA & ((1 << N) - 1)]):
                    memo_val = {}

                    def val(time: int, pos: int) -> int:
                        key = (time, pos % N)
                        if key in memo_val:
                            return memo_val[key]
                        if time == 0:
                            res = (x >> (pos % N)) & 1
                        else:
                            l = val(time - 1, pos - 1)
                            c = val(time - 1, pos)
                            h = val(time - 1, pos + 1)
                            res = (rule >> (4 * l + 2 * c + h)) & 1
                        memo_val[key] = res
                        return res

                    got = val(T, 0)
                    want = (evolve_ring(rule, x, N, T) >> 0) & 1
                    if got != want:
                        value_ok = False
                        break
                rows.append(
                    {
                        "N": N,
                        "rule": rule,
                        "T": T,
                        "distinct_base_queries": len(base_positions),
                        "expected_base": expect_base,
                        "rule_evals": rule_evals,
                        "expected_rule_evals": expect_evals,
                        "matches_formula": len(base_positions) == expect_base and rule_evals == expect_evals,
                        "value_ok": value_ok,
                    }
                )
    return {"rows": rows, "all_ok": all(r["matches_formula"] and r["value_ok"] for r in rows)}
