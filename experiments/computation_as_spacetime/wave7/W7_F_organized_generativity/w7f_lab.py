#!/usr/bin/env python3
"""W7-F deterministic stdlib lab.

Finite combinatorial/syntactic checks supporting
notes/computation_as_spacetime/wave7/W7-F_organized_generativity.md.

The lab checks ONLY finite trees, finite block-stack histories, local
repair patterns, and finite prefix encodings.  It does not compute
Kolmogorov complexity, Martin-Lof randomness, or any infinite limit.
All infinite/complexity claims are hand proofs in the note.
"""

from __future__ import annotations

import json
import os
from itertools import combinations, product

BITS = ("0", "1")
TOY_S = {"00": 1, "01": 1}  # c.e.-open exclusion stages for the toy complement tree
TOY_DEPTH = 5
REPAIR_COPIES = 3


# ---------------------------------------------------------------------------
# Basic tree helpers
# ---------------------------------------------------------------------------

def prefixes(s):
    return [s[:i] for i in range(len(s) + 1)]


def is_downward_closed(T):
    return all(p in T for s in T for p in prefixes(s))


def toy_complement_tree(S, depth):
    """Finite truncation of T = {sigma : no prefix in S_s for s >= |sigma|}.

    S maps a forbidden prefix to the stage at which it is enumerated.
    """
    T = set()
    for n in range(depth + 1):
        for bits in product(BITS, repeat=n):
            s = "".join(bits)
            if not any(p in S and S[p] <= n for p in prefixes(s)):
                T.add(s)
    return T


def children_of(T, s):
    return tuple(s + b for b in BITS if s + b in T)


def interior_dead_ends(T, depth):
    """Nodes strictly below the depth cut that have no child in T."""
    return sorted(
        [s for s in T if len(s) < depth and not children_of(T, s)],
        key=lambda x: (len(x), x),
    )


def boundary_nodes(T, depth):
    return sorted([s for s in T if len(s) == depth], key=lambda x: (len(x), x))


def leaves_of(T):
    return sorted([s for s in T if not children_of(T, s)], key=lambda x: (len(x), x))


def greedy_path(T, depth):
    """Greedy least-child path (0 before 1) from the root."""
    s = ""
    path = [s]
    while len(s) < depth:
        ch = children_of(T, s)
        if not ch:
            break
        s = ch[0]
        path.append(s)
    return path


def tree_fabric_census(T, depth):
    """Census of the finite tree fabric: events=nodes, configs=prefix chains."""
    confs = {frozenset()}
    for s in T:
        confs.add(frozenset(prefixes(s)))
    maxc = []
    confs_l = list(confs)
    for x in confs_l:
        if not any(x < y for y in confs_l):
            maxc.append(x)
    return {
        "nodes": len(T),
        "events": len(T),
        "configurations": len(confs),
        "maximal_configurations": len(maxc),
        "interior_dead_ends": interior_dead_ends(T, depth),
        "boundary_nodes": len(boundary_nodes(T, depth)),
        "greedy_path": greedy_path(T, depth)[-1],
        "greedy_reaches_depth": len(greedy_path(T, depth)[-1]) == depth,
    }


def all_trees_depth(N):
    """All downward-closed binary trees of depth <= N, deterministic order."""
    trees = {("",)}
    for d in range(N):
        nxt = set()
        for key in trees:
            T = set(key)
            leaves = sorted([s for s in T if len(s) == d], key=lambda x: (len(x), x))
            choices = [
                [frozenset(), frozenset([s + "0"]), frozenset([s + "1"]),
                 frozenset([s + "0", s + "1"])]
                for s in leaves
            ]
            for combo in product(*choices):
                U = set(T)
                for c in combo:
                    U |= c
                nxt.add(tuple(sorted(U)))
        trees = nxt
    return [set(t) for t in sorted(trees)]


