"""Exact local-rule structure for all 256 elementary cellular automata.

Rule convention (context.md):
    f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1
with ``l`` the left neighbour, ``c`` the centre, ``h`` the right neighbour.

Local-map truth-table convention used throughout this lane
-----------------------------------------------------------
``local_table(rule, t)`` is the exact Boolean function

    x_{-t..t}  ->  (F_rule^t(x))_0

on the infinite line.  Its list index is a bit mask of length ``2*t+1`` with
bit ``b`` equal to ``x_{b-t}``.  Thus bit 0 is the leftmost cell ``x_{-t}``
and bit ``2*t`` is the rightmost cell ``x_t``.  For ``t = 1`` the rule truth
index is ``4*bit0 + 2*bit1 + bit2``.

This convention is stricter than the usual ``r >> (4*l+2*c+h)`` indexing and
is tested explicitly so local-map comparisons (shift relations, conjunction /
disjunction normal forms) cannot silently transpose left and right.
"""

from __future__ import annotations

from itertools import product
from typing import Dict, List, Optional, Sequence, Tuple

Bit = int
Triple = Tuple[int, int, int]


def rule_output(rule: int, left: int, center: int, right: int) -> int:
    """Calibration rule convention ``f_r(l,c,h) = (r >> (4*l+2*c+h)) & 1``."""
    if not 0 <= rule <= 255:
        raise ValueError(f"rule must be in 0..255, got {rule}")
    return (rule >> (4 * left + 2 * center + right)) & 1


def truth_table(rule: int) -> Tuple[int, ...]:
    """Eight-entry truth table indexed by ``4*l + 2*c + h``."""
    return tuple(rule_output(rule, l, c, h) for l in (0, 1) for c in (0, 1) for h in (0, 1))


# ---------------------------------------------------------------------------
# Affine / linear / Boolean-structure classifiers
# ---------------------------------------------------------------------------


def affine_params(rule: int) -> Optional[Tuple[int, int, int, int]]:
    """Return ``(a,b,d,e)`` with f = a*l ^ b*c ^ d*h ^ e, or None."""
    e = rule_output(rule, 0, 0, 0)
    a = rule_output(rule, 1, 0, 0) ^ e
    b = rule_output(rule, 0, 1, 0) ^ e
    d = rule_output(rule, 0, 0, 1) ^ e
    ok = all(
        rule_output(rule, l, c, h) == (a * l) ^ (b * c) ^ (d * h) ^ e
        for l, c, h in product((0, 1), repeat=3)
    )
    if not ok:
        return None
    return (a, b, d, e)


def is_linear(rule: int) -> bool:
    params = affine_params(rule)
    return params is not None and params[3] == 0


def is_affine(rule: int) -> bool:
    return affine_params(rule) is not None


def rule_class(rule: int) -> str:
    """One of ``linear`` (8 rules), ``affine_nonlinear`` (8), ``nonlinear`` (240)."""
    params = affine_params(rule)
    if params is None:
        return "nonlinear"
    return "linear" if params[3] == 0 else "affine_nonlinear"


def anf_monomials(rule: int) -> List[Tuple[str, ...]]:
    """Exact algebraic normal form monomials over GF(2) in variables l,c,h."""
    coeffs = [rule_output(rule, (i >> 2) & 1, (i >> 1) & 1, i & 1) for i in range(8)]
    # Mobius transform on the 3-bit cube; bit 2 = l, bit 1 = c, bit 0 = h.
    for bit in range(3):
        step = 1 << bit
        for mask in range(8):
            if mask & step:
                coeffs[mask] ^= coeffs[mask ^ step]
    names = {2: "l", 1: "c", 0: "h"}
    monomials: List[Tuple[str, ...]] = []
    for mask in range(8):
        if coeffs[mask]:
            monomials.append(tuple(names[b] for b in (2, 1, 0) if (mask >> b) & 1))
    return monomials


def anf_degree(rule: int) -> int:
    return max((len(m) for m in anf_monomials(rule)), default=0)


