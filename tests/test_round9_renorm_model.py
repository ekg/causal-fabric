from __future__ import annotations

from fractions import Fraction
import hashlib
from itertools import product
import json
from pathlib import Path

import pytest

from experiments.round9_renorm_model import core

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round9_renorm_model"
ACCEPTED_STATUSES = {
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
}


def _tiny_machine(name, q, input_alpha, output_alpha, trans, outs):
    states = tuple(range(q))
    transition = {}
    output = {}
    idx = 0
    for s in states:
        for u in input_alpha:
            transition[(s, u)] = trans[idx]
            output[(s, u)] = outs[idx]
            idx += 1
    return core.MealyMachine(
        name=name,
        input_alphabet=tuple(input_alpha),
        output_alphabet=tuple(output_alpha),
        states=states,
        transition=transition,
        output=output,
        initial_states=frozenset(states),
        meta={
            "kind": "tiny_test_machine",
            "declared_input_symbol_bits": core.alphabet_bits(len(input_alpha)),
            "declared_output_symbol_bits": core.alphabet_bits(len(output_alpha)),
        },
    )


def test_eca_convention_and_initial_state_parsing():
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                assert core.eca_bit(90, l, c, h) == (l ^ h)
                assert core.eca_bit(102, l, c, h) == (c ^ h)
                assert core.eca_bit(170, l, c, h) == h
                assert core.eca_bit(204, l, c, h) == c
    assert core.alphabet_bits(1) == 0
    assert core.alphabet_bits(2) == 1
    assert core.alphabet_bits(3) == 2
    assert core.alphabet_bits(4) == 2
    assert core.alphabet_bits(5) == 3
    with pytest.raises(ValueError):
        core.alphabet_bits(0)

    assert core.parse_initial_states("all", 2) == frozenset({0, 1, 2, 3})
    assert core.parse_initial_states("zero", 2) == frozenset({0})
    assert core.parse_initial_states(2, 2) == frozenset({2})
    assert core.parse_initial_states([1, 3], 2) == frozenset({1, 3})
    with pytest.raises(ValueError):
        core.parse_initial_states([], 2)
    with pytest.raises(ValueError):
        core.parse_initial_states(4, 2)
    assert core.initial_declaration_label("all", 2) == "all"
    assert core.initial_declaration_label("zero", 2) == "background_zero"
    assert core.initial_declaration_label(2, 2) == "singleton:2"

    # Rule 90 on a width-1 ring sees (b,b,b), so l XOR h = 0 always.
    assert core.step_row(90, 1, "ring", 1, ()) == 0
    # Rule 204 is the identity independent of boundary inputs.
    for w in (1, 2, 3):
        for state in range(1 << w):
            assert core.step_row(204, w, "port", state, (1, 0)) == state
            assert core.step_row(204, w, "open", state, ()) == state
            assert core.step_row(204, w, "ring", state, ()) == state
    # Width-1 port cell uses both external inputs as its left/right neighbours.
    assert core.step_row(90, 1, "port", 0, (1, 0)) == 1
    assert core.step_row(90, 1, "port", 0, (1, 1)) == 0


def test_ca_block_transducer_structure():
    for w in range(1, 5):
        for boundary_model in core.BOUNDARY_MODELS:
            for output_convention in core.OUTPUT_CONVENTIONS:
                m = core.ca_block_transducer(90, w, boundary_model, "all", output_convention)
                core.validate_mealy(m)
                assert len(m.states) == 1 << w
                assert len(m.initial_states) == 1 << w
                assert len(m.input_alphabet) == (4 if boundary_model == "port" else 1)
                assert m.meta["declared_interface_bits_per_step"] == (
                    4 if boundary_model == "port" else 2
                )
                if w == 1:
                    assert set(m.output_alphabet) <= {(0, 0), (1, 1)}
                    if output_convention == "current_edge":
                        assert len(m.output_alphabet) == 2
                    else:
                        assert 1 <= len(m.output_alphabet) <= 2
                elif output_convention == "current_edge":
                    assert len(m.output_alphabet) == 4
                for s in m.states:
                    for u in m.input_alphabet:
                        nxt, out = m.step(s, u)
                        if output_convention == "current_edge":
                            assert out == core.ca_state_edge(w, s)
                        else:
                            assert out == core.ca_state_edge(w, nxt)
                        assert nxt == core.step_row(90, w, boundary_model, s, u)

    m_zero = core.ca_block_transducer(110, 3, "open", "zero")
    assert m_zero.initial_states == frozenset({0})
    assert m_zero.meta["initial_declaration"] == "background_zero"
    m_explicit = core.ca_block_transducer(110, 2, "port", [1, 3])
    assert m_explicit.initial_states == frozenset({1, 3})
    with pytest.raises(ValueError):
        core.ca_block_transducer(90, 0, "port")
    with pytest.raises(ValueError):
        core.ca_block_transducer(90, 2, "bad-boundary")


