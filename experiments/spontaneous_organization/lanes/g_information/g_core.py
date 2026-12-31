"""Exact relational / information-theoretic core for Lane G (spontaneous organization).

Scope: finite relations E subset of a product of finite local alphabets.
No probabilities unless explicitly declared; no floating point; no external deps.

Definitions (all exact, finite):
  projections(E, domains)       pi_i(E)
  box_closure(E, domains)       prod_i pi_i(E)           (r=1 closure J_1)
  rwise_closure(E, domains, r)  all tuples whose every r-coordinate
                                projection occurs in E (J_r)
  projection_loss(E, r)         |J_r(E)| - |E|
  box_cover_number(E)           minimum number of Cartesian boxes covering E
                                exactly (Boolean rank for k=2)

Representation operations:
  permute_relation   local bijections (relabeling)
  quotient_relation  surjective local alphabet coarse-graining
  marginalize_relation dropping coordinates
  restrict_coordinate conditioning/slicing
  duplicate_coord    coordinated redundancy (copy of a coordinate)
  union_relation     residual/behavioral-class merging (E cup F)
"""
from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from functools import lru_cache
from typing import Dict, FrozenSet, Iterable, List, Sequence, Tuple

Relation = FrozenSet[Tuple[int, ...]]
Domains = Tuple[Tuple[int, ...], ...]


# ---------------------------------------------------------------------------
# Basic relation algebra
# ---------------------------------------------------------------------------

def all_relations(domains: Domains) -> Iterable[Relation]:
    """Enumerate all relations (including empty) on the declared finite domains."""
    tuples = list(product(*domains))
    for mask in range(1 << len(tuples)):
        yield frozenset(tuples[i] for i in range(len(tuples)) if (mask >> i) & 1)


def arity(domains: Domains) -> int:
    return len(domains)


def projections(E: Relation, domains: Domains) -> Tuple[FrozenSet[int], ...]:
    k = len(domains)
    if not E:
        return tuple(frozenset() for _ in range(k))
    return tuple(frozenset(t[i] for t in E) for i in range(k))


def box_closure(E: Relation, domains: Domains) -> Relation:
    """J_1(E) = Cartesian product of the coordinate projections."""
    if not E:
        return frozenset()
    proj = projections(E, domains)
    return frozenset(product(*proj))


def rwise_closure(E: Relation, domains: Domains, r: int) -> Relation:
    """J_r(E): tuples whose every r-coordinate projection appears in E."""
    k = len(domains)
    if not E:
        return frozenset()
    if r >= k:
        return frozenset(E)
    if r <= 1:
        return box_closure(E, domains)
    allowed = set()
    for idx in combinations(range(k), r):
        allowed.add((idx, frozenset(tuple(t[i] for i in idx) for t in E)))
    out = []
    for t in product(*domains):
        ok = True
        for idx, projset in allowed:
            if tuple(t[i] for i in idx) not in projset:
                ok = False
                break
        if ok:
            out.append(t)
    return frozenset(out)


def projection_loss(E: Relation, domains: Domains, r: int = 1) -> int:
    return len(rwise_closure(E, domains, r)) - len(E)


def loss_profile(E: Relation, domains: Domains) -> Dict[int, int]:
    k = len(domains)
    return {r: projection_loss(E, domains, r) for r in range(1, k + 1)}


def decomposable_depth(E: Relation, domains: Domains) -> int:
    """min r with J_r(E) = E; for nonempty E this is <= k."""
    if not E:
        return 1
    k = len(domains)
    for r in range(1, k + 1):
        if rwise_closure(E, domains, r) == E:
            return r
    return k  # unreachable: J_k(E) = E


# ---------------------------------------------------------------------------
# Exact Boolean rank / box cover number
# ---------------------------------------------------------------------------

def _maximal_boxes_inside(E: Relation, domains: Domains) -> List[Tuple[int, ...]]:
    """All inclusion-maximal Cartesian boxes contained in E (frozensets encoded)."""
    if not E:
        return []
    proj = projections(E, domains)
    cands = []
    # Explicit enumeration of nonempty subset choices per coordinate.
    subset_options = []
    for i in range(len(domains)):
        vals = sorted(proj[i])
        opts = []
        for s in range(1, len(vals) + 1):
            for c in combinations(vals, s):
                opts.append(frozenset(c))
        subset_options.append(opts)
    for choice in product(*subset_options):
        box = frozenset(product(*choice))
        if box <= E:
            cands.append(box)
    # Keep maximal boxes.
    maximal = []
    for b in cands:
        if not any(b < c for c in cands):
            maximal.append(b)
    # Deduplicate and canonicalize by sorted tuple.
    uniq = {tuple(sorted(b)): b for b in maximal}
    return [uniq[key] for key in sorted(uniq)]


