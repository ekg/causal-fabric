"""Tests for Round-12 lane `bench` (exact deterministic closure benchmark)."""

from __future__ import annotations

import hashlib
import json
import re
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

from experiments.round12_bench import closure
from experiments.round12_bench import core

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round12_bench"


@lru_cache(maxsize=None)
def _results():
    return closure.collect()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rule_result(results, rule):
    return next(r for r in results["panel_results"] if r["rule"] == rule)


def _to_int(row):
    return sum((1 << i) for i, b in enumerate(row) if b)


def test_rule_conventions_and_independent_simulator():
    assert core.PANEL == (110, 54, 184, 30, 45, 22, 90, 0, 255)
    assert core.rule_table(110) == [0, 1, 1, 1, 0, 1, 1, 0]
    assert core.rule_table(184) == [0, 0, 0, 1, 1, 1, 0, 1]
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                assert core.rule_output(54, l, c, h) == ((l | h) ^ c)
                assert core.rule_output(90, l, c, h) == (l ^ h)
                assert core.rule_output(0, l, c, h) == 0
                assert core.rule_output(255, l, c, h) == 1
    # Bitwise ring step agrees with the independent tuple implementation.
    for rule in core.PANEL:
        for n in (1, 4, 5):
            for x in range(1 << n):
                row = [(x >> i) & 1 for i in range(n)]
                expected = _to_int(core.tuple_ring_step(row, rule))
                assert core.ring_step_int(x, rule, n) == expected
    # Shift convention: shift_s moves a pattern right for s > 0.
    assert core.int_to_word(core.shift_int(core.word_to_int("001"), 1, 3), 3) == "100"
    assert core.int_to_word(core.shift_int(core.word_to_int("100"), -1, 3), 3) == "001"
    # Reflexion is recorded but not used as a symmetry.
    assert core.rule_reflection_symmetric(110) is False
    assert core.rule_reflection_symmetric(90) is True


def test_background_census_and_primary_selection():
    res = _results()
    bc = res["counts"]
    assert bc["background_census_candidate_orbits_total"] == 397
    assert bc["background_census_phase_checks_total"] == 4911
    assert bc["background_census_failures_total"] == 0
    expected_orbits = {110: 5, 54: 6, 184: 353, 30: 5, 45: 5, 22: 7, 90: 14, 0: 1, 255: 1}
    for rule, count in expected_orbits.items():
        pr = _rule_result(res, rule)
        assert pr["background_census"]["candidate_orbits"] == count
        assert pr["background_census"]["failures"] == 0
    # Explicit exact re-check for the Rule-110 ether and Rule-184 background.
    c110 = core.census_backgrounds(110, 14)
    assert c110["failures"] == 0
    ether = next(c for c in c110["candidates"] if c["word"] == "00010011011111")
    assert (ether["p"], ether["s"], ether["signed_s"], ether["temporal_period"]) == (
        14,
        10,
        -4,
        7,
    )
    c184 = core.census_backgrounds(184, 14)
    bg01 = next(c for c in c184["candidates"] if c["word"] == "01")
    assert (bg01["p"], bg01["s"], bg01["temporal_period"]) == (2, 1, 2)
    # Primary background selection is deterministic and recorded.
    prim = {r["rule"]: r["primary_background"] for r in res["panel_results"]}
    assert prim[110]["word"] == "00010011011111"
    assert prim[54]["word"] == "00010111"
    assert prim[184]["word"] == "01"
    assert prim[255]["word"] == "1"


