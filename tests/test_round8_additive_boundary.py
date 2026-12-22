"""Exact deterministic tests for Round-8 lane A4 (additive boundaries)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from experiments.round8_additive_boundary import audit, core

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round8_additive_boundary"


def _results():
    return json.loads((LANE / "data" / "results.json").read_text())


def _manifest():
    return json.loads((LANE / "manifest.json").read_text())


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rb(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def _brute_ring(word, rule, T):
    N = len(word)
    cur = [int(b) & 1 for b in word]
    for _ in range(T):
        cur = [_rb(rule, cur[(i - 1) % N], cur[i], cur[(i + 1) % N]) for i in range(N)]
    return cur


def _brute_open(word, rule, T):
    N = len(word)
    cur = [int(b) & 1 for b in word]
    for _ in range(T):
        cur = [
            _rb(
                rule,
                cur[i - 1] if i > 0 else 0,
                cur[i],
                cur[i + 1] if i + 1 < N else 0,
            )
            for i in range(N)
        ]
    return cur


def _brute_infinite(word, rule, T, target):
    N = len(word)
    pad = T + 2
    lo = min(0, target) - pad
    hi = max(N - 1, target) + pad
    width = hi - lo + 1
    cur = [0] * width
    for j, b in enumerate(word):
        cur[j - lo] = int(b) & 1
    for _ in range(T):
        nxt = [0] * width
        for idx in range(1, width - 1):
            nxt[idx] = _rb(rule, cur[idx - 1], cur[idx], cur[idx + 1])
        cur = nxt
    return cur[target - lo]


# ---------------------------------------------------------------------------
# Committed artifacts and full reproduction
# ---------------------------------------------------------------------------


def test_results_and_manifest_hashes():
    res = _results()
    man = _manifest()
    out = LANE / "data" / "results.json"
    assert _sha256(out) == man["results_sha256"]
    assert out.stat().st_size == man["results_bytes"]
    for name, digest in man["source_sha256"].items():
        assert _sha256(LANE / name) == digest
    assert res["parameters"] == man["parameters"]
    assert res["lane"] == "round8_additive_boundary"
    assert res["checks"]["total"] == {"checks": 374526, "failures": 0}
    total = 0
    for name, battery in res["checks"].items():
        if name == "total":
            continue
        assert battery["failures"] == 0, name
        total += battery["checks"]
    assert total == 374526


def test_full_collect_checks_reproduces_totals():
    res = audit.collect_checks()
    assert res["total"] == {"checks": 374526, "failures": 0}
    expected = {
        "rule_and_affine_accumulation": 25643,
        "boundary_separations": 209628,
        "reflection_and_open_algorithms": 47982,
        "ring_wrap_and_cancellation": 38800,
        "time_encoding": 2355,
        "periodic_reduction": 4960,
        "dyadic_scope_and_grammar_shapes": 45158,
    }
    assert {k: res[k]["checks"] for k in expected} == expected
    assert all(res[k]["failures"] == 0 for k in expected)


# ---------------------------------------------------------------------------
# Models, rules and affine constants
# ---------------------------------------------------------------------------


def test_rule_classification_and_step_semantics():
    assert list(core.AFFINE_RULES) == [
        0, 15, 51, 60, 85, 90, 102, 105, 150, 153, 165, 170, 195, 204, 240, 255
    ]
    assert list(core.ADDITIVE_RULES) == [0, 60, 90, 102, 150, 170, 204, 240]
    assert list(core.SYMMETRIC_LINEAR_D) == [0, 90, 150, 204]
    assert core.polynomial_terms(90) == (-1, 1)
    assert core.polynomial_terms(150) == (-1, 0, 1)
    assert core.polynomial_terms(170) == (-1,)
    assert core.polynomial_terms(240) == (1,)
    for rule in core.AFFINE_RULES:
        for N in (1, 2, 3):
            for mask in range(1 << N):
                word = core.mask_to_word(mask, N)
                for T in (0, 1, 2):
                    assert core.evolve_mask(mask, rule, N, T, "ring") == core.word_to_mask(
                        _brute_ring(word, rule, T)
                    )
                    assert core.evolve_mask(mask, rule, N, T, "open") == core.word_to_mask(
                        _brute_open(word, rule, T)
                    )


def test_affine_constant_accumulation():
    res = _results()["checks"]["rule_and_affine_accumulation"]
    assert res["ring_infinite_affine_constant_checks"] == 20480
    assert res["open_affine_constant_mismatches"] == 872
    first = res["open_affine_constant_first_witness"]
    assert first["N"] == 1 and first["T"] == 2 and first["rule"] == 15
    assert first["mask"] == 0 and first["target"] == 0
    assert first["got"] == 1 and first["want"] == 0 and first["s_T"] == 0
    # Fresh check of the minimal open witness.
    assert _brute_open([0], 15, 2)[0] == 1
    assert _brute_open([0], 240, 2)[0] == 0
    assert core.affine_accumulation(2, core.polynomial_terms(240)) == 0
    # Ring/infinite formula on a representative affine rule.
    for rule in core.AFFINE_RULES:
        D = core.polynomial_terms(core.linear_part_rule(rule))
        linear = core.linear_part_rule(rule)
        s = core.affine_accumulation(5, D) if core.rule_constant_term(rule) else 0
        word = [1, 0, 1, 1]
        ring_aff = _brute_ring(word, rule, 5)
        ring_lin = _brute_ring(word, linear, 5)
        assert all((ring_aff[i] ^ ring_lin[i]) == s for i in range(4))


# ---------------------------------------------------------------------------
# Boundary models and minimal witnesses
# ---------------------------------------------------------------------------


def test_boundary_minimal_witnesses():
    res = _results()["checks"]["boundary_separations"]
    assert res["ring_vs_infinite"]["first_all"] == {
        "N": 1, "T": 1, "rule": 15, "mask": 1, "word": [1], "target": 0,
        "ring": 0, "infinite": 1,
    }
    assert res["ring_vs_infinite"]["first_additive"]["rule"] == 60
    assert res["ring_vs_infinite"]["first_additive"]["ring"] == 0
    assert res["ring_vs_infinite"]["first_additive"]["infinite"] == 1
    assert res["ring_vs_infinite_N_gt_2T"]["first_all"]["N"] == 3
    assert res["ring_vs_infinite_N_gt_2T"]["first_all"]["T"] == 1
    assert res["ring_vs_infinite_N_gt_2T"]["first_additive"]["rule"] == 60
    assert res["ring_vs_infinite_N_gt_2T"]["interior_mismatches"] == 0
    assert res["open_vs_infinite"]["first_all"]["N"] == 1
    assert res["open_vs_infinite"]["first_all"]["rule"] == 15
    assert res["open_vs_infinite"]["first_additive"]["rule"] == 90
    assert res["open_vs_infinite"]["first_additive"]["N"] == 2
    assert res["open_vs_infinite"]["never_differ_in_box"] == [
        0, 51, 60, 102, 170, 204, 240, 255
    ]
    # Fresh brute recomputation of representative witnesses.
    assert _brute_ring([1], 15, 1)[0] == 0
    assert _brute_infinite([1], 15, 1, 0) == 1
    assert _brute_ring([0, 0, 1], 15, 1)[0] == 0
    assert _brute_infinite([0, 0, 1], 15, 1, 0) == 1
    assert _brute_ring([1, 0], 90, 2)[0] == 0
    assert _brute_open([1, 0], 90, 2)[0] == 1
    assert _brute_infinite([1, 0], 90, 2, 0) == 0
    outside = res["outside_block_T0"]["first_witness"]
    assert outside == {
        "N": 1, "T": 0, "rule": 90, "mask": 1, "word": [1],
        "target": -1, "ring": 1, "infinite": 0, "open": 0,
    }


def test_padding_counterexamples_and_sufficiency():
    res = _results()["checks"]["boundary_separations"]
    padded = res["padded_next_power_of_two"]
    assert padded["vs_ring_N"]["first_additive"] == {
        "N": 3, "T": 1, "rule": 60, "mask": 4, "word": [0, 0, 1],
        "target": 0, "M": 4, "padded": 0, "other": 1,
        "comparison": "vs_ring_N",
    }
    assert padded["vs_infinite"]["first_additive"]["N"] == 3
    assert padded["vs_infinite"]["first_additive"]["T"] == 2
    assert padded["vs_infinite"]["first_additive"]["rule"] == 60
    assert padded["vs_open"]["first_all"]["rule"] == 15
    assert padded["padded_open"]["first_additive"]["rule"] == 90
    assert padded["padded_open"]["first_additive"]["N"] == 3
    assert padded["padded_open"]["first_additive"]["T"] == 2
    assert res["padding_sufficiency_M_ge_N_plus_T"] == {
        "checks": 15680, "failures": 0, "condition": "M >= N + T"
    }
    viol = res["padding_violation_M_lt_N_plus_T"]["first_additive"]
    assert viol["N"] == 2 and viol["T"] == 2 and viol["M"] == 3
    assert viol["rule"] == 60 and viol["padded"] == 1 and viol["infinite"] == 0
    p_open = res["padded_open_violation_M_gt_N"]["first_additive"]
    assert p_open["N"] == 2 and p_open["T"] == 2 and p_open["M"] == 3
    assert p_open["rule"] == 90 and p_open["padded_open"] == 0 and p_open["open"] == 1
    # Fresh direct check of the sufficient condition M >= N + T on a case.
    word = [1, 0, 1]
    N, T, M, rule = 3, 2, 5, 150
    padded_ring = core.padded_ring_bit(core.word_to_mask(word), N, M, rule, T, 2)
    assert padded_ring == _brute_infinite(word, rule, T, 2)
    # Fresh check of open padding failure N=2,M=3,T=2,word [0,1],Rule 90.
    assert core.padded_open_bit(0b10, 2, 3, 90, 2, 1) == 0
    assert _brute_open([0, 1], 90, 2)[1] == 1


def test_open_infinite_classification():
    per_rule = _results()["checks"]["boundary_separations"]["open_vs_infinite"][
        "first_per_rule"
    ]
    assert per_rule["0"] is None
    assert per_rule["60"] is None
    assert per_rule["102"] is None
    assert per_rule["170"] is None
    assert per_rule["204"] is None
    assert per_rule["240"] is None
    assert per_rule["255"] is None
    assert per_rule["51"] is None
    for rule in (15, 85, 90, 105, 150, 153, 165, 195):
        assert per_rule[str(rule)] is not None, rule
    assert per_rule["90"]["N"] == 2 and per_rule["90"]["T"] == 2
    assert per_rule["90"]["open"] == 1 and per_rule["90"]["infinite"] == 0
    # Fresh one-sided linear checks on a slightly larger sample.
    for rule in (0, 60, 102, 170, 204, 240):
        for N in (1, 2, 3, 4):
            for mask in range(1 << N):
                word = core.mask_to_word(mask, N)
                for T in (0, 1, 2, 3, 4):
                    open_row = _brute_open(word, rule, T)
                    for i in range(N):
                        assert open_row[i] == _brute_infinite(word, rule, T, i)


def test_frobenius_truncation_fails_open():
    cert = _results()["checks"]["ring_wrap_and_cancellation"][
        "truncated_shift_noncommutation"
    ]
    assert cert["L_rows"] == [0, 1]
    assert cert["R_rows"] == [2, 0]
    assert cert["LR_rows"] == [0, 2]
    assert cert["RL_rows"] == [1, 0]
    assert cert["LR_plus_RL_rows"] == [1, 2]
    assert cert["L2_plus_R2_rows"] == [0, 0]
    assert cert["L_plus_R_squared_rows"] == [1, 2]
    assert cert["commutes"] is False
    assert cert["open_rule90_T2_is_identity"] is True
    word = [1, 0]
    assert _brute_open(word, 90, 2)[0] == 1
    assert _brute_infinite(word, 90, 2, 0) == 0
    assert core.predict_infinite_slp_terms(core.slp_from_word(word), 90, 2, 0)["bit"] == 0
    assert core.open_bit(1, 2, 90, 2, 0) == 1


# ---------------------------------------------------------------------------
# Reflection reduction and open algorithms
# ---------------------------------------------------------------------------


def test_reflection_reduction():
    res = _results()["checks"]["reflection_and_open_algorithms"]
    assert res["reflection_linear_checks"] == 6192
    assert res["reflection_affine_injection_checks"] == 10320
    assert res["reflected_slp_checks"] == 5222
    assert res["reflected_slp_failures"] == 0
    assert res["one_sided_open_equals_infinite_checks"] == 9288
    assert res["open_matrix_brute_checks"] == 3360
    assert res["open_matrix_hugeT_checks"] == 1920
    assert res["open_matrix_slp_checks"] == 3840
    assert res["reflection_failure_count"] == 1052
    per_rule = res["reflection_fail_first_per_rule"]
    for rule in (0, 51, 90, 105, 150, 165, 204, 255):
        assert per_rule[str(rule)] is None, rule
    assert per_rule["170"]["reflection_plain"] == 1
    assert per_rule["170"]["open"] == 0
    assert per_rule["60"]["reflection_plain"] == 0
    assert per_rule["60"]["open"] == 1
    # Fresh reflective check for all symmetric linear rules up to N=3, T<=3.
    for rule in core.SYMMETRIC_LINEAR_D:
        for N in (1, 2, 3):
            for mask in range(1 << N):
                word = core.mask_to_word(mask, N)
                reflected = core.reflected_block_word(word)
                M = 2 * N + 2
                for T in (0, 1, 2, 3):
                    ref_row = _brute_ring(reflected, rule, T)
                    open_row = _brute_open(word, rule, T)
                    assert ref_row[:N] == open_row
                slp = core.slp_from_word(word)
                ref_slp = core.reflected_extension_slp(slp)
                assert core.slp_expand(ref_slp, max_len=1000) == reflected
                assert core.predict_ring_slp(ref_slp, rule, 2, 0)["bit"] == _brute_open(word, rule, 2)[0]


def test_open_matrix_algorithm():
    # Fresh brute comparison for all affine rules and small N.
    for rule in core.AFFINE_RULES:
        for N in (1, 2, 3, 4):
            for T in (0, 1, 2, 3, 5):
                Mdata = core.open_matrix_power(rule, N, T)
                for mask in range(1 << N):
                    v0 = mask | (1 << N)
                    out, _ = core.gf2_mat_vec(Mdata["rows"], v0, Mdata["size"])
                    assert (out & ((1 << N) - 1)) == core.word_to_mask(
                        _brute_open(core.mask_to_word(mask, N), rule, T)
                    )
    # Huge T against direct orbit reduction on selected cases.
    def reduce(x, N, rule, T):
        seen, seq = {}, []
        cur = x
        t = 0
        while cur not in seen:
            seen[cur] = t
            seq.append(cur)
            cur = core.mask_step(cur, rule, N, "open")
            t += 1
        pre, per = seen[cur], t - seen[cur]
        return seq[T] if T < pre else seq[pre + (T - pre) % per]

    for rule in (15, 90, 150, 204):
        for N in (2, 3, 4):
            for T in (1 << 20, (1 << 20) - 1, (1 << 64) - 1):
                Mdata = core.open_matrix_power(rule, N, T)
                for mask in range(1 << N):
                    v0 = mask | (1 << N)
                    out, _ = core.gf2_mat_vec(Mdata["rows"], v0, Mdata["size"])
                    assert (out & ((1 << N) - 1)) == reduce(mask, N, rule, T)


# ---------------------------------------------------------------------------
# Ring wrap, cancellation, dyadic formula scope
# ---------------------------------------------------------------------------


def test_ring_polynomial_and_cancellation():
    res = _results()["checks"]["ring_wrap_and_cancellation"]
    assert res["small_map_checks"] == 36720
    assert res["wide_map_checks"] == 1760
    assert res["first_cancellation_N1"] == {
        "N": 1, "T": 1, "rule": 60, "support": [], "support_size": 0,
        "raw_unfolded_terms": 2,
    }
    assert res["first_cancellation_N2"]["rule"] == 90
    assert res["first_cancellation_N2"]["support"] == []
    assert res["first_cancellation_nondyadic"]["N"] == 3
    assert res["first_cancellation_nondyadic"]["T"] == 3
    assert res["first_cancellation_nondyadic"]["rule"] == 60
    assert res["first_cancellation_nondyadic"]["support"] == [1, 2]
    nil = res["nilpotence_index"]
    assert nil["90"]["8"] == 4
    assert nil["90"]["16"] == 8
    assert nil["102"]["8"] == 8
    assert nil["60"]["4"] == 4
    assert nil["150"]["8"] is None
    assert nil["90"]["3"] is None
    # Fresh support equality on selected rules/sizes.
    for rule in (60, 90, 150):
        D = core.polynomial_terms(rule)
        for N in (1, 2, 3, 4, 5, 8):
            for T in range(0, 7):
                support = core.ring_poly_power(D, T, N)["support"]
                for mask in range(1 << N):
                    got = 0
                    for i in range(N):
                        if core.ring_linear_bit_from_mask(mask, support, N, i):
                            got |= 1 << i
                    assert got == core.evolve_mask(mask, rule, N, T, "ring")


def test_dyadic_formula_scope():
    res = _results()["checks"]["ring_wrap_and_cancellation"]
    assert res["dyadic_formula_checks"] == 74
    assert res["dyadic_formula_failures"] == 0
    assert res["dyadic_high_bit_checks"] == 120
    hb = res["high_bit_shortcut_nondyadic_witness"]
    assert hb == {
        "N": 3, "T": 4, "rule": 60, "ceil_log2_N": 2,
        "support": [0, 1], "note": "dyadic shortcut would predict the zero map",
    }
    assert res["nondyadic_rule90_witness"]["N"] == 3
    assert res["nondyadic_rule90_witness"]["T"] == 2
    assert res["nondyadic_rule90_witness"]["support"] == [1, 2]
    r150 = res["nondyadic_rule150_table"]
    assert r150["T1_support"] == r150["T2_support"] == r150["T3_support"] == [0, 1, 2]
    w = res["nondyadic_concrete_witness"]
    assert w["ring_bit"] == 1 and w["infinite_bit"] == 0 and w["padded_ring_N4_bit"] == 0
    # Fresh checks.
    assert core.ring_poly_power(core.polynomial_terms(90), 2, 3)["support"] == (1, 2)
    assert core.ring_poly_power(core.polynomial_terms(60), 4, 3)["support"] == (0, 1)
    assert core.ring_poly_power(core.polynomial_terms(90), 4, 4)["support"] == ()
    assert core.ring_bit(0b001, 3, 90, 2, 1) == 1
    assert _brute_infinite([1, 0, 0], 90, 2, 1) == 0


# ---------------------------------------------------------------------------
# Binary time, huge-T exact algorithms, periodic reduction
# ---------------------------------------------------------------------------


def test_binary_time_exact_algorithms():
    res = _results()["checks"]["time_encoding"]
    assert res["ring_hugeT_checks"] == 1984
    assert res["huge_infinite_closed_checks"] == 261
    assert res["huge_dyadic_checks"] == 80
    scaling = res["support_scaling"]
    assert len(scaling) == 10
    for row in scaling:
        assert row["equals_T_plus_1"] is True
        assert row["support_size"] == (1 << row["L"]) == int(row["T"]) + 1
    assert scaling[-1]["L"] == 10 and scaling[-1]["T_bits"] == 10
    dyadic_rows = res["huge_dyadic_rows"]
    assert len(dyadic_rows) == 8
    assert all(r["failures"] == 0 and r["canonical"] for r in dyadic_rows)
    r128 = [r for r in dyadic_rows if r["H"] == 128][0]
    assert r128["T_bits"] == 120
    assert r128["node_evaluations"] == 257
    assert r128["matrix_multiplications"] == 510
    # Fresh huge-T ring check: Rule 90 N=4 at T=2^20 is the zero map.
    T = 1 << 20
    info = core.ring_poly_power(core.polynomial_terms(90), T, 4)
    assert info["support"] == ()
    assert info["cyclotomic_multiplications"] == 21
    for mask in range(16):
        # Orbit-reduced direct simulation: on N=4 Rule 90 is nilpotent at T>=2.
        assert core.mask_step(core.mask_step(mask, 90, 4, "ring"), 90, 4, "ring") == 0
    # Fresh huge coefficient closed form check.
    T = (1 << 64) - 1
    assert core.coefficient_infinite(core.polynomial_terms(90), T, T) == 1
    assert core.closed_form_infinite(90, T, T) == 1
    assert core.coefficient_infinite(core.polynomial_terms(150), T, 0) == core.coefficient_infinite(
        core.polynomial_terms(150), T, 0
    )


def test_periodic_reduction():
    res = _results()["checks"]["periodic_reduction"]
    assert res["checks"] == 4960 and res["huge_checks"] == 3168
    assert res["failures"] == 0
    pattern = (1, 1, 0)
    for rule in core.AFFINE_RULES:
        for T in (0, 1, 3, 9):
            brute = core.periodic_row_bruteforce(pattern, rule, T)
            for i in range(3):
                assert core.periodic_row_formula(pattern, rule, T, i)["bit"] == brute[i]
    # Huge T on non-dyadic ring N=6 (period 3 divides 6) vs ring polynomial.
    N, T, rule = 6, (1 << 64) - 1, 150
    word = tuple(pattern[i % 3] for i in range(N))
    mask = core.word_to_mask(word)
    support = core.ring_poly_power(core.polynomial_terms(rule), T, N)["support"]
    for i in range(N):
        want = core.ring_linear_bit_from_mask(mask, support, N, i)
        assert core.periodic_row_formula(pattern, rule, T, i)["bit"] == want


# ---------------------------------------------------------------------------
# SLP versus canonical dyadic and dyadic contraction scope
# ---------------------------------------------------------------------------


def test_slp_size_gap_and_shapes():
    res = _results()["checks"]["dyadic_scope_and_grammar_shapes"]
    enum = res["slp_enumeration"]
    assert enum["counts_by_g"] == {
        "1": 2, "2": 2, "3": 8, "4": 44, "5": 368, "6": 4468
    }
    assert enum["total"] == 4892
    assert enum["n4_gaps"] == []
    assert enum["n8_gaps_count"] == 26
    gap = enum["min_gap_witness"]
    assert gap["word"] == [1, 0, 0, 1, 0, 0, 0, 0]
    assert gap["min_g"] == 6 and gap["canonical_nodes"] == 8
    # Rebuild the arbitrary grammar from stored nodes and check word/size.
    b = core.SLP()
    ids = []
    for node in gap["arbitrary_nodes"]:
        if node[0] == "bit":
            ids.append(b.bit(node[1]))
        else:
            ids.append(b.cat(ids[node[1]], ids[node[2]]))
    b.root = ids[-1]
    assert core.slp_expand(b, max_len=1000) == tuple(gap["word"])
    assert core.slp_reachable_count(b) == 6
    assert not core.is_canonical_dyadic(b)
    canon = core.slp_from_word(gap["word"])
    assert core.slp_reachable_count(canon) == 8
    assert core.is_canonical_dyadic(canon)

    shapes = res["shape_witnesses"]
    same = shapes["same_g_same_N_same_word"]
    assert same["balanced"]["nodes"] == same["left_fold"]["nodes"] == 5
    assert same["balanced"]["depth"] == 3
    assert same["left_fold"]["depth"] == 4
    assert same["balanced"]["canonical_dyadic"] is True
    assert same["left_fold"]["canonical_dyadic"] is False
    nd = shapes["non_dyadic_N3"]
    assert nd["balanced"]["canonical_dyadic"] is False
    assert nd["padded_to_N4"]["canonical_dyadic"] is True
    assert res["padded_dyadic_infinite_failures"] == 0
    assert res["padded_dyadic_ring_mismatches"] == 612
    pw = res["padded_dyadic_ring_first_witness"]
    assert pw["N"] == 3 and pw["M"] == 4 and pw["rule"] == 15 and pw["T"] == 1
    assert pw["padded_ring"] == 1 and pw["ring_N"] == 0


def test_dyadic_contraction_scope():
    res = _results()["checks"]["dyadic_scope_and_grammar_shapes"]
    assert res["dyadic_small_checks"] == 38400
    assert res["rejection_checks"] == 8
    assert res["rejection_failures"] == 0
    # Fresh small dyadic checks for all affine rules at N=1,2,4.
    for H in (0, 1, 2):
        N = 1 << H
        for mask in range(1 << N):
            word = core.mask_to_word(mask, N)
            slp = core.slp_from_word(word)
            assert core.is_canonical_dyadic(slp)
            for rule in core.AFFINE_RULES:
                for T in (0, 1, 2, 3, 5):
                    for i in range(N):
                        assert core.predict_dyadic(slp, rule, T, i, "ring")["bit"] == _brute_ring(
                            word, rule, T
                        )[i]
                    for i in (-1, 0, N - 1, N):
                        assert core.predict_dyadic(slp, rule, T, i, "infinite")["bit"] == _brute_infinite(
                            word, rule, T, i
                        )
    with pytest.raises(ValueError):
        core.predict_dyadic(core.slp_from_word((1, 0, 1)), 90, 1, 0, "ring")
    with pytest.raises(core.ModelError):
        core.predict_dyadic(core.slp_from_word((1, 0, 1, 0)), 90, 1, 0, "open")
    with pytest.raises(core.NotAffineRuleError):
        core.predict_dyadic(core.slp_from_word((1, 0, 1, 0)), 30, 1, 0, "ring")


def test_resource_caps():
    with pytest.raises(core.ResourceLimitError):
        core.frobenius_support_infinite(
            core.polynomial_terms(90), (1 << 12) - 1, max_terms=100
        )
    with pytest.raises(core.ResourceLimitError):
        core.slp_expand(core.dyadic_zero(20), max_len=1000)
    with pytest.raises(core.ResourceLimitError):
        core.predict_infinite_slp_cells(
            core.slp_from_word(tuple([1, 0, 1, 0, 1, 0])), 90, 10, 2, max_cells=3
        )
