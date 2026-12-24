"""Exact core for lane ``round18_group_restriction3``.

All arithmetic is exact: Python ``int`` / ``fractions.Fraction`` and exact
modular arithmetic modulo the fixed prime ``MOD`` (``MOD = 1 mod 24`` and
``MOD > 2*16!``).  No floating point, no RNG, no clock, no third-party
numerical library, no sibling-lane import.
"""

from __future__ import annotations

import itertools
import math
from fractions import Fraction

MOD = 41845579776097  # 1 mod 24 and > 2*16! = 41845579776000
MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
MU = 24


# --------------------------------------------------------------------------
# primality / roots of unity
# --------------------------------------------------------------------------

def is_prime_mr(n, bases=MR_BASES):
    if n < 2:
        return False
    for q in bases:
        if n % q == 0:
            return n == q
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in bases:
        if a >= n:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def prime_certificate():
    checked = 0
    for t in range(2, 200000):
        checked = t
        if MOD % t == 0:
            raise AssertionError("MOD divisible by %d" % t)
    return {
        "prime": MOD,
        "prime_mod_24": MOD % 24,
        "prime_mod_8": MOD % 8,
        "prime_mod_3": MOD % 3,
        "prime_mod_12": MOD % 12,
        "miller_rabin_bases": list(MR_BASES),
        "miller_rabin_exact_statement": "deterministic for n < 3.317e24 (Sorenson-Webster 2015)",
        "trial_division_checked_up_to": checked,
        "fact_16": math.factorial(16),
        "two_fact_16_lt_prime": 2 * math.factorial(16) < MOD,
        "is_prime": is_prime_mr(MOD),
    }


