#!/usr/bin/env python3
"""
W8-A deterministic lab: constructional dependence as a second relation.

Standard library only (itertools, json, sys, fractions not needed). No
randomness, no time, no external packages. Two consecutive runs produce
byte-identical results.json.

Contents (all exact finite computations):
  A. Repair dependence Dep_rho on block codes:
       - parity 3-block code over block alphabet Sigma={0,1}^2
       - replica 3-block code over the same alphabet and observed type set
       - exact survivor-variation definition over admissible damaged survivors
       - multi-block-damage counterexample to the unrestricted
         coordinate-injective lemma: S={0,1,2}, W={(0,0,0),(1,1,1)},
         D={0,1}, j=2 gives 2 in Dep(0); with D={empty,singletons} only,
         Dep is empty (the single-block-erasure hypothesis is load-bearing)
  B. Small rigidity enumeration:
       - all 4-subsets of {0,1}^3 admitting single-block-erasure repair:
         exactly the two parity cosets; every one has Dep = K3
       - all 2-codeword binary codes of length 3 with single-erasure repair:
         coordinate-injective, Dep = empty
       - all 2-codeword binary codes of length 2 with single-erasure repair:
         Dep is a 2-cycle with degree 1
  C. Finite staged truncation (full binary tree depth 4, 16 leaves, 2 stages,
     two bits per stage) for parity and replica fabrics:
       - exhaustive damage campaign over at most one erased block per stage
       - obs restoration and unique repair
       - Dep on the six final block roles
  D. Joint-checksum padding J(x,theta)=(x,theta,h(x,theta)):
       - injectivity, parent/fresh recoverability, no coordinate-separable
         partition into old-determined and fresh-determined coordinates
       - comparison with the separable spectator presentation F_B
  E. Task refinement preorder on chromatic complexes (W7-J testbed):
       - carried map counts on Ch(C4) for consensus, quasi-consensus, constant
       - strict one-way refinement chain consensus <_ref quasi <_ref const
       - same-full-edge tasks A/B (W7-J) are strictly refinement-ordered
         A <_ref B (only forward direction; B solvable, A not)
       - carried map counts for A/B on Ch(edge)
"""

from itertools import combinations, product
import json
import sys


# ===========================================================================
# A. Repair dependence on block codes
# ===========================================================================

def audit_code(W, obs, D_family, k):
    """Audit a block code W (list of k-tuples) for deterministic local repair.

    For every damage set D in D_family and every admissible survivor
    u = w with coordinates in D replaced by None:
      * all w in W producing u must have the same observed type obs(w);
      * there must be exactly one codeword in W extending u (the forced repair);
      * that repair restores the type.
    Returns a dict with repairable flag, repair map keyed by survivor tuples
    (json-friendly strings outside), and the Dep digraph.
    """
    W = [tuple(w) for w in W]
    survivors = {}          # D(frozenset) -> {survivor tuple: list of codewords}
    repair = {}             # survivor tuple -> repaired codeword tuple
    conflict = []           # conflicts (non-deterministic type/extension)
    for D in D_family:
        D = frozenset(D)
        per_D = {}
        for w in W:
            u = tuple(None if i in D else w[i] for i in range(k))
            per_D.setdefault(u, []).append(w)
        survivors[D] = per_D
        for u, ws in per_D.items():
            types = {obs(w) for w in ws}
            exts = [w for w in W
                    if all(u[i] is None or w[i] == u[i] for i in range(k))]
            if len(types) != 1 or len(exts) != 1:
                conflict.append({"D": sorted(D), "survivor": repr(u),
                                 "types": len(types), "extensions": len(exts)})
                continue
            repair[u] = exts[0]
    repairable = len(conflict) == 0

    dep = {i: set() for i in range(k)}
    if repairable:
        for i in range(k):
            for D in survivors:
                if i not in D:
                    continue
                for j in range(k):
                    if j in D or j == i:
                        continue
                    groups = {}
                    for u in survivors[D]:
                        key = tuple(u[t] for t in range(k)
                                    if t not in D and t != j)
                        groups.setdefault(key, []).append(u)
                    for us in groups.values():
                        vals = {repair[u][i] for u in us}
                        if len(vals) >= 2:
                            dep[i].add(j)

    # coordinate-injectivity: every single-coordinate projection injective on W
    coord_injective = []
    for i in range(k):
        proj = [w[i] for w in W]
        coord_injective.append(len(set(proj)) == len(proj))

    return {
        "k": k,
        "size": len(W),
        "repairable": repairable,
        "conflicts": conflict,
        "coord_injective": coord_injective,
        "Dep": {str(i): sorted(dep[i]) for i in range(k)},
        "Dep_sizes": {str(i): len(dep[i]) for i in range(k)},
        "dep_is_complete": all(len(dep[i]) == k - 1 for i in range(k)),
        "dep_empty": all(len(dep[i]) == 0 for i in range(k)),
        "max_dep_degree": max((len(v) for v in dep.values()), default=0),
    }


