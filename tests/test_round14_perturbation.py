"""Tests for Round-14 lane B1 (`perturbation`): exact perturbation, repair, recruitment."""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round14_perturbation import constructs, core, experiments, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round14_perturbation"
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
STATUS_LABELS = {
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
}


@lru_cache(maxsize=None)
def _results() -> dict:
    return json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _manifest() -> dict:
    return json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _collect() -> dict:
    return run_all.collect()


@lru_cache(maxsize=None)
def _specs() -> dict:
    return constructs.build_constructs()


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_manifest_and_schema():
    manifest = _manifest()
    results = _results()
    assert manifest["lane"] == "round14_perturbation"
    assert manifest["owner"] == "round14-perturbation"
    assert manifest["round"] == 14
    assert manifest["command"] == "python3 -m experiments.round14_perturbation.run_all"
    assert manifest["test_command"] == (
        "python3 -m pytest -q tests/test_round14_perturbation.py"
    )
    assert manifest["results_file"] == "data/results.json"
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert len(raw) == manifest["results_bytes"]
    assert manifest["missing_source_files"] == []
    assert set(manifest["source_sha256"]) == set(run_all.SOURCE_FILES)
    for rel, want in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert _sha(path) == want, rel
    assert manifest["parameters"] == constructs.CAPS
    assert results["lane"] == "round14_perturbation"
    assert results["owner"] == "round14-perturbation"
    assert results["round"] == 14
    assert "exact Boolean/integer" in results["evidence_type"]
    assert "no floating point" in results["evidence_type"]
    assert results["panel"] == list(core.PANEL)
    assert results["caps"] == constructs.CAPS
    assert results["checks"]["checks_failures"] == 0
    assert results["checks"]["all_passed"] is True
    assert results["counts"]["checks_total"] == results["checks"]["checks_total"]
    assert set(results["constructs"]) == {
        "r110_glider_line",
        "r110_glider_ring",
        "r110_interface_pair_ring",
        "r184_car_line",
        "r184_car_ring",
        "r184_alternating_wall_ring",
        "r54_interface_org_ring",
        "r232_all_ones_ring",
    }
    assert results["counts"]["constructs_total"] == 8
    assert results["counts"]["checks_total"] == 82
    for key, rel in run_all.PRIOR_FILES.items():
        prov = results["input_provenance"][key]
        assert prov["path"] == rel
        assert prov["sha256"] == _sha(ROOT / rel)
        assert prov["bytes"] == (ROOT / rel).stat().st_size


def test_claims_tsv_schema():
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert lines[0].split("\t") == CLAIMS_HEADER
    assert 10 <= len(lines) - 1 <= 15
    ids = set()
    statuses = set()
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line
        assert cols[0].isdigit(), cols[0]
        ids.add(cols[0])
        assert cols[2] in STATUS_LABELS, cols[2]
        statuses.add(cols[2])
        assert cols[7] == "round14-perturbation"
        assert cols[8] == "14"
        for col in cols:
            assert col.strip() != ""
    assert len(ids) == len(lines) - 1
    assert "proved" in statuses
    assert "independently reproduced" in statuses
    assert "refuted" in statuses
    assert "conjectural" in statuses


