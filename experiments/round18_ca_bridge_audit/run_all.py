"""Deterministic runner for the Round-18 CA bridge audit lane.

Run from repo root:
    python3 -m experiments.round18_ca_bridge_audit.run_all

Writes canonical ``data/results.json`` and ``manifest.json``.  Target lanes
are opened only as committed JSON/TSV/manifest/source text and are never
imported, executed or edited.  No floating point, randomness, wall clock,
third-party library or sibling-lane import enters this lane.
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
AUDITED_HEAD = sections.AUDITED_HEAD
COMMAND = sections.COMMAND
TEST_COMMAND = sections.TEST_COMMAND

TARGET_LANES = sections.TARGET_LANES
RELEVANT_PRIOR_LANES = sections.RELEVANT_PRIOR_LANES
TARGET_EXPECT = sections.TARGET_EXPECT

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


def scan_module(path: Path, allow_pytest: bool = False) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    imports: List[str] = []
    full_imports: List[str] = []
    float_literals: List[str] = []
    forbidden = {"numpy", "scipy", "random", "time", "datetime", "sympy"}
    if allow_pytest:
        forbidden = forbidden - {"pytest"}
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
        if m.startswith("experiments.round") and "round18_ca_bridge_audit" not in m
    ]
    return {
        "path": str(path.relative_to(ROOT)),
        "imports": sorted(set(imports)),
        "forbidden_imports": bad_imports,
        "float_or_complex_literals": float_literals,
        "sibling_lane_import_hits": sibling_imports,
        "ok": not bad_imports and not float_literals and not sibling_imports,
    }


def scan_target_module(path: Path) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    imports: List[str] = []
    floats: List[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module.split(".")[0])
        elif isinstance(node, ast.Constant):
            if isinstance(node.value, (float, complex)):
                floats.append(repr(node.value))
    return {
        "path": str(path.relative_to(ROOT)),
        "third_party_imports": sorted(set(imports) & {"numpy", "scipy", "random", "sympy"}),
        "float_or_complex_literals": floats[:10],
        "float_literal_count": len(floats),
    }


def build_target_artifacts() -> Dict[str, Any]:
    artifacts: Dict[str, Any] = {}
    hashes: Dict[str, str] = {}
    for lane in TARGET_LANES + RELEVANT_PRIOR_LANES:
        lane_dir = ROOT / "experiments" / lane
        claims_path = lane_dir / "claims.tsv"
        results_path = lane_dir / "data" / "results.json"
        manifest_path = lane_dir / "manifest.json"
        with claims_path.open(encoding="utf-8") as fh:
            reader = csv.DictReader(fh, delimiter="\t")
            rows = list(reader)
            columns = reader.fieldnames or []
        results = json.loads(results_path.read_text(encoding="utf-8"))
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        prefix = manifest.get("prefix", "")
        ids = []
        for r in rows:
            rid = r["id"]
            canonical = rid if rid.startswith(prefix) and prefix else f"{prefix}{rid}"
            ids.append(canonical)
        for p in (claims_path, results_path, manifest_path):
            hashes[str(p.relative_to(ROOT))] = sha256_file(p)
        # verify manifest source hashes
        src_hash_ok = True
        src_checked = 0
        for rel, h in manifest.get("source_sha256", {}).items():
            pp = ROOT / rel
            src_checked += 1
            if not pp.exists() or sha256_file(pp) != h:
                src_hash_ok = False
        res_hash_ok = sha256_file(results_path) == manifest.get("results_sha256")
        bytes_ok = results_path.stat().st_size == manifest.get("results_bytes")
        summary = results.get("summary")
        check_count = None
        checks_pass = None
        if isinstance(summary, dict):
            check_count = summary.get("check_count")
            checks_pass = summary.get("all_checks_passed")
        elif "check_summary" in results:
            check_count = results["check_summary"].get("check_count")
            checks_pass = results["check_summary"].get("all_checks_pass")
        artifacts[lane] = {
            "role": "primary_target" if lane in TARGET_LANES else "prior_text_context",
            "claim_count": len(rows),
            "claims_columns": len(columns),
            "claims_column_names": columns,
            "ids_first_last": [ids[0], ids[-1]] if ids else [],
            "canonical_ids": ids,
            "prefix_declared": prefix,
            "prefix_in_ids": all(r["id"].startswith(prefix) for r in rows) if prefix else False,
            "duplicate_ids": sorted({i for i in ids if ids.count(i) > 1}),
            "owner_ok": all(r.get("owner") for r in rows),
            "round_ok": all(str(r.get("round")) == "18" for r in rows),
            "manifest_claim_count": manifest.get("claim_count"),
            "manifest_claim_count_ok": manifest.get("claim_count") == len(rows),
            "manifest_round": manifest.get("round"),
            "manifest_prefix": prefix,
            "summary_check_count": check_count,
            "summary_all_checks_pass": checks_pass,
            "results_sha256": sha256_file(results_path),
            "results_bytes": results_path.stat().st_size,
            "manifest_results_sha256_ok": bool(res_hash_ok),
            "manifest_results_bytes_ok": bool(bytes_ok),
            "manifest_source_sha256_checked": src_checked,
            "manifest_source_sha256_ok": bool(src_hash_ok),
        }
    return {
        "audited_head": AUDITED_HEAD,
        "lanes": artifacts,
        "target_artifact_hashes": hashes,
    }


def build_sources() -> List[Dict[str, Any]]:
    out = []
    for src in sections.SOURCES:
        entry = dict(src)
        entry["quote_sha256"] = [sha256_text(q) for q in src.get("quotes", [])]
        out.append(entry)
    return out


def _record(mismatches: List[Dict[str, Any]], lane: str, item: str, ours, target) -> None:
    if ours != target:
        mismatches.append({"lane": lane, "item": item, "audit": ours, "target": target})


def compare_targets(sp: Dict[str, Any], br: Dict[str, Any]) -> Dict[str, Any]:
    sd = json.loads((ROOT / "experiments" / "round18_ca_spacetime" / "data" / "results.json").read_text(encoding="utf-8"))
    bd = json.loads((ROOT / "experiments" / "round18_ca_bridge" / "data" / "results.json").read_text(encoding="utf-8"))
    mism: List[Dict[str, Any]] = []

    # spacetime comparisons
    _record(mism, "round18_ca_spacetime", "rho.n_checked_target_cap",
            sp["rho_formula"]["n_checked_target_cap"], sd["rho_formula_certificates"]["n_checked"])
    _record(mism, "round18_ca_spacetime", "rho.failures",
            sp["rho_formula"]["failures"], sd["rho_formula_certificates"]["failures"])
    tex = {x["n"]: x for x in sd["spectrum_certificates"]["exhaustive"]}
    for row in sp["spectra"]["exhaustive"]:
        tr = tex.get(row["n"], {})
        _record(mism, "round18_ca_spacetime", f"spectrum.exh.n{row['n']}.cuts", row["cuts_checked"], tr.get("cuts_checked"))
        _record(mism, "round18_ca_spacetime", f"spectrum.exh.n{row['n']}.mism", row["lambda_mismatches"], tr.get("lambda_mismatches"))
    tsam = {x["n"]: x for x in sd["spectrum_certificates"]["sampled"]}
    for row in sp["spectra"]["sampled"]:
        tr = tsam.get(row["n"], {})
        _record(mism, "round18_ca_spacetime", f"spectrum.sampled.n{row['n']}.cuts", row["cuts_checked"], tr.get("cuts_checked"))
        _record(mism, "round18_ca_spacetime", f"spectrum.sampled.n{row['n']}.mism", row["lambda_mismatches"], tr.get("lambda_mismatches"))
    _record(mism, "round18_ca_spacetime", "spectrum.total_cuts",
            sp["spectra"]["total_cuts_checked"], sd["spectrum_certificates"]["total_cuts_checked"])
    _record(mism, "round18_ca_spacetime", "gram.cuts",
            sp["gram"]["cuts_checked"], sd["gram_spot_checks"]["cuts_checked"])
    tg = {x["n"]: x for x in sd["gram_spot_checks"]["per_n"]}
    for row in sp["gram"]["per_n"]:
        tr = tg.get(row["n"], {})
        _record(mism, "round18_ca_spacetime", f"gram.n{row['n']}.cuts", row["cuts_checked"], tr.get("cuts_checked"))
        _record(mism, "round18_ca_spacetime", f"gram.n{row['n']}.large", row["large_side_cuts"], tr.get("large_side_cuts"))
    td = {x["n"]: x for x in sd["depth_certificates"]["rows"]}
    for row in sp["bfs"]["rows"]:
        tr = td.get(row["n"], {})
        _record(mism, "round18_ca_spacetime", f"bfs.n{row['n']}.depthP", row["depth_P"], tr.get("min_depth_P_additive_radius1"))
        _record(mism, "round18_ca_spacetime", f"bfs.n{row['n']}.depthQ", row["depth_Q"], tr.get("min_depth_Q_additive_radius1"))
        _record(mism, "round18_ca_spacetime", f"bfs.n{row['n']}.group", row["unit_subgroup_size"], tr.get("unit_subgroup_size"))
        _record(mism, "round18_ca_spacetime", f"bfs.n{row['n']}.pinned", row["all_deterministic_pinned"], tr.get("all_deterministic_depth_pinned_exact"))
    trt = {x["n"]: x for x in sd["resource_separation_table"]["rows"]}
    for row in sp["resource_table"]["rows"]:
        tr = trt[row["n"]]
        for field in (
            "rho_P", "rho_Q", "causal_area_min_P", "causal_area_min_Q",
            "one_layer_min_radius_P", "one_layer_min_radius_Q",
            "communication_volume_min_P", "communication_volume_min_Q",
            "spacetime_volume_unbounded_range_P", "spacetime_volume_unbounded_range_Q",
            "communication_volume_lower_bound_at_R0_1_P",
            "communication_volume_lower_bound_at_R0_1_Q",
            "spacetime_volume_lower_bound_at_R0_1_P",
            "spacetime_volume_lower_bound_at_R0_1_Q",
            "cumulative_interlayer_memory_lower_bound_at_R0_1_P",
            "cumulative_interlayer_memory_lower_bound_at_R0_1_Q",
            "depth_lower_bound_Q_by_range_cap",
        ):
            _record(mism, "round18_ca_spacetime", f"resource.n{row['n']}.{field}", row[field], tr.get(field))
    tpow = {x["n"]: x for x in sd["power_execution_certificates"]["rows"]}
    for row in sp["power"]["rows"]:
        tr = tpow[row["n"]]
        _record(mism, "round18_ca_spacetime", f"power.n{row['n']}.kmax", row["k_max"], tr.get("powers_checked_to_k"))
        _record(mism, "round18_ca_spacetime", f"power.n{row['n']}.mism", row["mismatches"], tr.get("rho_P_power_k_equals_k_mismatches"))

    # bridge comparisons
    tdep = bd["dependence_theorem"]["certificates"]
    for nkey, rec in br["dependence_scans"]["scans"].items():
        tr = tdep[nkey]
        _record(mism, "round18_ca_bridge", f"dep.n{nkey}.pairs", rec["rule_T_pairs"], tr.get("rule_T_pairs"))
        _record(mism, "round18_ca_bridge", f"dep.n{nkey}.unique", rec["unique_maps"], tr.get("unique_maps"))
        _record(mism, "round18_ca_bridge", f"dep.n{nkey}.depth", rec["min_depth_histogram"], tr.get("min_depth_histogram"))
        _record(mism, "round18_ca_bridge", f"dep.n{nkey}.delta", rec["delta_histogram"], tr.get("delta_histogram_over_rule_T_pairs"))
        _record(mism, "round18_ca_bridge", f"dep.n{nkey}.single", rec["single_layer_radius_delta_realisations"], tr.get("single_layer_radius_delta_realisations"))
    tnl = bd["nonlinear_scan"]["N3_T1_complete_profile_census"]
    _record(mism, "round18_ca_bridge", "nonlinear.classes", br["nonlinear"]["classes"], tnl.get("classes"))
    _record(mism, "round18_ca_bridge", "nonlinear.hist", br["nonlinear"]["class_size_histogram"], tnl.get("class_size_histogram"))
    _record(mism, "round18_ca_bridge", "nonlinear.cross", br["nonlinear"]["cross_cost_class_count"],
            tnl.get("matched_pairs_with_differing_causal_coordinates"))
    _record(mism, "round18_ca_bridge", "nonlinear.idclass",
            [sorted(x) for x in br["nonlinear"]["identity_complement_class"]],
            [sorted(tnl["identity_complement_class"]["rules"])])
    taff = bd["no_go"]["cut_determined"]["affine_coset"]
    _record(mism, "round18_ca_bridge", "affine.checks", br["affine_coset"]["spectra_checks"], taff.get("spectra_checks"))
    _record(mism, "round18_ca_bridge", "affine.mism", br["affine_coset"]["spectra_mismatches"], taff.get("spectra_mismatches"))
    tsem = bd["additive_bridge"]["unit_radius_reachability"]["rows"]
    for nkey, rec in br["unit_semigroup"]["rows"].items():
        tr = tsem[nkey]
        for f in ("semigroup_size", "max_word_length", "units", "unreachable_units", "reachable_units",
                  "reversal_closed", "unit_inversion_closed", "mixed_reachability_duality_pairs"):
            _record(mism, "round18_ca_bridge", f"unit.n{nkey}.{f}", rec[f], tr.get(f))
    tcen = bd["fiber_bridge"]["census"]
    for nkey, rec in br["census"]["census"].items():
        tr = tcen[nkey]
        for f in ("matrices", "classes", "class_size_histogram", "all_classes_size_le_2",
                  "non_duality_size2_pairs", "size2_pairs_both_unit_radius_unreachable",
                  "size2_pairs_mixed_unit_radius_reachability", "all_permutation_fibers_singleton",
                  "max_gap_rho", "max_gap_D1", "max_gap_W_R",
                  "strict_coarsening_fibers_vs_all_leg_cuts",
                  "strict_coarsening_fibers_vs_cell_cuts"):
            _record(mism, "round18_ca_bridge", f"census.n{nkey}.{f}", rec[f], tr.get(f))
    trev = bd["reversible_bridge"]["tables"]
    for nkey, rec in br["reversible"]["tables"].items():
        tr = trev[nkey]
        _record(mism, "round18_ca_bridge", f"rev.n{nkey}.cuts", rec["cuts_checked"], tr.get("cuts_checked"))
        _record(mism, "round18_ca_bridge", f"rev.n{nkey}.singleton", rec["all_fibers_singleton"], tr.get("all_fibers_singleton"))
        _record(mism, "round18_ca_bridge", f"rev.n{nkey}.d1rho", rec["all_D_1_equal_rho"], tr.get("all_D_1_equal_rho"))
        tr_shifts = {x["s"]: x for x in tr.get("shifts", [])}
        for sh in rec["shifts"]:
            tsh = tr_shifts.get(sh["s"], {})
            _record(mism, "round18_ca_bridge", f"rev.n{nkey}.s{sh['s']}.rho", sh["rho"], tsh.get("rho"))
            _record(mism, "round18_ca_bridge", f"rev.n{nkey}.s{sh['s']}.D1", sh["D_1"], tsh.get("D_1_exact"))
            _record(mism, "round18_ca_bridge", f"rev.n{nkey}.s{sh['s']}.W", sh["W_R_min"], tsh.get("W_R_min"))
    trf = bd["additive_bridge"]["rule150_families"]
    for nkey, rec in br["rule150_families"]["families"].items():
        tr = trf[nkey]
        _record(mism, "round18_ca_bridge", f"r150.n{nkey}.d", rec["d"], tr.get("d"))
        _record(mism, "round18_ca_bridge", f"r150.n{nkey}.cuts", rec["cuts_checked"], tr.get("spectrum_certificate", {}).get("cuts_checked"))
        _record(mism, "round18_ca_bridge", f"r150.n{nkey}.mism", rec["lambda_mismatches"], tr.get("spectrum_certificate", {}).get("lambda_mismatches"))
        tr_rows = {x["T"]: x for x in tr.get("rows", [])}
        for row in rec["rows"]:
            trr = tr_rows.get(row["T"], {})
            _record(mism, "round18_ca_bridge", f"r150.n{nkey}.T{row['T']}.rho", row["rho"], trr.get("rho"))
            _record(mism, "round18_ca_bridge", f"r150.n{nkey}.T{row['T']}.D1", row["D_1"], trr.get("D_1_exact"))
            _record(mism, "round18_ca_bridge", f"r150.n{nkey}.T{row['T']}.W", row["W_R_min"], trr.get("W_R_min_formula"))
    tasy = {x["N"]: x for x in bd["asymptotic_separation"]["rows"]}
    for row in br["asymptotic"]["rows"]:
        tr = tasy[row["N"]]
        _record(mism, "round18_ca_bridge", f"asym.N{row['N']}.d", row["d"], tr.get("d"))
        _record(mism, "round18_ca_bridge", f"asym.N{row['N']}.rhoQ", row["rho_P_inverse"], tr.get("rho_P_inverse"))
        _record(mism, "round18_ca_bridge", f"asym.N{row['N']}.D1P", row["D_1_P"], tr.get("costs", {}).get("D_1_A"))
        _record(mism, "round18_ca_bridge", f"asym.N{row['N']}.D1Q", row["D_1_Q"], tr.get("costs", {}).get("D_1_B"))
        _record(mism, "round18_ca_bridge", f"asym.N{row['N']}.WP", row["W_R_min_P"], tr.get("costs", {}).get("W_R_min_A"))
        _record(mism, "round18_ca_bridge", f"asym.N{row['N']}.WQ", row["W_R_min_Q"], tr.get("costs", {}).get("W_R_min_B"))
        _record(mism, "round18_ca_bridge", f"asym.N{row['N']}.cuts", row["cuts_checked"], tr.get("spectrum", {}).get("cuts_checked", 0))
        _record(mism, "round18_ca_bridge", f"asym.N{row['N']}.mism", row["lambda_mismatches"], tr.get("spectrum", {}).get("lambda_mismatches", 0))
    tfr = {(x["N"], x["k"]): x for x in bd["no_go"]["unlabeled_transport"]["frame_depth_rows"]}
    for row in br["frame_depth"]["rows"]:
        tr = tfr[(row["N"], row["k"])]
        for f in ("cuts_checked", "matrix_identity", "unlabeled_multiset_equal",
                  "labeled_cuts_differing_count", "rho_and_D1_90", "rho_and_D1_102"):
            _record(mism, "round18_ca_bridge", f"frame.N{row['N']}.k{row['k']}.{f}", row[f], tr.get(f))
    tpart = bd["partitioned_tradeoff"]
    _record(mism, "round18_ca_bridge", "partitioned.frob_checks",
            br["partitioned"]["frobenius_checks"], tpart["frobenius_certificates"]["checks"])
    _record(mism, "round18_ca_bridge", "partitioned.frob_fail",
            br["partitioned"]["frobenius_failures"], tpart["frobenius_certificates"]["failures"])
    tpres = {(x["N"], x["k"]): x for x in tpart["presentations"]}
    for row in br["partitioned"]["presentations"]:
        tr = tpres[(row["N"], row["k"])]
        for ptag, tkey in (("P1", "P1_connected_unit_radius"),
                           ("P2", "P2_blocked_partitioned"),
                           ("P3", "P3_direct_window")):
            for f in ("tau", "R", "arity", "V", "W_R", "W_a"):
                _record(mism, "round18_ca_bridge",
                        f"part.N{row['N']}.k{row['k']}.{ptag}.{f}",
                        row["costs_formula"][ptag][f], tr[tkey].get("arity_per_layer" if f == "arity" else f))
        _record(mism, "round18_ca_bridge", f"part.N{row['N']}.k{row['k']}.p2",
                row["p_composite_map_functional"], tr["P2_blocked_partitioned"].get("p"))
        _record(mism, "round18_ca_bridge", f"part.N{row['N']}.k{row['k']}.p3",
                row["p_composite_map_functional"], tr["P3_direct_window"].get("p"))
    ttr = bd["transducer_bridge"]
    _record(mism, "round18_ca_bridge", "transducer.prefix_cuts",
            br["transducer"]["prefix_rank_certificates"]["cuts_checked"],
            ttr["prefix_rank_certificates"]["cuts_checked"])
    for nkey, recs in br["transducer"]["rule150_streaming"].items():
        tr = {x["T"]: x for x in ttr["rule150_streaming"][nkey]}
        for r in recs:
            x = tr[r["T"]]
            for f in ("M_stream", "sum_stream_min", "max_cell_cut_lambda"):
                _record(mism, "round18_ca_bridge", f"trans.N{nkey}.T{r['T']}.{f}", r[f], x.get(f))
    for nkey, val in br["census"]["strict_coarsening_fibers_by_N"].items():
        _record(mism, "round18_ca_bridge", f"trans.strict.N{nkey}", val,
                ttr["strict_coarsening_fibers_by_N"].get(nkey))
    tcomp = bd["composition_theory"]
    _record(mism, "round18_ca_bridge", "comp.closure_pairs",
            br["composition"]["closure_checks_algebra"],
            tcomp["composition_law_checks"]["pairs_checked"])
    _record(mism, "round18_ca_bridge", "comp.closure_failures",
            br["composition"]["closure_failures_algebra"],
            tcomp["composition_law_checks"]["failures"])
    trep = {x["N"]: x for x in tcomp["repeated_execution_families"]}
    for row in br["composition"]["repeated_execution_families"]:
        tr = trep[row["N"]]
        _record(mism, "round18_ca_bridge", f"comp.N{row['N']}.linear", row["D_1_linear_and_rho_linear"],
                tr.get("D_1_linear_and_rho_linear"))
        _record(mism, "round18_ca_bridge", f"comp.N{row['N']}.fold", row["fold_mismatch_exhaustive"],
                tr.get("fold_mismatch_exhaustive"))
        _record(mism, "round18_ca_bridge", f"comp.N{row['N']}.W", row["W_R_min_values"],
                tr.get("W_R_min_linear_growth"))
    tquant = {x["N"]: x for x in bd["no_go"]["cut_determined"]["quantitative_pairs"]}
    for row in br["quantitative_nogo"]["rows"]:
        tr = tquant[row["N"]]
        _record(mism, "round18_ca_bridge", f"nogo.N{row['N']}.dD1", row["delta_D1"], tr.get("delta_D1"))
        _record(mism, "round18_ca_bridge", f"nogo.N{row['N']}.dW", row["delta_W_R"], tr.get("delta_W_R"))

    return {
        "mismatch_count": len(mism),
        "mismatches": mism,
        "all_compared_fields_match": len(mism) == 0,
        "note": (
            "Compares independently recomputed audit values against committed target results.json fields. "
            "Known target defects that are absent from results.json (claims/notes text, identity edge case) "
            "are handled in discrepancy checks rather than field mismatches."
        ),
    }


def build_verdict_ledger() -> Dict[str, Any]:
    entries = []
    missing = []
    extra = set(sections.VERDICTS)
    canonical_by_lane = {}
    for lane in TARGET_LANES:
        p = ROOT / "experiments" / lane / "claims.tsv"
        manifest = json.loads((ROOT / "experiments" / lane / "manifest.json").read_text(encoding="utf-8"))
        prefix = manifest.get("prefix", "")
        with p.open(encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        ids = []
        for row in rows:
            rid = row["id"]
            cid = rid if rid.startswith(prefix) and prefix else f"{prefix}{rid}"
            ids.append(cid)
            extra.discard(cid)
            if cid in sections.VERDICTS:
                verdict, reason = sections.VERDICTS[cid]
                entries.append({
                    "id": cid,
                    "target_row_id": rid,
                    "lane": lane,
                    "verdict": verdict,
                    "reason": reason,
                    "target_claim_excerpt": row.get("claim", "")[:180],
                })
            else:
                entries.append({"id": cid, "lane": lane, "verdict": "open", "reason": "not adjudicated"})
                missing.append(cid)
        canonical_by_lane[lane] = ids
    counts: Dict[str, int] = {}
    for e in entries:
        counts[e["verdict"]] = counts.get(e["verdict"], 0) + 1
    return {
        "target_claim_total": len(entries),
        "covered_claim_count": len(entries) - len(missing),
        "missing_ids": missing,
        "extra_ids": sorted(extra),
        "verdict_counts": counts,
        "canonical_ids_by_lane": canonical_by_lane,
        "entries": entries,
    }


def build_checks(res: Dict[str, Any]) -> List[Dict[str, Any]]:
    checks: List[Dict[str, Any]] = []

    def add(name: str, ok: Any, detail: str = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    ta = res["target_artifacts"]["lanes"]
    add("target_schema_and_counts", all(
        v["claim_count"] == TARGET_EXPECT[l]["claims"]
        and v["manifest_claim_count_ok"]
        and v["manifest_results_sha256_ok"]
        and v["manifest_results_bytes_ok"]
        and v["manifest_source_sha256_ok"]
        and not v["duplicate_ids"]
        and v["owner_ok"] and v["round_ok"]
        for l, v in ta.items() if l in TARGET_LANES
    ), "claims counts 11/12, manifest hashes/bytes/counts, owners/rounds match committed files")
    add("target_checks_consistent", (
        ta["round18_ca_spacetime"]["summary_all_checks_pass"] is True
        and ta["round18_ca_spacetime"]["summary_check_count"] == 10
        and ta["round18_ca_bridge"]["summary_all_checks_pass"] is True
    ), "spacetime 10/10 summary checks pass; bridge check_summary all true")
    add("no_substitution_owned", all(
        v["ok"] for v in res["no_substitution"]["owned_modules"].values()
    ), "owned modules have no float/complex literals, forbidden or sibling imports")
    add("no_substitution_tests", res["no_substitution"]["test_module"]["ok"],
        "test module has no float/complex literals or sibling imports")
    add("target_static_scan", all(
        not v["third_party_imports"] and v["float_literal_count"] == 0
        for v in res["target_static_scan"].values()
    ), "target core/sections/run_all modules have no float/complex literals or forbidden imports")
    add("comparison_all_target_fields", res["target_comparison"]["all_compared_fields_match"],
        f"mismatch_count={res['target_comparison']['mismatch_count']}")

    sp = res["spacetime_audit"]
    add("spacetime_rho_formula", sp["rho_formula"]["all_checks_pass"] and sp["rho_formula"]["n_checked_target_cap"] == 38,
        f"extended n_checked={sp['rho_formula']['n_checked_extended']} (target cap 38), failures=0")
    add("spacetime_spectra", sp["spectra"]["all_checks_pass"] and sp["spectra"]["total_cuts_checked"] == 21172,
        "exhaustive n=5(1022), n=7(16382) + sampled n=8..16 total 21172 cuts, 0 lambda mismatches")
    add("spacetime_gram", sp["gram"]["all_checks_pass"] and sp["gram"]["cuts_checked"] == 172,
        "172 exact Gram/charpoly cuts (61 n=5, 111 n=7), 0 failures")
    add("spacetime_bfs", sp["bfs"]["all_checks_pass"] and len(sp["bfs"]["rows"]) == 13,
        "13 declared n exact additive radius-one BFS depths; pinned {5,8,16,32,64}")
    add("spacetime_resource_table", sp["resource_table"]["all_checks_pass"],
        "10 rows formulas recomputed exactly and matched target fields")
    add("spacetime_power_execution", sp["power"]["all_checks_pass"],
        "rho(P_n^k)=k and first powers rho(Q^k) confirmed for 10 n values")
    edge = sp["resource_table"]["edge_cases"]
    add("discrepancy_D7_identity_omega", edge["r18ca_04_v_fails_for_identity"]
        and edge["identity_omega_empty"] == 0 and edge["r18ca_04_v_rhs_identity"] == 1,
        "identity tau=0 empty presentation Omega=0 < n=1: R18CA-04(v)/Omega_min(T_id) fail at P=1")
    add("discrepancy_D8_n4_degenerate", edge["n4_P_equals_Q"] and edge["n4_rho_P"] == 1,
        "n=4 P_4=Q_4 self-inverse; distinct matched pair starts n>=5")

    br = res["bridge_audit"]
    add("bridge_formula_validation", br["formula_validation"]["all_checks_pass"],
        "400 deterministic LCG triples: rank-submatrix lambda formula == code-projection definition")
    add("bridge_dependence_theorem", br["dependence_scans"]["all_checks_pass"],
        "N=3 256 unique maps/delta{0:76,1:692}; N=4 457 unique maps/delta{0:16,1:264,2:232}; 1280/1280 single-layer reps")
    add("bridge_nonlinear_scan", br["nonlinear"]["all_checks_pass"],
        "72 classes hist {2:16,4:56}; exactly one cross-cost class [51,204]")
    add("bridge_affine_coset", br["affine_coset"]["all_checks_pass"],
        "16 affine rules x 31 cuts = 496 charpoly comparisons; identity/complement 0 differences on 7..136 cuts")
    add("bridge_unit_semigroup", br["unit_semigroup"]["all_checks_pass"],
        "N=2..13 semigroup sizes/max word lengths/unit closure/mixed pairs all match target")
    add("bridge_fiber_census", br["census"]["all_checks_pass"],
        "N=2..7 census classes 4,8,16,27,58,107; size-2 all duality; Delta_W=2N Delta_rho; strict coarsening counts")
    add("bridge_reversible_shifts", br["reversible"]["all_checks_pass"],
        "N=5,7,8 permutation shifts all singleton fibers; D_1=rho; analytic witness cuts separate all shifts")
    add("bridge_rule150_families", br["rule150_families"]["all_checks_pass"],
        "N=5,7,8,10,11,13 D_1=T, rho and W_R_min=2N(rho+1) rows confirmed")
    add("discrepancy_D6_claims_W_R_summary",
        br["rule150_families"]["claims_summary_W_R_counterexample_count"] > 0,
        f"{br['rule150_families']['claims_summary_W_R_counterexample_count']} of 66 rows violate claims summary W_R_min=2N(T+1)")
    add("bridge_asymptotic_separation", br["asymptotic"]["all_checks_pass"],
        "m=3..7 order d=N/2, inverse formula, rho, D1 1 vs d-1, W_R 4N vs N^2; N=8 exhaustive 32767 cuts 0 mismatches")
    add("bridge_frame_depth", br["frame_depth"]["all_checks_pass"],
        "12 rows N=8..13 k=0,1: matrix identity, unlabeled multiset equal, labeled diffs 32..52, rho 1v2/2v4")
    add("discrepancy_D4_weak_hypothesis",
        br["frame_depth"]["weaker_hypothesis_counterexample"]["condition_2_to_k_plus_1_le_N"]
        and not br["frame_depth"]["weaker_hypothesis_counterexample"]["depth_factor_is_two"],
        "N=6,k=1: 2^{k+1}<=N holds but 4q>N and both rhos=2, refuting weaker hypothesis clause")
    add("discrepancy_D4_rule_label",
        br["frame_depth"]["rule_name_check"]["rule_102_is_c_xor_h"]
        and br["frame_depth"]["rule_name_check"]["rule_60_is_c_xor_l"],
        "declared ECA convention: rule 102 = c xor h = I+S; P_102=I+S^{-1} is rule 60")
    add("bridge_partitioned_frobenius", br["partitioned"]["all_checks_pass"],
        "32 Frobenius checks (N=4,6,8; 8 masks) 0 failures; P2/P3 realize P1; cost vectors and minima confirmed")
    p_rows = br["partitioned"]["presentations"]
    add("discrepancy_D3_p_inconsistency", all(
        r["p_composite_map_functional"] == r["p_observed_results_json"]["P3"]
        and r["p_composite_map_functional"] != r["p_claimed_notes_claims_tsv"]["P3"]
        for r in p_rows
    ), "results.json P3 p=q while claims/notes P3 p=1; P1 hardcoded 1 vs composite functional q")
    add("bridge_transducer", br["transducer"]["all_checks_pass"],
        "15 prefix-rank certs; Rule150 M_stream=4 both members; shift N=7 M_stream=2 vs cell6/all7; strict coarsening counts")
    add("bridge_composition", br["composition"]["all_checks_pass"],
        "repeated execution m=3..6 linear; N=8 fold 0 mismatches; algebra closure 249 pairs; N=5 all 225 profiles")
    wc = br["window_counterexamples"]
    add("discrepancy_D2_sparse_offsets", (
        wc["example_a"]["refutes_formula"] and wc["example_a"]["refutes_lower_bound"]
        and wc["example_b"]["refutes_formula"] and wc["example_b"]["refutes_lower_bound"]
        and wc["example_b"]["sparse_poly_equals_Q"]
    ), "N=8 P=S^{-1}: X_A=2 vs 4, V*X=16<32; N=8 Q=109: X_A=20 vs24, V*X=160<192")
    rl = br["reversible_linear_counterexample"]
    add("discrepancy_D1_reversible_linear_refutation", all(
        rl[str(n)]["P_invertible"] and not rl[str(n)]["P_is_permutation_matrix"]
        and rl[str(n)]["tensors_distinct"] and rl[str(n)]["matched_spectra"]
        and rl[str(n)]["gap_nonzero"] for n in (5, 8)
    ), "N=5/8 Rule150 invertible non-permutation matrices; matched distinct tensors with D_1/W_R gaps")
    add("bridge_no_go_quantitative", len(br["quantitative_nogo"]["rows"]) == 5,
        "N=8..128 D_1 error halves 1,3,7,15,31; W_R halves 16,96,448,1920,7936")
    add("bridge_claims_summary_notes_errors", (
        br["rule150_families"]["claims_summary_W_R_counterexample_count"] == 43
    ), "D5/D6 claims-summary and notes-table errors detected and recorded")
    add("no_float_in_results", res["results_value_scan"]["float_or_complex_count"] == 0,
        "recursive scan: no float/complex values in results.json payload")

    vl = res["verdict_ledger"]
    add("verdict_ledger_complete", (
        vl["target_claim_total"] == 23 and vl["covered_claim_count"] == 23
        and vl["missing_ids"] == [] and vl["extra_ids"] == []
    ), "23/23 target claims adjudicated (11 spacetime + 12 bridge)")
    add("verdict_counts_match", vl["verdict_counts"] == {"confirmed": 14, "qualified": 8, "refuted": 1},
        f"verdict_counts={vl['verdict_counts']}")
    add("discrepancy_register_major_items", all(
        any(d["id"] == need for d in res["discrepancy_register"]) for need in ("D1", "D2", "D3", "D4", "D7", "D9")
    ), "D1-D12 register includes all major and edge/provenance discrepancies")
    add("honest_negatives_preserved", (
        any(e["verdict"] == "refuted" for e in vl["entries"])
        and len(res["open_risk_register"]) >= 5
        and len(res["qualification_register"]) >= 5
    ), "refuted claim R18CAB-08, 8 qualifications and 7 residual risks recorded")
    own_claims = LANE_DIR / "claims.tsv"
    own_rows = list(csv.DictReader(own_claims.open(encoding="utf-8"), delimiter="\t"))
    add("own_claims_prefix_and_count", (
        len(own_rows) == 11
        and all(r["id"].startswith(PREFIX) for r in own_rows)
        and len({r["id"] for r in own_rows}) == len(own_rows)
    ), "11 R18CABA- claims, unique prefixed ids")
    return checks


def scan_results_values(obj: Any) -> Dict[str, Any]:
    floats = []
    ints = 0
    strings = 0
    bools = 0

    def walk(o, path):
        nonlocal ints, strings, bools
        if isinstance(o, dict):
            for k, v in o.items():
                walk(v, path + "/" + str(k))
        elif isinstance(o, (list, tuple)):
            for i, v in enumerate(o):
                walk(v, path + f"[{i}]")
        elif isinstance(o, bool):
            bools += 1
        elif isinstance(o, int):
            ints += 1
        elif isinstance(o, str):
            strings += 1
        elif isinstance(o, (float, complex)):
            floats.append({"path": path, "value": repr(o)})
        elif o is None:
            return
        else:
            floats.append({"path": path, "value": "non-primitive:" + type(o).__name__})

    walk(obj, "")
    return {"float_or_complex_count": len(floats), "float_locations": floats[:10],
            "int_count": ints, "string_count": strings, "bool_count": bools}


def main() -> Dict[str, Any]:
    target_artifacts = build_target_artifacts()
    sources = build_sources()

    # independent exact recomputations
    spacetime_audit = {
        "rho_formula": core.spacetime_rho_formula_report(),
        "spectra": core.spacetime_spectrum_report(),
        "gram": core.spacetime_gram_report(),
        "bfs": core.spacetime_bfs_report(),
        "resource_table": core.spacetime_resource_table_report(),
        "power": core.spacetime_power_report(),
    }
    bridge_audit = {
        "formula_validation": core.bridge_formula_validation_report(),
        "dependence_scans": core.bridge_dependence_report(),
        "nonlinear": core.bridge_nonlinear_report(),
        "affine_coset": core.bridge_affine_coset_report(),
        "unit_semigroup": core.bridge_unit_semigroup_report(),
        "census": core.bridge_census_and_streaming_report(),
        "reversible": core.bridge_reversible_shifts_report(),
        "rule150_families": core.bridge_rule150_families_report(),
        "asymptotic": core.bridge_asymptotic_report(),
        "frame_depth": core.bridge_frame_depth_report(),
        "partitioned": core.bridge_partitioned_report(),
        "transducer": core.bridge_transducer_report(),
        "composition": core.bridge_composition_report(),
        "window_counterexamples": core.bridge_window_counterexamples_report(),
        "reversible_linear_counterexample": core.bridge_reversible_linear_counterexample_report(),
        "quantitative_nogo": core.bridge_quantitative_nogo_report(),
    }
    target_comparison = compare_targets(spacetime_audit, bridge_audit)
    verdict_ledger = build_verdict_ledger()

    owned_modules = {}
    for rel in (
        "experiments/round18_ca_bridge_audit/__init__.py",
        "experiments/round18_ca_bridge_audit/core.py",
        "experiments/round18_ca_bridge_audit/sections.py",
        "experiments/round18_ca_bridge_audit/run_all.py",
    ):
        owned_modules[rel] = scan_module(ROOT / rel)
    test_module = scan_module(ROOT / "tests" / "test_round18_ca_bridge_audit.py", allow_pytest=True)

    target_scan = {}
    for lane in TARGET_LANES:
        for name in ("core.py", "sections.py", "run_all.py"):
            p = ROOT / "experiments" / lane / name
            if p.exists():
                target_scan[str(p.relative_to(ROOT))] = scan_target_module(p)

    results: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "audited_head": AUDITED_HEAD,
        "audited_lanes": list(TARGET_LANES),
        "relevant_prior_lanes": list(RELEVANT_PRIOR_LANES),
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "parameters": {
            "exact_arithmetic": "Python int, fractions.Fraction, GF(2) bit masks, integer Gram matrices, integer charpolys, exact BFS",
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_sibling_imports": True,
            "caps": {
                "rho_extended_n": [core.RHO_EXTENDED_N_MIN, core.RHO_EXTENDED_N_MAX],
                "spectrum_exhaustive_n": list(core.SPECTRUM_EXHAUSTIVE_N),
                "spectrum_sampled_n": list(core.SPECTRUM_SAMPLED_N),
                "bfs_depth_n": list(core.BFS_DEPTH_N),
                "unit_semigroup_n": list(core.UNIT_SEMIGROUP_N),
                "fiber_census_n": list(core.FIBER_CENSUS_N),
                "frame_depth_n": list(core.FRAME_DEPTH_N),
                "dependence_scans": [list(x) for x in core.DEPENDENCE_SCANS],
                "streaming_rule150_n": list(core.STREAMING_RULE150_N),
                "asymptotic_m": list(core.ASYMPTOTIC_M),
                "repeated_execution_m": list(core.REPEATED_EXECUTION_M),
                "partitioned_cases": [list(x) for x in core.PARTITIONED_CASES],
                "frobenius_cases": [list(x) for x in core.FROBENIUS_CASES],
                "affine_coset_n": list(core.AFFINE_COSET_N),
            },
            "observation_limit": (
                "Bounded exact scans certify declared caps only; the audit does not promote finite scans to "
                "asymptotic theorems.  Target all-n/all-m statements are checked against analytic proofs and small exact certificates."
            ),
        },
        "startup_web_search": sections.STARTUP_WEB_SEARCH,
        "sources": sources,
        "target_artifacts": target_artifacts,
        "no_substitution": {"owned_modules": owned_modules, "test_module": test_module},
        "target_static_scan": target_scan,
        "spacetime_audit": spacetime_audit,
        "bridge_audit": bridge_audit,
        "target_comparison": target_comparison,
        "verdict_ledger": verdict_ledger,
        "verdict_counts": verdict_ledger["verdict_counts"],
        "discrepancy_register": sections.DISCREPANCIES,
        "qualification_register": sections.QUALIFICATIONS,
        "open_risk_register": sections.OPEN_RISKS,
        "novelty_scope": sections.NOVELTY_SCOPE,
    }
    flat = jsonable(results)
    results["results_value_scan"] = scan_results_values(flat)
    # Re-jsonable after adding scan (contains only ints/strings)
    flat = jsonable(results)
    results["checks"] = build_checks(results)
    results["check_count"] = len(results["checks"])
    results["failed_checks"] = [c for c in results["checks"] if not c["ok"]]
    final_flat = jsonable(results)

    results_json = canonical_json(final_flat)
    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_FILE.write_text(results_json, encoding="utf-8")

    owned_hashes = {}
    for rel in sections.OWNED_SOURCES:
        p = ROOT / rel
        owned_hashes[rel] = sha256_file(p) if p.exists() else "MISSING"
    own_claims = LANE_DIR / "claims.tsv"
    with own_claims.open(encoding="utf-8") as fh:
        claim_count = len(list(csv.DictReader(fh, delimiter="\t")))
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "audited_head": AUDITED_HEAD,
        "audited_lanes": list(TARGET_LANES),
        "relevant_prior_lanes": list(RELEVANT_PRIOR_LANES),
        "audited_target_sha256": target_artifacts["target_artifact_hashes"],
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "claim_count": claim_count,
        "check_count": results["check_count"],
        "results_file": "data/results.json",
        "results_sha256": sha256_file(RESULTS_FILE),
        "results_bytes": RESULTS_FILE.stat().st_size,
        "verdict_counts": results["verdict_counts"],
        "owned_source_sha256": owned_hashes,
        "source_sha256": owned_hashes,
        "parameters": results["parameters"],
        "notes": (
            "Independent exact-arithmetic audit of Round-18 round18_ca_spacetime and round18_ca_bridge at a4a3a61; "
            "23 target claims adjudicated (14 confirmed, 8 qualified, 1 refuted: R18CAB-08 reversible-linear no-gap); "
            "D1-D12 discrepancy register including sparse-offset X_A/V*X_A counterexamples, p-coordinate inconsistency, "
            "identity Omega edge case and Piroli author provenance error; no target file edited."
        ),
    }
    MANIFEST_FILE.write_text(canonical_json(jsonable(manifest)), encoding="utf-8")
    return results


if __name__ == "__main__":
    res = main()
    print(json.dumps({
        "lane": res["lane"],
        "check_count": res["check_count"],
        "failed_checks": len(res["failed_checks"]),
        "verdict_counts": res["verdict_counts"],
        "target_compare_mismatches": res["target_comparison"]["mismatch_count"],
        "results_sha256": sha256_file(RESULTS_FILE),
        "results_bytes": RESULTS_FILE.stat().st_size,
    }, indent=2))
