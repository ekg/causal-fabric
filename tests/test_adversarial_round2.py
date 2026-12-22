"""Round-2 adversarial checks of integrated witnesses from lanes 6,7,8,10.

All checks are independently derived from definitions; no other lane module or
seed.py is imported.  Exact ranks/Gram charpolys/GF(2) counts are exact;
log2 prices are explicitly float comparisons.
"""

from collections import Counter
from fractions import Fraction
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.adversarial import round2 as r2  # noqa: E402


# ---------------------------------------------------------------------------
# Lane 6: rules 1 vs 50 at w=2, h=1


def test_lane6_rules_1_vs_50_chosen_and_split_cuts():
    p1 = r2.lane6_profile(1)
    p50 = r2.lane6_profile(50)
    chosen = ("left_wall", "right_wall", "time_faces_together")
    assert [p1["ranks"][k] for k in chosen] == [3, 3, 7]
    assert [p50["ranks"][k] for k in chosen] == [3, 3, 7]
    assert p1["ranks"]["left_wall+bottom"] == 4
    assert p50["ranks"]["left_wall+bottom"] == 5
    assert p1["ranks"]["left_wall+top"] == 4
    assert p50["ranks"]["left_wall+top"] == 5
    # Single-party cuts and the other pair cut agree.
    for key in ("left_wall", "right_wall", "bottom", "top", "left_wall+right_wall"):
        assert p1["ranks"][key] == p50["ranks"][key]

    seven_keys = (
        "left_wall",
        "right_wall",
        "bottom",
        "top",
        "left_wall+right_wall",
        "left_wall+bottom",
        "left_wall+top",
    )
    multiset1 = sorted(p1["ranks"][k] for k in seven_keys)
    multiset50 = sorted(p50["ranks"][k] for k in seven_keys)
    # Different all-cut multiset: no party permutation + local invertibles can identify them.
    assert multiset1 == [3, 3, 4, 4, 4, 4, 7]
    assert multiset50 == [3, 3, 4, 4, 5, 5, 7]
    assert multiset1 != multiset50

    # Conventional one-step output distribution/entropy also does not separate them.
    assert p1["output_image_size"] == p50["output_image_size"] == 7
    assert p1["output_multiplicities"] == p50["output_multiplicities"]
    assert p1["output_entropy_bits"] == p50["output_entropy_bits"] == 2.5
    # The local rule truth tables differ trivially (popcount 1 vs 3).
    assert p1["truth_table_popcount"] == 1
    assert p50["truth_table_popcount"] == 3


# ---------------------------------------------------------------------------
# Lane 7: Rule 15 vs Rule 30 passive witness; dim-6 greedy strict witness