def greedy_no_go_census(N=3):
    trees = all_trees_depth(N)
    no_dead = 0
    dead_seen = 0
    violations = []
    for T in trees:
        dead = interior_dead_ends(T, N)
        reaches = len(greedy_path(T, N)[-1]) == N
        if not dead:
            no_dead += 1
            if not reaches:
                violations.append(sorted(T))
        else:
            dead_seen += 1
    return {
        "depth_bound": N,
        "total_trees": len(trees),
        "trees_without_interior_dead_end": no_dead,
        "trees_with_interior_dead_end": dead_seen,
        "greedy_path_violations_when_no_dead_end": violations,
        "all_checks_pass": len(violations) == 0 and len(trees) == 676,
    }


# ---------------------------------------------------------------------------
# Finite block-hardened spectator stack (finite prefix of F_B)
# ---------------------------------------------------------------------------

def event_id(tau, j, r=0):
    return (tau, j, r)


def block_events(tau, replica=0):
    return frozenset(event_id(tau, j, replica) for j in range(REPAIR_COPIES))


def canonical_history(sigma):
    """Pristine history for prefix sigma: one canonical triple per nonempty prefix."""
    h = set()
    for k in range(1, len(sigma) + 1):
        tau = sigma[:k]
        if k == 0:
            continue
        h |= set(block_events(tau, replica=0))
    return frozenset(h)


def group_by_block(events):
    groups = {}
    for (tau, j, r) in sorted(events):
        groups.setdefault(tau, []).append((tau, j, r))
    return {tau: frozenset(v) for tau, v in groups.items()}


def local_repair_map(survivor):
    """Deterministic repair from survivor events only (public rule, no target type).

    For each block prefix tau with at least one surviving event, add fresh
    replicas (index r >= 1 not already present) until REPAIR_COPIES events
    are present.  Blocks with no surviving event are not created.
    """
    groups = group_by_block(survivor)
    out = set(survivor)
    for tau in sorted(groups):
        have = set(groups[tau])
        j_present = {j for (_, j, _) in have}
        r = 1
        while len(have) < REPAIR_COPIES:
            j = len(have) % REPAIR_COPIES
            cand = event_id(tau, j, r)
            while cand in have:
                r += 1
                cand = event_id(tau, j, r)
            have.add(cand)
            out.add(cand)
        # end while
    return frozenset(out), groups


def repair_pattern_test(block_prefixes, deletions_per_block):
    original = frozenset().union(*[block_events(t, 0) for t in block_prefixes])
    blocks = [set(block_events(t, 0)) for t in block_prefixes]
    # Enumerate independently per block a subset of size <= deletions_per_block
    per_block_subsets = []
    for B in blocks:
        opts = [frozenset()]
        for d in range(1, deletions_per_block + 1):
            opts.extend(frozenset(c) for c in combinations(sorted(B), d))
        per_block_subsets.append(opts)
    n_ok = 0
    n_total = 0
    failures = []
    for combo in product(*per_block_subsets):
        D = frozenset().union(*combo)
        survivor = original - D
        repaired, groups = local_repair_map(survivor)
        ok = (
            survivor <= repaired
            and repaired.isdisjoint(D)
            and len(repaired) == len(original)
            and {tau for (tau, _, _) in repaired} == set(block_prefixes)
            and all(sum(1 for e in repaired if e[0] == t) == REPAIR_COPIES
                    for t in block_prefixes)
        )
        n_total += 1
        if ok:
            n_ok += 1
        else:
            failures.append({"D": sorted(D)})
    return {
        "block_prefixes": list(block_prefixes),
        "deletions_per_block": deletions_per_block,
        "patterns": n_total,
        "repaired_ok": n_ok,
        "failures": failures[:3],
    }


