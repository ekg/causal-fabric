"""Deterministic runner for lane ``round18_tensor_subrank5``.

Usage::

    python3 -m experiments.round18_tensor_subrank5.run_all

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
                         "test_round18_tensor_subrank5.py")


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
    assertions = {
        "A01_all_matched_profiles": r02["all_matched"],
        "A02_oa_profile": (r02["tensors"]["OA_plus"]["canonical_ranks"] ==
                           [4, 16, 16, 4, 16, 4, 4] ==
                           r02["tensors"]["OA_minus"]["canonical_ranks"]),
        "A03_m0_m1_profile": (r02["tensors"]["m0"]["canonical_ranks"] ==
                              [4, 12, 12, 4, 12, 4, 4] ==
                              r02["tensors"]["m1"]["canonical_ranks"] and
                              not all(r02["tensors"]["m0"]["flat_flags"])),
        "A04_small_3party_flat": all(
            r02["tensors"][k]["canonical_ranks"] == [3, 3, 3] and
            all(r02["tensors"][k]["flat_flags"])
            for k in ["T_sk", "S_prime", "Y3", "U3", "Alt3"]),
        "A05_d4_q8_profile": (r07["groups"]["D4"]["profile_ranks"] ==
                              [8, 8, 20, 8, 8, 8, 8] ==
                              r07["groups"]["Q8"]["profile_ranks"]),
        "A06_subrank_exact_values": (
            r03["conclusions"]["OA_plus"]["Q"] == 3 and
            r03["conclusions"]["OA_minus"]["Q"] == 3 and
            r03["conclusions"]["m0"]["Q"] == 3 and
            r03["conclusions"]["m1"]["Q"] == 3 and
            r03["conclusions"]["T_sk"]["Q"] == 2 and
            r03["conclusions"]["S_prime"]["Q"] == 2 and
            r03["conclusions"]["U3"]["Q"] == 2 and
            r03["conclusions"]["Alt3"]["Q"] == 2 and
            r03["conclusions"]["Y3"]["Q"] == 3),
        "A07_d4_q8_box7_negative": (
            r03["D4_Q8"]["D4"]["size7_monomial_box_search"]["exhaustive"] and
            not r03["D4_Q8"]["D4"]["size7_monomial_box_search"]["found_size7"] and
            not r03["D4_Q8"]["Q8"]["size7_monomial_box_search"]["found_size7"] and
            r03["D4_Q8"]["D4"]["six_box_certified"]),
        "A08_slice_decomposition": (
            r04["T_sk_equals_Alt3"] and r04["alt3_five_term"]["equals_Alt3"] and
            r04["u3_four_term"]["matches_U3_over_Qi"] and
            r04["slice_certificates"]["T_sk"]["maxrank_witness"]["rank"] == 2 and
            r04["slice_certificates"]["S_prime"]["maxrank_witness"]["rank"] == 3),
        "A09_koszul_bounds": (
            r05["border_rank_conclusions"]["Alt3"]["Rbar"] == 5 and
            r05["border_rank_conclusions"]["T_sk"]["Rbar"] == 5 and
            r05["border_rank_conclusions"]["S_prime"]["Rbar_interval"] == [4, 6] and
            r05["border_rank_conclusions"]["U3"]["Rbar_C"] == 4 and
            all(r05["square_border_lower_bounds"][k]["max_ceil_bound"] == 14
                for k in ["Alt3", "S_prime", "U3"])),
        "A10_oa_invariants": (
            r06["oa_invariants"]["OA_plus"]["I"] == 96 and
            r06["oa_invariants"]["OA_minus"]["I"] == 48 and
            r06["oa_invariants"]["OA_plus"]["det_flattening_01"] == 1 and
            r06["oa_invariants"]["OA_minus"]["det_flattening_01"] == -1 and
            r06["OA_separated_by_absolute_GL_invariant"]),
        "A11_pt_ranks": (
            r06["pt_ranks_01"]["m0"] == 14 and
            r06["pt_ranks_01"]["m1"] == 12 and
            r06["pt_ranks_01"]["OA_plus"] == 16 and
            r06["pt_ranks_01"]["OA_minus"] == 16),
        "A12_d4_q8_wedderburn_rank20": all(
            r07["wedderburn"][k]["phi_rank"] == 8 and
            r07["wedderburn"][k]["transformed_support"] == 20 and
            r07["wedderburn"][k]["char_block_is_512_unit4"] and
            r07["wedderburn"][k]["matrix_block_is_64_K4"] and
            r07["wedderburn"][k]["mixed_nonzero"] == 0 and
            r07["wedderburn"][k]["six_box_diagonal_only"]
            for k in ["D4", "Q8"]) and r07["rank_conclusion"]["R"] == 20 and
            r07["rank_conclusion"]["Rbar"] == 20,
        "A13_asymptotic_intervals": (
            r08["intervals"]["OA_plus"]["R_tilde"] == "[16, 16]" and
            r08["intervals"]["D4"]["Q_tilde"].startswith("[8, 8]") and
            r08["intervals"]["U3"]["R_tilde"].startswith("[3, 3931/1000)")),
        "A14_restriction_ledger": (
            r09["full_rank_singleton_rigidity_applies"] and
            len(r09["pairs"]) == 6),
        "A15_open_ledger": (len(r10["open_problems"]) >= 5 and
                            len(r10["residual_risks"]) >= 3),
    }
    failed = [k for k, v in sorted(assertions.items()) if not v]
    results = {
        "lane": LANE,
        "claim_prefix": "R18TS5-",
        "round": 18,
        "base_commit": "645964e",
        "definitions": raw["C01"]["definitions"],
        "caps": raw["C01"]["caps"],
        "sources": raw["C01"]["sources"],
        "startup_web_search_response_ids":
            raw["C01"]["startup_web_search_response_ids"],
        "startup_fetch_response_ids":
            raw["C01"]["startup_fetch_response_ids"],
        "checks": checks,
        "assertions": assertions,
        "summary": {
            "check_count": len(checks),
            "assertion_count": len(assertions),
            "assertions_passed": len(assertions) - len(failed),
            "failed_assertions": failed,
            "all_assertions_passed": not failed,
        },
        "no_gos": r10["no_gos"],
        "open_problems": r10["open_problems"],
        "residual_risks": r10["residual_risks"],
    }
    if failed:
        raise AssertionError("failed assertions: %r" % (failed,))
    data_path = os.path.join(HERE, "data", "results.json")
    os.makedirs(os.path.dirname(data_path), exist_ok=True)
    payload = json.dumps(sanitize(results), sort_keys=True, indent=2) + "\n"
    with open(data_path, "w", encoding="utf-8") as fh:
        fh.write(payload)
    owned_sha = {}
    for name in OWNED_SOURCE_FILES:
        owned_sha[name] = sha256_file(os.path.join(HERE, name))
    claim_lines = [ln for ln in open(os.path.join(HERE, "claims.tsv"),
                                     encoding="utf-8").read().splitlines()
                   if ln.strip()]
    manifest = {
        "lane": LANE,
        "claim_prefix": "R18TS5-",
        "exact_arithmetic": "int/Fraction(Q) and Q(i) pairs",
        "owned_sha256": owned_sha,
        "results_file": "data/results.json",
        "results_sha256": sha256_file(data_path),
        "results_bytes": len(payload.encode("utf-8")),
        "check_count": len(checks),
        "assertion_count": len(assertions),
        "claim_count": len(claim_lines) - 1,
        "failures": failed,
        "test_file": "tests/test_round18_tensor_subrank5.py",
        "test_sha256": sha256_file(TEST_FILE),
        "notes": "deterministic; exact int/Fraction/Q(i); no floats, RNG, "
                 "wall clock, third-party library or sibling import",
    }
    with open(os.path.join(HERE, "manifest.json"), "w",
              encoding="utf-8") as fh:
        fh.write(json.dumps(sanitize(manifest), sort_keys=True, indent=2) + "\n")
    return results


if __name__ == "__main__":
    r = run()
    print("checks:", r["summary"]["check_count"],
          "assertions:", r["summary"]["assertion_count"],
          "passed:", r["summary"]["all_assertions_passed"])
    for cid, c in sorted(r["checks"].items()):
        print(cid, c["name"], "ok")
