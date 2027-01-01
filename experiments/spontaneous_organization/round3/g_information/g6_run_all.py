"""Deterministic exact study for Round-3 G6.

Generates data/g6_results.json: exact blind pairs, representation-invariance
censuses, coarse-graining monotonicity censuses and structural-invariant checks.

All objects are finite and exact. No floating point, randomness or wall clock
is used.  Run:
    python3 experiments/spontaneous_organization/round3/g_information/g6_run_all.py
"""
from __future__ import annotations

import itertools
import json
import os
import sys
from fractions import Fraction
from typing import Dict, FrozenSet, Iterable, List, Sequence, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import g6_core as g6  # noqa: E402

Relation = FrozenSet[Tuple[int, ...]]


# ---------------------------------------------------------------------------
# serialization helpers
# ---------------------------------------------------------------------------

def rel_json(C: Relation) -> List[List[int]]:
    return [list(t) for t in sorted(C)]


def frac_json(x: Fraction | None):
    if x is None:
        return None
    x = Fraction(x)
    return str(x) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def obj_json(x):
    if isinstance(x, Fraction):
        return frac_json(x)
    if isinstance(x, tuple):
        return [obj_json(v) for v in x]
    if isinstance(x, list):
        return [obj_json(v) for v in x]
    if isinstance(x, dict):
        return {str(k): obj_json(v) for k, v in x.items()}
    return x


# ---------------------------------------------------------------------------
# exact blind-pair certificates
# ---------------------------------------------------------------------------

P1_A = frozenset([
    (0, 0, 0, 1, 1), (0, 0, 1, 0, 1), (0, 1, 0, 0, 1), (0, 1, 0, 1, 1),
    (0, 1, 1, 1, 0), (1, 0, 0, 0, 0), (1, 0, 0, 1, 1), (1, 0, 1, 1, 0),
    (1, 1, 0, 0, 1), (1, 1, 0, 1, 0),
])
P1_B = frozenset([
    (0, 0, 0, 1, 1), (0, 0, 1, 0, 1), (0, 1, 0, 0, 1), (0, 1, 0, 1, 1),
    (0, 1, 1, 1, 0), (1, 0, 0, 0, 1), (1, 0, 0, 1, 0), (1, 0, 1, 1, 0),
    (1, 1, 0, 0, 0), (1, 1, 0, 1, 1),
])

P2_A = frozenset([
    (0, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 1), (0, 1, 1, 0), (0, 1, 1, 1),
    (1, 0, 0, 0), (1, 0, 0, 1), (1, 0, 1, 1), (1, 1, 0, 0),
])
P2_B = frozenset([
    (0, 0, 0, 1), (0, 0, 1, 0), (0, 1, 0, 0), (0, 1, 0, 1), (0, 1, 1, 0),
    (1, 0, 0, 0), (1, 0, 0, 1), (1, 0, 1, 0), (1, 1, 1, 1),
])

PARITY3 = frozenset([(0, 0, 0), (1, 1, 1)])
PARITY3_FLIP0 = frozenset([(1, 0, 0), (0, 1, 1)])


def target_table(C: Relation) -> Dict[str, object]:
    n = g6.arity(C)
    return {
        "arity": n,
        "size": len(C),
        "decodable_size_profile": list(g6.decodable_size_profile(C, n)),
        "decodable_erasure_masks": list(g6.decodable_erasure_subsets(C, n)),
        "difference_support_masks": sorted(g6.difference_supports(C)),
        "survival_p_half": frac_json(g6.survival_probability(C, n, Fraction(1, 2))),
        "survival_p_third": frac_json(g6.survival_probability(C, n, Fraction(1, 3))),
        "survival_p_quarter": frac_json(g6.survival_probability(C, n, Fraction(1, 4))),
        "expected_rounds_p_half": frac_json(g6.expected_extinction_rounds(C, n, Fraction(1, 2))),
        "capacity_k1": g6.capacity(C, 1),
        "capacity_k2": g6.capacity(C, 2),
        "component_size_profile_k1": list(g6.component_size_profile(C, 1)),
        "read_arity_profile": list(g6.read_arity_profile(C, n)),
        "hamming_distance_multiset": list(g6.hamming_distance_multiset(C, n)),
        "hamming_graph_k1_degree_sequence": list(
            sorted(sum(1 for y in C if sum(a != b for a, b in zip(x, y)) == 1) for x in C)
        ),
        "relabel_canonical_form": rel_json(frozenset(g6.canonical_relabel_form(C))),
    }


