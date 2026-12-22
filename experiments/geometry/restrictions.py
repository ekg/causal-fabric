"""Exact local restriction/decomposition certificates and price monotonicity.

All tensors here are unnormalized exact Q arrays.  A restriction U = (A x B x C) T
is a tensor restriction with arbitrary local linear maps; when the maps are
invertible it is a local equivalence.  A successful restriction gives a lower
bound P(T) >= P(U) for any monotone price P, never a protocol in the opposite
direction unless the resource tensor is the source.
"""

from fractions import Fraction
from itertools import product
from typing import Dict

from .ranks import diag_tensor, matmul2_tensor, strassen_rank7_terms
from .tensors import (
    Tensor3,
    apply_local_maps,
    flattening_rank_q,
    rule_tensor,
    tensor_product,
)

# ---------------------------------------------------------------------------
# Cellwise local maps
# ---------------------------------------------------------------------------

def cell_map_z() -> Dict:
    """(x,y) -> (x, z=y XOR x), coefficient 1.  Maps Rule 102 to Rule 170."""
    return {
        (x, y): {(x, y ^ x): Fraction(1)}
        for x in (0, 1) for y in (0, 1)
    }


def cell_map_rule90(sign: bool = False) -> Dict:
    """(x,y) -> (b,z=y XOR x) with unnormalized Hadamard H[b,x].

    With sign=True applies the diagonal phase (-1)^(b*z) at that cell; applying
    the phase at party A (one cell of every residue class) cancels the GHZ sign.
    """
    out = {}
    for x in (0, 1):
        for y in (0, 1):
            z = y ^ x
            m = {}
            for b in (0, 1):
                c = 1 if x == 0 else (-1 if b == 1 else 1)  # H[b,x]
                # H = [[1,1],[1,-1]]: row b, col x => c = 1 if b*x even else -1
                c = 1 if (b * x) % 2 == 0 else -1
                if sign and (b * z) % 2 == 1:
                    c = -c
                m[(b, z)] = Fraction(c)
            out[(x, y)] = {k: v for k, v in m.items() if v != 0}
    return out


def party_cellwise_map(group_size: int, cmap: Dict) -> Dict:
    """Lift a per-cell map to a party consisting of group_size cells."""
    if group_size == 1:
        # local state is a single pair (x,y)
        return {k: dict(v) for k, v in cmap.items()}
    out = {}
    cell_keys = sorted(cmap.keys())
    for cells in product(cell_keys, repeat=group_size):
        # combine new states cellwise
        choices = [list(cmap[c].items()) for c in cells]
        m = {}
        for comb in product(*choices):
            new_state = tuple(ns for ns, _ in comb)
            coef = Fraction(1)
            for _, c in comb:
                coef *= c
            if coef != 0:
                m[new_state] = m.get(new_state, Fraction(0)) + coef
        out[cells] = {k: v for k, v in m.items() if v != 0}
    return out


# ---------------------------------------------------------------------------
# Calibration pair exact local transformations
# ---------------------------------------------------------------------------

def rule90_normal_form_connector(t: int):
    """Map Rule 90 at scale t to 4^t * diag_{4^t} (up to local relabeling).

    The local target basis at every party is a tuple of t cell states (b_r,z_r).
    Returns (mapped_tensor, expected_tensor, local_maps).
    """
    T = rule_tensor(3 * t, 90, t, group_size=t)
    mA = party_cellwise_map(t, cell_map_rule90(sign=True))
    mBC = party_cellwise_map(t, cell_map_rule90(sign=False))
    maps = [mA, mBC, mBC]
    mapped = apply_local_maps(T, maps)
    cell_states = [(b, z) for b in (0, 1) for z in (0, 1)]
    if t == 1:
        local_states = cell_states
    else:
        local_states = list(product(cell_states, repeat=t))
    coeff = 4 ** t
    expected = {(q, q, q): Fraction(coeff) for q in local_states}
    return mapped, expected, maps


def rule102_normal_form_connector(t: int):
    """Map Rule 102 at scale t to t copies of <2,2,2> via cellwise (x,y)->(x,z).

    Returns (mapped_tensor, expected_tensor, local_maps).
    """
    T = rule_tensor(3 * t, 102, t, group_size=t)
    m = party_cellwise_map(t, cell_map_z())
    maps = [m, m, m]
    mapped = apply_local_maps(T, maps)
    base = matmul2_tensor()
    expected = base
    for _ in range(t - 1):
        expected = tensor_product(expected, base)
    return mapped, expected, maps


def verify_calibration_normal_forms(t: int) -> Dict[str, object]:
    m90, e90, maps90 = rule90_normal_form_connector(t)
    m102, e102, maps102 = rule102_normal_form_connector(t)
    # invertibility of per-cell local maps (non-zero determinant)
    from .exact_linear import det_q
    cell_basis = [(x, y) for x in (0, 1) for y in (0, 1)]
    new_basis = [(b, z) for b in (0, 1) for z in (0, 1)]

    def mat_of(cmap):
        return [[cmap.get(o, {}).get(n, Fraction(0)) for n in new_basis] for o in cell_basis]

    det90 = det_q(mat_of(cell_map_rule90(sign=True)))
    det102 = det_q(mat_of(cell_map_z()))
    return {
        "t": t,
        "rule90_mapped_matches_4t_diag": m90 == e90,
        "rule102_mapped_matches_matmul_power": m102 == e102,
        "rule90_map_scalar_4pow_t": 4 ** t,
        "rule90_cell_map_det": det90,
        "rule102_cell_map_det": det102,
        "rule90_map_invertible": det90 != 0,
        "rule102_map_invertible": det102 != 0,
    }


