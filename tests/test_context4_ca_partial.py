"""Exact deterministic tests for Round 4 lane 3 (CA partial-observation witness)."""

from __future__ import annotations

import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.contextual_ca import core
from experiments.context4_ca_partial import replacement as rp

DATA_DIR = ROOT / "experiments" / "context4_ca_partial" / "data"


def _load_results() -> dict:
    return json.loads((DATA_DIR / "results.json").read_text())


def _load_manifest() -> dict:
    return json.loads((DATA_DIR / "manifest.json").read_text())


def _parse_transition_tables(raw_tables: list) -> list:
    out = []
    for raw in raw_tables:
        table = {}
        for key, value in raw.items():
            u, a = key.split(",")
            table[(int(u), int(a))] = int(value)
        out.append(table)
    return out


def _bruteforce_h2_prescribed_profile(trajectories, w, trace_modes, final_mode):
    """Independent brute force over initial partitions and all bucket colours."""
    by_x0 = defaultdict(list)
    for states, inputs in trajectories:
        by_x0[states[0]].append((states, inputs))
    S0 = sorted(by_x0)
    trace0 = {x: core.trace_label(x, w, trace_modes[0]) for x in S0}
    S2 = core.traj_states_layers(trajectories, 2)[2]
    final2 = {x: core.final_label(x, w, final_mode) for x in S2}
    k2 = len(set(final2.values()))
    best = None
    for part in core.set_partitions(len(S0)):
        k0 = max(part) + 1
        ok = True
        for i in range(len(S0)):
            for j in range(i):
                if part[i] == part[j] and trace0[S0[i]] != trace0[S0[j]]:
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        buckets = defaultdict(list)
        for i, x0 in enumerate(S0):
            for states, inputs in by_x0[x0]:
                buckets[(int(part[i]), int(inputs[0]))].append(
                    (states[1], int(inputs[1]), states[2])
                )
        keys = sorted(buckets)
        sigs = []
        for key in keys:
            occs = buckets[key]
            l1 = {core.trace_label(x1, w, trace_modes[1]) for x1, _, _ in occs}
            if len(l1) != 1:
                ok = False
                break
            req = defaultdict(set)
            for _, a1, x2 in occs:
                req[a1].add(final2[x2])
            if any(len(v) != 1 for v in req.values()):
                ok = False
                break
            sigs.append((next(iter(l1)), {a: next(iter(v)) for a, v in req.items()}))
        if not ok:
            continue
        nb = len(keys)
        # Independent exact minimum graph colouring by k-colourability DFS.
        incomp = [0] * nb
        for i in range(nb):
            for j in range(i + 1, nb):
                li, di = sigs[i]
                lj, dj = sigs[j]
                bad = li != lj
                if not bad:
                    for a in set(di) & set(dj):
                        if di[a] != dj[a]:
                            bad = True
                            break
                if bad:
                    incomp[i] |= 1 << j
                    incomp[j] |= 1 << i
        order = sorted(range(nb), key=lambda i: (-incomp[i].bit_count(), i))

        def colorable(k):
            colors = [-1] * nb

            def dfs(pos):
                if pos == nb:
                    return True
                v = order[pos]
                forbidden = {
                    colors[u] for u in range(nb)
                    if colors[u] >= 0 and ((incomp[v] >> u) & 1)
                }
                for c in range(min(k, pos + 1)):
                    if c in forbidden:
                        continue
                    colors[v] = c
                    if dfs(pos + 1):
                        return True
                    colors[v] = -1
                return False

            return dfs(0)

        k1 = None
        for k in range(1, nb + 1):
            if colorable(k):
                k1 = k
                break
        assert k1 is not None
        profile = (k0, k1, k2)
        cost = (max(profile), sum(profile), profile)
        if best is None or cost < best:
            best = cost
    return best[2], best[0], best[1]


