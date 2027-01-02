"""W6-G independent verifier (separate implementation from evaluator).

Usage: python3 -I independent_verify.py RUN_DIR

Checks hashes/commitments/phase ordering, secret-salt commitment and reveal,
public schema and leak scans, observer source/import audit, sandbox isolation
assertions, generator determinism (using the revealed salt), blinding
reconstruction audit, independent permutation/order invariance, and
independently recomputes all headline numeric fields and prereg/addendum S1
checks (including the two-sided AUC overlap check) for comparison with
evaluation.json.
"""

from __future__ import annotations

import ast
import hashlib
import json
import math
import os
import random
import shutil
import statistics
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLASSES = ("1D", "2D", "none")
FORBIDDEN_KEYS = {
    "family", "block", "rule", "seed", "config_id", "dimension", "class",
    "truth", "ground_truth", "block_name", "split", "replicate", "nx", "ny",
    "coordinate", "timestamp", "rank", "layer", "orbit", "L", "T",
}
FORBIDDEN_TOKENS = ["geom_1d", "geom_2d", "ctrl_random", "cfg0", "W6G_", "truth",
                    "private", "generator", "evaluator", "th2", "th3", "th4", "par5", "exact2", "even24"]
MIN_ENV = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "PYTHONDONTWRITEBYTECODE": "1"}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def parse_ts(t: str) -> datetime:
    if t.endswith("Z"):
        t = t[:-1] + "+00:00"
    return datetime.fromisoformat(t)


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / den
    return [max(0.0, centre - half), min(1.0, centre + half)]


def summarize(values):
    if not values:
        return {"n": 0}
    return {
        "n": len(values),
        "mean": sum(values) / len(values),
        "median": statistics.median(values),
        "min": min(values),
        "max": max(values),
    }


def auc_score(pos_values, neg_values):
    if not pos_values or not neg_values:
        return None
    wins = 0.0
    for a in pos_values:
        for b in neg_values:
            if a > b:
                wins += 1.0
            elif a == b:
                wins += 0.5
    return wins / (len(pos_values) * len(neg_values))


def basic_metrics(records):
    n = len(records)
    if n == 0:
        return {"n": 0}
    correct = sum(1 for r in records if r["true"] == r["pred"])
    confusion = {t: {p: 0 for p in CLASSES} for t in CLASSES}
    for r in records:
        confusion[r["true"]][r["pred"]] += 1
    recall = {}
    precision = {}
    for c in CLASSES:
        total = sum(confusion[c].values())
        recall[c] = confusion[c][c] / total if total else None
        pred_total = sum(confusion[t][c] for t in CLASSES)
        precision[c] = confusion[c][c] / pred_total if pred_total else None
    recalls = [recall[c] for c in CLASSES if recall[c] is not None]
    bal = sum(recalls) / len(recalls) if recalls else 0.0
    return {
        "n": n,
        "accuracy": correct / n,
        "accuracy_wilson_95": wilson(correct, n),
        "balanced_accuracy": bal,
        "per_class_recall": recall,
        "per_class_precision": precision,
        "confusion_matrix": confusion,
    }


