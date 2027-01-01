"""Evaluation, glossary and leakage probes for C7 observer sensitivity.

This module is evaluator-side: it reads the existing Round 2 C2 public finite
worlds plus their committed private truth, hashes public inputs, scores the
public-only observer variants produced by ``c7_observers`` / ``observer_cli``,
and runs exact leakage/sensitivity probes.  It does not modify Round 2 files.
"""
from __future__ import annotations

import hashlib
import json
import random
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import c7_observers as O

SCORED_FIELDS = O.SCORED_FIELDS
PRIMARY_FIELDS = O.PRIMARY_FIELDS
TARGETS = ("persistent_org", "generative", "organization_class")
STRUCTURAL_FIELDS = (
    "reachable_state_count",
    "terminal_scc_count",
    "max_terminal_state_count",
    "terminal_total_states",
    "max_terminal_core_size",
    "max_terminal_union_support",
    "min_terminal_active",
    "max_terminal_active",
    "organization_signature",
)
PUBLIC_WORLD_KEYS = {
    "id", "site_count", "action_count", "initial_index", "states", "transitions"
}


def canonical_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def sha256_obj(obj: Any) -> str:
    return sha256_bytes(canonical_bytes(obj))


def load_source(source_dir: Path) -> Dict[str, Any]:
    public_dir = source_dir / "public"
    private_dir = source_dir / "private"
    files = {
        "train": public_dir / "train.json",
        "queries": public_dir / "queries.json",
        "schema": public_dir / "measurement_schema.json",
        "truth": private_dir / "truth.json",
    }
    docs = {name: json.loads(path.read_text()) for name, path in files.items()}
    truth_records = docs["truth"]["provenance"]["truth_records"]
    truth_by_id = {r["id"]: r for r in truth_records}
    return {
        "source_dir": source_dir,
        "public_dir": public_dir,
        "private_dir": private_dir,
        "files": files,
        "file_sha256": {name: sha256_file(path) for name, path in files.items()},
        "train_doc": docs["train"],
        "queries_doc": docs["queries"],
        "schema_doc": docs["schema"],
        "truth_doc": docs["truth"],
        "truth_records": truth_records,
        "truth_by_id": truth_by_id,
        "train_worlds": docs["train"]["worlds"],
        "query_worlds": docs["queries"]["worlds"],
        "train_truth": {r["id"]: r for r in truth_records if r["split"] == "train"},
        "query_truth": {r["id"]: r for r in truth_records if r["split"] == "query"},
    }


# ---------------------------------------------------------------------------
# Scoring pure observer variants
# ---------------------------------------------------------------------------

def _field_match(a: Any, b: Any) -> bool:
    return a == b


def _flip_counts(base_vals: Sequence[Any], var_vals: Sequence[Any]) -> Dict[str, Any]:
    flips = [
        {"index": i, "base": base_vals[i], "variant": var_vals[i]}
        for i in range(len(base_vals))
        if base_vals[i] != var_vals[i]
    ]
    return {
        "total": len(base_vals),
        "agreement_count": len(base_vals) - len(flips),
        "flip_count": len(flips),
        "false_to_true": sum(1 for f in flips if not f["base"] and f["variant"]),
        "true_to_false": sum(1 for f in flips if f["base"] and not f["variant"]),
        "examples": flips[:5],
    }


def _accuracy(preds: Sequence[Any], truth: Sequence[Any]) -> int:
    return sum(1 for p, t in zip(preds, truth) if p == t)


def _truth_primary_lists(truth_by_id: Dict[str, Any], worlds: Sequence[Dict[str, Any]]):
    ids = [w["id"] for w in worlds]
    return {
        f: [truth_by_id[i]["truth"][f] for i in ids] for f in SCORED_FIELDS
    }