def parity_triple(a, b):
    """Parity 2-of-3 code over Sigma={0,1,2,3}; symbols 0,1 encode bits 0,1."""
    return (a, b, a ^ b)


def part_A():
    SYMBOLS = (0, 1, 2, 3)   # Sigma = {0,1}^2; 0=(0,0),1=(1,0),2=(0,1),3=(1,1)
    D_single = [frozenset(), frozenset({0}), frozenset({1}), frozenset({2})]

    # parity code: blocks carry single bits (a, b, a^b); observed type 2a+b
    W_par = [parity_triple(a, b) for a in (0, 1) for b in (0, 1)]
    obs_par = lambda w: 2 * w[0] + w[1]
    par = audit_code(W_par, obs_par, D_single, 3)

    # replica code: each block carries the 2-bit symbol s=2a+b; obs type is s
    W_rep = [(2 * a + b, 2 * a + b, 2 * a + b)
             for a in (0, 1) for b in (0, 1)]
    obs_rep = lambda w: w[0]
    rep = audit_code(W_rep, obs_rep, D_single, 3)

    # Exact counterexample to the unrestricted coordinate-injective claim
    # (Lemma 2.6(b) as originally worded): a 3-replica binary code with
    # multi-block damage.  Under D={0,1} only, block 2 is the unique survivor
    # and repair of block 0 changes with it, so 2 in Dep(0).  Under the
    # single-block family D={empty,{0},{1},{2}}, Dep is empty.
    W_rep2 = [(a, a, a) for a in (0, 1)]
    obs_rep2 = lambda w: w[0]
    D_multi = [frozenset(), frozenset({0}), frozenset({1}), frozenset({2}),
               frozenset({0, 1}), frozenset({0, 2}), frozenset({1, 2})]
    multi = audit_code(W_rep2, obs_rep2, D_multi, 3)
    multi_pair = audit_code(W_rep2, obs_rep2, [frozenset({0, 1})], 3)
    multi_single = audit_code(W_rep2, obs_rep2, D_single, 3)

    checks = {
        "same_block_alphabet_size": len(SYMBOLS) == 4,
        "same_block_count": par["k"] == rep["k"] == 3,
        "same_type_set_size": len({obs_par(w) for w in W_par}) ==
                              len({obs_rep(w) for w in W_rep}) == 4,
        "parity_repairable": par["repairable"],
        "replica_repairable": rep["repairable"],
        "parity_Dep_is_K3": par["dep_is_complete"],
        "replica_Dep_empty": rep["dep_empty"],
        "replica_coord_injective": all(rep["coord_injective"]),
        "parity_not_coord_injective": not any(par["coord_injective"]),
        "Dep_differs_same_obs_type_set": par["dep_is_complete"] and rep["dep_empty"],
        "multi_block_replica_coord_injective": all(multi["coord_injective"]),
        "multi_block_replica_repairable": multi["repairable"],
        "multi_block_replica_Dep_is_K3": multi["dep_is_complete"],
        "multi_block_witness_D01_repairable": multi_pair["repairable"],
        "multi_block_witness_D01_Dep": multi_pair["Dep"] ==
            {"0": [2], "1": [2], "2": []},
        "single_block_only_replica_Dep_empty": multi_single["dep_empty"],
    }

    return {
        "code_parity": {
            "codewords": [list(w) for w in W_par],
            "obs_types": [obs_par(w) for w in W_par],
            "audit": par,
        },
        "code_replica": {
            "codewords": [list(w) for w in W_rep],
            "obs_types": [obs_rep(w) for w in W_rep],
            "audit": rep,
        },
        "multi_block_replica_counterexample": {
            "codewords": [list(w) for w in W_rep2],
            "obs_types": [obs_rep2(w) for w in W_rep2],
            "damage_family_at_most_two_erased": sorted(
                [sorted(D) for D in D_multi]),
            "audit_at_most_two_erased": multi,
            "witness_damage_D": [0, 1],
            "audit_witness_D01": multi_pair,
            "audit_single_block_only": multi_single,
        },
        "checks": checks,
    }


