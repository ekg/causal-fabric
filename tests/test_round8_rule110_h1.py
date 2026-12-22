"""Tests for Round-8 lane B1: H1/H110-ring lift for fixed binary Rule 110."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round8_rule110_h1 import checks as ch
from experiments.round8_rule110_h1 import core as c
from experiments.round8_rule110_h1 import hypotheses as h
from experiments.round8_rule110_h1 import run_all
from experiments.reference import ca as ref_ca

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round8_rule110_h1"

EXPECTED_BATTERY_COUNTS = {
    "rule110_structure": 42,
    "window_normal_form": 107176,
    "periodic_block_slp": 38,
    "pure_periodic_collapse": 12455,
    "single_pad_obstruction": 444,
    "block_dilation": 139,
    "lifting_arithmetic": 100,
    "models_and_counts": 91,
    "orbit_transfer": 969,
    "qary_wrapper_pipeline": 4738,
}


def _load_results():
    return json.loads((LANE / "data/results.json").read_text())


def test_committed_results_and_manifest_reproduce_exactly():
    committed = _load_results()
    recomputed = json.loads(json.dumps(run_all.collect()))
    assert recomputed == committed
    manifest = json.loads((LANE / "manifest.json").read_text())
    results_path = LANE / "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round8_rule110_h1.run_all"
    assert manifest["results_file"] == "results.json"
    assert manifest["results_sha256"] == hashlib.sha256(results_path.read_bytes()).hexdigest()
    assert manifest["results_bytes"] == results_path.stat().st_size
    checks = committed["checks"]
    assert checks["total_checks"] == 126192
    assert checks["total_failures"] == 0
    for name, count in EXPECTED_BATTERY_COUNTS.items():
        battery = checks["batteries"][name]
        assert battery["checks"] == count, name
        assert battery["failures"] == 0, name
    assert sum(EXPECTED_BATTERY_COUNTS.values()) == checks["total_checks"]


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

    walk(_load_results())


def test_models_hypotheses_theorems_and_claims_ledger():
    assert h.MODEL_IDS == ["M1", "M2", "M3", "M4", "M5", "M6"]
    assert set(h.MODEL_DEFINITIONS) == set(h.MODEL_IDS)
    assert h.MODEL_DEFINITIONS["M4"]["upper_bound"].startswith("EXPTIME")
    assert h.MODEL_DEFINITIONS["M3"]["upper_bound"].startswith("PSPACE")
    assert h.MODEL_DEFINITIONS["M1"]["upper_bound"] == "P (direct simulation / cone)"
    assert h.MODEL_DEFINITIONS["M5"]["fixed_binary_110_hardness"].startswith("in P")
    # Rule-specific hypotheses: verified implications, unverified Rule-110 premise.
    assert h.HYPOTHESES["H1_block(r)"]["status"].startswith("conjectural")
    assert h.HYPOTHESES["H1_smallring(r)"]["status"].startswith("conjectural")
    assert h.HYPOTHESES["H1_literal_seed_padding_only"]["status"] == "refuted"
    assert h.HYPOTHESES["H1_pure_periodic_only"]["status"] == "refuted"
    by_id = {t["id"]: t for t in h.THEOREMS}
    assert by_id["T6-lift-exptime"]["status"] == "proved"
    assert by_id["T7-lift-pspace"]["status"] == "proved"
    assert by_id["T8-hypothesis-separation"]["status"] == "proved"
    assert by_id["T15-rule110-status"]["status"] == "conjectural"
    assert "H1_block(110)" in by_id["T15-rule110-status"]["hypotheses"]
    assert "H1_smallring(110)" in by_id["T15-rule110-status"]["hypotheses"]
    assert len(h.OBSTRUCTIONS) == 8
    assert len(h.REFUTED_VARIANTS) == 8
    assert len(h.REQUIRED_CONDITIONS) == 8
    assert len(h.complexity_table()) == 8

    # claims.tsv: exact columns, unique ids, allowed status labels.
    allowed = {
        "proved",
        "independently reproduced",
        "numerically supported",
        "conjectural",
        "refuted",
    }
    with (LANE / "claims.tsv").open(newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert len(rows) == 23
    assert len({row["id"] for row in rows}) == 23
    for row in rows:
        assert row["status"] in allowed, row
        assert row["owner"] == "round8-b1-h1-theory"
        assert row["round"] == "8"
        assert row["claim"] and row["evidence"]
    statuses = {row["id"]: row["status"] for row in rows}
    assert statuses["R8B1-10"] == "conjectural"
    assert statuses["R8B1-11"] == "conjectural"
    assert statuses["R8B1-20"] == "refuted"


def test_rule110_and_elementary_rule_counts():
    table = c.rule_table(110)
    assert table == (0, 1, 1, 1, 0, 1, 1, 0)
    assert c.rule_orbit(110) == (110, 124, 137, 193)
    assert c.rule_orbit(30) == (30, 86, 135, 149)
    assert [r for r in range(256) if c.is_linear_rule(r)] == [
        0, 60, 90, 102, 150, 170, 204, 240
    ]
    assert sum(c.is_affine_rule(r) for r in range(256)) == 16
    assert sum(c.is_left_permutive(r) for r in range(256)) == 16
    assert sum(c.is_right_permutive(r) for r in range(256)) == 16
    assert not c.is_linear_rule(110) and not c.is_affine_rule(110)
    assert not c.is_left_permutive(110) and not c.is_right_permutive(110)


def test_window_normal_form_and_reference_agreement():
    # Cross-check local evolution against the reference calibration module.
    for rule in (30, 90, 110, 170, 204, 255):
        for n in (1, 2, 3, 5, 7):
            row = tuple(((i * 5 + n + rule) % 2) for i in range(n))
            for t in range(0, 5):
                assert c.evolve_ring(row, rule, t) == ref_ca.evolve(row, rule, t)
    # Window normal form spot checks: ring N vs window 2T+1 and open line.
    row = (1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0)
    n = len(row)
    for t in range(0, 4):
        for i in range(n):
            ring_val = c.ring_prediction(row, 110, i, t)
            window = c.ring_window(row, i, t)
            assert ring_val == c.ring_prediction(window, 110, t, t)
            if c.safe_open_index(n, i, t):
                assert ring_val == c.open_prediction(row, 110, i, t)
    # N=1, T=1 analytic tightness witness.
    assert c.ring_prediction((1,), 110, 0, 1) == 0
    assert c.open_prediction((1,), 110, 0, 1) == 1
    res = _load_results()["checks"]["batteries"]["window_normal_form"]
    assert res["details"]["narrow_pairs_checked"] == 40
    assert res["details"]["narrow_pairs_with_witness"] == 40


def test_periodic_block_slp_and_certificate_checker():
    before = [((1, 1, 0), 1 << 40)]
    seed = (1, 0, 0, 1, 1)
    after = [((0, 1, 0, 1), 1 << 30)]
    slp, root, n = c.build_periodic_block_slp(before, seed, after)
    assert n == 3 * (1 << 40) + 5 + 4 * (1 << 30)
    stats = slp.stats(root)
    assert stats["nodes"] <= 100
    assert stats["total_bits"] <= 2000
    assert stats["length"] == n
    for idx in [0, 1 << 39, 3 * (1 << 40), 3 * (1 << 40) + 2,
                3 * (1 << 40) + 5, n - 1]:
        assert slp.query(root, idx) == c.expected_periodic_bit(before, seed, after, idx)
        bit, visits = slp.query_stats(root, idx)
        assert bit == slp.query(root, idx)
        assert visits <= stats["depth_nodes"]
    # Tiny expansion matches.
    slp2, root2, n2 = c.build_periodic_block_slp(
        [((1, 1, 0), 2)], seed, [((0, 1, 0, 1), 3)]
    )
    assert slp2.expand(root2) == c.expand_periodic_blocks(
        [((1, 1, 0), 2)], seed, [((0, 1, 0, 1), 3)]
    )
    assert n2 == 6 + 5 + 12
    # Explicit H1_block certificate checker on trivial instances.
    T = 5
    cert = c.verify_window_certificate(110, [((0,), T)], (0,), [((0,), T)], T, 0)
    assert cert["ok"] and cert["length"] == 2 * T + 1 and cert["prediction"] == 0
    cert_bad = c.verify_window_certificate(110, [((0,), T)], (0,), [((0,), T)], T, 1)
    assert not cert_bad["ok"]
    # A small nonzero certificate: window width 3 (T=1), row [1,0,0] target 1
    # at time 1: Rule 110 f(1,0,0)=0.
    cert2 = c.verify_window_certificate(110, [((1, 0, 0), 1)], (), [], 1, 0)
    assert cert2["ok"] and cert2["prediction"] == 0
    assert not c.verify_window_certificate(110, [((1, 0, 0), 1)], (), [], 2, 0)["ok"]


def test_periodic_collapse_and_single_pad_obstruction():
    ether = (0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 1)
    assert c.periodic_orbit(ether, 110) == (0, 7)
    assert c.periodic_orbit(ether, 30) == (51, 1428)
    for t in (0, 3, 17, 1 << 20, (1 << 40) + 12345):
        val, pre, per = c.periodic_prediction(ether, 110, 5, t)
        t_eq = t if t < pre else pre + (t - pre) % per
        assert val == c.evolve_ring(ether, 110, t_eq)[5]
    mixed = (0, 0) + (0, 1, 0) + (1, 1, 1, 1, 1)
    assert c.single_symbol_pad_representations(mixed, max_seed=1) == []
    assert c.single_block_pad_representations(mixed, max_seed=1) == []
    assert c.minimal_period((1, 0) * 4) == 2
    assert c.minimal_period(mixed) is None or c.minimal_period(mixed) == len(mixed)


def test_block_dilation_and_arithmetic_tables():
    table = c.block_dilation_table(8)
    assert [row["worst_dilation"] for row in table] == [2 * b - 1 for b in range(1, 9)]
    assert all(row["equals_2b_minus_1"] for row in table)
    assert all(row["union_radius_for_all_3b_bits"] == row["block_bits"] for row in table)
    assert c.cone_eval_count(9, 4) == 16
    assert c.cone_init_count(9, 4) == 9
    assert c.cone_eval_count(4, 4) == 12
    res = _load_results()["checks"]["batteries"]["lifting_arithmetic"]
    assert res["failures"] == 0
    rows = res["details"]["rows"]
    assert len(rows) == 12
    assert all(row["slp_nodes_bound"] < 1000 for row in rows)
    bad = res["details"]["bad_growth_rows"]
    assert len(bad) == 5
    assert bad[-1]["bad_count_bits"] == 1024 + 1
    assert bad[-1]["good_count_bits"] == 10 + 2


def test_orbit_transfer_and_qary_wrapper():
    # Reflection identity spot check.
    row = (1, 0, 1, 1, 0)
    rev = tuple(reversed(row))
    for t in range(0, 4):
        ev = c.evolve_ring(row, 110, t)
        rev_ev = c.evolve_ring(rev, c.reflect_rule(110), t)
        assert all(rev_ev[len(row) - 1 - i] == ev[i] for i in range(len(row)))
    # Local 2-TM q-ary wrapper spot check.
    tm = c.SingleTapeTM(
        states=3,
        halt_state=2,
        transition={(0, 0): (1, 0, 1), (1, 0): (2, 1, 0)},
    )
    T = 2
    n_window = 2 * T + 1
    p = T - 1  # target tape coordinate 1 maps to ring index T
    row = c.expand_periodic_blocks([((0,), p)], (c.encode_head(0, 0, tm.states),),
                                   [((0,), n_window - p - 1)])
    assert len(row) == n_window
    ca_row = c.tm_ca_evolve_ring(row, tm, T)
    tape, head, state = c.tm_ca_decode_row(ca_row, tm)
    assert state == tm.halt_state
    assert tape[-1] == 0
    assert tape[p + 1] == 1  # the scan/write target coordinate
    res = _load_results()["checks"]["batteries"]["qary_wrapper_pipeline"]
    assert res["failures"] == 0
    assert res["details"]["off_center_checks"] == 216
    # The literal q-ary seed+padding form still works when the background is
    # uniform blank and the seed is at the left; check via the helper.
    assert c.single_symbol_pad_representations((1, 0, 1, 0, 0, 0), max_seed=2) == []
    assert (3, 0, 3) in c.single_symbol_pad_representations(
        (1, 0, 1, 0, 0, 0), max_seed=3
    )