def score_bundle(bundle: Dict[str, Any], truth_by_id: Dict[str, Any]) -> Dict[str, Any]:
    worlds = bundle["worlds"]
    ids = [w["id"] for w in worlds]
    truth = _truth_primary_lists(truth_by_id, worlds)
    results: Dict[str, Any] = {
        "world_count": len(worlds),
        "primary": {},
        "procedures": {},
        "definition_variants": {},
        "horizons": {},
        "action_union": {},
        "action_prefix": {},
        "single_action": {},
        "site_prefix": {},
        "site_projection_all_pairs": {},
        "weight": {},
        "initial_oblivious": {},
        "graph_only": {},
    }

    # Primary exactness
    field_matches = {f: 0 for f in PRIMARY_FIELDS}
    mismatches: List[Dict[str, Any]] = []
    for rec in worlds:
        tid = rec["id"]
        pred = rec["primary"]
        tru = truth_by_id[tid]["truth"]
        for f in PRIMARY_FIELDS:
            pv = pred.get(f)
            tv = tru.get(f) if f in tru else tru.get("initial_active")
            if f == "initial_active":
                tv = truth_by_id[tid]["truth"]["initial_active"]
            ok = _field_match(pv, tv)
            field_matches[f] += int(ok)
            if not ok and len(mismatches) < 10:
                mismatches.append({"id": tid, "field": f, "pred": pv, "truth": tv})
    results["primary"] = {
        "exact_field_matches": field_matches,
        "total_field_checks": len(worlds) * len(PRIMARY_FIELDS),
        "total_field_matches": sum(field_matches.values()),
        "mismatch_count": len(mismatches),
        "mismatch_examples": mismatches,
        "all_fields_exact": all(v == len(worlds) for v in field_matches.values()),
    }

    # Procedure invariance: every procedure equals primary on all fields
    proc_checks = {p: {"worlds_equal": 0, "field_mismatches": 0, "examples": []} for p in O.EXACT_PROCEDURES}
    for rec in worlds:
        base = rec["primary"]
        for p in O.EXACT_PROCEDURES:
            other = rec["procedures"][p]
            ok_world = True
            for f in PRIMARY_FIELDS:
                if other.get(f) != base.get(f):
                    ok_world = False
                    proc_checks[p]["field_mismatches"] += 1
                    if len(proc_checks[p]["examples"]) < 5:
                        proc_checks[p]["examples"].append(
                            {"id": rec["id"], "field": f, "base": base.get(f), "other": other.get(f)}
                        )
            proc_checks[p]["worlds_equal"] += int(ok_world)
    results["procedures"] = {
        "procedures": proc_checks,
        "all_procedures_equal_primary": all(
            v["worlds_equal"] == len(worlds) for v in proc_checks.values()
        ),
    }

    # Definition variants flips vs truth primary (use truth as reference)
    variant_names = sorted(worlds[0]["definitions"].keys()) if worlds else []
    def_out = {}
    for name in variant_names:
        vals = [rec["definitions"][name] for rec in worlds]
        base_key = "persistent_org" if name.startswith("persistent_") else "generative"
        if base_key not in truth:
            continue
        flips = _flip_counts([bool(x) for x in truth[base_key]], vals)
        def_out[name] = flips
    results["definition_variants"] = def_out

    # Horizon accuracy (fixed h=0..6; plus per-world max depth full control)
    max_depth_by_id = {rec["id"]: rec["primary"].get("max_depth", None) for rec in worlds}
    # max depth not stored; recompute from public? Passed separately? Use horizon record keys.
    horizon_names = sorted({h for rec in worlds for h in rec["horizons"].keys()}, key=int)
    horizon_out: Dict[str, Any] = {}
    for h in horizon_names:
        if not all(h in rec["horizons"] for rec in worlds):
            continue
        preds_p = [rec["horizons"][h]["persistent_org"] for rec in worlds]
        preds_g = [rec["horizons"][h]["generative"] for rec in worlds]
        preds_r = [rec["horizons"][h]["recurrent_activity"] for rec in worlds]
        preds_c = [rec["horizons"][h]["organization_class"] for rec in worlds]
        retained = [rec["horizons"][h].get("states_retained") for rec in worlds]
        full_counts = [rec["primary"]["reachable_state_count"] for rec in worlds]
        horizon_out[h] = {
            "worlds_truncated": sum(1 for r, f in zip(retained, full_counts) if r is not None and r < f),
            "sum_states_retained": sum(r for r in retained if r is not None),
            "persistent_accuracy": _accuracy(preds_p, truth["persistent_org"]),
            "generative_accuracy": _accuracy(preds_g, truth["generative"]),
            "recurrent_activity_accuracy": _accuracy(preds_r, truth["recurrent_activity"]),
            "organization_class_accuracy": _accuracy(preds_c, truth["organization_class"]),
            "persistent_flips": _flip_counts(truth["persistent_org"], preds_p),
            "generative_flips": _flip_counts(truth["generative"], preds_g),
            "class_flips": _flip_counts(truth["organization_class"], preds_c),
        }
    results["horizons"] = horizon_out

    # Action union
    au_p = [rec["action_union"]["persistent_org"] for rec in worlds]
    au_g = [rec["action_union"]["generative"] for rec in worlds]
    au_r = [rec["action_union"]["recurrent_activity"] for rec in worlds]
    au_c = [rec["action_union"]["organization_class"] for rec in worlds]
    au_exact_fields = 0
    for rec in worlds:
        tid = rec["id"]
        tru = truth_by_id[tid]["truth"]
        for f in PRIMARY_FIELDS:
            if rec["action_union"].get(f) == tru.get(f):
                au_exact_fields += 1
    results["action_union"] = {
        "persistent_accuracy": _accuracy(au_p, truth["persistent_org"]),
        "generative_accuracy": _accuracy(au_g, truth["generative"]),
        "recurrent_activity_accuracy": _accuracy(au_r, truth["recurrent_activity"]),
        "organization_class_accuracy": _accuracy(au_c, truth["organization_class"]),
        "persistent_flips": _flip_counts(truth["persistent_org"], au_p),
        "generative_flips": _flip_counts(truth["generative"], au_g),
        "class_flips": _flip_counts(truth["organization_class"], au_c),
        "exact_field_matches": au_exact_fields,
        "exact_field_checks": len(worlds) * len(PRIMARY_FIELDS),
        "all_fields_exact": au_exact_fields == len(worlds) * len(PRIMARY_FIELDS),
    }

    # Action prefix k=1..3
    prefix_keys = sorted({k for rec in worlds for k in rec["action_prefix"].keys()}, key=int)
    for k in prefix_keys:
        if not all(k in rec["action_prefix"] for rec in worlds):
            continue
        pp = [rec["action_prefix"][k]["persistent_org"] for rec in worlds]
        pg = [rec["action_prefix"][k]["generative"] for rec in worlds]
        pc = [rec["action_prefix"][k]["organization_class"] for rec in worlds]
        results["action_prefix"][k] = {
            "persistent_accuracy": _accuracy(pp, truth["persistent_org"]),
            "generative_accuracy": _accuracy(pg, truth["generative"]),
            "organization_class_accuracy": _accuracy(pc, truth["organization_class"]),
            "persistent_flips": _flip_counts(truth["persistent_org"], pp),
            "class_flips": _flip_counts(truth["organization_class"], pc),
        }

    # Single-action summaries
    single_counts = Counter()
    any_p = any_g = any_c = 0
    for rec in worlds:
        s = rec["single_action_summary"]
        single_counts[s["action_count"]] += 1
        any_p += int(s["any_matching"]["persistent_org"])
        any_g += int(s["any_matching"]["generative"])
        any_c += int(s["any_matching"]["organization_class"])
    results["single_action"] = {
        "world_count": len(worlds),
        "action_counts": dict(sorted(single_counts.items())),
        "any_single_action_matches_persistent": any_p,
        "any_single_action_matches_generative": any_g,
        "any_single_action_matches_class": any_c,
    }

    # Site prefix k=1,2,4 and full k=n
    for k in ("1", "2", "4"):
        if not all(k in rec["site_prefix"] for rec in worlds):
            continue
        pp = [rec["site_prefix"][k]["profile"]["persistent_org"] for rec in worlds]
        pg = [rec["site_prefix"][k]["profile"]["generative"] for rec in worlds]
        pc = [rec["site_prefix"][k]["profile"]["organization_class"] for rec in worlds]
        lump = sum(int(rec["site_prefix"][k]["strongly_lumpable_actionwise"]) for rec in worlds)
        results["site_prefix"][k] = {
            "persistent_accuracy": _accuracy(pp, truth["persistent_org"]),
            "generative_accuracy": _accuracy(pg, truth["generative"]),
            "organization_class_accuracy": _accuracy(pc, truth["organization_class"]),
            "strongly_lumpable_worlds": lump,
            "mean_projected_state_count": str(
                Fraction(sum(rec["site_prefix"][k]["projected_state_count"] for rec in worlds), len(worlds))
            ),
            "persistent_flips": _flip_counts(truth["persistent_org"], pp),
            "class_flips": _flip_counts(truth["organization_class"], pc),
        }
    # full k = site_count control
    full_site_preds = []
    full_site_exact_fields = 0
    for rec in worlds:
        k = str(rec["primary"]["n_sites"])
        prof = rec["site_prefix"][k]["profile"]
        full_site_preds.append(prof)
        for f in PRIMARY_FIELDS:
            if prof[f] == rec["primary"][f]:
                full_site_exact_fields += 1
    results["site_prefix"]["full_site_count_control"] = {
        "worlds": len(worlds),
        "exact_field_checks": len(worlds) * len(PRIMARY_FIELDS),
        "exact_field_matches": full_site_exact_fields,
        "worlds_exact": sum(
            1 for rec, prof in zip(worlds, full_site_preds)
            if all(prof[f] == rec["primary"][f] for f in PRIMARY_FIELDS)
        ),
    }

    # All size-2 site subset summary
    results["site_projection_all_pairs"] = {
        "worlds_any_persistent_match": sum(
            int(rec["site_projection_all_pairs"]["any_persistent_match"]) for rec in worlds
        ),
        "worlds_any_generative_match": sum(
            int(rec["site_projection_all_pairs"]["any_generative_match"]) for rec in worlds
        ),
        "worlds_any_class_match": sum(
            int(rec["site_projection_all_pairs"]["any_class_match"]) for rec in worlds
        ),
        "worlds_all_class_match": sum(
            int(rec["site_projection_all_pairs"]["all_class_match"]) for rec in worlds
        ),
        "worlds_any_lumpable": sum(
            int(rec["site_projection_all_pairs"]["any_lumpable"]) for rec in worlds
        ),
        "total_subsets": sum(
            rec["site_projection_all_pairs"]["subset_count"] for rec in worlds
        ),
    }

    # Weight projection
    w_act = [rec["weight"]["weight_recurrent_activity"] for rec in worlds]
    w_pers = [rec["weight"]["weight_persistent_has_positive"] for rec in worlds]
    w_core = [rec["weight"]["weight_persistent_core_all_positive"] for rec in worlds]
    w_gen = [rec["weight"]["weight_generative_max_gt_initial"] for rec in worlds]
    w_abs = [rec["weight"]["lumped_absorbing_zero"] for rec in worlds]
    results["weight"] = {
        "recurrent_activity_accuracy": _accuracy(w_act, truth["recurrent_activity"]),
        "persistent_has_positive_accuracy": _accuracy(w_pers, truth["persistent_org"]),
        "persistent_has_positive_flips": _flip_counts(truth["persistent_org"], w_pers),
        "persistent_core_all_positive_accuracy": _accuracy(w_core, truth["persistent_org"]),
        "persistent_core_all_positive_flips": _flip_counts(truth["persistent_org"], w_core),
        "generative_accuracy": _accuracy(w_gen, truth["generative"]),
        "generative_flips": _flip_counts(truth["generative"], w_gen),
        "worlds_with_lumped_absorbing_zero": sum(int(x) for x in w_abs),
    }

    # Initial-oblivious profile
    struct_matches = {f: 0 for f in STRUCTURAL_FIELDS}
    persist_obliv_match = 0
    recur_obliv_match = 0
    gen_obliv_match = 0
    class_obliv_match = 0
    for rec in worlds:
        tid = rec["id"]
        pred = rec["initial_oblivious"]
        tru = truth_by_id[tid]["truth"]
        for f in STRUCTURAL_FIELDS:
            struct_matches[f] += int(pred[f] == tru[f])
        persist_obliv_match += int(pred["persistent_org"] == tru["persistent_org"])
        recur_obliv_match += int(pred["recurrent_activity"] == tru["recurrent_activity"])
        gen_obliv_match += int(pred["generative"] == tru["generative"])
        class_obliv_match += int(pred["organization_class"] == tru["organization_class"])
    results["initial_oblivious"] = {
        "structural_field_matches": struct_matches,
        "structural_field_checks": len(worlds) * len(STRUCTURAL_FIELDS),
        "structural_all_exact": all(v == len(worlds) for v in struct_matches.values()),
        "persistent_accuracy": persist_obliv_match,
        "recurrent_activity_accuracy": recur_obliv_match,
        "generative_accuracy": gen_obliv_match,
        "organization_class_accuracy": class_obliv_match,
        "generative_flips": _flip_counts(
            truth["generative"], [rec["initial_oblivious"]["generative"] for rec in worlds]
        ),
        "class_flips": _flip_counts(
            truth["organization_class"], [rec["initial_oblivious"]["organization_class"] for rec in worlds]
        ),
    }

    # Graph-only structural observer
    graph_fields = (
        "reachable_state_count", "terminal_scc_count",
        "max_terminal_state_count", "terminal_total_states",
    )
    gmatches = {f: 0 for f in graph_fields}
    for rec in worlds:
        tid = rec["id"]
        pred = rec["graph_only"]
        tru = truth_by_id[tid]["truth"]
        for f in graph_fields:
            gmatches[f] += int(pred[f] == tru[f])
    results["graph_only"] = {
        "structural_field_matches": gmatches,
        "structural_field_checks": len(worlds) * len(graph_fields),
        "all_exact": all(v == len(worlds) for v in gmatches.values()),
        "note": "graph-only observer cannot see site-state bits; active/core/class targets are not defined for it",
    }
    # core-size threshold sweep (reproduces C2 sensitivity convention)
    max_core_max = max((rec["primary"]["max_terminal_core_size"] for rec in worlds), default=0)
    sweep = {}
    for t in range(0, max(8, max_core_max) + 1):
        vals = [rec["primary"]["max_terminal_core_size"] >= t for rec in worlds]
        sweep[str(t)] = {
            "true_count": sum(1 for v in vals if v),
            "flip_count_vs_threshold_1": sum(
                1 for v, b in zip(vals, truth["persistent_org"]) if v != b
            ),
        }
    results["core_threshold_sweep"] = sweep
    return results


