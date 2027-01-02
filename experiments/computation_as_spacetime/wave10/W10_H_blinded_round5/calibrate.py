"""W10-H calibration: fit frozen observer centroids on the disjoint dev split.

Usage:
    python3 -I calibrate.py --out frozen_calibration.json

Uses the dev split only (never eval).  Builds dev turnover-assembly fabrics via
generator.py, computes observer feature blocks via observer.compute_features on
canonical public fabrics (identity id permutation), fits per-feature-kind
z-scored nearest-centroid models over the three primary classes {C, X, D}, and
records all dev diagnostics.  Writes frozen_calibration.json, the only model
file copied into the isolated observer sandbox.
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

CLASSES = ("C", "X", "D")
ALL_CLASSES = ("C", "X", "D", "M")
KINDS = ("U", "C1", "C2", "F", "A", "P_anc", "T_turn")
SPECS = {"untyped": "U", "census1": "C1", "motif2": "C2", "flow": "F",
         "anchor": "A", "ancprot": "P_anc", "turn": "T_turn"}


def canonical_public_fabric(edges, sym, focus, n):
    preds, _ = generator.adjacency(edges, n)
    events = [{"id": u, "preds": list(preds[u]), "sym": sym[u]}
              for u in range(n)]
    return {"format": generator.PUBLIC_FABRIC_FORMAT,
            "focus_id": focus, "events": events}


def build_dev_examples():
    examples = []
    for idx in range(generator.SRC_PER_SPLIT["dev"]):
        tail_len = generator.tail_len_for_index(idx)
        seed_text = generator.source_seed_text("dev", idx)
        base = generator.build_universe(seed_text, tail_len)
        n = base["n"]
        sym = base["sym"]
        e_c = base["edges"]
        e_x = generator.class_X_edges(base)
        e_m = generator.class_M_edges(base, seed_text)
        s_d = generator.class_D_symbols(base, seed_text)
        variants = [
            ("C", e_c, sym, True),
            ("X", e_x, sym, generator.truth_predicate(e_x, sym, generator.FOCUS, n)),
            ("D", e_c, s_d, generator.truth_predicate(e_c, s_d, generator.FOCUS, n)),
            ("M", e_m, sym, generator.truth_predicate(e_m, sym, generator.FOCUS, n)),
        ]
        for cls, edges, sy, tr in variants:
            fabric = canonical_public_fabric(edges, sy, generator.FOCUS, n)
            feats = observer.compute_features(fabric)
            examples.append({"idx": idx, "tail_len": tail_len, "cls": cls,
                             "feats": feats, "truth": bool(tr)})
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
    score = dist["X"] - dist["C"]
    return pred, score


def ba3(examples, preds):
    recalls = {}
    for c in CLASSES:
        idxs = [i for i, e in enumerate(examples) if e["cls"] == c]
        recalls[c] = round(sum(1 for i in idxs if preds[i] == c) / len(idxs), 6)
    return round(sum(recalls.values()) / 3.0, 6), recalls


def ba2(examples, preds, other):
    idx_c = [i for i, e in enumerate(examples) if e["cls"] == "C"]
    idx_o = [i for i, e in enumerate(examples) if e["cls"] == other]
    acc_c = sum(1 for i in idx_c if preds[i] == "C") / len(idx_c)
    acc_o = sum(1 for i in idx_o if preds[i] != "C") / len(idx_o)
    return round((acc_c + acc_o) / 2.0, 6)


def paired_auc(scores_by_example, other):
    by = {}
    for i, e in enumerate(scores_by_example):
        if e["cls"] in ("C", other):
            by.setdefault(e["idx"], {})[e["cls"]] = scores_by_example[i]["score"]
    vals = []
    for idx in sorted(by):
        d = by[idx]
        if "C" in d and other in d:
            if d["C"] > d[other]:
                vals.append(1.0)
            elif d["C"] == d[other]:
                vals.append(0.5)
            else:
                vals.append(0.0)
    return round(sum(vals) / len(vals), 6)


def paired_same(examples, preds, other):
    by = {}
    for i, e in enumerate(examples):
        if e["cls"] in ("C", other):
            by.setdefault(e["idx"], {})[e["cls"]] = preds[i]
    same = sum(1 for idx in by if by[idx]["C"] == by[idx][other])
    return same, len(by)


def truth_agreement(examples, preds, cls_set):
    idxs = [i for i, e in enumerate(examples) if e["cls"] in cls_set]
    ok = sum(1 for i in idxs if (preds[i] == "C") == examples[i]["truth"])
    return round(ok / len(idxs), 6), ok, len(idxs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    examples = build_dev_examples()
    models = fit_models(examples)

    # exact feature equality diagnostics
    eq = {}
    for kind in KINDS:
        by = {}
        for e in examples:
            by.setdefault(e["idx"], {})[e["cls"]] = e["feats"][kind]
        eq[kind] = {
            "C_eq_X": sum(1 for i in by if by[i]["C"] == by[i]["X"]),
            "C_eq_M": sum(1 for i in by if by[i]["C"] == by[i]["M"]),
        }
    n_src = len({e["idx"] for e in examples})

    diag = {
        "n_examples": len(examples),
        "n_sources": n_src,
        "truth_rates": {},
        "feature_equal_counts": eq,
        "observers": {},
    }
    for c in ALL_CLASSES:
        idxs = [e for e in examples if e["cls"] == c]
        diag["truth_rates"][c] = round(sum(1 for e in idxs if e["truth"]) / len(idxs), 6)

    for obs_name, kind in SPECS.items():
        preds = []
        sc = []
        for e in examples:
            p, s = predict(kind, e["feats"], models[kind])
            preds.append(p)
            sc.append({"idx": e["idx"], "cls": e["cls"], "score": s})
        b3, rec = ba3(examples, preds)
        same_cx, n_cx = paired_same(examples, preds, "X")
        t_c, ok_c, n_c = truth_agreement(examples, preds, {"C"})
        t_x, ok_x, n_x = truth_agreement(examples, preds, {"X"})
        t_d, ok_d, n_d = truth_agreement(examples, preds, {"D"})
        t_m, ok_m, n_m = truth_agreement(examples, preds, {"M"})
        diag["observers"][obs_name] = {
            "three_way_ba": b3, "recalls": rec,
            "ba_C_X": ba2(examples, preds, "X"),
            "ba_C_D": ba2(examples, preds, "D"),
            "ba_C_M": ba2(examples, preds, "M"),
            "auc_C_X": paired_auc(sc, "X"),
            "auc_C_D": paired_auc(sc, "D"),
            "auc_C_M": paired_auc(sc, "M"),
            "paired_same_C_X": f"{same_cx}/{n_cx}",
            "agree_C": t_c, "agree_X": t_x, "agree_D": t_d, "agree_M": t_m,
        }
    out = {
        "format": "w10h_frozen_calibration_v1",
        "lane": "W10-H",
        "dev_diagnostics": diag,
        "specs": SPECS,
        "models": models,
    }
    Path(args.out).write_text(json.dumps(out, sort_keys=True, indent=1) + "\n",
                              encoding="utf-8")
    print(json.dumps(diag, sort_keys=True, indent=1))


if __name__ == "__main__":
    main()
