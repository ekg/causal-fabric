"""W7-H evaluator subprocess: verify commitments, score frozen observers.

Separate process.  Reads private truth only after the orchestrator persisted
the pre-reveal commitment.  Verifies SHA-256 commitments and timestamp
ordering before scoring; exits nonzero on any mismatch.  Scores the three
frozen observer rules (O_metric, O_MM, O_struct), matched-control checks,
paired diagnostics and all pre-registered hypothesis bands.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from datetime import datetime, timezone
from pathlib import Path

CLASSES4 = ("G2", "G3", "N2", "N3")
GEOM = ("G2", "G3")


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


def balanced_accuracy4(true_labels, pred_labels):
    recalls = {}
    for c in CLASSES4:
        n_c = sum(1 for t in true_labels if t == c)
        recalls[c] = (sum(1 for t, p in zip(true_labels, pred_labels)
                          if t == c and p == c) / n_c) if n_c else None
    vals = [r for r in recalls.values() if r is not None]
    return (sum(vals) / len(vals) if vals else 0.0), recalls


def four_class_metrics(records, pred_key):
    true_labels = [r["class"] for r in records]
    pred_labels = [r[pred_key] for r in records]
    n = len(records)
    correct = sum(1 for t, p in zip(true_labels, pred_labels) if t == p)
    confusion = {t: {p: 0 for p in CLASSES4} for t in CLASSES4}
    for t, p in zip(true_labels, pred_labels):
        confusion[t][p] += 1
    recall = {}
    precision = {}
    for c in CLASSES4:
        total = sum(confusion[c].values())
        recall[c] = confusion[c][c] / total if total else None
        pred_total = sum(confusion[t][c] for t in CLASSES4)
        precision[c] = confusion[c][c] / pred_total if pred_total else None
    ba, _ = balanced_accuracy4(true_labels, pred_labels)
    return {
        "n": n,
        "accuracy": correct / n if n else 0.0,
        "accuracy_wilson_95_iid_only": wilson(correct, n),
        "balanced_accuracy": ba,
        "per_class_recall": recall,
        "per_class_precision": precision,
        "confusion_matrix": confusion,
    }


def geometric_metrics(records, pred_key):
    geom = [r for r in records if r["class"] in GEOM]
    correct = sum(1 for r in geom if r[pred_key] == r["class"])
    nulls = [r for r in records if r["class"] not in GEOM]
    false_geom = sum(1 for r in nulls if r[pred_key] in GEOM)
    n2 = [r for r in nulls if r["class"] == "N2"]
    n3 = [r for r in nulls if r["class"] == "N3"]
    return {
        "geometric_n": len(geom),
        "geometric_correct": correct,
        "geometric_2class_accuracy": correct / len(geom) if geom else None,
        "null_n": len(nulls),
        "null_false_geometry": false_geom,
        "null_false_geometry_rate": false_geom / len(nulls) if nulls else None,
        "N2_false_geometry_rate": (sum(1 for r in n2 if r[pred_key] in GEOM) / len(n2)
                                   if n2 else None),
        "N3_false_geometry_rate": (sum(1 for r in n3 if r[pred_key] in GEOM) / len(n3)
                                   if n3 else None),
        "predicted_none_on_nulls": sum(1 for r in nulls if r[pred_key] == "NONE"),
    }


def paired_rates(records, pairs, pred_key):
    by_pid = {r["public_id"]: r for r in records}
    out = {}
    for src_class in GEOM:
        ps = [(s, n) for s, n in pairs if s["class"] == src_class]
        same = sum(1 for s, n in ps
                   if by_pid[s["public_id"]][pred_key] == by_pid[n["public_id"]][pred_key])
        null_src = sum(1 for s, n in ps
                       if by_pid[n["public_id"]][pred_key] == s["class"])
        out[src_class] = {
            "n_pairs": len(ps),
            "paired_same_prediction_rate": same / len(ps) if ps else None,
            "paired_null_pred_source_class_rate": null_src / len(ps) if ps else None,
        }
    all_same = sum(1 for s, n in pairs
                   if by_pid[s["public_id"]][pred_key] == by_pid[n["public_id"]][pred_key])
    all_ns = sum(1 for s, n in pairs
                 if by_pid[n["public_id"]][pred_key] == s["class"])
    out["all_pairs"] = {
        "n_pairs": len(pairs),
        "paired_same_prediction_rate": all_same / len(pairs) if pairs else None,
        "paired_null_pred_source_class_rate": all_ns / len(pairs) if pairs else None,
    }
    return out


def _feature_value(features, name):
    if name == "log1p_m3":
        return math.log(1.0 + features["m3"])
    if name == "log1p_m2":
        return math.log(1.0 + features["m2"])
    if name == "log_L":
        return math.log(max(1.0, features["L"]))
    if name == "log1p_num_diamonds":
        return math.log(1.0 + features["num_diamonds"])
    if name == "log1p_num_diamonds_per_N":
        return math.log(1.0 + features["num_diamonds"] / features["n_events"])
    if name == "log1p_mean_inter":
        return math.log(1.0 + features["mean_inter"])
    if name == "log_cone_exp":
        return math.log(max(1e-9, features["cone_exp"] + 0.1))
    return features[name]


def nearest_centroid_label(features, params):
    spec = params["feature_spec"]
    mu = params["mu"]
    sd = params["sd"]
    cen = params["centroids"]
    v = [_feature_value(features, n) for n in spec]
    z = [(v[i] - mu[i]) / sd[i] for i in range(len(v))]
    best = None
    best_d = None
    for cls in sorted(cen.keys()):
        cc = cen[cls]
        d = sum((z[i] - cc[i]) ** 2 for i in range(len(z)))
        if best_d is None or d < best_d:
            best_d = d
            best = cls
    return best


def recompute_decisions(features, calibration):
    Nkey = str(features["n_events"])
    mb = calibration["metric_band"][Nkey]
    v = features["ball_exp"]
    if v < mb["lo"] or v > mb["hi"]:
        pm = "NONE"
    elif mb["g2_high"]:
        pm = "G2" if v >= mb["tau"] else "G3"
    else:
        pm = "G2" if v <= mb["tau"] else "G3"
    mm = calibration["mm_band"][Nkey]
    v2 = features["d_mm"]
    if v2 < mm["lo"] or v2 > mm["hi"]:
        pmm = "NONE"
    elif mm["g2_low"]:
        pmm = "G2" if v2 <= mm["tau"] else "G3"
    else:
        pmm = "G2" if v2 >= mm["tau"] else "G3"
    ps = nearest_centroid_label(features, calibration["struct_nc"][Nkey])
    return pm, pmm, ps


def metadata_baseline_predictions(records, calibration):
    meta = calibration["metadata_nc"]
    spec = meta["feature_vector_definition"]
    preds = {}
    for Nkey, params in meta["per_N"].items():
        mu = params["mu"]
        sd = params["sd"]
        cen = params["centroids"]
        for r in records:
            if str(r["N"]) != Nkey:
                continue
            v = [r["features"][n] for n in spec]
            z = [(v[i] - mu[i]) / sd[i] for i in range(len(v))]
            best = None
            best_d = None
            for cls in sorted(cen.keys()):
                cc = cen[cls]
                d = sum((z[i] - cc[i]) ** 2 for i in range(len(z)))
                if best_d is None or d < best_d:
                    best_d = d
                    best = cls
            preds[r["public_id"]] = best
    return preds


def check_commitments(args, evaluator_start_utc):
    commitment = json.loads(Path(args.commitment).read_text())
    truth_commitment = json.loads(Path(args.truth_commitment).read_text())
    actual = {
        "predictions_sha256": sha256_file(args.predictions),
        "truth_sha256": sha256_file(args.truth),
        "public_sha256": sha256_file(args.public),
        "observer_script_sha256": sha256_file(args.observer_script),
        "generator_script_sha256": sha256_file(args.generator_script),
        "calibration_sha256": sha256_file(args.calibration),
        "prereg_sha256": sha256_file(args.prereg),
        "truth_commitment_sha256": sha256_file(args.truth_commitment),
    }
    failures = []
    checks = {}
    for key, val in actual.items():
        expected = commitment.get(key)
        ok = expected == val
        checks[key] = {"expected": expected, "actual": val, "ok": ok}
        if not ok:
            failures.append(f"commitment.{key} mismatch")
    truth_checks = {}
    for key in ("truth_sha256", "public_sha256", "generator_script_sha256",
                "calibration_sha256", "prereg_sha256"):
        expected = truth_commitment.get(key)
        val = actual[key]
        ok = expected == val
        truth_checks[key] = {"expected": expected, "actual": val, "ok": ok}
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
    except Exception as exc:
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
    p.add_argument("--calibration", required=True)
    p.add_argument("--prereg", required=True)
    p.add_argument("--out", required=True)
    args = p.parse_args(argv)

    commitment_check = check_commitments(args, evaluator_start_utc)
    predictions_doc = json.loads(Path(args.predictions).read_text())
    truth_doc = json.loads(Path(args.truth).read_text())
    calibration = json.loads(Path(args.calibration).read_text())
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
        feats = pr["features"]
        pm, pmm, ps = recompute_decisions(feats, calibration)
        if (pm != pr["pred_metric"] or pmm != pr["pred_mm"] or ps != pr["pred_struct"]):
            raise SystemExit("prediction does not match frozen calibration decision rule")
        records.append({
            "public_id": pid,
            "class": tr["class"],
            "source_class": tr["source_class"],
            "kind": tr["kind"],
            "pair_id": tr["pair_id"],
            "N": tr["N"],
            "seed_idx": tr["seed_idx"],
            "edge_symdiff_fraction": tr["edge_symdiff_fraction"],
            "non_isomorphic_certificate": tr["non_isomorphic_certificate"],
            "features": feats,
            "pred_metric": pr["pred_metric"],
            "pred_mm": pr["pred_mm"],
            "pred_struct": pr["pred_struct"],
        })

    # pairs
    pairs = []
    by_pair = {}
    for r in records:
        by_pair.setdefault(r["pair_id"], {})[r["kind"]] = r
    for pid in sorted(by_pair):
        if set(by_pair[pid].keys()) != {"source", "null"}:
            raise SystemExit(f"incomplete pair {pid}")
        pairs.append((by_pair[pid]["source"], by_pair[pid]["null"]))

    # recompute decision consistency was enforced above
    class_counts = {c: sum(1 for r in records if r["class"] == c) for c in CLASSES4}
    geom = [r for r in records if r["class"] in GEOM]
    nulls = [r for r in records if r["class"] not in GEOM]
    n2 = [r for r in records if r["class"] == "N2"]
    n3 = [r for r in records if r["class"] == "N3"]

    o_metric_geom = geometric_metrics(records, "pred_metric")
    o_mm_geom = geometric_metrics(records, "pred_mm")
    o_metric_pairs = paired_rates(records, pairs, "pred_metric")
    o_mm_pairs = paired_rates(records, pairs, "pred_mm")
    o_struct_metrics = four_class_metrics(records, "pred_struct")

    meta_preds = metadata_baseline_predictions(records, calibration)
    meta_true = [r["class"] for r in records]
    meta_pred_list = [meta_preds[r["public_id"]] for r in records]
    meta_conf = {t: {p: 0 for p in CLASSES4} for t in CLASSES4}
    for t, p in zip(meta_true, meta_pred_list):
        meta_conf[t][p] += 1
    meta_ba, meta_recalls = balanced_accuracy4(meta_true, meta_pred_list)
    meta_metrics = {
        "description": ("nearest-centroid on the matched global count/degree feature vector "
                        "(n_events, n_sources, n_sinks, n_edges, max_in_degree, max_out_degree, "
                        "max_total_degree, total_degree_mean, total_degree_var, in_degree_sq_sum, "
                        "out_degree_sq_sum), fit on dev per N"),
        "feature_vector_definition": calibration["metadata_nc"]["feature_vector_definition"],
        "n": len(records),
        "accuracy": sum(1 for t, p in zip(meta_true, meta_pred_list) if t == p) / len(records),
        "balanced_accuracy": meta_ba,
        "per_class_recall": meta_recalls,
        "confusion_matrix": meta_conf,
    }

    # matched feature verification (from public-observable features)
    matched_keys = ["n_events", "n_sources", "n_sinks", "n_edges",
                    "in_degree_hist", "out_degree_hist", "total_degree_hist",
                    "max_in_degree", "max_out_degree"]
    degree_matched = 0
    noniso = 0
    for s, n in pairs:
        sf, nf = s["features"], n["features"]
        if all(sf[k] == nf[k] for k in matched_keys):
            degree_matched += 1
        if any(abs(sf[k] - nf[k]) > 1e-12 for k in ("order_frac", "L", "m2", "m3")):
            noniso += 1
    symdiff = [n["edge_symdiff_fraction"] for s, n in pairs]

    # feature distributions
    feature_names = ["d_mm", "order_frac", "L", "m2", "m3", "ball_exp", "cone_exp",
                     "mean_dist", "mean_inter", "assort", "num_diamonds"]
    dist_by_class = {c: {k: summarize([r["features"][k] for r in records if r["class"] == c])
                         for k in feature_names}
                     for c in CLASSES4}
    dist_by_class_N = {
        str(N): {c: {k: summarize([r["features"][k] for r in records
                                   if r["class"] == c and r["N"] == N])
                     for k in feature_names}
                 for c in CLASSES4}
        for N in (48, 64, 80)
    }

    # paired diagnostics per source class
    paired_diag = {}
    for src_class in GEOM:
        ps = [(s, n) for s, n in pairs if s["class"] == src_class]
        row = {"n_pairs": len(ps)}
        for k in ["d_mm", "order_frac", "L", "m2", "m3", "ball_exp", "cone_exp",
                  "mean_dist", "mean_inter", "assort", "num_diamonds"]:
            sv = [s["features"][k] for s, n in ps]
            nv = [n["features"][k] for s, n in ps]
            diffs = [n["features"][k] - s["features"][k] for s, n in ps]
            row[k] = {
                "median_source": statistics.median(sv),
                "median_null": statistics.median(nv),
                "median_diff_null_minus_source": statistics.median(diffs),
                "frac_null_lt_source": sum(1 for d in diffs if d < 0) / len(diffs),
                "frac_null_gt_source": sum(1 for d in diffs if d > 0) / len(diffs),
                "auc_source_vs_null": auc_score(sv, nv),
            }
        paired_diag[src_class] = row
    all_ball_diffs = [n["features"]["ball_exp"] - s["features"]["ball_exp"] for s, n in pairs]
    all_dmm_diffs = [n["features"]["d_mm"] - s["features"]["d_mm"] for s, n in pairs]
    all_m3_diffs = [n["features"]["m3"] - s["features"]["m3"] for s, n in pairs]
    pooled_paired = {
        "n_pairs": len(pairs),
        "median_ball_shift_null_minus_source": statistics.median(all_ball_diffs),
        "median_abs_ball_shift": statistics.median([abs(d) for d in all_ball_diffs]),
        "median_dmm_shift_null_minus_source": statistics.median(all_dmm_diffs),
        "median_abs_dmm_shift": statistics.median([abs(d) for d in all_dmm_diffs]),
        "frac_dmm_null_lt_source": sum(1 for d in all_dmm_diffs if d < 0) / len(all_dmm_diffs),
        "median_m3_shift_null_minus_source": statistics.median(all_m3_diffs),
        "frac_m3_null_gt_source": sum(1 for d in all_m3_diffs if d > 0) / len(all_m3_diffs),
        "median_edge_symdiff_fraction": statistics.median(symdiff),
    }

    # naive metric inversion by N
    inversion = {}
    for N in (48, 64, 80):
        g2ball = [r["features"]["ball_exp"] for r in records if r["class"] == "G2" and r["N"] == N]
        g3ball = [r["features"]["ball_exp"] for r in records if r["class"] == "G3" and r["N"] == N]
        inversion[str(N)] = {
            "median_ball_exp_G2": statistics.median(g2ball),
            "median_ball_exp_G3": statistics.median(g3ball),
            "G2_gt_G3": statistics.median(g2ball) > statistics.median(g3ball),
        }

    # hypothesis checks
    geom_dmm = [r["features"]["d_mm"] for r in geom]
    g2_dmm = [r["features"]["d_mm"] for r in geom if r["class"] == "G2"]
    g3_dmm = [r["features"]["d_mm"] for r in geom if r["class"] == "G3"]
    auc_dmm_g2_g3 = auc_score(g2_dmm, g3_dmm)

    h1 = {
        "geometric_2class_accuracy_ge_0.95": o_mm_geom["geometric_2class_accuracy"] >= 0.95,
        "median_dmm_G2_in_1.75_2.25": 1.75 <= statistics.median(g2_dmm) <= 2.25,
        "median_dmm_G3_in_2.75_3.25": 2.75 <= statistics.median(g3_dmm) <= 3.25,
        "auc_dmm_G2_vs_G3_le_0.10": auc_dmm_g2_g3 is not None and auc_dmm_g2_g3 <= 0.10,
    }
    h2 = {
        "metric_geometric_accuracy_ge_0.85": o_metric_geom["geometric_2class_accuracy"] >= 0.85,
        "metric_null_false_geometry_rate_ge_0.75": o_metric_geom["null_false_geometry_rate"] >= 0.75,
        "metric_paired_abs_median_ball_shift_le_0.05": abs(pooled_paired["median_ball_shift_null_minus_source"]) <= 0.05,
        "metric_inversion_G2_gt_G3_all_sizes": all(inversion[str(N)]["G2_gt_G3"] for N in (48, 64, 80)),
        "metric_paired_same_prediction_rate_ge_0.70": o_metric_pairs["all_pairs"]["paired_same_prediction_rate"] >= 0.70,
        "auc_ball_source_vs_null_G2_in_0.25_0.75": (
            paired_diag["G2"]["ball_exp"]["auc_source_vs_null"] is not None
            and 0.25 <= paired_diag["G2"]["ball_exp"]["auc_source_vs_null"] <= 0.75),
        "auc_ball_source_vs_null_G3_in_0.25_0.75": (
            paired_diag["G3"]["ball_exp"]["auc_source_vs_null"] is not None
            and 0.25 <= paired_diag["G3"]["ball_exp"]["auc_source_vs_null"] <= 0.75),
    }
    h3 = {
        "paired_abs_median_dmm_shift_le_0.05": abs(pooled_paired["median_dmm_shift_null_minus_source"]) <= 0.05,
        "auc_dmm_source_vs_null_G2_in_0.25_0.75": (
            paired_diag["G2"]["d_mm"]["auc_source_vs_null"] is not None
            and 0.25 <= paired_diag["G2"]["d_mm"]["auc_source_vs_null"] <= 0.75),
        "auc_dmm_source_vs_null_G3_in_0.25_0.75": (
            paired_diag["G3"]["d_mm"]["auc_source_vs_null"] is not None
            and 0.25 <= paired_diag["G3"]["d_mm"]["auc_source_vs_null"] <= 0.75),
        "mm_paired_same_prediction_rate_ge_0.75": o_mm_pairs["all_pairs"]["paired_same_prediction_rate"] >= 0.75,
        "auc_m3_source_vs_null_G2_in_0.25_0.75": (
            paired_diag["G2"]["m3"]["auc_source_vs_null"] is not None
            and 0.25 <= paired_diag["G2"]["m3"]["auc_source_vs_null"] <= 0.75),
        "auc_m3_source_vs_null_G3_in_0.25_0.75": (
            paired_diag["G3"]["m3"]["auc_source_vs_null"] is not None
            and 0.25 <= paired_diag["G3"]["m3"]["auc_source_vs_null"] <= 0.75),
    }
    h4 = {
        "mm_geometric_accuracy_ge_0.95": o_mm_geom["geometric_2class_accuracy"] >= 0.95,
        "mm_overall_false_geometry_rate_ge_0.75": o_mm_geom["null_false_geometry_rate"] >= 0.75,
        "mm_N2_false_geometry_rate_ge_0.75": o_mm_geom["N2_false_geometry_rate"] >= 0.75,
        "mm_N3_false_geometry_rate_ge_0.75": o_mm_geom["N3_false_geometry_rate"] >= 0.75,
    }
    struct_recalls = o_struct_metrics["per_class_recall"]
    h5 = {
        "struct_4way_balanced_accuracy_ge_0.65": o_struct_metrics["balanced_accuracy"] >= 0.65,
        "struct_4way_accuracy_ge_0.60": o_struct_metrics["accuracy"] >= 0.60,
        "struct_min_class_recall_ge_0.40": all(
            struct_recalls[c] is not None and struct_recalls[c] >= 0.40 for c in CLASSES4),
        "metadata_baseline_balanced_accuracy_le_0.60": meta_metrics["balanced_accuracy"] <= 0.60,
    }
    h6 = {
        "degree_matched_pairs_eq_48": degree_matched == len(pairs),
        "non_isomorphic_certificate_pairs_eq_48": noniso == len(pairs),
        "median_edge_symdiff_fraction_ge_0.50": pooled_paired["median_edge_symdiff_fraction"] >= 0.50,
        "metadata_baseline_balanced_accuracy_le_0.60": meta_metrics["balanced_accuracy"] <= 0.60,
    }
    diagnostics = {
        "L_null_lt_source_G2_rate_ge_0.60": (
            paired_diag["G2"]["L"]["frac_null_lt_source"] >= 0.60),
        "assort_null_lt_source_G2_rate_ge_0.60": (
            paired_diag["G2"]["assort"]["frac_null_lt_source"] >= 0.60),
        "assort_null_lt_source_G3_rate_ge_0.60": (
            paired_diag["G3"]["assort"]["frac_null_lt_source"] >= 0.60),
        "mean_inter_null_lt_source_all_rate_ge_0.70": (
            (sum(1 for s, n in pairs
                 if n["features"]["mean_inter"] < s["features"]["mean_inter"]) / len(pairs)) >= 0.70),
    }

    primary_checks = {"H1_myrheim_meyer_geometry": h1, "H2_naive_metric": h2,
                      "H3_mm_m3_blind_to_matched_null": h3,
                      "H4_mm_band_rejection_fails": h4,
                      "H5_structural_observer": h5,
                      "H6_matched_control_audits": h6}
    prereg_all_checked_pass = all(all(v.values()) for v in primary_checks.values())

    evaluation = {
        "format": "w7h_evaluation_v1",
        "evaluator_start_utc": evaluator_start_utc,
        "evaluator_end_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        "preregistration_sha256": args.prereg,
        "calibration_sha256": args.calibration,
        "commitment_verification": commitment_check,
        "n_examples": len(records),
        "n_pairs": len(pairs),
        "class_counts": class_counts,
        "O_metric": {"geometric": o_metric_geom, "paired": o_metric_pairs},
        "O_MM": {"geometric": o_mm_geom, "paired": o_mm_pairs},
        "O_struct": o_struct_metrics,
        "metadata_baseline": meta_metrics,
        "matched_feature_matching": {
            "matched_feature_vector": matched_keys,
            "groups": len(pairs),
            "groups_with_identical_matched_features": degree_matched,
            "fraction_identical": degree_matched / len(pairs) if pairs else None,
            "non_isomorphic_certificate_pairs": noniso,
            "median_edge_symdiff_fraction": pooled_paired["median_edge_symdiff_fraction"],
            "conditioning_note": ("each null twin shares exact n_events, edge count, full in/out/total "
                                  "degree histograms, max in/out degree, source/sink counts and Hasse "
                                  "presentation with its Minkowski source; edge_symdiff_fraction "
                                  "quantifies how much the cover relation changed"),
        },
        "feature_distributions_by_class": dist_by_class,
        "feature_distributions_by_class_and_N": dist_by_class_N,
        "paired_diagnostics": {"by_source_class": paired_diag, "pooled": pooled_paired},
        "naive_metric_inversion_by_N": inversion,
        "hypothesis_checks": primary_checks,
        "diagnostics_checks": diagnostics,
        "prereg_all_checked_pass": prereg_all_checked_pass,
        "effective_sample_size": {
            "n_eval_examples": len(records),
            "n_source_null_pairs": len(pairs),
            "n_independent_source_seeds": len(pairs),
            "source_seeds_per_geometry_class": len(pairs) // 2,
            "n_distinct_public_dags": len(records),
            "copies_per_structure": 1,
            "paired_dependence": ("each null twin is derived from its geometric source by a "
                                  "deterministic degree- and cover-preserving rewiring and shares the "
                                  "exact global degree vector; the 96 DAGs are not 96 i.i.d. trials"),
            "note": ("Wilson intervals are i.i.d.-only/illustrative and are not sampling "
                     "uncertainty over 96 independent structures; effective independent units are "
                     "the 48 source-null pairs"),
        },
        "frozen_thresholds": {
            "metric_band": calibration["metric_band"],
            "mm_band": calibration["mm_band"],
            "struct_selected": calibration["struct_selected"],
        },
    }
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(evaluation, sort_keys=True, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
