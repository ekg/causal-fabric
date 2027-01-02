"""W7-H dev-split calibration for the frozen observer rules.

Generates the disjoint dev split with a fixed non-secret dev salt, computes
the frozen W7-H features on every dev fabric, fits per-N thresholds and
nearest-centroid parameters, records dev diagnostics, and writes
frozen_calibration.json.  No eval data or eval outcome is read here.

Structural-observer feature specs are chosen among a small declared candidate
list by 2-fold (seed-parity) dev balanced accuracy; all candidate scores are
recorded in the calibration file.  Parameters are then refit on all dev data.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import generator  # noqa: E402
import observer  # noqa: E402

DEV_SALT = "0123456789abcdef0123456789abcdef"
DEV_SIZES = generator.SIZES
CLASSES = list(generator.ALL_CLASSES)

STRUCT_CANDIDATES = [
    ["d_mm", "log1p_m3", "log_L"],
    ["d_mm", "log1p_m3", "log_L", "log1p_num_diamonds_per_N"],
    ["d_mm", "log1p_m3", "log_L", "assort"],
    ["d_mm", "log1p_m3", "log_L", "log1p_num_diamonds_per_N", "assort",
     "log1p_mean_inter"],
    ["d_mm", "log_L", "log1p_num_diamonds_per_N", "assort", "log1p_m2"],
]

METADATA_SPEC = [
    "n_events", "n_sources", "n_sinks", "n_edges", "max_in_degree",
    "max_out_degree", "max_total_degree", "total_degree_mean",
    "total_degree_var", "in_degree_sq_sum", "out_degree_sq_sum",
]


def _median(vals):
    return statistics.median(vals) if vals else 0.0


def _fit_nearest_centroid(items, spec, N):
    """items: list of dicts with features and class (all at size N)."""
    X = [observer._vector(it["features"], spec) for it in items]
    d = len(X[0])
    mu = [sum(x[i] for x in X) / len(X) for i in range(d)]
    sd = []
    for i in range(d):
        var = sum((x[i] - mu[i]) ** 2 for x in X) / len(X)
        sd.append(math.sqrt(var) if var > 0 else 1.0)
    centroids = {}
    for c in CLASSES:
        pts = [observer._vector(it["features"], spec) for it in items if it["class"] == c]
        centroids[c] = [((sum(p[i] for p in pts) / len(pts)) - mu[i]) / sd[i]
                        for i in range(d)]
    return {"feature_spec": list(spec), "mu": mu, "sd": sd, "centroids": centroids}


def _predict_nc(features, params):
    return observer._nearest_centroid(features, params)


def _balanced_accuracy(true_labels, pred_labels):
    recalls = []
    for c in CLASSES:
        n_c = sum(1 for t in true_labels if t == c)
        if n_c == 0:
            continue
        recalls.append(sum(1 for t, p in zip(true_labels, pred_labels)
                           if t == c and p == c) / n_c)
    return sum(recalls) / len(recalls) if recalls else 0.0


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="frozen_calibration.json")
    args = parser.parse_args(argv)

    public_bundle, truth_bundle = generator.generate_all("dev", DEV_SALT)
    truth_by_id = truth_bundle["examples"]
    items = []
    for ex in public_bundle["examples"]:
        pid = ex["public_id"]
        tr = truth_by_id[pid]
        feats = observer.compute_features(ex["fabric"])
        items.append({
            "public_id": pid,
            "class": tr["class"],
            "kind": tr["kind"],
            "source_class": tr["source_class"],
            "pair_id": tr["pair_id"],
            "N": tr["N"],
            "seed_idx": tr["seed_idx"],
            "features": feats,
            "truth": tr,
        })

    # Per-N metric and Myrheim-Meyer anomaly bands.
    metric_band = {}
    mm_band = {}
    for N in DEV_SIZES:
        rows = [it for it in items if it["N"] == N]
        geom = [it for it in rows if it["class"] in ("G2", "G3")]
        ball = [it["features"]["ball_exp"] for it in geom]
        dmm = [it["features"]["d_mm"] for it in geom]
        b2 = [it["features"]["ball_exp"] for it in geom if it["class"] == "G2"]
        b3 = [it["features"]["ball_exp"] for it in geom if it["class"] == "G3"]
        m2 = [it["features"]["d_mm"] for it in geom if it["class"] == "G2"]
        m3 = [it["features"]["d_mm"] for it in geom if it["class"] == "G3"]
        metric_band[str(N)] = {
            "lo": min(ball), "hi": max(ball),
            "tau": 0.5 * (_median(b2) + _median(b3)),
            "g2_high": _median(b2) > _median(b3),
        }
        mm_band[str(N)] = {
            "lo": min(dmm), "hi": max(dmm),
            "tau": 0.5 * (_median(m2) + _median(m3)),
            "g2_low": _median(m2) < _median(m3),
        }

    # Structural nearest-centroid: choose feature spec by seed-parity 2-fold dev BA.
    candidate_scores = []
    for ci, spec in enumerate(STRUCT_CANDIDATES):
        true_labels = []
        pred_labels = []
        for fold in (0, 1):
            train = [it for it in items if it["seed_idx"] % 2 == fold]
            test = [it for it in items if it["seed_idx"] % 2 != fold]
            for N in DEV_SIZES:
                tr_n = [it for it in train if it["N"] == N]
                params = _fit_nearest_centroid(tr_n, spec, N)
                for it in [x for x in test if x["N"] == N]:
                    true_labels.append(it["class"])
                    pred_labels.append(_predict_nc(it["features"], params))
        ba = _balanced_accuracy(true_labels, pred_labels)
        candidate_scores.append({"candidate_index": ci, "feature_spec": list(spec),
                                 "dev_2fold_balanced_accuracy": ba})
    best = max(candidate_scores, key=lambda r: (r["dev_2fold_balanced_accuracy"],
                                                -r["candidate_index"]))
    struct_spec = best["feature_spec"]

    struct_nc = {}
    for N in DEV_SIZES:
        rows = [it for it in items if it["N"] == N]
        struct_nc[str(N)] = _fit_nearest_centroid(rows, struct_spec, N)

    # Metadata baseline nearest centroid (degree/count vector only), per N.
    metadata_nc = {
        "feature_vector_definition": list(METADATA_SPEC),
        "per_N": {},
    }
    for N in DEV_SIZES:
        rows = [it for it in items if it["N"] == N]
        metadata_nc["per_N"][str(N)] = _fit_nearest_centroid(rows, METADATA_SPEC, N)

    calibration = {
        "format": "w7h_frozen_calibration_v1",
        "dev_split_salt": DEV_SALT,
        "dev_n_examples": len(items),
        "dev_n_pairs": len(items) // 2,
        "sizes": list(DEV_SIZES),
        "classes": CLASSES,
        "metric_band": metric_band,
        "mm_band": mm_band,
        "struct_nc": struct_nc,
        "struct_candidate_scores": candidate_scores,
        "struct_selected": best,
        "metadata_nc": metadata_nc,
        "rule_summary": {
            "O_metric": ("per-N dev geometric min/max ball_exp band; outside -> NONE; "
                         "else G2 if ball_exp >= tau else G3 (tau = midpoint of dev G2/G3 medians)"),
            "O_MM": ("per-N dev geometric min/max d_mm band; outside -> NONE; "
                     "else G2 if d_mm <= tau else G3 (tau = midpoint of dev G2/G3 medians)"),
            "O_struct": ("per-N z-scored nearest centroid over selected structural feature spec; "
                         "predicts G2/G3/N2/N3"),
        },
    }

    # Dev diagnostic summary (in-sample; calibration diagnostics only).
    def preds_for(it):
        feats = it["features"]
        Nkey = str(it["N"])
        mb = metric_band[Nkey]
        v = feats["ball_exp"]
        if v < mb["lo"] or v > mb["hi"]:
            pm = "NONE"
        elif mb["g2_high"]:
            pm = "G2" if v >= mb["tau"] else "G3"
        else:
            pm = "G2" if v <= mb["tau"] else "G3"
        mm = mm_band[Nkey]
        v2 = feats["d_mm"]
        if v2 < mm["lo"] or v2 > mm["hi"]:
            pmm = "NONE"
        elif mm["g2_low"]:
            pmm = "G2" if v2 <= mm["tau"] else "G3"
        else:
            pmm = "G2" if v2 >= mm["tau"] else "G3"
        ps = _predict_nc(feats, struct_nc[Nkey])
        return pm, pmm, ps

    all_preds = [preds_for(it) for it in items]
    labels = [it["class"] for it in items]
    struct_preds = [p[2] for p in all_preds]
    dev_geom = [(it, p) for it, p in zip(items, all_preds) if it["class"] in ("G2", "G3")]
    dev_nulls = [(it, p) for it, p in zip(items, all_preds) if it["class"] in ("N2", "N3")]
    dev_summary = {
        "n_examples": len(items),
        "class_counts": {c: sum(1 for it in items if it["class"] == c) for c in CLASSES},
        "O_struct_in_sample_accuracy": (sum(1 for it, p in zip(items, all_preds)
                                            if p[2] == it["class"]) / len(items)),
        "O_struct_in_sample_balanced_accuracy": _balanced_accuracy(labels, struct_preds),
        "O_metric_geometric_accuracy": (sum(1 for it, p in dev_geom if p[0] == it["class"])
                                        / len(dev_geom)),
        "O_MM_geometric_accuracy": (sum(1 for it, p in dev_geom if p[1] == it["class"])
                                    / len(dev_geom)),
        "O_metric_null_false_geometry_rate": (sum(1 for it, p in dev_nulls
                                                  if p[0] in ("G2", "G3")) / len(dev_nulls)),
        "O_MM_null_false_geometry_rate": (sum(1 for it, p in dev_nulls
                                              if p[1] in ("G2", "G3")) / len(dev_nulls)),
        "O_metric_N2_false_geometry_rate": (sum(1 for it, p in dev_nulls
                                                if it["class"] == "N2" and p[0] in ("G2", "G3"))
                                            / sum(1 for it in items if it["class"] == "N2")),
        "O_metric_N3_false_geometry_rate": (sum(1 for it, p in dev_nulls
                                                if it["class"] == "N3" and p[0] in ("G2", "G3"))
                                            / sum(1 for it in items if it["class"] == "N3")),
        "O_MM_N2_false_geometry_rate": (sum(1 for it, p in dev_nulls
                                            if it["class"] == "N2" and p[1] in ("G2", "G3"))
                                        / sum(1 for it in items if it["class"] == "N2")),
        "O_MM_N3_false_geometry_rate": (sum(1 for it, p in dev_nulls
                                            if it["class"] == "N3" and p[1] in ("G2", "G3"))
                                        / sum(1 for it in items if it["class"] == "N3")),
        "feature_medians_by_class": {
            c: {k: _median([it["features"][k] for it in items if it["class"] == c])
                for k in ["order_frac", "d_mm", "L", "m2", "m3", "ball_exp",
                          "cone_exp", "num_diamonds", "assort"]}
            for c in CLASSES
        },
    }
    calibration["dev_summary"] = dev_summary

    # ---- dev paired / diagnostic summary matching the evaluator's checks ----
    def auc(pos, neg):
        if not pos or not neg:
            return None
        w = 0.0
        for a in pos:
            for b in neg:
                if a > b:
                    w += 1.0
                elif a == b:
                    w += 0.5
        return w / (len(pos) * len(neg))

    by_pid = {it["public_id"]: it for it in items}
    pred_by_pid = {it["public_id"]: p for it, p in zip(items, all_preds)}
    pairs = []
    seen = set()
    for it in items:
        if it["pair_id"] in seen:
            continue
        seen.add(it["pair_id"])
        src = None
        nul = None
        for other in items:
            if other["pair_id"] == it["pair_id"]:
                if other["kind"] == "source":
                    src = other
                else:
                    nul = other
        pairs.append((src, nul))
    assert all(s is not None and n is not None for s, n in pairs)

    paired = {}
    for src_class in ("G2", "G3"):
        ps = [(s, n) for s, n in pairs if s["class"] == src_class]
        row = {"n_pairs": len(ps)}
        for feat in ["d_mm", "order_frac", "L", "m2", "m3", "ball_exp", "cone_exp",
                     "assort", "mean_inter", "num_diamonds"]:
            sv = [s["features"][feat] for s, n in ps]
            nv = [n["features"][feat] for s, n in ps]
            diffs = [n["features"][feat] - s["features"][feat] for s, n in ps]
            row[feat] = {
                "median_source": _median(sv),
                "median_null": _median(nv),
                "median_diff_null_minus_source": _median(diffs),
                "frac_null_lt_source": sum(1 for d in diffs if d < 0) / len(diffs),
                "frac_null_gt_source": sum(1 for d in diffs if d > 0) / len(diffs),
                "auc_source_vs_null": auc(sv, nv),
            }
        row["metric_paired_same_pred_rate"] = sum(
            1 for s, n in ps
            if pred_by_pid[s["public_id"]][0] == pred_by_pid[n["public_id"]][0]
        ) / len(ps)
        row["metric_null_pred_source_rate"] = sum(
            1 for s, n in ps
            if pred_by_pid[n["public_id"]][0] == s["class"]
        ) / len(ps)
        row["mm_paired_same_pred_rate"] = sum(
            1 for s, n in ps
            if pred_by_pid[s["public_id"]][1] == pred_by_pid[n["public_id"]][1]
        ) / len(ps)
        row["mm_null_pred_source_rate"] = sum(
            1 for s, n in ps
            if pred_by_pid[n["public_id"]][1] == s["class"]
        ) / len(ps)
        paired[src_class] = row

    all_pairs = pairs
    all_ball_diffs = [n["features"]["ball_exp"] - s["features"]["ball_exp"]
                      for s, n in all_pairs]
    all_dmm_diffs = [n["features"]["d_mm"] - s["features"]["d_mm"]
                     for s, n in all_pairs]
    all_m3_diffs = [n["features"]["m3"] - s["features"]["m3"]
                    for s, n in all_pairs]
    edge_sym = [n["truth"]["edge_symdiff_fraction"] for s, n in all_pairs]
    noniso = 0
    degree_matches = 0
    for s, n in all_pairs:
        sf = s["features"]
        nf = n["features"]
        vec_keys = [
            ("n_events", "n_events"), ("n_sources", "n_sources"),
            ("n_sinks", "n_sinks"), ("n_edges", "n_edges"),
            ("in_degree_hist", "in_degree_hist"),
            ("out_degree_hist", "out_degree_hist"),
            ("total_degree_hist", "total_degree_hist"),
            ("max_in_degree", "max_in_degree"),
            ("max_out_degree", "max_out_degree"),
        ]
        same = all(sf[a] == nf[b] for a, b in vec_keys)
        if same:
            degree_matches += 1
        inv = ["order_frac", "L", "m2", "m3"]
        if any(abs(sf[k] - nf[k]) > 1e-12 for k in inv):
            noniso += 1

    # metadata baseline 2-fold dev BA
    meta_true = []
    meta_pred = []
    for fold in (0, 1):
        train = [it for it in items if it["seed_idx"] % 2 == fold]
        test = [it for it in items if it["seed_idx"] % 2 != fold]
        for N in DEV_SIZES:
            tr_n = [it for it in train if it["N"] == N]
            params = _fit_nearest_centroid(tr_n, METADATA_SPEC, N)
            for it in [x for x in test if x["N"] == N]:
                meta_true.append(it["class"])
                meta_pred.append(_predict_nc(it["features"], params))

    # 2-fold struct recalls
    struct_true = []
    struct_pred2 = []
    for fold in (0, 1):
        train = [it for it in items if it["seed_idx"] % 2 == fold]
        test = [it for it in items if it["seed_idx"] % 2 != fold]
        for N in DEV_SIZES:
            tr_n = [it for it in train if it["N"] == N]
            params = _fit_nearest_centroid(tr_n, struct_spec, N)
            for it in [x for x in test if x["N"] == N]:
                struct_true.append(it["class"])
                struct_pred2.append(_predict_nc(it["features"], params))

    calibration["dev_paired_diagnostics"] = {
        "n_pairs": len(all_pairs),
        "paired_by_source_class": paired,
        "all_pairs_median_abs_ball_shift": _median([abs(d) for d in all_ball_diffs]),
        "all_pairs_median_ball_shift": _median(all_ball_diffs),
        "all_pairs_median_abs_dmm_shift": _median([abs(d) for d in all_dmm_diffs]),
        "all_pairs_median_dmm_shift": _median(all_dmm_diffs),
        "all_pairs_frac_dmm_null_lt_source": sum(1 for d in all_dmm_diffs if d < 0) / len(all_dmm_diffs),
        "all_pairs_median_m3_shift": _median(all_m3_diffs),
        "all_pairs_frac_m3_null_gt_source": sum(1 for d in all_m3_diffs if d > 0) / len(all_m3_diffs),
        "median_edge_symdiff_fraction": _median(edge_sym),
        "degree_matched_pairs": degree_matches,
        "non_isomorphic_certificate_pairs": noniso,
        "metadata_baseline_2fold_balanced_accuracy": _balanced_accuracy(meta_true, meta_pred),
        "struct_2fold_recalls": {
            c: sum(1 for t, p in zip(struct_true, struct_pred2) if t == c and p == c)
               / max(1, sum(1 for t in struct_true if t == c))
            for c in CLASSES
        },
        "struct_2fold_balanced_accuracy": _balanced_accuracy(struct_true, struct_pred2),
    }

    out_path = Path(args.out)
    out_path.write_text(json.dumps(calibration, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"selected": best, "candidates": candidate_scores,
                      "dev_summary": dev_summary}, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
