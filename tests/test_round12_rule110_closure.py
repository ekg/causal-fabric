"""Tests for Round-12 lane A2 (rule110-closure: bounded iterated Phi)."""

from __future__ import annotations

import csv
import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round12_rule110_closure import closure, collisions, conservation, core, discovery

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round12_rule110_closure"
RESULTS_PATH = LANE / "data/results.json"
MANIFEST_PATH = LANE / "manifest.json"
CLAIMS_PATH = LANE / "claims.tsv"
TEST_PATH = ROOT / "tests/test_round12_rule110_closure.py"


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
def _ether():
    return discovery.discover_ether(110, 14)


@lru_cache(maxsize=None)
def _seed_discovery():
    return discovery.discover_initial_species_rule_only(110, _ether()["background"])


@lru_cache(maxsize=None)
def _refresh():
    return discovery.refresh_and_reconcile_rule110(110, _ether()["background"])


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
    assert core.reflected_rule(30) == 86
    # shift convention: pattern moves right for s>0
    assert core.shift_word("1000", 1) == "0100"
    assert core.int_to_word(core.shift_int(core.word_to_int("1000"), 1, 4), 4) == "0100"
    for rule in (110, 54, 184, 90, 30):
        for n in (3, 4, 5):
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
    assert core.minimal_spatial_period("00010011011111") == 14
    assert core.signed_shift(10, 14) == -4


def test_ether_discovery_rule110():
    eth = _ether()
    sel = eth["selected"]
    assert (sel["p"], sel["L"], sel["shift_s_raw"], sel["shift_s_signed"]) == (
        14,
        7,
        10,
        -4,
    )
    assert sel["word"] == "00010011011111"
    assert eth["enumeration"]["distinct_pure_shift_orbits"] == 5
    assert len(eth["pure_shift_census"]) == 5
    # Exact background orbit evolution at every phase.
    bg = eth["background"]
    rows = core.background_rows(bg, 14 * 3, 8)
    for t in range(8):
        assert core.step_ring(rows[t], 110, 42) == rows[t + 1]
    # Matches committed results.
    res_bg = _results()["ether_background"]
    assert bg["canonical_sha256"] == res_bg["canonical_sha256"]
    assert sel["canonical_words"] == res_bg["canonical_words"]


def test_seed_discovery_and_round11_mapping():
    init = _seed_discovery()
    res = _results()
    assert init["initial_species_count"] == 8
    assert init["small_scan"]["species_count"] == 6
    assert init["small_scan"]["seeds_tested"] == 1680
    assert init["wide_scan"]["seeds_tested"] == 3932
    assert sorted(init["initial_species_ids"]) == sorted(
        res["seed_discovery"]["initial_species_ids"]
    )
    # Round-11 witness replay and canonical-ID reconciliation.
    rec = _refresh()
    checks = rec["checks"]
    assert checks["failures"] == 0
    assert checks["witness_replays"] == 8
    assert checks["witness_replay_id_matches"] == 8
    assert checks["witness_rigidity_failures"] == 0
    assert checks["alignment_mismatches"] == 0
    assert checks["cross_lane_a1_checks"] == 23
    assert checks["cross_lane_a1_mismatches"] == 0
    assert checks["catalog_S01_equals_collision_R110_S05"] is True
    assert checks["q4_e_minus2_absent_from_catalog"] is True
    assert checks["q30_e_minus8_absent_from_catalog"] is True
    # Rule-only discovered IDs equal the committed Round-11 mapped IDs.
    c2c_ids = set(rec["coll_to_canonical"].values())
    for sid in init["initial_species_ids"]:
        assert sid in c2c_ids