# ---------------------------------------------------------------------------
# Descriptor / surface-feature baselines (trained on public train labels)
# ---------------------------------------------------------------------------

FEATURE_ORDER = [
    "n_sites", "action_count", "initial_active", "reachable_state_count",
    "max_reachable_active", "min_reachable_active", "reachable_fraction",
    "initial_active_fraction", "max_active_fraction", "n_state_changing_actions",
    "total_distinct_successor_counts", "mean_distinct_successors",
    "n_self_loop_transitions", "fraction_self_loop",
    "n_states_all_actions_self_loop", "n_distinct_active_counts",
    "n_constant_sites", "constant_site_fraction",
]


def _as_fraction(v: Any) -> Fraction:
    if isinstance(v, Fraction):
        return v
    if isinstance(v, bool):
        return Fraction(int(v))
    if isinstance(v, int):
        return Fraction(v)
    return Fraction(str(v))


def feature_vector(world: Dict[str, Any]) -> List[Fraction]:
    f = O.public_features(world)
    return [_as_fraction(f[k]) for k in FEATURE_ORDER]


def _majority(values: Sequence[Any]) -> Any:
    counts = Counter(values)
    # deterministic tie-break: larger count, then str(value)
    return sorted(counts.items(), key=lambda kv: (-kv[1], str(kv[0])))[0][0]


