"""Frozen evaluator and visualizer for C4 Round-2 blinded homogeneous discovery.

Verifies commitments/reveal, scores all preregistered targets, hypotheses, nulls,
matched controls, canonical ambiguity, measurement sensitivity, retains exact
witness trajectories for every query and null world, and writes accessible SVGs
with hash-checked metadata.  Never edits world/prediction inputs.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import html
import json
import math
from pathlib import Path
import sys
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import world as W

DATA = HERE / "data"
PUBLIC = DATA / "public"
HIDDEN = DATA / "hidden"
REVEALED = DATA / "revealed"
PRED = DATA / "predictions"
VIS = DATA / "visualizations"
HORIZONS = [1, 2, 3]
TARGETS = W.TARGET_NAMES
PRIMARY_TARGET = "DYN"
PRIMARY_HORIZON = 2


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path) -> Any:
    return json.loads(path.read_text())


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")


# ---------------------------------------------------------------------------
# Scoring helpers
# ---------------------------------------------------------------------------

def score_binary(ids: Sequence[str], preds: Dict[str, Any], truth: Dict[str, bool]) -> Dict[str, Any]:
    tp = fp = tn = fn = abstain = 0
    for wid in ids:
        p = preds.get(wid)
        y = bool(truth[wid])
        if p is None:
            abstain += 1
        elif bool(p) and y:
            tp += 1
        elif bool(p) and not y:
            fp += 1
        elif (not bool(p)) and y:
            fn += 1
        else:
            tn += 1
    scored = tp + fp + tn + fn
    total = scored + abstain
    accuracy = (tp + tn) / scored if scored else None
    rec_pos = tp / (tp + fn) if (tp + fn) else None
    rec_neg = tn / (tn + fp) if (tn + fp) else None
    if rec_pos is not None and rec_neg is not None:
        balanced = (rec_pos + rec_neg) / 2.0
    elif rec_pos is not None:
        balanced = rec_pos
    elif rec_neg is not None:
        balanced = rec_neg
    else:
        balanced = None
    return {
        "total": total,
        "scored": scored,
        "abstain": abstain,
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "accuracy": accuracy,
        "balanced_accuracy": balanced,
        "recall_positive": rec_pos,
        "recall_negative": rec_neg,
    }


def majority_preds(ids: Sequence[str], label: Any) -> Dict[str, Any]:
    return {wid: label for wid in ids}


def mean(vals: Sequence[float]) -> Optional[float]:
    return sum(vals) / len(vals) if vals else None


def fmt(x: Any) -> str:
    if isinstance(x, float):
        return f"{x:.6f}"
    return str(x)


# ---------------------------------------------------------------------------
# SVG helpers
# ---------------------------------------------------------------------------

def svg_header(width: int, height: int, title: str, desc: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">\n'
        f'<title id="title">{html.escape(title)}</title>\n'
        f'<desc id="desc">{html.escape(desc)}</desc>\n'
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff"/>\n'
    )


def bar_chart_svg(path: Path, title: str, desc: str, categories: Sequence[str],
                  series: Sequence[Dict[str, Any]], y_label: str = "value") -> Dict[str, Any]:
    """Simple grouped bar chart; series = [{name, values, color}]."""
    width, height = 980, 520
    left, right, top, bottom = 80, 30, 70, 130
    plot_w = width - left - right
    plot_h = height - top - bottom
    all_vals = [v for s in series for v in s["values"] if v is not None]
    ymax = max([1.0] + [float(v) for v in all_vals])
    # round up for readability
    if ymax <= 1.0:
        ymax = 1.0
    else:
        ymax = math.ceil(ymax * 1.1)
    ncat = max(1, len(categories))
    group_w = plot_w / ncat
    nser = max(1, len(series))
    bar_w = min(36.0, max(6.0, group_w * 0.72 / nser))
    out = [svg_header(width, height, title, desc)]
    out.append(f'<text x="{width/2}" y="30" text-anchor="middle" font-family="sans-serif" font-size="18" font-weight="bold">{html.escape(title)}</text>\n')
    # axes
    out.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top+plot_h}" stroke="#333"/>\n')
    out.append(f'<line x1="{left}" y1="{top+plot_h}" x2="{left+plot_w}" y2="{top+plot_h}" stroke="#333"/>\n')
    # y ticks
    for k in range(5):
        val = ymax * k / 4
        y = top + plot_h - (val / ymax) * plot_h
        out.append(f'<line x1="{left-5}" y1="{y:.1f}" x2="{left}" y2="{y:.1f}" stroke="#333"/>\n')
        lab = str(int(round(val))) if abs(val - round(val)) < 1e-9 else f"{val:.2f}"
        out.append(f'<text x="{left-10}" y="{y+4:.1f}" text-anchor="end" font-family="sans-serif" font-size="11">{html.escape(lab)}</text>\n')
    out.append(f'<text x="18" y="{top+plot_h/2}" text-anchor="middle" font-family="sans-serif" font-size="12" transform="rotate(-90 18 {top+plot_h/2})">{html.escape(y_label)}</text>\n')
    # bars
    for ci, cat in enumerate(categories):
        gx = left + ci * group_w + group_w * 0.14
        total_bw = bar_w * nser
        start_x = left + ci * group_w + (group_w - total_bw) / 2.0
        for si, s in enumerate(series):
            v = s["values"][ci]
            if v is None:
                continue
            v = float(v)
            h = (v / ymax) * plot_h
            x = start_x + si * bar_w
            y = top + plot_h - h
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{h:.1f}" fill="{s.get("color", "#4c78a8")}"><title>{html.escape(cat)}: {html.escape(s["name"])}={fmt(v)}</title></rect>\n')
            if v > 0:
                out.append(f'<text x="{x+bar_w/2:.1f}" y="{y-3:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9">{fmt(v)}</text>\n')
        # category label (wrap/shorten)
        lx = left + ci * group_w + group_w / 2
        ly = top + plot_h + 16
        short = cat if len(cat) <= 16 else cat[:15] + "…"
        out.append(f'<text x="{lx:.1f}" y="{ly}" text-anchor="middle" font-family="sans-serif" font-size="10">{html.escape(short)}<title>{html.escape(cat)}</title></text>\n')
    # legend
    lx = left
    ly = height - 60
    for si, s in enumerate(series):
        x = lx + si * 190
        out.append(f'<rect x="{x}" y="{ly}" width="14" height="14" fill="{s.get("color", "#4c78a8")}"/>\n')
        out.append(f'<text x="{x+20}" y="{ly+12}" font-family="sans-serif" font-size="12">{html.escape(s["name"])}</text>\n')
    out.append('</svg>\n')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(out))
    return {"file": path.name, "title": title, "desc": desc, "categories": list(categories),
            "series_names": [s["name"] for s in series], "role": "img", "y_label": y_label}


def line_chart_svg(path: Path, title: str, desc: str, lines: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Line chart of active fraction over event steps; lines=[{label, xs, ys, color}]."""
    width, height = 980, 560
    left, right, top, bottom = 80, 30, 70, 190
    plot_w = width - left - right
    plot_h = height - top - bottom
    max_x = max([1] + [max(line["xs"]) if line["xs"] else 0 for line in lines])
    out = [svg_header(width, height, title, desc)]
    out.append(f'<text x="{width/2}" y="30" text-anchor="middle" font-family="sans-serif" font-size="18" font-weight="bold">{html.escape(title)}</text>\n')
    out.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top+plot_h}" stroke="#333"/>\n')
    out.append(f'<line x1="{left}" y1="{top+plot_h}" x2="{left+plot_w}" y2="{top+plot_h}" stroke="#333"/>\n')
    for k in range(5):
        val = k / 4
        y = top + plot_h - val * plot_h
        out.append(f'<line x1="{left-5}" y1="{y:.1f}" x2="{left}" y2="{y:.1f}" stroke="#333"/>\n')
        out.append(f'<text x="{left-10}" y="{y+4:.1f}" text-anchor="end" font-family="sans-serif" font-size="11">{val:.2f}</text>\n')
    out.append(f'<text x="18" y="{top+plot_h/2}" text-anchor="middle" font-family="sans-serif" font-size="12" transform="rotate(-90 18 {top+plot_h/2})">active-site fraction</text>\n')
    for tick in range(0, max_x + 1):
        x = left + (tick / max_x) * plot_w if max_x else left
        out.append(f'<line x1="{x:.1f}" y1="{top+plot_h}" x2="{x:.1f}" y2="{top+plot_h+4}" stroke="#333"/>\n')
        if tick % max(1, math.ceil(max_x / 12)) == 0:
            out.append(f'<text x="{x:.1f}" y="{top+plot_h+18}" text-anchor="middle" font-family="sans-serif" font-size="10">{tick}</text>\n')
    out.append(f'<text x="{left+plot_w/2}" y="{top+plot_h+40}" text-anchor="middle" font-family="sans-serif" font-size="12">event step in retained trajectory</text>\n')
    for i, line in enumerate(lines):
        xs, ys = line["xs"], line["ys"]
        if not xs:
            continue
        pts = []
        for x, y in zip(xs, ys):
            px = left + (x / max_x) * plot_w if max_x else left
            py = top + plot_h - y * plot_h
            pts.append(f"{px:.1f},{py:.1f}")
        color = line.get("color", "#4c78a8")
        out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="2.5"/>\n')
        for x, y in zip(xs, ys):
            px = left + (x / max_x) * plot_w if max_x else left
            py = top + plot_h - y * plot_h
            out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.6" fill="{color}"><title>{html.escape(line["label"])} step {x}: {y:.3f}</title></circle>\n')
        # legend
        lx = left
        ly = height - 120 + i * 17
        if ly > height - 15:
            break
        out.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+24}" y2="{ly}" stroke="{color}" stroke-width="2.5"/>\n')
        out.append(f'<text x="{lx+30}" y="{ly+4}" font-family="sans-serif" font-size="11">{html.escape(line["label"])}</text>\n')
    out.append('</svg>\n')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(out))
    return {"file": path.name, "title": title, "desc": desc,
            "series_names": [line["label"] for line in lines], "role": "img"}


