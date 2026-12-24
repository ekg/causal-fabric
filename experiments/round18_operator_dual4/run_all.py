"""Deterministic runner for lane ``round18_operator_dual4``.

Usage::

    python3 -m experiments.round18_operator_dual4.run_all

Writes ``data/results.json`` and ``manifest.json`` in the lane directory.
No wall-clock time, randomness or third-party library is used.
"""

import hashlib
import json
import os

from . import sections as S
from . import LANE, CLAIM_PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
OWNED_SOURCE_FILES = (
    "__init__.py", "core.py", "sections.py", "run_all.py", "notes.md",
    "claims.tsv",
)
TEST_FILE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "tests",
                         "test_round18_operator_dual4.py")


def sanitize(obj):
    if isinstance(obj, dict):
        return {str(k): sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [sanitize(v) for v in obj]
    if isinstance(obj, bool):
        return obj
    if isinstance(obj, (int, str)) or obj is None:
        return obj
    try:
        from fractions import Fraction
        if isinstance(obj, Fraction):
            return str(obj)
    except Exception:
        pass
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
    r01 = raw["C01"]
    r02 = raw["C02"]
    r03 = raw["C03"]
    r04 = raw["C04"]
    r05 = raw["C05"]
    r06 = raw["C06"]
    r07 = raw["C07"]
    r08 = raw["C08"]
    r09 = raw["C09"]
    r10 = raw["C10"]

    dual_table = r04["table"]
    oa_dim_zero = all(
        dual_table["OA_plus"][k]["dim_W_perp"] == 0 and
        dual_table["OA_minus"][k]["dim_W_perp"] == 0
        for k in dual_table["OA_plus"])
    d4_group_dual_max = all(
        dual_table[n]["0,1|23"]["maxrank_W_perp"]["rank"] == 4 and
        dual_table[n]["0,1|23"]["maxrank_W_perp"]["exact"]
        for n in ("C4_triv", "F2_2_triv", "F2_2_pauli", "T_alt"))
    d8_dual_max = all(
        dual_table[n]["0,1|23"]["maxrank_W_perp"]["rank"] == 8 and
        dual_table[n]["0,1|23"]["maxrank_W_perp"]["exact"]
        for n in ("F2_3_triv", "F2_3_k1", "D4_triv", "Q8_triv"))
    d9_dual_max = (dual_table["Z3_2_triv"]["0,1|23"]["maxrank_W_perp"]
                   ["rank"] == 9 and
                   dual_table["Z3_2_triv"]["0,1|23"]["maxrank_W_perp"]
                   ["exact"])
    tsk_sprime_dual_blind = (
        dual_table["T_sk"]["1,2|0"]["maxrank_W_perp"]["rank"] == 3 and
        dual_table["S_prime"]["1,2|0"]["maxrank_W_perp"]["rank"] == 3 and
        dual_table["T_sk"]["1,2|0"]["maxrank_W"]["rank"] == 2 and
        dual_table["S_prime"]["1,2|0"]["maxrank_W"]["rank"] == 3)

    assertions = {
        "A01_sources_and_exact_arithmetic":
            bool(r01["web_search"]["response_id"]) and
            len([f for f in r01["fetch_content"] if f["ok"]]) == 3 and
            "no floats" in r01["exact_arithmetic"],
        "A02_group_cocycle_zero_violations":
            r03["all_cocycle_violations_zero"],
        "A03_all_matched_profiles_match": r03["all_pairs_profile_match"],
        "A04_m0_m1_matched_nonflat_spectra":
            r03["m0_m1_nonflat_spectra"]["charpoly_signature_match_m0_m1"]
            and r03["m0_m1_nonflat_spectra"]["non_flat_both"],
        "A05_t_alt_gl_equivalent_v4":
            r03["t_alt_gl_equivalent_to_f2_2_triv"]["slice_relation_ok"],
        "A06_all_dual_maxrank_entries_exact":
            r04["all_maxrank_entries_exact"],
        "A07_oa_dual_zero_and_d4_dual_full":
            oa_dim_zero and d4_group_dual_max,
        "A08_d8_d9_dual_maxrank_exact":
            d8_dual_max and d9_dual_max,
        "A09_f2_4_dual_maxrank_16_exact":
            r04["f2_4_dual_maxrank_16_exact"],
        "A10_tsk_sprime_maxrank_separation":
            tsk_sprime_dual_blind and
            dual_table["T_sk"]["1,2|0"]["maxrank_W"]["rank"] == 2 and
            dual_table["S_prime"]["1,2|0"]["maxrank_W"]["rank"] == 3,
        "A11_m0_m1_dual_det_separates":
            r05["m0_m1_separated_by_dual_det_factor_pattern"],
        "A12_m0_m1_m1_factor_certificate":
            r05["m0_m1_dual_01_23"]["m1"]["certificate"]
            ["product_identity_ok"] and
            r05["m0_m1_dual_01_23"]["m1"]["certificate"]
            ["q1_irreducible_over_C"] and
            r05["m0_m1_dual_01_23"]["m1"]["certificate"]
            ["q2_irreducible_over_C"],
        "A13_tsk_sprime_dual_cubics_irreducible":
            r05["t_sk_s_prime"]["T_sk"]["dual_det_irreducibility"]
            ["irreducible_over_C"] and
            r05["t_sk_s_prime"]["S_prime"]["dual_det_irreducibility"]
            ["irreducible_over_C"],
        "A14_tsk_slice_det_zero_sprime_factored":
            r05["t_sk_s_prime"]["T_sk"]["slice_det_identically_zero"] and
            bool(r05["t_sk_s_prime"]["S_prime"]["slice_factor_pattern"]),
        "A15_order4_group_slice_det_patterns":
            r05["group_order4_slice_and_dual_det"]["F2_2_pauli"]
            ["irreducible_quadratic"] and
            r05["group_order4_slice_and_dual_det"]["C4_triv"]
            ["frobenius_check"]["frobenius_product_matches"] and
            r05["group_order4_slice_and_dual_det"]["F2_2_triv"]
            ["frobenius_check"]["frobenius_product_matches"] and
            r05["group_order4_dual_det_blind"],
        "A16_c4_v4_qi_equivalence":
            r06["q_i_certificate"]["span_equality"] and
            r06["q_i_certificate"]["P_det_Qi_nonzero"] and
            r06["q_i_certificate"]["Q_det_Qi_nonzero"],
        "A17_epsilon_values":
            r07["values"]["C4_triv"]["I"] == "0" and
            r07["values"]["F2_2_triv"]["I"] == "192" and
            r07["values"]["OA_plus"]["I"] == "96" and
            r07["values"]["OA_minus"]["I"] == "48" and
            r07["values"]["K4"]["I"] == "288" and
            r07["values"]["T_alt"]["I"] == "-192" and
            r07["values"]["<4>_4"]["I"] == "24" and
            r07["values"]["<2>_4"]["I"] == "0",
        "A18_epsilon_covariance_and_sign":
            r07["all_covariance_ok"] and
            r07["t_alt_sign_covariance"]["ok"],
        "A19_epsilon_new_separation_c4_v4":
            r07["new_separation_C4_vs_F2_2_triv"]["separated"],
        "A20_epsilon_d5_noninvariance":
            (not r07["format_obstruction_d5"]["invariant"]),
        "A21_maxrank_dual_axioms_refuted":
            r08["maxrank_W_perp"]["monotone"] is False and
            r08["maxrank_W_perp"]["normalization_fails"] and
            r08["maxrank_W_perp"]["multiplicative"] is False and
            r08["maxrank_W_perp"]["additive"] is False and
            r08["maxrank_W_perp"]["monotonicity_witness"]
            ["strict_increase"] and
            r08["maxrank_W_perp"]["multiplicativity_witness"]["fails"] and
            r08["maxrank_W_perp"]["additivity_witness"]["fails"],
        "A22_dim_dual_axioms_refuted":
            r08["dim_W_perp"]["monotone"] is False and
            r08["dim_W_perp"]["normalization_fails"] and
            r08["dim_W_perp"]["multiplicative"] is False and
            r08["dim_W_perp"]["additive"] is False,
        "A23_minrank_dual_axioms_refuted":
            r08["minrank_W_perp"]["normalization_fails"] and
            r08["minrank_W_perp"]["multiplicative"] is False and
            r08["minrank_W_perp"]["additive"] is False and
            r08["minrank_W_perp"]["multiplicativity_witness"]["fails"] and
            r08["minrank_W_perp"]["multiplicativity_witness"]
            ["I2_tensor_E00_in_product_dual"],
        "A24_epsilon_not_spectral_point":
            r08["epsilon_I"]["normalized_spectral_point"] is False,
        "A25_separations_incomparable":
            r09["all_listed_separations_non_GL_and_incomparable"],
        "A26_unseparated_pairs_recorded":
            len(r09["unseparated_pairs_by_this_lane"]) >= 4 and
            len(r10["open_problems"]) >= 6 and len(r10["no_gos"]) >= 7,
        "A27_definition_caps_declared":
            r02["caps"]["bounded_certificates_certify_finite_facts_only"] and
            r02["fields"] == ["Q (int/Fraction)",
                              "Q(i) (pairs of Fractions, i^2=-1)"],
    }
    failures = sorted(k for k, v in assertions.items() if not v)
    results = {
        "lane": LANE,
        "claim_prefix": CLAIM_PREFIX,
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
            claim_count = sum(1 for line in fh
                              if line.startswith(CLAIM_PREFIX))
    manifest = {
        "lane": LANE,
        "claim_prefix": CLAIM_PREFIX,
        "results_file": "data/results.json",
        "results_sha256": sha256_file(results_path),
        "results_bytes": len(text.encode("utf-8")),
        "check_count": len(S.CHECKS),
        "assertion_count": len(assertions),
        "failures": failures,
        "claim_count": claim_count,
        "owned_sha256": owned,
        "test_file": "tests/test_round18_operator_dual4.py",
        "test_sha256": test_hash,
        "exact_arithmetic": "int/Fraction(Q), Q(i) pairs",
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
