"""Tests for Round-12 lane A1 (closure-model: formalism and reference implementation)."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path

from experiments.round12_closure_model import collision, core, language, reconcile, synthetic

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round12_closure_model"
RESULTS_PATH = LANE / "data/results.json"
MANIFEST_PATH = LANE / "manifest.json"
CLAIMS_PATH = LANE / "claims.tsv"
TEST_PATH = ROOT / "tests/test_round12_closure_model.py"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@lru_cache(maxsize=None)
def _results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _manifest():
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _recon():
    return reconcile.reconcile_round11()


def test_rule_and_word_conventions():
    table = [
        core.rule_output(110, l, c, h)
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    ]
    assert table == [0, 1, 1, 1, 0, 1, 1, 0]
    assert core.reflected_rule(110) == 124
    assert not core.is_reflection_symmetric(110)
    assert core.reflected_rule(90) == 90
    assert core.is_reflection_symmetric(90)
    # shift convention moves patterns right for s>0
    assert core.shift_word("100", 1) == "010"
    assert core.int_to_word(core.shift_int(core.word_to_int("100"), 1, 3), 3) == "010"
    # exact step vs direct truth-table loop
    for rule in (110, 54, 184, 90):
        for n in (2, 3, 5):
            for x in range(1 << n):
                direct = 0
                for i in range(n):
                    bit = core.rule_output(
                        rule,
                        (x >> ((i - 1) % n)) & 1,
                        (x >> i) & 1,
                        (x >> ((i + 1) % n)) & 1,
                    )
                    if bit:
                        direct |= 1 << i
                assert core.step_ring(x, rule, n) == direct
    # spatial reflection is an involution and preserves minimal period
    for w in ("00010011011111", "01", "0100", "0"):
        assert core.reflect_word(core.reflect_word(w)) == w
        assert core.minimal_spatial_period(core.reflect_word(w)) == core.minimal_spatial_period(w)


def test_background_orbit_canonicalization():
    collisions, _ = reconcile.load_committed_json(reconcile.COLLISIONS_PATH)
    words = collisions["background_discovery"]["rule110"]["selected_cycle"]["words"]
    bg = core.canonicalize_background_orbit(110, words)
    assert (bg["p"], bg["L"], bg["pure_shift"], bg["shift_s"]) == (14, 7, True, 10)
    assert bg["canonical_words"] == words
    # Catalog pure-shift representation yields the same canonical orbit.
    bg_cat = core.canonicalize_background_from_pure_shift(110, "00010011011111", 10)
    assert bg_cat["canonical_sha256"] == bg["canonical_sha256"]
    # Rotating the raw word cycle/spatial frame leaves the orbit canonical invariant.
    rotated = [
        core.shift_word(words[(i + 1) % 7], 1) for i in range(7)
    ]
    bg_rot = core.canonicalize_background_orbit(110, rotated)
    assert bg_rot["canonical_sha256"] == bg["canonical_sha256"]
    # Exact rule evolution of background rows.
    rows = core.background_rows(bg, 14 * 3, 8)
    for t in range(8):
        assert core.step_ring(rows[t], 110, 42) == rows[t + 1]
    # Rule 54 background is a non-pure-shift temporal cycle; Rule 184 cases are pure.
    bg54 = core.canonicalize_background_orbit(
        54, collisions["background_discovery"]["rule54"]["selected_cycle"]["words"]
    )
    assert (bg54["p"], bg54["L"], bg54["pure_shift"]) == (4, 4, False)
    bg184 = core.canonicalize_background_orbit(
        184,
        collisions["background_discovery"]["rule184_alternating"]["selected_cycle"][
            "words"
        ],
    )
    assert (bg184["p"], bg184["L"], bg184["pure_shift"], bg184["shift_s"]) == (
        2,
        2,
        True,
        1,
    )


def test_canonicalization_idempotence_and_symmetry_invariance():
    res = _results()
    inv = res["canonicalization_invariance"]
    assert inv["failures"] == 0
    assert inv["checks"] >= 80
    assert inv["idempotence_failures"] == 0
    assert inv["rotation_failures"] == 0
    assert inv["anchor_failures"] == 0
    assert inv["background_failures"] == 0
    assert inv["background_phase_failures"] == 0
    # Periodic width equals max phase span; q=7 Rule-110 balanced width is larger.
    examples = inv["balanced_width_examples"]
    assert examples and all(
        ex["periodic_min_width"] <= ex["balanced_min_width"] for ex in examples
    )
    assert any(
        ex["periodic_min_width"] == 14 and ex["balanced_min_width"] == 15
        for ex in examples
    )

    # Live idempotence + temporal rotation + anchor/spatial translation on a real rep.
    recon = _recon()
    rep = recon["internal"]["species_by_canonical_id"][
        recon["public"]["collision_to_canonical"]["R110-S05"]
    ]
    again = core.recanonicalize_species(rep)
    assert again["id"] == rep["id"]
    assert core.species_sha256(again) == core.species_sha256(rep)
    q = rep["temporal_period_q"]
    shapes = [tuple(sh) for sh in rep["canonical_shape_cycle"]]
    steps = list(rep["canonical_anchor_steps"])
    rotated = core.canonicalize_species(
        rule=rep["rule"],
        background=rep["background_orbit"],
        q=q,
        d=rep["displacement_d"],
        shapes=shapes[1:] + shapes[:1],
        steps=steps[1:] + steps[:1],
    )
    assert rotated["id"] == rep["id"]
    anchors = [7]
    for r in range(q - 1):
        anchors.append(anchors[-1] + steps[r])
    raw_supports = [[anchors[r] + o for o in shapes[r]] for r in range(q)]
    norm_shapes, norm_steps = core.normalize_trajectory_cycle(
        raw_supports, rep["displacement_d"]
    )
    anchor_rep = core.canonicalize_species(
        rule=rep["rule"],
        background=rep["background_orbit"],
        q=q,
        d=rep["displacement_d"],
        shapes=norm_shapes,
        steps=norm_steps,
    )
    assert anchor_rep["id"] == rep["id"]


def test_reflection_symmetry_rules():
    res = _results()
    inv = res["canonicalization_invariance"]
    reflection = inv["reflection"]
    assert reflection["rule"] == 110
    assert reflection["reflected_rule"] == 124
    assert reflection["rule110_reflection_symmetric"] is False
    assert reflection["rule110_reflection_changes_id"] is True
    assert reflection["forced_reflection_on_nonsymmetric_rule_rejected"] is True
    assert inv["symmetric_rule90_reflection_quotiented_when_declared"] is True
    assert inv["undeclared_reflection_keeps_mirror_orientations_distinct"] is True
    assert inv["rule110_reflection_declaration_rejected"] is True
    assert inv["rule110_reflection_not_quotiented"] is True
    # Direct guard: declaring reflection on non-symmetric Rule 110 raises.
    bg110 = _recon()["internal"]["bg110"]
    try:
        core.canonicalize_species(
            rule=110,
            background=bg110,
            q=1,
            d=0,
            shapes=[[0, 1, 3]],
            steps=[0],
            allow_reflection=True,
        )
        raise AssertionError("expected ValueError for reflection on Rule 110")
    except ValueError:
        pass
    # Symmetric Rule 90 reflection identification works only when declared.
    bg90 = core.canonicalize_background_from_pure_shift(90, "0", 0)
    declared_a = core.canonicalize_species(
        90, bg90, 1, 0, [[0, 1, 3]], [0], allow_reflection=True
    )
    declared_b = core.canonicalize_species(
        90, bg90, 1, 0, [[0, 2, 3]], [0], allow_reflection=True
    )
    assert declared_a["id"] == declared_b["id"]
    undeclared_a = core.canonicalize_species(90, bg90, 1, 0, [[0, 1, 3]], [0])
    undeclared_b = core.canonicalize_species(90, bg90, 1, 0, [[0, 2, 3]], [0])
    assert undeclared_a["id"] != undeclared_b["id"]
    # Rule 54 mirror movers remain distinct in the canonical namespace.
    mapping = res["round11_reconciliation"]["collision_to_canonical"]
    assert mapping["R54-S01"] != mapping["R54-S03"]


def test_canonical_id_registry_and_mapping():
    res = _results()
    rec = res["round11_reconciliation"]
    registry = rec["registry"]
    assert registry["species_count"] == 23
    assert registry["prefix_length"] == 12
    assert registry["collisions_at_min_prefix"] == []
    assert registry["collisions_resolved"] is False
    ids = list(registry["id_by_sha256"].values())
    assert len(ids) == len(set(ids)) == 23
    pattern = re.compile(r"^R(54|110|184)-[0-9a-f]{12}$")
    assert all(pattern.match(cid) for cid in ids)
    table = rec["mapping_table"]
    assert len(table) == 23
    assert all(row["canonical_id"] == registry["id_by_sha256"][row["canonical_sha256"]] for row in table)
    assert all(all(row["checks"].values()) for row in table)
    assert rec["checks"]["catalog_mapping_injective"] is True
    assert rec["checks"]["collision_mapping_injective"] is True
    reg1 = res["canonicalization_invariance"]["id_registry_check"]
    assert reg1["forced_prefix1_resolved"] is True
    assert reg1["forced_prefix1_unique_ids"] == 23
    assert reg1["forced_prefix1_final_prefix_length"] > 1


def test_round11_reconciliation_mismatch_witnesses():
    res = _results()
    rec = res["round11_reconciliation"]
    wit = rec["mismatch_witnesses"]
    match = wit["catalog_S01_equals_collision_R110_S05"]
    assert match["equal"] is True
    assert match["catalog_canonical_id"] == match["collision_canonical_id"]
    assert match["catalog_canonical_id"] == "R110-d0db176d2662"
    assert rec["catalog_to_canonical"]["S01"] == rec["collision_to_canonical"]["R110-S05"]
    q4 = wit["q4_e_minus2_species_absent_from_catalog"]
    assert q4["collision_id"] == "R110-S01"
    assert (q4["temporal_period_q"], q4["displacement_d"], q4["minimal_window_width"]) == (
        4,
        -2,
        27,
    )
    assert q4["round11_catalog_id"] is None
    assert q4["absent_from_catalog"] is True
    q30 = wit["q30_e_minus8_species_absent_from_catalog"]
    assert q30["collision_id"] == "R110-S02"
    assert (q30["temporal_period_q"], q30["displacement_d"]) == (30, -8)
    assert q30["absent_from_catalog"] is True
    assert len(wit["catalog_only_canonical_ids"]) == 6
    row_q4 = [r for r in rec["mapping_table"] if r["canonical_id"] == q4["canonical_id"]][0]
    assert row_q4["round11_catalog_ids"] == []
    assert "R110-S01" in row_q4["round11_collision_ids"]
    # Committed source hashes recorded in results match the repository files.
    for rel, meta in rec["source_files"].items():
        assert meta["sha256"] == _sha256_file(ROOT / rel)
        assert meta["bytes"] == (ROOT / rel).stat().st_size
    assert rec["checks"]["failures"] == 0


def test_phi_determinism_and_inflation_real_data():
    res = _results()
    real = res["round11_real_data"]
    checks = real["checks"]
    assert checks["failures"] == 0
    assert checks["table_entries"] == 544
    assert checks["table_unique_keys"] == 544
    assert checks["table_duplicate_tags"] == 0
    assert checks["phi_repeat_deterministic"] is True
    assert checks["species_inflation_S_subset_PhiS"] is True
    assert checks["removed_species_count"] == 0
    assert checks["new_species_equal_expected_emergent"] is True
    assert checks["outcome_counts_match_committed"] is True
    assert checks["provenance_dag_acyclic"] is True
    assert real["phi_determinism"]["repeat_equal"] is True
    assert real["phi_determinism"]["state_hash"] == real["phi_determinism"]["repeat_state_hash"]
    assert real["input_state"]["species_count"] == 7
    assert real["phi_state"]["species_count"] == 10
    assert len(real["phi_state"]["new_species_ids"]) == 3
    assert real["phi_state"]["outcome_counts"] == {
        "annihilation": 96,
        "emergent_resolved": 238,
        "unresolved": 210,
    }
    assert real["provenance_summary"]["dag_acyclic"] is True
    assert real["provenance_summary"]["discovery_edges_count"] == 238


def test_conservation_basis_matches_committed_round11():
    res = _results()
    cv = res["round11_real_data"]["conservation_validation"]
    assert cv["our_equations"] == 334
    assert (cv["our_rank"], cv["our_nullity"]) == (7, 3)
    assert (cv["committed_rank"], cv["committed_nullity"]) == (7, 3)
    assert cv["rank_values_equal"] is True
    assert cv["basis_space_equal_to_committed"] is True
    assert cv["committed_vectors_satisfy_all_our_resolved_rows"]["failures"] == 0
    assert cv["committed_vectors_satisfy_all_our_resolved_rows"]["checks"] == 1002
    assert cv["excluded_counts"] == {
        "unresolved": 210,
        "foreign": 0,
        "uncatalogued": 0,
    }
    # Small live rational nullspace check.
    ns = language._rational_nullspace(
        [[1, 1, 0], [0, 2, 2]], 3
    )
    assert ns["rank"] == 2 and ns["nullity"] == 1
    assert ns["verification"]["failures"] == 0
    assert ns["basis_vectors"] == [["1/1", "-1/1", "1/1"]]


def test_direct_collision_replays_match_committed():
    res = _results()
    real = res["round11_real_data"]
    replays = real["direct_replays"]
    assert real["checks"]["direct_replay_failures"] == 0
    assert len(replays) == 4
    tags = {r["tag"] for r in replays}
    assert tags == {"R110-00001", "R110-00113", "R110-00137", "R110-00179"}
    for r in replays:
        assert r["kind_match"] is True
        assert r["outgoing_match"] is True
        assert r["emergent_match"] is True
        assert r["collision_onset_t_committed"] == r["collision_onset_t_direct"]
        assert r["initial_anchors_committed"] == r["initial_anchors_direct"]

    # Live direct evaluator on the tiny Rule-184 alternating pair: exact annihilation.
    recon = _recon()
    species = recon["internal"]["species_by_canonical_id"]
    aligns = recon["internal"]["alignments_by_canonical_id"]
    c2r = recon["public"]["collision_to_canonical"]
    s_right = c2r["R184-S02"]
    s_left = c2r["R184-S01"]
    state = language.LanguageState(
        rule=184,
        backgrounds=[recon["internal"]["bg184_alt"]],
        species={s_right: species[s_right], s_left: species[s_left]},
        alignments={s_right: aligns[s_right], s_left: aligns[s_left]},
        reaction_table={},
        conservation_basis={},
        caps={},
        provenance={},
    )
    caps = {
        "ring_periods": 20,
        "initial_margin": 14,
        "verification_margin": 14,
        "backward_verify_steps": 6,
        "residual_window": 40,
        "residual_q_max": 8,
        "residual_min_checks": 10,
        "residual_span_max": 20,
        "horizon": 40,
        "q_max": 8,
        "width_max": 20,
        "separation_scales": [0],
        "arity3_probes": [],
        "pair_domain": "approaching_only",
        "max_keys": 100,
    }
    key = language.make_pair_key(
        s_right,
        s_left,
        aligns[s_right][0]["phase"],
        aligns[s_right][0]["anchor_residue"],
        aligns[s_left][0]["phase"],
        aligns[s_left][0]["anchor_residue"],
        0,
        40,
    )
    outcome = collision.evaluate_collision_direct(state, key, caps)
    assert outcome["outcome_kind"] == "annihilation"
    assert outcome["outgoing_known"] == []
    assert outcome["residual"]["cells_at_T"] == 0


def test_closure_modalities_synthetic_and_vacuous_controls():
    res = _results()
    cases = res["synthetic_closure_cases"]
    assert cases["failures"] == 0
    assert cases["passed"] is True
    c = cases["cases"]
    assert c["vacuous_empty_species"]["status"]["primary"] == "vacuous"
    assert c["strong_closure"]["passed"] is True
    assert c["strong_closure"]["status"]["primary"] == "strong_closure"
    assert c["weak_closure_unresolved"]["passed"] is True
    assert c["weak_closure_unresolved"]["status"]["primary"] == "weak_closure"
    assert c["weak_closure_unresolved"]["status"]["unresolved_count"] > 0
    assert c["hierarchy"]["passed"] is True
    assert c["hierarchy"]["status"]["primary"] == "hierarchy"
    assert c["hierarchy"]["status"]["hierarchy_evidence"]["bounded_evidence_only"] is True
    assert c["non_closure_width_escape"]["passed"] is True
    assert c["non_closure_width_escape"]["status"]["primary"] == "non_closure"
    assert len(c["non_closure_width_escape"]["status"]["escape_witnesses"]) == 1
    assert c["foreign_witness"]["passed"] is True
    assert c["dedup"]["passed"] is True
    assert c["minimize"]["passed"] is True
    vac = c["vacuous_real_controls"]
    assert all(v["vacuous"] is True and v["species_count"] == 0 for v in vac.values())
    assert c["rule184_zero_positive_control"]["non_vacuous"] is True
    assert "R184-9df527b92e6d" in c["rule184_zero_positive_control"]["species_ids"]

    # Live tiny Rule-184 alternating case reaches strong_closure via direct evaluator.
    recon = _recon()
    species = recon["internal"]["species_by_canonical_id"]
    aligns = recon["internal"]["alignments_by_canonical_id"]
    c2r = recon["public"]["collision_to_canonical"]
    s_right = c2r["R184-S02"]
    s_left = c2r["R184-S01"]
    caps = {
        "ring_periods": 20,
        "initial_margin": 14,
        "verification_margin": 14,
        "backward_verify_steps": 6,
        "residual_window": 40,
        "residual_q_max": 8,
        "residual_min_checks": 10,
        "residual_span_max": 20,
        "horizon": 40,
        "q_max": 8,
        "width_max": 20,
        "separation_scales": [0],
        "arity3_probes": [],
        "pair_domain": "approaching_only",
        "max_keys": 100,
    }
    state = language.LanguageState(
        rule=184,
        backgrounds=[recon["internal"]["bg184_alt"]],
        species={s_right: species[s_right], s_left: species[s_left]},
        alignments={s_right: aligns[s_right], s_left: aligns[s_left]},
        reaction_table={},
        conservation_basis={},
        caps=dict(caps),
        provenance={
            "species_origins": {
                s_right: {"kind": "round11_committed"},
                s_left: {"kind": "round11_committed"},
            },
            "discovery_edges": [],
            "minimization_removed": {},
        },
    )
    out = language.iterate_closure(
        state, collision.evaluate_collision_direct, caps=caps, max_rounds=4
    )
    assert out["termination"] == "round_fixed_point"
    assert out["status"]["strong_closure"] is True
    assert out["status"]["primary"] == "strong_closure"
    assert out["rounds_run"] == 2


def test_axiom_census_and_manifest_integrity():
    res = _results()
    axioms = res["axiom_census"]
    assert len(axioms) == 14
    assert [a["id"] for a in axioms] == [f"A{i}" for i in range(1, 15)]
    assert "no closure theorem claim" in res["formalism"]["label"]
    cs = res["checks_summary"]
    assert cs["total_failures"] == 0
    assert cs["all_checks_passed"] is True
    assert cs["mapping_table_rows"] == 23
    assert cs["registry_species_count"] == 23
    assert cs["direct_replays_passed"] == cs["direct_replays_total"] == 4

    manifest = _manifest()
    assert manifest["lane"] == "round12-closure-model"
    assert manifest["command"] == "python3 -m experiments.round12_closure_model.run_all"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256_file(RESULTS_PATH)
    src_hashes = manifest["source_sha256"]
    assert len(src_hashes) == 10
    for rel, want in src_hashes.items():
        path = ROOT / rel
        assert path.exists(), rel
        assert _sha256_file(path) == want, rel
    assert "tests/test_round12_closure_model.py" in src_hashes

    with CLAIMS_PATH.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == [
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
        rows = list(reader)
    assert len(rows) == 10
    assert len({r["id"] for r in rows}) == 10
    assert all(r["owner"] == "round12-closure-model" for r in rows)
    assert all(r["round"] == "12" for r in rows)
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    assert all(r["status"] in allowed for r in rows)
    assert all(r["id"].isdigit() for r in rows)