def anf_string(rule: int) -> str:
    mons = anf_monomials(rule)
    if not mons:
        return "0"
    parts = ["*".join(m) if m else "1" for m in mons]
    return " ^ ".join(parts)


def is_monotone(rule: int) -> bool:
    """Increasing in each of l,c,h."""
    for l, c, h in product((0, 1), repeat=3):
        if l == 0 and rule_output(rule, 0, c, h) > rule_output(rule, 1, c, h):
            return False
        if c == 0 and rule_output(rule, l, 0, h) > rule_output(rule, l, 1, h):
            return False
        if h == 0 and rule_output(rule, l, c, 0) > rule_output(rule, l, c, 1):
            return False
    return True


def is_unate(rule: int) -> bool:
    """Each variable is either nondecreasing, nonincreasing, or constant."""
    for var in range(3):
        diffs: List[int] = []
        for l, c, h in product((0, 1), repeat=3):
            if var == 0 and l == 0:
                diffs.append(rule_output(rule, 1, c, h) - rule_output(rule, 0, c, h))
            elif var == 1 and c == 0:
                diffs.append(rule_output(rule, l, 1, h) - rule_output(rule, l, 0, h))
            elif var == 2 and h == 0:
                diffs.append(rule_output(rule, l, c, 1) - rule_output(rule, l, c, 0))
        if any(v > 0 for v in diffs) and any(v < 0 for v in diffs):
            return False
    return True


def permutive_flags(rule: int) -> Dict[str, bool]:
    left = all(
        rule_output(rule, 0, c, h) != rule_output(rule, 1, c, h)
        for c, h in product((0, 1), repeat=2)
    )
    right = all(
        rule_output(rule, l, c, 0) != rule_output(rule, l, c, 1)
        for l, c in product((0, 1), repeat=2)
    )
    center = all(
        rule_output(rule, l, 0, h) != rule_output(rule, l, 1, h)
        for l, h in product((0, 1), repeat=2)
    )
    return {
        "left_permutive": left,
        "right_permutive": right,
        "bipermutive": left and right,
        "center_permutive": center,
    }


# ---------------------------------------------------------------------------
# Local map powers on the infinite line
# ---------------------------------------------------------------------------


def local_table(rule: int, t: int) -> List[int]:
    """Exact truth table of ``(F^t x)_0`` on the window ``x_{-t..t}``.

    Index bit b is input position b-t (bit 0 = leftmost).  For ``t=0`` the
    table is the identity on one bit: ``[0, 1]``.
    """
    if t < 0:
        raise ValueError("time must be non-negative")
    if t == 0:
        return [0, 1]
    # t = 1: bit0=l, bit1=c, bit2=h.
    vals = [0] * 8
    for mask in range(8):
        vals[mask] = rule_output(rule, mask & 1, (mask >> 1) & 1, (mask >> 2) & 1)
    for step in range(2, t + 1):
        prev = vals
        pn = 2 * (step - 1) + 1
        pmask = (1 << pn) - 1
        vals = [0] * (1 << (2 * step + 1))
        for mask in range(1 << (2 * step + 1)):
            vals[mask] = rule_output(
                rule,
                prev[mask & pmask],
                prev[(mask >> 1) & pmask],
                prev[(mask >> 2) & pmask],
            )
    return vals


def iterate_tables(rule: int, max_t: int) -> Dict[int, List[int]]:
    """All local tables t=1..max_t built in one recursive pass."""
    if max_t < 1:
        return {}
    tables: Dict[int, List[int]] = {}
    vals = [0] * 8
    for mask in range(8):
        vals[mask] = rule_output(rule, mask & 1, (mask >> 1) & 1, (mask >> 2) & 1)
    tables[1] = vals
    for t in range(2, max_t + 1):
        prev = tables[t - 1]
        pn = 2 * (t - 1) + 1
        pmask = (1 << pn) - 1
        vals = [0] * (1 << (2 * t + 1))
        for mask in range(1 << (2 * t + 1)):
            vals[mask] = rule_output(
                rule,
                prev[mask & pmask],
                prev[(mask >> 1) & pmask],
                prev[(mask >> 2) & pmask],
            )
        tables[t] = vals
    return tables


