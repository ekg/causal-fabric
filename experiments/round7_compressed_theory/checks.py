"""Bounded exact verification batteries for Round 7 lane 4.

Every function returns a deterministic dict with exact integer counters,
caps and explicit failure lists.  Finite caps are reported; no asymptotic
claim is inferred from a finite check.
"""

from __future__ import annotations

from typing import Any, Dict, List, Sequence, Tuple

from . import core as c
from . import examples as ex


def _fail(failures: List[str], cond: bool, msg: str) -> bool:
    if not cond:
        failures.append(msg)
    return cond


def _small_words() -> List[List[int]]:
    words: List[List[int]] = []
    for mask in range(16):
        words.append([(mask >> k) & 1 for k in range(4)])
    for pat in ([1, 0, 1, 1, 0, 1], [0, 1, 1, 0, 1, 0, 0], [1] * 6, [0] * 6, [1, 0] * 4):
        words.append(list(pat))
    return words


def check_rule_classification() -> Dict[str, Any]:
    checks = 0
    failures: List[str] = []
    cl = c.classify_rules()

    expected_affine = [0, 15, 51, 60, 85, 90, 102, 105, 150, 153, 165, 170, 195, 204, 240, 255]
    expected_linear = [0, 60, 90, 102, 150, 170, 204, 240]
    expected_literal = [15, 51, 85, 170, 204, 240]
    expected_affine_const = [15, 51, 85, 105, 153, 165, 195, 255]
    expected_and_or = [128, 254, 192, 252, 136, 238, 160, 250]
    expected_nilpotent = [0, 8, 64, 239, 253, 255]

    for name, got, want in (
        ("affine", cl["lists"]["affine"], expected_affine),
        ("linear", cl["lists"]["linear"], expected_linear),
        ("literal", cl["lists"]["literal"], expected_literal),
        ("affine_with_constant", cl["lists"]["affine_with_constant"], expected_affine_const),
        ("and_or", cl["lists"]["and_or"], expected_and_or),
        ("nilpotent_two", cl["lists"]["nilpotent_two"], expected_nilpotent),
    ):
        checks += 1
        _fail(failures, got == want, f"{name} list mismatch: {got} != {want}")

    expected_counts = {
        "total": 256,
        "affine": 16,
        "linear": 8,
        "affine_with_constant": 8,
        "constant": 2,
        "literal": 6,
        "trivial_constant_or_literal": 8,
        "affine_nonmonomial": 8,
        "and_or_nonlinear": 8,
        "nilpotent_two": 6,
        "nilpotent_nonlinear": 4,
        "nonlinear": 240,
        "other_nonlinear": 228,
        "partition_sum": 256,
    }
    for key, want in expected_counts.items():
        checks += 1
        _fail(failures, cl["counts"][key] == want, f"count {key}={cl['counts'][key]} != {want}")

    dep_sizes = {k: len(v) for k, v in cl["dependence_classes"].items()}
    checks += 1
    _fail(
        failures,
        dep_sizes == {"": 2, "l": 2, "c": 2, "h": 2, "lc": 10, "lh": 10, "ch": 10, "lch": 218},
        f"dependence classes mismatch: {dep_sizes}",
    )

    deg_sizes = {int(k): len(v) for k, v in cl["degree_classes"].items()}
    checks += 1
    _fail(failures, deg_sizes == {0: 2, 1: 14, 2: 112, 3: 128}, f"local degree counts {deg_sizes}")

    perm = cl["permutive"]
    checks += 5
    _fail(failures, len(perm["left"]) == 16, f"left permutive count {len(perm['left'])}")
    _fail(failures, len(perm["right"]) == 16, f"right permutive count {len(perm['right'])}")
    _fail(failures, len(perm["center"]) == 16, f"center permutive count {len(perm['center'])}")
    _fail(failures, perm["both_left_right"] == [90, 105, 150, 165], f"both permutive {perm['both_left_right']}")
    _fail(failures, len(perm["left_nonlinear"]) == 8, f"left nonlinear {perm['left_nonlinear']}")
    checks += 3
    _fail(failures, len(perm["right_nonlinear"]) == 8, "right nonlinear count")
    _fail(failures, len(perm["center_nonlinear"]) == 8, "center nonlinear count")
    _fail(failures, 30 in perm["left_nonlinear"], "rule 30 must be left-permutive nonlinear")

    checks += 4
    _fail(failures, len(cl["monotone"]) == 20, f"monotone count {len(cl['monotone'])}")
    _fail(failures, cl["zero_preserving_count"] == 128, "zero preserving count")
    _fail(failures, cl["one_preserving_count"] == 128, "one preserving count")
    _fail(failures, len(cl["self_dual"]) == 16, f"self dual count {len(cl['self_dual'])}")

    # Local black-box decision-tree query complexity at T=1.
    depth_lists: Dict[int, List[int]] = {}
    for r in range(256):
        depth_lists.setdefault(c.local_decision_tree_depth(r), []).append(r)
    checks += 1
    _fail(
        failures,
        {k: len(v) for k, v in depth_lists.items()} == {0: 2, 1: 6, 2: 54, 3: 194},
        f"local decision-tree depth counts {[ (k,len(v)) for k,v in depth_lists.items() ]}",
    )
    checks += 1
    _fail(failures, depth_lists[0] == [0, 255], f"depth0 {depth_lists[0]}")
    checks += 1
    _fail(failures, depth_lists[1] == expected_literal, f"depth1 {depth_lists[1]}")

    # Calibration spot checks: raw rule bits at indices 000,001,010,100.
    spot_rules = (0, 30, 90, 102, 150, 170, 204, 240)
    checks += len(spot_rules) * 4
    for r in spot_rules:
        _fail(failures, c.local_rule(r, 0, 0, 0) == (r & 1), f"calib {r} 000")
        _fail(failures, c.local_rule(r, 0, 0, 1) == ((r >> 1) & 1), f"calib {r} 001")
        _fail(failures, c.local_rule(r, 0, 1, 0) == ((r >> 2) & 1), f"calib {r} 010")
        _fail(failures, c.local_rule(r, 1, 0, 0) == ((r >> 4) & 1), f"calib {r} 100")

    return {
        "checks": checks,
        "failures": len(failures),
        "failure_details": failures[:10],
        "counts": cl["counts"],
        "dependence_classes": cl["dependence_classes"],
        "local_decision_tree_depth_counts": {str(k): len(v) for k, v in sorted(depth_lists.items())},
        "local_decision_tree_depth_lists": {str(k): v for k, v in sorted(depth_lists.items())},
    }


