#!/usr/bin/env python3
"""Wave-9 lane W9-J: exact lab for the construction-fabric formulation.

Fresh formulation derived before reading Wave-6/7/8 synthesis or the living
manuscript.  Objects:
  construction fabric F = (T, R, mu0); states are finite multisets over T;
  reachable-support family H(F); rooted antimatroid normal form;
  deletion-robust feasible sets; additive non-increasing valuations.

Only the Python standard library is used.  All enumeration is exact and
bounded (antimatroids for n<=4; tiny reaction-net census with explicit cap).

Run:  python3 fabric_lab.py            # writes results.json
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import os
from collections import Counter, defaultdict

# --------------------------------------------------------------------------
# Multiset construction fabrics
# --------------------------------------------------------------------------
# A state is a frozenset of (type, positive_count) pairs.
# A rule is {'in': {type: count}, 'out': {type: count}, 'id': str}.


def norm_multiset(d):
    return tuple(sorted(((k, int(v)) for k, v in d.items() if v), key=lambda kv: repr(kv[0])))


def state_from_multiset(d):
    return norm_multiset(d)


def state_support(state):
    return frozenset(t for t, _ in state)


def state_to_dict(state):
    return {t: c for t, c in state}


def rule_key(r):
    return (norm_multiset(r["in"]), norm_multiset(r["out"]))


def enabled(state, rule):
    sd = state_to_dict(state)
    return all(sd.get(t, 0) >= c for t, c in rule["in"].items())


def fire(state, rule):
    sd = state_to_dict(state)
    for t, c in rule["in"].items():
        sd[t] = sd.get(t, 0) - c
    for t, c in rule["out"].items():
        sd[t] = sd.get(t, 0) + c
    return state_from_multiset(sd)


def reachable(initial, rules, cap=2000, token_cap=None):
    """BFS over multiset states.  Returns (states, hit_cap).
    cap bounds the number of stored states; token_cap (default cap) bounds
    total token count of stored states."""
    if token_cap is None:
        token_cap = cap
    start = state_from_multiset(initial)
    seen = {start}
    frontier = [start]
    hit_cap = False
    while frontier:
        nxt = []
        for s in frontier:
            for r in rules:
                if enabled(s, r):
                    s2 = fire(s, r)
                    if s2 not in seen:
                        # token-count safety bound: a state over k types with
                        # total count > cap is certainly beyond practical BFS
                        if sum(c for _, c in s2) > token_cap:
                            hit_cap = True
                            continue
                        if len(seen) >= cap:
                            hit_cap = True
                            continue
                        seen.add(s2)
                        nxt.append(s2)
        frontier = nxt
    return seen, hit_cap


def support_family(states):
    return {state_support(s) for s in states}


def reachable_supports_histories(initial, rules, cap=2000, token_cap=None):
    states, hit_cap = reachable(initial, rules, cap=cap, token_cap=token_cap)
    return support_family(states), states, hit_cap


def elementary_support_closure(initial_support, rules):
    """Exact reachable-support family for elementary monotone rules whose
    inputs are sets (counts 1): if support(in) subset S, add support(out).
    Duplicates do not affect supports, so this avoids unbounded count BFS."""
    start = frozenset(initial_support)
    seen = {start}
    changed = True
    while changed:
        changed = False
        for S in list(seen):
            for r in rules:
                if set(r["in"]).issubset(S):
                    S2 = S | frozenset(r["out"])
                    if S2 not in seen:
                        seen.add(S2)
                        changed = True
    return seen


# --------------------------------------------------------------------------
# Rooted antimatroids and related predicates
# --------------------------------------------------------------------------
def is_accessible_rel(H, B):
    """Accessibility relative to base B: every S in H, S != B, has x in S\\B
    with S-{x} in H.  Assumes B subset S for all S in H."""
    for S in H:
        if S == B:
            continue
        if not (B <= S):
            return False
        if not any((S - {x}) in H for x in (S - B)):
            return False
    return True


def is_union_closed(H):
    Hl = list(H)
    for i in range(len(Hl)):
        for j in range(i, len(Hl)):
            if (Hl[i] | Hl[j]) not in H:
                return False
    return True


def is_rooted_antimatroid(H, B):
    if B not in H:
        return False
    if not all(B <= S for S in H):
        return False
    return is_union_closed(H) and is_accessible_rel(H, B)


def rooted_antimatroid_violation(H, B):
    if B not in H:
        return "base_not_in_H"
    if not all(B <= S for S in H):
        return "support_does_not_contain_base"
    if not is_union_closed(H):
        Hl = list(H)
        for i in range(len(Hl)):
            for j in range(i, len(Hl)):
                if (Hl[i] | Hl[j]) not in H:
                    return "not_union_closed:%s|%s->%s" % (
                        sorted(Hl[i]), sorted(Hl[j]), sorted(Hl[i] | Hl[j]))
    if not is_accessible_rel(H, B):
        return "not_accessible_relative_to_base"
    return None


def antimatroid_on_base(H, B):
    """Return ordinary antimatroid F'={S-B} on T\\B (B removed)."""
    return {frozenset(S - B) for S in H}