def _majority_with_count(values: Sequence[Any]) -> Tuple[Any, int]:
    counts = Counter(values)
    val = sorted(counts.items(), key=lambda kv: (-kv[1], str(kv[0])))[0][0]
    return val, counts[val]


def descriptor_key_lookup_fit_predict(
    train_worlds: Sequence[Dict[str, Any]],
    train_truth: Dict[str, Any],
    query_worlds: Sequence[Dict[str, Any]],
    field: str,
) -> Dict[str, Any]:
    train_groups: Dict[Tuple[int, ...], List[Any]] = defaultdict(list)
    for w in train_worlds:
        train_groups[O.descriptor_key(w)].append(train_truth[w["id"]]["truth"][field])
    global_major = _majority([train_truth[w["id"]]["truth"][field] for w in train_worlds])
    preds = []
    seen_groups = 0
    for w in query_worlds:
        key = O.descriptor_key(w)
        vals = train_groups.get(key)
        if vals:
            seen_groups += 1
            preds.append(_majority(vals))
        else:
            preds.append(global_major)
    return {
        "predictions": preds,
        "global_majority": global_major,
        "query_worlds_with_seen_descriptor_group": seen_groups,
    }


def knn_predict(
    train_worlds: Sequence[Dict[str, Any]],
    train_truth: Dict[str, Any],
    query_worlds: Sequence[Dict[str, Any]],
    field: str,
    k: int = 1,
    features_fn=feature_vector,
) -> Dict[str, Any]:
    Xtr = [[_as_fraction(v) for v in features_fn(w)] for w in train_worlds]
    Xq = [[_as_fraction(v) for v in features_fn(w)] for w in query_worlds]
    ytr = [train_truth[w["id"]]["truth"][field] for w in train_worlds]
    nfeat = len(Xtr[0]) if Xtr else 0
    ranges = []
    for j in range(nfeat):
        vals = [row[j] for row in Xtr]
        mn, mx = min(vals), max(vals)
        ranges.append(mx - mn)
    preds = []
    tie_majority_preds = []
    tie_count = 0
    for row in Xq:
        dists = []
        for idx, trow in enumerate(Xtr):
            d = Fraction(0)
            for j in range(nfeat):
                if ranges[j] != 0:
                    d += abs((row[j] - trow[j]) / ranges[j])
            dists.append((d, idx))
        dists.sort(key=lambda x: (x[0], x[1]))
        best_d = dists[0][0]
        tied = [idx for d, idx in dists if d == best_d]
        if len(tied) > 1:
            tie_count += 1
        neigh = [ytr[idx] for _, idx in dists[:k]]
        preds.append(_majority(neigh))
        tie_majority_preds.append(_majority([ytr[idx] for idx in tied]))
    return {
        "predictions": preds,
        "tie_majority_predictions": tie_majority_preds,
        "tie_worlds": tie_count,
    }


def stump_fit_predict(
    train_worlds: Sequence[Dict[str, Any]],
    train_truth: Dict[str, Any],
    query_worlds: Sequence[Dict[str, Any]],
    field: str,
) -> Dict[str, Any]:
    Xtr = [feature_vector(w) for w in train_worlds]
    Xq = [feature_vector(w) for w in query_worlds]
    ytr = [train_truth[w["id"]]["truth"][field] for w in train_worlds]
    global_major = _majority(ytr)
    base_error = sum(1 for y in ytr if y != global_major)
    best = None  # (error, j, threshold, left_label, right_label)
    for j in range(len(FEATURE_ORDER)):
        vals = sorted({row[j] for row in Xtr})
        if len(vals) < 2:
            continue
        for a, b in zip(vals, vals[1:]):
            thr = (a + b) / 2
            left = [ytr[i] for i in range(len(ytr)) if Xtr[i][j] <= thr]
            right = [ytr[i] for i in range(len(ytr)) if Xtr[i][j] > thr]
            if not left or not right:
                continue
            lm, rm = _majority(left), _majority(right)
            err = sum(1 for y in left if y != lm) + sum(1 for y in right if y != rm)
            cand = (err, j, thr, lm, rm)
            if best is None or cand < best:
                best = cand
    if best is None or best[0] >= base_error:
        return {
            "constant": True,
            "prediction": global_major,
            "train_error": base_error,
            "predictions": [global_major] * len(Xq),
        }
    err, j, thr, lm, rm = best
    preds = [lm if row[j] <= thr else rm for row in Xq]
    return {
        "constant": False,
        "feature": FEATURE_ORDER[j],
        "feature_index": j,
        "threshold": str(thr),
        "left": lm,
        "right": rm,
        "train_error": err,
        "predictions": preds,
    }


