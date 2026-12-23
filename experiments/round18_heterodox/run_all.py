"""Deterministic runner for the Round-18 heterodox audit lane.

Usage from repo root:
    python3 -m experiments.round18_heterodox.run_all

Writes ``data/results.json`` (canonical JSON: sorted keys, 2-space indent,
trailing newline) and ``manifest.json`` with SHA-256 hashes of the results and
of all owned lane sources, plus read-only hashes of the audited committed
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
    "experiments/round18_heterodox/__init__.py",
    "experiments/round18_heterodox/core.py",
    "experiments/round18_heterodox/sections.py",
    "experiments/round18_heterodox/run_all.py",
    "experiments/round18_heterodox/notes.md",
    "experiments/round18_heterodox/claims.tsv",
    "tests/test_round18_heterodox.py",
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
    """No-substitution AST scan for one owned module."""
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
        if m.startswith("experiments.")
        and not m.startswith("experiments.round18_heterodox")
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
        "experiments/round18_heterodox/__init__.py",
        "experiments/round18_heterodox/core.py",
        "experiments/round18_heterodox/sections.py",
        "experiments/round18_heterodox/run_all.py",
        "tests/test_round18_heterodox.py",
    ):
        modules.append(_scan_module(ROOT / rel))
    return {
        "modules": modules,
        "all_ok": all(m["ok"] for m in modules),
    }


def build_checks(hygiene: Dict[str, Any]) -> List[Dict[str, Any]]:
    checks: List[Dict[str, Any]] = []

    def add(cid: str, ok: bool, detail: Any) -> None:
        checks.append({"id": cid, "ok": bool(ok), "detail": detail})

    # 1. static hygiene
    add(
        "C01_static_hygiene_no_float_no_forbidden_no_sibling",
        hygiene["all_ok"],
        {m["path"]: m["ok"] for m in hygiene["modules"]},
    )

    # 2. classical hyperdeterminant / three-tangle separation
    hd = core.hyperdeterminant_report()
    add(
        "C02_cayley_hyperdeterminant_classical_separation",
        hd["ghz_sloccs_class_nonzero_det"]
        and hd["w_sloccs_class_zero_det"]
        and hd["det_d2_is_two"]
        and hd["three_tangle_ghz"] == "1"
        and hd["three_tangle_w"] == "0"
        and hd["three_tangle_d2"] == "8/9",
        hd,
    )

    # 3. B profile: D_2 and W equal, GHZ different
    bp = core.b_profile_report_3qubit()
    add(
        "C03_B_profile_D2_equals_W_differs_from_GHZ",
        bp["D2_W_profile_equal"]
        and bp["D2_W_gram_equal"]
        and bp["D2_normalized_spectrum"] == ["1/3", "2/3"]
        and bp["GHZ_normalized_spectrum"] == ["1/2", "1/2"]
        and not bp["D2_balanced"]
        and not bp["W_balanced"],
        bp,
    )

    # 4. exact tensor ranks via slice spaces
    rk = core.rank_D2_W_report()
    add(
        "C04_exact_ranks_R_D2_2_R_W_3",
        rk["R_D2"] == 2
        and rk["R_W"] == 3
        and rk["det_grid_identity_minus_beta_squared"]
        and rk["rank_one_locus_single_line"]
        and rk["rank_gap_RW_minus_RD2"] == 1,
        rk,
    )

    # 5. exact CVZ log gaps
    lg = core.log_gap_report()
    add(
        "C05_CVZ_exact_log_gap_identities",
        lg["gap_equals_one_third_log2_32_over_27"]
        and lg["gap_equals_five_thirds_minus_log2_3"]
        and lg["gap_positive"]
        and lg["P_theta_gap_equals_one_half_log2_32_over_27"]
        and lg["P_theta_gap_equals_five_halves_minus_three_halves_log2_3"]
        and lg["P_theta_gap_positive"]
        and lg["P_theta_D2_unit_equilateral_L_3_2"] == "3/2 + (0)*log2(3)",
        lg,
    )

    # 6. P_theta rescaling identity on star metrics
    pt = core.p_theta_rescaling_report()
    add(
        "C06_P_theta_is_scalar_multiple_of_CVZ_point",
        pt["all_scale_identities_hold"]
        and pt["all_gaps_positive"]
        and all(r["H_D2_equals_L"] for r in pt["rows"]),
        pt,
    )

    # 7. B point vs entanglement-polytope max
    mp = core.moment_polytope_vs_b_report()
    add(
        "C07_moment_polytope_max_vs_B_point_gap",
        mp["D2_polytope_max_strictly_above_B_point"]
        and mp["W_polytope_max_equals_B_point"],
        mp,
    )

    # 8. d_d algebraic identity
    dd = core.d_d_threshold_report()
    add(
        "C08_d_d_threshold_identity_and_signs",
        dd["identity_holds_all"] and dd["strict_separation_d_ne_3"] and dd["first_strict_d"] == 2,
        dd,
    )

    # 9. Wave-9 constant exact arithmetic
    w9 = core.wave9_constant_report()
    add(
        "C09_wave9_constant_brackets_and_binomial",
        w9["bracket_verified_by_integer_cubes"]
        and w9["c_gt_sqrt6"]
        and w9["c_gt_3"]
        and w9["c_lt_4"]
        and w9["theta_bracket_verified"]
        and w9["theta_squared_equals_c"]
        and w9["binomial_all_below_limit"],
        w9,
    )

    # 10. n=2 tri-coloured witness
    wit = core.n2_tricolored_witness_report()
    add(
        "C10_n2_tricolored_sum_free_witness",
        wit["is_tricolored_sum_free"]
        and wit["distinct_labels"]
        and wit["matched"]
        and wit["cross_sum_free"]
        and wit["all_pauli_coefficients_nonzero"]
        and wit["pauli_coefficients"] == [1, 1, 1, -1, -1, 1],
        wit,
    )

    # 11. coherent counterexample: Q_M basis dependence
    coh = core.coherent_counterexample_report()
    add(
        "C11_coherent_counterexample_Q_M_1_Q_2",
        coh["strict_coherent_gap"]
        and coh["Q_M_of_T_standard_basis"] == 1
        and coh["Q_M_of_unit2"] == 2
        and coh["Ainv_cubed_T_equals_unit2"]
        and coh["T_support_size"] == 8
        and coh["T_values_sorted"] == ["2", "3", "3", "3", "5", "5", "5", "9"],
        coh,
    )

    # 12-14. twisted pair invariants
    tw = core.twisted_invariants_report()
    add(
        "C12_twisted_pair_identical_profile_balanced",
        tw["identical_complete_profile"]
        and tw["identical_singleton_grams"]
        and tw["trivial"]["cut_profile"] == [4, 4, 16, 4, 16, 4, 4]
        and tw["pauli"]["cut_profile"] == [4, 4, 16, 4, 16, 4, 4]
        and tw["trivial"]["balanced"]
        and tw["pauli"]["balanced"],
        {
            "trivial_profile": tw["trivial"]["cut_profile"],
            "pauli_profile": tw["pauli"]["cut_profile"],
            "balanced": [tw["trivial"]["balanced"], tw["pauli"]["balanced"]],
        },
    )
    add(
        "C13_twisted_PT_ranks_4_vs_16",
        tw["trivial"]["pt01_rank"] == 4
        and tw["pauli"]["pt01_rank"] == 16
        and tw["trivial"]["rho01_rank"] == 4
        and tw["pauli"]["rho01_rank"] == 4,
        {
            "trivial_pt": tw["trivial"]["pt01_rank"],
            "pauli_pt": tw["pauli"]["pt01_rank"],
            "rho01_ranks": [tw["trivial"]["rho01_rank"], tw["pauli"]["rho01_rank"]],
        },
    )
    add(
        "C14_PT_rank_not_GL_invariant_spectator_filter",
        tw["spectator_filter_witness"]["pt_rank_changed_under_invertible_filter"]
        and tw["spectator_filter_witness"]["filtered_trivial_matches_pauli_pt_rank"],
        tw["spectator_filter_witness"],
    )

    # 15. CA Rule-150 static/causal check
    ca = core.ca_static_causal_report(N=5, max_depth=4)
    add(
        "C15_CA_rule150_matched_spectra_distinct_tensors_depth_diff",
        ca["lambda_profiles_every_cut_equal"]
        and ca["tensors_distinct"]
        and ca["cuts_checked"] == 1022
        and ca["min_radius1_depth_T1"] == 1
        and ca["min_radius1_depth_T2"] == 2
        and ca["min_depth_differs"]
        and not ca["search_cap_hit"],
        ca,
    )

    # 16. verdict ledger consistency
    entries = sections.VERDICT_ENTRIES
    ids = [e["id"] for e in entries]
    allowed_verdicts = {
        "confirmed",
        "confirmed_with_qualification",
        "confirmed_with_reframing",
        "confirmed_with_counterexample",
    }
    vc = core.verdict_counts(entries)
    add(
        "C16_verdict_ledger_consistency",
        len(ids) == len(set(ids))
        and len(ids) >= 20
        and all(e["verdict"] in allowed_verdicts for e in entries)
        and sum(vc.values()) == len(entries)
        and vc.get("refuted", 0) == 0,
        {"count": len(entries), "counts": vc, "duplicates": len(ids) - len(set(ids))},
    )

    # 17. registers populated and ids unique
    regs = {
        "definitions_audit": sections.DEFINITIONS_AUDIT,
        "hidden_assumptions": sections.HIDDEN_ASSUMPTIONS,
        "conflation_risks": sections.CONFLATION_RISKS,
        "critique_items": sections.CRITIQUE_ITEMS,
        "redirected_questions": sections.REDIRECTED_QUESTIONS,
    }
    reg_ok = True
    reg_summary = {}
    for name, lst in regs.items():
        sub_ids = [x["id"] for x in lst]
        ok = len(sub_ids) == len(set(sub_ids)) and len(sub_ids) >= 6
        reg_ok = reg_ok and ok
        reg_summary[name] = {"count": len(lst), "unique_ids": len(sub_ids) == len(set(sub_ids))}
    add("C17_qualitative_registers_unique_populated", reg_ok, reg_summary)

    # 18. campaign classification covers all six Round-18 campaigns
    camps = sections.CAMPAIGN_CLASSIFICATION
    add(
        "C18_campaign_classification_covers_six",
        len(camps) == 6 and all(c["verdict"] and c["reason"] for c in camps),
        {"count": len(camps), "verdicts": [c["verdict"] for c in camps]},
    )

    # 19. primary sources verified
    src_ok = True
    src_summary = []
    for s in sections.PRIMARY_SOURCES:
        h = sha256_text(s["quote"])
        good = h == s["quote_sha256"] and len(s["quote_sha256"]) == 64 and bool(s["verified_labels"])
        src_ok = src_ok and good
        src_summary.append({"id": s["id"], "status": s["status"], "quote_sha256_ok": good})
    fetched_count = sum(1 for s in sections.PRIMARY_SOURCES if s["status"] == "fetched_verified")
    add(
        "C19_primary_sources_quote_hashes_and_provenance",
        src_ok and fetched_count >= 4,
        {"fetched_verified": fetched_count, "sources": src_summary},
    )

    # 20. claims.tsv schema and prefix
    claims_ok = False
    claims_summary: Dict[str, Any] = {}
    if CLAIMS_FILE.exists():
        with CLAIMS_FILE.open(encoding="utf-8") as fh:
            reader = csv.DictReader(fh, delimiter="\t")
            rows = list(reader)
            cols = reader.fieldnames or []
        expected_cols = [
            "id",
            "claim",
            "status",
            "evidence",
            "source",
            "assumptions",
            "strongest_objection",
            "owner",
            "round",
        ]
        statuses_allowed = {
            "proved",
            "independently reproduced",
            "numerically supported",
            "conjectural",
            "refuted",
        }
        cids = [r["id"] for r in rows]
        claims_ok = (
            cols == expected_cols
            and len(rows) >= 10
            and all(c.startswith(PREFIX) for c in cids)
            and len(cids) == len(set(cids))
            and all(r["owner"] == OWNER for r in rows)
            and all(r["round"] == str(ROUND) for r in rows)
            and all(r["status"] in statuses_allowed for r in rows)
        )
        claims_summary = {
            "rows": len(rows),
            "columns_ok": cols == expected_cols,
            "prefix_ok": all(c.startswith(PREFIX) for c in cids),
            "duplicates": len(cids) - len(set(cids)),
            "statuses": sorted({r["status"] for r in rows}),
        }
    add("C20_claims_tsv_schema_and_prefix", claims_ok, claims_summary)

    # 21. target artifacts exist and hash
    target_hashes = {}
    target_ok = True
    for rel in sections.TARGET_ARTIFACTS:
        p = ROOT / rel
        if not p.exists():
            target_ok = False
            target_hashes[rel] = None
            continue
        digest = sha256_file(p)
        target_hashes[rel] = digest
        if len(digest) != 64:
            target_ok = False
    add(
        "C21_audited_target_artifacts_exist_and_hashed",
        target_ok,
        {"count": len(target_hashes), "hashed": sum(1 for v in target_hashes.values() if v)},
    )

    # 22. no-refutation / honest-negative sanity statement
    honest_negative = (
        all("refuted" not in e["verdict"] for e in entries)
        and any("no_monotone" in q["status"] or "open" in q["status"] for q in sections.REDIRECTED_QUESTIONS)
        and len(sections.RESIDUAL_RISKS) >= 5
    )
    add(
        "C22_honest_negatives_and_open_ledger_present",
        honest_negative,
        {
            "verdict_refuted_count": sum(1 for e in entries if "refuted" in e["verdict"]),
            "residual_risks": len(sections.RESIDUAL_RISKS),
        },
    )

    return checks


def main() -> None:
    hygiene = build_hygiene()
    checks = build_checks(hygiene)
    failed = [c["id"] for c in checks if not c["ok"]]
    verdict_counts = core.verdict_counts(sections.VERDICT_ENTRIES)

    # Read-only hashes of audited committed artifacts.
    target_hashes = {}
    for rel in sections.TARGET_ARTIFACTS:
        p = ROOT / rel
        target_hashes[rel] = sha256_file(p) if p.exists() else None

    report = {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "audited_base": AUDITED_BASE,
        "audited_head": AUDITED_HEAD,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "startup_web_search": sections.STARTUP_WEB_SEARCH,
        "parameters": sections.PARAMETERS,
        "audit_scope": sections.AUDIT_SCOPE,
        "check_count": len(checks),
        "failed_checks": failed,
        "checks": checks,
        "exact_computations": {
            "hyperdeterminant_classical_separation": core.hyperdeterminant_report(),
            "B_profile_3qubit": core.b_profile_report_3qubit(),
            "ranks_D2_W": core.rank_D2_W_report(),
            "log_gap": core.log_gap_report(),
            "P_theta_rescaling": core.p_theta_rescaling_report(),
            "moment_polytope_vs_B": core.moment_polytope_vs_b_report(),
            "d_d_threshold": core.d_d_threshold_report(),
            "wave9_constant": core.wave9_constant_report(),
            "n2_tricolored_witness": core.n2_tricolored_witness_report(),
            "coherent_counterexample": core.coherent_counterexample_report(),
            "twisted_invariants": core.twisted_invariants_report(),
            "ca_static_causal": core.ca_static_causal_report(N=5, max_depth=4),
        },
        "hygiene": hygiene,
        "definitions_audit": sections.DEFINITIONS_AUDIT,
        "hidden_assumptions": sections.HIDDEN_ASSUMPTIONS,
        "conflation_risks": sections.CONFLATION_RISKS,
        "critique_items": sections.CRITIQUE_ITEMS,
        "campaign_classification": sections.CAMPAIGN_CLASSIFICATION,
        "redirected_questions": sections.REDIRECTED_QUESTIONS,
        "verdict_ledger": {
            "entries": sections.VERDICT_ENTRIES,
            "counts": verdict_counts,
            "total": len(sections.VERDICT_ENTRIES),
        },
        "primary_sources": sections.PRIMARY_SOURCES,
        "novelty_verdicts": sections.NOVELTY_VERDICTS,
        "residual_risks": sections.RESIDUAL_RISKS,
        "audited_target_sha256": target_hashes,
    }

    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    text = canonical_json(jsonable(report))
    RESULTS_FILE.write_text(text, encoding="utf-8")

    # Build manifest after results.json exists.
    owned_hashes = {}
    for rel in OWNED_SOURCES:
        p = ROOT / rel
        owned_hashes[rel] = sha256_file(p) if p.exists() else None

    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "audited_base": AUDITED_BASE,
        "audited_head": AUDITED_HEAD,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "claim_count": sum(1 for line in CLAIMS_FILE.read_text(encoding="utf-8").splitlines() if line.strip()) - 1
        if CLAIMS_FILE.exists()
        else 0,
        "check_count": len(checks),
        "failed_checks": failed,
        "verdict_counts": verdict_counts,
        "results_file": sections.RESULTS_FILE,
        "results_sha256": sha256_file(RESULTS_FILE),
        "results_bytes": RESULTS_FILE.stat().st_size,
        "owned_source_sha256": owned_hashes,
        "audited_target_sha256": target_hashes,
        "parameters": sections.PARAMETERS,
        "notes": (
            "Round-18 independent heterodox audit of the Round-17/Wave-9 program: "
            "gauge-mismatch critique (B is LU-invariant vs GL-invariant prices), "
            "classical GHZ/W hyperdeterminant/three-tangle explanation, P_theta = "
            "L log2 F_theta rescaling identity, PT-rank GL non-invariance witness, "
            "coherent/monomial counterexample, Rule-150 presentation-relative cost, "
            "campaign substantive-vs-vacuous classification, redirected questions and "
            "primary-source provenance."
        ),
    }
    MANIFEST_FILE.write_text(canonical_json(jsonable(manifest)), encoding="utf-8")

    print(
        "round18_heterodox: %d checks, %d failed, %d claims, %d verdict entries"
        % (len(checks), len(failed), manifest["claim_count"], len(sections.VERDICT_ENTRIES))
    )
    if failed:
        raise SystemExit("failed checks: %s" % ", ".join(failed))


if __name__ == "__main__":
    main()