def recompute_metrics(predictions_doc, truth_doc):
    tmap = truth_doc["examples"]
    pmap = {r["public_id"]: r for r in predictions_doc["predictions"]}
    records = []
    for pid, tr in tmap.items():
        pr = pmap[pid]
        records.append({
            "true": tr["class"], "pred": pr["predicted_dimension"],
            "block": tr["block"], "family": tr["family"],
            "config_id": tr["config_id"], "L": tr["L"], "rule": tr["rule"],
            "features": pr["features"],
        })
    n = len(records)
    overall = basic_metrics(records)
    by_block = {b: basic_metrics([r for r in records if r["block"] == b])
                for b in ("constant", "dynamic")}
    by_family = {f: basic_metrics([r for r in records if r["family"] == f])
                 for f in ("geom_1d", "geom_2d", "ctrl_random")}
    geom = [r for r in records if r["true"] in ("1D", "2D")]
    geom_correct = sum(r["pred"] == r["true"] for r in geom)
    controls = [r for r in records if r["true"] == "none"]
    ctrl_none = sum(r["pred"] == "none" for r in controls)
    ctrl_geom = len(controls) - ctrl_none
    ctrl_1d = sum(r["pred"] == "1D" for r in controls)
    m2_by = {c: [r["features"]["m2"] for r in records if r["true"] == c] for c in CLASSES}
    m3_by = {c: [r["features"]["m3"] for r in records if r["true"] == c] for c in CLASSES}
    slope_by = {c: [r["features"]["cone_exponent"] for r in records if r["true"] == c] for c in CLASSES}
    r2_by = {c: [r["features"]["cone_r2"] for r in records if r["true"] == c] for c in CLASSES}
    median_slope = {c: statistics.median(slope_by[c]) for c in CLASSES}
    med_diff = abs(median_slope["2D"] - median_slope["none"])
    auc_2d_none = auc_score(slope_by["2D"], slope_by["none"])
    auc_1d_2d = auc_score(slope_by["1D"], slope_by["2D"])
    naive_geom_correct = sum(
        1 for r in geom
        if ("1D" if r["features"]["cone_exponent"] <= 1.65 else "2D") == r["true"])
    naive_ctrl_2d = sum(1 for r in controls if r["features"]["cone_exponent"] > 1.65)
    naive_ctrl_1d = sum(1 for r in controls if r["features"]["cone_exponent"] <= 1.65)
    controls_m2_mean = sum(m2_by["none"]) / len(controls)
    controls_m2_gt = sum(1 for v in m2_by["none"] if v > 13.5)
    controls_frac_gt = controls_m2_gt / len(controls)

    # metadata baseline
    def vec(r):
        f = r["features"]
        return [f["n_events"], f["n_sources"], f["n_edges"], f["max_level"],
                f["in_degree_hist"].get("5", 0), f["out_degree_hist"].get("5", 0),
                f["n_components"]]
    train = [r for r in records if r["block"] == "constant"]
    centroids = {}
    for c in CLASSES:
        rows = [vec(r) for r in train if r["true"] == c]
        centroids[c] = [sum(col) / len(rows) for col in zip(*rows)]
    baseline_records = []
    for r in records:
        v = vec(r)
        dist = {c: sum((a - b) ** 2 for a, b in zip(v, cen)) for c, cen in centroids.items()}
        md = min(dist.values())
        tied = [c for c, d in dist.items() if abs(d - md) <= 1e-9]
        pred = tied[0] if len(tied) == 1 else "none"
        baseline_records.append({"true": r["true"], "pred": pred})
    meta = basic_metrics(baseline_records)

    groups = {}
    for r in records:
        key = (r["block"], r["config_id"])
        f = r["features"]
        v = (f["n_events"], f["n_sources"], f["n_edges"], f["max_level"],
             f["in_degree_hist"].get("5", 0), f["out_degree_hist"].get("5", 0),
             f["n_components"])
        groups.setdefault(key, set()).add(v)
    matched_groups = sum(1 for v in groups.values() if len(v) == 1)
    matched_fraction = matched_groups / len(groups) if groups else 0.0

    two_sided_auc = auc_2d_none is not None and 0.25 <= auc_2d_none <= 0.75
    block_diff = abs(by_block["constant"]["balanced_accuracy"]
                     - by_block["dynamic"]["balanced_accuracy"])
    checks = {
        "P1_primary": {
            "balanced_accuracy_ge_0.95": overall["balanced_accuracy"] >= 0.95,
            "geometry_1d_vs_2d_exact": geom_correct == len(geom),
            "control_recall_ge_0.90": (ctrl_none / len(controls)) >= 0.90,
            "false_geometry_rate_le_0.10": (ctrl_geom / len(controls)) <= 0.10,
        },
        "S1_surprising": {
            "m2_1d_exactly_9": all(abs(v - 9.0) <= 1e-9 for v in m2_by["1D"]),
            "m2_2d_in_11_12_13": all(any(abs(v - x) <= 1e-9 for x in (11.0, 12.0, 13.0))
                                     for v in m2_by["2D"]),
            "controls_mean_m2_in_16_24": 16.0 <= controls_m2_mean <= 24.0,
            "controls_frac_m2_gt_13.5_ge_0.95": controls_frac_gt >= 0.95,
            "naive_control_as_2d_rate_ge_0.90": (naive_ctrl_2d / len(controls)) >= 0.90,
            "median_slope_diff_2d_none_le_0.15": med_diff <= 0.15,
            "auc_2d_vs_none_le_0.75": auc_2d_none is not None and auc_2d_none <= 0.75,
            "auc_2d_vs_none_two_sided_overlap_0.25_0.75": two_sided_auc,
            "median_1d_slope_in_1.55_1.65": 1.55 <= median_slope["1D"] <= 1.65,
            "median_2d_slope_in_1.70_1.95": 1.70 <= median_slope["2D"] <= 1.95,
        },
        "P2_blocks": {
            "constant_ba_ge_0.93": by_block["constant"]["balanced_accuracy"] >= 0.93,
            "dynamic_ba_ge_0.93": by_block["dynamic"]["balanced_accuracy"] >= 0.93,
            "block_ba_diff_le_0.05": block_diff <= 0.05,
        },
        "P3_baselines": {
            "metadata_ba_le_0.40": meta["balanced_accuracy"] <= 0.40,
            "observer_minus_metadata_ge_0.50": (overall["balanced_accuracy"] - meta["balanced_accuracy"]) >= 0.50,
        },
        "P4_controls": {
            "control_recall_ge_0.90": (ctrl_none / len(controls)) >= 0.90,
            "controls_none_count_ge_43": ctrl_none >= 43,
            "false_1d_count_le_1": ctrl_1d <= 1,
        },
    }
    median_failed = med_diff > 0.15
    auc_two_failed = not two_sided_auc
    repair = {
        "format": "w6g_repair_addendum_checks_v1",
        "prereg_addendum": "PREREGISTRATION_REPAIR_ADDENDUM.md",
        "S1_iii_overlap": {
            "median_slope_diff_2d_vs_control": med_diff,
            "median_slope_diff_le_0.15": not median_failed,
            "auc_2d_vs_control": auc_2d_none,
            "auc_two_sided_overlap_0.25_0.75": two_sided_auc,
            "frozen_one_sided_auc_le_0.75": auc_2d_none is not None and auc_2d_none <= 0.75,
            "frozen_one_sided_auc_note": "pre-registration design error: one-sided <=0.75 passes extreme anti-overlap and is not evidence for overlap",
            "status": "failed" if (median_failed or auc_two_failed) else "passed",
            "failed_on": (
                (["median_slope_diff_2d_vs_control_gt_0.15"] if median_failed else [])
                + (["auc_two_sided_outside_0.25_0.75"] if auc_two_failed else [])
            ),
        },
    }
    return {
        "n_examples": n,
        "overall": overall,
        "by_block": by_block,
        "by_family": by_family,
        "geometry_1d_vs_2d": {
            "n": len(geom),
            "correct": geom_correct,
            "accuracy": geom_correct / len(geom) if geom else None,
        },
        "negative_control": {
            "n": len(controls),
            "predicted_none": ctrl_none,
            "predicted_geometry": ctrl_geom,
            "predicted_1d": ctrl_1d,
            "recall_none": ctrl_none / len(controls) if controls else None,
            "false_geometry_rate": ctrl_geom / len(controls) if controls else None,
            "recall_wilson_95": wilson(ctrl_none, len(controls)),
        },
        "surprising_diagnostics": {
            "m2_by_class": {c: summarize(m2_by[c]) for c in CLASSES},
            "m3_by_class": {c: summarize(m3_by[c]) for c in CLASSES},
            "cone_exponent_by_class": {c: summarize(slope_by[c]) for c in CLASSES},
            "cone_r2_by_class": {c: summarize(r2_by[c]) for c in CLASSES},
            "slope_auc_2d_vs_control": auc_2d_none,
            "slope_auc_1d_vs_2d": auc_1d_2d,
            "median_slope_diff_2d_vs_control": med_diff,
            "controls_m2_mean": controls_m2_mean,
            "controls_m2_gt_13.5_count": controls_m2_gt,
            "controls_m2_gt_13.5_fraction": controls_frac_gt,
            "naive_power_law_classifier": {
                "rule": "cone_exponent <= 1.65 -> 1D else 2D (no none option)",
                "geometry_1d_vs_2d_accuracy": naive_geom_correct / len(geom) if geom else None,
                "control_assigned_2d": naive_ctrl_2d,
                "control_assigned_2d_rate": naive_ctrl_2d / len(controls) if controls else None,
                "control_assigned_1d": naive_ctrl_1d,
            },
        },
        "metadata_local_statistics_baseline": meta,
        "matched_feature_matching": {
            "groups": len(groups),
            "groups_with_identical_matched_features_across_families": matched_groups,
            "fraction_identical": matched_fraction,
        },
        "local_feature_matching": {
            "groups": len(groups),
            "groups_with_identical_local_features_across_families": matched_groups,
            "fraction_identical": matched_fraction,
        },
        "prereg_checks": checks,
        "prereg_all_checked_pass": all(all(v.values()) for v in checks.values()),
        "repair_addendum": repair,
        "block_accuracy": {b: by_block[b]["accuracy"] for b in ("constant", "dynamic")},
        "block_balanced_accuracy": {b: by_block[b]["balanced_accuracy"] for b in ("constant", "dynamic")},
    }