def test_canonicalization_invariance_and_reflection():
    bg = _ether()["background"]
    init = _seed_discovery()
    sample_sid = sorted(init["initial_species"])[0]
    rep = init["initial_species"][sample_sid]
    # Idempotence.
    again = core.recanonicalize_species(rep)
    assert again["id"] == rep["id"]
    assert again["sha256"] == rep["sha256"]
    # Spatial translation invariance.
    shifted = [[int(o) + 5 for o in sh] for sh in rep["canonical_shape_cycle"]]
    rep_shift = core.canonicalize_species(
        rule=110,
        background=bg,
        q=rep["temporal_period_q"],
        d=rep["displacement_d"],
        shapes=shifted,
        steps=rep["canonical_anchor_steps"],
    )
    assert rep_shift["id"] == rep["id"]
    # Temporal phase rotation invariance.
    q = int(rep["temporal_period_q"])
    r = 1 % q
    rep_rot = core.canonicalize_species(
        rule=110,
        background=bg,
        q=q,
        d=rep["displacement_d"],
        shapes=rep["canonical_shape_cycle"][r:] + rep["canonical_shape_cycle"][:r],
        steps=rep["canonical_anchor_steps"][r:] + rep["canonical_anchor_steps"][:r],
    )
    assert rep_rot["id"] == rep["id"]
    # Background orbit rotation invariance.
    words = list(bg["canonical_words"])
    rotated = [core.shift_word(words[(i + 1) % len(words)], 1) for i in range(len(words))]
    assert (
        core.canonicalize_background_orbit(110, rotated)["canonical_sha256"]
        == bg["canonical_sha256"]
    )
    # Reflection is not a Rule-110 symmetry and is rejected.
    rejected = False
    try:
        core.canonicalize_species(
            rule=110,
            background=bg,
            q=q,
            d=rep["displacement_d"],
            shapes=rep["canonical_shape_cycle"],
            steps=rep["canonical_anchor_steps"],
            allow_reflection=True,
        )
    except ValueError:
        rejected = True
    assert rejected


def test_round11_table_reproduction_subset():
    bg = _ether()["background"]
    init = _seed_discovery()
    rec = _refresh()
    coll, _meta = discovery.load_committed_json(discovery.COLLISIONS_PATH)
    table_round11_ids = list(
        coll["species_discovery"]["rule110"]["table_species_ids"]
    )
    table_canonical = {
        rec["coll_to_canonical"][rid] for rid in table_round11_ids
    }
    species = {
        sid: rep
        for sid, rep in init["initial_species"].items()
        if sid in table_canonical
    }
    align = {
        sid: collisions.find_alignments(110, bg, rep)
        for sid, rep in species.items()
    }
    caps = {
        "pair_domain": "approaching_only",
        "separation_scales": [0, 1],
        "horizon": 220,
        "ring_periods": 70,
        "initial_margin": 14,
        "verification_margin": 14,
        "backward_verify_steps": 6,
        "residual_window": 90,
        "residual_q_max": 30,
        "residual_min_checks": 15,
        "residual_span_max": 80,
        "q_max": 32,
        "width_max": 40,
        "max_keys": 1000,
    }
    state = closure.LanguageState(
        rule=110,
        backgrounds=[core.canonical_background_dict(bg)],
        species=species,
        alignments=align,
        caps=caps,
    )
    entries = coll["rule110"]["collision_table"]["entries"]
    assert len(entries) == 544
    c2c = rec["coll_to_canonical"]
    rev = {v: k for k, v in c2c.items()}
    keymap = {}
    for e in entries:
        al = e["alignment_pair"]
        pair = e["species_pair"]
        k = closure.make_pair_key(
            c2c[pair[0]],
            c2c[pair[1]],
            al["left"]["phase"],
            al["left"]["anchor_residue"],
            al["right"]["phase"],
            al["right"]["anchor_residue"],
            int(e["separation_scale"]),
            int(e["horizon"]),
        )
        keymap[closure.reaction_key_str(k)] = e
    # Evaluate a deterministic subset (first 25 keys in sorted order) to keep
    # pytest fast; the full 544-key reproduction is recorded in results.json.
    checked = 0
    for ks in sorted(keymap)[:25]:
        pair = keymap[ks]["species_pair"]
        al = keymap[ks]["alignment_pair"]
        our_key = closure.make_pair_key(
            c2c[pair[0]],
            c2c[pair[1]],
            al["left"]["phase"],
            al["left"]["anchor_residue"],
            al["right"]["phase"],
            al["right"]["anchor_residue"],
            int(keymap[ks]["separation_scale"]),
            int(keymap[ks]["horizon"]),
        )
        r = collisions.evaluate_pair_collision(state, our_key, caps)
        e = keymap[ks]
        assert r["outcome_kind"] == e["outcome_kind"]
        out_known = sorted(rev.get(x, x) for x in r["outgoing_known"])
        comm_known = sorted(
            c2c[x] for x in e.get("outgoing_known_species_multiset", [])
        )
        assert out_known == comm_known
        if e["outcome_kind"] == "emergent_resolved":
            assert r["emergent"] is not None
            assert r["emergent"]["id"] == c2c[e["outgoing_emergent"]["species_id"]]
        checked += 1
    assert checked == 25
    assert _results()["round11_exact_reproduction"]["exact_matches"] == 544