def test_lane7_rule15_vs_rule30_passive_sensors_and_static_profile():
    for rule in (15, 30):
        profiles = r2.nonlinear_party_cut_profiles(rule)
        assert len(profiles) == 3
        for profile in profiles:
            assert profile["rank"] == 4
            assert profile["log2_rank"] == 2.0
            assert profile["flat"] is True
            assert profile["normalized_squared_value"] == Fraction(1, 4)
            assert profile["multiplicity"] == 4

    ps15 = r2.passive_sensor_search(15, 3, 2)
    ps30 = r2.passive_sensor_search(30, 3, 2)
    assert ps15["exact_min_sensors"] == 1
    assert ps15["optimal_sensor_masks"] == [1, 2, 4]
    assert ps30["exact_min_sensors"] == 2
    assert ps30["optimal_sensor_masks"] == [3, 5, 6]
    assert ps15["full_sensor_entropy_bits"] == 3.0
    assert ps30["full_sensor_entropy_bits"] == 3.0
    assert ps15["mask_classes"][1] == 8
    assert ps30["mask_classes"][1] == 7
    # Individual observations cost 3 for both (brute-force over cell-time bits).
    assert r2.individual_observation_min(15, 3, 2)[0] == 3
    assert r2.individual_observation_min(30, 3, 2)[0] == 3

    # Adversarial correction: Rule 15 is affine linear (1 xor left), not nonlinear.
    aff15 = r2.affine_coeffs(15)
    aff30 = r2.affine_coeffs(30)
    assert aff15 == (True, 1, 0, 0, 1)
    assert r2.homogeneous_linear_coeffs(15) is None  # lane-7 helper's notion
    assert aff30 == (False, 1, 1, 1, 0)
    # Conventional dynamics separates them: Rule 15 is a bijection; Rule 30 is not.
    table15 = [r2.apply_rule_ring(15, 3, x) for x in range(8)]
    table30 = [r2.apply_rule_ring(30, 3, x) for x in range(8)]
    assert len(set(table15)) == 8
    assert len(set(table30)) == 5
    assert Counter(table15).most_common(1)[0][1] == 1
    assert sorted(Counter(table30).values()) == [1, 1, 1, 2, 3]
    # Rule 15's support is an affine coset, hence a stabilizer graph state with
    # linear-part BFM counts; Rule 30's support is not affine.
    assert r2.support_is_affine(r2.nonlinear_graph_entries(15), 6) is True
    assert r2.support_is_affine(r2.nonlinear_graph_entries(30), 6) is False
    assert r2.rule15_stabilizer_profile() == {
        "g": 0,
        "e": (1, 1, 1),
        "s": (2, 2, 2),
    }


def test_lane7_dim6_greedy_strict_witness():
    w = r2.dim6_greedy_witness_check()
    assert w["trace_dims"] == [4, 3, 3]
    assert w["trace_spans_match_expected"] == [True, True, True]
    assert w["exact_grouped_cost"] == 2
    assert w["exact_optimal_subsets"] == [[1, 2]]
    assert w["greedy_chosen"] == [0, 1, 2]
    assert w["greedy_cost"] == 3
    assert w["strict_first_pick_margin"] is True
    assert w["observability_rank"] == 6
    assert w["individual_observation_min"] == 6
    # V0+V1 and V0+V2 each rank 5, V1+V2 rank 6.
    assert w["subset_ranks"] == {1: 4, 2: 3, 3: 5, 4: 3, 5: 5, 6: 6, 7: 6}
    assert w["traces"][0] == [9, 19, 25, 11]
    assert w["traces"][1] == [4, 1, 3, 1]
    assert w["traces"][2] == [32, 8, 16, 24]


# ---------------------------------------------------------------------------
# Lane 8: T1/T2 equal-summary gluing witness and parity-neighbor cuts


def test_lane8_T1_T2_summary_tangle_and_sloc():
    t1_amps = (0, 0, 1, 1, 1, 1, 0, 2)
    t2_amps = (0, 1, 1, 0, 1, 0, 2, 1)
    s1 = r2.party_summary3(r2.tensor_from_amps3(t1_amps))
    s2 = r2.party_summary3(r2.tensor_from_amps3(t2_amps))
    for summary in (s1, s2):
        assert len(summary) == 3
        for party in summary:
            assert party["rank"] == 2
            assert party["norm2"] == 8
            assert party["charpoly"] == ["1", "-8", "8"]
    # Exact normalized party spectrum is non-dyadic: roots of lambda^2-8lambda+8.
    # Discriminant 32 is not a square, so neither tensor is a stabilizer state.
    disc = 8 * 8 - 4 * 8
    assert disc == 32 and int(math.isqrt(disc)) ** 2 != disc

    assert r2.tangle_raw(t1_amps) == 0
    assert r2.tangle_raw(t2_amps) == 32
    assert r2.tangle_normalized(t1_amps) == Fraction(0)
    assert r2.tangle_normalized(t2_amps) == Fraction(1, 2)
    # Zero vs nonzero 3-tangle is SLOCC-invariant: W vs GHZ, no local invertible map.
    assert r2.tangle_raw(t1_amps) == 0 and r2.tangle_raw(t2_amps) != 0