def dependency_offsets(table: Sequence[int], t: int) -> Tuple[int, ...]:
    """Exact variables (offsets in [-t,t]) on which a local table depends."""
    if t == 0:
        return (0,)
    n = 2 * t + 1
    deps: List[int] = []
    for bit in range(n):
        step = 1 << bit
        for mask in range(1 << n):
            if not (mask & step) and table[mask] != table[mask | step]:
                deps.append(bit - t)
                break
    return tuple(deps)


def table_affine_params(table: Sequence[int], t: int) -> Optional[Tuple[int, Tuple[int, ...]]]:
    """If the local map is affine, return (constant, coefficients per offset)."""
    n = 2 * t + 1
    base = table[0]
    coeffs = tuple(table[1 << bit] ^ base for bit in range(n))
    for mask in range(1 << n):
        pred = base
        for bit in range(n):
            if (mask >> bit) & 1:
                pred ^= coeffs[bit]
        if pred != table[mask]:
            return None
    return base, coeffs


def table_algebraic_degree(table: Sequence[int], t: int) -> int:
    """Exact ANF degree of a local table via the Mobius transform."""
    n = 2 * t + 1
    coeffs = list(table)
    for bit in range(n):
        step = 1 << bit
        for mask in range(1 << n):
            if mask & step:
                coeffs[mask] ^= coeffs[mask ^ step]
    return max((mask.bit_count() for mask, v in enumerate(coeffs) if v), default=0)


def table_anf_monomial_count(table: Sequence[int], t: int) -> int:
    n = 2 * t + 1
    coeffs = list(table)
    for bit in range(n):
        step = 1 << bit
        for mask in range(1 << n):
            if mask & step:
                coeffs[mask] ^= coeffs[mask ^ step]
    return sum(1 for v in coeffs if v)


def conjunction_disjunction_form(
    table: Sequence[int], t: int
) -> Optional[Tuple[str, Tuple[Tuple[int, int], ...]]]:
    """Recognise exact single-conjunction / single-disjunction forms.

    Returns ``("and", literals)`` if output=1 on exactly one assignment of the
    dependency variables, and ``("or", literals)`` if output=0 on exactly one
    assignment.  ``literals`` lists ``(offset, value)`` pairs for every
    dependency offset.  Projections are reported as one-literal forms.
    """
    n = 2 * t + 1
    deps = dependency_offsets(table, t)
    dep_mask = sum(1 << (d + t) for d in deps)
    ones = [mask for mask, v in enumerate(table) if v]
    zeros = [mask for mask, v in enumerate(table) if not v]
    expected = 1 << (n - len(deps))
    if len(ones) == expected:
        anchor = ones[0] if ones else 0
        if all(((mask ^ anchor) & dep_mask) == 0 for mask in ones):
            return ("and", tuple((d, (anchor >> (d + t)) & 1) for d in deps))
    if len(zeros) == expected:
        anchor = zeros[0] if zeros else 0
        if all(((mask ^ anchor) & dep_mask) == 0 for mask in zeros):
            return ("or", tuple((d, (anchor >> (d + t)) & 1) for d in deps))
    return None


def local_map_is_affine(table: Sequence[int], t: int) -> bool:
    return table_affine_params(table, t) is not None


def local_map_is_constant(table: Sequence[int]) -> bool:
    return len(set(table)) == 1


def local_map_constant_value(table: Sequence[int]) -> Optional[int]:
    values = set(table)
    if len(values) == 1:
        return next(iter(values))
    return None


# ---------------------------------------------------------------------------
# Local symbol conjugacies and equivalences
# ---------------------------------------------------------------------------


def mirror_rule(rule: int) -> int:
    """Spatial reflection: f'(l,c,h) = f(h,c,l)."""
    out = 0
    for l, c, h in product((0, 1), repeat=3):
        if rule_output(rule, h, c, l):
            out |= 1 << (4 * l + 2 * c + h)
    return out


