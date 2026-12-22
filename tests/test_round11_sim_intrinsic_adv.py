"""Tests for Round-11 lane C2 ``sim-intrinsic-adv``.

The tests check (a) lane artifact/schema/hash consistency, (b) the AST import
firewall against the replicated lanes, and (c) independent spot recomputations
from the fresh lane modules.
"""

from __future__ import annotations

import ast
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.round11_sim_intrinsic_adv import (  # noqa: E402
    bench_adv,
    conserved_adv,
    core,
    intrinsic_adv,
    sim_adv,
)

LANE = "round11_sim_intrinsic_adv"
BASE = ROOT / "experiments" / LANE
RESULTS_PATH = BASE / "data" / "results.json"
MANIFEST_PATH = BASE / "manifest.json"
CLAIMS_PATH = BASE / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round11_sim_intrinsic_adv.py"
TARGET_PREFIXES = (
    "experiments.round11_simulator",
    "experiments.round11_conserved",
    "experiments.round11_intrinsic_boundaries",
    "experiments.round11_bench",
    "experiments.round11_collisions",
    "experiments.round11_object_discovery",
    "experiments.round11_vacuum_discovery",
    "experiments.round11_rule110_catalog",
)

_RESULTS = None
_MANIFEST = None


def _results():
    global _RESULTS
    if _RESULTS is None:
        _RESULTS = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    return _RESULTS


def _manifest():
    global _MANIFEST
    if _MANIFEST is None:
        _MANIFEST = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    return _MANIFEST


def test_artifacts_and_manifest_hashes():
    for rel in (
        "core.py", "sim_adv.py", "conserved_adv.py", "intrinsic_adv.py",
        "bench_adv.py", "run_all.py", "notes.md", "claims.tsv",
        "__init__.py", "data/results.json", "manifest.json",
    ):
        assert (BASE / rel).exists(), rel
    assert TEST_PATH.exists()
    manifest = _manifest()
    assert manifest["lane"] == LANE
    assert manifest["owner"] == "round11-sim-intrinsic-adv"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round11_sim_intrinsic_adv.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round11_sim_intrinsic_adv.py"
    assert manifest["results_sha256"] == hashlib.sha256(RESULTS_PATH.read_bytes()).hexdigest()
    required = [
        f"experiments/{LANE}/core.py",
        f"experiments/{LANE}/sim_adv.py",
        f"experiments/{LANE}/conserved_adv.py",
        f"experiments/{LANE}/intrinsic_adv.py",
        f"experiments/{LANE}/bench_adv.py",
        f"experiments/{LANE}/run_all.py",
        f"experiments/{LANE}/notes.md",
        f"experiments/{LANE}/claims.tsv",
        f"tests/test_{LANE}.py",
    ]
    for rel in required:
        assert rel in manifest["source_sha256"], rel
        assert manifest["source_sha256"][rel] == hashlib.sha256((ROOT / rel).read_bytes()).hexdigest(), rel
    results = _results()
    assert results["lane"] == LANE
    assert results["round"] == 11
    assert results["owner"] == "round11-sim-intrinsic-adv"


def test_claims_schema():
    lines = CLAIMS_PATH.read_text(encoding="utf-8").splitlines()
    header = lines[0].split("\t")
    assert header == [
        "id", "claim", "status", "evidence", "source",
        "assumptions", "strongest_objection", "owner", "round",
    ]
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    seen_ids = set()
    assert len(lines) > 5
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, (len(cols), line[:80])
        assert cols[0] not in seen_ids
        seen_ids.add(cols[0])
        assert cols[0].isdigit(), cols[0]
        assert cols[2] in allowed, cols[2]
        assert cols[7] == "round11-sim-intrinsic-adv"
        assert cols[8] == "11"
        assert all(cols[i] for i in range(9))