def test_initial_discovery_dedup_and_vacuous_rules():
    res = _results()
    cs = res["counts"]
    assert cs["species_unique_total"] == 12
    assert cs["species_selected_total"] == 12
    assert cs["seeds_tested_total"] == 7202
    assert cs["seeds_accepted_total"] == 778
    assert cs["primary_seeds_tested_total"] == 832
    assert cs["primary_seeds_accepted_total"] == 111
    assert cs["other_background_seeds_accepted_total"] == 667
    assert cs["primary_discovery_dedup_events_total"] == 99
    assert res["failure_cases_and_controls"]["no_particle_rules"] == [
        0,
        22,
        30,
        45,
        90,
        255,
    ]
    assert res["failure_cases_and_controls"]["patch_consistency_failures_total"] == 0
    per_rule_species = {110: 2, 54: 4, 184: 6}
    for rule, count in per_rule_species.items():
        pr = _rule_result(res, rule)
        assert pr["closure"]["species_total"] == count
        assert pr["initial_discovery"]["species_discovered"] == count
        assert pr["initial_discovery"]["species_selected"] == count
        # primary accepted minus unique is the exact dedup count
        assert (
            pr["initial_discovery"]["discovery_dedup_events"]
            == pr["initial_discovery"]["primary_seeds_accepted"] - count
        )
        assert (
            sum(int(sp["occurrences"]) for sp in pr["species_records"])
            == pr["initial_discovery"]["primary_seeds_accepted"]
        )
    assert _rule_result(res, 54)["initial_discovery"]["discovery_dedup_events"] == 71
    assert _rule_result(res, 184)["initial_discovery"]["discovery_dedup_events"] == 28
    # Species IDs are unique canonical deterministic hashes with provenance.
    all_ids = []
    for pr in res["panel_results"]:
        for sp in pr["species_records"]:
            assert re.fullmatch(r"R%d-[0-9a-f]{12}" % pr["rule"], sp["id"])
            assert sp["id"] == "R%d-%s" % (pr["rule"], sp["species_sha256"][:12])
            all_ids.append(sp["id"])
    assert len(all_ids) == len(set(all_ids)) == 12
    # Key species content.
    r110 = _rule_result(res, 110)
    qd110 = {(sp["q"], sp["d"], sp["width"], sp["ether_residue_mod_p"]) for sp in r110["species_records"]}
    assert qd110 == {(3, 2, 7, 0), (7, 0, 14, 0)}
    r54 = _rule_result(res, 54)
    assert {sp["q"] for sp in r54["species_records"]} == {1}
    assert {sp["d"] for sp in r54["species_records"]} == {1}
    assert {sp["ether_residue_mod_p"] for sp in r54["species_records"]} == {4}
    assert {sp["spacetime_rigid"] for sp in r54["species_records"]} == {False}
    r184 = _rule_result(res, 184)
    assert {sp["d"] for sp in r184["species_records"]} == {-1, 1}
    assert {sp["q"] for sp in r184["species_records"]} == {1}


