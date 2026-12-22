"""Build and validate the Round-8 lane A5 adversarial audit certificates."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from . import checkers

LANE = "round8_additive_adv"
HERE = Path(__file__).resolve().parent
SOURCE_FILES = (
    "__init__.py",
    "core.py",
    "checkers.py",
    "run_all.py",
)


def build_results() -> Dict[str, Any]:
    slp = checkers.audit_slp_size_and_canonical_shape()
    dyadic = checkers.audit_dyadic_contraction()
    adapter = checkers.audit_round7_reference_adapter()
    binary = checkers.audit_binary_time_and_high_bits()
    boundaries = checkers.audit_boundaries()
    cyclic = checkers.audit_cyclic_offsets()
    kernel = checkers.audit_automatic_kernel_assumptions()
    lower = checkers.audit_lower_bounds_and_reductions()
    small = checkers.audit_small_counterexamples()

    overclaims = [
        {
            "id": "A5-OV1",
            "claim": "canonical dyadic infinite-line query cost O(g+logN+logT) at any i without charging index bits",
            "evidence": dyadic["infinite_index_bitlength_rows"],
            "verdict": "refuted unless bit length of i is charged; cost includes O(log|i|)",
        },
        {
            "id": "A5-OV2",
            "claim": "literal Rule 90 nilpotency index N/2 for every dyadic ring N=2^k",
            "evidence": cyclic["nilpotence_period_rows"][0],
            "verdict": "refuted at N=1 (N/2 non-integer; exact index 1); valid for N>=2",
        },
        {
            "id": "A5-OV3",
            "claim": "arbitrary SLP can be converted to canonical dyadic form at O(g) nodes",
            "evidence": slp["fibonacci_padded_blowup"][-1],
            "verdict": "refuted on bounded Fibonacci family: 205 canonical nodes vs 39 SLP nodes at N=8192",
        },
        {
            "id": "A5-OV4",
            "claim": "a finite automatic-kernel state summarizes a grammar node independent of its placement offset",
            "evidence": kernel["offset_sensitive_witness"],
            "verdict": "refuted: same node content contributes 1 at offset 0 and 0 at offset 3; doubling chain needs 2^g-1 node-offset keys",
        },
        {
            "id": "A5-OV5",
            "claim": "Frobenius support is at most T+1 in general",
            "evidence": cyclic["first_support_gt_T_plus_1"],
            "verdict": "refuted: Rule 150 at T=1 has support 3 > T+1=2 (still <= 2T+1)",
        },
        {
            "id": "A5-OV6",
            "claim": "dyadic-ring high-time-bit zero shortcut applies to non-dyadic ring widths",
            "evidence": cyclic["nondyadic_high_bit_counterexample"],
            "verdict": "refuted: N=3, Rule 60, T=4 has support {0,1} and a nonzero output",
        },
        {
            "id": "A5-OV7",
            "claim": "base-cell-oracle or support-size lower bounds apply to SLP record-query algorithms",
            "evidence": lower["base_oracle_bound_does_not_lift"],
            "verdict": "refuted: Rule 128 N=32 T=15 needs B=31 base cells but a g=6 grammar scan suffices; dyadic fast path evaluates 25 nodes vs support 1024",
        },
    ]

    results: Dict[str, Any] = {
        "lane": LANE,
        "round": 8,
        "scope": {
            "target": "A arbitrary-SLP additive/affine radius-one CA prediction",
            "models": ["ring", "infinite zero-background", "open fixed-zero block"],
            "arithmetic": "exact integer / Boolean / GF(2); no floating point, sampling or timing",
            "checker_independence": "fresh implementation; does not import sibling Round-7/8 modules (one optional read-only adapter compares the existing Round-7 dyadic routine)",
            "bounded": True,
        },
        "audits": {
            "slp_size_and_canonical_shape": slp,
            "dyadic_contraction": dyadic,
            "round7_reference_adapter": adapter,
            "binary_time_and_high_bits": binary,
            "boundaries": boundaries,
            "cyclic_offsets": cyclic,
            "automatic_kernel_assumptions": kernel,
            "lower_bounds_and_reductions": lower,
            "small_counterexamples": small,
        },
        "overclaims": overclaims,
        "verdict": {
            "canonical_dyadic_algorithm": "independent bounded exact checker passes within the declared canonical-dyadic model; infinite-line cost also charges O(log|i|)",
            "arbitrary_slp_poly_algorithm": "not established; explicit support is exponential in logT and canonical-dyadic conversion / node-local kernel DP assumptions fail on bounded witnesses",
            "matching_lower_bound": "not established for arbitrary algorithms; base-cell/support lower bounds are oracle-model-specific and do not lift to SLP record queries",
            "defects_overclaims_found": len(overclaims),
        },
        "failure_totals": {
            "slp_size": slp["failure_count"],
            "dyadic_contraction": dyadic["failure_count"],
            "round7_reference_adapter": adapter["failure_count"],
            "binary_time_high_bits": binary["failure_count"],
            "boundaries": boundaries["failure_count"],
            "cyclic_offsets": cyclic["failure_count"],
            "automatic_kernel": kernel["failure_count"],
            "lower_bounds": lower["failure_count"],
            "small_counterexamples": small["failure_count"],
        },
    }
    return results


def validate(results: Dict[str, Any]) -> None:
    audits = results["audits"]
    slp = audits["slp_size_and_canonical_shape"]
    dyadic = audits["dyadic_contraction"]
    adapter = audits["round7_reference_adapter"]
    binary = audits["binary_time_and_high_bits"]
    boundaries = audits["boundaries"]
    cyclic = audits["cyclic_offsets"]
    kernel = audits["automatic_kernel_assumptions"]
    lower = audits["lower_bounds_and_reductions"]
    small = audits["small_counterexamples"]

    for name, block in audits.items():
        assert block["failure_count"] == 0, (name, block["failure_count"])

    # SLP size / encoding / dyadic blow-up
    assert [r["grammars"] for r in slp["enumeration"]["rows"]] == [2, 2, 8, 44, 368]
    assert all(r["max_length"] == 1 << (r["g"] - 1) for r in slp["enumeration"]["rows"])
    assert all(r["canonical_node_violations"] == 0 for r in slp["enumeration"]["rows"])
    assert slp["unused_rule_witness"]["total_g_bound_tight"] is False
    assert slp["first_H_program_bits_beats_explicit"] == 8
    assert all(r["blocks_equal_canonical_builder"] for r in slp["fibonacci_padded_blowup"])
    assert (
        slp["fibonacci_padded_blowup"][-1]["N"] == 8192
        and slp["fibonacci_padded_blowup"][-1]["reachable_nodes"] == 39
        and slp["fibonacci_padded_blowup"][-1]["distinct_aligned_blocks"] == 205
    )
    assert slp["balanced_nondyadic_witness"]["canonical_dyadic"] is False
    assert slp["balanced_nondyadic_witness"]["depth"] == 5

    # Dyadic contraction differential and cost accounting
    assert dyadic["checks"] > 100000
    assert dyadic["infinite_index_bitlength_overclaim"] is True
    rows = dyadic["infinite_index_bitlength_rows"]
    assert rows[0]["high_levels"] <= 8
    assert rows[2]["high_levels"] == 105
    assert dyadic["fixed_bitlength_cost_rows"][0]["node_evals"] == dyadic["fixed_bitlength_cost_rows"][1]["node_evals"]
    assert dyadic["fast_vs_terms_H12"]["dyadic_beats_terms_in_queries"] is True
    assert dyadic["fast_vs_terms_H12"]["support_size"] == 1024
    assert dyadic["fast_vs_terms_H12"]["dyadic_node_evals"] == 25
    huge = dyadic["huge_binary_T_H21"]
    assert huge["explicit_term_cap_raised"] is True
    assert huge["agree"] is True and huge["dyadic_node_evals"] == 43
    assert huge["promised_support_2_pow_popcount"] == 1 << 20
    assert dyadic["padded_ring_candidate"]["mismatch_count"] > 0
    assert dyadic["padded_ring_candidate"]["first_mismatch"]["N"] == 3

    # Adapter
    assert adapter["available"] is True
    assert adapter["checks"] > 80000
    assert adapter["failures"] == []

    # Binary T / high bits
    assert binary["even_high_zero_all_rows"]["mismatches"] == 0
    assert binary["nondyadic_high_bit_counterexample"]["N"] == 3
    assert binary["nondyadic_high_bit_counterexample"]["rule"] == 60
    assert binary["nondyadic_high_bit_counterexample"]["T"] == 4
    n1 = {row["rule"]: row for row in binary["N1_rows"]}
    assert n1[90]["first_T_map_zero"] == 1
    assert n1[102]["first_T_map_zero"] == 1
    assert n1[150]["first_T_map_zero"] is None
    assert binary["rule150_big_binary_T"]["agree"] is True
    assert binary["rule150_big_binary_T"]["explicit_term_cap_raised"] is True

    # Boundaries
    assert boundaries["interior_agreement"]["mismatches"] == 0
    assert boundaries["affine_constant_ring"]["mismatches"] == 0
    assert boundaries["affine_constant_infinite"]["mismatches"] == 0
    first_oi = boundaries["open_infinite_first_difference_inside"]
    assert first_oi == {"N": 1, "word": [0], "rule": 15, "T": 2, "i": 0, "open": 1, "infinite": 0}
    naive = boundaries["open_naive_frobenius_truncation"]
    assert naive["mismatches"] == 4388 and naive["checks"] == 73824
    assert naive["first_counterexample"]["rule"] == 90
    assert naive["first_counterexample"]["N"] == 2
    assert naive["first_counterexample"]["T"] == 2
    assert boundaries["affine_constant_open_nonuniform_first"] is not None
    assert boundaries["rejects_open"] is True and boundaries["rejects_nondyadic_ring"] is True

    # Cyclic offsets / nilpotency / support
    assert cyclic["wide_formula_mismatches"] == 0
    assert cyclic["first_support_gt_T_plus_1"]["T"] == 1
    assert cyclic["first_support_gt_T_plus_1"]["rule"] == 150
    assert cyclic["first_support_gt_T_plus_1"]["support_size"] == 3
    nil = {row["N"]: row for row in cyclic["nilpotence_period_rows"]}
    assert nil[1]["rule90_nilpotency_index"] == 1
    assert nil[2]["rule90_nilpotency_index"] == 1
    assert nil[4]["rule90_nilpotency_index"] == 2
    assert nil[8]["rule90_nilpotency_index"] == 4
    assert nil[16]["rule90_nilpotency_index"] == 8
    for N in (1, 2, 4, 8, 16):
        assert nil[N]["rule102_nilpotency_index"] == N
    assert [nil[N]["rule150_period"] for N in (1, 2, 4, 8, 16)] == [1, 1, 2, 4, 8]
    assert cyclic["first_wrap_failure"] is not None
    assert cyclic["first_wrap_failure"]["2T_lt_N"] is False

    # Automatic kernel
    witness = kernel["offset_sensitive_witness"]
    assert witness["offsets"] == [0, 3]
    assert witness["contributions_differ"] is True
    assert witness["offset_contributions"] == {"0": 1, "3": 0}
    assert all(r["pair_formula_matches"] for r in kernel["doubling_offset_count_rows"])
    assert kernel["doubling_offset_count_rows"][-1]["distinct_node_offset_pairs"] == 1023
    assert all(set(v).issubset({-1, 0}) for v in kernel["carry_sets_by_rule"].values())

    # Lower bounds / reduction checker
    assert lower["decision_tree"]["checks"] == 216
    assert lower["decision_tree"]["mismatches"] == 0
    assert lower["base_oracle_bound_does_not_lift"]["B_greater_than_g"] is True
    assert lower["support_bound_model_specific"]["fast_evals_less_than_support"] is True
    rs = lower["reduction_spec_selftest"]
    assert rs["valid_toy"]["valid"] is True
    for name in (
        "varying_rule",
        "unary_time",
        "time_bits_nonpoly",
        "boundary_mismatch",
        "per_horizon_advice",
        "size_convention_mismatch",
        "not_explicit",
        "output_nonpoly",
    ):
        assert rs[name]["valid"] is False, name
    ac = lower["algorithm_contract_selftest"]
    assert len(ac["wrong_zero_algorithm"]["failures"]) > 0
    assert ac["correct_dyadic"]["failures"] == []

    # Small counterexample names
    names = [row["name"] for row in small["counterexamples"]]
    assert names == [
        "support_exceeds_T_plus_1",
        "ring_vs_infinite",
        "open_vs_infinite",
        "wrap_2_pow_popcount_failure",
        "nondyadic_high_bit_shortcut",
        "padded_ring_candidate",
        "N1_rule90_N_over_2_edge",
    ]
    assert all(v == 0 for v in results["failure_totals"].values())


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_outputs(results: Dict[str, Any]) -> Dict[str, Any]:
    data_dir = HERE / "data"
    data_dir.mkdir(exist_ok=True)
    results_path = data_dir / "results.json"
    results_path.write_text(json.dumps(results, indent=1, sort_keys=True) + "\n")
    manifest = {
        "lane": LANE,
        "round": 8,
        "results_file": "data/results.json",
        "results_sha256": sha256(results_path),
        "source_sha256": {
            name: sha256(HERE / name) for name in SOURCE_FILES if (HERE / name).exists()
        },
        "test_file": "tests/test_round8_additive_adv.py",
        "test_sha256": sha256(
            Path(__file__).resolve().parents[2] / "tests" / "test_round8_additive_adv.py"
        )
        if (Path(__file__).resolve().parents[2] / "tests" / "test_round8_additive_adv.py").exists()
        else None,
        "validation": "passed",
    }
    (HERE / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    return manifest


def main() -> int:
    results = build_results()
    validate(results)
    manifest = write_outputs(results)
    print(
        "round8_additive_adv: validation passed;",
        f"results_sha256={manifest['results_sha256'][:16]}...",
        f"overclaims={results['verdict']['defects_overclaims_found']}",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
