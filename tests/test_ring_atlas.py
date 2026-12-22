"""Tests for lane 5 finite ring atlas (exact small checks + data manifest)."""

import gzip
import hashlib
import json
from pathlib import Path

import numpy as np

from experiments.ring_atlas.atlas import balanced_sizes, run_case, stable_hash_json
from experiments.ring_atlas.classical import (
    classical_stats_affine,
    classical_stats_from_table,
)
from experiments.ring_atlas.gf2 import (
    factor_degrees,
    factor_poly,
    gf2_rank,
    poly_gcd,
    poly_mul,
    ring_pow,
)
from experiments.ring_atlas.matching import (
    output_dihedral_map_relation,
    output_dihedral_profile_match,
    run_staged_matching,
)
from experiments.ring_atlas.rules import (
    AFFINE_RULES,
    LINEAR_RULES,
    SCREEN_RULES,
    affine_operator,
    affine_params,
    apply_rows,
    evolve_single,
    evolve_tables,
    one_step_poly,
    poly_rows,
    rule_kind,
    shift_poly_record,
    time_poly,
)
from experiments.ring_atlas.tensors import (
    finer_port_profile,
    flatten_cut_profile,
    linear_cut_log2_rank,
    linear_graph_code_basis,
    make_blocks,
    party_coords,
    rank_bareiss,
    stabilizer_counts,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "experiments" / "ring_atlas" / "data"


def test_rule_convention_and_classes():
    for r in (90, 102, 170, 204, 150, 0, 30, 110):
        assert r in SCREEN_RULES
    p90 = affine_params(90)
    assert p90 == {"a": 1, "b": 0, "d": 1, "e": 0}
    assert affine_params(102) == {"a": 0, "b": 1, "d": 1, "e": 0}
    assert affine_params(170) == {"a": 0, "b": 0, "d": 1, "e": 0}
    assert affine_params(204) == {"a": 0, "b": 1, "d": 0, "e": 0}
    assert affine_params(30) is None
    assert affine_params(110) is None
    assert len(LINEAR_RULES) == 8
    assert len(AFFINE_RULES) == 16
    # Rule 90: y_i = x_{i-1} XOR x_{i+1}
    assert evolve_single((1, 0, 1), 90, 1) == (1, 0, 1)
    # Rule 170: y_i = x_{i+1}
    assert evolve_single((1, 0, 0), 170, 1) == (0, 0, 1)


def test_affine_operator_matches_direct_evolution():
    for n in (1, 2, 3, 6):
        tabs = evolve_tables(90, n, n)
        for r in AFFINE_RULES:
            tabs_r = evolve_tables(r, n, n)
            for t in range(0, n + 1):
                rows, shift = affine_operator(r, n, t)
                for x in range(1 << n):
                    y = apply_rows(rows, x) ^ shift
                    assert y == int(tabs_r[t][x])


def test_ring_polynomial_matches_evolution_and_gcd_rank():
    for n in (1, 2, 3, 6, 9):
        for r in LINEAR_RULES:
            tabs = evolve_tables(r, n, n)
            for t in range(0, n + 1):
                q, pop = time_poly(r, n, t)
                assert pop == bin(t).count("1")
                rows = poly_rows(q, n)
                assert gf2_rank(rows) == len(set(int(v) for v in tabs[t])).bit_length() - 1
                modulus = (1 << n) | 1
                g = poly_gcd(q, modulus)
                deg = g.bit_length() - 1 if g else 0
                assert n - deg == gf2_rank(rows)


def test_factorization_product_and_known_degrees():
    for n in range(1, 13):
        f = (1 << n) | 1
        fac = factor_poly(f, seed=20241222)
        prod = 1
        mult_sum_deg = 0
        for p, m in fac:
            for _ in range(m):
                prod = poly_mul(prod, p)
            mult_sum_deg += (p.bit_length() - 1) * m
        assert prod == f
        assert mult_sum_deg == n
    assert factor_degrees((1 << 3) | 1) == [(1, 1), (2, 1)]
    assert factor_degrees((1 << 6) | 1) == [(1, 2), (2, 2)]
    assert factor_degrees((1 << 9) | 1) == [(1, 1), (2, 1), (6, 1)]
    assert factor_degrees((1 << 12) | 1) == [(1, 4), (2, 4)]


def test_party_cuts_and_stabilizer_calibration_n3():
    sizes = (1, 1, 1)
    inb, outb = make_blocks(3, sizes, 0, 0)
    rows = {}
    for r in (90, 102, 150, 170, 204, 0, 30, 110):
        rows[r] = run_case(r, 3, 1, sizes, max_exact_active=64)
    for r in (90, 102, 150, 170, 30, 110):
        assert [p["rank"] for p in rows[r]["party_cuts"]] == [4, 4, 4]
        for p in rows[r]["party_cuts"]:
            assert p["rank_evidence"] in (
                "exact_rational_bareiss_integer_gram",
                "exact_linear_code_projection_formula",
            )
            assert p["log2_rank_exact"] == 2
            assert p["rank_exact_rational"] == 4
            if r != 110:
                assert p["spectrum"]["flat"] is True
                assert np.allclose(
                    p["spectrum"]["normalized_squared_spectrum"], [0.25] * 4
                )
    assert rows[110]["party_cuts"][0]["spectrum"]["flat"] is False
    # MPO baseline for N=3.
    for r in (90, 102, 30, 110):
        assert rows[r]["mpo"]["bond_dimensions"] == [4, 4]
    # Stabilizer counts: Rule 90 = two GHZ bits; 102/170 = one EPR per edge.
    assert rows[90]["stabilizer"]["g"] == 2
    assert rows[90]["stabilizer"]["e_AB"] == 0
    for r in (102, 150, 170):
        if r == 150:
            assert rows[r]["stabilizer"]["g"] == 2
        else:
            assert rows[r]["stabilizer"]["g"] == 0
            assert (
                rows[r]["stabilizer"]["e_AB"],
                rows[r]["stabilizer"]["e_BC"],
                rows[r]["stabilizer"]["e_CA"],
            ) == (1, 1, 1)
    assert rows[204]["stabilizer"]["g"] == 0
    assert rows[0]["stabilizer"]["g"] == 0
    assert rows[204]["cost_interval"]["exact"] is True
    assert rows[90]["cost_interval"]["lower"] == 4
    assert rows[90]["cost_interval"]["upper"] == 4
    assert rows[102]["cost_interval"]["lower"] == 4
    assert rows[102]["cost_interval"]["upper"] == 8
    assert rows[30]["stabilizer"]["defined"] is False


def test_linear_formula_matches_exact_gram_and_classical_table():
    for n in (3, 6):
        sizes = balanced_sizes(n)
        for offset, ref in ((0, 0), (1, 0), (0, 1)):
            if offset >= n:
                continue
            inb, outb = make_blocks(n, sizes, offset, ref)
            for r in (90, 102, 170, 204, 60):
                tabs = evolve_tables(r, n, n)
                for t in (1, min(2, n), n):
                    ys = tabs[t]
                    f_rows, _ = affine_operator(r, n, t)
                    c_rows = linear_graph_code_basis(f_rows, n)
                    for p in range(3):
                        coords = party_coords(inb, outb, p, n)
                        s = linear_cut_log2_rank(f_rows, n, coords, c_rows=c_rows)
                        prof = flatten_cut_profile(
                            ys, n, coords, exact=True, compute_spectrum=True
                        )
                        assert prof["rank"] == 1 << s
                        if 1 << s <= 64:
                            vals = prof["spectrum"]["normalized_squared_spectrum"]
                            assert len(vals) == 1 << s
                            assert max(abs(v - 1.0 / (1 << s)) for v in vals) < 1e-7
                    # Classical exact affine stats agree with table enumeration.
                    ca = classical_stats_affine(f_rows, n, inb, outb)
                    ct = classical_stats_from_table(ys, n, inb, outb)
                    assert ca["image_size"] == ct["image_size"]
                    assert abs(
                        ca["output_entropy_bits"] - ct["output_entropy_bits"]
                    ) < 1e-9
                    for label in ("A", "B", "C", "AB", "AC", "BC", "ABC"):
                        assert abs(
                            ca["output_subset_entropies"][label]
                            - ct["output_subset_entropies"][label]
                        ) < 1e-9
                        assert abs(
                            ca["party_subset_entropies"][label]
                            - ct["party_subset_entropies"][label]
                        ) < 1e-9


def test_stabilizer_scaling_and_frame_ablation():
    # N=3t powers of two: Rule 90 g=2t, Rule 102 e=t per edge, log2 cuts=2t.
    for t in (1, 2):
        n = 3 * t
        sizes = balanced_sizes(n)
        for rule, expected_g, expected_e in ((90, 2 * t, 0), (102, 0, t)):
            f_rows, _ = affine_operator(rule, n, t)
            inb, outb = make_blocks(n, sizes, 0, 0)
            c_rows = linear_graph_code_basis(f_rows, n)
            stab = stabilizer_counts(f_rows, n, inb, outb, c_rows=c_rows)
            assert stab["g"] == expected_g
            assert stab["e_AB"] == stab["e_BC"] == stab["e_CA"] == expected_e
            assert stab["local_schmidt_log2_ranks"] == [2 * t, 2 * t, 2 * t]
    # Rule 170 output offset 2 aligns y_{i-1} with x_i, making the tensor
    # a product of local pairs (party cut rank 1).
    row170 = run_case(170, 3, 1, (1, 1, 1), offset=2, reflection=0)
    assert [p["rank"] for p in row170["party_cuts"]] == [1, 1, 1]
    assert row170["stabilizer"]["g"] == 0
    assert (
        row170["stabilizer"]["e_AB"],
        row170["stabilizer"]["e_BC"],
        row170["stabilizer"]["e_CA"],
    ) == (0, 0, 0)


def test_mp0_and_finer_port_rule90_vs_rule102():
    sizes = (1, 1, 1)
    inb, outb = make_blocks(3, sizes, 0, 0)
    ys90 = evolve_tables(90, 3, 1)[1]
    ys102 = evolve_tables(102, 3, 1)[1]
    p90 = finer_port_profile(
        ys90, 3, inb, outb, affine=False, full=True, exact=True
    )
    p102 = finer_port_profile(
        ys102, 3, inb, outb, affine=False, full=True, exact=True
    )
    assert p90["full_bipartition_enumeration"] is True
    assert p90["num_cuts"] == 31
    d90 = {c["mask"]: c["rank"] for c in p90["cuts"]}
    d102 = {c["mask"]: c["rank"] for c in p102["cuts"]}
    # mask 0xb = {x0,x1,y0}: Rule 90 rank 8, Rule 102 rank 4.
    assert d90["0xb"] == 8
    assert d102["0xb"] == 4
    # The party-cut profiles alone are identical.
    r90 = run_case(90, 3, 1, sizes)
    r102 = run_case(102, 3, 1, sizes)
    assert [p["rank"] for p in r90["party_cuts"]] == [p["rank"] for p in r102["party_cuts"]]
    assert r90["classical"]["image_size"] == r102["classical"]["image_size"] == 4
    assert r90["classical"]["output_entropy_bits"] == r102["classical"]["output_entropy_bits"] == 2.0
    # Zero-cost output translation/reflection collapses the pair.
    rel = output_dihedral_map_relation(90, 102, 3, 1)
    assert rel["found"] is True
    match = output_dihedral_profile_match(90, 102, 3, 1, sizes, full_finer=True)
    assert match["matched"] is True


def test_named_matched_pair_and_staged_matching_small():
    # Full staged matching on N=3, t=1 only (fast).
    rows = []
    for r in range(256):
        rows.append(run_case(r, 3, 1, (1, 1, 1), max_exact_active=64, mpo_max_exact_active=64))
    # Keep only fixed-frame equal-block rows (already true); run per context.
    from experiments.ring_atlas.matching import analyze_candidate_context

    rep = analyze_candidate_context(rows, full_finer=True)
    assert rep["stage3_matching_pairs"] > 0
    assert rep["stage3_matching_pairs"] < rep["stage1_matching_pairs"]
    assert rep["smallest_stage4_separation"] is not None
    assert rep["smallest_stage4_separation"]["N"] == 3


def test_data_manifest_and_calibration_pair_file():
    manifest = json.loads((DATA / "manifest.json").read_text())
    assert manifest["seed"] == 20241222
    assert manifest["parameters"]["screen_rules"] == list(SCREEN_RULES)
    assert "detailed_cases.jsonl.gz" in manifest["files"]
    assert "enumeration_256.jsonl.gz" in manifest["files"]
    assert "linear_scaling.jsonl.gz" in manifest["files"]
    assert "matched_pairs.json" in manifest["files"]
    for name, meta in manifest["files"].items():
        path = DATA / name
        assert path.exists()
        h = hashlib.sha256(path.read_bytes()).hexdigest()
        assert h == meta["sha256"], f"hash mismatch for {name}"
    matched = json.loads((DATA / "matched_pairs.json").read_text())
    pair = matched["named_pairs"]["calibration_rule90_rule102_N3_t1"]
    assert pair["party_spectra_identical"] is True
    assert pair["classical_key_equal"] is True
    assert pair["stabilizer_rule1"] == [2, 0, 0, 0]
    assert pair["stabilizer_rule2"] == [0, 1, 1, 1]
    assert pair["first_additional_separating_statistic"] == "stabilizer_normal_form_g_e"
    assert pair["finer_port_first_differing_cut"]["rank1"] == 8
    assert pair["finer_port_first_differing_cut"]["rank2"] == 4
    assert pair["output_dihedral_map_relation"]["found"] is True
    assert pair["output_dihedral_finer_profile_match"]["matched"] is True
    assert len(pair["output_frame_equivalence_rows"]) >= 1


def test_enumeration_data_coverage_and_labels():
    rows = []
    with gzip.open(DATA / "enumeration_256.jsonl.gz", "rt") as fh:
        for line in fh:
            rows.append(json.loads(line))
    assert len(rows) == 4608
    assert {r["rule"] for r in rows} == set(range(256))
    assert {r["N"] for r in rows} == {3, 6, 9}
    # Every (N,t) context has all 256 rules and t=1..N.
    from collections import Counter

    counts = Counter((r["N"], r["t"]) for r in rows)
    assert len(counts) == 3 + 6 + 9
    assert set(counts.values()) == {256}
    # No silent exact promotion: modular/ numerical evidence labels remain.
    labels = set()
    for r in rows:
        for p in r["party_cuts"]:
            labels.add(p["rank_evidence"])
            if p.get("spectrum"):
                labels.add(p["spectrum"].get("spectrum_evidence"))
        for cut in r["mpo"].get("cuts", []):
            labels.add(cut["rank_evidence"])
    assert any("exact" in x for x in labels if x)
    assert any("modular_lower_bound" in x for x in labels if x)
    assert any("numerical" in x for x in labels if x)
    # Key calibration row from data.
    row102 = next(
        r for r in rows if r["rule"] == 102 and r["N"] == 3 and r["t"] == 1
    )
    assert row102["stabilizer"]["g"] == 0
    assert row102["cost_interval"]["lower"] == 4
    assert row102["cost_interval"]["upper"] == 8


def test_linear_scaling_data_sparse_memory_and_shift_factors():
    rows = []
    with gzip.open(DATA / "linear_scaling.jsonl.gz", "rt") as fh:
        for line in fh:
            rows.append(json.loads(line))
    assert len(rows) > 100
    assert max(r["N"] for r in rows) == 48
    for r in rows:
        assert r["method"]["table_enumerated"] is False
        assert r["memory"]["max_active_gram_bytes"] == 0
        assert r["shift_poly"]["defined"] is True
        # Factorization product reconstructs z^N + 1.
        fac = r["shift_poly"]["modulus_factors"]
        assert sum(f["degree"] * f["multiplicity"] for f in fac) == r["N"]
    row = next(
        r
        for r in rows
        if r["rule"] == 90
        and r["N"] == 12
        and r["t"] == 4
        and r["output_offset"] == 0
        and r["output_reflection"] == 0
    )
    assert [p["log2_rank_exact"] for p in row["party_cuts"]] == [8, 8, 8]
    assert row["stabilizer"]["g"] == 8
    assert row["cost_interval"]["exact"] is True
    assert row["cost_interval"]["lower"] == 256
    row102 = next(
        r
        for r in rows
        if r["rule"] == 102
        and r["N"] == 12
        and r["t"] == 4
        and r["output_offset"] == 0
        and r["output_reflection"] == 0
    )
    assert row102["stabilizer"]["g"] == 0
    assert (
        row102["stabilizer"]["e_AB"],
        row102["stabilizer"]["e_BC"],
        row102["stabilizer"]["e_CA"],
    ) == (4, 4, 4)