def full_stage_deletion_ambiguity():
    """Two histories with same survivor after deleting the whole latest block."""
    h0 = canonical_history("100")
    h1 = canonical_history("101")
    last0 = block_events("100", 0)
    last1 = block_events("101", 0)
    s0 = h0 - last0
    s1 = h1 - last1
    rep0, _ = local_repair_map(s0)
    rep1, _ = local_repair_map(s1)
    return {
        "histories_differ": h0 != h1,
        "survivors_equal": s0 == s1,
        "survivor_size": len(s0),
        "history_size": len(h0),
        "local_repair_of_common_survivor_size": len(rep0),
        "repair_equals_h0": rep0 == h0,
        "repair_equals_h1": rep0 == h1,
        "repairs_stage_deleted_block": any(e[0] in ("100", "101") for e in rep0),
        "possible_target_types": ["100", "101"],
        "deterministic_map_can_restore_both": False,
    }


def block_stack_census(T, depth):
    """Census of the finite fanned block stack over T."""
    nodes = sorted(T, key=lambda x: (len(x), x))
    histories = {canonical_history(s) for s in nodes}
    events = set()
    for s in nodes:
        for k in range(1, len(s) + 1):
            events |= set(block_events(s[:k], 0))
    maxh = [h for h in histories if not any(h < h2 for h2 in histories)]
    # persistence/construction check along every tree edge
    step_ok = True
    for s in nodes:
        hs = canonical_history(s)
        for c in children_of(T, s):
            hc = canonical_history(c)
            diff = hc - hs
            if not (hs < hc and diff == set(block_events(c, 0))):
                step_ok = False
    return {
        "nodes": len(nodes),
        "events": len(events),
        "configurations": len(histories),
        "maximal_configurations": len(maxh),
        "interior_dead_ends": interior_dead_ends(T, depth),
        "persistence_step_ok": step_ok,
        "fresh_input_bits_per_step": 1,
        "type_count": len(nodes),
    }


# ---------------------------------------------------------------------------
# Trace encoding (same self-delimiting syntax as W6-D lab)
# ---------------------------------------------------------------------------

def enc(s):
    return "1" * len(s) + "0" + s


def parse_trace(s):
    res = []
    pos = 0
    while pos < len(s):
        start = pos
        while pos < len(s) and s[pos] == "1":
            pos += 1
        if pos >= len(s) or s[pos] != "0":
            return None
        n = pos - start
        pos += 1
        if pos + n > len(s):
            return None
        res.append(s[pos:pos + n])
        pos += n
    return res