def test_lane8_parity_and_copy_neighbor_cuts():
    parity = r2.lane8_gluing_comparison("parity")
    expected_parity = {
        "A": (2, ["1", "-16", "32"], True),
        "B": (2, ["1", "-16", "32"], True),
        "D": (2, ["1", "-16", "48"], True),
        "E": (2, ["1", "-16", "48"], True),
        "AB": (2, ["1", "-16", "32", "0", "0"], True),
        "AD": (3, ["1", "-16", "64", "-64", "0"], False),
        "AE": (3, ["1", "-16", "64", "-64", "0"], False),
    }
    for label, (rank1, cp1, same_flag) in expected_parity.items():
        row = parity[label]
        assert row["T1"]["rank"] == rank1
        assert row["T1"]["charpoly"] == cp1
        assert row["same"] is same_flag
    assert parity["AD"]["T2"]["rank"] == 4
    assert parity["AD"]["T2"]["charpoly"] == ["1", "-16", "56", "-64", "16"]
    assert parity["AE"]["T2"]["rank"] == 4
    assert parity["AE"]["T2"]["charpoly"] == ["1", "-16", "56", "-64", "16"]
    for label in ("A", "B", "D", "E", "AB"):
        assert parity[label]["T1"] == parity[label]["T2"]

    copy_cmp = r2.lane8_gluing_comparison("copy")
    assert all(row["same"] for row in copy_cmp.values())
    # Copy neighbor comparison includes D rank 1 and the 2-vs-2 cuts rank 2.
    assert copy_cmp["D"]["T1"]["rank"] == 1
    assert copy_cmp["D"]["T1"]["charpoly"] == ["1", "-16", "0"]
    assert copy_cmp["AD"]["T1"]["rank"] == 2
    assert copy_cmp["AE"]["T1"]["rank"] == 2

    # Smaller support-4 equal-summary collision is a local-frame artifact.
    frame = r2.lane8_small_frame_witness_check()
    assert frame["local_map_sends_F1_to_2F2"] is True
    assert frame["interface_corrected_composite_matches_external_A0"] is True


# ---------------------------------------------------------------------------
# Lane 10: N=9, t=3 Rules 90 vs 102 frame-optimized witness


def test_lane10_connectivity_and_conventional_invariants():
    for rule in (90, 102):
        matrix = r2.ring_matrix(rule, 9, 3)
        assert r2.dependency_components(matrix) == ((18, 1),)
        assert r2.gf2_rank(matrix) == 8
        assert {row.bit_count() for row in matrix} == {4}
        assert sum(row.bit_count() for row in matrix) == 36
        assert 9 - r2.gf2_rank(matrix) == 1
        assert r2.gf2_nullspace(matrix, 9) == [511]

    conv = r2.conventional_lane10_invariants()
    assert conv["rules"]["90"]["rank_F"] == conv["rules"]["102"]["rank_F"] == 8
    assert conv["rules"]["90"]["output_entropy_bits"] == 8.0
    assert conv["rules"]["102"]["output_entropy_bits"] == 8.0
    assert conv["rules"]["90"]["total_edges"] == conv["rules"]["102"]["total_edges"] == 36
    assert conv["rules"]["90"]["kernel_dim"] == conv["rules"]["102"]["kernel_dim"] == 1
    assert conv["rules"]["90"]["components"] == conv["rules"]["102"]["components"]
    # Single separate-register entropies and the unlabeled 6-register multiset match.
    assert all(v == 3 for v in conv["rules"]["90"]["six_register_single_entropies"].values())
    assert all(v == 3 for v in conv["rules"]["102"]["six_register_single_entropies"].values())
    assert (
        conv["rules"]["90"]["six_register_entropy_multiset"]
        == conv["rules"]["102"]["six_register_entropy_multiset"]
        == [(3, 6), (6, 18), (8, 1), (9, 6)]
    )
    # Labeled 6-register profiles differ on 6 cuts, but a register permutation
    # maps Rule 90's profile to Rule 102's.
    assert conv["six_register_profile_differences"] == 6
    assert conv["permutations_mapping_90_to_102"] == [
        (0, 3, 2, 5, 4, 1),
        (0, 3, 4, 1, 2, 5),
    ]