def test_rule6_witness_tables_reachability_and_quotient_minimality():
    results = _load_results()
    w = results["witness"]
    assert (w["rule"], w["w"], w["h"], w["N"], w["pos"], w["initial_mode"]) == (
        6, 2, 2, 4, 0, "all"
    )
    assert w["trace_modes"] == ["none", "none"]
    assert w["final_mode"] == "parity"
    env = core.build_ring_env(6, 2, 2, 4, pos=0, initial_mode="all")
    assert w["trajectories"] == [
        {"states": list(st), "inputs": list(inp)} for st, inp in env.trajectories
    ]
    # Not unreachable-state removal: every block state is reachable at every layer.
    assert w["reachable_state_counts"] == [4, 4, 4]
    assert w["reachable_states"] == [[0, 1, 2, 3], [0, 1, 2, 3], [0, 1, 2, 3]]
    # Quotient values and independent brute-force cross-check.
    q = core.min_contextual_quotient(env.trajectories, 2, ["none", "none"], "parity", 2)
    assert q["class_counts"] == [4, 3, 2]
    assert q["persistent_bits"] == 2
    assert w["quotient"]["class_counts"] == [4, 3, 2]
    assert w["quotient"]["classes"] == q["classes"]
    bf = rp.brute_force_quotient_min(env.trajectories, 2, 2, ["none", "none"], "parity")
    assert bf["class_counts"] == (4, 3, 2)
    assert bf["persistent_bits"] == 2
    assert w["quotient"]["bruteforce_crosscheck"]["class_counts"] == [4, 3, 2]
    # No quotient partition has max <= 2 (bits <= 1); the terminal layer alone is
    # 2 parity classes but layer 0 needs all 4 initial states separated.
    assert bf["candidate_partition_counts"][0] <= 15  # Bell(4)
    # Explicit terminal parity classes are {0,3} and {1,2}.
    assert q["classes"][2] == [[0, 3], [1, 2]]
    assert q["final_class_labels"] == [0, 1]


def test_rule6_prescribed_and_coupled_replacements_are_exact():
    results = _load_results()
    w = results["witness"]
    env = core.build_ring_env(6, 2, 2, 4, pos=0, initial_mode="all")
    # Independent brute force over the prescribed h=2 layout agrees with the solver.
    profile, maxk, sumk = _bruteforce_h2_prescribed_profile(
        env.trajectories, 2, ("none", "none"), "parity"
    )
    assert profile == (2, 2, 2)
    assert maxk == 2 and sumk == 6
    pres = w["prescribed_arbitrary"]
    assert pres["class_counts"] == [2, 2, 2]
    assert pres["persistent_bits"] == 1
    pres_repl = {
        "class_counts": tuple(pres["class_counts"]),
        "initial_map": {int(k): int(v) for k, v in pres["initial_map"].items()},
        "transition_table": _parse_transition_tables(pres["transition_table"]),
        "trace_class_labels": [{int(k): int(v) for k, v in d.items()} for d in pres["trace_class_labels"]],
        "final_class_labels": {int(k): int(v) for k, v in pres["final_class_labels"].items()},
        "reachable_states": w["reachable_states"],
        "w": 2,
    }
    check = rp.verify_prescribed_replacement(
        pres_repl, env.trajectories, 2, ["none", "none"], "parity"
    )
    assert check["ok"] and check["rollout_count"] == 16

    # Coupled product replacement: explicit two-state-per-layer machine.
    cr = w["coupled_replacement"]
    assert cr["class_counts"] == [2, 2, 2]
    assert cr["persistent_bits"] == 1
    repl = {
        "class_counts": tuple(cr["class_counts"]),
        "initial_map": {int(k): int(v) for k, v in cr["initial_map"].items()},
        "transition_table": _parse_transition_tables(cr["transition_table"]),
        "trace_class_labels": [{int(k): int(v) for k, v in d.items()} for d in cr["trace_class_labels"]],
        "final_class_labels": {int(k): int(v) for k, v in cr["final_class_labels"].items()},
        "interface_outputs": [{int(k): int(v) for k, v in d.items()} for d in cr["interface_outputs"]],
        "reachable_states": w["reachable_states"],
    }
    # Tables must be total on every (state, boundary input) pair.
    assert len(repl["transition_table"][0]) == 2 * 4
    assert len(repl["transition_table"][1]) == 2 * 4
    assert repl["interface_outputs"] == [{0: 0, 1: 0}, {0: 0, 1: 0}]
    coupled = rp.verify_coupled_ring_replacement(
        6, 2, 2, 4, 0, "all", repl, ["none", "none"], "parity"
    )
    assert coupled["ok"], coupled["errors"]
    assert coupled["initial_global_count"] == 16
    assert coupled["rollout_count"] == 16
    assert cr["rollout_check"]["ok"] is True
    assert cr["rollout_check"]["initial_global_count"] == 16
    assert cr["rollout_check"]["rollouts"] == coupled["rollouts"]

    # Independent coupled rollout simulation in the test (different code path
    # from the verifier) over all 16 initial global configurations.
    region_rows = rp.simulate_ring_region(6, 2, 2, 4, 0, "all", ["none", "none"], "parity")
    region_by_initial = {row["initial_global"]: row for row in region_rows}
    ext_positions = [2, 3]
    ext_mask = (1 << 2) | (1 << 3)
    for g0 in range(16):
        u = repl["initial_map"][g0 & 3]
        ext = g0 & ext_mask
        obs = []
        for t in range(2):
            ep = repl["interface_outputs"][t][u]
            obs.append(rp.trace_label_from_endpoint_pair(ep, "none"))
            a = (((ext >> 3) & 1) << 1) | ((ext >> 2) & 1)
            u = repl["transition_table"][t][(u, a)]
            ge = ext
            # endpoints (L_out, R_out) placed at block positions 0 and 1
            lout = (ep >> 1) & 1
            rout = ep & 1
            ge = (ge & ~3) | lout | (rout << 1)
            ng = 0
            for c in ext_positions:
                l = (ge >> ((c - 1) % 4)) & 1
                cc = (ge >> c) & 1
                rr = (ge >> ((c + 1) % 4)) & 1
                ng |= core.rule_bit(6, l, cc, rr) << c
            ext = ng
        obs.append(repl["final_class_labels"][u])
        assert obs == region_by_initial[g0]["observations"]

    # Exact minimisation: parity takes both values at layer h, so >=2 terminal
    # states (>=1 bit); the machine attains max class count 2 -> exactly 1 bit.
    final_vals = {
        row["observations"][-1] for row in region_rows
    }
    assert final_vals == {0, 1}
    assert cr["terminal_lower_bound_bits"] == 1
    assert cr["exact_coupled_persistent_bits"] == 1
    # The non-quotient splitting is real: at layer 1 block states 0,1,2 occur in
    # both replacement states (a non-functional block-state -> replacement-state map).
    lifting = defaultdict(set)
    for row in coupled["rollouts"]:
        for t in (1, 2):
            lifting[(t, row["region_block_states"][t])].add(row["replacement_states"][t])
    assert len(lifting[(1, 0)]) == 2
    assert len(lifting[(1, 1)]) == 2
    assert len(lifting[(1, 2)]) == 2


