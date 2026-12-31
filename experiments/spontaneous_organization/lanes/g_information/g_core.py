"""Exact relational / information-theoretic core for Lane G (spontaneous organization).

Scope: finite relations E subset of a product of finite local alphabets.
No probabilities unless explicitly declared; no binary floating point; no external deps.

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

Information quantities:
  For a finite discrete distribution with rational probabilities, Shannon
  entropies and total correlation lie in the Q-linear span of log2(p) over
  primes p.  They are represented exactly as canonical dicts {prime: Fraction};
  log2 primes are Q-linearly independent by unique factorization, so dict
  equality is exact equality.  Decimal strings are display approximations only.
"""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from fractions import Fraction
from itertools import combinations, product
from functools import lru_cache
from typing import Dict, FrozenSet, Iterable, List, Sequence, Tuple

Relation = FrozenSet[Tuple[int, ...]]
Domains = Tuple[Tuple[int, ...], ...]
Log2Expr = Dict[int, Fraction]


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
# Exact log2-linear expressions and uniform-support entropy / total correlation
# ---------------------------------------------------------------------------

def factorize_int(n: int) -> Dict[int, int]:
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError(f"factorize_int expects a positive int, got {n!r}")
    out: Dict[int, int] = {}
    x = n
    d = 2
    while d * d <= x:
        while x % d == 0:
            out[d] = out.get(d, 0) + 1
            x //= d
        d = 3 if d == 2 else d + 2
    if x > 1:
        out[x] = out.get(x, 0) + 1
    return out


def log2_int_exact(n: int) -> Log2Expr:
    """Exact log2(n) as canonical prime-coefficient dict (log2(1) = {})."""
    return {p: Fraction(e) for p, e in factorize_int(n).items()}


def add_log2_exact(a: Log2Expr, b: Log2Expr, sign: int = 1) -> Log2Expr:
    out: Log2Expr = dict(a)
    s = Fraction(sign)
    for p, c in b.items():
        v = out.get(p, Fraction(0)) + s * Fraction(c)
        if v:
            out[p] = v
        elif p in out:
            del out[p]
    return out


def scale_log2_exact(a: Log2Expr, c: Fraction) -> Log2Expr:
    c = Fraction(c)
    return {p: Fraction(v) * c for p, v in a.items() if Fraction(v) * c != 0}


def log2_rational_exact(q: Fraction) -> Log2Expr:
    q = Fraction(q)
    if q <= 0:
        raise ValueError("log2_rational_exact requires a positive rational")
    return add_log2_exact(
        log2_int_exact(q.numerator), log2_int_exact(q.denominator), -1
    )


def format_log2_exact(expr: Log2Expr) -> str:
    """Deterministic human-readable form; coefficient of log2(2) is a constant."""
    items = {p: Fraction(c) for p, c in expr.items() if Fraction(c) != 0}
    if not items:
        return "0"
    parts: List[Tuple[str, str]] = []
    for p in sorted(k for k in items if k != 2):
        c = items[p]
        sign = "+" if c > 0 else "-"
        mag = abs(c)
        body = f"log2({p})" if mag == 1 else f"{mag}*log2({p})"
        parts.append((sign, body))
    const = items.get(2, Fraction(0))
    if const:
        parts.append(("+" if const > 0 else "-", str(abs(const))))
    out = ""
    for sign, body in parts:
        if not out:
            out = body if sign == "+" else f"-{body}"
        else:
            out += f" {sign} {body}"
    return out


def log2_expr_decimal_value(expr: Log2Expr, precision: int = 60) -> Decimal:
    """High-precision Decimal value of an exact log2-linear expression."""
    with localcontext() as ctx:
        ctx.prec = precision
        ln2 = Decimal(2).ln()
        total = Decimal(0)
        for p, c in expr.items():
            c = Fraction(c)
            term = Decimal(c.numerator) / Decimal(c.denominator)
            total += term * (Decimal(p).ln() / ln2)
        return +total


def log2_expr_decimal(expr: Log2Expr, digits: int = 12) -> str:
    """Fixed-point display approximation (never used as an exact proof)."""
    precision = max(50, digits + 35)
    with localcontext() as ctx:
        ctx.prec = precision
        ln2 = Decimal(2).ln()
        total = Decimal(0)
        for p, c in expr.items():
            c = Fraction(c)
            term = Decimal(c.numerator) / Decimal(c.denominator)
            total += term * (Decimal(p).ln() / ln2)
        quant = Decimal(1).scaleb(-digits)
        return format(total.quantize(quant, rounding=ROUND_HALF_EVEN), "f")


