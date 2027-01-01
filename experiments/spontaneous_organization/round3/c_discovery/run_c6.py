#!/usr/bin/env python3
"""C6 — exact out-of-sample evaluation of Round 2 discovery hypotheses.

Runs the fixed design in PREREGISTRATION.md and writes ``data/c6_results.json``.
Pure stdlib, exact rational arithmetic; every reported number is a finite exact
count or exact rational/float diagnostic (floats labelled).
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import c6_core as C

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
N7 = 7
N8 = 8

R2_HELDOUT_NAMES = [
    "voter",
    "split",
    "biased_voter",
    "noisy_copy1",
    "random_structural_a",
    "random_structural_b",
]
NEW_NAMES = sorted(C.new_q_rules().keys())
HELDOUT_NAMES = R2_HELDOUT_NAMES + NEW_NAMES
AMB_TOPOS = ["cycle", "complete", "path", "star", "circulant2", "K2_5"]
AMB_L3_RULES = ["voter", "q_voter_stay", "q_biased_contest"]
PROFILE_COND_TARGETS = C.C4_TARGETS + ("C2_PERSISTENT", "C2_GENERATIVE")
STAT_NAMES = [
    "max_core_size",
    "max_union_size",
    "max_terminal_active",
    "max_terminal_size",
    "max_extension",
]
C2_CLASSES = [
    "extinct",
    "active_noncore",
    "persistent_static",
    "persistent_generative",
]


def blank_counts():
    return {t: 0 for t in C.TARGET_NAMES}


def inc_counts(d, tv):
    for i, t in enumerate(C.TARGET_NAMES):
        if tv[i]:
            d[t] += 1


def counts_tuple(d):
    return [int(d[t]) for t in C.TARGET_NAMES]


def mean(vals):
    return sum(vals) / len(vals) if vals else None


def dump(obj, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
        f.write("\n")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def ambiguity_groups(keys, ids, truth_vectors, target_names):
    """Return core group summary + non-singleton member groups + conflict examples."""
    groups = defaultdict(list)
    for k, wid, tv in zip(keys, ids, truth_vectors):
        groups[k].append((wid, tv))
    N = len(ids)
    sizes = sorted((len(v) for v in groups.values()), reverse=True)
    member_groups = []
    for members in groups.values():
        if len(members) > 1:
            member_groups.append([m[0] for m in members])
    member_groups.sort()
    summary = {
        "n_worlds": N,
        "n_groups": len(groups),
        "groups_size_gt1": len(member_groups),
        "n_singletons": N - sum(len(g) for g in member_groups),
        "max_group_size": int(sizes[0]) if sizes else 0,
        "mean_compatible_set_size": (sum(s * s for s in sizes) / N) if N else 0.0,
        "groups_members_gt1": member_groups,
        "per_target": {},
        "per_target_conflict_examples": {},
    }
    tindex = {t: i for i, t in enumerate(target_names)}
    for t in target_names:
        idx = tindex[t]
        conflict_groups = 0
        worlds_in_conflict = 0
        majority_hits = 0
        n_pos = 0
        tp = fp = fn = tn = 0
        example = None
        for members in groups.values():
            ys = [m[1][idx] for m in members]
            p = sum(1 for y in ys if y)
            q = len(ys) - p
            n_pos += p
            if p and q:
                conflict_groups += 1
                worlds_in_conflict += len(ys)
                if example is None:
                    example = {
                        "ids": [m[0] for m in members],
                        "truth": [bool(y) for y in ys],
                    }
            majority_hits += max(p, q)
            pred = p > q
            for y in ys:
                if y and pred:
                    tp += 1
                elif y and not pred:
                    fn += 1
                elif (not y) and pred:
                    fp += 1
                else:
                    tn += 1
        acc = majority_hits / N if N else 0.0
        bal = None
        if (tp + fn) > 0 and (tn + fp) > 0:
            bal = 0.5 * (tp / (tp + fn) + tn / (tn + fp))
        summary["per_target"][t] = {
            "n_pos": int(n_pos),
            "n_neg": int(N - n_pos),
            "conflict_groups": int(conflict_groups),
            "worlds_in_conflict": int(worlds_in_conflict),
            "lookup_accuracy": acc,
            "lookup_balanced_accuracy": bal,
            "lookup_tp_fp_fn_tn": [tp, fp, fn, tn],
        }
        if example is not None:
            summary["per_target_conflict_examples"][t] = example
    return summary


def main():
    t_start = time.time()
    DATA.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Kernels and static declarations
    # ------------------------------------------------------------------
    h360 = C.h360_kernels()
    h360_by_name = {name: K for name, K, _ in h360}
    h360_params = {name: params for name, _, params in h360}
    h360_sigs = {C.kernel_signature(K) for _, K, _ in h360}
    g36 = C.g36_kernels()
    g36_sigs = {C.kernel_signature(K) for _, K in g36}
    r2_train = C.c4_training_rules()
    r2_held, r2_source = C.c4_heldout_rules()
    new_rules = C.new_q_rules()
    named = {}
    named.update(r2_train)
    named.update(r2_held)
    named.update(new_rules)
    assert len(named) == 23
    assert len({C.kernel_signature(K) for K in named.values()}) == 23
    outside_names = [n for n, K in named.items() if C.kernel_signature(K) not in h360_sigs]
    assert len(outside_names) == 11, outside_names
    assert len({C.kernel_signature(named[n]) for n in outside_names}) == 11
    named_in_h360 = [n for n in named if n not in outside_names]
    assert len(named_in_h360) == 12
    # Every named G36 rule is in H360; random structural reproduction check.
    for rn in ("random_structural_a", "random_structural_b"):
        assert C.kernel_signature(named[rn]) in g36_sigs
    assert len(C.weight_profile_class(named["voter"])) == 24
    assert len(C.weight_profile_class(named["stay"])) == 16
    assert len(C.weight_profile_class(named["split"])) == 16
    assert len(C.weight_profile_class(named["biased_voter"])) == 48
    for n, K in new_rules.items():
        assert C.kernel_signature(K) not in h360_sigs
        assert len(C.weight_profile_class(K)) >= 1

    topo_metrics_n7 = {
        t: C.topology_metrics(N7, C.topology_edges(N7, t)) for t in C.TOPOS_N7
    }
    topo_metrics_n8 = {
        t: C.topology_metrics(N8, C.topology_edges(N8, t)) for t in C.TOPOS_N8
    }
    topo_edges_n7 = {t: C.topology_edges(N7, t) for t in C.TOPOS_N7}
    topo_edges_n8 = {t: C.topology_edges(N8, t) for t in C.TOPOS_N8}

    # Resource vectors and skeleton stats for named + null classes
    resource_vectors = {n: C.resource_vector(K) for n, K in named.items()}
    h360_skel_sizes = Counter(C.support_skeleton(K) for _, K, _ in h360)
    g36_skel_sizes = Counter(C.support_skeleton(K) for _, K in g36)
    assert dict(g36_skel_sizes) == {(1, 1, 1): 16, (1, 2, 1): 8, (2, 1, 1): 8, (2, 2, 1): 4}
    assert sum(h360_skel_sizes.values()) == 360
    skeleton_list = [list(k) for k in sorted(h360_skel_sizes)]

    # ------------------------------------------------------------------
    # n=7 H360 exact enumeration (strong null class + primary world stats)
    # ------------------------------------------------------------------
    print("[c6] H360 n=7 enumeration ...", flush=True)
    h360_cond = {t: {ic: blank_counts() for ic in ("all0", "all1")} for t in C.TOPOS_N7}
    g36_cond = {t: {ic: blank_counts() for ic in ("all0", "all1")} for t in C.TOPOS_N7}
    h360_skel_pooled = {skel: blank_counts() for skel in h360_skel_sizes}
    g36_skel_pooled = {skel: blank_counts() for skel in g36_skel_sizes}
    h360_kernel_stat_sums = {name: {s: 0 for s in STAT_NAMES} for name, _, _ in h360}
    h360_kernel_target_sums = {name: {t: 0 for t in C.TARGET_NAMES} for name, _, _ in h360}

    primary_counts = blank_counts()
    primary_total = 0
    disagree = [[0] * len(C.TARGET_NAMES) for _ in C.TARGET_NAMES]
    primary_stats_hist = {s: Counter() for s in STAT_NAMES}
    primary_c2_class = Counter()
    ic_flip_counts = {t: 0 for t in C.TARGET_NAMES}
    ic_pair_total = 0

    for topo in C.TOPOS_N7:
        edges = topo_edges_n7[topo]
        for name, K, params in h360:
            trans = C.build_transitions(N7, edges, K)
            adj = C.support_adjacency(N7, trans)
            skel = C.support_skeleton(K)
            tv_by_ic = {}
            for ic, x0 in (("all0", 0), ("all1", (1 << N7) - 1)):
                prof = C.evaluate_state(N7, adj, x0)
                tv = prof["targets"]
                tv_by_ic[ic] = tv
                inc_counts(h360_cond[topo][ic], tv)
                if C.is_g36_params(*params):
                    inc_counts(g36_cond[topo][ic], tv)
                    inc_counts(g36_skel_pooled[skel], tv)
                inc_counts(h360_skel_pooled[skel], tv)
                for i, t in enumerate(C.TARGET_NAMES):
                    if tv[i]:
                        primary_counts[t] += 1
                        h360_kernel_target_sums[name][t] += 1
                for s in STAT_NAMES:
                    h360_kernel_stat_sums[name][s] += prof["stats"][s]
                primary_total += 1
                for i in range(len(C.TARGET_NAMES)):
                    for j in range(i + 1, len(C.TARGET_NAMES)):
                        if tv[i] != tv[j]:
                            disagree[i][j] += 1
                            disagree[j][i] += 1
                for s in STAT_NAMES:
                    primary_stats_hist[s][prof["stats"][s]] += 1
                primary_c2_class[prof["c2_class"]] += 1
            # all0 vs all1 flips
            for i in range(len(C.TARGET_NAMES)):
                if tv_by_ic["all0"][i] != tv_by_ic["all1"][i]:
                    ic_flip_counts[C.TARGET_NAMES[i]] += 1
            ic_pair_total += 1

    print(f"[c6] H360 n=7 done: {primary_total} worlds, {time.time()-t_start:.1f}s", flush=True)

    # ------------------------------------------------------------------
    # n=7 named-rule corpus + features + truncation + one-active
    # ------------------------------------------------------------------
    print("[c6] named n=7 corpus ...", flush=True)
    named_truth = {t: {ic: {} for ic in ("all0", "all1")} for t in C.TOPOS_N7}
    named_one_active_counts = {t: {} for t in C.TOPOS_N7}
    one_active_pooled = {t: 0 for t in C.TARGET_NAMES}
    one_active_hist = {t: Counter() for t in C.TARGET_NAMES}
    features = {L: {} for L in (1, 2, 3)}
    canon_obs = {L: {} for L in (1, 2, 3)}
    trunc_flips = {
        L: {"per_target": {t: 0 for t in C.TARGET_NAMES}, "worlds_any": 0, "of": 0}
        for L in (1, 2, 3)
    }
    named_ic_flips = {t: 0 for t in C.TARGET_NAMES}
    named_ic_pairs = 0

    for topo in C.TOPOS_N7:
        edges = topo_edges_n7[topo]
        for rule in sorted(named):
            K = named[rule]
            trans = C.build_transitions(N7, edges, K)
            adj = C.support_adjacency(N7, trans)
            tv_by_ic = {}
            for ic, x0 in (("all0", 0), ("all1", (1 << N7) - 1)):
                prof = C.evaluate_state(N7, adj, x0)
                tv = prof["targets"]
                tv_by_ic[ic] = tv
                named_truth[topo][ic][rule] = {
                    "truth": [bool(x) for x in tv],
                    "c2_class": prof["c2_class"],
                    "stats": prof["stats"],
                }
                # public horizon observations & features
                for L in (1, 2, 3):
                    obs = C.partial_observation(trans, adj, N7, x0, L)
                    wid = f"{topo}|{ic}|{rule}"
                    features[L][wid] = list(C.public_features(obs))
                    if L in (1, 2) and topo in AMB_TOPOS and rule in HELDOUT_NAMES:
                        canon_obs[L][wid] = obs
                    if L == 3 and topo in AMB_TOPOS and ic == "all0" and rule in AMB_L3_RULES:
                        canon_obs[3][wid] = obs
                    # horizon truncation sensitivity on declared held-out corpus
                    if topo in AMB_TOPOS and rule in HELDOUT_NAMES:
                        tprof = C.truncated_profile_from_obs(N7, trans, x0, obs)
                        ttv = tprof["targets"]
                        trunc_flips[L]["of"] += 1
                        any_flip = False
                        for i, t in enumerate(C.TARGET_NAMES):
                            if tv[i] != ttv[i]:
                                trunc_flips[L]["per_target"][t] += 1
                                any_flip = True
                        if any_flip:
                            trunc_flips[L]["worlds_any"] += 1
            # one-active placements
            oa_counts = blank_counts()
            for i in range(N7):
                x0 = 1 << i
                prof = C.evaluate_state(N7, adj, x0)
                tv = prof["targets"]
                inc_counts(oa_counts, tv)
                for j, t in enumerate(C.TARGET_NAMES):
                    if tv[j]:
                        one_active_pooled[t] += 1
            named_one_active_counts[topo][rule] = [int(oa_counts[t]) for t in C.TARGET_NAMES]
            for t in C.TARGET_NAMES:
                one_active_hist[t][oa_counts[t]] += 1
            # all0 vs all1 named flip
            for i in range(len(C.TARGET_NAMES)):
                if tv_by_ic["all0"][i] != tv_by_ic["all1"][i]:
                    named_ic_flips[C.TARGET_NAMES[i]] += 1
            named_ic_pairs += 1
    print(f"[c6] named n=7 done: {time.time()-t_start:.1f}s", flush=True)

    # ------------------------------------------------------------------
    # Add outside-H360 named kernels to primary all-world statistics
    # ------------------------------------------------------------------
    for topo in C.TOPOS_N7:
        for ic in ("all0", "all1"):
            for rule in outside_names:
                rec = named_truth[topo][ic][rule]
                tv = rec["truth"]
                stats = rec["stats"]
                for i, t in enumerate(C.TARGET_NAMES):
                    if tv[i]:
                        primary_counts[t] += 1
                primary_total += 1
                for i in range(len(C.TARGET_NAMES)):
                    for j in range(i + 1, len(C.TARGET_NAMES)):
                        if tv[i] != tv[j]:
                            disagree[i][j] += 1
                            disagree[j][i] += 1
                for s in STAT_NAMES:
                    primary_stats_hist[s][stats[s]] += 1
                primary_c2_class[C.c2_class_from_targets(tv)] += 1
    assert primary_total == 371 * 16, primary_total
    # H360-only IC flips denominator; outside named added separately to named flips
    print(f"[c6] primary all worlds: {primary_total} (371 kernels x 16), {time.time()-t_start:.1f}s", flush=True)

    # ------------------------------------------------------------------
    # Exact weight-profile null class for each named rule
    # ------------------------------------------------------------------
    print("[c6] PROFILE(K) exact matched nulls ...", flush=True)
    profile_null = {}
    for rule in sorted(named):
        K = named[rule]
        pc = C.weight_profile_class(K)
        assert C.kernel_signature(K) in {C.kernel_signature(Q) for Q in pc}
        pooled = blank_counts()
        per_cond = {
            t: {ic: {tt: 0 for tt in PROFILE_COND_TARGETS} for ic in ("all0", "all1")}
            for t in C.TOPOS_N7
        }
        kernel_target_counts = []
        for Kp in pc:
            kc = blank_counts()
            for topo in C.TOPOS_N7:
                edges = topo_edges_n7[topo]
                trans = C.build_transitions(N7, edges, Kp)
                adj = C.support_adjacency(N7, trans)
                for ic, x0 in (("all0", 0), ("all1", (1 << N7) - 1)):
                    tv = C.evaluate_state(N7, adj, x0)["targets"]
                    inc_counts(kc, tv)
                    inc_counts(pooled, tv)
                    for tt in PROFILE_COND_TARGETS:
                        if tv[C.TARGET_INDEX[tt]]:
                            per_cond[topo][ic][tt] += 1
            kernel_target_counts.append(kc)
        named_counts = blank_counts()
        for topo in C.TOPOS_N7:
            for ic in ("all0", "all1"):
                inc_counts(named_counts, named_truth[topo][ic][rule]["truth"])
        profile_ranks = {}
        for tt in C.TARGET_NAMES:
            obs = named_counts[tt]
            ge = sum(1 for kc in kernel_target_counts if kc[tt] >= obs)
            profile_ranks[tt] = {
                "named_count_over_16": int(obs),
                "profile_ge_count": int(ge),
                "profile_of": len(pc),
            }
        profile_null[rule] = {
            "profile_class_size": len(pc),
            "pooled_counts": counts_tuple(pooled),
            "pooled_of": len(pc) * 16,
            "per_condition_primary_counts": {
                topo: {ic: [per_cond[topo][ic][tt] for tt in PROFILE_COND_TARGETS] for ic in ("all0", "all1")}
                for topo in C.TOPOS_N7
            },
            "per_condition_of": len(pc),
            "target_rank_within_profile_class": profile_ranks,
        }
    print(f"[c6] PROFILE nulls done: {time.time()-t_start:.1f}s", flush=True)

    # ------------------------------------------------------------------
    # Negative control random_reset (identity = named 'stay')
    # ------------------------------------------------------------------
    control_random_reset = {}
    K_reset = C.make_random_reset_kernel()
    pooled_reset = blank_counts()
    per_cond_reset = {t: {ic: blank_counts() for ic in ("all0", "all1")} for t in C.TOPOS_N7}
    for topo in C.TOPOS_N7:
        edges = topo_edges_n7[topo]
        trans = C.build_transitions(N7, edges, K_reset)
        adj = C.support_adjacency(N7, trans)
        for ic, x0 in (("all0", 0), ("all1", (1 << N7) - 1)):
            tv = C.evaluate_state(N7, adj, x0)["targets"]
            inc_counts(pooled_reset, tv)
            inc_counts(per_cond_reset[topo][ic], tv)
    control_random_reset = {
        "pooled_counts": counts_tuple(pooled_reset),
        "pooled_of": 16,
        "per_condition_counts": {
            topo: {ic: counts_tuple(per_cond_reset[topo][ic]) for ic in ("all0", "all1")}
            for topo in C.TOPOS_N7
        },
    }

    # ------------------------------------------------------------------
    # Ambiguity: feature groups and canonical unlabeled observation groups
    # ------------------------------------------------------------------
    print("[c6] ambiguity analysis ...", flush=True)
    named_ids = []
    named_tvs = []
    for topo in C.TOPOS_N7:
        for ic in ("all0", "all1"):
            for rule in sorted(named):
                wid = f"{topo}|{ic}|{rule}"
                named_ids.append(wid)
                named_tvs.append(tuple(named_truth[topo][ic][rule]["truth"]))
    feature_ambiguity = {}
    for L in (1, 2, 3):
        keys = [tuple(features[L][wid]) for wid in named_ids]
        feature_ambiguity[str(L)] = ambiguity_groups(keys, named_ids, named_tvs, C.TARGET_NAMES)
        # also base rate and lookup summary already included
    canonical_ambiguity = {}
    canon_stats = {}
    for L in (1, 2):
        obs_map = canon_obs[L]
        wids = sorted(obs_map)
        # group by necessary coarse invariant; singleton buckets need no canonicalization
        buckets = defaultdict(list)
        coarse = {}
        for wid in wids:
            ci = C.coarse_observation_invariant(obs_map[wid])
            coarse[wid] = ci
            buckets[ci].append(wid)
        keys = {}
        n_canon = 0
        for ci, members in buckets.items():
            if len(members) == 1:
                keys[members[0]] = ("singleton", ci)
            else:
                for wid in members:
                    keys[wid] = C.canonical_observation_key(obs_map[wid])
                    n_canon += 1
        tvs = [tuple(named_truth[wid.split("|")[0]][wid.split("|")[1]][wid.split("|")[2]]["truth"]) for wid in wids]
        canonical_ambiguity[str(L)] = ambiguity_groups([keys[w] for w in wids], wids, tvs, C.TARGET_NAMES)
        canon_stats[str(L)] = {
            "n_worlds": len(wids),
            "n_coarse_buckets": len(buckets),
            "n_canonicalized": n_canon,
            "n_singleton_buckets_skipped": sum(1 for m in buckets.values() if len(m) == 1),
        }
    # L=3 frozen 18-world subset
    obs_map = canon_obs[3]
    wids = sorted(obs_map)
    buckets = defaultdict(list)
    coarse = {}
    for wid in wids:
        ci = C.coarse_observation_invariant(obs_map[wid])
        coarse[wid] = ci
        buckets[ci].append(wid)
    keys = {}
    n_canon = 0
    for ci, members in buckets.items():
        if len(members) == 1:
            keys[members[0]] = ("singleton", ci)
        else:
            for wid in members:
                keys[wid] = C.canonical_observation_key(obs_map[wid])
                n_canon += 1
    tvs = [tuple(named_truth[wid.split("|")[0]][wid.split("|")[1]][wid.split("|")[2]]["truth"]) for wid in wids]
    canonical_ambiguity["3_subset"] = ambiguity_groups([keys[w] for w in wids], wids, tvs, C.TARGET_NAMES)
    canon_stats["3_subset"] = {
        "n_worlds": len(wids),
        "n_coarse_buckets": len(buckets),
        "n_canonicalized": n_canon,
        "n_singleton_buckets_skipped": sum(1 for m in buckets.values() if len(m) == 1),
    }

    # ------------------------------------------------------------------
    # n=8 scale check
    # ------------------------------------------------------------------
    print("[c6] n=8 scale check ...", flush=True)
    h360_cond_n8 = {t: {ic: blank_counts() for ic in ("all0", "all1")} for t in C.TOPOS_N8}
    g36_cond_n8 = {t: {ic: blank_counts() for ic in ("all0", "all1")} for t in C.TOPOS_N8}
    for topo in C.TOPOS_N8:
        edges = topo_edges_n8[topo]
        for name, K, params in h360:
            trans = C.build_transitions(N8, edges, K)
            adj = C.support_adjacency(N8, trans)
            for ic, x0 in (("all0", 0), ("all1", (1 << N8) - 1)):
                tv = C.evaluate_state(N8, adj, x0)["targets"]
                inc_counts(h360_cond_n8[topo][ic], tv)
                if C.is_g36_params(*params):
                    inc_counts(g36_cond_n8[topo][ic], tv)
    named_truth_n8 = {t: {ic: {} for ic in ("all0", "all1")} for t in C.TOPOS_N8}
    for topo in C.TOPOS_N8:
        edges = topo_edges_n8[topo]
        for rule in sorted(named):
            K = named[rule]
            trans = C.build_transitions(N8, edges, K)
            adj = C.support_adjacency(N8, trans)
            for ic, x0 in (("all0", 0), ("all1", (1 << N8) - 1)):
                prof = C.evaluate_state(N8, adj, x0)
                named_truth_n8[topo][ic][rule] = {
                    "truth": [bool(x) for x in prof["targets"]],
                    "c2_class": prof["c2_class"],
                    "stats": prof["stats"],
                }
    print(f"[c6] n=8 done: {time.time()-t_start:.1f}s", flush=True)

    # ------------------------------------------------------------------
    # Build compact summaries
    # ------------------------------------------------------------------
    def counts_list_to_dict(vals):
        return {t: int(v) for t, v in zip(C.TARGET_NAMES, vals)}

    # per topology n7 H360/G36 pooled and per condition
    n7_h360_summary = {}
    n7_g36_summary = {}
    for topo in C.TOPOS_N7:
        n7_h360_summary[topo] = {
            ic: counts_list_to_dict(counts_tuple(h360_cond[topo][ic])) for ic in ("all0", "all1")
        }
        n7_g36_summary[topo] = {
            ic: counts_list_to_dict(counts_tuple(g36_cond[topo][ic])) for ic in ("all0", "all1")
        }
    h360_pooled = blank_counts()
    g36_pooled = blank_counts()
    for topo in C.TOPOS_N7:
        for ic in ("all0", "all1"):
            for t in C.TARGET_NAMES:
                h360_pooled[t] += h360_cond[topo][ic][t]
                g36_pooled[t] += g36_cond[topo][ic][t]

    # named summaries
    named_records_compact = {}
    named_target_pooled = {r: blank_counts() for r in named}
    named_c2_class_pooled = {r: Counter() for r in named}
    for topo in C.TOPOS_N7:
        named_records_compact[topo] = {}
        for ic in ("all0", "all1"):
            named_records_compact[topo][ic] = {}
            for rule in sorted(named):
                rec = named_truth[topo][ic][rule]
                named_records_compact[topo][ic][rule] = {
                    "truth": rec["truth"],
                    "c2_class": rec["c2_class"],
                    "stats": rec["stats"],
                }
                inc_counts(named_target_pooled[rule], rec["truth"])
                named_c2_class_pooled[rule][rec["c2_class"]] += 1

    # Null comparison per named rule: rates and upper-tail ranks
    h360_sums_by_stat = {
        s: [h360_kernel_stat_sums[name][s] for name, _, _ in h360] for s in STAT_NAMES
    }
    named_stat_sums = {
        r: {s: 0 for s in STAT_NAMES} for r in named
    }
    for topo in C.TOPOS_N7:
        for ic in ("all0", "all1"):
            for rule in named:
                st = named_truth[topo][ic][rule]["stats"]
                for s in STAT_NAMES:
                    named_stat_sums[rule][s] += st[s]
    null_comparison = {}
    named_skel_to_h360 = {}
    for rule in sorted(named):
        K = named[rule]
        skel = C.support_skeleton(K)
        skel_key = list(skel)
        # pooled support-stratum rates
        h360_stratum = None
        g36_stratum = None
        if skel in h360_skel_sizes:
            n_h = h360_skel_sizes[skel]
            h360_stratum = {
                "class_size": int(n_h),
                "pooled_counts": counts_tuple(h360_skel_pooled[skel]),
                "pooled_of": int(n_h * 16),
            }
        if skel in g36_skel_sizes:
            n_g = g36_skel_sizes[skel]
            g36_stratum = {
                "class_size": int(n_g),
                "pooled_counts": counts_tuple(g36_skel_pooled[skel]),
                "pooled_of": int(n_g * 16),
            }
        ranks = {}
        for s in STAT_NAMES:
            obs = named_stat_sums[rule][s]
            vals = h360_sums_by_stat[s]
            ranks[s] = {
                "named_sum_over_16_conditions": int(obs),
                "h360_ge_count": int(sum(1 for v in vals if v >= obs)),
                "h360_of": 360,
                "h360_max": int(max(vals)),
                "h360_mean_float": float(sum(vals) / len(vals)),
            }
        null_comparison[rule] = {
            "support_skeleton": skel_key,
            "resource_vector": resource_vectors[rule],
            "exact_weight_profile_class_size": len(C.weight_profile_class(K)),
            "h360_support_stratum": h360_stratum,
            "g36_support_stratum": g36_stratum,
            "h360_full_class_pooled_of": 360 * 16,
            "g36_full_class_pooled_of": 36 * 16,
            "target_rank_vs_h360": {
                tt: {
                    "named_count_over_16": int(named_target_pooled[rule][tt]),
                    "h360_ge_count": int(
                        sum(1 for nm, _, _ in h360 if h360_kernel_target_sums[nm][tt] >= named_target_pooled[rule][tt])
                    ),
                    "h360_of": 360,
                }
                for tt in C.TARGET_NAMES
            },
            "stat_rank_vs_h360": ranks,
        }
        named_skel_to_h360[rule] = {
            "h360_stratum_size": h360_skel_sizes.get(skel, 0),
            "g36_stratum_size": g36_skel_sizes.get(skel, 0),
        }

    # definition disagreement matrix
    disagreement_summary = {
        "worlds": primary_total,
        "target_names": list(C.TARGET_NAMES),
        "counts": {
            C.TARGET_NAMES[i]: {C.TARGET_NAMES[j]: int(disagree[i][j]) for j in range(len(C.TARGET_NAMES))}
            for i in range(len(C.TARGET_NAMES))
        },
    }

    # threshold sweeps from primary stats hist
    threshold_sweeps = {}
    for s in STAT_NAMES:
        hist = primary_stats_hist[s]
        keys_sorted = sorted(hist)
        threshold_sweeps[s] = {
            "histogram": {str(k): int(hist[k]) for k in keys_sorted},
            "of": primary_total,
        }
    # cumulative core thresholds 1..7, union support thresholds 1..7, active thresholds etc.
    core_hist = primary_stats_hist["max_core_size"]
    threshold_sweeps["core_ge_t"] = {
        str(t): int(sum(v for k, v in core_hist.items() if k >= t)) for t in range(1, 8)
    }
    union_hist = primary_stats_hist["max_union_size"]
    threshold_sweeps["union_ge_t"] = {
        str(t): int(sum(v for k, v in union_hist.items() if k >= t)) for t in range(1, 8)
    }
    act_hist = primary_stats_hist["max_terminal_active"]
    threshold_sweeps["active_ge_t"] = {
        str(t): int(sum(v for k, v in act_hist.items() if k >= t)) for t in range(1, 8)
    }
    ext_hist = primary_stats_hist["max_extension"]
    threshold_sweeps["extension_ge_t"] = {
        str(t): int(sum(v for k, v in ext_hist.items() if k >= t)) for t in range(1, 8)
    }

    # initial condition summaries
    initial_condition_summary = {
        "all0_vs_all1_primary_pairs": {
            "pairs": ic_pair_total + len(outside_names) * 8,
            "flip_counts": {t: int(ic_flip_counts[t]) for t in C.TARGET_NAMES},
            "note": "H360 pairs + outside named pairs; each pair differs only in initial condition all0/all1",
        },
        "all0_vs_all1_named_pairs": {
            "pairs": named_ic_pairs,
            "flip_counts": {t: int(named_ic_flips[t]) for t in C.TARGET_NAMES},
        },
        "one_active_named": {
            "placements_total": 23 * 8 * 7,
            "positive_counts": {t: int(one_active_pooled[t]) for t in C.TARGET_NAMES},
            "histogram_of_positive_placements_per_rule_topo": {
                t: {str(k): int(one_active_hist[t][k]) for k in sorted(one_active_hist[t])}
                for t in C.TARGET_NAMES
            },
            "of_rule_topo_pairs": 23 * 8,
        },
    }
    # outside named contribution to primary IC flip counts was already in named loop only
    for topo in C.TOPOS_N7:
        for rule in outside_names:
            for i, t in enumerate(C.TARGET_NAMES):
                if named_truth[topo]["all0"][rule]["truth"][i] != named_truth[topo]["all1"][rule]["truth"][i]:
                    initial_condition_summary["all0_vs_all1_primary_pairs"]["flip_counts"][t] += 1
    # fix pairs: H360 pairs = 360*8; outside pairs = 11*8
    initial_condition_summary["all0_vs_all1_primary_pairs"]["pairs"] = (360 + len(outside_names)) * 8

    # horizon truncation summary
    horizon_sensitivity = {
        str(L): {
            "corpus": "14 heldout/new rules x 6 topologies x 2 initials = 168 worlds",
            "worlds_of": trunc_flips[L]["of"],
            "worlds_with_any_flip": trunc_flips[L]["worlds_any"],
            "flip_counts": {t: int(trunc_flips[L]["per_target"][t]) for t in C.TARGET_NAMES},
        }
        for L in (1, 2, 3)
    }

    # C2 class distributions
    c2_class_summary = {
        "primary_all_worlds": {c: int(primary_c2_class[c]) for c in C2_CLASSES},
        "primary_all_of": primary_total,
        "named_pooled_by_rule": {
            r: {c: int(named_c2_class_pooled[r][c]) for c in C2_CLASSES} for r in sorted(named)
        },
        "named_pooled_of": 16,
    }

    # n8 summary
    n8_h360 = {}
    for topo in C.TOPOS_N8:
        n8_h360[topo] = {
            ic: counts_list_to_dict(counts_tuple(h360_cond_n8[topo][ic])) for ic in ("all0", "all1")
        }
    n8_named_pooled = {r: blank_counts() for r in named}
    n8_named_records = {t: {ic: {} for ic in ("all0", "all1")} for t in C.TOPOS_N8}
    n8_named_c2 = {r: Counter() for r in named}
    for topo in C.TOPOS_N8:
        for ic in ("all0", "all1"):
            for rule in sorted(named):
                rec = named_truth_n8[topo][ic][rule]
                n8_named_records[topo][ic][rule] = {
                    "truth": rec["truth"],
                    "c2_class": rec["c2_class"],
                    "stats": rec["stats"],
                }
                inc_counts(n8_named_pooled[rule], rec["truth"])
                n8_named_c2[rule][rec["c2_class"]] += 1
    n8_summary = {
        "topologies": C.TOPOS_N8,
        "h360_per_condition_counts": n8_h360,
        "h360_per_condition_of": 360,
        "named_pooled_counts": {r: counts_tuple(n8_named_pooled[r]) for r in sorted(named)},
        "named_pooled_of": 10,
        "named_c2_class_pooled": {r: {c: int(n8_named_c2[r][c]) for c in C2_CLASSES} for r in sorted(named)},
        "named_truth": n8_named_records,
    }

    # Null pooled summaries
    def pooled_rates_of(counts, denom):
        return {t: {"count": int(counts[t]), "of": denom, "rate": int(counts[t]) / denom} for t in C.TARGET_NAMES}

    null_summary = {
        "H360": {
            "class_size": 360,
            "support_skeleton_sizes": {str(list(k)): int(v) for k, v in sorted(h360_skel_sizes.items())},
            "per_condition_counts": n7_h360_summary,
            "per_condition_of": 360,
            "pooled": pooled_rates_of(h360_pooled, 360 * 16),
            "support_stratum_pooled": {
                str(list(k)): {
                    "class_size": int(h360_skel_sizes[k]),
                    "counts": counts_tuple(h360_skel_pooled[k]),
                    "of": int(h360_skel_sizes[k] * 16),
                }
                for k in sorted(h360_skel_sizes)
            },
        },
        "G36": {
            "class_size": 36,
            "support_skeleton_sizes": {str(list(k)): int(v) for k, v in sorted(g36_skel_sizes.items())},
            "per_condition_counts": n7_g36_summary,
            "per_condition_of": 36,
            "pooled": pooled_rates_of(g36_pooled, 36 * 16),
            "support_stratum_pooled": {
                str(list(k)): {
                    "class_size": int(g36_skel_sizes[k]),
                    "counts": counts_tuple(g36_skel_pooled[k]),
                    "of": int(g36_skel_sizes[k] * 16),
                }
                for k in sorted(g36_skel_sizes)
            },
        },
        "named_per_rule": null_comparison,
        "profile_class_null": profile_null,
        "controls": {
            "random_reset": control_random_reset,
            "identity_stay": {
                "per_condition_counts": {
                    topo: {
                        ic: {
                            t: int(named_truth[topo][ic]["stay"]["truth"][C.TARGET_INDEX[t]])
                            for t in C.TARGET_NAMES
                        }
                        for ic in ("all0", "all1")
                    }
                    for topo in C.TOPOS_N7
                },
                "per_condition_of": 1,
            },
        },
    }

    # ------------------------------------------------------------------
    # Hypothesis evaluation summary (descriptive, exact counts)
    # ------------------------------------------------------------------
    # E1 scale: compare DYN/ACTIVE/GEN_INC etc. on n=7 named heldout and H360 pooled
    target_idx = C.TARGET_INDEX
    heldout_pooled = blank_counts()
    heldout_denom = 0
    for topo in C.TOPOS_N7:
        for ic in ("all0", "all1"):
            for rule in HELDOUT_NAMES:
                inc_counts(heldout_pooled, named_truth[topo][ic][rule]["truth"])
                heldout_denom += 1
    # E5 ambiguity check: opposite DYN groups at canonical L2/L1 and feature L2
    can_l1 = canonical_ambiguity["1"]["per_target"]
    can_l2 = canonical_ambiguity["2"]["per_target"]
    feat_l1 = feature_ambiguity["1"]["per_target"]
    feat_l2 = feature_ambiguity["2"]["per_target"]
    hypotheses = {
        "E1_scale_extrapolation": {
            "status": "descriptive-out-of-sample",
            "n7_named_heldout_positives": {t: int(heldout_pooled[t]) for t in C.TARGET_NAMES},
            "n7_named_heldout_of": heldout_denom,
            "n7_h360_pooled_positives": {t: int(h360_pooled[t]) for t in C.TARGET_NAMES},
            "n7_h360_pooled_of": 360 * 16,
            "n7_g36_pooled_positives": {t: int(g36_pooled[t]) for t in C.TARGET_NAMES},
            "n7_g36_pooled_of": 36 * 16,
        },
        "E2_new_heldout_rules": {
            "status": "descriptive-out-of-sample",
            "n7_new_rules_positives": {
                r: {t: int(named_target_pooled[r][t]) for t in C.TARGET_NAMES}
                for r in NEW_NAMES
            },
            "n7_new_rules_of": 16,
        },
        "E3_new_topologies": {
            "status": "descriptive-out-of-sample",
            "n7_H360_DYN_by_topology_pooled": {
                topo: int(h360_cond[topo]["all0"]["DYN"] + h360_cond[topo]["all1"]["DYN"])
                for topo in C.TOPOS_N7
            },
            "n7_H360_ACTIVE_by_topology_pooled": {
                topo: int(h360_cond[topo]["all0"]["ACTIVE"] + h360_cond[topo]["all1"]["ACTIVE"])
                for topo in C.TOPOS_N7
            },
            "n7_H360_GEN_INC_by_topology_pooled": {
                topo: int(h360_cond[topo]["all0"]["GEN_INC"] + h360_cond[topo]["all1"]["GEN_INC"])
                for topo in C.TOPOS_N7
            },
            "n7_H360_of_per_topology": 720,
        },
        "E4_measurement_sensitivity": {
            "status": "descriptive-out-of-sample",
            "primary_worlds": primary_total,
            "pairwise_disagreement_totals": {
                t: int(sum(disagree[target_idx[t]][j] for j in range(len(C.TARGET_NAMES)) if j != target_idx[t]))
                for t in C.TARGET_NAMES
            },
            "threshold_core_ge_1_vs_ge_2": {
                "ge1": threshold_sweeps["core_ge_t"]["1"],
                "ge2": threshold_sweeps["core_ge_t"]["2"],
                "of": primary_total,
            },
            "horizon_flips_L2": horizon_sensitivity["2"]["flip_counts"],
            "all0_all1_flips_primary": initial_condition_summary["all0_vs_all1_primary_pairs"]["flip_counts"],
        },
        "E5_ambiguity_and_determinacy": {
            "status": "descriptive-out-of-sample",
            "canonical_L1_opposite_groups_DYN": can_l1["DYN"]["conflict_groups"],
            "canonical_L2_opposite_groups_DYN": can_l2["DYN"]["conflict_groups"],
            "canonical_L1_worlds_in_conflict_DYN": can_l1["DYN"]["worlds_in_conflict"],
            "canonical_L2_worlds_in_conflict_DYN": can_l2["DYN"]["worlds_in_conflict"],
            "canonical_L1_lookup_balanced_DYN": can_l1["DYN"]["lookup_balanced_accuracy"],
            "canonical_L2_lookup_balanced_DYN": can_l2["DYN"]["lookup_balanced_accuracy"],
            "feature_L1_opposite_groups_DYN": feat_l1["DYN"]["conflict_groups"],
            "feature_L2_opposite_groups_DYN": feat_l2["DYN"]["conflict_groups"],
            "feature_L2_lookup_balanced_DYN": feat_l2["DYN"]["lookup_balanced_accuracy"],
            "canonical_L2_opposite_groups_all": {t: can_l2[t]["conflict_groups"] for t in C.TARGET_NAMES},
            "feature_L2_opposite_groups_all": {t: feat_l2[t]["conflict_groups"] for t in C.TARGET_NAMES},
        },
        "E6_null_comparison": {
            "status": "descriptive-out-of-sample",
            "random_reset_pooled": counts_list_to_dict(counts_tuple(pooled_reset)),
            "random_reset_of": 16,
            "identity_stay_pooled_counts": {
                t: int(sum(1 for topo in C.TOPOS_N7 for ic in ("all0", "all1") if named_truth[topo][ic]["stay"]["truth"][target_idx[t]]))
                for t in C.TARGET_NAMES
            },
            "identity_stay_of": 16,
            "profile_class_sizes": {r: len(C.weight_profile_class(named[r])) for r in sorted(named)},
        },
        "E7_initial_condition": {
            "status": "descriptive-out-of-sample",
            "all0_all1_primary_flips": initial_condition_summary["all0_vs_all1_primary_pairs"]["flip_counts"],
            "one_active_positive_counts": initial_condition_summary["one_active_named"]["positive_counts"],
            "one_active_placements_total": initial_condition_summary["one_active_named"]["placements_total"],
        },
    }

    results = {
        "meta": {
            "study": "Round 3 C6 — out-of-sample evaluation of Round 2 discovery hypotheses",
            "preregistration": "PREREGISTRATION.md (design fixed before computation)",
            "cloud": "no network; local exact computation",
            "counting": "exact finite counts and rational/Fraction arithmetic; floats explicitly labelled diagnostic",
            "source_hashes": {
                "c6_core.py": sha256_file(ROOT / "c6_core.py"),
                "run_c6.py": sha256_file(ROOT / "run_c6.py"),
                "PREREGISTRATION.md": sha256_file(ROOT / "PREREGISTRATION.md"),
            },
            "round2_reference": {
                "source": "notes/spontaneous_organization/round2/C4_blinded_discovery_report.md and c4 results.json (committed)",
                "C4_query_DYN_positive": "23/216",
                "C4_query_ACTIVE_positive": "148/216",
                "C4_query_GEN_INC_positive": "130/216",
                "C4_query_FROZEN_positive": "29/216",
                "C4_query_PN_positive": "52/216",
                "C4_query_CORE_positive": "29/216",
                "C4_query_GEN_UNIFORM_positive": "14/216",
                "C4_H1_L2_tree_accuracy": "193/216 = majority 0.8935185185; balanced 0.500; TP=0 FN=23",
                "C4_H4_L1_opposite_DYN_groups": 4,
                "C4_H4_L2_opposite_DYN_groups": 0,
                "C2_class_distribution_132_queries": {
                    "extinct": 55,
                    "active_noncore": 12,
                    "persistent_static": 43,
                    "persistent_generative": 22,
                },
            },
        },
        "design": {
            "n_primary": N7,
            "n_scale": N8,
            "topologies_n7": {t: topo_metrics_n7[t] for t in C.TOPOS_N7},
            "topologies_n8": {t: topo_metrics_n8[t] for t in C.TOPOS_N8},
            "topology_class": C.TOPOLOGY_CLASS,
            "target_names": list(C.TARGET_NAMES),
            "c4_targets": list(C.C4_TARGETS),
            "c2_targets": list(C.C2_TARGETS),
            "named_rule_names": sorted(named),
            "named_rule_sources": r2_source,
            "new_rule_names": NEW_NAMES,
            "heldout_rule_names": HELDOUT_NAMES,
            "outside_h360_named_rules": outside_names,
            "resource_vectors": resource_vectors,
            "kernel_counts": {
                "H360": 360,
                "G36": 36,
                "G36_support_skeletons": {str(list(k)): int(v) for k, v in sorted(g36_skel_sizes.items())},
                "H360_support_skeletons": {str(list(k)): int(v) for k, v in sorted(h360_skel_sizes.items())},
                "named": len(named),
                "distinct_named_signatures": len({C.kernel_signature(K) for K in named.values()}),
                "primary_distinct_kernels": 360 + len(outside_names),
            },
            "topology_definitions": {
                t: topo_edges_n7[t] for t in C.TOPOS_N7
            },
            "ambiguity_corpus": {
                "L1_L2": "14 heldout/new rules x 6 topologies x 2 initials = 168 worlds",
                "L3_subset": "3 rules x 6 topologies x all0 = 18 worlds",
                "feature_corpus": "23 named rules x 8 topologies x 2 initials = 368 worlds",
            },
        },
        "target_counts_n7": {
            "primary_all_worlds": {
                "counts": counts_tuple(primary_counts),
                "of": primary_total,
                "world_basis": "371 distinct kernels (H360 360 + 11 outside named) x 8 topologies x 2 initials",
            },
            "h360_pooled": {"counts": counts_tuple(h360_pooled), "of": 360 * 16},
            "g36_pooled": {"counts": counts_tuple(g36_pooled), "of": 36 * 16},
            "heldout_named_pooled": {"counts": counts_tuple(heldout_pooled), "of": heldout_denom},
            "named_per_rule_pooled": {
                r: {"counts": counts_tuple(named_target_pooled[r]), "of": 16} for r in sorted(named)
            },
            "named_per_condition_truth": named_records_compact,
        },
        "null_comparison": null_summary,
        "measurement_sensitivity": {
            "pairwise_disagreement": disagreement_summary,
            "threshold_sweeps": threshold_sweeps,
            "primary_stats_histograms": {
                s: {str(k): int(v) for k, v in sorted(primary_stats_hist[s].items())} for s in STAT_NAMES
            },
            "horizon_truncation": horizon_sensitivity,
            "initial_condition": initial_condition_summary,
            "c2_class": c2_class_summary,
        },
        "ambiguity": {
            "canonical_unlabeled_observation": canonical_ambiguity,
            "canonical_stats": canon_stats,
            "feature_descriptors": feature_ambiguity,
        },
        "n8_scale_check": n8_summary,
        "hypotheses": hypotheses,
        "timing_seconds": None,
    }

    # concise summary print
    results["meta"]["timing_seconds"] = None
    duration = time.time() - t_start
    results["meta"]["timing_seconds"] = round(duration, 3)
    out_path = DATA / "c6_results.json"
    dump(results, out_path)
    print(f"[c6] wrote {out_path} ({out_path.stat().st_size} bytes) in {duration:.1f}s", flush=True)
    print("[c6] KEY:", json.dumps({
        "H360_pooled_DYN": h360_pooled["DYN"],
        "H360_pooled_ACTIVE": h360_pooled["ACTIVE"],
        "H360_pooled_GEN_INC": h360_pooled["GEN_INC"],
        "H360_pooled_GEN_UNIFORM": h360_pooled["GEN_UNIFORM"],
        "H360_of": 360 * 16,
        "G36_pooled_DYN": g36_pooled["DYN"],
        "G36_pooled_of": 36 * 16,
        "primary_DYN": primary_counts["DYN"],
        "primary_of": primary_total,
        "canonical_L2_DYN_opposite_groups": can_l2["DYN"]["conflict_groups"],
        "canonical_L1_DYN_opposite_groups": can_l1["DYN"]["conflict_groups"],
        "feature_L2_DYN_opposite_groups": feat_l2["DYN"]["conflict_groups"],
    }, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
