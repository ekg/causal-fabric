"""Tests for Round-8 lane B4: adversarial audit of target B (Rule-110 claims)."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round7b_hardness import compressed_word as r7cw
from experiments.round7b_hardness import run_all as r7b_run_all  # noqa: F401
from experiments.round7b_hardness import slp as r7slp
from experiments.round8_rule110_adv import audit_checks as ac
from experiments.round8_rule110_adv import b3_audit
from experiments.round8_rule110_adv import run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round8_rule110_adv"


def _load_results():
    return json.loads((LANE / "data/results.json").read_text())


def test_committed_results_and_manifest_reproduce_exactly():
    committed = _load_results()
    recomputed = json.loads(json.dumps(run_all.collect()))
    assert recomputed == committed
    manifest = json.loads((LANE / "manifest.json").read_text())
    results_path = LANE / "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round8_rule110_adv.run_all"
    assert manifest["results_file"] == "results.json"
    assert manifest["results_sha256"] == hashlib.sha256(
        results_path.read_bytes()
    ).hexdigest()
    assert manifest["results_bytes"] == results_path.stat().st_size
    checks = committed["checks"]
    assert checks["total"] == 211015
    assert checks["failures"] == 0
    expected = {
        "rule_axis": 84598,
        "qary_encoding": 7145,
        "horizon_target": 19144,
        "periodic_seed": 21825,
        "slp_wrapper": 5372,
        "reductions": 1471,
        "b3_audit": 71460,
    }
    for name, count in expected.items():
        battery = checks["batteries"][name]
        assert battery["checks"] == count
        assert battery["failures"] == 0


def test_no_floats_or_nonfinite_values_in_committed_results():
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


def test_structural_and_rule_axis_findings():
    structural = _load_results()["checks"]["batteries"]["rule_axis"]["structural"]
    assert structural["affine_count"] == 16
    assert structural["left_permutive_count"] == 16
    assert structural["right_permutive_count"] == 16
    assert structural["bipermutive"] == [90, 105, 150, 165]
    assert structural["rule110_orbit"] == [110, 124, 137, 193]
    assert structural["rule30_orbit"] == [30, 86, 135, 149]
    tables = {
        tuple(ac.ind_rule(r, l, c, h) for l, c, h in
              [(0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1),
               (1, 0, 0), (1, 0, 1), (1, 1, 0), (1, 1, 1)])
        for r in range(256)
    }
    assert len(tables) == 256
    assert not ac.ind_rule(110, 0, 0, 0)


def test_qary_encoding_spot_checks():
    tms = dict(ac.fixture_tms())
    tm = tms["toggle_halt"]
    assert 2 + 2 * tm.n_states == 6
    for l in range(6):
        for c in range(6):
            for r in range(6):
                assert ac.ind_ca_rule(tm, l, c, r) == (
                    r7_qary_step(tm, l, c, r)
                )
    # One-step equivalence on a concrete encoded configuration.
    from experiments.round7b_hardness import ca_core as r7ca

    row = list(r7ca.encode_tm_config([0, 1, 0], 1, 0, tm))
    want = list(r7ca.encode_tm_config([0, 0, 0], 1, 1, tm))
    assert ac.ind_ca_step(row, tm) == want
    # Halting head absorbing.
    halt_row = list(r7ca.encode_tm_config([0, 1, 0], 1, 1, tm))
    assert ac.ind_ca_step(halt_row, tm) == halt_row


def r7_qary_step(tm, l, c, r):
    from experiments.round7b_hardness import ca_core as r7ca

    return r7ca.tm_ca_step_symbol(tm, l, c, r)


def test_periodic_seed_counterexample_and_ether():
    res = _load_results()["checks"]["batteries"]["periodic_seed"]
    ce = res["seed_padding_counterexample"]
    assert ce == {
        "seed": [0, 1, 0, 1],
        "pad": 0,
        "width": 4,
        "expansion": [0, 1, 0, 1],
        "minimal_period": 2,
    }
    builder = r7slp.slp_seed_padding([0, 1, 0, 1], 0, 4)
    expansion = ac.ind_expand(builder)
    assert expansion == (0, 1, 0, 1)
    assert r7slp.minimal_period(expansion) == 2
    assert r7slp.is_pure_periodic(expansion)
    witness = r7slp.slp_seed_padding([1, 0, 1], 0, 16)
    assert r7slp.minimal_period(ac.ind_expand(witness)) == 16
    assert not r7slp.is_pure_periodic(ac.ind_expand(witness))
    # Refined lemma: width >= 2|seed| => pure iff seed is all pad.
    for width in (4, 5, 6):
        all_pad = r7slp.slp_seed_padding([0, 0], 0, width)
        mixed = r7slp.slp_seed_padding([0, 1], 0, width)
        assert r7slp.is_pure_periodic(ac.ind_expand(all_pad))
        assert not r7slp.is_pure_periodic(ac.ind_expand(mixed))
    assert res["rule110_ether"] == {"preperiod": 0, "period": 7}
    assert res["rule30_ether"] == {"preperiod": 51, "period": 1428}


def test_slp_wrapper_and_description_root_collision():
    res = _load_results()["checks"]["batteries"]["slp_wrapper"]
    assert res["description_grammars_checked"] == 150
    collision = res["description_root_collision"]
    assert collision["words"] == [[0], [0, 1]]
    assert collision["description_length"] == 13

    b = r7slp.SLPBuilder()
    s0 = b.symbol(0)
    s1 = b.symbol(1)
    c = b.cat(s0, s1)
    b.root = c
    d_cat = tuple(r7cw.encode_slp_description(b))
    w_cat = ac.ind_expand(b)
    b.root = s0
    d_leaf = tuple(r7cw.encode_slp_description(b))
    w_leaf = ac.ind_expand(b)
    assert d_cat == d_leaf
    assert w_leaf == (0,) and w_cat == (0, 1)


def test_horizon_target_and_sweep_boundary():
    stats = _load_results()["checks"]["batteries"]["horizon_target"]
    assert stats["centered_window_checks"] == 10752
    assert len(stats["tau_encoding"]) == 8
    # Sample centered window: ring N=5, T=2, target 2 equals open-line shrink.
    row = (1, 0, 1, 1, 0)
    assert ac.ind_sim_binary(row, 110, 2)[2] == ac.ind_shrink(row, 110)
    # Sweep N=1 is the documented excluded boundary.
    parity = r7cw.DFA(2, 2, ((0, 1), (1, 0)), 0, (False, True))
    red = r7cw.sweep_reduction_for_dfa(parity)
    src = r7slp.SLPBuilder()
    src.set_word([1])
    try:
        red.target_slp_from_source(src)
        raise AssertionError("length-1 sweep source must raise")
    except ValueError:
        pass
    head = ac.ind_encode_sym(1, 0, 2, 2)
    tgt = r7cw.slp_replace_leftmost(src, head, [0, 1])
    row1 = ac.ind_ca_step(list(ac.ind_expand(tgt)), red.tm)
    _ts, st = ac.ind_decode_sym(row1[0], 2, 2)
    assert st is None


def test_findings_and_claims_ledger():
    results = _load_results()
    findings = results["findings"]
    by_id = {f["id"]: f for f in findings}
    assert set(by_id) == {f"B4-F{i}" for i in range(1, 14)}
    assert by_id["B4-F5"]["verdict"] == "pass_bounds/refuted_seed_encoding"
    assert by_id["B4-F4"]["verdict"] == "pass_refine/refuted_literal"
    assert by_id["B4-F2"]["verdict"] == "pass_local/open_binary_lift"
    assert by_id["B4-F9"]["verdict"] == "pass"
    assert by_id["B4-F10"]["verdict"] == "pass_bounded"
    assert by_id["B4-F11"]["verdict"] == "conditional_pass_with_gaps"
    assert "not_strong_reading" in by_id["B4-F12"]["verdict"]

    rows = list(csv.reader((LANE / "claims.tsv").open(), delimiter="\t"))
    header, body = rows[0], rows[1:]
    assert header == [
        "id", "claim", "status", "evidence", "source", "assumptions",
        "strongest_objection", "owner", "round",
    ]
    assert len(body) == 21
    assert all(len(row) == 9 for row in body)
    allowed = {
        "proved", "independently reproduced", "numerically supported",
        "conjectural", "refuted",
    }
    statuses = {row[2] for row in body}
    assert statuses <= allowed
    assert "refuted" in statuses
    assert "conjectural" in statuses
    assert "independently reproduced" in statuses
    assert "proved" in statuses
    notes = (LANE / "notes.md").read_text()
    assert "211,015 checks" in notes
    assert "seed=[0,1,0,1]" in notes
    assert "B3 BlockCA" in notes
    assert "degenerate" in notes


def test_b3_blockca_followup_audit_spot_checks():
    batteries = _load_results()["checks"]["batteries"]["b3_audit"]
    assert batteries["checks"] == 71460
    assert batteries["failures"] == 0
    enc = batteries["block_encoding"]
    no_go = batteries["no_go"]
    hard = batteries["hardness_structure"]
    assert enc["checks"] == 19351 and enc["failures"] == 0
    assert no_go["checks"] == 50953 and no_go["failures"] == 0
    assert no_go["q3_q4_pairs_checked"] == 12288
    assert no_go["witness_anf"]["3"]["max_anf_degree"] == 6
    assert no_go["witness_anf"]["4"]["max_anf_degree"] == 2
    assert hard["degenerate_tm_anf_degree"] == 1
    assert hard["circuit_anf_degrees"]["not1"]["max_anf_degree"] == 10
    assert hard["circuit_anf_degrees"]["nand2"]["max_anf_degree"] == 13
    assert hard["block_seed_padding"]["block_slp_nodes"] == 64
    assert hard["block_seed_padding"]["binary_slp_nodes"] == 70
    assert hard["block_seed_padding"]["width_bits"] == 2 ** 32
    # Direct independent spot checks of the no-go witness and degenerate TM.
    codes = (0, 1, 2)
    out0 = b3_audit.ind_center_block_after_binary_step((0, 0, 0), codes, 2, 0)
    out1 = b3_audit.ind_center_block_after_binary_step((1, 0, 0), codes, 2, 0)
    assert out0 == out1  # symbols 0 and 1 share the last (MSB) bit 0
    # Degenerate identity-move TM compiles to an affine block rule.
    from experiments.round7b_hardness import ca_core as r7ca

    tm = r7ca.TM(2, 1, {(0, 0): (0, 0, 0), (0, 1): (0, 1, 0)}, 0, frozenset())
    q = r7ca.tm_ca_alphabet_size(tm)
    assert q == 4 and ac.ceil_log2(q) == 2
    rule_fn = lambda l, c, r: ac.ind_ca_rule(tm, l, c, r)
    assert b3_audit.ind_block_rule_anf_max_degree(q, 2, rule_fn) == 1
    # q=3 L=2 injection count and an unused-code default check.
    assert len(list(__import__("itertools").permutations(range(4), 3))) == 24
    assert b3_audit.ind_block_rule(3, 2, lambda l, c, r: (l + c + r) % 3,
                                   3, 0, 0) == 0
    # Small block-SLP bit recoding exactness.
    block_slp = r7slp.slp_seed_padding([1, 2, 3], 0, 32)
    bit_slp = b3_audit.ind_recode_block_slp(block_slp, 4)
    assert ac.ind_expand(bit_slp) == b3_audit.ind_encode_bits(
        ac.ind_expand(block_slp), 4
    )