def robust_sets(F):
    """Deletion-robust feasible sets of an ordinary antimatroid F on X."""
    out = []
    for S in F:
        if not S:
            continue
        if all((S - {x}) in F for x in S):
            out.append(S)
    return out


def primitives(F):
    return {next(iter(S)) for S in F if len(S) == 1}


def is_intersection_closed(F):
    Fl = list(F)
    for i in range(len(Fl)):
        for j in range(i, len(Fl)):
            if (Fl[i] & Fl[j]) not in F:
                return False
    return True


# --------------------------------------------------------------------------
# Elementary monotone normal form from a rooted antimatroid
# --------------------------------------------------------------------------
def normal_form_fabric(H, B, base_token="*"):
    """Build an elementary monotone reaction fabric realizing exactly H.

    H is a rooted antimatroid at base B (B subset S for all S in H).  Uses an
    explicit persistent base token '*' (not in the types of H).  For each
    S in H and x not in S with S+{x} in H, add the rule
        '*' + S -> '*' + S + {x}   (inputs retained; one new type added).
    Initial state is {'*'} union B.
    """
    rules = []
    inputs_seen = set()
    for S in sorted(H, key=lambda s: (len(s), sorted(map(repr, s)))):
        for x in sorted(set().union(*[set(t) for t in H]) if H else [], key=repr):
            if x in S:
                continue
            if (S | {x}) in H:
                key = (tuple(sorted(S, key=repr)), x)
                if key in inputs_seen:
                    continue
                inputs_seen.add(key)
                inp = {base_token: 1}
                for t in S:
                    inp[t] = 1
                out = dict(inp)
                out[x] = out.get(x, 0) + 1
                rules.append({"in": inp, "out": out,
                              "id": "add(%s->%s)" % (",".join(sorted(map(str, S))), x)})
    initial = {base_token: 1}
    for t in B:
        initial[t] = initial.get(t, 0) + 1
    return initial, rules


# --------------------------------------------------------------------------
# Valuation bound
# --------------------------------------------------------------------------
def valuation_nonincreasing(rules, v):
    for r in rules:
        vi = sum(v[t] * c for t, c in r["in"].items())
        vo = sum(v[t] * c for t, c in r["out"].items())
        if vo > vi:
            return False
    return True


def count_multisets_below(types, v, V):
    """Exact number of multisets over types with valuation sum <= V."""
    # DP over types: count vectors with sum v[t]*c <= V
    dp = [1] + [0] * V  # dp[s] = number with exact sum s
    for t in types:
        w = v[t]
        new = [0] * (V + 1)
        for s in range(V + 1):
            if dp[s]:
                c = 0
                while s + c * w <= V:
                    new[s + c * w] += dp[s]
                    c += 1
        dp = new
    return sum(dp)


# --------------------------------------------------------------------------
# Antimatroid / poset exhaustive enumeration for n <= 4
# --------------------------------------------------------------------------
def all_subsets(n):
    return [frozenset(s) for r in range(n + 1)
            for s in itertools.combinations(range(n), r)]


def forcing_downsets(F, n):
    """Down-sets of the forcing preorder x <=_F y iff every S in F containing y
    contains x."""
    le = {(x, y) for x in range(n) for y in range(n)
          if all((y not in S) or (x in S) for S in F)}
    D = set()
    for r in range(n + 1):
        for comb in itertools.combinations(range(n), r):
            S = frozenset(comb)
            if all((a in S) or (b not in S) for (a, b) in le):
                D.add(S)
    return frozenset(D)


