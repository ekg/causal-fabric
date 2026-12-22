"""Exact tests for lane 2 (Round 3): contextual CA coarse-graining atlas."""

from __future__ import annotations

import hashlib
import itertools
import json
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest

from experiments.contextual_ca import atlas, core, ranks

DATA_DIR = ROOT / "experiments" / "contextual_ca" / "data"


def _load(name):
    return json.loads((DATA_DIR / name).read_text())


def _mini_tuple(v):
    if isinstance(v, dict):
        return (v["pb"], v["mcc"], tuple(v["cc"]))
    return (v[0], v[1], tuple(v[2]))


def _json_tuple(x):
    if isinstance(x, list):
        return tuple(_json_tuple(y) for y in x)
    return x


def test_rule_convention_and_open_block_time_indices():
    # Local rule convention from context/seed.
    for r in (0, 30, 90, 102, 150, 170, 204, 255):
        for l, c, h in itertools.product((0, 1), repeat=3):
            assert core.rule_bit(r, l, c, h) == (r >> (4 * l + 2 * c + h)) & 1
    assert ranks.affine_form(90) == (1, 0, 1, 0)
    assert ranks.affine_form(102) == (0, 1, 1, 0)
    assert ranks.affine_form(150) == (1, 1, 1, 0)
    assert ranks.affine_form(170) == (0, 0, 1, 0)
    assert ranks.affine_form(204) == (0, 1, 0, 0)
    assert ranks.affine_form(30) is None
    assert ranks.affine_rules() == [
        0, 15, 51, 60, 85, 90, 102, 105, 150, 153, 165, 170, 195, 204, 240, 255
    ]
    # w=1 endpoint pair duplicates the single bit as two named trace legs.
    for x in (0, 1):
        assert core.endpoint_pair_code(x, 1) == 3 * x
        assert core.trace_label(x, 1, "pair") == 3 * x
        assert core.trace_label(x, 1, "parity") == 0
        assert core.trace_label(x, 1, "left") == x
    # Explicit step: trace+final timing and spatial ring consistency.
    rule, w, h = 90, 3, 2
    x0 = 5  # bits (1,0,1)
    inputs = (1, 2)  # (L,R)=(0,1) then (1,0)
    trajs = core.build_open_trajectories(rule, w, h, [x0], [[1], [2]])
    states, ins = trajs[0]
    assert states[0] == x0 and ins == inputs
    x = x0
    for t, b in enumerate(inputs):
        # Trace at time t is the current state's endpoint pair.
        assert core.trace_label(states[t], w, "pair") == (core.bit(states[t], 0) << 1) | core.bit(states[t], 2)
        x = core.block_step(rule, w, x, b)
        assert states[t + 1] == x
    # Direct ring simulation gives the same block trajectory on every block
    # entry for a chosen embedding (w=2,h=2,N=5,pos=1).
    for r in (30, 90, 110, 170):
        renv = core.build_ring_env(r, 2, 2, 5, pos=1, initial_mode="all")
        for states, inputs in renv.trajectories:
            cur = states[0]
            for t, b in enumerate(inputs):
                assert core.block_step(r, 2, cur, b) == states[t + 1]
                cur = states[t + 1]
    # Post-update trace emission would give a different timing; demonstrate
    # on an explicit state that the convention matters.
    x1 = core.block_step(90, 3, 2, 0)
    assert x1 == 5
    assert core.trace_label(2, 3, "pair") == 0
    assert core.trace_label(x1, 3, "pair") == 3