def test_core_primitives():
    # Local rule convention.
    for rule in (110, 184, 30, 54, 90, 170, 204, 0, 255):
        for l in (0, 1):
            for c in (0, 1):
                for h in (0, 1):
                    assert core.rule_bit(rule, l, c, h) == (
                        rule >> (4 * l + 2 * c + h)
                    ) & 1
    assert [core.rule_bit(110, l, c, h) for l in (0, 1) for c in (0, 1) for h in (0, 1)] == [
        0,
        1,
        1,
        1,
        0,
        1,
        1,
        0,
    ]
    # Shift convention: shift_s(w)[i] = w[(i-s) mod n].
    assert core.int_to_word(core.shift_int(core.word_to_int("001"), 1, 3), 3) == "100"
    assert core.int_to_word(core.shift_int(core.word_to_int("100"), -1, 3), 3) == "001"
    assert core.canonical_word("00111") == "00111"
    # Bitwise ring vs independent tuple ring.
    for rule in (110, 54, 184, 30, 45, 22, 90, 0, 255, 170, 204):
        for n in (1, 2, 3, 4, 5):
            for x in range(1 << n):
                row = [(x >> i) & 1 for i in range(n)]
                want = core.tuple_ring_step(row, rule)
                exp = sum(b << i for i, b in enumerate(want))
                assert core.ring_step(x, rule, n) == exp, (rule, n, x)
    # Bitwise line vs independent tuple line for all small states and paddings.
    for rule in (110, 54, 184, 90, 30, 0, 255, 170, 204):
        for n in (2, 3, 4):
            for x in range(1 << n):
                row = [(x >> i) & 1 for i in range(n)]
                for lb, rb in ((0, 0), (1, 0), (0, 1), (1, 1)):
                    want = core.tuple_line_step(row, rule, lb, rb)
                    exp = sum(b << i for i, b in enumerate(want))
                    assert core.line_step(x, rule, n, lb, rb) == exp
    # Pure-shift background certificates and phase formula.
    ether = core.pure_shift_certificate(110, "00010011011111")
    assert ether["pure_shift"] and ether["p"] == 14 and ether["s"] == 10
    assert ether["signed_s"] == -4 and ether["L"] == 7
    w54 = core.pure_shift_certificate(54, "00010111")
    assert w54["pure_shift"] and w54["p"] == 8 and w54["s"] == 5 and w54["signed_s"] == -3
    word = "00010011011111"
    x = core.word_to_int(word)
    assert core.ring_step(x, 110, 14) == core.shift_int(x, 10, 14)
    # Exact phase relation on the period ring: B_t[i] = w[(i-s*t) mod p].
    for t in range(7):
        row = core.background_row(word, 10, t, 14, 0)
        back = core.word_to_int(word)
        expected = back
        for _ in range(t):
            expected = core.ring_step(expected, 110, 14)
        assert row == expected
    # Support summary and min rotation on small rings.
    assert core.support_summary(0b10110, 5) == {
        "count": 3,
        "span": 4,
        "min": 1,
        "max": 4,
        "positions": [1, 2, 4],
    }
    assert core.min_rotation(core.word_to_int("0011"), 4) == core.min_rotation(
        core.word_to_int("1001"), 4
    )


