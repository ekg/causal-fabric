"""Build and validate the Round-8 lane A5 adversarial audit certificates."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from . import a1_audit, a3_audit, checkers

LANE = "round8_additive_adv"
HERE = Path(__file__).resolve().parent
SOURCE_FILES = (
    "__init__.py",
    "core.py",
    "checkers.py",
    "a1_audit.py",
    "a3_audit.py",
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
    a3 = a3_audit.audit_a3_reduction()
    a1 = a1_audit.audit_a1_reduction()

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
        {
            "id": "A5-OV8",
            "claim": "the A3 CNF->SubsetSum->SLP reduction works for arbitrary CNFs with clauses of size <=3 without extra preprocessing",
            "evidence": a3["verdict"]["minimal_witness"],
            "verdict": "refuted as unqualified: CNF with nvars=0, one empty clause gives weights [1,2], target=4=B, target cells 16/10/4 with N=16; sat/subset parity 0 but ring Rule 60/90/102 bits all 1 and all cone-inside flags false; nvars=0, no clauses raises on zero weights. Missing assumptions: no empty clauses (or trivial handling) and enforce 0<=t<B and a nonzero weight list. Repaired nonempty-clause domain passes all checks including standard 3CNF.",
        },
        {
            "id": "A5-OV9",
            "claim": "the A1 circuit->linear-system reduction handles arbitrary Boolean circuits including the zero-gate case as implemented",
            "evidence": a1["verdict"]["minimal_landed_bug_witness"],
            "verdict": "refuted as unqualified implementation: n_inputs=2, gates=[], output_var=0 is a valid circuit with output x0; its parity over 4 assignments is 0, but the landed no-gates branch uses num_vars=output_var+1=1 (omitting input x1), producing weights [4,3], target4, landed subset parity1 and count1 vs circuit parity0/count2. Fix num_vars=max(n_inputs,output_var+1) or add a dummy gate. All tested circuits with >=1 gate pass fresh parity/count replay.",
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
            "a3_reduction_attack": a3,
            "a1_reduction_attack": a1,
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
            "a3_reduction_attack": a3["failure_count"],
            "a1_reduction_attack": a1["failure_count"],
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
    # A3 reduction attack
    a3 = audits["a3_reduction_attack"]
    assert a3["rule_identities"]["failure_count"] == 0
    assert a3["mask_selection"]["failure_count"] == 0
    assert a3["slp_size_bound"]["failure_count"] == 0
    assert a3["cnf_reduction"]["failure_count"] == 0
    assert a3["boundaries"]["failure_count"] == 0
    assert a3["mask_selection"]["rows"]
    assert len(a3["mask_selection"]["invalid_boundary_witnesses"]) == 1
    mw = a3["mask_selection"]["invalid_boundary_witnesses"][0]
    assert mw["weights"] == [1, 2]
    assert mw["target"] == 4 and mw["B"] == 4
    assert mw["ring_bits"] == {"rule60": 1, "rule90": 1, "rule102": 1}
    assert mw["subset_parity"] == 0
    assert all(not v for v in mw["cone_inside"].values())
    pars = a3["cnf_reduction"]["parsimony"]
    assert pars["tested_cnfs"] == 654
    assert pars["mismatches"] == [] and pars["all_no_carries"] is True
    assert pars["target_ge_B_witness_count"] == 4
    assert pars["first_target_ge_B"]["nvars"] == 0
    assert pars["first_target_ge_B"]["clauses"] == [[]]
    assert pars["first_target_ge_B"]["weights"] == [1, 2]
    assert pars["first_target_ge_B"]["target"] == 4
    assert pars["all_nonempty_clause_target_lt_B"] is True
    assert a3["cnf_reduction"]["empty_formula_edge"]["build_error"] is not None
    good = a3["cnf_reduction"]["valid_nonempty_reduction"]
    assert good["valid_cnfs_tested"] >= 300
    assert good["failures"] == []
    assert good["named_4var_instance"]["grammar_nodes"] == 178
    assert good["named_4var_instance"]["M"] == 14
    assert good["named_4var_instance"]["L"] == 23
    assert good["named_4var_instance"]["N_log2"] == 37
    edge = a3["cnf_reduction"]["minimal_invalid_edge_witness"]
    assert edge["sat_parity"] == 0 and edge["subset_parity"] == 0
    assert edge["ring_outputs"] == {"60": 1, "90": 1, "102": 1}
    assert edge["ring_output_wrong"] is True
    assert all(not v for v in edge["cone_inside"].values())
    assert a3["cnf_reduction"]["n3_empty_clause_cone_witness"]["target_ge_B"] is True
    assert a3["cnf_reduction"]["n3_empty_clause_cone_witness"]["cone_inside_60"] is False
    assert a3["verdict"]["counterexample_found"] is True
    assert a3["verdict"]["failed_claim_as_unqualified"] is True
    assert a3["conditional_implication"]["structural_checks_fail"] == []
    assert all(
        row["T_bits_equals_M_plus_L"]
        and row["popcount_T_equals_M"]
        and row["g_leq_4M_MplusL_formula"]
        for row in a3["conditional_implication"]["rows"]
    )

    # A1 reduction attack
    a1 = audits["a1_reduction_attack"]
    assert a1["failure_count"] == 0
    assert a1["mask_representations"]["failure_count"] == 0
    assert a1["mask_representations"]["checks"] == 10080
    assert a1["identities_and_mask_selection"]["failure_count"] == 0
    assert a1["identities_and_mask_selection"]["checks"] > 3000
    assert a1["identities_and_mask_selection"]["selection_checks"] > 1000
    replay = a1["circuit_reduction_replay"]
    assert replay["cases_tested"] == 12
    assert replay["failure_count"] == 0 and replay["failures"] == []
    assert all(row["all_parity_equal"] and row["all_counts_equal"] for row in replay["rows"])
    w = a1["landed_no_gates_branch_witness"]["minimal_witness"]
    assert w["n_inputs"] == 2 and w["gates"] == [] and w["output_var"] == 0
    assert w["circuit_parity"] == 0 and w["circuit_count"] == 2
    assert w["landed_nvars"] == 1
    assert w["landed_weights"] == [4, 3] and w["landed_target"] == 4
    assert w["landed_subset_parity"] == 1 and w["landed_subset_count"] == 1
    assert w["parity_mismatch"] is True and w["count_mismatch"] is True
    sc = a1["model_and_shortcut_checks"]
    assert sc["failure_count"] == 0 and sc["two_slp_failures"] == []
    assert sc["hidden_polynomial_shortcut_found"] is False
    assert all(row["nodes_le_16H_plus_20"] for row in sc["mask_scaling_rows"])
    conv = {row["family"]: row for row in sc["canonical_conversion_rows"]}
    assert conv["A1_gadget_small"]["canonical_dyadic"] is False
    assert conv["A1_gadget_small"]["canonical_padded_block_nodes"] > conv["A1_gadget_small"]["g"]
    assert conv["A3_gadget_1_2_4_8"]["canonical_padded_block_nodes"] == 50
    assert a1["model_agreement_with_a3"]["model_parameters_agree"] is True
    assert a1["model_agreement_with_a3"]["common_line_Rule102_domain_agreement"] is True
    assert a1["model_agreement_with_a3"]["both_pass_after_repairs"] is True
    assert a1["verdict"]["fresh_reduction_passes_repaired_domain"] is True
    assert a1["verdict"]["landed_implementation_failed_unqualified"] is True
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
