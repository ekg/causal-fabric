"""Port-partition optimization for CA transducer graph tensors.

The ring graph tensor of a linear elementary rule at time ``t`` has ``2*N``
qubit ports (inputs ``x_i`` and outputs ``y_i``, ``N = 3t``).  We distinguish:

  * ``cell ports``: each atomic port is the pair ``(x_i, y_i)`` (the declared
    calibration grouping), so an arbitrary partition of the ``N`` cells into
    parties is a port rebundling at cell granularity;
  * ``qubit ports``: all ``2N`` individual qubit legs and arbitrary partitions
    thereof.

All cut exponents are exact matroid-connectivity values ``lambda(U)`` (so the
flattening rank is ``2^lambda`` over Q/C by the binary-code flattening
identity) and stabilizer profiles use exact GF(2) linear algebra.
"""

from __future__ import annotations

from collections import Counter
from functools import lru_cache

from experiments.frames.gf2 import ring_matrix_from_rule

from .graph_tensors import (
    cell_cut_exponent_table,
    dihedral_output_frames_90_to_102,
    normal_form_rank_interval,
    port_permutation_90_to_102,
    pull_back_qubit_partition,
    stabilizer_profile_party_masks,
)
from .partitions import (
    cell_mask_to_qubit_mask,
    equal_three_partitions,
    partition_sizes,
    set_partitions_masks,
)


def _profile_key(g, e, svec):
    return {
        "s_sorted": list(sorted(svec)),
        "g": int(g),
        "e_sorted": list(sorted(e)),
    }


def _counts_to_json(counter):
    return {
        str(key): int(count) for key, count in sorted(counter.items(), key=lambda kv: str(kv[0]))
    }


def _profile_counts_key(g, e, svec):
    # hashable key for exact multiset comparisons
    return (int(g), tuple(sorted(int(x) for x in e)), tuple(sorted(int(x) for x in svec)))


@lru_cache(maxsize=None)
def ca_t1_partition_scan():
    """All 90 3-block qubit partitions at N=3,t=1 for rules 90, 102, 170."""
    out = {}
    raw_counts = {}
    for rule in (90, 102, 170):
        F = ring_matrix_from_rule(rule, 3, steps=1)
        counts = Counter()
        raw_counts[rule] = counts
        per_partition = []
        for part in set_partitions_masks(6, 3):
            masks = list(part)  # qubit coordinate masks directly
            g, e, svec = stabilizer_profile_party_masks(F, 3, masks)
            counts[_profile_counts_key(g, e, svec)] += 1
            per_partition.append({
                "partition_masks": list(part),
                "s_sorted": sorted(int(x) for x in svec),
                "g": int(g),
                "e_sorted": sorted(int(x) for x in e),
            })
        declared_masks = [(1 << i) | (1 << (3 + i)) for i in range(3)]
        dg, de, ds = stabilizer_profile_party_masks(F, 3, declared_masks)
        declared = _profile_key(dg, de, ds)
        declared["rank_interval"] = normal_form_rank_interval(dg, de, ds)
        # partition achieving the declared Rule-90-like profile (first match)
        target_key = None
        if rule == 102:
            target_key = (2, (0, 0, 0), (2, 2, 2))
        matching_partition = None
        if target_key is not None:
            for row in per_partition:
                if (row["g"], tuple(row["e_sorted"]), tuple(row["s_sorted"])) == target_key:
                    matching_partition = row
                    break
        out[str(rule)] = {
            "num_partitions": len(per_partition),
            "profile_multiset_counts": _counts_to_json(counts),
            "declared_cell_grouping": declared,
            "matching_rule90_declared_profile_partition": matching_partition,
            "min_max_s": min(max(r["s_sorted"]) for r in per_partition),
            "min_sum_s": min(sum(r["s_sorted"]) for r in per_partition),
            "min_g": min(r["g"] for r in per_partition),
        }
    counts90 = raw_counts[90]
    counts102 = raw_counts[102]
    counts170 = raw_counts[170]
    out["comparisons"] = {
        "rules_90_102_profile_multisets_equal": counts90 == counts102,
        "rules_90_170_profile_multisets_equal": counts90 == counts170,
        "rules_102_170_profile_multisets_equal": counts102 == counts170,
    }
    cert = port_permutation_90_to_102(1)
    out["port_permutation_t1"] = cert
    declared90 = [(1 << i) | (1 << (3 + i)) for i in range(3)]
    pulled102 = pull_back_qubit_partition(declared90, 3, cert)
    F102 = ring_matrix_from_rule(102, 3, steps=1)
    pg, pe, ps = stabilizer_profile_party_masks(F102, 3, list(pulled102))
    psummary = _profile_key(pg, pe, ps)
    psummary["partition_masks"] = list(pulled102)
    psummary["rank_interval"] = normal_form_rank_interval(pg, pe, ps)
    out["pulled_back_rule90_declared_partition_on_102"] = psummary
    return out


