"""Evaluator for the Wave-4 R4 blinded reconstruction experiment (no port order).

Receives predictions and truth dicts only.  Reports:
  * preregistered target accuracies / confusion matrices / Wilson CIs;
  * localized-core symmetric-identifiable vs positional-inconsistent splits;
  * per-family, per-orbit and per-rule symmetry breakdowns;
  * negative controls;
  * random-guessing baselines (uniform chance, majority class, label-prior
    permutation, B=1000; Petersen 2025 Sec. 6 simulation-style protocol);
  * ordered->unordered arrow truth transitions and encoding-nonidentifiability
    counts.
"""

from __future__ import annotations

import math
import random
from collections import Counter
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
CORE_FAMILIES = {"ca", "async_rewrite", "constraint_network"}


def _norm_arity(v) -> str:
    return "unresolved" if v is None else str(v)


def _norm_obj(v) -> str:
    return str(bool(v))


def _lab(target: str, value) -> str:
    if target == "effective_arity":
        return _norm_arity(value)
    if target == "object_present":
        return _norm_obj(value)
    if target == "dimension":
        return "unresolved" if value is None else str(value)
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
        mat[idx[str(t)]][idx[str(p)]] += 1
    return {labels[i]: {labels[j]: mat[i][j] for j in range(len(labels)) if mat[i][j] > 0}
            for i in range(len(labels))}


def _wilson(k: int, n: int, z: float = 1.96) -> List[float]:
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return [round(max(0.0, center - half), 4), round(min(1.0, center + half), 4)]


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


def guessing_baselines(truths: List[str], preds: List[str], domain: List[str],
                       seed: int = 12345, B: int = 1000) -> dict:
    n = len(truths)
    if n == 0:
        return {"n": 0}
    obs = sum(1 for t, p in zip(truths, preds) if t == p) / n
    counts = Counter(truths)
    majority = counts.most_common(1)[0][0]
    majority_acc = counts[majority] / n
    rng = random.Random(seed)
    uaccs = []
    for _ in range(B):
        guesses = [rng.choice(domain) for _ in range(n)]
        uaccs.append(sum(1 for t, g in zip(truths, guesses) if t == g) / n)
    uaccs.sort()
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


def _per_family(records: List[dict]) -> Dict[str, dict]:
    out = {}
    for fam in sorted({r["family"] for r in records}):
        sub = [r for r in records if r["family"] == fam]
        entry = {"n": len(sub)}
        for target in TARGETS:
            entry[target + "_accuracy"] = round(_accuracy(
                [_lab(target, r["truth"][target]) for r in sub],
                [_lab(target, r["pred"][target]) for r in sub]), 4)
        out[fam] = entry
    return out