def test_exact_rank_bareiss_modular_and_spectra():
    # Bareiss agrees with SymPy on random small integer matrices.
    random.seed(7)
    for m, n in ((4, 4), (5, 7), (6, 5)):
        for _ in range(15):
            rows = [[random.randint(0, 2) for _ in range(n)] for _ in range(m)]
            assert ranks.bareiss_rank(rows) == __import__("sympy").Matrix(rows).rank()
    # GF(2) rank can be strictly below Q rank; exact rank reports both.
    rows = [[1, 1, 0], [1, 0, 1], [0, 1, 1]]
    info = ranks.exact_rank_dense(rows)
    assert info["gf2_rank"] == 2
    assert info["rational_rank"] == 3
    assert info["mod_1000003_rank"] == 3
    # A rank-3 4x4 matrix with four distinct nonzero rows and columns has
    # dimension bound 4 while GF(2) and mod-1000003 ranks are 3; this triggers
    # the exact rational elimination path.
    rows2 = [
        [0, 0, 0, 1],
        [0, 1, 1, 0],
        [0, 1, 1, 1],
        [1, 0, 1, 0],
    ]
    info2 = ranks.exact_rank_dense(rows2)
    assert info2["rational_rank"] == 3
    assert info2["dimension_upper_bound"] == 4
    assert info2["gf2_rank"] == 3
    assert info2["mod_1000003_rank"] == 3
    assert info2["exact_method"] == "bareiss_exact"
    assert info2["rank_status"] == "exact_rational"

    # Calibration: N=3 ring one-step graph tensors for 90,102,170 have
    # identical party cut ranks and flat spectra [1,-8,24,-32,16].
    for r in (90, 102, 170):
        prof = atlas.cached_ring_graph_profile(
            r, 3, with_spectrum=True, compute_crosschecks=True
        )
        for i in range(3):
            c = prof[f"party_{i}"]
            assert c["rank"]["rational_rank"] == 4
            assert c["spectrum"]["gram_charpoly_coefficients"] == [
                1, -8, 24, -32, 16
            ]
        assert prof["tripartite"]["s_bits"] == [2, 2, 2]
    assert atlas.cached_g(90, 3)["g"] == 2
    assert atlas.cached_g(102, 3)["g"] == 0
    assert atlas.cached_g(170, 3)["g"] == 0
    for r in (90, 102, 170):
        mpo = atlas.cached_ring_graph_mpo(r, 3)
        assert mpo["max_bond_dimension"] == 4
        assert [
            c["rank"]["rational_rank"] for c in mpo["cuts_between_cell_pairs"]
        ] == [4, 4]
    # Nonlinear rules have no stabilizer g in this scope.
    assert atlas.cached_g(30, 3)["status"] == "not_defined"


def test_quotient_solver_total_matches_linear_and_monotonicity():
    # For every affine rule and several open total-input contexts, exact
    # quotient class counts match GF(2) linear observability 2^rank.
    obs_list = [("pair", "full"), ("pair", "none"), ("none", "full"),
                ("parity", "parity"), ("left", "full"), ("none", "none")]
    for r in ranks.affine_rules():
        for (w, h) in ((2, 1), (2, 2), (3, 1)):
            for alpha in ((0, 1, 2, 3), (0,), (0, 3), (0, 1)):
                env = atlas.build_named_open_env(
                    r, w, h,
                    ("restricted_boundary_alphabet", atlas.alphabet_name(alpha), alpha),
                )
                for tm, fm in obs_list:
                    q = core.min_contextual_quotient(
                        env.trajectories, h, [tm] * h, fm, w
                    )
                    lin = atlas.linear_baseline_block(
                        r, w, h, True, [alpha] * h, tm, fm
                    )
                    assert lin is not None
                    assert lin["implied_max_classes"] == q["max_class_count"]
                    assert lin["persistent_bits"] == q["persistent_bits"]

    # Monotonicity under restricted boundary alphabets and observation maps.
    rules = (0, 30, 90, 102, 110, 150, 170)
    for r in rules:
        for (w, h) in ((2, 1), (2, 2), (3, 1)):
            for a1, a2 in (((0,), (0, 3)), ((0, 3), (0, 1, 2, 3)),
                           ((0, 1), (0, 1, 2))):
                def getq(alpha, tm="pair", fm="full"):
                    env = atlas.build_named_open_env(
                        r, w, h,
                        ("restricted_boundary_alphabet", atlas.alphabet_name(alpha), alpha),
                    )
                    return core.min_contextual_quotient(
                        env.trajectories, h, [tm] * h, fm, w
                    )
                q1 = getq(a1)
                q2 = getq(a2)
                assert q1["max_class_count"] <= q2["max_class_count"]
                assert q1["persistent_bits"] <= q2["persistent_bits"]
            # Observation coarsening: none <= parity? none is coarser than all.
            env = atlas.build_named_open_env(
                r, w, h,
                ("restricted_boundary_alphabet", "alpha_0_3", (0, 3)),
            )
            q_empty = core.min_contextual_quotient(
                env.trajectories, h, ["none"] * h, "none", w
            )
            assert q_empty["class_counts"] == [1] * (h + 1)
            assert q_empty["persistent_bits"] == 0
            q_par = core.min_contextual_quotient(
                env.trajectories, h, ["parity"] * h, "parity", w
            )
            q_full = core.min_contextual_quotient(
                env.trajectories, h, ["pair"] * h, "full", w
            )
            assert q_par["max_class_count"] <= q_full["max_class_count"]

    # Coupled ring quotient is no coarser than its projected-alphabet
    # relaxations, which are in turn no coarser than the free quotient.
    for r in (30, 90, 110, 170):
        env = core.build_ring_env(r, 4, 2, 5, pos=0, initial_mode="all")
        q_exact = core.min_contextual_quotient(
            env.trajectories, 2, ["pair", "pair"], "full", 4
        )
        td, ti = core.projected_alphabet_contexts(env)
        q_td = core.min_contextual_quotient(
            td.trajectories, 2, ["pair", "pair"], "full", 4
        )
        q_ti = core.min_contextual_quotient(
            ti.trajectories, 2, ["pair", "pair"], "full", 4
        )
        q_free = core.min_contextual_quotient(
            atlas.build_named_open_env(
                r, 4, 2, ("all_free_boundary_streams", "free_all", (0, 1, 2, 3))
            ).trajectories,
            2,
            ["pair", "pair"],
            "full",
            4,
        )
        assert q_exact["max_class_count"] <= q_td["max_class_count"]
        assert q_td["max_class_count"] <= q_ti["max_class_count"]
        assert q_ti["max_class_count"] <= q_free["max_class_count"]


