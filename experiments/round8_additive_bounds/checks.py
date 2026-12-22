"""Exact bounded verification batteries for Round 8 lane A3.

All checks are exact integer / GF(2) / Boolean computations on finite,
declared instances.  They are supporting evidence for the proofs in notes.md,
not a substitute for the asymptotic reductions and lower bounds.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, List, Sequence, Tuple

from . import core as c


class _Counter:
    def __init__(self) -> None:
        self.checks = 0
        self.failures = 0
        self.failure_examples: List[str] = []

    def check(self, cond: bool, label: str) -> None:
        self.checks += 1
        if not cond:
            self.failures += 1
            if len(self.failure_examples) < 10:
                self.failure_examples.append(label)


def _lcg_words(seed: int, count: int, max_n: int = 8) -> List[Tuple[int, ...]]:
    x = seed
    words: List[Tuple[int, ...]] = []
    for idx in range(count):
        n = 2 + (idx % (max_n - 1))
        x = (1103515245 * x + 12345) & 0x7FFFFFFF
        words.append(tuple(((x >> (i * 3 + 1)) & 1) for i in range(n)))
    return words


# ---------------------------------------------------------------------------
# 1. Rule equivalences and affine reduction
# ---------------------------------------------------------------------------


def check_rule_equivalence_battery() -> Dict[str, Any]:
    cnt = _Counter()
    # Exhaustive small words / ring and line targets.
    for N in range(1, 6):
        for word in product((0, 1), repeat=N):
            for T in range(0, 5):
                # Direct simulation caches per rule/time.
                line_vals = {
                    r: c.simulate_word(word, r, T, "line") for r in (60, 90, 102)
                }
                line2 = {
                    r: c.simulate_word(word, r, 2 * T, "line") for r in (60, 90)
                }
                m = T // 2
                line_m90 = (
                    line_vals[90]
                    if m == T
                    else c.simulate_word(word, 90, m, "line")
                )
                ring_vals = {
                    r: c.simulate_word(word, r, T, "ring") for r in (60, 90, 102)
                }
                ring2 = {
                    r: c.simulate_word(word, r, 2 * T, "ring") for r in (60, 90)
                }
                ring_m90 = (
                    ring_vals[90]
                    if m == T
                    else c.simulate_word(word, 90, m, "ring")
                )
                for i in range(-1, N + 2):
                    # Rule 102 = Rule 60 shifted target (line).
                    l102 = line_vals[102].get(i, 0)
                    l60_shift = line_vals[60].get(i + T, 0)
                    cnt.check(l102 == l60_shift, f"102=60shift line {N} {word} {T} {i}")
                    # Rule 60 = Rule 102 at target i-T.
                    l60 = line_vals[60].get(i, 0)
                    l102_back = line_vals[102].get(i - T, 0)
                    cnt.check(l60 == l102_back, f"60=102back line {N} {word} {T} {i}")
                    # Rule 90 = Rule 60 at time 2T, target i+T.
                    l90 = line_vals[90].get(i, 0)
                    l60_2t = line2[60].get(i + T, 0)
                    cnt.check(l90 == l60_2t, f"90=60double line {N} {word} {T} {i}")
                    # Rule 60 from at most two Rule 90 queries.
                    if T % 2 == 0:
                        cand = line_m90.get(i - m, 0)
                    else:
                        cand = line_m90.get(i - m, 0) ^ line_m90.get(i - m - 1, 0)
                    cnt.check(cand == l60, f"60via90 line {N} {word} {T} {i}")
                for i in range(N):
                    r102 = ring_vals[102][i]
                    r60s = ring_vals[60][(i + T) % N]
                    cnt.check(r102 == r60s, f"102=60shift ring {N} {word} {T} {i}")
                    r60 = ring_vals[60][i]
                    r102b = ring_vals[102][(i - T) % N]
                    cnt.check(r60 == r102b, f"60=102back ring {N} {word} {T} {i}")
                    r90 = ring_vals[90][i]
                    r60_2t = ring2[60][(i + T) % N]
                    cnt.check(r90 == r60_2t, f"90=60double ring {N} {word} {T} {i}")
                    if T % 2 == 0:
                        cand = ring_m90[(i - m) % N]
                    else:
                        cand = ring_m90[(i - m) % N] ^ ring_m90[(i - m - 1) % N]
                    cnt.check(cand == r60, f"60via90 ring {N} {word} {T} {i}")
    # Affine complement reduction: f = linear part XOR known accumulated offset.
    for N in range(1, 5):
        for word in product((0, 1), repeat=N):
            for T in range(0, 4):
                for rule in c.AFFINE_RULES:
                    lin = c.linear_part_rule(rule)
                    const = 0
                    if c.affine_constant_term(rule):
                        const = c.affine_accumulation(T, c.polynomial_terms(lin))
                    for i in range(N):
                        got_ring = c.simulate_word(word, rule, T, "ring")[i]
                        base_ring = c.simulate_word(word, lin, T, "ring")[i]
                        cnt.check(
                            got_ring == (base_ring ^ const),
                            f"affine ring {rule} {N} {word} {T} {i}",
                        )
                    # Line at a small target window for interior positions.
                    if N <= 3:
                        line_aff = c.simulate_word(word, rule, T, "line")
                        line_lin = c.simulate_word(word, lin, T, "line")
                        for i in range(N):
                            cnt.check(
                                line_aff.get(i, 0)
                                == (line_lin.get(i, 0) ^ const),
                                f"affine line {rule} {N} {word} {T} {i}",
                            )
    # Open-boundary counterexamples for two-sided identities (both targets
    # remain inside the block).
    w_open_90 = (1, 0, 0)
    cnt.check(
        c.predict_word(w_open_90, 90, 2, 0, "open") == 1
        and c.predict_word(w_open_90, 60, 4, 2, "open") == 0,
        "open 90=60double witness",
    )
    cnt.check(
        c.predict_word((1, 0, 0), 60, 4, 2, "open") == 0
        and c.predict_word((1, 0, 0), 90, 2, 0, "open") == 1,
        "open 60via90 even witness",
    )
    cnt.check(
        c.predict_word((1, 0, 0, 0), 60, 5, 3, "open") == 0
        and (
            c.predict_word((1, 0, 0, 0), 90, 2, 1, "open")
            ^ c.predict_word((1, 0, 0, 0), 90, 2, 0, "open")
        )
        == 1,
        "open 60via90 odd witness",
    )
    return {
        "checks": cnt.checks,
        "failures": cnt.failures,
        "failure_examples": cnt.failure_examples,
    }


# ---------------------------------------------------------------------------
# 2. Support structure, exact query complexity, and closed forms
# ---------------------------------------------------------------------------


def check_support_structural_battery() -> Dict[str, Any]:
    cnt = _Counter()
    for T in range(0, 64):
        subs = c.submasks(T)
        s60 = sorted(subs)
        s102 = sorted(-s for s in subs)
        s90 = sorted(2 * s - T for s in subs)
        cnt.check(
            c.frobenius_support_offsets(60, T) == s60,
            f"support60 {T}",
        )
        cnt.check(
            c.frobenius_support_offsets(102, T) == s102,
            f"support102 {T}",
        )
        cnt.check(
            c.frobenius_support_offsets(90, T) == s90,
            f"support90 {T}",
        )
        rho, blocks = c.rule60_support_blocks(T)
        union = set()
        for lo, hi in blocks:
            union.update(range(lo, hi + 1))
        cnt.check(union == set(s60), f"blocks60 {T}")
        cnt.check(len(blocks) == (1 << (bin(T).count("1"))) >> rho if rho else len(blocks) == (1 << bin(T).count("1")), f"block count {T}")
        # Rule 90 stride-2 blocks reconstructed from submask blocks.
        exp90 = set()
        for lo, hi in blocks:
            for s in range(lo, hi + 1):
                exp90.add(2 * s - T)
        cnt.check(exp90 == set(s90), f"blocks90 {T}")
    # Rule 150: Frobenius binary product vs direct one-step convolution.
    for T in range(0, 26):
        direct = {0}
        for _ in range(T):
            nxt = set()
            for e in direct:
                for d in (-1, 0, 1):
                    v = e + d
                    if v in nxt:
                        nxt.remove(v)
                    else:
                        nxt.add(v)
            direct = nxt
        cnt.check(
            set(c.frobenius_support_offsets(150, T)) == direct,
            f"support150 direct {T}",
        )
    # Rule 150 all-ones and power-of-two formulas.
    for k in range(1, 9):
        T = (1 << k) - 1
        zeros = c._rule150_zero_e_set(k)
        f = set(c.frobenius_support_offsets(150, T))
        expected = {e - T for e in range(0, 2 * T + 1) if e not in zeros}
        cnt.check(f == expected, f"rule150 all-ones support {k}")
        cnt.check(
            len(f) == c.rule150_all_ones_support_size(k),
            f"rule150 all-ones size {k}",
        )
        if k <= 7:
            for e in range(0, 2 * T + 1):
                cnt.check((e - T in f) == (e not in zeros), f"rule150 zero class {k} {e}")
    for k in range(0, 8):
        T = 1 << k
        f = set(c.frobenius_support_offsets(150, T))
        cnt.check(f == {-T, 0, T}, f"rule150 power-two {k}")
    # Monomial / zero rules.
    for T in range(0, 21):
        cnt.check(c.wide_row_support_size(170, T) == 1, f"r170 size {T}")
        cnt.check(c.wide_row_support_size(204, T) == 1, f"r204 size {T}")
        cnt.check(c.wide_row_support_size(240, T) == 1, f"r240 size {T}")
        cnt.check(c.wide_row_support_size(0, T) == (1 if T == 0 else 0), f"r0 size {T}")
    # Ring cancellation / period fixtures.
    for T in range(4, 9):
        cnt.check(
            c.frobenius_support_offsets(90, T, modulus=8) == [],
            f"rule90 nilpotent N8 T{T}",
        )
    cnt.check(c.frobenius_support_offsets(102, 8, modulus=8) == [], "rule102 nilpotent N8 T8")
    cnt.check(c.frobenius_support_offsets(60, 8, modulus=8) == [], "rule60 nilpotent N8 T8")
    for T in range(0, 13):
        cnt.check(
            c.frobenius_support_offsets(150, T, modulus=8)
            == c.frobenius_support_offsets(150, T % 4, modulus=8),
            f"rule150 period N8 T{T}",
        )
    for T in range(8, 13):
        cnt.check(
            c.frobenius_support_offsets(90, T, modulus=16) == [],
            f"rule90 nilpotent N16 T{T}",
        )
    # Wide-row formula fixtures.
    for rule in (60, 90, 102):
        for T in (7, 255, 1023):
            cnt.check(
                c.wide_row_support_size(rule, T) == (1 << bin(T).count("1")),
                f"wide formula r{rule} T{T}",
            )
    for T in (7, 255, 1023):
        k = T.bit_length()
        cnt.check(
            c.wide_row_support_size(150, T) == c.rule150_all_ones_support_size(k),
            f"wide rule150 T{T}",
        )
    # Exact Model-Q query complexity equals support cells; verify against
    # brute decision-tree depth on small instances.
    for N in range(1, 5):
        for rule in (60, 90, 102, 150):
            for T in range(0, 3):
                for i in range(N):
                    cells = c.mask_cells(rule, T, i, N, "line")
                    table, nvars = c.additive_truth_table_local(rule, T, i, N, "line")
                    depth = c.exact_decision_tree_depth_truth_table(table, nvars)
                    expected_depth = len(cells)
                    cnt.check(
                        depth == expected_depth,
                        f"decision depth r{rule} N{N} T{T} i{i}",
                    )
    # T=0 random access mask identity.
    for rule in (60, 90, 102, 150):
        for N in (3, 5, 8):
            for i in range(N):
                cnt.check(
                    c.mask_cells(rule, 0, i, N, "line") == (i,),
                    f"T0 mask r{rule} N{N} i{i}",
                )
    return {
        "checks": cnt.checks,
        "failures": cnt.failures,
        "failure_examples": cnt.failure_examples,
    }


# ---------------------------------------------------------------------------
# 3. Model-S algorithms (interval / residue) on small and structured inputs
# ---------------------------------------------------------------------------


def check_model_s_algorithms_battery() -> Dict[str, Any]:
    cnt = _Counter()
    words = _lcg_words(12345, 18, max_n=8)
    # Also include explicit periodic / delta / all-ones words.
    explicit = [
        (0,),
        (1,),
        (0, 1),
        (1, 0, 1),
        (0, 1, 1, 0, 1),
        (1, 1, 1, 1, 1, 1),
        (1, 0, 0, 0, 0, 0, 0, 1),
    ]
    all_words = explicit + words
    for word in all_words:
        N = len(word)
        slp = c.slp_from_word(word)
        for T in range(0, 6):
            for i in range(N):
                for rule, fn in (
                    (60, c.predict_rule60_interval),
                    (90, c.predict_rule90_interval),
                    (102, c.predict_rule102_interval),
                ):
                    got = fn(slp, T, i, "ring")["bit"]
                    exp = c.predict_word(word, rule, T, i, "ring")
                    cnt.check(got == exp, f"ring r{rule} N{N} T{T} i{i} {word}")
                for rule, fn in (
                    (60, c.predict_rule60_interval),
                    (90, c.predict_rule90_interval),
                    (102, c.predict_rule102_interval),
                ):
                    got = fn(slp, T, i, "line")["bit"]
                    exp = c.predict_word(word, rule, T, i, "line")
                    cnt.check(got == exp, f"line r{rule} N{N} T{T} i{i} {word}")
                # Open model when the backward cone is inside.
                if c._cone_inside(60, T, i, N):
                    got = c.predict_rule60_interval(slp, T, i, "open")["bit"]
                    exp = c.predict_word(word, 60, T, i, "open")
                    cnt.check(got == exp, f"open r60 N{N} T{T} i{i}")
                if c._cone_inside(90, T, i, N):
                    got = c.predict_rule90_interval(slp, T, i, "open")["bit"]
                    exp = c.predict_word(word, 90, T, i, "open")
                    cnt.check(got == exp, f"open r90 N{N} T{T} i{i}")
                if c._cone_inside(102, T, i, N):
                    got = c.predict_rule102_interval(slp, T, i, "open")["bit"]
                    exp = c.predict_word(word, 102, T, i, "open")
                    cnt.check(got == exp, f"open r102 N{N} T{T} i{i}")
    # Rule 150 all-ones line and dyadic ring, all small targets.
    for k in range(1, 5):
        T = (1 << k) - 1
        for word in [w for w in all_words if len(w) in (4, 8)]:
            N = len(word)
            slp = c.slp_from_word(word)
            for i in range(-1, N + 2):
                got = c.predict_rule150_all_ones_line(slp, k, i, "line")["bit"]
                exp = c.predict_word(word, 150, T, i, "line")
                cnt.check(got == exp, f"r150 allones line k{k} N{N} i{i} {word}")
            for i in range(N):
                got = c.predict_rule150_all_ones_line(slp, k, i, "ring")["bit"]
                exp = c.predict_word(word, 150, T, i, "ring")
                cnt.check(got == exp, f"r150 allones ring k{k} N{N} i{i} {word}")
    # Rule 150 power-of-two predictor.
    for k in range(0, 4):
        T = 1 << k
        for word in [w for w in all_words if len(w) == 8][:4]:
            slp = c.slp_from_word(word)
            for i in range(8):
                got = c.predict_rule150_power_two(slp, k, i, "line")["bit"]
                exp = c.predict_word(word, 150, T, i, "line")
                cnt.check(got == exp, f"r150 pow2 line k{k} i{i}")
                got = c.predict_rule150_power_two(slp, k, i, "ring")["bit"]
                exp = c.predict_word(word, 150, T, i, "ring")
                cnt.check(got == exp, f"r150 pow2 ring k{k} i{i}")
    # Huge/structured horizons: all-ones T=2^8-1 and trailing-ones-zero T.
    huge_rows = []
    for word in [(0, 1, 1, 0, 1) * 6 + (0, 1), tuple((i * 7 + 3) & 1 for i in range(32))]:
        N = len(word)
        slp = c.slp_from_word(word)
        for model in ("line", "ring"):
            for i in (0, N // 3, N - 1):
                T = 255
                res60 = c.predict_rule60_interval(slp, T, i, model)
                exp60 = c.predict_rule_via_support_on_slp(
                    slp, 60, T, i, modulus=N if model == "ring" else None
                )["bit"]
                cnt.check(res60["bit"] == exp60, f"huge r60 {model} i{i}")
                cnt.check(res60["blocks"] == 1, f"huge r60 blocks {model} i{i}")
                res150 = c.predict_rule150_all_ones_line(slp, 8, i, model)
                exp150 = c.predict_rule_via_support_on_slp(
                    slp, 150, T, i, modulus=N if model == "ring" else None
                )["bit"]
                cnt.check(res150["bit"] == exp150, f"huge r150 {model} i{i}")
        huge_rows.append(
            {
                "N": N,
                "T": 255,
                "support_60": 256,
                "support_150": 341,
                "blocks_60": 1,
            }
        )
    # Trailing-ones-zero T = 15 * 2^5 = 480: 16 blocks = full support.
    T = 480
    rho, blocks = c.rule60_support_blocks(T)
    cnt.check(rho == 0 and len(blocks) == 16, "trailing-zero blocks count")
    cnt.check(len(blocks) == c.wide_row_support_size(60, T), "trailing-zero blocks=size")
    word = tuple((i * 5 + 1) & 1 for i in range(32))
    slp = c.slp_from_word(word)
    for i in (0, 7, 31):
        got = c.predict_rule60_interval(slp, T, i, "line")["bit"]
        exp = c.predict_rule_via_support_on_slp(slp, 60, T, i, modulus=None)["bit"]
        cnt.check(got == exp, f"trailing-zero prediction i{i}")
    # Cost comparison: Model-S visits vs Model-Q support size at all-ones T.
    N = 32
    word = tuple((i * 11 + 5) & 1 for i in range(N))
    slp = c.slp_from_word(word)
    k = 6
    T = (1 << k) - 1
    r60 = c.predict_rule60_interval(slp, T, 16, "line")
    r150 = c.predict_rule150_all_ones_line(slp, k, 16, "line")
    support60 = c.rule150_all_ones_support_size(k)  # not used; compute exact
    support60 = c.wide_row_support_size(60, T)
    support150 = c.wide_row_support_size(150, T)
    cnt.check(r60["blocks"] == 1 and r60["summary_visits"] < support60, "r60 separation cost")
    cnt.check(r150["summary_visits"] < support150, "r150 separation cost")
    cost_example = {
        "N": N,
        "T": T,
        "support60": support60,
        "support150": support150,
        "visits60": r60["summary_visits"],
        "visits150": r150["summary_visits"],
        "blocks60": r60["blocks"],
    }
    return {
        "checks": cnt.checks,
        "failures": cnt.failures,
        "failure_examples": cnt.failure_examples,
        "huge_rows": huge_rows,
        "cost_example": cost_example,
    }


# ---------------------------------------------------------------------------
# 4. Hardness reduction: ⊕3SAT -> ⊕SubsetSum -> Rule 60/90/102
# ---------------------------------------------------------------------------


def check_hardness_reduction_battery() -> Dict[str, Any]:
    cnt = _Counter()
    # 4a. CNF -> Subset Sum parsimonious parity (bounded deterministic tests).
    clause_pool = [
        ((0, 1),),
        ((0, -1),),
        ((1, 1),),
        ((1, -1),),
        ((0, 1), (1, 1)),
        ((0, 1), (1, -1)),
        ((0, -1), (1, 1)),
        ((0, -1), (1, -1)),
    ]
    tested_cnfs = 0
    for m in range(0, 3):
        for combo in product(range(len(clause_pool)), repeat=m):
            clauses = [list(clause_pool[idx]) for idx in combo]
            weights, target = c.cnf_to_subset_sum(2, clauses)
            sp = c.sat_parity_bruteforce(2, clauses)
            ss = c.subset_sum_parity_bruteforce(weights, target)
            cnt.check(sp == ss, f"cnf gadget {clauses}")
            cnt.check(len(weights) == 4 + 2 * m, f"cnf weight count {clauses}")
            tested_cnfs += 1
            if tested_cnfs >= 100:
                break
        if tested_cnfs >= 100:
            break
    # Deterministic LCG small 3CNFs.
    seed = 987654321
    for _ in range(25):
        n = 1 + (seed % 3)
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        m = 1 + (seed % 3)
        clauses = []
        for _j in range(m):
            lits = [(i, 1 if ((seed >> (i + _j + 1)) & 1) else -1) for i in range(n)]
            k = 1 + (seed % min(3, len(lits)))
            seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
            clauses.append(lits[:k])
        weights, target = c.cnf_to_subset_sum(n, clauses)
        sp = c.sat_parity_bruteforce(n, clauses)
        ss = c.subset_sum_parity_bruteforce(weights, target)
        cnt.check(sp == ss, f"lcg cnf gadget n{n} m{m}")
    # 4b. Subset-sum SLP internal position encoding and compressed size.
    inst_examples = []
    for weights in ([1, 1], [1, 2], [1, 2, 3], [1, 2, 4, 8], [2, 3, 4], [1, 1, 1, 1]):
        res = c.build_subset_sum_slp(weights, 0)
        m = len(weights)
        N = res["N"]
        L = res["L"]
        B = res["B"]
        slp = res["slp"]
        if N <= 4096:
            word = slp.expand(max_len=4096)
            expected = set()
            for mask in range(1 << m):
                q = sum(1 << i for i in range(m) if (mask >> i) & 1)
                s = sum(weights[i] for i in range(m) if (mask >> i) & 1)
                expected.add(q * B + s)
            ones = {idx for idx, bit in enumerate(word) if bit}
            cnt.check(ones == expected, f"ss positions {weights}")
        bound = 4 * m * (m + L + 2) + 4 * (m + L) + 10
        cnt.check(res["grammar_nodes"] <= bound, f"ss grammar bound {weights}")
        cnt.check(res["trailing_ones_T"] == 0, f"ss trailing zeros {weights}")
        cnt.check(res["T"] % B == 0 and res["popcount_T"] == m, f"ss T shape {weights}")
        inst_examples.append(
            {
                "weights": weights,
                "m": m,
                "L": L,
                "N_log2": N.bit_length() - 1,
                "grammar_nodes": res["grammar_nodes"],
                "grammar_depth": res["grammar_depth"],
                "T": res["T"],
                "bounds": "T=(2^m-1)2^L, popcount=m, trailing_ones=0",
            }
        )
    # 4c. Distinct block / canonical dyadic compression gap witnesses.
    for weights in ([1, 2], [2, 3, 4], [1, 2, 4, 8]):
        res = c.build_subset_sum_slp(weights, 0)
        bd = c.subset_sum_word_blocks_distinct(weights)
        cnt.check(bd["all_blocks_distinct"], f"blocks distinct {weights}")
        if res["N"] <= 4096:
            word = res["slp"].expand(max_len=4096)
            lb = c.dyadic_grammar_lower_bound(word)
            cnt.check(
                res["grammar_nodes"] < lb["lower_bound_nodes"],
                f"dyadic gap {weights} g={res['grammar_nodes']} lb={lb['lower_bound_nodes']}",
            )
            cnt.check(
                not res["slp"].is_canonical_dyadic(),
                f"not canonical dyadic {weights}",
            )
    # 4d. End-to-end CNF -> prediction on named and deterministic random CNFs.
    named_forms = [
        (2, [[(0, 1)], [(1, 1)]]),
        (2, [[(0, 1), (1, 1)]]),
        (3, [[(0, 1), (1, -1)], [(1, 1), (2, 1)]]),
        (
            3,
            [
                [(0, 1), (1, 1), (2, 1)],
                [(0, -1), (1, 1)],
                [(0, 1), (2, -1)],
            ],
        ),
        (
            4,
            [
                [(0, 1), (1, 1), (2, -1)],
                [(1, -1), (2, 1), (3, 1)],
                [(0, -1), (2, 1), (3, -1)],
            ],
        ),
    ]
    end_to_end = []
    for n, clauses in named_forms:
        res = c.hardness_instance_from_cnf(n, clauses)
        cnt.check(res["all_equal"], f"named end-to-end {clauses}")
        cnt.check(res["cone_inside_60"] and res["cone_inside_90"] and res["cone_inside_102"], f"named cones {clauses}")
        cnt.check(res["T_bits"] == res["N_log2"], "T bits equals logN")
        cnt.check(res["trailing_ones_T"] == 0, "hard T trailing zero")
        bound = 4 * res["m_weights"] * (res["m_weights"] + res["N_log2"] + 2) + 10
        cnt.check(res["grammar_nodes"] <= bound, "hard instance grammar bound")
        end_to_end.append(res)
    # Deterministic random small CNFs end-to-end.
    seed2 = 246813579
    for idx in range(6):
        n = 2 + (seed2 % 2)
        seed2 = (1103515245 * seed2 + 12345) & 0x7FFFFFFF
        mcl = 1 + (seed2 % 2)
        clauses = []
        for j in range(mcl):
            lits = [(0, 1), (1, -1), (2, 1)][: 1 + ((seed2 >> j) % 3)]
            clauses.append(list(lits))
            seed2 = (1103515245 * seed2 + 12345) & 0x7FFFFFFF
        res = c.hardness_instance_from_cnf(n, clauses)
        cnt.check(res["all_equal"], f"lcg end-to-end {idx}")
        cnt.check(res["cone_inside_60"] and res["cone_inside_90"] and res["cone_inside_102"], f"lcg cones {idx}")
        end_to_end.append(res)
    # 4e. Direct small subset-sum word across ring/line/open boundaries.
    for weights, target_tests in (([1, 1], (0, 1, 2, 3)), ([1, 2], (0, 1, 2, 3))):
        res = c.build_subset_sum_slp(weights, 0)
        word = res["slp"].expand(max_len=4096)
        N = res["N"]
        T = res["T"]
        m = res["m"]
        for t in target_tests:
            exp = c.subset_sum_parity_bruteforce(weights, t)
            i60 = T + t
            i90 = T // 2 + t
            i102 = t
            # Direct simulation of the small explicit word for all boundaries.
            out60 = c.predict_word(word, 60, T, i60, "ring")
            out60_open = c.predict_word(word, 60, T, i60, "open")
            out60_line = c.predict_word(word, 60, T, i60, "line")
            out90 = c.predict_word(word, 90, T // 2, i90, "ring")
            out90_open = c.predict_word(word, 90, T // 2, i90, "open")
            out102 = c.predict_word(word, 102, T, i102, "ring")
            out102_open = c.predict_word(word, 102, T, i102, "open")
            cnt.check(
                out60 == out60_open == out60_line == exp,
                f"ss brute r60 boundaries {weights} {t}",
            )
            cnt.check(out90 == out90_open == exp, f"ss brute r90 {weights} {t}")
            cnt.check(out102 == out102_open == exp, f"ss brute r102 {weights} {t}")
    return {
        "checks": cnt.checks,
        "failures": cnt.failures,
        "failure_examples": cnt.failure_examples,
        "instance_examples": inst_examples,
        "end_to_end": end_to_end,
        "tested_cnfs": tested_cnfs,
    }


# ---------------------------------------------------------------------------
# 5. Communication model: exact query classes and one-way message bounds
# ---------------------------------------------------------------------------


def check_communication_battery() -> Dict[str, Any]:
    cnt = _Counter()
    # T=0 gives identity masks on the line: N distinct classes.
    for N in (2, 3, 4, 5):
        for rule in (60, 90, 102, 150):
            res = c.query_class_table(rule, N, range(N), [0], "line")
            cnt.check(res["distinct_masks"] == N, f"T0 classes r{rule} N{N}")
            cnt.check(
                res["one_way_lower_bits_when_delta_fits"] == c.ceil_log2(N),
                f"T0 lower bits r{rule} N{N}",
            )
    # Small mixed query tables on line and ring.
    fixtures = []
    for rule in (60, 90, 102, 150):
        for model in ("line", "ring"):
            N = 5 if model == "line" else 4
            res = c.query_class_table(rule, N, range(N), range(0, 4), model)
            cnt.check(
                res["one_way_lower_bits_when_delta_fits"]
                == c.ceil_log2(res["distinct_masks"]),
                f"class lower ceil r{rule} {model}",
            )
            cnt.check(res["distinct_masks"] >= 1, f"class nonempty r{rule} {model}")
            if rule == 60 and model == "line":
                fixtures.append(
                    {
                        "rule": rule,
                        "model": model,
                        "N": N,
                        "query_count": res["query_count"],
                        "distinct_masks": res["distinct_masks"],
                        "lower_bits": res["one_way_lower_bits_when_delta_fits"],
                    }
                )
    # Delta SLP size budget and pairwise distinguishability.
    for N in (4, 8, 16):
        sizes = [c.delta_slp_node_count(N, pos) for pos in range(N)]
        max_size = max(sizes)
        cnt.check(max_size <= 4 * c.ceil_log2(N) + 6, f"delta size bound N{N}")
        # Each delta grammar really has one 1 at pos.
        for pos in range(N):
            slp = c.slp_delta(N, pos)
            word = slp.expand(max_len=64)
            cnt.check(
                sum(word) == 1 and word[pos] == 1,
                f"delta grammar N{N} pos{pos}",
            )
    # Pairwise distinguishability of distinct masks by explicit delta SLPs.
    for rule in (60, 90, 102, 150):
        N = 4
        qs = [(i, T) for i in range(N) for T in range(0, 3)]
        masks = {}
        for i, T in qs:
            m = c.query_mask_vector(rule, T, i, N, "line")
            masks.setdefault(m, (i, T))
        entries = list(masks.items())
        for a in range(len(entries)):
            for b in range(a + 1, len(entries)):
                ma, qa = entries[a]
                mb, qb = entries[b]
                diff = ma ^ mb
                j = (diff & -diff).bit_length() - 1
                slp = c.slp_delta(N, j)
                word = slp.expand(max_len=64)
                va = c.predict_word(word, rule, qa[1], qa[0], "line")
                vb = c.predict_word(word, rule, qb[1], qb[0], "line")
                cnt.check(va != vb, f"delta distinguishes r{rule} {qa} {qb}")
    # Query-side one-way message lower bound when T varies for fixed i and
    # all distinguishing deltas fit the row.
    N = 8
    res = c.query_class_table(60, N, [N - 1], list(range(8)), "line")
    cnt.check(res["distinct_masks"] >= 8, "T varied distinct masks")
    cnt.check(
        res["one_way_lower_bits_when_delta_fits"] == c.ceil_log2(res["distinct_masks"]),
        "T varied lower bits",
    )
    # SLP-side one-way counting: all binary words of length g-1 fit a size-g
    # left-fold SLP, so messages from Alice(SLP) to Bob(query) need >= g-1 bits.
    slp_count_rows = []
    for g in range(2, 7):
        L = g - 1
        seen = set()
        max_nodes = 0
        for word in product((0, 1), repeat=L):
            s = c.SLP()
            cur = s.bit(word[0])
            for b in word[1:]:
                cur = s.cat(cur, s.bit(b))
            s.root = cur
            max_nodes = max(max_nodes, s.node_count())
            seen.add(word)
        cnt.check(len(seen) == (1 << L), f"leftfold words g{g}")
        cnt.check(max_nodes <= g, f"leftfold size g{g}")
        slp_count_rows.append(
            {
                "g": g,
                "word_length": L,
                "distinct_words": len(seen),
                "max_nodes": max_nodes,
                "message_lower_bits": c.ceil_log2(len(seen)),
            }
        )
    return {
        "checks": cnt.checks,
        "failures": cnt.failures,
        "failure_examples": cnt.failure_examples,
        "fixtures": fixtures,
        "slp_count_rows": slp_count_rows,
    }


# ---------------------------------------------------------------------------
# 6. Boundary and encoding witnesses
# ---------------------------------------------------------------------------


def check_boundary_battery() -> Dict[str, Any]:
    cnt = _Counter()
    # Line vs ring separation witnesses (record exact values).
    line_ring = []
    candidates = [
        (60, (0, 1), 1, 0),
        (90, (0, 1), 1, 0),
        (102, (0, 1), 2, 1),
        (150, (0, 1), 1, 0),
        (170, (0, 1), 2, 1),
        (240, (0, 1), 1, 0),
    ]
    for rule, word, T, i in candidates:
        l = c.predict_word(word, rule, T, i, "line")
        r = c.predict_word(word, rule, T, i, "ring")
        cnt.check(l != r, f"line-ring sep r{rule}")
        line_ring.append({"rule": rule, "word": word, "T": T, "i": i, "line": l, "ring": r})
    # Line vs open separation for two-sided additive rules.
    open_line = []
    for rule in (90, 150):
        word = (0, 1)
        l = c.predict_word(word, rule, 2, 1, "line")
        o = c.predict_word(word, rule, 2, 1, "open")
        cnt.check(l != o, f"open-line sep r{rule}")
        open_line.append({"rule": rule, "word": word, "T": 2, "i": 1, "line": l, "open": o})
    # One-sided rules: open equals line at every interior target (bounded
    # exhaustive proof support for the lemma).
    for N in range(1, 5):
        for word in product((0, 1), repeat=N):
            for T in range(0, 4):
                for rule in (60, 102, 170, 204, 240):
                    for i in range(N):
                        cnt.check(
                            c.predict_word(word, rule, T, i, "line")
                            == c.predict_word(word, rule, T, i, "open"),
                            f"one-sided open=line r{rule} N{N} T{T} i{i}",
                        )
    # Cone-interior lemma for all additive rules.
    for N in range(2, 6):
        for word in product((0, 1), repeat=N):
            for T in range(0, 3):
                for rule in c.ADDITIVE_RULES:
                    for i in range(N):
                        if c._cone_inside(rule, T, i, N):
                            cnt.check(
                                c.predict_word(word, rule, T, i, "line")
                                == c.predict_word(word, rule, T, i, "open"),
                                f"cone interior r{rule} N{N} T{T} i{i}",
                            )
    # Rule 102 = Rule 60 shift on open for interior targets (both inside).
    for N in range(2, 5):
        for word in product((0, 1), repeat=N):
            for T in range(0, 3):
                for i in range(N - T):
                    cnt.check(
                        c.predict_word(word, 102, T, i, "open")
                        == c.predict_word(word, 60, T, i + T, "open"),
                        f"open 102=60shift interior N{N} T{T} i{i}",
                    )
    # Two-sided open identity counterexamples (both queried cells interior).
    cnt.check(
        c.predict_word((1, 0, 0), 90, 2, 0, "open")
        != c.predict_word((1, 0, 0), 60, 4, 2, "open"),
        "open 90=60double inside witness",
    )
    cnt.check(
        c.predict_word((1, 0, 0), 60, 4, 2, "open")
        != c.predict_word((1, 0, 0), 90, 2, 0, "open"),
        "open 60via90 even inside witness",
    )
    cnt.check(
        c.predict_word((1, 0, 0, 0), 60, 5, 3, "open")
        != (
            c.predict_word((1, 0, 0, 0), 90, 2, 1, "open")
            ^ c.predict_word((1, 0, 0, 0), 90, 2, 0, "open")
        ),
        "open 60via90 odd inside witness",
    )
    # Ring nilpotence / period fixtures, including exhaustive small rows.
    for word in product((0, 1), repeat=8):
        for T in (4, 5):
            cnt.check(
                all(v == 0 for v in c.simulate_word(word, 90, T, "ring")),
                f"rule90 N8 nilpotent T{T}",
            )
    for word in list(product((0, 1), repeat=8))[:32]:
        cnt.check(
            all(v == 0 for v in c.simulate_word(word, 102, 8, "ring")),
            "rule102 N8 nilpotent T8",
        )
        cnt.check(
            all(v == 0 for v in c.simulate_word(word, 60, 8, "ring")),
            "rule60 N8 nilpotent T8",
        )
        for T in range(0, 9):
            row_t = c.simulate_word(word, 150, T, "ring")
            row_tp = c.simulate_word(word, 150, T % 4, "ring")
            cnt.check(row_t == row_tp, f"rule150 period N8 T{T}")
    # Non-dyadic ring does not inherit dyadic nilpotence.
    delta5 = tuple(1 if i == 0 else 0 for i in range(5))
    cnt.check(
        any(v == 1 for v in c.simulate_word(delta5, 90, 5, "ring")),
        "non-dyadic ring90 T5 nonnilpotent",
    )
    # Canonical dyadic compression gap: weights [1,2,4,8] has general SLP
    # smaller than the dyadic distinct-block lower bound.
    res = c.build_subset_sum_slp([1, 2, 4, 8], 0)
    word = res["slp"].expand(max_len=4096)
    lb = c.dyadic_grammar_lower_bound(word)
    cnt.check(res["grammar_nodes"] < lb["lower_bound_nodes"], "dyadic gap witness")
    cnt.check(not res["slp"].is_canonical_dyadic(), "hard SLP non-dyadic")
    bd = c.subset_sum_word_blocks_distinct([1, 2, 4, 8])
    cnt.check(bd["all_blocks_distinct"], "dyadic gap blocks distinct")
    return {
        "checks": cnt.checks,
        "failures": cnt.failures,
        "failure_examples": cnt.failure_examples,
        "line_ring": line_ring,
        "open_line": open_line,
        "dyadic_gap": {
            "weights": [1, 2, 4, 8],
            "general_nodes": res["grammar_nodes"],
            "dyadic_lower_bound": lb["lower_bound_nodes"],
            "all_blocks_distinct": bd["all_blocks_distinct"],
        },
    }


# ---------------------------------------------------------------------------
# 7. Negative scope and anti-overclaim checks
# ---------------------------------------------------------------------------


def check_negative_scope_battery() -> Dict[str, Any]:
    cnt = _Counter()
    # Rule 150 all-ones support sequence.
    seq = [c.rule150_all_ones_support_size(k) for k in range(1, 11)]
    expected = [3, 5, 11, 21, 43, 85, 171, 341, 683, 1365]
    for idx, (a, b) in enumerate(zip(seq, expected), start=1):
        cnt.check(a == b, f"rule150 support sequence k{idx}")
    # Support-based Model-Q lower bound vs Model-S interval cost separation.
    N = 64
    word = tuple((i * 13 + 7) & 1 for i in range(N))
    slp = c.slp_from_word(word)
    size_sep_rows = []
    for k in (5, 6, 8):
        T = (1 << k) - 1
        r60 = c.predict_rule60_interval(slp, T, 32, "line")
        r150 = c.predict_rule150_all_ones_line(slp, k, 32, "line")
        sup60 = c.wide_row_support_size(60, T)
        sup150 = c.wide_row_support_size(150, T)
        cnt.check(r60["blocks"] == 1 and sup60 == T + 1, f"sep60 k{k}")
        cnt.check(r60["summary_visits"] < sup60, f"sep60 visits k{k}")
        if k >= 6:
            cnt.check(r150["summary_visits"] < sup150, f"sep150 k{k}")
        size_sep_rows.append(
            {
                "k": k,
                "support60": sup60,
                "visits60": r60["summary_visits"],
                "support150": sup150,
                "visits150": r150["summary_visits"],
            }
        )
    # Hard-reduction horizon has zero trailing ones, so its interval count is
    # the full exponential support size (no interval shortcut).
    T = ((1 << 5) - 1) << 4  # m=5, L=4
    rho, blocks = c.rule60_support_blocks(T)
    cnt.check(rho == 0 and len(blocks) == 32, "hard horizon no intervals")
    cnt.check(len(blocks) == c.wide_row_support_size(60, T), "hard horizon blocks=size")
    # Bounded negative scan: Rule-150 supports on small dyadic rings are not
    # nontrivial subcubes.  This is supporting context for the open status of
    # Rule 150, not a hardness proof.
    def is_subcube(S, H):
        S = set(S)
        if not S:
            return False
        fixed = {}
        for b in range(H):
            vals = {(x >> b) & 1 for x in S}
            if len(vals) == 1:
                fixed[b] = next(iter(vals))
        exp = {
            x
            for x in range(1 << H)
            if all(((x >> b) & 1) == v for b, v in fixed.items())
        }
        return exp == S

    scan_total = 0
    proper_subcubes = 0
    for H in range(2, 6):
        N = 1 << H
        for T in range(N):
            S = c.frobenius_support_offsets(150, T, modulus=N)
            scan_total += 1
            if is_subcube(S, H) and len(S) not in (1, N):
                proper_subcubes += 1
    cnt.check(scan_total == 4 + 8 + 16 + 32, "rule150 subcube scan size")
    cnt.check(proper_subcubes == 0, "rule150 no proper subcube supports")
    # Recorded negative/scope statements (data, not proved by this check).
    return {
        "checks": cnt.checks,
        "failures": cnt.failures,
        "failure_examples": cnt.failure_examples,
        "rule150_support_sequence": seq,
        "size_separation_rows": size_sep_rows,
        "rule150_subcube_scan": {
            "H_range": [2, 5],
            "T_range": "0..N-1",
            "checked": scan_total,
            "proper_subcubes": proper_subcubes,
            "interpretation": "bounded negative evidence only; no Rule-150 hardness claim",
        },
        "no_hardness_from_failed_search": True,
        "rule150_status": "open (in ⊕P; no hardness reduction established)",
    }


def collect_checks() -> Dict[str, Any]:
    batteries = {
        "rule_equivalence": check_rule_equivalence_battery(),
        "support_structural": check_support_structural_battery(),
        "model_s_algorithms": check_model_s_algorithms_battery(),
        "hardness_reduction": check_hardness_reduction_battery(),
        "communication": check_communication_battery(),
        "boundary": check_boundary_battery(),
        "negative_scope": check_negative_scope_battery(),
    }
    total_checks = sum(b["checks"] for b in batteries.values())
    total_failures = sum(b["failures"] for b in batteries.values())
    return {
        "batteries": batteries,
        "checks": {
            "total_checks": total_checks,
            "total_failures": total_failures,
            "per_battery": {
                k: {"checks": v["checks"], "failures": v["failures"]}
                for k, v in batteries.items()
            },
        },
    }
