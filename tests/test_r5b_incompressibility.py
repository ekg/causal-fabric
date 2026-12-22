"""Tests for Round 5B lane 9: incompressibility/hardness and phase scans."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import pytest

from experiments.r5b_incompressibility import bounds as B
from experiments.r5b_incompressibility import core as C
from experiments.r5b_incompressibility import obdd as O
from experiments.r5b_incompressibility import slp as S

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "r5b_incompressibility"
DATA = LANE / "data"
RESULTS_PATH = DATA / "results.json"
MANIFEST_PATH = DATA / "manifest.json"


def load_results():
    return json.loads(RESULTS_PATH.read_text())


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Conventions, rule classes, diagram/entropy basics
# ---------------------------------------------------------------------------


def test_rule_convention_anf_and_classes():
    # Rule 90 = l XOR h, 102 = c XOR h, 170 = h on all triples.
    for l, c, h in [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0), (1, 1, 1)]:
        assert C.rule_bit(90, l, c, h) == (l ^ h)
        assert C.rule_bit(102, l, c, h) == (c ^ h)
        assert C.rule_bit(170, l, c, h) == h
    # ANF degree counts and membership.
    classes = C.rule_classes()
    assert [len(classes[k]) for k in C.RULE_CLASS_ORDER] == [2, 6, 8, 112, 128]
    assert set(classes["constant"]) == {0, 255}
    assert set(classes["single_variable"]) == {15, 51, 85, 170, 204, 240}
    assert set(classes["affine_multi"]) == {
        60, 90, 102, 105, 150, 153, 165, 195
    }
    assert C.anf_degree(0) == 0 and C.anf_degree(90) == 1
    assert C.anf_degree(30) == 2 and C.anf_degree(110) == 3
    # ANF transform is an exact involution over GF(2) on all 256 rules.
    for rule in range(256):
        coeff = C.anf_coefficients(rule)
        # Evaluate ANF at each truth-table point and compare to rule bit.
        for point in range(8):
            value = 0
            for mask in range(8):
                if (mask & point) == mask:
                    value ^= coeff[mask]
            assert value == C.rule_bit(rule, (point >> 2) & 1, (point >> 1) & 1, point & 1)


def test_diagram_uniqueness_and_entropy_image_sizes():
    for w, h in [(4, 2), (3, 3), (4, 3), (5, 3)]:
        for rule in [0, 90, 102, 170, 204, 30, 110, 255]:
            diagrams = C.all_diagrams(rule, w, h)
            assert len(diagrams) == 1 << w
            assert len(set(diagrams)) == 1 << w
            assert all(len(s) == w * h and set(s) <= {"0", "1"} for s in diagrams)
            # Row 0 is the initial state, so distinct initial x give distinct strings.
            for x, s in enumerate(diagrams):
                assert s[:w] == "".join(str(b) for b in C.initial_state(w, x))
    # Exact entropy-profile controls.
    assert C.evolved_image_sizes(0, 4, 2)["final_image_size"] == 1
    assert C.evolved_image_sizes(0, 4, 2)["suffix_image_size"] == 1
    assert C.evolved_image_sizes(204, 4, 2)["final_image_size"] == 16
    assert C.evolved_image_sizes(204, 4, 2)["suffix_image_size"] == 16
    # h=2 suffix image equals final image; h=3 suffix image can be larger.
    for rule in [0, 90, 204, 30]:
        s2 = C.evolved_image_sizes(rule, 4, 2)
        assert s2["suffix_image_size"] == s2["final_image_size"]
        assert s2["diagram_image_size"] == 16
        s3 = C.evolved_image_sizes(rule, 4, 3)
        assert s3["diagram_image_size"] == 16
        assert s3["suffix_image_size"] >= s3["final_image_size"] or rule == 0
    # All 256 ring rules induce distinct global maps for widths 3..8.
    for w in (3, 4, 5, 6, 7, 8):
        dm = C.distinct_ring_maps(w)
        assert dm["distinct_maps"] == 256
        assert dm["class_size_histogram"] == {"1": 256}


# ---------------------------------------------------------------------------
# Counting / entropy bounds
# ---------------------------------------------------------------------------


def test_exact_grammar_counting_and_entropy_bounds():
    assert B.grammar_choices(1) == 4
    assert B.grammar_choices(2) == 36
    assert B.grammar_choices(3) == 576
    assert B.grammar_choices(4) == 14400
    assert B.grammar_choices(5) == 518400
    assert B.grammar_choices(6) == 25401600
    assert B.cumulative_grammars(2) == 40
    assert B.cumulative_grammars(3) == 616
    assert B.cumulative_grammars(4) == 15016
    assert B.enum_code_bits(5) == 24
    assert B.enum_code_bits(6) == 30
    assert B.enum_code_bits(7) == 36
    assert B.gamma_bits(1) == 1 and B.gamma_bits(5) == 5 and B.gamma_bits(8) == 7
    # Counting+length lower bounds.
    assert B.min_g_for_count(256) == 3
    assert B.worst_case_g_for_all_strings(8)["worst_case_g_lower_bound"] == 3
    assert B.worst_case_g_for_all_strings(9)["worst_case_g_lower_bound"] == 4
    assert B.worst_case_g_for_all_strings(32)["worst_case_g_lower_bound"] == 8
    fr = B.min_g_for_fixed_rule(8, 4)
    assert fr["count_bound_g"] == 3
    assert fr["length_bound_g"] == 5
    assert fr["worst_case_g_lower_bound"] == 5
    # Linear-Huffman / Shannon lower bound for uniform injective codes.
    assert B.entropy_bits_for_uniform(16)["worst_case_bits_lower_bound"] == 4
    assert B.entropy_bits_for_uniform(1)["worst_case_bits_lower_bound"] == 0
    # Fraction bound at N=32,g=6 is exact and below 1%.
    fb = B.fraction_bound(32, 6)
    assert fb["covered_at_most"] == 25935016
    assert fb["universe"] == 4294967296
    assert fb["ratio_float"] < 0.007
    # Length impossibility gives exact zero bound.
    assert B.fraction_bound(20, 4)["covered_at_most"] == 0
    assert B.fraction_bound(20, 4)["length_possible"] is False
    # Finite encoding boundary: no strict bit saving for N<=24, possible at N=32.
    for N in (8, 9, 12, 15, 16, 20, 24):
        assert B.bit_savings_boundary(N)["strict_bit_saving_possible"] is False
    b32 = B.bit_savings_boundary(32)
    assert b32["strict_bit_saving_possible"] is True
    assert b32["g_witnesses_with_both_conditions"] == [5, 6]


# ---------------------------------------------------------------------------
# Exact minimum SLP solver, exhaustive enumeration, RePair hardness witness
# ---------------------------------------------------------------------------


def test_exact_slp_small_witnesses_and_certificates():
    w1 = S.min_slp_size_with_witness("100010")
    assert w1["size"] == 4
    assert w1["verified"] is True
    assert w1["certified_optimal"] is True
    assert S.expand_grammar(w1["rules"], w1["root"]) == "100010"
    w2 = S.min_slp_size_with_witness("101000")
    assert w2["size"] == 4 and w2["certified_optimal"] is True
    assert S.expand_grammar(w2["rules"], w2["root"]) == "101000"
    assert S.min_slp_size("00010111") == 6
    assert S.min_slp_size("00101101") == 5
    assert S.min_slp_size("01010101") == 3
    assert S.min_slp_size("0") == 0


def test_exhaustive_min_slp_and_repl_pair_first_gap():
    # Exact exhaustive all-string maps for tiny N; no RePair gap below N=6.
    for n in range(2, 6):
        mins = S.enumerate_min_slp_all_strings(n, n)
        assert len(mins) == 1 << n
        assert all(S.repl_pair_grammar(s).equiv_size == g for s, g in mins.items())
    mins6 = S.enumerate_min_slp_all_strings(6, 6)
    assert len(mins6) == 64
    gaps = {
        s: (g, S.repl_pair_grammar(s).equiv_size)
        for s, g in mins6.items()
        if S.repl_pair_grammar(s).equiv_size > g
    }
    assert gaps == {"100010": (4, 5), "101000": (4, 5)}
    # RePair grammar is valid, deterministic, and equiv_size formula matches.
    rp = S.repl_pair_grammar("100010")
    assert rp.verified is True
    assert rp.rule_count == 1 and rp.final_length == 5 and rp.equiv_size == 5
    assert S.repl_pair_grammar("100010") == rp
    # ILP agrees with exhaustive on all N=6 strings (fast).
    for s, g in mins6.items():
        assert S.min_slp_size(s) == g
    # Stored N=8 universe distribution corroborated by exhaustive enumeration.
    exhaustive8 = S.enumerate_min_slp_all_strings(8, 6)
    assert len(exhaustive8) == 256
    hist8 = {}
    for g in exhaustive8.values():
        hist8[str(g)] = hist8.get(str(g), 0) + 1
    res = load_results()
    assert res["all_strings_exact_slp"]["N8"]["exact_min_distribution"] == hist8
    assert hist8 == {"3": 4, "4": 38, "5": 134, "6": 80}


# ---------------------------------------------------------------------------
# ROBDD and DAG canonical structures
# ---------------------------------------------------------------------------


def test_robdd_semantics_and_exact_sizes():
    for w in (3, 4, 5, 6):
        table = O.global_ring_table(90, w)
        info = O.shared_robdd(90, w)
        assert O.robdd_table(info, w) == table
        assert info["internal_nodes"] == len(info["nodes"])
        assert info["total_nodes"] == info["internal_nodes"] + 2
        # Identity rule 204 has exactly one decision node per input variable
        # under natural order; constant rules have no decision nodes.
        assert O.shared_robdd(0, w)["internal_nodes"] == 0
        assert O.shared_robdd(204, w)["internal_nodes"] == w
        assert O.explicit_table_bits(w) == w * (1 << w)
        assert O.dd_encoding_bits(w, 0) == w
    # Exact stored per-rule values match recomputation for selected cases.
    res = load_results()
    for w, rule, expected in [
        (4, 150, 14),
        (6, 110, 25),
        (8, 90, 20),
        (8, 204, 8),
        (8, 0, 0),
    ]:
        info = O.shared_robdd(rule, w)
        assert info["internal_nodes"] == expected
        entry = res["robdd_widths"][str(w)]["per_rule"][rule]
        assert entry["internal_nodes"] == info["internal_nodes"]
        assert entry["dd_encoding_bits"] == O.dd_encoding_bits(w, info["internal_nodes"])
        assert entry["separate_node_sum"] == info["separate_node_sum"]
    # Stored internal-node maxima follow the finite observed pattern 5w-4 for
    # w=4..8 (labelled as finite observation in notes, not an asymptotic law).
    for w in range(4, 9):
        assert res["robdd_widths"][str(w)]["internal_nodes_max"] == 5 * w - 4


def test_dyadic_dag_sharing_and_recomputation():
    # A constant diagram has full sharing; a de Bruijn-like small string has
    # fewer distinct subblocks than the unshared full tree.
    const_dag = S.dyadic_block_dag("00000000", 4, 2)
    assert const_dag.full_internal_nodes == 7
    assert const_dag.internal_nodes < 7
    assert const_dag.no_sharing is False
    # Shape/size consistency and canonical repeatability.
    s = "10000101"
    d1 = S.dyadic_block_dag(s, 4, 2)
    d2 = S.dyadic_block_dag(s, 4, 2)
    assert d1 == d2
    assert d1.internal_nodes <= d1.full_internal_nodes
    assert d1.total_nodes == d1.internal_nodes + d1.distinct_leaves_used
    res = load_results()
    # Stored global histograms sum to all 256 * 2^w diagrams and per-rule
    # histograms match the corresponding rule totals.
    for section_name, measure in [
        ("repl_pair_shapes", "equiv"),
        ("dyadic_dag_shapes", "internal"),
    ]:
        for shape, entry in res[section_name].items():
            w, h = entry["shape"]
            instances = 256 * (1 << w)
            assert entry["diagram_instances"] == instances
            assert sum(count for _, count in entry["global_hist"]) == instances
            assert len(entry["per_rule"]) == 256
            for rule in range(256):
                pr = entry["per_rule"][rule]
                assert sum(c for _, c in pr["hist"]) == 1 << w
                assert pr["sum"] == sum(size * c for size, c in pr["hist"])
            # Spot recomputation for rule 204 and rule 30 on this shape.
            for rule in (204, 30):
                vals = []
                for s in C.all_diagrams(rule, w, h):
                    if measure == "equiv":
                        vals.append(S.repl_pair_grammar(s).equiv_size)
                    else:
                        vals.append(S.dyadic_block_dag(s, w, h).internal_nodes)
                stored = entry["per_rule"][rule]
                assert stored["min"] == min(vals)
                assert stored["max"] == max(vals)
                assert stored["sum"] == sum(vals)


# ---------------------------------------------------------------------------
# Stored full-data certificate and manifest
# ---------------------------------------------------------------------------


def test_stored_results_manifest_and_phase_summaries():
    res = load_results()
    manifest = json.loads(MANIFEST_PATH.read_text())
    results_text = RESULTS_PATH.read_text()
    assert manifest["files"]["results.json"]["bytes"] == len(results_text.encode("utf-8"))
    assert manifest["files"]["results.json"]["sha256"] == hashlib.sha256(
        results_text.encode("utf-8")
    ).hexdigest()
    for name, expected_hash in manifest["source_files"].items():
        assert sha256_file(LANE / name) == expected_hash
    # Exact small SLP shapes and cross-checks.
    exact = res["exact_min_slp_shapes"]
    assert set(exact) == {"4x2", "3x3", "4x3"}
    assert exact["4x2"]["unique_strings"] == 204
    assert exact["3x3"]["unique_strings"] == 192
    assert exact["4x3"]["unique_strings"] == 938
    assert exact["4x2"]["exhaustive_vs_ilp_mismatches"] == 0
    for entry in exact.values():
        w, h = entry["shape"]
        assert entry["N"] == w * h
        assert entry["diagram_instances"] == 256 * (1 << w)
        assert sum(c for _, c in entry["global_hist"]) == entry["diagram_instances"]
        assert entry["instances_with_exact_enum_bits_below_N"] == 0
        assert entry["repl_pair_nonoptimal_instances"] > 0
        assert len(entry["per_rule"]) == 256
    assert exact["4x3"]["max"] == 9
    # All-strings exact N=9 distribution; count comparison is exact.
    n9 = res["all_strings_exact_slp"]["N9"]
    assert n9["exact_min_distribution"] == {"4": 24, "5": 184, "6": 248, "7": 56}
    assert n9["exhaustive_gmax6_mismatches"] == 0
    # RePair vs exact non-optimality witness stored and checkable.
    hard = res["hardness"]
    assert hard["first_repl_pair_gap"]["N"] == 6
    assert [w["string"] for w in hard["first_repl_pair_gap"]["witnesses"]] == [
        "100010",
        "101000",
    ]
    for n_str, entry in hard["repl_pair_vs_exact_by_length"].items():
        n = int(n_str)
        assert entry["strings_checked"] == 1 << n
    # ROBDD and encoding phase boundaries stored.
    assert res["robdd_widths"]["8"]["rules_with_dd_bits_below_explicit"] == 256
    assert res["robdd_widths"]["3"]["rules_with_dd_bits_below_explicit"] == 2
    assert res["repl_pair_shapes"]["8x4"]["instances_with_repl_pair_enum_bits_below_N"] == 960
    assert res["repl_pair_shapes"]["8x4"]["bit_savings_boundary"]["strict_bit_saving_possible"] is True
    # Literal zero-sharing failure is confined to the smallest shape.
    assert res["repl_pair_shapes"]["4x2"]["no_sharing_instances"] == 64
    assert res["dyadic_dag_shapes"]["4x2"]["no_sharing_instances"] == 384
    for section in ("repl_pair_shapes", "dyadic_dag_shapes"):
        for entry in res[section].values():
            if entry["N"] >= 12:
                assert entry["no_sharing_instances"] == 0
    # Entropy table: full diagrams always have image size 2^w; evolved suffix
    # image can be smaller, e.g. rule 0.
    for entry in res["entropy_bounds"].values():
        w, h = entry["shape"]
        assert entry["diagram_image_size_per_rule"] == 1 << w
        assert len(entry["per_rule"]) == 256
    eb = res["entropy_bounds"]["4x2"]["per_rule"]
    assert eb[0]["final_image_size"] == 1 and eb[0]["suffix_image_size"] == 1
    assert eb[0]["final_worst_case_bits_lower_bound"] == 0
    assert eb[204]["final_image_size"] == 16
    assert eb[204]["final_worst_case_bits_lower_bound"] == 4
    # Counting tables stored exactly.
    assert res["counting"]["all_strings_worst_case"][-1]["N"] == 32
    assert res["counting"]["all_strings_worst_case"][-1]["worst_case_g_lower_bound"] == 8
    assert res["counting"]["bit_savings_boundaries"][-1]["g_witnesses_with_both_conditions"] == [5, 6]
