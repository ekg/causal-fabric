"""Separate public-only observer module for the Lane C blinded lab.

This module imports only standard-library modules and has no access to the
generator, core world definitions, or non-public label files.  The only files it
reads are `public_dir/train.json` and `public_dir/queries.json`.
"""
from __future__ import annotations
from fractions import Fraction
import json
from pathlib import Path
from typing import Any, Dict, List


def _as_fraction(x: Any) -> Fraction:
    if x is None:
        return Fraction(-1)  # explicit missing/infinite-distance sentinel for tree splits
    if isinstance(x, Fraction):
        return x
    if isinstance(x, int):
        return Fraction(x)
    if isinstance(x, float):
        # Features are generated from exact rational values; repr round-trip is exact here.
        return Fraction(str(x))
    return Fraction(str(x))


def _fit_tree(rows: List[Dict[str, Any]], labels: List[str], feature_names: List[str], depth: int) -> Dict[str, Any]:
    """Exact deterministic depth-limited decision tree (threshold splits)."""
    if len(set(labels)) == 1 or depth == 0:
        # deterministic majority, tie-break lexicographically
        counts: Dict[str, int] = {}
        for y in labels:
            counts[y] = counts.get(y, 0) + 1
        return {"leaf": sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]}
    best = None
    for f in feature_names:
        vals = sorted(set(_as_fraction(r[f]) for r in rows))
        for a, b in zip(vals, vals[1:]):
            thr = (a + b) / 2
            left = [i for i, r in enumerate(rows) if _as_fraction(r[f]) <= thr]
            right = [i for i, r in enumerate(rows) if _as_fraction(r[f]) > thr]
            if not left or not right:
                continue
            correct = 0
            for idxs in (left, right):
                ys = [labels[i] for i in idxs]
                if len(set(ys)) == 1:
                    correct += len(ys)
                else:
                    # score split by majority with lexicographic tie-break
                    cnt: Dict[str, int] = {}
                    for y in ys:
                        cnt[y] = cnt.get(y, 0) + 1
                    correct += max(cnt.values())
            key = (correct, -depth, f, str(thr))
            if best is None or key > best[0]:
                best = (key, f, thr, left, right)
    if best is None:
        counts: Dict[str, int] = {}
        for y in labels:
            counts[y] = counts.get(y, 0) + 1
        return {"leaf": sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]}
    _, f, thr, left, right = best
    return {
        "feature": f,
        "threshold": str(thr),
        "left": _fit_tree([rows[i] for i in left], [labels[i] for i in left], feature_names, depth - 1),
        "right": _fit_tree([rows[i] for i in right], [labels[i] for i in right], feature_names, depth - 1),
    }


def _predict_tree(tree: Dict[str, Any], row: Dict[str, Any]) -> str:
    if "leaf" in tree:
        return tree["leaf"]
    val = _as_fraction(row[tree["feature"]])
    thr = Fraction(tree["threshold"])
    return _predict_tree(tree["left"] if val <= thr else tree["right"], row)


def observer_commit(public_dir: Path, out_dir: Path) -> Dict[str, Any]:
    """Observer role: reads ONLY public training/queries, commits rule + predictions."""
    out_dir.mkdir(parents=True, exist_ok=True)
    train = json.loads((public_dir / "train.json").read_text())
    queries = json.loads((public_dir / "queries.json").read_text())
    feature_names = train["feature_names"]
    rows = [r["features"] for r in train["rows"]]
    labels = [r["label"] for r in train["rows"]]
    tree = _fit_tree(rows, labels, feature_names, depth=2)
    predictions = []
    for q in queries["rows"]:
        pred = _predict_tree(tree, q["features"])
        predictions.append({"id": q["id"], "predicted_label": pred})
    commitment = {"protocol": "deterministic depth-2 threshold decision tree fit only on public train.json", "tree": tree}
    (out_dir / "commitment.json").write_text(json.dumps(commitment, indent=2) + "\n")
    (out_dir / "predictions.json").write_text(json.dumps({"predictions": predictions}, indent=2) + "\n")
    return {"commitment_file": "commitment.json", "predictions_file": "predictions.json",
            "prediction_count": len(predictions), "learned_tree": tree}
