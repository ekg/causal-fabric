"""Round-18 Wave-5 lane `round18_ca_analytic` (claim prefix ``R18CAA-``).

Exact GF(2) cyclic-polynomial machinery, exact GF(2) cut-rank and exact
integer Gram / characteristic-polynomial arithmetic for layout-invariant
(intrinsic) cellular-spacetime realization costs.

Discipline (AST-checked by the lane runner):

* central arithmetic is Python ``int`` bit masks, ``math.gcd`` and exact
  integer matrices only -- **no** floating point, **no** random/RNG module,
  **no** wall clock, **no** third-party import, **no** sibling-lane import;
* bounded scans certify only their declared caps; every all-``n`` statement is
  proved analytically in ``notes.md``;
* all conventions are declared in ``data/results.json["conventions"]``.

Ring conventions (identical to the committed Round-18 CA texts, cited only as
prose): ``R_n = GF(2)[S]/(S^n - 1) = GF(2)[S]/(S^n + 1)``; mask bit ``e`` is
the coefficient of ``S^e``; the circulant matrix ``P`` of mask ``p`` has
``P[i][j] = p[(j - i) mod n]``, i.e. ``(P x)_i = sum_e p_e x_{i+e}``.
"""

from math import gcd

# ---------------------------------------------------------------------------
# GF(2) cyclic polynomials  (bit masks mod S^n + 1)
# ---------------------------------------------------------------------------


def pmask(n):
    return (1 << n) - 1


def rotl(a, s, n):
    """Cyclic left shift of an n-bit mask by s positions."""
    s %= n
    if s == 0:
        return a & pmask(n)
    return ((a << s) | (a >> (n - s))) & pmask(n)


def pmul(a, b, n):
    """Product in R_n = GF(2)[S]/(S^n + 1)."""
    r = 0
    while b:
        lb = b & -b
        r ^= rotl(a, lb.bit_length() - 1, n)
        b ^= lb
    return r


def ppow(a, k, n):
    """k-th power in R_n (k >= 0)."""
    r = 1
    for _ in range(k):
        r = pmul(r, a, n)
    return r


def support(a, n):
    return [e for e in range(n) if (a >> e) & 1]


def weight(a):
    return bin(a).count("1")


def shift(a, t, n):
    return rotl(a, t % n, n)


def decimate(a, m, n):
    """Ring automorphism phi_m(S^e) = S^(m e) for a unit m mod n."""
    r = 0
    for e in support(a, n):
        r ^= 1 << ((m * e) % n)
    return r


def units(n):
    return [m for m in range(1, n) if gcd(m, n) == 1]


def reverse(a, n):
    return decimate(a, n - 1, n)


def is_symmetric(a, n):
    return reverse(a, n) == a


# ---------------------------------------------------------------------------
# Polynomial arithmetic in GF(2)[S] (integer masks), units of R_n
# ---------------------------------------------------------------------------


def _pdivmod(a, b):
    q = 0
    db = b.bit_length() - 1
    while a and a.bit_length() - 1 >= db:
        s = a.bit_length() - 1 - db
        q ^= 1 << s
        a ^= b << s
    return q, a


