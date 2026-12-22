"""Tests for the Round-9 `renorm-geometry` lane."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from experiments.round9_renorm_geometry import core

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round9_renorm_geometry"


def _results():
    return json.loads((BASE / "data/results.json").read_text())


def test_rule_convention_and_affine_rules():
    # Calibration rule convention
    assert core.rule_output(90, 1, 0, 1) == 0
    assert core.rule_output(90, 0, 0, 1) == 1
    assert core.rule_output(102, 0, 1, 1) == 0
    assert core.rule_output(170, 0, 0, 1) == 1
    rules = core.affine_rules()
    assert len(rules) == 16
    assert {r for r, *_ in rules} == {
        0, 15, 51, 60, 85, 90, 102, 105, 150, 153, 165, 170, 195, 204, 240, 255
    }
    counts = {}
    for r in range(256):
        D = core.dependency_offsets(r)
        counts[D] = counts.get(D, 0) + 1
    assert counts[()] == 2
    assert counts[(-1, 0, 1)] == 218


def test_structural_cone_formulas():
    for r in range(256):
        D = core.dependency_offsets(r)
        for T in range(0, 5):
            offs = core.structural_cone_offsets(r, T)
            if not D:
                assert offs == ({0} if T == 0 else set())
            else:
                assert min(offs) == T * min(D)
                assert max(offs) == T * max(D)
                assert core.span_of_offsets(offs) == T * (max(D) - min(D))


def test_additive_support_formula_and_cancellation():
    co90 = core.affine_coeffs(90)
    co150 = core.affine_coeffs(150)
    co102 = core.affine_coeffs(102)
    co170 = core.affine_coeffs(170)
    assert core.additive_support(co90, 2) == {-2, 2}
    assert core.additive_support(co90, 4) == {-4, 4}
    assert core.additive_support(co150, 3) == {-3, -2, 0, 2, 3}
    assert core.additive_support(co102, 2) == {0, 2}
    assert core.additive_support(co170, 5) == {5}
    # Frobenius doubling and direct convolution agree; span equals structural
    for r, a, b, c, e in core.affine_rules():
        co = (a, b, c, e)
        base = core.additive_support(co, 1)
        for T in range(0, 13):
            got = core.additive_support(co, T)
            assert got == core.additive_support_direct(co, T)
            assert got.issubset(core.structural_cone_offsets(r, T))
            assert core.span_of_offsets(got) == core.span_of_offsets(
                core.structural_cone_offsets(r, T)
            )
        for k in range(0, 4):
            assert core.additive_support(co, 1 << k) == {d << k for d in base}


def test_boundary_influence_exact_vs_structural():
    # Rule 90, w=4, T=2, site 1: exact drops initial x_1
    res = core.exact_influence_small(90, 4, 2)
    assert res["initial_vars"][1] == [3]
    assert res["boundary_vars"][1] == [4]  # bL(0)
    st = core.structural_source_map(90, 6, 2)
    li = core.linear_source_map(core.affine_coeffs(90), 6, 2)
    # witness w=6 site 1
    assert set(li[1]) == {("bL", 0), ("init", 3)}
    assert set(li[1]).issubset(st[1])
    assert ("init", 1) in st[1]
    # boundary depth: rule 90 two-sided; rule 102/170 a=0 no left influence
    assert core.boundary_to_site_depth(90, 8, 3, "L") == 2
    assert core.boundary_to_site_depth(102, 8, 3, "L") == -1
    assert core.boundary_to_site_depth(102, 8, 3, "R") == 2
    assert core.boundary_to_site_depth(170, 8, 3, "L") == -1
    assert core.boundary_to_site_depth(170, 8, 3, "R") == 2


def test_exact_influence_small_matches_linear_for_affine():
    for r, a, b, c, e in core.affine_rules():
        co = (a, b, c, e)
        for w, T in ((4, 2), (5, 2), (4, 3)):
            ex = core.exact_influence_small(r, w, T)
            li = core.linear_source_map(co, w, T)
            for i in range(w):
                sv = set()
                for src in li[i]:
                    if src[0] == "init":
                        sv.add(src[1])
                    elif src[0] == "bL":
                        sv.add(w + 2 * src[1])
                    else:
                        sv.add(w + 2 * src[1] + 1)
                assert sv == set(ex["per_site_vars"][i])


def test_min_coarsening_theorem_and_witnesses():
    # Rule 12 w=4 blockwise: lumpable but not descend
    pi = [0, 0, 1, 2, 0, 0, 1, 2, 3, 3, 4, 5, 6, 6, 7, 8]
    out = core.coarsening_comparison(core.block_transducer(12, 4), pi)
    assert out is not None
    assert out["m_min"] == 6 and out["m_cgmin"] == 3
    assert out["coarse_states"] == 9
    assert out["descends"] is False
    assert out["commutes"] is False
    assert out["m_cgmin"] <= out["m_min"]
    # Rule 60 w=3: descends, coarse output merge causes |A| > m_cgmin
    out2 = core.coarsening_comparison(core.block_transducer(60, 3), (0, 1, 2, 3, 0, 1, 2, 3))
    assert out2 is not None
    assert out2["descends"] is True and out2["reflecting"] is False
    assert out2["m_min"] == 8 and out2["m_cgmin"] == 2 and out2["coarse_states"] == 4
    # Rule 0 w=4 output partition: descends and reflects
    pi3 = (0, 1, 0, 1, 0, 1, 0, 1, 2, 3, 2, 3, 2, 3, 2, 3)
    out3 = core.coarsening_comparison(core.block_transducer(0, 4), pi3)
    assert out3 is not None
    assert out3["descends"] and out3["reflecting"] and out3["commutes"]
    assert out3["m_min"] == out3["m_cgmin"] == out3["coarse_states"] == 4
    # Rule 3 w=3 read-x0: descends but strict state collapse
    pi4 = (0, 1, 0, 1, 0, 1, 0, 1)
    out4 = core.coarsening_comparison(core.block_transducer(3, 3), pi4)
    assert out4 is not None
    assert out4["descends"] is True and out4["reflecting"] is False
    assert out4["m_min"] == 7 and out4["m_cgmin"] == 2


def test_scan_counts_match_committed_results():
    res = _results()
    sec = res["section_min_coarsening"]
    # recompute the small w=2 scan exactly
    stats = {
        "cases": 0, "descends": 0, "not_descends": 0, "reflecting": 0, "commutes": 0,
        "strict": 0, "viol": 0,
    }
    for rule in range(256):
        m = core.block_transducer(rule, 2)
        for pi in core.all_partitions(4):
            out = core.coarsening_comparison(m, pi)
            if out is None:
                continue
            stats["cases"] += 1
            stats["descends"] += int(out["descends"])
            stats["not_descends"] += int(not out["descends"])
            stats["reflecting"] += int(out["reflecting"])
            stats["commutes"] += int(out["commutes"])
            stats["strict"] += int(out["descends"] and out["m_cgmin"] < out["m_min"])
            stats["viol"] += int(out["m_cgmin"] > out["m_min"])
    w2 = sec["scan_w2_all_partitions_all_rules"]["stats"]
    assert stats["cases"] == w2["cases_checked"] == 814
    assert stats["descends"] == w2["descends"] == 814
    assert stats["commutes"] == w2["commutes"] == 256
    assert stats["strict"] == w2["strict_reduction_when_descends"] == 558
    assert stats["viol"] == w2["state_count_violations"] == 0
    # committed witness spot checks
    named = sec["named_witnesses"]
    assert named["rule12_w4_blockwise"]["m_min"] == 6
    assert named["rule60_w3_ignores_x2"]["m_cgmin"] == 2
    assert named["rule0_w4_output_partition"]["commutes"] is True
    # scan tables
    assert sec["scan_w3_all_partitions_merged_rules"]["stats"]["cases_checked"] == 17654
    assert sec["scan_w3_all_partitions_merged_rules"]["stats"]["not_descends"] == 15708
    assert sec["scan_w4_blockwise_2x2_all_rules"]["stats"]["cases_checked"] == 598
    # linear scan counts
    lin = res["section_linear_coarsening"]["scan"]
    assert lin["cases"] == 7312
    assert lin["lumpable"] == 2016
    assert lin["not_descends"] == 1768
    assert lin["commutes"] == 48
    assert lin["commutes_with_nontrivial_kernel"] == 12
    assert lin["strict_reduction"] == 1888
    assert lin["state_dim_violations"] == 0


def test_linear_coarse_graining_algebra():
    # persistent additive observability ranks
    for r, a, b, c, e in core.affine_rules():
        for w in (2, 3, 4, 5):
            r_micro = len(
                core.observable_rowspace(core.linear_A(r, w), core.linear_output_rows(w), w)
            )
            expected = min(w, 2) if (a == 0 and c == 0) else w
            assert r_micro == expected
    # Rule 0, w=3, K={0,2} commutes; K={0,1} lumpable not descends
    res = core.linear_coarsening_rowspace(0, 3, [0, 2])
    assert res["lumpable"] and res["descends"] and res["reflecting"] and res["commutes"]
    assert res["r_micro"] == res["r_coarse"] == 2
    res2 = core.linear_coarsening_rowspace(0, 3, [0, 1])
    assert res2["lumpable"] and not res2["descends"] and not res2["commutes"]
    # Rule 90, w=3, K=span{101} = {0,5}: lumpable, descends, strict reduction
    res3 = core.linear_coarsening_rowspace(90, 3, [0, 5])
    assert res3["lumpable"] and res3["descends"] and not res3["reflecting"]
    assert res3["r_micro"] == 3 and res3["r_coarse"] == 1


def test_frobenius_decimation_identity_and_wrap_collision():
    for r, a, b, c, e in core.affine_rules():
        for k in range(0, 4):
            chk = core.frobenius_check(r, 17, k)
            assert chk["failures"] == 0
    # wrap collision N=8, k=3, T=8: rule 90 zero, rule 150 identity on ring
    chk90 = core.frobenius_check(90, 8, 3)
    assert chk90["failures"] == 0
    x = [1, 0, 1, 1, 0, 0, 1, 0]
    lin90 = sum(
        core.rule_output_for_linear(1, 0, 1, l, cc, h) << (4 * l + 2 * cc + h)
        for l in (0, 1)
        for cc in (0, 1)
        for h in (0, 1)
    )
    y = x
    for _ in range(8):
        y = core.apply_rule_ring(lin90, y)
    assert y == [0] * 8
    lin150 = sum(
        core.rule_output_for_linear(1, 1, 1, l, cc, h) << (4 * l + 2 * cc + h)
        for l in (0, 1)
        for cc in (0, 1)
        for h in (0, 1)
    )
    y = x
    for _ in range(8):
        y = core.apply_rule_ring(lin150, y)
    assert y == x


def test_distance_distortion_and_cone_radius():
    d2 = core.distance_distortion(8, 2)
    assert d2["max_additive_deviation"] == 1
    d4 = core.distance_distortion(8, 4)
    assert d4["max_additive_deviation"] == 3
    for b in (1, 2, 4, 8):
        for tau in (1, 2, 4, 8):
            span = max(4, tau // b + 2)
            assert core.coarse_cone_radius(b, tau, span_blocks=span) == -(-tau // b)
    # aligned spacetime rescaling preserves speed 1
    for b in (2, 4, 8):
        assert core.coarse_cone_radius(b, b, span_blocks=4) == 1


def test_cut_local_patterns_bulk_and_witnesses():
    r90_t1 = core.cut_local_patterns(90, 5, 1)
    assert r90_t1["translation_classes"] == [[1], [2, 3], [4]]
    assert r90_t1["dihedral_classes"] == [[1, 4], [2, 3]]
    assert r90_t1["bulk_cuts"] == [2, 3]
    r90_t2 = core.cut_local_patterns(90, 5, 2)
    assert r90_t2["translation_classes"] == [[1], [2], [3], [4]]
    assert r90_t2["dihedral_classes"] == [[1, 4], [2, 3]]
    r102 = core.cut_local_patterns(102, 5, 2)
    assert r102["translation_classes"] == [[1, 2], [3], [4]]
    assert r102["dihedral_classes"] == [[1, 2], [3], [4]]
    r170 = core.cut_local_patterns(170, 5, 1)
    assert r170["translation_classes"] == [[1, 2, 3], [4]]
    # bulk cuts form one class and match the aligned [-T, T+1] offsets
    res = _results()
    for key, summ in res["section_natural_cuts"]["local_horizon_T"]["summary"].items():
        assert summ["bulk_single_class_failures"] == 0
        assert summ["affine_rules_exact_vs_structural_differ"] == 0
    # rule 90 w=5 T=1: bulk pattern offsets are exactly [-1, 2]
    pats = r90_t1["patterns"]
    assert pats[2] == pats[3] == ([-1, 0, 1, 2], [], [])


def test_subblock_isomorphism_classes_negative_result():
    # Only the a=c=0 family has equivalent interior cuts at w=5
    for r in range(256):
        res = core.cut_subblock_isomorphism_classes(r, 5)
        if r in (0, 51, 204, 255):
            assert res["equivalence_classes"] == [[1], [2, 3], [4]]
        else:
            assert res["num_classes"] == 4
    assert core.cut_subblock_isomorphism_classes(90, 5)["subblock_min_states"] == {
        1: 2, 2: 4, 3: 8, 4: 16
    }
    assert core.cut_subblock_isomorphism_classes(0, 5)["subblock_min_states"] == {
        1: 2, 2: 4, 3: 4, 4: 4
    }


def test_claims_header_and_manifest_hashes():
    # claims ledger header must be exact and rows carry owner/round
    with (BASE / "claims.tsv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    assert rows[0] == [
        "id", "claim", "status", "evidence", "source", "assumptions",
        "strongest_objection", "owner", "round",
    ]
    assert len(rows) >= 10
    for row in rows[1:]:
        assert len(row) == 9
        assert row[7] == "round9-renorm-geometry"
        assert row[8] == "9"
        assert row[2] in {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    # results + manifest hashes
    res_path = BASE / "data/results.json"
    man = json.loads((BASE / "manifest.json").read_text())
    assert man["lane"] == "round9_renorm_geometry"
    assert man["results_file"] == "data/results.json"
    assert man["results_sha256"] == hashlib.sha256(res_path.read_bytes()).hexdigest()
    for rel, want in man["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want
    # results key structure sanity
    res = _results()
    for key in (
        "section_rule_sensitivity",
        "section_structural_cones",
        "section_additive_cones",
        "section_boundary_influence",
        "section_min_coarsening",
        "section_linear_coarsening",
        "section_frobenius",
        "section_distance_speed",
        "section_natural_cuts",
    ):
        assert key in res
    assert res["section_frobenius"]["operator_identity"]["failures"] == 0
    assert res["section_structural_cones"]["span_formula_failures"] == 0
    assert res["section_additive_cones"]["frobenius_doubling_failures"] == 0
