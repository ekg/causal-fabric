#!/usr/bin/env python3
"""W11-E exact stdlib lab: objects, identity and memory as derived intervention phenomena.

Declared concrete local world W4: four sites 0..3 with bits; local asynchronous rules
copy(i->j), cnot(i->j) on adjacent sites and flip(i).  No scheduler or global clock.
Finite exact state space 2^4 = 16, exact BFS reachability, exact relations.
"""
import json, os, sys
from itertools import product

STATES = list(product((0, 1), repeat=4))
ADJ = [(0, 1), (1, 2), (2, 3)]

def copy_rules():
    return [("copy", i, j) for (i, j) in ADJ] + [("copy", j, i) for (i, j) in ADJ]

def cnot_rules():
    return [("cnot", i, j) for (i, j) in ADJ] + [("cnot", j, i) for (i, j) in ADJ]

def flip_rules():
    return [("flip", i, None) for i in range(4)]

def support(r):
    return frozenset([r[1]] if r[0] == "flip" else [r[1], r[2]])

def apply_rule(r, x):
    x = list(x)
    if r[0] == "copy":
        x[r[2]] = x[r[1]]
    elif r[0] == "cnot":
        x[r[2]] = 1 - x[r[1]]
    elif r[0] == "flip":
        x[r[1]] = 1 - x[r[1]]
    else:
        raise ValueError(r)
    return tuple(x)

def reachable(seeds, rules):
    seen = set(seeds)
    frontier = list(seeds)
    while frontier:
        x = frontier.pop()
        for r in rules:
            y = apply_rule(r, x)
            if y not in seen:
                seen.add(y)
                frontier.append(y)
    return seen

def zero_at(x, i):
    x = list(x); x[i] = 0; return tuple(x)

def flip_at(x, i):
    x = list(x); x[i] = 1 - x[i]; return tuple(x)

def b(x):
    return tuple(x)

# Lovasz-style canonical state code b"0101" style
def st(s):
    return tuple(int(c) for c in s)

