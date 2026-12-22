"""Tests for Round-12 lane B2 (conservation-bridge / experiments/round12_conserved_bridge)."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

from experiments.round12_conserved_bridge import analysis, core

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round12_conserved_bridge"
RESULTS_PATH = LANE / "data/results.json"
MANIFEST_PATH = LANE / "manifest.json"
CLAIMS_PATH = LANE / "claims.tsv"
TEST_PATH = ROOT / "tests/test_round12_conserved_bridge.py"
CLAIMS_HEADER = [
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


@lru_cache(maxsize=None)
def _results() -> dict:
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _manifest() -> dict:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_manifest_and_provenance():
    manifest = _manifest()
    assert manifest["lane"] == "round12-conservation-bridge"
    assert manifest["command"] == "python3 -m experiments.round12_conserved_bridge.run_all"
    assert manifest["results_file"] == "data/results.json"
    raw = RESULTS_PATH.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert manifest["results_bytes"] == len(raw)
    assert manifest["parameters"] == _results()["caps"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert _sha256_file(p) == want, rel
    assert "tests/test_round12_conserved_bridge.py" in manifest["source_sha256"]
    res = _results()
    assert res["lane"] == "round12-conservation-bridge"
    assert res["owner"] == "round12-conservation-bridge"
    assert res["round"] == 12
    assert "exact integer" in res["evidence_type"]
    for item in res["input_provenance"]["results_files"]:
        p = ROOT / item["path"]
        assert p.exists(), item["path"]
        assert _sha256_file(p) == item["sha256"], item["path"]
        assert p.stat().st_size == item["bytes"]
    for item in res["input_provenance"]["documents"]:
        p = ROOT / item["path"]
        assert _sha256_file(p) == item["sha256"], item["path"]
    sa = res["input_provenance"]["stage_a_artifacts"]
    assert sa["present"]
    assert "experiments/round12_closure_model/data/results.json" in [
        x["path"] for x in sa["present"]
    ]
    assert "experiments/round12_bench/data/results.json" in [
        x["path"] for x in sa["present"]
    ]
    assert sa["absent_in_this_worktree"] == []
    assert "experiments/round12_rule110_closure" in sa["absent_at_lane_start"]
    assert "experiments/round12_panel_closure" in sa["absent_at_lane_start"]
    ext = res["input_provenance"]["external_full_texts"]["sausedo_solorio_2010"]
    assert ext["pdf_sha256_external"] == (
        "91da2a83cdd11a029aec779333cd23bb076b5b578904eefc03c33e24ebca41cd"
    )
    assert ext["pages"] == 12
    assert "uaeh.edu.mx" in ext["full_text_url_obtained"]


def test_claims_tsv_schema():
    lines = CLAIMS_PATH.read_text(encoding="utf-8").splitlines()
    assert lines[0].split("\t") == CLAIMS_HEADER
    assert len(lines) == 17
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line
        assert cols[0].isdigit(), cols[0]
        assert cols[2] in allowed, cols[2]
        assert cols[7] == "round12-conservation-bridge"
        assert cols[8] == "12"
        assert all(c.strip() for c in cols)


def test_stage_a_crosscheck_and_summary():
    res = _results()
    cm = res["stage_a_crosscheck"]["round12_closure_model"]
    assert cm["species_count"] == 23
    assert cm["mapping_table_rows"] == 23
    assert cm["total_failures"] == 0
    cv = cm["conservation_validation"]
    assert cv["committed_rank"] == 7 and cv["committed_nullity"] == 3
    assert cv["basis_space_equal_to_committed"] is True
    assert cv["checks"] == 1002 and cv["failures"] == 0
    bench = res["stage_a_crosscheck"]["round12_bench"]
    assert bench["rules_total"] == 9
    assert bench["species_unique_total"] == 12
    assert bench["closure_status_counts"] == {
        "strong_closure": 2,
        "vacuous": 6,
        "weak_closure": 1,
    }
    sm = res["summary"]
    assert sm["rule184_particle_number"]["ring_failures"] == 0
    assert sm["rule184_particle_number"]["open_failures"] == 0
    assert sm["rule184_particle_number"]["superposition_failures"] == 0
    assert sm["micro_replays"]["failures"] == 0
    assert sm["collision_table_linear_algebra"]["verification_failures"] == 0


def test_core_conventions_and_small_linear_algebra():
    # Rule truth tables.
    assert core.rule_bit(184, 1, 0, 0) == 1
    assert core.rule_bit(184, 1, 1, 0) == 0
    assert core.rule_bit(54, 0, 1, 0) == 1
    assert core.rule_bit(110, 0, 1, 0) == 1
    for rule in (110, 54, 184, 90, 102, 170, 0, 255):
        for n in (1, 2, 4):
            for x in range(1 << n):
                y = 0
                for i in range(n):
                    if core.rule_bit(
                        rule,
                        (x >> ((i - 1) % n)) & 1,
                        (x >> i) & 1,
                        (x >> ((i + 1) % n)) & 1,
                    ):
                        y |= 1 << i
                assert core.step_ring(x, rule, n) == y, (rule, n, x)
    assert core.word_to_int("1000", 4) == 1
    assert core.int_to_word(1, 4) == "1000"
    assert core.shift_right_int(core.word_to_int("100", 3), 1, 3) == core.word_to_int("010", 3)
    # Exact nullspace over Q: x+y=0, x-y=0 -> {0}.
    ns, piv = core.rref_nullspace_q([[1, 1], [1, -1]], 2)
    assert piv == [0, 1] and ns == []
    # A simple one-dimensional nullspace: x+y=0 -> (1,-1).
    ns, piv = core.rref_nullspace_q([[1, 1]], 2)
    assert len(ns) == 1 and core.primitive_integer_vector(ns[0]) == [1, -1]
    # De Bruijn cycle constraints agree with direct coboundary at small support.
    for rule, k in ((54, 3), (110, 3), (184, 3), (170, 3)):
        cyc = core.local_additive_cycle_q(rule, k)
        dir_ = core.local_additive_coboundary_q(rule, k)
        assert cyc["nontrivial_dim"] == dir_["nontrivial_dim"]
        assert cyc["phi_space_dim"] == dir_["phi_space_dim"]


def test_rule184_current_and_bridge():
    res = _results()
    cur = res["microscopic_invariants"]["rule184_rule170_currents"]
    assert cur["local_continuity_checks"] == 8
    assert cur["local_continuity_failures"] == 0
    assert cur["rule184_ring_exhaustive"]["states_checked"] == 8190
    assert cur["rule184_ring_exhaustive"]["failures"] == 0
    assert cur["rule184_open_exhaustive"]["states_checked"] == 8190
    assert cur["rule184_open_exhaustive"]["failures"] == 0
    w = cur["rule184_open_loss_witness"]
    assert w["initial_word"] == "0001" and w["next_word"] == "0000"
    assert w["initial_particles"] == 1 and w["next_particles"] == 0
    w170 = cur["rule170_open_loss_witness"]
    assert cur["rule170_open_exhaustive"]["failures"] == 0
    assert w170["initial_word"] == "1000" and w170["next_word"] == "0000"
    # Independent local identity and small-ring check.
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                assert core.rule_bit(184, l, c, h) - c == l * (1 - c) - c * (1 - h)
    for n in range(1, 7):
        for x in range(1 << n):
            assert core.step_ring(x, 184, n).bit_count() == x.bit_count()
            assert core.step_open(x, 184, n).bit_count() == x.bit_count() - ((x >> (n - 1)) & 1)
    br = res["particle_microscopic_bridges"]["rule184"]["alternating_background"]
    assert br["species_defect_charges"] == {"R184-S01": 1, "R184-S02": -1}
    assert br["table_entry_checks"] == 5 and br["table_entry_failures"] == 0
    assert br["replay_checks"] == 2 and br["replay_failures"] == 0
    scan = br["superposition_scan"]
    assert scan["states_checked"] == 1364
    assert scan["state_time_checks"] == 9548
    assert scan["failures"] == 0
    zero = res["particle_microscopic_bridges"]["rule184"]["zero_background"]
    assert zero["adjacent_cluster_replay"]["all_hashes_match"] is True
    assert zero["adjacent_cluster_replay"]["supports_match"] is True
    assert zero["adjacent_cluster_replay"]["ones_constant_all_t"] is True


def test_currents_and_linear_invariants():
    res = _results()
    raw = res["microscopic_invariants"]["raw_spin_linear_invariants"]
    for n in range(3, 13):
        rec184 = raw["rules"]["184"]["nullity_by_n"][str(n)]
        assert rec184 == {"2": 1, "3": 1, "5": 1, "7": 1, "Q": 1}
        rec170 = raw["rules"]["170"]["nullity_by_n"][str(n)]
        assert rec170 == {"2": 1, "3": 1, "5": 1, "7": 1, "Q": 1}
        rec110 = raw["rules"]["110"]["nullity_by_n"][str(n)]
        assert rec110 == {"2": 0, "3": 0, "5": 0, "7": 0, "Q": 0}
        rec54 = raw["rules"]["54"]["nullity_by_n"][str(n)]
        if n == 4:
            assert rec54 == {"2": 2, "3": 0, "5": 0, "7": 0, "Q": 0}
        else:
            assert rec54 == {"2": 0, "3": 0, "5": 0, "7": 0, "Q": 0}
        rec90 = raw["rules"]["90"]["nullity_by_n"][str(n)]
        expected90 = {"2": 2 if n % 3 == 0 else 0, "3": 0, "5": 0, "7": 0, "Q": 0}
        assert rec90 == expected90
    # Direct independent recomputation of two small entries.
    rec54_4 = core.raw_spin_linear_invariants(54, 4, primes=(2, 3, 5, 7), include_q=True)
    assert rec54_4["fields"]["2"]["nullity"] == 2
    assert rec54_4["fields"]["3"]["nullity"] == 0
    assert rec54_4["Q"]["nullity"] == 0
    rec110_5 = core.raw_spin_linear_invariants(110, 5, primes=(2, 3), include_q=True)
    assert rec110_5["fields"]["2"]["nullity"] == 0
    assert rec110_5["Q"]["nullity"] == 0
    naive = res["microscopic_invariants"]["naive_number_change_witnesses"]
    assert naive["54"]["initial_word"] == "1000"
    assert naive["54"]["next_word"] == "1101"
    assert naive["110"]["initial_word"] == "1000"
    assert naive["110"]["next_word"] == "1001"
    assert naive["184"]["found"] is False
    noninj = res["microscopic_invariants"]["non_injective_witnesses"]
    assert noninj["54"]["word_a"] == "100" and noninj["54"]["word_b"] == "010"
    assert noninj["54"]["same_image_word"] == "111"
    assert noninj["110"]["found"] is True and noninj["184"]["found"] is True


def test_local_additive_and_staggered_absence():
    res = _results()
    loc = res["microscopic_invariants"]["local_additive_charges_Q"]
    assert [x["nontrivial_dim"] for x in loc["184"]["by_k"]] == [1] * 8
    assert [x["nontrivial_dim"] for x in loc["54"]["by_k"]] == [0] * 8
    assert [x["nontrivial_dim"] for x in loc["110"]["by_k"]] == [0] * 8
    assert [x["nontrivial_dim"] for x in loc["170"]["by_k"]] == [1, 2, 4, 8, 16, 32]
    assert [x["nontrivial_dim"] for x in loc["90"]["by_k"]] == [0] * 6
    assert [x["nontrivial_dim"] for x in loc["102"]["by_k"]] == [0] * 6
    assert [x["nontrivial_dim"] for x in loc["0"]["by_k"]] == [0] * 6
    assert [x["nontrivial_dim"] for x in loc["255"]["by_k"]] == [0] * 6
    for rule in ("54", "110"):
        by_k = {x["support_k"]: x for x in loc[rule]["by_k"]}
        for k in (7, 8):
            cert = by_k[k]["modular_rank_crosscheck"]
            assert cert["exact_nonexistence_certificate"] is True
            assert cert["rank_mod"] == 1 << (k - 1)
    meta = loc["_meta"]
    assert meta["coboundary_crosscheck"]["checks"] == 35
    assert meta["coboundary_crosscheck"]["failures"] == 0
    assert meta["ring_crosscheck"]["checks"] == 12
    assert meta["ring_crosscheck"]["failures"] == 0
    stag = res["microscopic_invariants"]["staggered_local_additive_charges_Q"]
    for rule in ("184", "54", "110"):
        assert [x["nontrivial_dim"] for x in stag[rule]["by_k"]] == [0] * 6
    assert stag["_meta"]["ring_crosscheck"]["failures"] == 0
    op = res["microscopic_invariants"]["open_block_local_additive_charges_Q"]
    assert op["checks"] == 27 and op["failures"] == 0
    for rec in op["records"]:
        assert rec["constant_density_only"] is True
    # Direct small recomputations.
    assert core.local_additive_cycle_q(54, 4)["nontrivial_dim"] == 0
    assert core.local_additive_cycle_q(184, 4)["nontrivial_dim"] == 1
    assert core.staggered_local_additive_coboundary_q(54, 2)["nontrivial_dim"] == 0


def test_rule54_table_and_literature_obstruction():
    res = _results()
    l54 = res["collision_table_linear_algebra"]["rule54"]
    assert l54["testable_entries"] == 16
    assert l54["count_system"]["rank"] == 3
    assert l54["count_system"]["nullity"] == 1
    assert l54["count_system"]["basis_vectors"] == [[1, 0, 1, 0]]
    assert l54["count_velocity_system"]["nullity"] == 1
    assert l54["modular_nullspace"]["2"]["nullity"] == 2
    assert len(l54["mod2_lifting"]["torsion_only_vectors"]) == 1
    assert l54["committed_comparison"]["rank_matches"] is True
    assert l54["committed_comparison"]["committed_basis_failures"] == 0
    lit = res["rule54_literature_charge_audit"]
    q1 = lit["binary_single_species_restriction"]["Q1_counterexample_binary_ECA54"]
    assert q1 == {
        "n": 6,
        "initial_word": "110000",
        "next_word": "001001",
        "Q1_t0": 2,
        "Q1_t1": 0,
    }
    assert lit["non_reversibility_witness"]["n"] == 3
    assert lit["non_reversibility_witness"]["word_a"] == "100"
    assert lit["non_reversibility_witness"]["word_b"] == "010"
    # Independent exact recomputation of the Q1 counterexample and the n=3 collision.
    w = core.word_to_int("110000", 6)
    y = core.step_ring(w, 54, 6)
    assert core.int_to_word(y, 6) == "001001"
    def Q1(x: int, n: int) -> int:
        return sum(
            (1 if i % 2 == 0 else -1)
            * (1 if ((x >> i) & 1) == ((x >> ((i + 1) % n)) & 1) else 0)
            for i in range(n)
        )
    assert Q1(w, 6) == 2 and Q1(y, 6) == 0
    a = core.word_to_int("100", 3)
    b = core.word_to_int("010", 3)
    assert core.step_ring(a, 54, 3) == core.step_ring(b, 54, 3) == core.word_to_int("111", 3)
    mp = res["species_charge_maps"]["by_dataset"]["rule54"]["4"]["target_checks"]["count_basis_b1"]
    assert mp["missing_alignment_species"] == ["R54-N01"]
    assert mp["unconstrained_solvable"] is True


def test_rule110_table_and_obstruction():
    res = _results()
    l110 = res["collision_table_linear_algebra"]["rule110"]
    assert l110["testable_entries"] == 353
    assert l110["collision_entries"] == 544
    assert l110["control_entries"] == 19
    assert l110["excluded_unresolved_entries"] == 210
    assert l110["count_system"]["rank"] == 7
    assert l110["count_system"]["nullity"] == 3
    assert l110["count_velocity_system"]["nullity"] == 0
    assert l110["count_system"]["basis_vectors"] == [
        [1, 0, 0, 0, 1, 0, 0, 0, 0, 0],
        [0, 1, 1, 0, 0, 1, 0, 0, 0, 0],
        [1, 1, -1, 1, 0, 0, -1, -1, -1, -1],
    ]
    cc = l110["committed_comparison"]
    assert cc["rank_matches"] and cc["nullity_matches"]
    assert cc["velocity_rank_matches"] and cc["velocity_nullity_matches"]
    assert cc["committed_basis_checks"] == 1059
    assert cc["committed_basis_failures"] == 0
    br = res["particle_microscopic_bridges"]["rule110"]
    assert br["velocity_moment_violations"]["b1"]["velocity_moment_violations"] == 56
    assert br["velocity_moment_violations"]["b2"]["velocity_moment_violations"] == 56
    assert br["velocity_moment_violations"]["b3"]["velocity_moment_violations"] == 278
    assert br["velocity_moment_violations"]["b1"]["first_witness_tag"] == "R110-00001"
    un = br["unresolved_zero_extension_failures"]
    assert un["b1"]["failures_if_unresolved_outgoing_charge_zero"] == 168
    assert un["b2"]["failures_if_unresolved_outgoing_charge_zero"] == 42
    assert un["b3"]["failures_if_unresolved_outgoing_charge_zero"] == 210
    comp = br["composition_checks"]
    assert comp["experiments"] == 5
    assert comp["testable_with_count_basis"] == 4
    assert comp["conserved_on_testable"] == 4
    assert comp["untestable_unregistered"] == 1
    unmatched = [r for r in comp["records"] if not r["testable_with_count_basis"]]
    assert unmatched[0]["unmatched_tokens"] == ["EMERGENT(q=7,e=0,w=46)"]
    # species charge map: alignment-independent species image is zero for k<=6.
    maps = res["species_charge_maps"]["by_dataset"]["rule110"]
    for k in range(1, 7):
        rec = maps[str(k)]
        assert rec["alignment_independent_species_image_rank"] == 0
        for tn, tv in rec["target_checks"].items():
            assert tv["alignment_independent_solvable"] is False
    assert maps["4"]["target_checks"]["count_basis_b1"]["unconstrained_solvable"] is True
    assert maps["3"]["target_checks"]["count_basis_b1"]["unconstrained_solvable"] is False
    # number-change alignment dependence and one independent replay.
    ch = br["species_number_changes"]
    assert ch["R110-S01"]["constant_across_alignments"] is False
    assert set(ch["R110-S01"]["charges_by_alignment"]) == {0, 1, 3}
    assert ch["R110-S05"]["constant_across_alignments"] is False
    ds = analysis.parse_datasets()["rule110"]
    rep = analysis.replay_entry(analysis._find_entry(ds, "R110-00001"), ds["attrs"])
    assert rep["all_hashes_match"] is True
    assert rep["ones_t0"] == 558 and rep["ones_tT"] == 561


def test_naive_witnesses_and_replays():
    res = _results()
    reps = res["micro_replays"]
    assert reps["failures"] == 0
    r110 = {r["tag"]: r for r in reps["selected_replays"]["rule110"]}
    assert r110["R110-00001"]["ones_t0"] == 558
    assert r110["R110-00001"]["ones_tT"] == 561
    assert r110["R110-00113"]["ones_t0"] == 561
    assert r110["R110-00113"]["ones_tT"] == 560
    assert r110["R110-00137"]["ones_t0"] == 559
    assert r110["R110-00137"]["ones_tT"] == 565
    for recs in reps["selected_replays"].values():
        for r in recs:
            assert r["all_hashes_match"] is True, r["tag"]
            assert r["accounting_defect_cells_t0_match"] is True
            assert r["accounting_defect_cells_tT_match"] is True
    assert reps["rule184_adjacent_cluster_replay"]["all_hashes_match"] is True
    assert reps["rule184_adjacent_cluster_replay"]["ones_constant_all_t"] is True
    nt = res["naive_table_candidates"]
    assert nt["rule54"]["lab_velocity_sum"]["collision_violations"] == 8
    assert nt["rule54"]["net_mover_count"]["collision_violations"] == 8
    assert nt["rule184_alternating"]["particle_number"]["collision_violations"] == 2
    assert nt["rule184_alternating"]["particle_number"]["first_witness_tag"] in (
        "R184-00001",
        "R184-00002",
    )
    assert nt["rule110"]["particle_number"]["collision_violations"] == 334
    assert nt["rule110"]["lab_velocity_sum"]["collision_violations"] == 278


def test_sausedo_full_text_audit():
    res = _results()
    ss = res["sausedo_solorio_2010"]
    acc = ss["access"]
    assert acc["doi"] == "10.1142/S0129183110015579"
    assert acc["pages"] == 12
    assert acc["pdf_bytes"] == 551524
    assert acc["pdf_sha256_external"] == (
        "91da2a83cdd11a029aec779333cd23bb076b5b578904eefc03c33e24ebca41cd"
    )
    dec = ss["declared_data"]
    assert dec["table2_relation_count"] == 83
    assert len(dec["table2_relations"]) == 83
    assert dec["table3_values"]["Ebar"] == -7
    assert dec["table3_values"]["C1"] == 3
    assert dec["extra_values"] == {"E2": -5, "G2": -8}
    assert dec["eq3_alpha"] == 14
    ev = ss["exact_verification"]
    assert ev["table3_zero_residual_relations"] == 76
    assert ev["table3_satisfies_all_83_relations"] is False
    special = ev["special_eq3_records"]
    assert [x["lhs_minus_rhs"] for x in special] == [14, -14, -14]
    bad = ev["additional_inconsistent_non_special_relations"]
    assert [(x["relation"], x["lhs_minus_rhs"]) for x in bad] == [
        ("B ⊕H →Ebar", 4),
        ("Bbar8 ⊕C1 →A + 2 Ebar", 14),
        ("C1 ⊕G →3A + F", -14),
        ("C3 ⊕Ebar →2C1", -14),
    ]
    c76 = ev["consistent_76_subsystem"]
    assert c76["rank"] == 15 and c76["nullity"] == 1
    assert c76["basis_equals_table3"] is True
    assert c76["xiA_plus_xiB_automatic"] is True
    assert ev["all_80_non_special_system"]["nullity"] == 0
    assert ev["all_83_with_alpha_system"]["nullity"] == 0
    assert ev["consistent_79_with_alpha"]["nullity"] == 1
    vm = ev["velocity_moment_audit"]
    assert vm["equations_checked"] == 74
    assert vm["violations_for_table3"] == 69
    assert vm["count_plus_moment_nullity"] == 0
    assert ev["E2_G2_checks"] == {"B_plus_E_equals_E2": True, "B_plus_G_equals_G2": True}
    assert ev["fig4_example_C1_Bbar_2B_F"] is True
    comp = ss["comparison_with_round11_table_charges"]
    assert comp["round11_resolved_table"]["count_nullity"] == 3
    assert comp["sausedo_charge_space"]["consistent_count_nullity"] == 1
    assert comp["sausedo_charge_space"]["count_velocity_nullity"] == 0
    kin = comp["kinematic_correspondence"]
    assert len(kin["feasible_C_assignments"]) == 2
    comps = {tuple(c["c"]): c for c in kin["charge_comparisons"]}
    assert comps[(-1, 1, -2)]["matches_E_minus3"] is True
    assert comps[(-1, 1, -2)]["matches_Ebar_minus7"] is False
    assert comps[(-1, 1, -2)]["q4_values_are_submultiset_of_B_family"] is True
    assert kin["impossibility_simultaneous_A_C_B_Ebar"]["impossible"] is True
    # Independent re-derivation from the declared constants (no committed JSON).
    fresh = analysis.sausedo_solorio_audit()
    assert fresh["exact_verification"]["table3_zero_residual_relations"] == 76
    assert fresh["exact_verification"]["all_80_non_special_system"]["nullity"] == 0
    assert fresh["exact_verification"]["velocity_moment_audit"]["violations_for_table3"] == 69
