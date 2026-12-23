"""Deterministic runner for the Round-17 Wave-9 audit lane.

Usage from repo root:
    python3 -m experiments.round17_wave9_audit.run_all

Writes ``data/results.json`` (canonical JSON: sorted keys, 2-space indent,
trailing newline) and ``manifest.json`` with SHA-256 hashes of the results and
all owned lane sources, plus hashes of the audited target artifacts.  Target
lanes are opened only as committed JSON/TSV/manifest/notes/source text; they
are never imported, executed or edited.  No floating point, randomness, wall
clock or third-party library is used in this lane.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import re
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
AUDITED_HEAD = sections.AUDITED_HEAD
COMMAND = sections.COMMAND
TEST_COMMAND = sections.TEST_COMMAND

TARGET_LANES = sections.TARGET_LANES
TARGET_EXPECT = sections.TARGET_EXPECT
OWNED_SOURCES = sections.OWNED_SOURCES

RESULTS_FILE = LANE_DIR / "data" / "results.json"
MANIFEST_FILE = LANE_DIR / "manifest.json"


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
    """No-substitution AST scan for the audit's own modules."""
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    imports: List[str] = []
    full_imports: List[str] = []
    float_literals: List[str] = []
    forbidden_imports = {"numpy", "scipy", "random", "time", "datetime", "sympy"}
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
    bad_imports = sorted(set(imports) & forbidden_imports)
    sibling_imports = [
        m for m in full_imports
        if m.startswith("experiments.round17_") and "wave9_audit" not in m
    ]
    return {
        "path": str(path.relative_to(ROOT)),
        "imports": sorted(set(imports)),
        "forbidden_imports": bad_imports,
        "float_or_complex_literals": float_literals,
        "sibling_lane_import_hits": sibling_imports,
        "ok": not bad_imports and not float_literals and not sibling_imports,
    }


def _scan_target_module(path: Path) -> Dict[str, Any]:
    """Static read-only scan of a target module (never imported)."""
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    imports: List[str] = []
    float_literals: List[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module.split(".")[0])
        elif isinstance(node, ast.Constant):
            if isinstance(node.value, (float, complex)):
                float_literals.append(repr(node.value))
    return {
        "path": str(path.relative_to(ROOT)),
        "third_party_imports": sorted(set(imports) & {"numpy", "scipy", "random", "sympy"}),
        "float_or_complex_literals": float_literals[:10],
        "float_literal_count": len(float_literals),
    }


def build_target_artifacts() -> Dict[str, Any]:
    artifacts: Dict[str, Any] = {}
    hashes: Dict[str, str] = {}
    total_claims = 0
    for lane in TARGET_LANES:
        lane_dir = ROOT / "experiments" / lane
        claims_path = lane_dir / "claims.tsv"
        results_path = lane_dir / "data" / "results.json"
        manifest_path = lane_dir / "manifest.json"
        with claims_path.open(encoding="utf-8") as fh:
            reader = csv.DictReader(fh, delimiter="\t")
            rows = list(reader)
            columns = reader.fieldnames or []
        ids = [r["id"] for r in rows]
        expected = TARGET_EXPECT[lane]
        results = json.loads(results_path.read_text(encoding="utf-8"))
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        checks = results.get("checks", [])
        for p in (claims_path, results_path, manifest_path):
            hashes[str(p.relative_to(ROOT))] = sha256_file(p)
        artifacts[lane] = {
            "claim_count": len(rows),
            "claims_schema_columns": len(columns),
            "ids_first_last": [ids[0], ids[-1]] if ids else [],
            "prefix_ok": all(i.startswith(expected["prefix"]) for i in ids),
            "duplicate_ids": sorted({i for i in ids if ids.count(i) > 1}),
            "check_count_claims_tsv": expected["claims"],
            "check_count_manifest": manifest.get("claim_count"),
            "checks_in_results": len(checks) if isinstance(checks, list) else None,
            "expected_check_count": expected["checks"],
            "count_ok": len(rows) == expected["claims"],
            "manifest_count_ok": manifest.get("claim_count") == len(rows),
            "owner_ok": all(r.get("owner") for r in rows),
            "round_ok": all(str(r.get("round")) == "17" for r in rows),
            "results_sha256": sha256_file(results_path),
            "results_bytes": results_path.stat().st_size,
        }
        total_claims += len(rows)
    return {
        "audited_head": AUDITED_HEAD,
        "lanes": artifacts,
        "total_claim_count": total_claims,
        "target_artifact_hashes": hashes,
        "dispatch_brief_counts_note": (
            "dispatch brief quoted 14/13/13/20/15 (75) but committed files at "
            "cc7c8c0 have 13/12/13/19/15 (72); recorded as discrepancy D1"
        ),
    }