def test_refinement_matches_brute_on_tiny_machines():
    # Exhaustive: q=2, input alphabet size 2, output alphabet size 2.
    input_alpha = (0, 1)
    output_alpha = (0, 1)
    n_entries = 2 * 2
    count = 0
    for trans in product(range(2), repeat=n_entries):
        for outs in product(range(2), repeat=n_entries):
            m = _tiny_machine(f"q2_{count}", 2, input_alpha, output_alpha, trans, outs)
            _, refinement = core.refinement_partition(m)
            _, brute = core.behavioral_equivalence_brute(m, max_word_len=1)
            assert core.partitions_equivalent(refinement, brute, m.states)
            count += 1
    assert count == 256

    # Exhaustive: q=3, single input symbol, binary output.
    count = 0
    for trans in product(range(3), repeat=3):
        for outs in product(range(2), repeat=3):
            m = _tiny_machine(f"q3_{count}", 3, (0,), (0, 1), trans, outs)
            _, refinement = core.refinement_partition(m)
            _, brute = core.behavioral_equivalence_brute(m, max_word_len=2)
            assert core.partitions_equivalent(refinement, brute, m.states)
            count += 1
    assert count == 216

    # Explicit equivalent-state machine and distinguishing-state machine.
    equiv = _tiny_machine(
        "equiv", 2, (0,), (0, 1), trans=(1, 0), outs=(1, 1)
    )
    classes, part = core.refinement_partition(equiv)
    assert len(classes) == 1 and part[0] == part[1]
    distinct = _tiny_machine(
        "distinct", 2, (0,), (0, 1), trans=(0, 1), outs=(0, 1)
    )
    classes, part = core.refinement_partition(distinct)
    assert len(classes) == 2 and part[0] != part[1]
    brute_classes, brute_part = core.behavioral_equivalence_brute(distinct, max_word_len=1)
    assert core.partitions_equivalent(part, brute_part, distinct.states)


def test_minimization_idempotence_and_behavior_preservation():
    for rule in (0, 90, 110, 204):
        for w in (1, 2, 3, 4):
            for boundary_model in ("port", "open", "ring"):
                m = core.ca_block_transducer(rule, w, boundary_model, "all", "current_edge")
                q = core.minimize_mealy(m, restrict_reachable=True)
                assert core.reachable_states(q) == frozenset(q.states)
                idem = core.minimize_idempotence_check(m, restrict_reachable=True)
                assert idem["idempotent"]
                rep = core.quotient_replay_check(m, q, restrict_reachable=True, max_word_len=3)
                assert rep["replay_failures"] == []
                assert rep["replay_checks"] > 0

    # Declared background-zero initial state can collapse drastically compared
    # to pruning the whole declared state set.
    m = core.ca_block_transducer(0, 4, "port", "zero")
    q_reach = core.minimize_mealy(m, restrict_reachable=True)
    q_full = core.minimize_mealy(m, restrict_reachable=False)
    assert len(q_reach.states) == 1 and core.alphabet_bits(len(q_reach.states)) == 0
    assert len(q_full.states) == 4 and core.alphabet_bits(len(q_full.states)) == 2
    assert core.minimize_idempotence_check(m, restrict_reachable=False)["idempotent"]