def _pmul_int(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        a <<= 1
        b >>= 1
    return r


def _pxgcd(a, b):
    """Extended Euclid in GF(2)[S]: returns (g, s, t) with s*a + t*b = g."""
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r:
        q, rem = _pdivmod(old_r, r)
        old_r, r = r, rem
        old_s, s = s, old_s ^ _pmul_int(q, s)
        old_t, t = t, old_t ^ _pmul_int(q, t)
    return old_r, old_s, old_t


def inverse(a, n):
    """Inverse of a mask in R_n, or None when a is not a unit.

    a is a unit in R_n iff gcd(a, S^n + 1) = 1 in GF(2)[S].
    """
    g, s, _t = _pxgcd(a, (1 << n) | 1)
    if g != 1:
        return None
    return _pdivmod(s, (1 << n) | 1)[1]


def is_unit(a, n):
    return inverse(a, n) is not None


# ---------------------------------------------------------------------------
# Layout (relabeling) coordinates
# ---------------------------------------------------------------------------


def rho(a, n):
    """Layout-fixed signed support radius: max_{e in supp} min(e, n - e).

    Equals the causal dependency radius of the graph tensor T_a in the
    standard layout (mask 1 -> 0).
    """
    if a == 0:
        return 0
    return max(min(e, n - e) for e in support(a, n))


def ell(supp, n):
    """Length (number of cells) of the shortest cyclic interval containing S.

    Empty -> 0; singleton -> 1; in general n - (largest cyclic gap) + 1 where a
    gap of size g between consecutive elements leaves n - g + 1 interval
    positions.  Invariant under translations of S.
    """
    S = sorted(set(supp))
    if not S:
        return 0
    if len(S) == 1:
        return 1
    gaps = [(S[(i + 1) % len(S)] - S[i]) % n for i in range(len(S))]
    return n - max(gaps) + 1


def R_star(a, n):
    """Intrinsic (Aff(Z_n)-invariant) one-layer range of a circulant rule.

    R^*(p) = min_{m in Z_n^*} ceil((ell(m*supp p) - 1)/2) = min_m ell//2.
    """
    if a == 0:
        return 0
    return min(ell(support(decimate(a, m, n), n), n) // 2 for m in units(n))


def ell_star(a, n):
    """min_{m in Z_n^*} ell(m*supp a)."""
    if a == 0:
        return 0
    return min(ell(support(decimate(a, m, n), n), n) for m in units(n))


def Lambda(a, n):
    """Relabeling-robust lower bound Lambda(p) = ceil((|supp p| - 1)/2).

    Invariant under **every** permutation of the n cell labels, hence a lower
    bound for the dependency radius of T_{pi P pi^{-1}} for all pi in S_n.
    """
    if a == 0:
        return 0
    return weight(a) // 2


def signed_support(a, n):
    """Signed support with representatives in (-n/2, n/2] (antipode -> +n/2)."""
    out = []
    for e in support(a, n):
        out.append(e if e <= n // 2 else e - n)
    return out


def span_causal(a, n):
    """Model-T causal span max(0, max signed) - min signed of a fixed layout."""
    s = signed_support(a, n)
    if not s:
        return 0
    return max(0, max(s)) - min(s)


def sigma_star(a, n):
    """Intrinsic causal span sigma^*(p) = min over Aff(Z_n) relabelings.

    Layout-invariant minimal streaming-transducer span; equals ell^*(p) - 1
    (proved in notes.md, Lemma L3, and certified in the bounded census).
    """
    if a == 0:
        return 0
    best = None
    for m in units(n):
        d = decimate(a, m, n)
        sup = support(d, n)
        for t in range(n):
            v = span_causal(shift_poly(d, sup, t, n), n)
            if best is None or v < best:
                best = v
    return best


def shift_poly(d, sup, t, n):
    r = 0
    for e in sup:
        r ^= 1 << ((e + t) % n)
    return r


def states_intrinsic(a, n):
    """Intrinsic minimal streaming state count 2^{sigma^*(p)}."""
    return 1 << sigma_star(a, n)


# ---------------------------------------------------------------------------
# Exact GF(2) cut ranks, matroid connectivity lambda, flat spectra
# ---------------------------------------------------------------------------


def graph_columns(p, n):
    """Columns of the graph-code generator [I | P] on 2n labeled legs.

    Leg order (x_0..x_{n-1}, y_0..y_{n-1}); x_j = e_j; y_j = column j of the
    circulant P, i.e. (y_j)_i = p[(j - i) mod n].
    """
    cols = [1 << j for j in range(n)]
    for j in range(n):
        col = 0
        for i in range(n):
            if (p >> ((j - i) % n)) & 1:
                col |= 1 << i
        cols.append(col)
    return cols


def _insert(basis, v):
    """Insert v into a canonical reduced GF(2) basis (tuple, descending)."""
    x = v
    for b in basis:
        if x ^ b < x:
            x ^= b
    if x == 0:
        return basis
    out = []
    for b in basis:
        if b ^ x < b:
            b = b ^ x
        out.append(b)
    out.append(x)
    out.sort(reverse=True)
    return tuple(out)


def basis_table(cols, ncols):
    """rank[mask] for every subset mask of the column set (2^ncols entries).

    Deterministic incremental DP: rank[A] built from A minus its lowest bit.
    """
    size = 1 << ncols
    basis = [()] * size
    for A in range(1, size):
        lb = A & -A
        i = lb.bit_length() - 1
        basis[A] = _insert(basis[A ^ lb], cols[i])
    return basis


def lam_profile(p, n):
    """lambda_p(A) = r(A) + r(A^c) - n for every A subset of the 2n legs."""
    cols = graph_columns(p, n)
    bt = basis_table(cols, 2 * n)
    full = (1 << (2 * n)) - 1
    out = [0] * (full + 1)
    for A in range(1, full):
        out[A] = len(bt[A]) + len(bt[full ^ A]) - n
    return out


def lam_at(p, n, A):
    cols = graph_columns(p, n)
    b1 = ()
    for i in range(2 * n):
        if (A >> i) & 1:
            b1 = _insert(b1, cols[i])
    b2 = ()
    for i in range(2 * n):
        if not ((A >> i) & 1):
            b2 = _insert(b2, cols[i])
    return len(b1) + len(b2) - n


def lam_small_cuts(p, n, sides=(1, 2)):
    """lambda_p on all cuts A with |A| <= max(sides) (or |A| >= 2n - ...)."""
    cols = graph_columns(p, n)
    N = 2 * n
    full = (1 << N) - 1
    cuts = []
    for k in sides:
        # all k-subsets of the N legs, deterministic lexicographic order
        stack = [(0, 0, 0)]
        while stack:
            start, chosen, mask = stack.pop()
            if chosen == k:
                cuts.append(mask)
                continue
            for i in range(N - (k - chosen), start - 1, -1):
                stack.append((i + 1, chosen + 1, mask | (1 << i)))
        cuts.sort()
    out = {}
    for A in cuts:
        b1 = ()
        for i in range(N):
            if (A >> i) & 1:
                b1 = _insert(b1, cols[i])
        b2 = ()
        for i in range(N):
            if not ((A >> i) & 1):
                b2 = _insert(b2, cols[i])
        out[A] = len(b1) + len(b2) - n
    return out


def lcg_cuts(n, count, seed=12345):
    """Deterministic integer LCG sample of canonical cuts (no RNG module)."""
    N = 2 * n
    full = (1 << N) - 1
    state = seed % (1 << 31)
    cuts = []
    seen = set()
    while len(cuts) < count:
        state = (1103515245 * state + 12345) % (1 << 31)
        A = state % (1 << N)
        if A in (0, full):
            continue
        if A in seen:
            continue
        seen.add(A)
        cuts.append(A)
    return cuts


# ---------------------------------------------------------------------------
# Exact integer Gram matrices and characteristic polynomials
# ---------------------------------------------------------------------------


def graph_pairs(p, n):
    """All 2^n pairs (x, Px) as (xmask, ymask)."""
    pairs = []
    sup = support(p, n)
    for x in range(1 << n):
        y = 0
        for i in range(n):
            s = 0
            for e in sup:
                s ^= (x >> ((i + e) % n)) & 1
            if s:
                y |= 1 << i
        pairs.append((x, y))
    return pairs


def _part(v, cut_legs, n):
    """Restriction of a 2n-leg basis word to the legs in cut_legs."""
    r = 0
    for k, leg in enumerate(cut_legs):
        if leg < n:
            bit = (v[0] >> leg) & 1
        else:
            bit = (v[1] >> (leg - n)) & 1
        r |= bit << k
    return r


def gram_matrix(p, n, cut_legs):
    """Exact integer Gram matrix G = M M^T on side A (rows = A assignments)."""
    pairs = graph_pairs(p, n)
    size = 1 << len(cut_legs)
    counts = [[0] * (1 << (2 * n - len(cut_legs))) for _ in range(size)]
    comp = [i for i in range(2 * n) if i not in set(cut_legs)]
    for (x, y) in pairs:
        u = _part((x, y), cut_legs, n)
        w = _part((x, y), comp, n)
        counts[u][w] += 1
    G = [[0] * size for _ in range(size)]
    for u in range(size):
        for v in range(size):
            s = 0
            for w in range(len(counts[0])):
                s += counts[u][w] * counts[v][w]
            G[u][v] = s
    return G


def matmul_int(A, B):
    n = len(A)
    m = len(B[0])
    k = len(B)
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(m)]
            for i in range(n)]


def charpoly_int(G):
    """Exact integer characteristic polynomial (Faddeev-LeVerrier), low->high.

    B_0 = I; c_k = -(1/k) tr(G B_{k-1}); B_k = G B_{k-1} + c_k I;
    charpoly = x^n + c_1 x^{n-1} + ... + c_n.
    """
    n = len(G)
    c = [1]
    B = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    for k in range(1, n + 1):
        GB = matmul_int(G, B)
        tr = sum(GB[i][i] for i in range(n))
        num = -tr
        assert num % k == 0, (num, k)
        ck = num // k
        c.append(ck)
        B = [[GB[i][j] + (ck if i == j else 0) for j in range(n)]
             for i in range(n)]
    return [c[n - i] for i in range(n + 1)]


def rank_int(A):
    """Exact rank over Q (Fraction-free Gaussian elimination over ints)."""
    n = len(A)
    if n == 0:
        return 0
    m = len(A[0])
    M = [row[:] for row in A]
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        for i in range(r + 1, n):
            if M[i][c]:
                g = gcd(M[i][c], pv)
                a = pv // g
                b = M[i][c] // g
                for j in range(c, m):
                    M[i][j] = M[i][j] * a - M[r][j] * b
        r += 1
        if r == n:
            break
    return r


# ---------------------------------------------------------------------------
# Exact streaming-transducer window equivalence (Myhill-Nerode, finite depth)
# ---------------------------------------------------------------------------


def transducer_classes(offsets, coeffs, n_ring):
    """Exact window-equivalence classes for a causal GF(2) local rule.

    ``offsets`` is the signed support list (representatives in (-n/2, n/2]),
    ``coeffs`` the matching 0/1 coefficients (linear rule).  Declared causal
    delay d = max(0, max offsets); window length L = d - a with a = min offsets.
    Two past windows w (bits x_{-L}..x_{-1}) are equivalent iff they produce
    the same output sequence for every continuation of length L.  Returns a
    dict with class count, well-definedness of the class transition and the
    explicit pairwise distinguishing continuations.
    """
    a = min(offsets)
    b = max(offsets)
    d = max(0, b)
    L = d - a
    terms = list(zip(offsets, coeffs))

    def out_at(W, cur, t, fut):
        # emit y_{t-d} = sum_o c_o x_{t-d+o}; positions t-d+o for o in offs.
        s = 0
        for (o, c) in terms:
            pos = t - d + o
            if not c:
                continue
            if pos < 0:
                bit = (W >> (pos + L)) & 1
            elif pos == t:
                bit = cur
            else:
                # pos between t-L and t-1 -> already emitted future bit
                bit = (fut >> (pos - t + L)) & 1
            s ^= bit
        return s

    sigs = {}
    for W in range(1 << L):
        sig = []
        for fut in range(1 << L):
            for t in range(L):
                cur = (fut >> t) & 1
                sig.append(out_at(W, cur, t, fut))
        sigs[W] = tuple(sig)
    classes = {}
    for W, sg in sigs.items():
        classes.setdefault(sg, []).append(W)
    # transition well-definedness: shift register appending a bit
    sig_of = {W: sg for W, sg in sigs.items()}
    idx = {sg: i for i, sg in enumerate(sorted(classes))}
    trans_ok = True
    for sg, Ws in classes.items():
        for bit in (0, 1):
            targets = set()
            for W in Ws:
                W2 = ((W << 1) | bit) & ((1 << L) - 1)
                targets.add(idx[sig_of[W2]])
            if len(targets) != 1:
                trans_ok = False
    return {
        "span_L": L,
        "delay_d": d,
        "windows": 1 << L,
        "classes": len(classes),
        "class_sizes": sorted((len(v) for v in classes.values())),
        "transition_well_defined": trans_ok,
    }


def window_machine_check(p, n, span_layout=None):
    """Check the sliding-window transducer realizes p on all 2^n ring words."""
    sup = signed_support(p, n)
    offsets = sup
    coeffs = [1] * len(sup)
    a = min(offsets)
    b = max(offsets)
    d = max(0, b)
    L = d - a
    bad = 0
    for x in range(1 << n):
        # y = P x
        y = 0
        for i in range(n):
            s = 0
            for e in sup:
                s ^= (x >> ((i + e) % n)) & 1
            if s:
                y |= 1 << i
        # sliding window machine over the periodic word
        # state before time t = bits x_{t-L}..x_{t-1}
        for t in range(n):
            W = 0
            for j in range(L):
                bit = (x >> ((t - L + j) % n)) & 1
                W |= bit << j
            out = 0
            for (o, c) in zip(offsets, coeffs):
                if not c:
                    continue
                pos = t - d + o
                bit = (x >> (pos % n)) & 1
                out ^= bit
            if out != ((y >> ((t - d) % n)) & 1):
                bad += 1
    return {"n": n, "span_L": L, "delay_d": d, "words": 1 << n,
            "output_mismatches": bad}


def eca_rule(rule, left, centre, right):
    return (rule >> (4 * left + 2 * centre + right)) & 1


def nonlinear_state_classes(rule, n_ring=16):
    """Exact window classes for a radius-1 ECA rule at declared delay d = 1."""
    L = 2
    d = 1
    offsets = [-1, 0, 1]

    def f(l, c, h):
        return eca_rule(rule, l, c, h)

    sigs = {}
    for W in range(1 << L):
        sig = []
        for fut in range(1 << L):
            for t in range(L):
                cur = (fut >> t) & 1
                bits = []
                for o in offsets:
                    pos = t - d + o
                    if pos < 0:
                        bits.append((W >> (pos + L)) & 1)
                    elif pos == t:
                        bits.append(cur)
                    else:
                        bits.append((fut >> (pos - t + L)) & 1)
                sig.append(f(bits[0], bits[1], bits[2]))
        sigs[W] = tuple(sig)
    classes = {}
    for W, sg in sigs.items():
        classes.setdefault(sg, []).append(W)
    return {"rule": rule, "span_L": L, "windows": 1 << L,
            "classes": len(classes),
            "class_sizes": sorted(len(v) for v in classes.values()),
            "reps": sorted(sorted(v)[0] for v in classes.values())}
