"""Tests for Round 8 lane A3: additive/affine SLP prediction lower bounds."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round8_additive_bounds import checks as ch
from experiments.round8_additive_bounds import core as c
from experiments.round8_additive_bounds import run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round8_additive_bounds"

_CACHE = None


def _results():
    global _CACHE
    if _CACHE is None:
        _CACHE = json.loads((LANE / "data/results.json").read_text())
    return _CACHE


def test_committed_results_and_manifest_reproduce_exactly():
    committed = _results()
    recomputed = json.loads(json.dumps(run_all.collect()))
    assert recomputed == committed
    manifest = json.loads((LANE / "manifest.json").read_text())
    results_path = LANE / "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round8_additive_bounds.run_all"
    assert manifest["results_file"] == "results.json"
    assert manifest["results_sha256"] == hashlib.sha256(
        results_path.read_bytes()
    ).hexdigest()
    assert manifest["results_bytes"] == results_path.stat().st_size
    assert manifest["deterministic"] is True
    checks = committed["checks"]
    assert checks["total_checks"] == 37471
    assert checks["total_failures"] == 0
    expected = {
        "rule_equivalence": 22491,
        "support_structural": 1240,
        "model_s_algorithms": 5451,
        "hardness_reduction": 265,
        "communication": 223,
        "boundary": 7779,
        "negative_scope": 22,
    }
    for name, count in expected.items():
        battery = checks["per_battery"][name]
        assert battery["checks"] == count
        assert battery["failures"] == 0
        assert committed["batteries"][name]["failures"] == 0


def test_no_floats_in_committed_results():
    def walk(value):
        if isinstance(value, dict):
            for v in value.values():
                walk(v)
        elif isinstance(value, list):
            for v in value:
                walk(v)
        else:
            assert not isinstance(value, float), value

    walk(_results())


def test_rule_equivalence_and_affine_reductions_fresh():
    # Rule102 target shift and Rule90 doubled time on a fresh small word.
    word = (1, 0, 1, 1, 0, 0, 1)
    slp = c.slp_from_word(word)
    for T in range(0, 5):
        for i in range(-1, 9):
            assert c.predict_word(word, 102, T, i, "line") == c.predict_word(
                word, 60, T, i + T, "line"
            )
            assert c.predict_word(word, 90, T, i, "line") == c.predict_word(
                word, 60, 2 * T, i + T, "line"
            )
    # Exact support-enumeration rule reductions via the SLP API.
    for T in range(0, 5):
        for i in range(0, len(word)):
            assert c.predict_rule90_via_rule60(slp, T, i, "line") == c.predict_word(
                word, 90, T, i, "line"
            )
            assert c.predict_rule102_via_rule60(slp, T, i, "line") == c.predict_word(
                word, 102, T, i, "line"
            )
            assert c.predict_rule90_via_rule60(slp, T, i, "ring") == c.predict_word(
                word, 90, T, i, "ring"
            )
            assert c.predict_rule102_via_rule60(slp, T, i, "ring") == c.predict_word(
                word, 102, T, i, "ring"
            )
    # Rule 60 from at most two Rule 90 queries.
    for T in range(0, 6):
        for i in range(0, len(word)):
            def q90(t, pos):
                return c.predict_word(word, 90, t, pos, "line")

            assert c.predict_word(word, 60, T, i, "line") == c.rule60_from_rule90_queries(
                q90, T, i
            )
    # Affine complement: Rule195 = Rule60 XOR 1 for T>=1, Rule105 = Rule150 XOR (T mod 2).
    for T in range(0, 5):
        for i in range(len(word)):
            const195 = c.affine_accumulation(T, c.polynomial_terms(c.linear_part_rule(195)))
            assert c.predict_word(word, 195, T, i, "ring") == (
                c.predict_word(word, 60, T, i, "ring") ^ const195
            )
            const105 = c.affine_accumulation(T, c.polynomial_terms(c.linear_part_rule(105)))
            assert c.predict_word(word, 105, T, i, "ring") == (
                c.predict_word(word, 150, T, i, "ring") ^ const105
            )
    # Open-boundary witnesses that refute two-sided identities.
    assert c.predict_word((1, 0, 0), 90, 2, 0, "open") == 1
    assert c.predict_word((1, 0, 0), 60, 4, 2, "open") == 0
    # One-sided rules do agree open=line on interior targets.
    for rule in (60, 102, 170, 204, 240):
        assert c.predict_word((0, 1, 0, 1), rule, 3, 1, "open") == c.predict_word(
            (0, 1, 0, 1), rule, 3, 1, "line"
        )


def test_support_formulas_and_exact_query_separation_fresh():
    for T in range(0, 32):
        subs = c.submasks(T)
        assert c.frobenius_support_offsets(60, T) == sorted(subs)
        assert c.frobenius_support_offsets(102, T) == sorted(-s for s in subs)
        assert c.frobenius_support_offsets(90, T) == sorted(2 * s - T for s in subs)
    # Rule 150 all-ones exact sizes and period-3 zero pattern.
    for k in range(1, 8):
        T = (1 << k) - 1
        support = set(c.frobenius_support_offsets(150, T))
        assert len(support) == c.rule150_all_ones_support_size(k)
        assert len(support) == (4 * (1 << k) - ((-1) ** k)) // 3
        zeros = c._rule150_zero_e_set(k)
        assert support == {e - T for e in range(2 * T + 1) if e not in zeros}
    # Model Q exact query count on a fresh instance.
    assert c.blackbox_query_complexity(60, 7, 7, 16, "line") == 8
    assert c.blackbox_query_complexity(150, 7, 7, 16, "line") == 11
    # Model-S algorithms on all-ones horizons are much cheaper than support.
    word = (0, 1, 1, 0, 1, 0, 0, 1) * 4
    slp = c.slp_from_word(word)
    T = 63
    r60 = c.predict_rule60_interval(slp, T, 16, "line")
    r150 = c.predict_rule150_all_ones_line(slp, 6, 16, "line")
    assert r60["blocks"] == 1
    assert r60["bit"] == c.predict_word(word, 60, T, 16, "line")
    assert r150["bit"] == c.predict_word(word, 150, T, 16, "line")
    assert r60["summary_visits"] < c.wide_row_support_size(60, T)
    assert r150["summary_visits"] < c.wide_row_support_size(150, T)


def test_subset_sum_slp_encoding_and_hardness_instances_fresh():
    # Encoding positions for a fresh weight list.
    weights = [2, 3, 4]
    inst = c.build_subset_sum_slp(weights, 0)
    assert inst["N"] == 128
    word = inst["slp"].expand(max_len=4096)
    expected = set()
    for mask in range(1 << len(weights)):
        q = sum(1 << i for i in range(len(weights)) if (mask >> i) & 1)
        s = sum(weights[i] for i in range(len(weights)) if (mask >> i) & 1)
        expected.add(q * inst["B"] + s)
    assert {idx for idx, bit in enumerate(word) if bit} == expected
    # Hard 4-variable formula metadata from committed results.
    hard = _results()["batteries"]["hardness_reduction"]["end_to_end"]
    big = [row for row in hard if row["nvars"] == 4 and len(row["clauses"]) == 3]
    assert len(big) == 1
    row = big[0]
    assert row["grammar_nodes"] == 178
    assert row["N_log2"] == 37
    assert row["m_weights"] == 14
    assert row["support_size"] == 16384
    assert row["T_bits"] == 37
    assert row["trailing_ones_T"] == 0
    assert row["all_equal"] is True
    assert row["cone_inside_60"] and row["cone_inside_90"] and row["cone_inside_102"]
    # Canonical dyadic gap witness.
    gap = _results()["batteries"]["boundary"]["dyadic_gap"]
    assert gap["weights"] == [1, 2, 4, 8]
    assert gap["general_nodes"] == 14
    assert gap["dyadic_lower_bound"] == 50
    assert gap["all_blocks_distinct"] is True
    # Fresh end-to-end on a small formula: SAT parity == Rules 60/90/102.
    res = c.hardness_instance_from_cnf(2, [[(0, 1)], [(1, 1)]])
    assert res["all_equal"] is True
    assert res["sat_parity"] == 1
    assert res["rule60_bit"] == res["rule90_bit"] == res["rule102_bit"] == 1


def test_communication_class_bounds_and_scope_flags():
    res = _results()["batteries"]["communication"]
    assert res["failures"] == 0
    fixture = res["fixtures"][0]
    assert fixture["rule"] == 60 and fixture["model"] == "line"
    assert fixture["N"] == 5
    assert fixture["distinct_masks"] == 15
    assert fixture["lower_bits"] == 4
    # Fresh exact T=0 class count: N identity masks -> ceil_log2 N bits.
    for N in (3, 4, 5, 8):
        table = c.query_class_table(60, N, range(N), [0], "line")
        assert table["distinct_masks"] == N
        assert table["one_way_lower_bits_when_delta_fits"] == c.ceil_log2(N)
    # Delta grammar witness distinguishes two masks.
    w = c.slp_delta(4, 2).expand(max_len=64)
    assert c.predict_word(w, 60, 0, 2, "line") == 1
    assert c.predict_word(w, 60, 0, 1, "line") == 0
    neg = _results()["batteries"]["negative_scope"]
    assert neg["no_hardness_from_failed_search"] is True
    assert "open" in neg["rule150_status"]
    assert neg["rule150_subcube_scan"]["checked"] == 60
    assert neg["rule150_subcube_scan"]["proper_subcubes"] == 0
    assert neg["rule150_support_sequence"] == [3, 5, 11, 21, 43, 85, 171, 341, 683, 1365]


def test_claims_ledger_schema_and_required_statuses():
    rows = list(
        csv.DictReader(
            (LANE / "claims.tsv").open(), delimiter="\t"
        )
    )
    assert len(rows) == 20
    ids = [r["id"] for r in rows]
    assert len(set(ids)) == len(ids)
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    for r in rows:
        assert set(r.keys()) == {
            "id",
            "claim",
            "status",
            "evidence",
            "source",
            "assumptions",
            "strongest_objection",
            "owner",
            "round",
        }
        assert r["status"] in allowed
        assert r["claim"].strip()
        assert r["evidence"].strip()
        assert r["owner"] == "round8-a3-additive-bounds"
    by_id = {r["id"]: r for r in rows}
    assert by_id["AB-12"]["status"] == "proved"
    assert "⊕P" in by_id["AB-12"]["claim"]
    assert "unless P=⊕P" in by_id["AB-12"]["claim"]
    assert "open" in by_id["AB-15"]["claim"].lower()
    assert by_id["AB-15"]["status"] == "conjectural"
    assert "no hardness" in by_id["AB-15"]["claim"].lower()


def test_empty_formula_and_empty_clause_edge_handling():
    """A5 follow-up edge fix: total CNF reduction including empty cases."""
    r0 = c.hardness_instance_from_cnf(0, [])
    assert r0["sat_parity"] == 1
    assert r0["subset_sum_parity"] == 1
    assert r0["rule60_bit"] == r0["rule90_bit"] == r0["rule102_bit"] == 1
    assert r0["all_equal"] is True

    r_empty_clause = c.hardness_instance_from_cnf(0, [[]])
    assert r_empty_clause["sat_parity"] == 0
    assert r_empty_clause["subset_sum_parity"] == 0
    assert r_empty_clause["rule60_bit"] == r_empty_clause["rule90_bit"] == r_empty_clause["rule102_bit"] == 0
    assert r_empty_clause["all_equal"] is True
    assert r_empty_clause["cone_inside_60"] and r_empty_clause["cone_inside_90"] and r_empty_clause["cone_inside_102"]

    w, t = c.cnf_to_subset_sum(0, [[]])
    inst = c.build_subset_sum_slp(w, t)
    assert t < inst["B"]
    assert inst["grammar_nodes"] > 0

    r3 = c.hardness_instance_from_cnf(3, [[]])
    assert r3["sat_parity"] == 0 and r3["all_equal"] is True
    assert r3["cone_inside_60"] and r3["cone_inside_90"] and r3["cone_inside_102"]