def _compare_expected(actual, expected, path, mismatches):
    """Compare recomputed expected against evaluation actual for overlapping fields."""
    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            mismatches.append(f"{path}: type {type(actual).__name__} != dict")
            return
        # Only compare keys present in expected; evaluation has extra descriptive strings.
        if path.endswith("repair_addendum"):
            expected = {k: v for k, v in expected.items() if k != "format"}
        for k, v in expected.items():
            if k not in actual:
                mismatches.append(f"{path}.{k}: missing in evaluation")
                continue
            _compare_expected(actual[k], v, f"{path}.{k}" if path else k, mismatches)
    elif isinstance(expected, list):
        if not isinstance(actual, list) or len(actual) != len(expected):
            mismatches.append(f"{path}: list mismatch")
            return
        for i, (a, e) in enumerate(zip(actual, expected)):
            _compare_expected(a, e, f"{path}[{i}]", mismatches)
    elif isinstance(expected, bool):
        if actual is not expected:
            mismatches.append(f"{path}: {actual!r} != {expected!r}")
    elif isinstance(expected, (int, float)):
        if not isinstance(actual, (int, float)) or isinstance(actual, bool):
            mismatches.append(f"{path}: {actual!r} != {expected!r}")
        elif abs(float(actual) - float(expected)) > 1e-12:
            mismatches.append(f"{path}: {actual!r} != {expected!r}")
    else:
        if actual != expected:
            mismatches.append(f"{path}: {actual!r} != {expected!r}")


