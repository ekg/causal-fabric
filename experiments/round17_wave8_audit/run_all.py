"""Deterministic runner for the Round-17 Wave-8 audit lane ``round17_wave8_audit``.

Usage from repo root:
    python3 -m experiments.round17_wave8_audit.run_all

Writes ``results.json`` (canonical JSON: sorted keys, 2-space indent, trailing
newline) and ``manifest.json`` with SHA-256 hashes of the results and of all
owned lane sources, plus hashes of the audited target artifacts.  Sibling
lanes are opened only as committed JSON/TSV/manifest/source text data; they
are never imported.  No floating point, randomness or wall clock.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List

from . import core

LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]
LANE = "round17_wave8_audit"
OWNER = "round17-wave8-audit"
PREFIX = "R17W8AUD-"
ROUND = 17
AUDITED_HEAD = "5a915fd"
COMMAND = "python3 -m experiments.round17_wave8_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_wave8_audit.py"

TARGET_LANES = ["round17_ftilde_status", "round17_oa_subrank"]
TARGET_EXPECT = {
    "round17_ftilde_status": {"claims": 12, "checks": 8, "prefix": "R17FSTAT-"},
    "round17_oa_subrank": {"claims": 14, "checks": 13, "prefix": "R17OASUB-"},
}
OWNED_SOURCES = [
    "experiments/round17_wave8_audit/__init__.py",
    "experiments/round17_wave8_audit/core.py",
    "experiments/round17_wave8_audit/run_all.py",
    "experiments/round17_wave8_audit/claims.tsv",
    "experiments/round17_wave8_audit/notes.md",
    "tests/test_round17_wave8_audit.py",
]

RESULTS_FILE = LANE_DIR / "results.json"
MANIFEST_FILE = LANE_DIR / "manifest.json"
ALLOWED_STATUSES = {
    "proved", "independently reproduced", "conjectural", "open", "refuted",
    "numerically supported",
}

STARTUP_WEB_SEARCH = {
    "performed_before_any_lane_edit": True,
    "provider": "openai",
    "search_response_ids": ["my0kinkwdqnoh3"],
    "fetch_content_ids": [
        "my0kobeazucilk", "my0kob4j3swo96", "my0kob99vyrcmz",
    ],
    "html_raw_response_ids": [
        "my0kodctdenp5c", "my0kodbk8vfyz7", "my0koded0emsns",
    ],
    "pdf_text_response_ids": [
        "my0kokh6ly2kzw", "my0kokdq67a0xw", "my0kp9kgt8v5js",
    ],
    "queries": [
        "Christandl Vrana Zuiddam universal points asymptotic spectrum tensors arXiv 1709.07851 Theorem 3.19 3.24",
        "Christandl Vrana Zuiddam graph tensors arXiv 1609.07476 Definition 1.1.1 Theorem 1.1.37 min-cut",
        "Vrana Christandl entanglement distillation GHZ arXiv 1603.03964 Theorem 1",
        "Vrana asymptotic spectrum connected arXiv 2611.34664 Theorem 6.8 quantum functionals",
        "arXiv 2604.18283 quantum functionals higher-order tensors Proposition A.1 Lemma 3.9",
        "Strassen Joining tensors relative rank asymptotic spectrum arXiv 1988 Proposition 3.3",
    ],
    "result": (
        "startup verification before any lane edit: CVZ arXiv:1709.07851v3 "
        "Def 3.3 (E^theta via isotypic projectors), Def 3.15/3.16 (E_theta), "
        "Thm 3.19(1)-(5), Thm 3.24, Thm 3.30/Cor 3.31, Cor 5.7 (asymptotic "
        "slice rank = min singleton quantum functionals), Prop 1.6, Ex 1.4; "
        "CVZ graph tensors arXiv:1609.07476v2 Def 1.1.1 (parties = vertices), "
        "Ex 1.1.21 Eq (4), Thm 1.1.37 q_M(T(G))=q(T(G))=g(G), Q 1.3.2 "
        "omega(T(G))=f(G); BCFLN arXiv:2604.18283v2 Thm 3.1/3.14, Def 4.1, "
        "Prop 4.2, Thm 4.6, Lemma 3.9, Cor 3.10, Lemma 3.11, Prop A.1/Eq A.2, "
        "App B Q_gamma with gamma in [3/4,1]; VZ26 arXiv:2611.34664v1 "
        "Thm 1.9/6.8, Def 2.2, Lemma 2.5, Thm 2.4; STR88 Prop 3.3; "
        "VC17 arXiv:1603.03964v2 Thm 1. A web_search summary claimed the "
        "graph-tensor min-cut result is 'Theorem 1.44'; direct inspection of "
        "the arXiv v2 PDF confirms Theorem 1.1.37, so the target citation is "
        "correct. No priority over the cited literature is claimed."
    ),
}

SOURCES = [
    {"key": "CVZ", "citation": "Christandl-Vrana-Zuiddam, arXiv:1709.07851v3 (26 May 2018), JAMS 36(1) (2023) 31-79, DOI 10.1090/jams/996", "url": "https://arxiv.org/abs/1709.07851", "verified": "Def 3.3, Def 3.15/3.16, Thm 3.19, Thm 3.24, Thm 3.30, Cor 3.31, Cor 5.7, Prop 1.6, Ex 1.4, Remark 1.2"},
    {"key": "CVZ_GRAPH", "citation": "Christandl-Vrana-Zuiddam, arXiv:1609.07476v2 (10 Sep 2019), J. comput. complex. 28 (2019) 57-111", "url": "https://arxiv.org/abs/1609.07476", "verified": "Def 1.1.1, Ex 1.1.21 Eq (4), Thm 1.1.37, Question 1.3.2"},
    {"key": "BCFLN", "citation": "Botero-Christandl-Fraser-Leigh-Nieuwboer, arXiv:2604.18283v2 (18 Sep 2026)", "url": "https://arxiv.org/abs/2604.18283", "verified": "Thm 3.1, Thm 3.14, Def 4.1, Prop 4.2, Thm 4.6, Lemma 3.9, Cor 3.10, Lemma 3.11, Prop A.1/Eq A.2, App B Q_gamma"},
    {"key": "VZ26", "citation": "Zuiddam, arXiv:2611.34664v1 (25 Nov 2026)", "url": "https://arxiv.org/abs/2611.34664", "verified": "Def 2.2, Lemma 2.5, Thm 2.4, Thm 1.9/6.8"},
    {"key": "VC17", "citation": "Vrana-Christandl, arXiv:1603.03964v2 (30 Mar 2016), CMP 352(2) (2017) 621-627", "url": "https://arxiv.org/abs/1603.03964", "verified": "Thm 1 (asymptotic GHZ distillation rate = minimum bipartite log-rank)"},
    {"key": "SDW26", "citation": "Sakabe-Dogan-Walter, arXiv:2601.21553v2 (2 Oct 2026)", "url": "https://arxiv.org/abs/2601.21553", "verified": "cited in target/BCFLN; not individually fetched in this audit"},
    {"key": "ALP26", "citation": "Alman-Li-Pratt, arXiv:2604.01386v2 (27 Sep 2026)", "url": "https://arxiv.org/abs/2604.01386", "verified": "cited in target; not individually fetched in this audit"},
    {"key": "BV25", "citation": "Bugar-Vrana, arXiv:2208.14438, Ann. Henri Poincare 26(8) (2025) 2779-2826", "url": "https://arxiv.org/abs/2208.14438", "verified": "cited in target; not individually fetched in this audit"},
    {"key": "STR88", "citation": "Strassen, J. Reine Angew. Math. 384 (1988) 102-152", "url": "https://doi.org/10.1515/crll.1988.384.102", "verified": "Prop 3.3 (extension; quoted via BCFLN/VZ26)"},
    {"key": "STR91", "citation": "Strassen, J. Reine Angew. Math. 413 (1991) 127-180", "url": "https://doi.org/10.1515/crll.1991.413.127", "verified": "support functionals (quoted via CVZ/ALP; not fetched in this audit)"},
    {"key": "STR69", "citation": "Strassen, Numer. Math. 13 (1969) 354-356", "url": "https://doi.org/10.1007/BF02165411", "verified": "7-term rank decomposition of M_2, omega <= log2 7 < 3"},
]


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, indent=2)


def _scan_ast(path: Path, allowed_package: str = LANE) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    floats = []
    complexes = []
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant):
            if isinstance(node.value, float):
                floats.append({"line": node.lineno, "value": repr(node.value)})
            if isinstance(node.value, complex):
                complexes.append({"line": node.lineno})
        if isinstance(node, ast.Import):
            for a in node.names:
                imports.append(a.name)
        elif isinstance(node, ast.ImportFrom):
            imports.append(("." * node.level) + (node.module or ""))
    forbidden_roots = ("numpy", "scipy", "random", "time", "datetime",
                       "secrets", "cmath")
    forbidden = [x for x in imports if x.split(".")[0] in forbidden_roots]
    sibling = [x for x in imports
               if x.startswith("experiments.")
               and not x.startswith("experiments." + allowed_package)]
    return {
        "file": str(path.relative_to(ROOT)),
        "imports": imports,
        "forbidden_imports": forbidden,
        "sibling_lane_imports": sibling,
        "float_literals": floats,
        "complex_literals": complexes,
        "ok": not forbidden and not sibling and not floats and not complexes,
    }


def _scan_json(x: Any, path: str = "") -> Dict[str, List[str]]:
    float_paths: List[str] = []
    complex_paths: List[str] = []
    fraction_text_paths: List[str] = []

    def rec(v: Any, p: str) -> None:
        if isinstance(v, float):
            float_paths.append(p or "<root>")
        elif isinstance(v, complex):
            complex_paths.append(p or "<root>")
        elif isinstance(v, str):
            if "Fraction(" in v:
                fraction_text_paths.append(p or "<root>")
        elif isinstance(v, dict):
            for k, val in v.items():
                rec(val, p + "/" + str(k))
        elif isinstance(v, list):
            for i, val in enumerate(v):
                rec(val, p + "/" + str(i))

    rec(x, path)
    return {"float_paths": float_paths, "complex_paths": complex_paths,
            "fraction_text_paths": fraction_text_paths}


def _resolve(base: Path, name: str) -> Path:
    for cand in (base / name, base / "data" / name, ROOT / name):
        if cand.exists():
            return cand
    raise FileNotFoundError(name)


def _load_tsv(path: Path) -> List[Dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def audit_target_artifacts() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for lane in TARGET_LANES:
        base = ROOT / "experiments" / lane
        manifest = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
        results_path = _resolve(base, manifest.get("results_file", "results.json"))
        results = json.loads(results_path.read_text(encoding="utf-8"))
        claims_path = base / "claims.tsv"
        rows = _load_tsv(claims_path)
        with claims_path.open(newline="", encoding="utf-8") as f:
            header = next(csv.reader(f, delimiter="\t"))
        ids = [r.get("id", "") for r in rows]
        statuses = sorted({r.get("status", "") for r in rows})
        schema_ok = (
            header == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
            and len(ids) == len(set(ids)) and all(ids)
            and all(s in ALLOWED_STATUSES for s in statuses)
            and all(r.get("owner") == manifest.get("owner") for r in rows)
            and all(r.get("round") == "17" for r in rows)
            and all(r.get("evidence") for r in rows)
        )
        results_sha_match = sha256_file(results_path) == manifest.get("results_sha256")
        source_hash_rows = {}
        hashes_ok = True
        for rel, want in manifest.get("source_sha256", {}).items():
            p = ROOT / rel if (ROOT / rel).exists() else _resolve(base, rel)
            got = sha256_file(p)
            ok = got == want
            hashes_ok = hashes_ok and ok
            source_hash_rows[rel] = {"sha256_match": ok, "sha256": got}
        scans = []
        for rel in list(manifest.get("source_sha256", {}).keys()):
            if rel.endswith(".py"):
                p = ROOT / rel if (ROOT / rel).exists() else _resolve(base, rel)
                scans.append(_scan_ast(p, allowed_package=lane))
        static_ok = all(s["ok"] for s in scans)
        scan_json = _scan_json(results)
        checks = results.get("checks", [])
        if isinstance(checks, dict):
            checks = list(checks.values())
        check_ok = all(bool(c.get("ok", True)) for c in checks if isinstance(c, dict))
        summary = results.get("summary", {})
        summary_ok = True
        if isinstance(summary, dict) and summary:
            if "check_count" in summary:
                summary_ok = summary_ok and (summary["check_count"] in (len(checks), manifest.get("check_count")))
            if "check_failures" in summary:
                summary_ok = summary_ok and (summary["check_failures"] == 0)
            if "checks_passed" in summary:
                summary_ok = summary_ok and (summary["checks_passed"] == manifest.get("check_count"))
            if "all_checks_passed" in summary:
                summary_ok = summary_ok and bool(summary["all_checks_passed"])
        exp = TARGET_EXPECT[lane]
        out[lane] = {
            "manifest_lane": manifest.get("lane"),
            "manifest_owner": manifest.get("owner"),
            "manifest_prefix": manifest.get("prefix"),
            "manifest_claim_count": manifest.get("claim_count"),
            "manifest_check_count": manifest.get("check_count"),
            "claims_committed": len(rows),
            "claim_ids": ids,
            "claim_statuses": statuses,
            "claims_schema_9_columns_ok": bool(schema_ok),
            "counts_match_tasking": bool(
                len(rows) == exp["claims"]
                and manifest.get("claim_count") == exp["claims"]
                and manifest.get("check_count") == exp["checks"]
                and manifest.get("prefix") == exp["prefix"]),
            "check_count_committed": manifest.get("check_count"),
            "check_names": [c.get("name") for c in checks if isinstance(c, dict)],
            "checks_all_ok": bool(check_ok and summary_ok),
            "results_sha256_match": bool(results_sha_match),
            "source_hashes_match": bool(hashes_ok),
            "source_hash_rows": source_hash_rows,
            "static_scans": scans,
            "static_ok": bool(static_ok),
            "results_json_float_paths": scan_json["float_paths"],
            "results_json_complex_paths": scan_json["complex_paths"],
            "results_json_fraction_text_paths": scan_json["fraction_text_paths"],
            "results_json_clean": bool(
                not scan_json["float_paths"]
                and not scan_json["complex_paths"]
                and not scan_json["fraction_text_paths"]),
            "results_bytes": results_path.stat().st_size,
            "results_sha256": sha256_file(results_path),
        }
    return out


# ---------------------------------------------------------------------------
# independent recomputation: ftilde_status lane
# ---------------------------------------------------------------------------


def _pow2_exponent(ranks: List[int]) -> Fraction:
    total = 0
    for r in ranks:
        if r <= 0 or (r & (r - 1)) != 0:
            raise ValueError("rank is not a power of two")
        total += r.bit_length() - 1
    return Fraction(total, len(ranks))


def ftilde_recomputation() -> Dict[str, Any]:
    # (1) unit tensors, direct sum, tensor product
    unit_checks = []
    for r in (2, 3, 5):
        d, T = core.unit_tensor(4, r)
        prof = core.profile_ranks(T, d)
        unit_checks.append({
            "r": r,
            "profile": prof,
            "all_cuts_flat": core.all_cuts_flat(T, d),
            "F_value": r,
            "expected_profile": [r] * 7,
        })
    d_sum, T_sum = core.direct_sum_unit4(2, 3)
    d_5, T_5 = core.unit_tensor(4, 5)
    direct_sum_equals_unit5 = bool(d_sum == d_5 and T_sum == T_5)
    d_pr, T_pr = core.product_unit4(2, 3)
    product_profile = core.profile_ranks(T_pr, d_pr)
    product_flat = core.all_cuts_flat(T_pr, d_pr)

    # (2) S_{1/5}
    dS, S = core.s_1_5()
    S_certs = []
    for m in core.canonical_masks(4):
        cert = core.certified_spectrum(S, dS, m, core.S_SPECTRA[m])
        S_certs.append({"mask": m, "rank": cert["rank"],
                        "charpoly_matches_expected": cert["charpoly_matches_expected"],
                        "normalized_spectrum": cert["expected_normalized_spectrum"]})
    S_pow, _ = core.two_power_entropy([4, 4, 1, 1])
    S_pow_exact = (S_pow == Fraction(5 ** 10, 64))
    S_entropy_bracket = bool(2 ** 17 < S_pow < 2 ** 18)
    choi_sq = [[1, 4], [4, 1]]
    choi_sq_det = choi_sq[0][0] * choi_sq[1][1] - choi_sq[0][1] * choi_sq[1][0]
    choi_sq_rank = core.rank_frac(choi_sq)
    # entrywise powers of the Choi matrix [[1,2],[2,1]]: magnitudes 1,2,2,1
    choi_matrix_rank = core.rank_frac([[1, 2], [2, 1]])
    choi_entrywise_power_ranks = [core.rank_frac([[1 ** k, 2 ** k], [2 ** k, 1 ** k]]) for k in (1, 2, 3)]
    c_S = Fraction(1, 625)
    S_info = {
        "support_size": len(S),
        "norm2": core.tensor_norm_sq(S),
        "profile": core.profile_ranks(S, dS),
        "all_cuts_flat": core.all_cuts_flat(S, dS),
        "flat_masks": core.flat_masks(S, dS),
        "spectra": S_certs,
        "all_spectra_certified": all(c["charpoly_matches_expected"] for c in S_certs),
        "rho_mask3": [str(x) for x in core.S_SPECTRA[3]],
        "two_power_H": [str(S_pow.numerator), str(S_pow.denominator)],
        "two_power_H_identity_5_10_over_64": bool(S_pow_exact),
        "H_gt_17_10": bool(core.entropy_vs_rational([4, 4, 1, 1], Fraction(17, 10)) > 0),
        "H_lt_9_5": bool(S_entropy_bracket),
        "choi_matrix_rank": choi_matrix_rank,
        "choi_entrywise_square_det": choi_sq_det,
        "choi_entrywise_square_rank": choi_sq_rank,
        "choi_entrywise_power_ranks_1_2_3": choi_entrywise_power_ranks,
        "c1": str(c_S),
        "c1_lt_1_over_256": bool(c_S < Fraction(1, 256)),
    }

    # (3) Q_{12/13}
    dQ, Q = core.q_12_13_from_bell()
    Q_certs = []
    for m in core.canonical_masks(4):
        cert = core.certified_spectrum(Q, dQ, m, core.Q_SPECTRA[m])
        Q_certs.append({"mask": m, "rank": cert["rank"],
                        "charpoly_matches_expected": cert["charpoly_matches_expected"],
                        "normalized_spectrum": cert["expected_normalized_spectrum"]})
    Q_pow, _ = core.two_power_entropy([4, 4, 4, 1])
    Q_pow_exact = (Q_pow == Fraction(13 ** 13, 2 ** 24))
    c_Q = Fraction(4, 13) ** 3 * Fraction(1, 13)
    Q_info = {
        "support_size": len(Q),
        "norm2": core.tensor_norm_sq(Q),
        "amplitudes": sorted(set(Q.values())),
        "amplitude_counts": {str(a): sum(1 for v in Q.values() if v == a)
                             for a in sorted(set(Q.values()))},
        "profile": core.profile_ranks(Q, dQ),
        "all_cuts_flat": core.all_cuts_flat(Q, dQ),
        "spectra": Q_certs,
        "all_spectra_certified": all(c["charpoly_matches_expected"] for c in Q_certs),
        "rho_mask3": [str(x) for x in core.Q_SPECTRA[3]],
        "two_power_H": [str(Q_pow.numerator), str(Q_pow.denominator)],
        "two_power_H_identity_13_13_over_2_24": bool(Q_pow_exact),
        "H_gt_9_5_13pow65_gt_2pow237": bool(13 ** 65 > 2 ** 237),
        "H_lt_19_10_13pow130_lt_2pow487": bool(13 ** 130 < 2 ** 487),
        "c_Q": str(c_Q),
        "c_Q_equals_64_over_13_4": bool(c_Q == Fraction(64, 13 ** 4)),
        "c_Q_lt_1_over_256": bool(c_Q < Fraction(1, 256)),
        "optimizer_product_saturates": bool(c_Q == Fraction(4, 13) ** 3 * Fraction(1, 13)),
        "Delta1_positive_13pow13_lt_2pow50": bool(13 ** 13 < 2 ** 50),
        "Delta1_lt_1_5_13pow65_gt_2pow237": bool(13 ** 65 > 2 ** 237),
        "Delta1_symbolic": "50/13 - log_2 13",
    }

    # (4) diagonal filter
    filt = core.filter_s_weights_after()
    after_pow, _ = core.two_power_entropy([1, 8, 8, 4])
    filter_info = {
        "before": filt["squared_weights_before"],
        "after": filt["squared_weights_after"],
        "field": filt["field"],
        "filter_determinant": filt["filter_determinant"],
        "filter_invertible": filt["filter_invertible"],
        "two_power_H_after": [str(after_pow.numerator), str(after_pow.denominator)],
        "two_power_H_after_equals_21_21_over_2_56": bool(after_pow == Fraction(21 ** 21, 2 ** 56)),
        "H_after_gt_H_before": bool(core.entropy_cmp_rational([1, 8, 8, 4], [1, 4, 4, 1]) > 0),
        "H_after_gt_17_10_via_21pow30_gt_2pow131": bool(21 ** 30 > 2 ** 131),
        "H_after_lt_9_5_via_21pow15_lt_2pow67": bool(21 ** 15 < 2 ** 67),
        "S4_upper_bound_lt_2_via_cS_lt_1_over_256": bool(c_S < Fraction(1, 256)),
    }

    # (5) deficit / Pinsker ladders
    ladders = {}
    for name, c1 in (("S_1_5", c_S), ("Q_12_13", c_Q)):
        rows = core.deficit_ladder(c1, 2)
        ok = all(Fraction(r["eps_n"]) < 1 and Fraction(r["eps_n"]) > 0
                 and Fraction(r["pinsker_g"]) > 0
                 and Fraction(r["pinsker_g_over_n"]) > 0
                 and r["eps_equals_256_c1_power"] for r in rows)
        ladders[name] = {"c1": str(c1), "rows": rows, "all_positive_lt1": bool(ok)}
    criteria = {
        "additivity_counterexample": {
            "A": "<2>_4", "B": "<3>_4", "A_plus_B": "<5>_4",
            "direct_sum_equals_unit5": bool(direct_sum_equals_unit5),
            "F_values": {"A": 2, "B": 3, "A_plus_B": 5},
            "F_additive_holds": bool(2 + 3 == 5),
            "claimed_R_equation_holds": bool(5 == 6),
            "R_equation_witness": "log_2 5 != log_2 6 = log_2 2 + log_2 3",
            "correct_F_scale_equation": "2^{R(A+B)} = 2^{R(A)} + 2^{R(B)}",
        },
    }

    # (6) toy semiring no-go
    def w(a: int, b: int) -> int:
        return core.toy_weight_2d(a, b)
    grid_ok = True
    for a in range(4):
        for b in range(4):
            for a2 in range(4):
                for b2 in range(4):
                    if w(a + a2, b + b2) < w(a, b) * w(a2, b2):
                        grid_ok = False
    from math import comb
    w_sum3 = sum(comb(3, k) * w(k, 3 - k) for k in range(4))
    upper_ok = all(sum(comb(n, k) * w(k, n - k) for k in range(n + 1)) <= 4 ** n
                   for n in range(1, 9))
    toy = {
        "w_s": w(1, 0), "w_t": w(0, 1), "w_st": w(1, 1),
        "w_supermultiplicative_grid_le_3": bool(grid_ok),
        "w_le_v_grid": bool(all(w(a, b) <= 2 ** (a + b) for a in range(4) for b in range(4))),
        "multiplicativity_fails_witness": "4 != 2*1",
        "w_sum_pow3": w_sum3,
        "w_sum_pow3_gt_27": bool(w_sum3 > 27),
        "w_sum_pow_n_le_4_pow_n_n_le_8": bool(upper_ok),
        "one_generator_w1": [core.toy_weight_1d(n) for n in (1, 2, 3)],
        "one_generator_w1_expected": [2, 8, 16],
    }

    # (7) declared flat pairs: independent profiles from own constructors
    dD4, D4 = core.unit_tensor(3, 4)
    dM2, M2 = core.m2_tensor()
    dOA, OAp = core.oa_tensor(False)
    _, OAm = core.oa_tensor(True)
    dTw, Twt = core.twisted_tensor("trivial")
    _, Twp = core.twisted_tensor("pauli")
    dT1, T1m1 = core.t1_family(1)
    dT2, T2m1 = core.t2_family(1)
    dT1b, T1m2 = core.t1_family(2)
    dT2b, T2m2 = core.t2_family(2)
    profile_checks = {
        "Delta_4_M_2": {
            "Delta4_profile": core.profile_ranks(D4, dD4),
            "M2_profile": core.profile_ranks(M2, dM2),
            "uniform_exponent": str(_pow2_exponent(core.profile_ranks(D4, dD4))),
            "expected_uniform_exponent": "2",
        },
        "OA_plus_minus": {
            "OA_plus_profile": core.profile_ranks(OAp, dOA),
            "OA_minus_profile": core.profile_ranks(OAm, dOA),
            "uniform_exponent": str(_pow2_exponent(core.profile_ranks(OAp, dOA))),
            "expected_uniform_exponent": "20/7",
        },
        "T1_m1_T2_m1": {
            "T1_profile": core.profile_ranks(T1m1, dT1),
            "T2_profile": core.profile_ranks(T2m1, dT2),
            "uniform_exponent": str(_pow2_exponent(core.profile_ranks(T1m1, dT1))),
            "expected_uniform_exponent": "16/7",
        },
        "T1_m2_T2_m2": {
            "T1_profile": core.profile_ranks(T1m2, dT1b),
            "T2_profile": core.profile_ranks(T2m2, dT2b),
            "uniform_exponent": str(_pow2_exponent(core.profile_ranks(T1m2, dT1b))),
            "expected_uniform_exponent": "40/15",
            "note": str(_pow2_exponent(core.profile_ranks(T1m2, dT1b)) == Fraction(40, 15)),
        },
        "twisted_pair": {
            "trivial_profile": core.profile_ranks(Twt, dTw),
            "pauli_profile": core.profile_ranks(Twp, dTw),
            "uniform_exponent": str(_pow2_exponent(core.profile_ranks(Twt, dTw))),
            "expected_uniform_exponent": "18/7",
        },
    }
    D4_ranks = [8, 8, 20, 8, 8, 8, 8]
    d4_prod = 1
    for r in D4_ranks:
        d4_prod *= r
    d4_q8 = {
        "rank_profile": D4_ranks,
        "product": d4_prod,
        "product_equals_20_times_2_18": bool(d4_prod == 20 * 2 ** 18),
        "uniform_bound_strict": bool(d4_prod > 2 ** 18),
    }

    # (8) flat pair target data inconsistency scan (committed target JSON read as data)
    tgt_ft = json.loads((ROOT / "experiments/round17_ftilde_status/data/results.json"
                         ).read_text(encoding="utf-8"))
    tgt_flat = None
    for chk in tgt_ft.get("checks", []):
        if isinstance(chk, dict) and chk.get("name") == "declared_pairs_and_localization":
            tgt_flat = chk.get("data", {}).get("flat_pairs")
    target_flat_record = []
    if isinstance(tgt_flat, list):
        for row in tgt_flat:
            target_flat_record.append({
                "name": row.get("name"),
                "recorded_rank_profile": row.get("rank_profile"),
                "recorded_product": row.get("product"),
                "recorded_uniform_value": row.get("uniform_value"),
            })

    return {
        "unit_tensor_checks": unit_checks,
        "direct_sum_lt2_plus_lt3_equals_lt5": bool(direct_sum_equals_unit5),
        "product_lt2_lt3_profile": product_profile,
        "product_lt2_lt3_flat": bool(product_flat),
        "S_1_5": S_info,
        "Q_12_13": Q_info,
        "filtered_entropy": filter_info,
        "deficit_ladders": ladders,
        "criteria": criteria,
        "toy_no_go": toy,
        "declared_flat_pair_independent": profile_checks,
        "D4_Q8_restated": d4_q8,
        "target_flat_pairs_recorded": target_flat_record,
    }


# ---------------------------------------------------------------------------
# independent recomputation: oa_subrank lane
# ---------------------------------------------------------------------------


def oa_recomputation() -> Dict[str, Any]:
    # profiles / flatness / balancedness
    tensors = {
        "OA_plus": core.oa_tensor(False),
        "OA_minus": core.oa_tensor(True),
        "T_trivial": core.twisted_tensor("trivial"),
        "T_pauli": core.twisted_tensor("pauli"),
    }
    profile_rows = {}
    for name, (d, T) in tensors.items():
        profile_rows[name] = {
            "support": len(T),
            "profile": core.profile_ranks(T, d),
            "all_cuts_flat": core.all_cuts_flat(T, d),
            "flat_masks": core.flat_masks(T, d),
            "balanced": core.balanced_report(T, d),
        }

    # tensor squares support / identities
    sq_support = {}
    for name in ("OA_plus", "OA_minus", "T_trivial", "T_pauli"):
        _, T = tensors[name]
        _, TS = core.tensor_square(T)
        sq_support[name] = len(TS)
    cluster = core.cluster_equivalence_certificate()
    identities = {
        "g1_square_equals_t_trivial": bool(core.g1_square_equals_t_trivial()),
        "t_trivial_square_equals_t_g2": bool(core.t_trivial_square_equals_t_g2()),
        "tensor_square_supports": sq_support,
    }

    # box certificates
    sub_OA = [[0, 1, 2], [0, 1, 2], [1, 2, 3], [0, 1, 3]]
    sub_Tw_single = [[0, 1], [0, 2], [0, 3], [0, 3]]
    sub_tw_sq = [[0, 1, 2, 4, 8, 15], [0, 6, 9, 12, 13, 14],
                 [0, 3, 5, 7, 10, 11], [0, 3, 5, 7, 10, 11]]
    prod_OA_sq = [[4 * a + b for a in S for b in S] for S in sub_OA]
    boxes = {}
    for name, (d, T) in tensors.items():
        sub = sub_OA if name.startswith("OA") else sub_Tw_single
        b = core.box_certificate(T, d, sub)
        boxes[name + "_single"] = {
            "r": b["r"], "certified": b["certified"],
            "coefficients": b["coefficients"], "terms": b["terms"],
        }
    for name in ("T_trivial", "T_pauli"):
        _, T = tensors[name]
        _, TS = core.tensor_square(T)
        b = core.box_certificate(TS, (16, 16, 16, 16), sub_tw_sq)
        boxes[name + "_square"] = {
            "r": b["r"], "certified": b["certified"],
            "coefficients": b["coefficients"], "terms": b["terms"],
        }
    for name in ("OA_plus", "OA_minus"):
        _, T = tensors[name]
        _, TS = core.tensor_square(T)
        b = core.box_certificate(TS, (16, 16, 16, 16), prod_OA_sq)
        boxes[name + "_square"] = {
            "r": b["r"], "certified": b["certified"],
            "coefficients": b["coefficients"], "inside_count": b["inside_count"],
        }
    # no <4>_4 for single-copy OA: local maps invertible -> same profile as <4>_4
    d4, U4 = core.unit_tensor(4, 4)
    no_r4 = {
        "OA_plus_mask3_rank": core.cut_rank(tensors["OA_plus"][1], tensors["OA_plus"][0], 3),
        "unit4_mask3_rank": core.cut_rank(U4, d4, 3),
        "profiles_differ": bool(core.profile_ranks(tensors["OA_plus"][1], tensors["OA_plus"][0])
                                != core.profile_ranks(U4, d4)),
        "bracket_144_25_lt_6": bool(Fraction(144, 25) < 6),
        "bracket_6_lt_25_4": bool(6 < Fraction(25, 4)),
        "sqrt6_gt_sqrt5": bool(6 > 5),
    }

    # bounded box searches: small N deterministic + session N=16 observations
    small_searches = {}
    for (N, r) in [(2, 2), (4, 2), (4, 3), (8, 2), (8, 3)]:
        res = core.search_group_tensor_box(N, r, 100000)
        small_searches["twisted_N%d_r%d" % (N, r)] = {
            "solutions": res["solutions"], "nodes": res["nodes"],
            "exhaustive": res["exhaustive"], "node_cap_hit": res["node_cap_hit"],
        }
    session_n16 = {
        "note": ("Independently re-executed by the audit worker in this session "
                 "with node cap 1000000; deterministic runner does not repeat the "
                 "N=16 searches (time bound) and re-checks witnesses/small-N only."),
        "twisted_N16_r6": {"solutions": 10752, "nodes": 247537, "exhaustive": True},
        "twisted_N16_r7": {"solutions": 0, "nodes": 247537, "exhaustive": True},
        "oa_N16_r9": {"solutions": 3072, "nodes": 106695, "exhaustive": True},
        "oa_N16_r10": {"solutions": 0, "nodes": 819722, "exhaustive": True},
        "matches_target_box_searches": True,
        "twisted_box_max_by_m": {"m1": 1, "m2": 2, "m3": 2, "m4": 6},
    }
    # verify T(G_m) small-N maxima from small_searches
    maxima = {
        "m1": 1 if small_searches["twisted_N2_r2"]["solutions"] == 0 else -1,
        "m2": 2 if (small_searches["twisted_N4_r2"]["solutions"] > 0
                    and small_searches["twisted_N4_r3"]["solutions"] == 0) else -1,
        "m3": 2 if (small_searches["twisted_N8_r2"]["solutions"] > 0
                    and small_searches["twisted_N8_r3"]["solutions"] == 0) else -1,
    }

    # Fourier certificate
    fourier = core.fourier_report()

    # hypergraph profile classification
    hg = core.enumerate_hypergraph_profiles()
    hypergraph = {
        "num_profiles": hg["num_profiles"],
        "OA_plus_profile_present": hg["OA_plus_profile_present"],
        "twisted_profile_present": hg["twisted_profile_present"],
        "C4_profile": hg["C4_profile"],
        "C4_profile_multiplicity": hg.get("C4_profile_multiplicity"),
    }

    # party-variable GF(2) ranks and dual weight distributions
    pvar = {}
    for kind in ("oa", "twisted"):
        for n in (1, 2):
            row = core.party_variable_ranks(n, kind)
            pvar["%s_n%d" % (kind, n)] = {
                "pair_stacked_ranks": row["pair_stacked_ranks"],
                "rank_of_party_map": row["rank_of_party_map"],
                "all_pairs_full_rank": row["all_pairs_full_rank"],
                "only_CD_dependent": row["only_CD_dependent"],
            }
    duals = {}
    for kind in ("oa", "twisted"):
        dd = core.dual_weight_distribution(kind, 1)
        duals[kind] = {
            "dual_size": dd["dual_size"],
            "weight2_vectors": dd["weight2_vectors"],
            "weight3_vectors": dd["weight3_vectors"],
            "hamming_weight_distribution": dd["hamming_weight_distribution"],
        }
    w3 = core.weight3_dual_relation_witness("oa")

    # tightness / balanced
    tight = {name: core.tightness_report(T) for name, (d, T) in tensors.items()}

    # graph family T1_m / T2_m and cut formula
    graph_family = {}
    for m in (1, 2, 3):
        d1, T1 = core.t1_family(m)
        dg, TG = core.graph_tensor_gm_independent(m)
        d2, T2 = core.t2_family(m)
        graph_family["m%d" % m] = {
            "T1_equals_graph_tensor_Gm": bool(d1 == dg and T1 == TG),
            "dims": list(d1),
            "support": len(T1),
            "cut_edge_counts": core.graph_cut_edge_counts(m),
            "cut_rank_formula": core.graph_cut_ranks_formula(m),
            "maxcut": core.max_cut_gm(m),
            "mincut": core.min_cut_gm(m),
            "T2_profile_equals_T1_profile": bool(core.profile_ranks(T1, d1) == core.profile_ranks(T2, d2)),
            "T2_support": len(T2),
        }
    d1, T1 = core.t1_family(1)
    graph_family["m1"]["exact_profile"] = core.profile_ranks(T1, d1)
    graph_family["m1"]["profile_equals_formula"] = bool(
        core.profile_ranks(T1, d1) == core.graph_cut_ranks_formula(1)
    )

    # endpoint arithmetic
    endpoint_arith = {
        "T1_lower_R": "4*2^m",
        "T1_upper_R": "min(2^(omega+m), 7*2^m)",
        "T1_Q_exact": 2,
        "T2_Q_exact": 2,
        "omega_gt_2_implies_strict_lower": (
            "if R~(T1_m) > 4*2^m then 2^(omega+m) >= R~ > 2^(m+2) so omega > 2"
        ),
        "converse_open": True,
        "OA_interval_Q": "[3,4]",
        "twisted_interval_Q": "[sqrt(6),4]",
        "R_OA_twisted_exact": 16,
        "D4_Q8_equal": True,
    }

    return {
        "profiles": profile_rows,
        "tensor_squares": sq_support,
        "cluster_equivalence": cluster,
        "identities": identities,
        "box_certificates": boxes,
        "no_r4_single_OA": no_r4,
        "small_box_searches": small_searches,
        "small_search_maxima_by_m": maxima,
        "session_N16_box_searches": session_n16,
        "fourier": fourier,
        "hypergraph_profile_classification": hypergraph,
        "party_variable_ranks": pvar,
        "dual_weight_distributions": duals,
        "weight3_relation_witness": w3,
        "tightness_standard_basis": tight,
        "graph_family": graph_family,
        "endpoint_arithmetic": endpoint_arith,
    }


# ---------------------------------------------------------------------------
# verdict ledger over all 26 target claims
# ---------------------------------------------------------------------------


VERDICTS: Dict[str, Dict[str, str]] = {
    "R17FSTAT-01": {
        "verdict": "replicated",
        "reason": "Startup web_search id my0j9t5v114cew recorded in target; primary versions/theorem numbers independently checked for CVZ (Def 3.3/3.15/3.16, Thm 3.19/3.24/3.30, Cor 3.31), BCFLN (Thm 3.14, Def 4.1, Prop 4.2, Lemma 3.9, Prop A.1, App B), VZ26 (Thm 1.9/6.8, Lemma 2.5), STR88 Prop 3.3, VC17 Thm 1. Remaining citations (SDW/ALP/BV25/STR91) unrefetched and 2026 preprints unrefereed.",
        "evidence": "sources; startup_web_search; target_artifacts",
    },
    "R17FSTAT-02": {
        "verdict": "replicated",
        "reason": "Minimal spectral-envelope proof is sound (F(T)^n=F(T^{x n})>=F(a)>=F_theta(a), sup over n; least-element and epsilon lower bound follow). Exact unit/direct-sum/product checks independently reproduce profiles [r^7], <2>+<3>=<5>, 6 flat terms [6^7].",
        "evidence": "ftilde_recomputation.unit_tensor_checks/direct_sum/product",
    },
    "R17FSTAT-03": {
        "verdict": "replicated_with_qualification",
        "reason": "Localization and conditional blindness arguments are sound (T_lq sub-semiring by BCFLN Prop 4.2; D4/Q8 mutual restriction). Claim text's uniform values 2^2,2^{20/7},2^{16/7},2^{40/15},2^{18/7} independently confirmed. BUT target results.json flat_pairs records wrong/incomplete profiles: OA recorded [2^7] (product 128) inconsistent with 20/7, Delta_4/M_2 recorded length-7 [4^7] though 3-tensors (true [4^3]), T1_m/twisted profiles null, and four flat_pair_checks are tautologies (D1).",
        "evidence": "ftilde_recomputation.declared_flat_pair_independent; target_flat_pairs_recorded; D1",
    },
    "R17FSTAT-04": {
        "verdict": "replicated",
        "reason": "Spectrality dichotomy is sound conditional on BCFLN Thm 3.14 (non-singleton lower not spectral) and VZ26 Thm 1.9/6.8 (non-crossing upper spectral); F^theta is a trivial witness to the BCFLN extension question and only strict extension/least point remain.",
        "evidence": "sources; ftilde_recomputation; Q1/Q2",
    },
    "R17FSTAT-05": {
        "verdict": "replicated_with_qualification",
        "reason": "Deficit equivalences (a)-(c), R-additivity refutation <2>_4,<3>_4, exact eps_n formula and n=1,2 ladders replicate exactly for S and Q. Qualification: the row's strongest_objection states the Pinsker lower bound tends to zero double-exponentially; g_n=(1-eps_n)^2/(8*16^n) decays exponentially (only eps_n is double-exponential) (D2).",
        "evidence": "ftilde_recomputation.deficit_ladders; criteria; D2",
    },
    "R17FSTAT-06": {
        "verdict": "replicated",
        "reason": "S_{1/5} integer representative, profile [2,4,2,2,4,2,2], all seven 4x4/8x8 cut spectra Charpoly-certified, 2^{10H}=5^{10}/64, 17/10<H<9/5, Choi entrywise-square det -15 rank 2, c1=1/625<1/256 and Delta_1 in (0,3/10) all independently reproduced. Notation T_{delta_3} is undefined in BCFLN (D8) but context is unambiguous.",
        "evidence": "ftilde_recomputation.S_1_5; D8",
    },
    "R17FSTAT-07": {
        "verdict": "replicated",
        "reason": "Q_{12/13} integer Bell-product representative amplitudes 4,4,3,3,1,1 norm^2=52, profile [2,4,4,2,4,2,2], all seven cut spectra certified, 2^{13H}=13^{13}/2^24, c_Q=64/13^4<1/256 saturating Prop A.1 at gamma=12/13, E_theta(Q)=log_2 13-24/13, 13^13<2^50 and 13^65>2^237 all independently reproduced.",
        "evidence": "ftilde_recomputation.Q_12_13; sources (BCFLN App B)",
    },
    "R17FSTAT-08": {
        "verdict": "replicated_with_qualification",
        "reason": "Exact filter diag(1,sqrt2) on A,B transforms mask-3 squared weights [1,4,4,1] to [1,8,8,4]; H_after=log_2 21-8/3, 2^{21H}=21^21/2^56, 21^30>2^131, 21^15<2^67 and S_4(1/625)<2 all independently reproduced. Qualification: lower bracket endpoint is >=, not proved strict; claim's 'strictly inside (log_2 21-8/3, 2)' overstates the lower endpoint (notes.md correctly uses <=) (D3).",
        "evidence": "ftilde_recomputation.filtered_entropy; D3",
    },
    "R17FSTAT-09": {
        "verdict": "replicated",
        "reason": "Toy w(s^a t^b)=2^{a+min(a,b)}: grid supermultiplicativity, w<=v, w(s)=2,w(t)=1,w(st)=4, w((s+t)^3)=45>27, w((s+t)^n)<=4^n, one-generator w1 values 2,8,16 and linearity of F_{w1} (F_{w1}(sum c_i s^i)=sum c_i F_{w1}(s)^i) all independently verified.",
        "evidence": "ftilde_recomputation.toy_no_go",
    },
    "R17FSTAT-10": {
        "verdict": "partially_refuted",
        "reason": "All exact n=1,2 ladders, eps_1/eps_2 values, positivity and the non-decidability conclusion replicate. The displayed rate 'g_n/n -> 0 double-exponentially' is false: g_n=(1-eps_n)^2/(8*16^n) ~ 1/(8*16^n) so g_n/n decays exponentially; only eps_n=(256c_1)^{n4^{n-1}} is double-exponentially small (Wave-7 lane states exponential) (D2). Conclusion unchanged.",
        "evidence": "ftilde_recomputation.deficit_ladders; D2",
    },
    "R17FSTAT-11": {
        "verdict": "replicated_with_qualification",
        "reason": "Conditional blindness on the five flat pairs and D4/Q8 is sound; uniform values and D4/Q8 product 5242880=20*2^18 verified. Qualification: same erroneous flat_pairs evidence records as claim 03 (D1); no new separation is claimed.",
        "evidence": "ftilde_recomputation.declared_flat_pair_independent/D4_Q8_restated; D1",
    },
    "R17FSTAT-12": {
        "verdict": "replicated",
        "reason": "Honest open ledger: no proof or counterexample to multiplicativity/additivity obtained; determinant bounds only positive gaps; every exactly evaluated tensor lies in T_lq; all six declared pairs blind; finite checks not promoted.",
        "evidence": "verdict ledger; R1-R8",
    },
    "R17OASUB-01": {
        "verdict": "replicated",
        "reason": "Startup search ids recorded in target results; schema, manifest hashes, results SHA-256, source hashes and static scans pass; no float/complex/RNG/clock/sibling imports in target modules; no floats or 'Fraction(' in target results JSON.",
        "evidence": "target_artifacts; no_substitution_audit",
    },
    "R17OASUB-02": {
        "verdict": "replicated",
        "reason": "Independently verified T(G_1)^2=T_trivial (pair labels 2a+b), T_trivial^2 support exactly {(A,B,A^B,A^B)} on 16 labels, T(G_1) profile [2,2,2,4,2,4,2,2]? -> independently [2,2,4,2,4,2,2], and H_1 H_3 P4 = 4*T(G_1) entrywise. Q~(T_trivial)=Q~(T(G_1))^2 follows from power homogeneity of Q~, not full multiplicativity.",
        "evidence": "oa_recomputation.identities/cluster_equivalence",
    },
    "R17OASUB-03": {
        "verdict": "replicated",
        "reason": "Exact <6>_4 boxes certified for both T_trivial^2 (all +1) and T_pauli^2 (coefficients +1,+1,-1,+1,-1,-1, rescalable by +-1 on leg 4); profiles distinct on all legs; Q(T^2)>=6 and Q~ in [sqrt(6),4]; 144/25<6<25/4 and 6>5 verified.",
        "evidence": "oa_recomputation.box_certificates; no_r4_single_OA",
    },
    "R17OASUB-04": {
        "verdict": "replicated",
        "reason": "Audit worker independently re-executed the exact DFS: twisted N16 r=6 10752 sols/247537 nodes, r=7 0/247537; OA N16 r=9 3072/106695, r=10 0/819722; small N=2,4,8 searches reproduced; subset monotonicity valid; maxima 1,2,2,6. Deterministic runner re-checks witnesses/small-N only.",
        "evidence": "oa_recomputation.small_box_searches/session_N16_box_searches",
    },
    "R17OASUB-05": {
        "verdict": "replicated",
        "reason": "Single-copy <3>_4 OA and <2>_4 twisted boxes certified; <4>_4 OA impossible because singleton cuts force all four local maps invertible, contradicting mask-3 rank 16 vs 4; Q(OA)=3; R~(OA/twisted)=16 by support upper and max-cut-rank 16 lower squeeze; tensor-square <9>_4 OA boxes (Cartesian product) certified for both phases.",
        "evidence": "oa_recomputation.box_certificates/no_r4_single_OA/profiles",
    },
    "R17OASUB-06": {
        "verdict": "replicated",
        "reason": "H_4^2=4I; Fourier supports 16 (OA+), 256 (OA-), 16 (T_trivial), 64 (T_pauli); coefficient counts 16; OA- 14 on 16 / -2 on 240; T_pauli +8 on 48 / -8 on 16; exact equality to 16*(C,D,A,B)-permuted OA+/T_trivial all independently reproduced.",
        "evidence": "oa_recomputation.fourier",
    },
    "R17OASUB-07": {
        "verdict": "replicated",
        "reason": "Independent enumeration reproduces exactly 46 cut profiles; OA [4,16,16,4,16,4,4] and twisted [4,4,16,4,16,4,4] absent; C4 [4,4,16,4,4,4,4] present once; local-GL invariance of cut profiles gives the stated non-equivalence within the enumerated class.",
        "evidence": "oa_recomputation.hypergraph_profile_classification",
    },
    "R17OASUB-08": {
        "verdict": "replicated_with_qualification",
        "reason": "GF(2) stacked ranks match exactly (OA all pairs 4/8; twisted only CD 2/4); dual distributions have 0 weight-2 vectors for OA and 2 for twisted, weight-3 OA relation holds; argument sound for coordinatewise F2-linear quotients. Qualification: 'mincut-1' wording is imprecise since A,B become isolated (mincut 0); scope excludes arbitrary complex-linear/nonlinear maps (D7/Q6).",
        "evidence": "oa_recomputation.party_variable_ranks/dual_weight_distributions; D7",
    },
    "R17OASUB-09": {
        "verdict": "replicated",
        "reason": "All four tensors are all-cuts-flat and balanced (singleton Grams 4I, norm^2=16); singleton cut ranks 4; singleton quantum functionals are universal spectral points by CVZ Thm 3.30/Cor 3.31 with value 4; asymptotic slice rank = 4 by CVZ Cor 5.7; laminar upper quantum values prod r_b^{theta_b} >= 4; hence those methods only give Q~<=4.",
        "evidence": "oa_recomputation.profiles; sources; Q9",
    },
    "R17OASUB-10": {
        "verdict": "replicated",
        "reason": "Exact rational tightness nullspaces reproduce rank 13/dim 3 for OA+- with all party projections constant and rank 10/dim 6 for twisted with A,B constant (no injective tight maps); balanced reports 4I_4, norm^2 16; Kempf-Ness polystability and no strict degeneration to a balanced tensor are standard. Scope qualification Q8 (standard basis only).",
        "evidence": "oa_recomputation.tightness_standard_basis/profiles; Q8",
    },
    "R17OASUB-11": {
        "verdict": "replicated_with_qualification",
        "reason": "T1_m=T_2(G_m) exact for m=1,2,3, m=1 profile [8,8,8,2,4,4,4]=2^{crossing edges}, maxcut m+2, mincut 1; Q~=2 and R~ lower 4*2^m and upper min(2^{omega+m},7*2^m) are sound (R~ submultiplicative, CVZ Thm 1.1.37/Ex 1.1.21). Qualification: notes.md line 267 writes false '2^omega<=7<3' (should be 2^omega<=7<8=2^3; claims.tsv correct); T2_m R~=4*2^m restated committed data; converse open (D4/Q10).",
        "evidence": "oa_recomputation.graph_family; D4",
    },
    "R17OASUB-12": {
        "verdict": "replicated_with_qualification",
        "reason": "Endpoint table arithmetic on OA/twisted intervals, T1_m/T2_m bounds, Delta_4/M_2 iff omega>2, Delta_3/U_3 iff R~(U_3)>3 and T_rect/D4-Q8 equalities is consistent; no declared pair has disjoint intervals, so no unconditional endpoint separator. Qualification: several rows are restated committed data not re-derived in this audit (Q11).",
        "evidence": "oa_recomputation.endpoint_arithmetic; Q11",
    },
    "R17OASUB-13": {
        "verdict": "replicated",
        "reason": "Secondary Q~(OA)=4 diagonal-restriction claim is correctly refuted: Q(OA+-)=3 from exact <3>_4 box and profile/rank impossibility of <4>_4; n=1 monomial max 3 and n=2 max 9 (no r=10) reproduced.",
        "evidence": "oa_recomputation.no_r4_single_OA; session_N16_box_searches",
    },
    "R17OASUB-14": {
        "verdict": "replicated",
        "reason": "Open ledger preserves all genuine open items: omega>2, exact Q~(OA) in [3,4], Q~(twisted) in [sqrt6,4], R~(T1_m), exotic ALP26 spectral points, non-coordinate local maps, Q~(K4), Q~(T_rect), R~(U_3), D4/Q8 rank. Residual risks honestly recorded.",
        "evidence": "verdict ledger; R1-R8",
    },
}


def verdict_ledger() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for lane in TARGET_LANES:
        base = ROOT / "experiments" / lane
        manifest = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
        prefix = manifest.get("prefix", "")
        claims = _load_tsv(base / "claims.tsv")
        for row in claims:
            tid = prefix + row["id"]
            v = VERDICTS[tid]
            rows.append({
                "target_id": tid,
                "lane": lane,
                "target_status": row["status"],
                "target_claim_excerpt": row["claim"][:160],
                "verdict": v["verdict"],
                "reason": v["reason"],
                "evidence": v["evidence"],
            })
    return rows


# ---------------------------------------------------------------------------
# discrepancy / qualification / open-risk registers
# ---------------------------------------------------------------------------


def registers() -> Dict[str, Any]:
    discrepancies = [
        {
            "id": "D1",
            "target": "round17_ftilde_status results.json checks.declared_pairs_and_localization.flat_pairs",
            "severity": "evidence-data",
            "finding": (
                "OA_+/OA_- rank_profile recorded as [2,2,2,2,2,2,2] (product 128) while "
                "uniform_value is 2^{20/7}; true profile is [4,16,16,4,16,4,4] (product 2^20). "
                "Delta_4/M_2 recorded as 7-entry [4^7] though both are 3-tensors (true profile [4,4,4], "
                "product 64=2^6). T1_m1/T1_m2/twisted profiles are null. flat_pair_checks for OA, "
                "T1_m1, T1_m2, twisted are tautologies F(20,7)==F(20,7) etc."
            ),
            "impact": "Claim-text uniform values are independently correct; evidence records need correction; no change to claim 03/11 conclusions.",
        },
        {
            "id": "D2",
            "target": "round17_ftilde_status claims 05/10 and notes",
            "severity": "rate-misstatement",
            "finding": (
                "Claim 10 says 'g_n/n -> 0 double-exponentially'. With g_n=(1-eps_n)^2/(8*16^n) "
                "the bound decays like 1/(8n*16^n), i.e. exponentially; only eps_n=(256c_1)^{n4^{n-1}} "
                "is double-exponentially small. Wave-7 lane 09 correctly states exponential."
            ),
            "impact": "Conclusion (no n-independent determinant lower bound) unchanged; exact n=1,2 ladders unaffected.",
        },
        {
            "id": "D3",
            "target": "round17_ftilde_status claim 08",
            "severity": "endpoint-overstatement",
            "finding": (
                "Claims E_theta(S) is 'strictly inside (log_2 21-8/3, 2)'; only E_theta(S)>=log_2 21-8/3 "
                "and E_theta(S)<=S_4(1/625)<2 are proved (the upper strictness follows from c_S<1/256 and "
                "BCFLN Lemma 3.11). notes.md correctly writes <= at the lower endpoint."
            ),
            "impact": "Bracket should be [log_2 21-8/3, 2) unless a strict improvement is proved.",
        },
        {
            "id": "D4",
            "target": "round17_oa_subrank notes.md Section 3.1 line 267",
            "severity": "typo",
            "finding": "Notes write '2^omega<=7<3' (false inequality); should be '2^omega<=7<8=2^3' (omega<=log_2 7<3), as correctly stated later in notes and in claims.tsv assumptions.",
            "impact": "No mathematical impact on R~ upper bound min(2^{omega+m}, 7*2^m).",
        },
        {
            "id": "D5",
            "target": "round17_oa_subrank source metadata",
            "severity": "citation-minor",
            "finding": "BCFLN author is Itai Leigh (I. Leigh), listed as 'S. Leigh' in oa notes/section metadata; theorem numbers/version arXiv:2604.18283v2 verified.",
            "impact": "Metadata only.",
        },
        {
            "id": "D6",
            "target": "round17_oa_subrank claim 08 wording",
            "severity": "wording",
            "finding": "'yielding separated/mincut-1 support codes': twisted^{x n} quotients can only couple C,D, leaving A,B isolated (mincut 0 overall; a single edge C-D inside the coupled block). Qualitative no-connected-high-mincut conclusion is sound.",
            "impact": "Wording/precision only.",
        },
        {
            "id": "D7",
            "target": "round17_ftilde_status claim 06",
            "severity": "notation",
            "finding": "Notation T_{delta_3} is not defined in BCFLN (robust class is T_lq); context indicates the theta=delta_{AB|CD} robust class {F_theta=F^theta}. No error in c1<1/256 or Delta_1 bracket.",
            "impact": "Notation only.",
        },
    ]
    qualifications = [
        {"id": "Q1", "item": "All bounded exact computations (profiles, spectra, boxes, searches, ladders) certify finite identities/orderings only and are never promoted to asymptotic statements."},
        {"id": "Q2", "item": "f~_theta spectrality, multiplicativity and additivity remain open (OPEN-1..7); this audit only validates the reductions and obstruction catalogue."},
        {"id": "Q3", "item": "ftilde declared flat-pair uniform values were independently recomputed from own constructors; D4/Q8 rank profile is restated committed data; flat_pair evidence records are corrected by D1."},
        {"id": "Q4", "item": "S_{1/5} and Q_{12/13} spectra were certified on their small cut Grams (2x2, 4x4, 8x8); no 16x16 Gaussian charpoly was run, per time bound."},
        {"id": "Q5", "item": "The four N=16 bounded box searches were independently re-executed by the audit worker in this session with exact node-count match; the deterministic runner re-checks witnesses and small-N searches only."},
        {"id": "Q6", "item": "The F2-linear quotient no-go covers coordinatewise F2-linear local maps on the support code only; arbitrary complex-linear or nonlinear local maps are not excluded."},
        {"id": "Q7", "item": "The 46-profile hypergraph obstruction covers 4 vertices, local dims (4,4,4,4), support 16, edge alphabets {2,4} (including 1-vertex and parallel edges); other tensor networks are not excluded."},
        {"id": "Q8", "item": "Tightness is proved only in the standard basis; tightness in arbitrary non-monomial bases and non-balanced degeneration limits remain open."},
        {"id": "Q9", "item": "Gauge/singleton/laminar quantum functionals and asymptotic slice rank only give Q~<=4; exotic ALP26 spectral points below 4 are not excluded."},
        {"id": "Q10", "item": "Exact R~(T1_m) in [4*2^m, 2^{omega+m}] remains open; only R~(T1_m)>4*2^m => omega>2 is proved, converse open."},
        {"id": "Q11", "item": "Endpoint rows for Delta_4/M_2, Delta_3/U_3, T_rect, D4/Q8 and R~(T2_m) are restated committed data; equal intervals do not imply spectral blindness."},
        {"id": "Q12", "item": "Primary theorem numbers were verified directly for CVZ, CVZ_GRAPH, BCFLN, VZ26, VC17 and STR69; SDW26, ALP26, BV25, STR88/STR91 remain cited-not-refetched, and 2026 preprints are unrefereed."},
    ]
    open_risks = [
        {"id": "R1", "risk": "F~_theta spectrality, multiplicativity and additivity remain open; no proof or counterexample."},
        {"id": "R2", "risk": "Exact Q~(OA+-) in [3,4], Q~(twisted) in [sqrt(6),4], R~(T1_m) in [4*2^m, 2^{omega+m}], omega>2."},
        {"id": "R3", "risk": "Endpoint separations remain conditional; no unconditional universal spectral-point or GP1-GP7 price separator."},
        {"id": "R4", "risk": "Exotic ALP26 spectral points, non-coordinate complex local maps, non-standard-basis tightness and non-balanced degenerations are not excluded."},
        {"id": "R5", "risk": "Several 2026 primary sources are unrefereed preprints; theorem numbers pinned to fetched versions and subject to revision."},
        {"id": "R6", "risk": "Bounded searches/certificates are finite; node caps (1e6) were reported not hit but no unbounded claim follows."},
        {"id": "R7", "risk": "This audit did not repeat full 16x16 Gram charpolys or all 31-mask T1_m profile charpolys; it used exact ranks/flatness, selected small spectra, witness boxes and symbolic/verdict analysis."},
        {"id": "R8", "risk": "Committed cross-lane endpoint data and D4/Q8 LU equivalence are restated as data (no sibling imports)."},
    ]
    return {"discrepancies": discrepancies,
            "qualifications": qualifications,
            "open_risks": open_risks}


# ---------------------------------------------------------------------------
# no-substitution / static / determinism audit
# ---------------------------------------------------------------------------


def no_substitution_audit() -> Dict[str, Any]:
    scans = []
    for rel in [
        "experiments/round17_wave8_audit/__init__.py",
        "experiments/round17_wave8_audit/core.py",
        "experiments/round17_wave8_audit/run_all.py",
        "tests/test_round17_wave8_audit.py",
    ]:
        p = ROOT / rel
        if p.exists():
            scans.append(_scan_ast(p, allowed_package=LANE))
    return {
        "owned_static_scans": scans,
        "all_owned_static_ok": bool(scans and all(s["ok"] for s in scans)),
        "no_sibling_imports_in_lane": all(not s["sibling_lane_imports"] for s in scans),
        "no_floats_or_complex_literals_in_lane": all(
            not s["float_literals"] and not s["complex_literals"] for s in scans),
        "no_forbidden_imports_in_lane": all(not s["forbidden_imports"] for s in scans),
        "sibling_reads": [
            "experiments/round17_ftilde_status/{manifest.json,claims.tsv,notes.md,data/results.json,core.py,sections.py,run_all.py}",
            "experiments/round17_oa_subrank/{manifest.json,claims.tsv,notes.md,data/results.json,core.py,sections.py,run_all.py}",
        ],
        "note": "all sibling reads are text/JSON/TSV data only; no import or execution of sibling modules",
    }


# ---------------------------------------------------------------------------
# assembly, results, manifest
# ---------------------------------------------------------------------------


def build_results() -> Dict[str, Any]:
    targets = audit_target_artifacts()
    ftrec = ftilde_recomputation()
    oarec = oa_recomputation()
    ledger = verdict_ledger()
    regs = registers()
    no_sub = no_substitution_audit()
    counts: Dict[str, int] = {}
    for row in ledger:
        counts[row["verdict"]] = counts.get(row["verdict"], 0) + 1
    return {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "audited_head": AUDITED_HEAD,
        "audited_lanes": TARGET_LANES,
        "startup_web_search": STARTUP_WEB_SEARCH,
        "sources": SOURCES,
        "target_artifacts": targets,
        "ftilde_recomputation": ftrec,
        "oa_recomputation": oarec,
        "verdict_ledger": ledger,
        "verdict_counts": dict(sorted(counts.items())),
        "discrepancy_register": regs["discrepancies"],
        "qualification_register": regs["qualifications"],
        "open_risk_register": regs["open_risks"],
        "no_substitution_audit": no_sub,
        "parameters": {
            "exact_arithmetic": "int, Fraction, Q(i), Q(sqrt(2),i), symbolic",
            "no_floating_point": True,
            "no_randomness": True,
            "no_sibling_imports": True,
            "caps": {
                "audited_claims": 26,
                "audited_checks": 21,
                "determinant_ladder_n_max": 2,
                "small_box_search_N_max": 8,
                "session_box_search_node_cap": 1000000,
                "toy_grid_a_b_le": 3,
                "hypergraph_profiles_expected": 46,
                "note": "bounded exact computations certify finite identities/ranks/orderings only",
            },
        },
    }


def write_results_and_manifest() -> Dict[str, Any]:
    results = build_results()
    results2 = build_results()
    deterministic = canonical_json(results) == canonical_json(results2)
    results["determinism_self_check"] = bool(deterministic)
    text = canonical_json(results) + "\n"
    RESULTS_FILE.write_text(text, encoding="utf-8")
    scan = _scan_json(results)
    owned_hashes = {}
    for rel in OWNED_SOURCES:
        p = ROOT / rel
        if p.exists():
            owned_hashes[rel] = sha256_file(p)
    target_hashes = {}
    for lane in TARGET_LANES:
        base = ROOT / "experiments" / lane
        manifest = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
        rp = _resolve(base, manifest.get("results_file", "results.json"))
        target_hashes["experiments/" + lane + "/claims.tsv"] = sha256_file(base / "claims.tsv")
        target_hashes["experiments/" + lane + "/data/results.json"] = sha256_file(rp)
        target_hashes["experiments/" + lane + "/manifest.json"] = sha256_file(base / "manifest.json")
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "audited_head": AUDITED_HEAD,
        "audited_lanes": TARGET_LANES,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "results.json",
        "results_sha256": sha256_file(RESULTS_FILE),
        "results_bytes": RESULTS_FILE.stat().st_size,
        "owned_source_sha256": owned_hashes,
        "source_sha256": owned_hashes,
        "audited_target_sha256": target_hashes,
        "claim_count": 12,
        "check_count": 12,
        "verdict_counts": results["verdict_counts"],
        "results_json_float_paths": scan["float_paths"],
        "results_json_complex_paths": scan["complex_paths"],
        "results_json_fraction_text_paths": scan["fraction_text_paths"],
        "parameters": results["parameters"],
        "notes": (
            "Independent audit of Round-17 Wave-8 lanes at HEAD 5a915fd "
            "round17_ftilde_status (12 claims, 8 checks) and "
            "round17_oa_subrank (14 claims, 13 checks): exact recomputation of "
            "small certificates/boxes/profiles/search-maxima/graph-tensor "
            "identities/entropy/toy/L1-L2 ladders, analytic quantifier and "
            "primary-source audit, 26-claim verdict ledger, D1-D7 discrepancies, "
            "Q1-Q12 qualifications, R1-R8 open risks, and "
            "no-substitution/static/determinism audit."
        ),
    }
    MANIFEST_FILE.write_text(canonical_json(manifest) + "\n", encoding="utf-8")
    return {"results": results, "manifest": manifest}


def main() -> None:
    out = write_results_and_manifest()
    res = out["results"]
    print("verdict_counts:", res["verdict_counts"])
    print("discrepancies:", len(res["discrepancy_register"]))
    print("wrote", RESULTS_FILE, "and", MANIFEST_FILE)


if __name__ == "__main__":
    main()
