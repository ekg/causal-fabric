"""Exact-arithmetic core for the Round-20 lane ``round20_ca_nonlinear``.

Owned paths: ``experiments/round20_ca_nonlinear/**`` and
``tests/test_round20_ca_nonlinear.py``.  Only Python integers, GF(2)
bit masks, exact integer matrices, finite maps, ``fractions.Fraction`` and
standard-library helpers are used.  There is no floating point, randomness,
wall clock, third-party package or sibling-lane import.

Declared conventions
--------------------
* Ring ``R_n = GF(2)[S]/(S^n + 1)``; bit ``e`` is the coefficient of
  ``S^e``.  The Rule-150 transfer polynomial is ``P_n = 1 + S + S^{-1}``.
  For ``3 not dividing n`` its inverse closed form is
  ``Q_n = D_k(S^3) = sum_{i=-k}^{k} S^{3i}`` with ``n = 3k + r``,
  ``r in {1, 2}``.
* A linear rule with mask ``p`` acts by ``y_i = XOR_{e in supp(p)} x_{i+e}``.
  In particular ``P_n`` is ECA rule 150, ``S`` (``y_i = x_{i+1}``) is rule
  170 and ``S^{-1}`` (``y_i = x_{i-1}``) is rule 240.
* ECA local rule ``r`` has output bit at index ``4*l + 2*c + h`` for left,
  centre and right input bits ``(l, c, h)``; local ANF variable bits are
  ``1 = h``, ``2 = c``, ``4 = l``.
* A word in the **two-sided** radius-one linear word metric uses generators
  ``{S, S^{-1}, P_n}``; the canonical form of ``G_n = <S, P_n>`` is
  ``S^s P_n^j`` with ``0 <= s < n``, ``0 <= j < d_n = ord(P_n)`` and
  ``D_1(S^s P_n^j) = j + min(s, n - s)``.  The **one-sided** forward metric
  uses generator set ``{S, P_n}`` only and has depth ``s + j`` in canonical
  form (declared separately).
* A layout is a decimation ``m in Z_n^*`` of the cell indices.  A layer using
  ``S``, ``S^{-1}`` or ``P_n`` in layout ``m`` acts in the laboratory frame
  as ``phi_{m^{-1}}(S)``, ``phi_{m^{-1}}(S^{-1})`` or ``phi_{m^{-1}}(P_n)``.
  Translations of ``Z_n`` commute with every translation-invariant rule, so
  they are omitted from the layout label.  Layout-annotated presentations are
  charged a declared price per change of layout between consecutive layers;
  the initial layout choice is free and no final layout return is required.
"""

from __future__ import annotations

from collections import deque
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import gcd


# ---------------------------------------------------------------------------
# GF(2) cyclic polynomial arithmetic in R_n = GF(2)[S]/(S^n + 1)
# ---------------------------------------------------------------------------


def mask(offsets, n):
    """Bit mask of offsets reduced modulo n."""
    out = 0
    for e in offsets:
        out ^= 1 << (e % n)
    return out


def support_list(p, n):
    return [e for e in range(n) if (p >> e) & 1]


def weight(p):
    return p.bit_count()


def signed_offsets(p, n):
    """Sorted signed representatives in [-floor(n/2), floor(n/2)]."""
    offs = []
    for e in support_list(p, n):
        r = e if e <= n // 2 else e - n
        offs.append(r)
    return sorted(set(offs))


def signed_radius(p, n):
    """Circular support radius max_{e in supp} min(e, n-e); 0 if empty."""
    offs = signed_offsets(p, n)
    return max(abs(o) for o in offs) if offs else 0


def cyclic_span(p, n):
    """Number of sites in the shortest cyclic arc containing supp(p)."""
    supp = support_list(p, n)
    k = len(supp)
    if k == 0:
        return 0
    if k == 1:
        return 1
    gaps = [supp[i + 1] - supp[i] for i in range(k - 1)]
    gaps.append(supp[0] + n - supp[-1])
    return n - max(gaps) + 1


def decimation(p, m, n):
    """phi_m: S^e |-> S^{m e mod n}."""
    out = 0
    for e in support_list(p, n):
        out ^= 1 << ((m * e) % n)
    return out


def units_mod(n):
    return [u for u in range(1, n) if gcd(u, n) == 1]


def poly_mul(a, b, n):
    """Cyclic convolution in GF(2)[S]/(S^n + 1)."""
    if n <= 0:
        raise ValueError("n must be positive")
    full = (1 << n) - 1
    a &= full
    b &= full
    res = 0
    aa = a
    while aa:
        lsb = aa & -aa
        shift = lsb.bit_length() - 1
        if shift == 0:
            rot = b
        else:
            rot = ((b << shift) | (b >> (n - shift))) & full
        res ^= rot
        aa ^= lsb
    return res