def test_cost_tuple_conventions_and_clock():
    m = core.ca_block_transducer(204, 1, "port", "all", "current_edge")
    cost = core.machine_cost(m)
    assert cost["state_count"] == 2
    assert cost["state_bits"] == 1
    assert cost["input_alphabet_size"] == 4
    assert cost["declared_input_symbol_bits"] == 2
    assert cost["declared_output_alphabet_size"] == 4
    assert cost["declared_output_symbol_bits"] == 2
    assert cost["effective_output_symbols"] == 2
    assert cost["effective_output_symbol_bits"] == 1
    assert cost["interface_bits_per_step"] == 4
    assert cost["transition_entries"] == 8
    assert cost["output_entries"] == 8
    assert cost["table_entries"] == 16
    assert cost["program_bits"] == 8 * 1 + 8 * 2
    assert cost["encoder_bits"] == 0
    assert cost["clock_period"] is None
    assert cost["clock_phase_bits"] == 0
    assert cost["initial_set_size"] == 2
    assert cost["initial_pointer_bits"] == 1

    clocked = core.machine_cost(m, clock_period=4, encoder_bits=3)
    assert clocked["clock_period"] == 4
    assert clocked["clock_phase_bits"] == 2  # ceil(log2 4)
    assert clocked["encoder_bits"] == 3
    assert clocked["state_bits"] == cost["state_bits"]
    assert clocked["program_bits"] == cost["program_bits"]

    singleton = _tiny_machine("singleton", 1, (0,), (0,), trans=(0,), outs=(0,))
    scost = core.machine_cost(singleton, clock_period=1)
    assert scost["state_count"] == 1
    assert scost["state_bits"] == 0
    assert scost["transition_entries"] == 1
    assert scost["output_entries"] == 1
    assert scost["table_entries"] == 2
    assert scost["program_bits"] == 0
    assert scost["clock_phase_bits"] == 0
    assert scost["initial_pointer_bits"] == 0

    # State count, state bits, and table entries are distinct quantities.
    q = core.minimize_mealy(core.ca_block_transducer(110, 4, "port", "all"))
    qcost = core.machine_cost(q)
    assert qcost["state_count"] == 16
    assert qcost["state_bits"] == 4
    assert qcost["table_entries"] == 2 * 16 * 4 != qcost["state_count"]


def test_finite_horizon_equivalence_and_layered_analysis():
    # Cross-check general Mealy horizon classes against the additive baseline.
    try:
        from experiments.round9_coord_horizon import core as baseline_core

        have_baseline = True
    except Exception:  # pragma: no cover - defensive if baseline absent
        have_baseline = False
    for rule in (0, 90, 102, 150, 170, 204):
        for w in (1, 2, 3):
            for T in (0, 1, 2):
                analysis = core.finite_horizon_region_analysis(
                    rule, w, T, "port", "all", "current_edge", True, False
                )
                assert analysis["layered_state_bits"] == analysis["horizon_state_bits_all"]
                if have_baseline:
                    parts = baseline_core.affine_parts(rule)
                    if parts is not None:
                        (a, b, c), _e = parts
                        expected = 1 << baseline_core.formula_rank(a, b, c, w, T)
                        assert analysis["horizon_class_count_all"] == expected

    # Rule 0 (constant zero) with declared zero row and open boundary: the
    # trajectory is identically zero, so all layers have one class.
    an = core.finite_horizon_region_analysis(0, 4, 2, "open", "zero", "current_edge", True, False)
    assert an["layered_level_class_counts"] == [1, 1, 1]
    assert an["layered_state_count"] == 1
    assert an["layered_state_bits"] == 0
    assert an["layered_used_program_entries"] == 2  # 1 class * 1 input * T=2
    assert an["layered_program_bits"] == 2 * 2  # entries * (0 state bits + 2 output bits)
    assert an["boundary_bits"] == 2 * 2 + 2  # T*2 interface + terminal edge pair
    assert an["clock_time_invariant_bits"] == 0
    assert an["clock_explicit_phase_stream_bits"] == 2 * 1
    assert an["clock_explicit_phase_generator_state_bits"] == 1

    # Rule 90 with zero row and port boundary: one initial class at t=0, then
    # boundary inputs can inject all four width-2 states at t=1.
    an = core.finite_horizon_region_analysis(90, 2, 1, "port", "zero", "current_edge", True, True)
    assert an["layered_level_class_counts"] == [1, 4]
    assert an["layered_state_count"] == 4 and an["layered_state_bits"] == 2
    assert an["horizon_class_count_all"] == 4
    assert an["time_invariant"]["reachable_quotient_state_count"] == 4


