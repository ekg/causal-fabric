"""W11-G dev-only calibration: fit frozen observer centroids on the dev split.

Usage: python3 -I calibrate.py --out frozen_calibration.json
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import generator  # noqa: E402
import observer  # noqa: E402

OBSERVERS = {"untyped": "U", "census1": "C1", "motif2": "C2",
             "flow": "F", "ancprot": "P_anc", "prov": "P_prov"}
PRIMARY = ("C", "X", "S")


def world_from_canonical(world, salt_hex, split, ci):
    return generator.public_example(world, salt_hex, split, ci)["world"]


def median(xs):
    s = sorted(xs)
    n = len(s)
    if n == 0:
        return 0.0
    return float(s[n // 2]) if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])


def paired_auc(scores_c, scores_x):
    # P(score(C) > score(X)) with ties 0.5
    wins = 0.0
    for a, b in zip(scores_c, scores_x):
        if a > b:
            wins += 1.0
        elif a == b:
            wins += 0.5
    return wins / len(scores_c)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    dev_salt = "00112233445566778899aabbccddeeff"
    feats_by = {c: [] for c in generator.CLASSES}
    truth_by = {c: [] for c in generator.CLASSES}
    diag_by = {c: [] for c in generator.CLASSES}
    n_src = generator.SRC_PER_SPLIT["dev"]
    for src in range(n_src):
        worlds = generator.build_canonical("dev", src)
        for ci, cls in enumerate(generator.CLASSES):
            world = world_from_canonical(worlds[cls], dev_salt, "dev",
                                         src * 4 + ci)
            f = observer.compute_features(world)
            feats_by[cls].append(f)
            truth_by[cls].append(bool(worlds[cls]["truth"]))
            diag_by[cls].append(f["diag"])

    kinds = sorted(set(OBSERVERS.values()))
    models = {}
    for kind in kinds:
        allx = [f[kind] for c in PRIMARY for f in feats_by[c]]
        d = len(allx[0])
        mean = [sum(x[j] for x in allx) / len(allx) for j in range(d)]
        std = []
        for j in range(d):
            v = sum((x[j] - mean[j]) ** 2 for x in allx) / len(allx)
            std.append(max(v ** 0.5, 1e-12))
        cents = {}
        for c in PRIMARY:
            zs = [[(f[kind][j] - mean[j]) / std[j] for j in range(d)]
                  for f in feats_by[c]]
            cents[c] = [sum(z[j] for z in zs) / len(zs) for j in range(d)]
        models[kind] = {"mean": mean, "std": std, "centroids": cents}

    # dev diagnostics
    def pred(kind, f):
        m = models[kind]
        x = f[kind]
        z = [(x[j] - m["mean"][j]) / m["std"][j] for j in range(len(x))]
        dist = {c: sum((z[j] - m["centroids"][c][j]) ** 2
                       for j in range(len(z))) for c in PRIMARY}
        pp = min(PRIMARY, key=lambda c: (dist[c], c))
        return pp, dist["X"] - dist["C"]

    diagnostics = {"n_sources": n_src, "truth_rates": {},
                   "feature_equality_CX": {}, "feature_equality_CM": {},
                   "observers": {}}
    for c in generator.CLASSES:
        diagnostics["truth_rates"][c] = round(sum(truth_by[c]) / len(truth_by[c]), 6)
    for kind in kinds:
        diagnostics["feature_equality_CX"][kind] = sum(
            1 for a, b in zip(feats_by["C"], feats_by["X"]) if a[kind] == b[kind])
        diagnostics["feature_equality_CM"][kind] = sum(
            1 for a, b in zip(feats_by["C"], feats_by["M"]) if a[kind] == b[kind])
    for name, kind in OBSERVERS.items():
        preds = {c: [pred(kind, f) for f in feats_by[c]]
                 for c in generator.CLASSES}
        rec = {}
        for c in generator.CLASSES:
            rec["truth_agreement_" + c] = round(
                sum(1 for p, t in zip(preds[c], truth_by[c]) if (p[0] == "C") == t)
                / len(preds[c]), 6)
        rec["recall_C"] = round(sum(1 for p, _ in preds["C"] if p[0] == "C")
                                / len(preds["C"]), 6)
        rec["recall_X"] = round(sum(1 for p, _ in preds["X"] if p[0] == "X")
                                / len(preds["X"]), 6)
        rec["recall_S"] = round(sum(1 for p, _ in preds["S"] if p[0] == "S")
                                / len(preds["S"]), 6)
        rec["three_way_ba"] = round((rec["recall_C"] + rec["recall_X"]
                                     + rec["recall_S"]) / 3.0, 6)
        rec["paired_same_CX"] = sum(
            1 for (a, _), (b, _) in zip(preds["C"], preds["X"]) if a == b)
        rec["paired_same_CM"] = sum(
            1 for (a, _), (b, _) in zip(preds["C"], preds["M"]) if a == b)
        sc = [s for _, s in preds["C"]]
        sx = [s for _, s in preds["X"]]
        rec["paired_auc_CX"] = round(paired_auc(sc, sx), 6)
        rec["cx_ba"] = round(0.5 * (
            sum(1 for p, _ in preds["C"] if p[0] == "C") / len(preds["C"]) +
            sum(1 for p, _ in preds["X"] if p[0] == "X") / len(preds["X"])), 6)
        rec["cx_pair_same_per_source"] = rec["paired_same_CX"]
        diagnostics["observers"][name] = rec

    # 1-WL blindness diagnostic on canonical dev C vs X / M
    diagnostics["wl_pairs_distinguished_CX"] = 0
    diagnostics["wl_pairs_distinguished_CM"] = 0
    for src in range(n_src):
        worlds = generator.build_canonical("dev", src)
        c_ev = [{"id": i, "preds": e["preds"], "sym": e["sym"]}
                for i, e in enumerate(worlds["C"]["events"])]
        for cls in ("X", "M"):
            o_ev = [{"id": i, "preds": e["preds"], "sym": e["sym"]}
                    for i, e in enumerate(worlds[cls]["events"])]
            if wl_distinguishes_events(c_ev, o_ev):
                diagnostics["wl_pairs_distinguished_C" + cls] += 1

    out = {
        "format": "w11g_frozen_calibration_v1",
        "specs": OBSERVERS,
        "models": models,
        "dev_diagnostics": diagnostics,
        "dev_salt": dev_salt,
        "note": ("Dev-only calibration fit on disjoint dev split (24 sources); "
                 "feature blocks U, C1, C2, F, P_anc, P_prov; nearest centroid "
                 "over C,X,S; score = dist(X)-dist(C)."),
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, sort_keys=True, indent=1)
        fh.write("\n")
    print(json.dumps(diagnostics, sort_keys=True, indent=1))


def wl_distinguishes_events(ev_a, ev_b):
    import collections
    na, nb = len(ev_a), len(ev_b)
    n = na + nb
    preds = [[] for _ in range(n)]
    succ = [[] for _ in range(n)]
    syms = [e["sym"] for e in ev_a] + [e["sym"] for e in ev_b]
    for off, ev in ((0, ev_a), (na, ev_b)):
        for j, e in enumerate(ev):
            for p in e["preds"]:
                preds[j + off].append(p + off)
                succ[p + off].append(j + off)
    vocab = {v: i for i, v in enumerate(sorted(set(syms)))}
    col = [vocab[v] for v in syms]
    prev_hist = tuple(sorted(collections.Counter(col).items()))
    for _ in range(8):
        sig = [(col[v], tuple(sorted(col[p] for p in preds[v])),
                tuple(sorted(col[c] for c in succ[v]))) for v in range(n)]
        new_col = [0] * n
        table = {}
        for v in range(n):
            if sig[v] not in table:
                table[sig[v]] = len(table)
            new_col[v] = table[sig[v]]
        col = new_col
        hist = tuple(sorted(collections.Counter(col).items()))
        if hist[0][0] != prev_hist[0][0] or len(hist) != len(prev_hist):
            pass
        # compare colour histograms between the two graphs
        ha = tuple(sorted(collections.Counter(col[:na]).items()))
        hb = tuple(sorted(collections.Counter(col[na:]).items()))
        if ha != hb:
            return True
        if hist == prev_hist:
            break
        prev_hist = hist
    return False


if __name__ == "__main__":
    main()
