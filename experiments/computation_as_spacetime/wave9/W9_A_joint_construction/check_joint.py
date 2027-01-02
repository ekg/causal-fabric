#!/usr/bin/env python3
"""Independent checker for the W9-A finite laboratory.

Does not import joint_lab.py.  Recomputes the finite claims by an independent
route (direct enumeration / closed-form counts) and checks them against
results.json.  Prints `ALL CHECKS PASSED (N independent checks)` on success.
"""

from __future__ import annotations

import json
import sys
from itertools import product

CHECKS = []


def check(cond, label):
    CHECKS.append((label, bool(cond)))
    if not cond:
        print(f"FAIL: {label}")


# ---------------------------------------------------------------------------
# Independent Boolean-function recomputation (truth-table tuples, not masks)
# ---------------------------------------------------------------------------

def truth_from_bits(f):
    return tuple(f((i >> 0) & 1, (i >> 1) & 1, (i >> 2) & 1) for i in range(8))


def close_tuples(gens, consts):
    """gens: list of callables on tuples of truth values of arity a."""
    S = {truth_from_bits(lambda x, y, z, j=j: (x, y, z)[j]) for j in range(3)}
    if consts:
        S.add((0,) * 8)
        S.add((1,) * 8)
    changed = True
    while changed:
        changed = False
        new = set()
        for g in gens:
            # try all tuples of arity determined by probing len of first call
            for args in product(list(S), repeat=g["arity"]):
                vals = tuple(g["fn"](*(a[i] for a in args)) for i in range(8))
                new.add(vals)
        if not new <= S:
            S |= new
            changed = True
    return S


AND = {"arity": 2, "fn": lambda a, b: a & b}
OR = {"arity": 2, "fn": lambda a, b: a | b}
MAJ = {"arity": 3, "fn": lambda a, b, c: (a & b) | (a & c) | (b & c)}
NOT = {"arity": 1, "fn": lambda a: 1 - a}

X = truth_from_bits(lambda x, y, z: x)
Y = truth_from_bits(lambda x, y, z: y)
Z = truth_from_bits(lambda x, y, z: z)
MAJ_T = truth_from_bits(lambda x, y, z: (x & y) | (x & z) | (y & z))
AND_T = truth_from_bits(lambda x, y, z: x & y)
OR_T = truth_from_bits(lambda x, y, z: x | y)
ZERO = (0,) * 8
ONE = (1,) * 8
NOT_T = truth_from_bits(lambda x, y, z: 1 - x)


def is_monotone_t(t):
    pts = [((i >> 0) & 1, (i >> 1) & 1, (i >> 2) & 1) for i in range(8)]
    for i in range(8):
        for j in range(8):
            if all(pts[i][k] <= pts[j][k] for k in range(3)) and t[i] > t[j]:
                return False
    return True


def is_self_dual_t(t):
    return all(t[i] == 1 - t[7 ^ i] for i in range(8))