def test_slab_temporal_cascade_and_coarse_grain():
    # T=0 slab without terminal edge has no observation at all: one class.
    s0 = core.ca_block_slab_transducer(90, 2, 0, "port", "current_edge", "all", False)
    assert core.minimize_mealy(s0).states == (0,)
    s0_term = core.ca_block_slab_transducer(90, 2, 0, "port", "current_edge", "all", True)
    assert len(core.minimize_mealy(s0_term).states) == 4  # all four edge pairs

    # Slab transition/output equals T iterations of the one-step block.
    for rule in (0, 90, 110, 204):
        for w in (1, 2):
            for T in (1, 2):
                slab = core.ca_block_slab_transducer(rule, w, T, "port", "current_edge", "all", False)
                base = core.ca_block_transducer(rule, w, "port", "all", "current_edge")
                for s in base.states:
                    for word in slab.input_alphabet:
                        cur = s
                        trace = []
                        for u in word:
                            trace.append(base.output[(cur, u)])
                            cur = base.transition[(cur, u)]
                        assert slab.transition[(s, word)] == cur
                        assert slab.output[(s, word)] == tuple(trace)

    with pytest.raises(ValueError):
        core.ca_block_slab_transducer(90, 1, 7)  # 4^7 > SLAB_INPUT_ALPHABET_CAP

    # Temporal cascade of slabs equals the longer slab after flattening.
    for rule in (0, 90, 110):
        for T1, T2 in ((1, 1), (1, 2), (2, 1)):
            m1 = core.ca_block_slab_transducer(rule, 1, T1, "port", "current_edge", "all", False)
            m2 = core.ca_block_slab_transducer(rule, 1, T2, "port", "current_edge", "all", False)
            cascaded = core.temporal_cascade(m1, m2)
            direct = core.ca_block_slab_transducer(rule, 1, T1 + T2, "port", "current_edge", "all", False)
            for s in direct.states:
                for word in direct.input_alphabet:
                    u1, u2 = word[:T1], word[T1:]
                    o1, o2 = cascaded.output[(s, (u1, u2))]
                    assert cascaded.transition[(s, (u1, u2))] == direct.transition[(s, word)]
                    assert tuple(o1) + tuple(o2) == direct.output[(s, word)]

    # Spatial CRG merge/minimize: rule 204 width 2 -> width 4 reduces to four
    # edge classes (state bits 2 vs 4 raw row bits).
    res = core.coarse_grain_spatial(204, 2, "port", "all", "current_edge")
    assert res["merge_matches_direct_block"] and res["idempotent"]
    assert res["merged_state_count"] == 16
    assert res["minimal_state_count"] == 4
    assert res["minimal_state_bits"] == 2
    assert res["minimal_cost"]["state_count"] == 4
    # Declared zero row under constant-zero rule collapses to one state.
    res0 = core.coarse_grain_spatial(0, 2, "open", "zero", "current_edge")
    assert res0["minimal_state_count"] == 1 and res0["minimal_state_bits"] == 0

    # Temporal CRG slab/minimize for rule 0 width 1 T=2 port: two distinct
    # first-step edge outputs collapse to two states after the slab.
    tc = core.coarse_grain_temporal(0, 1, 2, "port", "all", "current_edge", False)
    assert tc["idempotent"]
    assert tc["slab_state_count"] == 2
    assert tc["minimal_state_count"] == 2
    assert tc["minimal_state_bits"] == 1


