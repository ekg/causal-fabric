"""Exact bounded checks for Round-7 lane 5.

All checks compare exact integer/GF(2) values.  Caps are stated on each
battery; no random sampling and no floating point are used.  Deterministic
words are generated from a fixed 16-bit LCG only to provide varied small
inputs, and are fully expanded for these bounded tests.
"""

from __future__ import annotations

from typing import Any, Dict, List, Sequence, Tuple

from . import core as c


def _lcg_word(n: int, seed: int = 1) -> Tuple[int, ...]:
    x = seed & 0xFFFF
    out = []
    for _ in range(n):
        x = (1103515245 * x + 12345) & 0x7FFFFFFF
        out.append((x >> 16) & 1)
    return tuple(out)


def _fail_record(failures: List[Dict[str, Any]], rec: Dict[str, Any], limit: int = 20) -> None:
    if len(failures) < limit:
        failures.append(rec)


def _simulate_rows(
    word: Sequence[int], rule: int, T: int, model: str
) -> Tuple[List[Tuple[int, ...]], Dict[str, int]]:
    """Deterministic explicit simulation returning rows at t=0..T.

    For infinite-line tests a bounded window is used and the returned rows are
    indexed on that window; callers map target positions through ``lo``.
    """
    N = len(word)
    rows: List[Tuple[int, ...]] = []
    if model == "ring":
        cur = tuple(int(b) & 1 for b in word)
        rows.append(cur)
        for _ in range(T):
            cur = tuple(
                c.rule_bit(rule, cur[(p - 1) % N], cur[p], cur[(p + 1) % N])
                for p in range(N)
            )
            rows.append(cur)
        return rows, {"lo": 0, "width": N}
    if model == "open":
        cur = tuple(int(b) & 1 for b in word)
        rows.append(cur)
        for _ in range(T):
            cur = tuple(
                c.rule_bit(
                    rule,
                    cur[p - 1] if p > 0 else 0,
                    cur[p],
                    cur[p + 1] if p + 1 < N else 0,
                )
                for p in range(N)
            )
            rows.append(cur)
        return rows, {"lo": 0, "width": N}
    if model == "infinite":
        pad = T + 2
        lo = -pad
        hi = N - 1 + pad
        width = hi - lo + 1
        cur = [0] * width
        for p, b in enumerate(word):
            cur[p - lo] = int(b) & 1
        rows.append(tuple(cur))
        for _ in range(T):
            nxt = [0] * width
            for pidx in range(1, width - 1):
                nxt[pidx] = c.rule_bit(
                    rule, cur[pidx - 1], cur[pidx], cur[pidx + 1]
                )
            cur = nxt
            rows.append(tuple(cur))
        return rows, {"lo": lo, "width": width}
    raise c.ModelError(model)


def _grid_bit(rows: Sequence[Sequence[int]], info: Dict[str, int], T: int, i: int, model: str) -> int:
    if model in ("ring", "open"):
        if model == "ring":
            return rows[T][i % len(rows[T])]
        return rows[T][i] if 0 <= i < len(rows[T]) else 0
    idx = i - info["lo"]
    return rows[T][idx] if 0 <= idx < info["width"] else 0


# ---------------------------------------------------------------------------
# Rule classification
# ---------------------------------------------------------------------------