# ===========================================================================
# B. Rigidity enumerations
# ===========================================================================

def bits_of(w, k):
    return tuple((w >> (k - 1 - i)) & 1 for i in range(k))


def part_B():
    # --- all 4-subsets of {0,1}^3 admitting single-erasure repair ---
    words3 = list(range(8))
    length3_size4_total = 0
    length3_size4_repairable = 0
    length3_size4_codes = []
    for subset in combinations(words3, 4):
        length3_size4_total += 1
        W = [bits_of(w, 3) for w in subset]
        # single-erasure repair requires each two-coordinate projection injective
        ok = True
        for i in range(3):
            keep = [t for t in range(3) if t != i]
            proj = [tuple(w[t] for t in keep) for w in W]
            if len(set(proj)) != len(proj):
                ok = False
                break
        if not ok:
            continue
        length3_size4_repairable += 1
        audit = audit_code(W, lambda w: w, [frozenset({0}), frozenset({1}),
                                            frozenset({2})], 3)
        length3_size4_codes.append({
            "subset": list(subset),
            "codewords": [list(w) for w in W],
            "repairable": audit["repairable"],
            "Dep": audit["Dep"],
            "Dep_is_K3": audit["dep_is_complete"],
        })

    # --- all 2-codeword binary codes of length 3 ---
    length3_size2_codes = []
    for pair in combinations(words3, 2):
        W = [bits_of(w, 3) for w in pair]
        # single-erasure repair requires the two words to differ in all 3 coords
        if any(W[0][i] == W[1][i] for i in range(3)):
            continue
        audit = audit_code(W, lambda w: w, [frozenset({0}), frozenset({1}),
                                            frozenset({2})], 3)
        length3_size2_codes.append({
            "pair": list(pair),
            "codewords": [list(w) for w in W],
            "max_dep_degree": audit["max_dep_degree"],
            "Dep": audit["Dep"],
            "Dep_empty": audit["dep_empty"],
        })

    # --- all 2-codeword binary codes of length 2 ---
    words2 = list(range(4))
    length2_size2_codes = []
    for pair in combinations(words2, 2):
        W = [bits_of(w, 2) for w in pair]
        if any(W[0][i] == W[1][i] for i in range(2)):
            continue
        audit = audit_code(W, lambda w: w, [frozenset({0}), frozenset({1})], 2)
        length2_size2_codes.append({
            "pair": list(pair),
            "codewords": [list(w) for w in W],
            "Dep": audit["Dep"],
            "Dep_sizes": audit["Dep_sizes"],
            "max_dep_degree": audit["max_dep_degree"],
        })

    checks = {
        "length3_size4_total_70": length3_size4_total == 70,
        "length3_size4_repairable_exactly_2": length3_size4_repairable == 2,
        "all_repairable_size4_have_K3": all(c["Dep_is_K3"] for c in length3_size4_codes),
        "length3_size2_codes_4": len(length3_size2_codes) == 4,
        "all_length3_size2_Dep_empty": all(c["Dep_empty"] for c in length3_size2_codes),
        "length2_size2_codes_2": len(length2_size2_codes) == 2,
        "length2_max_dep_degree_1": all(c["max_dep_degree"] == 1
                                        for c in length2_size2_codes),
    }

    return {
        "length3_size4": {
            "total_subsets": length3_size4_total,
            "repairable_count": length3_size4_repairable,
            "codes": length3_size4_codes,
        },
        "length3_size2": {
            "count": len(length3_size2_codes),
            "codes": length3_size2_codes,
        },
        "length2_size2": {
            "count": len(length2_size2_codes),
            "codes": length2_size2_codes,
        },
        "checks": checks,
    }


# ===========================================================================
# C. Finite staged truncation: parity vs replica repairs
# ===========================================================================

def complete_parity(survivor):
    """Unique parity codeword in {(a,b,a^b)} extending a survivor with None."""
    for a in (0, 1):
        for b in (0, 1):
            w = parity_triple(a, b)
            if all(survivor[i] is None or w[i] == survivor[i] for i in range(3)):
                return w
    raise ValueError("no parity completion")


def complete_replica2(survivor):
    """Unique replica codeword (s,s,s) extending a survivor with None."""
    vals = [s for s in survivor if s is not None]
    if not vals:
        raise ValueError("no replica completion")
    if len(set(vals)) != 1:
        raise ValueError("inconsistent replica survivor")
    return (vals[0], vals[0], vals[0])