def test_species_canonicalization_and_instantiation():
    res = _results()
    for pr in res["panel_results"]:
        for sp in pr["species_records"]:
            q = int(sp["q"])
            p = int(sp["p"])
            cyc = sp["cycle"]
            assert cyc[0] == [sp["residue0"], sp["patch0"]]
            assert int(sp["q_extended"]) == q * (p // __import__("math").gcd(p, int(sp["ether_residue_mod_p"])))
            assert len(cyc) == int(sp["q_extended"])
            assert int(sp["width"]) == max(max(sh) for _res, sh in cyc) + 1
            assert bool(sp["spacetime_rigid"]) == (int(sp["ether_residue_mod_p"]) == 0)
            # Independent tuple instantiation reproduces a cyclic substring of the
            # canonical comoving phase cycle.
            n = p * ((96 + p - 1) // p)
            steps = int(sp["q_extended"]) + q
            b_rows = core.background_rows_int(sp["bg"], p, int(sp["s"]), n, steps)
            mask, _anchor = core.instantiate_patch(
                [int(v) for v in sp["patch0"]],
                int(sp["residue0"]),
                n // 2,
                p,
                n,
            )
            x0 = b_rows[0] ^ mask
            rows = core.tuple_ring_sim(
                [(x0 >> i) & 1 for i in range(n)], int(pr["rule"]), q
            )
            seq = []
            for t in range(q):
                d_int = _to_int(rows[t]) ^ b_rows[t]
                e_int = core.shift_int(d_int, -(int(sp["s"]) * t), n)
                pos = core.support_positions(e_int)
                assert pos
                arc = core.minimal_arc(pos, n)
                assert arc is not None
                span, start, unwrapped = arc
                assert span <= int(core.CAPS["span_max"])
                seq.append([start % p, [v - start for v in unwrapped]])
            qext = len(cyc)
            ok = any(
                all(seq[t] == cyc[(k + t) % qext] for t in range(q))
                for k in range(qext)
            )
            assert ok, (sp["id"], seq, cyc)


def test_canonicalization_invariants_and_cap_verdict_change():
    res = _results()
    assert res["counts"]["canonicalization_checks_total"] == 36
    assert res["counts"]["canonicalization_failures_total"] == 0
    for pr in res["panel_results"]:
        c = pr["heldout_canonicalization"]
        assert c["failures"] == 0
        assert c["checks"] == 3 * pr["closure"]["species_total"]
    fc = res["failure_cases_and_controls"]
    assert fc["canonicalization_includes_reflection"] is False
    assert fc["rule_reflection_symmetry"]["110"] is False
    assert fc["rule_reflection_symmetry"]["54"] is True
    assert fc["rule_reflection_symmetry"]["184"] is False
    verdict = fc["cap_verdict_change"]
    assert verdict["rule"] == 110
    assert verdict["full_caps"]["collision_status"] == "weak_closure"
    assert verdict["full_caps"]["unresolved_total_final"] == 1
    assert verdict["reduced_collision_horizon_caps"]["collision_status"] == "strong_closure"
    assert verdict["reduced_collision_horizon_caps"]["unresolved_total_final"] == 0
    assert verdict["reduced_collision_horizon_caps"]["species_total"] == 2
    assert verdict["reduced_q_max_caps"]["collision_status"] == "vacuous"
    assert verdict["reduced_q_max_caps"]["species_total"] == 0
    assert verdict["status_changed"] is True


def test_collision_table_outcomes_and_conservation():
    res = _results()
    cs = res["counts"]
    assert cs["collision_probes_total"] == 34
    assert cs["collision_checks_total"] == 2210
    assert cs["collision_detected_total"] == 3
    status_by_rule = {
        110: {"free_passthrough": 2, "unresolved": 1},
        54: {"free_passthrough": 10},
        184: {"annihilation": 1, "emergent_resolved": 1, "free_passthrough": 19},
    }
    for rule, expected in status_by_rule.items():
        pr = _rule_result(res, rule)
        assert len(pr["rounds"]) == 1
        rd = pr["rounds"][0]
        assert rd["collision_status_counts"] == expected
        assert rd["new_species_ids"] == []
        assert rd["collision_rows"]
        for row in rd["collision_rows"]:
            assert row["failures"] == 0
            assert row["checks"] == row["horizon"] + 1
            if row["status"] == "free_passthrough":
                assert row["interaction_time"] is None
            elif row["status"] == "annihilation":
                assert row["interaction_time"] is not None
                assert row["final_defect_count"] == 0
                assert row["final_component_count"] == 0
            elif row["status"] == "emergent_resolved":
                assert row["interaction_time"] is not None
                assert row["outgoing"]
                assert row["final_component_count"] == len(row["outgoing"])
                assert all(o["species"] for o in row["outgoing"])
            elif row["status"] == "unresolved":
                assert row["reason"]
                assert row["interaction_time"] is not None
            assert row["status"] != "foreign"
    # Exact rational conservation nullspace and orthogonality check.
    expected_cons = {110: (2, 0, 2, 2), 54: (4, 0, 10, 4), 184: (4, 2, 21, 6)}
    for rule, (dim, rank, nrows, ncols) in expected_cons.items():
        pr = _rule_result(res, rule)
        rd = pr["rounds"][0]
        cons = rd["conservation"]
        assert cons["dimension"] == dim
        assert cons["rank"] == rank
        assert cons["n_rows"] == nrows
        assert cons["n_cols"] == ncols
        assert len(cons["basis"]) == dim
        order = cons["species_order"]
        vectors = [[Fraction(v) for v in vec] for vec in cons["basis"]]
        for row in rd["collision_rows"]:
            vec = closure.stoichiometry_row(row, order)
            if vec is None:
                continue
            for basis_vec in vectors:
                assert sum(a * b for a, b in zip(basis_vec, vec)) == 0
        # Each basis vector is a nonzero rational vector.
        for vec in vectors:
            assert any(v != 0 for v in vec)
    # Explicit Rule-184 reactions and rank-two constraints.
    r184 = _rule_result(res, 184)["rounds"][0]
    ann = [r for r in r184["collision_rows"] if r["status"] == "annihilation"]
    emer = [r for r in r184["collision_rows"] if r["status"] == "emergent_resolved"]
    assert len(ann) == 1 and ann[0]["outgoing"] == []
    assert len(emer) == 1 and emer[0]["outgoing"][0]["phases"] == [0]
    order = r184["conservation"]["species_order"]
    ann_vec = closure.stoichiometry_row(ann[0], order)
    assert sum(ann_vec) == -2  # two reactants, zero products
    emer_vec = closure.stoichiometry_row(emer[0], order)
    assert sum(emer_vec) == -1  # two reactants, one product


def test_transducer_cost_vectors_and_holdout():
    res = _results()
    cs = res["counts"]
    assert cs["transducers_built_total"] == 9
    assert cs["transducers_skipped_total"] == 3
    assert cs["transducer_holdout_checks_total"] == 27
    assert cs["transducer_holdout_failures_total"] == 0
    for pr in res["panel_results"]:
        assert pr["transducer_holdout"]["failures"] == 0
        for sp in pr["species_records"]:
            tr = sp["transducer"]
            if tr is None:
                continue
            if tr["built"]:
                assert tr["state_count"] == 1 << int(tr["w"])
                assert tr["state_bits"] == int(tr["w"])
                assert tr["input_bits"] == 2 * int(tr["q"])
                assert int(tr["n_L"]) + int(tr["n_R"]) == 2 * int(tr["q"])
                assert tr["transition_entries"] == (1 << int(tr["w"])) * (1 << int(tr["input_bits"]))
                assert 1 <= tr["quotient_states"] <= tr["state_count"]
                assert tr["quotient_state_bits"] == (int(tr["quotient_states"]) - 1).bit_length()
                assert tr["build_rule_evaluations"] == int(tr["transition_entries"]) * int(tr["q"]) * (int(tr["w"]) + 2 * int(tr["q"]))
            else:
                assert tr["skip_reason"]
    r110 = _rule_result(res, 110)
    built110 = [sp["transducer"] for sp in r110["species_records"] if sp["transducer"]["built"]]
    skipped110 = [sp["transducer"] for sp in r110["species_records"] if not sp["transducer"]["built"]]
    assert len(built110) == 1 and len(skipped110) == 1
    assert built110[0]["q"] == 3 and built110[0]["w"] == 7
    assert built110[0]["transition_entries"] == 8192
    assert built110[0]["quotient_states"] == 88
    assert built110[0]["build_rule_evaluations"] == 319488
    assert skipped110[0]["skip_reason"] == "q_or_w_exceeds_cap"
    # Deterministic rebuild of the largest built table matches the recorded summary.
    trans = core.build_block_transducer(110, 3, 2, 7, 8192)
    assert trans is not None
    assert trans["transition_entries"] == 8192
    assert trans["quotient_states"] == 88
    assert trans["build_rule_evaluations"] == 319488
    assert len(trans["transitions"]) == 8192


def test_event_driven_holdout_vs_microscopic_simulation():
    res = _results()
    cs = res["counts"]
    assert cs["event_driven_checks_total"] == 222
    assert cs["event_driven_failures_total"] == 0
    for pr in res["panel_results"]:
        ev = pr["event_driven_holdout"]
        assert ev["failures"] == 0
        for row in ev["rows"]:
            assert row["failures"] == 0
            assert row["checks"] > 0
    r110 = _rule_result(res, 110)
    assert r110["event_driven_holdout"]["unresolved_table_rows_no_prediction"] == 1
    r54 = _rule_result(res, 54)
    assert r54["event_driven_holdout"]["rows"][-1]["predicted_status"] == "free_passthrough"
    r184 = _rule_result(res, 184)
    statuses = {row["predicted_status"] for row in r184["event_driven_holdout"]["rows"] if row["kind"] == "resolved_pair"}
    assert statuses == {"annihilation", "emergent_resolved", "free_passthrough"}
    # Annihilation holdout interaction occurs before its horizon and final defect is empty.
    ann_rows = [
        row for row in r184["event_driven_holdout"]["rows"]
        if row["kind"] == "resolved_pair" and row["predicted_status"] == "annihilation"
    ]
    assert len(ann_rows) == 1
    assert ann_rows[0]["interaction_time"] is not None
    assert ann_rows[0]["interaction_time"] < ann_rows[0]["horizon"]


def test_failure_cases_and_no_particle_controls():
    res = _results()
    fc = res["failure_cases_and_controls"]
    r90 = fc["rule90_light_cone"]
    assert r90["span_sequence"] == list(range(1, 32, 2))
    assert r90["first_span_exceeds_cap_time"] == 7
    assert r90["tuple_simulation_matches"] is True
    assert r90["certificate_accepted"] is False
    assert fc["width_growth_observed"] is False
    assert fc["unresolved_growth_observed"] is False
    assert res["counts"]["width_growth_events_total"] == 0
    assert res["counts"]["unresolved_growth_rules_total"] == 0
    assert res["counts"]["closure_status_counts"] == {
        "strong_closure": 2,
        "vacuous": 6,
        "weak_closure": 1,
    }


def test_manifest_hashes_and_claims_schema():
    manifest = json.loads((LANE / "manifest.json").read_text())
    assert manifest["lane"] == "round12_bench"
    assert manifest["command"] == "python3 -m experiments.round12_bench.run_all"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["missing_source_files"] == []
    results_path = LANE / "data/results.json"
    assert manifest["results_sha256"] == _sha256(results_path)
    expected_sources = {
        "experiments/round12_bench/__init__.py",
        "experiments/round12_bench/core.py",
        "experiments/round12_bench/closure.py",
        "experiments/round12_bench/run_all.py",
        "experiments/round12_bench/notes.md",
        "experiments/round12_bench/claims.tsv",
        "tests/test_round12_bench.py",
    }
    assert set(manifest["source_sha256"]) == expected_sources
    for rel, want in manifest["source_sha256"].items():
        assert _sha256(ROOT / rel) == want, rel
    # Exact 9-column claims.tsv header, owner and round conventions.
    lines = (LANE / "claims.tsv").read_text().strip().splitlines()
    assert lines[0] == (
        "id\tclaim\tstatus\tevidence\tsource\tassumptions\t"
        "strongest_objection\towner\tround"
    )
    rows = [line.split("\t") for line in lines[1:]]
    assert rows
    for row in rows:
        assert len(row) == 9
        assert row[0] and row[1] and row[2] and row[3] and row[4]
        assert row[5] and row[6]
        assert row[7] == "round12-bench"
        assert row[8] == "12"
    assert (LANE / "notes.md").exists()


def test_scope_exact_arithmetic_and_bounded_caps():
    res = _results()
    assert "exact" in res["evidence_type"]
    assert "no floating point" in res["evidence_type"]
    caps = res["caps"]
    assert caps["panel"] == list(core.PANEL)
    assert caps["p_max"] == 14
    assert caps["max_rounds"] == 3
    assert caps["max_species"] == 8

    def has_float(obj):
        if isinstance(obj, float):
            return True
        if isinstance(obj, dict):
            return any(has_float(v) for v in obj.values())
        if isinstance(obj, list):
            return any(has_float(v) for v in obj)
        return False

    assert not has_float(res)
    statuses = set(res["counts"]["closure_status_counts"])
    assert statuses <= {
        "strong_closure",
        "weak_closure",
        "hierarchy_bounded",
        "non_closure_bounded",
        "vacuous",
        "unresolved",
    }
    notes = (LANE / "notes.md").read_text().lower()
    assert "bounded" in notes and "limitations" in notes
