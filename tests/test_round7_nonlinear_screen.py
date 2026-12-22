"""Tests for Round-7 lane 6: nonlinear ECA structural screen."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round7_nonlinear_screen import checks as ch
from experiments.round7_nonlinear_screen import dynamics as dyn
from experiments.round7_nonlinear_screen import queries as qry
from experiments.round7_nonlinear_screen import rules as R
from experiments.round7_nonlinear_screen import structure as S
from experiments.round7_nonlinear_screen.slp import SLP

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round7_nonlinear_screen"


def test_truth_and_affine_classification():
    res = ch.check_rule_classification()
    assert res["failures"] == 0
    assert res["linear_rules"] == [0, 60, 90, 102, 150, 170, 204, 240]
    assert res["linear_count"] == 8
    assert res["affine_count"] == 16
    assert res["affine_nonlinear_rules"] == [15, 51, 85, 105, 153, 165, 195, 255]
    assert res["nonlinear_count"] == 240
    assert res["degree_distribution"] == {0: 2, 1: 14, 2: 112, 3: 128}
    assert res["left_permutive_count"] == 16
    assert res["right_permutive_count"] == 16
    assert res["bipermutive_rules"] == [90, 105, 150, 165]
    assert res["monotone_count"] == 20
    assert res["unate_rules_count"] == 104
    assert res["nonlinear_local_conjugates_to_affine_count"] == 0
    assert res["block2_nonlinear_hit_count"] == 0
    assert res["block2_affine_rules_with_hit"] == res["affine_rules"]
    # Named calibration rules and local-table convention.
    assert [R.rule_output(90, l, c, h) for l, c, h in [(0, 0, 0), (1, 0, 1), (0, 1, 0)]] == [0, 0, 0]
    assert R.rule_output(170, 0, 0, 1) == 1
    assert R.rule_output(204, 1, 0, 0) == 0
    assert R.rule_output(204, 0, 1, 0) == 1
    tab = R.local_table(90, 1)
    assert tab[0b101] == 0  # l=1,c=0,h=1 -> 1 XOR 1
    assert tab[0b100] == 1  # l=1,c=0,h=0 -> 1
    assert R.local_table(128, 1)[0b111] == 1
    assert R.local_table(128, 1)[0b110] == 0


def test_structural_classes_relations_windows_and_cheap_counts():
    relations = S.find_shift_relations(6)
    specs = {}
    for r in range(256):
        kind = S.derive_window_spec(r, 6)
        if kind is not None:
            specs[r] = kind
    classes = S.classify_cheap_classes(relations, specs)
    assert len(relations) == 72
    assert classes["relation_nonlinear_count"] == 64
    assert classes["window_rules"] == [32, 128, 136, 160, 192, 238, 250, 251, 252, 254]
    assert classes["window_count"] == 10
    assert classes["cheap_nonlinear_count"] == 74
    assert classes["unresolved_nonlinear_count"] == 166
    assert classes["relation_window_overlap"] == []
    # Every minimal relation has total power <= 4; max local radius 3.
    totals = [v["minimal"]["total_power"] for v in relations.values()]
    assert max(totals) == 4
    assert set((v["minimal"]["a"], v["minimal"]["p"], v["minimal"]["s"]) for v in relations.values()) >= {
        (1, 1, 0),
        (1, 1, 1),
        (1, 1, -1),
        (1, 2, 0),
        (2, 1, 0),
        (2, 2, 0),
    }
    # Exact formulas for the 10 window rules.
    assert specs[32] == "centered_alternating_and"
    assert specs[251] == "centered_alternating_or"
    assert specs[160] == "centered_parity2_and"
    assert specs[250] == "centered_parity2_or"
    assert specs[128] == "centered_and_all"
    assert specs[254] == "centered_or_all"
    # Direct brute validation of every relation formula on a small ring.
    for r, rel in relations.items():
        n = 5
        bits = [(i * 5 + r) & 1 for i in range(n)]
        slp = SLP.from_bits(bits)
        state = sum(b << i for i, b in enumerate(bits))
        for T in range(0, 6):
            y = dyn.evolve_ring(state, r, n, T)
            for i in range(n):
                assert qry.query_relation_rule(slp, r, i, T, n, rel) == ((y >> i) & 1)
    # Direct brute validation of every window formula including narrow odd/even rings.
    for r, kind in specs.items():
        tabs = R.iterate_tables(r, 6)
        for t in range(1, 7):
            assert S._window_table(kind, t) == tabs[t]
        for n in (3, 4, 5, 6):
            bits = [(i + 1) % 3 % 2 for i in range(n)]
            slp = SLP.from_bits(bits)
            state = sum(b << i for i, b in enumerate(bits))
            for T in range(0, 6):
                y = dyn.evolve_ring(state, r, n, T)
                for i in range(n):
                    assert qry.query_window_rule(slp, r, i, T, n, kind) == ((y >> i) & 1)


def test_local_algebraic_structure_and_conservation():
    # Only affine rules have affine F^1; only 4 non-affine rules reach affine F^t by t<=6.
    affine_f1 = []
    nonaffine_reaching = []
    for r in range(256):
        tabs = R.iterate_tables(r, 6)
        if R.local_map_is_affine(tabs[1], 1):
            affine_f1.append(r)
        if not R.is_affine(r):
            if any(R.local_map_is_affine(tabs[t], t) for t in range(2, 7)):
                nonaffine_reaching.append(r)
    assert len(affine_f1) == 16
    assert nonaffine_reaching == [8, 64, 239, 253]
    # Degree distribution of local rule and two named nonlinear degree sequences.
    assert R.anf_degree(30) == 2
    assert R.anf_degree(110) == 3
    assert R.anf_degree(184) == 2
    assert R.anf_degree(128) == 3
    tabs30 = R.iterate_tables(30, 6)
    assert [R.table_algebraic_degree(tabs30[t], t) for t in range(1, 7)] == [2, 3, 5, 7, 9, 11]


def test_finite_ring_scan_and_n_dependence():
    n_values = (4, 5, 6, 7, 8)
    scan = dyn.scan_rings(range(256), n_values)
    for n in n_values:
        weight = [r for r in range(256) if scan[r][n]["weight_conserved"]]
        assert weight == [170, 184, 204, 226, 240]
        assert scan[204][n]["is_identity"]
        assert scan[170][n]["is_shift_right"]
        assert scan[240][n]["is_shift_left"]
        assert scan[0][n]["is_constant_map"]
        assert scan[255][n]["is_constant_map"]
    assert scan[90][8]["eventual_constant_bit"] == 0
    assert scan[90][5]["eventual_constant_bit"] is None
    assert scan[90][8]["eventually_invariant"]
    assert not scan[90][5]["eventually_invariant"]
    # Local static eventual invariance implies ring eventual invariance.
    relations = S.find_shift_relations(6)
    for r, rel in relations.items():
        m = rel["minimal"]
        if m["s"] == 0 and m["p"] == 1:
            for n in n_values:
                assert scan[r][n]["eventually_invariant"]
    # Local F^2-constant rules match ring eventual constant bit.
    for r, bit in ((0, 0), (8, 0), (64, 0), (239, 1), (253, 1), (255, 1)):
        for n in n_values:
            assert scan[r][n]["eventual_constant_bit"] == bit


def test_slp_engine_exact():
    res = ch.check_slp_engine()
    assert res["failures"] == 0
    assert res["checks"] > 5000
    # Explicit builder sanity.
    slp = SLP.from_periodic([0, 1, 1], 5)
    assert slp.length == 15
    assert [slp.cell(i) for i in (0, 1, 2, 3, 4, 14)] == [0, 1, 1, 0, 1, 1]
    c0 = SLP.constant(0, 1000)
    assert c0.length == 1000 and c0.cell(999) == 0
    assert c0.range_summary(0, 1000).all_zero == (True, True)


def test_compressed_queries_small_and_huge():
    rels = S.find_shift_relations(6)
    specs = {
        r: k for r in range(256) if (k := S.derive_window_spec(r, 6)) is not None
    }
    # Small brute validation over a reduced parameter set (full data has larger caps).
    small = ch.check_compressed_queries(n_values=(5, 7, 8, 12), t_values=(0, 1, 2, 5, 8))
    assert small["failures"] == 0
    assert small["huge_periodic_failures"] == 0
    assert small["thue_morse_failures"] == 0
    assert small["huge_n"] == 262140
    assert small["huge_max_slp_size"] <= 40
    assert small["huge_max_cell_node_visits"] <= 200
    assert small["huge_max_range_node_visits"] <= 150
    # Huge constant/periodic row query with a tiny grammar; no expansion.
    n = 1 << 20
    slp = SLP.from_periodic([0, 1], n // 2)
    assert slp.length == n and slp.size <= 30
    for r in (128, 160, 32, 4, 2, 30):
        if r in rels:
            val = qry.query_relation_rule(slp, r, 12345, 17, n, rels[r])
            assert val in (0, 1)
        elif r in specs:
            val = qry.query_window_rule(slp, r, 12345, 17, n, specs[r])
            assert val in (0, 1)
    # A rule outside both classes must not silently be queried by these dispatch paths.
    missing = [r for r in range(256) if (not R.is_affine(r)) and r not in rels and r not in specs]
    assert len(missing) == 166 and 30 in missing and 110 in missing and 184 in missing


def test_data_manifest_claims_and_scope():
    data_path = LANE / "data" / "results.json"
    assert data_path.exists()
    raw = data_path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    data = json.loads(raw)
    assert data["total_checks"] == 209280
    assert data["total_failures"] == 0
    assert data["aggregates"]["cheap_nonlinear_count"] == 74
    assert data["aggregates"]["unresolved_nonlinear_count"] == 166
    assert data["aggregates"]["relation_rules_count"] == 72
    assert data["aggregates"]["window_rules_count"] == 10
    assert data["caps"]["local_map_depth"] == 6
    assert data["caps"]["ring_scan_n_values"] == [3, 4, 5, 6, 7, 8, 9, 10]
    notes = (LANE / "notes.md").read_text()
    claims_text = (LANE / "claims.tsv").read_text()
    assert digest in notes
    assert digest in claims_text
    rows = list(csv.reader((LANE / "claims.tsv").open(), delimiter="\t"))
    assert len(rows) == 12
    assert all(len(row) == 9 for row in rows)
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted", "refuted/negative", "proved for each stated N", "proved for t<=6 bounded search", "proved for stated deterministic rows", "proved for tested ranges / exact algorithm"}
    for row in rows[1:]:
        assert row[0].startswith("L7-L6-C")
        assert row[2] in allowed