def test_ast_import_firewall():
    for path in sorted(BASE.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not any(alias.name.startswith(p) for p in TARGET_PREFIXES), (path.name, alias.name)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert not any(mod.startswith(p) for p in TARGET_PREFIXES), (path.name, mod)
                for alias in node.names:
                    full = f"{mod}.{alias.name}"
                    assert not any(full.startswith(p) for p in TARGET_PREFIXES), (path.name, full)


def test_core_ring_conventions_and_shrink_equivalence():
    # bitwise fast paths must agree with the literal rule_bit definition
    for rule in (110, 54, 184, 90, 102, 170, 30, 45, 22):
        for n in (1, 2, 3, 4, 5, 7):
            for x in (0, 1, (1 << n) - 1, (1 << (n // 2)) if n > 1 else 1, 0b10101 & ((1 << n) - 1)):
                expected = 0
                for i in range(n):
                    l = (x >> ((i - 1) % n)) & 1
                    c = (x >> i) & 1
                    h = (x >> ((i + 1) % n)) & 1
                    if core.rule_bit(rule, l, c, h):
                        expected |= 1 << i
                assert core.step_ring(x, rule, n) == expected, (rule, n, x)
    # bitwise shrinking window must equal the literal interior update
    def naive_shrink(x, width, rule, steps):
        cur, w = x & ((1 << width) - 1), width
        for _ in range(steps):
            nxt = 0
            for j in range(w - 2):
                if core.rule_bit(rule, (cur >> j) & 1, (cur >> (j + 1)) & 1, (cur >> (j + 2)) & 1):
                    nxt |= 1 << j
            cur, w = nxt, w - 2
        return cur
    for rule in (110, 54, 184, 30, 90):
        for width in (3, 4, 5, 6):
            for steps in (1, 2, 3):
                if width - 2 * steps < 1:
                    continue
                for x in range(1 << min(width, 5)):
                    assert intrinsic_adv.shrink_block(x, width, rule, steps) == naive_shrink(
                        x, width, rule, steps
                    ), (rule, width, steps, x)


def test_simulator_replication_spotchecks():
    collisions = core.load_json(sim_adv.COLLISIONS_PATH)
    datasets = sim_adv.compile_all_datasets(collisions)
    target = core.load_json(sim_adv.SIMULATOR_RESULTS_PATH)
    # all reaction pairs compile exactly
    for key, ds in datasets.items():
        rep = {tuple(r["species_pair"]): r for r in target["reaction_tables"][key]["reactions"]}
        assert set(rep) == set(ds.reactions)
        for pair, re in ds.reactions.items():
            rr = rep[pair]
            assert rr["outcome"] == re.outcome
            assert rr["unresolved"] == re.unresolved
            assert [list(c) for c in re.onset_conditions] == rr["onset_conditions"]
            assert rr["source_entry_count"] == re.source_count
    # free-flow certificate exact counts and zero failures
    ff = sim_adv.validate_free_flow(datasets)
    assert ff["rule110"]["checks"] == 101 and ff["rule110"]["failures"] == 0
    assert ff["rule54"]["checks"] == 24 and ff["rule54"]["closure_failures"] == 0
    assert ff["rule184_alternating"]["checks"] == 2
    # one declared colliding configuration exact (full row, cost, events)
    spec = next(s for s in target["config_simulations"] if s["name"] == "r110_annihilation_pair")
    ds = datasets["rule110"]
    res = sim_adv.simulate(ds, spec["N"], spec["horizon"], spec["initial_particles"])
    tr = sim_adv.check_trace(ds, res, spec["initial_particles"], tag="test")
    assert tr["exact_full_row_agreement"] and tr["sample_checks_all_pass"]
    assert tr["events"] == spec["simulator"]["events"]
    assert tr["cost"] == spec["simulator"]["cost"]
    assert tr["collision_windows"] == spec["trace_check"]["collision_windows"]
    # ring-wrap witness exact code
    wr = next(w for w in target["failure_witnesses"] if w["name"] == "w_ring_wrap_aliasing")
    try:
        sim_adv.simulate(ds, wr["N"], wr["horizon"], wr["initial_particles"], caps=wr["caps"])
        raise AssertionError("expected failure")
    except sim_adv.DeclarativeFailure as exc:
        assert exc.code == "ring_wrap_aliasing"
    # AST check of target simulator module
    ast_rep = sim_adv.ast_check_target_simulator()
    assert ast_rep["no_lattice_stepping"] and not ast_rep["imports_direct_ca"]


def test_conserved_replication_spotchecks():
    # microscopic Rule-184 particle number exhaustive n<=12
    micro = conserved_adv.rule184_microscopic()
    assert micro["ring_states_checked"] == 8190 and micro["ring_failures"] == 0
    assert micro["open_states_checked"] == 8190 and micro["open_failures"] == 0
    assert micro["open_loss_witness"]["initial_word"] == "0001"
    assert micro["open_loss_witness"]["next_word"] == "0000"
    # GF(2) linear invariants small exact cases
    assert conserved_adv.gf2_linear_invariants(90, 6)["nullity"] == 2
    assert conserved_adv.gf2_linear_invariants(90, 5)["nullity"] == 0
    assert conserved_adv.gf2_linear_invariants(54, 4)["nullity"] == 2
    assert conserved_adv.gf2_linear_invariants(54, 5)["nullity"] == 0
    # local additive Q charge small exact cases
    assert conserved_adv.local_additive_coboundary(184, 2)["nontrivial_dimension"] == 1
    assert conserved_adv.local_additive_coboundary(170, 3)["nontrivial_dimension"] == 4
    assert conserved_adv.local_additive_coboundary(54, 3)["nontrivial_dimension"] == 0
    assert conserved_adv.local_additive_coboundary(110, 3)["nontrivial_dimension"] == 0
    # collision-table linear systems on Rule-184 alternating and Rule-54
    collisions = core.load_json(conserved_adv.COLLISIONS_PATH)
    datasets = conserved_adv.parse_datasets(collisions)
    lin_alt = conserved_adv.collision_linear_systems(datasets["rule184_alternating"])
    assert lin_alt["count_system"]["nullity"] == 1
    assert lin_alt["count_system"]["basis_vectors"] == [[1, -1]]
    assert lin_alt["count_velocity_system"]["nullity"] == 0
    lin_54 = conserved_adv.collision_linear_systems(datasets["rule54"])
    assert lin_54["count_system"]["nullity"] == 1
    assert lin_54["count_system"]["basis_vectors"] == [[1, 0, 1, 0]]
    assert lin_54["modular_nullspace"]["2"]["nullity"] == 2
    assert lin_54["mod2_lifting"]["torsion_only_vectors"] == [[1, 1, 0, 1]]
    # selected replay hashes
    replays = conserved_adv.build_micro_replays(datasets)
    assert replays["hash_failures"] == 0
    assert replays["selected_replay_count"] == 10
    assert replays["selected_control_replay_count"] == 4
    assert replays["rule184_adjacent_cluster_replay"]["all_hashes_match"]


def test_intrinsic_replication_spotchecks():
    # background enumeration for the smaller rules/rings
    o30 = intrinsic_adv.enumerate_orbits(30, 14, 14)
    assert len(o30) == 7 and sum(1 for o in o30 if o["is_shift_orbit"]) == 5
    o54 = intrinsic_adv.enumerate_orbits(54, 14, 14)
    assert len(o54) == 25 and sum(1 for o in o54 if o["is_shift_orbit"]) == 6
    # circular hull tie witness and unique witness
    h = intrinsic_adv.circular_hull([0, 3], 6)
    assert h["hull_width"] == 4 and h["tie"] and h["arcs"] == [[0, 4], [3, 4]]
    assert intrinsic_adv.circular_hull([0, 2], 6) == {"hull_width": 3, "arcs": [[0, 3]], "tie": False}
    # static partition class counts
    assert [intrinsic_adv.block_horizon_classes(184, w, 3) for w in range(1, 6)] == [2, 4, 8, 15, 27]
    assert [intrinsic_adv.block_horizon_classes(110, w, 3) for w in range(1, 6)] == [2, 4, 8, 16, 32]
    # cost-profile collision W4 and readout collapse W7
    p_move = intrinsic_adv.block_frame_transducer(184, 1, 1, 1, "edge")["profile"]
    p_static = intrinsic_adv.block_frame_transducer(184, 1, 1, 0, "edge")["profile"]
    assert p_move == p_static
    assert intrinsic_adv.block_frame_transducer(54, 4, 1, 1, "leading")["profile"]["state_bits"] == 1
    assert intrinsic_adv.block_frame_transducer(54, 4, 1, 1, "word")["profile"]["state_bits"] == 4
    # W8 integer-to-word serialization discrepancy
    assert core.int_to_word(8, 5) == "00010"
    assert intrinsic_adv.shrink_block(8, 5, 184, 1) == 0


def test_bench_subset_spotchecks():
    # external vectors match target data exactly
    target = core.load_json(bench_adv.BENCH_RESULTS_PATH)
    ext = bench_adv.external_vector_holdout()
    assert ext == target["held_out_checks"]["external_vectors"]
    # one census matches target row exactly
    c184 = bench_adv.census_backgrounds(184, 14)
    rep184 = next(r for r in target["background_census"]["rows"] if r["rule"] == 184)
    assert c184["candidate_count"] == rep184["candidate_count"] == 353
    assert c184["checks"] == rep184["checks"]
    assert c184["failures"] == 0
    # minimal-period alias and light-cone controls
    alias = bench_adv.minimal_period_aliasing_check()
    assert alias["census_p4_excludes_alias"] and alias["minimal_period_p4"] == 2
    cone = bench_adv.rule90_light_cone_control()
    assert cone["spans"] == [2 * t + 1 for t in range(16)]
    assert cone["first_span_exceeds_cap_time"] == 7
    # cross-lane manifest results hashes all match
    manifests = bench_adv.manifest_hash_checks()
    assert manifests
    for lane, row in manifests.items():
        assert row["present"], lane
        assert row["results_sha256_match"], lane
        assert not row["source_mismatches"], lane


def test_results_verdicts_and_discrepancies():
    results = _results()
    counts = results["verdict_counts"]
    assert counts.get("refuted", 0) == 0
    assert counts.get("replicated", 0) >= 10
    sim = results["simulator"]["summary"]
    assert sim["declared_configs_all_replicated"]
    assert sim["reaction_validation_entries_checked"] == 556
    assert sim["reaction_validation_onset_matches"] == 556
    assert sim["reaction_validation_pre_onset_checks"] == 23215
    assert sim["reaction_validation_resolved_verified"] == 346
    assert sim["failure_witnesses_all_replicated"]
    assert sim["adversarial_no_onset_solution_count"] == 0
    assert sim["ast_no_lattice_stepping"]
    con = results["conserved"]["summary"]
    assert con["linear_systems_all_match"]
    assert con["candidates_all_match"]
    assert con["micro_replay_hash_failures"] == 0
    assert con["gf2_nullity_match_all"] and con["local_additive_dims_match_all"]
    intr = results["intrinsic_boundaries"]["summary"]
    assert intr["background_family_all_match"]
    assert intr["c1_components_all_match"]
    assert intr["c2_all_match"]
    assert intr["c3_presentations_all_match"]
    assert intr["static_partitions_all_match"]
    assert intr["gauge_all_match"] and intr["identifiability_all_match"]
    assert intr["checks_match_reported"] and intr["checks_all_true"]
    ben = results["bench"]["summary"]
    assert ben["census_rules_all_match"] and ben["block_shift_all_match"]
    assert ben["observation_selection_all_match"]
    assert ben["external_vectors_all_match"]
    assert ben["heldout_species_all_match"]
    assert ben["hash_bound_all_results_match"] and ben["hash_bound_all_sources_match"]
    assert results["bench"]["unreplicated_by_design"]
    disc = "\n".join(results["discrepancies"])
    assert "three controls" in disc
    assert "00010" in disc
    assert "r110_stationary" in disc
    assert len(results["discrepancies"]) >= 4
