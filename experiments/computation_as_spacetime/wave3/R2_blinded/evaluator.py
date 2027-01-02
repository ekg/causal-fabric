"""Evaluator for the Wave-3 R2 blinded reconstruction experiment.

Receives predictions and truth dicts only (no public fabric required for the
primary metrics).  Reports:
  * preregistered target accuracies / confusion matrices on the main dataset;
  * the preregistered localized-orbit arity analysis and identifiability split;
  * per-family and per-orbit breakdowns;
  * negative-control diagnostics;
  * random-guessing baselines (uniform chance, majority class, label-prior
    permutation; Petersen 2025 simulation-based negative controls);
  * the separately reported reversed-presentation arrow control.
"""

from __future__ import annotations

import math
import random
from collections import Counter, defaultdict
from typing import Dict, List

TARGETS = ("effective_arity", "object_present", "dimension", "arrow")
ARITY_LABELS = ("0", "1", "2", "3", "unresolved")
DIMENSION_LABELS = ("0+1", "1+1", "branching", "none")
ARROW_LABELS = ("directional", "ambiguous", "none", "reversed")
DOMAINS = {
    "effective_arity": list(ARITY_LABELS),
    "object_present": ["False", "True"],
    "dimension": list(DIMENSION_LABELS),
    "arrow": list(ARROW_LABELS),
}


def _norm_arity(v) -> str:
    return "unresolved" if v is None else str(v)


def _norm_obj(v) -> str:
    return str(bool(v))


def _norm_dim(v) -> str:
    return "unresolved" if v is None else str(v)


def _lab(target: str, value) -> str:
    if target == "effective_arity":
        return _norm_arity(value)
    if target == "object_present":
        return _norm_obj(value)
    if target == "dimension":
        return _norm_dim(value)
    return str(value)


def _accuracy(truths: List, preds: List) -> float:
    if not truths:
        return 0.0
    return sum(1 for t, p in zip(truths, preds) if str(t) == str(p)) / len(truths)


def _balanced_accuracy_binary(truths: List[bool], preds: List[bool]) -> float:
    recalls = []
    for val in (True, False):
        subset = [(t, p) for t, p in zip(truths, preds) if bool(t) is val]
        if subset:
            recalls.append(sum(1 for t, p in subset if bool(p) is val) / len(subset))
    return sum(recalls) / len(recalls) if recalls else 0.0


def _confusion(truths: List, preds: List, labels) -> Dict[str, Dict[str, int]]:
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


def _wilson(k: int, n: int, z: float = 1.96) -> List[float]:
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return [round(max(0.0, center - half), 4), round(min(1.0, center + half), 4)]


def _target_summary(records: List[dict], target: str, labels=None) -> dict:
    truths = [_lab(target, r["truth"][target]) for r in records]
    preds = [_lab(target, r["pred"][target]) for r in records]
    out = {
        "n": len(records),
        "accuracy": round(_accuracy(truths, preds), 4),
        "wilson_95ci": _wilson(sum(1 for t, p in zip(truths, preds) if t == p), len(truths)),
    }
    if labels is None:
        labels = list(DOMAINS[target])
    out["confusion_truth_rows_pred_cols"] = _confusion(truths, preds, labels)
    if target == "object_present":
        out["balanced_accuracy"] = round(_balanced_accuracy_binary(
            [r["truth"][target] for r in records], [r["pred"][target] for r in records]), 4)
    return out