def test_rule6_baselines_total_input_and_complete_observation_show_no_gap():
    # Total-input open-block baseline with the same declared observation.
    env_open = core.build_open_env(6, 2, 2, list(range(4)), [(0, 1, 2, 3)] * 2, "open", "open")
    q_open = core.min_contextual_quotient(env_open.trajectories, 2, ["none", "none"], "parity", 2)
    a_open = rp.prescribed_arbitrary_h2(env_open.trajectories, 2, ["none", "none"], "parity")
    assert q_open["class_counts"] == [4, 4, 2]
    assert list(a_open["class_counts"]) == [4, 4, 2]
    assert q_open["persistent_bits"] == a_open["persistent_bits"] == 2
    assert core.traj_states_layers(env_open.trajectories, 2) == [[0, 1, 2, 3]] * 3

    # Complete-observation ring baseline (trace pair = full block state for w=2).
    env_ring = core.build_ring_env(6, 2, 2, 4, pos=0, initial_mode="all")
    q_full = core.min_contextual_quotient(env_ring.trajectories, 2, ["pair", "pair"], "full", 2)
    a_full = rp.prescribed_arbitrary_h2(env_ring.trajectories, 2, ["pair", "pair"], "full")
    assert q_full["class_counts"] == [4, 4, 4]
    assert list(a_full["class_counts"]) == [4, 4, 4]
    assert q_full["persistent_bits"] == a_full["persistent_bits"] == 2

    # Partial trace 'left' or pairwise trace with parity final also shows no gap.
    q_left = core.min_contextual_quotient(env_ring.trajectories, 2, ["left", "left"], "full", 2)
    a_left = rp.prescribed_arbitrary_h2(env_ring.trajectories, 2, ["left", "left"], "full")
    assert q_left["class_counts"] == list(a_left["class_counts"]) == [4, 4, 4]
    q_pair_par = core.min_contextual_quotient(env_ring.trajectories, 2, ["pair", "pair"], "parity", 2)
    a_pair_par = rp.prescribed_arbitrary_h2(env_ring.trajectories, 2, ["pair", "pair"], "parity")
    assert q_pair_par["class_counts"] == list(a_pair_par["class_counts"]) == [4, 4, 2]
    # Committed witness baselines agree.
    w = _load_results()["witness"]
    assert w["baselines"]["total_input_open_block"]["separation"] is False
    assert w["baselines"]["complete_observation_ring"]["separation"] is False


