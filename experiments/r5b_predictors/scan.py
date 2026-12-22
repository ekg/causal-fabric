"""Exhaustive small-domain scans, deterministic held-out splits, and collisions.

Domains (all exact finite Mealy machines over A=B={0,1}, S0={0}):

1. ``n1_n2_all_contexts``: all 4 one-state and all 256 two-state tables
   (260 machines) crossed with the six-context panel (1,560 instances).
2. ``n3_full``: all 46,656 three-state tables under ``E_full`` (complete
   observation, both inputs allowed).
3. ``n3_partial_sample``: deterministic stride-17 subsample of the 3-state
   tables (machine indices 0, 17, 34, ...) under ``E_fixed0`` and
   ``E_dc1_all``.

Held-out split: SHA-256 of the canonical machine table; ten buckets, buckets
0..6 are training (~70%), buckets 7..9 are held out (~30%).  The split is a
function of the machine table only, so all contexts of a machine lie in the
same split and no feature/cost leakage occurs.  No feature constants were
chosen using held-out data; all horizons are fixed in summaries.py.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from typing import Any, Hashable, Mapping, Sequence

from experiments.context4_partial.semantics import (
    DC,
    MealyMachine,
    PartialObservationContext,
)

from . import fixtures, summaries
from .core import (
    cost_summary,
    enumerate_binary_mealy_machines,
    machine_table_key,
)

GROUPS = tuple(summaries.FEATURE_GROUPS)
TARGETS = ("c_arb_bits", "c_arb_states", "c_quot_bits", "c_quot_states")


# ---------------------------------------------------------------------------
# Serialization / reconstruction helpers
# ---------------------------------------------------------------------------


def to_jsonable(obj: Any) -> Any:
    from fractions import Fraction

    if isinstance(obj, Fraction):
        return f"{obj.numerator}/{obj.denominator}"
    if isinstance(obj, tuple):
        return [to_jsonable(x) for x in obj]
    if isinstance(obj, list):
        return [to_jsonable(x) for x in obj]
    if isinstance(obj, dict):
        return {str(k): to_jsonable(v) for k, v in obj.items()}
    if obj == DC:
        return "DC"
    if isinstance(obj, (int, float, str, bool)) or obj is None:
        return obj
    return str(obj)


def serialize_machine(region: MealyMachine) -> dict[str, Any]:
    key = machine_table_key(region)
    states, inputs, outputs, initial, trans_vals, out_vals = key
    cells = [(s, a) for s in states for a in inputs]
    return {
        "states": list(states),
        "inputs": list(inputs),
        "outputs": list(outputs),
        "initial": list(initial),
        "transition": [[list(cell), trans_vals[i]] for i, cell in enumerate(cells)],
        "output": [[list(cell), out_vals[i]] for i, cell in enumerate(cells)],
    }


def machine_from_table_key(key: tuple) -> MealyMachine:
    states, inputs, outputs, initial, trans_vals, out_vals = key
    cells = [(s, a) for s in states for a in inputs]
    trans = {cells[i]: trans_vals[i] for i in range(len(cells))}
    out = {cells[i]: out_vals[i] for i in range(len(cells))}
    return MealyMachine(
        name="reconstructed",
        states=states,
        inputs=inputs,
        outputs=outputs,
        transition=trans,
        output=out,
        initial=initial,
    )


def serialize_context(ctx: PartialObservationContext) -> dict[str, Any]:
    return {
        "name": ctx.name,
        "allowed_inputs": list(ctx.allowed_inputs),
        "observation_map": [
            [raw, to_jsonable(label)]
            for raw, label in sorted(ctx.observation_map.items(), key=lambda kv: repr(kv[0]))
        ],
    }


def split_for_table_key(key: tuple) -> str:
    digest = hashlib.sha256(repr(key).encode("utf-8")).digest()
    return "train" if digest[0] % 10 < 7 else "heldout"


# ---------------------------------------------------------------------------
# Streaming group accumulator
# ---------------------------------------------------------------------------


class GroupAccumulator:
    """Exact cost-vs-feature collision and held-out statistics for one group."""

    def __init__(self) -> None:
        # key -> {'all': Counter(cost_vec), 'train': Counter, 'heldout': Counter,
        #         'rep': {cost_vec: record}}
        self.keys: dict[Any, dict[str, Any]] = {}
        self.heldout_records: list[tuple[Any, dict[str, Any]]] = []
        self.total = 0
        self.train_total = 0
        self.heldout_total = 0

    def add(
        self,
        key_value: Any,
        cost_vec: tuple[int, int, int, int],
        rep: dict[str, Any],
        split: str,
    ) -> None:
        feature_value = key_value
        entry = self.keys.get(feature_value)
        if entry is None:
            entry = {
                "all": Counter(),
                "train": Counter(),
                "heldout": Counter(),
                "rep": {},
            }
            self.keys[feature_value] = entry
        entry["all"][cost_vec] += 1
        entry[split][cost_vec] += 1
        rep_key = (split, cost_vec)
        old = entry["rep"].get(rep_key)
        if old is None or rep["min_key"] < old["min_key"]:
            entry["rep"][rep_key] = rep
        self.total += 1
        if split == "train":
            self.train_total += 1
        else:
            self.heldout_total += 1
            self.heldout_records.append((feature_value, rep))


def _projected_value(cost_vec: tuple[int, int, int, int], target_index: int) -> int:
    return cost_vec[target_index]


def _diff_pairs_from_counter(counter: Counter, target_index: int) -> tuple[int, int]:
    """(keys_with_conflicting_projected_talue, unordered_conflicting_pairs)."""
    if len(counter) <= 1:
        # Could still be >1 vector with same projection; handle below.
        pass
    buckets: dict[int, int] = defaultdict(int)
    for vec, count in counter.items():
        buckets[_projected_value(vec, target_index)] += count
    if len(buckets) <= 1:
        return 0, 0
    n = sum(buckets.values())
    same_pairs = sum(c * (c - 1) // 2 for c in buckets.values())
    total_pairs = n * (n - 1) // 2
    return 1, total_pairs - same_pairs


def _best_pair_for_key(
    entry: Mapping[str, Any], target_index: int, *, split: str | None = None
) -> tuple[tuple, dict, dict] | None:
    """Minimal-complexity pair of reps with different projected target."""
    reps = list(entry["rep"].values())
    if split is not None:
        reps = [rep for rep in reps if rep["split"] == split]
    best = None
    for i in range(len(reps)):
        for j in range(i + 1, len(reps)):
            ra, rb = reps[i], reps[j]
            va, vb = ra["cost_vec"], rb["cost_vec"]
            if _projected_value(va, target_index) == _projected_value(vb, target_index):
                continue
            min_key = (ra["n"] + rb["n"], max(ra["n"], rb["n"]), ra["min_key"], rb["min_key"])
            if best is None or min_key < best[0]:
                best = (min_key, ra, rb)
    return best


def summarize_group(
    acc: GroupAccumulator,
    group: str,
    contexts_by_index: Sequence[PartialObservationContext],
) -> dict[str, Any]:
    """Aggregate collision statistics, held-out accuracy, and minimal pairs."""
    out: dict[str, Any] = {
        "group": group,
        "total_instances": acc.total,
        "train_instances": acc.train_total,
        "heldout_instances": acc.heldout_total,
        "distinct_feature_values": len(acc.keys),
        "targets": {},
    }
    for target_index, target in enumerate(TARGETS):
        all_conflict_keys = 0
        all_diff_pairs = 0
        heldout_conflict_keys = 0
        heldout_diff_pairs = 0
        train_conflict_keys = 0
        best_all = None
        best_heldout = None
        for key, entry in acc.keys.items():
            k_all, p_all = _diff_pairs_from_counter(entry["all"], target_index)
            all_conflict_keys += k_all
            all_diff_pairs += p_all
            k_tr, _ = _diff_pairs_from_counter(entry["train"], target_index)
            train_conflict_keys += k_tr
            k_ho, p_ho = _diff_pairs_from_counter(entry["heldout"], target_index)
            heldout_conflict_keys += k_ho
            heldout_diff_pairs += p_ho
            if k_all:
                pair = _best_pair_for_key(entry, target_index)
                if pair is not None and (best_all is None or pair[0] < best_all[0]):
                    best_all = pair
            if k_ho:
                pair = _best_pair_for_key(entry, target_index, split="heldout")
                if pair is not None and (best_heldout is None or pair[0] < best_heldout[0]):
                    best_heldout = pair

        # Held-out lookup predictor fitted on train counters only.
        train_value_counters: dict[Any, Counter] = {}
        train_global: Counter = Counter()
        for key, entry in acc.keys.items():
            proj = Counter()
            for vec, count in entry["train"].items():
                pv = _projected_value(vec, target_index)
                proj[pv] += count
                train_global[pv] += count
            train_value_counters[key] = proj
        global_majority = (
            min(train_global.items(), key=lambda kv: (-kv[1], kv[0]))[0]
            if train_global
            else None
        )
        correct = 0
        for feature_value, rep in acc.heldout_records:
            cost_vec = rep["cost_vec"]
            true_val = _projected_value(cost_vec, target_index)
            proj = train_value_counters.get(feature_value)
            if proj and proj:
                pred = min(proj.items(), key=lambda kv: (-kv[1], kv[0]))[0]
            else:
                pred = global_majority
            if pred == true_val:
                correct += 1
        accuracy = correct / acc.heldout_total if acc.heldout_total else None

        def pair_report(pair) -> dict[str, Any] | None:
            if pair is None:
                return None
            _, ra, rb = pair
            ctx_a = contexts_by_index[ra["ctx_index"]]
            ctx_b = contexts_by_index[rb["ctx_index"]]
            machine_a = machine_from_table_key(ra["table_key"])
            machine_b = machine_from_table_key(rb["table_key"])
            # Independent exact verification that the selected pair really has
            # identical feature values for this group.
            fa = summaries.compute_summaries(machine_a, ctx_a)
            fb = summaries.compute_summaries(machine_b, ctx_b)
            va = summaries.feature_vector(fa, group)
            vb = summaries.feature_vector(fb, group)
            return {
                "context": serialize_context(ctx_a),
                "machine_a": serialize_machine(machine_a),
                "machine_b": serialize_machine(machine_b),
                "cost_a": ra["cost"],
                "cost_b": rb["cost"],
                "split_a": ra["split"],
                "split_b": rb["split"],
                "feature_equal_verified": va == vb,
                "feature_value": to_jsonable(va),
                "target": target,
                "target_a": _projected_value(ra["cost_vec"], target_index),
                "target_b": _projected_value(rb["cost_vec"], target_index),
            }

        out["targets"][target] = {
            "all_keys_with_conflict": all_conflict_keys,
            "all_conflicting_pairs": all_diff_pairs,
            "train_keys_with_conflict": train_conflict_keys,
            "heldout_keys_with_conflict": heldout_conflict_keys,
            "heldout_conflicting_pairs": heldout_diff_pairs,
            "heldout_lookup_accuracy": accuracy,
            "minimal_counterexample": pair_report(best_all),
            "heldout_counterexample": pair_report(best_heldout),
        }
    return out


# ---------------------------------------------------------------------------
# Domain scan
# ---------------------------------------------------------------------------


def scan_domain(
    n_values: Sequence[int],
    contexts: Sequence[PartialObservationContext],
    *,
    machine_stride: Mapping[int, int] | None = None,
    contexts_per_n: Mapping[int, Sequence[PartialObservationContext]] | None = None,
) -> dict[str, Any]:
    """Scan all (or deterministic stride-subsampled) machines in a domain."""
    accumulators = {group: GroupAccumulator() for group in GROUPS}
    total_machines = 0
    for n in n_values:
        stride = 1 if machine_stride is None else machine_stride.get(n, 1)
        ctx_list = list(contexts if contexts_per_n is None else contexts_per_n.get(n, contexts))
        n_ctx = len(ctx_list)
        for idx, region in enumerate(enumerate_binary_mealy_machines(n)):
            if stride > 1 and idx % stride != 0:
                continue
            total_machines += 1
            table_key = machine_table_key(region)
            split = split_for_table_key(table_key)
            for ctx_index, ctx in enumerate(ctx_list):
                cost = cost_summary(region, ctx)
                features = summaries.compute_summaries(region, ctx)
                cost_vec = (
                    cost["c_arb_bits"],
                    cost["c_arb_states"],
                    cost["c_quot_bits"],
                    cost["c_quot_states"],
                )
                rep = {
                    "n": n,
                    "table_key": table_key,
                    "ctx_index": ctx_index,
                    "cost": cost,
                    "cost_vec": cost_vec,
                    "split": split,
                    "min_key": (n, table_key, ctx_index),
                }
                for group in GROUPS:
                    value = summaries.feature_vector(features, group)
                    accumulators[group].add((ctx_index, value), cost_vec, rep, split)

    # Accumulate per-n context lists only for the single-context-list case
    # used by all declared scans; verify that all scans use one flat panel.
    flat_contexts = list(contexts)
    per_group = {
        group: summarize_group(accumulators[group], group, flat_contexts)
        for group in GROUPS
    }
    return {
        "n_values": list(n_values),
        "contexts": [serialize_context(c) for c in contexts],
        "context_names": [c.name for c in contexts],
        "total_machines": total_machines,
        "total_instances": sum(a.total for a in accumulators.values()) // len(GROUPS),
        "groups": per_group,
    }


def build_scan_results() -> dict[str, Any]:
    panel = fixtures.binary_context_panel()
    by_name = {c.name: c for c in panel}

    # Domain 1: exhaustive n=1,2 across all six contexts.
    d1 = scan_domain([1, 2], panel)

    # Domain 2: exhaustive n=1,2,3 under full observation.  Combining all
    # three sizes in one accumulator ensures minimal-pair selection across n.
    d2 = scan_domain([1, 2, 3], (by_name["E_full"],))

    # Domain 3: all n=1,2 tables plus a deterministic stride-17 sample of n=3
    # under fixed-input full observation and DC partial observation.
    d3 = scan_domain(
        [1, 2, 3],
        (by_name["E_fixed0"], by_name["E_dc1_all"]),
        machine_stride={3: 17},
    )

    return {
        "split_rule": "sha256(repr(machine_table_key))[0] % 10 < 7 -> train, else heldout",
        "domains": {
            "n1_n2_all_contexts": d1,
            "n1_n2_n3_full": d2,
            "n1_n2_and_n3_partial_sample_stride17": d3,
        },
    }
