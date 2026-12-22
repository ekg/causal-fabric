"""Structural algebra for nonlinear elementary/block CA (Round 7B lane 4).

Everything in this module is exact and finite.  Rule convention (context.md):

    f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1

for left, centre, right neighbours on a periodic binary ring.  A local rule
of radius t is represented by a tuple of length 2^(2t+1), indexed by the
window bits with the leftmost offset -t as the most significant bit;
F^0 is the radius-0 identity tuple (0, 1).

The module classifies all 256 elementary rules by ANF degree, monotonicity,
permutivity, range-AND/OR form, full-shift eventual periodicity, shift
structure, decimation, 2-cell block structure, and exact minimal
AND/OR/NOT-leaf formula size.  No asymptotic or universality claim is made.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Boolean function basics
# ---------------------------------------------------------------------------

def truth_table(rule: int) -> Tuple[int, ...]:
    """Return the 8-entry truth table indexed by 4*l + 2*c + h."""
    return tuple((int(rule) >> v) & 1 for v in range(8))


def rule_value(rule: int, l: int, c: int, h: int) -> int:
    return (int(rule) >> (4 * l + 2 * c + h)) & 1


def affine_params(rule: int) -> Optional[Dict[str, int]]:
    """Return a,b,d,e for f = a*l ^ b*c ^ d*h ^ e, or None."""
    r = int(rule)
    e = rule_value(r, 0, 0, 0)
    a = rule_value(r, 1, 0, 0) ^ e
    b = rule_value(r, 0, 1, 0) ^ e
    d = rule_value(r, 0, 0, 1) ^ e
    ok = all(
        rule_value(r, l, c, h) == ((a * l) ^ (b * c) ^ (d * h) ^ e)
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    )
    return {"a": a, "b": b, "d": d, "e": e} if ok else None


AFFINE_RULES = tuple(r for r in range(256) if affine_params(r) is not None)
NONLINEAR_RULES = tuple(r for r in range(256) if affine_params(r) is None)


def anf_coefficients(rule: int) -> Tuple[int, ...]:
    """GF(2) ANF coefficients indexed by variable subset mask.

    Variable bit positions: l = bit 2, c = bit 1, h = bit 0.  Index m is the
    monomial product of variables whose bits are set in m (m=0 is constant).
    """
    vals = [rule_value(rule, (v >> 2) & 1, (v >> 1) & 1, v & 1) for v in range(8)]
    a = vals[:]
    for i in range(3):
        for m in range(8):
            if m & (1 << i):
                a[m] ^= a[m ^ (1 << i)]
    return tuple(a)


def anf_degree(rule: int) -> int:
    coeffs = anf_coefficients(rule)
    nz = [m.bit_count() for m, v in enumerate(coeffs) if v]
    return max(nz) if nz else 0


def anf_monomial_count(rule: int) -> int:
    return sum(1 for v in anf_coefficients(rule) if v)


def is_monotone(rule: int) -> bool:
    for x in range(8):
        fx = rule_value(rule, (x >> 2) & 1, (x >> 1) & 1, x & 1)
        for y in range(8):
            if (x & ~y) == 0:
                fy = rule_value(rule, (y >> 2) & 1, (y >> 1) & 1, y & 1)
                if fx > fy:
                    return False
    return True


def is_antitone(rule: int) -> bool:
    for x in range(8):
        fx = rule_value(rule, (x >> 2) & 1, (x >> 1) & 1, x & 1)
        for y in range(8):
            if (x & ~y) == 0:
                fy = rule_value(rule, (y >> 2) & 1, (y >> 1) & 1, y & 1)
                if fx < fy:
                    return False
    return True


def permutivity(rule: int) -> Dict[str, bool]:
    """Left/right/bi-permutivity; a bijection on {0,1} means dependence XOR."""
    left = all(
        rule_value(rule, 0, c, h) != rule_value(rule, 1, c, h)
        for c in (0, 1)
        for h in (0, 1)
    )
    right = all(
        rule_value(rule, l, c, 0) != rule_value(rule, l, c, 1)
        for l in (0, 1)
        for c in (0, 1)
    )
    return {"left": left, "right": right, "bi": left and right}


def essential_variables(rule: int) -> Tuple[str, ...]:
    out = []
    if any(rule_value(rule, 0, c, h) != rule_value(rule, 1, c, h)
           for c in (0, 1) for h in (0, 1)):
        out.append("l")
    if any(rule_value(rule, l, 0, h) != rule_value(rule, l, 1, h)
           for l in (0, 1) for h in (0, 1)):
        out.append("c")
    if any(rule_value(rule, l, c, 0) != rule_value(rule, l, c, 1)
           for l in (0, 1) for c in (0, 1)):
        out.append("h")
    return tuple(out)


# ---------------------------------------------------------------------------
# Pure range OR / AND rules
# ---------------------------------------------------------------------------

def pure_range_rule(op: str, offsets: Sequence[int]) -> int:
    """Truth table of OR/AND of the variables at the given offsets.

    Offset -1 is l, 0 is c, +1 is h.  Offsets must be nonempty and in that
    set.
    """
    offs = tuple(sorted(offsets))
    if op not in ("OR", "AND") or not offs or any(o not in (-1, 0, 1) for o in offs):
        raise ValueError("bad pure range rule specification")
    r = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                vals = {-1: l, 0: c, 1: h}
                if op == "OR":
                    v = 0
                    for o in offs:
                        v |= vals[o]
                else:
                    v = 1
                    for o in offs:
                        v &= vals[o]
                if v:
                    r |= 1 << (4 * l + 2 * c + h)
    return r


PURE_RANGE_SPECS: Dict[int, Tuple[str, Tuple[int, ...]]] = {}
for _mask in range(1, 8):
    _offs = tuple(o for o in (-1, 0, 1) if _mask & (1 << (o + 1)))
    for _op in ("OR", "AND"):
        PURE_RANGE_SPECS[pure_range_rule(_op, _offs)] = (_op, _offs)
# constants are handled separately, not as pure nonempty range rules.
PURE_RANGE_RULES = tuple(sorted(PURE_RANGE_SPECS))
PURE_RANGE_NONLINEAR = tuple(r for r in PURE_RANGE_RULES if r in NONLINEAR_RULES)


def pure_range_offsets(rule: int) -> Optional[Tuple[str, Tuple[int, ...]]]:
    return PURE_RANGE_SPECS.get(rule)


# ---------------------------------------------------------------------------
# Symmetries and equivalence classes
# ---------------------------------------------------------------------------

def conjugate_bitflip(rule: int) -> int:
    """Global alphabet complement conjugacy: f'(x) = 1 - f(1-x)."""
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                if 1 - rule_value(rule, 1 - l, 1 - c, 1 - h):
                    out |= 1 << (4 * l + 2 * c + h)
    return out


