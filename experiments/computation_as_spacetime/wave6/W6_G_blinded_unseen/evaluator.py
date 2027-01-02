"""W6-G evaluator subprocess: verify commitments, score predictions, baselines.

Separate process.  Reads the private truth file only after the orchestrator has
persisted the pre-reveal commitment.  Verifies SHA-256 commitments and timestamp
ordering before scoring; exits nonzero on any mismatch.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from datetime import datetime, timezone
from pathlib import Path

CLASSES = ("1D", "2D", "none")


def sha256_file(path: str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def parse_ts(text: str) -> datetime:
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    return datetime.fromisoformat(text)


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / den
    return [max(0.0, centre - half), min(1.0, centre + half)]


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


def basic_metrics(records):
    n = len(records)
    if n == 0:
        return {"n": 0}
    correct = sum(1 for r in records if r["pred"] == r["true"])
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


def metadata_baseline(all_records):
    """Pre-registered metadata/local-statistics-only nearest-centroid baseline."""
    def vec(r):
        f = r["features"]
        return [
            f["n_events"], f["n_sources"], f["n_edges"], f["max_level"],
            f["in_degree_hist"].get("5", 0),
            f["out_degree_hist"].get("5", 0),
            f["n_components"],
        ]

    train = [r for r in all_records if r["block"] == "constant"]
    centroids = {}
    for c in CLASSES:
        rows = [vec(r) for r in train if r["true"] == c]
        if not rows:
            continue
        centroids[c] = [sum(col) / len(rows) for col in zip(*rows)]

    baseline_records = []
    for r in all_records:
        v = vec(r)
        dists = {}
        for c, cen in centroids.items():
            dists[c] = sum((a - b) ** 2 for a, b in zip(v, cen))
        min_d = min(dists.values()) if dists else 0.0
        tied = [c for c, d in dists.items() if abs(d - min_d) <= 1e-9]
        pred = tied[0] if len(tied) == 1 else "none"
        baseline_records.append({"true": r["true"], "pred": pred})
    out = basic_metrics(baseline_records)
    out["description"] = ("nearest-centroid on the matched global count/degree feature vector "
                          "(n_events, n_sources, n_edges, max_level, in_degree==5 count, "
                          "out_degree==5 count, n_components); tie -> none. Local ancestry/ball "
                          "structure (m2/m3) is not in this baseline and is the observer signal.")
    return out


def check_commitments(args, evaluator_start_utc):
    commitment = json.loads(Path(args.commitment).read_text())
    truth_commitment = json.loads(Path(args.truth_commitment).read_text())
    hashes = {
        "predictions_sha256": sha256_file(args.predictions),
        "truth_sha256": sha256_file(args.truth),
        "public_sha256": sha256_file(args.public),
        "observer_script_sha256": sha256_file(args.observer_script),
        "truth_commitment_sha256": sha256_file(args.truth_commitment),
    }
    failures = []
    checks = {}
    for key, actual in hashes.items():
        expected = commitment.get(key)
        ok = expected == actual
        checks[key] = {"expected": expected, "actual": actual, "ok": ok}
        if not ok:
            failures.append(f"commitment.{key} mismatch")
    truth_checks = {}
    for key in ("truth_sha256", "public_sha256", "generator_script_sha256"):
        expected = truth_commitment.get(key)
        actual = hashes.get(key)
        if key == "generator_script_sha256":
            actual = sha256_file(args.generator_script)
        ok = expected == actual
        truth_checks[key] = {"expected": expected, "actual": actual, "ok": ok}
        if not ok:
            failures.append(f"truth_commitment.{key} mismatch")
    try:
        t_truth = parse_ts(truth_commitment["created_utc"])
        t_commit = parse_ts(commitment["created_utc"])
        t_eval = parse_ts(evaluator_start_utc)
        ordering = {
            "truth_commitment_utc": truth_commitment["created_utc"],
            "prereveal_commitment_utc": commitment["created_utc"],
            "evaluator_start_utc": evaluator_start_utc,
            "truth_before_prereveal": t_truth <= t_commit,
            "prereveal_before_evaluator_start": t_commit < t_eval,
        }
        if not ordering["truth_before_prereveal"]:
            failures.append("truth commitment not before prereveal commitment")
        if not ordering["prereveal_before_evaluator_start"]:
            failures.append("prereveal commitment not before evaluator start")
    except Exception as exc:  # malformed timestamp is a verification failure
        ordering = {"error": str(exc)}
        failures.append(f"timestamp verification error: {exc}")
    if failures:
        raise SystemExit("COMMITMENT_VERIFICATION_FAILED: " + "; ".join(failures))
    return {
        "verified": True,
        "hash_checks": checks,
        "truth_commitment_hash_checks": truth_checks,
        "timestamp_ordering": ordering,
        "commitment_payload": commitment,
    }


def main(argv=None):
    evaluator_start_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    p = argparse.ArgumentParser()
    p.add_argument("--predictions", required=True)
    p.add_argument("--truth", required=True)
    p.add_argument("--commitment", required=True)
    p.add_argument("--truth-commitment", required=True)
    p.add_argument("--public", required=True)
    p.add_argument("--observer-script", required=True)
    p.add_argument("--generator-script", required=True)
    p.add_argument("--prereg-sha256", required=True)
    p.add_argument("--out", required=True)
    args = p.parse_args(argv)

    commitment_check = check_commitments(args, evaluator_start_utc)

    predictions_doc = json.loads(Path(args.predictions).read_text())
    truth_doc = json.loads(Path(args.truth).read_text())
    truth_by_id = truth_doc["examples"]
    pred_by_id = {}
    for rec in predictions_doc["predictions"]:
        pid = rec["public_id"]
        if pid in pred_by_id:
            raise SystemExit("duplicate prediction public_id")
        pred_by_id[pid] = rec
    if set(truth_by_id) != set(pred_by_id):
        raise SystemExit("prediction/truth public_id coverage mismatch")

    records = []
    for pid, tr in sorted(truth_by_id.items()):
        pr = pred_by_id[pid]
        records.append({
            "public_id": pid,
            "true": tr["class"],
            "pred": pr["predicted_dimension"],
            "block": tr["block"],
            "family": tr["family"],
            "config_id": tr["config_id"],
            "L": tr["L"],
            "rule": tr["rule"],
            "features": pr["features"],
        })

    overall = basic_metrics(records)
    by_block = {b: basic_metrics([r for r in records if r["block"] == b]) for b in ("constant", "dynamic")}
    by_family = {f: basic_metrics([r for r in records if r["family"] == f])
                 for f in ("geom_1d", "geom_2d", "ctrl_random")}

    geom = [r for r in records if r["true"] in ("1D", "2D")]
    geom_correct = sum(1 for r in geom if r["pred"] == r["true"])
    controls = [r for r in records if r["true"] == "none"]
    controls_none = sum(1 for r in controls if r["pred"] == "none")
    controls_geom = len(controls) - controls_none
    controls_1d = sum(1 for r in controls if r["pred"] == "1D")

    m2_by_class = {c: [r["features"]["m2"] for r in records if r["true"] == c] for c in CLASSES}
    m3_by_class = {c: [r["features"]["m3"] for r in records if r["true"] == c] for c in CLASSES}
    slope_by_class = {c: [r["features"]["cone_exponent"] for r in records if r["true"] == c] for c in CLASSES}
    r2_by_class = {c: [r["features"]["cone_r2"] for r in records if r["true"] == c] for c in CLASSES}

    naive_preds = []
    for r in records:
        naive = "1D" if r["features"]["cone_exponent"] <= 1.65 else "2D"
        naive_preds.append({"true": r["true"], "pred": naive})
    naive_geom_correct = sum(1 for r, np_ in zip(records, naive_preds)
                             if r["true"] in ("1D", "2D") and np_["pred"] == r["true"])
    naive_control_2d = sum(1 for r, np_ in zip(records, naive_preds)
                           if r["true"] == "none" and np_["pred"] == "2D")
    naive_control_1d = sum(1 for r, np_ in zip(records, naive_preds)
                           if r["true"] == "none" and np_["pred"] == "1D")

    slope_auc_2d_vs_none = auc_score(slope_by_class["2D"], slope_by_class["none"])
    slope_auc_1d_vs_2d = auc_score(slope_by_class["1D"], slope_by_class["2D"])
    median_slope = {c: statistics.median(slope_by_class[c]) for c in CLASSES}
    slope_median_diff_2d_none = abs(median_slope["2D"] - median_slope["none"])

    m2_1d_exact = all(abs(v - 9.0) <= 1e-9 for v in m2_by_class["1D"])
    m2_2d_in = all(any(abs(v - x) <= 1e-9 for x in (11.0, 12.0, 13.0)) for v in m2_by_class["2D"])
    controls_m2_gt = sum(1 for v in m2_by_class["none"] if v > 13.5)
    controls_frac_gt = controls_m2_gt / len(controls) if controls else 0.0
    controls_m2_mean = sum(m2_by_class["none"]) / len(controls) if controls else 0.0

    meta = metadata_baseline(records)

    # Check exact matching of metadata/local features across families per config/block.
    groups = {}
    for r in records:
        key = (r["block"], r["config_id"])
        f = r["features"]
        vec = (f["n_events"], f["n_sources"], f["n_edges"], f["max_level"],
               f["in_degree_hist"].get("5", 0), f["out_degree_hist"].get("5", 0),
               f["n_components"])
        groups.setdefault(key, set()).add(vec)
    matched_groups = sum(1 for v in groups.values() if len(v) == 1)
    matched_fraction = matched_groups / len(groups) if groups else 0.0

    block_ba_diff = abs(by_block["constant"]["balanced_accuracy"] - by_block["dynamic"]["balanced_accuracy"])
    auc_two_sided_overlap = (slope_auc_2d_vs_none is not None
                             and 0.25 <= slope_auc_2d_vs_none <= 0.75)
    s1_iii_median_failed = slope_median_diff_2d_none > 0.15
    s1_iii_auc_two_sided_failed = not auc_two_sided_overlap

    checks = {
        "P1_primary": {
            "balanced_accuracy_ge_0.95": overall["balanced_accuracy"] >= 0.95,
            "geometry_1d_vs_2d_exact": geom_correct == len(geom),
            "control_recall_ge_0.90": (controls_none / len(controls)) >= 0.90,
            "false_geometry_rate_le_0.10": (controls_geom / len(controls)) <= 0.10,
        },
        "S1_surprising": {
            "m2_1d_exactly_9": m2_1d_exact,
            "m2_2d_in_11_12_13": m2_2d_in,
            "controls_mean_m2_in_16_24": 16.0 <= controls_m2_mean <= 24.0,
            "controls_frac_m2_gt_13.5_ge_0.95": controls_frac_gt >= 0.95,
            "naive_control_as_2d_rate_ge_0.90": (naive_control_2d / len(controls)) >= 0.90,
            "median_slope_diff_2d_none_le_0.15": slope_median_diff_2d_none <= 0.15,
            "auc_2d_vs_none_le_0.75": slope_auc_2d_vs_none is not None and slope_auc_2d_vs_none <= 0.75,
            "auc_2d_vs_none_two_sided_overlap_0.25_0.75": auc_two_sided_overlap,
            "median_1d_slope_in_1.55_1.65": 1.55 <= median_slope["1D"] <= 1.65,
            "median_2d_slope_in_1.70_1.95": 1.70 <= median_slope["2D"] <= 1.95,
        },
        "P2_blocks": {
            "constant_ba_ge_0.93": by_block["constant"]["balanced_accuracy"] >= 0.93,
            "dynamic_ba_ge_0.93": by_block["dynamic"]["balanced_accuracy"] >= 0.93,
            "block_ba_diff_le_0.05": block_ba_diff <= 0.05,
        },
        "P3_baselines": {
            "metadata_ba_le_0.40": meta["balanced_accuracy"] <= 0.40,
            "observer_minus_metadata_ge_0.50": (overall["balanced_accuracy"] - meta["balanced_accuracy"]) >= 0.50,
        },
        "P4_controls": {
            "control_recall_ge_0.90": (controls_none / len(controls)) >= 0.90,
            "controls_none_count_ge_43": controls_none >= 43,
            "false_1d_count_le_1": controls_1d <= 1,
        },
    }

    repair_addendum = {
        "format": "w6g_repair_addendum_checks_v1",
        "prereg_addendum": "PREREGISTRATION_REPAIR_ADDENDUM.md",
        "S1_iii_overlap": {
            "median_slope_diff_2d_vs_control": slope_median_diff_2d_none,
            "median_slope_diff_le_0.15": not s1_iii_median_failed,
            "auc_2d_vs_control": slope_auc_2d_vs_none,
            "auc_two_sided_overlap_0.25_0.75": auc_two_sided_overlap,
            "frozen_one_sided_auc_le_0.75": (slope_auc_2d_vs_none is not None
                                             and slope_auc_2d_vs_none <= 0.75),
            "frozen_one_sided_auc_note": ("pre-registration design error: one-sided <=0.75 "
                                          "passes extreme anti-overlap and is not evidence for overlap"),
            "status": "failed" if (s1_iii_median_failed or s1_iii_auc_two_sided_failed) else "passed",
            "failed_on": (
                (["median_slope_diff_2d_vs_control_gt_0.15"] if s1_iii_median_failed else [])
                + (["auc_two_sided_outside_0.25_0.75"] if s1_iii_auc_two_sided_failed else [])
            ),
        },
    }

    evaluation = {
        "format": "w6g_evaluation_v1",
        "evaluator_start_utc": evaluator_start_utc,
        "evaluator_end_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        "preregistration_sha256": args.prereg_sha256,
        "commitment_verification": commitment_check,
        "n_examples": len(records),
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
            "predicted_none": controls_none,
            "predicted_geometry": controls_geom,
            "predicted_1d": controls_1d,
            "recall_none": controls_none / len(controls) if controls else None,
            "false_geometry_rate": controls_geom / len(controls) if controls else None,
            "recall_wilson_95": wilson(controls_none, len(controls)),
        },
        "surprising_diagnostics": {
            "m2_by_class": {c: summarize(m2_by_class[c]) for c in CLASSES},
            "m3_by_class": {c: summarize(m3_by_class[c]) for c in CLASSES},
            "cone_exponent_by_class": {c: summarize(slope_by_class[c]) for c in CLASSES},
            "cone_r2_by_class": {c: summarize(r2_by_class[c]) for c in CLASSES},
            "slope_auc_2d_vs_control": slope_auc_2d_vs_none,
            "slope_auc_1d_vs_2d": slope_auc_1d_vs_2d,
            "median_slope_diff_2d_vs_control": slope_median_diff_2d_none,
            "controls_m2_mean": controls_m2_mean,
            "controls_m2_gt_13.5_count": controls_m2_gt,
            "controls_m2_gt_13.5_fraction": controls_frac_gt,
            "naive_power_law_classifier": {
                "rule": "cone_exponent <= 1.65 -> 1D else 2D (no none option)",
                "geometry_1d_vs_2d_accuracy": naive_geom_correct / len(geom) if geom else None,
                "control_assigned_2d": naive_control_2d,
                "control_assigned_2d_rate": naive_control_2d / len(controls) if controls else None,
                "control_assigned_1d": naive_control_1d,
            },
        },
        "metadata_local_statistics_baseline": meta,
        "matched_feature_matching": {
            "matched_feature_vector": ["n_events", "n_sources", "n_edges", "max_level",
                                       "in_degree_hist['5']", "out_degree_hist['5']",
                                       "n_components"],
            "conditioning_note": ("only the listed global count/degree features are matched; "
                                  "local ancestry/ball statistics m2/m3 are NOT matched and are "
                                  "the observer's signal"),
            "groups": len(groups),
            "groups_with_identical_matched_features_across_families": matched_groups,
            "fraction_identical": matched_fraction,
        },
        "local_feature_matching": {
            "groups": len(groups),
            "groups_with_identical_local_features_across_families": matched_groups,
            "fraction_identical": matched_fraction,
            "definition": ("legacy key name retained for registry compatibility; features matched "
                           "are the listed global count/degree vector, not all local statistics"),
        },
        "prereg_checks": checks,
        "prereg_all_checked_pass": all(all(v.values()) for v in checks.values()),
        "repair_addendum": repair_addendum,
        "effective_distinct_structures": {
            "geom_1d_distinct_graphs": 16,
            "geom_2d_distinct_graphs": 16,
            "geometry_copies_per_distinct_graph": 3,
            "note": ("Block B repeats the same 32 geometry graphs with different labels/replicates; "
                     "P2 block equality is a consequence of label-invariance, not independent "
                     "replication. Wilson intervals are i.i.d.-only/illustrative."),
        },
    }
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(evaluation, sort_keys=True, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