def test_construct_certificates():
    specs = _specs()
    # Every declared construct has a certified pure-shift background.
    for name, spec in specs.items():
        bg = spec["background"]
        assert bg["pure_shift"] is True, name
        p = int(bg["p"])
        x = core.word_to_int(str(bg["word"]))
        assert core.ring_step(x, int(spec["rule"]), p) == core.shift_int(
            x, int(bg["s"]), p
        )
    org = specs["r54_interface_org_ring"]
    assert org["initial_word_sha256"] == constructs.RULE54_INITIAL_SHA256
    assert org["x250_row_sha256"] == constructs.RULE54_X250_SHA256
    assert org["recurrence"]["failures"] == 0
    assert org["recurrence"]["checks"] == 751
    assert org["recurrence"]["period"] == 250
    assert org["recurrence"]["shift"] == 238
    # Direct 250-step round trip reproduces the committed t=250 hash.
    row = int(org["initial_row"])
    for _ in range(250):
        row = core.ring_step(row, 54, 320)
    assert core.sha256_text(core.int_to_word(row, 320)) == constructs.RULE54_X250_SHA256
    assert row == core.shift_int(int(org["initial_row"]), 238, 320)
    assert len(org["target_rows"]) == 80000
    # Rule-110 glider ring exact and canonical cycles.
    gr = specs["r110_glider_ring"]
    exact = core.find_exact_cycle(int(gr["initial_row"]), 110, 602, 1000)
    assert exact["kind"] == "cycle" and exact["period"] == 903
    canon = core.find_canonical_cycle(int(gr["initial_row"]), 110, 602, 20)
    assert canon["kind"] == "cycle"
    assert canon["period"] == 3 and canon["canonical_shift"] == 2
    # Rule-110 glider line closed form.
    gl = specs["r110_glider_line"]
    D0 = 0
    for pos in gl["defects"]:
        D0 |= 1 << int(pos)
    mismatches = 0
    for n in range(gl["reference_horizon"] // 3 + 1):
        t = 3 * n
        predicted = constructs.shift_mask(D0, 2 * n, int(gl["n"]))
        observed = constructs.line_defect(gl, int(gl["reference_rows"][t]), t)
        if predicted != observed:
            mismatches += 1
    assert mismatches == 0
    # Rule-184 alternating wall finite-ring cycle.
    wall = specs["r184_alternating_wall_ring"]
    cyc = core.find_exact_cycle(int(wall["initial_row"]), 184, 80, 45)
    assert cyc["kind"] == "cycle"
    assert cyc["transient"] == 35 and cyc["period"] == 2
    # Every reference row satisfies its declared target class.
    for name, spec in specs.items():
        for t, row in enumerate(spec["reference_rows"]):
            if spec["geometry"] == "line":
                ok = constructs.line_target_class(spec, int(row), t, int(row))
            else:
                ok = constructs.ring_target_class(spec, int(row), t, int(row))
            assert ok, (name, t)


def test_baseline_reproduction():
    specs = _specs()
    r13 = json.loads(
        (ROOT / "experiments/round13_cybernetics/data/results.json").read_text()
    )
    bench = json.loads(
        (ROOT / "experiments/round14_bench/data/results.json").read_text()
    )
    base = experiments.reproduce_round13_baselines(specs, r13, bench)
    gl = base["rule110_glider_line"]
    car = base["rule184_car_line"]
    assert gl["round13_style_outcome_counts"] == {"annihilates": 1, "spreading": 7}
    assert gl["restored_count"] == 0
    assert gl["identical_count"] == 0
    assert gl["round13_comparison"]["per_cell_exact_matches"] == 8
    assert gl["round13_comparison"]["exact_match"] is True
    assert gl["bench_comparison"]["exact_match"] is True
    assert gl["closed_form_check"]["block_times"] == 31
    assert gl["closed_form_check"]["cell_comparisons"] == 18600
    assert gl["closed_form_check"]["mismatches"] == 0
    ann = [d for d in gl["details"] if d["round13_style_outcome"] == "annihilates"]
    assert len(ann) == 1 and ann[0]["flip_cell"] == 157
    assert car["round13_style_outcome_counts"] == {
        "annihilates": 1,
        "bounded_other": 6,
    }
    assert car["restored_count"] == 0
    assert car["round13_comparison"]["exact_match"] is True
    assert car["bench_comparison"]["exact_match"] is True
    assert car["closed_form_check"]["cell_comparisons"] == 9760
    assert car["closed_form_check"]["mismatches"] == 0
    # Independent direct check of one baseline detail (glider cell 150).
    res = experiments.run_case(
        specs["r110_glider_line"],
        experiments._flip_op([150]),
        0,
        60,
    )
    assert res["round13_style_outcome"] == "spreading"
    assert res["final_defect_count"] == 33
    assert res["max_defect_span"] == 77
    # Results document agrees with direct reproduction.
    r = _results()["baseline_reproduction"]
    assert r["rule110_glider_line"]["round13_style_outcome_counts"] == gl[
        "round13_style_outcome_counts"
    ]
    assert r["rule184_car_line"]["round13_style_outcome_counts"] == car[
        "round13_style_outcome_counts"
    ]


def test_glider_restoration_and_tuple_spotcheck():
    specs = _specs()
    gl = specs["r110_glider_line"]
    full = _results()["perturbation"]["r110_glider_line"][
        "full_window_single_cell"
    ]
    assert full["outcome_counts"] == {
        "annihilated_to_background": 5,
        "restored_exact": 204,
        "spreading": 391,
    }
    assert full["boundary_touched_restored_count"] == 7
    assert full["unflagged_restored_count"] == 197
    assert full["interior_causal_cone"]["cells"] == [60, 539]
    assert full["interior_causal_cone"]["cell_count"] == 480
    assert full["interior_causal_cone"]["outcome_counts"] == {
        "annihilated_to_background": 5,
        "restored_exact": 160,
        "spreading": 315,
    }
    assert full["interior_causal_cone"]["restored_count"] == 160
    # Declared extended window has exactly three restorations.
    for cell, t_want in ((143, 12), (166, 3), (168, 13)):
        res = experiments.run_case(gl, experiments._flip_op([cell]), 0, 60)
        assert res["outcome"] == "restored_exact"
        assert res["first_exact_return_time"] == t_want
        assert res["restored"] is True
    # Baseline support window stays at zero restorations.
    assert _results()["baseline_reproduction"]["rule110_glider_line"][
        "restored_count"
    ] == 0
    # Independent tuple-step validation of the fast bitwise line step for two
    # restoring cells (166 and 12) over the first 3 steps.
    for cell in (166, 12):
        n = int(gl["n"])
        ref = [(int(gl["initial_row"]) >> i) & 1 for i in range(n)]
        pert = list(ref)
        pert[cell] ^= 1
        for t in range(3):
            left, right = core.background_padding(
                str(gl["background"]["word"]),
                int(gl["background"]["s"]),
                t,
                n,
                0,
            )
            ref = core.tuple_line_step(ref, 110, left, right)
            pert = core.tuple_line_step(pert, 110, left, right)
        assert pert == ref, cell
    # Boundary-adjacent cells are flagged.
    for cell in (0, 599):
        res = experiments.run_case(gl, experiments._flip_op([cell]), 0, 60)
        assert res["window_boundary_touched"] is True
        assert res["restored"] is True
    # Ring glider: canonical cycle and full scan counts.
    gr = specs["r110_glider_ring"]
    assert gr["canonical_cycle"] == {"period": 3, "shift": 2, "transient": 0}
    rs = _results()["perturbation"]["r110_glider_ring"]
    assert rs["exact_cycle"]["kind"] == "cycle"
    assert rs["exact_cycle"]["period"] == 903
    assert rs["full_ring_single_cell"]["outcome_counts"] == {
        "cap_no_cycle": 314,
        "decayed_to_background": 8,
        "restored_exact": 280,
    }


def test_perturbation_sections():
    pert = _results()["perturbation"]
    gl = pert["r110_glider_line"]
    assert gl["multi_bit_pairs"]["size"] == 66
    assert gl["multi_bit_pairs"]["outcome_counts"] == {
        "annihilated_to_background": 11,
        "spreading": 55,
    }
    assert gl["multi_bit_triples"]["size"] == 20
    assert gl["multi_bit_triples"]["outcome_counts"] == {
        "annihilated_to_background": 4,
        "restored_exact": 1,
        "spreading": 15,
    }
    assert gl["region_scan"]["size"] == 36
    assert gl["region_scan"]["outcome_counts"] == {
        "annihilated_to_background": 7,
        "identical_no_effect": 10,
        "restored_exact": 3,
        "spreading": 16,
    }
    assert gl["timed_comoving"]["outcome_counts"] == {"spreading": 10}
    assert gl["timed_fixed_cell"]["outcome_counts"] == {
        "restored_exact": 1,
        "spreading": 9,
    }
    cl = pert["r184_car_line"]
    assert cl["extended_single_cell"]["outcome_counts"] == {
        "annihilated_to_background": 1,
        "bounded_other": 10,
        "spreading": 6,
    }
    assert cl["extended_single_cell"]["restored_count"] == 0
    assert cl["region_scan"]["size"] == 18
    cr = pert["r184_car_ring"]
    assert cr["single_cell"]["size"] == 160
    assert cr["single_cell"]["outcome_counts"] == {
        "cap_no_cycle": 158,
        "decayed_to_background": 1,
        "other_cycle": 1,
    }
    assert cr["single_cell"]["restored_count"] == 0
    assert cr["region_scan"]["size"] == 20
    assert cr["timed_delete_car"]["outcome_counts"] == {
        "decayed_to_background": 6
    }
    ip = pert["r110_interface_pair_ring"]
    assert ip["reference"]["initial_row_matches_committed_ring1120"] is True
    assert ip["reference"]["diff_counts_at_sample_times"] == [11, 67, 91]
    assert ip["single_cell"]["outcome_counts"] == {
        "cap_no_cycle": 3,
        "initial_class_member": 4,
        "restored_class": 5,
        "restored_exact": 1,
    }
    assert ip["single_cell"]["restored_count"] == 6
    assert ip["component_ops"]["outcome_counts"] == {
        "cap_no_cycle": 1,
        "initial_class_member": 4,
        "restored_class": 1,
    }
    assert ip["timed"]["outcome_counts"] == {
        "cap_no_cycle": 3,
        "initial_class_member": 1,
        "restored_exact": 1,
    }
    aw = pert["r184_alternating_wall_ring"]
    assert aw["single_cell"]["size"] == 80
    assert aw["single_cell"]["outcome_counts"] == {"other_cycle": 80}
    assert aw["timed"]["outcome_counts"] == {"other_cycle": 14}
    org = pert["r54_interface_org_ring"]
    assert org["single_cell"]["size"] == 320
    assert org["single_cell"]["outcome_counts"] == {
        "cap_no_cycle": 301,
        "other_cycle": 16,
        "restored_class": 1,
        "restored_exact": 2,
    }
    assert org["region_scan"]["size"] == 44
    assert org["region_scan"]["restored_count"] == 2
    assert org["region_scan"]["initial_class_member_count"] == 1
    assert org["component_ops"]["outcome_counts"] == {
        "cap_no_cycle": 10,
        "decayed_to_background": 1,
        "initial_class_member": 2,
    }
    assert org["timed"]["outcome_counts"] == {
        "cap_no_cycle": 14,
        "other_cycle": 1,
        "restored_exact": 1,
    }
    r232 = pert["r232_all_ones_ring"]
    assert r232["single_holes"]["outcome_counts"] == {"restored_exact": 16}
    assert r232["adjacent_pair_holes"]["outcome_counts"] == {"other_cycle": 16}
    assert r232["nonadjacent_two_holes"]["restored_count"] == 3
    assert r232["block_holes"]["outcome_counts"] == {"other_cycle": 12}
    # Damage section presence and counts.
    dmg = _results()["damage_repair"]
    assert set(dmg) == set(_results()["constructs"])
    assert dmg["r232_all_ones_ring"]["component_and_damage_ops"][
        "repaired_count"
    ] == 16
    assert dmg["r54_interface_org_ring"]["component_and_damage_ops"][
        "repaired_count"
    ] == 0
    assert dmg["r184_car_ring"]["component_and_damage_ops"]["repaired_count"] == 0


def test_car_and_rule232_obstructions():
    specs = _specs()
    car_ring = specs["r184_car_ring"]
    # Direct recomputation of the two non-cap single-cell outcomes.
    res20 = experiments.run_case(car_ring, experiments._flip_op([20]), 0, 80)
    assert res20["outcome"] == "decayed_to_background"
    assert res20["restored"] is False
    res100 = experiments.run_case(car_ring, experiments._flip_op([100]), 0, 80)
    assert res100["outcome"] == "other_cycle"
    assert res100["cycle"]["period"] == 80
    # Exhaustive particle-number conservation on rings widths 1..8.
    checks = 0
    for n in range(1, 9):
        for x in range(1 << n):
            assert core.popcount(core.ring_step(x, 184, n)) == core.popcount(x)
            checks += 1
    assert checks == 510
    # Rule-232 direct single-hole vs pair-hole.
    r232 = specs["r232_all_ones_ring"]
    single = experiments.run_case(r232, experiments._flip_op([3]), 0, 4)
    assert single["outcome"] == "restored_exact"
    assert single["first_exact_return_time"] == 1
    pair = experiments.run_case(r232, experiments._flip_op([3, 4]), 0, 4)
    assert pair["outcome"] == "other_cycle"
    assert pair["restored"] is False
    # Rule-54 erase-all-walls decays to background.
    org = specs["r54_interface_org_ring"]
    erase = experiments._phase_region_op(0, 320, 0)
    res_erase = experiments.run_case(org, erase, 0, 1000)
    assert res_erase["outcome"] == "decayed_to_background"
    assert res_erase["restored"] is False


def test_rule54_organization_and_recruitment():
    specs = _specs()
    org = specs["r54_interface_org_ring"]
    res = _results()
    r54p = res["perturbation"]["r54_interface_org_ring"]
    assert r54p["reference"]["initial_word_sha256"] == constructs.RULE54_INITIAL_SHA256
    assert r54p["reference"]["x250_row_sha256"] == constructs.RULE54_X250_SHA256
    assert r54p["base_cycle_inventory"]["count_distribution"] == {
        "3": 48,
        "4": 16,
        "5": 186,
    }
    assert r54p["base_cycle_inventory"]["free_time_multisets"] == [
        "[('Q1', 4), ('Q4', 1)]"
    ]
    assert r54p["base_cycle_inventory"]["interaction_episode_count"] == 4
    # Fast detector agrees with naive detector on base and injected rows.
    word = constructs.RULE54_BACKGROUND_WORD
    n = 320
    window = 10
    base_pairs = experiments._rule54_base_pairs()
    rows_to_check = [
        experiments._build_phase_pairs(base_pairs, word, n),
        experiments._build_phase_pairs(
            experiments._insert_phase_droplet_pairs(base_pairs, 280, 8, 4, n, 8),
            word,
            n,
        ),
        experiments._build_phase_pairs(
            experiments._insert_phase_droplet_pairs(base_pairs, 280, 12, 4, n, 8),
            word,
            n,
        ),
    ]
    pats, p, mask = core.phase_patterns(word, n)

    def naive_clusters(row):
        def wps(start):
            poss = set(range(p))
            for d in range(window):
                idx = (start + d) % n
                bit = (row >> idx) & 1
                poss = {
                    phi
                    for phi in poss
                    if ((pats[phi] >> (idx % p)) & 1) == bit
                }
                if not poss:
                    break
            return frozenset(poss)

        cands = []
        for c in range(n):
            left = wps(c - window)
            right = wps(c)
            if len(left) == 1 and len(right) == 1:
                pl = next(iter(left))
                pr = next(iter(right))
                if pl != pr:
                    cands.append((c, pl, pr))
        if not cands:
            return []
        groups = [[cands[0]]]
        for cand in cands[1:]:
            prev = groups[-1][-1]
            if (
                cand[0] - prev[0] <= window
                and (cand[1], cand[2]) == (prev[1], prev[2])
            ):
                groups[-1].append(cand)
            else:
                groups.append([cand])
        return [
            {
                "cut_start": g[0][0],
                "cut_end": g[-1][0],
                "phi_left": g[0][1],
                "phi_right": g[0][2],
                "charge": (g[0][2] - g[0][1]) % p,
            }
            for g in groups
        ]

    for row in rows_to_check:
        assert core.interface_clusters(row, word, n, window) == naive_clusters(row)
    # Single-cell restoration cells [39,41,43] and direct spot-check cell 39.
    details = {int(d["flip_cell"]): d for d in r54p["single_cell"]["details"]}
    restored = sorted(k for k, d in details.items() if d["restored"])
    assert restored == [39, 41, 43]
    assert details[39]["outcome"] == "restored_exact"
    assert details[39]["first_exact_return_time"] == 2
    assert details[41]["first_exact_return_time"] == 4
    assert details[43]["outcome"] == "restored_class"
    assert details[43]["first_class_return_time"] == 1
    row0 = int(org["initial_row"]) ^ (1 << 39)
    r1 = core.ring_step(row0, 54, n)
    r2 = core.ring_step(r1, 54, n)
    assert r2 == int(org["reference_rows"][2])
    # Recruitment q=4 cycle and iterated cycle.
    rec = res["recruitment"]["r54_interface_org_ring"]
    assert rec["recruited_charges"] == [4]
    assert rec["charge_scan_recruited_count"] == 1
    assert rec["position_length_recruited_count"] == 3
    assert sum(
        1 for c in rec["position_length_scan"] if c["cycle"]["kind"] == "cycle"
    ) == 6
    q4 = next(c for c in rec["charge_scan"] if c["charge"] == 4)
    assert q4["recruited"] is True
    assert q4["cycle"]["period"] == 252
    assert q4["cycle"]["canonical_shift"] == 240
    assert q4["cycle_inventory"]["max_count_multisets"] == [
        "[('Q1', 4), ('Q4', 3)]"
    ]
    assert all(
        c["cycle"]["kind"] == "cap_no_cycle"
        for c in rec["charge_scan"]
        if c["charge"] != 4
    )
    for it in rec["iterated_recruitment"]:
        assert it["recruited"] is True
        assert it["cycle"]["period"] == 254
        assert it["cycle"]["canonical_shift"] == 242
        assert it["cycle_inventory"]["max_interface_count"] == 9
        assert it["cycle_inventory"]["max_count_multisets"] == [
            "[('Q1', 4), ('Q4', 5)]"
        ]
    ro = rec["resource_only_negative_control"]
    assert ro["recruited"] is False
    assert ro["cycle"]["period"] == 2
    assert ro["initial_interface_inventory"]["charge_multiset"] == {"Q4": 2}
    # Independent competitive-org seed hashes for all 9 pl + 2 iterated cases.
    a5 = json.loads(
        (ROOT / "experiments/round14_competitive_org/data/results.json").read_text()
    )
    a5_pl = {
        (int(e["position"]), int(e["length"])): e["seed_row_sha256"]
        for e in a5["recruitment"]["position_length_scan_q4"]
    }
    for c in rec["position_length_scan"]:
        assert c["seed_row_sha256"] == a5_pl[(c["position"], c["length"])]
    a5_iter = {
        int(e["insert_position"]): e["seed_row_sha256"]
        for e in a5["recruitment"]["iterated_recruitment"]
    }
    for c in rec["iterated_recruitment"]:
        assert c["seed_row_sha256"] == a5_iter[c["position"]]


def test_annex_negative_controls():
    res = _results()
    rec = res["recruitment"]
    gl = rec["r110_glider_line"]
    assert gl["recruited_count"] == 1
    pos140 = next(c for c in gl["cases"] if c["pos"] == 140)
    assert pos140["recruited_uptake_with_maintenance"] is True
    assert pos140["outcome"] == "restored_exact"
    assert pos140["first_exact_return_time"] == 13
    for boundary_pos in (0, 599):
        case = next(c for c in gl["cases"] if c["pos"] == boundary_pos)
        assert case["window_boundary_touched"] is True
        assert case["recruited_uptake_with_maintenance"] is False
    car = rec["r184_car_ring_and_line"]
    assert car["ring_recruited_count"] == 0
    assert car["ring_target_class_restored_count"] == 0
    assert all(
        c["popcount_unique_over_horizon"] == [c["initial_popcount"]]
        for c in car["ring_token_cases"]
    )
    assert car["line_boundary_recruited_count"] == 0
    assert all(
        c["window_boundary_touched"] and c["target_class_restored"]
        for c in car["line_boundary_cases"]
    )
    vac = rec["rule0_rule255_vacuity"]
    assert vac["recruited_count"] == 0
    assert all(
        c["absorbed_to_uniform_in_one_step"] for c in vac["injection_cases"]
    )
    ip_rec = rec["r110_interface_pair_ring"]
    assert ip_rec["case_count"] == 3
    assert ip_rec["recruited_count"] == 2
    by_cell = {c["cell"]: c for c in ip_rec["cases"]}
    assert by_cell[560]["recruited_uptake_with_maintenance"] is True
    assert by_cell[560]["first_exact_return_time"] == 13
    assert by_cell[900]["recruited_uptake_with_maintenance"] is True
    assert by_cell[900]["first_exact_return_time"] == 83
    assert by_cell[281]["initial_class_member"] is True
    assert by_cell[281]["recruited_uptake_with_maintenance"] is False
    r90 = rec["rule90_resource_only"]
    assert r90["recruited"] is False
    assert r90["spans_equal_2t_plus_1_until_ring_wrap"] is True
    # Control lemmas direct call.
    lemmas = experiments.run_control_lemmas(_specs())
    assert lemmas["checks_failures"] == 0
    assert lemmas["checks_total"] == 16


def test_panel_controls_and_lemmas():
    pc = experiments.run_panel_controls()
    expected = {
        "0": {"absorbed_to_background": 4},
        "255": {"absorbed_to_background": 4},
        "170": {"bounded_persistent_defect": 4},
        "204": {"bounded_persistent_defect": 4},
        "30": {"spreading_defect": 4},
        "45": {"spreading_defect": 4},
        "22": {"spreading_defect": 4},
        "90": {"spreading_defect": 4},
        "60": {"spreading_defect": 4},
        "102": {"spreading_defect": 4},
    }
    for rule, want in expected.items():
        assert pc[rule]["outcome_counts"] == want, rule
        assert pc[rule]["background"]["pure_shift"] is True
        assert pc[rule]["declared_organization_construct"] is False
        assert len(pc[rule]["probes"]) == 4
    # Independent exhaustive Rule-0/255 absorption on widths 1..5.
    for rule, bit in ((0, 0), (255, 1)):
        for n in range(1, 6):
            target = ((1 << n) - 1) if bit else 0
            for x in range(1 << n):
                assert core.ring_step(x, rule, n) == target
    # Rule-90 Lucas counts direct.
    row = 1 << 45
    for t in range(11):
        assert core.popcount(row) == 1 << core.popcount(t)
        row = core.line_step(row, 90, 90, 0, 0)
    lemmas = experiments.run_control_lemmas(_specs())
    by_name = {c["name"]: c for c in lemmas["checks"]}
    assert lemmas["checks_failures"] == 0
    assert lemmas["checks_total"] == 16
    assert "252 checks, 0 failures" in by_name[
        "rule0_rule255_exhaustive_one_step_absorption"
    ]["detail"]
    assert "2040 checks, 0 failures" in by_name[
        "ring_identities_170_204_90_184_bitcount"
    ]["detail"]
    assert "1602 reference rows" in by_name[
        "unperturbed_reference_in_target_class"
    ]["detail"]


def test_prior_comparisons_and_scope():
    res = _results()
    comparisons = res["prior_comparisons"]
    assert comparisons["round13_cybernetics"]["glider_exact_match"] is True
    assert comparisons["round13_cybernetics"]["car_exact_match"] is True
    assert comparisons["round13_cybernetics"]["glider_per_cell_matches"] == 8
    assert comparisons["round13_cybernetics"]["car_per_cell_matches"] == 7
    assert comparisons["round13_cybernetics"]["committed_glider_outcome_counts"] == {
        "annihilates": 1,
        "spreading": 7,
    }
    assert comparisons["round13_cybernetics"]["committed_car_outcome_counts"] == {
        "annihilates": 1,
        "bounded_other": 6,
    }
    assert comparisons["round14_bench"]["named_construct_glider_match"] is True
    assert comparisons["round14_bench"]["named_construct_car_match"] is True
    assert comparisons["round14_bench"][
        "interface_pair_diff_counts_t0_t84_match"
    ] is True
    assert comparisons["round13_cybernetics"][
        "interface_pair_initial_row_sha256_match"
    ] is True
    assert all(comparisons["round14_org_formalism"]["consistency"].values())
    assert comparisons["round14_panel_org"]["comparison"][
        "panel_candidate_count_still_zero"
    ] is True
    a5 = comparisons["round14_competitive_org"]["comparison"]
    for key in (
        "initial_row_sha256_match",
        "x250_row_sha256_match",
        "recurrence_period_shift_match",
        "single_cell_restored_cells_match",
        "recruitment_q4_cycle_period_shift_match",
        "recruitment_iterated_periods_match",
        "recruitment_iterated_shifts_match",
        "interface_counts_match",
    ):
        assert a5[key] is True, key
    assert a5["single_cell_exact_gauge_counts"]["match"] is True
    assert a5["region_counts"]["match"] is True
    assert a5["position_length_seed_hash_matches"] == 9
    assert a5["iterated_seed_hash_matches"] == 2
    assert res["checks"]["all_passed"] is True
    assert res["checks"]["checks_failures"] == 0
    assert res["checks"]["sections"]["prior_data"]
    labels = res["summary"]["evidence_labels"]
    assert set(labels) == {
        "proved",
        "independently_reproduced",
        "refuted",
        "conjectural_or_open",
    }
    assert any("biological-agency" in x for x in res["limitations"])
    assert "no asymptotic" in res["summary"]["bounded_scope"]


def test_determinism_and_hashes():
    recomputed = _collect()
    text = json.dumps(recomputed, sort_keys=True, indent=2, ensure_ascii=True) + "\n"
    raw = (LANE / "data/results.json").read_bytes()
    assert text.encode("utf-8") == raw
    assert hashlib.sha256(raw).hexdigest() == _manifest()["results_sha256"]
    # A second direct sub-collection of a deterministic section is stable.
    rec1 = experiments.run_recruitment_section(_specs())
    rec2 = experiments.run_recruitment_section(_specs())
    assert json.dumps(rec1, sort_keys=True) == json.dumps(rec2, sort_keys=True)
    base1 = experiments.run_panel_controls()
    base2 = experiments.run_panel_controls()
    assert json.dumps(base1, sort_keys=True) == json.dumps(base2, sort_keys=True)