def log2_expr_json(expr: Log2Expr) -> Dict[str, object]:
    return {
        "form": format_log2_exact(expr),
        "log2_prime_coefficients": {
            str(p): str(Fraction(c)) for p, c in sorted(expr.items()) if Fraction(c) != 0
        },
    }


def coordinate_value_counts(E: Relation, domains: Domains, i: int) -> Tuple[int, ...]:
    """Positive fiber counts n_i(x) of coordinate i over the support E."""
    if not E:
        return tuple()
    counts: Dict[int, int] = {}
    for t in E:
        counts[t[i]] = counts.get(t[i], 0) + 1
    return tuple(counts[v] for v in sorted(counts))


def entropy_exact_from_counts(counts: Sequence[int]) -> Log2Expr:
    """Exact Shannon entropy (bits) of a categorical law with integer counts."""
    positive = [int(c) for c in counts if c > 0]
    total = sum(positive)
    if total <= 0:
        raise ValueError("entropy requires at least one positive count")
    expr = log2_int_exact(total)
    for c in positive:
        term = scale_log2_exact(log2_int_exact(c), Fraction(c, total))
        expr = add_log2_exact(expr, term, -1)
    return expr


def uniform_marginal_entropy_exact(E: Relation, domains: Domains, i: int) -> Log2Expr:
    return entropy_exact_from_counts(coordinate_value_counts(E, domains, i))


def uniform_total_correlation_exact(E: Relation, domains: Domains) -> Log2Expr:
    """Exact TC = sum_i H(p_i) - H(p) = sum_i H(p_i) - log2|E| for uniform p on E."""
    if not E:
        raise ValueError("uniform total correlation is undefined on empty support")
    expr: Log2Expr = {}
    for i in range(len(domains)):
        expr = add_log2_exact(expr, uniform_marginal_entropy_exact(E, domains, i))
    return add_log2_exact(expr, log2_int_exact(len(E)), -1)


def log2_support_box_ratio_exact(E: Relation, domains: Domains) -> Log2Expr:
    """Exact log2(|box(E)|/|E|) = sum_i log2|pi_i(E)| - log2|E| for nonempty E."""
    if not E:
        raise ValueError("support-box ratio is undefined on empty support")
    box = box_closure(E, domains)
    return add_log2_exact(log2_int_exact(len(box)), log2_int_exact(len(E)), -1)


def marginal_uniformity_kl_sum_exact(E: Relation, domains: Domains) -> Log2Expr:
    """Exact sum_i D_KL(p_i || Uniform(pi_i(E))) = sum_i (log2|pi_i(E)| - H(p_i))."""
    if not E:
        raise ValueError("marginal KL sum is undefined on empty support")
    expr: Log2Expr = {}
    for i in range(len(domains)):
        counts = coordinate_value_counts(E, domains, i)
        h = entropy_exact_from_counts(counts)
        kl = add_log2_exact(log2_int_exact(len(counts)), h, -1)
        expr = add_log2_exact(expr, kl)
    return expr


def marginals_uniform_on_projections(E: Relation, domains: Domains) -> bool:
    """True iff every coordinate value in pi_i(E) occurs equally often in E."""
    if not E:
        raise ValueError("marginals are undefined on empty support")
    for i in range(len(domains)):
        counts = coordinate_value_counts(E, domains, i)
        if len(set(counts)) != 1:
            return False
    return True


def uniform_tc_record(E: Relation, domains: Domains) -> Dict[str, object]:
    """Exact identity plus display certificate for uniform-on-E total correlation.

    Exact decomposition checked by construction:
      TC(E) = log2(|box(E)|/|E|) - sum_i D_KL(p_i || Uniform(pi_i(E))).
    """
    if not E:
        raise ValueError("uniform_tc_record requires nonempty support")
    tc = uniform_total_correlation_exact(E, domains)
    logbox = log2_support_box_ratio_exact(E, domains)
    kl = marginal_uniformity_kl_sum_exact(E, domains)
    residual = add_log2_exact(add_log2_exact(tc, logbox, -1), kl)
    box_size = len(box_closure(E, domains))
    diff = add_log2_exact(tc, logbox, -1)
    return {
        "size": len(E),
        "box_size": box_size,
        "support_box_over_E_ratio": str(Fraction(box_size, len(E))),
        "coordinate_value_counts": [
            list(coordinate_value_counts(E, domains, i)) for i in range(len(domains))
        ],
        "marginals_uniform_on_projections": marginals_uniform_on_projections(E, domains),
        "uniform_TC_exact": log2_expr_json(tc),
        "uniform_TC_decimal_12dp": log2_expr_decimal(tc),
        "log2_box_over_E_exact": log2_expr_json(logbox),
        "log2_box_over_E_decimal_12dp": log2_expr_decimal(logbox),
        "marginal_KL_sum_exact": log2_expr_json(kl),
        "marginal_KL_sum_decimal_12dp": log2_expr_decimal(kl),
        "uniform_TC_minus_log2_box_over_E_exact": log2_expr_json(diff),
        "identity_residual_exact": log2_expr_json(residual),
        "identity_holds": residual == {},
        "uniform_TC_equals_log2_box_over_E": tc == logbox,
    }