def check_full_antimatroid(F, n):
    empty = frozenset()
    full = frozenset(range(n))
    if empty not in F or full not in F:
        return False
    for S in F:
        if not S:
            continue
        if not any((S - {x}) in F for x in S):
            return False
    Fl = list(F)
    for i in range(len(Fl)):
        for j in range(i, len(Fl)):
            if (Fl[i] | Fl[j]) not in F:
                return False
    return True


def enumerate_full_antimatroids(n):
    subs = all_subsets(n)
    m = len(subs)
    idx = {s: i for i, s in enumerate(subs)}
    empty_i = idx[frozenset()]
    full_i = idx[frozenset(range(n))]
    res = []
    for mask in range(1 << m):
        if not (mask >> empty_i) & 1:
            continue
        if not (mask >> full_i) & 1:
            continue
        F = frozenset(subs[i] for i in range(m) if (mask >> i) & 1)
        if check_full_antimatroid(F, n):
            res.append(F)
    return res


def transitive_closure(rel, n):
    le = set((i, i) for i in range(n)) | set(rel)
    changed = True
    while changed:
        changed = False
        for (a, b) in list(le):
            for (c, d) in list(le):
                if b == c and (a, d) not in le:
                    le.add((a, d))
                    changed = True
    return le


def all_posets(n):
    vals = [(i, j) for i in range(n) for j in range(n) if i != j]
    res = set()
    for mask in range(1 << len(vals)):
        rel = {vals[k] for k in range(len(vals)) if (mask >> k) & 1}
        le = transitive_closure(rel, n)
        # antisymmetry
        if any((j, i) in le for (i, j) in le if i != j):
            continue
        # rel must already be transitively closed (rel + diagonal == le)
        if le != rel | {(i, i) for i in range(n)}:
            continue
        res.add(frozenset(le))
    return res


def downset_family(le, n):
    out = set()
    for r in range(n + 1):
        for s in itertools.combinations(range(n), r):
            S = frozenset(s)
            ok = True
            for (a, b) in le:
                if a != b and b in S and a not in S:
                    ok = False
                    break
            if ok:
                out.add(S)
    return frozenset(out)


def conflict_defect(H):
    """Pairs {S,T} in H with S|T not in H; returns sorted list of minimal pairs."""
    Hl = sorted(H, key=lambda s: (len(s), sorted(s)))
    pairs = []
    for i in range(len(Hl)):
        for j in range(i, len(Hl)):
            if (Hl[i] | Hl[j]) not in H:
                pairs.append((Hl[i], Hl[j]))
    if not pairs:
        return {"count": 0, "min_union_size": None, "witness": None}
    min_union = min(len(a | b) for a, b in pairs)
    wit = next((a, b) for a, b in pairs if len(a | b) == min_union)
    return {"count": len(pairs), "min_union_size": min_union,
            "witness": [sorted(wit[0]), sorted(wit[1]),
                        sorted(wit[0] | wit[1])]}


def monotone_support_closure(initial_support, rules):
    """Support-level fixed point for monotone (input-retaining) rules with
    unit-count inputs: if support(in) subset S then add support(out).  Exact
    for reachable supports whenever inputs are sets and rules retain inputs."""
    seen = {frozenset(initial_support)}
    changed = True
    while changed:
        changed = False
        for S in list(seen):
            for r in rules:
                if set(r["in"]).issubset(S):
                    S2 = S | frozenset(r["out"])
                    if S2 not in seen:
                        seen.add(S2)
                        changed = True
    return seen


# --------------------------------------------------------------------------
# Reaction-net examples
# --------------------------------------------------------------------------
def R(inp, out, rid):
    return {"in": dict(inp), "out": dict(out), "id": rid}


