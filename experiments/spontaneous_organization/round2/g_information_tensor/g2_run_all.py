#!/usr/bin/env python3
"""Deterministic exact computation for Round-2 Program G2.

Writes data/g2_results.json.  Self-contained exact finite arithmetic; reads
nothing outside this G2 artifact set.  Never modifies other files.
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from experiments.spontaneous_organization.round2.g_information_tensor import g2_core as c


def frac_json(x):
    if x is None:
        return None
    return f"{x.numerator}/{x.denominator}"


def rel_json(R):
    return [list(x) for x in sorted(R)]


def summary_vector(C):
    """Complete comparison vector of exact functionals for a site-frame relation."""
    return {
        "size": len(C),
        "code_distance": c.code_distance(C),
        "adversarial_tolerance": c.adversarial_tolerance(C),
        "decodable_profile": list(c.decodable_profile(C)),
        "survival_half": frac_json(c.survival_probability(C, Fraction(1, 2))),
        "kappa1": c.damage_capacity(C, 1),
        "kappa2": c.damage_capacity(C, 2),
        "L1": c.projection_loss_L1(C),
        "tc": c.format_log2(c.uniform_tc_exact(C)),
        "cut_ranks": list(c.cut_rank_spectrum(C)),
    }


def vec_key(v):
    return json.dumps(v, sort_keys=True)


# ---------------------------------------------------------------------------
# 1. Core example table and bijection-invariance census
# ---------------------------------------------------------------------------

def examples():
    ex = {}
    ex["repetition2"] = frozenset([(0, 0), (1, 1)])
    ex["repetition3"] = frozenset([(0, 0, 0), (1, 1, 1)])
    ex["repetition4"] = frozenset([(0, 0, 0, 0), (1, 1, 1, 1)])
    ex["even_parity3"] = frozenset(x for x in product((0, 1), repeat=3) if sum(x) % 2 == 0)
    ex["even_parity4"] = frozenset(x for x in product((0, 1), repeat=4) if sum(x) % 2 == 0)
    ex["ghz_support"] = frozenset([(0, 0, 0), (1, 1, 1)])
    ex["w_support"] = frozenset([(1, 0, 0), (0, 1, 0), (0, 0, 1)])
    ex["lshape"] = frozenset([(0, 0), (0, 1), (1, 0)])
    ex["full_box2"] = frozenset(product((0, 1), repeat=2))
    ex["three_state_coarsening_witness"] = frozenset([(0, 0, 0), (0, 0, 1), (1, 1, 2)])
    ex["punctured_repetition_witness"] = frozenset([(0, 0, 0), (0, 0, 1), (1, 1, 1)])
    return ex


def section_examples_and_bijection():
    out = {}
    ex = examples()
    table = {}
    for name, C in ex.items():
        table[name] = summary_vector(C)
    out["example_table"] = table

    # Bijection-invariance census on 2x2x2 (255 nonempty relations): site swap +
    # symbol flips; and on 3x2 (63 relations): symbol 3-cycle/swaps.
    inv = {}
    dom3 = ((0, 1), (0, 1), (0, 1))
    obstructions = 0
    cases = 0
    for E in c.all_nonempty_relations(dom3):
        base = vec_key(summary_vector(E))
        for perm in [(0, 1, 2), (1, 0, 2), (2, 1, 0), (0, 2, 1)]:
            for flipmask in range(8):
                maps = []
                for i in range(3):
                    if (flipmask >> i) & 1:
                        maps.append([1, 0])
                    else:
                        maps.append([0, 1])
                F = c.relabel_symbols(c.permute_sites(E, perm), maps)
                if vec_key(summary_vector(F)) != base:
                    obstructions += 1
                cases += 1
    inv["binary_2x2x2"] = {"relations": 255, "cases": cases, "obstructions": obstructions}

    dom32 = ((0, 1, 2), (0, 1))
    obstructions = 0
    cases = 0
    maps0_list = [[0, 1, 2], [1, 2, 0], [2, 0, 1], [0, 2, 1], [1, 0, 2], [2, 1, 0]]
    for E in c.all_nonempty_relations(dom32):
        base = vec_key(summary_vector(E))
        for m0 in maps0_list:
            for m1 in ([0, 1], [1, 0]):
                F = c.relabel_symbols(E, [m0, m1])
                if vec_key(summary_vector(F)) != base:
                    obstructions += 1
                cases += 1
    inv["ternary_binary_3x2"] = {"relations": 63, "cases": cases, "obstructions": obstructions}
    out["bijection_invariance_census"] = inv
    return out


# ---------------------------------------------------------------------------
# 2. Observation coarsening and relation quotient dichotomy
# ---------------------------------------------------------------------------

def surjections_3_to_2():
    return [
        (0, 0, 1), (0, 1, 0), (1, 0, 0),
        (1, 1, 0), (1, 0, 1), (0, 1, 1),
    ]


def section_observation_coarsening():
    out = {}
    dom = ((0, 1, 2), (0, 1), (0, 1))

    # (a) Observation coarsening on the FIXED state set: obs' = h o obs.
    violations = {"D_inclusion": 0, "tau": 0, "survival": 0}
    cases = 0
    strict = {"D": 0, "tau": 0, "survival": 0}
    for E in c.all_nonempty_relations(dom):
        obs = c.site_obs(3)
        obsD = c.decodable_sets_obs(E, obs)
        tau0 = c.tau_obs(E, obs)
        s0 = c.survival_obs(E, obs, Fraction(1, 2))
        for h in surjections_3_to_2():
            obs2 = c.coarsen_obs(obs, [list(h), [0, 1], [0, 1]])
            d2 = c.decodable_sets_obs(E, obs2)
            tau2 = c.tau_obs(E, obs2)
            s2 = c.survival_obs(E, obs2, Fraction(1, 2))
            cases += 1
            if not d2 <= obsD:
                violations["D_inclusion"] += 1
            if tau2 > tau0:
                violations["tau"] += 1
            if s2 > s0:
                violations["survival"] += 1
            strict["D"] += int(d2 != obsD)
            strict["tau"] += int(tau2 != tau0)
            strict["survival"] += int(s2 != s0)
    out["observation_coarsening_census"] = {
        "domains": "3x2x2 (4095 nonempty relations) x 6 surjective 3->2 coarsenings",
        "cases": cases,
        "violations": violations,
        "strict_changes": strict,
    }

    # Witness where observation coarsening strictly loses decodability/survival
    # while the coarsened observations still separate all states (no hidden
    # state collapse): search the census deterministically for the smallest.
    wit = None
    for E in c.all_nonempty_relations(dom):
        if len(E) < 2:
            continue
        obs = c.site_obs(3)
        obsD = c.decodable_sets_obs(E, obs)
        for h in surjections_3_to_2():
            obs2 = c.coarsen_obs(obs, [list(h), [0, 1], [0, 1]])
            d2 = c.decodable_sets_obs(E, obs2)
            if frozenset({0, 1, 2}) in d2 and d2 < obsD:
                wit = (E, h, obsD, d2)
                break
        if wit:
            break
    E, h, obsD, d2 = wit
    obs2 = c.coarsen_obs(c.site_obs(3), [list(h), [0, 1], [0, 1]])
    out["observation_coarsening_witness"] = {
        "relation": rel_json(E),
        "coarsening_map_site0": list(h),
        "site_D_profile": [sum(1 for S in obsD if len(S) == k) for k in range(4)],
        "coarse_D_profile": [sum(1 for S in d2 if len(S) == k) for k in range(4)],
        "site_tau": c.tau_obs(E, c.site_obs(3)),
        "coarse_tau": c.tau_obs(E, obs2),
        "site_survival_half": frac_json(c.survival_obs(E, c.site_obs(3), Fraction(1, 2))),
        "coarse_survival_half": frac_json(c.survival_obs(E, obs2, Fraction(1, 2))),
        "coarse_observations_still_separate_states": frozenset({0, 1, 2}) in d2,
    }

    # (b) Relation pushforward (coordinatewise surjection q: C -> q(C)) on 3x2x2,
    # coarsening site 0 by a surjection 3->2 (image is a 2x2x2 relation).
    dom2 = ((0, 1), (0, 1), (0, 1))
    counts = {
        "survival_up": 0, "survival_down": 0, "survival_same": 0,
        "tau_up": 0, "tau_down": 0, "tau_same": 0,
        "D_subset": 0, "D_superset": 0, "D_equal": 0, "D_incomparable": 0,
        "kappa1_up": 0, "kappa1_down": 0, "kappa1_same": 0,
        "kappa2_up": 0, "kappa2_down": 0, "kappa2_same": 0,
        "L1_up": 0, "L1_down": 0, "L1_same": 0,
        "tc_diff": 0, "tc_same": 0,
    }
    viol_kappa = 0
    viol_L1 = 0
    witness = {}
    cases = 0
    for E in c.all_nonempty_relations(dom):
        d0 = c.decodable_sets(E)
        s0 = c.survival_probability(E, Fraction(1, 2))
        t0 = c.adversarial_tolerance(E)
        k10, k20 = c.damage_capacity(E, 1), c.damage_capacity(E, 2)
        l0 = c.projection_loss_L1(E)
        tc0 = c.uniform_tc_exact(E)
        for h in surjections_3_to_2():
            F = c.quotient_relation(E, [h, [0, 1], [0, 1]])
            cases += 1
            d1 = c.decodable_sets(F)
            s1 = c.survival_probability(F, Fraction(1, 2))
            t1 = c.adversarial_tolerance(F)
            k11, k21 = c.damage_capacity(F, 1), c.damage_capacity(F, 2)
            l1 = c.projection_loss_L1(F)
            tc1 = c.uniform_tc_exact(F)
            if k11 > k10 or k21 > k20:
                viol_kappa += 1
            if l1 > l0:
                viol_L1 += 1
            counts["survival_up" if s1 > s0 else ("survival_down" if s1 < s0 else "survival_same")] += 1
            counts["tau_up" if t1 > t0 else ("tau_down" if t1 < t0 else "tau_same")] += 1
            if d1 == d0:
                counts["D_equal"] += 1
            elif d1 < d0:
                counts["D_subset"] += 1
            elif d0 < d1:
                counts["D_superset"] += 1
            else:
                counts["D_incomparable"] += 1
            counts["kappa1_up" if k11 > k10 else ("kappa1_down" if k11 < k10 else "kappa1_same")] += 1
            counts["kappa2_up" if k21 > k20 else ("kappa2_down" if k21 < k20 else "kappa2_same")] += 1
            counts["L1_up" if l1 > l0 else ("L1_down" if l1 < l0 else "L1_same")] += 1
            counts["tc_diff" if tc1 != tc0 else "tc_same"] += 1
            # record first strict witnesses (require |image| >= 2 for nondegeneracy)
            for key, cond, payload in [
                ("survival_up", s1 > s0 and len(F) >= 2, (E, F, h)),
                ("survival_down", s1 < s0 and len(F) >= 2, (E, F, h)),
                ("tau_up", t1 > t0 and len(F) >= 2, (E, F, h)),
                ("tau_down", t1 < t0 and len(F) >= 2, (E, F, h)),
            ]:
                if cond and key not in witness:
                    witness[key] = payload
            if "tc_diff" not in witness and tc1 != tc0 and len(F) >= 2:
                witness["tc_diff"] = (E, F, h)
    out["relation_quotient_census"] = {
        "domains": "3x2x2 nonempty relations (4095) x 6 surjective site-0 quotients 3->2",
        "cases": cases,
        "counts": counts,
        "violations_kappa_nonincreasing": viol_kappa,
        "violations_L1_nonincreasing": viol_L1,
    }
    # Explicit dichotomy witness: one quotient raises i.i.d. survival while
    # lowering class-level damage capacity.
    dichotomy = None
    for E in c.all_nonempty_relations(dom):
        s0 = c.survival_probability(E, Fraction(1, 2))
        k0 = c.damage_capacity(E, 1)
        for h in surjections_3_to_2():
            F = c.quotient_relation(E, [list(h), [0, 1], [0, 1]])
            if len(F) >= 2 and c.survival_probability(F, Fraction(1, 2)) > s0 \
                    and c.damage_capacity(F, 1) < k0:
                dichotomy = (E, F, h)
                break
        if dichotomy:
            break
    E, F, h = dichotomy
    out["dichotomy_witness"] = {
        "source": rel_json(E),
        "image": rel_json(F),
        "map_site0": list(h),
        "source_survival_half": frac_json(c.survival_probability(E, Fraction(1, 2))),
        "image_survival_half": frac_json(c.survival_probability(F, Fraction(1, 2))),
        "source_kappa1": c.damage_capacity(E, 1),
        "image_kappa1": c.damage_capacity(F, 1),
        "source_summary": summary_vector(E),
        "image_summary": summary_vector(F),
    }
    w = {}
    for key, (E, F, h) in witness.items():
        w[key] = {
            "source": rel_json(E),
            "image": rel_json(F),
            "map_site0": list(h),
            "source_summary": summary_vector(E),
            "image_summary": summary_vector(F),
        }
    out["relation_quotient_witnesses"] = w
    return out


# ---------------------------------------------------------------------------
# 3. Conditioning census
# ---------------------------------------------------------------------------

def section_conditioning():
    dom = ((0, 1), (0, 1), (0, 1))
    counts = {"slices": 0, "kappa1_up": 0, "kappa1_down": 0, "kappa1_same": 0,
              "kappa2_up": 0, "kappa2_down": 0, "kappa2_same": 0}
    viol = {"D_inclusion": 0, "survival": 0, "tau": 0}
    for E in c.all_nonempty_relations(dom):
        d0 = c.decodable_sets(E)
        s0 = c.survival_probability(E, Fraction(1, 2))
        t0 = c.adversarial_tolerance(E)
        k10, k20 = c.damage_capacity(E, 1), c.damage_capacity(E, 2)
        for i in range(3):
            for v in (0, 1):
                F = c.condition_slice(E, i, v)
                if not F:
                    continue
                counts["slices"] += 1
                d1 = c.decodable_sets(F)
                if not d0 <= d1:
                    viol["D_inclusion"] += 1
                if c.survival_probability(F, Fraction(1, 2)) < s0:
                    viol["survival"] += 1
                if c.adversarial_tolerance(F) < t0:
                    viol["tau"] += 1
                k11, k21 = c.damage_capacity(F, 1), c.damage_capacity(F, 2)
                counts["kappa1_up" if k11 > k10 else ("kappa1_down" if k11 < k10 else "kappa1_same")] += 1
                counts["kappa2_up" if k21 > k20 else ("kappa2_down" if k21 < k20 else "kappa2_same")] += 1
    witness = frozenset([(0, 0, 0), (0, 0, 1), (0, 1, 1), (1, 1, 1), (1, 1, 0)])
    sl = c.condition_slice(witness, 2, 0)
    return {
        "census": {"domains": "2x2x2 nonempty relations (255) x 6 coordinate slices", **counts,
                   "violations": viol},
        "capacity_raising_witness": {
            "relation": rel_json(witness),
            "slice_coord": 2, "slice_value": 0, "slice": rel_json(sl),
            "kappa1_before": c.damage_capacity(witness, 1),
            "kappa1_after": c.damage_capacity(sl, 1),
            "L1_before": c.projection_loss_L1(witness),
            "L1_after": c.projection_loss_L1(sl),
            "survival_before": frac_json(c.survival_probability(witness, Fraction(1, 2))),
            "survival_after": frac_json(c.survival_probability(sl, Fraction(1, 2))),
            "tau_before": c.adversarial_tolerance(witness),
            "tau_after": c.adversarial_tolerance(sl),
        },
    }


# ---------------------------------------------------------------------------
# 4. Marginalization, duplication, union
# ---------------------------------------------------------------------------

def section_marginalization_duplication_union():
    out = {}
    # marginalization on all 4095 relations of 3x2x2
    dom = ((0, 1, 2), (0, 1), (0, 1))
    counts = {"cases": 0, "survival_up": 0, "survival_down": 0, "survival_same": 0,
              "tau_up": 0, "tau_down": 0, "tau_same": 0,
              "D_strictly_larger_in_E": 0, "D_equal_mapped": 0}
    viol = {"kappa1": 0, "kappa2": 0, "D_lift": 0}
    witness = {}
    for E in c.all_nonempty_relations(dom):
        d0 = c.decodable_sets(E)
        s0 = c.survival_probability(E, Fraction(1, 2))
        t0 = c.adversarial_tolerance(E)
        k10, k20 = c.damage_capacity(E, 1), c.damage_capacity(E, 2)
        for keep in [(1, 2), (0, 2), (0, 1)]:
            F = c.marginalize(E, keep)
            counts["cases"] += 1
            # Every nonempty S decodable in the marginal lifts to a decodable
            # set of E after adjoining the deleted coordinates:
            # S' = preimage(S) union dropped is decodable in E.
            dropped = frozenset(i for i in range(3) if i not in keep)
            D_F = c.decodable_sets(F)
            for S in D_F:
                if not S:
                    continue
                Sprime = dropped | frozenset(keep[i] for i in S)
                if Sprime not in d0:
                    viol["D_lift"] += 1
            D_E_mapped = {frozenset(keep.index(i) for i in S if i in keep) for S in d0}
            D_E_nonempty = frozenset(S for S in D_E_mapped if S)
            D_F_nonempty = frozenset(S for S in D_F if S)
            if D_E_nonempty == D_F_nonempty:
                counts["D_equal_mapped"] += 1
            elif D_F_nonempty < D_E_nonempty:
                counts["D_strictly_larger_in_E"] += 1
            if c.damage_capacity(F, 1) > k10 or c.damage_capacity(F, 2) > k20:
                viol["kappa1" if c.damage_capacity(F, 1) > k10 else "kappa2"] += 1
            s1 = c.survival_probability(F, Fraction(1, 2))
            t1 = c.adversarial_tolerance(F)
            counts["survival_up" if s1 > s0 else ("survival_down" if s1 < s0 else "survival_same")] += 1
            counts["tau_up" if t1 > t0 else ("tau_down" if t1 < t0 else "tau_same")] += 1
            for key, cond in [("survival_up", s1 > s0 and len(F) >= 2),
                              ("survival_down", s1 < s0 and len(F) >= 2),
                              ("tau_up", t1 > t0 and len(F) >= 2),
                              ("tau_down", t1 < t0 and len(F) >= 2)]:
                if cond and key not in witness:
                    witness[key] = (E, keep)
    out["marginalization_census"] = {
        "domains": "3x2x2 nonempty relations (4095) x 3 single-coordinate deletions",
        **counts, "violations": viol,
        "D_lift_rule": "S in D(marginal) => preimage(S) union deleted coords in D(E)",
    }
    out["marginalization_witnesses"] = {
        key: {"source": rel_json(E), "keep": list(keep),
              "source_d": c.code_distance(E), "image_d": c.code_distance(c.marginalize(E, keep)),
              "source_survival_half": frac_json(c.survival_probability(E, Fraction(1, 2))),
              "image_survival_half": frac_json(c.survival_probability(c.marginalize(E, keep), Fraction(1, 2)))}
        for key, (E, keep) in witness.items()
    }

    # duplication on all 15 nonempty relations of 2x2, both coordinates
    dom2 = ((0, 1), (0, 1))
    counts = {"cases": 0, "survival_up_p1/4": 0, "survival_down_p1/4": 0,
              "survival_up_p1/2": 0, "survival_down_p1/2": 0,
              "survival_up_p3/4": 0, "survival_down_p3/4": 0}
    viol = {"identity": 0, "kappa_down": 0, "tau_down": 0, "D_lift": 0}
    for E in c.all_nonempty_relations(dom2):
        for i in range(2):
            F = c.duplicate_coord(E, i)
            counts["cases"] += 1
            # D(C) lifts into D(C_dup) after mapping original coordinates:
            # coordinates < i stay; i stays; coordinates > i shift by +1.
            D_F = c.decodable_sets(F)
            for S in c.decodable_sets(E):
                lifted = frozenset(j if j <= i else j + 1 for j in S)
                if lifted not in D_F:
                    viol["D_lift"] += 1
            if c.damage_capacity(F, 1) < c.damage_capacity(E, 1) or \
               c.damage_capacity(F, 2) < c.damage_capacity(E, 2):
                viol["kappa_down"] += 1
            if c.adversarial_tolerance(F) < c.adversarial_tolerance(E):
                viol["tau_down"] += 1
            for p in (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)):
                s = c.survival_probability(E, p)
                s_i = sum(p ** (2 - len(S)) * (1 - p) ** len(S)
                          for S in c.decodable_sets(E) if i in S)
                s_dup = c.survival_probability(F, p)
                if s_dup != p * s + s_i:
                    viol["identity"] += 1
                tag = "survival_up_p%s" % p
                tagd = "survival_down_p%s" % p
                if s_dup > s:
                    counts[tag] += 1
                elif s_dup < s:
                    counts[tagd] += 1
    out["duplication_census"] = {
        "domains": "2x2 nonempty relations (15) x 2 coordinate duplications",
        "counts": counts, "violations": viol,
        "identity": "s_dup(p) = p*s(p) + s^{(i)}(p)",
    }
    # extended duplication census on 2x2x2 (765 cases): identity and monotonicity
    dom3 = ((0, 1), (0, 1), (0, 1))
    counts3 = {"cases": 0, "survival_up": 0, "survival_down": 0, "survival_same": 0}
    viol3 = {"identity": 0, "kappa_down": 0, "tau_down": 0, "D_lift": 0}
    for E in c.all_nonempty_relations(dom3):
        for i in range(3):
            F = c.duplicate_coord(E, i)
            counts3["cases"] += 1
            D_F = c.decodable_sets(F)
            for S in c.decodable_sets(E):
                lifted = frozenset(j if j <= i else j + 1 for j in S)
                if lifted not in D_F:
                    viol3["D_lift"] += 1
            if c.damage_capacity(F, 1) < c.damage_capacity(E, 1) or \
               c.damage_capacity(F, 2) < c.damage_capacity(E, 2):
                viol3["kappa_down"] += 1
            if c.adversarial_tolerance(F) < c.adversarial_tolerance(E):
                viol3["tau_down"] += 1
            for p in (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)):
                s = c.survival_probability(E, p)
                s_i = sum(p ** (3 - len(S)) * (1 - p) ** len(S)
                          for S in c.decodable_sets(E) if i in S)
                s_dup = c.survival_probability(F, p)
                if s_dup != p * s + s_i:
                    viol3["identity"] += 1
                if s_dup > s:
                    counts3["survival_up"] += 1
                elif s_dup < s:
                    counts3["survival_down"] += 1
                else:
                    counts3["survival_same"] += 1
    out["duplication_census_2x2x2"] = {
        "domains": "2x2x2 nonempty relations (255) x 3 coordinate duplications x p in {1/4,1/2,3/4}",
        "counts": counts3, "violations": viol3,
        "survival_monotone_nondecreasing": counts3["survival_down"] == 0,
    }

    # union on ordered pairs of nonempty 2x2 relations
    rels = list(c.all_nonempty_relations(dom2))
    counts = {"cases": 0, "kappa1_up": 0, "kappa1_down": 0, "kappa1_same": 0,
              "kappa2_up": 0, "kappa2_down": 0, "kappa2_same": 0,
              "survival_down": 0, "survival_same": 0}
    viol = {"D_subset_intersection": 0, "tau_le_min": 0}
    for A in rels:
        for B in rels:
            U = c.union_relation(A, B)
            counts["cases"] += 1
            dA, dB, dU = c.decodable_sets(A), c.decodable_sets(B), c.decodable_sets(U)
            if not dU <= (dA & dB):
                viol["D_subset_intersection"] += 1
            if c.adversarial_tolerance(U) > min(c.adversarial_tolerance(A), c.adversarial_tolerance(B)):
                viol["tau_le_min"] += 1
            sU = c.survival_probability(U, Fraction(1, 2))
            smin = min(c.survival_probability(A, Fraction(1, 2)),
                       c.survival_probability(B, Fraction(1, 2)))
            counts["survival_down" if sU < smin else "survival_same"] += 1
            k10, k20 = c.damage_capacity(A, 1), c.damage_capacity(A, 2)
            k11, k21 = c.damage_capacity(U, 1), c.damage_capacity(U, 2)
            counts["kappa1_up" if k11 > k10 else ("kappa1_down" if k11 < k10 else "kappa1_same")] += 1
            counts["kappa2_up" if k21 > k20 else ("kappa2_down" if k21 < k20 else "kappa2_same")] += 1
    out["union_census"] = {"domains": "ordered pairs of nonempty 2x2 relations (225)",
                           "counts": counts, "violations": viol}
    return out


# ---------------------------------------------------------------------------
# 5. Local clustering census
# ---------------------------------------------------------------------------

def all_binary_functions_2_to_1():
    funcs = []
    for table in product((0, 1), repeat=4):
        def f(x, table=table):
            return table[x[0] * 2 + x[1]]
        funcs.append((table, f))
    return funcs


def section_clustering():
    dom = ((0, 1), (0, 1), (0, 1))
    blocks = [(0, 1), (2,)]
    nblocks = 2
    counts = {"cases": 0, "lift_violations": 0,
              "cluster_loses_vs_site": 0,
              "survival_up": 0, "survival_down": 0, "survival_same": 0}
    witness = {}
    for E in c.all_nonempty_relations(dom):
        siteD = c.decodable_sets(E)
        s_site = c.survival_probability(E, Fraction(1, 2))
        for table, f in all_binary_functions_2_to_1():
            C_cl = c.cluster_relation(E, blocks, [f, lambda y: y[0]])
            # clustered frame: obs = block summary + site 2
            obs = c.block_summary_obs(3, blocks, [f, lambda y: y[0]])
            D_cl = c.decodable_sets_obs(E, obs)
            counts["cases"] += 1
            # lift each decodable cluster set to the union of underlying sites
            for S in D_cl:
                union = set()
                for j in S:
                    union |= set(blocks[j])
                if frozenset(union) not in siteD:
                    counts["lift_violations"] += 1
            # site-decoding of the union sets not matched by cluster decoding
            n_site = 0
            for r in range(nblocks + 1):
                for S0 in combinations(range(nblocks), r):
                    S = frozenset(S0)
                    union_sites = frozenset(i for j in S for i in blocks[j])
                    if (union_sites in siteD) and (S not in D_cl):
                        n_site += 1
            counts["cluster_loses_vs_site"] += n_site
            # compare i.i.d. erasure survival on the 2-observable clustered frame
            # versus the 3-observable site frame at p = 1/2 (different m!)
            s_cl = c.survival_obs(E, obs, Fraction(1, 2))
            if s_cl > s_site:
                counts["survival_up"] += 1
            elif s_cl < s_site:
                counts["survival_down"] += 1
            else:
                counts["survival_same"] += 1
            nonconstant_summary = len(set(table)) > 1
            for key, cond in [("survival_up", s_cl > s_site and nonconstant_summary),
                              ("survival_down", s_cl < s_site and nonconstant_summary)]:
                if cond and key not in witness:
                    witness[key] = (E, table, C_cl)
    out = {
        "census": {
            "domains": "2x2x2 nonempty relations (255) x blocks {0,1}|{2} x 16 binary summaries",
            **counts,
            "note": "survival compared between m=2 cluster frame and m=3 site frame at p=1/2",
        },
        "witnesses": {},
    }
    for key, (E, table, C_cl) in witness.items():
        f = lambda x, table=table: table[x[0] * 2 + x[1]]
        obs = c.block_summary_obs(3, blocks, [f, lambda y: y[0]])
        out["witnesses"][key] = {
            "relation": rel_json(E),
            "summary_table_00_01_10_11": list(table),
            "clustered_relation": rel_json(C_cl),
            "site_survival_half": frac_json(c.survival_probability(E, Fraction(1, 2))),
            "cluster_survival_half": frac_json(c.survival_obs(E, obs, Fraction(1, 2))),
            "site_D_profile": list(c.decodable_profile(E)),
            "cluster_D_profile": [sum(1 for S in c.decodable_sets_obs(E, obs) if len(S) == k)
                                  for k in range(nblocks + 1)],
        }
    return out


# ---------------------------------------------------------------------------
# 6. Entropy counterexample: James-Ellison-Crutchfield dyadic / triadic
# ---------------------------------------------------------------------------

def dyadic_support():
    out = set()
    for x1, y1, z1 in product((0, 1), repeat=3):
        X = (y1, x1)
        Y = (z1, y1)
        Z = (x1, z1)
        out.add((X[0] + 2 * X[1], Y[0] + 2 * Y[1], Z[0] + 2 * Z[1]))
    return frozenset(out)


def triadic_support():
    out = set()
    for x0, y0, x1 in product((0, 1), repeat=3):
        z0 = x0 ^ y0
        out.add((x0 + 2 * x1, y0 + 2 * x1, z0 + 2 * x1))
    return frozenset(out)


def entropy_profile(C, n):
    """Exact entropy of every nonempty coordinate marginal (uniform on support)."""
    states = sorted(set(C))
    N = len(states)
    prof = {}
    for r in range(1, n + 1):
        for S in combinations(range(n), r):
            cnt = {}
            for x in states:
                key = tuple(x[i] for i in S)
                cnt[key] = cnt.get(key, 0) + 1
            prof[S] = c.entropy_from_counts(tuple(sorted(cnt.values())), N)
    return prof


def section_entropy_counterexample():
    Dy, Tr = dyadic_support(), triadic_support()
    out = {"dyadic": {}, "triadic": {}}
    for name, C in [("dyadic", Dy), ("triadic", Tr)]:
        prof = entropy_profile(C, 3)
        dist_hist = defaultdict(int)
        states = sorted(C)
        for a, b in combinations(states, 2):
            dist_hist[c.hamming_distance(a, b)] += 1
        rec = {
            "support": rel_json(C),
            "size": len(C),
            "alphabet_sizes": [4, 4, 4],
            "entropy_singletons": [c.format_log2(prof[(i,)]) for i in range(3)],
            "entropy_pairs": [c.format_log2(prof[(i, j)]) for i, j in [(0, 1), (0, 2), (1, 2)]],
            "entropy_joint": c.format_log2(prof[(0, 1, 2)]),
            "code_distance": c.code_distance(C),
            "minimal_difference_supports": [sorted(s) for s in c.minimal_difference_supports(C)],
            "decodable_profile": list(c.decodable_profile(C)),
            "adversarial_tolerance": c.adversarial_tolerance(C),
            "survival_half": frac_json(c.survival_probability(C, Fraction(1, 2))),
            "kappa1": c.damage_capacity(C, 1),
            "kappa2": c.damage_capacity(C, 2),
            "kappa3": c.damage_capacity(C, 3),
            "L1": c.projection_loss_L1(C),
            "tc": c.format_log2(c.uniform_tc_exact(C)),
            "cut_ranks": list(c.cut_rank_spectrum(C)),
            "distance_histogram": dict(sorted(dist_hist.items())),
        }
        out[name] = rec
    pd = entropy_profile(Dy, 3)
    pt = entropy_profile(Tr, 3)
    out["entropy_profiles_identical"] = all(
        c.format_log2(pd[S]) == c.format_log2(pt[S]) for S in pd
    )
    out["entropy_profile_exact"] = {
        "H_singles": [c.format_log2(pd[(i,)]) for i in range(3)],
        "H_pairs": [c.format_log2(pd[(i, j)]) for i, j in [(0, 1), (0, 2), (1, 2)]],
        "H_joint": c.format_log2(pd[(0, 1, 2)]),
        "bits_values": {"singles": "2", "pairs": "3", "joint": "3"},
    }
    out["kappa2_differs"] = out["dyadic"]["kappa2"] != out["triadic"]["kappa2"]
    return out


# ---------------------------------------------------------------------------
# 7. Finite entropy-profile census on binary domains
# ---------------------------------------------------------------------------

_entropy_cache = {}


def cached_entropy(counts_tuple, N):
    key = (counts_tuple, N)
    val = _entropy_cache.get(key)
    if val is None:
        val = c.entropy_from_counts(counts_tuple, N)
        _entropy_cache[key] = val
    return val


def entropy_profile_key(C, n):
    states = sorted(set(C))
    N = len(states)
    items = []
    for r in range(1, n + 1):
        for S in combinations(range(n), r):
            cnt = {}
            for x in states:
                key = tuple(x[i] for i in S)
                cnt[key] = cnt.get(key, 0) + 1
            e = cached_entropy(tuple(sorted(cnt.values())), N)
            items.append((S, tuple(sorted((p, str(v)) for p, v in e.items()))))
    return (N, tuple(items))


def diagnostic(C):
    return (c.code_distance(C), c.decodable_profile(C),
            c.damage_capacity(C, 1), c.damage_capacity(C, 2))


def section_entropy_finite_census():
    out = {}
    for n, sizes in [(3, None), (4, None), (5, (1, 2, 3, 4))]:
        ground = list(product((0, 1), repeat=n))
        classes = {}
        if sizes is None:
            it = (frozenset(ground[i] for i in range(len(ground)) if (mask >> i) & 1)
                  for mask in range(1, 1 << len(ground)))
        else:
            it = (frozenset(comb) for k in sizes for comb in combinations(ground, k))
        nrel = 0
        for C in it:
            if len(C) < 2:
                continue
            nrel += 1
            key = entropy_profile_key(C, n)
            classes.setdefault(key, set()).add(diagnostic(C))
        conflicts = sum(1 for v in classes.values() if len(v) > 1)
        out[str(n)] = {
            "scope": "all nonempty relations of size>=2" if sizes is None else "sets of size 2..4",
            "relations": nrel,
            "entropy_profile_classes": len(classes),
            "classes_with_differing_diagnostics": conflicts,
            "diagnostic": "code_distance; decodable_profile; kappa1; kappa2",
        }
    return out


# ---------------------------------------------------------------------------
# 8. Matroid counterexamples and finite matroid-Tutte census
# ---------------------------------------------------------------------------

def gf2_rank(cols):
    basis = {}
    for v in cols:
        x = v
        while x:
            b = x.bit_length() - 1
            if b in basis:
                x ^= basis[b]
            else:
                basis[b] = x
                break
    return len(basis)


def circuit_elimination_violation(min_supports):
    ms = [frozenset(s) for s in min_supports]
    for i in range(len(ms)):
        for j in range(len(ms)):
            if i == j:
                continue
            c1, c2 = ms[i], ms[j]
            for e in sorted(c1 & c2):
                target = (c1 | c2) - {e}
                if not any(c3 <= target for c3 in ms):
                    return {"C1": sorted(c1), "C2": sorted(c2), "e": e,
                            "target_without_circuit": sorted(target)}
    return None


def linear_code(rows, n):
    """Binary linear code generated by the given rows (ints over n bit positions)."""
    out = {0}
    for r in rows:
        out |= {x ^ r for x in list(out)}
    return frozenset(tuple((x >> (n - 1 - i)) & 1 for i in range(n)) for x in out)


def tutte_rank3(rank_fn, E):
    from math import comb

    rE = rank_fn(frozenset(E))
    terms = defaultdict(int)
    for k in range(len(E) + 1):
        for A in combinations(E, k):
            rA = rank_fn(frozenset(A))
            terms[(rE - rA, k - rA)] += 1

    def bp(i):
        return {a: (comb(i, a) if (i - a) % 2 == 0 else -comb(i, a)) for a in range(i + 1)}

    poly = defaultdict(int)
    for (i, j), coef in terms.items():
        for a, ca in bp(i).items():
            for b, cb in bp(j).items():
                poly[(a, b)] += coef * ca * cb
    return {k: v for k, v in poly.items() if v}


def section_matroid():
    out = {}

    # (a) Nonlinear relation whose minimal difference supports violate the
    #     matroid circuit-elimination axiom.
    witness = frozenset([(0, 0, 0, 0), (0, 0, 0, 1), (0, 1, 1, 0), (1, 0, 1, 1)])
    ms = c.minimal_difference_supports(witness)
    viol = circuit_elimination_violation(ms)
    # count all 4-state witnesses (translated so 0 is in C) on 2^4
    ground = list(product((0, 1), repeat=4))
    zero = (0, 0, 0, 0)
    rest = [g for g in ground if any(g)]
    count = 0
    for comb in combinations(rest, 3):
        Cw = frozenset((zero,) + comb)
        if circuit_elimination_violation(c.minimal_difference_supports(Cw)) is not None:
            count += 1
    out["nonlinear_clutter"] = {
        "witness": rel_json(witness),
        "minimal_difference_supports": [sorted(s) for s in ms],
        "circuit_elimination_violation": viol,
        "count_4state_witnesses_containing_zero_on_2^4": count,
        "conclusion": "minimal difference supports are not circuits of any matroid",
    }

    # (b) U_{2,3} vs U_{1,3} as binary linear codes [3,2,2] and [3,1,3]
    even3 = linear_code([0b110, 0b101], 3)
    rep3 = linear_code([0b111], 3)
    T23 = tutte_rank3(lambda A: 0 if len(A) == 0 else (1 if len(A) == 1 else 2), [1, 2, 3])
    T13 = tutte_rank3(lambda A: 0 if len(A) == 0 else 1, [1, 2, 3])
    u = {}
    for name, C, T in [("even_parity_3_2_2", even3, T23), ("repetition_3_1_3", rep3, T13)]:
        u[name] = {
            "code": rel_json(C),
            "size": len(C),
            "gf2_dimension": gf2_rank([int(x, 2) for x in
                                       ["".join(map(str, y)) for y in sorted(C)]]),
            "number_of_bases_T11": sum(T.values()),
            "code_distance": c.code_distance(C),
            "adversarial_tolerance": c.adversarial_tolerance(C),
            "survival_half": frac_json(c.survival_probability(C, Fraction(1, 2))),
            "kappa1": c.damage_capacity(C, 1),
            "kappa2": c.damage_capacity(C, 2),
        }
    u["tutte_U23"] = {f"x^{a}y^{b}": v for (a, b), v in T23.items()}
    u["tutte_U13"] = {f"x^{a}y^{b}": v for (a, b), v in T13.items()}
    u["tutte_U23_str"] = "x^2+x+y"
    u["tutte_U13_str"] = "x+y+y^2"
    u["note"] = ("size 3 and 3 bases coincide; Tutte polynomials differ (duals); "
                 "corrects the Round-1 planning note claim of equal Tutte polynomial")
    out["U23_vs_U13"] = u

    # (c) same (n,k) binary linear codes with different persistence
    c53 = linear_code([0b11100, 0b10011], 5)
    c52 = linear_code([0b11000, 0b00110], 5)
    same_nk = {}
    for name, C in [("span_11100_10011", c53), ("span_11000_00110", c52)]:
        same_nk[name] = {
            "code": rel_json(C), "size": len(C), "n": 5, "k": 2,
            "code_distance": c.code_distance(C),
            "adversarial_tolerance": c.adversarial_tolerance(C),
            "survival_half": frac_json(c.survival_probability(C, Fraction(1, 2))),
            "decodable_profile": list(c.decodable_profile(C)),
            "kappa1": c.damage_capacity(C, 1),
            "kappa2": c.damage_capacity(C, 2),
        }
    out["same_nk_codes"] = same_nk

    # (d) Finite census: Tutte polynomial vs erasure survival for simple binary
    #     matroids (subsets of nonzero vectors of F_2^4, sizes 4..8) and for
    #     rank-3 partial Steiner triple systems on 7 elements.
    from math import comb

    def tutte_gf2(vecs):
        n = len(vecs)
        ranks = [gf2_rank([vecs[i] for i in range(n) if (m >> i) & 1]) for m in range(1 << n)]
        rE = ranks[(1 << n) - 1]
        terms = defaultdict(int)
        for m in range(1 << n):
            k = bin(m).count("1")
            terms[(rE - ranks[m], k - ranks[m])] += 1

        def bp(i):
            return {a: (comb(i, a) if (i - a) % 2 == 0 else -comb(i, a)) for a in range(i + 1)}

        poly = defaultdict(int)
        for (i, j), coef in terms.items():
            for a, ca in bp(i).items():
                for b, cb in bp(j).items():
                    poly[(a, b)] += coef * ca * cb
        return tuple(sorted((k, v) for k, v in poly.items() if v))

    def survival_gf2(vecs):
        n = len(vecs)
        ranks = [gf2_rank([vecs[i] for i in range(n) if (m >> i) & 1]) for m in range(1 << n)]
        return sum(1 for m in range(1 << n) if ranks[m] == ranks[(1 << n) - 1])

    allv = list(range(1, 16))
    tclasses = defaultdict(set)
    nsub = 0
    for size in range(4, 9):
        for subset in combinations(allv, size):
            v = list(subset)
            tclasses[tutte_gf2(v)].add(survival_gf2(v))
            nsub += 1
    out["binary_matroid_tutte_census"] = {
        "scope": "all subsets of F_2^4\\{0} of size 4..8 (simple binary matroids, rank <= 4)",
        "subsets": nsub,
        "tutte_classes": len(tclasses),
        "classes_with_differing_survival_count": sum(1 for v in tclasses.values() if len(v) > 1),
    }

    # rank-3 partial STS on 7 elements
    E7 = tuple(range(7))
    triples = list(combinations(E7, 3))

    def compatible(t, chosen):
        s = set(t)
        return all(len(s & set(u)) <= 1 for u in chosen)

    systems = []

    def bt(start, chosen):
        systems.append(tuple(chosen))
        for i2 in range(start, len(triples)):
            t = triples[i2]
            if compatible(t, chosen):
                chosen.append(t)
                bt(i2 + 1, chosen)
                chosen.pop()

    bt(0, [])
    groups = {}
    for sys_lines in systems:
        lineset = {frozenset(l) for l in sys_lines}
        T = tuple(sorted(tutte_rank3(
            lambda A, lineset=lineset: (
                len(A) if len(A) <= 2 else (2 if (len(A) == 3 and A in lineset) else 3)
            ), E7).items()))
        circ = set(lineset)
        for A in combinations(E7, 4):
            A = frozenset(A)
            if not any(l <= A for l in lineset):
                circ.add(A)
        cnt = [0] * 8
        for X in range(1 << 7):
            Xs = frozenset(E7[i] for i in range(7) if (X >> i) & 1)
            if not any(cc <= Xs for cc in circ):
                cnt[len(Xs)] += 1
        groups.setdefault(T, set()).add(tuple(cnt))
    out["rank3_7pt_tutte_census"] = {
        "scope": "all partial Steiner triple systems (simple rank-3 matroids) on 7 labelled points",
        "systems": len(systems),
        "tutte_classes": len(groups),
        "classes_with_differing_decodable_profile": sum(1 for v in groups.values() if len(v) > 1),
    }

    out["tutte_sufficiency_note"] = (
        "For any matroid T(x,1)=sum_{A independent}(x-1)^{r-|A|}; hence the "
        "independent-set f-vector, and therefore the matroid-erasure survival "
        "s(p), is determined by the Tutte polynomial. Same-Tutte matroids "
        "cannot differ in s(p); the census is a consistency check."
    )
    return out


# ---------------------------------------------------------------------------
# 9. Tensor counterexample: GHZ vs W supports
# ---------------------------------------------------------------------------

def flat_reduced_spectrum(C, n, site):
    """Diagonal of the 1-site reduced matrix of the normalized flat vector."""
    N = len(C)
    vals = sorted({x[site] for x in C})
    out = {}
    for v in vals:
        k = sum(1 for x in C if x[site] == v)
        out[str(v)] = frac_json(Fraction(k, N))
    return out


def section_tensor():
    ghz = frozenset([(0, 0, 0), (1, 1, 1)])
    w = frozenset([(1, 0, 0), (0, 1, 0), (0, 0, 1)])
    out = {}
    for name, C in [("ghz_support", ghz), ("w_support", w)]:
        out[name] = {
            "support": rel_json(C),
            "all_cut_ranks": list(c.cut_rank_spectrum(C)),
            "code_distance": c.code_distance(C),
            "adversarial_tolerance": c.adversarial_tolerance(C),
            "decodable_profile": list(c.decodable_profile(C)),
            "survival_half": frac_json(c.survival_probability(C, Fraction(1, 2))),
            "kappa1": c.damage_capacity(C, 1),
            "kappa2": c.damage_capacity(C, 2),
            "flat_reduced_spectra_sitewise": [flat_reduced_spectrum(C, 3, i) for i in range(3)],
            "projection_loss_L1": c.projection_loss_L1(C),
        }
    out["cut_ranks_identical"] = out["ghz_support"]["all_cut_ranks"] == out["w_support"]["all_cut_ranks"]
    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    results = {
        "lane": "G2",
        "title": "Representation and coarse-graining invariants for persistence",
        "meta": {
            "exact_arithmetic": "int, Fraction, exact log2-prime dicts",
            "core_sha256": sha256_file(HERE / "g2_core.py"),
            "sources_sha256": sha256_file(HERE / "data" / "g2_sources.json")
            if (HERE / "data" / "g2_sources.json").exists() else None,
        },
    }
    results["examples_and_bijection"] = section_examples_and_bijection()
    results["observation_coarsening_and_quotient"] = section_observation_coarsening()
    results["conditioning"] = section_conditioning()
    results["marginalization_duplication_union"] = section_marginalization_duplication_union()
    results["clustering"] = section_clustering()
    results["entropy_counterexample"] = section_entropy_counterexample()
    results["entropy_finite_census"] = section_entropy_finite_census()
    results["matroid"] = section_matroid()
    results["tensor"] = section_tensor()

    summary = {
        "bijection_obstructions_binary": results["examples_and_bijection"]["bijection_invariance_census"]["binary_2x2x2"]["obstructions"],
        "bijection_obstructions_ternary": results["examples_and_bijection"]["bijection_invariance_census"]["ternary_binary_3x2"]["obstructions"],
        "obs_coarsening_violations": results["observation_coarsening_and_quotient"]["observation_coarsening_census"]["violations"],
        "quotient_kappa_violations": results["observation_coarsening_and_quotient"]["relation_quotient_census"]["violations_kappa_nonincreasing"],
        "quotient_L1_violations": results["observation_coarsening_and_quotient"]["relation_quotient_census"]["violations_L1_nonincreasing"],
        "conditioning_violations": results["conditioning"]["census"]["violations"],
        "marginalization_violations": results["marginalization_duplication_union"]["marginalization_census"]["violations"],
        "duplication_violations": results["marginalization_duplication_union"]["duplication_census"]["violations"],
        "union_violations": results["marginalization_duplication_union"]["union_census"]["violations"],
        "clustering_lift_violations": results["clustering"]["census"]["lift_violations"],
        "entropy_pair_kappa2": [results["entropy_counterexample"]["dyadic"]["kappa2"],
                                results["entropy_counterexample"]["triadic"]["kappa2"]],
        "entropy_pair_survival_equal": results["entropy_counterexample"]["dyadic"]["survival_half"]
        == results["entropy_counterexample"]["triadic"]["survival_half"],
        "tensor_ghz_w_cut_ranks_identical": results["tensor"]["cut_ranks_identical"],
    }
    results["summary"] = summary

    out = HERE / "data" / "g2_results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print("wrote", out)
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