def test_partial_dp_exact_against_bruteforce():
    def brute_min(S, trans, trace_labels, final_labels, h):
        cands = []
        for t in range(h + 1):
            labels = trace_labels[t] if t < h else final_labels
            Sset = S[t]
            parts = []
            for p in core.set_partitions(len(Sset)):
                ok = all(
                    (labels[Sset[i]] != labels[Sset[j]]) <= (p[i] != p[j])
                    for i in range(len(Sset))
                    for j in range(i + 1, len(Sset))
                )
                if ok:
                    parts.append(p)
            cands.append(parts)
        best = None
        nopt = 0
        for seq in itertools.product(*cands):
            ok = True
            for t in range(h):
                cls, cls_next = seq[t], seq[t + 1]
                by = {}
                for x, b, xn in trans[t]:
                    i = S[t].index(x)
                    j = S[t + 1].index(xn)
                    key = (cls[i], b)
                    if key in by and by[key] != cls_next[j]:
                        ok = False
                        break
                    by[key] = cls_next[j]
                if not ok:
                    break
            if not ok:
                continue
            counts = tuple(max(p) + 1 for p in seq)
            cost = (max(counts), sum(counts), counts)
            if best is None or cost < best:
                best = cost
                nopt = 1
            elif cost == best:
                nopt += 1
        return best, nopt

    for r in (1, 2, 30, 90, 110):
        env = core.build_ring_env(r, 2, 2, 3, pos=0, initial_mode="all")
        S = core.traj_states_layers(env.trajectories, 2)
        trans = core.exercised_transitions(env.trajectories, 2)
        trace_labels = [
            {x: core.trace_label(x, 2, "pair") for x in S[t]} for t in range(2)
        ]
        final_labels = {x: x for x in S[2]}
        q = core.min_contextual_quotient(env.trajectories, 2, ["pair", "pair"], "full", 2)
        assert q["method"] == "exact_partition_dp"
        bm, nopt = brute_min(S, trans, trace_labels, final_labels, 2)
        counts = tuple(q["class_counts"])
        assert (max(counts), sum(counts), counts) == bm
        assert q["optimal_sequence_count"] == nopt
        ver = core.verify_contextual_quotient(q, env.trajectories, 2, trace_labels, final_labels)
        assert ver["ok"]
    # A trace-none partial case exercises the fast constant vs nonconstant
    # branches and the partition DP with large candidate sets.
    env = core.build_ring_env(90, 3, 2, 5, pos=0, initial_mode="all")
    q_none = core.min_contextual_quotient(env.trajectories, 2, ["none", "none"], "full", 3)
    assert q_none["class_counts"][:2] == [1, 2]
    q_empty = core.min_contextual_quotient(env.trajectories, 2, ["none", "none"], "none", 3)
    assert q_empty["class_counts"] == [1, 1, 1]
    assert q_empty["persistent_bits"] == 0
    assert q_empty["method"] == "trivial_constant_observation"