def guessing_baselines(truths: List[str], preds: List[str], domain: List[str],
                       seed: int = 12345, B: int = 2000) -> dict:
    """Negative-control baselines for a classification target.

    Petersen (2025, PMLR 286:3465-3479, Sec. 6, p. 3470) recommends simulation-
    based negative controls for metrics without exact distributional results.
    Here:
      * uniform_chance: analytic 1/|domain| plus simulated B guesses;
      * majority_class: predict the most frequent truth class;
      * label_prior_permutation: permute truth labels across examples, preserving
        both observed class prevalences and the observer's prediction profile;
        report one-sided empirical p-value for the observed accuracy.
    """
    n = len(truths)
    if n == 0:
        return {"n": 0}
    obs = sum(1 for t, p in zip(truths, preds) if t == p) / n
    counts = Counter(truths)
    majority = counts.most_common(1)[0][0]
    majority_acc = counts[majority] / n
    rng = random.Random(seed)

    # uniform random guessing over the pre-declared label domain
    uaccs = []
    for _ in range(B):
        guesses = [rng.choice(domain) for _ in range(n)]
        uaccs.append(sum(1 for t, g in zip(truths, guesses) if t == g) / n)
    uaccs.sort()

    # label-prior permutation baseline
    paccs = []
    for _ in range(B):
        perm = truths[:]
        rng.shuffle(perm)
        paccs.append(sum(1 for t, p in zip(perm, preds) if t == p) / n)
    paccs.sort()

    def q(arr, frac):
        return arr[min(len(arr) - 1, max(0, int(round(frac * (len(arr) - 1)))))]

    return {
        "n": n,
        "observed_accuracy": round(obs, 4),
        "majority_class": str(majority),
        "majority_class_accuracy": round(majority_acc, 4),
        "uniform_chance_expected": round(1.0 / len(domain), 4),
        "uniform_guessing_mean": round(sum(uaccs) / B, 4),
        "uniform_guessing_95ci": [round(q(uaccs, 0.025), 4), round(q(uaccs, 0.975), 4)],
        "uniform_guessing_p_one_sided": round((1 + sum(1 for a in uaccs if a >= obs)) / (B + 1), 4),
        "label_prior_permutation_mean": round(sum(paccs) / B, 4),
        "label_prior_permutation_95ci": [round(q(paccs, 0.025), 4), round(q(paccs, 0.975), 4)],
        "label_prior_permutation_p_one_sided": round((1 + sum(1 for a in paccs if a >= obs)) / (B + 1), 4),
        "exceeds_majority_accuracy": bool(obs > majority_acc),
        "exceeds_uniform_95ci": bool(obs > q(uaccs, 0.975)),
        "exceeds_label_prior_95ci": bool(obs > q(paccs, 0.975)),
    }


def _collection(records: List[dict], target: str, labels=None) -> dict:
    truths = [_lab(target, r["truth"][target]) for r in records]
    preds = [_lab(target, r["pred"][target]) for r in records]
    if labels is None:
        labels = list(DOMAINS[target])
    out = {
        "n": len(records),
        "accuracy": round(_accuracy(truths, preds), 4),
        "wilson_95ci": _wilson(sum(1 for t, p in zip(truths, preds) if t == p), len(truths)),
        "confusion_truth_rows_pred_cols": _confusion(truths, preds, labels),
    }
    if target == "object_present":
        out["balanced_accuracy"] = round(_balanced_accuracy_binary(
            [r["truth"][target] for r in records], [r["pred"][target] for r in records]), 4)
    return out


def _per_family(records: List[dict]) -> Dict[str, dict]:
    fams = sorted({r["family"] for r in records})
    out = {}
    for fam in fams:
        sub = [r for r in records if r["family"] == fam]
        entry = {"n": len(sub)}
        for target in TARGETS:
            entry[target + "_accuracy"] = round(_accuracy(
                [_lab(target, r["truth"][target]) for r in sub],
                [_lab(target, r["pred"][target]) for r in sub]), 4)
        out[fam] = entry
    return out