def poly_pow(a, k, n):
    r = 1
    while k:
        if k & 1:
            r = poly_mul(r, a, n)
        k >>= 1
        if k:
            a = poly_mul(a, a, n)
    return r


def _poly_mul_plain_gf2(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
    return r


def _poly_divmod_gf2(a, b):
    if b == 0:
        raise ZeroDivisionError("polynomial division by zero")
    q = 0
    db = b.bit_length() - 1
    while a and (a.bit_length() - 1) >= db:
        sh = (a.bit_length() - 1) - db
        q ^= 1 << sh
        a ^= b << sh
    return q, a


def poly_gcd_gf2(a, b):
    while b:
        a, b = b, _poly_divmod_gf2(a, b)[1]
    return a


def poly_inv(p, n):
    """Multiplicative inverse of p modulo S^n + 1 over GF(2)."""
    mod = (1 << n) | 1
    r0, r1 = mod, p
    t0, t1 = 0, 1
    while r1:
        q, r = _poly_divmod_gf2(r0, r1)
        r0, r1 = r1, r
        t0, t1 = t1, t0 ^ _poly_mul_plain_gf2(q, t1)
    if r0 != 1:
        raise ValueError("non-unit polynomial")
    return _poly_divmod_gf2(t0, mod)[1]


def is_unit(p, n):
    return poly_gcd_gf2(p, (1 << n) | 1) == 1


def unit_masks(n):
    return [p for p in range(1, 1 << n) if is_unit(p, n)]


def rule150_p(n):
    return mask((-1, 0, 1), n)


def rule150_q_closed(n):
    """Closed inverse Q_n = D_k(S^3) for n = 3k + r, r in {1,2}."""
    if n < 3 or n % 3 == 0:
        raise ValueError("closed inverse requires 3 not dividing n")
    k = n // 3
    return mask([3 * i for i in range(-k, k + 1)], n)


def order_poly(p, n, cap):
    """Exact multiplicative order of p in R_n^* if <= cap, else None."""
    if p == 1:
        return 1
    cur = 1
    for j in range(1, cap + 1):
        cur = poly_mul(cur, p, n)
        if cur == 1:
            return j
    return None


def reverse_poly(p, n):
    """Reversal x -> x^{-1} on ring elements: S^e |-> S^{-e}."""
    return decimation(p, n - 1, n)


def tau_poly(p, n):
    """Duality involution tau(p) = rev(p)^{-1} for a unit p."""
    return poly_inv(reverse_poly(p, n), n)


def linear_map_from_mask(p, n):
    """Global truth table of linear rule y_i = XOR_{e in supp} x_{i+e}."""
    N = 1 << n
    supp = support_list(p, n)
    out = [0] * N
    for x in range(N):
        y = 0
        for i in range(n):
            bit = 0
            for e in supp:
                bit ^= (x >> ((i + e) % n)) & 1
            y |= bit << i
        out[x] = y
    return tuple(out)


def canonical_d1(n, s, j):
    """Declared two-sided radius-one word metric D_1(S^s P^j)."""
    return j + min(s, n - s)


def canonical_plus_d1(n, s, j):
    """Declared one-sided forward-shift word metric over {S, P_n}."""
    return s + j


# ---------------------------------------------------------------------------
# Elementary radius-one rules and finite maps
# ---------------------------------------------------------------------------

AFFINE_ECA_RULES = (15, 51, 85, 105, 150, 170, 204, 240)
NONLINEAR_PERMUTIVE_ECA_RULES = (45, 75, 89, 101, 154, 166, 180, 210)


def eca_local_table(r):
    """Tuple of 8 outputs indexed by 4*l + 2*c + h."""
    return tuple((r >> idx) & 1 for idx in range(8))


def eca_rule_map(r, n):
    """Global map of ECA rule r on the n-ring as a tuple over {0,1}^n."""
    N = 1 << n
    full = N - 1
    tab = eca_local_table(r)
    out = [0] * N
    for x in range(N):
        l = ((x << 1) | (x >> (n - 1))) & full
        h = ((x >> 1) | (x << (n - 1))) & full
        y = 0
        for i in range(n):
            idx = (((l >> i) & 1) << 2) | (((x >> i) & 1) << 1) | ((h >> i) & 1)
            y |= tab[idx] << i
        out[x] = y
    return tuple(out)


def identity_map(n):
    return tuple(range(1 << n))


def compose_maps(f, g):
    """Return f o g (apply g first, then f)."""
    return tuple(f[v] for v in g)


def invert_map(m):
    N = len(m)
    inv = [0] * N
    seen = bytearray(N)
    for x, y in enumerate(m):
        if y < 0 or y >= N or seen[y]:
            return None
        seen[y] = 1
        inv[y] = x
    return tuple(inv)


def is_bijection(m):
    return len(set(m)) == len(m)


def compose_sequence(rule_list, rule_map_dict):
    """Chronological composition: first rule_list[0], then the rest."""
    cur = identity_map(rule_list_n(rule_map_dict))
    for r in rule_list:
        cur = compose_maps(rule_map_dict[r], cur)
    return cur


def rule_list_n(rule_map_dict):
    the_map = next(iter(rule_map_dict.values()))
    N = len(the_map)
    return N.bit_length() - 1


@lru_cache(maxsize=None)
def bijective_eca_rules(n):
    """Tuple of (rule, global_map) for all bijective ECA radius-one rules."""
    rows = []
    for r in range(256):
        m = eca_rule_map(r, n)
        if is_bijection(m):
            rows.append((r, m))
    return tuple(rows)


def is_affine_map(m, n):
    """Exact affine test over GF(2); returns (ok, info)."""
    N = 1 << n
    c = m[0]
    basis = [m[1 << i] ^ c for i in range(n)]
    for x in range(N):
        v = c
        xx = x
        i = 0
        while xx:
            if xx & 1:
                v ^= basis[i]
            xx >>= 1
            i += 1
        if m[x] != v:
            return False, None
    return True, {"c": c, "basis": tuple(basis)}


def local_anf(r):
    """ANF coefficients of the local rule as a length-8 list."""
    a = [(r >> idx) & 1 for idx in range(8)]
    for i in range(3):
        for m in range(8):
            if m & (1 << i):
                a[m] ^= a[m ^ (1 << i)]
    return a


def local_degree(r):
    a = local_anf(r)
    return max((bin(i).count("1") for i, c in enumerate(a) if c), default=0)


def local_anf_monomials(r):
    a = local_anf(r)
    return [i for i, c in enumerate(a) if c]


def dependency_offsets_local(r):
    """Genuine dependency offsets in {-1, 0, 1} from the 8-row table."""
    tab = eca_local_table(r)
    out = []
    for j, off in enumerate((-1, 0, 1)):
        dep = False
        for idx in range(8):
            l, c, h = (idx >> 2) & 1, (idx >> 1) & 1, idx & 1
            bits = [l, c, h]
            bits[j] ^= 1
            idx2 = (bits[0] << 2) | (bits[1] << 1) | bits[2]
            if tab[idx] != tab[idx2]:
                dep = True
                break
        if dep:
            out.append(off)
    return tuple(out)


def dependency_offsets_global(r, n):
    """Exact global dependency offsets for output cell 0 on the n-ring."""
    N = 1 << n
    m = eca_rule_map(r, n)
    out = []
    for j in (-1, 0, 1):
        pos = j % n
        dep = False
        for x in range(N):
            y0 = m[x] & 1
            y1 = m[x ^ (1 << pos)] & 1
            if y0 != y1:
                dep = True
                break
        if dep:
            out.append(j)
    return tuple(out)


def mealy_q_min(offsets, table, delay):
    """Exact Myhill-Nerode class count at causal delay ``delay``.

    ``offsets`` is a sorted tuple of true dependency offsets and ``table`` maps
    tuples aligned with offsets to output bits.  Requires
    ``delay >= max(0, max(offsets))``.
    """
    offs = tuple(offsets)
    if not offs:
        return 1
    a, b = offs[0], offs[-1]
    if delay < max(0, b):
        raise ValueError("delay below causality threshold")
    L = delay - a
    states = list(product((0, 1), repeat=L)) if L > 0 else [()]

    def out_fn(state, inp):
        bits = list(state) + [inp]  # positions -L .. 0
        vals = {}
        for off in offs:
            pos = -delay + off
            if pos < -L or pos > 0:
                raise AssertionError("output outside causal window")
            vals[off] = bits[pos + L]
        return table[tuple(vals[o] for o in offs)]

    def trans_fn(state, inp):
        if L == 0:
            return ()
        return tuple(state[1:]) + (inp,)

    groups = {}
    for st in states:
        groups.setdefault((out_fn(st, 0), out_fn(st, 1)), []).append(st)
    part = list(groups.values())
    while True:
        sig = {st: gi for gi, g in enumerate(part) for st in g}
        ng = {}
        for gi, g in enumerate(part):
            for st in g:
                key = (out_fn(st, 0), out_fn(st, 1),
                       sig[trans_fn(st, 0)], sig[trans_fn(st, 1)])
                ng.setdefault(key, []).append(st)
        new_part = list(ng.values())
        if len(new_part) == len(part):
            return len(part)
        part = new_part


def reduced_eca_rule(r):
    """Reduce the ECA local rule to its genuine dependency offsets."""
    offs = (-1, 0, 1)
    tab = eca_local_table(r)
    D = dependency_offsets_local(r)
    if not D:
        return (), {(): tab[0]}
    idx = [offs.index(o) for o in D]
    newtab = {}
    for i in range(8):
        bits = ((i >> 2) & 1, (i >> 1) & 1, i & 1)
        key = tuple(bits[j] for j in idx)
        newtab[key] = tab[i]
    return D, newtab


def mealy_q_min_eca(r):
    """Exact minimal causal-delay streaming state count of ECA rule r."""
    D, tab = reduced_eca_rule(r)
    if not D:
        return 1
    d0 = max(0, D[-1])
    return mealy_q_min(D, tab, d0)


@lru_cache(maxsize=None)
def eca_q_min_distribution():
    dist = {}
    for r in range(256):
        q = mealy_q_min_eca(r)
        dist[q] = dist.get(q, 0) + 1
    return tuple(sorted(dist.items()))


def q_min_exponent_mask(p, n):
    """Exponent L = max(0,b) - a for a linear rule's signed support span."""
    offs = signed_offsets(p, n)
    if not offs:
        return 0
    a, b = offs[0], offs[-1]
    return max(0, b) - a


def mealy_q_min_linear(p, n, delay=None):
    """Exact Myhill-Nerode state count of a linear local rule at minimal delay."""
    offs = tuple(signed_offsets(p, n))
    if not offs:
        return 1
    a, b = offs[0], offs[-1]
    if delay is None:
        delay = max(0, b)
    # build reduced local table on signed offsets for the linear rule
    table = {}
    for bits in product((0, 1), repeat=len(offs)):
        table[bits] = sum(bits) & 1
    return mealy_q_min(offs, table, delay)


def layout_min_q_exponent(p, n):
    """Minimum exponent over decimations of the signed support interval."""
    return min(q_min_exponent_mask(decimation(p, m, n), n) for m in units_mod(n))


def layout_min_q_exponents_with_layouts(p, n):
    vals = []
    for m in units_mod(n):
        vals.append((m, q_min_exponent_mask(decimation(p, m, n), n)))
    best = min(v for _, v in vals)
    return best, sorted(m for m, v in vals if v == best), vals


# ---------------------------------------------------------------------------
# Affine / nonlinear radius-one depth searches
# ---------------------------------------------------------------------------


def affine_group_bfs(n, target_map=None):
    """Exact BFS in the group generated by bijective affine radius-one maps.

    Returns distances for the identity-reachable affine group and, when a
    target map is supplied, a chronological shortest rule witness.
    """
    bij = bijective_eca_rules(n)
    affine = []
    for r, m in bij:
        ok, _info = is_affine_map(m, n)
        if ok:
            affine.append((r, m))
    gens = []
    gen_rule = {}
    for r, m in affine:
        if m not in gen_rule:
            gen_rule[m] = r
            gens.append(m)
    ident = identity_map(n)
    dist = {ident: 0}
    parent = {}
    dq = deque([ident])
    while dq:
        cur = dq.popleft()
        for g in gens:
            nxt = compose_maps(g, cur)
            if nxt not in dist:
                dist[nxt] = dist[cur] + 1
                parent[nxt] = (cur, gen_rule[g])
                dq.append(nxt)
    result = {
        "num_bijective_rules": len(bij),
        "num_affine_rules": len(affine),
        "affine_rules": sorted(r for r, _ in affine),
        "linear_parts": sorted({m for _, m in affine}),
        "group_size": len(dist),
        "distances": dist,
        "parent": parent,
    }
    if target_map is not None:
        if target_map in dist:
            rules = []
            cur = target_map
            while cur in parent:
                prev, r = parent[cur]
                rules.append(r)
                cur = prev
            rules.reverse()
            result["target_depth"] = dist[target_map]
            result["target_witness"] = rules
        else:
            result["target_depth"] = None
            result["target_witness"] = None
    return result


def mitm_nonlinear_radius1_depth(n, cap, target_map):
    """Exact meet-in-the-middle depth of a bijective target over all 256 ECA
    radius-one layers, certified up to ``cap``; witness lists are chronological
    layer rules and are verified by the caller."""
    rules_maps = dict(bijective_eca_rules(n))
    B = {}
    for r in sorted(rules_maps):
        B.setdefault(rules_maps[r], []).append(r)
    B_inv = {m: invert_map(m) for m in B}
    B_items = list(B.items())
    result = {
        "n": n,
        "cap": cap,
        "num_bijective_rules": len(rules_maps),
        "num_distinct_B": len(B),
        "found_depth": None,
        "witness_rules_chronological": None,
        "lower_bound": None,
    }
    if target_map in B:
        result["found_depth"] = 1
        result["witness_rules_chronological"] = [B[target_map][0]]
        result["lower_bound"] = 1
        return result
    C = {}
    for ma, ra in B_items:
        for mb, rb in B_items:
            mc = compose_maps(ma, mb)
            if mc not in C:
                C[mc] = [rb[0], ra[0]]
    result["num_C"] = len(C)
    if target_map in C:
        result["found_depth"] = 2
        result["witness_rules_chronological"] = list(C[target_map])
        result["lower_bound"] = 2
        return result
    C_items = list(C.items())
    C_inv = {m: invert_map(m) for m in C}
    if cap >= 3:
        for mb, rb in B_items:
            need = compose_maps(target_map, B_inv[mb])
            if need in C:
                result["found_depth"] = 3
                result["witness_rules_chronological"] = [rb[0]] + list(C[need])
                result["lower_bound"] = 3
                return result
    if cap >= 4:
        for mb, cb in C_items:
            need = compose_maps(target_map, C_inv[mb])
            if need in C:
                result["found_depth"] = 4
                result["witness_rules_chronological"] = list(cb) + list(C[need])
                result["lower_bound"] = 4
                return result
    if cap >= 5:
        for mb, cb in C_items:
            Tb = compose_maps(target_map, C_inv[mb])
            for mc, rc in B_items:
                need = compose_maps(Tb, B_inv[mc])
                if need in C:
                    result["found_depth"] = 5
                    result["witness_rules_chronological"] = (
                        list(cb) + [rc[0]] + list(C[need])
                    )
                    result["lower_bound"] = 5
                    return result
    if cap >= 6:
        D2 = {}
        for ma, ca in C_items:
            for mb, cb in C_items:
                md = compose_maps(ma, mb)
                if md not in D2:
                    D2[md] = list(cb) + list(ca)
        result["num_D2"] = len(D2)
        D2_items = list(D2.items())
        if target_map in D2:
            result["found_depth"] = 4
            result["witness_rules_chronological"] = list(D2[target_map])
            result["lower_bound"] = 4
            return result
        for mc, cc in C_items:
            need = compose_maps(target_map, C_inv[mc])
            if need in D2:
                result["found_depth"] = 6
                result["witness_rules_chronological"] = list(cc) + list(D2[need])
                result["lower_bound"] = 6
                return result
        for mb, rb in B_items:
            Tb = compose_maps(target_map, B_inv[mb])
            for mc, cc in C_items:
                need = compose_maps(Tb, C_inv[mc])
                if need in D2:
                    result["found_depth"] = 7
                    result["witness_rules_chronological"] = (
                        [rb[0]] + list(cc) + list(D2[need])
                    )
                    result["lower_bound"] = 7
                    return result
        D2_inv = {m: invert_map(m) for m in D2}
        if cap >= 8:
            for md, db in D2_items:
                need = compose_maps(target_map, D2_inv[md])
                if need in D2:
                    result["found_depth"] = 8
                    result["witness_rules_chronological"] = (
                        list(db) + list(D2[need])
                    )
                    result["lower_bound"] = 8
                    return result
        if cap >= 9:
            for mb, rb in B_items:
                X = compose_maps(target_map, B_inv[mb])
                for md, db in D2_items:
                    need = compose_maps(X, D2_inv[md])
                    if need in D2:
                        result["found_depth"] = 9
                        result["witness_rules_chronological"] = (
                            [rb[0]] + list(db) + list(D2[need])
                        )
                        result["lower_bound"] = 9
                        return result
    result["lower_bound"] = cap + 1
    return result


# ---------------------------------------------------------------------------
# Charged-layout models L1 (radius-one layers) and L2 (arbitrary-radius layers)
# ---------------------------------------------------------------------------


def layout_generators(n, m):
    """Laboratory-frame radius-one generators available in layout m."""
    u = pow(m, -1, n)
    S = mask((1,), n)
    Sinv = mask((-1,), n)
    Pn = rule150_p(n)
    return tuple(sorted({decimation(S, u, n),
                         decimation(Sinv, u, n),
                         decimation(Pn, u, n)}))


def word_depths(n, generators, cap=200000):
    seen = {1: 0}
    dq = deque([1])
    while dq:
        cur = dq.popleft()
        for g in generators:
            nxt = poly_mul(cur, g, n)
            if nxt not in seen:
                seen[nxt] = seen[cur] + 1
                dq.append(nxt)
                if len(seen) > cap:
                    return seen, True
    return seen, False


def per_layout_word_depths(n, targets):
    """Word depths of each target under each single-layout generator set."""
    us = units_mod(n)
    rows = {}
    for m in us:
        gens = layout_generators(n, m)
        dist, truncated = word_depths(n, gens)
        rows[m] = {
            "generators": list(gens),
            "group_size": len(dist),
            "truncated": truncated,
            "depths": {str(t): dist.get(t) for t in targets},
        }
    return rows


def charged_layout_pareto(n, target, max_layer):
    """Exact (tau, kappa) frontier for target in the charged-layout L1 model.

    Each layer costs one unit; every change of layout between consecutive
    layers costs one unit of kappa.  The first layer's layout choice is free.
    Returns one row per layer count with the minimal kappa and a verified
    chronological witness list [(layout, lab_frame_generator), ...].
    """
    us = units_mod(n)
    gens = {m: layout_generators(n, m) for m in us}
    first = {}
    for m in us:
        for g in gens[m]:
            key = (poly_mul(1, g, n), m)
            if key not in first or first[key][0] > 0:
                first[key] = (0, None, m, g)
    layers = [first]
    rows = []
    for tau in range(1, max_layer + 1):
        dp = layers[-1]
        hits = [(k[1], v[0], k) for k, v in dp.items() if k[0] == target]
        if hits:
            min_kappa = min(h[1] for h in hits)
            layouts = sorted({h[0] for h in hits if h[1] == min_kappa})
            witness_key = next(
                h[2] for h in hits if h[1] == min_kappa and h[0] == layouts[0]
            )
            path = []
            key = witness_key
            L = tau
            while L >= 1:
                kappa, prev, mused, gused = layers[L - 1][key]
                path.append((mused, gused))
                key = prev
                L -= 1
            path.reverse()
            verified = False
            cur = 1
            changes = 0
            prev_m = None
            for mused, gused in path:
                cur = poly_mul(cur, gused, n)
                if prev_m is not None and mused != prev_m:
                    changes += 1
                prev_m = mused
            verified = (cur == target and changes == min_kappa)
            rows.append({
                "tau": tau,
                "kappa": min_kappa,
                "layouts": layouts,
                "witness": [[mused, gused] for mused, gused in path],
                "witness_verified": verified,
            })
        if tau == max_layer:
            break
        nd = {}
        for (el, m), v in dp.items():
            kappa = v[0]
            for m2 in us:
                extra = 0 if m2 == m else 1
                for g in gens[m2]:
                    nel = poly_mul(el, g, n)
                    key = (nel, m2)
                    val = kappa + extra
                    if key not in nd or val < nd[key][0]:
                        nd[key] = (val, (el, m), m2, g)
        layers.append(nd)
    return rows


def layout_pair_word_costs(n, p, q):
    """Fixed-layout versus layout-changing L1 word costs for a pair (p, q)."""
    per = per_layout_word_depths(n, [p, q])
    shared = None
    for m, row in per.items():
        dp = row["depths"][str(p)]
        dq = row["depths"][str(q)]
        if dp is not None and dq is not None:
            val = dp + dq
            if shared is None or val < shared:
                shared = val
    split = None
    split_detail = None
    for m1, r1 in per.items():
        dp = r1["depths"][str(p)]
        if dp is None:
            continue
        for m2, r2 in per.items():
            dq = r2["depths"][str(q)]
            if dq is None:
                continue
            val = dp + dq + (0 if m1 == m2 else 1)
            if split is None or val < split:
                split = val
                split_detail = [m1, dp, m2, dq]
    return {
        "shared_min": shared,
        "changing_min_with_unit_change_price": split,
        "split_detail": split_detail,
        "per_layout": per,
    }


def radius_in_layout(p, n, m):
    return signed_radius(decimation(p, m, n), n)


def R_circ_with_layouts(p, n):
    vals = [(m, radius_in_layout(p, n, m)) for m in units_mod(n)]
    best = min(v for _, v in vals)
    return best, sorted(m for m, v in vals if v == best), vals


def layout_conflict_L2_search(n):
    """Exhaustive search over unit pairs for L2 layout conflicts at ring n.

    For pair (p, q) the shared fixed-layout radius sum is
    ``min_m (rho_m(p) + rho_m(q))``; the split sum uses one layout per factor
    and a declared unit layout-change price.
    """
    us = units_mod(n)
    ups = unit_masks(n)
    rho = {}
    rc = {}
    layouts = {}
    for p in ups:
        vals = [radius_in_layout(p, n, m) for m in us]
        rho[p] = vals
        best = min(vals)
        rc[p] = best
        layouts[p] = sorted(us[i] for i, v in enumerate(vals) if v == best)
    best_gain = None
    best_sub = None
    for p in ups:
        ip = rho[p]
        for q in ups:
            iq = rho[q]
            shared = min(ip[j] + iq[j] for j in range(len(us)))
            split = rc[p] + rc[q]
            pq = poly_mul(p, q, n)
            gain = shared - (split + 1)
            sub = rc[pq] - (split + 1)
            cand = {
                "n": n,
                "p": p,
                "q": q,
                "pq": pq,
                "R_circ_p": rc[p],
                "R_circ_q": rc[q],
                "R_circ_pq": rc[pq],
                "layouts_p": layouts[p],
                "layouts_q": layouts[q],
                "layouts_pq": layouts[pq],
                "shared_min": shared,
                "split_sum": split,
                "gain_over_shared": gain,
                "subadditivity_defect_over_split_plus_one": sub,
            }
            if best_gain is None or (cand["gain_over_shared"],
                                     cand["shared_min"], cand["pq"]) > (
                    best_gain["gain_over_shared"], best_gain["shared_min"],
                    best_gain["pq"]):
                best_gain = cand
            if best_sub is None or (cand["subadditivity_defect_over_split_plus_one"],
                                    cand["R_circ_pq"], cand["pq"]) > (
                    best_sub["subadditivity_defect_over_split_plus_one"],
                    best_sub["R_circ_pq"], best_sub["pq"]):
                best_sub = cand
    return {"best_gain": best_gain, "best_subadditivity": best_sub,
            "unit_count": len(ups)}


# ---------------------------------------------------------------------------
# Exact integer / rational linear algebra for graph-code duality and Gram spots
# ---------------------------------------------------------------------------


def rank_gf2(rows):
    rows = [r for r in rows if r is not None]
    if not rows:
        return 0
    rows = list(rows)
    max_bits = max(r.bit_length() for r in rows)
    rank = 0
    for col in range(max_bits - 1, -1, -1):
        piv = None
        for idx in range(rank, len(rows)):
            if (rows[idx] >> col) & 1:
                piv = idx
                break
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        for idx in range(len(rows)):
            if idx != rank and ((rows[idx] >> col) & 1):
                rows[idx] ^= rows[rank]
        rank += 1
        if rank == len(rows):
            break
    return rank


def graph_generator_rows(p, n):
    """Generator rows of C_p = {(x, p*x)} inside GF(2)^{2n}."""
    supp = support_list(p, n)
    rows = []
    for j in range(n):
        y = 0
        for e in supp:
            y ^= 1 << ((j - e) % n)
        rows.append((1 << j) | (y << n))
    return rows


def graph_code_lambda(p, n, cut_mask, rows=None):
    full = (1 << (2 * n)) - 1
    comp = full ^ cut_mask
    if rows is None:
        rows = graph_generator_rows(p, n)
    rA = rank_gf2([r & cut_mask for r in rows])
    rAc = rank_gf2([r & comp for r in rows])
    return rA + rAc - n


def lambda_cuts_compare(p, q, n, cuts):
    rows_p = graph_generator_rows(p, n)
    rows_q = graph_generator_rows(q, n)
    mismatches = 0
    for A in cuts:
        if graph_code_lambda(p, n, A, rows_p) != graph_code_lambda(q, n, A, rows_q):
            mismatches += 1
    return len(cuts), mismatches


def rank_fraction(mat):
    if not mat:
        return 0
    rows = [[Fraction(x) for x in row] for row in mat]
    nr, nc = len(rows), len(rows[0])
    rank = 0
    for c in range(nc):
        piv = None
        for r in range(rank, nr):
            if rows[r][c] != 0:
                piv = r
                break
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        pv = rows[rank][c]
        rows[rank] = [x / pv for x in rows[rank]]
        for r in range(nr):
            if r != rank and rows[r][c] != 0:
                f = rows[r][c]
                rows[r] = [a - f * b for a, b in zip(rows[r], rows[rank])]
        rank += 1
        if rank == nr:
            break
    return rank


def graph_tensor_bits(p, n, x):
    y = 0
    for i in range(n):
        bit = 0
        for e in support_list(p, n):
            bit ^= (x >> ((i + e) % n)) & 1
        y |= bit << i
    return x | (y << n)


def flattening_gram_spot(p, n, cut_mask):
    full = (1 << (2 * n)) - 1
    comp = full ^ cut_mask
    if cut_mask.bit_count() <= comp.bit_count():
        small, large = cut_mask, comp
    else:
        small, large = comp, cut_mask
    small_pos = [i for i in range(2 * n) if (small >> i) & 1]
    large_pos = [i for i in range(2 * n) if (large >> i) & 1]
    cols = {}
    for x in range(1 << n):
        lb = graph_tensor_bits(p, n, x)
        sv = 0
        for b, pos in enumerate(small_pos):
            sv |= ((lb >> pos) & 1) << b
        lv = 0
        for b, pos in enumerate(large_pos):
            lv |= ((lb >> pos) & 1) << b
        cols.setdefault(lv, set()).add(sv)
    ng = 1 << len(small_pos)
    G = [[0] * ng for _ in range(ng)]
    for colset in cols.values():
        for a in colset:
            for b in colset:
                G[a][b] += 1
    lam = graph_code_lambda(p, n, cut_mask)
    factor = 1 << (n - lam)
    flat_ok = True
    for a in range(ng):
        for b in range(ng):
            s = 0
            for c in range(ng):
                s += G[a][c] * G[c][b]
            if s != factor * G[a][b]:
                flat_ok = False
    return {
        "cut_size": small.bit_count(),
        "matrix_size": ng,
        "lambda": lam,
        "rank_fraction": rank_fraction(G),
        "expected_rank": 1 << lam,
        "flat_identity_ok": flat_ok,
    }


# ---------------------------------------------------------------------------
# Higher-dimensional (2-torus) exact helpers
# ---------------------------------------------------------------------------


def torus_product_mask(masks, dims):
    n1, n2 = dims
    s1 = support_list(masks[0], n1)
    s2 = support_list(masks[1], n2)
    out = 0
    for a in s1:
        for b in s2:
            out |= 1 << (a * n2 + b)
    return out


def torus_mul(a, b, dims):
    n1, n2 = dims
    N = n1 * n2
    sa = [(i // n2, i % n2) for i in range(N) if (a >> i) & 1]
    sb = [(i // n2, i % n2) for i in range(N) if (b >> i) & 1]
    out = 0
    for i1, j1 in sa:
        for i2, j2 in sb:
            out ^= 1 << (((i1 + i2) % n1) * n2 + ((j1 + j2) % n2))
    return out


def torus_signed_radii(p, dims):
    n1, n2 = dims
    r1 = r2 = 0
    for idx in range(n1 * n2):
        if (p >> idx) & 1:
            i, j = idx // n2, idx % n2
            r1 = max(r1, min(i, n1 - i))
            r2 = max(r2, min(j, n2 - j))
    return (r1, r2)


def torus_order(a, dims, cap=200000):
    cur = 1
    for k in range(1, cap + 1):
        cur = torus_mul(cur, a, dims)
        if cur == 1:
            return k
    return None


def torus_decimation(p, a, b, dims):
    n1, n2 = dims
    out = 0
    for idx in range(n1 * n2):
        if (p >> idx) & 1:
            i, j = idx // n2, idx % n2
            out |= 1 << (((a * i) % n1) * n2 + ((b * j) % n2))
    return out


def torus_aut_volume(p, dims):
    """min_{Aut(G)} prod_i (2 rho_i(M p)+1) for coprime torus dims."""
    n1, n2 = dims
    if gcd(n1, n2) != 1:
        raise ValueError("declared Aut formula requires coprime sides")
    u1 = units_mod(n1)
    u2 = units_mod(n2)
    best = None
    for a in u1:
        for b in u2:
            r1, r2 = torus_signed_radii(torus_decimation(p, a, b, dims), dims)
            vol = (2 * r1 + 1) * (2 * r2 + 1)
            if best is None or vol < best:
                best = vol
    return best, len(u1) * len(u2)


def torus_graph_rows(p, dims):
    n1, n2 = dims
    N = n1 * n2
    supp = []
    for idx in range(N):
        if (p >> idx) & 1:
            supp.append((idx // n2, idx % n2))
    rows = []
    for j in range(N):
        j1, j2 = j // n2, j % n2
        y = 0
        for ei, ej in supp:
            y ^= 1 << (((j1 - ei) % n1) * n2 + ((j2 - ej) % n2))
        rows.append((1 << j) | (y << N))
    return rows


def torus_code_lambda(p, dims, cut, full, rows=None):
    N = dims[0] * dims[1]
    comp = full ^ cut
    if rows is None:
        rows = torus_graph_rows(p, dims)
    rA = rank_gf2([r & cut for r in rows])
    rAc = rank_gf2([r & comp for r in rows])
    return rA + rAc - N


def torus_lambda_cut_family(dims):
    """Deterministic structured cut family for a 2-torus of given dims."""
    n1, n2 = dims
    N = n1 * n2
    full = (1 << (2 * N)) - 1
    cuts = set()
    for i in range(2 * N):
        cuts.add(1 << i)
        cuts.add(full ^ (1 << i))
    cuts.add((1 << N) - 1)
    cuts.add(((1 << N) - 1) << N)
    for i in range(n1):
        m = 0
        for j in range(n2):
            m |= 1 << (i * n2 + j)
        cuts.add(m)
        cuts.add(m << N)
        cuts.add(m | (m << N))
    for j in range(n2):
        m = 0
        for i in range(n1):
            m |= 1 << (i * n2 + j)
        cuts.add(m)
        cuts.add(m << N)
        cuts.add(m | (m << N))
    for k in range(1, min(N, 6) + 1):
        m = (1 << k) - 1
        cuts.add(m)
        cuts.add(m << N)
        cuts.add(m | (m << N))
    return sorted(cuts)