def test_rule90_closed_parity_quotient_disappears_open():
    # Exact closed-ring parity congruence P(x)=parity(x), P(F(x))=0.
    for N in (3, 4, 5, 6):
        for x in range(1 << N):
            y = atlas.ring_step_state(90, x, N)
            assert y.bit_count() % 2 == 0
    for N in (3, 4, 5):
        trajs = core.build_closed_ring_trajectories(90, N, 1, "all")
        q = core.min_contextual_quotient(
            trajs, 1, ["parity"], "parity", N,
            trace_label_fn=lambda x, m: core.ring_observation(x, N, m),
            final_label_fn=lambda x, m: core.ring_observation(x, N, m),
        )
        assert q["class_counts"] == [2, 1]
        assert q["persistent_bits"] == 1
        trajs2 = core.build_closed_ring_trajectories(90, N, 2, "all")
        q2 = core.min_contextual_quotient(
            trajs2, 2, ["parity", "parity"], "parity", N,
            trace_label_fn=lambda x, m: core.ring_observation(x, N, m),
            final_label_fn=lambda x, m: core.ring_observation(x, N, m),
        )
        assert q2["class_counts"] == [2, 1, 1]
        assert q2["persistent_bits"] == 1
    # Open trace+final free coupling for w=3,h=1: full 8-state quotient.
    env = atlas.build_named_open_env(
        90, 3, 1, ("all_free_boundary_streams", "free_all", (0, 1, 2, 3))
    )
    q = core.min_contextual_quotient(env.trajectories, 1, ["pair"], "full", 3)
    assert q["class_counts"] == [8, 8]
    assert q["persistent_bits"] == 3
    # Parity partition rejected explicitly: all 12 same-parity pairs are
    # separated by trace pair or final full output.
    same_parity = [
        (x, y)
        for x in range(8)
        for y in range(x + 1, 8)
        if ((x.bit_count() ^ y.bit_count()) & 1) == 0
    ]
    assert len(same_parity) == 12
    for x, y in same_parity:
        assert ((core.trace_label(x, 3, "pair"), core.block_step(90, 3, x, 0)) !=
                (core.trace_label(y, 3, "pair"), core.block_step(90, 3, y, 0))) or any(
            (core.trace_label(x, 3, "pair"), core.block_step(90, 3, x, b)) !=
            (core.trace_label(y, 3, "pair"), core.block_step(90, 3, y, b))
            for b in (1, 2, 3)
        )
    # Explicit witness from the report.
    assert core.trace_label(0, 3, "pair") == 0
    assert core.trace_label(3, 3, "pair") == 2
    assert core.block_step(90, 3, 0, 0) == 0
    assert core.block_step(90, 3, 3, 0) == 7
    # w=2 open trace pair is already the full state: 2 bits vs 1 closed.
    env2 = atlas.build_named_open_env(
        90, 2, 1, ("all_free_boundary_streams", "free_all", (0, 1, 2, 3))
    )
    q2 = core.min_contextual_quotient(env2.trajectories, 1, ["pair"], "full", 2)
    assert q2["class_counts"] == [4, 4]
    assert q2["persistent_bits"] == 2

    # Lane-8 compositional quotient condition reproduction (w=3, h=1).
    c_tf = core.compositional_quotient_counts(90, 3, "traces+final")
    c_tr = core.compositional_quotient_counts(90, 3, "traces")
    c_fin = core.compositional_quotient_counts(90, 3, "final")
    assert c_tf["proper_nontrivial_count"] == 0
    assert c_tr["proper_nontrivial_count"] == 0
    assert c_fin["proper_nontrivial_count"] == 15
    assert c_fin["minimum_class_count"] == 4
    assert c_fin["counts_by_classes"] == {"4": 1, "5": 4, "6": 6, "7": 4}