def audit_config_family(configs, obs, D_family, repair_fn, k):
    """Audit a family of k-block configurations under a damage family.

    Returns repairable flag, conflicts, Repair map on survivors, Dep graph.
    """
    survivors = {}
    repair = {}
    conflict = []
    for D in D_family:
        D = frozenset(D)
        per_D = {}
        for w in configs:
            u = tuple(None if i in D else w[i] for i in range(k))
            per_D.setdefault(u, []).append(w)
        survivors[D] = per_D
        for u, ws in per_D.items():
            types = {obs(w) for w in ws}
            if len(types) != 1:
                conflict.append({"D": sorted(D), "survivor": repr(u),
                                 "n_types": len(types)})
                continue
            rep = repair_fn(u)
            if obs(rep) != next(iter(types)):
                conflict.append({"D": sorted(D), "survivor": repr(u),
                                 "obs_restored": False})
                continue
            repair[u] = rep
    repairable = len(conflict) == 0
    dep = {i: set() for i in range(k)}
    if repairable:
        for i in range(k):
            for D in survivors:
                if i not in D:
                    continue
                for j in range(k):
                    if j in D or j == i:
                        continue
                    groups = {}
                    for u in survivors[D]:
                        key = tuple(u[t] for t in range(k)
                                    if t not in D and t != j)
                        groups.setdefault(key, []).append(u)
                    for us in groups.values():
                        vals = {repair[u][i] for u in us}
                        if len(vals) >= 2:
                            dep[i].add(j)
    return {
        "repairable": repairable,
        "conflicts": conflict,
        "n_survivors": len(repair),
        "Dep": {str(i): sorted(dep[i]) for i in range(k)},
        "Dep_sizes": {str(i): len(dep[i]) for i in range(k)},
        "dep_is_K3_within_stages": (
            sorted(dep[0]) == [1, 2] and sorted(dep[1]) == [0, 2] and
            sorted(dep[2]) == [0, 1] and sorted(dep[3]) == [4, 5] and
            sorted(dep[4]) == [3, 5] and sorted(dep[5]) == [3, 4]),
        "dep_empty": all(len(v) == 0 for v in dep.values()),
    }