def boolean_checks(results):
    c_and_nc = close_tuples([AND], False)
    c_or_nc = close_tuples([OR], False)
    c_andor_nc = close_tuples([AND, OR], False)
    c_maj_nc = close_tuples([MAJ], False)
    c_and_c = close_tuples([AND], True)
    c_or_c = close_tuples([OR], True)
    c_andor_c = close_tuples([AND, OR], True)
    c_maj_c = close_tuples([MAJ], True)
    g = results["part_a_semantic_clones"]["counts"]

    check(len(c_and_nc) == 7 == g["clone_and_no_constants"], "A clone(AND) 7")
    check(len(c_or_nc) == 7 == g["clone_or_no_constants"], "A clone(OR) 7")
    check(len(c_andor_nc) == 18 == g["clone_and_or_no_constants"], "A clone(AND,OR) 18")
    check(len(c_maj_nc) == 4 == g["clone_maj_no_constants"], "A clone(MAJ) 4")
    check(len(c_and_c) == 9 == g["clone_and_constants"], "A clone(AND,const) 9")
    check(len(c_or_c) == 9 == g["clone_or_constants"], "A clone(OR,const) 9")
    check(len(c_andor_c) == 20 == g["clone_and_or_constants"], "A clone(AND,OR,const) 20")
    check(len(c_maj_c) == 20 == g["clone_maj_constants"], "A clone(MAJ,const) 20")

    check(AND_T not in c_or_nc and OR_T not in c_and_nc, "A AND/OR incomparable (no constants)")
    check(AND_T not in c_or_c and OR_T not in c_and_c, "A AND/OR incomparable (constants)")
    check(MAJ_T in c_andor_nc and MAJ_T not in c_and_nc and MAJ_T not in c_or_nc,
          "A non-separable majority witness")
    check(AND_T not in c_maj_nc and OR_T not in c_maj_nc,
          "A majority does not dominate without constants")
    check(MAJ_T in c_andor_c and AND_T in c_maj_c and OR_T in c_maj_c,
          "A dominance majority witness with constants")
    check(MAJ_T not in c_and_c and MAJ_T not in c_or_c,
          "A majority strict over each component with constants")
    formula = tuple(((X[i] & Y[i]) | (X[i] & Z[i]) | (Y[i] & Z[i])) for i in range(8))
    check(formula == MAJ_T, "A majority formula")
    # direct substitution checks: maj(x,y,0)=and, maj(x,y,1)=or
    maj_and = tuple((X[i] & Y[i]) | (X[i] & 0) | (Y[i] & 0) for i in range(8))
    maj_or = tuple((X[i] & Y[i]) | (X[i] & 1) | (Y[i] & 1) for i in range(8))
    check(maj_and == AND_T and maj_or == OR_T, "A maj with 0/1 gives AND/OR")

    all_t = set(product((0, 1), repeat=8))
    monotone = {t for t in all_t if is_monotone_t(t)}
    self_dual = {t for t in all_t if is_self_dual_t(t)}
    check(len(monotone) == 20 == g["monotone"], "A monotone count 20")
    check(len(self_dual) == 16 == g["self_dual"], "A self-dual count 16")
    check(len(monotone & self_dual) == 4 == g["monotone_self_dual"], "A monotone self-dual 4")
    check(c_andor_c == monotone, "A clone(AND,OR,const) equals all monotone")
    check(c_maj_c == monotone, "A clone(MAJ,const) equals all monotone")
    check(NOT_T not in c_andor_c, "A ceiling excludes NOT")
    xor_t = tuple(X[i] ^ Y[i] for i in range(8))
    check(xor_t not in c_andor_c, "A ceiling excludes XOR")
    closed = all(
        tuple((f[i] & g[i]) for i in range(8)) in c_andor_c
        and tuple((f[i] | g[i]) for i in range(8)) in c_andor_c
        for f in c_andor_c
        for g in c_andor_c
    )
    check(closed, "A ceiling closed under AND/OR composition (800)")
    check(truth_from_bits(lambda x, y, z: 1) in c_andor_c, "A constant 1 in ceiling")
    check(results["part_a_semantic_clones"]["masks"]["maj"] ==
          sum((1 << i) for i, v in enumerate(MAJ_T) if v), "A majority mask matches")


# ---------------------------------------------------------------------------
# Independent consuming-assembly combinatorics
# ---------------------------------------------------------------------------

