"""Observer (role M) for C4 Round-2 blinded homogeneous discovery.

Stdlib only; reads ONLY a single public horizon directory (train.json,
queries.json, nulls.json), fits the preregistered depth-2 threshold trees,
commits predictions plus a SHA256 commitment before any hidden truth is read.

No imports from generator/world modules; no hidden path access; no network.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import random
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

PROTOCOL_VERSION = "C4-R2-1.0"
SEED_LABEL_SHUFFLE_BASE = 20270104
N_SHUFFLES = 20
FEATURE_NAMES = [
    "n",
    "action_count",
    "initial_active_fraction",
    "initial_entropy_bits",
    "observed_state_count",
    "observed_state_fraction",
    "observed_mixed_fraction",
    "observed_all_mixed",
    "observed_frontier_mixed_fraction",
    "observed_max_active_fraction",
    "observed_min_active_fraction",
    "observed_constant_site_fraction",
    "observed_stochastic_branch",
    "observed_frozen_mixed",
    "observed_self_loop_action_fraction",
    "observed_distinct_active_counts",
]


def decode_outcomes(enc: Any) -> Dict[int, Fraction]:
    if isinstance(enc, int):
        return {enc: Fraction(1)}
    out: Dict[int, Fraction] = {}
    for t, ps in enc:
        out[int(t)] = out.get(int(t), Fraction(0)) + Fraction(ps)
    return out


def binary_entropy(k: int, n: int) -> float:
    if k == 0 or k == n:
        return 0.0
    p = k / n
    return float(-(p * math.log2(p) + (1 - p) * math.log2(1 - p)))


def is_mixed(x: int, n: int) -> bool:
    a = x.bit_count()
    return 0 < a < n


def features(world: Dict[str, Any]) -> List[float]:
    n = int(world["n"])
    m = int(world["action_count"])
    x0 = int(world["initial_state"])
    obs_states = [int(x) for x in world["observed_states"]]
    frontier = [int(x) for x in world["frontier_states"]]
    rows = {int(s): [decode_outcomes(e) for e in acts] for s, acts in world["rows"]}
    init_active = x0.bit_count()
    obs_count = len(obs_states)
    mixed_flags = [is_mixed(x, n) for x in obs_states]
    mixed_frac = (sum(mixed_flags) / obs_count) if obs_count else 0.0
    all_mixed = 1.0 if obs_count > 0 and all(mixed_flags) else 0.0
    front_use = frontier if frontier else obs_states
    front_mixed = (sum(is_mixed(x, n) for x in front_use) / len(front_use)) if front_use else 0.0
    actives = [x.bit_count() for x in obs_states]
    max_active = max(actives) if actives else init_active
    min_active = min(actives) if actives else init_active
    const_sites = 0
    for i in range(n):
        vals = {(x >> i) & 1 for x in obs_states}
        if len(vals) == 1:
            const_sites += 1
    const_frac = const_sites / n
    stochastic_branch = 0.0
    frozen_mixed = 0.0
    self_loop = 0
    total_pairs = 0
    for s, acts in rows.items():
        if is_mixed(s, n) and all(
            len(r) == 1 and next(iter(r.keys())) == s and next(iter(r.values())) == 1
            for r in acts
        ):
            frozen_mixed = 1.0
        for r in acts:
            total_pairs += 1
            if len(r) > 1:
                stochastic_branch = 1.0
            if len(r) == 1 and next(iter(r.keys())) == s and next(iter(r.values())) == 1:
                self_loop += 1
    self_loop_frac = self_loop / total_pairs if total_pairs else 0.0
    distinct_active_counts = len(set(actives))
    return [
        float(n),
        float(m),
        init_active / n,
        binary_entropy(init_active, n),
        float(obs_count),
        obs_count / (2 ** n),
        mixed_frac,
        all_mixed,
        front_mixed,
        max_active / n,
        min_active / n,
        const_frac,
        stochastic_branch,
        frozen_mixed,
        self_loop_frac,
        float(distinct_active_counts),
    ]


# ---------------------------------------------------------------------------
# Greedy CART-style depth<=2 binary threshold tree (preregistered)
# ---------------------------------------------------------------------------

def _majority(labels: Sequence[bool]) -> Tuple[Optional[bool], float, int, int]:
    pos = sum(1 for y in labels if y)
    neg = len(labels) - pos
    if pos == neg:
        return None, 0.5 if labels else 0.0, pos, neg
    if pos > neg:
        return True, pos / len(labels), pos, neg
    return False, neg / len(labels), pos, neg


def fit_tree(X: Sequence[Sequence[float]], y: Sequence[bool], max_depth: int = 2) -> Dict[str, Any]:
    """Deterministic greedy threshold tree as preregistered."""
    if not y:
        return {"leaf": True, "prediction": None, "confidence": 0.0, "n": 0, "pos": 0, "neg": 0}
    n_feat = len(X[0]) if X else 0

    def build(indices: List[int], depth: int) -> Dict[str, Any]:
        labels = [bool(y[i]) for i in indices]
        pred, conf, pos, neg = _majority(labels)
        node_base = {
            "leaf": True,
            "prediction": pred,
            "confidence": conf,
            "n": len(indices),
            "pos": pos,
            "neg": neg,
        }
        if depth >= max_depth or pos == 0 or neg == 0 or len(indices) < 2:
            return node_base
        node_err = min(pos, neg)
        best = None
        for j in range(n_feat):
            values = sorted({X[i][j] for i in indices})
            if len(values) < 2:
                continue
            for a, b in zip(values, values[1:]):
                thr = (a + b) / 2.0
                left = [i for i in indices if X[i][j] <= thr]
                right = [i for i in indices if X[i][j] > thr]
                if not left or not right:
                    continue
                _, _, lp, ln = _majority([bool(y[i]) for i in left])
                _, _, rp, rn = _majority([bool(y[i]) for i in right])
                err = min(lp, ln) + min(rp, rn)
                cand = (float(err), j, float(thr))
                if best is None or cand < best[0]:
                    best = (cand, left, right)
        if best is None or best[0][0] >= node_err:
            return node_base
        (err, j, thr), left, right = best
        return {
            "leaf": False,
            "feature": FEATURE_NAMES[j],
            "feature_index": j,
            "threshold": thr,
            "n": len(indices),
            "pos": pos,
            "neg": neg,
            "error": int(err),
            "left": build(left, depth + 1),
            "right": build(right, depth + 1),
        }

    return build(list(range(len(y))), 0)


def predict_tree(tree: Dict[str, Any], x: Sequence[float]) -> Tuple[Optional[bool], float]:
    node = tree
    while not node.get("leaf", True):
        j = int(node["feature_index"])
        if x[j] <= float(node["threshold"]):
            node = node["left"]
        else:
            node = node["right"]
    return node.get("prediction"), float(node.get("confidence", 0.0))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--public", required=True, help="one public horizon directory (e.g. data/public/L2)")
    ap.add_argument("--out", required=True, help="output directory for predictions and commitment")
    args = ap.parse_args()
    pub_dir = Path(args.public).resolve()
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    files_read = []
    payloads: Dict[str, Any] = {}
    for name in ("train.json", "queries.json", "nulls.json"):
        p = (pub_dir / name).resolve()
        if pub_dir not in p.parents and p != pub_dir:
            raise RuntimeError(f"refusing non-public path {p}")
        if not p.exists():
            raise FileNotFoundError(p)
        raw = p.read_bytes()
        files_read.append({"path": name, "sha256": sha256_bytes(raw), "bytes": len(raw)})
        payloads[name] = json.loads(raw.decode("utf-8"))
    horizon_vals = {payloads[n]["horizon"] for n in payloads}
    if len(horizon_vals) != 1:
        raise RuntimeError(f"mixed horizons in public dir: {horizon_vals}")
    horizon = int(next(iter(horizon_vals)))
    targets = list(payloads["train.json"]["target_names"])
    train_worlds = payloads["train.json"]["worlds"]
    query_worlds = payloads["queries.json"]["worlds"]
    null_worlds = payloads["nulls.json"]["worlds"]

    train_ids = [w["id"] for w in train_worlds]
    train_X = [features(w["world"]) for w in train_worlds]
    train_y = {t: [bool(w["labels"][t]) for w in train_worlds] for t in targets}
    query_ids = [w["id"] for w in query_worlds]
    query_X = [features(w["world"]) for w in query_worlds]
    null_ids = [w["id"] for w in null_worlds]
    null_X = [features(w["world"]) for w in null_worlds]

    active_heuristic = {}
    for wid, x in zip(query_ids, query_X):
        active_heuristic[wid] = bool(x[9] > 0.0)
    for wid, x in zip(null_ids, null_X):
        active_heuristic[wid] = bool(x[9] > 0.0)

    out_targets: Dict[str, Any] = {}
    for t in targets:
        y = train_y[t]
        tree = fit_tree(train_X, y, max_depth=2)
        stump = fit_tree(train_X, y, max_depth=1)
        maj_pred, maj_conf, maj_pos, maj_neg = _majority(y)
        query_preds = {}
        for wid, x in zip(query_ids, query_X):
            pr, cf = predict_tree(tree, x)
            query_preds[wid] = {"label": pr, "confidence": cf}
        null_preds = {}
        for wid, x in zip(null_ids, null_X):
            pr, cf = predict_tree(tree, x)
            null_preds[wid] = {"label": pr, "confidence": cf}
        stump_query = {}
        for wid, x in zip(query_ids, query_X):
            pr, cf = predict_tree(stump, x)
            stump_query[wid] = {"label": pr, "confidence": cf}
        shuffle_preds = []
        for s in range(1, N_SHUFFLES + 1):
            ys = list(y)
            random.Random(SEED_LABEL_SHUFFLE_BASE + s).shuffle(ys)
            st = fit_tree(train_X, ys, max_depth=2)
            preds = {}
            for wid, x in zip(query_ids, query_X):
                pr, _ = predict_tree(st, x)
                preds[wid] = pr
            shuffle_preds.append(preds)
        out_targets[t] = {
            "tree": tree,
            "stump": stump,
            "majority": {"label": maj_pred, "confidence": maj_conf, "pos": maj_pos, "neg": maj_neg},
            "query_predictions": query_preds,
            "null_predictions": null_preds,
            "stump_query_predictions": stump_query,
            "label_shuffle_query_predictions": shuffle_preds,
        }

    predictions = {
        "role": "observer_predictions",
        "protocol_version": PROTOCOL_VERSION,
        "horizon": horizon,
        "observer_script_sha256": sha256_file(Path(__file__).resolve()),
        "train_world_count": len(train_worlds),
        "query_world_count": len(query_worlds),
        "null_world_count": len(null_worlds),
        "feature_names": FEATURE_NAMES,
        "target_names": targets,
        "targets": out_targets,
        "active_heuristic": active_heuristic,
        "label_shuffle_seeds": [SEED_LABEL_SHUFFLE_BASE + s for s in range(1, N_SHUFFLES + 1)],
        "note": "Predictions committed from public data only; no hidden truth read.",
    }
    pred_path = out_dir / "predictions.json"
    pred_bytes = (json.dumps(predictions, indent=2, sort_keys=True) + "\n").encode("utf-8")
    pred_path.write_bytes(pred_bytes)
    commitment = {
        "role": "observer_commitment",
        "protocol_version": PROTOCOL_VERSION,
        "horizon": horizon,
        "observer_script_sha256": sha256_file(Path(__file__).resolve()),
        "public_directory": str(pub_dir),
        "public_files_read": files_read,
        "predictions_file": "predictions.json",
        "predictions_sha256": sha256_bytes(pred_bytes),
        "predictions_bytes": len(pred_bytes),
        "hidden_reads": False,
        "stdio_only": True,
    }
    commit_path = out_dir / "commitment.json"
    commit_path.write_text(json.dumps(commitment, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "horizon": horizon,
        "predictions_file": str(pred_path),
        "predictions_sha256": commitment["predictions_sha256"],
        "commitment_file": str(commit_path),
        "commitment_sha256": sha256_file(commit_path),
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