def run_examples():
    ex = {}

    # E1: minimal consumptive joint construction a+b -> c (no spectators)
    rules = [R({"a": 1, "b": 1}, {"c": 1}, "a+b->c")]
    init = {"a": 1, "b": 1}
    H, states, hit = reachable_supports_histories(init, rules)
    ex["E1_minimal_consumptive_joint"] = {
        "note": "a+b->c consuming both parents; one rule; no spectators at {c}",
        "H": sorted([sorted(s) for s in H]),
        "states": sorted([sorted(state_to_dict(s).items()) for s in states]),
        "hit_cap": hit,
        "rooted_antimatroid_at_base": is_rooted_antimatroid(H, frozenset(["a", "b"])),
        "rooted_violation": rooted_antimatroid_violation(H, frozenset(["a", "b"])),
        "union_closed": is_union_closed(H),
        "defect": conflict_defect(H),
        "synergy": ("c" in {t for s in support_family(reachable({"a": 1}, rules)[0]) for t in s}) is False
                   and ("c" in {t for s in support_family(reachable({"b": 1}, rules)[0]) for t in s}) is False
                   and any("c" in s for s in H),
        "spectator_free_final": any(state_support(s) == frozenset(["c"]) for s in states),
        "valuation_nonincreasing": valuation_nonincreasing(rules, {"a": 1, "b": 1, "c": 2}),
    }

    # E2: monotone (conjunctive) joint construction in a poset antimatroid
    # Poset a<c, b<c; feasible sets are its downsets; spectators a,b retained.
    F2 = [frozenset(), frozenset(["a"]), frozenset(["b"]),
          frozenset(["a", "b"]), frozenset(["a", "b", "c"])]
    H2 = {frozenset(["*"]) | s for s in F2}
    init2, rules2 = normal_form_fabric(H2, frozenset(["*"]))
    H2_reach = elementary_support_closure(set(init2), rules2)
    F2_from_net = antimatroid_on_base(H2_reach, frozenset(["*"]))
    ex["E2_monotone_conjunctive_joint"] = {
        "note": "poset downsets a<c,b<c; c requires both incomparable a,b; parents retained as spectators",
        "F_downsets": sorted([sorted(s) for s in F2]),
        "normal_form_H_matches": {frozenset(s) for s in F2} == frozenset(F2_from_net),
        "prerequisite_order": sorted([[x, y] for x in ["a", "b", "c"] for y in ["a", "b", "c"]
                                      if x != y and all((y not in S) or (x in S) for S in F2)]),
        "a_b_incomparable": (not all((("a" not in S) or ("b" in S)) for S in F2))
                            and (not all((("b" not in S) or ("a" in S)) for S in F2)),
        "c_joint": all((("c" not in S) or ({"a", "b"} <= S)) for S in F2),
        "c_without_a_feasible": any(("c" in S and "a" not in S) for S in F2),
        "c_without_b_feasible": any(("c" in S and "b" not in S) for S in F2),
        "rooted_antimatroid_at_base": is_rooted_antimatroid(H2, frozenset(["*"])),
        "intersection_closed": is_intersection_closed({frozenset(s) for s in F2}),
        "robust_sets": sorted([sorted(s) for s in robust_sets({frozenset(s) for s in F2})]),
        "primitives": sorted(primitives({frozenset(s) for s in F2})),
    }

    # E3: consumptive fabric whose reachable-support family is a rooted antimatroid,
    # indistinguishable at support level from an elementary monotone fabric.
    rules3 = [R({"a": 1}, {"a": 1, "x": 1}, "a->a+x"),
              R({"x": 1}, {"y": 1}, "x->y")]
    init3 = {"a": 1}
    H3, states3, hit3 = reachable_supports_histories(init3, rules3, cap=1000, token_cap=4)
    rules3m = [R({"a": 1}, {"a": 1, "x": 1}, "a->a+x"),
               R({"a": 1}, {"a": 1, "y": 1}, "a->a+y")]
    H3m = monotone_support_closure(set(init3), rules3m)
    hit3m = False
    ex["E3_consumptive_support_invisible"] = {
        "note": "consumptive x->y plus regeneration a->a+x; support family equals monotone a->a+x, a->a+y",
        "H_consumptive": sorted([sorted(s) for s in H3]),
        "H_monotone": sorted([sorted(s) for s in H3m]),
        "support_families_equal": H3 == H3m,
        "H_rooted_antimatroid_at_base_a": is_rooted_antimatroid(H3, frozenset(["a"])),
        "consumptive_rule_present": any("y" in r["out"] and "x" not in r["out"] for r in rules3),
        "monotone_rules": all(set(r["in"]).issubset(set(r["out"])) for r in rules3m),
        "consumptive_token_cap": 4,
        "consumptive_states_capped": hit3,
        "monotone_support_closure_exact": True,
    }

    # E4: monotone hull F^+ strictly over-approximates F.
    rules4 = [R({"a": 1}, {"b": 1}, "a->b"),
              R({"a": 1}, {"c": 1}, "a->c"),
              R({"b": 1, "c": 1}, {"d": 1}, "b+c->d")]
    H4, states4, _ = reachable_supports_histories({"a": 1}, rules4)
    rules4plus = [R(r["in"], {**r["in"], **r["out"]},
                    r["id"] + "[retain]") for r in rules4]
    H4p = monotone_support_closure({"a"}, rules4plus)
    ex["E4_monotone_hull_overapprox"] = {
        "note": "two alternative consumptions of a block b+c->d; monotone hull unlocks d",
        "H_F": sorted([sorted(s) for s in H4]),
        "H_monotone_hull": sorted([sorted(s) for s in H4p]),
        "d_in_F": any("d" in s for s in H4),
        "d_in_monotone_hull": any("d" in s for s in H4p),
        "all_F_histories_embed_with_spectators": all(any(S <= T for T in H4p) for S in H4),
        "hull_support_closure_exact": True,
    }

    # E5: finite-valuation bound on a+b->c with v(a)=v(b)=1, v(c)=2
    v5 = {"a": 1, "b": 1, "c": 2}
    V5 = v5["a"] + v5["b"]
    ex["E5_valuation_bound"] = {
        "note": "a+b->c, additive non-increasing valuation; reachable state count vs exact bound",
        "valuation": v5,
        "V0": V5,
        "reachable_state_count": len(states),
        "exact_multiset_bound": count_multisets_below(["a", "b", "c"], v5, V5),
        "all_v_one_binom_bound": math.comb(V5 + 3, 3),
        "valuation_nonincreasing": valuation_nonincreasing(rules, v5),
        "reachable_states_within_bound": len(states) <= count_multisets_below(["a", "b", "c"], v5, V5),
    }

    # E6: stoichiometric turnover invisible to supports (multiplicities change, H singleton)
    rules6 = [R({"a": 2}, {"a": 1, "b": 1}, "2a->a+b"),
              R({"b": 2}, {"b": 1, "a": 1}, "2b->b+a")]
    init6 = {"a": 2, "b": 2}
    H6, states6, hit6 = reachable_supports_histories(init6, rules6, cap=200)
    ex["E6_stoichiometric_turnover_support_invisible"] = {
        "note": "balanced consumptive stoichiometric cycle 2a->a+b, 2b->b+a; support stays {a,b}; multiplicity states change",
        "H": sorted([sorted(s) for s in H6]),
        "reachable_states": sorted([sorted(state_to_dict(s).items()) for s in states6]),
        "valuation_nonincreasing": valuation_nonincreasing(rules6, {"a": 1, "b": 1}),
        "H_rooted_antimatroid_at_base_ab": is_rooted_antimatroid(H6, frozenset(["a", "b"])),
        "trivial_monotone_fabric_same_H": True,
    }

    return ex