def part_C(depth=4):
    # Full binary tree of depth 4; each stage adds two bits (stage 1: first
    # pair, stage 2: second pair). 16 leaves, 6 block roles, two triples.
    leaves = [format(i, "0%db" % depth) for i in range(2 ** depth)]
    k = 6
    # damage patterns: at most one erased block per 3-block triple
    choices = [None, 0, 1, 2]
    D_family = []
    for c1, c2 in product(choices, choices):
        D = set()
        if c1 is not None:
            D.add(c1)
        if c2 is not None:
            D.add(3 + c2)
        D_family.append(frozenset(D))

    # --- parity staged configuration family ---
    def parity_config(bits):
        return parity_triple(int(bits[0]), int(bits[1])) + \
               parity_triple(int(bits[2]), int(bits[3]))

    def obs_parity_config(w):
        # stage triples are parity blocks; recover pairs
        a1 = w[0]
        b1 = w[1]
        a2 = w[3]
        b2 = w[4]
        return "%d%d%d%d" % (a1, b1, a2, b2)

    def repair_parity_config(u):
        return complete_parity(u[0:3]) + complete_parity(u[3:6])

    configs_par = [parity_config(p) for p in leaves]
    obs_par = [obs_parity_config(w) for w in configs_par]
    assert len(set(obs_par)) == 16

    audit_par = audit_config_family(configs_par, obs_parity_config, D_family,
                                    repair_parity_config, k)

    # exhaustive campaign: each config x each damage -> repair equals pristine
    parity_campaign = {"total": 0, "exact_restore": 0, "obs_restored": 0}
    for w in configs_par:
        for D in D_family:
            u = tuple(None if i in D else w[i] for i in range(k))
            rep = repair_parity_config(u)
            parity_campaign["total"] += 1
            if rep == w:
                parity_campaign["exact_restore"] += 1
            if obs_parity_config(rep) == obs_parity_config(w):
                parity_campaign["obs_restored"] += 1

    # --- replica staged configuration family ---
    def replica_config(bits):
        s1 = 2 * int(bits[0]) + int(bits[1])
        s2 = 2 * int(bits[2]) + int(bits[3])
        return (s1, s1, s1, s2, s2, s2)

    def obs_replica_config(w):
        s1 = w[0]
        s2 = w[3]
        return "%d%d%d%d" % ((s1 >> 1) & 1, s1 & 1, (s2 >> 1) & 1, s2 & 1)

    def repair_replica_config(u):
        return complete_replica2(u[0:3]) + complete_replica2(u[3:6])

    configs_rep = [replica_config(p) for p in leaves]
    obs_rep = [obs_replica_config(w) for w in configs_rep]
    assert len(set(obs_rep)) == 16
    audit_rep = audit_config_family(configs_rep, obs_replica_config, D_family,
                                    repair_replica_config, k)
    replica_campaign = {"total": 0, "exact_restore": 0, "obs_restored": 0}
    for w in configs_rep:
        for D in D_family:
            u = tuple(None if i in D else w[i] for i in range(k))
            rep = repair_replica_config(u)
            replica_campaign["total"] += 1
            if rep == w:
                replica_campaign["exact_restore"] += 1
            if obs_replica_config(rep) == obs_replica_config(w):
                replica_campaign["obs_restored"] += 1

    checks = {
        "leaves_16": len(leaves) == 16,
        "damage_patterns_16": len(D_family) == 16,
        "same_observed_type_set": set(obs_par) == set(obs_rep) and len(set(obs_par)) == 16,
        "parity_repairable": audit_par["repairable"],
        "replica_repairable": audit_rep["repairable"],
        "parity_campaign_all_exact": parity_campaign["total"] == 16 * 16 ==
                                      parity_campaign["exact_restore"] ==
                                      parity_campaign["obs_restored"],
        "replica_campaign_all_exact": replica_campaign["total"] == 16 * 16 ==
                                      replica_campaign["exact_restore"] ==
                                      replica_campaign["obs_restored"],
        "parity_Dep_K3_within_stages": audit_par["dep_is_K3_within_stages"],
        "replica_Dep_empty": audit_rep["dep_empty"],
    }

    return {
        "tree_depth": depth,
        "leaves": len(leaves),
        "stages": 2,
        "block_roles": k,
        "damage_patterns": len(D_family),
        "parity": {
            "configs": [list(w) for w in configs_par],
            "observed_types": obs_par,
            "audit": audit_par,
            "campaign": parity_campaign,
        },
        "replica": {
            "configs": [list(w) for w in configs_rep],
            "observed_types": obs_rep,
            "audit": audit_rep,
            "campaign": replica_campaign,
        },
        "checks": checks,
    }


# ===========================================================================
# D. Joint-checksum padding J(x,theta)=(x,theta,h(x,theta))
# ===========================================================================

def has_separable_partition(old_det, fresh_det, ncoords):
    """Return list of subsets S of coordinates such that projection on S is
    a function of the old type alone and projection on the complement is a
    function of the fresh input alone (coordinate-separable presentation)."""
    found = []
    all_coords = set(range(ncoords))
    for r in range(ncoords + 1):
        for S in combinations(range(ncoords), r):
            S = set(S)
            C = all_coords - S
            if old_det(S) and fresh_det(C):
                found.append(sorted(S))
    return found