def primitive_root_of_unity(order=MU, p=MOD):
    assert (p - 1) % order == 0
    step = (p - 1) // order
    b = 2
    while True:
        w = pow(b, step, p)
        if w != 1:
            ok = True
            for q in (2, 3):
                if order % q == 0 and pow(w, order // q, p) == 1:
                    ok = False
            if ok:
                return w
        b += 1


# --------------------------------------------------------------------------
# exact linear algebra
# --------------------------------------------------------------------------

def det_mod(mat, p=MOD):
    n = len(mat)
    if n == 0:
        return 1
    a = [[x % p for x in row] for row in mat]
    det = 1
    for c in range(n):
        piv = None
        for r in range(c, n):
            if a[r][c]:
                piv = r
                break
        if piv is None:
            return 0
        if piv != c:
            a[c], a[piv] = a[piv], a[c]
            det = (-det) % p
        pv = a[c][c]
        det = det * pv % p
        inv = pow(pv, p - 2, p)
        for r in range(c + 1, n):
            f = a[r][c] * inv % p
            if f:
                ar, ac = a[r], a[c]
                for k in range(c, n):
                    ar[k] = (ar[k] - f * ac[k]) % p
    return det % p


def rank_mod(mat, p=MOD):
    a = [[x % p for x in row] for row in mat]
    if not a:
        return 0
    rows, cols = len(a), len(a[0])
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if a[i][c]:
                piv = i
                break
        if piv is None:
            continue
        a[r], a[piv] = a[piv], a[r]
        inv = pow(a[r][c], p - 2, p)
        for i in range(r + 1, rows):
            f = a[i][c] * inv % p
            if f:
                for k in range(c, cols):
                    a[i][k] = (a[i][k] - f * a[r][k]) % p
        r += 1
        if r == rows:
            break
    return r


def rank_Q(mat):
    """Exact rank over Q (Bareiss fraction-free elimination on integers)."""
    if not mat:
        return 0
    rows, cols = len(mat), len(mat[0])
    a = [list(map(int, row)) for row in mat]
    r = 0
    prev = 1
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if a[i][c]:
                piv = i
                break
        if piv is None:
            continue
        a[r], a[piv] = a[piv], a[r]
        for i in range(r + 1, rows):
            for k in range(c + 1, cols):
                a[i][k] = (a[r][c] * a[i][k] - a[i][c] * a[r][k]) // prev
            a[i][c] = 0
        prev = a[r][c]
        r += 1
        if r == rows:
            break
    return r


def mat_mul(A, B, p=MOD):
    n, k, m = len(A), len(B), len(B[0])
    out = [[0] * m for _ in range(n)]
    for i in range(n):
        Ai, Oi = A[i], out[i]
        for t in range(k):
            v = Ai[t]
            if v:
                Bt = B[t]
                for j in range(m):
                    Oi[j] = (Oi[j] + v * Bt[j]) % p
    return out


def mat_pow(A, e, p=MOD):
    n = len(A)
    out = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    base = [row[:] for row in A]
    while e:
        if e & 1:
            out = mat_mul(out, base, p)
        base = mat_mul(base, base, p)
        e >>= 1
    return out


def eye(n):
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


# --------------------------------------------------------------------------
# groups: explicit multiplication tables, identity index 0
# --------------------------------------------------------------------------

def _close_group(name, elements, mul_coord, inv_coord):
    idx = {e: i for i, e in enumerate(elements)}
    d = len(elements)
    mul = [[idx[mul_coord(elements[i], elements[j])] for j in range(d)] for i in range(d)]
    inv = [idx[inv_coord(e)] for e in elements]
    for i in range(d):
        assert mul[0][i] == i and mul[i][0] == i
        assert inv[inv[i]] == i and mul[i][inv[i]] == 0
    for i in range(d):
        for j in range(d):
            mij = mul[i][j]
            rowi = mul[i]
            for k in range(d):
                assert mul[mij][k] == rowi[mul[j][k]]
    orders = []
    for i in range(d):
        cur, t = i, 1
        while cur != 0:
            cur = mul[cur][i]
            t += 1
        orders.append(t)
    abelian = all(mul[i][j] == mul[j][i] for i in range(d) for j in range(d))
    return {
        "name": name, "d": d, "elements": list(elements), "index": idx,
        "mul": mul, "inv": inv, "orders": orders, "abelian": abelian,
    }


def make_abelian(moduli):
    r = len(moduli)
    elements = [()]
    for n in moduli:
        elements = [e + (t,) for e in elements for t in range(n)]
    add = lambda x, y: tuple((x[i] + y[i]) % moduli[i] for i in range(r))
    neg = lambda x: tuple((-x[i]) % moduli[i] for i in range(r))
    g = _close_group("C" + "xC".join(str(n) for n in moduli), elements, add, neg)
    g["moduli"] = list(moduli)
    return g


def make_dihedral(n):
    elements = [(a, b) for b in (0, 1) for a in range(n)]
    mulc = lambda x, y: ((x[0] + ((-y[0]) if x[1] else y[0])) % n, (x[1] + y[1]) % 2)
    invc = lambda x: ((-x[0]) % n, 0) if x[1] == 0 else (x[0] % n, 1)
    g = _close_group("D_%d" % (2 * n), elements, mulc, invc)
    g["n"] = n
    return g


def make_dicyclic(n):
    elements = [(u, v) for v in (0, 1) for u in range(2 * n)]
    mulc = lambda x, y: ((x[0] + ((-y[0]) if x[1] else y[0]) + (n if (x[1] and y[1]) else 0)) % (2 * n),
                         (x[1] + y[1]) % 2)
    invc = lambda x: ((-x[0]) % (2 * n), 0) if x[1] == 0 else ((x[0] + n) % (2 * n), 1)
    g = _close_group("Dic_%d" % n, elements, mulc, invc)
    g["n"] = n
    return g


def make_s3():
    elements = sorted(itertools.permutations(range(3)))
    mulc = lambda x, y: tuple(x[y[i]] for i in range(3))
    invc = lambda x: tuple(x.index(i) for i in range(3))
    return _close_group("S_3", elements, mulc, invc)


# --------------------------------------------------------------------------
# cocycles: alpha(g,h) = omega^{exp(g,h)} with exponents mod MU
# --------------------------------------------------------------------------

def cocycle_bicharacter(group, Bmat, M):
    r = len(group["moduli"])
    scale = MU // M
    elems = group["elements"]

    def exp(i, j):
        x, y = elems[i], elems[j]
        s = 0
        for a in range(r):
            for b in range(r):
                if Bmat[a][b]:
                    s += Bmat[a][b] * x[a] * y[b]
        return (scale * (s % M)) % MU

    return {"kind": "bicharacter", "M": M, "Bmat": [list(row) for row in Bmat], "exp": exp}


def cocycle_trivial(group):
    return {"kind": "trivial", "M": 1, "exp": lambda i, j: 0}


def cocycle_d4_spin(group):
    assert group["name"] == "D_8" and group["n"] == 4
    elems, idx = group["elements"], group["index"]

    def exp(i, j):
        a1, b1 = elems[i]
        a2, b2 = elems[j]
        u = a1 + ((-a2) if b1 else a2) + (4 if (b1 and b2) else 0)
        a3, b3 = elems[group["mul"][i][j]]
        assert b3 == (b1 + b2) % 2 and (u - a3) % 4 == 0
        return (12 * (((u - a3) // 4) % 2)) % MU

    return {"kind": "double_cover", "M": 2, "exp": exp}


def verify_cocycle(group, cyc):
    d, mul, exp = group["d"], group["mul"], cyc["exp"]
    violations = 0
    for i in range(d):
        for j in range(d):
            if exp(0, j) != 0 or exp(i, 0) != 0:
                violations += 1
    triples = 0
    for i in range(d):
        for j in range(d):
            eij = exp(i, j)
            mij = mul[i][j]
            for k in range(d):
                triples += 1
                if (eij + exp(mij, k) - exp(j, k) - exp(i, mul[j][k])) % MU != 0:
                    violations += 1
    return {"triples_checked": triples, "violations": violations}


def cocycle_modulus(group, cyc):
    d = group["d"]
    g = 0
    for i in range(d):
        for j in range(d):
            g = math.gcd(g, cyc["exp"](i, j) % MU)
    if g == 0:
        return 1
    return MU // math.gcd(MU, g)


# --------------------------------------------------------------------------
# explicit irreducible projective representations  rho(g)rho(h)=alpha(g,h)rho(gh)
# --------------------------------------------------------------------------

def _coset_ids(group, sub):
    d, mul = group["d"], group["mul"]
    out = []
    for x in range(d):
        out.append(min(mul[x][s] for s in sub))
    return out


def _hyperbolic_decomposition(group, beta):
    """Hyperbolic decomposition of (G/R, beta) for an alternating form."""
    d = group["d"]
    radical = [x for x in range(d) if all(beta[x][y] == 0 for y in range(d))]
    cid = _coset_ids(group, radical)
    qs = sorted(set(cid))
    q0 = cid[0]
    qmul = lambda a, b: cid[group["mul"][a][b]]

    def qorder(a):
        cur, t = q0, 0
        while True:
            t += 1
            cur = qmul(cur, a)
            if cur == q0:
                return t

    remaining = [a for a in qs if a != q0]
    pairs = []
    while remaining:
        o = max(qorder(a) for a in remaining)
        e_el = next(a for a in remaining if qorder(a) == o)
        f_el = None
        for a in remaining:
            bv = beta[e_el][a] % MU
            if bv and MU // math.gcd(MU, bv) == o:
                f_el = a
                break
        if f_el is None:
            raise AssertionError("no hyperbolic partner")
        pairs.append((e_el, f_el, o, beta[e_el][f_el] % MU))
        remaining = [a for a in remaining if beta[a][e_el] == 0 and beta[a][f_el] == 0]
    deg = 1
    for (_, _, o, _) in pairs:
        deg *= o
    assert deg * deg == len(qs)
    # coordinates of quotient elements in the pairs
    combos = [()]
    for (_, _, o, _) in pairs:
        combos = [c + (t,) for c in combos for t in range(o)]
        combos = [c + (t,) for c in combos for t in range(o)]
    coords = {}
    for combo in combos:
        cur = q0
        for j, (e_el, f_el, o, _) in enumerate(pairs):
            for _ in range(combo[2 * j]):
                cur = qmul(cur, e_el)
            for _ in range(combo[2 * j + 1]):
                cur = qmul(cur, f_el)
        coords[cur] = combo
    assert len(coords) == len(qs)
    return {"radical": radical, "cid": cid, "q0": q0, "pairs": pairs,
            "deg": deg, "coords": coords, "qmul": qmul}


def _weyl_matrix(pairs, combo, omega, p=MOD):
    """Tensor product over pairs of X^a Z^b with Z X = omega^{-gamma} X Z."""
    dims = [o for (_, _, o, _) in pairs]
    deg = 1
    for o in dims:
        deg *= o
    mat = [[0] * deg for _ in range(deg)]
    # decode state indices (a-digits, b-digits) -> single index via mixed radix
    def decode(idx):
        digs = [0] * len(dims)
        rem = idx
        for j in range(len(dims) - 1, -1, -1):
            digs[j] = rem % dims[j]
            rem //= dims[j]
        return digs
    for ia in range(deg):
        da = decode(ia)
        for ib in range(deg):
            db = decode(ib)
            newa = [(da[j] + combo[2 * j]) % dims[j] for j in range(len(dims))]
            nia = 0
            for j in range(len(dims)):
                nia = nia * dims[j] + newa[j]
            ex = 0
            for j, (_, _, o, gamma) in enumerate(pairs):
                ex += ((-2 * gamma) % MU) * db[j] * combo[2 * j + 1]  # Z^{b} on b-digit
                # commutation Z_j^{b_j} X_j^{a_j} = (omega^{-2 gamma_j})^{b_j a_j} X Z
                ex += ((-gamma) % MU) * combo[2 * j + 1] * da[j]
            # careful: ordering convention below is verified by the caller
            val = pow(omega, ex % MU, p)
            mat[nia * deg + ib][ia * deg + ib] = (mat[nia * deg + ib][ia * deg + ib] + val) % p
    return mat


def _weyl_projector_recipe(group, beta, omega, p=MOD):
    raise NotImplementedError


def projective_reps_abelian(group, cyc, omega, p=MOD):
    """Explicit projective irreducibles of C^alpha[G] for abelian G (verified)."""
    d, mul, inv, elems = group["d"], group["mul"], group["inv"], group["elements"]
    r = len(group["moduli"])
    exp = cyc["exp"]
    beta = [[(exp(i, j) - exp(j, i)) % MU for j in range(d)] for i in range(d)]
    hd = _hyperbolic_decomposition(group, beta)
    radical, cid, pairs, deg, qcoords = hd["radical"], hd["cid"], hd["pairs"], hd["deg"], hd["coords"]
    Rad = sorted(set(radical))

    # radical component of every element: x = q + r  (q a coset rep)
    rad_of = []
    q_of = []
    for x in range(d):
        q = cid[x]
        found = None
        for rr in Rad:
            if mul[q][rr] == x:
                found = rr
                break
        assert found is not None
        rad_of.append(found)
        q_of.append(q)

    # Weyl-type matrices M(g) = prod_j Z_j^{b_j} X_j^{a_j} on the deg-dim space
    # with Z_j X_j = omega^{-gamma_j} X_j Z_j (verified by the caller).
    dims = [o for (_, _, o, _) in pairs]

    def decode(idx):
        digs = [0] * len(dims)
        rem = idx
        for j in range(len(dims) - 1, -1, -1):
            digs[j] = rem % dims[j]
            rem //= dims[j]
        return digs

    def M_of(g):
        if not pairs:
            return eye(deg)
        combo = qcoords[q_of[g]]
        mat = [[0] * deg for _ in range(deg)]
        for t in range(deg):
            dt = decode(t)
            nt = [(dt[j] + combo[2 * j]) % dims[j] for j in range(len(dims))]
            ni = 0
            for j in range(len(dims)):
                ni = ni * dims[j] + nt[j]
            ex = 0
            for j, (_, _, o, gamma) in enumerate(pairs):
                ex += ((-gamma) % MU) * combo[2 * j + 1] * (dt[j] + combo[2 * j])
            mat[ni][t] = pow(omega, ex % MU, p)
        return mat

    M = [M_of(g) for g in range(d)]
    # induced cocycle theta of M
    theta = [[0] * d for _ in range(d)]
    for g in range(d):
        for h in range(d):
            prod = mat_mul(M[g], M[h], p)
            gh = M[mul[g][h]]
            sc = None
            for i in range(deg):
                for j in range(deg):
                    if gh[i][j]:
                        sc = prod[i][j] * pow(gh[i][j], p - 2, p) % p
                        break
                if sc is not None:
                    break
            assert sc is not None
            for i in range(deg):
                for j in range(deg):
                    assert prod[i][j] == sc * gh[i][j] % p
            theta[g][h] = _dlog(sc, omega, MU, p)

    # characters of the radical subgroup R (values in mu_24)
    gensR = []
    span = {0}
    for rr in Rad:
        if rr not in span:
            gensR.append(rr)
            new = set()
            for s0 in span:
                cur = s0
                for _ in range(group["orders"][rr]):
                    new.add(cur)
                    cur = mul[cur][rr]
            span |= new
    assert span == set(Rad)
    # decompose every radical element in gensR once (brute force, |R| <= 16)
    decom = {}
    for rr in Rad:
        for combo in itertools.product(*[range(group["orders"][gg]) for gg in gensR]):
            cur = 0
            for j, tt in enumerate(combo):
                for _ in range(tt):
                    cur = mul[cur][gensR[j]]
            if cur == rr:
                decom[rr] = combo
                break
        assert rr in decom

    chars = []

    def rec(k, assign):
        if k == len(gensR):
            chi = {}
            for rr in Rad:
                chi[rr] = sum(assign[j] * decom[rr][j] for j in range(len(gensR))) % MU
            if all((chi[x] + chi[y] - chi[mul[x][y]]) % MU == 0 for x in Rad for y in Rad):
                chars.append(chi)
            return
        for tval in range(0, MU, MU // group["orders"][gensR[k]]):
            assign.append(tval)
            rec(k + 1, assign)
            assign.pop()

    rec(0, [])
    # dedupe
    uniq, seen = [], set()
    for c in chars:
        key = tuple(c[x] for x in Rad)
        if key not in seen:
            seen.add(key)
            uniq.append(c)
    chars = uniq
    assert len(chars) == len(Rad), (len(chars), len(Rad))

    blocks = []
    cob_list = []
    for chi in chars:
        # matrices N(g) = omega^{chi(r(g))} M(g)
        N = []
        for g in range(d):
            fac = pow(omega, chi[rad_of[g]] % MU, p)
            N.append([[(fac * v) % p for v in row] for row in M[g]])
        # cocycle of N: theta + chi(r_g)+chi(r_h)-chi(r_{g+h})
        th = [[(theta[g][h] + chi[rad_of[g]] + chi[rad_of[h]] - chi[rad_of[mul[g][h]]]) % MU
               for h in range(d)] for g in range(d)]
        need = [[(exp(g, h) - th[g][h]) % MU for h in range(d)] for g in range(d)]
        tc = _solve_coboundary(group, need)
        assert tc is not None
        tc, rad_t = _kill_on_radical(group, tc, Rad, omega, p)
        assert all(tc[x] == 0 for x in Rad), (chi, [(x, tc[x]) for x in Rad])
        S = [pow(omega, tc[g], p) for g in range(d)]
        mats = [[[(S[g] * v) % p for v in row] for row in N[g]] for g in range(d)]
        blocks.append((deg, mats))
        cob_list.append(tc)
    return blocks, {"radical_size": len(Rad), "block_degree": deg,
                    "num_blocks": len(chars), "hyperbolic_pairs": [
                        {"order": o, "gamma": gm} for (_, _, o, gm) in pairs],
                    "cocycle_modulus": cocycle_modulus(group, cyc),
                    "coboundary_exponents": cob_list}


def _kill_on_radical(group, t, Rad, omega, p=MOD):
    """Adjust t by a homomorphism of G so that t vanishes on the subgroup Rad."""
    d, mul, idx = group["d"], group["mul"], group["index"]
    moduli = group["moduli"]
    r = len(moduli)
    elems = group["elements"]
    gens = []
    for k in range(r):
        e = [0] * r
        e[k] = 1
        gens.append(idx[tuple(e)])

    def eval_hom(cs, x):
        val = 0
        for k in range(r):
            val += cs[k] * elems[x][k]
        return val % MU

    rad = list(Rad)
    options = [range(0, MU, MU // math.gcd(MU, m)) for m in moduli]
    best = None
    for cs in itertools.product(*options):
        if all(eval_hom(cs, x) == t[x] % MU for x in rad):
            best = cs
            break
    assert best is not None, "no homomorphism extension found"
    return [(t[x] - eval_hom(best, x)) % MU for x in range(d)], rad


def _dlog(val, omega, mod=MU, p=MOD):
    cur = 1
    for t in range(mod):
        if cur == val % p:
            return t
        cur = cur * omega % p
    raise AssertionError("not a power of omega")


def _solve_coboundary(group, need):
    """Find t: G -> Z_24 with t(g)+t(h)-t(g+h) = need[g][h] (mod 24)."""
    d, mul, idx = group["d"], group["mul"], group["index"]
    moduli = group["moduli"]
    r = len(moduli)
    elems = group["elements"]
    gens = []
    for k in range(r):
        e = [0] * r
        e[k] = 1
        gens.append(idx[tuple(e)])
    order = sorted(range(d), key=lambda x: (sum(elems[x]), elems[x]))

    def try_mod(pk):
        # solve modulo pk (pk in {8, 3})
        for us in itertools.product(range(pk), repeat=r):
            t = {0: 0}
            ok = True
            for x in order:
                if x == 0:
                    continue
                cx = elems[x]
                kk = next(k for k in range(r) if cx[k] > 0)
                pred = list(cx)
                pred[kk] -= 1
                pred = idx[tuple(pred)]
                if pred not in t:
                    ok = False
                    break
                t[x] = (t[pred] + us[kk] - need[pred][gens[kk]]) % pk
            if not ok:
                continue
            if all((t[g] + t[h] - t[mul[g][h]]) % pk == need[g][h] % pk
                   for g in range(d) for h in range(d)):
                return [t[x] for x in range(d)]
        return None

    t8 = try_mod(8)
    if t8 is None:
        return None
    t3 = try_mod(3)
    if t3 is None:
        return None
    out = []
    for a, b in zip(t8, t3):
        # CRT: x = a mod 8, x = b mod 3, in [0,24)
        x = a
        while x % 3 != b:
            x += 8
        out.append(x % MU)
    assert all((out[g] + out[h] - out[mul[g][h]]) % MU == need[g][h] % MU
               for g in range(d) for h in range(d))
    return out


def projective_reps_nonabelian_trivial(group, omega, p=MOD):
    """Irreducible representations (mod MOD) of declared nonabelian groups."""
    name, d, mul, inv, el = group["name"], group["d"], group["mul"], group["inv"], group["elements"]
    blocks = []

    def add(deg, mats):
        blocks.append((deg, mats))

    if name.startswith("D_"):
        n = group["n"]
        for sr in (1, -1):
            for ss in (1, -1):
                mats = []
                for g in range(d):
                    a, b = el[g]
                    v = pow(sr, a, p) * (ss if b else 1) % p
                    mats.append([[v]])
                add(1, mats)
        orient = n
        w0 = primitive_root_of_unity(MU, p)
        wo = pow(w0, MU // orient, p)
        for j in range(1, (n - 1) // 2 + 1):
            z = pow(wo, j, p)
            mats = []
            for g in range(d):
                a, b = el[g]
                z1 = pow(z, a, p)
                z2 = pow(z, (-a) % orient, p)
                mats.append([[0, z1], [z2, 0]] if b else [[z1, 0], [0, z2]])
            add(2, mats)
        return blocks
    if name.startswith("Dic_"):
        n = group["n"]
        for sb in (1, -1):
            for sa in (1, -1):
                mats = []
                for g in range(d):
                    u, v = el[g]
                    val = pow(sa, u, p) * (sb if v else 1) % p
                    mats.append([[val]])
                add(1, mats)
        w0 = primitive_root_of_unity(MU, p)
        orient = 2 * n
        wo = pow(w0, MU // orient, p)
        for j in range(1, n):
            z = pow(wo, j, p)
            wsq = pow(z, n, p)  # b^2 = a^n = z^n * I
            bmat = [[0, 1], [wsq, 0]]
            mats = []
            for g in range(d):
                u, v = el[g]
                z1 = pow(z, u, p)
                z2 = pow(z, (-u) % (2 * n), p)
                mm = mat_mul([[z1, 0], [0, z2]], bmat, p) if v else [[z1, 0], [0, z2]]
                mats.append(mm)
            add(2, mats)
        return blocks
    if name == "S_3":
        # 2 linear + standard 2-dim (permutation rep on sum-zero subspace)
        for sgn in (1, -1):
            mats = []
            for g in range(d):
                perm = el[g]
                par = 1 if _perm_sign(perm) > 0 else -1
                mats.append([[pow(sgn, 0 if par > 0 else 1, p)]])
            add(1, mats)
        mats = []
        for g in range(d):
            perm = el[g]
            pinv = [0] * 3
            for i in range(3):
                pinv[perm[i]] = i
            # y_k = u_{pinv[k]} - u_{pinv[2]}, u_3 = 0, basis u_1,u_2
            Mij = [[0, 0], [0, 0]]
            for k in range(2):
                a = pinv[k]
                b = pinv[2]
                if a < 2:
                    Mij[k][a] += 1
                if b < 2:
                    Mij[k][b] -= 1
            mats.append([[(x % p) for x in row] for row in Mij])
        add(2, mats)
        return blocks
    raise AssertionError("no irreps declared for " + name)


def _perm_sign(perm):
    n = len(perm)
    s = 1
    for i in range(n):
        for j in range(i + 1, n):
            if perm[i] > perm[j]:
                s = -s
    return s


def verify_blocks(group, cyc, blocks, omega, p=MOD):
    """Verify rho(g)rho(h)=omega^{exp(g,h)}rho(gh), regular character, dims."""
    d, mul, exp = group["d"], group["mul"], cyc["exp"]
    total_sq = 0
    for deg, mats in blocks:
        total_sq += deg * deg
        for g in range(d):
            for h in range(d):
                prod = mat_mul(mats[g], mats[h], p)
                gh = mats[mul[g][h]]
                fac = pow(omega, exp(g, h), p)
                for i in range(deg):
                    for j in range(deg):
                        assert prod[i][j] == fac * gh[i][j] % p
    # regular character: sum_i deg_i tr rho_i(g) == 0 for g != 0, == d for g == 0
    reg_ok = True
    for g in range(d):
        tot = 0
        for deg, mats in blocks:
            for i in range(deg):
                tot += deg * mats[g][i][i]
        tot %= p
        want = d if g == 0 else 0
        if tot != want % p:
            reg_ok = False
    deg_mults = sorted([deg for deg, _ in blocks])
    return {
        "sum_deg2": total_sq,
        "cocycle_identity_all_pairs": True,
        "regular_character_ok": reg_ok,
        "block_degrees": deg_mults,
        "num_blocks": len(blocks),
    }


# --------------------------------------------------------------------------
# records and their exact invariants
# --------------------------------------------------------------------------

def build_group(kind, param=None):
    if kind == "abelian":
        return make_abelian(param)
    if kind == "dihedral":
        return make_dihedral(param)
    if kind == "dicyclic":
        return make_dicyclic(param)
    if kind == "s3":
        return make_s3()
    raise AssertionError(kind)


def projective_reps_d4_spin(group, omega, p=MOD):
    """Two 2-dim projective irreducibles of D_4 for the D_16 double-cover cocycle."""
    d, el = group["d"], group["elements"]
    blocks = []
    w0 = primitive_root_of_unity(MU, p)
    w8 = pow(w0, MU // 8, p)
    for j in (1, 3):
        z = pow(w8, j, p)
        Rm = [[z, 0], [0, pow(z, (-1) % 8, p)]]
        Sm = [[0, 1], [p - 1, 0]]
        mats = []
        for g in range(d):
            a, b = el[g]
            mm = mat_pow(Rm, a, p)
            if b:
                mm = mat_mul(mm, Sm, p)
            mats.append(mm)
        blocks.append((2, mats))
    return blocks


def build_record(spec, omega, p=MOD):
    """Build a record: group, cocycle, block structure, support data."""
    g = build_group(spec["group"][0], spec["group"][1] if len(spec["group"]) > 1 else None)
    ck = spec["cocycle"]
    if ck[0] == "trivial":
        cyc = cocycle_trivial(g)
    elif ck[0] == "bicharacter":
        cyc = cocycle_bicharacter(g, ck[1], ck[2])
    elif ck[0] == "d4_spin":
        cyc = cocycle_d4_spin(g)
    else:
        raise AssertionError(ck)
    cv = verify_cocycle(g, cyc)
    d = g["d"]
    if spec.get("twisted"):
        blocks, meta = projective_reps_abelian(g, cyc, omega, p)
    elif cyc["kind"] == "double_cover":
        blocks = projective_reps_d4_spin(g, omega, p)
        meta = {"radical_size": 2, "block_degree": 2, "num_blocks": 2,
                "hyperbolic_pairs": [], "cocycle_modulus": 2}
    else:
        blocks = projective_reps_nonabelian_trivial(g, omega, p)
        meta = {"radical_size": None, "block_degree": None, "num_blocks": len(blocks),
                "hyperbolic_pairs": [], "cocycle_modulus": cocycle_modulus(g, cyc)}
    bv = verify_blocks(g, cyc, blocks, omega, p)
    support = []
    exp = cyc["exp"]
    for i in range(d):
        sub = d + i
        sub2 = d + sub
        support.append((i, sub, sub2, sub2))  # placeholder replaced below
    # support of T_{G,alpha} = sum alpha(a,b)|a,b,ab,(ab)^{-1}>
    supp = []
    for a in range(d):
        for b in range(d):
            ab = g["mul"][a][b]
            abinv = g["inv"][ab]
            supp.append((a, b, ab, abinv, exp(a, b)))
    keys = set((x[0], x[1], x[2], x[3]) for x in supp)
    concise = True
    for party in range(4):
        # every local value appears exactly d times with disjoint complement
        seen = {}
        for x in supp:
            seen.setdefault(x[party], []).append((x[0], x[1], x[2], x[3]))
        if len(seen) != d or any(len(v) != d for v in seen.values()):
            concise = False
    return {
        "name": spec["name"],
        "order": d,
        "group": g,
        "cocycle": cyc,
        "cocycle_check": cv,
        "blocks": blocks,
        "block_check": bv,
        "block_meta": meta,
        "support": supp,
        "support_size": len(keys),
        "concise": concise,
    }


def det_X02(rec, p=MOD):
    """Exact det(X_{02|13}) = sign * prod_{a,b} alpha(a,b) (monomial flattening)."""
    g = rec["group"]
    d = rec["order"]
    exp = rec["cocycle"]["exp"]
    idx = {}
    n = 0
    for a in range(d):
        for c in range(d):
            idx[(a, c)] = n
            n += 1
    perm = []
    prod_exp = 0
    for a in range(d):
        for c in range(d):
            b = g["mul"][g["inv"][a]][c]
            dd = g["inv"][c]
            perm.append(idx[(b, dd)])
            prod_exp = (prod_exp + exp(a, b)) % MU
    sgn = _perm_sign(perm)
    val = pow(primitive_root_of_unity(MU, p), prod_exp, p)
    val = val * sgn % p
    assert val in (1, p - 1), "det X must be +-1"
    return val - p if val > p // 2 else val


def inversion_sign(rec):
    g = rec["group"]
    d = rec["order"]
    return _perm_sign([g["inv"][i] for i in range(d)])


def top_coefficient(rec, omega, p=MOD, max_d=None):
    """Exact top coefficient [prod_g lambda_g] D_T(lambda) via inclusion-exclusion.

    D_T(1_S) is evaluated with the twisted Frobenius product formula (verified
    separately on probes), then summed over all 2^d subsets.
    """
    d = rec["order"]
    if max_d is not None and d > max_d:
        return {"status": "cap_d_gt_%d" % max_d}
    blocks = rec["blocks"]
    N = 1 << d
    acc = [1] * N
    for deg, mats in blocks:
        # flatten block matrices per element
        flat = []
        for g in range(d):
            flat.append([v for row in mats[g] for v in row])
        cur = [0] * (deg * deg)
        # Gray code iteration over subsets
        prev_gray = 0
        pop = 0
        for k in range(N):
            gray = k ^ (k >> 1)
            if k:
                bit = (k & -k).bit_length() - 1  # bit flipped
                if gray & (1 << bit):
                    pop += 1
                    add = True
                else:
                    pop -= 1
                    add = False
                f = flat[bit]
                if add:
                    for i in range(deg * deg):
                        cur[i] = (cur[i] + f[i]) % p
                else:
                    for i in range(deg * deg):
                        cur[i] = (cur[i] - f[i]) % p
            if deg == 1:
                val = cur[0]
            elif deg == 2:
                val = (cur[0] * cur[3] - cur[1] * cur[2]) % p
            else:
                mm = [[cur[i * deg + j] for j in range(deg)] for i in range(deg)]
                val = det_mod(mm, p)
            if val:
                acc[gray] = acc[gray] * pow(val, deg, p) % p
            else:
                acc[gray] = 0
            prev_gray = gray
    const_exp = 0
    exp = rec["cocycle"]["exp"]
    inv = rec["group"]["inv"]
    for b in range(d):
        const_exp = (const_exp + exp(b, inv[b])) % MU
    const = pow(omega, const_exp, p) * inversion_sign(rec) % p
    tot = 0
    for S in range(N):
        v = acc[S]
        if v:
            sign = 1 if ((d - bin(S).count("1")) % 2 == 0) else -1
            tot += sign * v
    c = const * (tot % p) % p
    return {"status": "ok", "residue": c}


def D_T_direct(rec, lam, omega, p=MOD):
    """Direct det(M_lambda) with M_lambda[a,b] = lambda_{ab} alpha(a,b)."""
    g = rec["group"]
    d = rec["order"]
    exp = rec["cocycle"]["exp"]
    mat = [[0] * d for _ in range(d)]
    for a in range(d):
        for b in range(d):
            l = lam[g["mul"][a][b]]
            if l:
                mat[a][b] = l * pow(omega, exp(a, b), p) % p
    return det_mod(mat, p)


def D_T_formula(rec, lam, omega, omega_mult, p=MOD):
    """Twisted Frobenius product formula value of D_T(lambda)."""
    g = rec["group"]
    d = rec["order"]
    exp = rec["cocycle"]["exp"]
    inv = g["inv"]
    const_exp = sum(exp(b, inv[b]) for b in range(d)) % MU
    val = pow(omega, const_exp, p)
    if inversion_sign(rec) < 0:
        val = (-val) % p
    for deg, mats in rec["blocks"]:
        z = [[0] * deg for _ in range(deg)]
        for gg in range(d):
            l = lam[gg]
            if l:
                mg = mats[gg]
                for i in range(deg):
                    for j in range(deg):
                        z[i][j] = (z[i][j] + l * mg[i][j]) % p
        det = det_mod(z, p)
        val = val * pow(det, deg, p) % p
    return val


def explain_top_coefficient(rec, omega, p=MOD, probes=3):
    """Cross-check the product formula against direct determinants and compute c."""
    d = rec["order"]
    # deterministic probes
    probes_lam = [
        [1] * d,
        [1 if i < max(1, d // 2) else 0 for i in range(d)],
        [(i + 2) % p for i in range(d)],
    ][:probes]
    checks = []
    for lam in probes_lam:
        a = D_T_direct(rec, lam, omega, p)
        b = D_T_formula(rec, lam, omega, omega, p)
        checks.append({"direct": a, "formula": b, "agree": a == b})
    return {"probe_checks": checks, "all_agree": all(c["agree"] for c in checks)}


def exact_top_coefficient(rec, omega, omega_conj, p=MOD):
    """Exact integer/cyclotomic top coefficient with conjugate rationality check."""
    d = rec["order"]
    M = cocycle_modulus(rec["group"], rec["cocycle"])
    conjugates = [t for t in range(M) if math.gcd(t, M) == 1]
    residues = []
    bound = math.factorial(d)
    for t in conjugates:
        om_t = pow(omega, (MU // M) * t % MU, p)
        res = top_coefficient(rec, om_t, p)["residue"]
        signed = res if res <= p // 2 else res - p
        residues.append({"t": t, "residue": res, "signed": signed, "within_bound": abs(signed) <= bound})
    vals = [r["signed"] for r in residues]
    rational = len(set(vals)) == 1
    return {
        "cocycle_modulus": M,
        "conjugates_checked": conjugates,
        "conjugate_values": residues,
        "rational": rational,
        "c_top": vals[0] if rational else None,
        "d_factorial": bound,
        "bound_ok": all(r["within_bound"] for r in residues),
    }


# --------------------------------------------------------------------------
# LP line-pencil invariant (cycle-length histogram, cycle products, ratios)
# --------------------------------------------------------------------------

def lp_invariants(rec, p=MOD):
    g = rec["group"]
    d = rec["order"]
    exp = rec["cocycle"]["exp"]
    mul, inv = g["mul"], g["inv"]
    hist = {}
    formula_ok = True
    products_all = []
    ratios_all = []
    for a in range(d):
        for b in range(a + 1, d):
            k = mul[inv[b]][a]  # unordered pair {g=a, h=b}, k = h^{-1} g
            # permutation b -> b k
            seen = [False] * d
            prods = []
            for start in range(d):
                if seen[start]:
                    continue
                cur = start
                length = 0
                s = 0
                while not seen[cur]:
                    seen[cur] = True
                    c = (exp(mul[b][inv[cur]], cur) - exp(mul[b][inv[cur]], mul[cur][k])) % MU
                    s = (s + c) % MU
                    cur = mul[cur][k]
                    length += 1
                prods.append(s)
            L = g["orders"][k]
            hist[L] = hist.get(L, 0) + 1
            products_all.extend(prods)
            if g["abelian"]:
                L = g["orders"][k]
                hb = mul[b][inv[b]]
                pred = (-L * exp(hb, k) + exp(k, k) * (L * (L - 1) // 2)) % MU
                for pr in prods:
                    formula_ok = formula_ok and (pr == pred)
            for x in prods:
                for y in prods:
                    ratios_all.append((x - y) % MU)
    hist_list = sorted([[k, v] for k, v in hist.items()])
    # theoretical histogram from element orders: count_L = (d/2) * #{g : ord(g) = L}
    ordcount = {}
    for x in range(d):
        o = g["orders"][x]
        ordcount[o] = ordcount.get(o, 0) + 1
    formula = sorted([[L, d * ordcount[L] // 2] for L in ordcount if L > 1])
    return {
        "cycle_length_histogram": hist_list,
        "formula_histogram": formula,
        "histogram_matches_formula": hist_list == formula,
        "cycle_products": sorted(set(products_all)),
        "cycle_products_all_one": all(v == 0 for v in products_all),
        "cycle_product_ratios": sorted(set(ratios_all)),
        "cycle_product_ratios_all_one": all(v == 0 for v in ratios_all),
        "cycle_product_formula_ok": formula_ok,
        "num_pairs": d * (d - 1) // 2,
        "num_cycles": len(products_all),
    }


# --------------------------------------------------------------------------
# slice-space rank spectrum / minrank
# --------------------------------------------------------------------------

def _block_matrices_at(blocks, lam, p=MOD):
    out = []
    for deg, mats in blocks:
        z = [[0] * deg for _ in range(deg)]
        for g, l in enumerate(lam):
            if l:
                mg = mats[g]
                for i in range(deg):
                    for j in range(deg):
                        z[i][j] = (z[i][j] + l * mg[i][j]) % p
        out.append(z)
    return out


def rank_spectrum_checks(rec, omega, p=MOD):
    """Verify rank(M_lambda) = sum_i deg_i rank(rho_i(z_lambda)) on probes."""
    g = rec["group"]
    d = rec["order"]
    exp = rec["cocycle"]["exp"]
    mul = g["mul"]
    probes = [
        [1 if i == 0 else 0 for i in range(d)],
        [(i + 1) % p for i in range(d)],
        [1 if i % 2 == 0 else 2 for i in range(d)],
    ]
    out = []
    for lam in probes:
        M = [[0] * d for _ in range(d)]
        for a in range(d):
            for b in range(d):
                l = lam[mul[a][b]]
                if l:
                    M[a][b] = l * pow(omega, exp(a, b), p) % p
        lhs = rank_mod(M, p)
        blocks_at = _block_matrices_at(rec["blocks"], lam, p)
        rhs = sum(deg * rank_mod(Z, p) for (deg, _), Z in zip(rec["blocks"], blocks_at))
        out.append({"rank_M": lhs, "sum_deg_rank_block": rhs, "agree": lhs == rhs})
    degs = sorted(deg for deg, _ in rec["blocks"])
    return {"probes": out, "all_agree": all(x["agree"] for x in out),
            "min_block_degree": degs[0], "block_degrees": degs,
            "predicted_minrank": degs[0], "predicted_maxrank": d}


def minrank_witness(rec, omega, p=MOD):
    """Construct z with only one rank-1 block component; verify rank(M_lambda) = deg."""
    g = rec["group"]
    d = rec["order"]
    exp = rec["cocycle"]["exp"]
    mul = g["mul"]
    degs = sorted(deg for deg, _ in rec["blocks"])
    target = degs[0]
    tblock = next(bi for bi, (deg, _) in enumerate(rec["blocks"]) if deg == target)
    # build linear system: lambda -> flattened block matrices (d unknowns, d*deg^2 rows)
    rows = []
    for bi, (deg, mats) in enumerate(rec["blocks"]):
        for i in range(deg):
            for j in range(deg):
                row = [mats[gg][i][j] for gg in range(d)]
                rhs = 1 % p if (bi == tblock and i == 0 and j == 0) else 0
                rows.append(row + [rhs])
    # solve mod p by Gauss-Jordan
    m = [r[:] for r in rows]
    ncols = d
    piv_rows = []
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, len(m)):
            if m[i][c] % p:
                piv = i
                break
        if piv is None:
            continue
        m[r], m[piv] = m[piv], m[r]
        inv = pow(m[r][c], p - 2, p)
        m[r] = [v * inv % p for v in m[r]]
        for i in range(len(m)):
            if i != r and m[i][c] % p:
                f = m[i][c] % p
                m[i] = [(m[i][k] - f * m[r][k]) % p for k in range(ncols + 1)]
        piv_rows.append((r, c))
        r += 1
    # check consistency
    for i in range(r, len(m)):
        if any(m[i][k] % p for k in range(ncols)) and m[i][ncols] % p:
            return {"solvable": False}
    lam = [0] * ncols
    for rr, cc in piv_rows:
        lam[cc] = m[rr][ncols]
    # verify
    M = [[0] * d for _ in range(d)]
    for a in range(d):
        for b in range(d):
            l = lam[mul[a][b]] % p
            if l:
                M[a][b] = l * pow(omega, exp(a, b), p) % p
    rk = rank_mod(M, p)
    return {"solvable": True, "lambda": lam, "rank_M": rk,
            "equals_min_block_degree": rk == target, "target": target}


# --------------------------------------------------------------------------
# alternating m-form contraction tensor A_m(T)
# --------------------------------------------------------------------------

def _perm_sign_list(seq):
    n = len(seq)
    s = 1
    for i in range(n):
        for j in range(i + 1, n):
            if seq[i] > seq[j]:
                s = -s
    return s


def _sparse_rank(rows, p=MOD):
    """Rank of a sparse matrix given as dict rows {col: val}."""
    pivots = {}
    for row in rows:
        r = {k: v % p for k, v in row.items() if v % p}
        while r:
            c = min(r)
            if c in pivots:
                pr = pivots[c]
                f = r[c]
                for k, v in pr.items():
                    nv = (r.get(k, 0) - f * v) % p
                    if nv:
                        r[k] = nv
                    elif k in r:
                        del r[k]
            else:
                inv = pow(r[c], p - 2, p)
                pivots[c] = {k: v * inv % p for k, v in r.items()}
                break
    return len(pivots)


def alternating_contraction(rec, m, omega, p=MOD, max_supp_terms=400000):
    """Coefficients of A_m(T) = (Lambda^m)^{tensor 4} T^{tensor m} and cut ranks."""
    d = rec["order"]
    supp = rec["support"]
    ns = len(supp)
    if ns ** m > max_supp_terms:
        return {"status": "cap_supp_terms", "needed": ns ** m, "cap": max_supp_terms}
    coef = {}
    for tup in itertools.product(range(ns), repeat=m):
        ok = True
        signs = []
        keys = []
        for party in range(4):
            vals = [supp[t][party] for t in tup]
            if len(set(vals)) != m:
                ok = False
                break
            signs.append(_perm_sign_list(vals))
            keys.append(tuple(sorted(vals)))
        if not ok:
            continue
        sgn = signs[0] * signs[1] * signs[2] * signs[3]
        e = 0
        for t in tup:
            e = (e + supp[t][4]) % MU
        val = pow(omega, e, p) * sgn % p
        key = (keys[0], keys[1], keys[2], keys[3])
        coef[key] = (coef.get(key, 0) + val) % p
    nonzero = {k: v for k, v in coef.items() if v}
    cuts = [(0, 1), (0, 2), (0, 3)]
    ranks = {}
    for (i, j) in cuts:
        rows = {}
        for key, v in nonzero.items():
            rkey = (key[i], key[j])
            ckey = tuple(key[k] for k in range(4) if k not in (i, j))
            rows.setdefault(rkey, {})
            rows[rkey][ckey] = (rows[rkey].get(ckey, 0) + v) % p
        ranks["%d%d|%d%d" % (i, j, *[k for k in range(4) if k not in (i, j)])] = _sparse_rank(list(rows.values()), p)
    return {"status": "ok", "m": m, "nonzero_coefficients": len(nonzero),
            "is_zero": len(nonzero) == 0, "cut_flattening_ranks": ranks}


# --------------------------------------------------------------------------
# partial-transpose rank and LU-only caveat certificate (exact over Q)
# --------------------------------------------------------------------------

def pt_rank_rational(rec, filt=None):
    """Exact Q-rank of rho_{01}^{T_1} for trivial-cocycle (rational) records.

    rho_{01}[(a,b),(a',b')] = sum_{c,d} T_{a,b,c,d} conj(T_{a',b',c,d}).
    ``filt`` is an optional integer diagonal filter on party 2.
    """
    g = rec["group"]
    d = rec["order"]
    mul, inv = g["mul"], g["inv"]
    # with trivial cocycle: rho[(a,b),(a',b')] = filt(ab)^2 * delta_{ab, a'b'}
    C = [[0] * (d * d) for _ in range(d * d)]
    keys = [(a, b) for a in range(d) for b in range(d)]
    kidx = {k: i for i, k in enumerate(keys)}

    def fc(gv):
        if filt is None:
            return 1
        # filt is a list over party-2 basis index
        return filt[gv]

    for i, (a, b) in enumerate(keys):
        ab = mul[a][b]
        for j, (a2, b2) in enumerate(keys):
            if mul[a2][b2] == ab:
                C[i][j] = fc(ab) * fc(ab)
    # partial transpose on party 1: PT[(a,b),(a',b')] = C[(a,b'),(a',b)]
    PT = [[0] * (d * d) for _ in range(d * d)]
    for i, (a, b) in enumerate(keys):
        for j, (a2, b2) in enumerate(keys):
            PT[i][j] = C[kidx[(a, b2)]][kidx[(a2, b)]]
    return rank_Q(PT)


def pt_rank_filter_certificate(rec):
    """Exact rational PT-rank before/after the invertible filter diag(1,2,1,1)."""
    d = rec["order"]
    filt = [1] * d
    if d > 1:
        filt[1] = 2
    return {
        "pt_rank_before": pt_rank_rational(rec, None),
        "pt_rank_after_filter": pt_rank_rational(rec, filt),
        "filter": "diag(1,2,1,1,...) on party 2 (det = 2, invertible over Q)",
        "pt_rank_changes": pt_rank_rational(rec, None) != pt_rank_rational(rec, filt),
        "conclusion": "PT rank is a local-unitary invariant only; it is not a GL/a-symmetric restriction invariant",
    }