def check_truth_table_degrees(t_max_all: int = 4, selected_t_max: int = 6) -> Dict[str, Any]:
    checks = 0
    failures: List[str] = []
    degree_counts: Dict[str, Dict[str, int]] = {}
    dep_counts: Dict[str, Dict[str, int]] = {}
    degree0_sets: Dict[str, List[int]] = {}
    degree1_sets: Dict[str, List[int]] = {}

    for T in range(0, t_max_all + 1):
        dc: Dict[int, int] = {}
        sc: Dict[int, int] = {}
        deg0: List[int] = []
        deg1: List[int] = []
        for r in range(256):
            info = c.cell_truth_table_analysis(r, T)
            checks += 1
            dc[info["degree"]] = dc.get(info["degree"], 0) + 1
            sc[info["relevant_variable_count"]] = sc.get(info["relevant_variable_count"], 0) + 1
            if info["degree"] == 0:
                deg0.append(r)
                # verify constant value matches nilpotent class when applicable
                if T >= 1:
                    _fail(
                        failures,
                        r in c.NILPOTENT_TWO_RULES
                        and info["constant_value"] == c.NILPOTENT_TWO_VALUES[r],
                        f"unexpected constant rule {r} at T={T}",
                    )
            if info["degree"] == 1:
                deg1.append(r)
            if T >= 1:
                if r in c.NILPOTENT_TWO_RULES and (T >= 2 or r in (0, 255)):
                    _fail(failures, info["degree"] == 0, f"nilpotent rule {r} not degree0 at T={T}")
                elif c.is_affine(r):
                    _fail(failures, info["degree"] == 1, f"nonconstant affine rule {r} not degree1 at T={T}")
                else:
                    _fail(failures, info["degree"] >= 2, f"nonlinear rule {r} degree {info['degree']} at T={T}")
        degree_counts[str(T)] = {str(k): v for k, v in sorted(dc.items())}
        dep_counts[str(T)] = {str(k): v for k, v in sorted(sc.items())}
        degree0_sets[str(T)] = deg0
        degree1_sets[str(T)] = deg1

    expected_degree_counts = {
        0: {1: 256},
        1: {0: 2, 1: 14, 2: 112, 3: 128},
        2: {0: 6, 1: 14, 2: 12, 3: 54, 4: 90, 5: 80},
        3: {0: 6, 1: 14, 2: 20, 3: 20, 4: 34, 5: 56, 6: 68, 7: 38},
        4: {0: 6, 1: 14, 2: 12, 3: 26, 4: 16, 5: 16, 6: 32, 7: 36, 8: 50, 9: 48},
    }
    for T in range(0, min(t_max_all, 4) + 1):
        got = {int(k): v for k, v in degree_counts[str(T)].items()}
        checks += 1
        _fail(failures, got == expected_degree_counts[T], f"degree counts T={T}: {got}")
        if T == 1:
            checks += 1
            _fail(failures, degree0_sets[str(T)] == [0, 255], f"degree0 set T=1")
        elif T >= 2:
            checks += 1
            _fail(failures, degree0_sets[str(T)] == list(c.NILPOTENT_TWO_RULES), f"degree0 set T={T}")
        if T >= 1:
            checks += 1
            _fail(
                failures,
                degree1_sets[str(T)] == [r for r in c.AFFINE_RULES if r not in c.CONSTANT_RULES],
                f"degree1 set T={T}",
            )

    checks += 1
    _fail(
        failures,
        dep_counts["1"] == {"0": 2, "1": 6, "2": 30, "3": 218},
        f"T=1 dependence size counts {dep_counts['1']}",
    )

    # Selected probe degree sequences (exact finite prefixes).
    selected: Dict[str, Dict[str, Any]] = {}
    expected_sequences = {
        30: [1, 2, 3, 5, 7, 9, 11],
        110: [1, 3, 5, 6, 8, 10, 11],
        128: [1, 3, 5, 7, 9, 11, 13],
        150: [1, 1, 1, 1, 1, 1, 1],
        160: [1, 2, 3, 4, 5, 6, 7],
        192: [1, 2, 3, 4, 5, 6, 7],
        232: [1, 2, 4, 6, 8, 10, 12],
    }
    for r, exp_seq in expected_sequences.items():
        seq = []
        for T in range(0, selected_t_max + 1):
            info = c.cell_truth_table_analysis(r, T)
            checks += 1
            seq.append(info["degree"])
        selected[str(r)] = {"degrees": seq, "expected_prefix": exp_seq[: selected_t_max + 1]}
        checks += 1
        _fail(
            failures,
            seq == exp_seq[: selected_t_max + 1],
            f"degree sequence rule {r}: {seq} != {exp_seq[:selected_t_max+1]}",
        )

    return {
        "checks": checks,
        "failures": len(failures),
        "failure_details": failures[:10],
        "caps": {"t_max_all": t_max_all, "selected_t_max": selected_t_max},
        "degree_counts": degree_counts,
        "dependence_size_counts": dep_counts,
        "degree0_sets": degree0_sets,
        "selected_degree_sequences": selected,
    }