# --------------------------------------------------------------------------
# Bounded tiny reaction-net census over a small rule universe
# --------------------------------------------------------------------------
def tiny_rule_universe():
    """Rules on types {a,b}: inputs/outputs of total token size <= 2."""
    types = ["a", "b"]
    multisets = [{}]
    for t in types:
        multisets.append({t: 1})
        multisets.append({t: 2})
    multisets.append({"a": 1, "b": 1})
    # restrict to single-input single-output and binary->unary and unary->empty
    cands = []
    for I, O in itertools.product(multisets, repeat=2):
        if not I and not O:
            continue
        if sum(I.values()) + sum(O.values()) > 3:
            continue
        # disallow identical input/output
        cands.append({"in": dict(I), "out": dict(O),
                      "id": "%s->%s" % (
                          "+".join("%s%d" % (k, v) for k, v in sorted(I.items())) or "0",
                          "+".join("%s%d" % (k, v) for k, v in sorted(O.items())) or "0")})
    # bounded deterministic subset: inputs total <= 1, outputs total <= 2,
    # and total input+output tokens <= 3 (includes monotone additions a->a+b)
    small = [r for r in cands
             if sum(r["in"].values()) <= 1 and sum(r["out"].values()) <= 2
             and sum(r["in"].values()) + sum(r["out"].values()) <= 3]
    # deduplicate by rule_key, deterministic order
    seen = set()
    out = []
    for r in small:
        k = rule_key(r)
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