def blind_pair_record(
    pair_id: str,
    description: str,
    A: Relation,
    B: Relation,
    ties_extra: Sequence[str],
    differs: Sequence[str],
) -> Dict[str, object]:
    assert g6.standard_vector_equal(A, B), pair_id + ": standard vector differs"
    assert not g6.are_relabel_equivalent(A, B), pair_id + ": relabel equivalent"
    sta = g6.standard_invariant_json(A)
    return {
        "pair_id": pair_id,
        "description": description,
        "support_A": rel_json(A),
        "support_B": rel_json(B),
        "standard_invariant_equal": True,
        "standard_invariant": sta,
        "representative_standard_fields_shared": list(ties_extra),
        "distinguishing_quantities": list(differs),
        "targets_A": target_table(A),
        "targets_B": target_table(B),
    }


def build_blind_pairs() -> Dict[str, object]:
    p1 = blind_pair_record(
        "P1_persistence_blind_n5",
        "Two binary 5-site supports (size 10) related by a parity trade on sites "
        "{1,3,4} with sites (0,2) fixed at (1,0).  Every entry of the declared "
        "standard vector ties, including all pairwise marginal count profiles, all "
        "r-wise closure losses, exact uniform total correlation, all cut flattening "
        "ranks, Boolean rank and the Hamming distance multiset; one-round erasure "
        "survival and read arity differ.",
        P1_A,
        P1_B,
        ties_extra=[
            "capacity_k1=6",
            "capacity_k2=1",
            "hamming_distance_multiset",
            "GF(2)-linear repair feasibility at site4 (both False)",
        ],
        differs=[
            "decodable_size_profile",
            "decodable_erasure_masks",
            "difference_support_masks",
            "survival_probability",
            "expected_extinction_rounds",
            "read_arity_profile",
        ],
    )
    p1["parity_trade"] = {
        "sites": [1, 3, 4],
        "fixed_sites": {"0": 1, "2": 0},
        "explanation": (
            "On the fixed external-coordinate subcube (0,2)=(1,0), C_A carries the "
            "four even-parity assignments of (x1,x3,x4) and C_B the four odd-parity "
            "assignments.  Even and odd 3-cubes have identical 1- and 2-marginal "
            "counts; external-fixed pairs also preserve cross marginals, so all "
            "1- and 2-marginals tie."
        ),
    }
    p2 = blind_pair_record(
        "P2_capacity_blind_n4",
        "Two binary 4-site supports (size 9) with identical standard vector, "
        "identical full difference-support family (all 15 nonempty masks), identical "
        "decodable-size profile and identical erasure survival.  Known-single-site "
        "damage capacity cc(G_1) differs: C_A is one Hamming component; C_B has an "
        "isolated state (1,1,1,1) and a component of size 8.",
        P2_A,
        P2_B,
        ties_extra=[
            "difference_support_family (all 15 nonempty masks)",
            "decodable_size_profile=(1,0,0,0,0)",
            "survival_p_half=1/16",
            "expected_extinction_rounds_p_half=16/15",
            "capacity_k2=1",
            "read_arity_profile=(None,None,None,None)",
        ],
        differs=[
            "capacity_k1 (1 vs 2)",
            "component_size_profile_k1",
            "hamming_graph_k1_degree_sequence",
        ],
    )
    p2["component_detail"] = {
        "A_components": [[list(t) for t in comp] for comp in g6.damage_components(P2_A, 1)],
        "B_components": [[list(t) for t in comp] for comp in g6.damage_components(P2_B, 1)],
    }
    return {"P1": p1, "P2": p2}


# ---------------------------------------------------------------------------
# representation-invariance census
# ---------------------------------------------------------------------------

def enumerate_nonempty(domains) -> Iterable[Relation]:
    tuples = list(itertools.product(*domains))
    for mask in range(1, 1 << len(tuples)):
        yield frozenset(tuples[i] for i in range(len(tuples)) if (mask >> i) & 1)