def reflect_rule(rule: int) -> int:
    """Spatial reflection l <-> h."""
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                if rule_value(rule, h, c, l):
                    out |= 1 << (4 * l + 2 * c + h)
    return out


def local_negation_transform(rule: int, in_mask: int, out_neg: bool, reflect: bool) -> int:
    """Apply input bit negations (mask bits for l,c,h), optional output
    negation, and optional reflection."""
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                il = l ^ ((in_mask >> 2) & 1)
                ic = c ^ ((in_mask >> 1) & 1)
                ih = h ^ (in_mask & 1)
                if reflect:
                    il, ih = ih, il
                v = rule_value(rule, il, ic, ih)
                if out_neg:
                    v ^= 1
                if v:
                    out |= 1 << (4 * l + 2 * c + h)
    return out


def npn_orbit(rule: int) -> Tuple[int, ...]:
    """Orbit under reflection, independent input negations, output negation."""
    orb = set()
    for in_mask in range(8):
        for out_neg in (False, True):
            for refl in (False, True):
                orb.add(local_negation_transform(rule, in_mask, out_neg, refl))
    return tuple(sorted(orb))


def cr_orbit(rule: int) -> Tuple[int, ...]:
    """Orbit under bit-flip conjugacy and spatial reflection."""
    orb = {rule}
    changed = True
    while changed:
        changed = False
        for r in list(orb):
            for q in (conjugate_bitflip(r), reflect_rule(r)):
                if q not in orb:
                    orb.add(q)
                    changed = True
    return tuple(sorted(orb))