def test_manifest_hashes_and_data_counts():
    manifest = _load("manifest.json")
    assert manifest["lane"] == "round3-lane2-contextual-ca"
    assert manifest["deterministic"] is True
    for name, meta in manifest["data_files"].items():
        path = DATA_DIR / name
        assert path.exists(), name
        data = path.read_bytes()
        assert len(data) == meta["bytes"]
        assert hashlib.sha256(data).hexdigest() == meta["sha256"]
        json.loads(data)  # parseable deterministic JSON
    for name, meta in manifest["source_files"].items():
        path = ROOT / "experiments" / "contextual_ca" / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == meta["sha256"]
    curated = _load("atlas_curated.json")
    heldout = _load("atlas_heldout.json")
    counts = manifest["summary_counts"]
    assert counts["curated_environment_entries"] == len(curated["environment_family_entries"])
    assert counts["curated_observation_entries"] == len(curated["observation_restriction_entries"])
    assert counts["curated_closed_ring_entries"] == len(curated["closed_ring_entries"])
    assert counts["curated_detailed_records"] == len(curated["detailed_records"])
    assert counts["heldout_entries"] == len(heldout["entries"])
    assert counts["heldout_observation_entries"] == len(heldout["observation_restriction_entries"])
    assert counts["heldout_closed_ring_entries"] == len(heldout["closed_ring_entries"])
    assert counts["all256_w2h1_alphabets"] == 15 * 256
    assert counts["all256_w3h1_alphabets"] == 15 * 256
    assert counts["all256_closed_ring_N3_h1"] == 8 * 256


def test_cut_spectrum_collision_witnesses():
    cut = _load("cut_spectra_w2h1.json")
    sep = _load("search_separations.json")
    # Exhaustive domain facts from generated data.
    assert cut["full_7cut"]["num_collision_groups"] == 53
    groups = cut["full_7cut"]["collision_groups"]
    assert any(set(g) == {90, 105, 150, 165} for g in groups)
    assert cut["per_rule"]["90"]["signature_full_7cut"] == cut["per_rule"]["150"]["signature_full_7cut"]
    # Recompute the 7-cut spectra for the witness to rule out stale data.
    for r in (90, 150):
        entries = atlas.free_open_entries(r, 2, 1)
        prof = atlas.cached_static_cut_profile(
            entries, 2, 1, with_spectrum=True, compute_crosschecks=True
        )
        assert _json_tuple(
            atlas.spectrum_signature(prof, list(atlas.FOUR_PARTY_CUTS))
        ) == _json_tuple(cut["per_rule"]["90"]["signature_full_7cut"])
        mpo = atlas.cached_mpo_profile(entries, 2, 1, compute_crosschecks=True)
        assert mpo["max_bond_dimension"] == 16
        assert [c["rank"]["rational_rank"] for c in mpo["cuts"]] == [2, 4, 8, 16, 8, 4, 2]
    assert atlas.cached_g(90, 3)["g"] == 2
    assert atlas.cached_g(150, 3)["g"] == 2
    # Same environment and observation, different exact C(R|E).
    w2_zero_final = {}
    for r in (90, 150):
        env = atlas.build_named_open_env(
            r, 2, 1, ("open_zero_boundary", "zero_boundary", (0,))
        )
        q = core.min_contextual_quotient(env.trajectories, 1, ["none"], "full", 2)
        w2_zero_final[r] = (q["persistent_bits"], q["max_class_count"], q["class_counts"])
    assert w2_zero_final[90] == (2, 4, [4, 4])
    assert w2_zero_final[150] == (1, 2, [2, 2])
    # Default trace+final under zero boundary differs in later-layer counts.
    for r, expected in ((90, [4, 4]), (150, [4, 2])):
        env = atlas.build_named_open_env(
            r, 2, 1, ("open_zero_boundary", "zero_boundary", (0,))
        )
        q = core.min_contextual_quotient(env.trajectories, 1, ["pair"], "full", 2)
        assert q["class_counts"] == expected

    # Ring N=3 graph party-cut spectra witness: 102 vs 170.
    both = sep["open_w2h1_7cut"]["preferred_witnesses"][0]
    assert both["rules"] == [90, 150]
    assert both["rule1_value"][:2] == [2, 4] and both["rule2_value"][:2] == [1, 2]
    assert sep["open_w2h1_7cut"]["pairs_with_persistent_bit_difference"] > 0
    assert sep["open_w2h1_7cut"]["groups_with_persistent_bit_difference"] > 0
    ring_sep = sep["closed_ring_N3_3party_spectra"]
    rg = _load("ring_n3_graph_spectra.json")
    assert rg["per_rule"]["102"]["signature_3party"] == rg["per_rule"]["170"]["signature_3party"]
    assert rg["per_rule"]["102"]["g"]["g"] == 0
    assert rg["per_rule"]["170"]["g"]["g"] == 0
    assert rg["per_rule"]["102"]["g"]["e_AB"] == rg["per_rule"]["170"]["g"]["e_AB"] == 1
    assert rg["per_rule"]["102"]["ring_graph_mpo_max_bond_dimension"] == 4
    assert rg["per_rule"]["170"]["ring_graph_mpo_max_bond_dimension"] == 4
    for r, expected_cc, expected_pb in ((102, [4, 4], 2), (170, [8, 8], 3)):
        trajs = core.build_closed_ring_trajectories(r, 3, 1, "all")
        q = core.min_contextual_quotient(
            trajs, 1, ["none"], "full", 3,
            trace_label_fn=lambda x, m: core.ring_observation(x, 3, m),
            final_label_fn=lambda x, m: core.ring_observation(x, 3, m),
        )
        assert q["class_counts"] == expected_cc
        assert q["persistent_bits"] == expected_pb
    assert ring_sep["preferred_witness"]["rules"] == [102, 170]
    assert ring_sep["preferred_witness"]["rule1_value"][:2] == [2, 4]
    assert ring_sep["preferred_witness"]["rule2_value"][:2] == [3, 8]