def check_public_bundle(bundle):
    problems = []
    if bundle.get("format") != "w6g_public_bundle_v1":
        problems.append("wrong bundle format")
    for i, ex in enumerate(bundle.get("examples", [])):
        if set(ex.keys()) != {"public_id", "fabric"}:
            problems.append(f"example {i} keys {sorted(ex.keys())}")
        fab = ex["fabric"]
        if set(fab.keys()) != {"format", "events"} or fab.get("format") != "w6g_causal_fabric_v1":
            problems.append(f"example {i} fabric keys/format")
        events = fab["events"]
        ids = [e["id"] for e in events]
        if sorted(ids) != list(range(len(events))):
            problems.append(f"example {i} ids not permutation")
        for e in events:
            if set(e.keys()) != {"id", "label", "preds"}:
                problems.append(f"example {i} event keys")
            if e["label"] not in (0, 1):
                problems.append(f"example {i} label not binary")
            if len(set(e["preds"])) != len(e["preds"]):
                problems.append(f"example {i} duplicate preds")
            if any((not isinstance(p, int)) or p < 0 or p >= len(events) or p == e["id"] for p in e["preds"]):
                problems.append(f"example {i} invalid pred")
    text = json.dumps(bundle, sort_keys=True, separators=(",", ":"))
    leaks = [tok for tok in FORBIDDEN_TOKENS if tok in text]

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in FORBIDDEN_KEYS:
                    leaks.append("key:" + k)
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(bundle)
    if leaks:
        problems.append("leaks:" + ",".join(sorted(set(leaks))[:10]))
    return problems