def shift_relation(rule_r: int, rule_g: int, shift: int) -> bool:
    """True iff F_r(x)_i = F_g(x)_{i+shift} for all configurations.

    Checked on all 7-bit windows (offset -3..3), sufficient because both
    sides depend on at most offsets [-3,3] when |shift|<=2.
    """
    if not (-2 <= shift <= 2):
        return False
    for w in range(128):
        def bit(off: int) -> int:
            return (w >> (3 - off)) & 1
        lhs = rule_value(rule_r, bit(-1), bit(0), bit(1))
        rhs = rule_value(rule_g, bit(shift - 1), bit(shift), bit(shift + 1))
        if lhs != rhs:
            return False
    return True


# ---------------------------------------------------------------------------
# Iterated local rules (full shift) and exact certificates
# ---------------------------------------------------------------------------

def local_rule_tables(rule: int, max_t: int = 6) -> List[Tuple[int, ...]]:
    """Return [R_0, ..., R_max_t] where R_t is the radius-t local rule of F^t."""
    tab = truth_table(rule)
    R: List[List[int]] = [[0, 1]]
    for t in range(max_t):
        prev = R[-1]
        L = 2 * t + 3
        mask = (1 << (L - 2)) - 1
        nxt = [0] * (1 << L)
        for w in range(1 << L):
            left = prev[w >> 2]
            mid = prev[(w >> 1) & mask]
            right = prev[w & mask]
            nxt[w] = tab[(left << 2) | (mid << 1) | right]
        R.append(tuple(nxt))
    return [tuple(x) for x in R]


@lru_cache(maxsize=None)
def _cached_tables(rule: int, max_t: int) -> Tuple[Tuple[int, ...], ...]:
    return tuple(local_rule_tables(rule, max_t))


def local_rule_table(rule: int, t: int) -> Tuple[int, ...]:
    return _cached_tables(rule, max(t, 1))[t]


def identity_holds(R: Sequence[Sequence[int]], t0: int, p: int) -> bool:
    """Check F^(t0+p) == F^t0 on all radius-(t0+p) windows."""
    if t0 + p >= len(R):
        raise ValueError("table range too small")
    Rt0 = R[t0]
    Rt = R[t0 + p]
    mask0 = (1 << (2 * t0 + 1)) - 1
    return all(v == Rt0[(w >> p) & mask0] for w, v in enumerate(Rt))


def eventual_period_certificate(rule: int, max_total: int = 6) -> Optional[Tuple[int, int]]:
    """Minimal (t0,p) with t0+p<=max_total and F^(t0+p)=F^t0 on the full shift.

    Returns None if no certificate exists in the bounded search.  The check
    is a finite local-rule identity and therefore proves the global identity on
    every ring (periodic configurations are valid infinite configurations).
    """
    R = _cached_tables(rule, max_total)
    for total in range(1, max_total + 1):
        for t0 in range(0, total):
            p = total - t0
            if identity_holds(R, t0, p):
                return (t0, p)
    return None


def nilpotent_certificate(rule: int, max_t: int = 6) -> Optional[Tuple[int, int]]:
    """Minimal (t, c) with F^t constant c on all configurations."""
    R = _cached_tables(rule, max_t)
    for t in range(1, max_t + 1):
        if len(set(R[t])) == 1:
            return (t, R[t][0])
    return None