def test_conservation_nullspace_exact_small():
    table = {
        "k1": {
            "outcome_kind": "annihilation",
            "incoming": ["A", "B"],
            "outgoing_species": [],
        },
        "k2": {
            "outcome_kind": "emergent_resolved",
            "incoming": ["A", "A"],
            "outgoing_species": ["C"],
        },
        "k3": {
            "outcome_kind": "unresolved",
            "incoming": ["B", "C"],
            "outgoing_species": ["A"],
        },
    }
    basis = conservation.compute_conservation_basis(table, ["A", "B", "C"])
    # Equations: A+B=0, 2A-C=0 -> rank 2, nullity 1; unresolved row excluded.
    assert basis["equations"] == 2
    assert basis["rank"] == 2
    assert basis["nullity"] == 1
    assert basis["verification"]["failures"] == 0
    assert basis["excluded"]["unresolved"] == 1
    cmp = _results()["conservation_comparison_round11"]
    assert cmp["comparable"] is True
    assert cmp["our_rank"] == 7 and cmp["our_nullity"] == 3
    assert cmp["committed_rank"] == 7 and cmp["committed_nullity"] == 3
    assert cmp["basis_space_equal_to_committed"] is True


def test_closure_results_consistency():
    res = _results()
    cs = res["checks_summary"]
    assert cs["total_failures"] == 0
    assert cs["all_checks_passed"] is True
    caps = res["caps"]
    for name in ("primary_closure_run", "secondary_round11_table_closure_run"):
        run = res[name]
        status = run["status"]
        assert status["primary"] == "non_closure"
        assert status["strong_closure"] is False
        assert status["weak_closure"] is False
        assert status["domain_cap_escape"] is True
        witness = status["domain_escape_witness"]
        assert witness["type"] == "declared_collision_domain_exceeds_max_keys"
        assert witness["domain_size"] > witness["max_keys"] == caps["max_keys"]
        assert witness["round"] == run["rounds_run"] + 1
        assert run["termination"] == "domain_cap_escape"
        prev_species = None
        total_keys = 0
        for h in run["history"]:
            counts = h["outcome_counts_by_kind"]
            assert sum(counts.values()) == h["total_keys"]
            total_keys += h["total_keys"]
            assert h["species_after"] == h["species_before"] + len(
                h["new_species"]
            ) - len(h["removed_species"])
            if prev_species is not None:
                assert h["species_before"] == prev_species
            prev_species = h["species_after"]
            assert h["arity3_probes_declared"] == caps["arity3_probes_max"]
            assert len(h["arity3_probe_outcomes"]) == h["arity3_probes_declared"]
            assert h["unresolved_fraction"].split("/")[1] != "0" or h["total_keys"] == 0
            assert len(h["state_hash"]) == 64
            assert len(h["reaction_table_sha256"]) == 64
            for esc in h["escape_witnesses"]:
                assert esc["type"] == "persistent_product_exceeds_declared_caps"
                assert esc["width"] > caps["width_max"] or esc["q"] > caps["q_max"]
        assert total_keys == run["history"][-1]["cumulative_cost"][
            "collision_keys_evaluated"
        ]
        # status summarises the final (last completed) round's reaction table.
        assert status["escape_witnesses_count"] == len(
            run["history"][-1]["escape_witnesses"]
        )
        us = status["unresolved_summary"]
        assert us["count"] == status["unresolved_count"]
        assert us["span_over_residual_span_max_cap"] <= us["count"]
        assert us["growing_residual_count"] <= us["count"]
        assert len(us["witness_sample"]) <= 20
        assert len(us["growing_residual_witness_sample"]) <= 10
    primary = res["primary_closure_run"]
    assert [h["species_after"] for h in primary["history"]] == [15, 30]
    assert [h["species_before"] for h in primary["history"]] == [8, 15]
    assert primary["status"]["hierarchy"] is True
    assert primary["status"]["hierarchy_evidence"]["bounded_evidence_only"] is True
    assert primary["history"][0]["outcome_counts_by_kind"]["unresolved"] == 1346
    assert primary["history"][1]["outcome_counts_by_kind"]["unresolved"] == 11653
    assert primary["history"][1]["outcome_counts_by_kind"]["foreign"] == 437
    secondary = res["secondary_round11_table_closure_run"]
    assert [h["species_after"] for h in secondary["history"]] == [10, 21]
    assert secondary["history"][0]["conservation"]["rank"] == 7
    assert secondary["history"][0]["conservation"]["nullity"] == 3
    assert secondary["status"]["hierarchy"] is False
    assert any(
        sp["id"] == "R110-3b48b3036369"
        for h in secondary["history"]
        for sp in h["new_species"]
    )