def box_cover_number(E: Relation, domains: Domains) -> int:
    """Exact minimum number of boxes whose union is E (Boolean rank for k=2)."""
    if not E:
        return 0
    boxes = _maximal_boxes_inside(E, domains)
    if not boxes:
        return 0
    # Sort descending by coverage.
    boxes.sort(key=lambda b: (-len(b), tuple(sorted(b))))
    universe = frozenset(E)

    @lru_cache(maxsize=None)
    def solve(remaining: FrozenSet[Tuple[int, ...]]) -> int:
        if not remaining:
            return 0
        # Pick the uncovered element covered by the fewest candidate boxes.
        best_elem = None
        best_cover = None
        for e in sorted(remaining):
            cover = [i for i, b in enumerate(boxes) if e in b and b & remaining]
            if best_cover is None or len(cover) < len(best_cover):
                best_elem, best_cover = e, cover
                if len(cover) <= 1:
                    break
        assert best_elem is not None and best_cover
        best = 10 ** 9
        for i in best_cover:
            b = boxes[i]
            sub = solve(frozenset(remaining - b))
            if 1 + sub < best:
                best = 1 + sub
                if best == 1:
                    break
        return best

    return solve(universe)


# ---------------------------------------------------------------------------
# Representation / coarse-graining transformations
# ---------------------------------------------------------------------------

def permute_relation(E: Relation, perms: Sequence[Sequence[int]]) -> Relation:
    return frozenset(tuple(perms[i][t[i]] for i in range(len(t))) for t in E)


def quotient_relation(E: Relation, maps: Sequence[Sequence[int]]) -> Relation:
    """Coordinate-wise surjective image (local alphabet coarse-graining)."""
    return frozenset(tuple(maps[i][t[i]] for i in range(len(t))) for t in E)


def marginalize_relation(E: Relation, keep: Sequence[int]) -> Relation:
    return frozenset(tuple(t[i] for i in keep) for t in E)


def restrict_coordinate(E: Relation, i: int, value: int) -> Relation:
    """Condition/slice on coordinate i == value (arity preserved, coordinate fixed)."""
    return frozenset(t for t in E if t[i] == value)


def duplicate_coord(E: Relation, i: int) -> Relation:
    """Append a redundant copy of coordinate i."""
    return frozenset(t + (t[i],) for t in E)


def union_relation(E: Relation, F: Relation) -> Relation:
    """Residual-class merging / behavioral coarsening."""
    return frozenset(set(E) | set(F))


# ---------------------------------------------------------------------------
# Catalog families
# ---------------------------------------------------------------------------

def diagonal_relation(m: int) -> Tuple[Relation, Domains]:
    doms = (tuple(range(m)), tuple(range(m)))
    return frozenset((i, i) for i in range(m)), doms


def parity_even_relation(k: int) -> Tuple[Relation, Domains]:
    doms = tuple((0, 1) for _ in range(k))
    E = frozenset(t for t in product(*doms) if sum(t) % 2 == 0)
    return E, doms


def l_shape_relation() -> Tuple[Relation, Domains]:
    doms = ((0, 1), (0, 1))
    return frozenset({(0, 0), (0, 1), (1, 0)}), doms


def product_support_correlated_weights() -> Dict[str, object]:
    """2x2 box support with a non-product rational distribution."""
    p = [
        [Fraction(2, 5), Fraction(1, 10)],
        [Fraction(1, 10), Fraction(2, 5)],
    ]
    row = [sum(p[i]) for i in range(2)]
    col = [sum(p[i][j] for i in range(2)) for j in range(2)]
    mismatches = []
    for i in range(2):
        for j in range(2):
            if p[i][j] != row[i] * col[j]:
                mismatches.append([i, j])
    assert sum(row) == 1 and sum(col) == 1
    return {
        "weights": [[str(x) for x in r] for r in p],
        "marginals": {"row": [str(x) for x in row], "col": [str(x) for x in col]},
        "support_is_full_box": all(p[i][j] > 0 for i in range(2) for j in range(2)),
        "product_mismatches": mismatches,
        "is_product": len(mismatches) == 0,
        "exact_tc_positive": len(mismatches) > 0,
    }


# ---------------------------------------------------------------------------
# Matroid exchange check for support families
# ---------------------------------------------------------------------------

def independent_sets_from_faces(faces: Sequence[Sequence[int]]) -> FrozenSet[FrozenSet[int]]:
    ind = {frozenset()}
    for f in faces:
        fs = frozenset(f)
        subs = []
        elems = sorted(fs)
        for r in range(1, len(elems) + 1):
            for c in combinations(elems, r):
                subs.append(frozenset(c))
        ind.update(subs)
    return frozenset(ind)


def matroid_exchange_violations(faces: Sequence[Sequence[int]]) -> Dict[str, object]:
    ind = independent_sets_from_faces(faces)
    viol = []
    for I in ind:
        for J in ind:
            if len(I) < len(J):
                ok = any(frozenset(I | {e}) in ind for e in J - I)
                if not ok:
                    viol.append((sorted(I), sorted(J)))
    uniform_bases = len({len(f) for f in faces}) == 1
    return {
        "faces": [sorted(f) for f in faces],
        "independent_set_count": len(ind),
        "maximal_face_sizes_uniform": uniform_bases,
        "exchange_violations_count": len(viol),
        "first_exchange_violation": (
            {"I": viol[0][0], "J": viol[0][1]} if viol else None
        ),
        "exchange_violations_sample": [
            {"I": I, "J": J} for I, J in viol[:5]
        ],
    }