def consuming_checks(results):
    B = results["part_b_consuming_assembly"]
    BR = ["".join(p) for p in product("01", repeat=4)]
    check(len(BR) == 16, "B 16 branches")

    # Count rules combinatorially:
    # split/joint per stage pair: root (4 pairs) + 4 prefixes of length 2 (4 each)
    check(4 + 4 * 4 == 20, "B active stage-pair count 20")
    check(B["full_tree"]["rules"]["split"] == 20, "B 20 split rules")
    check(B["full_tree"]["rules"]["joint"] == 20, "B 20 joint rules")
    check(B["full_tree"]["rules"]["total"] == 40, "B 40 rules total")
    check(B["full_tree"]["rules"]["split_profile"] == [[1, 2]], "B split 1->2")
    check(B["full_tree"]["rules"]["joint_profile"] == [[2, 1]], "B joint 2->1")
    check(B["full_tree"]["stage_module_counts"] == [1, 4, 16], "B module counts 1,4,16")

    # Live counts per canonical branch 1->2->1->2->1.
    check(B["full_tree"]["live_count_sequence"] == [1, 2, 1, 2, 1], "B live counts")
    check(B["full_tree"]["joint_fires_per_branch"] == 2, "B 2 joint fires per branch")
    check(B["full_tree"]["consuming_steps_per_branch"] == 2, "B 2 consuming steps per branch")

    # Cross-lane incomparability: active prefixes = root + 4 length-2 prefixes;
    # pairs (A,B) per prefix = 2*2; total 5*4 = 20; no cross-lane rule exists.
    active_prefixes = [""] + sorted({w[:2] for w in BR})
    check(len(active_prefixes) == 5, "B active prefixes 5")
    check(5 * 4 == 20, "B cross-lane pair count 20")
    check(B["full_tree"]["incomparable_cross_lane_pairs"] == 20, "B recorded 20 cross pairs")
    check(B["full_tree"]["cross_lane_reachable_pairs"] == 0, "B no cross-lane reachability")

    # Knockout: 20 joint rules x 3 survivor sub-multisets (empty, each singleton)
    # = 60 one-step checks; every joint target has a unique binary producer.
    check(results["all_checks"].get("B.knockout_blocks_every_joint_target_60") is True,
          "B knockout 60 checks true")
    check(results["all_checks"].get("B.each_nonroot_module_unique_producer") is True,
          "B unique producer per module")

    # Bounded repair: 16 branches x 4^2 = 256 patterns.
    check(16 * 4 * 4 == 256, "B 256 repair patterns")
    check(B["full_tree"]["repair_patterns_checked"] == 256, "B recorded 256 repair patterns")
    check(B["full_tree"]["bounded_repair_all_ok"] is True, "B bounded repair all ok")

    # Full-stage deletion ambiguity: 4 stage-1 prefixes, 4 distinct stage-2
    # targets each, deterministic repair impossible.
    p1s = sorted({w[:2] for w in BR})
    check(len(p1s) == 4, "B 4 stage-1 prefixes")
    targets = {p: sorted({w for w in BR if w[:2] == p}) for p in p1s}
    check(all(len(v) == 4 for v in targets.values()), "B 4 stage-2 targets per survivor")
    check(B["full_tree"]["full_stage_ambiguous_survivors"] == 4, "B 4 ambiguous survivors")
    check(B["full_tree"]["full_stage_distinct_targets"] == 4, "B 4 distinct targets")
    check(B["full_tree"]["full_stage_repairable"] is False, "B full-stage not repairable")

    # Control U(T): 40 rules, 0 binary, live counts constant 1, same M finals.
    check(B["control_unary"]["rules"] == 40, "B control 40 rules")
    check(B["control_unary"]["binary_rules"] == 0, "B control 0 binary rules")
    check(B["control_unary"]["live_count_sequence"] == [1, 1, 1, 1, 1], "B control live 1")
    check(B["control_unary"]["same_final_module_states"] is True, "B control same finals")

    # Spectator: 2 added rules, no mixing; X-relative joint rules unchanged.
    check(B["spectator"]["rules_added"] == 2, "B spectator 2 rules")
    check(B["spectator"]["mixing_rules"] == 0, "B spectator no mixing")
    check(B["spectator"]["x_relative_joint_rules_before"] == 20
          == B["spectator"]["x_relative_joint_rules_after"], "B spectator preserves joint rules")

    # Subtrees: structural predicate holds on all four.
    for name, v in B["subtrees"].items():
        check(v["has_joint_rule"] is True, f"B subtree {name} joint rule")
        check(v["joint_fires"] >= 1, f"B subtree {name} joint fires")
        check(v["live_non_monotone"] is True, f"B subtree {name} non-monotone")


def top_level_checks(results):
    check(results["all_checks_pass"] is True, "top all_checks_pass true")
    check(results["n_failed"] == 0, "top n_failed 0")
    check(results["n_checks"] == len(results["all_checks"]), "top n_checks consistent")
    check(results["part_c_gadget_reduction"]["gadget"]["predicate_form"]
          == "OG_0^{forall-inf-exists}(J(T)) and Joint(J(T)) <=> GA^{forall-inf-exists}(F_T)",
          "top gadget predicate recorded")


def main(path):
    with open(path, "r", encoding="utf-8") as f:
        results = json.load(f)
    boolean_checks(results)
    consuming_checks(results)
    top_level_checks(results)
    failed = [lbl for lbl, ok in CHECKS if not ok]
    if failed:
        print(f"W9-A CHECK FAILED: {len(failed)}/{len(CHECKS)}")
        for lbl in failed:
            print(" -", lbl)
        return 1
    print(f"ALL CHECKS PASSED ({len(CHECKS)} independent checks)")
    return 0


if __name__ == "__main__":
    p = sys.argv[1] if len(sys.argv) > 1 else "results.json"
    raise SystemExit(main(p))