def order_certificate(rule: int, max_p: int = 6) -> Optional[int]:
    """Minimal p with F^p = identity on the full shift, if p<=max_p."""
    R = _cached_tables(rule, max_p)
    for p in range(1, max_p + 1):
        if all(v == ((w >> p) & 1) for w, v in enumerate(R[p])):
            return p
    return None


def is_idempotent(rule: int) -> bool:
    R = _cached_tables(rule, 2)
    return identity_holds(R, 1, 1)


def shift_idempotent_shifts(rule: int) -> Tuple[int, ...]:
    """All s in [-2,2] with F^2(x)_i = F(x)_{i+s} on the full shift."""
    R = _cached_tables(rule, 2)
    R1, R2 = R[1], R[2]
    hits = []
    for s in range(-2, 3):
        ok = True
        for w in range(32):
            bits = []
            for o in (s - 1, s, s + 1):
                if not (-2 <= o <= 2):
                    ok = False
                    break
                bits.append((w >> (2 - o)) & 1)
            if not ok:
                break
            idx = (bits[0] << 2) | (bits[1] << 1) | bits[2]
            if R2[w] != R1[idx]:
                ok = False
                break
        if ok:
            hits.append(s)
    return tuple(hits)


def shift_square_factors(rule: int) -> Tuple[Tuple[int, int], ...]:
    """All (s,g) in [-2,2]x[0,255] with F_rule^2 = S^s F_g on the full shift.

    Missing offsets outside [-2,2] are allowed only when the corresponding
    variable of g is inessential.  The check is exact on all 32 five-bit
    windows.
    """
    R = _cached_tables(rule, 2)
    R2 = R[2]
    out = []
    for s in range(-2, 3):
        avail = [o for o in (s - 1, s, s + 1) if -2 <= o <= 2]
        vals: Dict[Tuple[int, ...], int] = {}
        ok = True
        for w in range(32):
            key = tuple((w >> (2 - o)) & 1 for o in avail)
            if key in vals and vals[key] != R2[w]:
                ok = False
                break
            vals[key] = R2[w]
        if not ok:
            continue
        g = 0
        for v in range(8):
            triple = ((v >> 2) & 1, (v >> 1) & 1, v & 1)
            key = tuple(triple[o - (s - 1)] for o in avail)
            if vals[key]:
                g |= 1 << v
        out.append((s, g))
    return tuple(out)


def decimation_factors(rule: int, max_d: int = 4) -> Tuple[Tuple[int, int], ...]:
    """All (d,g) with 2<=d<=max_d such that F_rule^d at cell i depends only on
    i-d, i, i+d and equals F_g on the d-decimated residue class."""
    R = _cached_tables(rule, max_d)
    out = []
    for d in range(2, max_d + 1):
        T = R[d]
        L = 2 * d + 1
        def coarse_value(w: int) -> int:
            a = (w >> (2 * d)) & 1
            b = (w >> d) & 1
            c = w & 1
            return T[(a << (2 * d)) | (b << d) | c]
        if all(T[w] == coarse_value(w) for w in range(1 << L)):
            g = 0
            for v in range(8):
                a, b, c = (v >> 2) & 1, (v >> 1) & 1, v & 1
                w = (a << (2 * d)) | (b << d) | c
                if T[w]:
                    g |= 1 << v
            out.append((d, g))
    return tuple(out)


# ---------------------------------------------------------------------------
# Block CA: induced 2-cell block presentation and S4 = AGL(2,2)
# ---------------------------------------------------------------------------