def relabel_invariance_census() -> Dict[str, object]:
    dom = ((0, 1), (0, 1), (0, 1))
    n = 3
    rels = list(enumerate_nonempty(dom))
    # Precompute exact invariant data for every relation on 2^3.
    cache = {}
    for C in rels:
        cache[C] = {
            "standard": g6.standard_invariant(C),
            "decprof": g6.decodable_size_profile(C, n),
            "survival": g6.survival_probability(C, n, Fraction(1, 2)),
            "cap1": g6.capacity(C, 1),
            "cap2": g6.capacity(C, 2),
            "readarity": tuple(sorted((-1 if v is None else v) for v in g6.read_arity_profile(C, n))),
            "delta": g6.difference_supports(C),
            "canon": g6.canonical_relabel_form(C),
        }
    perms = list(itertools.permutations(range(n)))
    flips = list(itertools.product((0, 1), repeat=n))

    def map_mask(D: int, perm: Sequence[int]) -> int:
        # new site j reads old site perm[j]; old i goes to new j with perm[j]==i
        out = 0
        for j in range(n):
            if (D >> perm[j]) & 1:
                out |= 1 << j
        return out

    mismatches = {
        "standard": 0, "decprof": 0, "survival": 0, "cap1": 0, "cap2": 0,
        "readarity": 0, "delta": 0, "canon": 0,
    }
    transforms = 0
    for C in rels:
        base = cache[C]
        for perm in perms:
            for flip in flips:
                T = g6.permute_sites(C, perm, [{v: v ^ flip[j] for v in (0, 1)} for j in range(n)])
                assert T in cache, "permuted relation outside 2^3 universe"
                got = cache[T]
                transforms += 1
                if base["standard"] != got["standard"]:
                    mismatches["standard"] += 1
                for key in ("decprof", "survival", "cap1", "cap2", "readarity", "canon"):
                    if base[key] != got[key]:
                        mismatches[key] += 1
                mapped_delta = frozenset(map_mask(D, perm) for D in base["delta"])
                if mapped_delta != got["delta"]:
                    mismatches["delta"] += 1
    return {
        "domain": "2x2x2",
        "relations_checked": len(rels),
        "coordinate_permutations": len(perms),
        "symbol_flips_per_site": 2,
        "transformations_checked": transforms,
        "mismatches": mismatches,
        "expanded_TC_identity_checked_on": "2x2, 3x2, 2x2x2 (duplication census)",
    }


# ---------------------------------------------------------------------------
# quotient / marginalization / conditioning / duplication censuses
# ---------------------------------------------------------------------------

def _delta3(x: int, y: int) -> int:
    """0 = decrease, 1 = same, 2 = increase for comparable numeric values."""
    return 0 if y < x else (1 if y == x else 2)


def _wait_tc_delta(x: Dict[int, Fraction], y: Dict[int, Fraction]) -> int:
    """0 = output TC lower, 1 = equal, 2 = output TC higher."""
    s = g6.log2_cmp(y, x)
    return 0 if s < 0 else (1 if s == 0 else 2)


def quotient_census() -> Dict[str, object]:
    dom = ((0, 1, 2), (0, 1), (0, 1))
    n = 3
    rels = list(enumerate_nonempty(dom))
    surjections = [
        {0: 0, 1: 0, 2: 1}, {0: 0, 1: 1, 2: 0}, {0: 1, 1: 0, 2: 0},
        {0: 0, 1: 1, 2: 1}, {0: 1, 1: 0, 2: 1}, {0: 1, 1: 1, 2: 0},
    ]
    keys = ["cap1", "cap2", "L1", "L2", "L3", "TC", "survival"]
    counts = {k: [0, 0, 0] for k in keys}  # decrease, same, increase
    cut_inc = 0
    cut_same = 0
    cut_dec = 0
    trans_with_cut_inc = 0
    transforms = 0
    for C in rels:
        in_cap1 = g6.capacity(C, 1)
        in_cap2 = g6.capacity(C, 2)
        in_loss = g6.loss_profile(C, n)
        in_tc = g6.uniform_tc_exact(C, n)
        in_surv = g6.survival_probability(C, n, Fraction(1, 2))
        in_cuts = g6.all_cut_ranks(C, n)
        for q in surjections:
            Q = g6.quotient_site(C, 0, q)
            transforms += 1
            vals = {
                "cap1": _delta3(in_cap1, g6.capacity(Q, 1)),
                "cap2": _delta3(in_cap2, g6.capacity(Q, 2)),
                "L1": _delta3(in_loss[1], g6.loss_profile(Q, n)[1]),
                "L2": _delta3(in_loss[2], g6.loss_profile(Q, n)[2]),
                "L3": _delta3(in_loss[3], g6.loss_profile(Q, n)[3]),
                "TC": _wait_tc_delta(in_tc, g6.uniform_tc_exact(Q, n)),
                "survival": _delta3(in_surv, g6.survival_probability(Q, n, Fraction(1, 2))),
            }
            for k, d in vals.items():
                counts[k][d] += 1
            out_cuts = g6.all_cut_ranks(Q, n)
            any_inc = False
            for key in sorted(in_cuts):
                di = _delta3(in_cuts[key], out_cuts[key])
                if di == 2:
                    cut_inc += 1
                    any_inc = True
                elif di == 1:
                    cut_same += 1
                else:
                    cut_dec += 1
            if any_inc:
                trans_with_cut_inc += 1
    return {
        "domain": "3x2x2 -> 2x2x2 (site-0 surjection; 6 maps)",
        "relations": len(rels),
        "transforms": transforms,
        "counts_decrease_same_increase": {k: counts[k] for k in keys},
        "cut_rank_cut_by_cut": {
            "pair_comparisons": cut_dec + cut_same + cut_inc,
            "decrease": cut_dec, "same": cut_same, "increase": cut_inc,
        },
        "transforms_with_any_cut_rank_increase": trans_with_cut_inc,
        "assertions": {
            "cap1_non_increasing": counts["cap1"][2] == 0,
            "cap2_non_increasing": counts["cap2"][2] == 0,
            "L1_non_increasing": counts["L1"][2] == 0,
            "L2_not_monotone": counts["L2"][2] > 0,
            "TC_not_monotone": counts["TC"][2] > 0 and counts["TC"][0] > 0,
            "survival_not_monotone": counts["survival"][2] > 0 and counts["survival"][0] > 0,
        },
    }