def check_trivial_literal_forms() -> Dict[str, Any]:
    checks = 0
    failures: List[str] = []
    words = _small_words()
    slps = [c.slp_from_word(w) for w in words]
    T_values = range(0, 7)
    i_values = range(-4, 8)
    for r in c.TRIVIAL_RULES:
        for word, slp in zip(words, slps):
            for T in T_values:
                for i in i_values:
                    want, _ = c.simulate_cell_cone(r, T, i, lambda p, w=word: c.word_get_bit(w, p))
                    got = c.predict_trivial(r, T, i, slp)
                    checks += 1
                    if got != want:
                        _fail(failures, False, f"rule {r} word {word} T={T} i={i}: {got} != {want}")
    return {
        "checks": checks,
        "failures": len(failures),
        "failure_details": failures[:10],
        "caps": {"words": len(words), "T_max": 6, "i_min": -4, "i_max": 7},
    }


def check_and_or_forms() -> Dict[str, Any]:
    checks = 0
    failures: List[str] = []
    words = _small_words()
    slps = [c.slp_from_word(w) for w in words]
    T_values = range(0, 7)
    i_values = range(-4, 8)
    max_visits = 0
    max_g = max(s.g for s in slps)
    for r in c.AND_OR_RULES:
        for word, slp in zip(words, slps):
            for T in T_values:
                for i in i_values:
                    want, _ = c.simulate_cell_cone(r, T, i, lambda p, w=word: c.word_get_bit(w, p))
                    got, visits = c.predict_and_or_cell(r, T, i, slp)
                    checks += 1
                    if got != want:
                        _fail(failures, False, f"AND/OR rule {r} word {word} T={T} i={i}: {got} != {want}")
                    checks += 1
                    _fail(failures, visits <= 4 * slp.g + 1, f"visit bound violated rule {r} visits {visits} g {slp.g}")
                    max_visits = max(max_visits, visits)
    return {
        "checks": checks,
        "failures": len(failures),
        "failure_details": failures[:10],
        "caps": {"words": len(words), "T_max": 6, "i_min": -4, "i_max": 7, "max_g": max_g},
        "max_observed_visits": max_visits,
        "visit_bound": 4 * max_g + 1,
    }