def block2_table(rule: int) -> Tuple[int, ...]:
    """64-entry table of the 2-cell block rule induced by an ECA rule.

    A block is two adjacent cells encoded as state = 2*first + second.  The
    table index is (L << 4) | (C << 2) | R for left, centre, right blocks.
    """
    tab = []
    for L in range(4):
        for C in range(4):
            for R in range(4):
                l1 = L & 1            # second cell of left block = x_{2j-1}
                c0 = (C >> 1) & 1     # first cell of centre block = x_{2j}
                c1 = C & 1            # second cell = x_{2j+1}
                r0 = (R >> 1) & 1     # first cell of right block = x_{2j+2}
                y0 = rule_value(rule, l1, c0, c1)
                y1 = rule_value(rule, c0, c1, r0)
                tab.append((y0 << 1) | y1)
    return tuple(tab)


def is_affine_vector_map(table: Sequence[int], n_in: int, n_out: int) -> bool:
    """Check whether a map {0,1}^n_in -> {0,1}^n_out is GF(2)-affine."""
    for ob in range(n_out):
        shift = n_out - 1 - ob
        vals = [(table[x] >> shift) & 1 for x in range(1 << n_in)]
        a = vals[:]
        for i in range(n_in):
            for m in range(1 << n_in):
                if m & (1 << i):
                    a[m] ^= a[m ^ (1 << i)]
        if any(v and m.bit_count() > 1 for m, v in enumerate(a)):
            return False
    return True


def block2_is_affine(rule: int) -> bool:
    return is_affine_vector_map(block2_table(rule), 6, 2)


def block2_permutivity(rule: int) -> Dict[str, bool]:
    """Whether the 4-state block rule is permutive in left/centre/right block."""
    tab = block2_table(rule)
    left = all(
        len({tab[(l << 4) | (c << 2) | r] for l in range(4)}) == 4
        for c in range(4) for r in range(4)
    )
    centre = all(
        len({tab[(l << 4) | (c << 2) | r] for c in range(4)}) == 4
        for l in range(4) for r in range(4)
    )
    right = all(
        len({tab[(l << 4) | (c << 2) | r] for r in range(4)}) == 4
        for l in range(4) for c in range(4)
    )
    return {"left": left, "centre": centre, "right": right}


def s4_block_affine_conjugacy_hits() -> Dict[int, int]:
    """Bounded b=2 check: rules whose block rule becomes affine under some
    relabeling phi in S4 of the four block states.

    Returns {rule: number_of_phi_hits}.  This is redundant with the theorem
    S4 = AGL(2,2) but is retained as an exact finite sanity check.
    """
    import itertools

    def inv(p: Tuple[int, ...]) -> Tuple[int, ...]:
        q = [0] * 4
        for i, v in enumerate(p):
            q[v] = i
        return tuple(q)

    hits: Dict[int, int] = {}
    for r in range(256):
        tab = block2_table(r)
        count = 0
        for phi in itertools.permutations(range(4)):
            ip = inv(phi)
            out = [0] * 64
            for L in range(4):
                for C in range(4):
                    for R in range(4):
                        idx = (ip[L] << 4) | (ip[C] << 2) | ip[R]
                        out[(L << 4) | (C << 2) | R] = phi[tab[idx]]
            if is_affine_vector_map(out, 6, 2):
                count += 1
        if count:
            hits[r] = count
    return hits


# ---------------------------------------------------------------------------
# Minimal formula size in the basis {AND, OR, negated literals, constants}
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def minimal_formula_costs(max_gates: int = 12) -> Tuple[Dict[int, int], Dict[int, str]]:
    """Exact minimal 2-input AND/OR formula size with free negated literals.

    Leaves are constants 0,1 and the six literals l,~l,c,~c,h,~h (cost 0);
    each binary AND/OR gate costs 1.  The dynamic program over 256 truth
    table values is exact: any formula is either a leaf or (A op B).
    """
    lits: Dict[str, int] = {"0": 0, "1": 0xFF}
    for name, var in (("l", 2), ("c", 1), ("h", 0)):
        m = 0
        mn = 0
        for v in range(8):
            if (v >> var) & 1:
                m |= 1 << v
            else:
                mn |= 1 << v
        lits[name] = m
        lits["~" + name] = mn
    cost: Dict[int, int] = {}
    expr: Dict[int, str] = {}
    for name, m in lits.items():
        if m not in cost or cost[m] > 0:
            cost[m] = 0
            expr[m] = name
    changed = True
    while changed:
        changed = False
        items = sorted(cost.items(), key=lambda kv: kv[1])
        for a, ca in items:
            if ca > max_gates:
                continue
            for b, cb in items:
                c = ca + cb + 1
                if c > max_gates:
                    continue
                for op, val in (("&", a & b), ("|", a | b)):
                    if val not in cost or c < cost[val]:
                        cost[val] = c
                        expr[val] = "(%s%s%s)" % (expr[a], op, expr[b])
                        changed = True
    return cost, expr


