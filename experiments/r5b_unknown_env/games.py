"""Exact finite games for unknown/adaptive environment contextual realization.

This module implements, on top of ``model.py``:

* fixed robust realization for the layer-wise union schedule;
* clairvoyant per-environment cost benchmark (zero identification cost);
* exact enumeration of pre-run active query decision trees;
* exact enumeration of pre-run fixed sensor masks and greedy baselines;
* a constructive belief-aware online passive-observation machine (T2 timing);
* separated policy accounting and componentwise Pareto-front extraction.

No unit exchange rate is defined: query actions, sensor reads, table bits,
persistent bits, library storage, and runtime lookups are kept as separate
fields.  Whenever a policy is called "optimal" below, optimality is with
respect to a named finite set of enumerated policies under an explicit
lexicographic tuple of declared metrics.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from itertools import product
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from experiments.r5b_unknown_env import model
from experiments.r5b_unknown_env.model import (
    Env,
    Fraction,
    LayeredRegion,
    ceil_log2,
    fraction_record,
)


# ---------------------------------------------------------------------------
# Query/sensor descriptions and environment family
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Query:
    name: str
    outcomes: Tuple[int, ...]  # one deterministic outcome per environment


@dataclass(frozen=True)
class Sensor:
    name: str
    outcomes: Tuple[int, ...]  # one deterministic reading per environment


@dataclass
class Family:
    name: str
    region: LayeredRegion
    envs: Tuple[Env, ...]
    prior: Tuple[Fraction, ...]
    queries: Tuple[Query, ...] = ()
    sensors: Tuple[Sensor, ...] = ()
    use_env_interface_for_singletons: bool = False
    description: str = ""

    def validate(self) -> None:
        self.region.validate()
        m = len(self.envs)
        if m == 0:
            raise ValueError("environment family must be nonempty")
        if len(self.prior) != m:
            raise ValueError("prior length must equal number of environments")
        if any(p < 0 for p in self.prior) or sum(self.prior) != 1:
            raise ValueError("prior must be nonnegative rationals summing to 1")
        for env in self.envs:
            env.validate(self.region.alphabet_size, self.region.h)
        for q in self.queries:
            if len(q.outcomes) != m:
                raise ValueError(f"query {q.name}: outcome length mismatch")
        for s in self.sensors:
            if len(s.outcomes) != m:
                raise ValueError(f"sensor {s.name}: outcome length mismatch")

    @property
    def m(self) -> int:
        return len(self.envs)

    @property
    def h(self) -> int:
        return self.region.h

    def env_name(self, e: int) -> str:
        return self.envs[e].name

    def family_interface_bits(self) -> int:
        """Full family schedule description (adaptive designs know all envs).

        Uses the same declared schedule-encoding convention as leaf costs
        (full alphabet = 0, constant singleton = ceil(log2 K), other = K*h).
        Identical schedules are stored once (deduplicated).
        """
        K = self.region.alphabet_size
        unique = {tuple(tuple(bt) for bt in env.B) for env in self.envs}
        return sum(model.schedule_interface_bits(B, K) for B in sorted(unique))


# ---------------------------------------------------------------------------
# Leaf realization costs
# ---------------------------------------------------------------------------


class LeafCache:
    def __init__(self, family: Family) -> None:
        self.family = family
        self._cache: Dict[frozenset, dict] = {}

    def interface_bits_for(self, subset: frozenset) -> int:
        envs = [self.family.envs[e] for e in sorted(subset)]
        B_union = model.union_schedule(envs, self.family.h)
        if len(subset) == 1 and self.family.use_env_interface_for_singletons:
            e = next(iter(subset))
            return self.family.envs[e].interface_bits
        return model.schedule_interface_bits(B_union, self.family.region.alphabet_size)

    def get(self, subset: frozenset) -> dict:
        if subset in self._cache:
            return self._cache[subset]
        if not subset:
            raise ValueError("empty leaf subset")
        envs = [self.family.envs[e] for e in sorted(subset)]
        B_union = model.union_schedule(envs, self.family.h)
        q = model.build_quotient(self.family.region, B_union)
        ver = model.verify_quotient(self.family.region, B_union, q)
        iface = self.interface_bits_for(subset)
        cost = model.cost_quotient(self.family.region, B_union, q, iface)
        rec = {
            "subset": tuple(sorted(subset)),
            "env_names": [self.family.envs[e].name for e in sorted(subset)],
            "union_schedule": [list(bt) for bt in B_union],
            "class_counts": q["class_counts"],
            "state_counts": q["state_counts"],
            "max_classes": q["max_classes"],
            "persistent_bits": q["persistent_bits"],
            "interface_bits": iface,
            "verification": ver,
            **{
                k: v
                for k, v in cost.items()
                if k
                not in {
                    "class_counts",
                    "state_counts",
                    "max_classes",
                    "persistent_bits",
                }
            },
        }
        self._cache[subset] = rec
        return rec

    def all_records(self) -> List[dict]:
        return [self._cache[k] for k in sorted(self._cache, key=lambda s: (len(s), tuple(sorted(s))))]


# ---------------------------------------------------------------------------
# Policy record construction with separated accounting
# ---------------------------------------------------------------------------


def _aggregate(values_by_env: Sequence, prior: Sequence[Fraction], func=max):
    return func(values_by_env), sum(prior[e] * values_by_env[e] for e in range(len(prior)))


def assemble_policy(
    family: Family,
    leaf_cache: LeafCache,
    *,
    kind: str,
    name: str,
    leaves: Sequence[frozenset],
    leaf_for_env: Sequence[frozenset],
    selector_bits: int,
    query_depths: Optional[Sequence[int]] = None,
    query_branch_bits: int = 0,
    query_structure_bits: int = 0,
    sensor_mask: Optional[Sequence[int]] = None,
    sensor_count: int = 0,
    sensor_mask_bits: int = 0,
    sensor_observation_bits: int = 0,
    sensor_decoder_bits: int = 0,
    identification_ops_by_env: Optional[Sequence[int]] = None,
    runtime_selection_lookups: int = 0,
    selector_in_persistent: bool = True,
    extra_protocol_bits: int = 0,
    tree: Optional["QueryTree"] = None,
) -> dict:
    """Build a policy record with exact separated totals.

    The selector register is charged to persistent state during production
    when ``selector_in_persistent`` is true (primary conservative convention);
    a no-selector sensitivity is obtainable by calling with false.
    """
    h = family.h
    m = family.m
    prior = family.prior
    leaf_records = [leaf_cache.get(sub) for sub in leaves]
    unique_leaves = sorted({tuple(sorted(s)) for s in leaves})
    leaf_by_key = {lr["subset"]: lr for lr in leaf_records}
    # All leaves are disjoint subsets of environments; deduplicate identical
    # subsets while keeping deterministic leaf ids.
    leaf_index = {tuple(sorted(s)): i for i, s in enumerate(sorted(leaves, key=lambda z: tuple(sorted(z))))}

    per_env = []
    for e in range(m):
        sub = leaf_for_env[e]
        rec = leaf_by_key[tuple(sorted(sub))]
        persistent = rec["persistent_bits"] + (selector_bits if selector_in_persistent else 0)
        active_table = rec["active_table_bits"]
        runtime_stored = persistent + active_table
        full_desc = runtime_stored + rec["all_layer_encoder_bits"]
        ident_ops = (
            int(identification_ops_by_env[e])
            if identification_ops_by_env is not None
            else 0
        )
        per_env.append(
            {
                "env": family.envs[e].name,
                "env_index": e,
                "leaf": [family.envs[j].name for j in sorted(sub)],
                "leaf_index": leaf_index[tuple(sorted(sub))],
                "leaf_class_counts": rec["class_counts"],
                "leaf_persistent_bits": rec["persistent_bits"],
                "task_persistent_bits": persistent,
                "task_active_table_bits": active_table,
                "task_runtime_stored_bits": runtime_stored,
                "task_full_description_bits": full_desc,
                "identification_ops": ident_ops,
                "query_depth": int(query_depths[e]) if query_depths is not None else 0,
                "prior": fraction_record(prior[e]),
            }
        )

    pers_worst, pers_exp = _aggregate([r["task_persistent_bits"] for r in per_env], prior)
    active_worst, active_exp = _aggregate([r["task_active_table_bits"] for r in per_env], prior)
    stored_worst, stored_exp = _aggregate([r["task_runtime_stored_bits"] for r in per_env], prior)
    full_worst, full_exp = _aggregate([r["task_full_description_bits"] for r in per_env], prior)
    ident_worst, ident_exp = _aggregate([r["identification_ops"] for r in per_env], prior)

    query_protocol_bits = int(query_branch_bits) + int(query_structure_bits)
    sensor_protocol_bits = int(sensor_mask_bits) + int(sensor_decoder_bits)
    protocol_bits = query_protocol_bits + sensor_protocol_bits + int(extra_protocol_bits)

    leaf_persistent_max = max(lr["persistent_bits"] for lr in leaf_records)
    leaf_active_table_sum_unshared = sum(lr["active_table_bits"] for lr in leaf_records)
    # Identical leaf union schedules can share one stored realization table.
    distinct_tables = {}
    for lr in leaf_records:
        key = tuple(tuple(bt) for bt in lr["union_schedule"])
        distinct_tables[key] = lr["active_table_bits"]
    leaf_active_table_sum = sum(distinct_tables.values())
    library_total_bits = (
        (selector_bits if selector_in_persistent else 0)
        + leaf_persistent_max
        + leaf_active_table_sum
        + protocol_bits
    )
    preprocessing_transitions_sum = sum(
        lr["preprocessing_transitions"] for lr in leaf_records
    )
    preprocessing_transitions_max = max(
        lr["preprocessing_transitions"] for lr in leaf_records
    )
    runtime_task_lookups = h
    runtime_total_ops_worst = ident_worst + runtime_task_lookups + int(runtime_selection_lookups)
    runtime_total_ops_expected = ident_exp + runtime_task_lookups + int(runtime_selection_lookups)

    policy = {
        "kind": kind,
        "name": name,
        "leaf_count": len(leaves),
        "leaves": [ [family.envs[j].name for j in sorted(s)] for s in sorted(leaves, key=lambda z: tuple(sorted(z))) ],
        "leaf_records": [
            {
                "env_names": lr["env_names"],
                "union_schedule": lr["union_schedule"],
                "class_counts": lr["class_counts"],
                "state_counts": lr["state_counts"],
                "persistent_bits": lr["persistent_bits"],
                "interface_bits": lr["interface_bits"],
                "region_tables_bits": lr["region_tables_bits"],
                "active_table_bits": lr["active_table_bits"],
                "runtime_stored_bits": lr["runtime_stored_bits"],
                "full_description_bits": lr["full_description_bits"],
                "all_layer_encoder_bits": lr["all_layer_encoder_bits"],
                "transition_bits": lr["transition_bits"],
                "initialization_table_bits": lr["initialization_table_bits"],
                "terminal_output_table_bits": lr["terminal_output_table_bits"],
                "preprocessing_transitions": lr["preprocessing_transitions"],
                "verification_ok": lr["verification"]["ok"],
                "minimality_pairs_checked": lr["verification"]["minimality_pairs_checked"],
                "rollout_checks": lr["verification"]["rollout_checks"],
            }
            for lr in leaf_records
        ],
        "leaf_persistent_bits_max": leaf_persistent_max,
        "selector_bits": int(selector_bits),
        "selector_in_persistent": bool(selector_in_persistent),
        "task_persistent_bits_worst": pers_worst,
        "task_persistent_bits_expected": pers_exp,
        "task_active_table_bits_worst": active_worst,
        "task_active_table_bits_expected": active_exp,
        "task_runtime_stored_bits_worst": stored_worst,
        "task_runtime_stored_bits_expected": stored_exp,
        "task_full_description_bits_worst": full_worst,
        "task_full_description_bits_expected": full_exp,
        "leaf_active_table_bits_sum": leaf_active_table_sum,
        "leaf_active_table_bits_sum_unshared": leaf_active_table_sum_unshared,
        "distinct_leaf_schedules": len(distinct_tables),
        "query_branch_bits": int(query_branch_bits),
        "query_structure_bits": int(query_structure_bits),
        "query_protocol_bits": query_protocol_bits,
        "sensor_mask_bits": int(sensor_mask_bits),
        "sensor_observation_bits_per_run": int(sensor_observation_bits),
        "sensor_decoder_bits": int(sensor_decoder_bits),
        "sensor_protocol_bits": sensor_protocol_bits,
        "extra_protocol_bits": int(extra_protocol_bits),
        "protocol_bits_total": protocol_bits,
        "library_total_bits": library_total_bits,
        "queries_worst": max(query_depths) if query_depths and max(query_depths) > 0 else 0,
        "queries_expected": (
            sum(prior[e] * query_depths[e] for e in range(m))
            if query_depths is not None
            else Fraction(0)
        ),
        "sensor_count": int(sensor_count),
        "sensor_mask": [family.sensors[i].name for i in (sensor_mask or [])],
        "sensor_read_rounds": 1 if sensor_count > 0 else 0,
        "identification_ops_worst": ident_worst,
        "identification_ops_expected": ident_exp,
        "runtime_task_lookups": runtime_task_lookups,
        "runtime_selection_lookups": int(runtime_selection_lookups),
        "runtime_total_ops_worst": runtime_total_ops_worst,
        "runtime_total_ops_expected": runtime_total_ops_expected,
        "preprocessing_transitions_sum_leaves": preprocessing_transitions_sum,
        "preprocessing_transitions_max_leaf": preprocessing_transitions_max,
        "per_env": per_env,
        "verification_ok": all(lr["verification"]["ok"] for lr in leaf_records),
        "verification_leaf_rollout_checks": sum(
            lr["verification"]["rollout_checks"] for lr in leaf_records
        ),
        "verification_minimality_pairs_checked": sum(
            lr["verification"]["minimality_pairs_checked"] for lr in leaf_records
        ),
    }
    if tree is not None:
        policy["query_tree"] = query_tree_to_dict(tree, family)
    return policy


# ---------------------------------------------------------------------------
# Robust, clairvoyant, query, sensor, and belief-adaptive policies
# ---------------------------------------------------------------------------


def robust_policy(family: Family, leaf_cache: LeafCache) -> dict:
    all_sub = frozenset(range(family.m))
    return assemble_policy(
        family,
        leaf_cache,
        kind="robust",
        name="robust_union",
        leaves=[all_sub],
        leaf_for_env=[all_sub] * family.m,
        selector_bits=0,
        runtime_selection_lookups=0,
    )


def clairvoyant_benchmark(family: Family, leaf_cache: LeafCache) -> dict:
    leaves = [frozenset([e]) for e in range(family.m)]
    leaf_for_env = [frozenset([e]) for e in range(family.m)]
    pol = assemble_policy(
        family,
        leaf_cache,
        kind="clairvoyant_benchmark",
        name="clairvoyant_zero_cost_identification",
        leaves=leaves,
        leaf_for_env=leaf_for_env,
        selector_bits=0,
        runtime_selection_lookups=0,
    )
    # This is a lower-bound benchmark, not a deployable single design.
    pol["deployable"] = False
    pol["library_total_bits_if_all_leaves_stored"] = (
        pol["leaf_persistent_bits_max"] + pol["leaf_active_table_bits_sum"]
    )
    return pol


# --- query trees -----------------------------------------------------------


@dataclass(frozen=True)
class QueryTree:
    subset: frozenset
    query_index: Optional[int] = None
    children: Tuple[Tuple[int, "QueryTree"], ...] = ()

    @property
    def is_leaf(self) -> bool:
        return self.query_index is None


def enumerate_query_trees(family: Family, max_trees: int = 200000) -> Tuple[List[QueryTree], dict]:
    """Enumerate every information-splitting deterministic query tree.

    Stopping at any node is allowed (partial identification).  A query that
    does not split the current belief is never useful and is omitted.
    """
    if family.m == 1 or not family.queries:
        return [QueryTree(frozenset(range(family.m)))], {
            "enumerated": 1,
            "truncated": False,
        }
    cache: Dict[frozenset, List[QueryTree]] = {}
    truncated = False

    def rec(subset: frozenset) -> List[QueryTree]:
        nonlocal truncated
        if subset in cache:
            return cache[subset]
        trees: List[QueryTree] = [QueryTree(subset)]  # stop here
        for qi, q in enumerate(family.queries):
            groups: Dict[int, List[int]] = {}
            for e in sorted(subset):
                groups.setdefault(int(q.outcomes[e]), []).append(e)
            if len(groups) < 2:
                continue
            outs = sorted(groups)
            child_options = [rec(frozenset(groups[o])) for o in outs]
            total = 1
            for opts in child_options:
                total *= len(opts)
            if len(trees) + total > max_trees:
                truncated = True
                break
            for combo in product(*child_options):
                children = tuple((o, t) for o, t in zip(outs, combo))
                trees.append(QueryTree(subset, qi, children))
            if truncated:
                break
        cache[subset] = trees
        return trees

    all_trees = rec(frozenset(range(family.m)))
    return all_trees, {"enumerated": len(all_trees), "truncated": truncated}


def query_tree_walk(tree: QueryTree):
    """Return internal nodes (subset, query_index, children) and leaf subsets."""
    internal = []
    leaves = []

    def rec(node: QueryTree, depth: int) -> None:
        if node.is_leaf:
            leaves.append(node.subset)
            return
        internal.append((node.subset, node.query_index, node.children))
        for _, child in node.children:
            rec(child, depth + 1)

    rec(tree, 0)
    return internal, leaves


def query_tree_to_dict(tree: QueryTree, family: Family) -> dict:
    if tree.is_leaf:
        return {
            "type": "leaf",
            "envs": [family.env_name(e) for e in sorted(tree.subset)],
        }
    q = family.queries[int(tree.query_index)]
    return {
        "type": "query",
        "query": q.name,
        "envs": [family.env_name(e) for e in sorted(tree.subset)],
        "outcomes": {
            str(out): query_tree_to_dict(child, family)
            for out, child in tree.children
        },
    }


def query_tree_policy(
    family: Family, leaf_cache: LeafCache, tree: QueryTree
) -> dict:
    internal, leaf_subsets = query_tree_walk(tree)
    # Compute per-environment leaf and depth deterministically.
    leaf_for_env: List[Optional[frozenset]] = [None] * family.m
    depths = [0] * family.m
    total_nodes = 0

    def rec(node: QueryTree, depth: int) -> None:
        nonlocal total_nodes
        total_nodes += 1
        if node.is_leaf:
            for e in sorted(node.subset):
                leaf_for_env[e] = node.subset
                depths[e] = depth
            return
        for _, child in node.children:
            rec(child, depth + 1)

    rec(tree, 0)
    assert all(x is not None for x in leaf_for_env)
    leaves_unique = sorted(leaf_subsets, key=lambda s: tuple(sorted(s)))
    L = len(leaves_unique)
    selector_bits = ceil_log2(L) if L > 1 else 0
    branch_bits = 0
    for subset, qi, children in internal:
        k_node = len(children)
        branch_bits += len(subset) * ceil_log2(k_node)
    query_id_bits = ceil_log2(max(1, len(family.queries)))
    node_id_bits = ceil_log2(max(1, total_nodes))
    structure_bits = (
        len(internal) * query_id_bits
        + max(0, total_nodes - 1) * node_id_bits
        + L * ceil_log2(max(1, L))
    )
    policy = assemble_policy(
        family,
        leaf_cache,
        kind="query_tree" if internal else "query_tree_leaf",
        name="query_tree",
        leaves=leaves_unique,
        leaf_for_env=[frozenset(x) for x in leaf_for_env],  # type: ignore[arg-type]
        selector_bits=selector_bits,
        query_depths=depths,
        query_branch_bits=branch_bits,
        query_structure_bits=structure_bits,
        identification_ops_by_env=depths,
        runtime_selection_lookups=(1 if L > 1 else 0),
        tree=tree,
    )
    policy["query_tree_nodes"] = total_nodes
    policy["query_tree_internal_nodes"] = len(internal)
    return policy


# --- sensor masks ----------------------------------------------------------


def sensor_signatures(family: Family, mask: int) -> Tuple[Tuple[int, ...], ...]:
    sigs = []
    for e in range(family.m):
        sig = tuple(
            int(sensor.outcomes[e])
            for i, sensor in enumerate(family.sensors)
            if (mask >> i) & 1
        )
        sigs.append(sig)
    return tuple(sigs)


def sensor_mask_policy(family: Family, leaf_cache: LeafCache, mask: int) -> dict:
    sigs = sensor_signatures(family, mask)
    groups: Dict[Tuple[int, ...], List[int]] = {}
    for e, sig in enumerate(sigs):
        groups.setdefault(sig, []).append(e)
    leaves = [frozenset(groups[k]) for k in sorted(groups)]
    leaf_for_env = [frozenset(groups[sigs[e]]) for e in range(family.m)]
    L = len(leaves)
    sensor_indices = [i for i in range(len(family.sensors)) if (mask >> i) & 1]
    sensor_count = len(sensor_indices)
    if sensor_count == 0:
        mask_bits = 0
        obs_bits = 0
        decoder_bits = 0
        selector_bits = 0
        selection_lookups = 0
    else:
        mask_bits = len(family.sensors)
        obs_bits = sum(
            ceil_log2(max(1, len({int(family.sensors[i].outcomes[e]) for e in range(family.m)})))
            for i in sensor_indices
        )
        decoder_bits = L * ceil_log2(L) if L > 1 else 0
        selector_bits = ceil_log2(L) if L > 1 else 0
        selection_lookups = 1 if L > 1 else 0
    policy = assemble_policy(
        family,
        leaf_cache,
        kind="sensor_mask" if sensor_count > 0 else "sensor_mask_empty",
        name="sensor_mask",
        leaves=leaves,
        leaf_for_env=leaf_for_env,
        selector_bits=selector_bits,
        sensor_mask=sensor_indices,
        sensor_count=sensor_count,
        sensor_mask_bits=mask_bits,
        sensor_observation_bits=obs_bits,
        sensor_decoder_bits=decoder_bits,
        identification_ops_by_env=[sensor_count] * family.m,
        runtime_selection_lookups=selection_lookups,
    )
    policy["sensor_mask_index"] = int(mask)
    policy["sensor_signatures"] = [
        {"env": family.env_name(e), "signature": list(sigs[e])}
        for e in range(family.m)
    ]
    policy["leaf_count"] = L
    return policy


def enumerate_sensor_policies(family: Family, leaf_cache: LeafCache) -> List[dict]:
    if not family.sensors:
        return [sensor_mask_policy(family, leaf_cache, 0)]
    return [
        sensor_mask_policy(family, leaf_cache, mask)
        for mask in range(1 << len(family.sensors))
    ]


# --- greedy sensor baselines ----------------------------------------------


def greedy_min_sensor_full_identification(family: Family) -> Optional[int]:
    """Deterministic greedy: add the sensor producing most signature classes."""
    if not family.sensors:
        return 0
    mask = 0
    target = family.m
    while True:
        sigs = sensor_signatures(family, mask)
        if len(set(sigs)) == target:
            return mask
        best = None
        best_key = None
        for i in range(len(family.sensors)):
            if (mask >> i) & 1:
                continue
            cand = mask | (1 << i)
            csigs = sensor_signatures(family, cand)
            counts: Dict[Tuple[int, ...], int] = {}
            for s in csigs:
                counts[s] = counts.get(s, 0) + 1
            key = (len(counts), -max(counts.values()), -i)
            if best_key is None or key > best_key:
                best_key = key
                best = cand
        if best is None:
            return None
        if best == mask:
            return None
        mask = best


def greedy_library_sensor(family: Family, leaf_cache: LeafCache) -> int:
    """Deterministic greedy: add sensor only if library_total_bits improves."""
    mask = 0
    current = sensor_mask_policy(family, leaf_cache, mask)
    current_key = (
        current["library_total_bits"],
        current["sensor_count"],
        current["task_persistent_bits_worst"],
        current["task_active_table_bits_worst"],
    )
    while True:
        best_mask = None
        best_key = current_key
        for i in range(len(family.sensors)):
            if (mask >> i) & 1:
                continue
            cand = mask | (1 << i)
            pol = sensor_mask_policy(family, leaf_cache, cand)
            key = (
                pol["library_total_bits"],
                pol["sensor_count"],
                pol["task_persistent_bits_worst"],
                pol["task_active_table_bits_worst"],
            )
            if key < best_key:
                best_key = key
                best_mask = cand
        if best_mask is None:
            return mask
        mask = best_mask
        current_key = best_key


def greedy_active_table_sensor(family: Family, leaf_cache: LeafCache) -> int:
    """Deterministic greedy: add sensor if worst active table bits improve."""
    mask = 0
    current = sensor_mask_policy(family, leaf_cache, mask)
    current_key = (
        current["task_active_table_bits_worst"],
        current["task_persistent_bits_worst"],
        current["sensor_count"],
        current["library_total_bits"],
    )
    while True:
        best_mask = None
        best_key = current_key
        for i in range(len(family.sensors)):
            if (mask >> i) & 1:
                continue
            cand = mask | (1 << i)
            pol = sensor_mask_policy(family, leaf_cache, cand)
            key = (
                pol["task_active_table_bits_worst"],
                pol["task_persistent_bits_worst"],
                pol["sensor_count"],
                pol["library_total_bits"],
            )
            if key < best_key:
                best_key = key
                best_mask = cand
        if best_mask is None:
            return mask
        mask = best_mask
        current_key = best_key


# ---------------------------------------------------------------------------
# Constructive belief-adaptive online passive-observation machine (T2)
# ---------------------------------------------------------------------------


def belief_adaptive_policy(family: Family, leaf_cache: LeafCache) -> dict:
    """Construct a belief-tagged machine using observed boundary inputs.

    Observation/action timing T2: at layer t the machine state already
    encodes the belief S_t consistent with the observed prefix b_0..b_{t-1}.
    It emits out_t(x) based on its state, then observes b_t (b_t in the union
    alphabet for S_t), updates the belief to S_{t+1} = {e in S_t: b_t in
    B^e_t}, and transitions.  The construction is exact and rollout-verified;
    it is an explicit policy, not claimed minimal among all online machines.
    """
    region = family.region
    h = region.h
    m = family.m
    K = region.alphabet_size
    envs = family.envs

    def allowed_symbols(mask: int, t: int) -> Tuple[int, ...]:
        syms = set()
        for e in range(m):
            if (mask >> e) & 1:
                syms.update(envs[e].B[t])
        return tuple(sorted(syms))

    # Reachable beliefs and belief transitions.
    beliefs: List[set] = [set() for _ in range(h + 1)]
    beliefs[0].add((1 << m) - 1)
    belief_trans: List[Dict[Tuple[int, int], int]] = [dict() for _ in range(h)]
    for t in range(h):
        for S in sorted(beliefs[t]):
            for b in allowed_symbols(S, t):
                Sb = 0
                for e in range(m):
                    if ((S >> e) & 1) and (b in envs[e].B[t]):
                        Sb |= 1 << e
                belief_trans[t][(S, b)] = Sb
                beliefs[t + 1].add(Sb)

    # Reachable block states per (t, belief).
    X: List[Dict[int, set]] = [dict() for _ in range(h + 1)]
    X[0][(1 << m) - 1] = set(region.init_states)
    for t in range(h):
        for S in sorted(beliefs[t]):
            xs = X[t].get(S, set())
            for x in sorted(xs):
                for b in allowed_symbols(S, t):
                    Sb = belief_trans[t][(S, b)]
                    y = region.transition[t][x][b]
                    X[t + 1].setdefault(Sb, set()).add(y)

    # Terminal global classes.
    if region.final_interior:
        terminal_states = sorted(
            {x for S in beliefs[h] for x in X[h].get(S, set())}
        )
        terminal_gid = {x: i for i, x in enumerate(terminal_states)}
        terminal_payloads = list(terminal_states)
        terminal_class_count = len(terminal_states)
    else:
        terminal_gid = None
        terminal_payloads = None
        terminal_class_count = 1

    local_class: List[Dict[int, Dict[int, int]]] = [dict() for _ in range(h + 1)]
    global_for: List[Dict[Tuple[int, int], int]] = [dict() for _ in range(h + 1)]
    state_count = [0] * (h + 1)
    state_output: List[List[int]] = [[] for _ in range(h + 1)]
    state_belief: List[List[int]] = [[] for _ in range(h + 1)]
    state_allowed: List[List[Tuple[int, ...]]] = [[] for _ in range(h + 1)]
    state_transitions: List[List[Dict[int, int]]] = [[] for _ in range(h)]
    state_local_cid: List[List[int]] = [[] for _ in range(h + 1)]

    # Terminal layer.
    state_count[h] = terminal_class_count
    state_output[h] = [0] * terminal_class_count
    state_belief[h] = [0] * terminal_class_count
    state_allowed[h] = [()] * terminal_class_count
    state_local_cid[h] = [0] * terminal_class_count
    for S in sorted(beliefs[h]):
        local_class[h][S] = {}
        for x in sorted(X[h].get(S, set())):
            gid = terminal_gid[x] if region.final_interior else 0
            local_class[h][S][x] = gid

    # Backward refinement over (belief, block state).
    for t in range(h - 1, -1, -1):
        groups_per_S: Dict[int, Dict[tuple, List[int]]] = {}
        for S in sorted(beliefs[t]):
            groups: Dict[tuple, List[int]] = {}
            allowed = allowed_symbols(S, t)
            for x in sorted(X[t].get(S, set())):
                sig_parts = []
                for b in allowed:
                    Sb = belief_trans[t][(S, b)]
                    y = region.transition[t][x][b]
                    if t + 1 == h:
                        next_id = local_class[h][Sb][y]
                    else:
                        next_id = local_class[t + 1][Sb][y]
                    sig_parts.append(next_id)
                sig = (region.output[t][x], tuple(sig_parts))
                groups.setdefault(sig, []).append(x)
            groups_per_S[S] = groups

        # Assign global state ids at this layer.
        gid = 0
        global_for[t] = {}
        outputs_t: List[int] = []
        beliefs_t: List[int] = []
        allowed_t: List[Tuple[int, ...]] = []
        localcid_t: List[int] = []
        for S in sorted(beliefs[t]):
            keys = sorted(groups_per_S[S].keys())
            local_class[t][S] = {}
            for cid, key in enumerate(keys):
                global_for[t][(S, cid)] = gid
                outputs_t.append(int(key[0]))
                beliefs_t.append(S)
                allowed_t.append(allowed_symbols(S, t))
                localcid_t.append(cid)
                for x in groups_per_S[S][key]:
                    local_class[t][S][x] = cid
                gid += 1
        state_count[t] = gid
        state_output[t] = outputs_t
        state_belief[t] = beliefs_t
        state_allowed[t] = allowed_t
        state_local_cid[t] = localcid_t

        # Transitions and output tables using next layer ids.
        transitions_t: List[Dict[int, int]] = [dict() for _ in range(gid)]
        for S in sorted(beliefs[t]):
            keys = sorted(groups_per_S[S].keys())
            for cid, key in enumerate(keys):
                my_gid = global_for[t][(S, cid)]
                rep = groups_per_S[S][key][0]
                for b in allowed_symbols(S, t):
                    Sb = belief_trans[t][(S, b)]
                    y = region.transition[t][rep][b]
                    if t + 1 == h:
                        nxt_gid = local_class[h][Sb][y]
                    else:
                        nxt_cid = local_class[t + 1][Sb][y]
                        nxt_gid = global_for[t + 1][(Sb, nxt_cid)]
                    transitions_t[my_gid][b] = nxt_gid
        state_transitions[t] = transitions_t

    # Initial encoder.
    all_mask = (1 << m) - 1
    init_global = {}
    for x0 in region.init_states:
        cid = local_class[0][all_mask][x0]
        init_global[x0] = global_for[0][(all_mask, cid)]

    # Cost accounting (concrete table sizes for the constructed machine).
    transition_entries = sum(
        len(state_allowed[t][g]) for t in range(h) for g in range(state_count[t])
    )
    output_class_bits = sum(
        state_count[t] * region.output_bits for t in range(h)
    )
    next_class_bits = 0
    for t in range(h):
        root_bits = ceil_log2(max(1, state_count[t + 1]))
        entries = sum(len(state_allowed[t][g]) for g in range(state_count[t]))
        next_class_bits += entries * root_bits
    transition_bits = output_class_bits + next_class_bits
    init_table_bits = len(region.init_states) * ceil_log2(max(1, state_count[0]))
    terminal_output_table_bits = (
        state_count[h] * region.payload_bits if region.final_interior else 0
    )
    region_tables_bits = transition_bits + init_table_bits + terminal_output_table_bits
    all_layer_encoder_bits = 0
    for t in range(h + 1):
        for S in sorted(beliefs[t]):
            cnt = len(set(local_class[t][S].values()))
            states_here = len(X[t].get(S, set()))
            all_layer_encoder_bits += states_here * ceil_log2(max(1, cnt))
    family_iface = family.family_interface_bits()
    active_table_bits = region_tables_bits + family_iface
    persistent_bits = ceil_log2(max(state_count))
    runtime_stored_bits = persistent_bits + active_table_bits
    full_description_bits = runtime_stored_bits + all_layer_encoder_bits
    preprocessing_transitions = sum(
        len(X[t].get(S, set())) * len(allowed_symbols(S, t))
        for t in range(h)
        for S in sorted(beliefs[t])
    )

    # Rollout verification on every env, initial state, allowed word.
    rollout_checks = 0
    rollout_errors: List[str] = []
    belief_checks = 0
    for e in range(m):
        for x0 in region.init_states:
            for word in product(*[tuple(bt) for bt in envs[e].B]):
                rollout_checks += 1
                cur = x0
                gid = init_global[x0]
                S = all_mask
                ok = True
                for t, b in enumerate(word):
                    if state_output[t][gid] != region.output[t][cur]:
                        ok = False
                        break
                    if state_belief[t][gid] != S:
                        ok = False
                        break
                    if b not in state_allowed[t][gid]:
                        ok = False
                        break
                    if b not in state_transitions[t][gid]:
                        ok = False
                        break
                    S = belief_trans[t][(S, b)]
                    cur = region.transition[t][cur][b]
                    gid = state_transitions[t][gid][b]
                if ok:
                    belief_checks += 1
                if ok and region.final_interior:
                    if terminal_payloads[gid] != cur:
                        ok = False
                if not ok:
                    rollout_errors.append(f"env={envs[e].name} init={x0} word={word}")

    policy = {
        "kind": "belief_adaptive_online",
        "name": "belief_tagged_online_T2",
        "deployable": True,
        "leaf_count": 1,
        "state_counts_by_layer": state_count,
        "persistent_bits": persistent_bits,
        "transition_entries": transition_entries,
        "output_class_bits": output_class_bits,
        "next_class_bits": next_class_bits,
        "transition_bits": transition_bits,
        "initialization_table_bits": init_table_bits,
        "terminal_output_table_bits": terminal_output_table_bits,
        "all_layer_encoder_bits": all_layer_encoder_bits,
        "region_tables_bits": region_tables_bits,
        "active_interface_bits": family_iface,
        "active_table_bits": active_table_bits,
        "runtime_stored_bits": runtime_stored_bits,
        "full_description_bits": full_description_bits,
        "library_total_bits": runtime_stored_bits,
        "selector_bits": 0,
        "task_persistent_bits_worst": persistent_bits,
        "task_persistent_bits_expected": Fraction(persistent_bits, 1),
        "task_active_table_bits_worst": active_table_bits,
        "task_active_table_bits_expected": Fraction(active_table_bits, 1),
        "task_runtime_stored_bits_worst": runtime_stored_bits,
        "task_runtime_stored_bits_expected": Fraction(runtime_stored_bits, 1),
        "task_full_description_bits_worst": full_description_bits,
        "task_full_description_bits_expected": Fraction(full_description_bits, 1),
        "queries_worst": 0,
        "queries_expected": Fraction(0),
        "sensor_count": 0,
        "identification_ops_worst": 0,
        "identification_ops_expected": Fraction(0),
        "runtime_task_lookups": h,
        "runtime_selection_lookups": 0,
        "runtime_total_ops_worst": h,
        "runtime_total_ops_expected": Fraction(h, 1),
        "preprocessing_transitions": preprocessing_transitions,
        "belief_counts_by_layer": [len(b) for b in beliefs],
        "verification_ok": not rollout_errors,
        "verification_rollout_checks": rollout_checks,
        "verification_belief_checks": belief_checks,
        "verification_errors": rollout_errors[:20],
        "note": (
            "Explicit belief-tagged online policy; exact construction and "
            "rollout-verified, not claimed minimal among all online machines."
        ),
    }
    return policy


# ---------------------------------------------------------------------------
# Objective extraction and Pareto fronts
# ---------------------------------------------------------------------------


def _get(policy: dict, path: str):
    """Fetch dotted metric path, accepting exact Fractions and ints."""
    cur = policy
    for part in path.split("."):
        cur = cur[part]
    return cur


def min_by_objective(policies: Sequence[dict], fields: Sequence[str]) -> Optional[dict]:
    """Return the deterministic first policy minimizing lexicographic fields."""
    if not policies:
        return None
    def key(p):
        return tuple(_get(p, f) for f in fields)
    return min(policies, key=key)


def pareto_front(
    policies: Sequence[dict], fields: Sequence[str]
) -> List[dict]:
    """Componentwise-minima set over declared metric fields."""
    if not policies:
        return []
    vectors = []
    for p in policies:
        vec = tuple(_get(p, f) for f in fields)
        vectors.append(vec)
    keep = []
    for i, p in enumerate(policies):
        vi = vectors[i]
        dominated = False
        for j, vj in enumerate(vectors):
            if i == j:
                continue
            if all(a <= b for a, b in zip(vj, vi)) and any(
                a < b for a, b in zip(vj, vi)
            ):
                dominated = True
                break
        if not dominated:
            keep.append(p)
    return keep


def summarize_policy(policy: dict, include_tree: bool = False) -> dict:
    """Compact JSON-friendly summary of a policy record."""
    keys = [
        "kind",
        "name",
        "deployable",
        "leaf_count",
        "leaves",
        "selector_bits",
        "leaf_persistent_bits_max",
        "leaf_active_table_bits_sum",
        "leaf_active_table_bits_sum_unshared",
        "distinct_leaf_schedules",
        "task_persistent_bits_worst",
        "task_persistent_bits_expected",
        "task_active_table_bits_worst",
        "task_active_table_bits_expected",
        "task_runtime_stored_bits_worst",
        "task_runtime_stored_bits_expected",
        "task_full_description_bits_worst",
        "task_full_description_bits_expected",
        "library_total_bits",
        "queries_worst",
        "queries_expected",
        "sensor_count",
        "sensor_mask",
        "sensor_mask_bits",
        "sensor_observation_bits_per_run",
        "sensor_decoder_bits",
        "sensor_read_rounds",
        "query_branch_bits",
        "query_structure_bits",
        "query_protocol_bits",
        "protocol_bits_total",
        "identification_ops_worst",
        "identification_ops_expected",
        "runtime_task_lookups",
        "runtime_selection_lookups",
        "runtime_total_ops_worst",
        "runtime_total_ops_expected",
        "preprocessing_transitions_sum_leaves",
        "preprocessing_transitions_max_leaf",
        "verification_ok",
        "verification_leaf_rollout_checks",
        "verification_rollout_checks",
        "belief_counts_by_layer",
        "state_counts_by_layer",
        "note",
    ]
    out = {k: policy[k] for k in keys if k in policy}
    if include_tree and "query_tree" in policy:
        out["query_tree"] = policy["query_tree"]
    if "sensor_mask_index" in policy:
        out["sensor_mask_index"] = policy["sensor_mask_index"]
    if "query_tree_nodes" in policy:
        out["query_tree_nodes"] = policy["query_tree_nodes"]
    if "query_tree_internal_nodes" in policy:
        out["query_tree_internal_nodes"] = policy["query_tree_internal_nodes"]
    if "per_env" in policy:
        out["per_env"] = policy["per_env"]
    return out
