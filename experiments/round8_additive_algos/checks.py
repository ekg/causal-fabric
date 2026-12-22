"""Exact bounded checks for Round-8 lane A2.

All comparisons are exact integer / boolean / GF(2) computations.  Caps are
explicit on every potentially explosive routine; no random sampling, wall
clock, or floating point is used.  Deterministic LCG words provide varied
small inputs and are fully expanded only inside declared small bounds.
"""

from __future__ import annotations

import itertools
from typing import Any, Dict, List, Sequence, Tuple

from . import core as c

from experiments.round7_slp_algorithms import core as r7

ALL_ONES_SUPPORTED_AFFINE_RULES: Tuple[int, ...] = tuple(
    sorted(
        r
        for r in r7.AFFINE_RULES
        if r7.linear_part_rule(r) in (60, 90, 102, 150)
    )
)


def _lcg_word(n: int, seed: int = 1) -> Tuple[int, ...]:
    x = seed & 0xFFFF
    out = []
    for _ in range(n):
        x = (1103515245 * x + 12345) & 0x7FFFFFFF
        out.append((x >> 16) & 1)
    return tuple(out)


def _fail_record(
    failures: List[Dict[str, Any]], rec: Dict[str, Any], limit: int = 20
) -> None:
    if len(failures) < limit:
        failures.append(rec)


# ---------------------------------------------------------------------------
# Automatic / linear-representation coefficient checks
# ---------------------------------------------------------------------------