def test_rule207_prescribed_gap_is_killed_by_coupled_product():
    results = _load_results()
    s = results["spurious_prescribed_candidate"]
    assert (s["rule"], s["w"], s["h"], s["N"], s["initial_mode"]) == (207, 2, 2, 4, "ext_zero")
    assert s["trace_modes"] == ["left", "left"]
    assert s["final_mode"] == "full"
    assert s["quotient"]["class_counts"] == [3, 2, 2]
    assert s["quotient"]["persistent_bits"] == 2
    assert s["prescribed_arbitrary"]["class_counts"] == [2, 2, 2]
    assert s["prescribed_arbitrary"]["persistent_bits"] == 1
    assert s["prescribed_arbitrary"]["rollout_check"]["ok"] is True
    # Independent brute-force confirms quotient and the prescribed h=2 optimum.
    env = core.build_ring_env(207, 2, 2, 4, pos=0, initial_mode="ext_zero")
    bf_q = rp.brute_force_quotient_min(env.trajectories, 2, 2, ["left", "left"], "full")
    assert bf_q["class_counts"] == (3, 2, 2)
    profile, maxk, sumk = _bruteforce_h2_prescribed_profile(
        env.trajectories, 2, ("left", "left"), "full"
    )
    assert profile == (2, 2, 2) and maxk == 2 and sumk == 6
    # Coupled verification fails: initial exterior is zero for both x0=1 and
    # x0=3, they share left trace 1 but R final full outputs are 1 vs 3.
    coupled = s["coupled_verification_of_total_extension"]
    assert coupled["ok"] is False
    assert coupled["errors"]
    assert any("g0=3" in e for e in coupled["errors"])
    rows = rp.simulate_ring_region(207, 2, 2, 4, 0, "ext_zero", ["left", "left"], "full")
    by_block = {row["initial_block"]: row for row in rows}
    assert by_block[1]["observations"][0] == 1
    assert by_block[3]["observations"][0] == 1
    assert by_block[1]["observations"][2] == 1
    assert by_block[3]["observations"][2] == 3
    assert by_block[1]["initial_global"] & 0b1100 == 0
    assert by_block[3]["initial_global"] & 0b1100 == 0
    # Analytic lower bound: >=3 U0 states => persistent bits >=2 in any coupled
    # replacement, so this candidate does not yield a coupled bit separation.
    assert s["coupled_lower_bound"]["min_U0_states"] == 3
    assert s["coupled_lower_bound"]["persistent_bits"] == 2
    assert s["quotient"]["persistent_bits"] == 2