def build_sources() -> List[Dict[str, Any]]:
    out = []
    for src in sections.SOURCES:
        entry = dict(src)
        entry["quote_sha256"] = [
            sha256_text(q) for q in src.get("quotes", [])
        ]
        out.append(entry)
    return out


def build_checks(res: Dict[str, Any]) -> List[Dict[str, Any]]:
    checks: List[Dict[str, Any]] = []

    def add(name: str, ok: Any, detail: str = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # target artifacts
    ta = res["target_artifacts"]
    add("target_counts_schema", all(
        v["count_ok"] and v["manifest_count_ok"] and v["prefix_ok"]
        and not v["duplicate_ids"] and v["owner_ok"] and v["round_ok"]
        and v["checks_in_results"] == v["expected_check_count"]
        for v in ta["lanes"].values()
    ), "claim/check counts, prefixes, schema and owners match committed files")
    # support/normalization
    sp = res["support_and_normalization"]
    add("support_powers", all(
        all(r["matches_graph_form"] for r in rows)
        for rows in sp["powers"].values()
    ), "supports 1,16,256,4096 with +-1 coefficients")
    add("pauli_sign_counts", (
        sp["powers"]["pauli"][1]["plus"] == 12 and sp["powers"]["pauli"][1]["minus"] == 4
        and sp["powers"]["pauli"][2]["plus"] == 160 and sp["powers"]["pauli"][2]["minus"] == 96
    ), "n=1 12+/4-, n=2 160+/96-")
    add("cocycle_identities", all(
        v["triples"] == t and v["pauli_violations"] == 0
        and v["alternating_violations"] == 0
        and v["alternating_coboundary_violations"] == 0
        for (v, t) in zip(sp["cocycle_identity"].values(), [64, 4096])
    ), "64 and 4096 triples, 0 violations")
    # TCS equivalence and boxes
    tc = res["tcs_equivalence"]
    add("tcs_equivalence_m1_m2", (
        tc["m1"]["equal_size_triples_checked"] == 10
        and tc["m1"]["free_diagonal_boxes"] == 5
        and tc["m1"]["mismatches"] == 0
        and tc["m2"]["equal_size_triples_checked"] == 346
        and tc["m2"]["free_diagonal_boxes"] == 65
        and tc["m2"]["mismatches"] == 0
    ), "m=1 (10 triples/5 boxes) and m=2 (346/65), 0 mismatches")
    nb = res["n1_boxes"]
    add("n1_exhaustive_boxes", (
        nb["boxes_enumerated"] == 65536 and nb["distinct_matching_sets"] == 64
        and nb["matchings_by_size"] == {"1": 16, "2": 48}
        and nb["max_box_diagonal"] == 2
    ), "16^4 boxes, 64 matching sets, max 2")
    sn = res["search_normalizations"]
    add("search_normalizations_reconciled", (
        sn["m4_r6"]["tcsf_normalisation_solutions"] == 10752
        and sn["m4_r6"]["pauli_normalisation_solutions"] == 672
        and sn["m4_r6"]["reconciliation_exact"]
        and sn["m4_r7"]["tcsf_normalisation_solutions"] == 0
        and sn["m4_r7"]["pauli_normalisation_solutions"] == 0
        and sn["m2_r2"]["tcsf_normalisation_solutions"] == 8
        and sn["m2_r2"]["pauli_normalisation_solutions"] == 2
        and not any(v["cap_hit"] for v in sn.values())
    ), "10752=16*672, m=2 8=4*2, r=7 0, caps not hit")
    w = res["witness_reports"]
    add("witnesses", (
        w["tcsf_pauli_r6"]["expected_sets_match"]
        and w["tcsf_pauli_r6"]["triples_form_tcsf"]
        and w["tcsf_pauli_r6"]["pauli_coefficients"] == [1, 1, 1, -1, -1, 1]
        and w["balcon_r6"]["triples_form_tcsf"]
        and w["balcon_r6"]["pauli_coefficients"] == [1, 1, -1, 1, -1, -1]
        and w["n1_boxes"]["pauli_lane_box"]["valid_box"]
        and w["n1_boxes"]["tcsf_signed_box"]["valid_box"]
        and w["n1_boxes"]["tcsf_signed_box"]["pauli_coefficients"] == [1, -1]
    ), "r=6 and n=1 witness boxes/coefficients verified")
    # endpoint arithmetic
    add("endpoint_arithmetic", res["endpoint_arithmetic"]["all_ok"],
        "cube/sixth-power/rational brackets and theta minimisation exact")
    be = res["binomial_entropy"]
    add("binomial_entropy", (
        be["pairs_checked"] == 3321 and be["upper_squeeze_failures"] == 0
        and be["lower_squeeze_failures"] == 0 and be["cube_all_ok"]
    ), "3321 pairs m<=80, 0 squeeze failures; cube bounds n=1..30")
    # Pauli gauge
    fg = res["pauli_gauge_full"]
    add("full_support_gauge", (
        fg["1"]["support_points"] == 16 and fg["1"]["full_gauge_rank"] == 8
        and not fg["1"]["q_pauli_in_span"] and fg["1"]["q_alternating_in_span"]
        and fg["2"]["support_points"] == 256 and fg["2"]["full_gauge_rank"] == 42
        and not fg["2"]["q_pauli_in_span"] and fg["2"]["q_alternating_in_span"]
    ), "ranks 8/42; q_pauli not in span, q_alt in span")
    rg = res["rectangle_gauge"]
    add("rectangle_gauge_table", (
        rg["count"] == 9 and rg["pauli_non_gaugeable_count"] == 1
        and rg["pauli_non_gaugeable_entries"] == [
            {"d": 3, "d_prime": 3, "c_labels": [0, 3]}
        ] and rg["all_alternating_gaugeable"]
    ), "9 rectangles; only d=d'=3 non-gaugeable; q_alt all gaugeable")
    mg = res["matching_gauge"]
    add("matching_gauge", (
        mg["n1"]["gauge_rank"] == 2 and mg["n1"]["q_pauli_in_span"]
        and mg["n2"]["gauge_rank"] == 6 and mg["n2"]["q_pauli_in_span"]
    ), "gauge ranks 2 and 6 on witness matchings")
    rl = res["repeated_label"]
    add("repeated_label_obstruction", (
        rl["pauli_signs"] == [-1, 1] and not rl["d_leg_single_multiplier_can_remove_both"]
        and not rl["is_matching"] and rl["a_labels_distinct"]
    ), "shared c=3 obstruction is D-leg specific and not a matching")
    # partial transpose
    pt = res["partial_transpose"]
    add("partial_transpose", all(pt["checks"].values()),
        "rho01 rank 4; PT ranks 4 vs 16; exact integral charpolys")
    # coherent counterexample
    co = res["coherent_counterexample"]
    add("coherent_counterexample", (
        co["inverse_verified"] and co["T_full_support"]
        and co["T_monomial_box_max_n1"]["max_r"] == 1
        and co["unit2_monomial_box_max_n1"]["max_r"] == 2
        and co["T_back_equals_unit2"] and co["cut_profile_T"] == [2, 2, 2]
        and co["min_cut_rank_T"] == 2 and co["strict_coherent_gap"]
        and co["coherent_theorem_instance_max_GL_QM_ge_2"]
    ), "A^{x3}<2>_3: Q_M=1, Q=2, full support, exact inverse")
    # Fourier / cluster
    fo = res["fourier"]
    add("fourier", (
        fo["all_ok"] and fo["H4_squared_is_4I"]
        and fo["trivial_fourier_equals_16_permuted"]
        and fo["A_trivial_fourier_equals_16_Delta4"]
    ), "H^2=4I, supports 16/64, +8/-8 counts, A_trivial->16 Delta_4")
    cl = res["cluster_alternating"]
    add("cluster_square_alternating", cl["all_ok"],
        "H_1 H_3 P4=4T(G_1), T(G_1)^2=T_trivial, alternating coboundary")
    # spectral point refutations
    spx = res["spectral_point_refutations"]
    add("rectangular_factorisation", (
        spx["rectangular_factorisation"]["product_equals_M2"]
        and all(spx["rectangular_factorisation"]["factor_has_1d_leg"])
        and spx["rectangular_factorisation"]["factor_supports"] == [2, 2, 2]
    ), "<2,1,1> x <1,2,1> x <1,1,2> = M_2 entrywise")
    add("strassen7", spx["strassen7"]["equals_M2_entrywise"],
        "exact 7-term rank decomposition of M_2")
    mref = res["monomial_subrank_refutations"]
    add("monomial_subrank_refutations", all(mref["checks"].values()),
        "Q_M values, K_4^2 r=5 box, non-monotonicity/multiplicativity witnesses")
    aff = res["affine_support_symmetries"]
    add("affine_support_symmetries", all(aff["checks"].values()),
        "96 support-preserving permutations; 0 pauli, 96 alternating gaugeable")
    alg = res["twisted_algebras"]
    add("twisted_group_algebras", all(alg["checks"].values()),
        "q_alt=C^4, q_pauli=M_2(C)")
    coc = res["cocycle_classification"]
    add("cocycle_classification", all(coc["checks"].values()),
        "16 cocycles, rank 4, gauge rank 8, 8 classes, PT 8/8")
    c4 = res["cycle_graph_c4"]
    add("cycle_graph_c4", c4["matches_tcsf_scope_claim"],
        "C4 graph tensor profile [4,4,16,4,4,4,4]")
    # master table
    mt = res["master_table"]
    add("master_table_recomputation", (
        mt["mismatch_count"] == 0 and mt["rows_compared"] == 22
    ), "all 22 balcon master-table rows match independent recomputation")
    # class K and ledger
    ck = res["class_k_log_values"]
    add("class_k_log_values", all(ck["checks"].values()),
        "18/7, 10/3, 2 and 20/7, 4, 2 exact")
    el = res["endpoint_ledger"]
    add("endpoint_ledger_no_disjoint", el["all_ok"],
        "all declared pair rows intersect; cross threshold exact")
    # verdict ledger completeness
    vl = res["verdict_ledger"]
    add("verdict_ledger_complete", (
        vl["target_claim_total"] == 72
        and vl["covered_claim_count"] == 72
        and vl["missing_ids"] == []
        and vl["extra_ids"] == []
    ), "all 72 committed target claims have one verdict")
    add("static_scan", all(v["ok"] for v in res["no_substitution"]["owned_modules"].values()),
        "no float/complex literals, forbidden or sibling imports in lane modules")
    add("target_static_scan", all(
        not v["third_party_imports"]
        for v in res["target_static_scan"].values()
    ), "target modules do not import numpy/scipy/random/sympy")
    return checks


def main() -> Dict[str, Any]:
    target_artifacts = build_target_artifacts()

    # independent exact recomputations
    support = core.support_power_report()
    tcs_eq = {
        "m1": core.tcs_equivalence_bruteforce(1),
        "m2": core.tcs_equivalence_bruteforce(2),
    }
    n1_boxes = core.n1_exhaustive_boxes()
    search_norm = core.search_normalization_report()
    witness = core.witness_reports()
    endpoint = core.endpoint_arithmetic_report()
    binom = core.binomial_entropy_report(80)
    fg = core.full_support_gauge_report(2)
    rect = core.rectangle_gauge_report()
    repeated = core.repeated_label_counterexample_report()
    matching = core.matching_gauge_report()
    pt = core.partial_transpose_report()
    coherent = core.coherent_counterexample_report()
    fourier = core.fourier_report()
    cluster = core.cluster_alternating_report()
    rect_factor = core.rectangular_factorisation_report()
    strassen7 = core.strassen7_certificate()
    monomial_ref = core.monomial_subrank_refutations_report()
    affine = core.support_preserving_monomial_report()
    algebras = core.twisted_algebra_report()
    cocycle_cls = core.cocycle_classification_report()
    c4 = core.cycle_graph_c4_report()
    master_recomp = core.master_table_recomputation()
    class_k = core.class_k_log_values_report()
    ledger = core.endpoint_ledger_intersection_report()

    # compare master table against committed balcon JSON (read as data)
    tgt_balcon = json.loads(
        (ROOT / "experiments" / "round17_balcon" / "data" / "results.json").read_text(encoding="utf-8")
    )
    tgt_rows = {r["key"]: r for r in tgt_balcon.get("master_table", [])}
    fields = [
        "arity", "local_dims", "support_size", "norm_sq", "canonical_masks",
        "cut_ranks", "flat_all_cuts", "flat_masks", "nonflat_masks",
        "balanced", "balanced_gram_scalars", "concise", "connected",
    ]
    mismatches = []
    compared = 0
    for key, rec in master_recomp.items():
        if key not in tgt_rows:
            continue
        compared += 1
        for f in fields:
            if rec[f] != tgt_rows[key].get(f):
                mismatches.append({
                    "key": key, "field": f,
                    "audit": rec[f], "target": tgt_rows[key].get(f),
                })
    master = {
        "rows_compared": compared,
        "mismatch_count": len(mismatches),
        "mismatches": mismatches,
        "recomputed_profiles": {
            k: {
                "arity": v["arity"], "local_dims": v["local_dims"],
                "support_size": v["support_size"], "cut_ranks": v["cut_ranks"],
                "flat_all_cuts": v["flat_all_cuts"], "balanced": v["balanced"],
                "concise": v["concise"], "connected": v["connected"],
                "balanced_gram_scalars": v["balanced_gram_scalars"],
            } for k, v in master_recomp.items()
        },
        "note": (
            "T_G1 is a local audit reference (T(G_1)); the 22 committed "
            "master-table rows all match.  balanced_gram_scalars for "
            "non-balanced W_3/W_4 is norm_sq/d, recorded as D8."
        ),
    }

    # verdict ledger dynamically against committed claims.tsv
    target_claim_ids: List[str] = []
    claims_by_lane: Dict[str, List[str]] = {}
    for lane in TARGET_LANES:
        p = ROOT / "experiments" / lane / "claims.tsv"
        with p.open(encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        ids = [r["id"] for r in rows]
        claims_by_lane[lane] = ids
        target_claim_ids.extend(ids)
    verdict_rows = []
    for cid in target_claim_ids:
        if cid in sections.VERDICTS:
            verdict, reason = sections.VERDICTS[cid]
            verdict_rows.append({"id": cid, "verdict": verdict, "reason": reason})
        else:
            verdict_rows.append({"id": cid, "verdict": "open",
                                 "reason": "not adjudicated"})
    missing = [c for c in target_claim_ids if c not in sections.VERDICTS]
    extra = [c for c in sections.VERDICTS if c not in target_claim_ids]
    counts: Dict[str, int] = {}
    for row in verdict_rows:
        counts[row["verdict"]] = counts.get(row["verdict"], 0) + 1
    verdict_ledger = {
        "target_claim_total": len(target_claim_ids),
        "covered_claim_count": len(verdict_rows),
        "missing_ids": missing,
        "extra_ids": extra,
        "verdict_counts": counts,
        "claims_by_lane": claims_by_lane,
        "verdicts": verdict_rows,
    }

    # static scans
    owned_modules = {}
    for rel in (
        "experiments/round17_wave9_audit/core.py",
        "experiments/round17_wave9_audit/sections.py",
        "experiments/round17_wave9_audit/run_all.py",
        "experiments/round17_wave9_audit/__init__.py",
    ):
        owned_modules[rel] = _scan_module(ROOT / rel)
    target_scan = {}
    for lane in TARGET_LANES:
        for name in ("core.py", "sections.py", "run_all.py"):
            p = ROOT / "experiments" / lane / name
            if p.exists():
                target_scan[str(p.relative_to(ROOT))] = _scan_target_module(p)

    results: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "audited_head": AUDITED_HEAD,
        "audited_lanes": TARGET_LANES,
        "parameters": {
            "exact_arithmetic": "int, Fraction, GF(2) bit masks, Q(i) pairs",
            "no_floating_point_in_lane_math": True,
            "no_randomness": True,
            "no_clock": True,
            "no_sibling_imports": True,
            "dfs_node_cap": 2_000_000,
            "dfs_nodes_observed_tcsf_m4_r6": search_norm["m4_r6"]["tcsf_nodes"],
            "dfs_nodes_observed_pauli_m4_r6": search_norm["m4_r6"]["pauli_nodes"],
            "n1_boxes_enumerated": n1_boxes["boxes_enumerated"],
            "binomial_m_max": binom["m_max"],
            "note": "Bounded exact certificates certify finite facts only.",
        },
        "startup_web_search": sections.STARTUP_WEB_SEARCH,
        "sources": build_sources(),
        "target_artifacts": target_artifacts,
        "no_substitution": {"owned_modules": owned_modules},
        "target_static_scan": target_scan,
        "support_and_normalization": support,
        "tcs_equivalence": tcs_eq,
        "n1_boxes": n1_boxes,
        "search_normalizations": search_norm,
        "witness_reports": witness,
        "endpoint_arithmetic": endpoint,
        "binomial_entropy": binom,
        "pauli_gauge_full": fg,
        "rectangle_gauge": rect,
        "repeated_label": repeated,
        "matching_gauge": matching,
        "partial_transpose": pt,
        "coherent_counterexample": coherent,
        "fourier": fourier,
        "cluster_alternating": cluster,
        "spectral_point_refutations": {
            "rectangular_factorisation": rect_factor,
            "strassen7": strassen7,
            "monomial_subrank_refutations": monomial_ref,
        },
        "monomial_subrank_refutations": monomial_ref,
        "affine_support_symmetries": affine,
        "twisted_algebras": algebras,
        "cocycle_classification": cocycle_cls,
        "cycle_graph_c4": c4,
        "master_table": master,
        "class_k_log_values": class_k,
        "endpoint_ledger": ledger,
        "verdict_ledger": verdict_ledger,
        "verdict_counts": counts,
        "discrepancy_register": sections.DISCREPANCIES,
        "qualification_register": sections.QUALIFICATIONS,
        "open_risk_register": sections.OPEN_RISKS,
        "cross_lane_reconciliation": sections.CROSS_LANE_RECONCILIATION,
        "novelty_scope": sections.NOVELTY,
    }
    results["checks"] = build_checks(results)
    results["check_count"] = len(results["checks"])
    results["failed_checks"] = [c for c in results["checks"] if not c["ok"]]

    results_json = canonical_json(jsonable(results))
    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_FILE.write_text(results_json, encoding="utf-8")

    owned_hashes = {}
    for rel in OWNED_SOURCES:
        p = ROOT / rel
        if p.exists():
            owned_hashes[rel] = sha256_file(p)
        else:
            owned_hashes[rel] = "MISSING"
    results_bytes = RESULTS_FILE.stat().st_size
    results_sha = sha256_file(RESULTS_FILE)

    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "audited_head": AUDITED_HEAD,
        "audited_lanes": TARGET_LANES,
        "audited_target_sha256": target_artifacts["target_artifact_hashes"],
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "claim_count": None,  # filled after claims.tsv is written by this lane
        "check_count": results["check_count"],
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": results_bytes,
        "verdict_counts": counts,
        "owned_source_sha256": owned_hashes,
        "source_sha256": owned_hashes,
        "parameters": results["parameters"],
        "notes": (
            "Independent adversarial audit of Round-17 Wave-9 lanes at "
            "cc7c8c0: exact recomputation of supports/TCS searches/gauge "
            "ranks/PT charpolys/Fourier/coherent counterexample/cluster/"
            "monomial refutations/22-row master table, primary Kleinberg "
            "arXiv:1605.08416v1 verification with KSS/BCCGNU/Pebody/CVZ/"
            "CVZ_GRAPH/VC17 cross-checks, 72-claim verdict ledger, D1-D12 "
            "discrepancies, Q1-Q12 qualifications and R1-R8 open risks."
        ),
    }
    # note claim count is determined by own claims.tsv; write manifest first
    # then update after claims file exists (idempotent on rerun).
    own_claims = LANE_DIR / "claims.tsv"
    if own_claims.exists():
        with own_claims.open(encoding="utf-8") as fh:
            manifest["claim_count"] = len(list(csv.DictReader(fh, delimiter="\t")))
    MANIFEST_FILE.write_text(canonical_json(jsonable(manifest)), encoding="utf-8")
    return results


if __name__ == "__main__":
    res = main()
    print(
        json.dumps(
            {
                "lane": res["lane"],
                "check_count": res["check_count"],
                "failed_checks": len(res["failed_checks"]),
                "verdict_counts": res["verdict_counts"],
                "master_table_mismatches": res["master_table"]["mismatch_count"],
                "results_sha256": sha256_file(RESULTS_FILE),
                "results_bytes": RESULTS_FILE.stat().st_size,
            },
            indent=2,
        )
    )