def tree_fit_predict(
    train_worlds: Sequence[Dict[str, Any]],
    train_truth: Dict[str, Any],
    query_worlds: Sequence[Dict[str, Any]],
    field: str,
    max_depth: int = 2,
) -> Dict[str, Any]:
    Xtr = [feature_vector(w) for w in train_worlds]
    Xq = [feature_vector(w) for w in query_worlds]
    ytr = [train_truth[w["id"]]["truth"][field] for w in train_worlds]

    def build(indices: List[int], depth: int) -> Dict[str, Any]:
        labels = [ytr[i] for i in indices]
        pred, pred_count = _majority_with_count(labels)
        node = {
            "leaf": True,
            "prediction": pred,
            "n": len(indices),
            "counts": {str(k): v for k, v in sorted(Counter(labels).items(), key=lambda kv: str(kv[0]))},
        }
        if depth >= max_depth or len(set(labels)) <= 1 or len(indices) < 2:
            return node
        node_err = len(labels) - pred_count
        best = None
        for j in range(len(FEATURE_ORDER)):
            vals = sorted({Xtr[i][j] for i in indices})
            if len(vals) < 2:
                continue
            for a, b in zip(vals, vals[1:]):
                thr = (a + b) / 2
                left = [i for i in indices if Xtr[i][j] <= thr]
                right = [i for i in indices if Xtr[i][j] > thr]
                if not left or not right:
                    continue
                lpred, lcnt = _majority_with_count([ytr[i] for i in left])
                rpred, rcnt = _majority_with_count([ytr[i] for i in right])
                err = (len(left) - lcnt) + (len(right) - rcnt)
                cand = (err, j, thr)
                if best is None or cand < best[0]:
                    best = (cand, left, right)
        if best is None or best[0][0] >= node_err:
            return node
        (err, j, thr), left, right = best
        return {
            "leaf": False,
            "feature": FEATURE_ORDER[j],
            "feature_index": j,
            "threshold": str(thr),
            "n": len(indices),
            "error": int(err),
            "left": build(left, depth + 1),
            "right": build(right, depth + 1),
        }

    tree = build(list(range(len(ytr))), 0)

    def predict_one(tree_node: Dict[str, Any], row: Sequence[Fraction]) -> Any:
        node = tree_node
        while not node.get("leaf", True):
            j = int(node["feature_index"])
            thr = Fraction(node["threshold"])
            node = node["left"] if row[j] <= thr else node["right"]
        return node["prediction"]

    preds = [predict_one(tree, row) for row in Xq]
    return {"tree": tree, "predictions": preds}


def impoverished_baselines(
    train_worlds: Sequence[Dict[str, Any]],
    train_truth: Dict[str, Any],
    query_worlds: Sequence[Dict[str, Any]],
    query_truth: Dict[str, Any],
) -> Dict[str, Any]:
    truth_q = {w["id"]: query_truth[w["id"]]["truth"] for w in query_worlds}
    out: Dict[str, Any] = {"targets": {}, "descriptor_groups": {}, "provenance": {}, "id_order": {}}

    # Descriptor groups and oracle ceiling
    query_groups: Dict[Tuple[int, ...], List[str]] = defaultdict(list)
    train_groups: Dict[Tuple[int, ...], List[str]] = defaultdict(list)
    for w in query_worlds:
        query_groups[O.descriptor_key(w)].append(w["id"])
    for w in train_worlds:
        train_groups[O.descriptor_key(w)].append(w["id"])
    group_conflicts = {f: 0 for f in TARGETS}
    oracle_correct = {f: 0 for f in TARGETS}
    for key, ids in query_groups.items():
        for f in TARGETS:
            vals = [truth_q[i][f] for i in ids]
            oracle_correct[f] += max(Counter(vals).values())
            if len(set(vals)) > 1:
                group_conflicts[f] += 1
    out["descriptor_groups"] = {
        "query_group_count": len(query_groups),
        "train_group_count": len(train_groups),
        "query_world_count": len(query_worlds),
        "conflicting_groups": group_conflicts,
        "oracle_group_majority_ceiling_correct": oracle_correct,
        "oracle_group_majority_ceiling_accuracy": {
            f: str(Fraction(oracle_correct[f], len(query_worlds))) for f in TARGETS
        },
    }

    # Baselines per target
    for f in TARGETS:
        yq = [truth_q[w["id"]][f] for w in query_worlds]
        majority_val = _majority([train_truth[w["id"]]["truth"][f] for w in train_worlds])
        baseline = {
            "train_majority_prediction": majority_val,
            "train_majority_correct": _accuracy([majority_val] * len(query_worlds), yq),
        }
        lookup = descriptor_key_lookup_fit_predict(train_worlds, train_truth, query_worlds, f)
        baseline["descriptor_majority_lookup_correct"] = _accuracy(lookup["predictions"], yq)
        baseline["descriptor_lookup_seen_groups"] = lookup["query_worlds_with_seen_descriptor_group"]
        knn1 = knn_predict(train_worlds, train_truth, query_worlds, f, k=1)
        baseline["knn1_18surface_correct"] = _accuracy(knn1["predictions"], yq)
        baseline["knn1_18surface_tie_majority_correct"] = _accuracy(
            knn1["tie_majority_predictions"], yq
        )
        baseline["knn1_18surface_tie_worlds"] = knn1["tie_worlds"]
        knn1_five = knn_predict(
            train_worlds, train_truth, query_worlds, f, k=1,
            features_fn=lambda w: list(O.descriptor_key(w)),
        )
        baseline["knn1_descriptor5_correct"] = _accuracy(knn1_five["predictions"], yq)
        baseline["knn1_descriptor5_tie_majority_correct"] = _accuracy(
            knn1_five["tie_majority_predictions"], yq
        )
        baseline["knn1_descriptor5_tie_worlds"] = knn1_five["tie_worlds"]
        knn3 = knn_predict(train_worlds, train_truth, query_worlds, f, k=3)
        baseline["knn3_18surface_correct"] = _accuracy(knn3["predictions"], yq)
        stump = stump_fit_predict(train_worlds, train_truth, query_worlds, f)
        baseline["stump_correct"] = _accuracy(stump["predictions"], yq)
        baseline["stump_model"] = {k: v for k, v in stump.items() if k != "predictions"}
        tree = tree_fit_predict(train_worlds, train_truth, query_worlds, f, max_depth=2)
        baseline["surface_tree_depth2_correct"] = _accuracy(tree["predictions"], yq)
        baseline["surface_tree_depth2_model"] = tree["tree"]
        out["targets"][f] = baseline

    # Provenance leakage via descriptor groups / public initial state
    attrs = ["rule_family", "fabric", "initial_kind", "n_sites", "heldout_rule", "heldout_fabric", "heldout_size"]
    prov = {}
    for attr in attrs:
        # query oracle group majority purity using true provenance
        correct = 0
        pure_groups = 0
        for key, ids in query_groups.items():
            vals = [query_truth[i][attr] for i in ids]
            correct += max(Counter(vals).values())
            if len(set(vals)) == 1:
                pure_groups += 1
        # train->query descriptor lookup for provenance
        train_prov_groups = defaultdict(list)
        for w in train_worlds:
            train_prov_groups[O.descriptor_key(w)].append(train_truth[w["id"]][attr])
        train_global = _majority([train_truth[w["id"]][attr] for w in train_worlds])
        lookup_correct = 0
        for w in query_worlds:
            key = O.descriptor_key(w)
            vals = train_prov_groups.get(key)
            pred = _majority(vals) if vals else train_global
            lookup_correct += int(pred == query_truth[w["id"]][attr])
        prov[attr] = {
            "query_distinct_values": len({query_truth[w["id"]][attr] for w in query_worlds}),
            "oracle_group_majority_correct": correct,
            "oracle_group_majority_accuracy": str(Fraction(correct, len(query_worlds))),
            "pure_query_groups": pure_groups,
            "train_descriptor_lookup_correct": lookup_correct,
            "train_descriptor_lookup_accuracy": str(Fraction(lookup_correct, len(query_worlds))),
        }
    # initial_kind directly readable from public initial state
    inferred_init_correct = 0
    for w in query_worlds:
        states = [tuple(int(v) for v in s) for s in w["states"]]
        init_active = sum(states[int(w["initial_index"])])
        n = len(states[0])
        inferred = "init_all0" if init_active == 0 else ("init_all1" if init_active == n else "init_other")
        inferred_init_correct += int(inferred == query_truth[w["id"]]["initial_kind"])
    prov["public_initial_state_inferred_initial_kind_correct"] = inferred_init_correct
    prov["public_initial_state_inferred_initial_kind_accuracy"] = str(
        Fraction(inferred_init_correct, len(query_worlds))
    )
    out["provenance"] = prov

    # ID / file-order leakage probes using simple stumps
    def id_num(world: Dict[str, Any]) -> int:
        digits = "".join(ch for ch in str(world["id"]) if ch.isdigit())
        return int(digits) if digits else -1

    train_ids = [id_num(w) for w in train_worlds]
    query_ids = [id_num(w) for w in query_worlds]
    train_pos = list(range(len(train_worlds)))
    query_pos = list(range(len(query_worlds)))
    for f in TARGETS:
        ytr = [train_truth[w["id"]]["truth"][f] for w in train_worlds]
        yq = [truth_q[w["id"]][f] for w in query_worlds]
        global_major = _majority(ytr)
        base_acc = _accuracy([global_major] * len(query_worlds), yq)
        record = {"majority_correct": base_acc}
        for name, xtr, xq in (("id_number", train_ids, query_ids), ("file_position", train_pos, query_pos)):
            vals = sorted(set(xtr))
            best = None
            if len(vals) >= 2:
                for a, b in zip(vals, vals[1:]):
                    thr = (a + b) / 2
                    left = [ytr[i] for i in range(len(ytr)) if xtr[i] <= thr]
                    right = [ytr[i] for i in range(len(ytr)) if xtr[i] > thr]
                    if not left or not right:
                        continue
                    lm, rm = _majority(left), _majority(right)
                    err = sum(1 for y in left if y != lm) + sum(1 for y in right if y != rm)
                    cand = (err, thr, lm, rm)
                    if best is None or cand < best:
                        best = cand
            if best is None:
                preds = [global_major] * len(query_worlds)
                model = {"constant": True}
            else:
                _, thr, lm, rm = best
                preds = [lm if x <= thr else rm for x in xq]
                model = {"constant": False, "threshold": str(thr), "left": lm, "right": rm}
            record[name] = {
                "query_correct": _accuracy(preds, yq),
                "model": model,
            }
        out["id_order"][f] = record
    return out


