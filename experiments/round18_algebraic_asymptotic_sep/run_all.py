"""Deterministic runner for lane ``round18_algebraic_asymptotic_sep``.

Usage::

    python3 -m experiments.round18_algebraic_asymptotic_sep.run_all

Writes ``data/results.json`` and ``manifest.json`` in the lane directory.
No wall-clock time, randomness or third-party library is used.
"""

import hashlib
import json
import os

from . import sections as S
from . import LANE

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OWNED_SOURCE_FILES = (
    "__init__.py", "core.py", "sections.py", "run_all.py", "notes.md",
    "claims.tsv",
)
TEST_FILE = os.path.join(ROOT, "tests",
                         "test_round18_algebraic_asymptotic_sep.py")


def sanitize(obj):
    if isinstance(obj, dict):
        return {str(k): sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [sanitize(v) for v in obj]
    if isinstance(obj, bool):
        return obj
    if isinstance(obj, (int, str)) or obj is None:
        return obj
    raise TypeError("non-exact value in results: %r" % (obj,))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run():
    checks = {}
    raw = {}
    for cid, name, fn in S.CHECKS:
        res = fn()
        raw[cid] = res
        checks[cid] = {"name": name, "result": res}
    r02 = raw["C02"]
    r03 = raw["C03"]
    r04 = raw["C04"]
    r05 = raw["C05"]
    r06 = raw["C06"]
    r07 = raw["C07"]
    r08 = raw["C08"]
    r09 = raw["C09"]
    r10 = raw["C10"]
    r11 = raw["C11"]
    r12 = raw["C12"]

    group_keys = list(S.C.RECORD_KEYS)
    exp_e = {
        "T_C4_trivial": 1, "T_F2_2_trivial": 1, "T_F2_2_pauli": 2,
        "T_F2_3_trivial": 1, "T_F2_3_k1": 2,
        "T_D4_trivial": 1, "T_Q8_trivial": 1,
        "T_F2_4_trivial": 1, "T_F2_4_k1": 2, "T_F2_4_k2": 4,
        "T_Z3_2_trivial": 1, "T_Z3_2_nondeg": 3,
    }
    exp_m = {
        "T_C4_trivial": 1, "T_F2_2_trivial": 1, "T_F2_2_pauli": 2,
        "T_F2_3_trivial": 1, "T_F2_3_k1": 2,
        "T_D4_trivial": 2, "T_Q8_trivial": 2,
        "T_F2_4_trivial": 1, "T_F2_4_k1": 2, "T_F2_4_k2": 4,
        "T_Z3_2_trivial": 1, "T_Z3_2_nondeg": 3,
    }
    assertions = {
        "A01_cocycles_zero_violations": r02["all_clean"],
        "A02_all_matched_profiles": (r03["all_matched"] and
                                     r03["n_pairs"] == 15),
        "A03_group_flat_balanced_concise_connected": all(
            r03["tensors"][k]["all_flat"] and
            r03["tensors"][k]["balanced"] and
            r03["tensors"][k]["concise"] and
            r03["tensors"][k]["connected"] for k in group_keys),
        "A04_oa_m0_ranks_and_nonflat": (
            r03["tensors"]["OA_plus"]["canonical_ranks"] ==
            r03["tensors"]["OA_minus"]["canonical_ranks"] ==
            [4, 16, 16, 4, 16, 4, 4] and
            r03["tensors"]["m0"]["canonical_ranks"] ==
            r03["tensors"]["m1"]["canonical_ranks"] ==
            [4, 12, 12, 4, 12, 4, 4] and
            not r03["tensors"]["m0"]["all_flat"] and
            not r03["tensors"]["m1"]["all_flat"] and
            r03["tensors"]["m0"]["cut3_eigenvalue_distribution"] ==
            r03["tensors"]["m1"]["cut3_eigenvalue_distribution"]),
        "A05_block_formula_structure": r04["all_block_ok"],
        "A06_probe_det_identity_constant": r04["all_probe_ok"] and all(
            r04["per_record"][k]["probe_ratio_value"] is not None
            for k in group_keys),
        "A07_quadratic_blocks_irreducible": r04["all_quadratic_ok"],
        "A08_factor_ledger_e_m_ledger": (
            r04["all_ledger_degree_ok"] and
            all(r04["per_record"][k]["perfect_power_exponent_e"] == exp_e[k]
                and r04["per_record"][k]["max_multiplicity_m"] == exp_m[k]
                for k in group_keys)),
        "A09_all_n_degree_sums": r05["degree_sums_ok"],
        "A10_all_n_separation_11_of_13": (
            r05["all_n_separation"]["n_pairs"] == 13 and
            r05["all_n_separation"]["n_separated_all_n"] == 11 and
            sorted(r05["all_n_separation"]["unseparated"]) ==
            sorted([["T_C4_trivial", "T_F2_2_trivial"],
                    ["T_D4_trivial", "T_Q8_trivial"]])),
        "A11_tensor_power_identities": all(
            c["equal"] and c["support"] == 256
            for c in r05["power_identities"]),
        "A12_pt_multiplicativity_on_powers":
            r05["pt_power_multiplicativity"]["multiplicativity_holds"],
        "A13_pt_ledger_and_formula": (
            r06["pt_ledger"]["all_formula_checks_agree"] and
            r06["pt_ranks"]["OA_plus"] == 16 and
            r06["pt_ranks"]["OA_minus"] == 16 and
            r06["pt_ranks"]["m0"] == 14 and
            r06["pt_ranks"]["m1"] == 12 and
            r06["pt_ranks"]["T_D4_trivial"] == 20 and
            r06["pt_ranks"]["T_Q8_trivial"] == 20),
        "A14_oa_R_invariant_separates": (
            r06["oa_separated_n1"] and
            r06["r_invariant_covariance"]["all_covariance_ok"] and
            r06["oa_invariant_R"]["OA_plus"]["R_01"] == "1/84934656" and
            r06["oa_invariant_R"]["OA_minus"]["R_01"] == "-1/5308416"),
        "A15_m0_m1_dual_maxrank_separates": (
            r06["m0_m1_separated_n1"] and
            r06["slice_table"]["m0"]["9"]["maxrank_Wperp"] == 3 and
            r06["slice_table"]["m1"]["9"]["maxrank_Wperp"] == 2 and
            r06["slice_table"]["m1"]["9"]["common_kernel_dim_Wperp"] == 2 and
            r06["slice_table"]["m0"]["9"]["common_kernel_dim_Wperp"] == 1),
        "A16_single_copy_separated_13_of_15": (
            r06["single_copy_separated_pairs"] == 13 and
            r06["single_copy_unseparated_pairs"] == 2 and
            r06["all_n_separated_pairs"] == 11),
        "A17_rigidity_and_refutations": (
            r07["full_rank_singleton_rigidity"]["verified_all_concise"] and
            r07["refuted_lemma_not_used"] and
            r07["pt_filter_non_gl_invariance"]["pt_rank_changed"]),
        "A18_degeneration_obstructions": (
            r08["n_obstructed"] == 17 and
            r08["n_group_only_obstructed"] == 11 and
            r08["n_d4_4party_obstructed"] == 8),
        "A19_subrank_bounds_and_padded_contraction_no_lower_bound": (
            r09["all_group_checks_ok"] and
            r09["oa_reports"][
                "OA_plus_padded_contraction_order4_subrank"] == 1 and
            all(r09["subrank_bounds"][k][
                    "padded_contraction_gives_Q_lower_bound"] is False and
                r09["subrank_bounds"][k]["Q_tilde_exact_status"] ==
                "open in [1, d]" and
                r09["subrank_bounds"][k]["not_asympt_le_diag"]
                for k in group_keys)),
        "A20_class_k_blindness": r10["all_class_k_equal"],
        "A21_contraction_nonmonotonicity_witness":
            r11["contraction_nonmonotonicity_witness"][
                "contraction_monotone_fails"],
        "A22_sources_open_risks": (
            len(r12["sources"]) >= 5 and
            len(r12["open_ledger"]) >= 5 and
            len(r12["residual_risks"]) >= 3),
    }
    failures = sorted(k for k, v in assertions.items() if not v)
    results = {
        "lane": LANE,
        "claim_prefix": "R18AAS-",
        "base_commit": "a597269",
        "checks": checks,
        "assertions": assertions,
        "failures": failures,
        "check_count": len(S.CHECKS),
        "assertion_count": len(assertions),
        "all_assertions_passed": not failures,
    }
    results = sanitize(results)
    text = json.dumps(results, sort_keys=True, indent=2) + "\n"
    assert "Fraction(" not in text
    data_dir = os.path.join(HERE, "data")
    os.makedirs(data_dir, exist_ok=True)
    results_path = os.path.join(data_dir, "results.json")
    with open(results_path, "w", encoding="utf-8") as fh:
        fh.write(text)

    owned = {}
    for name in OWNED_SOURCE_FILES:
        path = os.path.join(HERE, name)
        if os.path.exists(path):
            owned[name] = sha256_file(path)
    test_hash = sha256_file(TEST_FILE) if os.path.exists(TEST_FILE) else None
    claim_count = 0
    claims_path = os.path.join(HERE, "claims.tsv")
    if os.path.exists(claims_path):
        with open(claims_path, encoding="utf-8") as fh:
            claim_count = sum(1 for line in fh if line.startswith("R18AAS-"))
    manifest = {
        "lane": LANE,
        "claim_prefix": "R18AAS-",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(results_path),
        "results_bytes": len(text.encode("utf-8")),
        "check_count": len(S.CHECKS),
        "assertion_count": len(assertions),
        "failures": failures,
        "claim_count": claim_count,
        "owned_sha256": owned,
        "test_file": "tests/test_round18_algebraic_asymptotic_sep.py",
        "test_sha256": test_hash,
        "exact_arithmetic": "int/Fraction(Q), Q(i) pairs, Q(zeta_3) pairs",
        "notes": "deterministic; no floats, RNG, wall clock, third-party "
                 "library or sibling import",
    }
    manifest = sanitize(manifest)
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
    return {"results": results, "manifest": manifest}


if __name__ == "__main__":
    out = run()
    res = out["results"]
    print("checks:", res["check_count"],
          "assertions:", res["assertion_count"],
          "failures:", len(res["failures"]))
    if res["failures"]:
        print("FAILED:", res["failures"])
    print("results_sha256:", out["manifest"]["results_sha256"],
          "bytes:", out["manifest"]["results_bytes"])