def marginal_census() -> Dict[str, object]:
    dom = ((0, 1, 2), (0, 1), (0, 1))
    n = 3
    rels = list(enumerate_nonempty(dom))
    keys = ["cap1", "cap2", "L1", "TC", "survival"]
    counts = {k: [0, 0, 0] for k in keys}
    transforms = 0
    for C in rels:
        in_cap1 = g6.capacity(C, 1)
        in_cap2 = g6.capacity(C, 2)
        in_l1 = g6.projection_loss(C, n)
        in_tc = g6.uniform_tc_exact(C, n)
        in_surv = g6.survival_probability(C, n, Fraction(1, 2))
        for site in range(n):
            M = g6.marginalize_site(C, site)
            m = n - 1
            transforms += 1
            vals = {
                "cap1": _delta3(in_cap1, g6.capacity(M, 1)),
                "cap2": _delta3(in_cap2, g6.capacity(M, 2)),
                "L1": _delta3(in_l1, g6.projection_loss(M, m)),
                "TC": _wait_tc_delta(in_tc, g6.uniform_tc_exact(M, m)),
                "survival": _delta3(in_surv, g6.survival_probability(M, m, Fraction(1, 2))),
            }
            for k, d in vals.items():
                counts[k][d] += 1
    return {
        "domain": "3x2x2 -> marginal over each of 3 sites",
        "relations": len(rels),
        "transforms": transforms,
        "counts_decrease_same_increase": counts,
        "assertions": {
            "cap1_non_increasing": counts["cap1"][2] == 0,
            "cap2_non_increasing": counts["cap2"][2] == 0,
            "L1_non_increasing": counts["L1"][2] == 0,
            "TC_not_monotone": counts["TC"][2] > 0 and counts["TC"][0] > 0,
            "survival_not_monotone": counts["survival"][2] > 0,
        },
    }


def condition_census() -> Dict[str, object]:
    dom = ((0, 1, 2), (0, 1), (0, 1))
    n = 3
    rels = list(enumerate_nonempty(dom))
    keys = ["cap1", "cap2", "L1", "TC", "survival"]
    counts = {k: [0, 0, 0] for k in keys}
    transforms = 0
    for C in rels:
        in_cap1 = g6.capacity(C, 1)
        in_cap2 = g6.capacity(C, 2)
        in_l1 = g6.projection_loss(C, n)
        in_tc = g6.uniform_tc_exact(C, n)
        in_surv = g6.survival_probability(C, n, Fraction(1, 2))
        for site in range(n):
            for val in sorted({t[site] for t in C}):
                S = g6.condition_site(C, site, val)
                m = n - 1
                transforms += 1
                vals = {
                    "cap1": _delta3(in_cap1, g6.capacity(S, 1)),
                    "cap2": _delta3(in_cap2, g6.capacity(S, 2)),
                    "L1": _delta3(in_l1, g6.projection_loss(S, m)),
                    "TC": _wait_tc_delta(in_tc, g6.uniform_tc_exact(S, m)),
                    "survival": _delta3(in_surv, g6.survival_probability(S, m, Fraction(1, 2))),
                }
                for k, d in vals.items():
                    counts[k][d] += 1
    return {
        "domain": "3x2x2 -> slice at each site and used value",
        "relations": len(rels),
        "transforms": transforms,
        "counts_decrease_same_increase": counts,
        "assertions": {
            "L1_non_increasing": counts["L1"][2] == 0,
            "cap1_can_increase": counts["cap1"][2] > 0,
            "TC_not_monotone": counts["TC"][2] > 0,
            "survival_can_increase": counts["survival"][2] > 0,
        },
    }