def test_spatial_gluing_contract():
    for rule in (0, 90, 110, 204):
        for w1, w2 in ((1, 1), (1, 2), (2, 2)):
            for conv in core.OUTPUT_CONVENTIONS:
                m1 = core.ca_block_transducer(rule, w1, "port", output_convention=conv)
                m2 = core.ca_block_transducer(rule, w2, "port", output_convention=conv)
                glued = core.spatial_glue(m1, m2)
                direct = core.ca_block_transducer(rule, w1 + w2, "port", output_convention=conv)
                assert glued.states == direct.states
                assert glued.transition == direct.transition
                assert glued.output == direct.output
                assert glued.initial_states == direct.initial_states
                assert glued.meta["width"] == w1 + w2

    # Heterogeneous rules: direct row simulation with rule1 on left cells and
    # rule2 on right cells.
    glued = core.spatial_glue(
        core.ca_block_transducer(90, 1, "port"), core.ca_block_transducer(110, 2, "port")
    )
    w = 3
    for state in glued.states:
        for u in glued.input_alphabet:
            u_left, u_right = u
            expected = 0
            for i in range(w):
                rule = 90 if i == 0 else 110
                left = u_left if i == 0 else core.ca_state_bit(state, i - 1)
                center = core.ca_state_bit(state, i)
                right = u_right if i == w - 1 else core.ca_state_bit(state, i + 1)
                if core.eca_bit(rule, left, center, right):
                    expected |= 1 << i
            assert glued.transition[(state, u)] == expected
            assert glued.output[(state, u)] == core.ca_state_edge(w, state)

    with pytest.raises(ValueError):
        core.spatial_glue(
            core.ca_block_transducer(90, 1, "open"), core.ca_block_transducer(90, 1, "open")
        )
    tiny = _tiny_machine("tiny", 1, (0,), (0,), (0,), (0,))
    with pytest.raises(ValueError):
        core.spatial_glue(tiny, tiny)


def test_frame_shift_contract():
    for rule in (0, 90, 110, 204):
        for w in (1, 2):
            for conv in core.OUTPUT_CONVENTIONS:
                m = core.frame_shift_transducer(rule, w, 0, "all", conv)
                d = core.ca_block_transducer(rule, w, "port", "all", conv)
                assert m.states == d.states
                assert m.transition == d.transition
                assert m.output == d.output
                assert m.initial_states == d.initial_states

    for rule in (0, 90, 102, 110, 150, 170, 204, 255):
        for w in (1, 2):
            for velocity in (-2, -1, 1, 2):
                for T in (1, 2):
                    res = core.frame_shift_replay_check(rule, w, velocity, T)
                    assert res["failures"] == []
                    assert res["checks"] > 0

    right = core.frame_shift_transducer(90, 2, 2)
    left = core.frame_shift_transducer(90, 2, -2)
    assert right.meta["incoming_side"] == "right"
    assert left.meta["incoming_side"] == "left"
    assert right.meta["incoming_site_count"] == 3
    assert left.meta["incoming_site_count"] == 3
    rcost = core.machine_cost(right)
    assert rcost["declared_input_symbol_bits"] == 3
    assert rcost["interface_bits_per_step"] == 5
    zero_cost = core.machine_cost(core.frame_shift_transducer(90, 2, 0))
    assert zero_cost["declared_input_symbol_bits"] == 2
    assert zero_cost["interface_bits_per_step"] == 4


