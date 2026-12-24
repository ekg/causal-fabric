"""Deterministic runner for Round-18 lane ``round18_heterodox3``.

Usage from repo root:
    python3 -m experiments.round18_heterodox3.run_all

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
    "experiments/round18_heterodox3/__init__.py",
    "experiments/round18_heterodox3/core.py",
    "experiments/round18_heterodox3/sections.py",
    "experiments/round18_heterodox3/run_all.py",
    "experiments/round18_heterodox3/notes.md",
    "experiments/round18_heterodox3/claims.tsv",
    "tests/test_round18_heterodox3.py",
]

AUDITED_TARGETS = [
    "ROUND18_BRIEF.md",
    "claims.tsv",
    "experiments/round18_heterodox/notes.md",
    "experiments/round18_heterodox/claims.tsv",
    "experiments/round18_heterodox/data/results.json",
    "experiments/round18_heterodox2/notes.md",
    "experiments/round18_heterodox2/claims.tsv",
    "experiments/round18_heterodox2/data/results.json",
    "experiments/round18_wave1_audit/notes.md",
    "experiments/round18_wave1_audit/claims.tsv",
    "experiments/round18_wave1_audit/data/results.json",
    "experiments/round18_coherent_audit/notes.md",
    "experiments/round18_coherent_audit/claims.tsv",
    "experiments/round18_coherent_audit/data/results.json",
    "experiments/round18_ca_bridge_audit/notes.md",
    "experiments/round18_ca_bridge_audit/claims.tsv",
    "experiments/round18_ca_bridge_audit/data/results.json",
    "experiments/round18_coherent_algebra/notes.md",
    "experiments/round18_coherent_algebra/claims.tsv",
    "experiments/round18_coherent_algebra/data/results.json",
    "experiments/round18_gauge_reformulation/notes.md",
    "experiments/round18_gauge_reformulation/claims.tsv",
    "experiments/round18_gauge_reformulation/data/results.json",
    "experiments/round18_spectral_frontier/notes.md",
    "experiments/round18_spectral_frontier/claims.tsv",
    "experiments/round18_spectral_frontier/data/results.json",
    "experiments/round18_geometry_monotones/notes.md",
    "experiments/round18_geometry_monotones/claims.tsv",
    "experiments/round18_geometry_monotones/data/results.json",
    "experiments/round18_geometry_monotones/core.py",
    "experiments/round18_geometry_monotones/sections.py",
    "experiments/round18_coherent_construction/notes.md",
    "experiments/round18_coherent_construction/claims.tsv",
    "experiments/round18_coherent_construction/data/results.json",
    "experiments/round18_mm_connection/notes.md",
    "experiments/round18_mm_connection/claims.tsv",
    "experiments/round18_mm_connection/data/results.json",
    "experiments/round18_q2_proof/notes.md",
    "experiments/round18_q2_proof/claims.tsv",
    "experiments/round18_q2_proof/data/results.json",
    "experiments/round18_q2_adv/notes.md",
    "experiments/round18_q2_adv/claims.tsv",
    "experiments/round18_q2_adv/data/results.json",
    "experiments/round18_geometry_compression/notes.md",
    "experiments/round18_geometry_compression/claims.tsv",
    "experiments/round18_geometry_compression/data/results.json",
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
        and not m.startswith("experiments.round18_heterodox3")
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
        "experiments/round18_heterodox3/__init__.py",
        "experiments/round18_heterodox3/core.py",
        "experiments/round18_heterodox3/sections.py",
        "experiments/round18_heterodox3/run_all.py",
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


def build_checks(hygiene: Dict[str, Any],
                 reports: Dict[str, Any]) -> List[Dict[str, Any]]:
    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    add("C01_hygiene_provenance_contract",
        hygiene["all_ok"] and hygiene["no_floating_point"] and
        hygiene["no_randomness"] and hygiene["no_clock"] and
        hygiene["no_sibling_imports"] and not _has_float(reports) and
        bool(sections.STARTUP_WEB_SEARCH["web_search_response_ids"]) and
        bool(sections.STARTUP_WEB_SEARCH["fetch_content_response_ids"]),
        "AST hygiene, no floats/RNG/clock/sibling imports, startup ids")

    q = reports["quadratic_bound"]
    add("C02_quadratic_bound_and_M_r_certificates",
        q["all_matchings_valid"] and q["Q_M2_exact_2"] and
        q["Q_M3_exact_6"] and q["Q_M4_exact_9"] and
        all(v["matches"] for v in q["refinement_table"].values()) and
        q["cyclic_asymmetry"]["strict_cyclic_improvement"] and
        q["pauli_obstructed_n1_to_5"] and
        q["pauli_open_at_n6_margin"] == 3,
        "matching witnesses no extras; Q(M2/3/4); refinement; cyclic "
        "asymmetry; Pauli n<=5 obstructions and n=6 margin 3")

    r = reports["q2_routes"]
    add("C03_Q_Tpauli_and_Q_M2_proof_route_audit",
        r["pauli_products_all_16"] and r["trace_identity_all_64"] and
        r["pauli_basis_rank"] == 4 and
        r["box_n1_trivial"]["bijective_matching"] and
        r["box_n1_pauli"]["bijective_matching"] and
        r["box_m2_unit2"]["bijective_matching"] and
        r["rank_squeeze"]["T_trivial_exact_rank"] == 16 and
        r["rank_squeeze"]["T_pauli_exact_rank"] == 16 and
        r["m2_slice_block_rank_formula"]["rank_formula_holds_81"] and
        r["m2_slice_block_rank_formula"]["nonzero_ranks"] == [2, 4] and
        r["contraction_trivial_eq_S_trivial"] and
        r["contraction_pauli_eq_S_pauli"] and
        r["theorem1_forward_lemma_counterexample"][
            "refutes_span_equals_D_r"] and
        r["theorem2_n1_to_6_inequality_true"] and
        r["theorem2_fails_n7"] and
        all(v["bijective_matching"] and v["selected_count"] == 6
            for v in r["box_n2"].values()),
        "Pauli algebra, contraction, boxes n=1/2, slice block, rank squeeze, "
        "Theorem-1 lemma counterexample, Theorem-2 arithmetic")

    ci = reports["ca_inverse"]
    add("C04_ca_all_n_inverse_support_radius",
        ci["all_ok"] and ci["count"] == 38 and not ci["failures"],
        "38 declared n in [4,60], 3 not dividing n: inverse, residue "
        "support, radii, symmetry, P4=P4^{-1}")

    lay = reports["ca_layout"]
    table = {row["n"]: row for row in lay["table"]}
    expected_min = {5: 1, 7: 2, 8: 2, 10: 3, 11: 3, 13: 4,
                    16: 5, 32: 10, 64: 21}
    add("C05_ca_unit_decimation_layout",
        lay["all_ok"] and lay["decimated_mask_equals_ball_all"] and
        lay["layout_min_Q_eq_k_all"] and lay["layout_min_P_eq_1_all"] and
        all(table[n]["layout_min_radius_Q"] == val
            for n, val in expected_min.items()) and
        lay["two_power_shared_gaps"] == [1, 0, 1, 0] and
        lay["two_power_separate_gaps"] == [1, 4, 9, 20] and
        lay["n5_conjugacy"]["Pi_P5_Pi_inv_eq_Q5"] and
        not lay["n5_conjugacy"]["P5_eq_Q5"] and
        lay["n5_conjugacy"]["layout_min_radius_P"] == 1 and
        lay["n5_conjugacy"]["layout_min_radius_Q"] == 1 and
        lay["n11_ordering_flip"]["ordering_reversed"],
        "unit decimation to radius floor((n-1)/3) ball; n=5 conjugacy; "
        "n=11 order flip; N=2^m shared gaps 0/1 and separate gaps k-1")

    ct = reports["ca_cost_ties"]
    cb = reports["ca_bridge_counterexamples"]
    add("C06_ca_cost_ties_and_bridge_counterexamples",
        ct["all_ties"] and cb["all_ok"] and
        cb["sparse_example_a"]["refutes_lower_bound"] and
        cb["sparse_example_b"]["refutes_lower_bound"] and
        cb["reversible_linear"]["8"]["invertible"] and
        cb["reversible_linear"]["8"]["not_permutation_mask"],
        "V_min/depth/memory ties; sparse X_A counterexamples; Rule-150 "
        "invertible non-permutation reversible-linear witness")

    oa = reports["oa_bug"]
    add("C07_geometry_OA_GF4_bug_refutation",
        oa["bug_mul_i_2_eq_i"] and
        oa["geometry_OA_plus_equals_T_trivial"] and
        oa["profile_true_OA_eq_4_16_16_4_16_4_4"] and
        oa["geometry_profile_equals_4_4_16_4_16_4_4"] and
        oa["refutes_R18GEOM_03"] and oa["true_OA_slice_algebra_Mat4"] and
        oa["refutes_R18GEOM_02"] and
        oa["pt_rank_leg0"]["OA_plus_true"] == 16 and
        oa["pt_rank_leg0"]["OA_minus_true"] == 16 and
        oa["pt_rank_leg0"]["OA_minus_geometry_bug"] == 10,
        "buggy GF(4) multiplication makes OA_plus=T_trivial; true OA "
        "profile [4,16,16,4,16,4,4], both Mat_4, PT rank 16")

    p4 = reports["p4_certificate"]
    d2 = reports["d2_w3"]
    fl = reports["flat_cvz"]
    add("C08_moment_polytope_certificates",
        p4["membership_in_full_polytope_exact"] and
        p4["all_rest_fibres_unique"] and p4["sum_weights"] == "1" and
        d2["matched_profile"] and d2["gap_certificate_32_gt_27"] and
        d2["lambda_notin_Delta_W3"] and
        fl["matched_flat_profile_4_4_4"] and fl["both_balanced"],
        "p4 exact certificate; D2/W3 matched profile and CVZ gap 32>27; "
        "Delta_4/M_2 flat balanced [4,4,4]")

    op = reports["operator_algebra"]
    mf = reports["m2_factorization"]
    add("C09_operator_algebra_and_M2_factorization",
        op["expected_values_match"] and
        op["commutator_separates_M2_Delta4"] and
        op["alg111_separates_M2_Delta4"] and
        op["nonmonotone_filter"]["commutator_increases"] and
        op["nonmonotone_filter"]["slice_algebra_increases"] and
        op["unit2_le_M2"] and op["alg111_dim_not_monotone"] and
        op["type_nogo_witness"]["U2_image_type_eq_T_pauli_type"] and
        op["type_nogo_witness"]["T_trivial_type_eq_unit4_type"] and
        mf["factorization_holds_after_party2_transpose"] and
        mf["strassen_7_term_sum_equals_M2_spec"] and
        mf["Q_tilde_R_tilde_not_multiplicative"],
        "slice/111 values, non-monotone filter witness, type no-go witness, "
        "M_2 rectangular factorization and 7-term rank certificate")

    co = reports["coherent_targets"]
    add("C10_coherent_targets_and_c_bracket",
        co["all_exact"] and co["target_1_to_5"] == [4, 13, 46, 163, 582] and
        co["target_1_to_8"] == [4, 13, 46, 163, 582, 2076, 7415, 26483] and
        co["c_bracket_exact_cube_check"],
        "target table n=1..8 exact and c cube bracket")

    allowed = {"confirmed", "confirmed_with_qualification",
               "confirmed_with_counterexample", "confirmed_with_reframing",
               "refuted", "outdated", "open"}
    add("C11_verdict_ledger_and_discrepancy_register",
        len(sections.VERDICT_LEDGER) >= 30 and
        all(v["verdict"] in allowed for v in sections.VERDICT_LEDGER) and
        any(v["verdict"] == "refuted" for v in sections.VERDICT_LEDGER) and
        any(d["id"] == "D1" for d in sections.DISCREPANCY_REGISTER) and
        bool(sections.REDIRECTED_QUESTIONS) and
        bool(sections.HIDDEN_ASSUMPTIONS),
        "33 verdict entries, refutations present, D1 OA bug, questions")

    add("C12_claims_and_deliverable_contract",
        claim_row_count() == 16 and len(sections.DEFINITIONAL_AUDIT) >= 7 and
        len(sections.CAMPAIGN_ASSESSMENT) == 4,
        "16 claims; definitional audit and four focus assessments present")

    return checks


def build_results() -> Dict[str, Any]:
    hygiene = build_hygiene()
    reports = {
        "quadratic_bound": core.quadratic_bound_report(),
        "q2_routes": core.q2_route_report(),
        "ca_inverse": core.ca_inverse_report(),
        "ca_layout": core.ca_layout_report(),
        "ca_cost_ties": core.ca_cost_tie_report(),
        "ca_bridge_counterexamples": core.ca_bridge_counterexample_report(),
        "oa_bug": core.oa_bug_report(),
        "p4_certificate": core.p4_certificate_report(),
        "d2_w3": core.d2_w3_report(),
        "flat_cvz": core.flat_cvz_pair_report(),
        "operator_algebra": core.operator_algebra_report(),
        "m2_factorization": core.m2_factorization_report(),
        "coherent_targets": core.coherent_targets_report(),
    }
    checks = build_checks(hygiene, reports)
    verdict_counts: Dict[str, int] = {}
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
            "fields": "Q (int/Fraction), GF(2) bit-mask cyclic polynomials, "
                      "exact GF(4) tables, exact rational Gram matrices",
            "restriction": "S <= T iff S=(A_1 tensor ... tensor A_k) T "
                           "for linear maps A_i",
            "subrank": "Q(T)=max{r: <r>_k <= T}; "
                       "Q~(T)=lim_n Q(T^{tensor n})^{1/n}",
            "caps": {
                "ca_inverse_n_cap": 60,
                "ca_layout_extra_n": [64],
                "slice_algebra_dim_max": 4,
                "slice_word_span_max": 3,
                "tensor_power_n_for_boxes": 2,
                "pt_rank_dim_max": 16,
                "verdict_ledger_min": 30,
            },
            "exact_arithmetic": True,
            "no_floats": True,
            "no_randomness": True,
            "no_clock": True,
            "no_sibling_imports": True,
            "bounded_searches_note":
                "bounded finite computations certify finite facts only; no "
                "finite scan is promoted to an asymptotic theorem",
        },
        "startup_web_search": sections.STARTUP_WEB_SEARCH,
        "primary_sources": sections.primary_sources_with_hashes(),
        "audit_scope": {
            "audited_lanes": [
                "round18_heterodox (prior)",
                "round18_heterodox2 (prior)",
                "round18_wave1_audit",
                "round18_coherent_audit",
                "round18_ca_bridge_audit",
                "round18_coherent_algebra",
                "round18_gauge_reformulation",
                "round18_spectral_frontier",
                "round18_geometry_monotones",
                "round18_coherent_construction (post-audit)",
                "round18_mm_connection",
                "round18_q2_proof",
                "round18_q2_adv",
                "round18_geometry_compression",
                "round18_algebraic_sep",
                "round18_ca_spacetime",
                "round18_ca_bridge",
                "round18_coherent_obstruction",
                "root claims.tsv",
            ],
            "read_only": True,
            "sibling_imports": False,
        },
        "hygiene": hygiene,
        "reports": reports,
        "verdict_ledger": sections.VERDICT_LEDGER,
        "verdict_counts": verdict_counts,
        "discrepancy_register": sections.DISCREPANCY_REGISTER,
        "hidden_assumptions": sections.HIDDEN_ASSUMPTIONS,
        "conflation_register": sections.CONFLATION_REGISTER,
        "definitional_audit": sections.DEFINITIONAL_AUDIT,
        "campaign_assessment": sections.CAMPAIGN_ASSESSMENT,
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
        "results_file": "experiments/round18_heterodox3/data/results.json",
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
        "notes": "Round-18 wave-3 independent heterodox/adversarial audit: "
                 "refutation of geometry_monotones GF(4) OA bug (R18GEOM-02/"
                 "03/10); audit of Q(T_pauli)=2 and Q(M_2)=2 proof routes "
                 "with minimal-gap ranking; quadratic exact-subrank bound "
                 "and Q(M_2/3/4) certification; CA unit decimation/layout "
                 "strongest honest statement; definitional vs substantive "
                 "assessment of Q~/moment-polytope/operator-algebra; "
                 "Theorem 2 tension at N=16; 12 deterministic checks.",
    }
    MANIFEST_FILE.write_text(canonical_json(manifest), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    m = main()
    print("wrote results_sha256=%s bytes=%s checks=%s failed=%s" % (
        m["results_sha256"], m["results_bytes"], m["check_count"],
        m["failed_checks"]))