def independent_permutation_order_audit(public, predictions, official_predictions):
    rng = random.Random(0xC0FFEE)
    examples = []
    for ex in public["examples"]:
        fabric = ex["fabric"]
        events = fabric["events"]
        n = len(events)
        perm = list(range(n))
        rng.shuffle(perm)
        new_events = []
        for e in events:
            ps = [perm[p] for p in e["preds"]]
            rng.shuffle(ps)
            new_events.append({"id": perm[e["id"]], "label": e["label"], "preds": ps})
        rng.shuffle(new_events)
        examples.append({
            "public_id": ex["public_id"],
            "fabric": {"format": fabric["format"], "events": new_events},
        })
    rng.shuffle(examples)  # bundle order
    with tempfile.TemporaryDirectory() as td:
        sb = Path(td) / "sandbox"
        sb.mkdir()
        shutil.copyfile(HERE / "observer.py", sb / "observer.py")
        (sb / "public_fabrics.json").write_text(
            json.dumps({"format": public["format"], "examples": examples},
                       sort_keys=True, separators=(",", ":")) + "\n")
        proc = subprocess.run(
            [sys.executable, "-I", "observer.py", "public_fabrics.json", "predictions.json"],
            cwd=str(sb), env=dict(MIN_ENV), stdin=subprocess.DEVNULL,
            capture_output=True, text=True, timeout=120,
        )
        if proc.returncode != 0:
            return {"ok": False, "error": proc.stderr[-1000:]}
        audit_pred = json.loads((sb / "predictions.json").read_text())

    def keyed(doc):
        return {r["public_id"]: (r["predicted_dimension"], r["features"])
                for r in doc["predictions"]}
    base = keyed(predictions)
    aud = keyed(audit_pred)
    official = keyed(official_predictions)
    identical = sum(1 for k in base if k in aud and aud[k] == base[k])
    same_as_official = sum(1 for k in base if k in official and official[k] == base[k])
    return {
        "ok": identical == len(base) and same_as_official == len(base),
        "n": len(base),
        "permuted_identical_count": identical,
        "official_identical_count": same_as_official,
        "includes_bundle_order_shuffle": True,
        "includes_event_id_permutation_and_event_preds_shuffle": True,
    }


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) != 1:
        raise SystemExit("usage: independent_verify.py RUN_DIR")
    run_dir = Path(argv[0]).resolve()
    log = json.loads((run_dir / "protocol_log.json").read_text())
    eval_doc = json.loads((run_dir / "evaluation" / "evaluation.json").read_text())
    predictions = json.loads((run_dir / "predictions.json").read_text())
    truth = json.loads((run_dir / "private" / "truth_private.json").read_text())
    public = json.loads((run_dir / "public" / "public_fabrics.json").read_text())
    truth_commit = json.loads((run_dir / "commitment" / "truth_commitment.json").read_text())
    pre_commit = json.loads((run_dir / "commitment" / "prereveal_commitment.json").read_text())
    salt_reveal = json.loads((run_dir / "commitment" / "salt_reveal.json").read_text())
    blinding_audit = json.loads((run_dir / "blinding_audit.json").read_text())
    observer_self_report = json.loads((run_dir / "observer_self_report.json").read_text())

    failures = []
    checks = {}

    prereg_sha = sha256_file(HERE / "PREREGISTRATION.md")
    checks["prereg_hash_matches_log"] = log["preregistration"]["sha256"] == prereg_sha
    checks["prereg_hash_matches_eval"] = eval_doc["preregistration_sha256"] == prereg_sha
    if not (checks["prereg_hash_matches_log"] and checks["prereg_hash_matches_eval"]):
        failures.append("prereg hash mismatch")

    # Secret salt commitment / reveal.
    salt_hex = salt_reveal["salt_hex"]
    salt_bytes = bytes.fromhex(salt_hex)
    salt_sha = hashlib.sha256(salt_bytes).hexdigest()
    checks["salt_len_16_bytes"] = len(salt_bytes) == 16
    checks["salt_commitment_matches_truth_commitment"] = (
        truth_commit.get("salt_commitment_sha256") == salt_sha)
    checks["salt_commitment_matches_log"] = (
        log.get("blinding_design", {}).get("salt_commitment_sha256") == salt_sha)
    checks["salt_reveal_self_consistent"] = (
        salt_reveal.get("salt_sha256") == salt_sha and salt_reveal.get("salt_commitment_matches") is True)
    checks["salt_reveal_after_all_observers"] = (
        parse_ts(salt_reveal["created_utc"]) >= parse_ts(salt_reveal["all_observers_end_utc"]))
    checks["salt_absent_from_truth_commitment_text"] = (
        salt_hex not in (run_dir / "commitment" / "truth_commitment.json").read_text())
    checks["salt_absent_from_public_bundle"] = salt_hex not in json.dumps(public)
    procs = {p["label"]: p for p in log["processes"]}
    observer_procs_for_leak = [p for p in log["processes"]
                               if p["label"] in ("observer", "audit_observer_invariance",
                                                 "audit_observer_label_shuffle")]
    salt_in_observer_ctx = any(
        salt_hex in json.dumps({k: p.get(k) for k in ("command", "cwd", "env_keys", "stdout", "stderr")})
        for p in observer_procs_for_leak)
    checks["salt_absent_from_observer_argv_env_cwd"] = not salt_in_observer_ctx
    for k in ("salt_len_16_bytes", "salt_commitment_matches_truth_commitment",
              "salt_commitment_matches_log", "salt_reveal_self_consistent",
              "salt_reveal_after_all_observers", "salt_absent_from_truth_commitment_text",
              "salt_absent_from_public_bundle", "salt_absent_from_observer_argv_env_cwd"):
        if not checks[k]:
            failures.append(k)

    # File hashes.
    hashes = {
        "predictions": sha256_file(run_dir / "predictions.json"),
        "truth": sha256_file(run_dir / "private" / "truth_private.json"),
        "public": sha256_file(run_dir / "public" / "public_fabrics.json"),
        "observer": sha256_file(HERE / "observer.py"),
        "truth_commitment": sha256_file(run_dir / "commitment" / "truth_commitment.json"),
        "salt_reveal": sha256_file(run_dir / "commitment" / "salt_reveal.json"),
    }
    checks["precommit_predictions_hash"] = pre_commit["predictions_sha256"] == hashes["predictions"]
    checks["precommit_truth_hash"] = pre_commit["truth_sha256"] == hashes["truth"]
    checks["precommit_public_hash"] = pre_commit["public_sha256"] == hashes["public"]
    checks["precommit_observer_hash"] = pre_commit["observer_script_sha256"] == hashes["observer"]
    checks["precommit_truth_commitment_hash"] = pre_commit["truth_commitment_sha256"] == hashes["truth_commitment"]
    checks["precommit_salt_commitment_hash"] = pre_commit["salt_commitment_sha256"] == salt_sha
    checks["precommit_salt_reveal_hash"] = pre_commit["salt_reveal_sha256"] == hashes["salt_reveal"]
    checks["truth_commit_truth_hash"] = truth_commit["truth_sha256"] == hashes["truth"]
    checks["truth_commit_public_hash"] = truth_commit["public_sha256"] == hashes["public"]
    checks["truth_commit_generator_hash"] = truth_commit["generator_script_sha256"] == sha256_file(HERE / "generator.py")
    checks["eval_verified_commitment"] = eval_doc["commitment_verification"]["verified"] is True
    checks["eval_file_hash_matches_log"] = log["evaluation_summary"]["sha256"] == sha256_file(run_dir / "evaluation" / "evaluation.json")
    for k, v in checks.items():
        if k.startswith(("precommit", "truth_commit", "eval_")) and not v:
            failures.append(k)

    # Timestamp ordering from protocol log.
    try:
        t_tc = parse_ts(truth_commit["created_utc"])
        t_obs_start = parse_ts(procs["observer"]["start_utc"])
        t_obs_end = parse_ts(procs["observer"]["end_utc"])
        t_audit_end = max(parse_ts(procs[lbl]["end_utc"])
                          for lbl in ("audit_observer_invariance", "audit_observer_label_shuffle"))
        t_rev = parse_ts(salt_reveal["created_utc"])
        t_pc = parse_ts(pre_commit["created_utc"])
        t_eval_start = parse_ts(procs["evaluator"]["start_utc"])
        ordering_ok = (t_tc <= t_obs_start and t_obs_end <= t_audit_end <= t_rev <= t_pc
                       and t_pc < t_eval_start)
    except Exception as exc:
        ordering_ok = False
        failures.append("timestamp parse error " + repr(exc))
    checks["phase_ordering_ok"] = ordering_ok
    if not ordering_ok:
        failures.append("phase ordering failure")

    # Public schema and leak scan.
    pub_problems = check_public_bundle(public)
    checks["public_schema_and_leaks_ok"] = not pub_problems
    if pub_problems:
        failures.append("public problems: " + ";".join(pub_problems[:5]))

    # Observer source audit.
    src = (HERE / "observer.py").read_text()
    tree = ast.parse(src)
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split(".")[0])
    obs_forbidden = [t for t in ["import generator", "from generator", "truth", "private",
                                 "evaluator", "run_experiment", "geom_1d", "geom_2d", "ctrl_random"]
                     if t in src]
    checks["observer_imports_ok"] = imports.issubset({"json", "math", "os", "sys"})
    checks["observer_no_forbidden_strings"] = not obs_forbidden
    checks["observer_has_audit_hook"] = "addaudithook" in src
    if not (checks["observer_imports_ok"] and checks["observer_no_forbidden_strings"] and checks["observer_has_audit_hook"]):
        failures.append("observer source audit failed")

    # Isolation assertions from log (MEDIUM-2).
    iso = log["isolation_assertions"]["observer"]
    checks["sandbox_only_code_and_public"] = iso["sandbox_files_before"] == ["observer.py", "public_fabrics.json"]
    checks["orchestrator_probe_blocked"] = iso["orchestrator_restricted_probe_blocked"] is True
    checks["observer_process_probe_blocked"] = iso["observer_process_restricted_probe_blocked"] is True
    checks["observer_self_report_probe_blocked"] = (
        observer_self_report["restricted_path_probe"]["probe_blocked"] is True)
    checks["observer_command_relative_only"] = iso["observer_command_relative_paths_only"] is True
    checks["sandbox_source_audit_ok"] = (iso["observer_source_audit"]["imports_ok"] and
                                         iso["observer_source_audit"]["forbidden_strings_ok"])
    checks["sandbox_root_outside_run_eval"] = iso["sandbox_root_outside_run_eval"] is True
    checks["private_dir_outside_sandbox_any"] = iso.get("private_dir_inside_sandbox_any") is False
    checks["private_mode_0o0_through_all_observers"] = iso.get("all_observers_under_private_mode_0o0") is True
    checks["private_mode_restored"] = iso.get("private_dir_mode_restored") == iso.get("private_dir_mode_before")
    aud_inv = log["audits"]["invariance"]
    aud_lab = log["audits"]["label_shuffle"]
    checks["audit_observers_probe_blocked"] = (
        aud_inv["orchestrator_restricted_probe_blocked"] is True
        and aud_inv["observer_process_restricted_probe_blocked"] is True
        and aud_lab["orchestrator_restricted_probe_blocked"] is True
        and aud_lab["observer_process_restricted_probe_blocked"] is True)
    checks["A4_invariance_identical"] = aud_inv["predictions_identical"] is True
    checks["A5_label_shuffle_identical"] = aud_lab["predictions_identical"] is True
    for name in ("sandbox_only_code_and_public", "orchestrator_probe_blocked",
                 "observer_process_probe_blocked", "observer_self_report_probe_blocked",
                 "observer_command_relative_only", "sandbox_source_audit_ok",
                 "sandbox_root_outside_run_eval", "private_dir_outside_sandbox_any",
                 "private_mode_0o0_through_all_observers", "private_mode_restored",
                 "audit_observers_probe_blocked", "A4_invariance_identical", "A5_label_shuffle_identical"):
        if not checks[name]:
            failures.append(name)

    # Blinding reconstruction audit (HIGH-1): validate recorded + independently rerun.
    with_salt = blinding_audit["with_revealed_salt"]
    no_secret = blinding_audit["without_secret"]
    checks["blinding_audit_with_salt_144"] = (
        with_salt["public_id_matches"] == blinding_audit["n_examples"]
        and with_salt["truth_records_exact_matches"] == blinding_audit["n_examples"])
    checks["blinding_audit_without_secret_cannot_reconstruct"] = (
        no_secret["legacy_public_id_formula_matches"] == 0
        and no_secret["legacy_public_order_exact_spec_matches"] < blinding_audit["n_examples"]
        and no_secret["canonical_unshuffled_order_exact_spec_matches"] < blinding_audit["n_examples"])
    with tempfile.TemporaryDirectory() as td:
        aud_out = Path(td) / "blinding_audit.json"
        rc = subprocess.run(
            [sys.executable, "-I", str(HERE / "audit_blinding.py"),
             "--split", log["split"], "--salt-hex", salt_hex,
             "--salt-commitment-sha256", salt_sha,
             "--public", str(run_dir / "public" / "public_fabrics.json"),
             "--truth", str(run_dir / "private" / "truth_private.json"),
             "--out", str(aud_out)],
            cwd=td, env=dict(MIN_ENV), capture_output=True, text=True, timeout=90,
        )
        ok = rc.returncode == 0 and aud_out.exists()
        if ok:
            rerun = json.loads(aud_out.read_text())
            ok = (rerun["with_revealed_salt"] == with_salt
                  and rerun["without_secret"] == no_secret
                  and rerun["salt_commitment_sha256"] == salt_sha)
    checks["blinding_audit_independent_rerun"] = ok
    for name in ("blinding_audit_with_salt_144", "blinding_audit_without_secret_cannot_reconstruct",
                 "blinding_audit_independent_rerun"):
        if not checks[name]:
            failures.append(name)

    # Independent metric recomputation and full headline comparison.
    m = recompute_metrics(predictions, truth)
    mismatches = []
    for key in ("n_examples", "overall", "by_block", "by_family", "geometry_1d_vs_2d",
                "negative_control", "surprising_diagnostics",
                "metadata_local_statistics_baseline", "matched_feature_matching",
                "local_feature_matching", "prereg_checks", "prereg_all_checked_pass",
                "repair_addendum"):
        _compare_expected(eval_doc.get(key), m[key], key, mismatches)
    # effective_distinct_structures explicit compare
    eds = eval_doc.get("effective_distinct_structures", {})
    for k, v in {"geom_1d_distinct_graphs": 16, "geom_2d_distinct_graphs": 16,
                 "geometry_copies_per_distinct_graph": 3}.items():
        if eds.get(k) != v:
            mismatches.append(f"effective_distinct_structures.{k}: {eds.get(k)!r} != {v!r}")
    checks["metrics_recomputed_match"] = not mismatches
    if mismatches:
        failures.append("metric mismatch: " + "; ".join(mismatches[:8]))
    checks["geom_1d_vs_2d_exact"] = m["geometry_1d_vs_2d"]["correct"] == m["geometry_1d_vs_2d"]["n"]
    checks["control_recall_ge_0.90"] = m["negative_control"]["recall_none"] >= 0.90
    checks["m2_structural_checks"] = (
        m["prereg_checks"]["S1_surprising"]["m2_1d_exactly_9"]
        and m["prereg_checks"]["S1_surprising"]["m2_2d_in_11_12_13"])
    checks["naive_exponent_control_2d_rate"] = (
        m["surprising_diagnostics"]["naive_power_law_classifier"]["control_assigned_2d_rate"])
    checks["naive_exponent_control_2d_ge_0.90"] = checks["naive_exponent_control_2d_rate"] >= 0.90
    checks["slope_median_diff_le_0.15"] = (
        m["prereg_checks"]["S1_surprising"]["median_slope_diff_2d_none_le_0.15"])
    checks["slope_auc_2d_vs_none_le_0.75_frozen_one_sided"] = (
        m["prereg_checks"]["S1_surprising"]["auc_2d_vs_none_le_0.75"])
    checks["slope_auc_2d_vs_none_two_sided_overlap_0.25_0.75"] = (
        m["prereg_checks"]["S1_surprising"]["auc_2d_vs_none_two_sided_overlap_0.25_0.75"])
    checks["S1_iii_recorded_failed"] = (
        m["repair_addendum"]["S1_iii_overlap"]["status"] == "failed"
        and eval_doc["repair_addendum"]["S1_iii_overlap"]["status"] == "failed"
        and set(m["repair_addendum"]["S1_iii_overlap"]["failed_on"])
        == {"median_slope_diff_2d_vs_control_gt_0.15", "auc_two_sided_outside_0.25_0.75"})
    checks["metadata_baseline_le_0.40"] = (
        m["metadata_local_statistics_baseline"]["balanced_accuracy"] <= 0.40)
    checks["P5_audits_all_pass"] = all(checks[k] for k in (
        "public_schema_and_leaks_ok", "observer_imports_ok", "observer_no_forbidden_strings",
        "observer_has_audit_hook", "sandbox_only_code_and_public", "orchestrator_probe_blocked",
        "observer_process_probe_blocked", "observer_self_report_probe_blocked",
        "observer_command_relative_only", "sandbox_source_audit_ok",
        "sandbox_root_outside_run_eval", "private_dir_outside_sandbox_any",
        "private_mode_0o0_through_all_observers", "private_mode_restored",
        "audit_observers_probe_blocked", "A4_invariance_identical", "A5_label_shuffle_identical",
        "eval_verified_commitment", "phase_ordering_ok",
        "salt_len_16_bytes", "salt_commitment_matches_truth_commitment",
        "salt_commitment_matches_log", "salt_reveal_self_consistent",
        "salt_reveal_after_all_observers", "salt_absent_from_truth_commitment_text",
        "salt_absent_from_public_bundle", "salt_absent_from_observer_argv_env_cwd",
        "blinding_audit_with_salt_144", "blinding_audit_without_secret_cannot_reconstruct",
        "blinding_audit_independent_rerun"))
    if not checks["S1_iii_recorded_failed"]:
        failures.append("S1(iii) must be recorded as failed on both criteria")

    # Independent permutation/order invariance audit (fresh shuffle incl bundle order).
    perm_audit = independent_permutation_order_audit(public, predictions, predictions)
    checks["independent_permutation_order_invariance_ok"] = perm_audit["ok"] is True
    if not perm_audit["ok"]:
        failures.append("independent permutation/order invariance failed")

    # Determinism: regenerate in a temp dir with revealed salt and compare byte hashes.
    with tempfile.TemporaryDirectory() as td:
        tp = Path(td)
        gen_pub = tp / "pub.json"
        gen_truth = tp / "truth.json"
        env = dict(MIN_ENV)
        env["W6G_SALT_HEX"] = salt_hex
        rc = subprocess.run(
            [sys.executable, "-I", str(HERE / "generator.py"), "--split", log["split"],
             "--out-public", str(gen_pub), "--out-truth", str(gen_truth)],
            cwd=td, env=env, capture_output=True, text=True, timeout=90,
        )
        det_ok = (rc.returncode == 0 and gen_pub.exists() and gen_truth.exists()
                  and sha256_file(gen_pub) == hashes["public"]
                  and sha256_file(gen_truth) == hashes["truth"])
    checks["generator_deterministic_replay"] = det_ok
    if not det_ok:
        failures.append("determinism replay failed")

    verification = {
        "format": "w6g_independent_verification_v1",
        "verified_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        "run_dir": str(run_dir),
        "ok": not failures,
        "failures": failures,
        "checks": checks,
        "metric_mismatches": mismatches,
        "recomputed": m,
        "permutation_order_audit": perm_audit,
        "evaluation_summary": {
            "overall_accuracy": eval_doc["overall"]["accuracy"],
            "overall_balanced_accuracy": eval_doc["overall"]["balanced_accuracy"],
            "prereg_all_checked_pass": eval_doc["prereg_all_checked_pass"],
            "S1_iii_status": eval_doc["repair_addendum"]["S1_iii_overlap"]["status"],
            "S1_iii_failed_on": eval_doc["repair_addendum"]["S1_iii_overlap"]["failed_on"],
        },
    }
    out_path = run_dir / "verification.json"
    out_path.write_text(json.dumps(verification, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"ok": verification["ok"], "failures": failures, "checks": checks,
                      "metric_mismatches": mismatches}, sort_keys=True, indent=2))
    return 0 if verification["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