def test_ordering_reversal_witnesses():
    rev = _load("ordering_reversals.json")
    # Boundary-environment reversal at w=3,h=1 with the SAME default
    # trace+final observation: rules 80 and 95 swap order between alpha_0
    # (zero boundary) and alpha_1 (fixed L=0,R=1).
    w3 = rev["boundary_env_w3h1_default_obs"]
    assert w3["pb"]["total_reversing_pairs_env_rule"] > 0
    vals = w3["witness_rules_80_95_values"]
    assert _mini_tuple(vals["80"]["alpha_0"]) == (3, 8, (8, 4))
    assert _mini_tuple(vals["95"]["alpha_0"]) == (2, 4, (4, 2))
    assert _mini_tuple(vals["80"]["alpha_1"]) == (2, 4, (4, 2))
    assert _mini_tuple(vals["95"]["alpha_1"]) == (3, 8, (8, 4))
    # Recompute both rules in both environments.
    for r, env_alpha, expected in (
        (80, (0,), (3, 8, (8, 4))),
        (80, (1,), (2, 4, (4, 2))),
        (95, (0,), (2, 4, (4, 2))),
        (95, (1,), (3, 8, (8, 4))),
    ):
        env = atlas.build_named_open_env(
            r, 3, 1,
            ("restricted_boundary_alphabet", atlas.alphabet_name(env_alpha), env_alpha),
        )
        q = core.min_contextual_quotient(env.trajectories, 1, ["pair"], "full", 3)
        assert (q["persistent_bits"], q["max_class_count"], tuple(q["class_counts"])) == expected
    # Negative result: at w=2,h=1 default trace+final, persistent bits are
    # always 2 because the trace pair is the whole state.
    assert rev["boundary_env_w2h1_default_obs"]["pb"]["total_reversing_pairs_env_rule"] == 0

    # Observation-restriction reversal at w=2,h=1 with the same zero boundary:
    # 90 vs 170 swap persistent-bit ordering between final-only and parity.
    obs = rev["observation_restriction_w2h1_zero"]
    assert obs["pb"]["total_reversing_pairs_env_rule"] > 0
    cv = obs["curated_90_170_values"]
    assert _mini_tuple(cv["90"]["final_only"]) == (2, 4, (4, 4))
    assert _mini_tuple(cv["170"]["final_only"]) == (1, 2, (2, 2))
    assert _mini_tuple(cv["90"]["parity_trace+parity_final"]) == (1, 2, (2, 2))
    assert _mini_tuple(cv["170"]["parity_trace+parity_final"]) == (2, 4, (4, 2))
    # Weaker max-class-count reversal at w=3,h=2 across boundary environments.
    w32 = rev["boundary_env_w3h2_default_obs"]
    assert w32["pb"]["total_reversing_pairs_env_rule"] == 0
    assert w32["mcc"]["total_reversing_pairs_env_rule"] > 0
    assert w32["mcc"]["canonical_witness"] is not None