# ---------------------------------------------------------------------------
# Leakage probes: token scan, decoys, ordering/salt, relabeling, duplicates
# ---------------------------------------------------------------------------

def token_scan(public_docs: Dict[str, Any], raw_bytes: Dict[str, bytes]) -> Dict[str, Any]:
    provenance_tokens = [
        "rule_const0", "rule_const1", "rule_identity", "rule_negate",
        "rule_or_neighbors", "rule_anti_majority_neighbors",
        "rule_parity_neighbors", "rule_not_all_neighbors",
        "rule_exact_half_neighbors", "fabric_cycle", "fabric_complete",
        "fabric_circulant", "fabric_class", "init_all0", "init_all1",
        "heldout_rule", "heldout_fabric", "heldout_size", "rule_family",
        "rule_neighbor_only_table", "truth_record", "private/", "data/private",
    ]
    token_hits: Dict[str, Dict[str, int]] = {}
    for name, data in raw_bytes.items():
        hits = {}
        for tok in provenance_tokens:
            c = data.count(tok.encode("utf-8"))
            if c:
                hits[tok] = c
        token_hits[name] = hits
    key_violations = []
    for split, doc in (("train", public_docs["train_doc"]), ("queries", public_docs["queries_doc"])):
        for w in doc["worlds"]:
            keys = set(w.keys())
            if keys != PUBLIC_WORLD_KEYS:
                key_violations.append({"split": split, "id": w["id"], "keys": sorted(keys)})
    return {
        "provenance_token_hits": token_hits,
        "total_provenance_token_hits": sum(sum(h.values()) for h in token_hits.values()),
        "world_key_violations": key_violations,
        "world_key_violation_count": len(key_violations),
        "public_world_key_contract": sorted(PUBLIC_WORLD_KEYS),
    }


def _decoy_worlds(query_worlds: Sequence[Dict[str, Any]], truth_by_id: Dict[str, Any], mode: str) -> List[Dict[str, Any]]:
    out = []
    target_classes = ["extinct", "active_noncore", "persistent_static", "persistent_generative"]
    for w in query_worlds:
        x = json.loads(json.dumps(w))
        rec = truth_by_id[w["id"]]
        if mode == "static":
            vals = {
                "rule_family": "DECOY_RULE", "fabric": "DECOY_FABRIC",
                "fabric_class": "DECOY_CLASS", "initial_kind": "DECOY_INIT",
                "heldout_rule": "DECOY_BOOL", "heldout_fabric": "DECOY_BOOL",
                "heldout_size": "DECOY_BOOL", "split": "DECOY_SPLIT",
                "truth": {"persistent_org": "DECOY", "generative": "DECOY",
                          "organization_class": "DECOY"},
                "persistent_org": "DECOY", "generative": "DECOY",
                "organization_class": "DECOY", "provenance": "DECOY",
                "label": "DECOY", "notes": "DECOY", "private": "DECOY",
            }
        elif mode == "true":
            vals = {
                "rule_family": rec["rule_family"], "fabric": rec["fabric"],
                "fabric_class": rec["fabric_class"], "initial_kind": rec["initial_kind"],
                "heldout_rule": rec["heldout_rule"], "heldout_fabric": rec["heldout_fabric"],
                "heldout_size": rec["heldout_size"], "split": rec["split"],
                "truth": rec["truth"],
                "persistent_org": rec["truth"]["persistent_org"],
                "generative": rec["truth"]["generative"],
                "organization_class": rec["truth"]["organization_class"],
                "provenance": rec["rule_family"], "label": rec["rule_family"],
                "notes": "true metadata decoy", "private": rec["rule_family"],
            }
        elif mode == "wrong":
            t = rec["truth"]
            other_cls = target_classes[(target_classes.index(t["organization_class"]) + 1) % len(target_classes)]
            vals = {
                "rule_family": "WRONG_RULE", "fabric": "WRONG_FABRIC",
                "fabric_class": "WRONG_CLASS", "initial_kind": "WRONG_INIT",
                "heldout_rule": not rec["heldout_rule"], "heldout_fabric": not rec["heldout_fabric"],
                "heldout_size": not rec["heldout_size"], "split": "WRONG_SPLIT",
                "truth": {"persistent_org": not t["persistent_org"],
                          "generative": not t["generative"],
                          "organization_class": other_cls},
                "persistent_org": not t["persistent_org"],
                "generative": not t["generative"],
                "organization_class": other_cls,
                "provenance": "WRONG", "label": "WRONG",
                "notes": "wrong metadata decoy", "private": "WRONG",
            }
        else:
            raise ValueError(mode)
        x.update(vals)
        out.append(x)
    return out


