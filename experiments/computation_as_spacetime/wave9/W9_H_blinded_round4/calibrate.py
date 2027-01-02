"""W9-H calibration: fit frozen observer centroids on the disjoint dev split.

Usage:
    python3 -I calibrate.py --out frozen_calibration.json

Uses the dev split only (never eval).  Builds dev turnover fabrics via
generator.py, computes observer feature blocks via observer.compute_features on
canonical public fabrics (identity id permutation), fits per-feature-kind
z-scored nearest-centroid models over the three primary classes {J, Q, S}, and
records all dev diagnostics/misses.  Writes frozen_calibration.json, the only
model file copied into the isolated observer sandbox.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import generator  # noqa: E402
import observer  # noqa: E402

CLASSES = ("J", "Q", "S")
ALL_CLASSES = ("J", "Q", "S", "I")
SPECS = {"untyped": "U", "census1": "C1", "motif2": "C2", "flow": "F",
         "anchor2": "A2", "anchor4": "A4", "prov": "P"}
KINDS = ("U", "C1", "C2", "F", "A2", "A4", "P")


def canonical_public_fabric(edges, sym, focus):
    preds, _ = generator.adjacency(edges)
    events = [{"id": u, "preds": list(preds[u]), "sym": sym[u]}
              for u in range(generator.N_EVENTS)]
    return {"format": generator.PUBLIC_FABRIC_FORMAT,
            "focus_id": focus, "events": events}


def build_dev_examples():
    examples = []
    for idx in range(generator.SRC_PER_SPLIT["dev"]):
        tstar = generator.tstar_for_index(idx)
        seed_text = generator.source_seed_text("dev", tstar, idx)
        base = generator.build_universe(seed_text, tstar)
        edges_j = base["edges"]
        sym_j = base["sym"]
        focus = base["focus"]
        variants = [
            ("J", edges_j, sym_j),
            ("Q", generator.swap_pair(edges_j, tstar), sym_j),
            ("S", edges_j,
             generator.value_shuffle_symbols(edges_j, sym_j, tstar, seed_text)),
            ("I", generator.random_typed_switches(edges_j, sym_j, tstar, seed_text),
             sym_j),
        ]
        for cls, edges, sym in variants:
            fabric = canonical_public_fabric(edges, sym, focus)
            feats = observer.compute_features(fabric)
            examples.append({"idx": idx, "tstar": tstar, "cls": cls,
                             "feats": feats, "edges": edges, "sym": sym,
                             "decay_level": base["decay_level"]})
    return examples


def fit_models(examples):
    models = {}
    meta = [e for e in examples if e["cls"] in CLASSES]
    for kind in KINDS:
        rows = [e["feats"][kind] for e in meta]
        d = len(rows[0])
        n = len(rows)
        mean = [sum(r[j] for r in rows) / n for j in range(d)]
        sd = []
        for j in range(d):
            var = sum((r[j] - mean[j]) ** 2 for r in rows) / n
            sd.append(var ** 0.5 if var > 1e-12 else 1.0)
        z = [[(r[j] - mean[j]) / sd[j] for j in range(d)] for r in rows]
        centroids = {}
        for c in CLASSES:
            idxs = [i for i, e in enumerate(meta) if e["cls"] == c]
            m = len(idxs)
            centroids[c] = [sum(z[i][j] for i in idxs) / m for j in range(d)]
        models[kind] = {"mean": mean, "std": sd, "centroids": centroids}
    return models


def predict(kind, feats, model):
    x = feats[kind]
    mean = model["mean"]
    sd = model["std"]
    cents = model["centroids"]
    z = [(x[j] - mean[j]) / sd[j] for j in range(len(x))]
    dist = {c: sum((z[j] - cents[c][j]) ** 2 for j in range(len(z)))
            for c in CLASSES}
    pred = min(CLASSES, key=lambda c: (dist[c], c))
    score = dist["Q"] - dist["J"]
    return pred, score


def balanced_accuracy3(examples, preds):
    recalls = {}
    for c in CLASSES:
        idxs = [i for i, e in enumerate(examples) if e["cls"] == c]
        recalls[c] = round(sum(1 for i in idxs if preds[i] == c) / len(idxs), 6)
    return round(sum(recalls.values()) / 3.0, 6), recalls


def two_class_ba(examples, preds, other):
    idx_j = [i for i, e in enumerate(examples) if e["cls"] == "J"]
    idx_o = [i for i, e in enumerate(examples) if e["cls"] == other]
    acc_j = sum(1 for i in idx_j if preds[i] == "J") / len(idx_j)
    acc_o = sum(1 for i in idx_o if preds[i] != "J") / len(idx_o)
    return round((acc_j + acc_o) / 2.0, 6)


def paired_auc(examples, scores, other):
    by = {}
    for i, e in enumerate(examples):
        by.setdefault(e["idx"], {})[e["cls"]] = scores[i]
    wins = 0.0
    tot = 0
    for idx, got in by.items():
        if "J" in got and other in got:
            a = got["J"]
            b = got[other]
            wins += 1.0 if a > b else (0.5 if a == b else 0.0)
            tot += 1
    return round(wins / tot, 6) if tot else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="frozen_calibration.json")
    args = ap.parse_args()
    examples = build_dev_examples()
    models = fit_models(examples)
    dev_diag = {"n_sources": generator.SRC_PER_SPLIT["dev"],
                "n_examples": len(examples),
                "class_counts": {c: sum(1 for e in examples if e["cls"] == c)
                                 for c in ALL_CLASSES}}
    joint = {}
    for c in ALL_CLASSES:
        rows = [e for e in examples if e["cls"] == c]
        joint[c] = {
            "joint_true": sum(1 for e in rows if e["feats"]["diag"]["joint"]),
            "n": len(rows),
            "persist_true": sum(1 for e in rows if e["feats"]["diag"]["persist"]),
            "source_anc_symbols_values": sorted(
                {tuple(e["feats"]["diag"]["source_anc_symbols"]) for e in rows}),
        }
    dev_diag["joint_by_class"] = joint
    # exact feature equality J vs Q per kind
    eq = {}
    for kind in KINDS:
        counts = {o: 0 for o in ("Q", "S", "I")}
        for idx in range(generator.SRC_PER_SPLIT["dev"]):
            group = {e["cls"]: e for e in examples if e["idx"] == idx}
            for o in ("Q", "S", "I"):
                if group["J"]["feats"][kind] == group[o]["feats"][kind]:
                    counts[o] += 1
        eq[kind] = counts
    dev_diag["exact_feature_equality_J_vs"] = eq
    # anchored depth equality J vs Q
    ad = {}
    for depth in (2, 3, 4, 5):
        same = 0
        for idx in range(generator.SRC_PER_SPLIT["dev"]):
            group = {e["cls"]: e for e in examples if e["idx"] == idx}
            tstar = group["J"]["tstar"]
            hj = generator.anchor_depth_hist(
                group["J"]["edges"], group["J"]["sym"], tstar, depth)
            hq = generator.anchor_depth_hist(
                group["Q"]["edges"], group["Q"]["sym"], tstar, depth)
            same += int(hj == hq)
        ad[str(depth)] = same
    dev_diag["anchor_depth_equal_J_Q"] = ad
    # observer dev metrics
    obs_diag = {}
    for obs_name, kind in SPECS.items():
        preds = []
        scores = []
        for e in examples:
            p, s = predict(kind, e["feats"], models[kind])
            preds.append(p)
            scores.append(s)
        ba3, rec = balanced_accuracy3(examples, preds)
        truth_agree = {}
        for c in ("J", "Q", "I"):
            idxs = [i for i, e in enumerate(examples) if e["cls"] == c]
            agree = sum(1 for i in idxs
                        if (preds[i] == "J") == examples[i]["feats"]["diag"]["joint"])
            truth_agree[c] = {"agree": agree, "n": len(idxs),
                              "rate": round(agree / len(idxs), 6)}
        obs_diag[obs_name] = {
            "feature_kind": kind,
            "three_way_ba": ba3,
            "three_way_recalls": rec,
            "two_class_ba": {o: two_class_ba(examples, preds, o)
                             for o in ("Q", "S", "I")},
            "paired_auc": {o: paired_auc(examples, scores, o)
                           for o in ("Q", "S", "I")},
            "truth_agreement": truth_agree,
        }
    dev_diag["observers"] = obs_diag
    out = {
        "format": "w9h_frozen_calibration_v1",
        "specs": SPECS,
        "models": models,
        "dev_diagnostics": dev_diag,
        "notes": ("Frozen on the disjoint dev split (24 source skeletons x 4 "
                  "derived fabrics). z-scored nearest-centroid over classes "
                  "{J,Q,S}; score = dist(Q) - dist(J). No eval data used."),
    }
    path = Path(args.out)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, sort_keys=True, indent=2)
        fh.write("\n")
    print(json.dumps({"out": str(path), "dev_diagnostics": dev_diag},
                     sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
