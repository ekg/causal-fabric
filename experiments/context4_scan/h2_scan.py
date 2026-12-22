"""Exact h>=2 open-block and ring contextual scans with response matching.

Quotient costs use the shared exact contextual quotient implementation in
``experiments.contextual_ca.core`` (unique backward refinement for total
contexts, exact partition DP for partial coupled contexts), independently
verified by full trajectory rollout for every computed entry.  Response
descriptors are implemented here from the trajectories/CA step definitions.

Structural expectation being checked
------------------------------------
For a total-input context (every reachable state at layer t exercises the
same input alphabet and transitions are total), the layer-t quotient classes
are the distinct residual behaviors from reachable states.  The support of the
initial-state-indexed full response functions determines every residual set,
so equal response histograms imply equal class-count profiles.  Partial
coupled contexts (state-dependent exercised input availability) are not
covered by that argument; they are scanned separately and any mismatch is
reported rather than assumed away.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from typing import Dict, List, Optional, Sequence, Tuple

from experiments.contextual_ca import core as ca_core
from experiments.contextual_ca import atlas as ca_atlas
from experiments.context4_scan import exact as ex

OBS_MODES = ca_atlas.OBS_MODES
RING_OBS_MODES = ca_atlas.RING_OBS_MODES


# ---------------------------------------------------------------------------
# Open-block exact quotient and responses
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def open_trajectories_cached(
    rule: int, w: int, h: int, alpha: Tuple[int, ...], initial_mode: str
) -> tuple:
    initial_states = list(range(1 << w)) if initial_mode == "all" else [0]
    return ca_core.build_open_trajectories(
        rule, w, h, initial_states, [tuple(alpha)] * h
    )


def open_cost(
    rule: int,
    w: int,
    h: int,
    alpha: Sequence[int],
    trace_mode: str = "pair",
    final_mode: str = "full",
    initial_mode: str = "all",
    *,
    verify: bool = True,
) -> dict:
    alpha_t = tuple(sorted(set(int(b) for b in alpha)))
    trajs = open_trajectories_cached(rule, w, h, alpha_t, initial_mode)
    q = ca_core.min_contextual_quotient(trajs, h, [trace_mode] * h, final_mode, w)
    if verify:
        S = q["reachable_states"]
        tl = [{x: ca_core.trace_label(x, w, trace_mode) for x in S[t]} for t in range(h)]
        fl = {x: ca_core.final_label(x, w, final_mode) for x in S[h]}
        ver = ca_core.verify_contextual_quotient(q, trajs, h, tl, fl)
        if not ver["ok"]:
            raise AssertionError(f"open quotient verification failed: {ver['errors']}")
    return {
        "pb": q["persistent_bits"],
        "mcc": q["max_class_count"],
        "cc": list(q["class_counts"]),
        "method": q["method"],
        "opt": q["optimal_sequence_count"],
        "total_transitions": q["total_transitions"],
        "verified": True,
    }


def open_response_descriptor(
    rule: int,
    w: int,
    h: int,
    alpha: Sequence[int],
    trace_mode: str = "pair",
    final_mode: str = "full",
    initial_mode: str = "all",
) -> dict:
    """Full initial-state-indexed response functions for time-homogeneous alpha.

    For each initial state x, the response function maps each allowed input
    stream b_0..b_{h-1} to the complete observed output sequence
    (trace_0(x^0),...,trace_{h-1}(x^{h-1}), final(x^h)).
    """
    A = tuple(sorted(set(int(b) for b in alpha)))
    streams = list(product(A, repeat=h))
    initial_states = list(range(1 << w)) if initial_mode == "all" else [0]
    funcs = []
    for x0 in initial_states:
        outs = []
        for stream in streams:
            x = x0
            seq = []
            for t in range(h):
                seq.append(ca_core.trace_label(x, w, trace_mode))
                x = ca_core.block_step(rule, w, x, stream[t])
            seq.append(ca_core.final_label(x, w, final_mode))
            outs.append(tuple(seq))
        funcs.append(tuple(outs))
    cnt = Counter(funcs)
    return {
        "n_initial_states": len(initial_states),
        "n_streams": len(streams),
        "support_size": len(cnt),
        "histogram_key": tuple(sorted(cnt.items())),
        "histogram_digest": ex.sha256_json(
            [(list(f), c) for f, c in sorted(cnt.items())]
        ),
        "per_state_digest": ex.sha256_json([list(f) for f in funcs]),
        "response_functions": funcs,
    }


def predict_open_class_counts_from_responses(
    response_functions: Sequence[tuple],
    alpha: Sequence[int],
    h: int,
) -> List[int]:
    """Residual-support class counts derived from full response functions."""
    A = tuple(sorted(set(int(b) for b in alpha)))
    streams = list(product(A, repeat=h))
    stream_index = {s: i for i, s in enumerate(streams)}
    counts = []
    for t in range(h + 1):
        rem = h - t
        rest_streams = list(product(A, repeat=rem)) if rem > 0 else [()]
        prefixes = list(product(A, repeat=t)) if t > 0 else [()]
        residuals = set()
        for f in response_functions:
            for p in prefixes:
                suffix_vals = []
                for r in rest_streams:
                    idx = stream_index[p + r]
                    suffix_vals.append(f[idx][t:])
                residuals.add(tuple(suffix_vals))
        counts.append(len(residuals))
    return counts


# ---------------------------------------------------------------------------
# Closed-ring and embedded-ring exact quotient and responses
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def ring_trajectories_cached(rule: int, N: int, h: int) -> tuple:
    return ca_core.build_closed_ring_trajectories(rule, N, h, "all")


def closed_ring_cost(
    rule: int, N: int, h: int, trace_mode: str, final_mode: str, *, verify: bool = True
) -> dict:
    trajs = ring_trajectories_cached(rule, N, h)
    q = ca_core.min_contextual_quotient(
        trajs,
        h,
        [trace_mode] * h,
        final_mode,
        N,
        trace_label_fn=lambda x, m: ca_core.ring_observation(x, N, m),
        final_label_fn=lambda x, m: ca_core.ring_observation(x, N, m),
    )
    if verify:
        S = q["reachable_states"]
        tl = [{x: ca_core.ring_observation(x, N, trace_mode) for x in S[t]} for t in range(h)]
        fl = {x: ca_core.ring_observation(x, N, final_mode) for x in S[h]}
        ver = ca_core.verify_contextual_quotient(q, trajs, h, tl, fl)
        if not ver["ok"]:
            raise AssertionError(f"ring quotient verification failed: {ver['errors']}")
    return {
        "pb": q["persistent_bits"],
        "mcc": q["max_class_count"],
        "cc": list(q["class_counts"]),
        "method": q["method"],
        "opt": q["optimal_sequence_count"],
        "total_transitions": q["total_transitions"],
        "verified": True,
    }


def closed_ring_response_descriptor(
    rule: int, N: int, h: int, trace_mode: str, final_mode: str
) -> dict:
    seqs = []
    for g0 in range(1 << N):
        g = g0
        seq = []
        for t in range(h):
            seq.append(ca_core.ring_observation(g, N, trace_mode))
            g = ca_core.ring_step_global(g, N, [rule] * N, set(range(N)))
        seq.append(ca_core.ring_observation(g, N, final_mode))
        seqs.append(tuple(seq))
    cnt = Counter(seqs)
    return {
        "n_initial_states": 1 << N,
        "support_size": len(cnt),
        "histogram_key": tuple(sorted(cnt.items())),
        "histogram_digest": ex.sha256_json([(list(s), c) for s, c in sorted(cnt.items())]),
        "per_state_digest": ex.sha256_json([list(s) for s in seqs]),
        "responses": seqs,
    }


def predict_closed_ring_class_counts_from_responses(
    responses: Sequence[tuple], h: int
) -> List[int]:
    counts = []
    for t in range(h + 1):
        suffixes = {seq[t:] for seq in responses}
        counts.append(len(suffixes))
    return counts


@lru_cache(maxsize=None)
def embedded_ring_trajectories_cached(
    rule: int, w: int, h: int, N: int, initial_mode: str
) -> tuple:
    env = ca_core.build_ring_env(
        rule, w, h, N, pos=0, exterior_rules=None, initial_mode=initial_mode
    )
    return env.trajectories


def embedded_ring_cost(
    rule: int,
    w: int,
    h: int,
    N: int = 3,
    trace_mode: str = "pair",
    final_mode: str = "full",
    initial_mode: str = "all",
    *,
    verify: bool = True,
) -> dict:
    trajs = embedded_ring_trajectories_cached(rule, w, h, N, initial_mode)
    q = ca_core.min_contextual_quotient(trajs, h, [trace_mode] * h, final_mode, w)
    if verify:
        S = q["reachable_states"]
        tl = [{x: ca_core.trace_label(x, w, trace_mode) for x in S[t]} for t in range(h)]
        fl = {x: ca_core.final_label(x, w, final_mode) for x in S[h]}
        ver = ca_core.verify_contextual_quotient(q, trajs, h, tl, fl)
        if not ver["ok"]:
            raise AssertionError(f"embedded ring quotient verification failed: {ver['errors']}")
    return {
        "pb": q["persistent_bits"],
        "mcc": q["max_class_count"],
        "cc": list(q["class_counts"]),
        "method": q["method"],
        "opt": q["optimal_sequence_count"],
        "total_transitions": q["total_transitions"],
        "verified": True,
    }


def embedded_ring_response_descriptor(
    rule: int,
    w: int,
    h: int,
    N: int = 3,
    trace_mode: str = "pair",
    final_mode: str = "full",
) -> dict:
    """Responses indexed by all 2^N global initial ring states.

    A response records the observed boundary input b_t together with the block
    trace label at each step t<h, then the final block label at h (the full
    block-environment interface behavior along the realized trajectory).
    """
    block_positions = list(range(w))
    block_set = set(block_positions)
    seqs = []
    for g0 in range(1 << N):
        g = g0
        seq = []
        for t in range(h):
            x = ca_core.extract_positions(g, block_positions)
            L = ca_core.bit(g, (0 - 1) % N)
            R = ca_core.bit(g, w % N)
            b = (L << 1) | R
            tr = ca_core.trace_label(x, w, trace_mode)
            seq.append((b, tr))
            g = ca_core.ring_step_global(g, N, [rule] * N, block_set)
        x = ca_core.extract_positions(g, block_positions)
        seq.append((None, ca_core.final_label(x, w, final_mode)))
        seqs.append(tuple(seq))
    cnt = Counter(seqs)
    return {
        "n_initial_states": 1 << N,
        "support_size": len(cnt),
        "histogram_key": tuple(sorted(cnt.items())),
        "histogram_digest": ex.sha256_json([(list(s), c) for s, c in sorted(cnt.items())]),
        "per_state_digest": ex.sha256_json([list(s) for s in seqs]),
        "responses": seqs,
    }


# ---------------------------------------------------------------------------
# Context catalogs
# ---------------------------------------------------------------------------

OPEN_ALPHABETS = [(0, 1, 2, 3), (0,), (0, 3), (1, 2), (0, 1)]
OBS_BASES = [("free_all", (0, 1, 2, 3)), ("zero", (0,)), ("alpha_0_3", (0, 3))]


def open_context_catalog(w: int, h: int, *, include_obs_restrictions: bool = True) -> List[dict]:
    ctx: List[dict] = []
    for alpha in OPEN_ALPHABETS:
        name = "alpha_" + "_".join(str(b) for b in alpha)
        ctx.append(
            {
                "kind": "open",
                "name": name,
                "alpha": tuple(alpha),
                "trace_mode": "pair",
                "final_mode": "full",
                "initial_mode": "all",
            }
        )
    if include_obs_restrictions:
        for base, alpha in OBS_BASES:
            for oname, (tm, fm) in OBS_MODES.items():
                ctx.append(
                    {
                        "kind": "open",
                        "name": f"obs[{base}:{oname}]",
                        "alpha": tuple(alpha),
                        "trace_mode": tm,
                        "final_mode": fm,
                        "initial_mode": "all",
                        "obs_base": base,
                        "obs_mode": oname,
                    }
                )
    ctx.append(
        {
            "kind": "embedded_ring",
            "name": "embedded_ring_N3_w2_default",
            "N": 3,
            "trace_mode": "pair",
            "final_mode": "full",
            "initial_mode": "all",
        }
    )
    return ctx


def ring_context_catalog(N: int, h: int) -> List[dict]:
    return [
        {
            "kind": "closed_ring",
            "name": f"closed_ring_N{N}:{oname}",
            "N": N,
            "obs_mode": oname,
            "trace_mode": tm,
            "final_mode": fm,
        }
        for oname, (tm, fm) in RING_OBS_MODES.items()
    ]


def cost_for_context(rule: int, w: int, h: int, ctx: dict, *, verify: bool = True) -> dict:
    if ctx["kind"] == "open":
        return open_cost(
            rule,
            w,
            h,
            ctx["alpha"],
            ctx["trace_mode"],
            ctx["final_mode"],
            ctx["initial_mode"],
            verify=verify,
        )
    if ctx["kind"] == "embedded_ring":
        return embedded_ring_cost(
            rule,
            w,
            h,
            ctx["N"],
            ctx["trace_mode"],
            ctx["final_mode"],
            ctx["initial_mode"],
            verify=verify,
        )
    if ctx["kind"] == "closed_ring":
        return closed_ring_cost(
            rule,
            ctx["N"],
            h,
            ctx["trace_mode"],
            ctx["final_mode"],
            verify=verify,
        )
    raise KeyError(ctx["kind"])


def response_for_context(rule: int, w: int, h: int, ctx: dict) -> dict:
    if ctx["kind"] == "open":
        return open_response_descriptor(
            rule,
            w,
            h,
            ctx["alpha"],
            ctx["trace_mode"],
            ctx["final_mode"],
            ctx["initial_mode"],
        )
    if ctx["kind"] == "embedded_ring":
        return embedded_ring_response_descriptor(
            rule, w, h, ctx["N"], ctx["trace_mode"], ctx["final_mode"]
        )
    if ctx["kind"] == "closed_ring":
        return closed_ring_response_descriptor(
            rule, ctx["N"], h, ctx["trace_mode"], ctx["final_mode"]
        )
    raise KeyError(ctx["kind"])


def prediction_for_context(rule: int, w: int, h: int, ctx: dict) -> Optional[List[int]]:
    if ctx["kind"] == "open":
        resp = open_response_descriptor(
            rule,
            w,
            h,
            ctx["alpha"],
            ctx["trace_mode"],
            ctx["final_mode"],
            ctx["initial_mode"],
        )
        return predict_open_class_counts_from_responses(
            resp["response_functions"], ctx["alpha"], h
        )
    if ctx["kind"] == "closed_ring":
        resp = closed_ring_response_descriptor(
            rule, ctx["N"], h, ctx["trace_mode"], ctx["final_mode"]
        )
        return predict_closed_ring_class_counts_from_responses(
            resp["responses"], h
        )
    return None


def context_cost_signature(cost_entry: dict) -> tuple:
    return (cost_entry["pb"], cost_entry["mcc"], tuple(cost_entry["cc"]))


# ---------------------------------------------------------------------------
# Collision grouping and response-matched scan
# ---------------------------------------------------------------------------

def collision_groups_from_digests(digests: Dict[int, str], rules: Sequence[int] = range(256)):
    by_sig: Dict[str, List[int]] = defaultdict(list)
    for r in rules:
        by_sig[digests[r]].append(r)
    groups = [tuple(sorted(v)) for v in by_sig.values() if len(v) > 1]
    groups.sort(key=lambda g: (len(g), g[0]))
    pairs = sum(len(g) * (len(g) - 1) // 2 for g in groups)
    return {
        "rules": sorted(rules),
        "n_rules": len(list(rules)),
        "n_distinct_signatures": len(by_sig),
        "n_collision_groups": len(groups),
        "n_collision_pairs": pairs,
        "groups": [list(g) for g in groups],
        "group_size_histogram": dict(
            sorted(Counter(len(g) for g in groups).items())
        ),
        "largest_group_size": max((len(g) for g in groups), default=0),
    }


def scan_collision_pairs_against_contexts(
    groups: List[List[int]],
    contexts: Sequence[dict],
    w: int,
    h: int,
    *,
    verify: bool = True,
) -> dict:
    """Compute costs/responses for all rules; check response-matched pairs."""
    rules = sorted({r for g in groups for r in g})
    ctx_names = [c["name"] for c in contexts]
    costs: Dict[str, Dict[int, dict]] = {}
    responses: Dict[str, Dict[int, dict]] = {}
    for ctx in contexts:
        ctab = {}
        rtab = {}
        for r in rules:
            ctab[r] = cost_for_context(r, w, h, ctx, verify=verify)
            rtab[r] = response_for_context(r, w, h, ctx)
        costs[ctx["name"]] = ctab
        responses[ctx["name"]] = rtab

    pair_stats = Counter()
    pb_pair_stats = Counter()
    response_matched_but_cost_diff = []
    response_matched_support_but_cost_diff = []
    response_matched_any_pairs = []
    pb_response_matched_but_cost_diff = []
    differing_pairs = []
    for g in groups:
        for i in range(len(g)):
            for j in range(i + 1, len(g)):
                r1, r2 = g[i], g[j]
                diffs = []
                for cname in ctx_names:
                    c1 = costs[cname][r1]
                    c2 = costs[cname][r2]
                    if context_cost_signature(c1) != context_cost_signature(c2):
                        diffs.append(
                            {
                                "context": cname,
                                "r1": context_cost_signature(c1),
                                "r2": context_cost_signature(c2),
                            }
                        )
                if diffs:
                    pair_stats["pairs_with_any_cost_diff"] += 1
                    differing_pairs.append({"rules": [r1, r2], "diffs": diffs})
                    if any(d["r1"][0] != d["r2"][0] for d in diffs):
                        pair_stats["pairs_with_persistent_bit_diff"] += 1
                for d in diffs:
                    cname = d["context"]
                    resp1 = responses[cname][r1]
                    resp2 = responses[cname][r2]
                    if resp1["histogram_key"] == resp2["histogram_key"]:
                        pair_stats["cost_diff_with_equal_response_histogram"] += 1
                        response_matched_but_cost_diff.append(
                            {
                                "rules": [r1, r2],
                                "context": cname,
                                "cost1": d["r1"],
                                "cost2": d["r2"],
                                "response_support": resp1["support_size"],
                            }
                        )
                        if d["r1"][0] != d["r2"][0]:
                            pair_stats["pb_diff_with_equal_response_histogram"] += 1
                            pb_response_matched_but_cost_diff.append(
                                {"rules": [r1, r2], "context": cname, "d": d}
                            )
                    elif resp1["support_size"] == resp2["support_size"]:
                        pair_stats["cost_diff_with_equal_response_support_size"] += 1
                        response_matched_support_but_cost_diff.append(
                            {"rules": [r1, r2], "context": cname, "d": d}
                        )
                    # Also test per-state-indexed response equality (stronger).
                    if resp1["per_state_digest"] == resp2["per_state_digest"]:
                        pair_stats["cost_diff_with_equal_per_state_response"] += 1
                        response_matched_any_pairs.append(
                            {"rules": [r1, r2], "context": cname, "d": d}
                        )
    return {
        "contexts": ctx_names,
        "rules_scanned": rules,
        "pair_stats": dict(sorted(pair_stats.items())),
        "pb_pair_stats": dict(sorted(pb_pair_stats.items())),
        "response_matched_but_cost_diff": response_matched_but_cost_diff[:50],
        "response_matched_but_cost_diff_count": pair_stats[
            "cost_diff_with_equal_response_histogram"
        ],
        "pb_response_matched_but_cost_diff": pb_response_matched_but_cost_diff[:50],
        "pb_response_matched_but_cost_diff_count": pair_stats[
            "pb_diff_with_equal_response_histogram"
        ],
        "response_support_matched_but_cost_diff": response_matched_support_but_cost_diff[:50],
        "response_support_matched_but_cost_diff_count": pair_stats[
            "cost_diff_with_equal_response_support_size"
        ],
        "per_state_response_matched_but_cost_diff": response_matched_any_pairs[:50],
        "per_state_response_matched_but_cost_diff_count": pair_stats[
            "cost_diff_with_equal_per_state_response"
        ],
        "differing_pairs_examples": differing_pairs[:20],
        "differing_pairs_count": len(differing_pairs),
        "costs": costs,
        "responses_summary": {
            cname: {
                str(r): {
                    "support_size": responses[cname][r]["support_size"],
                    "histogram_digest": responses[cname][r]["histogram_digest"],
                    "per_state_digest": responses[cname][r]["per_state_digest"],
                }
                for r in rules
            }
            for cname in ctx_names
        },
    }


def structural_response_check_all_pairs(
    contexts: Sequence[dict],
    w: int,
    h: int,
    *,
    verify: bool = True,
) -> dict:
    """For all 256 rules, group by response and test cost equality within groups."""
    costs: Dict[str, Dict[int, dict]] = {}
    per_context = []
    for ctx in contexts:
        ctab = {}
        resp_by_rule = {}
        for r in range(256):
            ctab[r] = cost_for_context(r, w, h, ctx, verify=verify)
            resp = response_for_context(r, w, h, ctx)
            resp_by_rule[r] = resp
        costs[ctx["name"]] = ctab
        # histogram groups and support groups
        hist_groups: Dict[tuple, List[int]] = defaultdict(list)
        supp_groups: Dict[tuple, List[int]] = defaultdict(list)
        pred_mismatch = []
        for r in range(256):
            hist_groups[resp_by_rule[r]["histogram_key"]].append(r)
            supp_groups[resp_by_rule[r]["support_size"]].append(r)
            pred = prediction_for_context(r, w, h, ctx)
            if pred is not None and pred != ctab[r]["cc"]:
                pred_mismatch.append(
                    {"rule": r, "predicted": pred, "actual": ctab[r]["cc"]}
                )
        hist_mismatch = []
        for grp in hist_groups.values():
            if len(grp) > 1:
                sigs = {context_cost_signature(ctab[r]) for r in grp}
                if len(sigs) > 1:
                    hist_mismatch.append(
                        {
                            "rules": grp[:12],
                            "costs": {
                                str(r): ctab[r] for r in grp[:12]
                            },
                        }
                    )
        supp_mismatch = []
        for grp in supp_groups.values():
            if len(grp) > 1:
                sigs = {context_cost_signature(ctab[r]) for r in grp}
                if len(sigs) > 1:
                    supp_mismatch.append({"rules": grp[:12]})
        per_context.append(
            {
                "context": ctx["name"],
                "kind": ctx["kind"],
                "total_transitions_flags": sorted(
                    {ctab[r]["total_transitions"] for r in range(256)}
                ),
                "n_response_histogram_classes": len(hist_groups),
                "n_response_support_classes": len(supp_groups),
                "response_histogram_equal_cost_mismatch_classes": len(hist_mismatch),
                "response_histogram_mismatch_examples": hist_mismatch[:5],
                "response_support_equal_cost_mismatch_classes": len(supp_mismatch),
                "response_support_mismatch_examples": supp_mismatch[:5],
                "predicted_class_count_mismatches": len(pred_mismatch),
                "predicted_mismatch_examples": pred_mismatch[:5],
            }
        )
    return {"w": w, "h": h, "contexts": per_context, "costs": costs}