# ---------------------------------------------------------------------------
# Small resource restrictions (exact array equality)
# ---------------------------------------------------------------------------

def ghz_tensor_3party() -> Tensor3:
    return {(0, 0, 0): Fraction(1), (1, 1, 1): Fraction(1)}


def epr_tensor_2party() -> Dict:
    return {(0, 0): Fraction(1), (1, 1): Fraction(1)}


def verify_ghz_from_two_epr():
    """EPR_AB x EPR_AC -> GHZ by a local projection at A."""
    # A holds (x,y), B holds x, C holds y.  Tensor = sum_{x,y} |x,y>_A |x>_B |y>_C
    source: Tensor3 = {}
    for x in (0, 1):
        for y in (0, 1):
            source[((x, y), x, y)] = Fraction(1)
    mapA = {(x, y): ({x: Fraction(1)} if x == y else {}) for x in (0, 1) for y in (0, 1)}
    mapB = {x: {x: Fraction(1)} for x in (0, 1)}
    mapC = {y: {y: Fraction(1)} for y in (0, 1)}
    out = apply_local_maps(source, [mapA, mapB, mapC])
    return out, ghz_tensor_3party()


def verify_ghz_from_star_edges():
    """Three unit EPR edges A-O, B-O, C-O -> GHZ by projecting the center O."""
    # Leaves A,B,C in {0,1}; center O holds (a,b,c) in {0,1}^3.
    source4 = {
        (a, b, c, (a, b, c)): Fraction(1)
        for a in (0, 1) for b in (0, 1) for c in (0, 1)
    }
    # Local linear map at O: |a,b,c> -> |a> if a==b==c else 0; identities on leaves.
    out: Tensor3 = {}
    for (a, b, c, o), val in source4.items():
        if o[0] == o[1] == o[2]:
            out[(a, b, c)] = out.get((a, b, c), Fraction(0)) + val
    return out, ghz_tensor_3party()


def verify_epr_from_ghz():
    """GHZ -> EPR_AB (third party projected to a fixed vector)."""
    source = ghz_tensor_3party()
    mapA = {0: {0: Fraction(1)}, 1: {1: Fraction(1)}}
    mapB = {0: {0: Fraction(1)}, 1: {1: Fraction(1)}}
    mapC = {0: {0: Fraction(1)}, 1: {0: Fraction(1)}}  # both map to fixed output 0
    out = apply_local_maps(source, [mapA, mapB, mapC])
    expected = {(0, 0, 0): Fraction(1), (1, 1, 0): Fraction(1)}
    return out, expected


def verify_diag7_to_matmul2():
    """Explicit restriction diag_7 -> <2,2,2> from the Strassen decomposition."""
    terms = strassen_rank7_terms()
    # local map from basis r to the rank-1 factor vectors
    maps = [{}, {}, {}]
    for r, (av, bv, cv) in enumerate(terms):
        maps[0][r] = {k: Fraction(v) for k, v in av.items()}
        maps[1][r] = {k: Fraction(v) for k, v in bv.items()}
        maps[2][r] = {k: Fraction(v) for k, v in cv.items()}
    out = apply_local_maps(diag_tensor(7), maps)
    return out, matmul2_tensor()


def local_map_full_rank_obstruction():
    """Rank/dimension obstruction between the two calibration tensors at t=1."""
    T90 = rule_tensor(3, 90, 1, group_size=1)
    T102 = rule_tensor(3, 102, 1, group_size=1)
    ranks = {
        "T90_party_flattening_ranks": [flattening_rank_q(T90, p) for p in range(3)],
        "T102_party_flattening_ranks": [flattening_rank_q(T102, p) for p in range(3)],
        "T90_exact_rank": 4,
        "T102_exact_rank_established": 7,
        "local_dimensions": [4, 4, 4],
        "any_restriction_between_calibration_pair": False,
        "reason": (
            "Both tensors have full local flattening rank 4 in local dimension 4; "
            "any local map to a full-local-rank target is invertible, so a "
            "restriction would preserve tensor rank. 4 != 7 rules out both "
            "directions (rank 7 lower bound is the established 2x2 result)."
        ),
    }
    return ranks


def price_monotonicity_checks():
    """Check known restrictions are consistent with Euclidean and tripod prices."""
    # Unit-arm tripod: leaf distances 2,2,2; unit star edge has distance 1.
    eu_ghz = Fraction(3)       # Euclidean half perimeter of triangle side 2
    tr_ghz = Fraction(8, 3)    # reported tripod triple price
    eu_epr = Fraction(2)
    tr_epr = Fraction(2)
    checks = []
    # resource price vs target price for each known restriction
    rows = [
        ("EPR_AB x EPR_AC -> GHZ", 2 * eu_epr, eu_ghz, 2 * tr_epr, tr_ghz),
        ("three unit star edges -> GHZ", 3 * Fraction(1), eu_ghz, 3 * Fraction(1), tr_ghz),
        ("GHZ -> EPR_AB", eu_ghz, eu_epr, tr_ghz, tr_epr),
        ("diag_4 (=2 GHZ) -> GHZ", 2 * eu_ghz, eu_ghz, 2 * tr_ghz, tr_ghz),
    ]
    for name, eu_res, eu_tgt, tr_res, tr_tgt in rows:
        checks.append({
            "restriction": name,
            "euclidean_resource": eu_res,
            "euclidean_target": eu_tgt,
            "euclidean_ok": eu_res >= eu_tgt,
            "tripod_resource": tr_res,
            "tripod_target": tr_tgt,
            "tripod_ok": tr_res >= tr_tgt,
        })
    return checks
