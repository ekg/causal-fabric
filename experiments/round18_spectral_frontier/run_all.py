"""Deterministic runner for the Round-18 spectral-frontier lane.

Usage from repo root:
    python3 -m experiments.round18_spectral_frontier.run_all

Writes ``data/results.json`` (canonical JSON: sorted keys, 2-space indent,
trailing newline) and ``manifest.json`` with SHA-256 hashes of the results and
of all owned lane sources, plus read-only hashes of the committed sibling
artefacts that are cited as text.  No floating point, randomness, wall clock,
third-party library or sibling-lane import is used.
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
BASE_COMMIT = sections.BASE_COMMIT
COMMAND = sections.COMMAND
TEST_COMMAND = sections.TEST_COMMAND

RESULTS_FILE = LANE_DIR / "data" / "results.json"
MANIFEST_FILE = LANE_DIR / "manifest.json"
CLAIMS_FILE = LANE_DIR / "claims.tsv"

OWNED_SOURCES = [
    "experiments/round18_spectral_frontier/__init__.py",
    "experiments/round18_spectral_frontier/core.py",
    "experiments/round18_spectral_frontier/sections.py",
    "experiments/round18_spectral_frontier/run_all.py",
    "experiments/round18_spectral_frontier/notes.md",
    "experiments/round18_spectral_frontier/claims.tsv",
    "tests/test_round18_spectral_frontier.py",
]

CITED_TEXT_FILES = [
    "ROUND18_BRIEF.md",
    "experiments/round17_pauli/notes.md",
    "experiments/round17_balcon/notes.md",
    "experiments/round17_spectral_exotic/notes.md",
    "experiments/round17_exotic_regularized/notes.md",
    "experiments/round17_ftilde_status/notes.md",
    "experiments/round18_heterodox/notes.md",
]


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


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
        m
        for m in full_imports
        if m.startswith("experiments.") and not m.startswith("experiments.round18_spectral_frontier")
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
        "experiments/round18_spectral_frontier/__init__.py",
        "experiments/round18_spectral_frontier/core.py",
        "experiments/round18_spectral_frontier/sections.py",
        "experiments/round18_spectral_frontier/run_all.py",
        "tests/test_round18_spectral_frontier.py",
    ):
        p = ROOT / rel
        if p.exists():
            modules.append(_scan_module(p))
    return {"modules": modules, "all_ok": all(m["ok"] for m in modules)}


COMMITTED_TARGET_PROFILES = {
    "Delta_4": [4, 4, 4],
    "M_2": [4, 4, 4],
    "T_trivial": [4, 4, 16, 4, 16, 4, 4],
    "T_pauli": [4, 4, 16, 4, 16, 4, 4],
    "K_4": [4, 4, 16, 4, 4, 4, 4],
    "OA_plus": [4, 16, 16, 4, 16, 4, 4],
    "OA_minus": [4, 16, 16, 4, 16, 4, 4],
}


def build_checks(hygiene: Dict[str, Any], reports: Dict[str, Any]) -> List[Dict[str, Any]]:
    checks: List[Dict[str, Any]] = []

    def add(cid: str, ok: bool, detail: Any) -> None:
        checks.append({"id": cid, "ok": bool(ok), "detail": detail})

    cat = reports["catalogue"]
    ck = reports["class_k"]
    pin = reports["pinning"]
    rp = reports["rank_product"]
    qt = reports["qtilde_rtilde"]
    sl = reports["slice_algebra"]
    a111 = reports["alg111"]
    ik3 = reports["invariant_k3"]
    org = reports["orbit_regularization"]
    mot = reports["motivating_filter_entropy"]
    sep = reports["separation"]

    add(
        "C01_static_hygiene_no_float_no_forbidden_no_sibling",
        hygiene["all_ok"] and len(hygiene["modules"]) == 5,
        {m["path"]: m["ok"] for m in hygiene["modules"]},
    )

    profile_matches = all(
        cat[name]["cut_profile"] == prof for name, prof in sorted(COMMITTED_TARGET_PROFILES.items())
    )
    add(
        "C02_catalogue_profiles_match_committed",
        profile_matches
        and all(cat[n]["all_cuts_flat"] for n in ("T_trivial", "T_pauli", "K_4", "OA_plus", "OA_minus", "M_2", "Delta_4"))
        and cat["W_3"]["all_cuts_flat"] is False
        and all(cat[n]["balanced"] for n in COMMITTED_TARGET_PROFILES),
        {
            "profiles": {n: cat[n]["cut_profile"] for n in sorted(COMMITTED_TARGET_PROFILES)},
            "W_3_flat": cat["W_3"]["all_cuts_flat"],
            "all_declared_balanced": all(cat[n]["balanced"] for n in COMMITTED_TARGET_PROFILES),
        },
    )

    matched_groups = {
        key: ck["per_tensor"][key]["gauge_values"] for key in ("T_trivial", "T_pauli", "OA_plus", "OA_minus", "M_2", "Delta_4")
    }
    pair_equal = (
        matched_groups["T_trivial"] == matched_groups["T_pauli"]
        and matched_groups["OA_plus"] == matched_groups["OA_minus"]
        and matched_groups["M_2"] == matched_groups["Delta_4"]
    )
    cmp_signs = {(c["pair"][0], c["pair"][1]): c["sign"] for c in ck["uniform_theta_comparisons"]}
    add(
        "C03_class_K_values_and_matched_pair_blindness",
        pair_equal
        and cmp_signs[("T_trivial", "OA_plus")] == -1
        and cmp_signs[("T_trivial", "K_4")] == 1
        and cmp_signs[("K_4", "OA_plus")] == -1
        and ck["per_tensor"]["T_trivial"]["uniform_theta_exponent_log2"] == 18
        and ck["per_tensor"]["OA_plus"]["uniform_theta_exponent_log2"] == 20
        and ck["per_tensor"]["K_4"]["uniform_theta_exponent_log2"] == 16
        and ck["per_tensor"]["M_2"]["uniform_theta_exponent_log2"] == 6,
        {
            "matched_pairs_class_K_equal": pair_equal,
            "uniform_theta_comparison_signs": {f"{a}/{b}": s for (a, b), s in sorted(cmp_signs.items())},
        },
    )

    pinned_values = {p["tensor"]: p["pinned_value"] for p in pin["pinned_unit_tensors"]}
    one_leg = {o["tensor"]: [o["Qtilde_exact"], o["Rtilde_exact"]] for o in pin["one_leg_sized_mm"]}
    own_bounds = {r["target"]: r["certified_unit_restriction"] for r in pin["own_unit_restriction_bounds"]}
    add(
        "C04_pinning_lemma_certificates",
        pinned_values == {"<1>_3": 1, "<2>_3": 2, "<3>_3": 3, "<4>_3": 4, "Delta_4": 4}
        and pin["pinned_unit_tensors"][4]["pinned_value"] == 4
        and one_leg == {"<2,1,1>": [1, 2], "<1,2,1>": [1, 2], "<1,1,2>": [1, 2]}
        and all(m["Q_exact"] == m["R_exact"] == m["pinned_value"] for m in pin["matrix_pinning_k2"])
        and all(
            any(v for k, v in c.items() if k.startswith("result_equals_unit"))
            for c in pin["pinned_closure"]
        )
        and own_bounds["Delta_4"] == 4
        and own_bounds["M_2"] == 2
        and own_bounds["OA_plus"] == 3
        and own_bounds["OA_minus"] == 3
        and own_bounds["K_4"] == 2
        and own_bounds["T_trivial"] == 2
        and own_bounds["T_pauli"] == 2
        and own_bounds["U_3"] == 2,
        {"pinned": pinned_values, "one_leg": one_leg, "own_unit_restriction_bounds": own_bounds},
    )

    add(
        "C05_rank_product_moment_functional_additivity_fails",
        all(m["ranks_multiplicative"] for m in rp["multiplicativity_checks"])
        and rp["rank_sum_ranks_add"]["ranks_add_on_all_cuts"] is True
        and rp["holder_scan_k4"]["cut_pairs_covered"] == 21
        and rp["holder_scan_k4"]["uncovered_pairs"] == []
        and rp["holder_scan_k3"]["cut_pairs_covered"] == 3
        and rp["holder_scan_k3"]["uncovered_pairs"] == []
        and rp["mixed_theta_strict_superadditive_count"] == len(rp["mixed_theta_defects"]) == 48
        and rp["mixed_theta_equality_count"] == 0
        and rp["mixed_theta_subadditive_count"] == 0,
        {
            "multiplicative": all(m["ranks_multiplicative"] for m in rp["multiplicativity_checks"]),
            "strict_superadditive": rp["mixed_theta_strict_superadditive_count"],
            "equality": rp["mixed_theta_equality_count"],
            "subadditive": rp["mixed_theta_subadditive_count"],
            "cut_pairs_covered": [rp["holder_scan_k4"]["cut_pairs_covered"], rp["holder_scan_k3"]["cut_pairs_covered"]],
            "total_instances": len(rp["mixed_theta_defects"]),
        },
    )

    add(
        "C06_qtilde_rtilde_not_spectral_exact_witnesses",
        qt["kron_identity"]["equals_M2"] is True
        and qt["seven_term_rank_certificate"]["sum_equals_M2"] is True
        and qt["consequences"]["M2_Q_bounds_own"] == [2, 4]
        and qt["consequences"]["M2_R_bounds_own"] == [4, 7]
        and qt["consequences"]["one_leg_Qtilde_product"] == 1
        and qt["consequences"]["one_leg_Rtilde_product"] == 8,
        {
            "kron_identity_holds": qt["kron_identity"]["equals_M2"],
            "seven_term_rank_holds": qt["seven_term_rank_certificate"]["sum_equals_M2"],
            "M2_Q_bounds_own": qt["consequences"]["M2_Q_bounds_own"],
            "M2_R_bounds_own": qt["consequences"]["M2_R_bounds_own"],
        },
    )

    inv_vals = sl["invariant_values"]
    add(
        "C07_slice_algebra_commutator_non_monotone",
        inv_vals["Delta_4"]["commutator_span_dim"] == 0
        and inv_vals["M_2"]["commutator_span_dim"] == 3
        and inv_vals["Delta_4"]["slice_algebra_dim"] == 4
        and inv_vals["M_2"]["slice_algebra_dim"] == 4
        and sl["non_invariant_witness_count"] >= 1
        and sl["separation_Delta4_vs_M2"]["separates"] is True,
        {
            "commutator_span_dim": {k: inv_vals[k]["commutator_span_dim"] for k in sorted(inv_vals)},
            "slice_algebra_dim": {k: inv_vals[k]["slice_algebra_dim"] for k in sorted(inv_vals)},
            "non_invariant_witness_count": sl["non_invariant_witness_count"],
            "witness_filters": [w["filter"] for w in sl["non_invariant_examples"]],
        },
    )

    add(
        "C08_111_algebra_values_properties_and_refutation",
        a111["dimensions"] == {"<2>_3": 2, "Delta_4": 4, "M_2": 1, "U_3": 1, "W_3": 2}
        and a111["all_theorem_7_4_properties_hold"] is True
        and a111["gl_invariance_holds_on_checks"] is True
        and a111["monotonicity_refutation"]["violated"] is True
        and a111["separation_Delta4_vs_M2"]["separates"] is True,
        {
            "dimensions": a111["dimensions"],
            "theorem_7_4_ok": a111["all_theorem_7_4_properties_hold"],
            "monotonicity_violated": a111["monotonicity_refutation"]["violated"],
            "separates_Delta4_M2": a111["separation_Delta4_vs_M2"]["separates"],
        },
    )

    add(
        "C09_invariant_theory_k3_frontier",
        ik3["hyperdeterminant_values"]["GHZ_3"] == "1"
        and ik3["hyperdeterminant_values"]["W_3"] == "0"
        and ik3["Det_D2_exact"] == "2"
        and ik3["Det_gl_law"]["all_laws_hold"] is True
        and ik3["rank_W3"]["lower"] == ik3["rank_W3"]["upper"] == 3
        and ik3["separation_D2_vs_W3"]["separated"] is True
        and len(ik3["frontier_k3_dims2"]) == 5,
        {
            "Det": ik3["hyperdeterminant_values"],
            "Det_gl_law_all": ik3["Det_gl_law"]["all_laws_hold"],
            "D2_vs_W_comparison": ik3["separation_D2_vs_W3"]["comparison"],
            "frontier_rows": len(ik3["frontier_k3_dims2"]),
        },
    )

    add(
        "C10_orbit_closure_and_fekete_regularization",
        org["orbit_degeneration"]["unique_leading"] is True
        and org["fekete_regularization"]["rank_multiplicativity_checks_all_pass"] is True
        and org["misaligned_profiles"]["max_flattening_witness"]["max_flattening_multiplicative"] is False
        and org["misaligned_profiles"]["min_flattening_witness"]["min_flattening_multiplicative"] is False
        and org["support_monotonicity_counterexample"]["violates_monotonicity"] is True
        and all(e["still_not_spectral"] for e in org["fekete_regularization"]["entries"]),
        {
            "unique_leading_term": org["orbit_degeneration"]["unique_leading_term"],
            "max_flattening_values": org["misaligned_profiles"]["max_flattening_witness"]["max_values"],
            "min_flattening_values": org["misaligned_profiles"]["min_flattening_witness"]["min_values"],
            "support_after": org["support_monotonicity_counterexample"]["support_after"],
        },
    )

    add(
        "C11_flat_evaluation_entropy_witness",
        mot["before_is_flat_maximal"] is True
        and mot["entropy_strictly_decreased"] is True
        and mot["integer_certificate"]["holds"] is True
        and mot["rho_1_after_diagonal"] == ["1/7", "1/7", "4/7", "1/7"],
        {
            "rho_after": mot["rho_1_after_diagonal"],
            "entropy_base2_certificate": mot["integer_certificate"],
        },
    )

    pair_status = {tuple(p["pair"]): p["separation_status"] for p in sep["declared_pairs"]}
    add(
        "C12_separation_ledger_and_open_items",
        len(sep["declared_pairs"]) == 4
        and ("M_2", "Delta_4") in pair_status
        and "omega > 2" in pair_status[("M_2", "Delta_4")]
        and pair_status[("T_trivial", "T_pauli")].startswith("open")
        and pair_status[("OA_plus", "OA_minus")].startswith("open")
        and pair_status[("K_4", "Delta_4")].startswith("separated")
        and len(sections.OPEN_LEDGER) >= 5
        and len(sections.RESIDUAL_RISKS) >= 5,
        {
            "pair_status": {f"{a}/{b}": v for (a, b), v in sorted(pair_status.items())},
            "open_items": len(sections.OPEN_LEDGER),
            "residual_risks": len(sections.RESIDUAL_RISKS),
        },
    )

    add(
        "C13_primary_sources_and_novelty_audit",
        len(sections.PRIMARY_SOURCES) >= 6
        and sum(1 for s in sections.PRIMARY_SOURCES if s["status"] == "fetched_verified") >= 3
        and all(len(s["quote_sha256"]) == 64 for s in sections.PRIMARY_SOURCES)
        and all("verified_labels" in s and len(s["verified_labels"]) >= 1 for s in sections.PRIMARY_SOURCES)
        and len(sections.NOVELTY_VERDICTS) >= 5
        and all("prior_source" in v for v in sections.NOVELTY_VERDICTS),
        {
            "source_ids": [s["id"] for s in sections.PRIMARY_SOURCES],
            "fetched_verified": sum(1 for s in sections.PRIMARY_SOURCES if s["status"] == "fetched_verified"),
            "novelty_verdict_count": len(sections.NOVELTY_VERDICTS),
        },
    )

    # determinism: recompute two reports and compare to the recorded ones
    det_a = canonical_json(jsonable(core.catalogue_report())) == canonical_json(jsonable(cat))
    det_b = canonical_json(jsonable(core.class_k_report())) == canonical_json(jsonable(ck))
    add(
        "C14_deterministic_rerun",
        det_a and det_b,
        {"catalogue_stable": det_a, "class_k_stable": det_b},
    )

    return checks


def cited_hashes() -> Dict[str, str]:
    out: Dict[str, str] = {}
    for rel in CITED_TEXT_FILES:
        p = ROOT / rel
        out[rel] = sha256_file(p) if p.exists() else "MISSING"
    return out


def claim_count() -> int:
    if not CLAIMS_FILE.exists():
        return 0
    lines = [ln for ln in CLAIMS_FILE.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return max(0, len(lines) - 1)


def claim_ids() -> List[str]:
    if not CLAIMS_FILE.exists():
        return []
    with CLAIMS_FILE.open(encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        return [row["id"] for row in reader]


def main() -> None:
    hygiene = build_hygiene()
    reports = {
        "catalogue": core.catalogue_report(),
        "class_k": core.class_k_report(),
        "pinning": core.pinning_report(),
        "rank_product": core.rank_product_report(),
        "qtilde_rtilde": core.qtilde_rtilde_report(),
        "slice_algebra": core.slice_algebra_report(),
        "alg111": core.alg111_catalogue_report(),
        "invariant_k3": core.invariant_k3_report(),
        "orbit_regularization": core.orbit_regularization_report(),
        "motivating_filter_entropy": core.motivating_filter_entropy_report(),
        "separation": core.separation_report(),
    }
    checks = build_checks(hygiene, reports)
    failed = [c["id"] for c in checks if not c["ok"]]
    ids = claim_ids()
    prefix_ok = all(cid.startswith(PREFIX) for cid in ids)

    report = {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "base_commit": BASE_COMMIT,
        "startup_web_search": sections.STARTUP_WEB_SEARCH,
        "parameters": sections.PARAMETERS,
        "hygiene": hygiene,
        "exact_computations": reports,
        "class_k_definition": sections.CLASS_K_DEFINITION,
        "no_go_results": sections.NO_GO_RESULTS,
        "complete_frontier_notes": sections.COMPLETE_FRONTIER_NOTES,
        "open_ledger": sections.OPEN_LEDGER,
        "residual_risks": sections.RESIDUAL_RISKS,
        "novelty_verdicts": sections.NOVELTY_VERDICTS,
        "cited_committed_values": sections.CITED_COMMITTED_VALUES,
        "primary_sources": sections.PRIMARY_SOURCES,
        "cited_text_sha256": cited_hashes(),
        "checks": checks,
        "check_count": len(checks),
        "failed_checks": failed,
        "claim_ids": ids,
        "claim_prefix_ok": prefix_ok,
    }

    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_FILE.write_text(canonical_json(jsonable(report)), encoding="utf-8")

    owned_hashes = {}
    for rel in OWNED_SOURCES:
        p = ROOT / rel
        owned_hashes[rel] = sha256_file(p) if p.exists() else None

    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "base_commit": BASE_COMMIT,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "claim_count": claim_count(),
        "claim_prefix_ok": prefix_ok,
        "check_count": len(checks),
        "failed_checks": failed,
        "results_file": sections.RESULTS_FILE,
        "results_sha256": sha256_file(RESULTS_FILE),
        "results_bytes": RESULTS_FILE.stat().st_size,
        "owned_source_sha256": owned_hashes,
        "cited_text_sha256": report["cited_text_sha256"],
        "parameters": sections.PARAMETERS,
        "primary_source_ids": [s["id"] for s in sections.PRIMARY_SOURCES],
        "notes": (
            "Round-18 spectral-frontier lane: exact obstruction package and frontier map for "
            "universal spectral points beyond class K (cut/gauge/singleton quantum/support/"
            "groupings/laminar). Proved: spectral-pinning lemma; Holder additivity rigidity of "
            "rank-product moment functionals; exact non-multiplicativity of Q~ and R~ (hence "
            "they are not spectral points); non-monotonicity of slice-algebra, commutator-span "
            "and 111-algebra dimensions with exact invertible-filter witnesses; invariant-theory "
            "no-go on 2x2x2 with complete k=3 dims-2 frontier; orbit-closure degeneration and "
            "Fekete regularisation fixed points; flat evaluation entropy witness. Exact "
            "evaluation on T_trivial/T_pauli/K_4/OA/M_2/Delta_4."
        ),
    }
    MANIFEST_FILE.write_text(canonical_json(jsonable(manifest)), encoding="utf-8")

    print(
        "round18_spectral_frontier: %d checks, %d failed, %d claims"
        % (len(checks), len(failed), manifest["claim_count"])
    )
    if failed:
        raise SystemExit("failed checks: %s" % ", ".join(failed))


if __name__ == "__main__":
    main()
