"""Exact arithmetic and finite certificates for Round-18 lane round18_ca_memory3.

All arithmetic is exact: Python integers, GF(2) bit-mask polynomials in
R_n = GF(2)[S]/(S^n + 1), extended Euclid over GF(2)[S], exact integer
spectral Gram matrices and characteristic polynomials (Faddeev-LeVerrier),
exact Myhill-Nerode partition refinement, and exact finite permutation
enumeration.  No floating point, randomness, wall clock, third-party library
or sibling-lane import is used.  Bounded computations certify only their
declared caps; every all-n theorem is proved analytically in notes.md.
"""

from __future__ import annotations

from itertools import product
from math import gcd


# ---------------------------------------------------------------------------
# GF(2) polynomials and the cyclic ring R_n = GF(2)[S]/(S^n + 1)
# ---------------------------------------------------------------------------


def gf2_deg(a: int) -> int:
    return a.bit_length() - 1


def gf2_poly_mul(a: int, b: int) -> int:
    """Ordinary GF(2)[S] multiplication (no reduction)."""
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
    return r


def gf2_poly_divmod(a: int, b: int):
    """Exact GF(2)[S] Euclidean division; returns (quotient, remainder)."""
    if b == 0:
        raise ZeroDivisionError("division by zero polynomial")
    q = 0
    db = gf2_deg(b)
    while a and gf2_deg(a) >= db:
        sh = gf2_deg(a) - db
        q ^= 1 << sh
        a ^= b << sh
    return q, a


def gf2_poly_mod(a: int, mod: int) -> int:
    return gf2_poly_divmod(a, mod)[1]


def ring_reduce(p: int, n: int) -> int:
    """Reduce a GF(2) polynomial modulo S^n + 1 using S^n = 1."""
    out = 0
    x = p
    while x:
        lsb = x & -x
        e = lsb.bit_length() - 1
        out ^= 1 << (e % n)
        x ^= lsb
    return out


def ring_mul(a: int, b: int, n: int) -> int:
    """Cyclic product in R_n = GF(2)[S]/(S^n + 1)."""
    mask = (1 << n) - 1
    a &= mask
    b &= mask
    if a == 0 or b == 0:
        return 0
    out = 0
    x = a
    while x:
        lsb = x & -x
        i = lsb.bit_length() - 1
        if i == 0:
            rot = b
        else:
            rot = ((b << i) | (b >> (n - i))) & mask
        out ^= rot
        x ^= lsb
    return out


def ring_pow(p: int, e: int, n: int) -> int:
    """Exact power in R_n by binary exponentiation."""
    if e < 0:
        raise ValueError("negative exponent")
    res = 1
    base = ring_reduce(p, n)
    while e:
        if e & 1:
            res = ring_mul(res, base, n)
        e >>= 1
        if e:
            base = ring_mul(base, base, n)
    return res


def ring_inv(p: int, n: int):
    """Inverse of p in R_n via extended Euclid, or None if not a unit."""
    mod = (1 << n) | 1
    a = gf2_poly_mod(p, mod)
    if a == 0:
        return None
    r0, r1 = mod, a
    t0, t1 = 0, 1
    while r1:
        q, r = gf2_poly_divmod(r0, r1)
        r0, r1 = r1, r
        t0, t1 = t1, t0 ^ gf2_poly_mul(q, t1)
    if r0 != 1:
        return None
    _, t = gf2_poly_divmod(t0, mod)
    return t & ((1 << n) - 1)


def is_unit(p: int, n: int) -> bool:
    return ring_inv(p, n) is not None


# ---------------------------------------------------------------------------
# Supports, layout group U_n, windows and radii
# ---------------------------------------------------------------------------


def support(mask: int, n: int):
    return [e for e in range(n) if (mask >> e) & 1]


def units_mod_n(n: int):
    return [m for m in range(1, n) if gcd(m, n) == 1]


def decimate(mask: int, m: int, n: int) -> int:
    """Ring endomorphism sigma_m: exponent e -> m*e mod n."""
    out = 0
    for e in support(mask, n):
        out |= 1 << ((m * e) % n)
    return out


def rev_mask(mask: int, n: int) -> int:
    """Reflection automorphism e -> -e mod n."""
    out = 0
    for e in support(mask, n):
        out |= 1 << ((-e) % n)
    return out