def part_D():
    X = [(a, b) for a in (0, 1) for b in (0, 1)]   # 4 old types
    THETA = (0, 1)
    pairs = [(x, t) for x in X for t in THETA]
    J = {(x, t): (x[0], x[1], t, (x[0] ^ x[1]) ^ t) for x, t in pairs}
    FB = {(x, t): (x[0], x[1], t) for x, t in pairs}   # spectator: old pair + fresh bit

    def proj(v, S):
        return tuple(v[i] for i in sorted(S))

    def old_det_J(S):
        for (x, t), (x2, t2) in product(pairs, pairs):
            if x == x2 and proj(J[(x, t)], S) != proj(J[(x2, t2)], S):
                return False
        return True

    def fresh_det_J(S):
        for (x, t), (x2, t2) in product(pairs, pairs):
            if t == t2 and proj(J[(x, t)], S) != proj(J[(x2, t2)], S):
                return False
        return True

    def old_det_FB(S):
        for (x, t), (x2, t2) in product(pairs, pairs):
            if x == x2 and proj(FB[(x, t)], S) != proj(FB[(x2, t2)], S):
                return False
        return True

    def fresh_det_FB(S):
        for (x, t), (x2, t2) in product(pairs, pairs):
            if t == t2 and proj(FB[(x, t)], S) != proj(FB[(x2, t2)], S):
                return False
        return True

    sep_J = has_separable_partition(old_det_J, fresh_det_J, 4)
    sep_FB = has_separable_partition(old_det_FB, fresh_det_FB, 3)

    # old/fresh coordinate classifications for the mixed coordinate 3 of J
    mixed_old = old_det_J({3})
    mixed_fresh = fresh_det_J({3})

    # injectivity and information preservation: |J image| = |X x Theta|
    J_vals = list(J.values())
    checks = {
        "J_injective": len(set(J_vals)) == len(X) * len(THETA) == 8,
        "J_image_size_8": len(set(J_vals)) == 8,
        "J_extends_old": all(J[(x, t)][0:2] == x for x in X for t in THETA),
        "J_carries_fresh": all(J[(x, t)][2] == t for x in X for t in THETA),
        "J_mixed_coord_depends_on_old": not mixed_old,
        "J_mixed_coord_depends_on_fresh": not mixed_fresh,
        "J_has_no_separable_partition": len(sep_J) == 0,
        "FB_has_one_separable_partition": sep_FB == [[0, 1]],
        "J_same_information_as_parent": len(set(J_vals)) == len(set(FB.values())) == 8,
    }

    return {
        "X_size": len(X),
        "theta_size": len(THETA),
        "J_table": [{"x": list(x), "theta": t, "J": list(J[(x, t)])}
                    for x, t in pairs],
        "mixed_coord": {
            "coord": 3,
            "old_determined": mixed_old,
            "fresh_determined": mixed_fresh,
        },
        "separable_partitions_J": sep_J,
        "separable_partitions_FB": sep_FB,
        "checks": checks,
    }


# ===========================================================================
# E. Task refinement preorder on chromatic complexes (W7-J testbed)
# ===========================================================================

def faces_of(simplex):
    s = tuple(sorted(simplex))
    return [tuple(sorted(c)) for k in range(1, len(s) + 1)
            for c in combinations(s, k)]


def closure(simplices):
    out = set()
    for s in simplices:
        for f in faces_of(s):
            out.add(f)
    return out


def maximal_simplices(K):
    K = set(K)
    return sorted([s for s in K
                   if not any(set(s) < set(t) for t in K)])


def vertex_set(K):
    return sorted({v for s in K for v in s})


def color_of(v):
    return v[0]


def chromatic_subdivision(max_simplices_input):
    K = closure(max_simplices_input)
    maxK = maximal_simplices(K)
    ch = set()
    for f in maxK:
        local = []
        for sub in faces_of(f):
            for v in sub:
                local.append((color_of(v), sub))
        for k in range(1, len(local) + 1):
            for subv in combinations(local, k):
                cols = [c for c, _ in subv]
                if len(set(cols)) < k:
                    continue
                taus = [tau for _, tau in subv]
                ok = True
                for a in range(len(taus)):
                    for b in range(a + 1, len(taus)):
                        if not (set(taus[a]) <= set(taus[b]) or
                                set(taus[b]) <= set(taus[a])):
                            ok = False
                            break
                    if not ok:
                        break
                if not ok:
                    continue
                cmap = {c: tau for c, tau in subv}
                for c, tau in subv:
                    tau_cols = [color_of(v) for v in tau]
                    for d in cols:
                        if d in tau_cols and not set(cmap[d]) <= set(tau):
                            ok = False
                            break
                    if not ok:
                        break
                if ok:
                    ch.add(tuple(sorted(subv)))
    return closure(ch)


def carrier_face(simplex_of_ch, I_closure):
    union = set()
    for c, tau in simplex_of_ch:
        union.update(tau)
    union = tuple(sorted(union))
    candidates = [f for f in I_closure if set(union) <= set(f)]
    candidates.sort(key=len)
    return candidates[0]


def search_carried_maps(P, I, O, delta, cap=200000):
    P_vertices = sorted([s[0] for s in P if len(s) == 1])
    P_max = maximal_simplices(P)
    O_vertices = sorted([s[0] for s in O if len(s) == 1])
    opts = []
    for v in P_vertices:
        c, tau = v
        D = delta(tau)
        cand = [w for w in O_vertices if color_of(w) == c and (w,) in D]
        opts.append(cand)
    total = 1
    for o in opts:
        total *= len(o)
    if total > cap:
        return {"total": total, "valid": None, "capped": True}
    valid = 0
    example = None
    for choices in product(*opts):
        m = dict(zip(P_vertices, choices))
        ok = True
        for rho in P_max:
            img = tuple(sorted(m[v] for v in rho))
            car = carrier_face(rho, I)
            if img not in delta(car):
                ok = False
                break
        if ok:
            valid += 1
            if example is None:
                example = {repr(v): list(m[v]) for v in P_vertices}
    return {"total": total, "valid": valid, "capped": False, "example": example}