def duplication_census() -> Dict[str, object]:
    domains = [((0, 1), (0, 1)), ((0, 1, 2), (0, 1)), ((0, 1), (0, 1), (0, 1))]
    rels = []
    for dom in domains:
        for C in enumerate_nonempty(dom):
            rels.append(C)
    cap1 = [0, 0]  # same, increase
    cap2 = [0, 0]
    br = [0, 0, 0]  # decrease, same, increase (assert decrease 0)
    surv = [0, 0, 0]
    cut_changed = 0
    size_ok = l1_formula_ok = tc_identity_ok = 0
    transforms = 0
    for C in rels:
        n = g6.arity(C)
        in_tc = g6.uniform_tc_exact(C, n)
        in_surv = g6.survival_probability(C, n, Fraction(1, 2))
        in_br = g6.boolean_rank(C, n)
        in_cuts = tuple(sorted(g6.all_cut_ranks(C, n).values()))
        for site in range(n):
            D = g6.duplicate_site(C, site)
            transforms += 1
            if len(D) == len(C):
                size_ok += 1
            pii = len({t[site] for t in C})
            if g6.projection_loss(D, n + 1) == pii * g6.box_size(C, n) - len(C):
                l1_formula_ok += 1
            counts: Dict[int, int] = {}
            for t in C:
                counts[t[site]] = counts.get(t[site], 0) + 1
            H = g6.entropy_from_counts(list(counts.values()))
            if g6.log2_cmp(g6.uniform_tc_exact(D, n + 1), g6.add_log2(in_tc, H)) == 0:
                tc_identity_ok += 1
            dcap1 = _delta3(g6.capacity(C, 1), g6.capacity(D, 1))
            dcap2 = _delta3(g6.capacity(C, 2), g6.capacity(D, 2))
            assert dcap1 >= 1 and dcap2 >= 1, "duplication decreased capacity"
            cap1[1 if dcap1 == 2 else 0] += 1
            cap2[1 if dcap2 == 2 else 0] += 1
            dbr = _delta3(in_br, g6.boolean_rank(D, n + 1))
            br[dbr] += 1
            dsurv = _delta3(in_surv, g6.survival_probability(D, n + 1, Fraction(1, 2)))
            surv[dsurv] += 1
            if tuple(sorted(g6.all_cut_ranks(D, n + 1).values())) != in_cuts:
                cut_changed += 1
    # Larger 3x2x2 duplication check for capacity and survival non-decrease.
    dom3 = ((0, 1, 2), (0, 1), (0, 1))
    n3_cases = 12285
    c1_dec = c2_dec = surv_dec = 0
    for C in enumerate_nonempty(dom3):
        n = 3
        s0 = g6.survival_probability(C, n, Fraction(1, 2))
        for site in range(n):
            D = g6.duplicate_site(C, site)
            if g6.capacity(D, 1) < g6.capacity(C, 1):
                c1_dec += 1
            if g6.capacity(D, 2) < g6.capacity(C, 2):
                c2_dec += 1
            if g6.survival_probability(D, n + 1, Fraction(1, 2)) < s0:
                surv_dec += 1
    return {
        "domains": ["2x2", "3x2", "2x2x2"],
        "relations": len(rels),
        "transforms": transforms,
        "size_invariant_ok": size_ok,
        "L1_formula_ok": l1_formula_ok,
        "L1_formula": "L1(dup_i C) = |pi_i(C)| * |box(C)| - |C|",
        "TC_identity_ok": tc_identity_ok,
        "TC_identity": "TC(dup_i C) = TC(C) + H(p_i) (exact log2-prime equality)",
        "capacity_k1_same_increase": cap1,
        "capacity_k2_same_increase": cap2,
        "boolean_rank_decrease_same_increase": br,
        "survival_decrease_same_increase": surv,
        "cut_rank_multiset_changed_transforms": cut_changed,
        "larger_3x2x2_check": {
            "transforms": n3_cases,
            "capacity_k1_decreases": c1_dec,
            "capacity_k2_decreases": c2_dec,
            "survival_decreases": surv_dec,
        },
        "assertions": {
            "all_size_invariant": size_ok == transforms,
            "all_L1_formula": l1_formula_ok == transforms,
            "all_TC_identity": tc_identity_ok == transforms,
            "boolean_rank_non_decreasing": br[0] == 0,
            "cap1_non_decreasing": c1_dec == 0 and cap1[0] + cap1[1] == transforms,
            "cap2_non_decreasing": c2_dec == 0 and cap2[0] + cap2[1] == transforms,
            "survival_non_decreasing_small": surv[0] == 0,
            "survival_non_decreasing_3x2x2": surv_dec == 0,
        },
    }


# ---------------------------------------------------------------------------
# structural checks: Delta -> decodability/read arity, Boolean rank, GF(2)
# ---------------------------------------------------------------------------