def signed_reps(mask: int, n: int):
    """Signed representatives in (-n/2, n/2]; antipode n/2 maps to +n/2."""
    out = []
    for e in support(mask, n):
        if 2 * e < n:
            out.append(e)
        elif 2 * e > n:
            out.append(e - n)
        else:
            out.append(n // 2)
    return sorted(out)


def signed_window(mask: int, n: int) -> int:
    """W(p) = max(0,b) - a from signed representatives; W(0)=0."""
    if mask == 0:
        return 0
    reps = signed_reps(mask, n)
    a, b = reps[0], reps[-1]
    return max(0, b) - a


def rho(mask: int, n: int) -> int:
    """Fixed-layout circular dependency radius."""
    if mask == 0:
        return 0
    reps = signed_reps(mask, n)
    return max(abs(x) for x in reps)


def span_circ(mask: int, n: int) -> int:
    """Layout-minimised streaming window over m in U_n."""
    best = None
    for m in units_mod_n(n):
        w = signed_window(decimate(mask, m, n), n)
        if best is None or w < best:
            best = w
    return best if best is not None else 0


def rho_circ(mask: int, n: int) -> int:
    best = None
    for m in units_mod_n(n):
        r = rho(decimate(mask, m, n), n)
        if best is None or r < best:
            best = r
    return best if best is not None else 0


def ball_mask(h: int, n: int) -> int:
    """B_h = sum_{a=-h}^{h} S^a in R_n (requires 2h < n)."""
    out = 0
    for a in range(-h, h + 1):
        out |= 1 << (a % n)
    return out


def family_inverse_mask(h: int, k: int, n: int) -> int:
    """Q_{h,k} = D_k(S^d) = sum_{i=-k}^{k} S^{d i}, d=2h+1."""
    d = 2 * h + 1
    out = 0
    for i in range(-k, k + 1):
        out |= 1 << ((d * i) % n)
    return out


# ---------------------------------------------------------------------------
# Elementary cellular automaton local rules (Wolfram numbering)
# ---------------------------------------------------------------------------


def eca_out(r: int, l: int, c: int, h: int) -> int:
    """ECA output; Wolfram bit index is 4*l + 2*c + h."""
    return (r >> (4 * l + 2 * c + h)) & 1


def eca_table(r: int):
    """Truth table dict (l,c,h)->bit on offsets (-1,0,1)."""
    return {(l, c, h): eca_out(r, l, c, h)
            for l, c, h in product((0, 1), repeat=3)}


def eca_dep_set(r: int):
    """Dependency offsets in {-1,0,1} computed from the full 8-row table."""
    tab = eca_table(r)
    D = []
    for off in (-1, 0, 1):
        idx = off + 1
        dep = False
        for bits, val in tab.items():
            b2 = list(bits)
            b2[idx] ^= 1
            if tab[tuple(b2)] != val:
                dep = True
                break
        if dep:
            D.append(off)
    return tuple(D)


def eca_permutive_in(r: int, off: int) -> bool:
    """True iff the binary local rule is bijective in x_off for every context."""
    if off not in eca_dep_set(r):
        return False
    tab = eca_table(r)
    idx = off + 1
    for bits in tab:
        b2 = list(bits)
        b2[idx] ^= 1
        if tab[tuple(b2)] == tab[bits]:
            return False
    return True


# ---------------------------------------------------------------------------
# Generic local rules on bi-infinite streams and Myhill-Nerode state counts
# ---------------------------------------------------------------------------


def make_rule(offsets, table):
    """Local rule with ordered dependency offsets and a truth table.

    ``table`` maps a bit tuple aligned with ``offsets`` to an output bit.
    """
    offs = tuple(sorted(offsets))
    return (offs, dict(table))


def eca_rule(r: int):
    tab = eca_table(r)
    return make_rule((-1, 0, 1), {tuple((l, c, h)): tab[(l, c, h)]
                                  for (l, c, h) in tab})


def rule_reduce_dependencies(rule):
    """Restrict a rule to its true dependency set (dummy offsets removed)."""
    offsets, table = rule
    k = len(offsets)
    dep_idx = []
    for j in range(k):
        dep = False
        for bits in product((0, 1), repeat=k):
            b2 = list(bits)
            b2[j] ^= 1
            if table[bits] != table[tuple(b2)]:
                dep = True
                break
        if dep:
            dep_idx.append(j)
    new_off = tuple(offsets[j] for j in dep_idx)
    new_tab = {}
    for bits in product((0, 1), repeat=k):
        key = tuple(bits[j] for j in dep_idx)
        val = table[bits]
        if key in new_tab:
            if new_tab[key] != val:
                raise ValueError("rule table inconsistent with dependency set")
        else:
            new_tab[key] = val
    return (new_off, new_tab)


def rule_eval(rule, value_at_offset):
    offsets, table = rule
    key = tuple(value_at_offset[o] for o in offsets)
    return table[key]


def rule_dep_set(rule):
    offsets, table = rule
    k = len(offsets)
    if k == 0:
        return ()
    dep_idx = []
    for j in range(k):
        dep = False
        for bits in product((0, 1), repeat=k):
            b2 = list(bits)
            b2[j] ^= 1
            if table[bits] != table[tuple(b2)]:
                dep = True
                break
        if dep:
            dep_idx.append(j)
    return tuple(offsets[j] for j in dep_idx)


def rule_permutive_extreme(rule):
    """True iff the reduced rule is permutive in its minimal dependency offset."""
    reduced = rule_reduce_dependencies(rule)
    offsets, table = reduced
    if not offsets:
        return False
    k = len(offsets)
    # minimal offset is offsets[0]
    for bits in product((0, 1), repeat=k):
        b2 = list(bits)
        b2[0] ^= 1
        if table[bits] == table[tuple(b2)]:
            return False
    return True


def rule_permutive_at(rule, off: int) -> bool:
    reduced = rule_reduce_dependencies(rule)
    offsets, table = reduced
    if off not in offsets:
        return False
    j = offsets.index(off)
    k = len(offsets)
    for bits in product((0, 1), repeat=k):
        b2 = list(bits)
        b2[j] ^= 1
        if table[bits] == table[tuple(b2)]:
            return False
    return True


def local_stride(rule):
    """Return (a, b, d0, W) for the reduced dependency set, or None if constant."""
    D = rule_dep_set(rule)
    if not D:
        return None
    a, b = D[0], D[-1]
    d0 = max(0, b)
    return a, b, d0, d0 - a


def _mealy_min_classes(states, out_fn, trans_fn):
    """Exact Moore/Myhill-Nerode partition refinement for a Mealy machine."""
    groups = {}
    for st in states:
        groups.setdefault((out_fn(st, 0), out_fn(st, 1)), []).append(st)
    part = list(groups.values())
    while True:
        sig = {st: gi for gi, g in enumerate(part) for st in g}
        new_groups = {}
        for gi, g in enumerate(part):
            for st in g:
                key = (out_fn(st, 0), out_fn(st, 1),
                       sig[trans_fn(st, 0)], sig[trans_fn(st, 1)])
                new_groups.setdefault(key, []).append(st)
        new_part = list(new_groups.values())
        if len(new_part) == len(part):
            break
        part = new_part
    return part


def mealy_classes_at_delay(rule, d: int):
    """Exact Myhill-Nerode state count of a local rule at declared causal delay d.

    Returns dict with q, L, a, b and class representative map if non-empty.
    Requires d >= max(0,b) for the reduced dependency set.
    """
    reduced = rule_reduce_dependencies(rule)
    offsets, table = reduced
    if not offsets:
        # constant local rule: one class regardless of delay
        return {"q": 1, "L": 0, "a": 0, "b": 0, "constant": True}
    a, b = offsets[0], offsets[-1]
    if d < max(0, b):
        raise ValueError("declared delay is not causal for this rule")
    L = d - a
    states = list(product((0, 1), repeat=L)) if L > 0 else [()]

    def eval_at(bits_by_pos):
        return rule_eval(reduced, {off: bits_by_pos[off] for off in offsets})

    def out_fn(state, inp):
        bits = list(state) + [inp]  # positions -L .. 0
        # output y_{-d}: local rule at cell j=-d, offset off -> pos -d+off
        vals = {}
        for off in offsets:
            pos = -d + off
            if -L <= pos <= 0:
                vals[off] = bits[pos + L]
            else:  # pragma: no cover - ruled out by d>=b and L=d-a
                raise AssertionError("output dependence outside causal window")
        return eval_at(vals)

    def trans_fn(state, inp):
        if L == 0:
            return ()
        return tuple(state[1:]) + (inp,)

    part = _mealy_min_classes(states, out_fn, trans_fn)
    return {
        "q": len(part),
        "L": L,
        "a": a,
        "b": b,
        "constant": False,
        "classes": [sorted(g) for g in part],
    }


def q_min_delay_table(rule, extra_delays: int = 3):
    """Exact q(d) table from the minimal causal delay d0 to d0+extra_delays."""
    info = local_stride(rule)
    if info is None:
        return {"a": 0, "b": 0, "d0": 0, "W": 0,
                "q": [1] * (extra_delays + 1)}
    a, b, d0, W = info
    qs = []
    for j in range(extra_delays + 1):
        qs.append(mealy_classes_at_delay(rule, d0 + j)["q"])
    return {"d0": d0, "a": a, "b": b, "W": W, "q": qs}


def rule_compose(f, g):
    """Local composition f o g: output at 0 is f evaluated on g's outputs.

    Offsets of the resulting rule span the sum of the reduced dependency sets.
    """
    fr = rule_reduce_dependencies(f)
    gr = rule_reduce_dependencies(g)
    fo, ft = fr
    go, gt = gr
    if not fo:
        # f is a constant local rule; f o g is the same constant
        return ((), dict(ft))
    if not go:
        # g constant: f applied to a constant field; well-defined constant output
        val = rule_eval(fr, {off: rule_eval(gr, {}) for off in fo})
        return ((), {(): val})
    out_offsets = tuple(sorted({a + b for a in fo for b in go}))
    table = {}
    # evaluate on the full interval [out_offsets[0], out_offsets[-1]]
    lo, hi = out_offsets[0], out_offsets[-1]
    full = list(range(lo, hi + 1))
    for bits in product((0, 1), repeat=len(full)):
        x = dict(zip(full, bits))

        def g_at(pos):
            return rule_eval(gr, {off: x[pos + off] for off in go})

        def f_val_at(pos):
            return rule_eval(fr, {off: g_at(pos + off) for off in fo})

        table[tuple(x[o] for o in out_offsets)] = f_val_at(0)
    return rule_reduce_dependencies((out_offsets, table))


def iterated_eca_local(r: int, k: int):
    """Local rule for the k-fold composition of ECA rule r on the infinite line."""
    if k < 1:
        raise ValueError("k must be >= 1")
    base = eca_rule(r)
    res = base
    for _ in range(k - 1):
        res = rule_compose(base, res)
    return rule_reduce_dependencies(res)


# ---------------------------------------------------------------------------
# Ring maps, exact integer Gram spectra and canonical cuts
# ---------------------------------------------------------------------------


def ring_map_from_rule(rule, n: int):
    """Lift a local rule with integer offsets to a periodic ring map Z_n."""
    offsets, table = rule
    size = 1 << n
    vals = [0] * size
    for x in range(size):
        out = 0
        for i in range(n):
            key = tuple((x >> ((i + off) % n)) & 1 for off in offsets)
            out |= table[key] << i
        vals[x] = out
    return lambda x: vals[x]


def ring_map_from_eca_power(r: int, k: int, n: int):
    """Ring map of the k-fold iterate of ECA rule r on Z_n."""
    return ring_map_from_rule(iterated_eca_local(r, k), n)


def canonical_cuts(n: int):
    """One mask from each nonempty proper complement pair (2^(2n-1)-1 cuts)."""
    full = (1 << (2 * n)) - 1
    cuts = []
    for mask in range(1, full):
        comp = full ^ mask
        if mask < comp:
            cuts.append(mask)
    return cuts


def cut_indices(n: int):
    """Leg index labels for a mask: 0..n-1 are x_i, n..2n-1 are y_i."""
    return list(range(2 * n))


def flatten_gram_integer(mapf, n: int, mask: int, all_x):
    """Exact integer Gram matrix of the flattening on the smaller cut side.

    For a graph tensor T = sum_x |x>|f(x)> the flattening matrix M_A has 0/1
    entries; the nonzero spectrum of rho_A is determined by M_A M_A^T (or
    M_A^T M_A, same nonzero characteristic polynomial).
    """
    tot = 2 * n
    A = [i for i in range(tot) if (mask >> i) & 1]
    Ac = [i for i in range(tot) if not ((mask >> i) & 1)]
    if len(A) <= len(Ac):
        side, other = A, Ac
    else:
        side, other = Ac, A
    size = 1 << len(side)
    G = [[0] * size for _ in range(size)]
    groups = {}
    for x in all_x:
        y = mapf(x)
        st = x | (y << n)
        r = 0
        for j, leg in enumerate(side):
            r |= ((st >> leg) & 1) << j
        o = 0
        for j, leg in enumerate(other):
            o |= ((st >> leg) & 1) << j
        groups.setdefault(o, []).append(r)
    for rs in groups.values():
        for r1 in rs:
            row1 = G[r1]
            for r2 in rs:
                row1[r2] += 1
    return G


def charpoly_integer(G):
    """Exact characteristic polynomial via Faddeev-LeVerrier over Z.

    Returns coeffs [1, c1, ..., cm] for det(xI - G) = x^m + c1 x^(m-1) + ... .
    """
    m = len(G)
    if m == 0:
        return (1,)
    B = [[1 if i == j else 0 for j in range(m)] for i in range(m)]
    coeffs = [1]
    for k in range(1, m + 1):
        GB = [[sum(G[i][t] * B[t][j] for t in range(m)) for j in range(m)]
              for i in range(m)]
        tr = sum(GB[i][i] for i in range(m))
        if tr % k != 0:
            raise AssertionError("Faddeev-LeVerrier divisibility failed")
        ck = -tr // k
        coeffs.append(ck)
        if k < m:
            B = [[GB[i][j] + (ck if i == j else 0) for j in range(m)]
                 for i in range(m)]
    return tuple(coeffs)


def spectrum_signature(mapf, n: int, cuts, all_x):
    """Exact canonical-cut characteristic-polynomial signature of a graph map."""
    return tuple(charpoly_integer(flatten_gram_integer(mapf, n, mask, all_x))
                 for mask in cuts)


def sample_small_side_cuts(n: int, max_side: int = 2):
    """All nonempty masks with side size <= max_side (labels on 2n legs)."""
    legs = list(range(2 * n))
    masks = []
    for i in legs:
        masks.append(1 << i)
    if max_side >= 2:
        for i in range(len(legs)):
            for j in range(i + 1, len(legs)):
                masks.append((1 << legs[i]) | (1 << legs[j]))
    return masks


# ---------------------------------------------------------------------------
# Periodic (partitioned) local layers and periodic streaming transducers
# ---------------------------------------------------------------------------


def perm_to_block_map(perm, b: int):
    """Map a permutation of range(2^b) to a bijection on b-bit tuples."""
    pi = {}
    for block in product((0, 1), repeat=b):
        idx = 0
        for bit in block:
            idx = (idx << 1) | bit
        v = perm[idx]
        out = []
        for j in range(b):
            out.append((v >> (b - 1 - j)) & 1)
        pi[block] = tuple(out)
    return pi


def block_map_compose(a, b):
    """Composition a o b of block maps (apply b then a)."""
    return {block: a[b[block]] for block in a}


def block_map_power(pi, t: int):
    res = {block: block for block in pi}
    for _ in range(t):
        res = block_map_compose(pi, res)
    return res


def periodic_mealy_min(pi, b: int, s: int, d: int):
    """Exact minimal states of a time-homogeneous stream transducer for a
    b-periodic b-block layer pi at offset s and declared delay d (d >= b-1).

    States are (phase p = t mod b, window w of the last L=d+b-1 bits).
    """
    if d < b - 1:
        raise ValueError("declared delay below canonical block delay b-1")
    L = d + b - 1
    states = [(p, w) for p in range(b)
              for w in product((0, 1), repeat=L)]

    def out_fn(state, inp):
        p, w = state
        bits = list(w) + [inp]  # positions -L .. 0
        j = -d
        start_rel = -d - ((p - d - s) % b)
        block = []
        for t in range(b):
            pos = start_rel + t
            if not (-L <= pos <= 0):
                raise AssertionError("block cell outside causal window")
            block.append(bits[pos + L])
        ob = pi[tuple(block)]
        idx = -d - start_rel
        return ob[idx]

    def trans_fn(state, inp):
        p, w = state
        if L == 0:
            return ((p + 1) % b, ())
        return ((p + 1) % b, tuple(w[1:]) + (inp,))

    part = _mealy_min_classes(states, out_fn, trans_fn)
    return len(part)


def periodic_delay_table(pi, b: int, s: int, d0: int, extra: int = 1):
    return [periodic_mealy_min(pi, b, s, d0 + j) for j in range(extra + 1)]


# ---------------------------------------------------------------------------
# Small finite affine check for 2-bit permutations
# ---------------------------------------------------------------------------


def affine_2bit_representation(perm):
    """Find (A, v) over GF(2) so that perm(x) = A x + v, or return None."""
    def val(x):
        return perm[x]

    v = val(0)
    # columns of A are perm(e1) + v for e1=2 (bit1) and e2=1 (bit0)
    c0 = val(1) ^ v
    c1 = val(2) ^ v
    for x in range(4):
        b0 = x & 1
        b1 = (x >> 1) & 1
        y = v ^ (c0 if b0 else 0) ^ (c1 if b1 else 0)
        if y != val(x):
            return None
    return (c0, c1, v)