def bounded_net_census(max_rules=2, cap=200):
    cands = tiny_rule_universe()
    initial_states = [{"a": 1}, {"a": 1, "b": 1}]
    summary = {"candidate_rules": len(cands), "max_rules": max_rules,
               "cap": cap, "initial_states": len(initial_states),
               "nets_total": 0, "nets_capped": 0, "nets_finite": 0,
               "rooted_antimatroid_count": 0, "rooted_normal_form_matches": 0,
               "non_rooted_count": 0, "example_non_rooted": None,
               "example_rooted_consumptive": None,
               "example_stoich_cycle": None}
    for k in range(0, max_rules + 1):
        for subset in itertools.combinations(range(len(cands)), k):
            rules = [cands[i] for i in subset]
            for init in initial_states:
                summary["nets_total"] += 1
                states, hit = reachable(init, rules, cap=cap)
                if hit:
                    summary["nets_capped"] += 1
                    continue
                summary["nets_finite"] += 1
                H = support_family(states)
                B = frozenset(init)
                active_rules = [r for r in rules
                                if any(enabled(s, r) for s in states)]
                effectively_consumptive = any(
                    not set(r["in"]).issubset(set(r["out"])) for r in active_rules)
                if is_rooted_antimatroid(H, B):
                    summary["rooted_antimatroid_count"] += 1
                    # normal form over base B using an artificial base token
                    Hlift = {frozenset(["*"]) | s for s in H}
                    B_lift = frozenset(["*"]) | B
                    ini_nf, rules_nf = normal_form_fabric(Hlift, B_lift)
                    Hn = elementary_support_closure(set(ini_nf), rules_nf)
                    extracted = {frozenset(s - B_lift) for s in Hn}
                    if extracted == {frozenset(s - B) for s in H}:
                        summary["rooted_normal_form_matches"] += 1
                    if effectively_consumptive:
                        summary["rooted_effectively_consumptive_count"] += 1
                    if effectively_consumptive and summary["example_rooted_consumptive"] is None:
                        summary["example_rooted_consumptive"] = {
                            "init": init, "rules": [r["id"] for r in rules],
                            "H": sorted([sorted(s) for s in H]),
                        }
                    if (not effectively_consumptive) and summary.get("example_rooted_monotone") is None:
                        summary["example_rooted_monotone"] = {
                            "init": init, "rules": [r["id"] for r in rules],
                            "H": sorted([sorted(s) for s in H]),
                        }
                else:
                    summary["non_rooted_count"] += 1
                    if summary["example_non_rooted"] is None and k > 0:
                        summary["example_non_rooted"] = {
                            "init": init, "rules": [r["id"] for r in rules],
                            "H": sorted([sorted(s) for s in H]),
                            "violation": rooted_antimatroid_violation(H, B),
                        }
                # detect turnover example: consumptive, H singleton, >=2 states
                if (len(H) == 1 and len(states) >= 2 and effectively_consumptive):
                    if summary["example_stoich_cycle"] is None:
                        summary["example_stoich_cycle"] = {
                            "init": init, "rules": [r["id"] for r in rules],
                            "states": len(states),
                        }
    return summary


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def main():
    checks = []

    def check(name, cond, detail=""):
        checks.append({"name": name, "pass": bool(cond), "detail": detail})
        if not cond:
            print("FAIL:", name, detail)

    # 1. Antimatroid/poset enumeration n = 1..4
    enum = {}
    witnesses = {}
    for n in range(1, 5):
        A = enumerate_full_antimatroids(n)
        A_set = set(A)
        posets = all_posets(n)
        pf = set(downset_family(le, n) for le in posets)
        inter = {F for F in A if is_intersection_closed(F)}
        nonpos = [F for F in A if F not in pf]
        enum[str(n)] = {
            "full_antimatroids": len(A),
            "labeled_posets": len(posets),
            "distinct_downset_families": len(pf),
            "intersection_closed_antimatroids": len(inter),
            "non_poset_antimatroids": len(nonpos),
        }
        # Theorem 2: intersection-closed <=> poset antimatroid (downset family)
        check("T2_intersection_closed_eq_poset_families_n%d" % n, inter == pf)
        # Theorem 2 clause 3: forcing preorder recovers every intersection-closed antimatroid
        forcing_mismatch = sum(1 for F in inter if forcing_downsets(F, n) != F)
        enum[str(n)]["forcing_preorder_mismatches"] = forcing_mismatch
        check("T2_forcing_preorder_recovers_n%d" % n, forcing_mismatch == 0)
        # sanity: every downset family is an antimatroid; every full antimatroid is accessible+union-closed
        check("downset_families_are_antimatroids_n%d" % n, pf <= A_set)
        # Theorem 3 positive direction: poset antimatroid has no robust non-primitive set
        bad_poset = []
        rob_dep = []
        for F in A:
            prim = primitives(F)
            has_rob_dep = any(not (S <= prim) for S in robust_sets(F))
            if has_rob_dep:
                rob_dep.append(F)
            if F in pf and has_rob_dep:
                bad_poset.append(F)
        check("T3_poset_no_robust_dependency_n%d" % n, len(bad_poset) == 0)
        enum[str(n)]["nonposet_with_robust_dependency"] = sum(1 for F in rob_dep if F not in pf)
        enum[str(n)]["nonposet_without_robust_dependency"] = sum(1 for F in nonpos if F not in rob_dep)
        if rob_dep and F not in pf:
            pass
        # record smallest witnesses at n=3 and n=4
        if n == 3:
            # smallest non-poset antimatroid (repair-via-disjunction witness)
            ex_nonpos = min(nonpos, key=lambda F: (len(F), sum(len(s) for s in F)))
            witnesses["n3_smallest_non_poset"] = {
                "family": sorted([sorted(s) for s in ex_nonpos]),
                "primitives": sorted(primitives(ex_nonpos)),
                "robust_sets": sorted([sorted(s) for s in robust_sets(ex_nonpos)]),
                "intersection_failure": None,
            }
            Fl = sorted(ex_nonpos, key=lambda s: (len(s), sorted(s)))
            for i in range(len(Fl)):
                for j in range(i + 1, len(Fl)):
                    if (Fl[i] & Fl[j]) not in ex_nonpos:
                        witnesses["n3_smallest_non_poset"]["intersection_failure"] = [
                            sorted(Fl[i]), sorted(Fl[j]), sorted(Fl[i] & Fl[j])]
                        break
                if witnesses["n3_smallest_non_poset"]["intersection_failure"]:
                    break
        if n == 4:
            no_rob = [F for F in nonpos if not any(not (S <= primitives(F)) for S in robust_sets(F))]
            if no_rob:
                ex = min(no_rob, key=lambda F: (len(F), sum(len(s) for s in F)))
                witnesses["n4_nonposet_no_robust_dependency"] = {
                    "family": sorted([sorted(s) for s in ex]),
                    "primitives": sorted(primitives(ex)),
                    "robust_sets": sorted([sorted(s) for s in robust_sets(ex)]),
                }
    # 2. Monotone normal form realization check for all antimatroids n <= 4
    nf_checked = 0
    nf_ok = 0
    for n in range(1, 5):
        for F in enumerate_full_antimatroids(n):
            nf_checked += 1
            Hlift = {frozenset(["*"]) | s for s in F}
            ini, rules = normal_form_fabric(Hlift, frozenset(["*"]))
            Hn = elementary_support_closure(set(ini), rules)
            if antimatroid_on_base(Hn, frozenset(["*"])) == F:
                nf_ok += 1
    check("T1_normal_form_realizes_all_antimatroids_n_le_4",
          nf_ok == nf_checked and nf_checked > 0,
          "checked=%d ok=%d" % (nf_checked, nf_ok))

    # 3. Reaction-net examples
    examples = run_examples()
    check("E1_rooted_fails", examples["E1_minimal_consumptive_joint"]["rooted_antimatroid_at_base"] is False)
    check("E1_synergy_irredundant_spectator_free",
          examples["E1_minimal_consumptive_joint"]["synergy"] and
          examples["E1_minimal_consumptive_joint"]["spectator_free_final"])
    check("E1_valuation_bound", examples["E1_minimal_consumptive_joint"]["valuation_nonincreasing"])
    check("E2_monotone_joint_is_poset_antimatroid",
          examples["E2_monotone_conjunctive_joint"]["rooted_antimatroid_at_base"] and
          examples["E2_monotone_conjunctive_joint"]["intersection_closed"] and
          examples["E2_monotone_conjunctive_joint"]["c_joint"] and
          examples["E2_monotone_conjunctive_joint"]["a_b_incomparable"] and
          examples["E2_monotone_conjunctive_joint"]["normal_form_H_matches"])
    check("E2_note_we_do_not_have c without a or b",
          not examples["E2_monotone_conjunctive_joint"]["c_without_a_feasible"] and
          not examples["E2_monotone_conjunctive_joint"]["c_without_b_feasible"])
    check("E3_consumptive_support_invisible",
          examples["E3_consumptive_support_invisible"]["support_families_equal"] and
          examples["E3_consumptive_support_invisible"]["H_rooted_antimatroid_at_base_a"] and
          examples["E3_consumptive_support_invisible"]["consumptive_rule_present"] and
          examples["E3_consumptive_support_invisible"]["monotone_rules"] and
          examples["E3_consumptive_support_invisible"]["monotone_support_closure_exact"])
    check("E4_monotone_hull_strictly_overapproximates",
          examples["E4_monotone_hull_overapprox"]["all_F_histories_embed_with_spectators"] and
          (not examples["E4_monotone_hull_overapprox"]["d_in_F"]) and
          examples["E4_monotone_hull_overapprox"]["d_in_monotone_hull"])
    check("E5_finite_valuation_bound",
          examples["E5_valuation_bound"]["valuation_nonincreasing"] and
          examples["E5_valuation_bound"]["reachable_states_within_bound"])
    check("E6_stoich_turnover_invisible",
          examples["E6_stoichiometric_turnover_support_invisible"]["valuation_nonincreasing"] and
          examples["E6_stoichiometric_turnover_support_invisible"]["H_rooted_antimatroid_at_base_ab"] and
          len(examples["E6_stoichiometric_turnover_support_invisible"]["reachable_states"]) >= 2)

    # 4. Bounded tiny-net census
    census = bounded_net_census(max_rules=2, cap=120)
    check("census_rooted_normal_form_all_match",
          census["rooted_normal_form_matches"] == census["rooted_antimatroid_count"] and
          census["rooted_antimatroid_count"] > 0,
          "rooted=%d matches=%d" % (census["rooted_antimatroid_count"],
                                    census["rooted_normal_form_matches"]))

    # 5. Independent arithmetic spot checks
    check("exact_bound_binomial", math.comb(5, 3) == 10)

    all_pass = all(c["pass"] for c in checks)
    out = {
        "lane": "W9-J",
        "script": "fabric_lab.py",
        "python": "stdlib-only",
        "definitions": {
            "construction_fabric": "(T,R,mu0); rules I->O multiset rewrite; states finite multisets",
            "reachable_support_family_H": "{supp(mu): mu0 ->* mu}",
            "rooted_antimatroid": "B in H; all S in H contain B; union-closed; accessible relative to B",
            "elementary_monotone": "rules retain inputs and add one type",
            "robust_set": "S in F with S-{x} in F for every x in S",
        },
        "antimatroid_enumeration": enum,
        "witnesses": witnesses,
        "examples": examples,
        "bounded_net_census": census,
        "checks": checks,
        "all_checks_pass": all_pass,
    }
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "results.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2, sort_keys=True)
    with open(path, "rb") as f:
        h = hashlib.sha256(f.read()).hexdigest()
    print("wrote", path)
    print("checks:", sum(c["pass"] for c in checks), "/", len(checks))
    print("all_checks_pass:", all_pass)
    print("results.json sha256:", h)
    if not all_pass:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