def trace_encoding_check(maxlen=10):
    ok = True
    seen = {}
    for n in range(maxlen + 1):
        for bits in product(BITS, repeat=n):
            p = "".join(bits)
            if p in seen:
                ok = False
            seen[p] = enc(p)
            if parse_trace(enc(p)) != [p]:
                ok = False
    # concatenation for all prefixes of a full string up to maxlen
    for n in range(1, maxlen + 1):
        p = ("01" * ((n + 1) // 2))[:n]
        blocks = [enc(p[:i]) for i in range(1, n + 1)]
        s = "".join(blocks)
        if parse_trace(s) != [p[:i] for i in range(1, n + 1)]:
            ok = False
        if len(s) != n * (n + 2):
            ok = False
    return {
        "maxlen": maxlen,
        "injective": len(seen) == sum(2 ** n for n in range(maxlen + 1)),
        "parser_ok": ok,
        "n_block_length_formula": "n(n+2)",
        "all_checks_pass": ok,
    }


# ---------------------------------------------------------------------------
# Producer
# ---------------------------------------------------------------------------

def run():
    T = toy_complement_tree(TOY_S, TOY_DEPTH)
    tower = set(["", "0", "00", "000", "0000", "00000"])

    toy_census = tree_fabric_census(T, TOY_DEPTH)
    tower_census = tree_fabric_census(tower, TOY_DEPTH)
    block_census = block_stack_census(T, TOY_DEPTH)
    greedy_census = greedy_no_go_census(3)
    enc_check = trace_encoding_check(10)
    repair1 = repair_pattern_test(["1", "10", "100"], 1)
    repair2 = repair_pattern_test(["1", "10", "100"], 2)
    ambiguity = full_stage_deletion_ambiguity()

    checks = {
        "toy_tree_downward_closed": is_downward_closed(T),
        "tower_downward_closed": is_downward_closed(tower),
        "toy_tree_has_interior_dead_end": toy_census["interior_dead_ends"] == ["0"],
        "toy_tree_greedy_stalls_at_dead_end": toy_census["greedy_path"] == "0",
        "tower_greedy_reaches_depth": tower_census["greedy_reaches_depth"],
        "block_stack_persistence": block_census["persistence_step_ok"],
        "repair_one_deletion_all_patterns": repair1["repaired_ok"] == repair1["patterns"],
        "repair_two_deletions_all_patterns": repair2["repaired_ok"] == repair2["patterns"],
        "full_stage_deletion_ambiguous": (
            ambiguity["histories_differ"]
            and ambiguity["survivors_equal"]
            and not ambiguity["repair_equals_h0"]
            and not ambiguity["repair_equals_h1"]
            and not ambiguity["repairs_stage_deleted_block"]
        ),
        "greedy_no_go_census": greedy_census["all_checks_pass"],
        "trace_encoding": enc_check["all_checks_pass"],
    }
    results = {
        "metadata": {
            "lane": "W7-F",
            "stdlib_only": True,
            "computes_kolmogorov": False,
            "infinite_claims_symbolic": True,
            "deterministic": True,
            "toy_exclusion_stages": {k: v for k, v in sorted(TOY_S.items())},
            "toy_depth_bound": TOY_DEPTH,
            "repair_copies": REPAIR_COPIES,
        },
        "toy_tree": {
            "nodes": sorted(T, key=lambda x: (len(x), x)),
            "census": toy_census,
        },
        "tower": {
            "nodes": sorted(tower, key=lambda x: (len(x), x)),
            "census": tower_census,
        },
        "block_stack": block_census,
        "repair_budget_checks": {
            "at_most_1_deletion_per_block": repair1,
            "at_most_2_deletions_per_block": repair2,
            "full_stage_deletion": ambiguity,
        },
        "greedy_no_go_census": greedy_census,
        "trace_encoding": enc_check,
        "separation_finite_proxies": {
            "noise_tree_same_T": {
                "nodes": toy_census["nodes"],
                "maximal_configurations": toy_census["maximal_configurations"],
                "interior_dead_ends": toy_census["interior_dead_ends"],
                "type_count": toy_census["nodes"],
                "local_repair_available": False,
                "fresh_input_bits_per_step": 1,
            },
            "block_stack_same_T": {
                "nodes": block_census["nodes"],
                "maximal_configurations": block_census["maximal_configurations"],
                "interior_dead_ends": block_census["interior_dead_ends"],
                "type_count": block_census["type_count"],
                "local_repair_available": True,
                "fresh_input_bits_per_step": block_census["fresh_input_bits_per_step"],
            },
            "tower_same_depth": {
                "nodes": tower_census["nodes"],
                "maximal_configurations": tower_census["maximal_configurations"],
                "interior_dead_ends": tower_census["interior_dead_ends"],
                "type_count": tower_census["nodes"],
                "local_repair_available": True,
                "fresh_input_bits_per_step": 0,
            },
        },
        "checks": checks,
        "all_checks_pass": all(checks.values()),
        "explicit_non_claims": [
            "finite truncations only; no infinite path or randomness claim",
            "no Kolmogorov complexity computation",
            "no ULRF/bounded-interface claim",
            "no physical, biological, selection or agency claim",
        ],
    }
    return results


def main():
    out = run()
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "results.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps({"all_checks_pass": out["all_checks_pass"],
                      "checks": out["checks"]}, indent=2, sort_keys=True))
    return 0 if out["all_checks_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