def structural_checks() -> Dict[str, object]:
    dom = ((0, 1), (0, 1), (0, 1))
    n = 3
    rels = list(enumerate_nonempty(dom))
    dec_mismatch = 0
    ra_mismatch = 0
    for C in rels:
        deltas = g6.difference_supports(C)
        formula = [E for E in range(1 << n) if all((D & E) != D for D in deltas)]
        if formula != g6.decodable_erasure_subsets(C, n):
            dec_mismatch += 1
        if g6.read_arity_profile(C, n) != g6.read_arity_bruteforce(C, n):
            ra_mismatch += 1
    # Boolean rank monotonicity under quotient on all 63 relations on 3x2.
    dom2 = ((0, 1, 2), (0, 1))
    surjections = [
        {0: 0, 1: 0, 2: 1}, {0: 0, 1: 1, 2: 0}, {0: 1, 1: 0, 2: 0},
        {0: 0, 1: 1, 2: 1}, {0: 1, 1: 0, 2: 1}, {0: 1, 1: 1, 2: 0},
    ]
    br_violations = 0
    br_checks = 0
    for C in enumerate_nonempty(dom2):
        b = g6.boolean_rank(C, 2)
        for q in surjections:
            Q = g6.quotient_site(C, 0, q)
            br_checks += 1
            if g6.boolean_rank(Q, 2) > b:
                br_violations += 1
    # GF(2)-linear repair feasibility (Round-2 G3 event model boundary).
    gf2 = {
        "parity3_all_sites_linear_repairable": [
            g6.linear_form_repair_possible(PARITY3, i, 3) for i in range(3)
        ],
        "parity3_flip_coord0_all_sites_linear_repairable": [
            g6.linear_form_repair_possible(PARITY3_FLIP0, i, 3) for i in range(3)
        ],
        "P1_site2_linear_repairable": g6.linear_form_repair_possible(P1_A, 2, 5),
        "P1_site4_linear_repairable": g6.linear_form_repair_possible(P1_A, 4, 5),
        "P1_flip_site4_linear_repairable": g6.linear_form_repair_possible(P1_B, 4, 5),
    }
    return {
        "domain": "2x2x2 (255 nonempty relations)",
        "delta_determines_decodable_subsets_relations_checked": len(rels),
        "delta_determines_decodable_subsets_mismatches": dec_mismatch,
        "read_arity_formula_vs_bruteforce_relations_checked": len(rels),
        "read_arity_formula_vs_bruteforce_mismatches": ra_mismatch,
        "boolean_rank_quotient_census_3x2": {
            "checks": br_checks,
            "violations": br_violations,
        },
        "gf2_linear_repair_boundary": gf2,
        "assertions": {
            "delta_complete_for_decodability": dec_mismatch == 0,
            "read_arity_complete_from_delta": ra_mismatch == 0,
            "boolean_rank_non_increasing_under_quotient": br_violations == 0,
            "gf2_repair_not_relabel_invariant": (
                all(gf2["parity3_all_sites_linear_repairable"])
                and not gf2["parity3_flip_coord0_all_sites_linear_repairable"][0]
            ),
            "gf2_repair_incomplete_for_decodability": (
                not gf2["P1_site2_linear_repairable"]
                and not gf2["P1_site4_linear_repairable"]
                and not gf2["P1_flip_site4_linear_repairable"]
            ),
        },
    }


# ---------------------------------------------------------------------------
# explicit monotonicity/counterexample witnesses
# ---------------------------------------------------------------------------