def check_nilpotent_two() -> Dict[str, Any]:
    checks = 0
    failures: List[str] = []
    const_sets: Dict[str, Any] = {}
    for T in (2, 3, 4):
        const_rules = []
        values = {}
        for r in range(256):
            info = c.cell_truth_table_analysis(r, T)
            checks += 1
            if info["degree"] == 0:
                const_rules.append(r)
                values[r] = info["constant_value"]
        const_sets[str(T)] = {"rules": const_rules, "values": values}
        checks += 1
        _fail(failures, const_rules == list(c.NILPOTENT_TWO_RULES), f"constant rules at T={T}: {const_rules}")
        checks += 1
        _fail(
            failures,
            values == dict(c.NILPOTENT_TWO_VALUES),
            f"constant values at T={T}: {values}",
        )

    words = _small_words()
    slps = [c.slp_from_word(w) for w in words]
    for r in c.NILPOTENT_TWO_RULES:
        for word, slp in zip(words, slps):
            for T in range(0, 5):
                for i in range(-2, 7):
                    want, _ = c.simulate_cell_cone(r, T, i, lambda p, w=word: c.word_get_bit(w, p))
                    got = c.predict_nilpotent_two(r, T, i, slp)
                    checks += 1
                    if got != want:
                        _fail(failures, False, f"nilpotent rule {r} T={T} i={i}: {got} != {want}")
    return {
        "checks": checks,
        "failures": len(failures),
        "failure_details": failures[:10],
        "constant_sets_by_T": const_sets,
        "caps": {"words": len(words), "T_max": 4, "i_min": -2, "i_max": 6},
    }


def check_affine_rules_and_offset() -> Dict[str, Any]:
    checks = 0
    failures: List[str] = []

    # Recurrence c_{t+1} = lambda*c_t xor 1 vs closed form; linear part sanity.
    for r in c.AFFINE_RULES:
        lin = c.linear_part_of_affine(r)
        checks += 1
        _fail(failures, lin in c.LINEAR_RULES, f"affine rule {r} linear part {lin}")
        c1 = c.affine_constant_bit(r)
        lam = c.local_rule(lin, 1, 1, 1)
        cval = 0
        for T in range(0, 65):
            checks += 1
            _fail(
                failures,
                cval == c.affine_constant_at_time(r, T),
                f"offset rule {r} T={T}: {cval} != {c.affine_constant_at_time(r,T)}",
            )
            cval = (lam * cval) ^ c1

    words = _small_words()[:16]  # all length-4 rows for bounded exhaustive checks
    slps = [c.slp_from_word(w) for w in words]
    for r in c.AFFINE_RULES:
        for word, slp in zip(words, slps):
            for T in range(0, 6):
                for i in range(-2, 7):
                    want, _ = c.simulate_cell_cone(r, T, i, lambda p, w=word: c.word_get_bit(w, p))
                    got = c.predict_affine(r, T, i, slp)
                    checks += 1
                    if got != want:
                        _fail(failures, False, f"affine rule {r} word {word} T={T} i={i}: {got} != {want}")
    return {
        "checks": checks,
        "failures": len(failures),
        "failure_details": failures[:10],
        "caps": {"offset_T_max": 64, "words": len(words), "T_max": 5, "i_min": -2, "i_max": 6},
    }


