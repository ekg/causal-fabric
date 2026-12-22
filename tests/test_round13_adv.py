"""Tests for Round-13 lane C1 (`closure-adv`): adversarial replication."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round13_adv import core
from experiments.round13_adv import discovery
from experiments.round13_adv import reclass
from experiments.round13_adv import run_all
from experiments.round13_adv import witness

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round13_adv"


def _results() -> dict:
    return json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))


def _manifest() -> dict:
    return json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))


def test_manifest_results_and_source_hashes():
    manifest = _manifest()
    assert manifest["lane"] == "round13_adv"
    assert manifest["owner"] == "round13-closure-adv"
    assert manifest["round"] == 13
    assert manifest["command"] == "python3 -m experiments.round13_adv.run_all"
    assert manifest["results_file"] == "data/results.json"
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert manifest["parameters"] == _results()["caps"]
    for rel, want in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == want, rel


def test_results_schema_checks_and_verdicts():
    res = _results()
    assert res["lane"] == "round13_adv"
    assert res["owner"] == "round13-closure-adv"
    assert res["round"] == 13
    assert "exact integer/Boolean/rational" in res["evidence_type"]
    summary = res["checks_summary"]
    assert summary["failed"] == 0, summary["failed_keys"]
    assert summary["total"] > 100
    for name, section in res["section_checks"].items():
        assert section["failed"] == 0, (name, section["failed_keys"])
        assert section["total"] > 0
    assert set(res["verdicts"]) == {
        "1_reference_free_formalism_and_ring1120_witness",
        "2_reclassification_210_unresolved",
        "3_multivacuum_discovery_cost_bias",
        "4_closure_chemistry_hierarchy_charge_identifiability",
        "5_domain_simulator_cybernetics",
    }
    kinds = {d["kind"] for d in res["discrepancies"]}
    assert "tie_break_dependent_quantity" in kinds
    assert "hash_serialization_variants" in kinds
    assert "cap_relative_classification" in kinds
    assert any(d.get("severity") == "open_risk" for d in res["discrepancies"])
    # target provenance
    assert len(res["target_sources"]) == 10
    for lane, rec in res["target_sources"].items():
        assert rec["exists"] is True
        assert rec["sha256"] and len(rec["sha256"]) == 64


def test_claims_tsv_schema():
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert lines[0].split("\t") == core.CLAIMS_HEADER
    assert len(lines) == 15
    allowed = {
        "proved",
        "independently reproduced",
        "numerically supported",
        "conjectural",
        "refuted",
    }
    seen = set()
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line
        assert cols[0] and cols[0] not in seen
        seen.add(cols[0])
        assert cols[2] in allowed, cols[2]
        assert cols[7] == "round13-closure-adv"
        assert cols[8] == "13"
        assert cols[1] and cols[3] and cols[4]


def test_ast_independence_of_target_lanes():
    audit = core.ast_independence_audit()
    assert audit["clean"] is True
    assert audit["forbidden_imports"] == []
    assert "experiments/round13_adv/core.py" in audit["scanned_files"]


def test_core_primitives_against_slow_reference():
    def slow(x, rule, n):
        out = 0
        for i in range(n):
            l = (x >> ((i - 1) % n)) & 1
            c = (x >> i) & 1
            h = (x >> ((i + 1) % n)) & 1
            if core.rule_bit(rule, l, c, h):
                out |= 1 << i
        return out

    for n in (1, 2, 5, 8, 14):
        for x in (0, 1, (1 << n) - 1, (1 << (n - 1)) | 1):
            for rule in (0, 22, 54, 90, 110, 184, 255):
                assert core.step_ring(x, rule, n) == slow(x, rule, n)


def test_witness_independent_spot_recomputation():
    n = 1120
    x0 = witness.build_witness_initial_row()
    assert core.sha256_text(core.int_to_word(x0, n)) == (
        "08ac3fb98e9fdc97bb43fd29222ae5dc08cfbb3a8ce25f4b07eb97e0635e7bbe"
    )
    rows = witness.simulate_rows(x0, 110, n, 420)
    bg = [witness.phase_row(witness.ETHER_WORD, 14, 10, t, 0, n) for t in range(421)]
    counts = {t: bin(rows[t] ^ bg[t]).count("1") for t in (0, 84, 168, 252, 336, 420)}
    assert counts == {0: 11, 84: 67, 168: 123, 252: 179, 336: 235, 420: 291}
    seg = witness.window_segmentation(witness.ETHER_WORD, 14, 10, rows[0], n, 0, radius=7)
    assert len(seg["cores"]) == 2
    assert sorted(c["phase"] for c in seg["cores"]) == [0, 8]
    assert sorted(i["charge_mod_p"] for i in seg["interfaces"]) == [6, 8]
    assert len(seg["interfaces"]) == 2


def test_reclassification_spot_recomputation():
    data, sha = core.load_json_rel(reclass.ROUND11_REL)
    assert sha == "4cd1bf1530e7d86575ef5f0234bcbd16c8203a7379ada38b2e6d38f5b3b34ccf"
    entries = [e for e in data["rule110"]["collision_table"]["entries"] if e["outcome_kind"] == "unresolved"]
    assert len(entries) == 210
    species = {s["species_id"]: s for s in data["species_discovery"]["rule110"]["species"]}
    e = next(x for x in entries if x["tag"] == "R110-00137")
    x0, D0, base, B_rows, n = reclass.reconstruct_entry(e, species)
    rows = witness.simulate_rows(x0, 110, n, e["horizon"])
    assert core.sha256_text(core.int_to_word(x0, n)) == e["hashes"]["initial_row_sha256"]
    assert core.sha256_text(core.int_to_word(rows[-1], n)) == e["hashes"]["final_row_sha256"]
    assert core.hash_rows(rows, n, reclass.round11_header_of(e, n, e["horizon"], e["tag"])) == e["hashes"]["spacetime_sha256"]
    res = reclass.classify_entry(
        e, species,
        precomputed={"x0": x0, "rows": rows, "B_rows": B_rows, "n": n, "diag": {}},
    )
    assert res["cause"] == "multi_domain_chain_bounded"
    assert res["W_min"] == 4
    assert res["nonzero_core_count"] == 2


def test_discovery_orbit_census_spot():
    assert len(discovery.enumerate_ring_orbits(0, 14)) == 1
    assert len(discovery.enumerate_ring_orbits(110, 14)) == 20
    assert len(discovery.enumerate_ring_orbits(184, 14)) == 353
    counts = {r: len(discovery.enumerate_ring_orbits(r, 14)) for r in (54, 30, 45, 22, 90)}
    assert counts == {54: 35, 30: 23, 45: 41, 22: 19, 90: 86}


def test_reported_key_verdict_fields():
    res = _results()
    reclass_res = res["sections"]["round11_reclassification"]
    assert reclass_res["hash_authentication"]["hash_matches"] == {
        "defect_spacetime_sha256": 210,
        "final_row_sha256": 210,
        "initial_row_sha256": 210,
        "spacetime_sha256": 210,
    }
    assert reclass_res["declared_summary"]["cause_counts"] == {
        "bare_shifted_phase_domain": 0,
        "complex_beyond_wall_cap": 77,
        "multi_domain_chain_bounded": 42,
        "no_shifted_domain_core": 1,
        "single_shifted_domain_particle_pair": 90,
    }
    sim_res = res["sections"]["domain_simulator_certificates"]
    assert sim_res["collision"]["simulator_onset_t"] == 905
    assert sim_res["collision"]["direct_row_905_phase0_interval"] == [932, 946]
    assert sim_res["sustained"]["recurrence_failures"] == 0
    cyber_res = res["sections"]["cybernetics_and_chemistry_constructions"]
    assert cyber_res["transducer"]["regulation_policy_counts"] == {
        "word": 32, "parity": 2, "left_bit": 2, "right_bit": 2,
    }
    assert cyber_res["reaction_network"]["self_sustaining_core_size"] == 21
    assert cyber_res["rule90"] == {"duplicating_rules": 16, "lucas_mismatches": 0}
    closure_res = res["sections"]["topological_and_microscopic_charges"]
    assert closure_res["gf2_nullities"]["184"] == [1] * 10
    assert closure_res["gf2_nullities"]["110"] == [0] * 10


def test_run_all_source_file_list_matches_manifest():
    manifest = _manifest()
    assert set(manifest["source_sha256"]) == set(run_all.SOURCE_FILES)
    assert (LANE / "data/results.json").exists()
    assert (LANE / "notes.md").exists()
    assert (LANE / "claims.tsv").exists()
