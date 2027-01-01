"""Round 2 Program C2 evaluator (stdlib-only; reveal only after commitment).

Contract:
1. Verify that the observer wrote ``commitment.json`` and ``predictions.json``,
   that the committed prediction hash equals the on-disk prediction hash, and
   that committed public input hashes match the public corpus.
2. Only after successful verification, load the private truth file.
3. Recompute the generic profile from the public tables with an independent
   SCC algorithm (iterative Kosaraju, distinct from the observer's Tarjan and
   the generator's bitset transitive closure) and check consistency.
4. Score every query prediction exactly, slice by held-out factors, and run
   declared null baselines.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Tuple

PROTOCOL_VERSION = "r2c2-blinded-observer-v1"
PUBLIC_INPUTS = ("train.json", "queries.json", "measurement_schema.json")
SCORED_FIELDS = (
    "reachable_state_count",
    "terminal_scc_count",
    "max_terminal_state_count",
    "terminal_total_states",
    "max_terminal_core_size",
    "max_terminal_union_support",
    "min_terminal_active",
    "max_terminal_active",
    "persistent_org",
    "generative",
    "recurrent_activity",
    "organization_class",
    "organization_signature",
)
BINARY_FIELDS = ("persistent_org", "generative", "recurrent_activity")


class RevealBlockedError(RuntimeError):
    """Raised when truth reveal is attempted without a valid prior commitment."""


class CommitmentMismatchError(RevealBlockedError):
    """Raised when committed predictions or public hashes do not match files."""


class TruthConsistencyError(RuntimeError):
    """Raised when stored private truth disagrees with independent recomputation."""


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_commitment(
    public_dir: Path, observer_dir: Path, queries_doc: Dict[str, Any]
) -> Dict[str, Any]:
    cpath = observer_dir / "commitment.json"
    ppath = observer_dir / "predictions.json"
    if not cpath.exists() or not ppath.exists():
        raise RevealBlockedError(
            "observer commitment and predictions must exist before reveal"
        )
    commitment = json.loads(cpath.read_text())
    predictions_doc = json.loads(ppath.read_text())
    if commitment.get("protocol_version") != PROTOCOL_VERSION:
        raise CommitmentMismatchError("commitment protocol_version mismatch")
    if commitment.get("commitment_stage") is None:
        raise CommitmentMismatchError("commitment stage marker missing")
    actual_pred_sha = _sha256_file(ppath)
    if actual_pred_sha != commitment.get("predictions_sha256"):
        raise CommitmentMismatchError(
            "predictions.json hash does not match committed predictions_sha256"
        )
    committed_public = commitment.get("public_input_sha256", {})
    for name in PUBLIC_INPUTS:
        actual = _sha256_file(public_dir / name)
        if committed_public.get(name) != actual:
            raise CommitmentMismatchError(
                f"public input hash mismatch for {name}"
            )
    predictions = predictions_doc.get("predictions", [])
    if int(commitment.get("prediction_count", -1)) != len(predictions):
        raise CommitmentMismatchError("committed prediction count mismatch")
    query_ids = [w["id"] for w in queries_doc["worlds"]]
    pred_ids = [p["id"] for p in predictions]
    if pred_ids != query_ids:
        raise CommitmentMismatchError("prediction ids/order do not match query worlds")
    return {
        "commitment_sha256": _sha256_file(cpath),
        "predictions_sha256": actual_pred_sha,
        "public_input_sha256": committed_public,
        "commitment_stage": commitment.get("commitment_stage"),
        "prediction_count": len(predictions),
        "predictions": predictions,
    }


# ---------------------------------------------------------------------------
# Independent truth recomputation (iterative Kosaraju SCC)
# ---------------------------------------------------------------------------

def _scc_kosaraju(state_count: int, transitions: List[List[int]]) -> List[List[int]]:
    adj = [sorted(set(int(j) for j in row)) for row in transitions]
    radj: List[List[int]] = [[] for _ in range(state_count)]
    for i, row in enumerate(adj):
        for j in row:
            radj[j].append(i)
    visited = [False] * state_count
    order: List[int] = []
    for start in range(state_count):
        if visited[start]:
            continue
        visited[start] = True
        stack: List[Tuple[int, int]] = [(start, 0)]
        while stack:
            v, pos = stack[-1]
            if pos < len(adj[v]):
                w = adj[v][pos]
                stack[-1] = (v, pos + 1)
                if not visited[w]:
                    visited[w] = True
                    stack.append((w, 0))
            else:
                order.append(v)
                stack.pop()
    comp = [-1] * state_count
    comps: List[List[int]] = []
    for start in reversed(order):
        if comp[start] != -1:
            continue
        cid = len(comps)
        comp[start] = cid
        stack2 = [start]
        members: List[int] = []
        while stack2:
            v = stack2.pop()
            members.append(v)
            for w in radj[v]:
                if comp[w] == -1:
                    comp[w] = cid
                    stack2.append(w)
        comps.append(sorted(members))
    terminal: List[List[int]] = []
    for cid, members in enumerate(comps):
        mset = set(members)
        closed = True
        for v in members:
            for w in adj[v]:
                if w not in mset:
                    closed = False
                    break
            if not closed:
                break
        if closed:
            terminal.append(members)
    return terminal


def independent_profile(world: Dict[str, Any]) -> Dict[str, Any]:
    states = [tuple(int(v) for v in s) for s in world["states"]]
    transitions = [[int(v) for v in row] for row in world["transitions"]]
    m = len(states)
    n_sites = len(states[0])
    initial_active = sum(states[int(world["initial_index"])])
    terminal = _scc_kosaraju(m, transitions)
    recs: List[Dict[str, Any]] = []
    for comp in terminal:
        comp_states = [states[i] for i in comp]
        core = [j for j in range(n_sites) if all(s[j] == 1 for s in comp_states)]
        union = [j for j in range(n_sites) if any(s[j] == 1 for s in comp_states)]
        counts = [sum(s) for s in comp_states]
        recs.append(
            {
                "size": len(comp),
                "core_size": len(core),
                "union_size": len(union),
                "min_active": min(counts),
                "max_active": max(counts),
            }
        )
    max_core = max((r["core_size"] for r in recs), default=0)
    max_union = max((r["union_size"] for r in recs), default=0)
    max_active = max((r["max_active"] for r in recs), default=0)
    min_active = min((r["min_active"] for r in recs), default=0)
    persistent = any(r["core_size"] > 0 for r in recs)
    generative = any(
        r["core_size"] > 0 and r["max_active"] > initial_active for r in recs
    )
    recurrent_activity = any(r["max_active"] > 0 for r in recs)
    if not recurrent_activity:
        org_class = "extinct"
    elif not persistent:
        org_class = "active_noncore"
    elif not generative:
        org_class = "persistent_static"
    else:
        org_class = "persistent_generative"
    signature = sorted(
        [r["size"], r["core_size"], r["union_size"], r["min_active"], r["max_active"]]
        for r in recs
    )
    return {
        "n_sites": n_sites,
        "initial_active": initial_active,
        "reachable_state_count": m,
        "terminal_scc_count": len(recs),
        "max_terminal_state_count": max((r["size"] for r in recs), default=0),
        "terminal_total_states": sum(r["size"] for r in recs),
        "max_terminal_core_size": max_core,
        "max_terminal_union_support": max_union,
        "min_terminal_active": min_active,
        "max_terminal_active": max_active,
        "persistent_org": bool(persistent),
        "generative": bool(generative),
        "recurrent_activity": bool(recurrent_activity),
        "organization_class": org_class,
        "organization_signature": signature,
    }


# ---------------------------------------------------------------------------
# Surface-feature baselines (out-of-sample; no SCC-derived inputs)
# ---------------------------------------------------------------------------

def _surface_features(world: Dict[str, Any]) -> Dict[str, Any]:
    states = [tuple(int(v) for v in s) for s in world["states"]]
    transitions = world["transitions"]
    m = len(states)
    action_count = int(world["action_count"])
    active = [sum(s) for s in states]
    change_counts = []
    for a in range(action_count):
        changed = sum(1 for i in range(m) if transitions[i][a] != i)
        change_counts.append(changed)
    distinct = [len(set(row)) for row in transitions]
    return {
        "n_sites": len(states[0]),
        "reachable_state_count": m,
        "initial_active": sum(states[int(world["initial_index"])]),
        "max_reachable_active": max(active),
        "min_reachable_active": min(active),
        "n_state_changing_actions": sum(1 for c in change_counts if c > 0),
        "max_action_change_count": max(change_counts) if change_counts else 0,
        "min_action_change_count": min(change_counts) if change_counts else 0,
        "max_distinct_successors": max(distinct) if distinct else 0,
        "mean_distinct_successors": Fraction(sum(distinct), m),
    }


def _as_fraction(x: Any) -> Fraction:
    if isinstance(x, Fraction):
        return x
    if isinstance(x, int):
        return Fraction(x)
    return Fraction(str(x))


def _fit_tree(
    rows: List[Dict[str, Any]],
    labels: List[Any],
    feature_names: List[str],
    depth: int,
) -> Dict[str, Any]:
    def majority(ys: List[Any]) -> Any:
        counts: Dict[Any, int] = {}
        for y in ys:
            counts[y] = counts.get(y, 0) + 1
        return sorted(counts.items(), key=lambda kv: (-kv[1], str(kv[0])))[0][0]

    if len(set(labels)) == 1 or depth == 0:
        return {"leaf": majority(labels)}
    best = None
    for f in feature_names:
        vals = sorted({_as_fraction(r[f]) for r in rows})
        for a, b in zip(vals, vals[1:]):
            thr = (a + b) / 2
            left = [i for i, r in enumerate(rows) if _as_fraction(r[f]) <= thr]
            right = [i for i, r in enumerate(rows) if _as_fraction(r[f]) > thr]
            if not left or not right:
                continue
            correct = 0
            for idxs in (left, right):
                ys = [labels[i] for i in idxs]
                best_local: Dict[Any, int] = {}
                for y in ys:
                    best_local[y] = best_local.get(y, 0) + 1
                correct += max(best_local.values())
            key = (correct, -depth, f, str(thr))
            if best is None or key > best[0]:
                best = (key, f, thr, left, right)
    if best is None:
        return {"leaf": majority(labels)}
    _, f, thr, left, right = best
    return {
        "feature": f,
        "threshold": str(thr),
        "left": _fit_tree([rows[i] for i in left], [labels[i] for i in left], feature_names, depth - 1),
        "right": _fit_tree([rows[i] for i in right], [labels[i] for i in right], feature_names, depth - 1),
    }


def _predict_tree(tree: Dict[str, Any], row: Dict[str, Any]) -> Any:
    if "leaf" in tree:
        return tree["leaf"]
    val = _as_fraction(row[tree["feature"]])
    thr = Fraction(tree["threshold"])
    return _predict_tree(tree["left"] if val <= thr else tree["right"], row)


def _fit_predict_tree(
    train_worlds: List[Dict[str, Any]],
    train_truth: Dict[str, Dict[str, Any]],
    query_worlds: List[Dict[str, Any]],
    target: str,
) -> Dict[str, Any]:
    feature_names = [
        "n_sites",
        "reachable_state_count",
        "initial_active",
        "max_reachable_active",
        "min_reachable_active",
        "n_state_changing_actions",
        "max_action_change_count",
        "min_action_change_count",
        "max_distinct_successors",
        "mean_distinct_successors",
    ]
    train_features = [_surface_features(w) for w in train_worlds]
    train_labels = [train_truth[w["id"]][target] for w in train_worlds]
    tree = _fit_tree(train_features, train_labels, feature_names, depth=2)
    train_pred = [_predict_tree(tree, r) for r in train_features]
    train_correct = sum(int(p == y) for p, y in zip(train_pred, train_labels))
    query_features = [_surface_features(w) for w in query_worlds]
    query_pred = {w["id"]: _predict_tree(tree, r) for w, r in zip(query_worlds, query_features)}
    return {
        "target": target,
        "tree": tree,
        "train_accuracy": {"correct": train_correct, "total": len(train_worlds)},
        "query_predictions": query_pred,
    }


def _majority(ys: List[Any]) -> Any:
    counts: Dict[Any, int] = {}
    for y in ys:
        key = json.dumps(y, sort_keys=True) if isinstance(y, list) else y
        counts[key] = counts.get(key, 0) + 1
    key = sorted(counts.items(), key=lambda kv: (-kv[1], str(kv[0])))[0][0]
    try:
        return json.loads(key)
    except Exception:
        return key


# ---------------------------------------------------------------------------
# Evaluation
# ---------------------------------------------------------------------------

def evaluate(
    public_dir: Path,
    private_truth_path: Path,
    observer_dir: Path,
    out_path: Path | None = None,
) -> Dict[str, Any]:
    train_doc = json.loads((public_dir / "train.json").read_text())
    queries_doc = json.loads((public_dir / "queries.json").read_text())
    verified = verify_commitment(public_dir, observer_dir, queries_doc)
    predictions = {p["id"]: p for p in verified["predictions"]}

    # Reveal: load private truth only after the commitment check succeeded.
    private = json.loads(private_truth_path.read_text())
    truth_records = private["provenance"]["truth_records"]
    query_rows = [r for r in truth_records if r["split"] == "query"]
    train_rows = [r for r in truth_records if r["split"] == "train"]
    query_truth_by_id = {r["id"]: r for r in query_rows}

    # Independent recomputation from public tables, checking stored truth.
    consistency_mismatches = []
    recomputed: Dict[str, Dict[str, Any]] = {}
    for w in queries_doc["worlds"]:
        prof = independent_profile(w)
        recomputed[w["id"]] = prof
        stored = query_truth_by_id[w["id"]]["truth"]
        for field in SCORED_FIELDS + ("initial_active", "n_sites"):
            if prof[field] != stored[field]:
                consistency_mismatches.append(
                    {"id": w["id"], "field": field, "recomputed": prof[field], "stored": stored[field]}
                )
    if consistency_mismatches:
        raise TruthConsistencyError(
            f"stored truth inconsistent with public table recomputation: {len(consistency_mismatches)} mismatches"
        )

    # Scoring records.
    records: List[Dict[str, Any]] = []
    for w in queries_doc["worlds"]:
        wid = w["id"]
        row = query_truth_by_id[wid]
        truth = row["truth"]
        pred = predictions[wid]
        field_matches = {}
        for field in SCORED_FIELDS:
            field_matches[field] = pred.get(field) == truth[field]
        record = {
            "id": wid,
            "split_factors": {
                "heldout_size": row["heldout_size"],
                "heldout_rule": row["heldout_rule"],
                "heldout_fabric": row["heldout_fabric"],
                "cell": "size={}_rule={}_fabric={}".format(
                    int(row["heldout_size"]), int(row["heldout_rule"]), int(row["heldout_fabric"])
                ),
            },
            "provenance": {
                "fabric": row["fabric"],
                "fabric_class": row["fabric_class"],
                "rule_family": row["rule_family"],
                "n_sites": row["n_sites"],
                "initial_kind": row["initial_kind"],
            },
            "predicted": {field: pred.get(field) for field in SCORED_FIELDS},
            "truth": {field: truth[field] for field in SCORED_FIELDS},
            "public_initial_active": recomputed[wid]["initial_active"],
            "field_matches": field_matches,
            "all_fields_match": all(field_matches.values()),
        }
        records.append(record)

    def bucket_accuracy(key_fn) -> Dict[str, Any]:
        buckets: Dict[Any, Dict[str, Any]] = {}
        for r in records:
            key = key_fn(r)
            b = buckets.setdefault(key, {"count": 0, "all_fields_correct": 0, "persistent_correct": 0, "generative_correct": 0, "class_correct": 0})
            b["count"] += 1
            b["all_fields_correct"] += int(r["all_fields_match"])
            b["persistent_correct"] += int(r["field_matches"]["persistent_org"])
            b["generative_correct"] += int(r["field_matches"]["generative"])
            b["class_correct"] += int(r["field_matches"]["organization_class"])
        return {str(k): v for k, v in sorted(buckets.items(), key=lambda kv: str(kv[0]))}

    total_field_checks = len(records) * len(SCORED_FIELDS)
    matched_field_checks = sum(sum(r["field_matches"].values()) for r in records)
    mismatches = [
        {"id": r["id"], "fields": [f for f, ok in r["field_matches"].items() if not ok]}
        for r in records
        if not r["all_fields_match"]
    ]
    by_cell = bucket_accuracy(lambda r: r["split_factors"]["cell"])
    by_rule = bucket_accuracy(lambda r: r["provenance"]["rule_family"])
    by_fabric = bucket_accuracy(lambda r: r["provenance"]["fabric"])
    by_size = bucket_accuracy(lambda r: r["provenance"]["n_sites"])
    marginal_holdout = {}
    for factor in ("heldout_size", "heldout_rule", "heldout_fabric"):
        marginal_holdout[factor] = bucket_accuracy(
            lambda r, f=factor: f"{f}={r['split_factors'][f]}"
        )
    class_confusion: Dict[str, Dict[str, int]] = {}
    for r in records:
        t = r["truth"]["organization_class"]
        p = r["predicted"]["organization_class"]
        class_confusion.setdefault(t, {})
        class_confusion[t][p] = class_confusion[t].get(p, 0) + 1

    # ---- Baselines (recomputed from public tables; no private model inputs) ----
    train_truth_profiles = {w["id"]: independent_profile(w) for w in train_doc["worlds"]}
    query_truth_profiles = recomputed
    n_q = len(records)
    baselines: Dict[str, Any] = {}
    for name, bool_val, class_val in (
        ("all_false", False, "extinct"),
        ("all_true", True, "persistent_generative"),
    ):
        acc = {}
        for field in BINARY_FIELDS:
            acc[field] = sum(
                1 for r in records if r["truth"][field] == bool_val
            )
        acc["organization_class"] = sum(
            1 for r in records if r["truth"]["organization_class"] == class_val
        )
        baselines[name] = {"correct": acc, "total": n_q}

    initial_acc = {"persistent_org": 0, "generative": 0, "recurrent_activity": 0, "organization_class": 0}
    for r in records:
        ia = r["public_initial_active"]
        p_org = bool(ia > 0)
        p_gen = bool(ia == 0)
        p_act = bool(ia > 0)
        p_cls = "persistent_generative" if ia == 0 else "persistent_static"
        t = r["truth"]
        initial_acc["persistent_org"] += int(p_org == t["persistent_org"])
        initial_acc["generative"] += int(p_gen == t["generative"])
        initial_acc["recurrent_activity"] += int(p_act == t["recurrent_activity"])
        initial_acc["organization_class"] += int(p_cls == t["organization_class"])
    baselines["initial_active_heuristic"] = {"correct": initial_acc, "total": n_q}

    # Descriptor-majority lookup learned on train truth (public descriptors only).
    def descriptor_key(world: Dict[str, Any], profile: Dict[str, Any]) -> str:
        surf = _surface_features(world)
        return f"n={surf['n_sites']}|ia={surf['initial_active']}|m={surf['reachable_state_count']}|amax={surf['max_reachable_active']}"

    train_groups: Dict[str, Dict[str, List[Any]]] = {}
    for w in train_doc["worlds"]:
        key = descriptor_key(w, train_truth_profiles[w["id"]])
        g = train_groups.setdefault(key, {"persistent_org": [], "generative": [], "organization_class": []})
        for field in ("persistent_org", "generative", "organization_class"):
            g[field].append(train_truth_profiles[w["id"]][field])
    global_train = {
        "persistent_org": _majority([train_truth_profiles[w["id"]]["persistent_org"] for w in train_doc["worlds"]]),
        "generative": _majority([train_truth_profiles[w["id"]]["generative"] for w in train_doc["worlds"]]),
        "organization_class": _majority([train_truth_profiles[w["id"]]["organization_class"] for w in train_doc["worlds"]]),
    }
    desc_acc = {"persistent_org": 0, "generative": 0, "organization_class": 0}
    for w in queries_doc["worlds"]:
        key = descriptor_key(w, recomputed[w["id"]])
        g = train_groups.get(key)
        t = recomputed[w["id"]]
        for field in desc_acc:
            pred = _majority(g[field]) if g is not None else global_train[field]
            desc_acc[field] += int(pred == t[field])
    baselines["train_descriptor_majority_lookup"] = {
        "correct": desc_acc,
        "total": n_q,
        "descriptor_definition": "n_sites, initial_active, reachable_state_count, max_reachable_active",
        "note": "fit on train public descriptors and train truth recomputed by evaluator",
    }

    # Depth-2 threshold tree on surface non-SCC features.
    tree_results = {}
    for target in ("persistent_org", "generative", "organization_class"):
        tr = _fit_predict_tree(train_doc["worlds"], train_truth_profiles, queries_doc["worlds"], target)
        query_pred = tr.pop("query_predictions")
        correct = sum(
            1
            for w in queries_doc["worlds"]
            if query_pred[w["id"]] == recomputed[w["id"]][target]
        )
        tree_results[target] = {
            "tree": tr["tree"],
            "train_accuracy": tr["train_accuracy"],
            "query_correct": correct,
            "query_total": n_q,
        }
    baselines["surface_feature_tree_depth2"] = tree_results

    # Descriptor collision groups: can public descriptors alone determine truth?
    groups: Dict[str, List[str]] = {}
    for w in queries_doc["worlds"]:
        key = descriptor_key(w, recomputed[w["id"]])
        groups.setdefault(key, []).append(w["id"])
    multi = {k: v for k, v in groups.items() if len(v) > 1}
    conflicts = {"persistent_org": 0, "generative": 0, "organization_class": 0}
    for key, ids in multi.items():
        for field in conflicts:
            vals = {recomputed[i][field] for i in ids}
            if len(vals) > 1:
                conflicts[field] += 1
    oracle_majority_correct = {}
    for field in conflicts:
        correct = 0
        for key, ids in groups.items():
            vals = [recomputed[i][field] for i in ids]
            mode = _majority(vals)
            correct += sum(1 for v in vals if v == mode)
        oracle_majority_correct[field] = {"correct": correct, "total": n_q}
    descriptor_collisions = {
        "distinct_descriptor_groups": len(groups),
        "multi_world_groups": len(multi),
        "groups_with_conflicting_persistent_org": conflicts["persistent_org"],
        "groups_with_conflicting_generative": conflicts["generative"],
        "groups_with_conflicting_organization_class": conflicts["organization_class"],
        "oracle_descriptor_group_majority_accuracy": oracle_majority_correct,
    }

    evaluation = {
        "protocol_version": PROTOCOL_VERSION,
        "reveal_after_commitment_verified": True,
        "commitment_verification": {
            "commitment_sha256": verified["commitment_sha256"],
            "predictions_sha256": verified["predictions_sha256"],
            "public_input_sha256": verified["public_input_sha256"],
            "commitment_stage": verified["commitment_stage"],
        },
        "truth_recomputation": {
            "algorithm": "iterative Kosaraju SCC on public transition tables",
            "worlds_checked": len(queries_doc["worlds"]),
            "consistency_mismatches": len(consistency_mismatches),
            "stored_truth_consistent": len(consistency_mismatches) == 0,
        },
        "summary": {
            "query_count": n_q,
            "scored_fields": list(SCORED_FIELDS),
            "total_field_checks": total_field_checks,
            "matched_field_checks": matched_field_checks,
            "all_fields_exact": matched_field_checks == total_field_checks,
            "mismatch_count": len(mismatches),
            "persistent_correct": sum(int(r["field_matches"]["persistent_org"]) for r in records),
            "generative_correct": sum(int(r["field_matches"]["generative"]) for r in records),
            "organization_class_correct": sum(int(r["field_matches"]["organization_class"]) for r in records),
            "max_core_size_correct": sum(int(r["field_matches"]["max_terminal_core_size"]) for r in records),
            "max_active_correct": sum(int(r["field_matches"]["max_terminal_active"]) for r in records),
        },
        "mismatches": mismatches,
        "by_holdout_cell": by_cell,
        "by_heldout_factor": marginal_holdout,
        "by_rule_family": by_rule,
        "by_fabric": by_fabric,
        "by_size": by_size,
        "organization_class_confusion": class_confusion,
        "null_and_surface_baselines": baselines,
        "descriptor_collisions": descriptor_collisions,
        "records": records,
    }
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(evaluation, indent=2, sort_keys=True) + "\n")
    return evaluation


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate committed Round 2 C2 observer predictions.")
    parser.add_argument("--public-dir", required=True)
    parser.add_argument("--private-truth", required=True)
    parser.add_argument("--observer-dir", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    result = evaluate(
        Path(args.public_dir),
        Path(args.private_truth),
        Path(args.observer_dir),
        Path(args.out),
    )
    print(
        json.dumps(
            {
                "summary": result["summary"],
                "reveal_after_commitment_verified": result["reveal_after_commitment_verified"],
                "truth_recomputation": result["truth_recomputation"],
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
