"""Tests for Round-12 lane B4 (hierarchy-growth).

Deterministic and fast: reads the committed ``data/results.json`` and
``manifest.json``; performs independent exact ring replays of selected Rule-110
witnesses and exact rational basis checks on stored sample rows.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments/round12_hierarchy"


def _load_results():
    return json.loads((LANE_DIR / "data/results.json").read_text(encoding="utf-8"))


def _load_manifest():
    return json.loads((LANE_DIR / "manifest.json").read_text(encoding="utf-8"))


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Independent exact Rule-110 ring replay (does not import the lane driver)
# ---------------------------------------------------------------------------


def _word_to_int(word: str, n: int) -> int:
    p = len(word)
    x = 0
    for i in range(n):
        if word[i % p] == "1":
            x |= 1 << i
    return x


def _int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def _step_rule110(x: int, n: int) -> int:
    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    centre = x
    return (((~left) & (centre | right)) | (left & (centre ^ right))) & mask


def _template_mask(shapes, phase: int, anchor: int, n: int) -> int:
    m = 0
    for o in shapes[phase]:
        m |= 1 << ((anchor + int(o)) % n)
    return m


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _hash_rows(rows, n: int, header: str) -> str:
    width = (n + 3) // 4
    body = header + "\n" + "".join(f"{row:0{width}x}\n" for row in rows)
    return _sha256_text(body)


def _replay_rule110_witness(witness, reps, caps):
    key = witness["key"]
    sid_l, sid_r = key["species_pair"]
    rep_l = reps[sid_l]
    rep_r = reps[sid_r]
    bg = rep_l["background_orbit"]
    assert bg["canonical_sha256"] == rep_r["background_orbit"]["canonical_sha256"]
    p = int(bg["p"])
    n = p * int(caps["ring_periods"])
    center = (n // 2 // p) * p
    T = int(key["horizon"])
    phase_l = int(key["alignment"]["left"]["phase"])
    res_l = int(key["alignment"]["left"]["anchor_residue"])
    phase_r = int(key["alignment"]["right"]["phase"])
    res_r = int(key["alignment"]["right"]["anchor_residue"])
    delta0 = (res_r - res_l) % p
    clearance = int(rep_l["minimal_window_width"]) + int(caps["initial_margin"])
    delta = delta0
    while delta < clearance:
        delta += p
    delta += int(key["separation_scale"]) * p
    a1 = center - delta // 2
    a1 += (res_l - a1) % p
    a2 = a1 + delta
    assert a2 % p == res_r % p
    D1 = _template_mask(rep_l["canonical_shape_cycle"], phase_l, a1, n)
    D2 = _template_mask(rep_r["canonical_shape_cycle"], phase_r, a2, n)
    assert D1 & D2 == 0
    words = bg["canonical_words"]
    L = int(bg["L"])
    B = [_word_to_int(words[t % L], n) for t in range(T + 1)]
    init = B[0] ^ D1 ^ D2
    rows = [init]
    cur = init
    for t in range(T):
        cur = _step_rule110(cur, n)
        rows.append(cur)
    header = (
        f"round12_closure_model;rule={int(rep_l['rule'])};p={p};L={L};N={n};T={T};"
        f"bg={','.join(words)};key={_canonical_json(key)}"
    )
    return {
        "initial": _sha256_text(_int_to_word(init, n)),
        "final": _sha256_text(_int_to_word(rows[-1], n)),
        "spacetime": _hash_rows(rows, n, header),
    }


# ---------------------------------------------------------------------------
# Manifest / input provenance
# ---------------------------------------------------------------------------


def test_manifest_hashes_and_results_match_committed_files():
    manifest = _load_manifest()
    assert manifest["lane"] == "round12-hierarchy"
    assert manifest["command"] == "python3 -m experiments.round12_hierarchy.run_all"
    assert manifest["results_file"] == "data/results.json"
    results_path = LANE_DIR / manifest["results_file"]
    assert _sha256_file(results_path) == manifest["results_sha256"]
    for rel, want in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert _sha256_file(path) == want, rel


def test_input_provenance_matches_committed_files():
    results = _load_results()
    prov = results["input_provenance"]
    for rel, meta in prov["input_provenance"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert _sha256_file(path) == meta["sha256"], rel
    assert prov["closure_model_manifest_match"] is True
    assert prov["bench_manifest_match"] is True
    assert prov["round11_source_files_match"] is True


# ---------------------------------------------------------------------------
# Catalog, reconciliation and composition DAGs
# ---------------------------------------------------------------------------


def test_species_catalog_and_round11_reconciliation():
    results = _load_results()
    cat = results["species_catalog"]
    assert cat["species_count"] == 23
    assert cat["by_rule_counts"] == {"110": 17, "184": 3, "54": 3}
    assert len(cat["mapping_table_rows"]) == 23
    assert cat["committed_r54_n01_canonical_id"] == "R54-2bc507f9e5c7"
    assert cat["committed_r54_n01_absent_from_a1_mapping"] is True
    # Window-word state counts agree with the committed Round-11 catalogue for
    # all 12 catalogue species (counts/periods; words differ by anchor offset).
    catalogue = json.loads(
        (ROOT / "experiments/round11_rule110_catalog/data/results.json").read_text()
    )
    metrics = cat["metrics_by_id"]
    seen = 0
    for entry in catalogue["catalogue"]:
        sid = entry["id"]
        cid = None
        for row in cat["mapping_table_rows"]:
            if sid in row["round11_catalog_ids"]:
                cid = row["canonical_id"]
                break
        assert cid is not None
        assert metrics[cid]["window_word_states"] == len(
            set(entry["window_words_cycle"])
        )
        assert metrics[cid]["window_word_period"] == len(entry["window_words_cycle"])
        assert metrics[cid]["boundary_transducer"]["catalog_id"] == sid
        seen += 1
    assert seen == 12
    # full state space formula q * 2^w
    m = metrics["R110-d0db176d2662"]
    assert m["full_window_state_space"] == str(
        m["temporal_period_q"] * (1 << m["minimal_window_width"])
    )


def test_composition_dags_and_three_body_witness():
    results = _load_results()
    dag_a = results["composition"]["rule110"]["closure_round0_dag"]
    dag_b = results["composition"]["rule110"]["wider_initial_scan_round0_dag"]
    assert dag_a["acyclic"] and dag_a["root_count"] == 7
    assert dag_a["max_depth"] == 2
    assert dag_a["node_count"] == 53 and dag_a["edge_count"] == 87
    assert dag_b["acyclic"] and dag_b["root_count"] == 14
    assert dag_b["max_depth"] == 2
    assert dag_a["depth_by_species"]["R110-3b48b3036369"] == 2
    assert dag_b["depth_by_species"]["R110-3b48b3036369"] == 0
    # Round-1 producers.
    parents = dag_a["parents_first_discovery"]
    assert parents["R110-19f59f8ec126"] == [
        "R110-36c51d6909ef",
        "R110-792fdc74cbde",
    ]
    assert parents["R110-590cfe045843"] == [
        "R110-174fa8851bba",
        "R110-792fdc74cbde",
    ]
    assert set(parents["R110-3d4e233537d7"]) == {
        "R110-174fa8851bba",
        "R110-7cccf562ce63",
        "R110-9bcc085feef8",
        "R110-d0db176d2662",
    }
    # Rule-54 and Rule-184 DAGs.
    r54_dag = results["composition"]["rule54"]["minimized_dag"]
    assert r54_dag["acyclic"] and r54_dag["root_count"] == 3
    assert r54_dag["max_depth"] == 4
    assert r54_dag["node_count"] == 80 and r54_dag["edge_count"] == 138
    r184_alt = results["composition"]["rule184"]["alternating_dag"]
    r184_zero = results["composition"]["rule184"]["zero_background_dag"]
    assert r184_alt["acyclic"] and r184_alt["root_count"] == 2
    assert r184_alt["max_depth"] == 0
    assert r184_zero["acyclic"] and r184_zero["root_count"] == 1
    # Committed multi-body composition tests.
    tests = results["composition"]["rule110"]["three_body_and_arity4_committed"]
    assert len(tests) == 5
    assert any(t["arity"] == 4 and t["pairwise_captured"] for t in tests)
    uncaptured = [t for t in tests if not t["pairwise_captured"]]
    assert len(uncaptured) == 1
    assert uncaptured[0]["name"] == "unresolved_pair_plus_third"
    assert uncaptured[0]["direct_emergent_width"] == 46


# ---------------------------------------------------------------------------
# Rule 110 growth, caps and witnesses
# ---------------------------------------------------------------------------


def test_rule110_round_metrics_and_cap_thresholds():
    results = _load_results()
    rounds = results["rule110_rounds"]["rounds"]
    r0, r1, r2d, r2r = (
        rounds["round0"],
        rounds["round1"],
        rounds["round2_declared_caps"],
        rounds["round2_relaxed_width_cap"],
    )
    assert r0["species_count"] == 7 and r0["new_species_count"] == 0
    assert r1["species_count"] == 10 and r1["new_species_count"] == 3
    assert r1["new_width_summary"]["min"] == 20
    assert r1["new_width_summary"]["max"] == 38
    assert r1["unresolved_fraction"] == "210/544"
    assert r1["conservation"]["nullity"] == 3
    assert r2d["species_count"] == 21 and r2d["new_species_count"] == 11
    assert r2d["new_width_summary"]["max"] == 37
    assert r2d["unresolved_fraction"] == "2098/3492"
    assert r2d["conservation"]["nullity"] == 0
    assert r2r["species_count"] == 24 and r2r["new_species_count"] == 14
    assert r2r["new_width_summary"]["max"] == 45
    assert r2r["conservation"]["nullity"] == 0
    assert r1["new_hierarchical_depth"]["max"] == 1
    assert r2d["new_hierarchical_depth"]["max"] == 2
    combined = results["rule110_rounds"]["combined_declared_outcomes"]
    assert combined == {
        "annihilation": 252,
        "emergent_resolved": 996,
        "foreign": 116,
        "resolved_known": 30,
        "unresolved": 2098,
    }
    assert sum(combined.values()) == 3492
    dr2 = results["rule110_rounds"]["direct_round2"]
    assert dr2["accepted_new_species_count"] == 11
    assert dr2["relaxed_new_species_count"] == 14
    assert sorted(dr2["cap_exceeding_species"]) == [
        "R110-06740003f525",
        "R110-a999561ff799",
        "R110-f77de795a718",
    ]
    capmap = results["rule110_rounds"]["width_cap_thresholds"]["round2"][
        "by_width_cap"
    ]
    assert capmap["37"]["accepted_species_count"] == 11
    assert capmap["37"]["foreign_keys"] == 116
    assert capmap["40"]["accepted_species_count"] == 11
    assert capmap["40"]["foreign_keys"] == 116
    assert capmap["41"]["accepted_species_count"] == 13
    assert capmap["41"]["foreign_keys"] == 30
    assert capmap["45"]["accepted_species_count"] == 14
    assert capmap["45"]["foreign_keys"] == 0
    qcap = results["rule110_rounds"]["width_cap_thresholds"]["round2"][
        "by_q_cap"
    ]
    assert qcap["4"]["accepted_species_count"] == 1
    assert qcap["4"]["foreign_keys"] == 818
    assert qcap["7"]["accepted_species_count"] == 3
    verdict = results["growth_verdicts"]["rule110"]
    assert verdict["bounded_declared_caps"]["primary_status"] == (
        "non_closure_bounded_cap_escape"
    )
    assert verdict["bounded_declared_caps"]["strict_width_increase_accepted"] is False
    assert verdict["bounded_relaxed_width_cap"]["primary_status"] == "hierarchy_bounded"
    assert verdict["bounded_relaxed_width_cap"]["strict_width_increase"] is True


def test_rule110_independent_witness_replay():
    results = _load_results()
    reps = results["species_reps_rule110"]
    caps = results["rule110_rounds"]["caps"]
    witnesses = results["rule110_rounds"]["witness_replays"]
    assert len(witnesses) >= 3
    replayed = 0
    for w in witnesses:
        if w["species_id"] not in reps:
            continue
        got = _replay_rule110_witness(w, reps, caps)
        assert got["initial"] == w["hashes"]["initial_row_sha256"], w["species_id"]
        assert got["final"] == w["hashes"]["final_row_sha256"], w["species_id"]
        assert got["spacetime"] == w["hashes"]["spacetime_sha256"], w["species_id"]
        cert = w["certificate"]
        assert cert["rigidity_checks"] >= 15
        replayed += 1
    assert replayed >= 3
    # The width-45 witness is the cap-escaping foreign species.
    a999 = next(w for w in witnesses if w["species_id"] == "R110-a999561ff799")
    assert a999["residual"]["emergent_width"] == 45
    assert a999["certificate"]["q"] == 30
    assert a999["certificate"]["e"] == -8


# ---------------------------------------------------------------------------
# Rule 54 / Rule 184 growth and composite detection
# ---------------------------------------------------------------------------


def test_rule54_minimized_and_unminimized_trajectories():
    results = _load_results()
    m = results["rule54_iterations"]["minimized"]
    rounds = m["rounds"]
    assert len(rounds) == 4
    assert [r["new_species_count"] for r in rounds] == [1, 1, 3, 4]
    assert [r["new_width_summary"]["max"] for r in rounds] == [7, 8, 26, 19]
    assert [r["new_hierarchical_depth"]["max"] for r in rounds] == [1, 2, 3, 4]
    assert [r["removed_decomposable_count"] for r in rounds] == [2, 2, 8, 20]
    assert [r["unresolved_fraction"] for r in rounds] == [
        "216/288",
        "416/544",
        "606/800",
        "1743/2176",
    ]
    assert [r["conservation_kept"]["nullity"] for r in rounds] == [0, 0, 0, 3]
    assert [r["conservation_all_found"]["nullity"] for r in rounds] == [0, 0, 0, 0]
    for r in rounds:
        assert r["conservation_kept"]["verification"]["failures"] == 0
        assert r["conservation_all_found"]["verification"]["failures"] == 0
    escapes = rounds[3]["cap_escape_entries"]
    assert len(escapes) == 10
    assert all(e["q"] == 1 and e["width"] > 40 for e in escapes)
    assert max(e["width"] for e in escapes) == 58
    verdict = results["growth_verdicts"]["rule54"]["minimized_iteration"]
    assert verdict["depth_strictly_increasing"] is True
    assert verdict["strict_width_increase_streak_length"] == 3
    assert verdict["cap_escape_rounds"] == [4]
    # Unminimized branch overcounts.
    unmin = results["rule54_iterations"]["unminimized_branch"]["rounds"]
    assert [r["new_species_count"] for r in unmin] == [3, 2]
    assert [r["new_width_summary"]["max"] for r in unmin] == [7, 11]
    assert unmin[1]["species_after"] == 8


def test_rule54_composite_detection_and_reid_controls():
    results = _load_results()
    cd = results["composite_detection"]
    # Committed Rule-54 decomposable clusters equal re-discovered canonical IDs.
    removed = {r["canonical_id"] for r in cd["committed_decomposable_removed"]["rule54"]}
    assert removed == {"R54-163254ca09b1", "R54-446eb0f09127"}
    rec_round1 = {
        r["species_id"]
        for r in cd["rule54_removal_records"]
        if r["round"] == 1
    }
    assert rec_round1 == removed
    # Round-3 retained width-26 movers: pairwise misses, multi-component finds.
    assert cd["rule54_pairwise_scan_round3_kept"] == {}
    mc = cd["rule54_multi_component_round3_kept"]
    for sid in ("R54-7519941f7aae", "R54-82968d7a7e34"):
        assert mc[sid]["decomposable"] is True
        assert mc[sid]["component_count"] == 4
        assert len(mc[sid]["components"]) == 4
    for sid in ("R54-7e1f460eb7b2", "R54-fb683b83b5ad"):
        assert mc[sid]["decomposable"] is False
    # Round 4 removes both width-26 movers pairwise.
    round4_removed = set(
        results["rule54_iterations"]["minimized"]["rounds"][3][
            "removed_decomposable_ids"
        ]
    )
    assert {"R54-7519941f7aae", "R54-82968d7a7e34"} <= round4_removed
    # Final retained set has no pairwise composites.
    assert cd["rule54_pairwise_scan_final"] == {}
    assert all(
        not v["decomposable"] for v in cd["rule54_multi_component_final"].values()
    )


def test_rule184_no_growth_and_decomposable_clusters():
    results = _load_results()
    alt = results["rule184_iterations"]["alternating_background"]
    zero = results["rule184_iterations"]["zero_background"]
    assert len(alt["final_species_ids"]) == 2
    assert alt["rounds"][0]["new_species_count"] == 0
    assert alt["rounds"][0]["reaction_keys"] == 8
    assert alt["rounds"][0]["raw_outcome_counts"] == {
        "annihilation": 4,
        "resolved_known": 4,
    }
    assert len(zero["final_species_ids"]) == 1
    assert zero["rounds"][0]["new_species_count"] == 0
    assert zero["rounds"][0]["reaction_keys"] == 0
    committed = results["composite_detection"]["committed_decomposable_removed"]
    assert len(committed["rule184_alternating"]) == 4
    assert len(committed["rule184_zero"]) == 2
    rem_alt = {r["canonical_id"] for r in committed["rule184_alternating"]}
    assert rem_alt == {
        "R184-c2098e67163a",
        "R184-e6a440af174e",
        "R184-023e8713dc13",
        "R184-7509aae9a5e4",
    }
    own_multi_alt = results["composite_detection"][
        "own_multi_component_by_universe"
    ]["rule184_alternating"]
    assert all(own_multi_alt[sid]["decomposable"] for sid in rem_alt)
    assert not own_multi_alt["R184-3748105d3de8"]["decomposable"]
    assert not own_multi_alt["R184-d92e18594a01"]["decomposable"]
    own_multi_zero = results["composite_detection"][
        "own_multi_component_by_universe"
    ]["rule184_zero"]
    rem_zero = {r["canonical_id"] for r in committed["rule184_zero"]}
    assert all(own_multi_zero[sid]["decomposable"] for sid in rem_zero)
    assert not own_multi_zero["R184-9df527b92e6d"]["decomposable"]


# ---------------------------------------------------------------------------
# Negative controls / aliasing
# ---------------------------------------------------------------------------


def test_negative_controls_and_aliasing_counterexamples():
    results = _load_results()
    neg = results["negative_controls"]
    cs = neg["cap_sensitivity"]
    assert cs["bench_cap_verdict_change"]["status_changed"] is True
    assert cs["bench_cap_verdict_change"]["full_caps"]["collision_status"] == (
        "weak_closure"
    )
    assert cs["bench_cap_verdict_change"]["reduced_collision_horizon_caps"][
        "collision_status"
    ] == "strong_closure"
    assert cs["bench_cap_verdict_change"]["reduced_q_max_caps"][
        "collision_status"
    ] == "vacuous"
    assert len(neg["reid_aliasing_counterexamples"]) == 10

    eq = neg["equivalence_sensitivity"]
    # A1 cross-rule false positives vs own scan.
    assert len(eq["decomposability_cross_rule"]["a1_result"]) == 2
    assert eq["decomposability_cross_rule"]["own_result"] == {}
    # Period doubling / phase rotation aliases.
    assert eq["temporal_period_doubling"]["canonical_id"] == "R110-d0db176d2662"
    assert eq["temporal_period_doubling"]["same_as_canonical"] is True
    assert eq["temporal_period_doubling_n01"]["canonical_id"] == "R110-19f59f8ec126"
    assert eq["phase_rotation"]["canonical_id"] == "R110-d0db176d2662"
    # Reflection.
    refl = eq["reflection"]
    assert refl["rule110_reflection_rejected"] is True
    assert refl["rule110_reflected_rule"] == 124
    assert refl["rule54_is_reflection_symmetric"] is True
    assert len(refl["rule54_merged_ids"]) == 2
    assert (
        refl["rule54_map"]["R54-17802c6b1eaa"]["id"]
        == refl["rule54_map"]["R54-8f61ae9554d1"]["id"]
    )
    # Coarse equivalence class counts.
    coarse = eq["coarse_equivalence_classes"]["rule110_round2_new"]
    assert coarse["count"] == 14
    assert coarse["q_d"]["class_count"] == 3
    assert coarse["q_d_width"]["class_count"] == 9
    assert coarse["q_d_width_cells"]["class_count"] == 12
    all23 = eq["coarse_equivalence_classes"]["all_23"]
    assert all23["q_d"]["class_count"] == 7
    assert all23["q_d_width"]["class_count"] == 14
    # Round-0 boundary.
    rb = eq["round0_boundary"]
    assert rb["in_round11_initial_scan_roots"] is True
    assert rb["in_closure_model_round0_s0"] is False
    assert rb["closure_model_round0_depth"] == 2
    assert rb["wider_initial_scan_depth"] == 0
    assert rb["round2_accepted_new_count_closure_model"] == 11
    assert rb["round2_accepted_new_count_wider_convention"] == 10
    assert rb["round2_relaxed_new_count_closure_model"] == 14
    assert rb["round2_relaxed_new_count_wider_convention"] == 13
    # Cross-lane namespaces.
    cl = eq["cross_lane_namespace"]
    assert cl["rule110_naive_union_species_count"] == 19
    assert cl["rule110_canonical_union_species_count"] == 17
    assert cl["rule184_naive_union_species_count_rule184_only"] == 9
    assert cl["rule184_canonical_union_species_count"] == 7
    assert cl["all_rules_naive_union_species_count"] == 25
    bench = results["bench_cross_lane"]
    assert bench["rule110_id_mapping"]["R110-5ae936beac9d"][
        "canonical_matches"
    ] == ["R110-d0db176d2662"]
    assert bench["rule110_id_mapping"]["R110-b172d9ca65a4"][
        "canonical_matches"
    ] == ["R110-36c51d6909ef"]
    assert len(bench["rule184_id_mapping"]) == 6
    assert bench["rule54_backgrounds"]["bench_p"] == [8]
    assert bench["rule54_backgrounds"]["bench_widths"] == [2, 6, 10, 14]
    assert bench["rule54_backgrounds"]["closure_model_p"] == 4
    assert bench["rule54_backgrounds"]["closure_model_retained_species_count"] == 3


# ---------------------------------------------------------------------------
# Conservation sample-row verification
# ---------------------------------------------------------------------------


def _assert_basis_annihilates(variables, basis_vectors, rows):
    idx = {sid: i for i, sid in enumerate(variables)}
    for row in rows:
        vec = [0] * len(variables)
        for sid in row["incoming"]:
            vec[idx[sid]] -= 1
        for sid in row["outgoing_species"]:
            vec[idx[sid]] += 1
        for bv in basis_vectors:
            assert len(bv) == len(variables)
            total = sum(Fraction(a) * Fraction(b) for a, b in zip(vec, bv))
            assert total == 0, row["key"]


def test_conservation_basis_annihilates_stored_sample_rows():
    results = _load_results()
    cs = results["conservation_samples"]
    for key in ("rule110_declared", "rule110_relaxed"):
        entry = cs[key]
        assert len(entry["basis_vectors"]) == entry["nullity"]
        assert entry["rank"] + entry["nullity"] == len(entry["variables"])
        assert len(entry["sample_rows"]) > 0
        _assert_basis_annihilates(
            entry["variables"], entry["basis_vectors"], entry["sample_rows"]
        )
    for rec in cs["rule54_minimized_rounds"]:
        for suffix in ("kept", "all_found"):
            cons = rec["conservation_" + suffix]
            assert len(cons["basis_vectors"]) == cons["nullity"]
            assert cons["rank"] + cons["nullity"] == len(cons["variables"])
            rows = rec["sample_rows_" + suffix]
            assert len(rows) > 0
            _assert_basis_annihilates(
                cons["variables"], cons["basis_vectors"], rows
            )


def test_unbounded_hierarchy_scope_is_explicit():
    results = _load_results()
    unb = results["unbounded_hierarchy_conditions"]
    assert "conjectural" in unb["status"]
    assert len(unb["sufficient_theorem_schema"]) >= 4
    assert len(unb["counterexample_or_obstruction_requirements"]) >= 2
    assert "no unbounded-hierarchy" in unb["finite_scope_note"]
    assert results["checks_summary"]["all_checks_passed"] is True
    assert results["checks_summary"]["failures"] == 0
    assert results["checks_summary"]["total_checks"] == 80