def test_heldout_and_memory_examples():
    held = _load("atlas_heldout.json")
    curated = _load("atlas_curated.json")
    assert set(curated["heldout_rules"]).isdisjoint(set(curated["curated_rules"]))
    assert held["heldout_rules"] == curated["heldout_rules"]
    assert len(held["heldout_rules"]) >= 10
    # Held-out entries exist at several sizes including w=4,h=1.
    sizes = {(e["w"], e["h"]) for e in held["entries"]}
    assert {(2, 1), (2, 2), (3, 1), (3, 2), (4, 1)} <= sizes
    assert len(held["closed_ring_entries"]) > 0
    # Recompute one held-out entry exactly and check monotonicity on a sample.
    sample = next(
        e
        for e in held["entries"]
        if e["rule"] == held["heldout_rules"][0]
        and e["w"] == 3
        and e["h"] == 2
        and e["catalog_name"] == "free_all"
    )
    env = atlas.build_named_open_env(
        sample["rule"], 3, 2,
        ("all_free_boundary_streams", "free_all", (0, 1, 2, 3)),
    )
    q = core.min_contextual_quotient(env.trajectories, 2, ["pair", "pair"], "full", 3)
    assert q["class_counts"] == sample["quotient"]["class_counts"]
    assert q["persistent_bits"] == sample["quotient"]["persistent_bits"]
    zero = next(
        e
        for e in held["entries"]
        if e["rule"] == sample["rule"] and e["w"] == 3 and e["h"] == 2
        and e["catalog_name"] == "zero"
    )
    assert zero["quotient"]["max_class_count"] <= sample["quotient"]["max_class_count"]

    # Memory examples: exact identities and separated cost units.
    mem = _load("memory_examples.json")
    assert "persistent bits" in mem["note"].lower()
    for ex in mem["examples"]:
        q = ex["quotient"]
        m = ex["memory"]
        assert m["persistent_bits"] == q["persistent_bits"]
        assert m["persistent_bits"] == core.ceil_log2(max(q["class_counts"]))
        assert m["full_state_persistent_bits"] in (ex.get("w", ex.get("N")),)
        assert m["quotient_transition_table_bits_exercised_total"] >= 0
        assert m["encoder_table_bits_reachable"] >= 0
    labels = {ex["label"]: ex for ex in mem["examples"]}
    assert labels["rule90_closed_N3_h1_parity"]["memory"]["persistent_bits"] == 1
    assert labels["rule90_open_w3_h1_free_all"]["memory"]["persistent_bits"] == 3
    # Baseline identities in curated data for rule 90 w=2,h=1.
    base = curated["baselines"]["rule90_w2_h1"]
    assert base["free_static_cut_profile"]["cuts"]["left_wall"]["rank"]["rational_rank"] == 4
    assert [x["rank"]["rational_rank"] for x in base["free_time_cut_profile"]] == [4, 4]
    assert base["free_mpo_profile"]["max_bond_dimension"] == 16
    assert base["linear_observability_free_trace_final"]["persistent_bits"] == 2


def test_seed_checks_still_pass():
    result = subprocess.run(
        [sys.executable, str(ROOT / "seed.py")],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "All seed checks passed." in result.stdout