def check_rule_classification() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_rows: List[Dict[str, Any]] = []
    affine_detected = []
    for r in range(256):
        e = c.rule_bit(r, 0, 0, 0)
        a = c.rule_bit(r, 1, 0, 0) ^ e
        b = c.rule_bit(r, 0, 1, 0) ^ e
        cc = c.rule_bit(r, 0, 0, 1) ^ e
        mismatches = 0
        for left in (0, 1):
            for center in (0, 1):
                for right in (0, 1):
                    predicted = (a * left) ^ (b * center) ^ (cc * right) ^ e
                    if predicted != c.rule_bit(r, left, center, right):
                        mismatches += 1
        checks += 1
        is_aff = mismatches == 0
        if is_aff:
            affine_detected.append(r)
            for left in (0, 1):
                for center in (0, 1):
                    for right in (0, 1):
                        checks += 1
                        predicted = (a * left) ^ (b * center) ^ (cc * right) ^ e
                        if predicted != c.rule_bit(r, left, center, right):
                            failures += 1
                            _fail_record(
                                failure_rows,
                                {"rule": r, "input": [left, center, right]},
                            )
            if (a, b, cc, e) != c.AFFINE_COEFFICIENTS.get(r):
                failures += 1
                _fail_record(failure_rows, {"rule": r, "coefficient_mismatch": True})
        elif r in c.AFFINE_COEFFICIENTS:
            failures += 1
            _fail_record(failure_rows, {"rule": r, "should_be_affine": True})
    checks += 1
    if sorted(affine_detected) != list(c.AFFINE_RULES):
        failures += 1
        _fail_record(failure_rows, {"affine_list_mismatch": True})
    # Round-6 additive polynomial mapping.
    expected_D = {
        0: (),
        60: (0, 1),
        90: (-1, 1),
        102: (-1, 0),
        150: (-1, 0, 1),
        170: (-1,),
        204: (0,),
        240: (1,),
    }
    for r, d in expected_D.items():
        checks += 1
        if c.polynomial_terms(r) != d or not c.is_additive_rule(r):
            failures += 1
            _fail_record(failure_rows, {"rule_d_mismatch": r})
    # Complements of additive rules are exactly the 8 affine non-linear rules.
    checks += 1
    complements = sorted(255 - r for r in c.ADDITIVE_RULES)
    if complements != list(c.AFFINE_NONLINEAR_RULES):
        failures += 1
        _fail_record(failure_rows, {"complement_mismatch": True})
    return {
        "checks": checks,
        "failures": failures,
        "affine_rules": list(c.AFFINE_RULES),
        "additive_rules": list(c.ADDITIVE_RULES),
        "affine_nonlinear_rules": list(c.AFFINE_NONLINEAR_RULES),
        "failure_examples": failure_rows,
    }


# ---------------------------------------------------------------------------
# SLP representation and random access
# ---------------------------------------------------------------------------


