"""Tests for Round-8 lane A1: additive/affine compressed-prediction theory."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round8_additive_theory import checks as ch
from experiments.round8_additive_theory import core as c
from experiments.round8_additive_theory import examples as ex

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round8_additive_theory"

_CHECKS_CACHE = None
_EXAMPLES_CACHE = None


def _checks():
    global _CHECKS_CACHE
    if _CHECKS_CACHE is None:
        _CHECKS_CACHE = ch.collect_checks()
    return _CHECKS_CACHE


def _examples():
    global _EXAMPLES_CACHE
    if _EXAMPLES_CACHE is None:
        _EXAMPLES_CACHE = ex.collect_examples()
    return _EXAMPLES_CACHE


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_rule102_submask_formula_exact_battery():
    res = _checks()["rule102_submask_formula"]
    assert res["checks"] == 2674
    assert res["failures"] == 0
    # Named exact cases: Rule 102 step x_i XOR x_{i+1}; T=3 gives four terms.
    row = [1, 0, 1, 1]
    assert c.rule102_submask_query(row, 3, 0) == (
        row[0] ^ row[1] ^ row[2] ^ row[3]
    )
    assert c.rule102_submask_query(row, 0, 2) == row[2]
    assert c.rule_bit(102, 0, 1, 1) == 0  # center XOR right = 0
    assert c.rule_bit(102, 0, 1, 0) == 1


def test_mask_representations_and_mask_slp_size():
    res = _checks()["mask_representations"]
    assert res["checks"] == 10040
    assert res["failures"] == 0
    # Explicit small mask checks.
    H, i, T = 3, 1, 5  # T=101b; m(j)=1 iff j>=1 and (j-1) subseteq 5
    for j in range(1 << H):
        assert c.rule102_mask_bit(j, i, T, H) == c.rule102_mask_dfa_lsb(j, i, T, H)
        assert c.rule102_mask_bit(j, i, T, H) == c.rule102_mask_dfa_from_matrices(
            j, i, T, H
        )
    slp, _, stats = c.rule102_mask_slp(H, i, T)
    assert slp.expand() == c.rule102_mask_word(H, i, T)
    assert stats["nodes_created"] <= 16 * (H + 1) + 4


def test_two_slp_query_battery_and_point_query():
    res = _checks()["two_slp_query"]
    assert res["checks"] == 2028
    assert res["failures"] == 0
    # Random access agrees with expansion.
    slp = c.slp_from_word([0, 1, 1, 0, 1, 0, 0, 1])
    word = slp.expand()
    for j in range(slp.length):
        assert c.slp_point_query(slp, j) == word[j]
    assert c.slp_point_query(slp, -1) == 0
    assert c.slp_point_query(slp, slp.length + 5) == 0


def test_subset_sum_slp_gadget_and_query_reduction():
    res = _checks()["subset_sum_slp_gadget"]
    assert res["checks"] == 333
    assert res["failures"] == 0
    exdata = _examples()["subset_sum_reduction_example"]
    assert exdata["weights"] == [1, 1, 2]
    assert exdata["L"] == 8
    assert exdata["position_count"] == 8
    assert exdata["subset_sums_mod_L"] == [0, 1, 1, 2, 2, 3, 3, 4]
    assert exdata["position_residues"] == [0, 1, 1, 2, 2, 3, 3, 4]
    for row in exdata["query_rows"]:
        assert row["query"] == row["parity_subsets_mod_L"]
    # Repeated weights: residues 0 and 4 have odd subset multiplicity, others even.
    parities = {row["B"]: row["query"] for row in exdata["query_rows"]}
    assert parities == {0: 1, 1: 0, 2: 0, 3: 0, 4: 1, 5: 0, 6: 0, 7: 0}


def test_circuit_surrogate_reduction_and_collision_witness():
    res = _checks()["circuit_surrogate"]
    assert res["checks"] == 14
    assert res["failures"] == 0
    wit = _examples()["surrogate_collision_witness"]
    assert wit["circuit_parity"] == 0
    assert wit["buggy_allocator"]["subset_parity"] == 1
    assert wit["buggy_allocator"]["agrees_with_circuit"] is False
    assert wit["corrected_allocator"]["subset_parity"] == 0
    assert wit["corrected_allocator"]["agrees_with_circuit"] is True
    # Direct tiny circuit/full-chain example.
    chain = _examples()["circuit_reduction_example"]
    assert chain["gates"] == [["NOT", [0], 1]]
    assert chain["circuit_parity"] == 1
    assert chain["subset_parity"] == 1
    assert chain["rule102_query"] == 1
    assert chain["slp_g"] < 200
    assert chain["log2_slp_length"] <= 40


def test_obstruction_theorems_shift_span_and_all_residues():
    res = _checks()["obstructions"]
    assert res["checks"] == 55
    assert res["failures"] == 0
    rows = _examples()["all_residues_table"]
    assert [(r["k"], r["L"], r["g"]) for r in rows] == [
        (1, 2, 5),
        (2, 4, 9),
        (3, 8, 13),
        (4, 16, 17),
        (5, 32, 21),
    ]
    for r in rows:
        assert r["all_residues_covered"] is True
        assert r["canonical_dyadic"] is False
    shift_rows = _examples()["shift_span_table"]
    for r in shift_rows:
        assert r["shift_span_rank"] == r["N_minus_T"] == r["N"] - r["T"]


def test_canonical_dyadic_criterion_distinguishes_families():
    # Balanced power-of-two word is canonical dyadic; arbitrary length is not.
    assert c.is_canonical_dyadic_slp(c.slp_from_word([0, 1, 1, 0])) is True
    assert c.is_canonical_dyadic_slp(c.slp_from_word([0, 1, 1, 0, 1])) is False
    fam = c.all_residues_node_family(3)
    assert c.is_canonical_dyadic_slp(fam["slp"]) is False


def test_bounded_caps_raise_instead_of_running_unbounded():
    with pytest.raises(c.ResourceLimitError):
        c.rule102_mask_word(13, 0, 0)
    with pytest.raises(c.ResourceLimitError):
        c.brute_rule102_cone([1, 0, 1], 65, 1)
    with pytest.raises(c.ResourceLimitError):
        c.all_residues_node_family(0)
    with pytest.raises(c.ResourceLimitError):
        c.cyclic_shift_span_rank([0] * 65)
    with pytest.raises(c.ResourceLimitError):
        c.parity_subsets_bounded([1] * 17, 0, max_items=16)
    with pytest.raises(c.ResourceLimitError):
        c.parity_satisfying_circuit(13, [("NOT", (0,), 1)], 1)


def test_all_batteries_pinned_counts_and_total():
    res = _checks()
    assert res["total"] == {"checks": 15144, "failures": 0}
    assert res["rule102_submask_formula"]["checks"] == 2674
    assert res["mask_representations"]["checks"] == 10040
    assert res["two_slp_query"]["checks"] == 2028
    assert res["subset_sum_slp_gadget"]["checks"] == 333
    assert res["circuit_surrogate"]["checks"] == 14
    assert res["obstructions"]["checks"] == 55
    for name in (
        "rule102_submask_formula",
        "mask_representations",
        "two_slp_query",
        "subset_sum_slp_gadget",
        "circuit_surrogate",
        "obstructions",
    ):
        assert res[name]["failures"] == 0


def test_committed_results_and_manifest_hashes():
    results_path = LANE / "data/results.json"
    manifest_path = LANE / "manifest.json"
    assert results_path.exists()
    assert manifest_path.exists()
    results = json.loads(results_path.read_text())
    manifest = json.loads(manifest_path.read_text())
    assert results["checks"]["total"] == {"checks": 15144, "failures": 0}
    assert manifest["results_sha256"] == _sha256(results_path)
    assert manifest["results_bytes"] == results_path.stat().st_size
    for name in ("core.py", "checks.py", "examples.py", "run_all.py"):
        assert manifest["source_files"][name] == _sha256(LANE / name)


def test_no_gates_edge_allocator_fix():
    """A5 follow-up edge fix: unused higher-index input vars remain in system."""
    eqs, nv = c.linear_system_from_circuit(2, [], 0)
    assert nv == 2
    weights, target, base, _ = c.subset_sum_from_equations(eqs, nv)
    assert c.parity_subsets_bounded(weights, target, max_items=16) == 0
    assert c.parity_satisfying_circuit(2, [], 0) == 0
    # exact count = 2 (x0 fixed to 1, x1 free), matching circuit truth table
    count = 0
    for mask in range(1 << len(weights)):
        s = sum(weights[i] for i in range(len(weights)) if (mask >> i) & 1)
        if s == target:
            count += 1
    assert count == 2
    with pytest.raises(ValueError):
        c.linear_system_from_circuit(2, [], 2)