def witness_certificates() -> Dict[str, object]:
    out: Dict[str, object] = {}

    def rec(name: str, C: Relation, op: str, params, before: Dict[str, object], after: Dict[str, object]):
        out[name] = {
            "support_before": rel_json(C),
            "operation": op,
            "params": params,
            "values_before": before,
            "values_after": after,
        }

    # quotient: TC increase
    C = frozenset([(0, 0, 1), (1, 0, 0), (2, 0, 0)])
    q = {0: 1, 1: 0, 2: 0}
    Q = g6.quotient_site(C, 0, q)
    rec("quotient_TC_increase", C, "surjective local quotient site0", {"q": q},
        {"TC": g6.log2_dict(g6.uniform_tc_exact(C, 3)), "survival_p_half": frac_json(g6.survival_probability(C, 3, Fraction(1, 2)))},
        {"TC": g6.log2_dict(g6.uniform_tc_exact(Q, 3)), "support_after": rel_json(Q), "TC_higher": g6.log2_cmp(g6.uniform_tc_exact(Q, 3), g6.uniform_tc_exact(C, 3)) > 0})
    # quotient: survival increase and decrease
    C = frozenset([(0, 0, 0), (1, 0, 0)])
    q = {0: 0, 1: 0, 2: 1}
    Q = g6.quotient_site(C, 0, q)
    rec("quotient_survival_increase", C, "surjective local quotient site0", {"q": q},
        {"survival_p_half": frac_json(g6.survival_probability(C, 3, Fraction(1, 2))), "size": len(C)},
        {"support_after": rel_json(Q), "survival_p_half": frac_json(g6.survival_probability(Q, 3, Fraction(1, 2))), "size": len(Q),
         "survival_higher": g6.survival_probability(Q, 3, Fraction(1, 2)) > g6.survival_probability(C, 3, Fraction(1, 2))})
    C = frozenset([(0, 0, 0), (1, 1, 1)])
    q = {0: 0, 1: 0, 2: 1}
    Q = g6.quotient_site(C, 0, q)
    rec("quotient_survival_decrease", C, "surjective local quotient site0", {"q": q},
        {"survival_p_half": frac_json(g6.survival_probability(C, 3, Fraction(1, 2)))},
        {"support_after": rel_json(Q), "survival_p_half": frac_json(g6.survival_probability(Q, 3, Fraction(1, 2))),
         "survival_lower": g6.survival_probability(Q, 3, Fraction(1, 2)) < g6.survival_probability(C, 3, Fraction(1, 2))})
    # quotient: L2 increase while L1 decreases
    C = frozenset([(0, 1, 0), (1, 0, 1), (2, 0, 0)])
    q = {0: 0, 1: 0, 2: 1}
    Q = g6.quotient_site(C, 0, q)
    rec("quotient_L2_increase_L1_decrease", C, "surjective local quotient site0", {"q": q},
        {"L_profile": list(g6.loss_profile(C, 3).values())},
        {"support_after": rel_json(Q), "L_profile": list(g6.loss_profile(Q, 3).values()),
         "L2_increased": g6.loss_profile(Q, 3)[2] > g6.loss_profile(C, 3)[2],
         "L1_decreased": g6.loss_profile(Q, 3)[1] < g6.loss_profile(C, 3)[1]})
    # marginalization: TC and survival increase
    C = frozenset([(0, 1, 0), (0, 1, 1), (1, 1, 0), (1, 1, 1), (2, 0, 0)])
    M = g6.marginalize_site(C, 2)
    rec("marginal_TC_increase", C, "marginalize site2", {},
        {"TC": g6.log2_dict(g6.uniform_tc_exact(C, 3))},
        {"support_after": rel_json(M), "TC": g6.log2_dict(g6.uniform_tc_exact(M, 2)),
         "TC_higher": g6.log2_cmp(g6.uniform_tc_exact(M, 2), g6.uniform_tc_exact(C, 3)) > 0})
    C = frozenset([(0, 0, 0), (0, 0, 1)])
    M = g6.marginalize_site(C, 2)
    rec("marginal_survival_increase", C, "marginalize site2", {},
        {"survival_p_half": frac_json(g6.survival_probability(C, 3, Fraction(1, 2)))},
        {"support_after": rel_json(M), "survival_p_half": frac_json(g6.survival_probability(M, 2, Fraction(1, 2))),
         "survival_higher": g6.survival_probability(M, 2, Fraction(1, 2)) > g6.survival_probability(C, 3, Fraction(1, 2))})
    # conditioning: capacity increase, TC increase, survival increase
    C = frozenset([(0, 0, 0), (0, 1, 0), (0, 1, 1), (1, 0, 0), (1, 0, 1)])
    S = g6.condition_site(C, 2, 1)
    rec("condition_capacity_increase", C, "slice coord2=1", {"value": 1},
        {"capacity_k1": g6.capacity(C, 1)},
        {"support_after": rel_json(S), "capacity_k1": g6.capacity(S, 1),
         "capacity_higher": g6.capacity(S, 1) > g6.capacity(C, 1)})
    C = frozenset([(0, 0, 1), (0, 1, 0), (0, 1, 1), (1, 0, 0)])
    S = g6.condition_site(C, 2, 0)
    rec("condition_TC_increase", C, "slice coord2=0", {"value": 0},
        {"TC": g6.log2_dict(g6.uniform_tc_exact(C, 3))},
        {"support_after": rel_json(S), "TC": g6.log2_dict(g6.uniform_tc_exact(S, 2)),
         "TC_higher": g6.log2_cmp(g6.uniform_tc_exact(S, 2), g6.uniform_tc_exact(C, 3)) > 0})
    C = frozenset([(0, 0, 0), (0, 0, 1)])
    S = g6.condition_site(C, 2, 0)
    rec("condition_survival_increase", C, "slice coord2=0", {"value": 0},
        {"survival_p_half": frac_json(g6.survival_probability(C, 3, Fraction(1, 2)))},
        {"support_after": rel_json(S), "survival_p_half": frac_json(g6.survival_probability(S, 2, Fraction(1, 2))),
         "survival_higher": g6.survival_probability(S, 2, Fraction(1, 2)) > g6.survival_probability(C, 3, Fraction(1, 2))})
    # duplication: L1/TC/survival/boolean-rank/cut-rank changes
    C = frozenset([(0, 0), (0, 1)])
    D = g6.duplicate_site(C, 1)
    rec("duplication_all_changes", C, "duplicate site1", {"site": 1},
        {"size": len(C), "L1": g6.projection_loss(C, 2), "TC": g6.log2_dict(g6.uniform_tc_exact(C, 2)),
         "boolean_rank": g6.boolean_rank(C, 2), "cut_ranks": sorted(g6.all_cut_ranks(C, 2).values()),
         "survival_p_half": frac_json(g6.survival_probability(C, 2, Fraction(1, 2)))},
        {"support_after": rel_json(D), "size": len(D), "L1": g6.projection_loss(D, 3),
         "TC": g6.log2_dict(g6.uniform_tc_exact(D, 3)), "boolean_rank": g6.boolean_rank(D, 3),
         "cut_ranks": sorted(g6.all_cut_ranks(D, 3).values()),
         "survival_p_half": frac_json(g6.survival_probability(D, 3, Fraction(1, 2)))})
    # cut flattening rank increase under a local quotient (outside 3x2x2 census)
    C = frozenset([
        (0, 0, 0, 0), (0, 0, 0, 1), (0, 0, 1, 0), (0, 0, 1, 1), (0, 1, 1, 0),
        (1, 0, 0, 0), (1, 0, 0, 1), (1, 0, 1, 0), (1, 1, 0, 0), (1, 1, 1, 1),
        (2, 0, 0, 0), (2, 1, 0, 1),
    ])
    q = {0: 0, 1: 1, 2: 1}
    Q = g6.quotient_site(C, 0, q)
    rec("quotient_cut_rank_increase_n4", C, "surjective local quotient site0", {"q": q},
        {"size": len(C), "all_cut_ranks": g6.all_cut_ranks(C, 4)},
        {"support_after": rel_json(Q), "size": len(Q), "all_cut_ranks": g6.all_cut_ranks(Q, 4),
         "cut_02_increased": g6.all_cut_ranks(Q, 4)["02|13"] > g6.all_cut_ranks(C, 4)["02|13"]})
    return out


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    print("building blind pairs ...")
    blind = build_blind_pairs()
    print("relabel invariance census ...")
    relab = relabel_invariance_census()
    print("quotient census ...")
    quot = quotient_census()
    print("marginal census ...")
    marg = marginal_census()
    print("conditioning census ...")
    cond = condition_census()
    print("duplication census ...")
    dup = duplication_census()
    print("structural checks ...")
    struct = structural_checks()
    print("witness certificates ...")
    wit = witness_certificates()

    # assertions on all headline claims
    assert relab["mismatches"] == {k: 0 for k in relab["mismatches"]}
    assert all(quot["assertions"].values()), quot["assertions"]
    assert all(marg["assertions"].values()), marg["assertions"]
    assert all(cond["assertions"].values()), cond["assertions"]
    assert all(dup["assertions"].values()), dup["assertions"]
    assert all(struct["assertions"].values()), struct["assertions"]
    for k, w in wit.items():
        for flag in ("TC_higher", "survival_higher", "survival_lower", "L2_increased",
                     "L1_decreased", "capacity_higher", "cut_02_increased"):
            if flag in w["values_after"]:
                assert w["values_after"][flag], (k, flag)

    results = {
        "schema": "round3_g6_representation_blind_pairs_v1",
        "declarations": {
            "support_relation": "finite nonempty C subset of finite product of local alphabets",
            "relabel_equivalence": "coordinate permutations and local symbol bijections",
            "standard_vector_fields": [
                "arity", "alphabet_multiset", "size", "marginal_profile_1",
                "pair_marginal_canonical_multiset", "rwise_loss_profile",
                "uniform_TC", "cut_rank_multiset", "boolean_rank",
                "min_distance", "hamming_distance_multiset",
            ],
            "survival_model": "i.i.d. per-site erasure probability p; repair iff projection onto unerased sites is injective; exact rational one-round survival",
            "capacity_model": "cc(G_k): components of Hamming-distance [1,k] graph (known single-site damage k=1; unknown single-site overwrite k=2)",
            "read_arity": "minimal number of survivor sites determining an erased site; determined by difference-support hitting sets",
            "arithmetic": "integers, Fractions and exact Q-linear log2(prime) expressions",
        },
        "blind_pairs": blind,
        "relabel_invariance_census": relab,
        "coarse_graining_census": {
            "quotient": quot, "marginalization": marg,
            "conditioning": cond, "duplication": dup,
        },
        "structural_checks": struct,
        "witness_certificates": wit,
    }
    outdir = os.path.join(HERE, "data")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "g6_results.json")
    with open(path, "w") as f:
        json.dump(results, f, indent=2, sort_keys=True)
        f.write("\n")
    print("wrote", path)
    print("quotient counts:", quot["counts_decrease_same_increase"])
    print("marginal counts:", marg["counts_decrease_same_increase"])
    print("condition counts:", cond["counts_decrease_same_increase"])
    print("dup cap/br/surv:", dup["capacity_k1_same_increase"], dup["boolean_rank_decrease_same_increase"], dup["survival_decrease_same_increase"])


if __name__ == "__main__":
    main()