def test_negative_controls_and_positive_control():
    controls = discovery.negative_control_scans()
    assert controls["vacuous_all"] is True
    assert controls["positive_control_non_vacuous"] is True
    for rule in ("0", "255", "30", "90"):
        assert controls["rules"][rule]["species_count"] == 0
        assert controls["rules"][rule]["vacuous_within_caps"] is True
    pos = controls["rule184_zero_background_positive_control"]
    assert pos["species_count"] >= 1
    assert "R184-9df527b92e6d" in pos["species_ids"]
    res_controls = _results()["negative_controls"]
    assert res_controls["vacuous_all"] is True
    assert res_controls["positive_control_non_vacuous"] is True


def test_manifest_and_claims_integrity():
    manifest = _manifest()
    res = _results()
    assert manifest["lane"] == "round12-rule110-closure"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round12_rule110_closure.run_all"
    assert manifest["results_sha256"] == _sha256_file(RESULTS_PATH)
    assert res["checks_summary"]["total_failures"] == 0
    source_hashes = manifest["source_sha256"]
    assert "tests/test_round12_rule110_closure.py" in source_hashes
    assert "experiments/round12_rule110_closure/core.py" in source_hashes
    assert "experiments/round12_rule110_closure/notes.md" in source_hashes
    assert "experiments/round12_rule110_closure/claims.tsv" in source_hashes
    for rel, sha in source_hashes.items():
        assert _sha256_file(ROOT / rel) == sha, rel
    with CLAIMS_PATH.open(encoding="utf-8") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    header = rows[0]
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
    assert len(rows) > 1
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    for row in rows[1:]:
        assert len(row) == 9, row
        assert row[0].isdigit()
        assert row[2] in allowed
        assert row[7] == "round12-rule110-closure"
        assert row[8] == "12"
        assert row[1].strip() and row[3].strip()
