"""Independent h>=2 response-equality and horizon-separation scan (Round 4)."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import product
from typing import Any, Dict, List, Tuple

from .core import block_step, ceil_log2, final_label, ring_step, trace_label


def open_trajectories(rule, w, h, inits, alphas, trace_modes, final_mode):
    rows = []
    for x0 in inits:
        for stream in product(*alphas):
            x = x0
            states = [x]
            resp = []
            for t in range(h):
                resp.append(trace_label(x, w, trace_modes[t]))
                x = block_step(rule, w, x, stream[t])
                states.append(x)
            resp.append(final_label(x, w, final_mode))
            rows.append((x0, tuple(stream), tuple(resp), tuple(states)))
    return rows


def open_quotient_profile(rule, w, h, inits, alphas, trace_modes, final_mode):
    """Exact layer class counts for a total-input open context."""
    S = [set() for _ in range(h + 1)]
    trans = [dict() for _ in range(h)]
    for x0, stream, resp, states in open_trajectories(
        rule, w, h, inits, alphas, trace_modes, final_mode
    ):
        for t in range(h + 1):
            S[t].add(states[t])
        for t in range(h):
            trans[t][(states[t], stream[t])] = states[t + 1]
    S = [sorted(s) for s in S]
    labels = [
        {x: trace_label(x, w, trace_modes[t]) for x in S[t]} for t in range(h)
    ]
    final = {x: final_label(x, w, final_mode) for x in S[h]}
    cls = [None] * (h + 1)
    sig = {x: final[x] for x in S[h]}
    uniq = sorted(set(sig.values()), key=repr)
    cls[h] = {x: uniq.index(sig[x]) for x in S[h]}
    for t in range(h - 1, -1, -1):
        alpha = sorted(set(alphas[t]))
        sig_t = {}
        for x in S[t]:
            sig_t[x] = (
                labels[t][x],
                tuple(cls[t + 1][trans[t][(x, b)]] for b in alpha),
            )
        uniq = sorted(set(sig_t.values()), key=repr)
        cls[t] = {x: uniq.index(sig_t[x]) for x in S[t]}
    counts = [len(set(cls[t].values())) for t in range(h + 1)]
    return {
        "layer_states": [len(s) for s in S],
        "class_counts": counts,
        "persistent_bits": ceil_log2(max(counts)) if max(counts) > 1 else 0,
    }


def response_signatures(rows, h):
    """Four signature strengths for a list of (x0, stream, resp, states)."""
    byx = defaultdict(dict)
    for x0, stream, resp, _ in rows:
        byx[x0][stream] = resp
    full_indexed = tuple(
        (x0, tuple(sorted(tree.items()))) for x0, tree in sorted(byx.items())
    )
    tree_multiset = tuple(sorted(tuple(sorted(tree.items())) for tree in byx.values()))
    joint_hist = tuple(
        sorted(Counter((stream, resp) for _, stream, resp, _ in rows).items())
    )
    flat_hist = tuple(sorted(Counter(resp for _, _, resp, _ in rows).items()))
    return {
        "full_indexed": full_indexed,
        "tree_multiset": tree_multiset,
        "joint_stream_response_hist": joint_hist,
        "flat_response_hist": flat_hist,
    }


def open_scan(h: int = 2) -> Dict[str, Any]:
    w = 2
    inits = list(range(1 << w))
    alphabet_options = [(0, 1, 2, 3), (0,), (0, 3), (0, 1)]
    trace_modes = ["pair", "left", "right", "parity", "none"]
    final_modes = ["full", "parity", "site0", "siteR", "none"]
    contexts = []
    for alpha in alphabet_options:
        for tmode in trace_modes:
            for fmode in final_modes:
                contexts.append((alpha, (tmode,) * h, fmode))
    # cache per rule/context
    table = {}
    for rule in range(256):
        table[rule] = []
        for ci, (alpha, tmodes, fmode) in enumerate(contexts):
            alphas = (alpha,) * h
            rows = open_trajectories(rule, w, h, inits, alphas, tmodes, fmode)
            prof = open_quotient_profile(rule, w, h, inits, alphas, tmodes, fmode)
            sigs = response_signatures(rows, h)
            table[rule].append((prof, sigs))
    summary = {
        "context_count": len(contexts),
        "rules": 256,
        "signature_levels": {},
    }
    for level in (
        "full_indexed",
        "tree_multiset",
        "joint_stream_response_hist",
        "flat_response_hist",
    ):
        mismatches = []
        groups_equal_seen = 0
        for ci in range(len(contexts)):
            groups = defaultdict(list)
            for rule in range(256):
                groups[table[rule][ci][1][level]].append(rule)
            for grp in groups.values():
                if len(grp) < 2:
                    continue
                groups_equal_seen += 1
                costs = {table[r][ci][0]["persistent_bits"] for r in grp}
                if len(costs) > 1:
                    # pick smallest pair with differing cost
                    for i in range(len(grp)):
                        for j in range(i + 1, len(grp)):
                            a, b = grp[i], grp[j]
                            if table[a][ci][0]["persistent_bits"] != table[b][ci][0]["persistent_bits"]:
                                mismatches.append(
                                    {
                                        "rules": [a, b],
                                        "context": {
                                            "alphabet": list(contexts[ci][0]),
                                            "trace_modes": list(contexts[ci][1]),
                                            "final_mode": contexts[ci][2],
                                        },
                                        "profiles": [table[a][ci][0], table[b][ci][0]],
                                    }
                                )
                                break
                        if mismatches and mismatches[-1]["rules"][0] in grp:
                            break
        summary["signature_levels"][level] = {
            "equal_groups": groups_equal_seen,
            "cost_mismatch_groups": len(mismatches),
            "examples": mismatches[:3],
        }
    return summary


def ring_scan(h: int = 2) -> Dict[str, Any]:
    w = 3
    N = 3
    modes = ["full", "parity", "site0", "ends", "none"]
    # observation per state: trace none at t<h? use ring endpoint trace modes at
    # t<h and final ring observation mode; autonomous dummy input.
    contexts = []
    for tmode in ("pair", "left", "right", "parity", "none"):
        for fmode in modes:
            contexts.append((tmode, fmode))
    table = {}
    for rule in range(256):
        table[rule] = []
        for tmode, fmode in contexts:
            rows = []
            for g0 in range(8):
                g = g0
                resp = []
                states = []
                for t in range(h + 1):
                    states.append(g)
                    if t < h:
                        left = (g >> 0) & 1
                        right = (g >> (N - 1)) & 1
                        if tmode == "pair":
                            lab = (left << 1) | right
                        elif tmode == "left":
                            lab = left
                        elif tmode == "right":
                            lab = right
                        elif tmode == "parity":
                            lab = left ^ right
                        else:
                            lab = 0
                        resp.append(lab)
                        g = ring_step(rule, N, g)
                    else:
                        if fmode == "full":
                            lab = g
                        elif fmode == "parity":
                            lab = g.bit_count() & 1
                        elif fmode == "site0":
                            lab = g & 1
                        elif fmode == "ends":
                            lab = (g & 1) << 1 | ((g >> (N - 1)) & 1)
                        else:
                            lab = 0
                        resp.append(lab)
                rows.append((g0, (), tuple(resp), tuple(states)))
            # quotient classes per layer: distinct residual observed sequences
            # from states reachable at layer t (all states initially, map
            # deterministic and possibly non-surjective; collect layered states)
            S = [set() for _ in range(h + 1)]
            for _, _, _, states in rows:
                for t in range(h + 1):
                    S[t].add(states[t])
            S = [sorted(s) for s in S]
            # residual sequence from state g under deterministic map
            fut = {}
            # compute observation labels from rows map state->label per layer
            lab = [{} for _ in range(h + 1)]
            for g0, _, resp, states in rows:
                for t in range(h + 1):
                    lab[t][states[t]] = resp[t]
            counts = []
            for t in range(h + 1):
                seqs = set()
                for g in S[t]:
                    seq = []
                    hh = g
                    for u in range(t, h + 1):
                        if u < h:
                            seq.append(lab[u][hh])
                            hh = ring_step(rule, N, hh)
                        else:
                            seq.append(lab[u][hh])
                    seqs.add(tuple(seq))
                counts.append(len(seqs))
            prof = {
                "class_counts": counts,
                "persistent_bits": ceil_log2(max(counts)) if max(counts) > 1 else 0,
            }
            sigs = response_signatures(rows, h)
            table[rule].append((prof, sigs))
    summary = {"context_count": len(contexts), "rules": 256, "signature_levels": {}}
    for level in (
        "full_indexed",
        "tree_multiset",
        "joint_stream_response_hist",
        "flat_response_hist",
    ):
        mismatches = []
        equal_groups = 0
        for ci in range(len(contexts)):
            groups = defaultdict(list)
            for rule in range(256):
                groups[table[rule][ci][1][level]].append(rule)
            for grp in groups.values():
                if len(grp) < 2:
                    continue
                equal_groups += 1
                if len({table[r][ci][0]["persistent_bits"] for r in grp}) > 1:
                    for i in range(len(grp)):
                        for j in range(i + 1, len(grp)):
                            a, b = grp[i], grp[j]
                            if table[a][ci][0]["persistent_bits"] != table[b][ci][0]["persistent_bits"]:
                                mismatches.append(
                                    {
                                        "rules": [a, b],
                                        "context": list(contexts[ci]),
                                        "profiles": [table[a][ci][0], table[b][ci][0]],
                                    }
                                )
                                break
                        if mismatches and mismatches[-1]["rules"][0] in grp:
                            break
        summary["signature_levels"][level] = {
            "equal_groups": equal_groups,
            "cost_mismatch_groups": len(mismatches),
            "examples": mismatches[:3],
        }
    return summary


def horizon_separation_examples() -> Dict[str, Any]:
    w = 2
    inits = list(range(4))
    alpha = (0, 1, 2, 3)
    # Find a pair equal at h=1 (full indexed response) in a default context
    # that has different quotient persistent bits at h=2 in the same observation
    # continuation.  Use trace='none', final='parity' where hidden intermediate
    # states can matter at h=2.
    tmodes2 = ("none", "none")
    fmode = "parity"
    h1_rows = {}
    h2_prof = {}
    h1_sigs = {}
    for r in range(256):
        rows1 = open_trajectories(r, w, 1, inits, (alpha,), ("none",), "parity")
        h1_sigs[r] = response_signatures(rows1, 1)["full_indexed"]
        h2_prof[r] = open_quotient_profile(r, w, 2, inits, (alpha, alpha), tmodes2, fmode)
    groups = defaultdict(list)
    for r in range(256):
        groups[h1_sigs[r]].append(r)
    h1_examples = []
    for grp in groups.values():
        if len(grp) < 2:
            continue
        for i in range(len(grp)):
            for j in range(i + 1, len(grp)):
                a, b = grp[i], grp[j]
                if h2_prof[a]["persistent_bits"] != h2_prof[b]["persistent_bits"]:
                    h1_examples.append(
                        {
                            "rules": [a, b],
                            "h1_signature_equal": True,
                            "h2_profiles": [h2_prof[a], h2_prof[b]],
                        }
                    )
                    break
            if h1_examples and h1_examples[-1]["rules"][0] in grp:
                break
        if len(h1_examples) >= 3:
            break
    # Equal full response tree at h=2 (all streams of length 2 from all
    # initial states) but divergence at h=3 under the same observation modes.
    # Use final='site0' which distinguishes the pair 7/11 at h=3.
    h2_sigs = {}
    h3_sigs = {}
    for r in range(256):
        rows2 = open_trajectories(r, w, 2, inits, (alpha, alpha), ("none", "none"), "site0")
        rows3 = open_trajectories(r, w, 3, inits, (alpha, alpha, alpha), ("none",) * 3, "site0")
        h2_sigs[r] = response_signatures(rows2, 2)["tree_multiset"]
        h3_sigs[r] = response_signatures(rows3, 3)["tree_multiset"]
    g2 = defaultdict(list)
    for r in range(256):
        g2[h2_sigs[r]].append(r)
    h2_examples = []
    for grp in g2.values():
        if len(grp) < 2:
            continue
        for i in range(len(grp)):
            for j in range(i + 1, len(grp)):
                a, b = grp[i], grp[j]
                if h3_sigs[a] != h3_sigs[b]:
                    h2_examples.append({"rules": [a, b], "h2_equal": True, "h3_equal": False})
                    break
            if h2_examples and h2_examples[-1]["rules"][0] in grp:
                break
        if len(h2_examples) >= 3:
            break
    return {
        "h1_equal_h2_cost_diff_examples": h1_examples[:3],
        "h2_equal_h3_diff_examples": h2_examples[:3],
    }


def run(quick: bool = False) -> Dict[str, Any]:
    out = {
        "open_w2_h2": open_scan(2),
        "ring_N3_h2": ring_scan(2),
        "horizon_separation": horizon_separation_examples(),
    }
    return out


if __name__ == "__main__":
    import json

    print(json.dumps(run(), indent=1, default=str))