def check_slp_random_access() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_rows: List[Dict[str, Any]] = []
    shape_rows: List[Dict[str, Any]] = []

    words = {
        1: (1,),
        2: (1, 0),
        3: (0, 1, 1),
        4: (1, 0, 0, 1),
        5: (1, 1, 0, 1, 0),
        6: _lcg_word(6, 7),
        7: (0, 0, 1, 0, 1, 1, 1),
        8: (1, 0, 1, 1, 0, 0, 1, 0),
        9: _lcg_word(9, 11),
        12: (1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 1),
        16: _lcg_word(16, 23),
    }
    for n, word in sorted(words.items()):
        grammars = [
            ("balanced", c.slp_from_word(word), word),
            ("left_fold", c.slp_left_fold(word), word),
            ("delta0_arbitrary", c.slp_delta(n, 0), tuple(1 if i == 0 else 0 for i in range(n))),
            ("delta_last_arbitrary", c.slp_delta(n, n - 1), tuple(1 if i == n - 1 else 0 for i in range(n))),
            ("equal_blocks", c.slp_periodic(n, word[:1]), tuple(word[0] for _ in range(n))),
        ]
        if n % 2 == 0:
            grammars.append(
                (
                    "periodic2",
                    c.slp_periodic(n, word[:2]),
                    tuple(word[i % 2] for i in range(n)),
                )
            )
        if n & (n - 1) == 0:
            grammars.append(("canonical_dyadic", c.canonical_dyadic_from_word(word), word))
            z = c.dyadic_zero(n.bit_length() - 1)
            grammars.append(("dyadic_zero", z, tuple(0 for _ in range(n))))
            grammars.append(
                (
                    "dyadic_delta_mid",
                    c.dyadic_delta(n.bit_length() - 1, n // 2),
                    tuple(1 if i == n // 2 else 0 for i in range(n)),
                )
            )
        for name, g, intended_word in grammars:
            expanded = c.slp_expand(g, max_len=100000)
            checks += 1
            if expanded != intended_word:
                failures += 1
                _fail_record(
                    failure_rows,
                    {"builder_mismatch": name, "n": n},
                )
            bits = c.slp_program_bits(g)
            depths = c.slp_node_depths(g)
            max_visits = 0
            for p, want in enumerate(expanded):
                got, visits = c.slp_query(g, p)
                checks += 1
                if got != want:
                    failures += 1
                    _fail_record(
                        failure_rows,
                        {"grammar": name, "n": n, "pos": p, "got": got, "want": want},
                    )
                checks += 1
                if not (1 <= visits <= c.slp_max_depth(g)):
                    failures += 1
                    _fail_record(
                        failure_rows,
                        {"visits_bound": name, "n": n, "pos": p, "visits": visits},
                    )
                max_visits = max(max_visits, visits)
            checks += 2
            if bits["program_bits"] != (
                bits["node_bits"] + bits["root_ref_bits"] + bits["length_header_bits"]
            ):
                failures += 1
                _fail_record(failure_rows, {"program_bits_mismatch": name, "n": n})
            if bits["expanded_length"] != n:
                failures += 1
                _fail_record(failure_rows, {"length_mismatch": name, "n": n})
            got_canonical = c.is_canonical_dyadic(g)
            if name in ("canonical_dyadic", "dyadic_zero", "dyadic_delta_mid"):
                checks += 1
                if not got_canonical:
                    failures += 1
                    _fail_record(failure_rows, {"canonical_flag": name, "n": n, "got": False})
            if (n & (n - 1)) != 0:
                checks += 1
                if got_canonical:
                    failures += 1
                    _fail_record(failure_rows, {"non_dyadic_flag": name, "n": n, "got": True})
            if name == "left_fold" and n >= 3:
                checks += 1
                if got_canonical:
                    failures += 1
                    _fail_record(failure_rows, {"left_fold_canonical": n})
            if name == "balanced" and (n & (n - 1)) == 0:
                checks += 1
                if not got_canonical:
                    failures += 1
                    _fail_record(failure_rows, {"balanced_not_canonical": n})
            if n in (3, 4, 5, 8, 16) and name in (
                "balanced",
                "left_fold",
                "canonical_dyadic",
            ):
                shape_rows.append(
                    {
                        "length": n,
                        "grammar": name,
                        "nodes": bits["reachable_nodes"],
                        "depth": c.slp_max_depth(g),
                        "program_bits": bits["program_bits"],
                        "explicit_bits": n,
                        "max_query_visits": max_visits,
                        "canonical_dyadic": c.is_canonical_dyadic(g),
                    }
                )
    return {
        "checks": checks,
        "failures": failures,
        "shape_rows": sorted(shape_rows, key=lambda r: (r["length"], r["grammar"])),
        "failure_examples": failure_rows,
    }


# ---------------------------------------------------------------------------
# Small exhaustive affine prediction: terms vs brute (ring + infinite)
# ---------------------------------------------------------------------------


def check_terms_vs_brute() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_rows: List[Dict[str, Any]] = []
    words_by_n: Dict[int, List[Tuple[int, ...]]] = {}
    for n in range(1, 6):
        if n <= 4:
            words_by_n[n] = [
                tuple((x >> k) & 1 for k in range(n)) for x in range(1 << n)
            ]
        else:
            words_by_n[n] = [
                _lcg_word(n, 5),
                tuple([1, 0, 0, 1, 1]),
                tuple([0] * n),
                tuple([1] * n),
            ]
    for n in (6, 7, 8, 9, 12):
        words_by_n[n] = [
            _lcg_word(n, 17),
            tuple(i % 2 for i in range(n)),
            tuple(1 if i in (0, n - 1) else 0 for i in range(n)),
        ]
    for n, words in sorted(words_by_n.items()):
        for word in words:
            slps = [c.slp_from_word(word), c.slp_left_fold(word)]
            for slp in slps:
                for rule in c.AFFINE_RULES:
                    for T in range(0, 6):
                        for model in ("ring", "infinite"):
                            rows, info = _simulate_rows(word, rule, T, model)
                            targets = range(n) if model == "ring" else range(-2, n + 2)
                            for i in targets:
                                want = _grid_bit(rows, info, T, i, model)
                                res = c.predict_slp_terms(
                                    slp,
                                    rule,
                                    T,
                                    i,
                                    model=model,
                                    max_terms=50000,
                                    max_updates=500000,
                                )
                                checks += 1
                                if res["bit"] != want:
                                    failures += 1
                                    _fail_record(
                                        failure_rows,
                                        {
                                            "method": "terms",
                                            "n": n,
                                            "word": list(word),
                                            "rule": rule,
                                            "T": T,
                                            "i": i,
                                            "model": model,
                                            "got": res["bit"],
                                            "want": want,
                                        },
                                    )
                                # For dyadic canonical grammar compare fast path.
                                dy = c.is_canonical_dyadic(slp)
                                if dy and model in ("ring", "infinite"):
                                    fast = c.predict_dyadic(slp, rule, T, i, model=model)
                                    checks += 1
                                    if fast["bit"] != want:
                                        failures += 1
                                        _fail_record(
                                            failure_rows,
                                            {
                                                "method": "dyadic",
                                                "n": n,
                                                "word": list(word),
                                                "rule": rule,
                                                "T": T,
                                                "i": i,
                                                "model": model,
                                                "got": fast["bit"],
                                                "want": want,
                                            },
                                        )
    return {
        "checks": checks,
        "failures": failures,
        "failure_examples": failure_rows,
    }


# ---------------------------------------------------------------------------
# Dyadic fast path vs brute and cone on larger small instances
# ---------------------------------------------------------------------------


def check_dyadic_vs_brute() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_rows: List[Dict[str, Any]] = []
    for H in range(0, 6):
        n = 1 << H
        words = [
            tuple((i * 7 + 3) & 1 for i in range(n)),
            _lcg_word(n, 13 + H),
            tuple(1 if i == n // 2 else 0 for i in range(n)),
        ]
        if n > 1:
            words.append(tuple(i % 2 for i in range(n)))
        for word in words:
            slp = c.canonical_dyadic_from_word(word)
            for rule in c.AFFINE_RULES:
                for T in (0, 1, 2, 3, 5, 6, 9, 17):
                    # Ring: all cells, brute.
                    rows, info = _simulate_rows(word, rule, T, "ring")
                    for i in range(n):
                        want = _grid_bit(rows, info, T, i, "ring")
                        res = c.predict_dyadic(slp, rule, T, i, model="ring")
                        checks += 1
                        if res["bit"] != want:
                            failures += 1
                            _fail_record(
                                failure_rows,
                                {"H": H, "rule": rule, "T": T, "i": i, "model": "ring",
                                 "got": res["bit"], "want": want},
                            )
                    # Infinite: selected targets incl. boundaries/outside.
                    rows, info = _simulate_rows(word, rule, T, "infinite")
                    targets = sorted({0, 1, n - 1, n, -1, n // 2, -2, n + 1})
                    for i in targets:
                        want = _grid_bit(rows, info, T, i, "infinite")
                        res = c.predict_dyadic(slp, rule, T, i, model="infinite")
                        checks += 1
                        if res["bit"] != want:
                            failures += 1
                            _fail_record(
                                failure_rows,
                                {"H": H, "rule": rule, "T": T, "i": i, "model": "infinite",
                                 "got": res["bit"], "want": want},
                            )
    return {
        "checks": checks,
        "failures": failures,
        "failure_examples": failure_rows,
    }


# ---------------------------------------------------------------------------
# Open-block boundary model: generic cone vs brute
# ---------------------------------------------------------------------------


def check_open_boundary() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_rows: List[Dict[str, Any]] = []
    for n in (1, 2, 3, 4, 5, 7):
        words = [_lcg_word(n, 31 + n), tuple(i % 2 for i in range(n))]
        if n <= 4:
            words += [tuple((x >> k) & 1 for k in range(n)) for x in range(1 << n)]
        for word in words:
            slp = c.slp_from_word(word)
            for rule in c.AFFINE_RULES:
                for T in range(0, 5):
                    rows, info = _simulate_rows(word, rule, T, "open")
                    for i in range(-1, n + 1):
                        want = _grid_bit(rows, info, T, i, "open")
                        res = c.predict_generic_cone(
                            slp, rule, T, i, model="open", max_cells=50000
                        )
                        checks += 1
                        if res["bit"] != want:
                            failures += 1
                            _fail_record(
                                failure_rows,
                                {"n": n, "rule": rule, "T": T, "i": i,
                                 "got": res["bit"], "want": want},
                            )
    return {
        "checks": checks,
        "failures": failures,
        "failure_examples": failure_rows,
    }


# ---------------------------------------------------------------------------
# Term cancellation, ring wrap and cap enforcement
# ---------------------------------------------------------------------------


def check_term_cancellation_and_caps() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_rows: List[Dict[str, Any]] = []
    # Rule 150 collisions: unfolded terms bound support from above; for
    # contiguous-bit times T=2^k-1 the cancellation is strict.
    strict_collision_seen = False
    for T in (2, 3, 4, 5, 7, 8, 15, 31):
        term_data = c.frobenius_terms(c.polynomial_terms(150), T, modulus=None)
        checks += 1
        if term_data["support_size"] > 3 ** T.bit_count():
            failures += 1
            _fail_record(failure_rows, {"rule150_support_exceeds_unfolded": T})
        if term_data["support_size"] < 3 ** T.bit_count():
            strict_collision_seen = True
        # Compare coefficient dictionary with scalar formula on the range.
        for x in range(-T, T + 1):
            checks += 1
            want = c.coefficient_power_additive(150, T, x, modulus=None)
            got = 1 if x in term_data["terms"] else 0
            if got != want:
                failures += 1
                _fail_record(failure_rows, {"rule150_coeff": T, "x": x, "got": got, "want": want})
    checks += 1
    if not strict_collision_seen:
        failures += 1
        _fail_record(failure_rows, {"rule150_no_strict_collision_witness": True})
    # Non-dyadic ring wrap collisions: compare terms mod N with direct sim.
    for n in (3, 5, 6, 7, 9, 10, 12):
        word = _lcg_word(n, 41 + n)
        slp = c.slp_from_word(word)
        for rule in (60, 90, 150, 170, 102):
            for T in (1, 2, 3, 4, 7, 8, 15):
                rows, info = _simulate_rows(word, rule, T, "ring")
                for i in range(n):
                    want = _grid_bit(rows, info, T, i, "ring")
                    res = c.predict_slp_terms(
                        slp, rule, T, i, model="ring", max_terms=20000, max_updates=500000
                    )
                    checks += 1
                    if res["bit"] != want:
                        failures += 1
                        _fail_record(
                            failure_rows,
                            {"n": n, "rule": rule, "T": T, "i": i,
                             "got": res["bit"], "want": want},
                        )
    # Cap enforcement: deterministic overflow raises ResourceLimitError.
    checks += 1
    try:
        c.frobenius_terms((0, 1), (1 << 20) - 1, modulus=None, max_terms=1000)
        failures += 1
        _fail_record(failure_rows, {"cap_not_enforced": "terms"})
    except c.ResourceLimitError:
        pass
    checks += 1
    try:
        c.predict_generic_cone(
            c.slp_from_word((1, 0, 1)),
            90,
            2000,
            0,
            model="ring",
            max_cells=50,
        )
        failures += 1
        _fail_record(failure_rows, {"cap_not_enforced": "cone"})
    except c.ResourceLimitError:
        pass
    return {
        "checks": checks,
        "failures": failures,
        "failure_examples": failure_rows,
    }


# ---------------------------------------------------------------------------
# Large-N / large-T formulas
# ---------------------------------------------------------------------------


def check_large_formulas() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_rows: List[Dict[str, Any]] = []
    # Deterministic huge times (binary lengths up to ~96 bits).
    huge_times = [
        (1 << 64) - 1,
        (1 << 70) + 12345,
        (1 << 80) | (1 << 17) | (1 << 3) | 1,
        ((1 << 96) - 1) ^ (1 << 61),
    ]
    # Independent closed forms vs scalar carry DP on the infinite line.
    for rule in c.CLOSED_FORM_RULES:
        for T in huge_times[:3]:
            xs = {
                0,
                1,
                -1,
                T,
                -T,
                T // 2,
                -(T // 2),
                (T - 1),
                -T + 1,
                (1 << 40),
                -(1 << 40),
                123456789,
            }
            # Include some Lucas-style support witnesses for Rule 90/60.
            if rule == 90:
                s = T & ((1 << 30) - 1)
                xs.add(T - 2 * s)
            if rule == 60:
                xs.add(T & ((1 << 30) - 1))
            if rule == 102:
                xs.add(-(T & ((1 << 30) - 1)))
            for x in xs:
                want = c.closed_form_elementary_infinite(rule, T, x)
                got = c.coefficient_power_additive(rule, T, x, modulus=None)
                checks += 1
                if got != want:
                    failures += 1
                    _fail_record(
                        failure_rows,
                        {"rule": rule, "T": T, "x": x, "got": got, "want": want},
                    )
    # Affine delta formula (linear part plus constant accumulation) vs explicit
    # brute evolution for all 16 affine rules, including nonzero seed position.
    for H in range(0, 4):
        n = 1 << H
        for seed_pos in (0, max(0, n - 1)):
            word = tuple(1 if i == seed_pos else 0 for i in range(n))
            for rule in c.AFFINE_RULES:
                for T in (0, 1, 2, 3, 5):
                    for model in ("ring", "infinite"):
                        rows, info = _simulate_rows(word, rule, T, model)
                        targets = sorted({0, seed_pos, n - 1, -1, n})
                        for target in targets:
                            want = _grid_bit(rows, info, T, target, model)
                            res = c.predict_delta_formula(
                                rule,
                                T,
                                target,
                                model=model,
                                N=n if model == "ring" else None,
                                seed_pos=seed_pos,
                            )
                            checks += 1
                            if res["bit"] != want:
                                failures += 1
                                _fail_record(
                                    failure_rows,
                                    {
                                        "affine_delta_formula": rule,
                                        "H": H,
                                        "seed_pos": seed_pos,
                                        "T": T,
                                        "target": target,
                                        "model": model,
                                        "got": res["bit"],
                                        "want": want,
                                    },
                                )
    # Rule 150 has no independent subcube closed form; cross-check scalar DP
    # against term enumeration for moderate T, then use it as the large-T
    # exact formula role in the periodic/delta tests.
    for T in (1, 2, 3, 5, 7, 11, 31, 63):
        term_data = c.frobenius_terms(c.polynomial_terms(150), T, modulus=None)
        for x in range(-T, T + 1):
            checks += 1
            got = c.coefficient_power_additive(150, T, x, modulus=None)
            want = 1 if x in term_data["terms"] else 0
            if got != want:
                failures += 1
                _fail_record(failure_rows, {"rule150_scalar": T, "x": x})
    # Periodic formula vs brute ring at small T and p in {1,2,3,4,5,7,8}.
    patterns = [
        (0,),
        (1,),
        (0, 1),
        (1, 1, 0),
        (0, 1, 1, 0),
        (1, 0, 1, 0, 1),
        (1, 0, 0, 1, 1, 0, 0),
        (1, 0, 1, 1, 0, 0, 1, 0),
    ]
    for pattern in patterns:
        for rule in c.AFFINE_RULES:
            for T in (0, 1, 2, 3, 7, 12):
                brute = c.periodic_row_bruteforce_length(pattern, rule, T)
                for i in range(len(pattern)):
                    res = c.periodic_row_formula(pattern, rule, T, i)
                    checks += 1
                    if res["bit"] != brute[i]:
                        failures += 1
                        _fail_record(
                            failure_rows,
                            {"periodic": pattern, "rule": rule, "T": T, "i": i,
                             "got": res["bit"], "want": brute[i]},
                        )
    # Periodic formula at huge T on a period-4 row vs direct matrix on ring 4
    # and vs canonical dyadic fast query at large N=2^12.
    pattern = (1, 0, 1, 1)
    bigN = 1 << 12
    slp = c.dyadic_periodic_pattern(12, pattern)
    for rule in c.AFFINE_RULES:
        for T in huge_times:
            for i in (0, 1 % 4, bigN - 1, bigN + 7):
                fast = c.predict_dyadic(slp, rule, T, i, model="ring")
                formula = c.periodic_row_formula(pattern, rule, T, i)
                checks += 1
                if fast["bit"] != formula["bit"]:
                    failures += 1
                    _fail_record(
                        failure_rows,
                        {"huge_periodic": pattern, "rule": rule, "T": T, "i": i,
                         "got": fast["bit"], "want": formula["bit"]},
                    )
    # Dyadic delta formula at huge ring widths/times vs independent infinite
    # closed forms when T < N/2 so the support interval [-T,T] has distinct
    # residues modulo N (no wrap collisions).  Values of x far outside support
    # are reduced to their signed representative in [-N/2, N/2).
    H = 64
    N = 1 << H
    half_times = [
        (1 << 63) - 1,
        (1 << 62) + (1 << 17) + (1 << 3) + 1,
    ]
    for rule in c.CLOSED_FORM_RULES:
        for T in half_times:
            xs = {0, 1, -1, T, -T, N - 1, N, N + 1, (T // 3), -(T // 5), (1 << 40)}
            for x in xs:
                y = x % N
                if y > N // 2:
                    y -= N
                want_exact = c.closed_form_elementary_infinite(rule, T, y)
                ring_coeff = c.coefficient_power_additive(rule, T, x, modulus=N)
                checks += 1
                if ring_coeff != want_exact:
                    failures += 1
                    _fail_record(
                        failure_rows,
                        {
                            "huge_dyadic_closed_form": rule,
                            "T": T,
                            "x": x,
                            "y": y,
                            "got": ring_coeff,
                            "want": want_exact,
                        },
                    )
    return {
        "checks": checks,
        "failures": failures,
        "failure_examples": failure_rows,
    }


# ---------------------------------------------------------------------------
# Edge cases
# ---------------------------------------------------------------------------


def check_edge_cases() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_rows: List[Dict[str, Any]] = []
    # N=1 all affine rules, ring + infinite, T up to 5.
    for word in ((0,), (1,)):
        for grammar in (c.slp_from_word(word), c.canonical_dyadic_from_word(word)):
            for rule in c.AFFINE_RULES:
                for T in (0, 1, 2, 3, 5, 8):
                    for model in ("ring", "infinite"):
                        rows, info = _simulate_rows(word, rule, T, model)
                        want = _grid_bit(rows, info, T, 0, model)
                        for method, fn in (
                            ("dyadic", lambda: c.predict_dyadic(grammar, rule, T, 0, model=model)),
                            ("terms", lambda: c.predict_slp_terms(grammar, rule, T, 0, model=model)),
                        ):
                            res = fn()
                            checks += 1
                            if res["bit"] != want:
                                failures += 1
                                _fail_record(
                                    failure_rows,
                                    {"N1": word, "rule": rule, "T": T, "model": model,
                                     "method": method, "got": res["bit"], "want": want},
                                )
    # T=0 identity at all cells (including outside support) for ring/infinite.
    for n in (1, 2, 3, 5, 8):
        word = _lcg_word(n, 71 + n)
        slp = c.slp_from_word(word)
        for rule in c.AFFINE_RULES:
            for model in ("ring", "infinite"):
                for i in range(-1, n + 1):
                    want = word[i % n] if model == "ring" else (word[i] if 0 <= i < n else 0)
                    res = c.predict_slp_terms(slp, rule, 0, i, model=model)
                    checks += 1
                    if res["bit"] != want:
                        failures += 1
                        _fail_record(failure_rows, {"T0": n, "rule": rule, "model": model, "i": i})
    # Non-dyadic ring: canonical dyadic fast path must reject; arbitrary terms work.
    for n in (3, 5, 6, 7, 9, 12):
        word = _lcg_word(n, 91 + n)
        g = c.slp_from_word(word)
        checks += 1
        if c.is_canonical_dyadic(g):
            failures += 1
            _fail_record(failure_rows, {"non_dyadic_canonical_claim": n})
        checks += 1
        try:
            c.predict_dyadic(g, 90, 3, 0, model="ring")
            failures += 1
            _fail_record(failure_rows, {"non_dyadic_dyadic_no_raise": n})
        except ValueError:
            pass
    # Non-affine rule rejection.
    for r in (30, 110, 255 - 30, 1, 22):
        if c.is_affine_rule(r):
            continue
        checks += 1
        try:
            c.predict_dyadic(c.canonical_dyadic_from_word((1, 0, 1, 1)), r, 1, 0, model="ring")
            failures += 1
            _fail_record(failure_rows, {"non_affine_no_raise": r})
        except c.NotAffineRuleError:
            pass
        checks += 1
        try:
            c.predict_slp_terms(c.slp_from_word((1, 0, 1)), r, 1, 0, model="ring")
            failures += 1
            _fail_record(failure_rows, {"non_affine_terms_no_raise": r})
        except c.NotAffineRuleError:
            pass
    # Ring dyadic high-bit behaviour: even-|D| rules vanish if T has a bit >= H;
    # odd-|D| rules ignore those bits.
    H = 4
    N = 1 << H
    word = _lcg_word(N, 101)
    g = c.canonical_dyadic_from_word(word)
    for rule in c.ADDITIVE_RULES:
        m = len(c.polynomial_terms(rule)) & 1
        for Tlow in (0, 1, 5):
            for Thigh in (1 << H, (1 << (H + 3)) | Tlow, (1 << (H + 4))):
                T = Thigh if Tlow == 0 else (Thigh | Tlow)
                if m == 0:
                    want_row = tuple(0 for _ in range(N))
                else:
                    rows, _info = _simulate_rows(word, rule, Tlow, "ring")
                    want_row = rows[Tlow]
                for i in range(N):
                    got = c.predict_dyadic(g, rule, T, i, model="ring")["bit"]
                    checks += 1
                    if got != want_row[i]:
                        failures += 1
                        _fail_record(
                            failure_rows,
                            {"high_bits": rule, "m": m, "T": T, "i": i,
                             "got": got, "want": want_row[i]},
                        )
    # Open boundary differs from infinite line for a cone that leaves block.
    word = (1, 0, 0)
    slp = c.slp_from_word(word)
    diff = 0
    for rule in c.ADDITIVE_RULES:
        for T in (1, 2, 3):
            for i in (0, 2):
                r_open = c.predict_generic_cone(slp, rule, T, i, model="open")
                r_inf = c.predict_generic_cone(slp, rule, T, i, model="infinite")
                checks += 1
                if r_open["bit"] != r_inf["bit"]:
                    diff += 1
    if diff == 0:
        failures += 1
        _fail_record(failure_rows, {"open_infinite_never_differ": True})
    # Negative/out-of-range targets and Rule 0/255 constants.
    for rule in (0, 255):
        for T in (0, 1, 2, 7):
            for model in ("ring", "infinite", "open"):
                g = c.slp_from_word((1, 0, 1))
                res = c.predict_generic_cone(g, rule, T, 1, model=model)
                want = 1 if (rule == 255 and T >= 1) or (rule == 0 and T == 0) else 0
                if rule == 0 and T == 0:
                    want = 0  # delta? word[1]=0, cell identity bit is 0
                checks += 1
                if res["bit"] != want:
                    failures += 1
                    _fail_record(failure_rows, {"const_rule": rule, "T": T, "model": model,
                                                "got": res["bit"], "want": want})
    return {
        "checks": checks,
        "failures": failures,
        "failure_examples": failure_rows,
    }


def collect_checks() -> Dict[str, Any]:
    batteries = {
        "rule_classification": check_rule_classification,
        "slp_random_access": check_slp_random_access,
        "terms_vs_brute": check_terms_vs_brute,
        "dyadic_vs_brute": check_dyadic_vs_brute,
        "open_boundary": check_open_boundary,
        "term_cancellation_and_caps": check_term_cancellation_and_caps,
        "large_formulas": check_large_formulas,
        "edge_cases": check_edge_cases,
    }
    out: Dict[str, Any] = {}
    total_checks = 0
    total_failures = 0
    for name, fn in batteries.items():
        res = fn()
        out[name] = res
        total_checks += res["checks"]
        total_failures += res["failures"]
    out["total"] = {"checks": total_checks, "failures": total_failures}
    return out
