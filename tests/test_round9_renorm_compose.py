import hashlib
import json
from itertools import permutations, product
from pathlib import Path

from experiments.round9_renorm_compose import core
from experiments.round9_coord_horizon import core as coord_core

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round9_renorm_compose"


def _load_json(name: str):
    return json.loads((BASE / name).read_text())


def test_claims_header_and_metadata():
    lines = (BASE / "claims.tsv").read_text().strip().splitlines()
    header = lines[0].split("\t")
    assert header == [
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
    valid_status = {
        "proved",
        "independently reproduced",
        "numerically supported",
        "conjectural",
        "refuted",
    }
    assert len(lines) > 1
    for line in lines[1:]:
        row = line.split("\t")
        assert len(row) == 9, row
        assert row[7] == "round9-renorm-compose"
        assert row[8] == "9"
        assert row[2] in valid_status
        assert row[0] and row[1] and row[3] and row[4] and row[5] and row[6]


def test_manifest_hashes_match_committed_files():
    manifest = _load_json("manifest.json")
    assert manifest["results_file"] == "data/results.json"
    results_path = BASE / manifest["results_file"]
    assert manifest["results_sha256"] == hashlib.sha256(results_path.read_bytes()).hexdigest()
    required = {
        "experiments/round9_renorm_compose/core.py",
        "experiments/round9_renorm_compose/run_all.py",
        "tests/test_round9_renorm_compose.py",
        "experiments/round9_renorm_compose/notes.md",
        "experiments/round9_renorm_compose/claims.tsv",
    }
    assert required.issubset(set(manifest["source_sha256"]))
    for rel, expected in manifest["source_sha256"].items():
        actual = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        assert actual == expected, rel


def test_committed_results_no_failures_and_exact_counts():
    res = _load_json("data/results.json")
    assert res["lane"] == "round9-renorm-compose"
    assert res["total_failures"] == 0
    assert all(v == 0 for v in res["failures"].values())
    tiny = res["checks"]["tiny_mealy_uniqueness"]
    assert tiny["machine_count"] == 260
    assert tiny["distinct_behavior_codes"] == 148
    assert tiny["pairwise_pairs_checked"] == 33670
    assert tiny["canonical_code_behavior_mismatches"] == 0
    assert tiny["idempotence_failures"] == 0
    assert tiny["quotient_minimality_failures"] == 0
    assert tiny["replay_failures"] == 0
    assert tiny["three_state_sample"]["failures"] == 0
    width11 = res["checks"]["width1_plus1_vs_width2"]
    assert width11["rules_scanned"] == 256
    assert width11["quotient_checks"] == 1024
    assert width11["equality_cases"] == 1024
    assert width11["strict_compression_cases"] == 0
    assert width11["structural_failures"] == 0
    assert width11["bounded_behavior_failures"] == 0
    comp = res["checks"]["spatial_compression_scan"]
    assert comp["bounded_scan"]["strict_compression_cases"] == 512
    assert comp["bounded_scan"]["equality_cases"] == 0
    assert comp["full_scan"]["strict_compression_cases"] == 228
    assert comp["full_scan"]["equality_cases"] == 28
    assert comp["full_scan"]["rule110_width8_quotient"] == 234
    hidden = comp["full_scan"]["rule110_hidden_pair"]
    assert hidden["equivalent_states"] == [22, 26]
    assert hidden["distinguishing_word"] is None
    replacement = res["checks"]["spatial_replacement"]
    assert replacement["failures"] == 0
    temporal = res["checks"]["temporal_cascade"]
    assert temporal["case_failures"] == 0
    assert all(c["counterexample_found"] for c in temporal["trace_only_counterexamples"])
    feedback = res["checks"]["feedback"]
    assert feedback["failures"] == 0
    scan = feedback["closed_loop_compression_scan"]
    assert scan["checks"] == 1024
    assert scan["strict_compression_cases"] == 258
    assert scan["equality_or_no_gain_cases"] == 766
    claims = res["checks"]["cost_accounting"]["naive_claims"]
    assert len(claims) == 8
    assert all(c["status"] == "refuted" for c in claims)


def test_bounded_quotient_matches_coord_horizon_formula():
    for rule, (a, b, c), _e in coord_core.affine_rules():
        for width in range(1, 5):
            for T in range(0, 3):
                Q, _ = core.horizon_quotient_port(core.ca_port_machine(rule, width), T)
                expected = 1 << coord_core.formula_rank(a, b, c, width, T)
                assert len(Q.states) == expected, (rule, width, T)


def test_minimization_uniqueness_tiny_machine():
    # 3-state machine: state 0 initial; outputs and transitions chosen to have
    # a nontrivial quotient and a reachable 3-state minimal core.
    M = core.MealyMachine(
        states=(0, 1, 2),
        inputs=(0, 1),
        outputs=(0, 1),
        delta={(0, 0): 1, (0, 1): 2, (1, 0): 2, (1, 1): 1, (2, 0): 0, (2, 1): 0},
        lam={(0, 0): 0, (0, 1): 0, (1, 0): 0, (1, 1): 1, (2, 0): 1, (2, 1): 1},
        initial=(0,),
    )
    Mmin, state_to_class = core.minimize_full_map(M)
    code = core.brute_canonical_code(Mmin, max_states=5)
    M2, _ = core.minimize_full_map(Mmin)
    assert core.brute_canonical_code(M2, max_states=5) == code
    assert len(Mmin.states) <= len(M.states)
    # Every state relabeling yields the same canonical minimal machine.
    for p in permutations(M.states):
        perm = {q: p[i] for i, q in enumerate(M.states)}
        delta = {(perm[q], a): perm[M.delta[(q, a)]] for (q, a) in M.delta}
        lam = {(perm[q], a): M.lam[(q, a)] for (q, a) in M.lam}
        Mp = core.MealyMachine(
            states=tuple(range(len(M.states))),
            inputs=M.inputs,
            outputs=M.outputs,
            delta=delta,
            lam=lam,
            initial=(perm[0],),
        )
        Mpmin, _ = core.minimize_full_map(Mp)
        assert core.brute_canonical_code(Mpmin, max_states=5) == code
    # All quotient states pairwise distinguishable (minimality).
    for i in range(len(Mmin.states)):
        for j in range(i + 1, len(Mmin.states)):
            assert core.distinguish_states(Mmin, i, j) is not None
    # Replay on bounded words.
    for length in range(4):
        for word in product(M.inputs, repeat=length):
            assert M.run(0, word) == Mmin.run(state_to_class[0], word)


def test_timing_convention_witness_rule170():
    current = core.ca_mealy_machine(170, 1, "current")
    nxt = core.ca_mealy_machine(170, 1, "next")
    assert len(core.minimize_full(current).states) == 2
    assert len(core.minimize_full(nxt).states) == 1
    current_counts = {
        len(core.minimize_full(core.ca_mealy_machine(r, 1, "current")).states)
        for r in range(256)
    }
    assert current_counts == {2}
    next_one_count = sum(
        1
        for r in range(256)
        if len(core.minimize_full(core.ca_mealy_machine(r, 1, "next")).states) == 1
    )
    assert next_one_count == 16


def test_spatial_composition_width1_plus1_equals_width2():
    for rule in (0, 30, 90, 102, 110, 170, 255):
        P1a = core.ca_port_machine(rule, 1)
        P1b = core.ca_port_machine(rule, 1)
        P2 = core.ca_port_machine(rule, 2)
        comp = core.compose_spatial(P1a, P1b)

        def to_direct(s):
            qa, qb = divmod(s, 2)
            return qa | (qb << 1)

        for s in comp.states:
            dq = to_direct(s)
            assert comp.out[s] == P2.out[dq]
            for u in core.INPUT_BITS:
                assert to_direct(comp.delta[(s, u)]) == P2.delta[(dq, u)]
        for T in (0, 1, 2):
            q1 = len(core.horizon_quotient_port(P1a, T)[0].states)
            q2 = len(core.horizon_quotient_port(P2, T)[0].states)
            qc = len(core.horizon_quotient_port(comp, T)[0].states)
            assert q1 == 2 and q2 == 4 and qc == 4
            assert qc == q1 * q1
            assert core.ceil_log2(qc) == 2 * core.ceil_log2(q1)


def test_spatial_strict_compression_and_submultiplicativity():
    P4 = core.ca_port_machine(90, 4)
    P8 = core.ca_port_machine(90, 8)
    for T, q4, q8 in ((0, 4, 4), (1, 16, 16)):
        qa = len(core.horizon_quotient_port(P4, T)[0].states)
        qb = len(core.horizon_quotient_port(P8, T)[0].states)
        assert (qa, qb) == (q4, q8)
        assert qb <= qa * qa
        assert qb < qa * qa
        assert core.ceil_log2(qb) <= 2 * core.ceil_log2(qa)
        assert core.ceil_log2(qb) < 2 * core.ceil_log2(qa)
    # Nonlinear exact full-behavior witness: Rule 110 width 8 quotient 234.
    P110 = core.ca_port_machine(110, 8)
    P110min, cmap = core.minimize_full_port(P110)
    P110min4 = core.minimize_full_port(core.ca_port_machine(110, 4))[0]
    assert len(P110min.states) == 234 < 256
    assert len(P110min.states) <= len(P110min4.states) ** 2
    assert core.distinguish_states(P110.to_mealy(), 22, 26) is None
    assert cmap[22] == cmap[26]


def test_replacement_invariance_spatial_replay():
    P = core.ca_port_machine(90, 4)
    P2 = core.compose_spatial(P, P)
    Pmin, cmap = core.horizon_quotient_port(P, 0)
    Pcomp_min, comp_map = core.horizon_quotient_port(P2, 0)
    composed_min = core.compose_spatial(Pmin, Pmin)
    assert len(Pmin.states) == 4
    assert len(composed_min.states) == 16
    assert len(Pcomp_min.states) == 4
    for s in P2.states:
        qa, qb = divmod(s, len(P.states))
        ms = cmap[qa] * len(Pmin.states) + cmap[qb]
        word = ()
        assert core.port_trace(P2, s, word) == core.port_trace(composed_min, ms, word)
        assert core.port_trace(P2, s, word) == core.port_trace(
            Pcomp_min, comp_map[s], word
        )


def test_temporal_cascade_and_trace_only_counterexample():
    P = core.ca_port_machine(170, 4)
    T1 = T2 = 1
    words = list(product(core.INPUT_BITS, repeat=T1 + T2))
    for q in P.states:
        for w in words:
            assert core.cascade_trace(P, q, w, T1) == core.port_trace(P, q, w)
    Qtrace, trace_map = core.horizon_quotient_port(P, T1)
    handoff = core.slab_handoff_colors(P, T1)
    assert len(Qtrace.states) == 8
    assert len(set(handoff.values())) == 16
    # States 0 and 4 share slab-1 trace class but differ in final state and t=2.
    assert trace_map[0] == trace_map[4]
    assert handoff[0] != handoff[4]
    for prefix in product(core.INPUT_BITS, repeat=T1):
        assert core.port_trace(P, 0, prefix) == core.port_trace(P, 4, prefix)
    word = ((0, 0), (0, 0))
    assert core.port_trace(P, 0, word)[:2] == core.port_trace(P, 4, word)[:2]
    assert core.port_trace(P, 0, word)[2] == (0, 0)
    assert core.port_trace(P, 4, word)[2] == (1, 0)
    # Handoff replacement replay preserves the full trace.
    handoff_reps = {}
    for q, c in handoff.items():
        handoff_reps.setdefault(c, q)
    _, trace2_map = core.horizon_quotient_port(P, T2)
    trace2_reps = {}
    for q, c in trace2_map.items():
        trace2_reps.setdefault(c, q)
    for q in P.states:
        rep1 = handoff_reps[handoff[q]]
        for w in words:
            prefix, suffix = w[:T1], w[T1:]
            q1 = core.port_final(P, rep1, prefix)
            rep2 = trace2_reps[trace2_map[q1]]
            tr = core.port_trace(P, rep1, prefix) + core.port_trace(P, rep2, suffix)[1:]
            assert tr == core.port_trace(P, q, w)


def test_feedback_ring_matches_direct_ring_and_quotient():
    for rule in (0, 30, 90, 102, 110, 170, 255):
        for width in (1, 2, 3):
            P = core.ca_port_machine(rule, width)
            closed = core.close_ring_port(P)
            for q in P.states:
                for steps in (0, 1, 2):
                    assert closed.trace(q, steps) == core.ring_trace(rule, width, q, steps)
    P = core.ca_port_machine(5, 4)
    q_open = len(core.minimize_full_port(P)[0].states)
    q_closed, cmap = core.minimize_closed_map(core.close_ring_port(P))
    assert len(q_closed.states) <= q_open
    closed = core.close_ring_port(P)
    for q in P.states:
        for steps in range(3):
            assert closed.trace(q, steps) == q_closed.trace(cmap[q], steps)


def test_cost_accounting_keeps_fields_separate():
    P4 = core.ca_port_machine(90, 4)
    Q4, _ = core.horizon_quotient_port(P4, 1)
    P8 = core.ca_port_machine(90, 8)
    Q8, _ = core.horizon_quotient_port(P8, 1)
    cost4 = core.block_cost_vector(Q4, 4, rule=90)
    cost8 = core.block_cost_vector(Q8, 8, rule=90)
    assert cost4["state_count"] == 16 and cost4["state_bits"] == 4
    assert cost8["state_count"] == 16 and cost8["state_bits"] == 4
    assert cost8["encoder_table_bits"] == 256 * 4
    assert cost4["external_interface_bits_per_step"] == 4
    assert cost8["external_interface_bits_per_step"] == 4
    assert cost4["clock_bits"] == 0 and cost8["clock_bits"] == 0
    assert cost8["supplied_clock_bits"] == 0
    # Temporal handoff vs trace quotient.
    P170 = core.ca_port_machine(170, 4)
    Qt, _ = core.horizon_quotient_port(P170, 1)
    handoff = core.slab_handoff_colors(P170, 1)
    assert len(Qt.states) == 8
    assert len(set(handoff.values())) == 16
    assert core.ceil_log2(len(Qt.states)) == 3
    assert core.ceil_log2(len(set(handoff.values()))) == 4
    assert core.ceil_log2(1 + 1) == 1