def refinement_maps(O1, I, delta1, O2, delta2, cap=200000):
    """Colour-preserving simplicial maps f: O1 -> O2 with f(delta1(sigma)) subset
    delta2(sigma) for every input simplex sigma.  (Task refinement preorder.)"""
    V1 = sorted([s[0] for s in O1 if len(s) == 1])
    V2 = sorted([s[0] for s in O2 if len(s) == 1])
    O2_cl = closure(O2)
    opts = [[w for w in V2 if color_of(w) == color_of(v)] for v in V1]
    total = 1
    for o in opts:
        total *= len(o)
    if total > cap:
        return {"total": total, "valid": None, "capped": True}
    valid = 0
    examples = []
    for choices in product(*opts):
        f = dict(zip(V1, choices))
        ok = True
        # simplicial
        for s in O1:
            img = tuple(sorted(f[v] for v in s))
            if img not in O2_cl:
                ok = False
                break
        if not ok:
            continue
        # carried
        for sigma in I:
            for t in delta1(sigma):
                img = tuple(sorted(f[v] for v in t))
                if img not in delta2(sigma):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            valid += 1
            if len(examples) < 2:
                examples.append({repr(v): list(f[v]) for v in V1})
    return {"total": total, "valid": valid, "capped": False,
            "examples": examples}


def connected_components(K):
    V = vertex_set(K)
    parent = {v: v for v in V}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for s in K:
        if len(s) >= 2:
            for v in s[1:]:
                union(s[0], v)
    roots = {}
    for v in V:
        roots.setdefault(find(v), []).append(v)
    return list(roots.values())