def test_hypotheses_table_and_exact_measurements():
    assert set(core.HYPOTHESIS_DEFINITIONS) == {"H1", "H2", "H3", "H4", "H5"}
    for hid, entry in core.HYPOTHESIS_DEFINITIONS.items():
        assert entry["measurement_definition"]
        assert entry["coordinates"]
        assert entry["finite_window_proxy"]
    assert "no asymptotic" in core.hypothesis_finite_window_summary([])["note"].lower()

    schedule = core.schedule_dyadic([0, 1, 2], lambda k: 1)
    assert schedule == [(0, 1, 1), (1, 2, 1), (2, 4, 1)]
    rows = core.hypothesis_measurement_rows(204, schedule)
    assert [r["state_bits"] for r in rows] == [1, 2, 2]
    assert rows[0]["normalized_profile"]["state_bits_per_width"] == Fraction(1, 1)
    assert rows[2]["normalized_profile"]["state_bits_per_width"] == Fraction(2, 4)
    assert rows[2]["normalized_profile"]["state_bits_per_log2_width"] == Fraction(2, 2)
    assert rows[2]["boundary_bits"] == 1 * 4 + 2
    assert rows[2]["normalized_profile"]["state_bits_per_boundary_bits"] == Fraction(2, 6)
    summary = core.hypothesis_finite_window_summary(rows)
    assert summary["state_bits_sequence"] == [1, 2, 2]
    assert summary["H1"]["state_bits_constant_on_window"] is False
    assert summary["H2"]["ratios_all_positive"] is True
    assert summary["H4"]["ratios_all_positive"] is True
    assert len(summary["H5"]["consecutive_profile_records"]) == 2

    log_rows = core.hypothesis_measurement_rows(204, core.schedule_dyadic([1, 2], lambda k: 1))
    log_summary = core.hypothesis_finite_window_summary(log_rows)
    assert log_summary["H1"]["state_bits_constant_on_window"] is True


def test_committed_results_manifest_and_claims_header():
    results = json.loads((BASE / "data/results.json").read_text())
    totals = results["totals"]
    assert len(totals) > 0
    for key, value in totals.items():
        if value is not None:
            assert value == 0, (key, value)
    assert results["tiny_mealy_validation"]["exhaustive"] == [
        {"label": "q2_input2_output2", "machines": 256},
        {"label": "q3_input1_output2", "machines": 216},
    ]
    assert results["tiny_mealy_validation"]["random_machines"] == 250
    assert results["ca_blocks"]["convention_checks"] == 48
    assert results["ca_blocks"]["build_checks"] == 12288
    assert results["ca_blocks"]["quotient_checks"] == 3072
    assert results["ca_blocks"]["layered_equals_horizon_checks"] == 3072
    assert results["ca_blocks"]["baseline_crosscheck"]["available"] is True
    assert results["ca_blocks"]["baseline_crosscheck"]["checks"] == 256
    assert results["composition_contracts"]["spatial_glue_checks"] == 1536
    assert results["composition_contracts"]["temporal_cascade_checks"] == 80640
    assert results["composition_contracts"]["frame_identity_checks"] == 1024
    assert results["composition_contracts"]["frame_replay_checks"] == 6080
    assert set(results["hypotheses"]["definitions"]) == {"H1", "H2", "H3", "H4", "H5"}

    manifest = json.loads((BASE / "manifest.json").read_text())
    assert manifest["lane"] == "round9-renorm-model"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round9_renorm_model.run_all"
    assert manifest["deterministic"] is True
    assert manifest["results_sha256"] == hashlib.sha256(
        (BASE / "data/results.json").read_bytes()
    ).hexdigest()
    source_hashes = manifest["source_sha256"]
    for required in (
        "experiments/round9_renorm_model/core.py",
        "experiments/round9_renorm_model/run_all.py",
        "tests/test_round9_renorm_model.py",
    ):
        assert required in source_hashes
    for rel, want in source_hashes.items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == want, rel

    claims_path = BASE / "claims.tsv"
    lines = claims_path.read_text().splitlines()
    assert lines[0].split("\t") == [
        "id",
        "claim",
        "status",
        "evidence",
        "source",
        "assumptions",
        "strongest_objection",
        "owner",
        "round",
    ]
    assert len(lines) > 1
    seen_ids = set()
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line
        cid, claim, status, evidence, source, assumptions, objection, owner, rnd = cols
        assert cid and cid not in seen_ids and not cid.startswith("R9")
        seen_ids.add(cid)
        assert claim and evidence and source and assumptions and objection
        assert status in ACCEPTED_STATUSES
        assert owner == "round9-renorm-model"
        assert rnd == "9"
    assert (BASE / "notes.md").exists()
    assert "experiments/round9_renorm_model/notes.md" in source_hashes
    assert "experiments/round9_renorm_model/claims.tsv" in source_hashes