def check_additive_algebra(t_max_dp: int = 127, block_k_max: int = 12) -> Dict[str, Any]:
    checks = 0
    failures: List[str] = []

    # Support formula checks for all T <= 255.
    for r in c.LINEAR_RULES:
        for T in range(0, 256):
            poly = c.power_polynomial(r, T)
            f = c.support_size_closed_form(r, T)
            if f is not None:
                checks += 1
                _fail(failures, len(poly) == f, f"support formula rule {r} T={T}: {len(poly)} != {f}")
            # Monomial rules have exactly one support point for all T.
            if len(c.LINEAR_TERMS[r]) == 1:
                checks += 1
                _fail(failures, len(poly) == 1, f"monomial support rule {r} T={T}: {len(poly)}")
            # T = 2^k has support |D| (Frobenius).
            if T > 0 and (T & (T - 1)) == 0:
                checks += 1
                _fail(
                    failures,
                    len(poly) == len(c.LINEAR_TERMS[r]),
                    f"Frobenius power-of-two support rule {r} T={T}: {len(poly)}",
                )

    # Coefficient digit DP vs exact polynomial power: all offsets T <= t_max_dp.
    dp_checks = 0
    for r in c.LINEAR_RULES:
        for T in range(0, t_max_dp + 1):
            poly = c.power_polynomial(r, T)
            if not poly:
                offsets = [0] if T == 0 else []
            else:
                lo, hi = min(poly), max(poly)
                offsets = range(lo - 2, hi + 3)
            for d in offsets:
                got = c.coefficient_of_power(r, T, d)
                want = poly.get(d, 0)
                dp_checks += 1
                checks += 1
                if got != want:
                    _fail(failures, False, f"digit DP rule {r} T={T} d={d}: {got} != {want}")
                    if len(failures) > 10:
                        break
            if len(failures) > 10:
                break
        if len(failures) > 10:
            break

    # Large-T selected exact coefficients/support.
    large_cases = [
        (60, [255, 256, 511, 1023]),
        (90, [255, 256, 511, 1023]),
        (102, [255, 256, 511, 1023]),
        (150, [255, 256, 511, 1023]),
    ]
    large_checks = 0
    large_summary = []
    for r, Ts in large_cases:
        for T in Ts:
            poly = c.power_polynomial(r, T)
            formula = c.support_size_closed_form(r, T)
            checks += 1
            _fail(failures, len(poly) > 0, f"large T empty support rule {r} T={T}")
            if formula is not None:
                checks += 1
                _fail(failures, len(poly) == formula, f"large T formula rule {r} T={T}")
            # Check every support offset has coefficient 1 and deterministic
            # non-support sample has coefficient 0.
            for d in sorted(poly):
                large_checks += 1
                if c.coefficient_of_power(r, T, d) != 1:
                    _fail(failures, False, f"large digit DP support rule {r} T={T} d={d}")
            lo, hi = min(poly), max(poly)
            non_support = [d for d in range(lo - 2, lo + 20) if d not in poly] + [
                d for d in range(hi - 19, hi + 3) if d not in poly
            ]
            for d in non_support[:40]:
                large_checks += 1
                if c.coefficient_of_power(r, T, d) != 0:
                    _fail(failures, False, f"large digit DP zero rule {r} T={T} d={d}")
            large_summary.append({
                "rule": r,
                "T": T,
                "support_size": len(poly),
                "formula": formula,
            })
    checks += large_checks

    # Rule 150 dyadic-block exact support formula.
    block_rows = []
    for k in range(0, block_k_max + 1):
        T = (1 << k) - 1
        poly = c.power_polynomial(150, T)
        formula = (4 * (1 << k) - (1 if k % 2 == 0 else -1)) // 3
        checks += 1
        _fail(failures, len(poly) == formula, f"rule150 block k={k}: {len(poly)} != {formula}")
        block_rows.append({"k": k, "T": T, "support_size": len(poly), "formula": formula})

    # Rule 150 power-of-two rows have exactly 3 terms.
    pow_rows = []
    for k in range(0, 11):
        T = 1 << k
        poly = c.power_polynomial(150, T)
        checks += 1
        _fail(failures, len(poly) == 3, f"rule150 pow2 k={k}: {len(poly)}")
        pow_rows.append({"k": k, "T": T, "support_size": len(poly)})

    return {
        "checks": checks,
        "failures": len(failures),
        "failure_details": failures[:10],
        "caps": {"t_max_dp": t_max_dp, "block_k_max": block_k_max},
        "digit_dp_checks": dp_checks,
        "large_T_checks": large_checks,
        "large_T_summary": large_summary,
        "rule150_block_rows": block_rows,
        "rule150_pow2_rows": pow_rows,
    }


def check_blackbox_query_certificates() -> Dict[str, Any]:
    checks = 0
    failures: List[str] = []
    table = ex.query_complexity_table()
    rows_by_rule = {row["rule"]: row for row in table["rows"]}
    for r in c.AFFINE_RULES:
        lin = c.linear_part_of_affine(r)
        for sample in rows_by_rule[r]["samples"]:
            T = sample["T"]
            poly = c.power_polynomial(lin, T) if c.LINEAR_TERMS[lin] else {}
            expected_queries = len(poly)
            checks += 1
            _fail(
                failures,
                sample["queries"] == expected_queries,
                f"query count rule {r} T={T}: {sample['queries']} != {expected_queries}",
            )
            if sample["support_formula"] is not None:
                checks += 1
                _fail(
                    failures,
                    sample["support_formula"] == expected_queries,
                    f"query formula rule {r} T={T}",
                )

    # Explicit worst-case values at dyadic block endpoints.
    wide_values = {
        90: {7: 8, 255: 256, 1023: 1024},
        60: {7: 8, 255: 256, 1023: 1024},
        102: {7: 8, 255: 256, 1023: 1024},
        150: {7: 11, 255: 341, 1023: 1365},
        170: {7: 1, 255: 1, 1023: 1},
        204: {7: 1, 255: 1, 1023: 1},
        240: {7: 1, 255: 1, 1023: 1},
    }
    for r, cases in wide_values.items():
        for T, want in cases.items():
            got = len(c.power_polynomial(r, T))
            checks += 1
            _fail(failures, got == want, f"wide query rule {r} T={T}: {got} != {want}")

    # AND/OR exact black-box counts on selected inside-row configurations.
    and_or_cases = [
        (128, 3, 3, 10, 7),   # interval [0,6] inside row 0..9 => 2T+1=7
        (128, 2, 3, 10, 0),   # interval [-1,5] leaves row => 0
        (192, 3, 3, 10, 4),   # [0,3] inside => T+1=4
        (252, 12, 3, 10, 1),  # clamp [9,12] to [9,9] => 1
        (160, 3, 3, 10, 4),   # progression 0,2,4,6 inside => 4
        (160, 2, 3, 10, 0),   # i-T=-1 outside => 0
        (250, 4, 2, 10, 3),   # progression 2,4,6 inside => 3
    ]
    for r, i, T, N, want in and_or_cases:
        got = and_or_blackbox_count(r, T, i, N)
        checks += 1
        _fail(failures, got == want, f"AND/OR blackbox rule {r} i={i} T={T} N={N}: {got} != {want}")

    return {
        "checks": checks,
        "failures": len(failures),
        "failure_details": failures[:10],
        "wide_T_values": wide_values,
        "and_or_cases": and_or_cases,
        "query_table_sample": table,
    }