def test_bounded_scan_summaries_and_h1_equality():
    results = _load_results()
    scans = results["scans"]
    # h=1 exact equality over all 256 rules at w=2 and w=3 (selected ring mode).
    for key in ("h1_ring_w2_N4_all", "h1_ring_w3_N4_all"):
        assert scans[key]["checks"] == 512
        assert scans[key]["any_gap_count"] == 0
        assert scans[key]["bit_gap_count"] == 0
    # Cartesian open-block total-input baseline: zero gaps in the scanned modes.
    assert scans["open_w2_h2_total_input"]["any_gap_count"] == 0
    assert scans["open_w2_h2_total_input"]["bit_gap_count"] == 0
    # Closed ring autonomous curated scan: zero gaps.
    assert scans["closed_ring_N3_h2_curated"]["any_gap_count"] == 0
    assert scans["closed_ring_N3_h2_curated"]["bit_gap_count"] == 0
    # Complete-observation ring scans (pair/full) contain zero gaps for all 256.
    for key in ("ring_w2_h2_N4_all", "ring_w2_h2_N4_ext_zero", "ring_w2_h2_N5_all"):
        pair_full = scans[key]["by_mode"]["pair/full"]
        assert pair_full["any_gap_count"] == 0
        assert pair_full["bit_gap_count"] == 0
        pair_parity = scans[key]["by_mode"]["pair/parity"]
        assert pair_parity["any_gap_count"] == 0
        assert pair_parity["bit_gap_count"] == 0
    # In N4 all initial ring, prescribed persistent-bit gaps appear only when
    # the trace observation is completely unobserved ('none').
    n4_modes_with_bit_gap = {
        m for m, v in scans["ring_w2_h2_N4_all"]["by_mode"].items()
        if v["bit_gap_count"] > 0
    }
    assert n4_modes_with_bit_gap == {"none/parity", "none/site0", "none/siteR"}
    assert scans["ring_w2_h2_N4_all"]["by_mode"]["none/parity"]["bit_gap_count"] == 86
    assert 6 in scans["ring_w2_h2_N4_all"]["by_mode"]["none/parity"]["bit_gap_rules"]
    assert scans["ring_w2_h2_N4_all"]["by_mode"]["none/parity"]["bit_gap_example"] == {
        "rule": 6,
        "quotient_profile": [4, 3, 2],
        "arbitrary_profile": [2, 2, 2],
        "quotient_persistent_bits": 2,
        "arbitrary_persistent_bits": 1,
    }
    # N4 ext_zero prescribed bit gaps require a nonconstant partial trace.
    n4e_modes = {
        m for m, v in scans["ring_w2_h2_N4_ext_zero"]["by_mode"].items()
        if v["bit_gap_count"] > 0
    }
    assert n4e_modes == {
        "left/full", "left/parity", "left/site0", "left/siteR",
        "right/full", "right/parity", "right/site0", "right/siteR",
    }
    # Direct fresh all-256 checks on the two fast baseline configurations.
    open_trajs = {
        r: core.build_open_env(r, 2, 2, list(range(4)), [(0, 1, 2, 3)] * 2, "open", "open").trajectories
        for r in range(256)
    }
    for r in range(256):
        q = core.min_contextual_quotient(open_trajs[r], 2, ["none", "none"], "parity", 2)
        a = rp.prescribed_arbitrary_h2(open_trajs[r], 2, ["none", "none"], "parity")
        assert tuple(a["class_counts"]) == tuple(q["class_counts"])
    ring_trajs = {
        r: core.build_ring_env(r, 2, 2, 4, pos=0, initial_mode="all").trajectories
        for r in range(256)
    }
    for r in range(256):
        q = core.min_contextual_quotient(ring_trajs[r], 2, ["pair", "pair"], "full", 2)
        a = rp.prescribed_arbitrary_h2(ring_trajs[r], 2, ["pair", "pair"], "full")
        assert tuple(a["class_counts"]) == tuple(q["class_counts"])
    assert tuple(core.min_contextual_quotient(
        ring_trajs[6], 2, ["pair", "pair"], "full", 2
    )["class_counts"]) == (4, 4, 4)


def test_accounting_and_deterministic_manifest():
    results = _load_results()
    manifest = _load_manifest()
    raw = (DATA_DIR / "results.json").read_bytes()
    assert manifest["results_bytes"] == len(raw)
    assert manifest["results_sha256"] == hashlib.sha256(raw).hexdigest()
    for name, expected in manifest["source_sha256"].items():
        path = ROOT / "experiments" / "context4_ca_partial" / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected
    w = results["witness"]
    qacct = w["quotient"]["accounting"]
    racct = w["coupled_replacement"]["accounting"]
    # Persistent bits: 2 vs 1 (strict separation).
    assert qacct["persistent_bits"] == 2
    assert racct["persistent_bits"] == 1
    # Standalone arbitrary description bits (initial map + full transition
    # tables + outputs) are below the full-state lookup-table bits; lane-2
    # quotient description with per-layer encoders is much larger.
    assert racct["standalone_description_bits_constant_interface_compressed"] == 22
    assert racct["standalone_description_bits"] == 30
    assert qacct["quotient_total_description_bits_exercised_incl_encoder"] == 64
    assert racct["full_state_transition_table_bits_free_alphabet"] == 32
    assert qacct["full_state_transition_table_bits_free_alphabet"] == 32
    assert racct["standalone_description_bits"] < 32
    assert qacct["quotient_total_description_bits_exercised_incl_encoder"] > 32
    # Conservative per-layer lifting relation table (because the replacement is
    # not a quotient and splits block states at layer 1) exceeds the 32-bit
    # full-state table, so the table-accounting verdict is unit-dependent.
    assert racct["lifting_relation_pairs_noninitial"] == 11
    assert racct["conservative_description_with_lifting_bits"] == 41
    assert racct["conservative_description_with_lifting_bits"] > 32