# ---------------------------------------------------------------------------
# Reconstruct models from hidden specs
# ---------------------------------------------------------------------------

def model_from_hidden_spec(h: Dict[str, Any]) -> W.WorldModel:
    K = W.deserialize_kernel(h["kernel"])
    return W.WorldModel(int(h["n"]), [tuple(e) for e in h["edges_by_action"]], int(h["initial_state"]), K)


# ---------------------------------------------------------------------------
# Main evaluation
# ---------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-vis", action="store_true", help="only verify visualization metadata/hashes")
    args = ap.parse_args()
    if args.check_vis:
        check_visualizations()
        return

    # -- hash/reveal verification ------------------------------------------
    reveal_path = DATA / "reveal_log.json"
    if not reveal_path.exists():
        raise SystemExit("reveal_log.json missing; run reveal.py after observer commitment")
    reveal = load_json(reveal_path)
    for L in HORIZONS:
        commit_path = PRED / f"L{L}" / "commitment.json"
        pred_path = PRED / f"L{L}" / "predictions.json"
        commit = load_json(commit_path)
        if sha256_file(pred_path) != commit["predictions_sha256"]:
            raise SystemExit(f"prediction hash mismatch at L{L}")
        for f in commit["public_files_read"]:
            if sha256_file(PUBLIC / f"L{L}" / f["path"]) != f["sha256"]:
                raise SystemExit(f"public file changed at L{L}: {f['path']}")
        if sha256_file(commit_path) != next(c["commitment_sha256"] for c in reveal["horizon_commitment_checks"] if c["horizon"] == L):
            raise SystemExit(f"commitment hash mismatch vs reveal log L{L}")
    for rel, h in reveal["revealed_file_hashes"].items():
        if sha256_file(DATA / rel) != h:
            raise SystemExit(f"revealed file hash mismatch: {rel}")
    q_truth_list = load_json(REVEALED / "queries_truth.json")["worlds"]
    n_truth_list = load_json(REVEALED / "nulls_truth.json")["worlds"]
    train_meta = load_json(REVEALED / "train_metadata.json")["worlds"]
    q_meta = {w["id"]: w for w in q_truth_list}
    n_meta = {w["id"]: w for w in n_truth_list}
    train_truth = {w["id"]: w["truth"] for w in train_meta}
    q_ids = sorted(q_meta.keys())
    n_ids = sorted(n_meta.keys())
    q_truth = {wid: {t: bool(q_meta[wid]["truth"][t]) for t in TARGETS} for wid in q_ids}
    n_truth = {wid: {t: bool(n_meta[wid]["truth"][t]) for t in TARGETS} for wid in n_ids}

    # targeted truth dicts
    def tdict(truth_map, t):
        return {wid: truth_map[wid][t] for wid in truth_map}

    # load predictions
    preds_by_h = {}
    for L in HORIZONS:
        preds_by_h[L] = load_json(PRED / f"L{L}" / "predictions.json")

    # -- observer scores ----------------------------------------------------
    observer_scores: Dict[str, Any] = {}
    for L in HORIZONS:
        pred = preds_by_h[L]
        observer_scores[str(L)] = {}
        for t in TARGETS:
            tp = pred["targets"][t]
            qpreds = {wid: tp["query_predictions"][wid]["label"] for wid in q_ids}
            scores = score_binary(q_ids, qpreds, tdict(q_truth, t))
            maj_label = tp["majority"]["label"]
            maj_scores = score_binary(q_ids, majority_preds(q_ids, maj_label), tdict(q_truth, t))
            stump_preds = {wid: tp["stump_query_predictions"][wid]["label"] for wid in q_ids}
            stump_scores = score_binary(q_ids, stump_preds, tdict(q_truth, t))
            shuffle_acc = []
            shuffle_bal = []
            for sp in tp["label_shuffle_query_predictions"]:
                s = score_binary(q_ids, {wid: sp[wid] for wid in q_ids}, tdict(q_truth, t))
                shuffle_acc.append(s["accuracy"])
                shuffle_bal.append(s["balanced_accuracy"])
            shuffle_acc_f = [x for x in shuffle_acc if x is not None]
            shuffle_bal_f = [x for x in shuffle_bal if x is not None]
            observer_scores[str(L)][t] = {
                "tree": scores,
                "majority": {"label": maj_label, "scores": maj_scores},
                "best_stump": stump_scores,
                "label_shuffle_null": {
                    "n_permutations": len(tp["label_shuffle_query_predictions"]),
                    "accuracy_values": shuffle_acc,
                    "balanced_accuracy_values": shuffle_bal,
                    "accuracy_mean": mean(shuffle_acc_f),
                    "accuracy_min": min(shuffle_acc_f) if shuffle_acc_f else None,
                    "accuracy_max": max(shuffle_acc_f) if shuffle_acc_f else None,
                    "balanced_accuracy_mean": mean(shuffle_bal_f),
                    "balanced_accuracy_min": min(shuffle_bal_f) if shuffle_bal_f else None,
                    "balanced_accuracy_max": max(shuffle_bal_f) if shuffle_bal_f else None,
                },
                "active_heuristic": score_binary(
                    q_ids,
                    {wid: pred["active_heuristic"][wid] for wid in q_ids},
                    tdict(q_truth, t),
                ) if t == "ACTIVE" else None,
            }

    # -- primary H1 decision ------------------------------------------------
    L = PRIMARY_HORIZON
    sc_primary = observer_scores[str(L)][PRIMARY_TARGET]["tree"]
    maj_primary = observer_scores[str(L)][PRIMARY_TARGET]["majority"]["scores"]
    n_pos = sum(1 for wid in q_ids if q_truth[wid][PRIMARY_TARGET])
    n_neg = len(q_ids) - n_pos
    h1_status = "abstain"
    h1_rule = "requires at least 10 positives and 10 negatives"
    if n_pos >= 10 and n_neg >= 10 and sc_primary["accuracy"] is not None and maj_primary["accuracy"] is not None:
        pass_cond = (sc_primary["accuracy"] >= maj_primary["accuracy"] + 0.10 and
                     sc_primary["balanced_accuracy"] is not None and
                     sc_primary["balanced_accuracy"] >= 0.60)
        h1_status = "pass" if pass_cond else "fail"
        h1_rule = "accuracy >= majority+0.10 AND balanced_accuracy >= 0.60"
    primary_H1 = {
        "target": PRIMARY_TARGET,
        "horizon": L,
        "status": h1_status,
        "rule": h1_rule,
        "query_counts": {"n_total": len(q_ids), "n_pos": n_pos, "n_neg": n_neg},
        "tree_scores": sc_primary,
        "majority_scores": maj_primary,
        "accuracy_margin_over_majority": (sc_primary["accuracy"] - maj_primary["accuracy"])
        if sc_primary["accuracy"] is not None and maj_primary["accuracy"] is not None else None,
    }

    # -- axis / family / n / IC breakdowns at L2 ---------------------------
    def group_breakdown(group_key_fn, ids=None) -> Dict[str, Dict[str, Any]]:
        ids = q_ids if ids is None else ids
        groups: Dict[str, List[str]] = defaultdict(list)
        for wid in ids:
            groups[group_key_fn(q_meta[wid])].append(wid)
        out = {}
        pred = preds_by_h[PRIMARY_HORIZON]["targets"][PRIMARY_TARGET]
        qpreds_all = {wid: pred["query_predictions"][wid]["label"] for wid in q_ids}
        for g, gids in sorted(groups.items()):
            s_tree = score_binary(gids, qpreds_all, tdict(q_truth, PRIMARY_TARGET))
            s_maj = score_binary(gids, majority_preds(gids, pred["majority"]["label"]), tdict(q_truth, PRIMARY_TARGET))
            out[g] = {
                "n": len(gids),
                "truth_positive": sum(1 for wid in gids if q_truth[wid][PRIMARY_TARGET]),
                "tree": s_tree,
                "majority_accuracy": s_maj["accuracy"],
            }
        return out

    axis_scores = group_breakdown(lambda m: m["axis"])
    rule_scores = group_breakdown(lambda m: m["rule_name"])
    topology_scores = group_breakdown(lambda m: m["topology"])
    n_scores = group_breakdown(lambda m: str(m["n"]))
    ic_scores = group_breakdown(lambda m: m["ic"])

    h2_supported = False
    h2_detail = {}
    if all(k in axis_scores for k in ("A_rule_shift", "B_topology_shift", "C_both_shift")):
        a_acc = axis_scores["A_rule_shift"]["tree"]["accuracy"]
        b_acc = axis_scores["B_topology_shift"]["tree"]["accuracy"]
        c_acc = axis_scores["C_both_shift"]["tree"]["accuracy"]
        h2_detail = {"A_rule_shift_accuracy": a_acc, "B_topology_shift_accuracy": b_acc,
                     "C_both_shift_accuracy": c_acc}
        if a_acc is not None and b_acc is not None and c_acc is not None:
            h2_supported = (b_acc >= a_acc) and (c_acc <= min(a_acc, b_acc))
    h2 = {"hypothesis": "B_topology_shift accuracy >= A_rule_shift accuracy; C_both_shift <= min(A,B)", "supported": h2_supported, "detail": h2_detail}

    # -- null truth and null model scoring ----------------------------------
    null_summary = {}
    matched_summary = {}
    null_scores_by_h = {}
    matched_truth = {"random_reset": {}, "static_identity": {}}
    matched_pred = {"random_reset": {}, "static_identity": {}}
    # query -> kind -> null id
    q_to_null = {wid: {} for wid in q_ids}
    for nid in n_ids:
        m = n_meta[nid]
        q_to_null[m["matched_query_id"]][m["control_kind"]] = nid
    # verify matched resources
    matched_checks = {"pairs_checked": 0, "n_matched": 0, "action_count_matched": 0,
                      "edges_matched": 0, "initial_state_matched": 0}
    for nid in n_ids:
        nm = n_meta[nid]
        qm = q_meta[nm["matched_query_id"]]
        matched_checks["pairs_checked"] += 1
        ns, qs = nm["spec"], qm["spec"]
        if int(ns["n"]) == int(qs["n"]):
            matched_checks["n_matched"] += 1
        if int(ns["action_count"]) == int(qs["action_count"]):
            matched_checks["action_count_matched"] += 1
        if [list(e) for e in ns["edges_by_action"]] == [list(e) for e in qs["edges_by_action"]]:
            matched_checks["edges_matched"] += 1
        if int(ns["initial_state"]) == int(qs["initial_state"]):
            matched_checks["initial_state_matched"] += 1

    for kind in ("random_reset", "static_identity"):
        kids = [nid for nid in n_ids if n_meta[nid]["control_kind"] == kind]
        null_summary[kind] = {
            "n": len(kids),
            "target_positive_counts": {t: sum(1 for nid in kids if n_truth[nid][t]) for t in TARGETS},
            "target_positive_fractions": {t: (sum(1 for nid in kids if n_truth[nid][t]) / len(kids)) if kids else None for t in TARGETS},
        }
    # static FROZEN by matched IC
    static_frozen_by_ic = {"allzero": {"n": 0, "frozen_true": 0}, "one_active": {"n": 0, "frozen_true": 0}}
    for nid in n_ids:
        if n_meta[nid]["control_kind"] == "static_identity":
            ic = q_meta[n_meta[nid]["matched_query_id"]]["ic"]
            static_frozen_by_ic[ic]["n"] += 1
            if n_truth[nid]["FROZEN"]:
                static_frozen_by_ic[ic]["frozen_true"] += 1
    # null observer scores per horizon and kind
    for L in HORIZONS:
        pred = preds_by_h[L]
        null_scores_by_h[str(L)] = {}
        for kind in ("random_reset", "static_identity"):
            kids = [nid for nid in n_ids if n_meta[nid]["control_kind"] == kind]
            null_scores_by_h[str(L)][kind] = {}
            for t in TARGETS:
                npreds = {nid: pred["targets"][t]["null_predictions"][nid]["label"] for nid in kids}
                null_scores_by_h[str(L)][kind][t] = score_binary(kids, npreds, tdict(n_truth, t))
    # matched paired truth/pred at L2 for DYN and all targets counts
    for kind in ("random_reset", "static_identity"):
        for t in TARGETS:
            counts = defaultdict(int)
            for wid in q_ids:
                nid = q_to_null[wid][kind]
                counts[(bool(q_truth[wid][t]), bool(n_truth[nid][t]))] += 1
            matched_truth[kind][t] = {
                "qT_nT": counts[(True, True)],
                "qT_nF": counts[(True, False)],
                "qF_nT": counts[(False, True)],
                "qF_nF": counts[(False, False)],
            }
            counts_p = defaultdict(int)
            qpred = {wid: preds_by_h[PRIMARY_HORIZON]["targets"][t]["query_predictions"][wid]["label"] for wid in q_ids}
            npred = {nid: preds_by_h[PRIMARY_HORIZON]["targets"][t]["null_predictions"][nid]["label"] for nid in n_ids}
            for wid in q_ids:
                nid = q_to_null[wid][kind]
                qp = qpred[wid]
                np = npred[nid]
                key = ("abstain" if qp is None else ("T" if qp else "F"),
                       "abstain" if np is None else ("T" if np else "F"))
                counts_p[key] += 1
            matched_pred[kind][t] = dict(sorted((f"{a}_{b}", v) for (a, b), v in counts_p.items()))
    matched_summary = {
        "resource_verification": matched_checks,
        "paired_truth_counts": matched_truth,
        "paired_prediction_counts_L2": matched_pred,
        "static_frozen_by_initial_condition": static_frozen_by_ic,
    }

    # H3 decisions
    rr_ids = [nid for nid in n_ids if n_meta[nid]["control_kind"] == "random_reset"]
    st_ids = [nid for nid in n_ids if n_meta[nid]["control_kind"] == "static_identity"]
    rr_active_true = sum(1 for nid in rr_ids if n_truth[nid]["ACTIVE"])
    rr_dyn_true = sum(1 for nid in rr_ids if n_truth[nid]["DYN"])
    st_dyn_true = sum(1 for nid in st_ids if n_truth[nid]["DYN"])
    st_frozen_true = sum(1 for nid in st_ids if n_truth[nid]["FROZEN"])
    st_frozen_nonuniform = sum(1 for nid in st_ids if n_truth[nid]["FROZEN"] and
                               q_meta[n_meta[nid]["matched_query_id"]]["ic"] == "one_active")
    # observer DYN false positives on nulls at L2
    q_dyn_tree = observer_scores["2"]["DYN"]["tree"]
    null_dyn_fp = {}
    for kind, kids in (("random_reset", rr_ids), ("static_identity", st_ids)):
        npred = {nid: preds_by_h[PRIMARY_HORIZON]["targets"]["DYN"]["null_predictions"][nid]["label"] for nid in kids}
        s = score_binary(kids, npred, tdict(n_truth, "DYN"))
        null_dyn_fp[kind] = {"fp": s["fp"], "predicted_true": s["fp"] + s["tp"], "truth_true": s["tp"] + s["fn"],
                             "scores": s}
    shuffle_acc_dyn = observer_scores["2"]["DYN"]["label_shuffle_null"]["accuracy_mean"]
    maj_acc_dyn = observer_scores["2"]["DYN"]["majority"]["scores"]["accuracy"]
    h3_supported = (rr_active_true == len(rr_ids) and rr_dyn_true == 0 and
                    st_dyn_true == 0 and st_frozen_true == st_frozen_nonuniform and
                    shuffle_acc_dyn is not None and maj_acc_dyn is not None and
                    shuffle_acc_dyn <= maj_acc_dyn)
    h3 = {
        "supported": h3_supported,
        "random_reset": {"n": len(rr_ids), "ACTIVE_true": rr_active_true, "DYN_true": rr_dyn_true},
        "static_identity": {"n": len(st_ids), "DYN_true": st_dyn_true, "FROZEN_true": st_frozen_true,
                            "FROZEN_true_on_one_active_initial": st_frozen_nonuniform},
        "observer_DYN_predictions_on_nulls_L2": null_dyn_fp,
        "label_shuffle_mean_accuracy_L2_DYN": shuffle_acc_dyn,
        "majority_accuracy_L2_DYN": maj_acc_dyn,
    }

    # -- ambiguity: canonical public observations ---------------------------
    ambiguity = {}
    for L in HORIZONS:
        qpub = load_json(PUBLIC / f"L{L}" / "queries.json")["worlds"]
        key_groups: Dict[str, List[str]] = defaultdict(list)
        for entry in qpub:
            digest = W.canonical_key_digest(entry["world"])
            key_groups[digest].append(entry["id"])
        groups = sorted(key_groups.values(), key=lambda g: (-len(g), sorted(g)))
        group_records = []
        opposite_counts = {t: 0 for t in TARGETS}
        collision_groups = 0
        max_group = 0
        total_worlds = 0
        sum_compatible = 0
        for g in groups:
            g = sorted(g)
            max_group = max(max_group, len(g))
            total_worlds += len(g)
            if len(g) > 1:
                collision_groups += 1
            compat = sorted({(q_meta[wid]["rule_name"], q_meta[wid]["topology"], q_meta[wid]["n"], q_meta[wid]["ic"]) for wid in g})
            sum_compatible += len(compat)
            opp = {}
            for t in TARGETS:
                vals = {q_truth[wid][t] for wid in g}
                if len(vals) > 1:
                    opposite_counts[t] += 1
                    opp[t] = True
            if opp:
                group_records.append({
                    "size": len(g),
                    "ids": g,
                    "compatible_worlds": compat,
                    "opposite_targets": sorted(opp.keys()),
                    "truth_vectors": {wid: q_truth[wid] for wid in g},
                })
        ambiguity[str(L)] = {
            "n_worlds": total_worlds,
            "n_groups": len(groups),
            "collision_groups_size_gt1": collision_groups,
            "max_group_size": max_group,
            "mean_compatible_set_size": (sum_compatible / len(groups)) if groups else None,
            "opposite_label_group_counts": opposite_counts,
            "opposite_groups": group_records,
        }
    h4_supported = False
    h4_detail = {}
    if "2" in ambiguity and "1" in ambiguity:
        opp_l2 = ambiguity["2"]["opposite_label_group_counts"]["DYN"]
        opp_l1 = ambiguity["1"]["opposite_label_group_counts"]["DYN"]
        h4_detail = {"DYN_opposite_groups_L1": opp_l1, "DYN_opposite_groups_L2": opp_l2}
        h4_supported = (opp_l2 >= 1 and opp_l1 >= opp_l2)
    h4 = {"hypothesis": "at least one DYN opposite-label L2 collision group; L1 >= L2 opposite DYN groups",
          "supported": h4_supported, "detail": h4_detail}

    # -- target sensitivity / H5 --------------------------------------------
    target_counts = {t: sum(1 for wid in q_ids if q_truth[wid][t]) for t in TARGETS}
    target_counts_nulls = {kind: null_summary[kind]["target_positive_counts"] for kind in null_summary}
    # 7x7 disagreement matrix
    disagreement = {}
    for t1 in TARGETS:
        disagreement[t1] = {}
        for t2 in TARGETS:
            disagreement[t1][t2] = sum(1 for wid in q_ids if q_truth[wid][t1] != q_truth[wid][t2])
    active_not_dyn = [wid for wid in q_ids if q_truth[wid]["ACTIVE"] and not q_truth[wid]["DYN"]]
    pn_not_dyn = [wid for wid in q_ids if q_truth[wid]["PN"] and not q_truth[wid]["DYN"]]
    core_not_dyn = [wid for wid in q_ids if q_truth[wid]["CORE"] and not q_truth[wid]["DYN"]]
    dyn_acc_by_h = {str(L): observer_scores[str(L)]["DYN"]["tree"]["accuracy"] for L in HORIZONS}
    h5_supported = (len(set(tuple(q_truth[wid][t] for wid in q_ids) for t in TARGETS)) > 1 and len(active_not_dyn) > 0)
    h5 = {
        "supported": h5_supported,
        "target_positive_counts_queries": target_counts,
        "target_positive_counts_nulls": target_counts_nulls,
        "disagreement_matrix": disagreement,
        "ACTIVE_true_DYN_false_count": len(active_not_dyn),
        "ACTIVE_true_DYN_false_example_ids": active_not_dyn[:12],
        "PN_true_DYN_false_FROZEN_count": len(pn_not_dyn),
        "CORE_true_DYN_false_count": len(core_not_dyn),
        "observer_DYN_accuracy_by_horizon": dyn_acc_by_h,
    }

    # -- trajectories for every query and null ------------------------------
    trajectories = []
    truth_mismatches = 0
    for kind_label, lst, get_spec, get_meta in (
        ("query", q_truth_list, lambda w: w["spec"], lambda w: w),
        ("null", n_truth_list, lambda w: w["spec"], lambda w: w),
    ):
        for w in lst:
            wid = w["id"]
            spec = get_spec(w)
            model = model_from_hidden_spec(spec)
            analysis = W.analyze_world(model)
            stored = w["truth"]
            for t in TARGETS:
                if bool(analysis["truth"][t]) != bool(stored[t]):
                    truth_mismatches += 1
            n = int(spec["n"])
            scc_records = []
            for C in analysis["terminal_sccs"]:
                # build continuation walk of up to 12 events from witness state (illustrative, exact outcomes)
                # determine witness end state
                path_states = list(C["witness_path_states"])
                cur = path_states[-1] if path_states else model.initial_state
                cont_states = [cur]
                cont_actions = []
                cont_probs = []
                for _ in range(12):
                    chosen = None
                    for a, row in enumerate(model.outcomes(cur)):
                        for tgt, p in sorted(row.items()):
                            if tgt != cur:
                                chosen = (a, tgt, p)
                                break
                        if chosen:
                            break
                    if chosen is None:
                        # no state-changing action; follow smallest action first outcome
                        row = model.outcomes(cur)[0]
                        tgt = sorted(row.keys())[0]
                        chosen = (0, tgt, row[tgt])
                    a, tgt, p = chosen
                    cont_actions.append(a)
                    cont_probs.append(str(p))
                    cur = tgt
                    cont_states.append(cur)
                scc_records.append({
                    "states": C["states"],
                    "size": C["size"],
                    "all_mixed": C["all_mixed"],
                    "mixed_fraction": C["mixed_fraction"],
                    "core_sites": C["core_sites"],
                    "core_comp_sites": C["core_comp_sites"],
                    "min_active": C["min_active"],
                    "max_active": C["max_active"],
                    "witness_distance": C["witness_distance"],
                    "witness_word": C["witness_word"],
                    "witness_probability": C["witness_probability"],
                    "witness_path_states": C["witness_path_states"],
                    "witness_active_fractions": [W.active_count(s) / n for s in C["witness_path_states"]],
                    "continuation_actions": cont_actions,
                    "continuation_probabilities": cont_probs,
                    "continuation_states": cont_states,
                    "continuation_active_fractions": [W.active_count(s) / n for s in cont_states],
                })
            if kind_label == "query":
                meta_out = {
                    "axis": w["axis"],
                    "rule_name": w["rule_name"],
                    "rule_family": w["rule_family"],
                    "topology": w["topology"],
                    "topology_family": w["topology_family"],
                    "n": w["n"],
                    "ic": w["ic"],
                }
            else:
                qm = q_meta[w["matched_query_id"]]
                meta_out = {
                    "control_kind": w["control_kind"],
                    "matched_query_id": w["matched_query_id"],
                    "matched_query_rule": qm["rule_name"],
                    "matched_query_topology": qm["topology"],
                    "matched_query_axis": qm["axis"],
                    "n": w["n"],
                }
            trajectories.append({
                "id": wid,
                "kind": kind_label,
                "metadata": meta_out,
                "n": n,
                "initial_state": int(spec["initial_state"]),
                "initial_active_fraction": W.active_count(int(spec["initial_state"])) / n,
                "action_edges": [list(e) for e in spec["edges_by_action"]],
                "truth": stored,
                "terminal_sccs": scc_records,
                "reachable_count": analysis["reachable_count"],
            })
    trajectories_path = DATA / "trajectories.json"
    write_json(trajectories_path, {
        "role": "exact_witness_trajectories",
        "note": "For every query and null world: all reachable terminal SCCs with shortest positive-probability witness word (lexicographic tie-break) and an illustrative 12-step lexicographic continuation from the witness end state. Continuations are raw illustrative trajectories, not probability-weighted; witness_probability is exact for the witness word.",
        "truth_mismatch_count_on_recompute": truth_mismatches,
        "world_count": len(trajectories),
        "worlds": trajectories,
    })

    # -- representative trajectories and SVG panels -------------------------
    traj_by_id = {t["id"]: t for t in trajectories}
    q_meta_by_rule_topo_ic = defaultdict(list)
    for wid in q_ids:
        m = q_meta[wid]
        q_meta_by_rule_topo_ic[(m["rule_name"], m["topology"], m["n"], m["ic"])].append(wid)

    def pick_query(rule: str, topo: Optional[str], n: Optional[int], ic: Optional[str]) -> Optional[str]:
        cands = []
        for wid in q_ids:
            m = q_meta[wid]
            if m["rule_name"] != rule:
                continue
            if topo is not None and m["topology"] != topo:
                continue
            if n is not None and m["n"] != n:
                continue
            if ic is not None and m["ic"] != ic:
                continue
            cands.append(wid)
        return sorted(cands)[0] if cands else None

    rep_specs = [
        ("formation", "split", "star", 5, "allzero"),
        ("maintenance", "swap", "path", 5, "one_active"),
        ("static", "stay", "star", 5, "one_active"),
        ("noisy", "noisy_stay", "grid2x3", 6, "allzero"),
        ("failure", "all0", "K33", 6, "one_active"),
    ]
    reps = []
    used = set()
    for label, rule, topo, n, ic in rep_specs:
        wid = pick_query(rule, topo, n, ic)
        if wid is None:
            wid = pick_query(rule, None, None, None)
        if wid is not None:
            reps.append({"panel_label": label, "world_id": wid, "kind": "query",
                         "metadata": q_meta[wid]})
            used.add(wid)
    # matched null for formation if available
    formation_wid = next((r["world_id"] for r in reps if r["panel_label"] == "formation"), None)
    if formation_wid is not None:
        for kind in ("random_reset",):
            nid = q_to_null[formation_wid].get(kind)
            if nid:
                reps.append({"panel_label": f"matched_{kind}", "world_id": nid, "kind": "null",
                             "metadata": n_meta[nid]})
                used.add(nid)

    colors = ["#4c78a8", "#f58518", "#54a24b", "#e45756", "#72b7b2", "#b279a2", "#9d755d"]
    # Panel 1 target sensitivity
    vis_meta = []
    panel1 = bar_chart_svg(
        VIS / "target_sensitivity.svg",
        "C4 target-definition sensitivity (216 heldout queries and matched nulls)",
        "Exact counts of worlds satisfying each preregistered organization target on the 216 heldout queries and the 216 random-reset and 216 static-identity matched null controls. Shows that broader definitions such as ACTIVE include static, consensus, and noisy worlds; DYN is the primary dynamic non-consensus target.",
        TARGETS,
        [
            {"name": "queries n=216", "values": [target_counts[t] for t in TARGETS], "color": "#4c78a8"},
            {"name": "random_reset nulls n=216", "values": [null_summary["random_reset"]["target_positive_counts"][t] for t in TARGETS], "color": "#f58518"},
            {"name": "static_identity nulls n=216", "values": [null_summary["static_identity"]["target_positive_counts"][t] for t in TARGETS], "color": "#54a24b"},
        ],
        y_label="world count",
    )
    vis_meta.append(panel1)

    # Panel 2 observer DYN accuracy by horizon
    cats2 = [f"L{L}" for L in HORIZONS]
    series2 = [{"name": "tree accuracy (DYN)", "values": [observer_scores[str(L)]["DYN"]["tree"]["accuracy"] for L in HORIZONS], "color": "#4c78a8"},
               {"name": "tree balanced acc (DYN)", "values": [observer_scores[str(L)]["DYN"]["tree"]["balanced_accuracy"] for L in HORIZONS], "color": "#72b7b2"},
               {"name": "majority accuracy (DYN)", "values": [observer_scores[str(L)]["DYN"]["majority"]["scores"]["accuracy"] for L in HORIZONS], "color": "#f58518"},
               {"name": "label-shuffle mean acc (DYN)", "values": [observer_scores[str(L)]["DYN"]["label_shuffle_null"]["accuracy_mean"] for L in HORIZONS], "color": "#e45756"}]
    panel2 = bar_chart_svg(
        VIS / "observer_accuracy.svg",
        "C4 blinded observer accuracy on held-out DYN across public horizons",
        "Preregistered depth-2 threshold tree accuracy and balanced accuracy for DYN on 216 heldout queries at public horizon L=1,2,3 versus training majority baseline and mean of 20 label-shuffled learner nulls. Primary decision is L=2; H1 status is recorded in results.json.",
        cats2, series2, y_label="accuracy / balanced accuracy",
    )
    vis_meta.append(panel2)

    # Panel 3 family breakdown (DYN truth rate vs observer predicted rate)
    heldout_rule_cats = [r for r in ["voter", "split", "biased_voter", "noisy_copy1", "random_structural_a", "random_structural_b"]]
    heldout_topo_cats = ["path", "star", "grid2x3", "K33"]
    cats3 = [f"rule:{r}" for r in heldout_rule_cats] + [f"topo:{t}" for t in heldout_topo_cats]
    truth_rates = []
    pred_rates = []
    dyn_preds_L2 = {wid: preds_by_h[2]["targets"]["DYN"]["query_predictions"][wid]["label"] for wid in q_ids}
    for r in heldout_rule_cats:
        ids = [wid for wid in q_ids if q_meta[wid]["rule_name"] == r]
        truth_rates.append(sum(1 for wid in ids if q_truth[wid]["DYN"]) / len(ids) if ids else 0.0)
        pred_rates.append(sum(1 for wid in ids if dyn_preds_L2[wid] is True) / len(ids) if ids else 0.0)
    for topo in heldout_topo_cats:
        ids = [wid for wid in q_ids if q_meta[wid]["topology"] == topo]
        truth_rates.append(sum(1 for wid in ids if q_truth[wid]["DYN"]) / len(ids) if ids else 0.0)
        pred_rates.append(sum(1 for wid in ids if dyn_preds_L2[wid] is True) / len(ids) if ids else 0.0)
    panel3 = bar_chart_svg(
        VIS / "family_breakdown.svg",
        "C4 held-out rule/topology DYN truth rate vs blinded prediction rate",
        "For each held-out rule family (rule-shift and both-shift queries) and each held-out topology family (path, star, grid2x3, K33 queries), fraction of worlds with true DYN (exact terminal SCC property) versus fraction predicted DYN=true by the L=2 observer tree. Disagreements are raw false positives/negatives, not averaged.",
        cats3,
        [
            {"name": "true DYN rate", "values": truth_rates, "color": "#4c78a8"},
            {"name": "observer predicted-true rate", "values": pred_rates, "color": "#e45756"},
        ],
        y_label="fraction of worlds",
    )
    vis_meta.append(panel3)

    # Panel 4 trajectories
    lines = []
    rep_meta = []
    for i, r in enumerate(reps):
        traj = traj_by_id.get(r["world_id"])
        if not traj or not traj["terminal_sccs"]:
            continue
        C = traj["terminal_sccs"][0]
        wf = C["witness_active_fractions"]
        cf = C["continuation_active_fractions"]
        ys = wf + cf[1:] if cf else wf
        xs = list(range(len(ys)))
        if len(xs) == 1:
            ys = ys + ys
            xs = [0, 1]
        label = f"{r['panel_label']}: {r['world_id']} ({traj['metadata'].get('rule_name') or traj['metadata'].get('control_kind')}, {traj['metadata'].get('topology') or traj['metadata'].get('matched_query_topology')}, n={traj['n']}, DYN={traj['truth']['DYN']})"
        lines.append({"label": label, "xs": xs, "ys": ys, "color": colors[i % len(colors)]})
        rep_meta.append({"panel_label": r["panel_label"], "world_id": r["world_id"], "kind": r["kind"],
                         "n_steps_witness": C["witness_distance"], "trajectory_events_plotted": len(ys) - 1,
                         "DYN_truth": traj["truth"]["DYN"]})
    panel4 = line_chart_svg(
        VIS / "trajectories.svg",
        "C4 retained witness trajectories for preregistered representative worlds",
        "Active-site fraction versus event step for retained exact trajectories: shortest witness path from the initial state into a terminal SCC followed by an illustrative 12-step lexicographic continuation. Representative worlds were selected by a fixed preregistered rule (split/star5/allzero formation; swap/path5/one_active maintenance; stay/star5/one_active static; noisy_stay/grid2x3/allzero noisy; all0/K33/one_active failure; matched random_reset null). All worlds' exact witness trajectories are retained in data/trajectories.json.",
        lines,
    )
    vis_meta.append(panel4)
    # trajectory summary of representatives
    rep_selection = {"rule": "first sorted query id matching preregistered (rule, topology, n, ic) tuple; fallback first matching rule; matched random_reset null of formation query if present",
                     "representatives": rep_meta}
    write_json(VIS / "metadata.json", {
        "role": "visualization_metadata",
        "schema": "C4-VIS-1.0",
        "figures": vis_meta,
        "representative_selection": rep_selection,
        "raw_file_hashes": {
            "data/results.json": None,  # will fill after results written; write metadata again below
            "data/trajectories.json": sha256_file(trajectories_path),
        },
        "accessibility": "every SVG has role=img, <title> and <desc>; bars/points carry <title> tooltips; colors are paired with text labels",
    })

    # -- assemble results ---------------------------------------------------
    results = {
        "protocol_version": "C4-R2-1.0",
        "role": "evaluator_results",
        "evaluator_script_sha256": sha256_file(Path(__file__).resolve()),
        "hashes": {
            "public_manifest_sha256": sha256_file(DATA / "public_manifest.json"),
            "hidden_manifest_sha256": sha256_file(DATA / "hidden_manifest.json"),
            "reveal_log_sha256": sha256_file(reveal_path),
            "trajectories_sha256": sha256_file(trajectories_path),
            "observer_script_sha256": preds_by_h[2]["observer_script_sha256"],
        },
        "world_counts": {"train": len(train_meta), "queries": len(q_ids), "matched_nulls": len(n_ids),
                         "null_random_reset": len(rr_ids), "null_static_identity": len(st_ids)},
        "primary_H1": primary_H1,
        "hypotheses": {"H2": h2, "H3": h3, "H4": h4, "H5": h5},
        "target_positive_counts": {"queries": target_counts, "nulls": target_counts_nulls},
        "observer_scores": observer_scores,
        "breakdowns_L2_DYN": {
            "axis": axis_scores,
            "rule": rule_scores,
            "topology": topology_scores,
            "n": n_scores,
            "initial_condition": ic_scores,
        },
        "null_model_scores": {"truth_summary": null_summary, "observer_scores_by_horizon": null_scores_by_h},
        "matched_controls": matched_summary,
        "ambiguity": ambiguity,
        "sensitivity": {
            "target_disagreement_matrix": disagreement,
            "ACTIVE_true_DYN_false_count": len(active_not_dyn),
            "PN_true_DYN_false_FROZEN_count": len(pn_not_dyn),
            "CORE_true_DYN_false_count": len(core_not_dyn),
            "observer_DYN_accuracy_by_horizon": dyn_acc_by_h,
            "target_positive_counts_by_axis": {
                t: {ax: sum(1 for wid in q_ids if q_meta[wid]["axis"] == ax and q_truth[wid][t]) for ax in sorted({q_meta[wid]["axis"] for wid in q_ids})}
                for t in TARGETS
            },
        },
        "trajectories": {
            "file": "data/trajectories.json",
            "world_count": len(trajectories),
            "truth_mismatch_count_on_recompute": truth_mismatches,
            "representative_selection": rep_selection,
        },
        "visualizations": {
            "directory": "data/visualizations",
            "figures": vis_meta,
        },
        "scope_note": "Finite binary n<=6 pair-event worlds, supplied connectivity, bounded public horizon L<=3, single agent procedural blinding; no repair/self-maintenance/generativity-from-nothing/physical lift claim.",
    }
    results_path = DATA / "results.json"
    write_json(results_path, results)

    # refresh metadata hashes now that results/trajectories exist
    meta_path = VIS / "metadata.json"
    meta = load_json(meta_path)
    meta["raw_file_hashes"] = {
        "data/results.json": sha256_file(results_path),
        "data/trajectories.json": sha256_file(trajectories_path),
        "data/public_manifest.json": sha256_file(DATA / "public_manifest.json"),
        "data/reveal_log.json": sha256_file(reveal_path),
        "data/predictions/L2/predictions.json": sha256_file(PRED / "L2" / "predictions.json"),
    }
    write_json(meta_path, meta)

    print(json.dumps({
        "primary_H1_status": h1_status,
        "DYN_query_positives": n_pos,
        "DYN_query_negatives": n_neg,
        "DYN_L2_tree_accuracy": sc_primary["accuracy"],
        "DYN_L2_tree_balanced_accuracy": sc_primary["balanced_accuracy"],
        "DYN_L2_majority_accuracy": maj_primary["accuracy"],
        "H2_supported": h2_supported,
        "H3_supported": h3_supported,
        "H4_supported": h4_supported,
        "H5_supported": h5_supported,
        "trajectories_written": len(trajectories),
        "truth_mismatches_on_recompute": truth_mismatches,
        "results_file": str(results_path),
    }, indent=2, sort_keys=True))


def check_visualizations() -> None:
    meta_path = VIS / "metadata.json"
    if not meta_path.exists():
        raise SystemExit("visualizations/metadata.json missing")
    meta = load_json(meta_path)
    for rel, h in meta["raw_file_hashes"].items():
        p = HERE / rel
        if not p.exists():
            raise SystemExit(f"raw file missing: {rel}")
        if sha256_file(p) != h:
            raise SystemExit(f"hash mismatch for {rel}")
    for fig in meta["figures"]:
        p = VIS / fig["file"]
        if not p.exists():
            raise SystemExit(f"SVG missing: {fig['file']}")
        txt = p.read_text()
        for needle in ('role="img"', "<title", "<desc"):
            if needle not in txt:
                raise SystemExit(f"SVG {fig['file']} missing accessibility marker {needle}")
    print(json.dumps({"visualization_check": "PASS", "figures": [f["file"] for f in meta["figures"]],
                      "raw_files_verified": list(meta["raw_file_hashes"].keys())}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
