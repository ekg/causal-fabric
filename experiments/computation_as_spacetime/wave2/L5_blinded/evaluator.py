"""Evaluator for the L5 blinded experiment.

Receives only:
  - `examples`: list of {"example_id", "truth"} (no public fabric needed)
  - `predictions`: list of observer outputs aligned by example_id
It computes confusion matrices, accuracies, per-family and control breakdowns.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Dict, List


TARGETS = ("effective_arity", "object_present", "dimension", "arrow")
ARITY_LABELS = ("0", "1", "2", "3", "unresolved")
DIMENSION_LABELS = ("0+1", "1+1", "branching", "none")
ARROW_LABELS = ("directional", "ambiguous", "none", "reversed")


def _norm_arity(v) -> str:
    return "unresolved" if v is None else str(v)


def _confusion(truths: List, preds: List, labels: List[str]) -> Dict[str, Dict[str, int]]:
    idx = {lab: i for i, lab in enumerate(labels)}
    mat = [[0] * len(labels) for _ in labels]
    for t, p in zip(truths, preds):
        ti = idx[str(t)]
        pi = idx[str(p)]
        mat[ti][pi] += 1
    return {
        labels[i]: {labels[j]: mat[i][j] for j in range(len(labels)) if mat[i][j] > 0}
        for i in range(len(labels))
    }


def _accuracy(truths: List, preds: List) -> float:
    if not truths:
        return 0.0
    return sum(1 for t, p in zip(truths, preds) if str(t) == str(p)) / len(truths)


def _balanced_accuracy_binary(truths: List[bool], preds: List[bool]) -> float:
    recalls = []
    for val in (True, False):
        subset = [(t, p) for t, p in zip(truths, preds) if bool(t) is val]
        if subset:
            recalls.append(sum(1 for t, p in subset if bool(t) is bool(p)) / len(subset))
    return sum(recalls) / len(recalls) if recalls else 0.0


def _per_family(records: List[dict]) -> Dict[str, dict]:
    fams = sorted({r["family"] for r in records})
    out = {}
    for fam in fams:
        sub = [r for r in records if r["family"] == fam]
        out[fam] = {
            "n": len(sub),
            "effective_arity_accuracy": round(_accuracy(
                [r["truth"]["effective_arity"] for r in sub],
                [r["pred"]["effective_arity"] for r in sub]), 4),
            "object_present_accuracy": round(_accuracy(
                [r["truth"]["object_present"] for r in sub],
                [r["pred"]["object_present"] for r in sub]), 4),
            "dimension_accuracy": round(_accuracy(
                [r["truth"]["dimension"] for r in sub],
                [r["pred"]["dimension"] for r in sub]), 4),
            "arrow_accuracy": round(_accuracy(
                [r["truth"]["arrow"] for r in sub],
                [r["pred"]["arrow"] for r in sub]), 4),
        }
    return out


def evaluate(examples: List[dict], predictions: List[dict]) -> dict:
    pred_by_id = {p["example_id"]: p for p in predictions}
    records = []
    for ex in examples:
        eid = ex["example_id"]
        if eid not in pred_by_id:
            raise KeyError(f"missing prediction for {eid}")
        pred = pred_by_id[eid]
        if pred["example_id"] != eid:
            raise ValueError("example_id mismatch")
        records.append({
            "example_id": eid,
            "family": ex["truth"]["family"],
            "rule": ex["truth"]["rule"],
            "truth": ex["truth"],
            "pred": pred["predictions"],
            "features": pred.get("features", {}),
        })
    records.sort(key=lambda r: r["example_id"])

    truth_arities = [str(r["truth"]["effective_arity"]) for r in records]
    pred_arities = [_norm_arity(r["pred"]["effective_arity"]) for r in records]
    truth_obj = [bool(r["truth"]["object_present"]) for r in records]
    pred_obj = [bool(r["pred"]["object_present"]) for r in records]
    truth_dim = [str(r["truth"]["dimension"]) for r in records]
    pred_dim = [str(r["pred"]["dimension"]) for r in records]
    truth_arrow = [str(r["truth"]["arrow"]) for r in records]
    pred_arrow = [str(r["pred"]["arrow"]) for r in records]

    controls = [r for r in records if r["family"].startswith("control_")]
    structured = [r for r in records if not r["family"].startswith("control_")]

    count_truth = Counter(truth_arities)
    count_pred = Counter(pred_arities)
    arity_conf = _confusion(truth_arities, pred_arities, ARITY_LABELS)
    dim_conf = _confusion(truth_dim, pred_dim, DIMENSION_LABELS)
    arrow_conf = _confusion(truth_arrow, pred_arrow, ARROW_LABELS)
    obj_conf = _confusion([str(int(x)) for x in truth_obj],
                          [str(int(x)) for x in pred_obj], ["0", "1"])

    errors = {}
    for target, t_list, p_list in (
        ("effective_arity", truth_arities, pred_arities),
        ("object_present", [str(int(x)) for x in truth_obj], [str(int(x)) for x in pred_obj]),
        ("dimension", truth_dim, pred_dim),
        ("arrow", truth_arrow, pred_arrow),
    ):
        errors[target] = [
            {
                "example_id": r["example_id"],
                "family": r["family"],
                "rule": r["rule"],
                "truth": t,
                "pred": p,
            }
            for r, t, p in zip(records, t_list, p_list) if t != p
        ]

    return {
        "n_examples": len(records),
        "targets": {
            "effective_arity": {
                "accuracy": round(_accuracy(truth_arities, pred_arities), 4),
                "confusion_truth_rows_pred_cols": arity_conf,
                "truth_counts": dict(count_truth),
                "predicted_counts": dict(count_pred),
            },
            "object_present": {
                "accuracy": round(_accuracy(truth_obj, pred_obj), 4),
                "balanced_accuracy": round(_balanced_accuracy_binary(truth_obj, pred_obj), 4),
                "confusion_truth_rows_pred_cols": obj_conf,
            },
            "dimension": {
                "accuracy": round(_accuracy(truth_dim, pred_dim), 4),
                "confusion_truth_rows_pred_cols": dim_conf,
            },
            "arrow": {
                "accuracy": round(_accuracy(truth_arrow, pred_arrow), 4),
                "confusion_truth_rows_pred_cols": arrow_conf,
            },
        },
        "per_family": _per_family(records),
        "negative_controls": {
            "n": len(controls),
            "effective_arity_accuracy": round(_accuracy(
                [r["truth"]["effective_arity"] for r in controls],
                [r["pred"]["effective_arity"] for r in controls]), 4),
            "object_present_accuracy": round(_accuracy(
                [r["truth"]["object_present"] for r in controls],
                [r["pred"]["object_present"] for r in controls]), 4),
            "dimension_accuracy": round(_accuracy(
                [r["truth"]["dimension"] for r in controls],
                [r["pred"]["dimension"] for r in controls]), 4),
            "arrow_accuracy": round(_accuracy(
                [r["truth"]["arrow"] for r in controls],
                [r["pred"]["arrow"] for r in controls]), 4),
            "false_directional_calls": sum(
                1 for r in controls
                if r["truth"]["arrow"] != "directional" and r["pred"]["arrow"] == "directional"),
            "false_object_positives": sum(
                1 for r in controls
                if not r["truth"]["object_present"] and bool(r["pred"]["object_present"])),
            "false_arity_claims": sum(
                1 for r in controls
                if r["truth"]["effective_arity"] == 0 and r["pred"]["effective_arity"] not in (0, None)),
        },
        "structured_families": {
            "n": len(structured),
            "effective_arity_accuracy": round(_accuracy(
                [r["truth"]["effective_arity"] for r in structured],
                [r["pred"]["effective_arity"] for r in structured]), 4),
            "object_present_accuracy": round(_accuracy(
                [r["truth"]["object_present"] for r in structured],
                [r["pred"]["object_present"] for r in structured]), 4),
            "dimension_accuracy": round(_accuracy(
                [r["truth"]["dimension"] for r in structured],
                [r["pred"]["dimension"] for r in structured]), 4),
            "arrow_accuracy": round(_accuracy(
                [r["truth"]["arrow"] for r in structured],
                [r["pred"]["arrow"] for r in structured]), 4),
        },
        "errors": errors,
        "per_example": [
            {
                "example_id": r["example_id"],
                "family": r["family"],
                "rule": r["rule"],
                "truth": {
                    "effective_arity": r["truth"]["effective_arity"],
                    "object_present": r["truth"]["object_present"],
                    "dimension": r["truth"]["dimension"],
                    "arrow": r["truth"]["arrow"],
                },
                "pred": r["pred"],
                "features": r["features"],
            }
            for r in records
        ],
    }