def evaluate(examples: List[dict], predictions: List[dict],
             guessing_B: int = 2000, guessing_seed: int = 20270101) -> dict:
    pred_by_id = {p["example_id"]: p for p in predictions}
    records = []
    reversed_records = []
    for ex in examples:
        eid = ex["example_id"]
        if eid not in pred_by_id:
            raise KeyError(f"missing prediction for {eid}")
        pred = pred_by_id[eid]
        if pred["example_id"] != eid:
            raise ValueError("example_id mismatch")
        rec = {
            "example_id": eid,
            "family": ex["truth"]["family"],
            "rule": ex["truth"]["rule"],
            "orbit": ex["truth"].get("orbit", "control"),
            "truth": ex["truth"],
            "pred": pred["predictions"],
            "features": pred.get("features", {}),
            "original_arrow_prediction": pred.get("original_arrow_prediction"),
        }
        if ex["truth"]["family"] == "reversed_presentation":
            reversed_records.append(rec)
        else:
            records.append(rec)
    records.sort(key=lambda r: r["example_id"])
    reversed_records.sort(key=lambda r: r["example_id"])

    core_families = {"ca", "async_rewrite", "constraint_network"}
    new_async_families = {"ca_reversible", "async_swap"}
    core = [r for r in records if r["family"] in core_families]
    controls = [r for r in records if r["family"].startswith("control_")]
    new_async = [r for r in records if r["family"] in new_async_families]

    localized_core = [r for r in core if r["truth"].get("localized")]
    uniform_core = [r for r in core if not r["truth"].get("localized")]

    # ---- preregistered primary localized-orbit analysis ------------------
    loc = {
        "n": len(localized_core),
        "definition": "core structured families (ca, async_rewrite, constraint_network) with orbit != uniform",
        "targets": {t: _collection(localized_core, t) for t in TARGETS},
        "by_family": {},
        "by_orbit": {},
        "identifiability_split": {},
    }
    for fam in sorted(core_families):
        sub = [r for r in localized_core if r["family"] == fam]
        loc["by_family"][fam] = {
            "n": len(sub),
            "effective_arity": _collection(sub, "effective_arity"),
            "object_present": _collection(sub, "object_present"),
            "dimension": _collection(sub, "dimension"),
            "arrow": _collection(sub, "arrow"),
        }
    for orb in ("single", "two", "sparse", "uniform"):
        sub = [r for r in core if r["orbit"] == orb]
        loc["by_orbit"][orb] = {
            "n": len(sub),
            "effective_arity": _collection(sub, "effective_arity"),
            "object_present": _collection(sub, "object_present"),
            "dimension": _collection(sub, "dimension"),
            "arrow": _collection(sub, "arrow"),
        }
    for label, cond in (("orbit_identifiable", True), ("underdetermined", False)):
        sub = [r for r in localized_core if bool(r["truth"].get("orbit_identifiable")) is cond]
        loc["identifiability_split"][label] = {
            "n": len(sub),
            "effective_arity": _collection(sub, "effective_arity"),
            "object_present": _collection(sub, "object_present"),
            "dimension": _collection(sub, "dimension"),
            "arrow": _collection(sub, "arrow"),
        }
    # per master replicate consistency for localized arity
    rep_acc = {}
    for r in localized_core:
        rep = r["truth"].get("replicate")
        if rep is None:
            continue
        d = rep_acc.setdefault(str(rep), {"n": 0, "correct": 0})
        d["n"] += 1
        d["correct"] += int(_lab("effective_arity", r["truth"]["effective_arity"]) ==
                            _lab("effective_arity", r["pred"]["effective_arity"]))
    loc["arity_by_replicate"] = {
        k: {"n": v["n"], "accuracy": round(v["correct"] / v["n"], 4)}
        for k, v in sorted(rep_acc.items())
    }

    # ---- main metrics ----------------------------------------------------
    metrics = {
        "n_examples_main": len(records),
        "n_examples_reversed": len(reversed_records),
        "targets": {t: _target_summary(records, t) for t in TARGETS},
        "per_family": _per_family(records),
        "structured_families": {
            "n": len(records) - len(controls),
            "definition": "all non-control main examples (core + ca_reversible + async_swap)",
            **{t + "_accuracy": round(_accuracy(
                [_lab(t, r["truth"][t]) for r in records if not r["family"].startswith("control_")],
                [_lab(t, r["pred"][t]) for r in records if not r["family"].startswith("control_")]), 4)
               for t in TARGETS},
        },
        "core_structured": {
            "n": len(core),
            "definition": "ca + async_rewrite + constraint_network (all orbits)",
            **{t + "_accuracy": round(_accuracy(
                [_lab(t, r["truth"][t]) for r in core],
                [_lab(t, r["pred"][t]) for r in core]), 4) for t in TARGETS},
        },
        "new_async_reversing": {
            "n": len(new_async),
            "definition": "ca_reversible + async_swap (all orbits)",
            **{t + "_accuracy": round(_accuracy(
                [_lab(t, r["truth"][t]) for r in new_async],
                [_lab(t, r["pred"][t]) for r in new_async]), 4) for t in TARGETS},
            "by_family": _per_family(new_async),
        },
        "uniform_orbit_diagnostic": {
            "n": len(uniform_core),
            **{t + "_accuracy": round(_accuracy(
                [_lab(t, r["truth"][t]) for r in uniform_core],
                [_lab(t, r["pred"][t]) for r in uniform_core]), 4) for t in TARGETS},
            "effective_arity": _collection(uniform_core, "effective_arity"),
        },
        "localized_orbit_analysis": loc,
        "negative_controls": {
            "n": len(controls),
            "by_family": _per_family(controls),
            **{t + "_accuracy": round(_accuracy(
                [_lab(t, r["truth"][t]) for r in controls],
                [_lab(t, r["pred"][t]) for r in controls]), 4) for t in TARGETS},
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
        "reversed_presentation": (
            {
                "n": len(reversed_records),
                "definition": "CA fabric with all edges reversed; only arrow target evaluated",
                "arrow": _collection(reversed_records, "arrow"),
                "truth_arrow_counts": dict(Counter(r["truth"]["arrow"] for r in reversed_records)),
                "original_arrow_counts": dict(Counter(r["truth"].get("original_arrow") for r in reversed_records)),
                "prediction_invariance_rate": round(
                    sum(1 for r in reversed_records
                        if r["original_arrow_prediction"] is not None and
                        r["pred"]["arrow"] == r["original_arrow_prediction"]) / len(reversed_records), 4)
                if reversed_records else 0.0,
            }
            if reversed_records else {"n": 0}
        ),
    }

    # ---- random-guessing baselines --------------------------------------
    def _baseline_set(recs):
        out = {}
        for t in TARGETS:
            truths = [_lab(t, r["truth"][t]) for r in recs]
            preds = [_lab(t, r["pred"][t]) for r in recs]
            out[t] = guessing_baselines(
                truths, preds, DOMAINS[t],
                seed=guessing_seed + 17 * len(recs) + len(t), B=guessing_B)
        return out

    baselines = {
        "protocol": "uniform chance, majority class, label-prior permutation (B=%d); Petersen (2025) Sec. 6 simulation-based negative controls" % guessing_B,
        "overall_main": _baseline_set(records),
        "localized_core_structured": _baseline_set(localized_core),
        "core_structured": _baseline_set(core),
        "new_async_reversing": _baseline_set(new_async),
        "negative_controls": _baseline_set(controls),
        "reversed_presentation": {
            "arrow": guessing_baselines(
                [_lab("arrow", r["truth"]["arrow"]) for r in reversed_records],
                [_lab("arrow", r["pred"]["arrow"]) for r in reversed_records],
                DOMAINS["arrow"], seed=guessing_seed + 999, B=guessing_B)
        } if reversed_records else {"n": 0},
    }

    errors = {}
    for t in TARGETS:
        errors[t] = [
            {
                "example_id": r["example_id"],
                "family": r["family"],
                "rule": r["rule"],
                "orbit": r["orbit"],
                "truth": _lab(t, r["truth"][t]),
                "pred": _lab(t, r["pred"][t]),
            }
            for r in records
            if _lab(t, r["truth"][t]) != _lab(t, r["pred"][t])
        ]
    rev_errors = [
        {"example_id": r["example_id"], "rule": r["rule"], "orbit": r["orbit"],
         "truth": r["truth"]["arrow"], "pred": r["pred"]["arrow"],
         "original_arrow": r["truth"].get("original_arrow"),
         "original_prediction": r["original_arrow_prediction"]}
        for r in reversed_records if r["truth"]["arrow"] != r["pred"]["arrow"]
    ]

    return {
        "n_examples": len(examples),
        "n_main": len(records),
        "n_reversed": len(reversed_records),
        "targets": metrics["targets"],
        "per_family": metrics["per_family"],
        "structured_families": metrics["structured_families"],
        "core_structured": metrics["core_structured"],
        "new_async_reversing": metrics["new_async_reversing"],
        "uniform_orbit_diagnostic": metrics["uniform_orbit_diagnostic"],
        "localized_orbit_analysis": metrics["localized_orbit_analysis"],
        "negative_controls": metrics["negative_controls"],
        "reversed_presentation": metrics["reversed_presentation"],
        "random_guessing_baselines": baselines,
        "errors": errors,
        "reversed_errors": rev_errors,
        "per_example": [
            {
                "example_id": r["example_id"],
                "family": r["family"],
                "rule": r["rule"],
                "orbit": r["orbit"],
                "truth": {t: r["truth"][t] for t in TARGETS},
                "pred": r["pred"],
                "features": r["features"],
                "orbit_consistency": r["truth"].get("orbit_consistency"),
            }
            for r in records
        ],
    }