def test_lane10_all_dihedral_frames_and_price_gap():
    rows90 = r2.lane10_frame_table(90, 3)
    rows102 = r2.lane10_frame_table(102, 3)
    assert len(rows90) == len(rows102) == 18
    # Exact GF(2) frame-count census over all 18 frames.
    census90 = Counter((row["g"], row["e"], row["s_vec"]) for row in rows90)
    assert census90 == {
        (0, (4, 2, 2), (6, 6, 4)): 2,
        (0, (2, 4, 2), (4, 6, 6)): 2,
        (0, (2, 2, 4), (6, 4, 6)): 2,
        (2, (1, 1, 1), (4, 4, 4)): 2,
        (2, (2, 2, 2), (6, 6, 6)): 7,
        (4, (1, 1, 1), (6, 6, 6)): 2,
        (6, (0, 0, 0), (6, 6, 6)): 1,
    }
    census102 = Counter((row["g"], row["e"], row["s_vec"]) for row in rows102)
    assert census102 == {
        (0, (3, 3, 3), (6, 6, 6)): 8,
        (2, (2, 2, 2), (6, 6, 6)): 7,
        (6, (0, 0, 0), (6, 6, 6)): 3,
    }

    # Rule 90: all frames checked; unique cheapest static price frames are
    # (0,4) and (0,5), with g=2, e=(1,1,1), s=(4,4,4) (log2 cut rank 4; rank 16).
    s90 = r2.min_price_summary(rows90)
    assert s90["min_L"] == 4.0
    assert s90["min_U"] == 2.0 + math.log2(7)
    frames90_min = {(x["r"], x["s"]) for x in s90["min_U_frames"]}
    assert frames90_min == {(0, 4), (0, 5)}
    for x in s90["min_U_frames"]:
        assert (x["g"], x["e"], x["s_vec"]) == (2, (1, 1, 1), (4, 4, 4))
        assert 2 ** x["s_vec"][0] == 16  # actual party flattening rank
    row04 = [x for x in rows90 if (x["r"], x["s"]) == (0, 4)][0]
    assert (row04["g"], row04["e"], row04["s_vec"]) == (2, (1, 1, 1), (4, 4, 4))
    assert row04["L"] == 4.0
    assert math.isclose(row04["U"], 2.0 + math.log2(7), rel_tol=1e-12)
    # Lab Rule 90 frame is exact GHZ^6 price 6.
    lab90 = [x for x in rows90 if (x["r"], x["s"]) == (0, 0)][0]
    assert (lab90["g"], lab90["e"], lab90["s_vec"]) == (6, (0, 0, 0), (6, 6, 6))
    assert lab90["L"] == lab90["U"] == 6.0

    # Rule 102: every one of the 18 frames has s=(6,6,6), max-s=6 >= 6.
    assert all(row["s_vec"] == (6, 6, 6) for row in rows102)
    assert all(max(row["s_vec"]) >= 6 for row in rows102)
    # Rule 102 optimized exact price is 6 at reflections (1,1),(1,4),(1,7).
    s102 = r2.min_price_summary(rows102)
    assert s102["min_L"] == 6.0
    assert s102["min_U"] == 6.0
    frames102_min = {(x["r"], x["s"]) for x in s102["min_U_frames"]}
    assert frames102_min == {(1, 1), (1, 4), (1, 7)}
    for x in s102["min_U_frames"]:
        assert (x["g"], x["e"], x["s_vec"]) == (6, (0, 0, 0), (6, 6, 6))
    lab102 = [x for x in rows102 if (x["r"], x["s"]) == (0, 0)][0]
    assert (lab102["g"], lab102["e"], lab102["s_vec"]) == (0, (3, 3, 3), (6, 6, 6))
    assert lab102["L"] == 6.0
    assert math.isclose(lab102["U"], 3.0 * math.log2(7), rel_tol=1e-12)

    # Certified static frame-optimized gap: 6 - (2 + log2 7) = 1.1926... bits.
    gap = s102["min_L"] - s90["min_U"]
    assert math.isclose(gap, 6.0 - (2.0 + math.log2(7)), rel_tol=1e-12)
    assert gap > 1.19
    # Every non-cheapest Rule 90 frame has L >= 6; no untested frame beats (0,4).
    assert all(row["L"] >= 6.0 or (row["r"], row["s"]) in frames90_min for row in rows90)

    # Wiring costs for the tied cheapest frames: no cheaper wiring tie.
    assert row04["C_hop"] == 36
    assert row04["C_cut"] == 9
    assert row04["D_lb"] == 4
    assert row04["C_swap"] == 20
    row05 = [x for x in rows90 if (x["r"], x["s"]) == (0, 5)][0]
    assert (row05["C_hop"], row05["C_cut"], row05["D_lb"], row05["C_swap"]) == (36, 9, 4, 20)
    for r, s in frames102_min:
        row = [x for x in rows102 if (x["r"], x["s"]) == (r, s)][0]
        assert (row["C_hop"], row["C_cut"], row["D_lb"]) == (20, 6, 4)
        assert row["C_swap"] is None

    # Under 1:1 additive one-shot metrics the lab frame (zero wiring) wins.
    for rule, rows in ((90, rows90), (102, rows102)):
        for metric in ("C_hop", "C_cut", "D_lb", "C_swap"):
            candidates = [
                row["U"] + row[metric]
                for row in rows
                if row[metric] is not None
            ]
            lab = [row for row in rows if (row["r"], row["s"]) == (0, 0)][0]["U"]
            assert min(candidates) == lab