def part_E():
    P, Q = 0, 1
    I_edges = [((P, 0), (Q, 0)), ((P, 0), (Q, 1)),
               ((P, 1), (Q, 0)), ((P, 1), (Q, 1))]
    I = closure(I_edges)
    Ch = chromatic_subdivision(I_edges)

    # ---- tasks on the 2-process binary input 4-cycle ----
    def task_consensus():
        O = closure([((P, 0), (Q, 0)), ((P, 1), (Q, 1))])

        def delta(sigma):
            vals = {v[1] for v in sigma}
            if len(sigma) == 1:
                return {sigma}
            if vals == {0}:
                return closure([((P, 0), (Q, 0))])
            if vals == {1}:
                return closure([((P, 1), (Q, 1))])
            return O
        return O, delta

    def task_quasi():
        O = closure([((P, 0), (Q, 0)), ((P, 1), (Q, 0)), ((P, 1), (Q, 1))])

        def delta(sigma):
            vals = {v[1] for v in sigma}
            if len(sigma) == 1:
                return {sigma}
            if vals == {0}:
                allowed = [((P, 0), (Q, 0))]
            elif vals == {1}:
                allowed = [((P, 1), (Q, 1))]
            else:
                allowed = [((P, 0), (Q, 0)), ((P, 1), (Q, 0)),
                           ((P, 1), (Q, 1))]
            out = set()
            for e in allowed:
                out.update(faces_of(e))
            return out
        return O, delta

    def task_const():
        O = closure([((P, 0), (Q, 0))])

        def delta(sigma):
            names = {v[0] for v in sigma}
            return {t for t in O if {v[0] for v in t} <= names}
        return O, delta

    O_cons, d_cons = task_consensus()
    O_quasi, d_quasi = task_quasi()
    O_const, d_const = task_const()

    cm = {}
    cm["consensus"] = search_carried_maps(Ch, I, O_cons, d_cons)
    cm["quasi"] = search_carried_maps(Ch, I, O_quasi, d_quasi)
    cm["const"] = search_carried_maps(Ch, I, O_const, d_const)

    # ---- refinement preorder among these tasks ----
    ref = {}
    ref["consensus_to_quasi"] = refinement_maps(O_cons, I, d_cons, O_quasi, d_quasi)
    ref["quasi_to_consensus"] = refinement_maps(O_quasi, I, d_quasi, O_cons, d_cons)
    ref["quasi_to_const"] = refinement_maps(O_quasi, I, d_quasi, O_const, d_const)
    ref["const_to_quasi"] = refinement_maps(O_const, I, d_const, O_quasi, d_quasi)

    # ---- W7-J same-full-edge tasks A/B on the fixed mixed edge ----
    edge = ((P, 0), (Q, 1))
    I_edge = closure([edge])
    O_AB = closure([((P, 0), (Q, 0)), ((P, 1), (Q, 1))])

    def delta_A(sigma):
        if len(sigma) == 1:
            return {sigma}
        return O_AB

    def delta_B(sigma):
        if len(sigma) == 1:
            if sigma[0] == (P, 0):
                return {((P, 0),)}
            return {((Q, 0),)}
        return O_AB

    Ch_edge = chromatic_subdivision([edge])
    cm_AB = {
        "A": search_carried_maps(Ch_edge, I_edge, O_AB, delta_A),
        "B": search_carried_maps(Ch_edge, I_edge, O_AB, delta_B),
    }
    ref_AB = {
        "A_to_B": refinement_maps(O_AB, I_edge, delta_A, O_AB, delta_B),
        "B_to_A": refinement_maps(O_AB, I_edge, delta_B, O_AB, delta_A),
    }

    checks = {
        "Ch_C4_vertices_12": len(vertex_set(Ch)) == 12,
        "Ch_C4_edges_12": len([s for s in Ch if len(s) == 2]) == 12,
        "O_cons_2_components": len(connected_components(O_cons)) == 2,
        "O_quasi_1_component": len(connected_components(O_quasi)) == 1,
        "O_const_1_component": len(connected_components(O_const)) == 1,
        "consensus_0_carried": cm["consensus"]["valid"] == 0,
        "quasi_3_carried": cm["quasi"]["valid"] == 3,
        "const_1_carried": cm["const"]["valid"] == 1,
        "consensus_refines_quasi": ref["consensus_to_quasi"]["valid"] >= 1,
        "quasi_not_refines_consensus": ref["quasi_to_consensus"]["valid"] == 0,
        "quasi_refines_const": ref["quasi_to_const"]["valid"] >= 1,
        "const_not_refines_quasi": ref["const_to_quasi"]["valid"] == 0,
        "AB_A_0_carried": cm_AB["A"]["valid"] == 0,
        "AB_B_1_carried": cm_AB["B"]["valid"] == 1,
        "AB_strict_A_to_B": (
            ref_AB["A_to_B"]["valid"] == 1 and
            ref_AB["B_to_A"]["valid"] == 0),
    }

    return {
        "Ch_C4": {
            "vertices": len(vertex_set(Ch)),
            "edges": len([s for s in Ch if len(s) == 2]),
        },
        "output_complexes": {
            "consensus_components": len(connected_components(O_cons)),
            "quasi_components": len(connected_components(O_quasi)),
            "const_components": len(connected_components(O_const)),
        },
        "carried_maps": cm,
        "refinement": ref,
        "tasks_AB": {
            "carried_maps": cm_AB,
            "refinement": ref_AB,
        },
        "checks": checks,
    }


# ===========================================================================
# Main
# ===========================================================================

def main():
    out = {
        "lane": "W8-A",
        "description": "constructional dependence / second relation finite checks",
    }
    out["part_A_repair_dependence"] = part_A()
    out["part_B_rigidity"] = part_B()
    out["part_C_staged_truncation"] = part_C()
    out["part_D_padding"] = part_D()
    out["part_E_task_refinement"] = part_E()

    all_checks = {}
    for name, part in [
        ("part_A_repair_dependence", out["part_A_repair_dependence"]),
        ("part_B_rigidity", out["part_B_rigidity"]),
        ("part_C_staged_truncation", out["part_C_staged_truncation"]),
        ("part_D_padding", out["part_D_padding"]),
        ("part_E_task_refinement", out["part_E_task_refinement"]),
    ]:
        for k, v in part["checks"].items():
            all_checks[name + ":" + k] = bool(v)
    out["checks"] = all_checks
    out["all_checks_pass"] = all(all_checks.values())
    out["n_checks"] = len(all_checks)
    out["n_failed"] = sum(1 for v in all_checks.values() if not v)

    path = sys.argv[1] if len(sys.argv) > 1 else "results.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, sort_keys=True)
        f.write("\n")

    for k, v in all_checks.items():
        if not v:
            print("FAIL:", k)
    print("checks: %d/%d" % (out["n_checks"] - out["n_failed"], out["n_checks"]))
    print("wrote", path)
    return 0 if out["all_checks_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
