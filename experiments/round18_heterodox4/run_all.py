"""Deterministic runner for Round-18 lane ``round18_heterodox4``.

Usage from repo root:
    python3 -m experiments.round18_heterodox4.run_all

Writes ``data/results.json`` (sorted keys, 2-space indent, trailing newline)
and ``manifest.json`` with SHA-256 hashes.  No floats, randomness, clock,
third-party library or sibling-lane import is used; committed targets are
read only as text/JSON/TSV.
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
    "experiments/round18_heterodox4/__init__.py",
    "experiments/round18_heterodox4/core.py",
    "experiments/round18_heterodox4/sections.py",
    "experiments/round18_heterodox4/run_all.py",
    "experiments/round18_heterodox4/notes.md",
    "experiments/round18_heterodox4/claims.tsv",
    "tests/test_round18_heterodox4.py",
]

AUDITED_TARGETS = [
    "ROUND18_BRIEF.md",
    "claims.tsv",
    "report_round18.md",
    "manuscript_round18.md",
    "experiments/round18_heterodox/notes.md",
    "experiments/round18_heterodox/claims.tsv",
    "experiments/round18_heterodox2/notes.md",
    "experiments/round18_heterodox2/claims.tsv",
    "experiments/round18_heterodox3/notes.md",
    "experiments/round18_heterodox3/claims.tsv",
    "experiments/round18_wave1_audit/notes.md",
    "experiments/round18_wave1_audit/claims.tsv",
    "experiments/round18_wave2_audit/notes.md",
    "experiments/round18_wave2_audit/claims.tsv",
    "experiments/round18_wave3_audit/notes.md",
    "experiments/round18_wave3_audit/claims.tsv",
    "experiments/round18_coherent_audit/notes.md",
    "experiments/round18_coherent_audit/claims.tsv",
    "experiments/round18_coherent_construction/notes.md",
    "experiments/round18_coherent_construction/claims.tsv",
    "experiments/round18_coherent_construction/data/results.json",
    "experiments/round18_coherent_construction/manifest.json",
    "experiments/round18_coherent_algebra/notes.md",
    "experiments/round18_coherent_algebra/claims.tsv",
    "experiments/round18_coherent_algebra/data/results.json",
    "experiments/round18_ca_bridge_audit/notes.md",
    "experiments/round18_ca_bridge_audit/claims.tsv",
    "experiments/round18_ca_bridge_audit/data/results.json",
    "experiments/round18_ca_nonlinear/notes.md",
    "experiments/round18_ca_nonlinear/claims.tsv",
    "experiments/round18_ca_nonlinear/data/results.json",
    "experiments/round18_ca_nonlinear/manifest.json",
    "experiments/round18_operator_matroids/notes.md",
    "experiments/round18_operator_matroids/claims.tsv",
    "experiments/round18_operator_matroids/data/results.json",
    "experiments/round18_operator_matroids/core.py",
    "experiments/round18_operator_matroids/manifest.json",
    "experiments/round18_moment_spectral/notes.md",
    "experiments/round18_moment_spectral/claims.tsv",
    "experiments/round18_moment_spectral/data/results.json",
    "experiments/round18_spectral_frontier/notes.md",
    "experiments/round18_spectral_frontier/claims.tsv",
    "experiments/round18_spectral_frontier/data/results.json",
    "experiments/round18_geometry_monotones/notes.md",
    "experiments/round18_geometry_monotones/claims.tsv",
    "experiments/round18_geometry_monotones/data/results.json",
    "experiments/round18_geometry_monotones/core.py",
    "experiments/round18_geometry_monotones/manifest.json",
    "experiments/round18_geometry_compression/notes.md",
    "experiments/round18_geometry_compression/claims.tsv",
    "experiments/round18_geometry_compression/data/results.json",
    "experiments/round18_mm_audit/notes.md",
    "experiments/round18_mm_audit/claims.tsv",
    "experiments/round18_mm_audit/data/results.json",
    "experiments/round18_ca_bridge/notes.md",
    "experiments/round18_ca_bridge/claims.tsv",
    "experiments/round18_ca_bridge/data/results.json",
    "experiments/round18_ca_bridge/manifest.json",
    "experiments/round18_ca_spacetime/notes.md",
    "experiments/round18_ca_spacetime/claims.tsv",
    "experiments/round18_ca_spacetime/data/results.json",
    "experiments/round18_ca_spacetime/manifest.json",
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


def _has_float(obj: Any) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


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
        and not m.startswith("experiments.round18_heterodox4")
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
        "experiments/round18_heterodox4/__init__.py",
        "experiments/round18_heterodox4/core.py",
        "experiments/round18_heterodox4/sections.py",
        "experiments/round18_heterodox4/run_all.py",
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


def build_checks(hygiene: Dict[str, Any], reports: Dict[str, Any]) -> List[Dict[str, Any]]:
    checks: List[Dict[str, Any]] = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    rem = reports["remediation"]
    oa = reports["oa_gf4"]
    coh = reports["coherent"]
    q2 = reports["q2_robustness"]
    opm = reports["operator_matroids"]
    ca = reports["ca_inverse_layout"]
    sg = reports["ca_sparse_semigroup"]
    mom = reports["moment_notation"]
    man = reports["manifest_integrity"]

    add("C01_hygiene_provenance_contract",
        hygiene["all_ok"] and hygiene["no_floating_point"] and
        hygiene["no_randomness"] and hygiene["no_clock"] and
        hygiene["no_sibling_imports"] and not _has_float(reports) and
        bool(sections.STARTUP_WEB_SEARCH["web_search_response_ids"]) and
        bool(sections.STARTUP_WEB_SEARCH["fetch_content_response_ids"]),
        "AST hygiene, no floats/RNG/clock/sibling imports, startup ids")

    add("C02_manifest_integrity_all_round18_lanes",
        man["all_ok"] and man["lane_count"] >= 27 and not man["failures"],
        "results_sha256/bytes and owned source hashes match for all 27 "
        "round18 lane manifests")

    ccoh = rem["coherent_construction"]
    can = rem["ca_nonlinear"]
    opmd = rem["operator_matroids"]
    comp = rem["geometry_compression"]
    add("C03_remediation_core_status_consistency",
        ccoh["results_statement_open"] and
        ccoh["reduction_statement_forward_open"] and
        ccoh["manifest_notes_open"] and ccoh["claims_theorem2_open"] and
        ccoh["results_n2_brackets"] == {"T_pauli": [6, 12],
                                        "T_trivial": [6, 16]} and
        all(can.values()) and all(opmd.values()) and all(comp.values()),
        "coherent construction Theorem1/2 open; CA nonlinear caveats; "
        "operator_matroids and geometry_compression remediations consistent")

    geo = rem["geometry_monotones"]
    cab = rem["ca_bridge"]
    cas = rem["ca_spacetime_notes"]
    momr = rem["moment_spectral"]
    root = rem["root_claims"]
    add("C04_post_audit_residual_remediation_confirmed",
        geo["notes_stale_count"] == 0 and not geo["claim06_stale_mstar3"] and
        geo["results_OA_values_corrected"] and geo["claims02_mstar_corrected"] and
        cab["results_R18CAB_04_statement_has_full_window_caveat"] and
        cab["results_R18CAB_04_mentions_VXA_bound"] and
        not cab["notes_stale_reversible_heading"] and
        not cab["notes_stale_reversible_paragraph"] and
        not cab["notes_stale_zero_gap_item"] and not cab["notes_stale_VXA_bound"] and
        cab["results_R18CAB_08_status"] == "refuted" and
        not cas["notes_identity_slip_present"] and
        not cas["notes_PartA_display_unqualified"] and
        not cas["notes_v_display_unqualified"] and
        cas["results_R18CA_04_has_identity_caveat"] and
        cas["results_R18CA_05_has_identity_caveat"] and
        not momr["claims_R18MOM_02_stale_notation"] and
        momr["notes_stale_notation_line"] is None and
        momr["results_has_correct_label"] and
        not root["R18GEOM_06_stale_mstar3"] and not root["R18MOM_02_stale_D2"],
        "post-audit coordinator remediation verified: CA bridge full-window/"
        "permutation-shift caveats, geometry OA notes/claim06/root06, "
        "ca_spacetime identity displays, moment D2 notation all fixed")

    add("C05_OA_GF4_true_and_buggy_certificates",
        oa["true_OA_profile_is_4_16_16_4_16_4_4"] and
        oa["alternative_OA_convention_matches"] and
        oa["T_trivial_profile_is_4_4_16_4_16_4_4"] and
        oa["buggy_OA_plus_equals_T_trivial"] and
        oa["buggy_OA_plus_profile_is_4_4_16_4_16_4_4"] and
        oa["true_OA_pt_rank_16_both"] and
        oa["buggy_OA_pt_rank_pair"] == [4, 10] and
        oa["true_OA_slice_Mat4_both"] and
        oa["T_trivial_slice_C4"] and oa["T_pauli_slice_Mat4"] and
        not oa["buggy_table_is_gf4_field"],
        "true OA profile/PT/slice algebra; buggy table artifact reproduced")

    add("C06_coherent_theorem_status_and_boxes",
        coh["theorem1_lemma_counterexample"]["refutes_span_equals_D_r"] and
        coh["target_1_to_8"] == [4, 13, 46, 163, 582, 2076, 7415, 26483] and
        coh["target_minimality_exact"] and
        coh["pauli_quadratic_upper_1_to_8"] ==
        [2, 9, 35, 135, 527, 2079, 8255, 32895] and
        coh["pauli_obstructed_n1_to_5"] and
        coh["pauli_n6_margin"] == -3 and
        all(v["bijective_matching"] for v in coh["box_n1"].values()) and
        all(v["bijective_matching"] and v["matched_count"] == 6
            for v in coh["box_n2"].values()) and
        coh["theorem2_tension_with_quadratic_bound"][1]["upper_exceeds_N_over_2"] and
        coh["theorem2_tension_with_quadratic_bound"][1]["straddles_N_over_2"],
        "Theorem1 lemma counterexample; targets; quadratic upper; n=2 "
        "boxes; Theorem2 N=16 tension 9>8 with lower 6")

    add("C07_Q_Tpauli_and_Q_M2_robustness",
        all(q2["pauli_products"].values()) and
        q2["matched_profile_4_4_16_4_16_4_4"] and
        q2["contraction_trivial_eq_S_trivial"] and
        q2["contraction_pauli_eq_S_pauli"] and
        q2["M2_profile_4_4_4_flat"] and
        q2["M2_box_2_3"]["bijective_matching"] and
        q2["M2_slice_block_rank_formula"]["rank_formula_holds_81"] and
        q2["M2_slice_block_rank_formula"]["nonzero_ranks"] == [0, 2, 4] and
        q2["boxes_n1"]["T_trivial"]["ok"] and
        q2["boxes_n1"]["T_pauli"]["ok"] and
        q2["rank_squeeze"]["border_rank_equals_rank_both"] and
        q2["two_cover_intersection_audit"]["Q_pairwise_ok"] and
        q2["two_cover_intersection_audit"]["K_pairwise_ok"],
        "Pauli algebra/contraction/boxes; M2 block rank formula; two-cover "
        "intersection dims; rank/border rank 16")

    add("C08_operator_matroids_promoted_theorem_robustness",
        opm["charpolys_match_all_7_masks"] and
        opm["all_cuts_flat_both"] and opm["norm_sq_trace_6_both"] and
        opm["grams_differ_on_pair_cuts"] and
        opm["maxrank_T_sk_2"] and opm["maxrank_S_prime_3"] and
        opm["S_prime_witness_det"] == "-2" and
        opm["ncrank_both_3"]["both_equal_3"] and
        opm["singleton_ranks_T_sk_S_prime"] == [3, 3] and
        opm["multiplicativity_witness"]["fails_multiplicativity"] and
        opm["multiplicativity_witness"]["witness_rank"] == 2,
        "T_sk/S_prime matched charpolys, maxrank 2 vs 3, ncrank 3, "
        "multiplicativity failure witness")

    add("C09_CA_inverse_layout_sparse_semigroup",
        ca["inverse_all_ok"] and ca["decimation_all_ok"] and
        ca["n5_conjugacy"]["Pi_P5_Pi_inv_eq_Q5"] and
        not ca["n5_conjugacy"]["P5_eq_Q5"] and
        ca["two_power_shared_gaps"] == [1, 0, 1, 0] and
        ca["two_power_separate_gaps"] == [1, 4, 9, 20] and
        ca["identity_omega_edge"]["strict_less"] and
        sg["sparse_counterexamples"]["example_a"]["refutes_unqualified_formula"] and
        sg["sparse_counterexamples"]["example_b"]["refutes_unqualified_formula"] and
        sg["sparse_counterexamples"]["example_a"]["same_transfer_polynomial"] and
        sg["semigroup_sizes_match_audit"] and
        sg["semigroup_unreachable_units_match_audit"] and
        sg["semigroup_all_rev_inv_closed"] and sg["semigroup_mixed_zero"] and
        [m["N"] for m in sg["semigroup_notes_max_word_length_mismatches"]] ==
        [2, 3, 4, 6, 9, 12],
        "CA inverse/layout/n5 conjugacy; sparse X_A counterexamples; "
        "semigroup BFS and six max-word-length mismatches")

    add("C10_moment_D2_notation_counterexample",
        mom["true_normalized_profile"] == ["1/3", "2/3"] and
        mom["all_legs_filtered_normalized_profile"] == ["1/9", "8/9"] and
        mom["notation_is_inconsistent"],
        "true D2 squared weights 1:2 vs all-legs filtered 1:8")

    allowed = {"confirmed", "confirmed_with_qualification",
               "confirmed_with_reframing", "confirmed_with_counterexample",
               "refuted", "outdated", "open"}
    counts: Dict[str, int] = {}
    for v in sections.VERDICT_LEDGER:
        counts[v["verdict"]] = counts.get(v["verdict"], 0) + 1
    add("C11_verdict_ledger_discrepancy_and_questions",
        len(sections.VERDICT_LEDGER) >= 30 and
        all(v["verdict"] in allowed for v in sections.VERDICT_LEDGER) and
        any(v["verdict"] == "refuted" for v in sections.VERDICT_LEDGER) and
        any(v["verdict"] == "open" for v in sections.VERDICT_LEDGER) and
        len(sections.DISCREPANCY_REGISTER) >= 10 and
        bool(sections.REDIRECTED_QUESTIONS) and
        bool(sections.HIDDEN_ASSUMPTIONS) and
        counts.get("refuted", 0) >= 8 and counts.get("confirmed", 0) >= 12,
        "34 verdict entries with confirmed/refuted/open; 10 discrepancies; "
        "questions/assumptions present")

    add("C12_claims_and_deliverable_contract",
        claim_row_count() == 17 and len(sections.NARRATIVE_SECTIONS) == 9 and
        len(sections.CONFLATION_REGISTER) == 8 and
        len(sections.RESIDUAL_RISKS) >= 6,
        "17 claims; narrative, conflation, residual-risk ledgers complete")

    return checks


def build_results() -> Dict[str, Any]:
    hygiene = build_hygiene()
    reports = {
        "remediation": core.remediation_consistency_report(),
        "manifest_integrity": core.manifest_integrity_report(),
        "oa_gf4": core.oa_gf4_report(),
        "coherent": core.coherent_theorem_report(),
        "q2_robustness": core.q2_robustness_report(),
        "operator_matroids": core.operator_matroids_report(),
        "ca_inverse_layout": core.ca_inverse_layout_report(),
        "ca_sparse_semigroup": core.ca_sparse_and_semigroup_report(),
        "moment_notation": core.moment_notation_report(),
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
                      "exact GF(4) tables, exact integer Gram matrices, "
                      "exact rational RREF/charpolys",
            "restriction": "S <= T iff S=(A_1 tensor ... tensor A_k) T for "
                           "linear maps A_i",
            "subrank": "Q(T)=max{r: <r>_k <= T}; Q~(T)=lim_n "
                       "Q(T^{tensor n})^{1/n}",
            "caps": {
                "oa_profile_cuts": 7,
                "oa_slice_algebra_dim": 16,
                "ca_inverse_n_range": [4, 60],
                "ca_decimation_extra_n": [64],
                "ca_semigroup_n_range": [2, 13],
                "operator_masks": [1, 2, 3, 4, 5, 6, 7],
                "coherent_thresholds_n_max": 8,
                "m2_rank_formula_tuples": 81,
                "finite_checks_only": True,
            },
            "exact_arithmetic": True,
            "no_floats": True,
            "no_randomness": True,
            "no_clock": True,
            "no_sibling_imports": True,
            "bounded_searches_note": "bounded finite computations certify "
                "finite facts only; all universal theorem claims rest on "
                "written proofs audited as committed text, not formalized.",
        },
        "startup_web_search": sections.STARTUP_WEB_SEARCH,
        "primary_sources": sections.primary_sources_with_hashes(),
        "audit_scope": {
            "read_only": True,
            "sibling_imports": False,
            "audited_lanes": [
                "round18_coherent_construction (post-audit)",
                "round18_geometry_monotones (post-fix)",
                "round18_operator_matroids (post-fix)",
                "round18_ca_bridge / round18_ca_spacetime / "
                "round18_ca_nonlinear (post-remediation)",
                "round18_ca_bridge_audit",
                "round18_moment_spectral",
                "round18_spectral_frontier",
                "round18_coherent_algebra",
                "round18_mm_audit",
                "round18_geometry_compression",
                "round18_wave1_audit / wave2_audit / wave3_audit",
                "round18_heterodox / heterodox2 / heterodox3",
                "root claims.tsv, report_round18.md, manuscript_round18.md",
            ],
        },
        "hygiene": hygiene,
        "reports": reports,
        "verdict_ledger": sections.VERDICT_LEDGER,
        "verdict_counts": verdict_counts,
        "discrepancy_register": sections.DISCREPANCY_REGISTER,
        "hidden_assumptions": sections.HIDDEN_ASSUMPTIONS,
        "conflation_register": sections.CONFLATION_REGISTER,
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
    results = jsonable(build_results())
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
        "results_file": "experiments/round18_heterodox4/data/results.json",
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
        "notes": "Round-18 wave-4 independent heterodox audit: post-rejection "
                 "remediation consistency across claims/notes/results/manifest "
                 "at d34c40d; residual stale text in ca_bridge, "
                 "geometry_monotones, ca_spacetime and moment_spectral; "
                 "Theorem 1/2 status and N=16 endangerment; true GF(4) OA "
                 "tensors; Q(T_pauli)=2 and Q(M_2)=2 robustness; operator "
                 "T_sk/S_prime theorem; CA inverse/layout/sparse/semigroup "
                 "certificates; 12 deterministic checks.",
    }
    MANIFEST_FILE.write_text(canonical_json(manifest), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    m = main()
    print("wrote results_sha256=%s bytes=%s checks=%s failed=%s" % (
        m["results_sha256"], m["results_bytes"], m["check_count"],
        m["failed_checks"]))