def decoy_invariance_probe(
    query_worlds: Sequence[Dict[str, Any]],
    truth_by_id: Dict[str, Any],
    baseline_bundle: Dict[str, Any],
) -> Dict[str, Any]:
    out = {}
    for mode in ("static", "true", "wrong"):
        aug = _decoy_worlds(query_worlds, truth_by_id, mode)
        bundle = O.pure_observer_bundle(aug)
        same = canonical_bytes(bundle) == canonical_bytes(baseline_bundle)
        # count differing worlds/fields if not identical
        diffs = []
        if not same:
            for b, a in zip(baseline_bundle["worlds"], bundle["worlds"]):
                if canonical_bytes(b) != canonical_bytes(a):
                    diffs.append(b["id"])
        out[mode] = {
            "bundle_sha256": O.hash_predictions(bundle),
            "baseline_sha256": O.hash_predictions(baseline_bundle),
            "exact_bundle_equal": same,
            "differing_worlds": diffs[:10],
            "differing_world_count": len(diffs),
            "ignored": same,
        }
    return out


def id_order_salt_probe(
    query_worlds: Sequence[Dict[str, Any]],
    baseline_bundle: Dict[str, Any],
) -> Dict[str, Any]:
    salt = "c7-id-order-salt-v1"
    rename = {}
    for i, w in enumerate(query_worlds):
        rename[w["id"]] = "q_" + sha256_bytes((salt + "|" + w["id"]).encode())[:12]
    rev = list(reversed(query_worlds))
    transformed = []
    for w in rev:
        x = json.loads(json.dumps(w))
        x["id"] = rename[w["id"]]
        transformed.append(x)
    bundle = O.pure_observer_bundle(transformed)
    base_by_id = {rec["id"]: rec for rec in baseline_bundle["worlds"]}
    same_worlds = 0
    differing = []
    # compare every non-id field of every world bundle
    for rec in bundle["worlds"]:
        new_id = rec["id"]
        old_id = None
        for k, v in rename.items():
            if v == new_id:
                old_id = k
                break
        b = dict(base_by_id[old_id])
        a = dict(rec)
        b.pop("id", None)
        a.pop("id", None)
        if canonical_bytes(a) == canonical_bytes(b):
            same_worlds += 1
        else:
            differing.append({"old_id": old_id, "new_id": new_id})
    return {
        "world_count": len(query_worlds),
        "identical_world_bundles_after_id_strip": same_worlds,
        "differing_worlds": differing[:10],
        "differing_world_count": len(differing),
        "order_and_id_blind": same_worlds == len(query_worlds),
    }


def _state_permutation_world(world: Dict[str, Any], seed: int) -> Dict[str, Any]:
    nstates = len(world["states"])
    order = list(range(nstates))
    random.Random(seed).shuffle(order)
    # old_to_new
    old_to_new = {old: new for new, old in enumerate(order)}
    new_states = [None] * nstates
    for new, old in enumerate(order):
        new_states[new] = list(world["states"][old])
    new_trans = [[0] * int(world["action_count"]) for _ in range(nstates)]
    for old in range(nstates):
        ni = old_to_new[old]
        for a in range(int(world["action_count"])):
            new_trans[ni][a] = old_to_new[int(world["transitions"][old][a])]
    return {
        "id": world.get("id", ""),
        "site_count": world["site_count"],
        "action_count": world["action_count"],
        "initial_index": old_to_new[int(world["initial_index"])],
        "states": new_states,
        "transitions": new_trans,
    }


def _action_permutation_world(world: Dict[str, Any], seed: int) -> Dict[str, Any]:
    m = int(world["action_count"])
    perm = list(range(m))
    random.Random(seed).shuffle(perm)
    new_trans = []
    for row in world["transitions"]:
        new_trans.append([int(row[perm[a]]) for a in range(m)])
    return {
        "id": world.get("id", ""),
        "site_count": world["site_count"],
        "action_count": m,
        "initial_index": int(world["initial_index"]),
        "states": [list(s) for s in world["states"]],
        "transitions": new_trans,
    }


def _site_permutation_world(world: Dict[str, Any], seed: int) -> Dict[str, Any]:
    sites = list(range(int(world["site_count"])))
    random.Random(seed).shuffle(sites)
    new_states = []
    for s in world["states"]:
        new_states.append([int(s[sites[j]]) for j in range(len(sites))])
    return {
        "id": world.get("id", ""),
        "site_count": world["site_count"],
        "action_count": world["action_count"],
        "initial_index": int(world["initial_index"]),
        "states": new_states,
        "transitions": [[int(v) for v in row] for row in world["transitions"]],
    }


def relabel_invariance_probe(
    query_worlds: Sequence[Dict[str, Any]],
    baseline_bundle: Dict[str, Any],
) -> Dict[str, Any]:
    base_by_id = {rec["id"]: rec["primary"] for rec in baseline_bundle["worlds"]}
    out = {}
    for name, fn, salt in (
        ("state_order_permutation", _state_permutation_world, "c7-state-perm-v1"),
        ("action_order_permutation", _action_permutation_world, "c7-action-perm-v1"),
        ("site_coordinate_permutation", _site_permutation_world, "c7-site-perm-v1"),
    ):
        mismatches = 0
        examples = []
        worlds_equal = 0
        for w in query_worlds:
            seed = int(sha256_bytes((salt + "|" + w["id"]).encode())[:8], 16)
            tw = fn(w, seed)
            prof = O.observe_primary(tw, procedure="tarjan")
            base = base_by_id[w["id"]]
            ok = True
            for f in PRIMARY_FIELDS:
                if prof.get(f) != base.get(f):
                    mismatches += 1
                    ok = False
                    if len(examples) < 5:
                        examples.append({"id": w["id"], "field": f, "base": base.get(f), "relabelled": prof.get(f)})
            worlds_equal += int(ok)
        out[name] = {
            "worlds_equal": worlds_equal,
            "world_count": len(query_worlds),
            "field_mismatches": mismatches,
            "examples": examples,
            "all_fields_exact": mismatches == 0,
        }
    return out