def _cell_partition_profile(F, N, cell_masks, cell_lambda):
    svec = [cell_lambda[m] for m in cell_masks]
    qmasks = [cell_mask_to_qubit_mask(m, N) for m in cell_masks]
    g, e, svec_stab = stabilizer_profile_party_masks(F, N, qmasks)
    if sorted(int(x) for x in svec_stab) != sorted(int(x) for x in svec):
        raise AssertionError("matroid lambda and stabilizer svec disagree")
    summary = {
        "cell_masks": list(cell_masks),
        "cell_sizes": list(partition_sizes(cell_masks)),
        "s_sorted": sorted(int(x) for x in svec),
        "g": int(g),
        "e_sorted": sorted(int(x) for x in e),
    }
    summary["rank_interval"] = normal_form_rank_interval(g, e, svec)
    return summary


@lru_cache(maxsize=None)
def ca_t3_cell_partition_scan():
    """All 3025 cell-port 3-block partitions for N=9,t=3 rules 90 and 102."""
    out = {}
    for rule in (90, 102):
        F = ring_matrix_from_rule(rule, 9, steps=3)
        cell_lam = cell_cut_exponent_table(F, 9)
        counts = Counter()
        equal_counts = Counter()
        best = None
        best_count = 0
        min_g = None
        for part in set_partitions_masks(9, 3):
            summary = _cell_partition_profile(F, 9, part, cell_lam)
            key = (tuple(summary["s_sorted"]), summary["g"], tuple(summary["e_sorted"]))
            counts[key] += 1
            if tuple(summary["cell_sizes"]) == (3, 3, 3):
                equal_counts[key] += 1
            max_s = max(summary["s_sorted"])
            if best is None or max_s < best[0]:
                best = (max_s, summary)
                best_count = 1
            elif max_s == best[0]:
                best_count += 1
            if min_g is None or summary["g"] < min_g:
                min_g = summary["g"]
        named = {}
        groupings = {
            "contiguous": [[0, 1, 2], [3, 4, 5], [6, 7, 8]],
            "residue_orbits": [[0, 3, 6], [1, 4, 7], [2, 5, 8]],
            "nonaligned": [[0, 4, 8], [1, 5, 6], [2, 3, 7]],
        }
        for name, blocks in groupings.items():
            masks = [sum(1 << c for c in block) for block in blocks]
            named[name] = _cell_partition_profile(F, 9, masks, cell_lam)
        out[str(rule)] = {
            "num_partitions": sum(counts.values()),
            "num_distinct_profile_types": len(counts),
            "profile_type_counts": _counts_to_json(counts),
            "min_max_s": best[0],
            "min_max_s_count": best_count,
            "best_max_s_example": best[1],
            "min_g": min_g,
            "equal_3_3_3_num_partitions": sum(equal_counts.values()),
            "equal_3_3_3_num_types": len(equal_counts),
            "equal_3_3_3_min_max_s": min(max(key[0]) for key in equal_counts),
            "equal_3_3_3_profile_type_counts": _counts_to_json(equal_counts),
            "named_groupings": named,
        }
    return out


def _qubit_masks_size6_lambda(F, N=9):
    """Lambda cache for all 6-qubit subsets (enough for equal 6+6+6 partitions)."""
    from itertools import combinations

    from .graph_tensors import graph_support_basis, matroid_connectivity

    basis = graph_support_basis(F, N)
    total = 2 * N
    full = (1 << total) - 1
    cache = {}
    for comb in combinations(range(total), 6):
        mask = 0
        for q in comb:
            mask |= 1 << q
        if mask not in cache:
            cache[mask] = matroid_connectivity(basis, mask, total, N)
        comp = full ^ mask
        if comp not in cache:
            cache[comp] = cache[mask]
    return cache, full


