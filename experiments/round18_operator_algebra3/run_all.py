"""Deterministic runner for lane ``round18_operator_algebra3``.

Usage::

    python3 -m experiments.round18_operator_algebra3.run_all

Writes ``data/results.json`` and ``manifest.json`` in the lane directory.
No wall-clock time, randomness or third-party library is used.
"""

import hashlib
import json
import os

from . import sections as S
from . import LANE

HERE = os.path.dirname(os.path.abspath(__file__))
OWNED_SOURCE_FILES = (
    "__init__.py", "core.py", "sections.py", "run_all.py", "notes.md",
    "claims.tsv",
)
TEST_FILE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "tests",
                         "test_round18_operator_algebra3.py")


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
    assertions = {
        "A01_cocycles_zero_violations": r01["all_clean"],
        "A02_group_canonical_ranks": all(
            v["canonical_ranks_match"] for k, v in r02["tensors"].items()
            if k.startswith("T_")),
        "A03_group_all_flat_balanced_concise_connected": all(
            v["all_flat"] and v["balanced"] and v["concise"] and v["connected"]
            for k, v in r02["tensors"].items() if k.startswith("T_")),
        "A04_m0_m1_matched_profile": r02["tensors"]["m0"]["canonical_ranks"] ==
        r02["tensors"]["m1"]["canonical_ranks"] ==
        [4, 12, 12, 4, 12, 4, 4],
        "A05_oa_plus_minus_matched_profile":
            r02["tensors"]["OA_plus"]["canonical_ranks"] ==
            r02["tensors"]["OA_minus"]["canonical_ranks"] ==
            [4, 16, 16, 4, 16, 4, 4],
        "A06_m0_m1_dual_maxrank_separates":
            r04["slice_vectors"]["m0"]["maxrank_Wperp_exact"][2] == 3 and
            r04["slice_vectors"]["m1"]["maxrank_Wperp_exact"][2] == 2,
        "A07_block_spans_multiplications":
            r05["all_block_spans_full"] and
            r05["all_block_multiplications_ok"],
        "A08_probe_determinant_identity_constant_ratio":
            r05["all_probe_ratios_constant"],
        "A09_quadratic_blocks_irreducible":
            r05["all_quadratic_blocks_irreducible"],
        "A10_factor_degree_ledger_total_degree":
            all(row["degree_matches_d"] or row["degree_matches_d_power_n"]
                if "degree_matches_d" in row else
                row["degree_matches_d_power_n"]
                for rows in r06["power_ledgers"].values() for row in rows),
        "A11_all_n_separation_count":
            r06["n_separated_all_n"] == 11 and r06["n_pairs"] == 13,
        "A12_tensor_power_identities": all(
            c["dims_match"] and c["coefficients_identical"]
            for c in r06["tensor_power_identities"]),
        "A13_epsilon_covariance": r07["all_covariance_ok"],
        "A14_R_absolute_invariant": r07["all_R_invariant"],
        "A15_oa_plus_minus_separated_by_R": r08["R_differs"],
        "A16_oa_diagonal_sign_exclusion":
            not r08["delta_00_in_diagonal_sign_span"] and
            r08["diagonal_sign_space_rank"] == 13,
        "A17_m0_m1_pt_ranks_differ":
            r04["pt_ranks"]["m0"]["01"] != r04["pt_ranks"]["m1"]["01"],
        "A18_dual_maxrank_not_monotone":
            not r10["maxrank_Wperp_non_monotone"]["monotone"],
        "A19_normalization_refutations":
            r10["normalization_failures"]["maxrank_Wperp"]["refuted"] and
            r10["normalization_failures"]["slice_det_max_factor_degree"][
                "refuted"],
        "A20_sources_and_open_recorded":
            len(r08 and r10 and S.SOURCES) >= 5,
    }
    failures = sorted(k for k, v in assertions.items() if not v)
    results = {
        "lane": LANE,
        "claim_prefix": "R18OA3-",
        "base_commit": "1c9c316",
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
            claim_count = sum(1 for line in fh if line.startswith("R18OA3-"))
    manifest = {
        "lane": LANE,
        "claim_prefix": "R18OA3-",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(results_path),
        "results_bytes": len(text.encode("utf-8")),
        "check_count": len(S.CHECKS),
        "assertion_count": len(assertions),
        "failures": failures,
        "claim_count": claim_count,
        "owned_sha256": owned,
        "test_file": "tests/test_round18_operator_algebra3.py",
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