def and_or_blackbox_count(rule: int, T: int, i: int, N: int) -> int:
    """Exact deterministic query complexity of an AND/OR rule on row length N."""
    if rule in (128, 254):
        lo, hi = i - T, i + T
        if rule == 128:
            return 2 * T + 1 if (lo >= 0 and hi < N) else 0
        lo2, hi2 = max(lo, 0), min(hi, N - 1)
        return max(0, hi2 - lo2 + 1)
    if rule in (192, 252):
        lo, hi = i - T, i
        if rule == 192:
            return T + 1 if (lo >= 0 and hi < N) else 0
        lo2, hi2 = max(lo, 0), min(hi, N - 1)
        return max(0, hi2 - lo2 + 1)
    if rule in (136, 238):
        lo, hi = i, i + T
        if rule == 136:
            return T + 1 if (lo >= 0 and hi < N) else 0
        lo2, hi2 = max(lo, 0), min(hi, N - 1)
        return max(0, hi2 - lo2 + 1)
    if rule in (160, 250):
        positions = [i - T + 2 * s for s in range(T + 1)]
        if rule == 160:
            return T + 1 if all(0 <= p < N for p in positions) else 0
        return sum(1 for p in positions if 0 <= p < N)
    raise ValueError(rule)


def check_slp_bounds_and_range() -> Dict[str, Any]:
    checks = 0
    failures: List[str] = []
    fixtures: List[Tuple[str, c.SLP]] = []
    for g in range(1, 11):
        fixtures.append((f"doubling_1_g{g}", c.doubling_slp(1, g)))
    for g in (4, 6, 8):
        fixtures.append((f"alternating_doubling_g{g}", c.alternating_doubling_slp(g, (0, 1))))
    for g in (4, 6, 8, 10):
        fixtures.append((f"fibonacci_g{g}", c.fibonacci_slp(g)))
    for idx, word in enumerate(_small_words()[:6]):
        fixtures.append((f"word_{idx}_len{len(word)}", c.slp_from_word(word)))

    max_visits = 0
    max_bound = 0
    fixture_rows = []
    for name, slp in fixtures:
        stats = c.slp_stats(slp)
        N = stats["length"][slp.root]
        word = c.slp_expand(slp)
        bound = 1 << (slp.g - 1)
        checks += 1
        _fail(failures, N == len(word), f"{name}: expansion length {len(word)} != {N}")
        checks += 1
        _fail(failures, N <= bound, f"{name}: N={N} > 2^(g-1)={bound}")
        checks += 1
        _fail(failures, max(stats["depth"]) <= slp.g, f"{name}: depth > g")
        # point queries
        positions = range(N) if N <= 128 else list(range(0, min(N, 16))) + [N // 2, N - 2, N - 1]
        for pos in positions:
            got, visits = c.slp_query_bit(slp, pos, count_visits=True)
            checks += 1
            _fail(failures, got == word[pos], f"{name}: point query {pos}")
            checks += 1
            _fail(failures, visits <= slp.g, f"{name}: point visits {visits} > g={slp.g}")
        # range query correctness and visit bound
        intervals: List[Tuple[int, int]]
        if N <= 64:
            intervals = [(lo, hi) for lo in range(0, N + 1) for hi in range(lo, N + 1)]
        else:
            intervals = [(0, N), (0, N // 2), (N // 2, N), (1, N - 1), (0, 0), (N, N)]
            intervals += [(lo, min(N, lo + 5)) for lo in range(0, min(N, 40), 3)]
        for lo, hi in intervals:
            for op in ("and", "or", "xor"):
                for parity in (None, 0, 1):
                    got, visits = c.slp_range_query(slp, lo, hi, op=op, parity=parity)
                    want = direct_range_query(word, lo, hi, op, parity)
                    checks += 1
                    _fail(
                        failures,
                        got == want,
                        f"{name}: range {op} parity={parity} [{lo},{hi}): {got} != {want}",
                    )
                    checks += 1
                    _fail(failures, visits <= 4 * slp.g + 1, f"{name}: range visits {visits} > 4g+1")
                    max_visits = max(max_visits, visits)
                    max_bound = max(max_bound, 4 * slp.g + 1)
        fixture_rows.append({
            "name": name,
            "g": slp.g,
            "N": N,
            "bound_2_pow_g_minus_1": bound,
            "tight": N == bound,
            "depth_max": max(stats["depth"]),
        })

    # Compressed AND/OR predictions vs cone simulation on grammar fixtures.
    pred_checks = 0
    for name, slp in fixtures:
        N = c.slp_stats(slp)["length"][slp.root]
        if N > 32:
            continue
        word = c.slp_expand(slp)
        for r in c.AND_OR_RULES:
            for T in range(0, 6):
                for i in range(-2, N + 2):
                    want, _ = c.simulate_cell_cone(r, T, i, lambda p, w=word: c.word_get_bit(w, p))
                    got, visits = c.predict_and_or_cell(r, T, i, slp)
                    checks += 1
                    pred_checks += 1
                    if got != want:
                        _fail(failures, False, f"{name}: AND/OR rule {r} T={T} i={i}: {got} != {want}")
                    checks += 1
                    _fail(failures, visits <= 4 * slp.g + 1, f"{name}: AND/OR visits {visits}")

    # Huge-T exact predictions on compressed rows, independent endpoint check.
    huge_checks = 0
    huge_T_cases = [10**18 + 7, (1 << 60) - 1, (1 << 61) + 12345]
    huge_row_slps = [
        ("doubling_ones_g8", c.doubling_slp(1, 8)),
        ("doubling_zeros_g8", c.doubling_slp(0, 8)),
        ("alternating_g8", c.alternating_doubling_slp(8, (0, 1))),
        ("fibonacci_g10", c.fibonacci_slp(10)),
    ]
    for name, slp in huge_row_slps:
        word = c.slp_expand(slp)
        N = len(word)
        for r in c.AND_OR_RULES:
            for T in huge_T_cases:
                for i in (0, N // 2, N - 1, -1, N + 2):
                    want = direct_and_or_prediction(r, T, i, word)
                    got, visits = c.predict_and_or_cell(r, T, i, slp)
                    huge_checks += 1
                    checks += 1
                    if got != want:
                        _fail(failures, False, f"huge T {name} rule {r} T={T} i={i}: {got} != {want}")
                    checks += 1
                    _fail(failures, visits <= 4 * slp.g + 1, f"huge T visits {visits}")

    return {
        "checks": checks,
        "failures": len(failures),
        "failure_details": failures[:10],
        "fixture_rows": fixture_rows,
        "max_observed_range_visits": max_visits,
        "max_visit_bound": max_bound,
        "compressed_and_or_prediction_checks": pred_checks,
        "huge_T_checks": huge_checks,
    }


def direct_range_query(word: Sequence[int], lo: int, hi: int, op: str, parity: Optional[int]) -> Any:
    vals = [
        int(word[j])
        for j in range(max(0, lo), min(len(word), hi))
        if parity is None or (j & 1) == parity
    ]
    if op == "and":
        return all(vals) if vals else True
    if op == "or":
        return any(vals) if vals else False
    out = 0
    for v in vals:
        out ^= v
    return out


def direct_and_or_prediction(rule: int, T: int, i: int, word: Sequence[int]) -> int:
    """Independent direct evaluation of the proved closed forms (for tests).

    Endpoints are checked before materialising a slice so huge T does not
    iterate over O(T) positions.
    """
    N = len(word)
    get = lambda j: int(word[j]) if 0 <= j < N else 0
    if rule == 128:
        if i - T < 0 or i + T >= N:
            return 0
        return int(all(get(j) for j in range(i - T, i + T + 1)))
    if rule == 254:
        lo, hi = max(i - T, 0), min(i + T, N - 1)
        return int(any(get(j) for j in range(lo, hi + 1))) if lo <= hi else 0
    if rule == 192:
        if i - T < 0 or i >= N:
            return 0
        return int(all(get(j) for j in range(i - T, i + 1)))
    if rule == 252:
        lo, hi = max(i - T, 0), min(i, N - 1)
        return int(any(get(j) for j in range(lo, hi + 1))) if lo <= hi else 0
    if rule == 136:
        if i < 0 or i + T >= N:
            return 0
        return int(all(get(j) for j in range(i, i + T + 1)))
    if rule == 238:
        lo, hi = max(i, 0), min(i + T, N - 1)
        return int(any(get(j) for j in range(lo, hi + 1))) if lo <= hi else 0
    if rule == 160:
        if i - T < 0 or i + T >= N:
            return 0
        return int(all(get(i - T + 2 * s) for s in range(T + 1)))
    if rule == 250:
        par = (i + T) & 1
        lo, hi = max(i - T, 0), min(i + T, N - 1)
        if (lo & 1) != par:
            lo += 1
        if (hi & 1) != par:
            hi -= 1
        return int(any(get(j) for j in range(lo, hi + 1, 2))) if lo <= hi else 0
    raise ValueError(rule)


def check_slp_point_vs_expansion_bound() -> Dict[str, Any]:
    """Verify the general depth<=g bound and tight doubling chain."""
    checks = 0
    failures: List[str] = []
    rows = []
    for g in range(1, 11):
        for b in (0, 1):
            slp = c.doubling_slp(b, g)
            N = c.slp_stats(slp)["length"][slp.root]
            checks += 1
            _fail(failures, N == (1 << (g - 1)), f"doubling g={g} N={N}")
            visits = []
            for pos in range(min(N, 64)):
                _, v = c.slp_query_bit(slp, pos, count_visits=True)
                visits.append(v)
            checks += 1
            _fail(failures, visits and max(visits) == g, f"doubling g={g} max visits {max(visits) if visits else None}")
            rows.append({"g": g, "bit": b, "N": N, "min_visits": min(visits), "max_visits": max(visits)})
    return {"checks": checks, "failures": len(failures), "failure_details": failures[:10], "rows": rows}


def check_boundary_and_cost_formulas() -> Dict[str, Any]:
    """Verify cone cost formulas and exact line-vs-ring boundary witnesses."""
    checks = 0
    failures: List[str] = []
    for N in (1, 3, 10):
        for T in (0, 1, 2, 4, 7):
            for i in (-3, 0, N // 2, N - 1, N + 2):
                costs = c.cone_costs(N, i, T)
                M = sum(1 for p in range(i - T, i + T + 1) if 0 <= p < N)
                checks += 1
                _fail(failures, costs["initial_row_queries"] == M, f"M mismatch N={N} i={i} T={T}")
                checks += 1
                _fail(failures, costs["cone_field_cells"] == (T + 1) ** 2, "cone field formula")
                checks += 1
                _fail(failures, costs["cone_rule_evaluations"] == T ** 2, "cone eval formula")
                # exact simulation evals count
                word = [1] * N
                _, evals = c.simulate_cell_cone(90, T, i, lambda p: c.word_get_bit(word, p))
                checks += 1
                _fail(failures, evals == T ** 2, f"simulation evals N={N} i={i} T={T}: {evals}")
    bw = ex.boundary_witness_table()
    for row in bw["rows"]:
        checks += 1
        _fail(failures, row["differ"], f"boundary witness rule {row['rule']} did not differ")
        if row["rule"] == 170:
            checks += 1
            _fail(failures, row["line_zero_padded"] == 0 and row["ring_mod_N"] == 1, "rule170 witness values")
        if row["rule"] == 90:
            checks += 1
            _fail(failures, row["line_zero_padded"] == 1 and row["ring_mod_N"] == 0, "rule90 witness values")
    return {"checks": checks, "failures": len(failures), "failure_details": failures[:10], "boundary_witnesses": bw}


def collect_checks() -> Dict[str, Any]:
    total_checks = 0
    total_failures = 0
    out: Dict[str, Any] = {}
    for name, fn in (
        ("rule_classification", check_rule_classification),
        ("truth_table_degrees", check_truth_table_degrees),
        ("trivial_literal_forms", check_trivial_literal_forms),
        ("and_or_forms", check_and_or_forms),
        ("nilpotent_two", check_nilpotent_two),
        ("affine_rules_and_offset", check_affine_rules_and_offset),
        ("additive_algebra", check_additive_algebra),
        ("blackbox_query_certificates", check_blackbox_query_certificates),
        ("slp_bounds_and_range", check_slp_bounds_and_range),
        ("slp_point_bound", check_slp_point_vs_expansion_bound),
        ("boundary_and_cost_formulas", check_boundary_and_cost_formulas),
    ):
        res = fn()
        out[name] = res
        total_checks += res["checks"]
        total_failures += res["failures"]
    out["totals"] = {
        "functions": 11,
        "checks": total_checks,
        "failures": total_failures,
    }
    return out