def check_automatic_coefficients() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_rows: List[Dict[str, Any]] = []
    # Two-state carry DP vs Round-7 scalar coefficient reference.
    for rule in r7.ADDITIVE_RULES:
        D = r7.polynomial_terms(rule)
        for T in (0, 1, 2, 3, 5, 7, 15, 31):
            for x in range(-T - 3, T + 4):
                got = c.carry_coefficient_infinite(D, T, x)
                want = r7.coefficient_power_additive(rule, T, x, modulus=None)
                checks += 1
                if got != want:
                    failures += 1
                    _fail_record(
                        failure_rows,
                        {"kind": "carry_infinite", "rule": rule, "T": T, "x": x,
                         "got": got, "want": want},
                    )
    # Dyadic-ring carry DP vs Round-7 reference (including high time bits).
    for rule in r7.ADDITIVE_RULES:
        D = r7.polynomial_terms(rule)
        for N in (1, 2, 4, 8, 16):
            for T in (0, 1, 2, 3, 5, 17):
                for x in range(N):
                    got = c.carry_coefficient_ring_dyadic(D, T, x, N)
                    want = r7.coefficient_power_additive(rule, T, x, modulus=N)
                    checks += 1
                    if got != want:
                        failures += 1
                        _fail_record(
                            failure_rows,
                            {"kind": "carry_ring", "rule": rule, "N": N,
                             "T": T, "x": x, "got": got, "want": want},
                        )
    # Independent closed forms at small and huge T.
    huge_T = [(1 << 60) + (1 << 30) + 12345, (1 << 64) - 1, 1 << 40]
    sample_T = [0, 1, 3, 7, 15]
    for rule in r7.CLOSED_FORM_RULES:
        D = r7.polynomial_terms(rule)
        for T in sample_T + huge_T:
            xs = sorted(
                {
                    0,
                    1,
                    -1,
                    T,
                    -T,
                    T // 2,
                    -(T // 2),
                    12345,
                    -12345,
                    T + 1,
                    -T - 1,
                }
            )
            for x in xs:
                got = c.carry_coefficient_infinite(D, T, x)
                want = r7.closed_form_elementary_infinite(rule, T, x)
                checks += 1
                if got != want:
                    failures += 1
                    _fail_record(
                        failure_rows,
                        {"kind": "closed_form", "rule": rule, "T": T, "x": x,
                         "got": got, "want": want},
                    )
    # Rule 150 all-ones support theorem, L = 1..8 all exponents.
    for L in range(1, 9):
        T = (1 << L) - 1
        for x in range(-T, T + 1):
            got = r7.coefficient_power_additive(150, T, x, modulus=None)
            want = c.rule150_all_ones_support_formula(L, x)
            checks += 1
            if got != want:
                failures += 1
                _fail_record(
                    failure_rows,
                    {"kind": "rule150_all_ones", "L": L, "x": x,
                     "got": got, "want": want},
                )
    # Exact 2-kernel closure sizes for T = 2^L - 1 on the infinite line.
    expected_inf_kernel = {
        60: {1: 3, 2: 4, 3: 5, 4: 6, 5: 7},
        90: {1: 5, 2: 6, 3: 7, 4: 8, 5: 9},
        102: {1: 4, 2: 6, 3: 8, 4: 10, 5: 12},
        150: {1: 5, 2: 7, 3: 10, 4: 13, 5: 16},
    }
    for rule, table in expected_inf_kernel.items():
        for L, expected_size in table.items():
            T = (1 << L) - 1
            res = c.two_kernel_closure_infinite(rule, T, cap=50000)
            checks += 1
            if res["capped"] or res["kernel_size"] != expected_size:
                failures += 1
                _fail_record(
                    failure_rows,
                    {"kind": "infinite_kernel", "rule": rule, "L": L,
                     "got": res, "want": expected_size},
                )
    return {
        "checks": checks,
        "failures": failures,
        "failure_rows": failure_rows,
    }


# ---------------------------------------------------------------------------
# Exact offset-residue DP validation on small arbitrary SLPs
# ---------------------------------------------------------------------------


def check_offset_dp_small() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_rows: List[Dict[str, Any]] = []
    ref_cache: Dict[Tuple[Any, ...], int] = {}

    def reference(
        word: Tuple[int, ...], rule: int, T: int, i: int, model: str
    ) -> int:
        key = (word, rule, T, i, model)
        val = ref_cache.get(key)
        if val is None:
            slp = r7.slp_from_word(word)
            val = r7.predict_slp_terms(
                slp,
                rule,
                T,
                i,
                model=model,
                max_terms=200000,
                max_updates=2000000,
            )["bit"]
            ref_cache[key] = val
        return val

    rules = list(r7.AFFINE_RULES)
    T_list = (0, 1, 2, 3)

    def run_word(
        word: Tuple[int, ...],
        builders: Sequence[Tuple[str, r7.SLP1]],
        t_list: Sequence[int],
        targets: Sequence[int],
        rules_subset: Sequence[int],
        models: Sequence[str],
    ) -> None:
        nonlocal checks, failures
        n = len(word)
        for rule in rules_subset:
            for T in t_list:
                for i in targets:
                    for model in models:
                        if model == "ring" and (n & (n - 1)) != 0:
                            continue
                        want = reference(word, rule, T, i, model)
                        for gname, slp in builders:
                            if model == "ring" and (n & (n - 1)) != 0:
                                continue
                            res = c.predict_offset_dp(slp, rule, T, i, model=model)
                            checks += 1
                            if res["bit"] != want:
                                failures += 1
                                _fail_record(
                                    failure_rows,
                                    {
                                        "kind": "offset_small",
                                        "n": n,
                                        "word": word,
                                        "grammar": gname,
                                        "rule": rule,
                                        "T": T,
                                        "i": i,
                                        "model": model,
                                        "got": res["bit"],
                                        "want": want,
                                    },
                                )

    # Exhaustive all binary words N = 1..6, balanced and left-fold grammars.
    for n in range(1, 7):
        for bits in itertools.product((0, 1), repeat=n):
            word = tuple(bits)
            builders = [
                ("balanced", r7.slp_from_word(word)),
                ("left_fold", r7.slp_left_fold(word)),
            ]
            targets = sorted({0, n // 2, n - 1})
            models = ["infinite"]
            if (n & (n - 1)) == 0:
                models.append("ring")
            run_word(word, builders, T_list, targets, rules, models)

    # Deterministic non-dyadic words N = 7, 9, 10, 12 with periodic and delta
    # grammars too (bounded by exact term reference).
    for idx, n in enumerate((7, 9, 10, 12)):
        word = _lcg_word(n, 17 + idx)
        builders = [
            ("balanced", r7.slp_from_word(word)),
            ("left_fold", r7.slp_left_fold(word)),
            ("periodic_rotation", c.periodic_slp(word, n)),
        ]
        if (n & (n - 1)) == 0:
            builders.append(("canonical_dyadic", r7.canonical_dyadic_from_word(word)))
        run_word(
            word,
            builders,
            (0, 1, 2, 5),
            (0, 1, n - 1),
            r7.ADDITIVE_RULES,
            ["infinite"],
        )
    # Canonical dyadic grammars: compare directly with Round-7 dyadic fast path.
    for H in (1, 2, 3, 4):
        N = 1 << H
        word = _lcg_word(N, 31 + H)
        slp = r7.canonical_dyadic_from_word(word)
        for rule in r7.AFFINE_RULES:
            for T in (0, 1, 2, 3, 5, 9):
                for i in (0, 1, N - 1):
                    for model in ("infinite", "ring"):
                        fast = r7.predict_dyadic(slp, rule, T, i, model=model)
                        off = c.predict_offset_dp(slp, rule, T, i, model=model)
                        checks += 1
                        if fast["bit"] != off["bit"]:
                            failures += 1
                            _fail_record(
                                failure_rows,
                                {
                                    "kind": "offset_vs_dyadic_small",
                                    "H": H,
                                    "word": word,
                                    "rule": rule,
                                    "T": T,
                                    "i": i,
                                    "model": model,
                                    "got": off["bit"],
                                    "want": fast["bit"],
                                },
                            )
    return {
        "checks": checks,
        "failures": failures,
        "failure_rows": failure_rows,
    }


# ---------------------------------------------------------------------------
# All-ones-time O(g) shortcut checks
# ---------------------------------------------------------------------------


def check_all_ones_shortcut() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_rows: List[Dict[str, Any]] = []
    ref_cache: Dict[Tuple[Any, ...], int] = {}

    def reference(word: Tuple[int, ...], rule: int, L: int, i: int) -> int:
        key = (word, rule, L, i)
        val = ref_cache.get(key)
        if val is None:
            T = (1 << L) - 1
            slp = r7.slp_from_word(word)
            val = r7.predict_slp_terms(
                slp,
                rule,
                T,
                i,
                model="infinite",
                max_terms=300000,
                max_updates=5000000,
            )["bit"]
            ref_cache[key] = val
        return val

    rules = ALL_ONES_SUPPORTED_AFFINE_RULES
    # Exact residue-parity helper vs direct word parity over small intervals.
    for n in range(1, 8):
        word = _lcg_word(n, 41 + n)
        slp = r7.slp_from_word(word)
        for mod in (1, 2, 3):
            allowed = tuple(range(mod))
            for lo in range(-1, n + 2):
                for hi in range(lo, n + 2):
                    direct = 0
                    for j in range(max(0, lo), min(n, hi)):
                        if j % mod in allowed:
                            direct ^= word[j]
                    res = c.slp_range_residue_xor(slp, lo, hi, mod, allowed)
                    checks += 1
                    if res["bit"] != direct:
                        failures += 1
                        _fail_record(
                            failure_rows,
                            {"kind": "residue_xor", "n": n, "mod": mod,
                             "lo": lo, "hi": hi, "got": res["bit"],
                             "want": direct},
                        )
    # Exhaustive small words N=1..5, balanced and left-fold, L=1..4.
    for n in range(1, 6):
        for bits in itertools.product((0, 1), repeat=n):
            word = tuple(bits)
            builders = [
                r7.slp_from_word(word),
                r7.slp_left_fold(word),
            ]
            targets = sorted({0, n // 2})
            for L in (1, 2, 3, 4):
                for rule in rules:
                    for i in targets:
                        want = reference(word, rule, L, i)
                        for slp in builders:
                            got = c.predict_all_ones_T(slp, rule, L, i)["bit"]
                            checks += 1
                            if got != want:
                                failures += 1
                                _fail_record(
                                    failure_rows,
                                    {
                                        "kind": "all_ones_small",
                                        "n": n,
                                        "word": word,
                                        "rule": rule,
                                        "L": L,
                                        "i": i,
                                        "got": got,
                                        "want": want,
                                    },
                                )
    # Deterministic larger words with periodic / unbalanced grammars.
    for idx, n in enumerate((6, 7, 8)):
        word = _lcg_word(n, 53 + idx)
        builders = [
            r7.slp_from_word(word),
            r7.slp_left_fold(word),
            c.periodic_slp(word, n),
        ]
        for L in (1, 2, 3, 5):
            for rule in rules:
                for i in (0, 1, n - 1):
                    want = reference(word, rule, L, i)
                    for slp in builders:
                        got = c.predict_all_ones_T(slp, rule, L, i)["bit"]
                        checks += 1
                        if got != want:
                            failures += 1
                            _fail_record(
                                failure_rows,
                                {
                                    "kind": "all_ones_larger",
                                    "n": n,
                                    "word": word,
                                    "rule": rule,
                                    "L": L,
                                    "i": i,
                                    "got": got,
                                    "want": want,
                                },
                            )
        # Separate sparse delta word (not equal to ``word``).
        delta_word = tuple(1 if j == n - 2 else 0 for j in range(n))
        dslp = r7.slp_delta(n, n - 2)
        for L in (1, 2, 3, 5):
            for rule in rules:
                for i in (0, 1, n - 1):
                    want = reference(delta_word, rule, L, i)
                    got = c.predict_all_ones_T(dslp, rule, L, i)["bit"]
                    checks += 1
                    if got != want:
                        failures += 1
                        _fail_record(
                            failure_rows,
                            {
                                "kind": "all_ones_delta",
                                "n": n,
                                "rule": rule,
                                "L": L,
                                "i": i,
                                "got": got,
                                "want": want,
                            },
                        )

    # Huge L against the canonical dyadic fast path on the padded word.
    for idx, n in enumerate((7, 8)):
        word = _lcg_word(n, 61 + idx)
        padded = word + (0,) * (16 - n)
        dslp = r7.canonical_dyadic_from_word(padded)
        builders = [r7.slp_from_word(word), r7.slp_left_fold(word)]
        for L in (16, 32, 64, 100):
            T = (1 << L) - 1
            for rule in rules:
                for i in (0, 3, n - 1):
                    want = r7.predict_dyadic(
                        dslp, rule, T, i, model="infinite"
                    )["bit"]
                    for slp in builders:
                        got = c.predict_all_ones_T(slp, rule, L, i)["bit"]
                        checks += 1
                        if got != want:
                            failures += 1
                            _fail_record(
                                failure_rows,
                                {
                                    "kind": "all_ones_huge",
                                    "n": n,
                                    "word": word,
                                    "rule": rule,
                                    "L": L,
                                    "i": i,
                                    "got": got,
                                    "want": want,
                                },
                            )
    return {
        "checks": checks,
        "failures": failures,
        "failure_rows": failure_rows,
    }


# ---------------------------------------------------------------------------
# Huge-N / huge-T canonical vs offset-residue validation
# ---------------------------------------------------------------------------


def check_offset_dp_huge() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_rows: List[Dict[str, Any]] = []
    huge_T = (1 << 70) + (1 << 40) + 12345

    def record(kind: str, ok: bool, rec: Dict[str, Any]) -> None:
        nonlocal checks, failures
        checks += 1
        if not ok:
            failures += 1
            _fail_record(failure_rows, {"kind": kind, **rec})

    # Canonical dyadic delta rows H=16..128.
    for H in (16, 32, 64, 128):
        N = 1 << H
        seed = 123456789 % N
        T = (1 << (H - 1)) + (1 << (H // 2)) + 7
        slp = r7.dyadic_delta(H, seed)
        nodes = len(r7.reachable_node_ids(slp))
        for rule in (60, 90, 150):
            for target in (seed, (seed + T) % N, 0):
                off = c.predict_offset_dp(slp, rule, T, target, model="ring")
                fast = r7.predict_dyadic(slp, rule, T, target, model="ring")
                form = r7.predict_delta_formula(
                    rule, T, target, model="ring", N=N, seed_pos=seed
                )
                record(
                    "delta_ring",
                    off["bit"] == fast["bit"] == form["bit"]
                    and off["memo_states"] == nodes,
                    {
                        "H": H,
                        "rule": rule,
                        "target": target,
                        "offset": off["bit"],
                        "dyadic": fast["bit"],
                        "formula": form["bit"],
                        "states": off["memo_states"],
                        "nodes": nodes,
                    },
                )
                off_inf = c.predict_offset_dp(
                    slp, rule, T, target, model="infinite"
                )
                fast_inf = r7.predict_dyadic(
                    slp, rule, T, target, model="infinite"
                )
                form_inf = r7.predict_delta_formula(
                    rule, T, target, model="infinite", seed_pos=seed
                )
                record(
                    "delta_infinite",
                    off_inf["bit"] == fast_inf["bit"] == form_inf["bit"]
                    and off_inf["memo_states"] == nodes,
                    {
                        "H": H,
                        "rule": rule,
                        "target": target,
                        "offset": off_inf["bit"],
                        "dyadic": fast_inf["bit"],
                        "formula": form_inf["bit"],
                        "states": off_inf["memo_states"],
                        "nodes": nodes,
                    },
                )
    # Canonical dyadic periodic-pattern rows at huge T vs periodic formula.
    for H in (16, 32, 64, 96):
        N = 1 << H
        pattern = (1, 0, 1, 1)
        slp = r7.dyadic_periodic_pattern(H, pattern)
        nodes = len(r7.reachable_node_ids(slp))
        for rule in (60, 102, 150, 255):
            for target in (0, 12345 % N):
                off = c.predict_offset_dp(slp, rule, huge_T, target, model="ring")
                fast = r7.predict_dyadic(slp, rule, huge_T, target, model="ring")
                form = r7.periodic_row_formula(pattern, rule, huge_T, target)
                expected_states = 0 if off["shortcut_zero"] else nodes
                record(
                    "periodic_ring",
                    off["bit"] == fast["bit"] == form["bit"]
                    and off["memo_states"] == expected_states,
                    {
                        "H": H,
                        "rule": rule,
                        "target": target,
                        "offset": off["bit"],
                        "dyadic": fast["bit"],
                        "formula": form["bit"],
                        "states": off["memo_states"],
                        "nodes": nodes,
                    },
                )
    # Unaligned padded periodic family: offset DP on unbalanced grammar vs
    # canonical-dyadic contraction of the same padded word.
    for k in range(2, 9):
        info = c.unaligned_padded_periodic_family(k)
        slp = info["slp"]
        N = slp.length
        word = r7.slp_expand(slp, max_len=1 << 16)
        dslp, stats = c.canonical_dyadic_slp_from_word(
            word, max_padded_length=1 << 16
        )
        for model in ("infinite", "ring"):
            for rule in (90, 150):
                for target in (0, 3 % N):
                    off = c.predict_offset_dp(
                        slp, rule, huge_T, target, model=model
                    )
                    fast = r7.predict_dyadic(
                        dslp, rule, huge_T, target, model=model
                    )
                    record(
                        "unaligned_padded",
                        off["bit"] == fast["bit"],
                        {
                            "k": k,
                            "model": model,
                            "rule": rule,
                            "target": target,
                            "offset": off["bit"],
                            "canonical": fast["bit"],
                            "offset_states": off["memo_states"],
                            "canonical_nodes": stats["distinct_dyadic_nodes"],
                            "max_states_one_node": off["max_states_one_node"],
                        },
                    )

    # Dyadic ring high-time-bit shortcut for even-|D| rules.
    slp8 = r7.canonical_dyadic_from_word(_lcg_word(8, 71))
    for rule in (60, 90, 102, 195, 165):
        for T in (8, 9, 15, 17):
            off = c.predict_offset_dp(slp8, rule, T, 3, model="ring")
            want = r7.predict_slp_terms(
                slp8, rule, T, 3, model="ring", max_terms=200000
            )["bit"]
            record(
                "ring_high_bits",
                off["bit"] == want
                and (off["shortcut_zero"] == (r7.linear_part_rule(rule) in (60, 90, 102))),
                {
                    "rule": rule,
                    "T": T,
                    "got": off["bit"],
                    "want": want,
                    "shortcut_zero": off["shortcut_zero"],
                },
            )

    # Explicit caps and model errors.
    info = c.separator_family_slp(5, rich=False)
    try:
        c.predict_offset_dp(info["slp"], 150, 7, 0, model="infinite", max_states=10)
        state_cap_ok = False
    except c.ResourceLimitError:
        state_cap_ok = True
    record("state_cap", state_cap_ok, {})
    try:
        c.predict_offset_dp(
            info["slp"],
            150,
            7,
            0,
            model="infinite",
            max_matrix_multiplications=2,
        )
        mul_cap_ok = False
    except c.ResourceLimitError:
        mul_cap_ok = True
    record("mul_cap", mul_cap_ok, {})
    try:
        c.predict_offset_dp(r7.slp_from_word((1, 0, 1)), 90, 1, 0, model="ring")
        ring_error_ok = False
    except c.ModelError:
        ring_error_ok = True
    record("ring_non_dyadic_error", ring_error_ok, {})
    return {
        "checks": checks,
        "failures": failures,
        "failure_rows": failure_rows,
    }


# ---------------------------------------------------------------------------
# Exact counterexamples to candidate polynomial methods
# ---------------------------------------------------------------------------


def _minimal_period(word: Sequence[int]) -> int:
    n = len(word)
    for p in range(1, n + 1):
        if n % p == 0 and all(word[i] == word[i % p] for i in range(n)):
            return p
    return n


def check_counterexamples() -> Dict[str, Any]:
    checks = 0
    failures = 0
    # `checks` here counts candidate comparisons; `failures` counts structural
    # assertions that fail, while candidate_mismatches records expected bad
    # answers of the refuted candidates.
    failure_rows: List[Dict[str, Any]] = []
    details: Dict[str, Any] = {}

    # (1) Canonical dyadic recompression growth on separator families.
    dyadic_rows = []
    for rich in (False, True):
        for k in range(1, 9):
            info = c.separator_family_slp(k, rich)
            slp = info["slp"]
            word = r7.slp_expand(slp, max_len=1 << 17)
            stats = c.canonical_dyadic_stats_from_word(
                word, max_padded_length=1 << 18
            )
            level_k = next(
                row["distinct_blocks"]
                for row in stats["levels"]
                if row["level"] == k
            )
            dyadic_rows.append(
                {
                    "rich": rich,
                    "k": k,
                    "grammar_nodes": info["grammar_nodes_reachable"],
                    "length": info["length"],
                    "padded_length": stats["padded_length"],
                    "dyadic_nodes": stats["distinct_dyadic_nodes"],
                    "level_k_distinct_blocks": level_k,
                }
            )
            checks += 1
            expected_lower = (1 << k) + 1
            if not rich:
                if level_k != expected_lower:
                    failures += 1
                    _fail_record(
                        failure_rows,
                        {"kind": "sparse_level_k", "k": k, "got": level_k,
                         "want": expected_lower},
                    )
            else:
                # The macro v = T_k . 1 is primitive for all checked k.
                if _minimal_period(c.thue_morse_word(k) + (1,)) != (1 << k) + 1:
                    failures += 1
                    _fail_record(
                        failure_rows,
                        {"kind": "rich_primitive", "k": k},
                    )
                if level_k <= (1 << k):
                    failures += 1
                    _fail_record(
                        failure_rows,
                        {"kind": "rich_level_k", "k": k, "got": level_k},
                    )
    # Validate the recompressed canonical grammar itself against exact terms
    # on small sparse instances.
    for k in range(1, 5):
        info = c.separator_family_slp(k, False)
        word = r7.slp_expand(info["slp"], max_len=1 << 12)
        dslp, stats = c.canonical_dyadic_slp_from_word(word)
        for rule in (60, 90, 150):
            for T in (0, 1, 3):
                for target in (0, 1, len(word) - 1):
                    got = r7.predict_dyadic(
                        dslp, rule, T, target, model="infinite"
                    )["bit"]
                    want = r7.predict_slp_terms(
                        info["slp"],
                        rule,
                        T,
                        target,
                        model="infinite",
                        max_terms=200000,
                    )["bit"]
                    checks += 1
                    if got != want:
                        failures += 1
                        _fail_record(
                            failure_rows,
                            {
                                "kind": "dyadic_recompressed_agreement",
                                "k": k,
                                "rule": rule,
                                "T": T,
                                "target": target,
                                "got": got,
                                "want": want,
                            },
                        )
    details["dyadic_recompression_rows"] = dyadic_rows

    # (2) Offset-residue state blow-up on the same families, checked against
    # the O(g) all-ones-time shortcut at T = 2^(2k+1) - 1.
    offset_rows = []
    for rich in (False, True):
        for k in range(1, 9):
            info = c.separator_family_slp(k, rich)
            slp = info["slp"]
            N = info["length"]
            T = (1 << (2 * k + 1)) - 1
            for rule in (60, 90, 102, 150):
                off = c.predict_offset_dp(slp, rule, T, 123 % N, model="infinite")
                fast = c.predict_all_ones_T(
                    slp, rule, 2 * k + 1, 123 % N
                )["bit"]
                checks += 1
                if off["bit"] != fast:
                    failures += 1
                    _fail_record(
                        failure_rows,
                        {
                            "kind": "offset_states_agreement",
                            "rich": rich,
                            "k": k,
                            "rule": rule,
                            "got": off["bit"],
                            "want": fast,
                        },
                    )
                if rule == 150:
                    offset_rows.append(
                        {
                            "rich": rich,
                            "k": k,
                            "grammar_nodes": info["grammar_nodes_reachable"],
                            "length": N,
                            "memo_states": off["memo_states"],
                            "max_states_one_node": off["max_states_one_node"],
                            "matrix_multiplications": off["matrix_multiplications"],
                            "all_ones_shortcut_visits": c.predict_all_ones_T(
                                slp, rule, 2 * k + 1, 123 % N
                            )["range_visits"],
                            "full_table_entries": c.offset_table_upper_bound(slp)[
                                "full_table_entries"
                            ],
                        }
                    )
                    expected_states = (
                        (1 << (k + 2)) - 1 if not rich else 5 * (1 << k) - 3
                    )
                    expected_max = 1 << k
                    if (
                        off["memo_states"] != expected_states
                        or off["max_states_one_node"] != expected_max
                    ):
                        failures += 1
                        _fail_record(
                            failure_rows,
                            {
                                "kind": "offset_state_formula",
                                "rich": rich,
                                "k": k,
                                "states": off["memo_states"],
                                "want_states": expected_states,
                                "max_one": off["max_states_one_node"],
                                "want_max_one": expected_max,
                            },
                        )
    details["offset_state_rows"] = offset_rows

    # (3) Padded-dyadic candidate on non-dyadic rings: exact mismatches.
    cmp_total = 0
    mismatch = 0
    witnesses: List[Dict[str, Any]] = []
    for idx, N in enumerate((3, 5, 6, 7, 9, 10, 12)):
        word = _lcg_word(N, 83 + idx)
        builders = [
            ("balanced", r7.slp_from_word(word)),
            ("left_fold", r7.slp_left_fold(word)),
        ]
        for gname, slp in builders:
            for rule in (60, 90, 102, 150):
                for T in (0, 1, 2, 3):
                    for i in (0, 1, N - 1):
                        cand = c.predict_ring_via_dyadic_padding(
                            slp, rule, T, i
                        )["bit"]
                        want = r7.predict_slp_terms(
                            slp,
                            rule,
                            T,
                            i,
                            model="ring",
                            max_terms=200000,
                            max_updates=2000000,
                        )["bit"]
                        cmp_total += 1
                        if cand != want:
                            mismatch += 1
                            if len(witnesses) < 8:
                                witnesses.append(
                                    {
                                        "N": N,
                                        "word": word,
                                        "grammar": gname,
                                        "rule": rule,
                                        "T": T,
                                        "i": i,
                                        "candidate": cand,
                                        "true_ring": want,
                                    }
                                )
    checks += 1
    if mismatch == 0:
        failures += 1
        _fail_record(failure_rows, {"kind": "padded_ring_no_mismatch"})
    details["padded_ring_candidate"] = {
        "comparisons": cmp_total,
        "mismatches": mismatch,
        "witnesses": witnesses,
    }

    # (4) Naive height-only dyadic recurrence: exact mismatches.
    cmp_total = 0
    mismatch = 0
    witnesses = []
    for n in (3, 4, 5, 6):
        for trial in range(4):
            word = _lcg_word(n, 101 + 7 * n + trial)
            builders = [
                ("balanced", r7.slp_from_word(word)),
                ("left_fold", r7.slp_left_fold(word)),
            ]
            for gname, slp in builders:
                for rule in (90, 150, 60, 102):
                    for T in (0, 1, 2, 3):
                        for i in (0, n - 1):
                            cand = c.predict_naive_height_dp(
                                slp, rule, T, i, model="infinite"
                            )["bit"]
                            want = r7.predict_slp_terms(
                                slp,
                                rule,
                                T,
                                i,
                                model="infinite",
                                max_terms=200000,
                            )["bit"]
                            cmp_total += 1
                            if cand != want:
                                mismatch += 1
                                if len(witnesses) < 8:
                                    witnesses.append(
                                        {
                                            "n": n,
                                            "word": word,
                                            "grammar": gname,
                                            "rule": rule,
                                            "T": T,
                                            "i": i,
                                            "candidate": cand,
                                            "true_infinite": want,
                                        }
                                    )
    checks += 1
    if mismatch == 0:
        failures += 1
        _fail_record(failure_rows, {"kind": "naive_height_no_mismatch"})
    # The same candidate is exact on canonical dyadic grammars.
    cdy = r7.canonical_dyadic_from_word(_lcg_word(8, 113))
    for rule in (60, 90, 150):
        for T in (0, 1, 3, 5):
            for i in (0, 3, 7):
                got = c.predict_naive_height_dp(cdy, rule, T, i, model="ring")[
                    "bit"
                ]
                want = r7.predict_dyadic(cdy, rule, T, i, model="ring")["bit"]
                checks += 1
                if got != want:
                    failures += 1
                    _fail_record(
                        failure_rows,
                        {"kind": "naive_height_canonical", "rule": rule, "T": T,
                         "i": i, "got": got, "want": want},
                    )
    details["naive_height_candidate"] = {
        "comparisons": cmp_total,
        "mismatches": mismatch,
        "witnesses": witnesses,
    }
    return {
        "checks": checks,
        "failures": failures,
        "failure_rows": failure_rows,
        "details": details,
    }


# ---------------------------------------------------------------------------
# Ring coefficient vectors and 2-kernel representation measurements
# ---------------------------------------------------------------------------


def check_kernel_representations() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_rows: List[Dict[str, Any]] = []
    # Validate exact cyclic polynomial exponentiation against Round-7 terms
    # on a delta ring SLP.
    for N in range(1, 9):
        delta = r7.slp_delta(N, 0)
        for rule in r7.ADDITIVE_RULES:
            for T in (0, 1, 2, 3, 5, 17):
                vec = c.ring_polynomial_vector(rule, T, N)
                for x in range(N):
                    got = (vec >> x) & 1
                    want = r7.predict_slp_terms(
                        delta,
                        rule,
                        T,
                        x,
                        model="ring",
                        max_terms=200000,
                        max_updates=2000000,
                    )["bit"]
                    checks += 1
                    if got != want:
                        failures += 1
                        _fail_record(
                            failure_rows,
                            {
                                "kind": "ring_poly_vec",
                                "N": N,
                                "rule": rule,
                                "T": T,
                                "x": x,
                                "got": got,
                                "want": want,
                            },
                        )
    # Exact 2-kernel closure and GF(2) span rank table.
    kernel_rows = []
    selected = [
        (4, 90, 1),
        (4, 150, 1),
        (8, 90, 1),
        (8, 150, 1),
        (16, 90, 1),
        (16, 150, 1),
        (3, 90, 1),
        (6, 150, 1),
        (12, 150, 3),
        (24, 150, 3),
        (7, 90, 1),
        (15, 90, 1),
        (17, 90, 1),
        (19, 90, 1),
        (31, 90, 1),
    ]
    for N, rule, T in selected:
        vec = c.ring_polynomial_vector(rule, T, N)
        res = c.two_kernel_closure_periodic(vec, N, cap=100000)
        kernel_rows.append(
            {
                "N": N,
                "odd_part": c.odd_part(N),
                "rule": rule,
                "T": T,
                "kernel_size": res["kernel_size"],
                "span_rank": res["span_rank"],
                "capped": res["capped"],
            }
        )
        checks += 1
        if (
            res["capped"]
            or res["span_rank"] > res["kernel_size"]
            or res["kernel_size"] is None
        ):
            failures += 1
            _fail_record(
                failure_rows,
                {"kind": "ring_kernel", "N": N, "rule": rule, "T": T,
                 "res": res},
            )
    # Verify two specific contrast values pinned from the theorem discussion:
    # dyadic N=16 has rank <= 7, odd prime N=19 has rank == 18.
    row_by = {(r["N"], r["rule"], r["T"]): r for r in kernel_rows}
    checks += 1
    if row_by[(16, 150, 1)]["span_rank"] > 7:
        failures += 1
        _fail_record(failure_rows, {"kind": "dyadic_rank_bound"})
    checks += 1
    if row_by[(19, 90, 1)]["span_rank"] != 18:
        failures += 1
        _fail_record(failure_rows, {"kind": "odd_prime_rank"})
    return {
        "checks": checks,
        "failures": failures,
        "failure_rows": failure_rows,
        "details": {"kernel_rows": kernel_rows},
    }


# ---------------------------------------------------------------------------
# Aggregate
# ---------------------------------------------------------------------------


def collect_checks() -> Dict[str, Any]:
    batteries = {
        "automatic_coefficients": check_automatic_coefficients(),
        "offset_dp_small": check_offset_dp_small(),
        "all_ones_shortcut": check_all_ones_shortcut(),
        "offset_dp_huge": check_offset_dp_huge(),
        "counterexamples": check_counterexamples(),
        "kernel_representations": check_kernel_representations(),
    }
    total_checks = 0
    total_failures = 0
    total: Dict[str, Any] = {}
    for name, block in batteries.items():
        # Counterexample battery counts candidate comparisons in its own
        # details; failures remain structural assertion failures (expected 0).
        total_checks += block["checks"]
        total_failures += block["failures"]
        total[name] = block
    total["total"] = {"checks": total_checks, "failures": total_failures}
    return total