def evaluate(examples: List[dict], predictions: List[dict],
             guessing_B: int = 1000, guessing_seed: int = 20270104,
             block_name: str = "noports") -> dict:
    pred_by_id = {p["example_id"]: p for p in predictions}
    records = []
    for ex in examples:
        eid = ex["example_id"]
        if eid not in pred_by_id:
            raise KeyError(f"missing prediction for {eid}")
        rec = {
            "example_id": eid,
            "family": ex["truth"]["family"],
            "rule": ex["truth"]["rule"],
            "orbit": ex["truth"]["orbit"],
            "truth": ex["truth"],
            "pred": pred_by_id[eid]["predictions"],
            "features": pred_by_id[eid].get("features", {}),
        }
        records.append(rec)
    records.sort(key=lambda r: r["example_id"])

    core = [r for r in records if r["family"] in CORE_FAMILIES]
    controls = [r for r in records if r["family"].startswith("control_")]
    swap = [r for r in records if r["family"] in ("ca_reversible", "async_swap")]
    localized_core = [r for r in core if r["truth"].get("localized")]
    uniform_core = [r for r in core if not r["truth"].get("localized")]

    sym_id = [r for r in localized_core if r["truth"].get("symmetric_identifiable")]
    positional_inconsistent = [
        r for r in localized_core
        if r["truth"].get("positional_rule") and not r["truth"].get("symmetric_consistent")
    ]
    sym_consistent = [r for r in localized_core if r["truth"].get("symmetric_consistent")]
    sym_inconsistent = [r for r in localized_core if not r["truth"].get("symmetric_consistent")]

    loc = {
        "n": len(localized_core),
        "definition": "core structured families (ca, async_rewrite, constraint_network) with orbit != uniform",
        "targets": {t: _collection(localized_core, t) for t in TARGETS},
        "by_family": {},
        "by_orbit": {},
        "by_rule": {},
        "symmetric_identifiable": _collection(sym_id, "effective_arity"),
        "positional_inconsistent_boundary": {
            "n": len(positional_inconsistent),
            "definition": "localized core, positional rule, no consistent symmetric function exists",
            "effective_arity": _collection(positional_inconsistent, "effective_arity"),
            "unresolved_rate": round(sum(
                1 for r in positional_inconsistent if r["pred"]["effective_arity"] is None)
                / len(positional_inconsistent), 4) if positional_inconsistent else None,
        },
        "symmetric_consistent_split": {},
        "symmetric_inconsistent_split": {},
        "ordered_identifiability_split": {},
        "by_symmetry_class": {},
    }
    for label, cond in (("orbit_identifiable", True), ("underdetermined", False)):
        sub = [r for r in localized_core if bool(r["truth"].get("orbit_identifiable")) is cond]
        loc["ordered_identifiability_split"][label] = {
            "n": len(sub), **{t: _collection(sub, t) for t in TARGETS}}
    for fam in sorted(CORE_FAMILIES):
        sub = [r for r in localized_core if r["family"] == fam]
        loc["by_family"][fam] = {"n": len(sub), **{t: _collection(sub, t) for t in TARGETS}}
    for orb in sorted({r["orbit"] for r in core}):
        sub = [r for r in core if r["orbit"] == orb]
        loc["by_orbit"][orb] = {"n": len(sub), **{t: _collection(sub, t) for t in TARGETS}}
    for rule in sorted({r["rule"] for r in localized_core}):
        sub = [r for r in localized_core if r["rule"] == rule]
        loc["by_rule"][rule] = {
            "n": len(sub),
            "effective_arity_accuracy": _collection(sub, "effective_arity")["accuracy"],
            "positional_rule": bool(sub[0]["truth"].get("positional_rule")),
            "symmetric_consistent_rate": round(sum(
                1 for r in sub if r["truth"].get("symmetric_consistent")) / len(sub), 4),
        }
    for label, group in (("symmetric_consistent", sym_consistent),
                         ("symmetric_inconsistent", sym_inconsistent)):
        loc[f"{label}_split"] = {"n": len(group), **{t: _collection(group, t) for t in TARGETS}}
    for pos in (True, False):
        sub = [r for r in localized_core if bool(r["truth"].get("positional_rule")) is pos]
        loc["by_symmetry_class"]["positional" if pos else "symmetric"] = {
            "n": len(sub), **{t: _collection(sub, t) for t in TARGETS}}

    # ordered -> unordered arrow truth transitions within localized core
    arrow_transition = {}
    for r in localized_core:
        key = f"{r['truth'].get('arrow_ordered')}->{r['truth']['arrow']}"
        arrow_transition[key] = arrow_transition.get(key, 0) + 1
    ordered_directional = [r for r in localized_core if r["truth"].get("arrow_ordered") == "directional"]
    lost_directional = sum(1 for r in ordered_directional if r["truth"]["arrow"] != "directional")

    metrics = {
        "block": block_name,
        "n_examples": len(records),
        "targets": {t: _collection(records, t) for t in TARGETS},
        "per_family": _per_family(records),
        "core_structured": {
            "n": len(core),
            **{t + "_accuracy": round(_accuracy(
                [_lab(t, r["truth"][t]) for r in core],
                [_lab(t, r["pred"][t]) for r in core]), 4) for t in TARGETS},
        },
        "swap_families": {
            "n": len(swap),
            **{t + "_accuracy": round(_accuracy(
                [_lab(t, r["truth"][t]) for r in swap],
                [_lab(t, r["pred"][t]) for r in swap]), 4) for t in TARGETS},
            "by_family": _per_family(swap),
        },
        "uniform_orbit_diagnostic": {
            "n": len(uniform_core),
            **{t + "_accuracy": round(_accuracy(
                [_lab(t, r["truth"][t]) for r in uniform_core],
                [_lab(t, r["pred"][t]) for r in uniform_core]), 4) for t in TARGETS},
        },
        "localized_core_analysis": loc,
        "arrow_encoding_diagnostics": {
            "truth_arrow_counts_localized_core": dict(Counter(
                r["truth"]["arrow"] for r in localized_core)),
            "truth_arrow_ordered_counts_localized_core": dict(Counter(
                r["truth"].get("arrow_ordered") for r in localized_core)),
            "n_ordered_directional_localized_core": len(ordered_directional),
            "ordered_to_unordered_truth_transitions_localized_core": arrow_transition,
            "n_ordered_directional_localized_core": len(ordered_directional),
            "n_ordered_directional_lost": lost_directional,
            "fraction_ordered_directional_lost": round(
                lost_directional / len(ordered_directional), 4) if ordered_directional else None,
        },
        "encoding_nonidentifiability": {
            "n_localized_core": len(localized_core),
            "n_positional_rule_localized_core": sum(
                1 for r in localized_core if r["truth"].get("positional_rule")),
            "n_no_consistent_symmetric_function": len(sym_inconsistent),
            "fraction_no_consistent_symmetric_function": round(
                len(sym_inconsistent) / len(localized_core), 4) if localized_core else None,
            "n_symmetric_identifiable": len(sym_id),
            "fraction_symmetric_identifiable": round(
                len(sym_id) / len(localized_core), 4) if localized_core else None,
        },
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
    }

    def _baseline_set(recs):
        return {t: guessing_baselines(
            [_lab(t, r["truth"][t]) for r in recs],
            [_lab(t, r["pred"][t]) for r in recs],
            DOMAINS[t], seed=guessing_seed + 17 * len(recs) + len(t), B=guessing_B)
            for t in TARGETS}

    baselines = {
        "protocol": "uniform chance, majority class, label-prior permutation (B=%d); Petersen (2025) Sec. 6 simulation-based negative controls" % guessing_B,
        "overall": _baseline_set(records),
        "localized_core": _baseline_set(localized_core),
        "symmetric_identifiable": {
            "effective_arity": guessing_baselines(
                [_lab("effective_arity", r["truth"]["effective_arity"]) for r in sym_id],
                [_lab("effective_arity", r["pred"]["effective_arity"]) for r in sym_id],
                DOMAINS["effective_arity"], seed=guessing_seed + 501, B=guessing_B)
        },
        "negative_controls": _baseline_set(controls),
    }

    errors = {t: [
        {"example_id": r["example_id"], "family": r["family"], "rule": r["rule"],
         "orbit": r["orbit"], "truth": _lab(t, r["truth"][t]),
         "pred": _lab(t, r["pred"][t])}
        for r in records if _lab(t, r["truth"][t]) != _lab(t, r["pred"][t])
    ] for t in TARGETS}

    return {
        "n_examples": len(records),
        "targets": metrics["targets"],
        "per_family": metrics["per_family"],
        "core_structured": metrics["core_structured"],
        "swap_families": metrics["swap_families"],
        "uniform_orbit_diagnostic": metrics["uniform_orbit_diagnostic"],
        "localized_core_analysis": loc,
        "arrow_encoding_diagnostics": metrics["arrow_encoding_diagnostics"],
        "encoding_nonidentifiability": metrics["encoding_nonidentifiability"],
        "negative_controls": metrics["negative_controls"],
        "random_guessing_baselines": baselines,
        "errors": errors,
        "per_example": [
            {"example_id": r["example_id"], "family": r["family"], "rule": r["rule"],
             "orbit": r["orbit"],
             "truth": {t: r["truth"][t] for t in TARGETS},
             "arrow_ordered": r["truth"].get("arrow_ordered"),
             "positional_rule": r["truth"].get("positional_rule"),
             "symmetric_consistent": r["truth"].get("symmetric_consistent"),
             "symmetric_identifiable": r["truth"].get("symmetric_identifiable"),
             "consistent_symmetric_arities": r["truth"].get("consistent_symmetric_arities"),
             "pred": r["pred"], "features": r["features"]}
            for r in records
        ],
    }