def state_complement_conjugate_rule(rule: int) -> int:
    """Conjugacy by global bit flip: f'(l,c,h) = 1 ^ f(1^l, 1^c, 1^h)."""
    out = 0
    for l, c, h in product((0, 1), repeat=3):
        val = 1 ^ rule_output(rule, 1 ^ l, 1 ^ c, 1 ^ h)
        if val:
            out |= 1 << (4 * l + 2 * c + h)
    return out


def output_complement_rule(rule: int) -> int:
    """Output flip f' = 1 ^ f (a local output relabeling, not a conjugacy)."""
    return rule ^ 255


def local_conjugacy_orbit(rule: int) -> Tuple[int, ...]:
    """Orbit under spatial reflection and global state complement."""
    seen = {rule}
    stack = [rule]
    while stack:
        r = stack.pop()
        for nxt in (mirror_rule(r), state_complement_conjugate_rule(r)):
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return tuple(sorted(seen))


def local_conjugacy_to_affine(rule: int) -> bool:
    """Whether some reflection/state-complement conjugate is affine."""
    return any(is_affine(r) for r in local_conjugacy_orbit(rule))


def affine_block2_conjugacy_hits(rule: int) -> List[int]:
    """Indices of 2-cell block bijections making the block map GF(2)-affine.

    A bijection ``psi`` of the 4 two-bit blocks is applied independently to
    each disjoint pair of cells.  The induced radius-one block map on triples
    of 2-bit blocks (six input bits -> two output bits) is tested for being
    affine over GF(2) on all 64 block neighbourhoods.  A return value of []
    means no such block-2 conjugacy to an affine 4-state CA exists.

    This is a bounded block-size-2 test, not an exhaustive conjugacy search
    over all block lengths.
    """
    from itertools import permutations

    perms = list(permutations(range(4)))

    def raw_block_map() -> List[int]:
        table = [0] * 64
        for bm in range(4):
            for b0 in range(4):
                for bp in range(4):
                    cells = [
                        (bm >> 0) & 1,
                        (bm >> 1) & 1,
                        (b0 >> 0) & 1,
                        (b0 >> 1) & 1,
                        (bp >> 0) & 1,
                        (bp >> 1) & 1,
                    ]
                    y0 = rule_output(rule, cells[1], cells[2], cells[3])
                    y1 = rule_output(rule, cells[2], cells[3], cells[4])
                    table[bm | (b0 << 2) | (bp << 4)] = y0 | (y1 << 1)
        return table

    def is_affine_6(vals: List[int]) -> bool:
        base = vals[0]
        coeff = [vals[1 << i] ^ base for i in range(6)]
        for mask in range(64):
            pred = base
            for i in range(6):
                if (mask >> i) & 1:
                    pred ^= coeff[i]
            if pred != vals[mask]:
                return False
        return True

    raw = raw_block_map()
    hits: List[int] = []
    for pi, perm in enumerate(perms):
        phi = {i: perm[i] for i in range(4)}
        inv = {v: k for k, v in phi.items()}
        itab = [0] * 64
        for bm in range(4):
            for b0 in range(4):
                for bp in range(4):
                    out_raw = raw[bm | (b0 << 2) | (bp << 4)]
                    idx = inv[bm] | (inv[b0] << 2) | (inv[bp] << 4)
                    itab[idx] = phi[out_raw]
        if is_affine_6([v & 1 for v in itab]) and is_affine_6([(v >> 1) & 1 for v in itab]):
            hits.append(pi)
    return hits


__all__ = [
    "rule_output",
    "truth_table",
    "affine_params",
    "is_linear",
    "is_affine",
    "rule_class",
    "anf_monomials",
    "anf_degree",
    "anf_string",
    "is_monotone",
    "is_unate",
    "permutive_flags",
    "local_table",
    "iterate_tables",
    "dependency_offsets",
    "table_affine_params",
    "table_algebraic_degree",
    "table_anf_monomial_count",
    "conjunction_disjunction_form",
    "local_map_is_affine",
    "local_map_is_constant",
    "local_map_constant_value",
    "mirror_rule",
    "state_complement_conjugate_rule",
    "output_complement_rule",
    "local_conjugacy_orbit",
    "local_conjugacy_to_affine",
    "affine_block2_conjugacy_hits",
]