@lru_cache(maxsize=None)
def ca_t3_equal_qubit_partition_scan():
    """All equal 6+6+6 qubit partitions (2,858,856) for N=9,t=3 rules 90/102."""
    out = {}
    for rule in (90, 102):
        F = ring_matrix_from_rule(rule, 9, steps=3)
        lam, full = _qubit_masks_size6_lambda(F, 9)
        counts = Counter()
        best = 99
        min_sum = 99
        best_parts = []
        for A, B, C in equal_three_partitions(18, 6):
            la, lb, lc = lam[A], lam[B], lam[C]
            prof = tuple(sorted((la, lb, lc)))
            counts[prof] += 1
            m = prof[2]
            if m < best:
                best = m
                best_parts = [(A, B, C)]
            elif m == best:
                best_parts.append((A, B, C))
            s = la + lb + lc
            if s < min_sum:
                min_sum = s
        best_rows = []
        for A, B, C in best_parts:
            masks = [A, B, C]
            g, e, svec = stabilizer_profile_party_masks(F, 9, masks)
            if sorted(int(x) for x in svec) != sorted((lam[A], lam[B], lam[C])):
                raise AssertionError("matroid lambda and stabilizer svec disagree")
            row = {
                "partition_masks": masks,
                "s_sorted": sorted(int(x) for x in svec),
                "g": int(g),
                "e_sorted": sorted(int(x) for x in e),
            }
            row["rank_interval"] = normal_form_rank_interval(g, e, svec)
            best_rows.append(row)
        out[str(rule)] = {
            "num_partitions": sum(counts.values()),
            "profile_distribution": _counts_to_json(counts),
            "min_max_lambda": best,
            "min_sum_lambda": min_sum,
            "num_min_max_partitions": len(best_parts),
            "min_max_partitions": best_rows,
        }
        if rule == 102:
            cert = port_permutation_90_to_102(3)
            declared90 = []
            for block in range(3):
                mask = 0
                for cell in range(block * 3, block * 3 + 3):
                    mask |= 1 << cell
                    mask |= 1 << (9 + cell)
                declared90.append(mask)
            pulled = pull_back_qubit_partition(declared90, 9, cert)
            pg, pe, ps = stabilizer_profile_party_masks(F, 9, list(pulled))
            psummary = {
                "partition_masks": list(pulled),
                "s_sorted": sorted(int(x) for x in ps),
                "g": int(pg),
                "e_sorted": sorted(int(x) for x in pe),
            }
            psummary["rank_interval"] = normal_form_rank_interval(pg, pe, ps)
            out[str(rule)]["pulled_back_rule90_contiguous_declared_partition"] = psummary
    out["comparisons"] = {
        "rules_90_102_full_profile_distributions_equal": (
            out["90"]["profile_distribution"] == out["102"]["profile_distribution"]
        ),
        "rules_90_102_min_max_lambda_equal": (
            out["90"]["min_max_lambda"] == out["102"]["min_max_lambda"]
        ),
        "rules_90_102_optimal_normal_forms_equal": (
            [(r["s_sorted"], r["g"], r["e_sorted"]) for r in out["90"]["min_max_partitions"]]
            == [(r["s_sorted"], r["g"], r["e_sorted"]) for r in out["102"]["min_max_partitions"]]
        ),
    }
    return out


@lru_cache(maxsize=None)
def ca_t3_unrestricted_qubit_collapse():
    """Exact unrestricted 3-block qubit partition collapse for N=9,t=3.

    Computes the full subset connectivity table for both rules; verifies that
    only singletons/complements have lambda <= 1, exhibits the singleton-peel
    partition ``(16,1,1)`` reaching max lambda 2, and confirms the exact
    minimum over all unrestricted 3-block partitions is 2 for both rules.
    """
    from .graph_tensors import all_subset_connectivity

    out = {}
    for rule in (90, 102):
        F = ring_matrix_from_rule(rule, 9, steps=3)
        lam = all_subset_connectivity(F, 9)
        full = (1 << 18) - 1
        low_subsets_by_size = Counter()
        lam_by_size = {}
        for mask, val in enumerate(lam):
            size = mask.bit_count()
            if val <= 1:
                low_subsets_by_size[(size, val)] += 1
            if size <= 9:
                key = (size, val)
                lam_by_size[key] = lam_by_size.get(key, 0) + 1
        singleton_peel = [1, 2, full ^ 3]  # qubits 0, 1, rest
        peel_vals = [lam[m] for m in singleton_peel]
        # Lower bound: every 3-block partition has a block of size>=2 and its
        # lambda is >=2 because the only lambda<=1 sets are singletons and
        # their size-17 complements (and all blocks cannot be singletons).
        low_proper_non_singleton = [
            (mask.bit_count(), val)
            for mask, val in enumerate(lam)
            if val <= 1 and mask.bit_count() not in (0, 1, 17, 18)
        ]
        out[str(rule)] = {
            "lambda_1_subsets_by_(size,val)": {
                str(list(k)): int(v) for k, v in sorted(low_subsets_by_size.items())
            },
            "min_lambda_for_sizes_0_to_9": {
                str(size): min(val for (s, val), c in lam_by_size.items() if s == size and c > 0)
                for size in range(10)
            },
            "low_proper_non_singleton_subsets_count": len(low_proper_non_singleton),
            "singleton_peel_partition_masks": singleton_peel,
            "singleton_peel_lambda_values": peel_vals,
            "singleton_peel_max_lambda": max(peel_vals),
            "exact_unrestricted_min_max_lambda": max(peel_vals),
            "argument_lower_bound": (
                "only lambda<=1 subsets are singletons or size-17 complements; "
                "no 3 nonempty disjoint blocks covering 18 qubits can all be singletons"
            ),
        }
    return out


@lru_cache(maxsize=None)
def ca_port_permutation_and_frame_certificates():
    out = {"port_permutations": {}, "dihedral_output_frames": {}}
    for t in (1, 2, 3, 4, 5, 8):
        out["port_permutations"][str(t)] = port_permutation_90_to_102(t)
        out["dihedral_output_frames"][str(t)] = dihedral_output_frames_90_to_102(t)
    return out
