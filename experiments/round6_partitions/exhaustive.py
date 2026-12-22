"""Exact exhaustive partition-cost tables for all 3- and 4-qubit GF(2) tensors.

For every tensor the declared objectives are:
  * ``cut_min[k] = min over k-block partitions of max_B rank_GF2(T_{B|B^c})``;
  * ``cp_min[k] = min over k-block partitions of exact GF(2) CP rank``.

For k=2 the CP rank of a bipartite tensor equals its flattening rank, so
``cp_min[2] = cut_min[2]``.  For k=3 on four qubits, the six 3-block
partitions are indexed by the merged pair (block sizes 2+1+1); for k=4 the
partition is the unique all-singleton one.
"""

from __future__ import annotations

from collections import Counter
from functools import lru_cache
from itertools import combinations

from experiments.r5b_partition.gf2_tensors import (
    canonical_bipartitions,
    exact_rank_table,
    flattening_rank_gf2,
    full_cut_function_gf2,
)
from experiments.r5b_partition.partitions import set_partitions_masks

from .tensors import all_cut_ranks_gf2, packed_mask, w_states, ghz_states


@lru_cache(maxsize=None)
def exhaustive_n3_gf2_partition_costs():
    table = exact_rank_table(3)
    parts = {k: list(set_partitions_masks(3, k)) for k in (2, 3)}
    cut_dist = {2: Counter(), 3: Counter()}
    cp_dist = {2: Counter(), 3: Counter()}
    joint3 = Counter()
    for mask in range(1 << 8):
        fc = all_cut_ranks_gf2(mask, 3)
        cut_min = {}
        for k in (2, 3):
            cut_min[k] = min(
                max(fc[block] for block in part) for part in parts[k]
            )
            cut_dist[k][cut_min[k]] += 1
        cp2 = cut_min[2]  # bipartite CP rank = flattening rank
        cp3 = int(table[mask])
        cp_dist[2][cp2] += 1
        cp_dist[3][cp3] += 1
        joint3[(cut_min[3], cp3)] += 1
    ghz_mask = packed_mask(ghz_states(3))
    w_mask = packed_mask(w_states(3))
    named = {}
    for name, mask in (("ghz3", ghz_mask), ("w3", w_mask)):
        fc = all_cut_ranks_gf2(mask, 3)
        cut_min = {
            str(k): min(max(fc[block] for block in part) for part in parts[k])
            for k in (2, 3)
        }
        named[name] = {
            "mask": mask,
            "cut_ranks": {str(s): r for s, r in sorted(fc.items())},
            "complete_cut_function_all_two": set(fc.values()) == {2},
            "cut_min": cut_min,
            "cp_rank_full_3party": int(table[mask]),
            "cp_min": {"2": cut_min["2"], "3": int(table[mask])},
        }
    return {
        "num_tensors": 256,
        "cut_min_distributions": {
            str(k): dict(sorted(cut_dist[k].items())) for k in (2, 3)
        },
        "cp_min_distributions": {
            str(k): dict(sorted(cp_dist[k].items())) for k in (2, 3)
        },
        "max_cut_min": {
            str(k): max(cut_dist[k]) for k in (2, 3)
        },
        "max_cp_min": {
            str(k): max(cp_dist[k]) for k in (2, 3)
        },
        "joint_k3_cutmin_cpmin": {
            f"{c},{p}": count for (c, p), count in sorted(joint3.items())
        },
        "named": named,
        "same_complete_cut_function_ghz3_w3": (
            named["ghz3"]["cut_ranks"] == named["w3"]["cut_ranks"]
        ),
    }


@lru_cache(maxsize=None)
def exhaustive_n4_gf2_partition_costs():
    table4 = exact_rank_table(4)
    pairs = list(combinations(range(4), 2))
    pair_tables = {pair: exact_rank_table(4, pair) for pair in pairs}
    parts = {k: list(set_partitions_masks(4, k)) for k in (2, 3, 4)}
    cut_dist = {2: Counter(), 3: Counter(), 4: Counter()}
    cp_dist = {2: Counter(), 3: Counter(), 4: Counter()}
    joint3 = Counter()
    joint4 = Counter()
    pair_cut4_asymmetry = 0
    canonical_pair_cuts = [0b0011, 0b0101, 0b1001]
    for mask in range(1 << 16):
        fc = full_cut_function_gf2(mask, 4)
        cut_min = {}
        for k in (2, 3, 4):
            cut_min[k] = min(
                max(fc[block] for block in part) for part in parts[k]
            )
            cut_dist[k][cut_min[k]] += 1
        cp2 = min(fc.values())
        cp3 = min(int(pair_tables[pair][mask]) for pair in pairs)
        cp4 = int(table4[mask])
        cp_dist[2][cp2] += 1
        cp_dist[3][cp3] += 1
        cp_dist[4][cp4] += 1
        joint3[(cut_min[3], cp3)] += 1
        joint4[(cut_min[4], cp4)] += 1
        if all(fc[subset] == 4 for subset in canonical_pair_cuts):
            pair_cut4_asymmetry += 1
        # sanity: cp2 equals cut_min[2] on every tensor
        if cp2 != cut_min[2]:
            raise AssertionError("bipartite CP rank must equal flattening rank")

    named_masks = {
        "ghz4": (1 << 7) | (1 << 8),
        "w4": (1 << 1) | (1 << 2) | (1 << 4) | (1 << 8),
        "rank6_all_cut_2": 27606,
        "cut_min_3_example": 300,
    }
    named = {}
    for name, mask in named_masks.items():
        fc = full_cut_function_gf2(mask, 4)
        cut_min = {
            str(k): min(max(fc[block] for block in part) for part in parts[k])
            for k in (2, 3, 4)
        }
        cp_values = {
            "2": min(fc.values()),
            "3": min(int(pair_tables[pair][mask]) for pair in pairs),
            "4": int(table4[mask]),
        }
        named[name] = {
            "mask": mask,
            "canonical_cut_vector": [
                fc[s] for s in canonical_bipartitions(4)
            ],
            "complete_cut_function_all_two": set(fc.values()) == {2},
            "cut_min": cut_min,
            "cp_min": cp_values,
            "pair_merged_gf2_ranks": {
                f"{i}{j}": int(pair_tables[(i, j)][mask]) for i, j in pairs
            },
        }
    return {
        "num_tensors": 1 << 16,
        "cut_min_distributions": {
            str(k): dict(sorted(cut_dist[k].items())) for k in (2, 3, 4)
        },
        "cp_min_distributions": {
            str(k): dict(sorted(cp_dist[k].items())) for k in (2, 3, 4)
        },
        "max_cut_min": {
            str(k): max(cut_dist[k]) for k in (2, 3, 4)
        },
        "max_cp_min": {
            str(k): max(cp_dist[k]) for k in (2, 3, 4)
        },
        "joint_k3_cutmin_cpmin": {
            f"{c},{p}": count for (c, p), count in sorted(joint3.items())
        },
        "joint_k4_cutmin_cpmin": {
            f"{c},{p}": count for (c, p), count in sorted(joint4.items())
        },
        "count_all_three_pair_cuts_rank4_gf2": pair_cut4_asymmetry,
        "named": named,
        "ghz4_w4_same_complete_cut_function": (
            named["ghz4"]["canonical_cut_vector"]
            == named["w4"]["canonical_cut_vector"]
        ),
    }