def eval_formula_string(expr: str) -> int:
    """Evaluate a formula string produced by minimal_formula_costs as 8-bit truth table."""
    lits: Dict[str, int] = {"0": 0, "1": 0xFF}
    for name, var in (("l", 2), ("c", 1), ("h", 0)):
        m = 0
        mn = 0
        for v in range(8):
            if (v >> var) & 1:
                m |= 1 << v
            else:
                mn |= 1 << v
        lits[name] = m
        lits["~" + name] = mn
    # Evaluate at truth-table level using recursive descent.
    s = expr

    def parse(i: int):
        if s[i] == "(":
            left, i = parse(i + 1)
            op = s[i]
            right, i = parse(i + 1)
            # skip closing paren
            assert s[i] == ")"
            if op == "&":
                return left & right, i + 1
            assert op == "|"
            return left | right, i + 1
        j = i
        if s[j] == "~":
            j += 1
        while j < len(s) and s[j].isalnum():
            j += 1
        return lits[s[i:j]], j

    val, end = parse(0)
    assert end == len(s)
    return val


# ---------------------------------------------------------------------------
# Finite-ring dynamics (bounded exact enumeration)
# ---------------------------------------------------------------------------

def ring_step_map(rule: int, N: int) -> List[int]:
    """Exact transition table on the N-cell periodic ring."""
    tab = truth_table(rule)
    m = 1 << N
    out = [0] * m
    for x in range(m):
        y = 0
        for i in range(N):
            l = (x >> ((i - 1) % N)) & 1
            c = (x >> i) & 1
            h = (x >> ((i + 1) % N)) & 1
            if tab[(l << 2) | (c << 1) | h]:
                y |= 1 << i
        out[x] = y
    return out


def ring_stats(rule: int, N: int) -> Dict[str, int]:
    """Exact image size, max transient, max cycle length and permutation order."""
    import math

    F = ring_step_map(rule, N)
    m = 1 << N
    color = [0] * m
    trans = [0] * m
    cyc = [0] * m
    max_trans = 0
    max_period = 0
    lcm = 1
    for s in range(m):
        if color[s]:
            continue
        path = []
        pos = {}
        x = s
        while color[x] == 0 and x not in pos:
            pos[x] = len(path)
            path.append(x)
            x = F[x]
        if x in pos:
            ci = pos[x]
            clen = len(path) - ci
            for v in path[ci:]:
                trans[v] = 0
                cyc[v] = clen
            for j in range(ci - 1, -1, -1):
                trans[path[j]] = trans[path[j + 1]] + 1
                cyc[path[j]] = clen
            lcm = lcm * clen // math.gcd(lcm, clen)
            max_period = max(max_period, clen)
        else:
            # x already finalized
            for j in range(len(path) - 1, -1, -1):
                nxt = F[path[j]]
                trans[path[j]] = trans[nxt] + 1
                cyc[path[j]] = cyc[nxt]
        for v in path:
            color[v] = 2
        max_trans = max(max_trans, max(trans[v] for v in path))
    return {
        "image_size": len(set(F)),
        "bijective": int(len(set(F)) == m),
        "max_transient": max_trans,
        "max_cycle": max_period,
        "order": lcm,
    }


