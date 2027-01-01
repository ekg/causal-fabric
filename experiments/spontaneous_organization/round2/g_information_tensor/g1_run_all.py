#!/usr/bin/env python3
"""Deterministic exact computation for Round-2 Program G1.

Writes data/g1_results.json.  Reads committed Round-1 Lane G sources/arithmetic
read-only and never modifies files outside this G1 artifact set.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from experiments.spontaneous_organization.round2.g_information_tensor import g1_core as c


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def l1(E, domains):
    return c.projection_loss_L1(frozenset(E), domains)


def tc_record(E, domains):
    return c.tc_json(frozenset(E), domains)


# ---------------------------------------------------------------------------
# 1. Core exact objects and blindness/correlation families
# ---------------------------------------------------------------------------

def core_examples() -> dict:
    out = {}

    parity = {}
    for n in range(2, 9):
        E = c.parity_code(n)
        doms = ((0, 1),) * n
        parity[str(n)] = {
            "size": len(E),
            "box_size": c.box_size(E),
            "L1": l1(E, doms),
            "known_capacity_k1": c.capacity(E, 1),
            "unknown_overwrite_capacity_k2": c.capacity(E, 2),
            "min_distance": c.min_distance(E),
            "tc": tc_record(E, doms),
            "cut_flattening_ranks": {str(k): v for k, v in c.all_bipartition_ranks(E, n).items()},
        }
    out["parity_family"] = parity

    lshape = frozenset({(0, 0), (0, 1), (1, 0)})
    doms2 = ((0, 1), (0, 1))
    out["l_shape"] = {
        "support": sorted(lshape),
        "size": len(lshape),
        "L1": l1(lshape, doms2),
        "known_capacity_k1": c.capacity(lshape, 1),
        "unknown_overwrite_capacity_k2": c.capacity(lshape, 2),
        "is_box": c.is_box(lshape, doms2),
        "tc": tc_record(lshape, doms2),
        "flat_rank_cut1": c.flattening_rank(lshape, [0], 2),
    }

    connected33 = frozenset({
        (0, 0), (0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)
    })
    doms33 = ((0, 1, 2), (0, 1, 2))
    out["connected_3x3"] = {
        "support": sorted(connected33),
        "size": len(connected33),
        "L1": l1(connected33, doms33),
        "known_capacity_k1": c.capacity(connected33, 1),
        "is_box": c.is_box(connected33, doms33),
        "flat_rank_cut1": c.flattening_rank(connected33, [0], 2),
    }

    full_boxes = {}
    for name, doms in [("2x2", ((0, 1), (0, 1))), ("2x2x2", ((0, 1),) * 3)]:
        E = frozenset(product(*doms))
        full_boxes[name] = {
            "size": len(E),
            "L1": l1(E, doms),
            "known_capacity_k1": c.capacity(E, 1),
            "unknown_overwrite_capacity_k2": c.capacity(E, 2),
            "flat_rank_cut1": c.flattening_rank(E, [0], len(doms)),
        }
    out["full_boxes"] = full_boxes

    codes = {}
    code_specs = [
        ("rep3", c.repetition_3_code(), 3),
        ("code_5_2_3", c.code_5_2_3(), 5),
        ("shortened_hamming_6_3_3", c.shortened_hamming_6_3_3(), 6),
        ("hamming_7_4_3", c.hamming_7_4_3_code(), 7),
    ]
    for name, E, n in code_specs:
        doms = ((0, 1),) * n
        codes[name] = {
            "size": len(E),
            "min_distance": c.min_distance(E),
            "known_capacity_k1": c.capacity(E, 1),
            "unknown_overwrite_capacity_k2": c.capacity(E, 2),
            "L1": l1(E, doms),
            "tc": tc_record(E, doms),
            "cut_flattening_ranks": {str(k): v for k, v in c.all_bipartition_ranks(E, n).items()},
        }
    out["codes"] = codes
    return out


# ---------------------------------------------------------------------------
# 2. Exact damage-graph / box-separation checks
# ---------------------------------------------------------------------------

def damage_theorem_checks() -> dict:
    # Box separation lemma on all nonempty boxes in (2,2,2) and (3,2), k=1,2.
    box_checks = {}
    for label, doms in [("2x2x2", ((0, 1),) * 3), ("3x2", ((0, 1, 2), (0, 1)))]:
        boxes = c.all_boxes_in_domain(doms)
        mismatches = {1: 0, 2: 0}
        checked = {1: 0, 2: 0}
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                A, B = boxes[i], boxes[j]
                for k in (1, 2):
                    checked[k] += 1
                    actual_free = c.separated_fibers(A, B, k)
                    lemma_free = c.boxes_separated(A, B, k)
                    if actual_free != lemma_free:
                        mismatches[k] += 1
        box_checks[label] = {
            "box_count": len(boxes),
            "pairs_checked_k1": checked[1],
            "pairs_checked_k2": checked[2],
            "box_separation_lemma_mismatches_k1": mismatches[1],
            "box_separation_lemma_mismatches_k2": mismatches[2],
        }

    # Damage-injectivity on components for all nonempty relations on 2^3:
    # for every i,v and every pair of distinct components, D_{i,v} images differ.
    doms = ((0, 1),) * 3
    checked = 0
    violations = 0
    for E in c.all_nonempty_relations(doms):
        comps = c.damage_components(E, 1)
        for i in range(3):
            for v in (0, 1):
                images = []
                for comp in comps:
                    imgs = set()
                    for t in comp:
                        u = list(t)
                        u[i] = v
                        imgs.add(tuple(u))
                    images.append(imgs)
                for a in range(len(comps)):
                    for b in range(a + 1, len(comps)):
                        checked += 1
                        if images[a] & images[b]:
                            violations += 1
    return {
        "box_separation_lemma": box_checks,
        "component_damage_injectivity_2x2x2": {
            "component_image_pairs_checked": checked,
            "collisions_violating_lemma": violations,
        },
    }


# ---------------------------------------------------------------------------
# 3. Exhaustive projection-loss census by capacity (binary)
# ---------------------------------------------------------------------------

def _binary_min_L1_by_capacity(n: int) -> dict:
    verts = list(product((0, 1), repeat=n))
    N = len(verts)
    neigh = [0] * N
    for i in range(N):
        for j in range(i + 1, N):
            if c.hamming_distance(verts[i], verts[j]) == 1:
                neigh[i] |= 1 << j
                neigh[j] |= 1 << i
    # precompute projection-value masks per coordinate per bit mask quickly
    # via direct loop over selected vertices (N <= 16 here).
    mins = {}
    for mask in range(1, 1 << N):
        rem = mask
        comps = 0
        while rem:
            comps += 1
            frontier = rem & -rem
            rem ^= frontier
            while frontier:
                nb = 0
                f = frontier
                while f:
                    bit = f & -f
                    idx = bit.bit_length() - 1
                    nb |= neigh[idx]
                    f ^= bit
                frontier = nb & rem
                rem ^= frontier
        size = mask.bit_count()
        box = 1
        for coord in range(n):
            vals = 0
            m = mask
            while m:
                bit = m & -m
                idx = bit.bit_length() - 1
                vals |= 1 << verts[idx][coord]
                m ^= bit
            box *= vals.bit_count()
        L = box - size
        if comps not in mins or L < mins[comps]:
            mins[comps] = L
    return dict(sorted(mins.items()))


def capacity_loss_census() -> dict:
    out = {}
    out["binary_2x2"] = {str(k): v for k, v in _binary_min_L1_by_capacity(2).items()}
    out["binary_2x2x2"] = {str(k): v for k, v in _binary_min_L1_by_capacity(3).items()}
    out["binary_2x2x2x2"] = {str(k): v for k, v in _binary_min_L1_by_capacity(4).items()}
    # mixed 3x2x2 using generic exhaustive
    mins = c.exhaustive_min_L1_by_capacity(((0, 1, 2), (0, 1), (0, 1)))
    out["mixed_3x2x2"] = {str(k): v for k, v in mins.items()}
    return out


# ---------------------------------------------------------------------------
# 4. Representation / coarse-graining operation censuses
# ---------------------------------------------------------------------------

def operation_census() -> dict:
    out = {}

    # Surjective local quotients 3 -> 2 on all nonempty 3x2 relations.
    dom = ((0, 1, 2), (0, 1))
    maps = [m for m in product((0, 1), repeat=3) if len(set(m)) == 2]
    cap_inc = cap_dec = cap_same = 0
    rank_inc = rank_dec = rank_same = 0
    cap_dec_wit = None
    for E in c.all_nonempty_relations(dom):
        c0 = c.capacity(E, 1)
        r0 = c.flattening_rank(E, [0], 2)
        for f in maps:
            E2 = c.quotient_relation(E, [f, (0, 1)])
            c1 = c.capacity(E2, 1)
            r1 = c.flattening_rank(E2, [0], 2)
            if c1 > c0:
                cap_inc += 1
            elif c1 < c0:
                cap_dec += 1
                if cap_dec_wit is None:
                    cap_dec_wit = {"support": sorted(E), "map": list(f), "before": c0, "after": c1}
            else:
                cap_same += 1
            if r1 > r0:
                rank_inc += 1
            elif r1 < r0:
                rank_dec += 1
            else:
                rank_same += 1
    out["quotient_3to2_x_2"] = {
        "surjections": len(maps),
        "nonempty_relations": 63,
        "capacity_increase": cap_inc,
        "capacity_decrease": cap_dec,
        "capacity_same": cap_same,
        "capacity_decrease_witness": cap_dec_wit,
        "flat_rank_increase": rank_inc,
        "flat_rank_decrease": rank_dec,
        "flat_rank_same": rank_same,
    }

    # Coordinate marginalization on all nonempty 3x2x2 relations.
    dom = ((0, 1, 2), (0, 1), (0, 1))
    cap_inc = cap_dec = cap_same = 0
    rank_inc = rank_dec = rank_same = 0
    for E in c.all_nonempty_relations(dom):
        E2 = c.marginalize_relation(E, [0, 1])
        c0, c1 = c.capacity(E, 1), c.capacity(E2, 1)
        r0 = c.flattening_rank(E, [0], 3)
        # flattening after marginalization: cut {coord0} | {coord1}
        rows = sorted({(t[0],) for t in E2})
        cols = sorted({(t[1],) for t in E2})
        ri = {r: i for i, r in enumerate(rows)}
        ci = {cc: i for i, cc in enumerate(cols)}
        M = [[0] * len(cols) for _ in rows]
        for a, b in E2:
            M[ri[(a,)]][ci[(b,)]] = 1
        r1 = c.rank_q(M)
        if c1 > c0:
            cap_inc += 1
        elif c1 < c0:
            cap_dec += 1
        else:
            cap_same += 1
        if r1 > r0:
            rank_inc += 1
        elif r1 < r0:
            rank_dec += 1
        else:
            rank_same += 1
    out["marginalize_3x2x2"] = {
        "nonempty_relations": 4095,
        "capacity_increase": cap_inc,
        "capacity_decrease": cap_dec,
        "capacity_same": cap_same,
        "flat_rank_increase": rank_inc,
        "flat_rank_decrease": rank_dec,
        "flat_rank_same": rank_same,
    }

    # Conditioning on a coordinate slice: 2^3 all relations, slice coord2=0,1.
    dom = ((0, 1),) * 3
    inc = dec = same = 0
    witness = None
    for E in c.all_nonempty_relations(dom):
        c0 = c.capacity(E, 1)
        for v in (0, 1):
            Es = c.restrict_coordinate(E, 2, v)
            if not Es:
                continue
            c1 = c.capacity(Es, 1)
            if c1 > c0:
                inc += 1
                if witness is None:
                    witness = {"support": sorted(E), "slice_coord": 2, "slice_value": v,
                               "before": c0, "after": c1}
            elif c1 < c0:
                dec += 1
            else:
                same += 1
    path = frozenset({(0, 0, 0), (0, 0, 1), (0, 1, 1), (1, 1, 1), (1, 1, 0)})
    path_slice = c.restrict_coordinate(path, 2, 0)
    out["conditioning_2x2x2"] = {
        "slice_cases": inc + dec + same,
        "capacity_increase": inc,
        "capacity_decrease": dec,
        "capacity_same": same,
        "first_increase_witness": witness,
        "path_witness": {
            "support": sorted(path),
            "capacity_before": c.capacity(path, 1),
            "L1_before": l1(path, dom),
            "slice_coord": 2,
            "slice_value": 0,
            "slice": sorted(path_slice),
            "capacity_after": c.capacity(path_slice, 1),
            "L1_after": l1(path_slice, dom),
        },
    }

    # Coordinate duplication on all nonempty 2x2 relations, duplicate coord0.
    dom = ((0, 1), (0, 1))
    inc = dec = same = 0
    dup_wit = None
    for E in c.all_nonempty_relations(dom):
        Ed = c.duplicate_coord(E, 0)
        c0, c1 = c.capacity(E, 1), c.capacity(Ed, 1)
        if c1 > c0:
            inc += 1
            if dup_wit is None:
                dup_wit = {"support": sorted(E), "capacity_before": c0, "capacity_after": c1}
        elif c1 < c0:
            dec += 1
        else:
            same += 1
    dup_ex = frozenset({(0, 0), (1, 0)})
    dup_ex2 = c.duplicate_coord(dup_ex, 0)
    out["duplication_2x2"] = {
        "nonempty_relations": 15,
        "capacity_increase": inc,
        "capacity_decrease": dec,
        "capacity_same": same,
        "first_increase_witness": dup_wit,
        "example": {
            "support": sorted(dup_ex),
            "L1_before": l1(dup_ex, ((0, 1), (0,))),
            "capacity_before": c.capacity(dup_ex, 1),
            "duplicated": sorted(dup_ex2),
            "L1_after": l1(dup_ex2, ((0, 1), (0,), (0, 1))),
            "capacity_after": c.capacity(dup_ex2, 1),
        },
    }

    # Union of residuals on ordered pairs of nonempty 2x2 relations.
    rels = list(c.all_nonempty_relations(dom))
    inc = dec = same = 0
    up_wit = down_wit = None
    for E in rels:
        c0 = c.capacity(E, 1)
        for F in rels:
            U = E | F
            cu = c.capacity(U, 1)
            if cu > c0:
                inc += 1
                if up_wit is None:
                    up_wit = {"E": sorted(E), "F": sorted(F), "before": c0, "after": cu}
            elif cu < c0:
                dec += 1
                if down_wit is None:
                    down_wit = {"E": sorted(E), "F": sorted(F), "before": c0, "after": cu}
            else:
                same += 1
    out["union_ordered_pairs_2x2"] = {
        "ordered_pairs": len(rels) * len(rels),
        "capacity_increase": inc,
        "capacity_decrease": dec,
        "capacity_same": same,
        "increase_witness": up_wit,
        "decrease_witness": down_wit,
    }
    return out


# ---------------------------------------------------------------------------
# 5. Three-phase fiber premium and budget frontier
# ---------------------------------------------------------------------------

def _gadget_witness(n: int, r: int, lossless: bool):
    """First r code-separated gadgets on binary n sites using active coords 0,1
    and a length-(n-2) even-parity code for the fixed coordinates.

    Requires r <= 2^(n-3) for n>=3 (and r=1, n=2 separately).
    """
    if r == 1 and n == 2:
        return {0: c.lshape_candidates(2)[0]} if not lossless else {0: c.box4_candidates(2)[0]}
    d = n - 2
    code = sorted(c.parity_code(d))
    assert len(code) >= r, (n, r, len(code))
    out = {}
    for i, cw in enumerate(code[:r]):
        base = [0] * n
        for j, val in enumerate(cw):
            base[2 + j] = val
        pts = []
        corners = [(a, b) for a, b in product((0, 1), repeat=2)] if lossless else [(0, 0), (1, 0), (0, 1)]
        for a, b in corners:
            t = list(base)
            t[0] = a
            t[1] = b
            pts.append(tuple(t))
        out[i] = frozenset(pts)
    return out


def gadget_premium() -> dict:
    out = {}

    # Exhaustive max separated candidate census n=2..6.
    census = {}
    for n in range(2, 7):
        L = c.lshape_candidates(n)
        B = c.box4_candidates(n)
        kL, idxL = c.max_separated_clique(L, 1)
        kB, idxB = c.max_separated_clique(B, 1)
        census[str(n)] = {
            "lshape_candidate_count": len(L),
            "lshape_max_separated": kL,
            "lshape_witness": [sorted(L[i]) for i in idxL] if kL <= 8 else "omitted_large",
            "box2x2_candidate_count": len(B),
            "box2x2_max_separated": kB,
            "box2x2_witness": [sorted(B[i]) for i in idxB] if kB <= 8 else "omitted_large",
        }
    out["separated_fiber_census_binary"] = census

    # Exact R=2 witness on n=4: L-shape fibers vs 2x2 box fibers.
    A_free = frozenset({(0, 0, 0, 0), (0, 1, 0, 0), (1, 0, 0, 0)})
    B_free = frozenset({(0, 0, 1, 1), (0, 1, 1, 1), (1, 0, 1, 1)})
    E_free = A_free | B_free
    A_box = frozenset((a, b, 0, 0) for a, b in product((0, 1), repeat=2))
    B_box = frozenset((a, b, 1, 1) for a, b in product((0, 1), repeat=2))
    E_box = A_box | B_box
    dom4 = ((0, 1),) * 4

    def witness_record(A, B, E):
        return {
            "support_size": len(E),
            "capacity_ref_k1": c.capacity(E, 1),
            "unknown_overwrite_capacity_k2": c.capacity(E, 2),
            "L1": l1(E, dom4),
            "box_size": c.box_size(E),
            "tc": tc_record(E, dom4),
            "cut_flattening_ranks": {str(k): v for k, v in c.all_bipartition_ranks(E, 4).items()},
            "fiber_A_size": len(A),
            "fiber_B_size": len(B),
            "fiber_A_L1": l1(A, dom4),
            "fiber_B_L1": l1(B, dom4),
            "fiber_A_is_box": c.is_box(A, dom4),
            "fiber_B_is_box": c.is_box(B, dom4),
            "fibers_hamming_separated_k1": c.separated_fibers(A, B, 1),
            "fibers_unknown_separated_k2": c.separated_fibers(A, B, 2),
        }

    out["R2_n4_witnesses"] = {
        "unrestricted_lshapes": witness_record(A_free, B_free, E_free),
        "lossless_2x2_boxes": witness_record(A_box, B_box, E_box),
    }

    # Budget frontier at n=4: max persistent 3-phase classes by state budget.
    # Exhaustive census n=4 gives max separated fibers 2 for both families;
    # minimal costs are 3 per unrestricted fiber and 4 per lossless fiber.
    frontier = {}
    for B in range(0, 13):
        free_r = 0 if B < 3 else (1 if B < 6 else 2)
        box_r = 0 if B < 4 else (1 if B < 8 else 2)
        frontier[str(B)] = {
            "unrestricted_max_R": free_r,
            "lossless_max_R": box_r,
            "capability_gap": free_r > box_r,
        }
    out["budget_frontier_n4"] = {
        "unrestricted_min_states": {"1": 3, "2": 6},
        "lossless_min_states": {"1": 4, "2": 8},
        "budget_table": frontier,
        "state_budget_strings_with_gap": ["6", "7"],
    }

    # Constructive R-class family for R=2..8 on n = 3 + ceil(log2 R) binary sites.
    # (Exhaustive census n=2..6 confirms these n are minimal for R=1..8.)
    construction = {}
    for R in range(2, 9):
        n = 3 + math.ceil(math.log2(R))
        free = _gadget_witness(n, R, lossless=False)
        box = _gadget_witness(n, R, lossless=True)
        Efree = frozenset().union(*free.values())
        Ebox = frozenset().union(*box.values())
        # pairwise separation check within each family
        free_ok = all(
            c.separated_fibers(free[i], free[j], 1)
            for i in range(R) for j in range(i + 1, R)
        )
        box_ok = all(
            c.separated_fibers(box[i], box[j], 1)
            for i in range(R) for j in range(i + 1, R)
        )
        construction[str(R)] = {
            "n": n,
            "total_states_unrestricted": len(Efree),
            "total_states_lossless": len(Ebox),
            "premium_states": len(Ebox) - len(Efree),
            "unrestricted_capacity": c.capacity(Efree, 1),
            "lossless_capacity": c.capacity(Ebox, 1),
            "unrestricted_pairwise_separated": free_ok,
            "lossless_pairwise_separated": box_ok,
            "unrestricted_fibers_connected": all(c.capacity(f, 1) == 1 for f in free.values()),
            "lossless_fibers_are_boxes": all(c.is_box(f, ((0, 1),) * n) for f in box.values()),
        }
    out["constructed_family"] = construction
    return out


# ---------------------------------------------------------------------------
# 6. Causal realization complexity: known vs unknown damage and alphabet cost
# ---------------------------------------------------------------------------

def _singleton_upper_bound_profile(profile):
    sizes = sorted(profile)
    # product of all except a largest alphabet
    prod = 1
    for q in sizes[:-1]:
        prod *= q
    return prod


def _all_profiles_sum(smax: int):
    out = []

    def rec(n, rem, pref, minv):
        if n == 0:
            if rem == 0:
                out.append(tuple(pref))
            return
        for q in range(minv, rem - (n - 1) * 2 + 1):
            rec(n - 1, rem - q, pref + [q], q)

    for s in range(2, smax + 1):
        for n in range(1, s // 2 + 1):
            rec(n, s, [], 2)
    return sorted(set(out))


def causal_complexity() -> dict:
    out = {}

    # Known single-site overwrite/erasure, binary sites: max capacity 2^(n-1)
    # (Hamming 1950, Section 6 p.156) and parity witnesses attain it.
    known = {}
    for R in range(1, 17):
        n_min = 1 if R == 1 else 1 + math.ceil(math.log2(R))
        code = sorted(c.parity_code(n_min)) if n_min >= 2 else [(0,)]
        E = frozenset(code[:R])
        known[str(R)] = {
            "n_min": n_min,
            "witness_size": len(E),
            "witness_capacity": c.capacity(E, 1),
            "witness_min_distance": c.min_distance(E) if len(E) > 1 else None,
        }
    out["known_single_site_binary_n_min"] = known

    # Unknown single-site overwrite: radius-1 balls disjoint -> distance >= 3.
    unknown = {}
    # R=2: Hamming bound rules out n=2 (4/3 < 2), repetition3 attains.
    for R, n, code_fn, label in [
        (2, 3, c.repetition_3_code, "repetition3"),
        (3, 5, lambda: frozenset(list(sorted(c.code_5_2_3()))[:3]), "3-subset_code_5_2_3"),
        (4, 5, c.code_5_2_3, "code_5_2_3"),
        (8, 6, c.shortened_hamming_6_3_3, "shortened_hamming_6_3_3"),
        (16, 7, c.hamming_7_4_3_code, "hamming_7_4_3"),
    ]:
        E = code_fn()
        unknown[str(R)] = {
            "n_min": n,
            "code": label,
            "size": len(E),
            "min_distance": c.min_distance(E),
            "unknown_overwrite_capacity_k2": c.capacity(E, 2),
            "known_capacity_k1": c.capacity(E, 1),
            "hamming_sphere_bound_n": n,
            "hamming_bound_value": str(Fraction(2 ** n, n + 1)),
        }
    # Explicit lower-bound notes:
    unknown["lower_bound_notes"] = {
        "R2": "n=2: 2^2/(2+1)=4/3 < 2, impossible (sphere packing)",
        "R3": "n=4: Hamming 1950 p.158 states n=4 single-error-correcting max is 2 < 3",
        "R4": "n=4: 16/5=3.2 < 4",
        "R8": "n=5: 32/6=5.33 < 8",
        "R16": "n=6: 64/7=9.14 < 16",
    }
    out["unknown_single_site_overwrite_binary"] = unknown

    # Alphabet-size resource geometry R=1..16:
    # exact upper bound alpha <= product/max (Singleton); witness profiles attain.
    profiles = _all_profiles_sum(10)
    ub_by_sum = {}
    for s in range(2, 11):
        profs = [p for p in profiles if sum(p) == s]
        if profs:
            ub = max(_singleton_upper_bound_profile(p) for p in profs)
            best = [p for p in profs if _singleton_upper_bound_profile(p) == ub]
            ub_by_sum[str(s)] = {"singleton_upper_bound": ub, "best_profiles": [list(p) for p in sorted(best)[:10]]}

    resource = {}
    for R in range(1, 17):
        # smallest sum with singleton upper bound >= R
        s_found = None
        for s in range(2, 11):
            if str(s) in ub_by_sum and ub_by_sum[str(s)]["singleton_upper_bound"] >= R:
                s_found = s
                break
        # witness profile
        if R == 1:
            profile = (2,); witness = frozenset({(0,)})
        elif R <= 8:
            n = 1 + math.ceil(math.log2(R))
            profile = (2,) * n
            witness = frozenset(sorted(c.parity_code(n))[:R])
        elif R == 9:
            profile = (3, 3, 3)
            witness = frozenset((a, b, (-a - b) % 3) for a in range(3) for b in range(3))
        else:
            profile = (2,) * 5
            witness = frozenset(sorted(c.parity_code(5))[:R])
        resource[str(R)] = {
            "min_total_alphabet_sum": s_found,
            "witness_profile": list(profile),
            "witness_size": len(witness),
            "witness_capacity": c.capacity(witness, 1),
            "witness_min_distance": c.min_distance(witness) if len(witness) > 1 else None,
        }
    out["alphabet_sum_resource"] = {
        "profiles_sum_2_to_10": ub_by_sum,
        "table": resource,
        "note": "Lower bounds from alpha <= product/max (Singleton); listed witness profiles/codes attain the bound.",
    }
    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    results = {
        "schema": "round2_g1_information_lower_bounds_persistence_v1",
        "lane": "round2_g_information_tensor_G1",
        "definitions": {
            "damage_graph_G_k": "vertices E; edge between distinct x,y iff 1 <= Hamming distance <= k",
            "known_single_site_capacity": "components of G_1(E) (known overwrite or known erasure)",
            "unknown_single_site_overwrite_capacity": "components of G_2(E) (radius-1 balls ambiguity)",
            "full_box_capacity": "1 for nonempty product boxes",
            "box_separation_lemma": "distinct Cartesian boxes A,B have no pair at distance in [1,k] iff their coordinate projections are disjoint on >= k+1 coordinates",
            "three_phase_fiber": "Hamming-connected fiber with >=3 binary states",
            "lossless_fiber": "fiber that is a Cartesian box (L1=0); on binary sites such a fiber with >=3 states has >=4 states",
        },
        "core_examples": core_examples(),
        "damage_theorem_checks": damage_theorem_checks(),
        "capacity_loss_census": capacity_loss_census(),
        "operation_census": operation_census(),
        "gadget_premium": gadget_premium(),
        "causal_complexity": causal_complexity(),
        "read_only_sources": {
            "round1_lane_g_core_sha256": sha256_file(REPO / "experiments/spontaneous_organization/lanes/g_information/g_core.py"),
            "round1_lane_g_results_sha256": sha256_file(REPO / "experiments/spontaneous_organization/lanes/g_information/data/results.json"),
            "round1_lane_g_sources_sha256": sha256_file(REPO / "experiments/spontaneous_organization/lanes/g_information/data/sources.json"),
            "round2_g3_note_sha256": sha256_file(REPO / "notes/spontaneous_organization/round2/G3_tensor_geometry_exact_examples.md") if (REPO / "notes/spontaneous_organization/round2/G3_tensor_geometry_exact_examples.md").exists() else None,
        },
        "claims": [
            {
                "id": "G1-C1",
                "statement": "Known single-site overwrite capacity equals components of Hamming graph G_1(E); unknown single-site overwrite capacity equals components of G_2(E). Full boxes have capacity 1.",
                "status": "proved_exact_finite_and_general",
            },
            {
                "id": "G1-C2",
                "statement": "Two Cartesian box fibers are k-damage separated iff disjoint in >= k+1 coordinate supports; lossless multi-class persistence therefore needs pairwise coordinate-support separation in >=2 coords (known damage) or >=3 (unknown single-site overwrite).",
                "status": "proved_and_exhaustively_checked_small_domains",
            },
            {
                "id": "G1-C3",
                "statement": "Projection loss minimum by capacity is non-monotone: binary 2^3 min L1 = {1:0,2:2,3:5,4:4}; 2^4 = {1:0,2:2,3:5,4:4,5:7,6:10,7:9,8:8}; capacity>=2 implies L1>=2.",
                "status": "finite_exact_census_plus_small_proof",
            },
            {
                "id": "G1-C4",
                "statement": "Under surjective local quotient and marginalization, capacity is non-increasing; under coordinate duplication it is non-decreasing; conditioning can increase capacity while L1 decreases; union can increase or decrease it. Flat rank and TC are not predictors of capacity (parity family TC=1, ranks=2, capacity exponential; connected 3x3 has rank3, capacity1).",
                "status": "proved_operations_plus_exact_counterexamples_and_censuses",
            },
            {
                "id": "G1-C5",
                "statement": "Binary 3-phase lossless vs correlated premium: R connected 3-state fibers cost 3R states unrestricted vs 4R when each fiber is a Cartesian box; on n=4 binary sites R=2 needs 6 vs 8 states, so budgets 6-7 support R=2 unrestricted but only R=1 lossless. Exact separated-fiber census n=2..6 gives max 1,1,2,4,8.",
                "status": "finite_exact_census_and_constructive_family_R_le_8",
            },
            {
                "id": "G1-C6",
                "statement": "Causal realization complexity: known single-site binary n_min(R)=1+ceil(log2 R), tight by parity subsets; unknown single-site overwrite exact small n_min {2:3,3:5,4:5,8:6,16:7} via Hamming codes and sphere-packing lower bounds; min total alphabet sum R=1..16 is not binary-uniform (R=9 ternary (3,3,3) sum 9 beats five binary sites sum 10).",
                "status": "exact_finite_table_with_proofs_from_Singleton_and_Hamming",
            },
        ],
        "nonclaims": [
            "All statements are finite exact statements about declared support relations, damage maps and local repair; no clock, metric, topology, physical geometry, quantum, gravity or biological claim.",
            "Correlation premium magnitude is relative to a declared encoding class (binary sites, lossless per-fiber boxes); with q=3 alphabet a 3-state box exists, so the numeric state premium is representation/encoding-class dependent.",
            "No novelty for Hamming codes, Singleton bound, lossless joins or total correlation; finite additions are class-level capacity, operation map, census values and budget frontier.",
        ],
    }
    out_path = HERE / "data" / "g1_results.json"
    out_path.write_text(json.dumps(results, indent=1, sort_keys=True) + "\n")
    print(f"wrote {out_path} sha256={sha256_file(out_path)}")


if __name__ == "__main__":
    main()
