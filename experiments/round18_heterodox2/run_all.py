"""Deterministic runner for Round-18 lane ``round18_heterodox2``.

Usage from repo root:
    python3 -m experiments.round18_heterodox2.run_all

Writes ``data/results.json`` (canonical JSON: sorted keys, 2-space indent,
trailing newline) and ``manifest.json`` with SHA-256 hashes of the results and
of all owned lane sources, plus read-only hashes of audited committed
artifacts.  No floating point, randomness, wall clock, third-party library or
sibling-lane import is used.  Committed files are opened only as text/JSON/TSV.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List

from . import core, sections

LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]
LANE = sections.LANE
OWNER = sections.OWNER
PREFIX = sections.PREFIX
ROUND = sections.ROUND
AUDITED_BASE = sections.AUDITED_BASE
AUDITED_HEAD = sections.AUDITED_HEAD
COMMAND = sections.COMMAND
TEST_COMMAND = sections.TEST_COMMAND

RESULTS_FILE = LANE_DIR / "data" / "results.json"
MANIFEST_FILE = LANE_DIR / "manifest.json"
CLAIMS_FILE = LANE_DIR / "claims.tsv"

OWNED_SOURCES = [
    "experiments/round18_heterodox2/__init__.py",
    "experiments/round18_heterodox2/core.py",
    "experiments/round18_heterodox2/sections.py",
    "experiments/round18_heterodox2/run_all.py",
    "experiments/round18_heterodox2/notes.md",
    "experiments/round18_heterodox2/claims.tsv",
    "tests/test_round18_heterodox2.py",
]

AUDITED_TARGETS = [
    "ROUND18_BRIEF.md",
    "experiments/round18_heterodox/notes.md",
    "experiments/round18_q2_proof/notes.md",
    "experiments/round18_q2_proof/claims.tsv",
    "experiments/round18_q2_proof/data/results.json",
    "experiments/round18_q2_adv/notes.md",
    "experiments/round18_q2_adv/claims.tsv",
    "experiments/round18_q2_adv/data/results.json",
    "experiments/round18_geometry_compression/notes.md",
    "experiments/round18_geometry_compression/claims.tsv",
    "experiments/round18_geometry_compression/data/results.json",
    "experiments/round18_mm_connection/notes.md",
    "experiments/round18_mm_connection/claims.tsv",
    "experiments/round18_mm_connection/data/results.json",
    "experiments/round18_algebraic_sep/notes.md",
    "experiments/round18_algebraic_sep/claims.tsv",
    "experiments/round18_algebraic_sep/data/results.json",
    "experiments/round18_ca_spacetime/notes.md",
    "experiments/round18_ca_spacetime/claims.tsv",
    "experiments/round18_ca_spacetime/data/results.json",
    "experiments/round18_ca_bridge/notes.md",
    "experiments/round18_ca_bridge/claims.tsv",
    "experiments/round18_ca_bridge/data/results.json",
    "experiments/round18_coherent_obstruction/notes.md",
    "experiments/round18_coherent_obstruction/claims.tsv",
    "experiments/round18_coherent_obstruction/data/results.json",
    "experiments/round17_k4_subrank/notes.md",
    "experiments/round17_k4_subrank/claims.tsv",
    "experiments/round17_balcon/notes.md",
    "experiments/round17_balcon/claims.tsv",
]


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sha256_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, indent=2) + "\n"


def jsonable(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    if isinstance(obj, set):
        return sorted(jsonable(v) for v in obj)
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, bool) or obj is None or isinstance(obj, (int, str)):
        return obj
    return str(obj)


# ---------------------------------------------------------------------------
# static hygiene scan
# ---------------------------------------------------------------------------


def _scan_module(path: Path) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    imports: List[str] = []
    full_imports: List[str] = []
    float_literals: List[str] = []
    forbidden = {"numpy", "scipy", "random", "time", "datetime", "sympy"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                full_imports.append(alias.name)
                imports.append(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                full_imports.append(node.module)
                imports.append(node.module.split(".")[0])
        elif isinstance(node, ast.Constant):
            if isinstance(node.value, (float, complex)):
                float_literals.append(repr(node.value))
    bad_imports = sorted(set(imports) & forbidden)
    sibling_imports = [
        m for m in full_imports
        if m.startswith("experiments.")
        and not m.startswith("experiments.round18_heterodox2")
    ]
    return {
        "path": str(path.relative_to(ROOT)),
        "imports": sorted(set(imports)),
        "forbidden_imports": bad_imports,
        "float_or_complex_literals": float_literals,
        "sibling_lane_import_hits": sibling_imports,
        "ok": not bad_imports and not float_literals and not sibling_imports,
    }


def build_hygiene() -> Dict[str, Any]:
    modules = []
    for rel in (
        "experiments/round18_heterodox2/__init__.py",
        "experiments/round18_heterodox2/core.py",
        "experiments/round18_heterodox2/sections.py",
        "experiments/round18_heterodox2/run_all.py",
    ):
        modules.append(_scan_module(ROOT / rel))
    return {
        "modules": modules,
        "all_ok": all(m["ok"] for m in modules),
        "no_floating_point": all(not m["float_or_complex_literals"]
                                 for m in modules),
        "no_randomness": all("random" not in m["imports"] for m in modules),
        "no_clock": all(not ({"time", "datetime"} & set(m["imports"]))
                        for m in modules),
        "no_sibling_imports": all(not m["sibling_lane_import_hits"]
                                  for m in modules),
    }


def audited_target_hashes() -> Dict[str, str]:
    out = {}
    for rel in AUDITED_TARGETS:
        p = ROOT / rel
        if p.exists():
            out[rel] = sha256_file(p)
    return out


def _has_float(obj: Any) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def build_checks(
    hygiene: Dict[str, Any],
    reports: Dict[str, Any],
) -> List[Dict[str, Any]]:
    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    add("C01_hygiene_and_contract",
        hygiene["all_ok"] and hygiene["no_floating_point"] and
        hygiene["no_randomness"] and hygiene["no_clock"] and
        hygiene["no_sibling_imports"] and
        not _has_float(reports) and
        bool(sections.STARTUP_WEB_SEARCH["web_search_response_ids"]),
        "AST hygiene, no floats/RNG/clock/sibling imports, startup ids")

    sn = reports["slice_normal_forms"]
    add("C02_slice_normal_forms",
        sn["all_normal_form_identities"] and
        sn["Q0_det"] == "4" and sn["Q1s_det"] == "-4" and
        sn["P_det"] == "-4" and sn["K_det"] == "4" and
        sn["q2_adv_K_W_i_eq_T_index_K"] == [0, 1, 2, 3],
        "three slice normal forms and determinants reproduced")

    dp = reports["determinant_polynomial"]
    rd = reports["gf_rank_distribution"]
    ca = reports["case_A_patterns"]
    f2 = reports["f2_orthogonality"]
    add("C03_det_rank_spectrum_case_A",
        dp["det_I2_tensor_X_eq_Delta_squared"] and
        dp["det_sum_c_S_eq_minus_Delta_squared"] and
        rd["closed_form_check"]["p3_matches"] and
        rd["closed_form_check"]["p5_matches"] and
        ca["all_have_singleton"] and
        f2["expected_3_and_3"],
        "det polynomial, rank distributions, 60 Case-A patterns, F2 orth")

    qa = reports["q2_adv_coset"]
    ce = reports["counterexample_report"]
    add("C04_q2_adv_coset_and_counterexamples",
        qa["all_singleton_cosets_all_invertible"] and
        qa["configurations"] == 72 and qa["bad_configurations"] == 0 and
        ce["rank_one_spanning"]["refutes_rank_one_spanning_claim"] and
        ce["singular_basis_counterexample"][
            "refutes_all_individual_singular_inference"] and
        ce["left_right_normalisation_identity"],
        "72-case Q(i) enumeration and both refuted-inference witnesses")

    gf3 = reports["gf3_compression"]
    nc = reports["negative_control"]
    add("C05_gf3_compression_classification",
        gf3["matches_sibling_claims"] and gf3["D3_type_classes"] == 0 and
        gf3["rank3_pair_classes"] == 1600 and
        nc["negative_control_certified"] and
        nc["image_dimension"] == 4,
        "1600 GF(3) rank-3 classes, 0 D3-type, rational negative control")

    m2 = reports["m2"]
    add("C06_Q_M2_slice_box_monomial",
        m2["block_identity_under_row_perm_0_2_1_3"] and
        m2["no_rank1_slices"] and
        m2["box_is_size_2_matching"] and
        m2["monomial_box_search"]["matches_sibling_3375_2_16"],
        "M_2 slice block form, no rank-1 slice, box, 3375-box search")

    br = reports["balance_refutation"]
    add("C07_balance_refutation_A_pauli",
        br["refutes_R18COMP_18_A_pauli_not_balanced"] and
        br["pair_is_balanced_matched_B"] and
        br["canonical_profiles_equal"] and
        br["fourier_A_triv_eq_16_unit4"] and
        br["spaces"]["A_triv"]["slice_minrank_scan_grid_minus2_to_2"] == 1 and
        br["spaces"]["A_pauli"]["slice_minrank_scan_grid_minus2_to_2"] == 2,
        "A_triv/A_pauli balanced matched-B; minrank 1 vs 2; Fourier 16<4>")

    can = reports["ca_all_n"]
    add("C08_ca_all_n_inverse_radius",
        can["all_ok"] and can["checked_n_count"] == 38 and
        can["failures"] == 0,
        "38 declared n in [4,60]: inverse, support, rho formulas")

    lay = reports["ca_layout"]
    table_ok = all(
        row["layout_min_rho_Q_over_units"] == row["support_lower_bound_k"]
        for row in lay["table"])
    two_m_pattern = [row["abs_gap"] for row in lay["two_power_table"]]
    # n=11 table entry shows decimated ordering Q cheaper than P
    n11 = [row for row in lay["table"] if row["n"] == 11][0]
    add("C09_ca_layout_qualification",
        lay["unit_decimation_theorem_checked_n4_to_60"]["all_ok"] and
        lay["n5_conjugacy"]["Pi_P5_Pi_inv_eq_Q5"] and
        not lay["n5_conjugacy"]["P5_eq_Q5"] and
        lay["n5_conjugacy"]["decimated_rho_P"] == 2 and
        lay["n5_conjugacy"]["decimated_rho_Q"] == 1 and
        table_ok and two_m_pattern == [1, 0, 1, 0] and
        n11["decimated_rho_Q"] < n11["decimated_rho_P"],
        "unit decimation maps supp(Q_n) to radius floor((n-1)/3) ball; "
        "n=5 conjugacy; N=2^m tie/gap1; n=11 ordering flips")

    cc = reports["ca_cost_compare"]
    add("C10_ca_range_weighted_ties",
        all(row["V_min_both"] == row["n"] and
            row["tau_unbounded_both"] == 1 for row in cc["rows"]) and
        len(cc["ties"]) >= 3,
        "V_min=n and unconstrained depth=1 tie; all separators range-weighted")

    pt = reports["pt_audit"]
    add("C11_pt_gauge_response",
        pt["pt_ranks"]["T_trivial"]["PT_rank_rho01"] == 4 and
        pt["pt_ranks"]["T_pauli"]["PT_rank_rho01"] == 16 and
        pt["pt_ranks"]["T_C4_trivial"]["PT_rank_rho01"] == 4 and
        pt["pt_ranks"]["T_D4_cocycle_trivial"]["PT_rank_rho01"] == 20 and
        pt["spectator_filter_PT_noninvarianance"][
            "shows_PT_rank_not_GL_invariant"] and
        all(pt["balanced"].values()) and
        pt["twisted_pair_rank_equal_16"]["T_trivial"]["R_asymptotic"] == 16 and
        pt["twisted_pair_rank_equal_16"]["T_pauli"]["R_asymptotic"] == 16,
        "PT ranks 4/16/20, spectator filter non-GL, balance, rank 16 pair")

    co = reports["coherent"]
    add("C12_coherent_targets_and_algebra",
        co["targets_match_4_13_46_163_582"] and
        co["c_bounds"]["c_gt_3571_over_1000"] and
        co["c_bounds"]["c_lt_3572_over_1000"] and
        co["n2_pauli_target_13_impossible"] and
        co["n1_pauli_target_4_impossible"] and
        co["all_n_ge3_bound_exceeds_c_pow_n"] and
        co["group_algebra"]["F2_2_trivial_centre_dim"] == 4 and
        co["group_algebra"]["F2_2_pauli_centre_dim"] == 1 and
        co["group_algebra"]["pauli_products"]["all_16"],
        "targets, c bounds, KMZ obstruction, group-algebra centre dims")

    allowed = {"confirmed", "confirmed_with_qualification",
               "confirmed_with_reframing", "confirmed_with_counterexample",
               "refuted", "outdated", "open"}
    verdicts = sections.VERDICT_LEDGER
    add("C13_verdict_reconciliation_ledger",
        len(verdicts) >= 20 and
        all(v["verdict"] in allowed for v in verdicts) and
        any(v["verdict"] == "refuted" for v in verdicts) and
        all(r.get("detail") for r in sections.RECONCILIATION_LEDGER),
        "22-entry verdict ledger, allowed statuses, refutation present")

    return checks


def build_results() -> Dict[str, Any]:
    hygiene = build_hygiene()
    reports = {
        "slice_normal_forms": core.slice_normal_form_report(),
        "determinant_polynomial": core.determinant_polynomial_report(),
        "gf_rank_distribution": core.gf_rank_distribution_report(),
        "case_A_patterns": core.case_A_pattern_report(),
        "f2_orthogonality": core.f2_orthogonality_report(),
        "q2_adv_coset": core.q2_adv_coset_report(),
        "counterexample_report": core.counterexample_report(),
        "gf3_compression": core.gf3_compression_report(),
        "m2": core.m2_report(),
        "negative_control": core.negative_control_report(),
        "balance_refutation": core.balance_refutation_report(),
        "ca_all_n": core.ca_all_n_report(cap=60),
        "ca_layout": core.ca_layout_report(),
        "ca_cost_compare": core.ca_cost_compare_report(),
        "pt_audit": core.pt_audit_report(),
        "coherent": core.coherent_report(),
    }
    checks = build_checks(hygiene, reports)
    verdict_counts = {}
    for v in sections.VERDICT_LEDGER:
        verdict_counts[v["verdict"]] = verdict_counts.get(v["verdict"], 0) + 1
    results = {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "audited_base": AUDITED_BASE,
        "audited_head": AUDITED_HEAD,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "definitions_and_scope": {
            "fields": "Q (Fraction/int), GF(3)/GF(5), GF(2) bit "
                      "polynomials, Q(i) Gaussian rationals, exact integer "
                      "polynomials",
            "restriction": "S <= T iff S=(x_i A_i) T for linear maps A_i "
                           "(CVZ arXiv:1709.07851v3 Section 1.1)",
            "subrank": "Q(T)=max{r: <r>_k <= T}; Q~=lim Q(T^{x n})^{1/n}",
            "caps": {
                "ca_n_cap": 60,
                "gf3_rank3_pair_classes": 1600,
                "qi_coset_configurations": 72,
                "monomial_box_scan_M2": 3375,
                "negative_control_grid_coefficients": 6561,
                "target_table_n_max": 8,
                "d4_cocycle_support": 64,
                "pt_matrix_max_dim": 64,
            },
            "exact_arithmetic": True,
            "no_floats": True,
            "no_randomness": True,
            "no_clock": True,
            "no_sibling_imports": True,
            "bounded_searches_note":
                "bounded searches certify finite facts only; no finite scan "
                "promoted to an asymptotic theorem",
        },
        "startup_web_search": sections.STARTUP_WEB_SEARCH,
        "primary_sources": sections.primary_sources_with_hashes(),
        "committed_text_excerpts": sections.committed_excerpt_hashes(),
        "audit_scope": {
            "audited_lanes": [
                "round18_heterodox (prior)",
                "round18_q2_proof",
                "round18_q2_adv",
                "round18_geometry_compression",
                "round18_mm_connection",
                "round18_algebraic_sep",
                "round18_ca_spacetime",
                "round18_ca_bridge",
                "round18_coherent_obstruction",
                "committed round17_k4_subrank/round17_balcon text",
            ],
            "read_only": True,
            "sibling_imports": False,
        },
        "hygiene": hygiene,
        "reports": reports,
        "reconciliation_ledger": sections.RECONCILIATION_LEDGER,
        "verdict_ledger": sections.VERDICT_LEDGER,
        "verdict_counts": verdict_counts,
        "campaign_assessment": sections.CAMPAIGN_ASSESSMENT,
        "hidden_assumptions": sections.HIDDEN_ASSUMPTIONS,
        "redirected_questions": sections.REDIRECTED_QUESTIONS,
        "residual_risks": sections.RESIDUAL_RISKS,
        "narrative_sections": sections.NARRATIVE_SECTIONS,
        "checks": checks,
        "check_count": len(checks),
        "failed_checks": [c["name"] for c in checks if not c["ok"]],
    }
    return results


def claim_row_count() -> int:
    if not CLAIMS_FILE.exists():
        return 0
    with CLAIMS_FILE.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    return max(0, len(rows) - 1)


def main() -> Dict[str, Any]:
    results = build_results()
    results = jsonable(results)
    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    text = canonical_json(results)
    RESULTS_FILE.write_text(text, encoding="utf-8")
    results_bytes = len(text.encode("utf-8"))
    results_sha = sha256_text(text)
    owned_hashes = {}
    for rel in OWNED_SOURCES:
        p = ROOT / rel
        if p.exists():
            owned_hashes[rel] = sha256_file(p)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "audited_base": AUDITED_BASE,
        "audited_head": AUDITED_HEAD,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "experiments/round18_heterodox2/data/results.json",
        "results_sha256": results_sha,
        "results_bytes": results_bytes,
        "check_count": results["check_count"],
        "failed_checks": results["failed_checks"],
        "claim_count": claim_row_count(),
        "verdict_counts": results["verdict_counts"],
        "primary_source_quote_sha256": {
            s["id"]: s["normalized_quote_sha256"]
            for s in results["primary_sources"]
        },
        "audited_target_sha256": audited_target_hashes(),
        "owned_source_sha256": owned_hashes,
        "parameters": results["definitions_and_scope"]["caps"],
        "notes": "Round-18 wave-2 independent heterodox audit: independent "
                 "verification of Q(T_pauli)=2 and Q(M_2)=2; refutation of "
                 "the A_pauli-not-balanced subclaim; resolution of Q(M_2)=2 "
                 "literature/border-subrank conflation; CA all-n inverse "
                 "theorem confirmed but cost shown layout/ring-coordinate "
                 "relative (unit decimation theorem, n=5 conjugacy); GA "
                 "gauge-mismatch response and coherent/operator-algebra "
                 "substantiveness audit; 13 deterministic checks.",
    }
    MANIFEST_FILE.write_text(canonical_json(manifest), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    m = main()
    print("wrote results_sha256=%s bytes=%s checks=%s failed=%s" % (
        m["results_sha256"], m["results_bytes"], m["check_count"],
        m["failed_checks"]))