# ---------------------------------------------------------------------------
# Global classification summary and query-easy coverage partition
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def classify_all() -> Dict[str, object]:
    affine = set(AFFINE_RULES)
    nonlinear = set(NONLINEAR_RULES)
    degree_counts: Dict[int, List[int]] = {}
    for r in range(256):
        degree_counts.setdefault(anf_degree(r), []).append(r)
    mono = {r for r in range(256) if is_monotone(r)}
    anti = {r for r in range(256) if is_antitone(r)}
    left_perm = {r for r in range(256) if permutivity(r)["left"]}
    right_perm = {r for r in range(256) if permutivity(r)["right"]}
    bi_perm = {r for r in range(256) if permutivity(r)["bi"]}
    pure = set(PURE_RANGE_RULES)
    eventual: Dict[int, Optional[Tuple[int, int]]] = {}
    nilpotent: Dict[int, Optional[Tuple[int, int]]] = {}
    order: Dict[int, Optional[int]] = {}
    idempotent = set()
    shiftidem: Dict[int, Tuple[int, ...]] = {}
    shift_square: Dict[int, Tuple[Tuple[int, int], ...]] = {}
    decim: Dict[int, Tuple[Tuple[int, int], ...]] = {}
    for r in range(256):
        eventual[r] = eventual_period_certificate(r, 6)
        nilpotent[r] = nilpotent_certificate(r, 6)
        order[r] = order_certificate(r, 6)
        if is_idempotent(r):
            idempotent.add(r)
        shiftidem[r] = shift_idempotent_shifts(r)
        shift_square[r] = shift_square_factors(r)
        decim[r] = decimation_factors(r, 4)
    eventual_set = {r for r, v in eventual.items() if v is not None}
    nilpotent_set = {r for r, v in nilpotent.items() if v is not None}
    finite_order_set = {r for r, v in order.items() if v is not None}
    shiftidem_set = {r for r, v in shiftidem.items() if v}
    block_aff = {r for r in range(256) if block2_is_affine(r)}
    block_perm = {r for r, v in ((r, block2_permutivity(r)) for r in range(256))
                  if any(v.values())}
    costs, exprs = minimal_formula_costs(12)
    degree_by_rule = {r: anf_degree(r) for r in range(256)}

    # Query-easy nonlinear partition (disjoint by construction).
    cat_eventual = sorted(nonlinear & eventual_set)
    cat_pure = sorted(nonlinear & pure)
    cat_shiftidem_extra = sorted(
        (nonlinear & shiftidem_set) - eventual_set - pure
    )
    cat_shift_square = sorted(
        r
        for r in nonlinear - eventual_set - pure - shiftidem_set
        if any(g != r and eventual[g] is not None for s, g in shift_square[r])
    )
    special = {23, 168, 224, 232, 234, 248}
    covered = set(cat_eventual) | set(cat_pure) | set(cat_shiftidem_extra) | set(cat_shift_square) | (nonlinear & special)
    uncovered = sorted(nonlinear - covered)
    easy_partition = {
        "eventual_periodic": cat_eventual,
        "pure_range": cat_pure,
        "shift_idempotent_extra": cat_shiftidem_extra,
        "shift_square_to_eventual": cat_shift_square,
        "special_monotone_majority": sorted(nonlinear & special),
    }
    for name, vals in easy_partition.items():
        assert set(vals) <= nonlinear
    # assert disjointness of the five categories
    cats = [set(v) for v in easy_partition.values()]
    for i in range(len(cats)):
        for j in range(i + 1, len(cats)):
            assert not (cats[i] & cats[j]), (i, j, cats[i] & cats[j])
    assert covered == set().union(*cats)
    assert len(covered) == sum(len(v) for v in easy_partition.values())
    return {
        "affine": sorted(affine),
        "nonlinear": sorted(nonlinear),
        "degree_counts": {k: sorted(v) for k, v in sorted(degree_counts.items())},
        "degree_by_rule": degree_by_rule,
        "monotone": sorted(mono),
        "antitone": sorted(anti),
        "left_permutive": sorted(left_perm),
        "right_permutive": sorted(right_perm),
        "bipermutive": sorted(bi_perm),
        "pure_range": pure,
        "eventual": eventual,
        "eventual_set": sorted(eventual_set),
        "nilpotent": nilpotent,
        "nilpotent_set": sorted(nilpotent_set),
        "order": order,
        "finite_order_set": sorted(finite_order_set),
        "idempotent": sorted(idempotent),
        "shiftidem": shiftidem,
        "shiftidem_set": sorted(shiftidem_set),
        "shift_square": shift_square,
        "decimation": decim,
        "block_affine": sorted(block_aff),
        "block_permutive": sorted(block_perm),
        "formula_costs": costs,
        "formula_exprs": exprs,
        "easy_partition": easy_partition,
        "covered_nonlinear": sorted(covered),
        "uncovered_nonlinear": uncovered,
    }