def duplicate_transfer_probe(
    public_worlds: Sequence[Dict[str, Any]], truth_by_id: Dict[str, Any]
) -> Dict[str, Any]:
    groups: Dict[str, Dict[str, Any]] = {}
    for w in public_worlds:
        sig_payload = json.dumps(
            {
                "site_count": w["site_count"],
                "states": w["states"],
                "transitions": w["transitions"],
                "initial_index": w["initial_index"],
            },
            sort_keys=True, separators=(",", ":"),
        )
        key = sha256_bytes(sig_payload.encode())
        rec = truth_by_id[w["id"]]
        truth_key = {
            f: rec["truth"][f] for f in (
                "persistent_org", "generative", "recurrent_activity",
                "organization_class", "max_terminal_core_size", "max_terminal_active",
            )
        }
        groups.setdefault(key, {"ids": [], "splits": [], "truth_keys": []})
        groups[key]["ids"].append(w["id"])
        groups[key]["splits"].append(rec["split"])
        groups[key]["truth_keys"].append(json.dumps(truth_key, sort_keys=True))
    dup_groups = [g for g in groups.values() if len(g["ids"]) > 1]
    cross = [g for g in dup_groups if len(set(g["splits"])) > 1]
    truth_consistent = all(len(set(g["truth_keys"])) == 1 for g in dup_groups)
    query_with_train_dup = []
    for g in cross:
        if "train" in g["splits"] and "query" in g["splits"]:
            for tid, sp in zip(g["ids"], g["splits"]):
                if sp == "query":
                    query_with_train_dup.append(tid)
    return {
        "public_table_signature_groups": len(groups),
        "duplicate_groups": len(dup_groups),
        "duplicate_worlds_in_groups": sum(len(g["ids"]) for g in dup_groups),
        "cross_split_duplicate_groups": len(cross),
        "all_duplicate_groups_truth_consistent": bool(truth_consistent),
        "query_worlds_with_cross_split_train_duplicate": sorted(query_with_train_dup),
        "query_worlds_with_cross_split_train_duplicate_count": len(query_with_train_dup),
        "note": "public train/query files carry no outcome labels; duplicates create provenance ambiguity, not public answer leakage",
    }


# ---------------------------------------------------------------------------
# Isolated public-only sandbox reproduction
# ---------------------------------------------------------------------------

def run_observer_sandbox(
    queries_path: Path,
    workspace: Path,
    decoy_query_doc: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Run observer_cli.py in an empty temp dir with only public observer files."""
    with tempfile.TemporaryDirectory(prefix="c7_sandbox_") as td:
        td_path = Path(td)
        shutil.copy2(workspace / "c7_observers.py", td_path / "c7_observers.py")
        shutil.copy2(workspace / "observer_cli.py", td_path / "observer_cli.py")
        if decoy_query_doc is None:
            shutil.copy2(queries_path, td_path / "queries.json")
        else:
            (td_path / "queries.json").write_text(json.dumps(decoy_query_doc, sort_keys=True))
        cmd = [sys.executable, "-I", "observer_cli.py", "--queries", "queries.json", "--out", "predictions.json"]
        env = {
            "PATH": str(Path(sys.executable).parent),
            "HOME": str(td_path),
            "TMPDIR": str(td_path),
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONHASHSEED": "0",
        }
        started = time.time()
        proc = subprocess.run(cmd, cwd=str(td_path), env=env, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"sandbox observer failed: {proc.stderr}\n{proc.stdout}")
        out_path = td_path / "predictions.json"
        out_doc = json.loads(out_path.read_text())
        inventory = sorted(p.name for p in td_path.iterdir())
        return {
            "inventory": inventory,
            "contains_private_files": any(
                "truth" in name or "private" in name for name in inventory
            ),
            "bundle_sha256": out_doc["bundle_sha256"],
            "world_count": out_doc["bundle"]["world_count"],
            "stdout": proc.stdout.strip(),
            "elapsed_seconds": round(time.time() - started, 3),
            "predictions_doc": out_doc,
        }


def static_source_audit(workspace: Path) -> Dict[str, Any]:
    """AST-based source audit for public-only observer modules."""
    import ast

    allowed_imports = {
        "__future__", "argparse", "collections", "fractions", "hashlib",
        "itertools", "json", "pathlib", "sys", "typing", "c7_observers",
    }
    forbidden_literals = [
        "truth", "private", "rule_family", "fabric_", "heldout",
        "/data/", "round2", "provenance", "split",
    ]
    audit = {}
    for name in ("c7_observers.py", "observer_cli.py"):
        source = (workspace / name).read_text()
        tree = ast.parse(source)
        imports = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.add(node.module.split(".")[0])
        # collect docstring constant nodes so descriptive prose is not treated as data access
        docstrings = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if node.body and isinstance(node.body[0], ast.Expr):
                    val = node.body[0].value
                    if isinstance(val, ast.Constant) and isinstance(val.value, str):
                        docstrings.add(id(val))
        literal_hits = []
        file_io_calls = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                f = node.func
                fname = None
                if isinstance(f, ast.Name):
                    fname = f.id
                elif isinstance(f, ast.Attribute):
                    fname = f.attr
                if fname in {"open", "read_text", "read_bytes", "write_text", "write_bytes"}:
                    file_io_calls.append(fname)
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docstrings:
                low = node.value.lower()
                for tok in forbidden_literals:
                    if tok in low:
                        literal_hits.append({"literal": node.value[:120], "token": tok})
        audit[name] = {
            "imports": sorted(imports),
            "disallowed_imports": sorted(imports - allowed_imports),
            "file_io_call_names": sorted(set(file_io_calls)),
            "forbidden_non_docstring_literal_hits": literal_hits,
            "source_sha256": sha256_file(workspace / name),
        }
    return audit