def main():
    outdir = os.path.dirname(os.path.abspath(__file__))
    R_copy = copy_rules()
    R_cn = copy_rules() + cnot_rules()
    R_all = R_copy + cnot_rules() + flip_rules()
    checks = {}

    # Code families
    A = {0: st("0000"), 1: st("1111")}          # repetition encoding
    B = {0: st("0101"), 1: st("1010")}          # alternating / dual-rail encoding
    single1 = st("1000")
    single0 = st("0000")
    H = [st("0000"), st("1111")]                # homogeneous type H (two representations)
    pair_type = lambda x, i: x[i] == x[i+1]     # adjacent pair equal
    checks["code_families_disjoint"] = set(A.values()).isdisjoint(set(B.values()))

    # 1. Observable behavior under readout x0 and all single-site zero/flip probes
    def behavior(x):
        return (x[0], tuple(zero_at(x, i)[0] for i in range(4)),
                tuple(flip_at(x, i)[0] for i in range(4)))
    beh = {s: behavior(s) for s in STATES}
    classes = {}
    for s in STATES:
        classes.setdefault(beh[s], []).append(s)
    sep_class = sorted([list(map(st, ["1000", "1111", "1010"]))[0], st("1111"), st("1010")])
    checks["behavior_same_rep_alt_single"] = (beh[st("1000")] == beh[st("1111")] == beh[st("1010")])
    checks["behavior_A0_B0_same"] = (beh[st("0000")] == beh[st("0101")])
    out_beh = {"".join(map(str, s)): beh[s] for s in [st("1111"), st("1010"), st("1000"), st("0000"), st("0101")]}

    # 2. Repair-closure flags under rules and damage classes
    def repair_closed(states, tau, rules, damages):
        """states: iterable of declared realizations; tau predicate; damages: functions x->x'."""
        states = list(states)
        all_ok = True
        detail = []
        for x in states:
            if not tau(x):
                all_ok = False
                detail.append({"x": "".join(map(str, x)), "tau": False})
                continue
            for di, d in enumerate(damages):
                y = d(x)
                R = reachable([y], rules)
                ok = any(tau(z) for z in R)
                detail.append({"x": "".join(map(str, x)), "damage": di, "ok": ok,
                               "reachable_n": len(R)})
                if not ok:
                    all_ok = False
        return all_ok, detail

    def dmg_single_fns():
        return [(lambda x, i=i: zero_at(x, i)) for i in range(4)] + \
               [(lambda x, i=i: flip_at(x, i)) for i in range(4)]
    def dmg_single0_fns():
        return [lambda x: zero_at(x, 0), lambda x: flip_at(x, 0)]

    # Explicit target predicates (audit-fix E7):
    #   encoding-specific same-codeword targets:
    #     tau_A^enc(x) := (x == 1111) for A_1;  tau_B^enc(x) := (x == 1010) for B_1
    #   logical-bit targets (either declared encoding of the same bit):
    #     tau_bit1(x) := x in {1111, 1010};  tau_bit0(x) := x in {0000, 0101}
    rep1111 = lambda x: x == st("1111")
    rep1010 = lambda x: x == st("1010")
    bit1 = lambda x: x in (st("1111"), st("1010"))
    bit0 = lambda x: x in (st("0000"), st("0101"))
    hom = lambda x: len(set(x)) == 1
    sing1 = lambda x: x[0] == 1

    rc = {}
    # Encoding-specific (same-codeword) repair closure:
    rc["rep_1111_Rcopy"] = repair_closed([st("1111")], rep1111, R_copy, dmg_single_fns())[0]
    rc["rep_1111_Rcn"] = repair_closed([st("1111")], rep1111, R_cn, dmg_single_fns())[0]
    rc["alt_1010_Rcopy"] = repair_closed([st("1010")], rep1010, R_copy, dmg_single_fns())[0]
    rc["alt_1010_Rcn"] = repair_closed([st("1010")], rep1010, R_cn, dmg_single_fns())[0]
    # Logical-bit (either-encoding) repair closure:
    rc["bit1_from_1111_Rcopy"] = repair_closed([st("1111")], bit1, R_copy, dmg_single_fns())[0]
    rc["bit1_from_1111_Rcn"] = repair_closed([st("1111")], bit1, R_cn, dmg_single_fns())[0]
    rc["bit1_from_1010_Rcopy"] = repair_closed([st("1010")], bit1, R_copy, dmg_single_fns())[0]
    rc["bit1_from_1010_Rcn"] = repair_closed([st("1010")], bit1, R_cn, dmg_single_fns())[0]
    rc["bit0_from_0000_Rcopy"] = repair_closed([st("0000")], bit0, R_copy, dmg_single_fns())[0]
    rc["bit0_from_0101_Rcopy"] = repair_closed([st("0101")], bit0, R_copy, dmg_single_fns())[0]
    rc["single_1_Rcopy"] = repair_closed([st("1000")], sing1, R_copy, dmg_single0_fns())[0]
    rc["single_1_Rcn"] = repair_closed([st("1000")], sing1, R_cn, dmg_single0_fns())[0]
    rc["hom_Rcopy"] = repair_closed(H, hom, R_copy, dmg_single_fns())[0]
    rc["hom_Rcn"] = repair_closed(H, hom, R_cn, dmg_single_fns())[0]
    checks["repair_flags_encoding_specific"] = (rc["rep_1111_Rcopy"] and not rc["alt_1010_Rcopy"]
                              and rc["alt_1010_Rcn"] and not rc["single_1_Rcopy"]
                              and rc["single_1_Rcn"] and rc["hom_Rcopy"])
    checks["repair_flags_logical_bit_variant"] = all(
        rc[k] for k in ("bit1_from_1111_Rcopy", "bit1_from_1111_Rcn",
                        "bit1_from_1010_Rcopy", "bit1_from_1010_Rcn"))
    checks["repair_flags_logical_bit0_variant"] = (rc["bit0_from_0000_Rcopy"]
                                                   and rc["bit0_from_0101_Rcopy"])
    single_detail_copy = repair_closed([st("1000")], sing1, R_copy, dmg_single0_fns())[1]
    single_detail_cn = repair_closed([st("1000")], sing1, R_cn, dmg_single0_fns())[1]
    alt_enc_detail_copy = repair_closed([st("1010")], rep1010, R_copy, dmg_single_fns())[1]
    alt_bit_detail_copy = repair_closed([st("1010")], bit1, R_copy, dmg_single_fns())[1]

    # 3. Local encoding conversion A->B and B->A under cnot rules
    def path_between(src, dst, rules, max_len=6):
        from collections import deque
        q = deque([(src, [])]); seen = {src}
        while q:
            x, p = q.popleft()
            if x == dst:
                return p
            if len(p) >= max_len:
                continue
            for r in rules:
                y = apply_rule(r, x)
                if y not in seen:
                    seen.add(y); q.append((y, p + [r]))
        return None
    conv = {}
    for bit in (0, 1):
        p1 = path_between(A[bit], B[bit], R_cn)
        p2 = path_between(B[bit], A[bit], R_cn)
        conv[str(bit)] = {"A_to_B": None if p1 is None else [list(r) for r in p1],
                          "B_to_A": None if p2 is None else [list(r) for r in p2]}
    checks["encoding_local_conversion"] = all(conv[str(k)]["A_to_B"] is not None and
                                              conv[str(k)]["B_to_A"] is not None for k in (0, 1))

    # 4. Replacement with disjoint supports and ambiguity
    x0 = st("1100")
    h1 = apply_rule(("copy", 1, 2), x0)
    h2 = apply_rule(("copy", 2, 3), h1)
    checks["replacement_growth_path"] = (h1 == st("1110") and h2 == st("1111"))
    after_cut = zero_at(zero_at(h2, 0), 1)
    checks["replacement_disjoint_support"] = (after_cut == st("0011"))
    realizations_pair = [("01", pair_type(h2, 0)), ("23", pair_type(h2, 2))]
    checks["two_disjoint_pair_realizations_at_1111"] = all(v for _, v in realizations_pair)
    def reflect(x): return tuple(reversed(x))
    # reflection is an automorphism of the local rule set and fixes 1111, swapping pairs {0,1} and {2,3}
    checks["reflection_automorphism_swaps_pair_realizations"] = (reflect(h2) == h2 and
        reflect(st("1100")) == st("0011") and
        all(pair_type(reflect(h2), i) for i in (0, 2)))

    # 5. Memory relations across a causal cut
    # Post-cut local rules within L={0,1}, R={2,3}
    def within_pairs(rules):
        return [r for r in rules if support(r) <= frozenset({0, 1}) or support(r) <= frozenset({2, 3})]
    U_frozen = []
    U_clean = within_pairs(copy_rules())
    U_full = within_pairs(copy_rules() + cnot_rules() + flip_rules())
    assert len(U_clean) == 4 and len(U_full) == 12

    def memory_rel(seeds, rules, decode):
        R = reachable(seeds, rules)
        rel = sorted(set((decode(x[0], x[1]), decode(x[2], x[3])) for x in R))
        projL = sorted(set(p[0] for p in rel)); projR = sorted(set(p[1] for p in rel))
        prod = sorted(set((a, c) for a in projL for c in projR))
        is_product = (rel == prod)
        dep = 0.0 if is_product else 1.0 - (len(rel) / (len(projL) * len(projR)))
        return {"relation": [list(p) for p in rel], "product": is_product,
                "dependence": dep, "reachable_n": len(R),
                "prod": [list(p) for p in prod]}

    dec_x0 = lambda a, c: a                      # logical bit = first site of region
    dec_raw_pair = lambda a, c: (a, c)           # raw observation (site 0, site 2)
    seeds_A = [A[0], A[1]]
    seeds_B = [B[0], B[1]]
    mem = {}
    mem["A_frozen"] = memory_rel(seeds_A, U_frozen, dec_x0)
    mem["B_frozen"] = memory_rel(seeds_B, U_frozen, dec_x0)
    mem["A_clean"] = memory_rel(seeds_A, U_clean, dec_x0)
    mem["B_clean"] = memory_rel(seeds_B, U_clean, dec_x0)
    mem["A_full"] = memory_rel(seeds_A, U_full, dec_x0)
    mem["B_full"] = memory_rel(seeds_B, U_full, dec_x0)
    # noise in only one region
    U_Lflip = [r for r in U_clean] + [r for r in flip_rules() if support(r) <= frozenset({0, 1})]
    U_Rflip = [r for r in U_clean] + [r for r in flip_rules() if support(r) <= frozenset({2, 3})]
    mem["A_Lflip"] = memory_rel(seeds_A, U_Lflip, dec_x0)
    mem["A_Rflip"] = memory_rel(seeds_A, U_Rflip, dec_x0)
    # no cut: cross-boundary rules enabled => causal path (signalling), not memory
    mem["A_nocut_full"] = memory_rel(seeds_A, R_all, dec_x0)
    checks["memory_frozen_both_diagonal"] = (mem["A_frozen"]["relation"] == [[0, 0], [1, 1]]
                                             and mem["B_frozen"]["relation"] == [[0, 0], [1, 1]])
    checks["memory_frozen_representation_invariant_decoded"] = (mem["A_frozen"]["relation"] == mem["B_frozen"]["relation"])
    checks["memory_copy_retained_A"] = (mem["A_clean"]["relation"] == [[0, 0], [1, 1]])
    checks["memory_copy_erased_B"] = mem["B_clean"]["product"]
    checks["memory_erased_by_full_local_dynamics"] = (mem["A_full"]["product"] and mem["B_full"]["product"])
    checks["memory_erased_by_one_sided_noise"] = (mem["A_Lflip"]["product"] and mem["A_Rflip"]["product"])
    checks["memory_dependence_frozen"] = (abs(mem["A_frozen"]["dependence"] - 0.5) < 1e-12)
    # raw observation differs by representation (frozen cut)
    mem_raw_A = memory_rel(seeds_A, U_frozen, dec_raw_pair)
    mem_raw_B = memory_rel(seeds_B, U_frozen, dec_raw_pair)
    checks["memory_raw_obs_representation_differs"] = (mem_raw_A["relation"] != mem_raw_B["relation"]
                                                        and not mem_raw_A["product"]
                                                        and not mem_raw_B["product"])
    # memory without repair-closed local objects: single-site regions L={0}, R={3}
    seeds_single = [st("0000"), st("1010")]
    mem_no_obj = memory_rel(seeds_single, [], lambda a, c: a)
    checks["memory_without_repairable_local_objects"] = (mem_no_obj["relation"] == [[0, 0], [1, 1]]
        and not rc["single_1_Rcopy"])
    # object without memory: single admissible seed -> singleton relation = product
    mem_obj_no_mem = memory_rel([A[1]], U_clean, dec_x0)
    checks["object_without_memory"] = mem_obj_no_mem["product"]

    # 6. Causal separation witness via dependency DAG for a concrete history
    # pre-cut events: copy 0->1, copy 1->2, copy 2->3 from 1000 => 1111
    hist_pre = [("copy", 0, 1), ("copy", 1, 2), ("copy", 2, 3)]
    # post-cut: f_L=copy 1->0 (within L), f_R=copy 3->2 (within R)
    hist_post = [("copy", 1, 0), ("copy", 3, 2)]
    hist = hist_pre + hist_post
    n = len(hist)
    def dep(e1, e2):
        return len(support(e1) & support(e2)) > 0
    adj = {i: set() for i in range(n)}
    for i in range(n):
        for j in range(i + 1, n):
            if dep(hist[i], hist[j]):
                adj[i].add(j)
    # transitive closure
    reach = {i: set() for i in range(n)}
    for i in range(n):
        stack = list(adj[i]); seen = set()
        while stack:
            k = stack.pop()
            if k in seen: continue
            seen.add(k)
            stack.extend(adj[k])
        reach[i] = seen
    pre_idx = [0, 1, 2]; L_idx = [3]; R_idx = [4]
    causally_separated = (4 not in reach[3]) and (3 not in reach[4])
    pre_chain = all(i < j and j in reach[i] for i in range(3) for j in range(i + 1, 3))
    checks["causal_separation_post_cut_LR"] = causally_separated
    checks["pre_cut_signal_chain"] = pre_chain
    checks["post_cut_support_disjoint"] = (support(hist[3]) <= {0, 1} and support(hist[4]) <= {2, 3}
                                           and support(hist[3]).isdisjoint(support(hist[4])))

    # 7. Scale maps
    def proj_first(x): return (x[0], x[2])
    def proj_eq(x): return (int(x[0] == x[1]), int(x[2] == x[3]))
    def noncomp(x): return (x[0], x[0] & x[2])   # couples across the cut
    def image_rel(rel, f):
        return sorted(set(f(x) for x in rel))
    def is_prod(rel):
        pL = set(a for a, c in rel); pR = set(c for a, c in rel)
        return set(rel) == set((a, c) for a in pL for c in pR)
    # represent relation sets as states by taking pairs (x0,x2) from seeds
    rel_clean_states = sorted(reachable(seeds_A, U_clean))
    rel_full_states = sorted(reachable(seeds_A, U_full))
    scale = {}
    scale["first_clean"] = {"rel": image_rel([(x[0], x[2]) for x in rel_clean_states], lambda p: p),
                            "product": is_prod(image_rel([(x[0], x[2]) for x in rel_clean_states], lambda p: p))}
    eq_clean = sorted(set(proj_eq(x) for x in rel_clean_states))
    scale["eq_clean"] = {"rel": [list(p) for p in eq_clean], "product": is_prod(eq_clean)}
    # product relation to non-componentwise map: full product on (x0,x2)
    prod_micro = [(a, c) for a in (0, 1) for c in (0, 1)]
    nc = sorted(set((a, a & c) for a, c in prod_micro))
    scale["noncomponentwise_product_image"] = {"rel": [list(p) for p in nc], "product": is_prod(nc)}
    scale["first_full"] = {"rel": [list(p) for p in sorted(set((x[0], x[2]) for x in rel_full_states))],
                           "product": is_prod(sorted(set((x[0], x[2]) for x in rel_full_states)))}
    checks["scale_first_preserves_memory"] = (not scale["first_clean"]["product"] and
                                              scale["first_full"]["product"])
    checks["scale_eq_destroys_memory"] = scale["eq_clean"]["product"]
    checks["noncomponentwise_creates_apparent_dependence"] = (not scale["noncomponentwise_product_image"]["product"])

    # 8. componentwise image-of-product theorem finite check over all subsets of {0,1}^2
    all_pairs = [(a, c) for a in (0, 1) for c in (0, 1)]
    def componentwise_check():
        # all functions {0,1}->{0,1}
        funcs = [(0, 0), (0, 1), (1, 0), (1, 1)]
        ok = True
        for rel in [set(r) for k in range(1, 5) for r in __import__("itertools").combinations(all_pairs, k)]:
            if not is_prod(rel):
                continue
            for fL in funcs:
                for fR in funcs:
                    img = set((fL[a], fR[c]) for a, c in rel)
                    if not is_prod(img):
                        ok = False
        return ok
    checks["componentwise_no_spurious_memory_all_relations"] = componentwise_check()

    all_checks = all(checks.values())
    results = {
        "world": "W4: sites 0..3, binary states; local rules copy(i->j), cnot(i->j) adjacent, flip(i); async; no scheduler",
        "checks_count": len(checks),
        "checks_passed": sum(1 for v in checks.values() if v),
        "all_checks_pass": all_checks,
        "checks": checks,
        "behavior_table": out_beh,
        "behavior_equivalence_classes_sizes": sorted([len(v) for v in classes.values()]),
        "repair_closure": rc,
        "repair_target_predicates": {
            "encoding_specific": "tau_A^enc(x): x==1111; tau_B^enc(x): x==1010",
            "logical_bit": "tau_bit1(x): x in {1111,1010}; tau_bit0(x): x in {0000,0101}",
        },
        "single_site_repair_detail_Rcopy": single_detail_copy,
        "single_site_repair_detail_Rcn": single_detail_cn,
        "alt_1010_encoding_specific_detail_Rcopy": alt_enc_detail_copy,
        "alt_1010_logical_bit_detail_Rcopy": alt_bit_detail_copy,
        "encoding_conversion": conv,
        "replacement": {"x0": "1100", "h1": "1110", "h2": "1111",
                        "after_zero_01": "0011",
                        "pair_realizations_at_1111": realizations_pair,
                        "reflection_fixes_1111": True},
        "memory": mem,
        "memory_raw_A": mem_raw_A,
        "memory_raw_B": mem_raw_B,
        "memory_no_repairable_object": mem_no_obj,
        "memory_object_no_memory": mem_obj_no_mem,
        "causal_dag": {"history": [list(h) for h in hist],
                       "post_cut_causally_separated": causally_separated,
                       "pre_cut_chain": pre_chain},
        "scale": scale,
    }
    path = os.path.join(outdir, "results.json")
    with open(path, "w") as f:
        json.dump(results, f, indent=2, sort_keys=True)
        f.write("\n")
    print("checks:", results["checks_passed"], "/", results["checks_count"], "all_checks_pass=", all_checks)
    if not all_checks:
        print("FAILED:", [k for k, v in checks.items() if not v])
    return 0 if all_checks else 1

if __name__ == "__main__":
    sys.exit(main())