# ---------------------------------------------------------------------------
# Explicit nonlinear 4-state block CA example (permutive but not affine)
# ---------------------------------------------------------------------------

def nonlinear_permutive_block_table() -> Tuple[int, ...]:
    """64-entry block rule B(L,C,R) = R XOR (u_L & u_C, v_L ^ v_C).

    Here a block state is 2*u + v.  The rule is permutive in the right block
    variable (R -> R XOR g is a bijection for each fixed L,C) but is not a
    GF(2)-affine map on the 6 input bits because of the u_L & u_C term.
    """
    tab = [0] * 64
    for L in range(4):
        for C in range(4):
            for R in range(4):
                uL, vL = L >> 1, L & 1
                uC, vC = C >> 1, C & 1
                g = ((uL & uC) << 1) | (vL ^ vC)
                tab[(L << 4) | (C << 2) | R] = R ^ g
    return tuple(tab)


def block_ring_stats(table: Sequence[int], M: int) -> Dict[str, int]:
    """Exact image size / bijectivity / transient / cycle stats on M blocks."""
    import math

    m = 4 ** M

    def step(state: int) -> int:
        blocks_ = [(state >> (2 * j)) & 3 for j in range(M)]
        out = 0
        for j in range(M):
            v = table[(blocks_[(j - 1) % M] << 4) | (blocks_[j] << 2) | blocks_[(j + 1) % M]]
            out |= v << (2 * j)
        return out

    F = [step(s) for s in range(m)]
    color = [0] * m
    trans = [0] * m
    cyc = [0] * m
    max_trans = 0
    max_period = 0
    lcm = 1
    for s in range(m):
        if color[s]:
            continue
        path: List[int] = []
        pos: Dict[int, int] = {}
        x = s
        while color[x] == 0 and x not in pos:
            pos[x] = len(path)
            path.append(x)
            x = F[x]
        if x in pos:
            ci = pos[x]
            clen = len(path) - ci
            for v in path[ci:]:
                trans[v] = 0
                cyc[v] = clen
            for j in range(ci - 1, -1, -1):
                trans[path[j]] = trans[path[j + 1]] + 1
                cyc[path[j]] = clen
            lcm = lcm * clen // math.gcd(lcm, clen)
            max_period = max(max_period, clen)
        else:
            for j in range(len(path) - 1, -1, -1):
                nxt = F[path[j]]
                trans[path[j]] = trans[nxt] + 1
                cyc[path[j]] = cyc[nxt]
        for v in path:
            color[v] = 2
        max_trans = max(max_trans, max(trans[v] for v in path))
    img = len(set(F))
    return {
        "image_size": img,
        "state_count": m,
        "bijective": int(img == m),
        "max_transient": max_trans,
        "max_cycle": max_period,
        "order": lcm,
    }