def weighted_entropy_exact(weights: Dict[object, Fraction]) -> Log2Expr:
    """Exact Shannon entropy (bits) of a finite rational distribution."""
    expr: Log2Expr = {}
    for p in weights.values():
        p = Fraction(p)
        if p < 0:
            raise ValueError("negative probability")
        if p == 0:
            continue
        term = log2_rational_exact(Fraction(1, 1) / p)
        expr = add_log2_exact(expr, scale_log2_exact(term, p))
    return expr


def weighted_total_correlation_exact(
    joint: Dict[Tuple[int, ...], Fraction], k: int
) -> Log2Expr:
    """Exact TC = sum_i H(p_i) - H(p) for a rational joint distribution."""
    if not joint:
        raise ValueError("weighted_total_correlation_exact requires nonempty support")
    joint_frac = {t: Fraction(p) for t, p in joint.items()}
    if any(p < 0 for p in joint_frac.values()):
        raise ValueError("negative probability")
    if sum(joint_frac.values(), Fraction(0)) != 1:
        raise ValueError("joint weights must sum to 1")
    joint_h = weighted_entropy_exact(joint_frac)
    expr: Log2Expr = {}
    for i in range(k):
        marg: Dict[int, Fraction] = {}
        for t, p in joint_frac.items():
            if p:
                marg[t[i]] = marg.get(t[i], Fraction(0)) + p
        expr = add_log2_exact(expr, weighted_entropy_exact(marg))
    return add_log2_exact(expr, joint_h, -1)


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


def full_box_weight_record(p: Sequence[Sequence[Fraction]]) -> Dict[str, object]:
    """Exact record for a positive rational 2x2 full-box distribution.

    For arbitrary weights on a full box, total correlation is
    D_KL(p || prod_i p_i), so TC=0 iff p factorizes as the product of its
    coordinate marginals; support being a full box is necessary but not
    sufficient for TC=0.
    """
    p = tuple(tuple(Fraction(x) for x in row) for row in p)
    if len(p) != 2 or any(len(row) != 2 for row in p):
        raise ValueError("full_box_weight_record expects a 2x2 matrix")
    if any(x <= 0 for row in p for x in row):
        raise ValueError("full_box_weight_record requires positive entries")
    row = [sum(p[i]) for i in range(2)]
    col = [sum(p[i][j] for i in range(2)) for j in range(2)]
    if sum(row) != 1 or sum(col) != 1:
        raise ValueError("full_box_weight_record weights must sum to 1")
    mismatches = []
    for i in range(2):
        for j in range(2):
            if p[i][j] != row[i] * col[j]:
                mismatches.append([i, j])
    joint = {(i, j): p[i][j] for i in range(2) for j in range(2)}
    tc = weighted_total_correlation_exact(joint, 2)
    is_product = len(mismatches) == 0
    assert (tc == {}) == is_product
    return {
        "weights": [[str(x) for x in r] for r in p],
        "marginals": {"row": [str(x) for x in row], "col": [str(x) for x in col]},
        "support_is_full_box": all(p[i][j] > 0 for i in range(2) for j in range(2)),
        "product_mismatches": mismatches,
        "is_product": is_product,
        "total_correlation_exact": log2_expr_json(tc),
        "total_correlation_decimal_12dp": log2_expr_decimal(tc),
        "exact_tc_positive": tc != {},
        "exact_tc_zero": tc == {},
    }


def product_support_product_weights() -> Dict[str, object]:
    """Nonuniform product distribution on the full 2x2 box; exact TC=0."""
    return full_box_weight_record(
        [[Fraction(1, 3), Fraction(1, 3)], [Fraction(1, 6), Fraction(1, 6)]]
    )


def product_support_correlated_weights() -> Dict[str, object]:
    """Non-product distribution on the full 2x2 box; exact TC>0."""
    return full_box_weight_record(
        [[Fraction(2, 5), Fraction(1, 10)], [Fraction(1, 10), Fraction(2, 5)]]
    )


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