def test_lane10_port_rebundling_scan():
    scan = r2.lane10_port_rebundling_scan()
    # Contiguous block offsets preserve the gap.
    for name in ("contiguous_offset0", "contiguous_offset1", "contiguous_offset2"):
        assert scan[name]["90"]["min_L"] == 4.0
        assert math.isclose(scan[name]["90"]["min_U"], 2.0 + math.log2(7))
        assert scan[name]["102"]["min_L"] == 6.0
        assert scan[name]["102"]["min_U"] == 6.0
    # Arbitrary 3-cell rebundling destroys or even reverses the gap.
    assert scan["residue_orbits"]["90"]["min_L"] == 6.0
    assert scan["residue_orbits"]["90"]["min_U"] == 6.0
    assert scan["residue_orbits"]["102"]["min_L"] == 6.0
    assert scan["residue_orbits"]["102"]["min_U"] == 6.0
    assert scan["nonaligned_partition"]["90"]["min_L"] == 6.0
    assert math.isclose(scan["nonaligned_partition"]["90"]["min_U"], 4.0 + math.log2(7), rel_tol=1e-12)
    assert scan["nonaligned_partition"]["102"]["min_L"] == 4.0
    assert math.isclose(scan["nonaligned_partition"]["102"]["min_U"], 2.0 + math.log2(7))
    # In the reversed bundling, Rule 102 is cheaper than Rule 90.
    assert scan["nonaligned_partition"]["102"]["min_U"] < scan["nonaligned_partition"]["90"]["min_L"]


def test_stabilizer_profile_self_validation():
    # Validate the GF(2) stabilizer implementation on the round-1 calibration.
    assert r2.stabilizer_profile_graph(r2.ring_matrix(90, 3, 1), 1) == {
        "g": 2, "e": (0, 0, 0), "s": (2, 2, 2)
    }
    assert r2.stabilizer_profile_graph(r2.ring_matrix(102, 3, 1), 1) == {
        "g": 0, "e": (1, 1, 1), "s": (2, 2, 2)
    }
    assert r2.stabilizer_profile_graph(r2.ring_matrix(170, 3, 1), 1) == {
        "g": 0, "e": (1, 1, 1), "s": (2, 2, 2)
    }
