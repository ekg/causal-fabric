"""Exact core for lane ``round18_ca_nonlinear4`` (R18CNL4-).

All central arithmetic is exact Python integer / bit-mask arithmetic.  No
floats, no randomness, no wall clock, no third-party import, no sibling-lane
import.  Everything here is lane-local.

Conventions (declared in notes.md sections 1-2 and results.json conventions):

* A *binary local rule* on the bi-infinite line is a pair ``(a, b, tt)`` where
  ``a <= b`` are integer offsets, ``W = b - a`` is the window width and ``tt``
  is the truth table of a Boolean function ``f : {0,1}^{W+1} -> {0,1}``,
  indexed by the integer whose most significant bit is the value of the
  rule argument at offset ``a`` (variable ``z_0``) and least significant bit
  the value at offset ``b`` (variable ``z_W``).
* Causal streaming transducer model T4 with declared delay ``d >= max(0,b)``:
  after the machine has read the input up to index ``N`` it has emitted all
  outputs ``y_t`` with ``t + d <= N``; the information needed about the past
  is exactly the ``L = d - a`` bits ``x_{N-L+1..N}``.  The canonical
  (sliding-window) machine is the de Bruijn Mealy machine with state space
  ``{0,1}^L``, state ``w = (w_0,...,w_{L-1})`` (oldest first), transition
  ``delta(w, v) = (w_1,...,w_{L-1}, v)`` on the fresh bit ``v`` and output
  ``lambda(w, v) = f(z)`` where ``z_j = w_j`` for ``j < L`` and
  ``z_L = v`` when ``L = W`` (i.e. ``b >= 0``); when ``L > W`` (strictly past
  window, ``b < 0``) the window only uses state bits ``z_j = w_j``.
  ``q_f(d)`` is the exact number of Myhill-Nerode classes of this Mealy
  machine (equivalence: equal output sequences for every future input), and
  ``q_min(f) = q_f(d0)`` with ``d0 = max(0, b)``.
* A rule is *reduced* when ``D(f)`` (the set of offsets that the rule
  genuinely depends on) satisfies ``0 = min D`` and ``W = max D``; every
  verification below is on reduced rules.
"""

from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from itertools import product

# ---------------------------------------------------------------------------
# truth tables
# ---------------------------------------------------------------------------


def rule_from_fn(W, fn):
    """Truth table over W+1 arguments (z_0 = MSB) from a Python predicate."""
    m = W + 1
    tt = []
    for idx in range(1 << m):
        args = [(idx >> (m - 1 - j)) & 1 for j in range(m)]
        tt.append(fn(*args) & 1)
    return tuple(tt)


def tt_eval(W, tt, z):
    idx = 0
    for j in range(W + 1):
        idx = (idx << 1) | (z[j] & 1)
    return tt[idx]


def dependency_set(W, tt):
    """Sorted list of genuine variable indices of tt (offsets 0..W)."""
    m = W + 1
    D = []
    for j in range(m):
        genuine = False
        for idx in range(1 << m):
            args = [(idx >> (m - 1 - jj)) & 1 for jj in range(m)]
            a0 = list(args)
            a0[j] = 0
            a1 = list(args)
            a1[j] = 1
            if tt_eval(W, tt, a0) != tt_eval(W, tt, a1):
                genuine = True
                break
        if genuine:
            D.append(j)
    return D


def is_permutive_in(W, tt, j):
    """True iff f is bijective in variable z_j for every setting of the rest."""
    m = W + 1
    for idx in range(1 << m):
        args = [(idx >> (m - 1 - jj)) & 1 for jj in range(m)]
        if args[j] != 0:
            continue
        a0 = list(args)
        a0[j] = 0
        a1 = list(args)
        a1[j] = 1
        if tt_eval(W, tt, a0) == tt_eval(W, tt, a1):
            return False
    return True


def compose(W1, tt1, W2, tt2):
    """Infinite-line composition f o g of rules on windows [0,W1] and [0,W2].

    Returns the truth table of f o g on the window [0, W1+W2].
    """
    W = W1 + W2
    out = []
    for idx in range(1 << (W + 1)):
        x = [(idx >> (W - j)) & 1 for j in range(W + 1)]

        def gval(j):
            sub = x[j:j + W2 + 1]
            i = 0
            for v in sub:
                i = (i << 1) | v
            return tt2[i]

        y = [gval(j) for j in range(W1 + 1)]
        i = 0
        for v in y:
            i = (i << 1) | v
        out.append(tt1[i])
    return tuple(out)


# ---------------------------------------------------------------------------
# exact Mealy minimization (the definition of q_f(d))
# ---------------------------------------------------------------------------


def machine_params(a, b):
    """(d0, L, W) for a reduced rule on offsets [a,b]."""
    W = b - a
    d0 = max(0, b)
    L = d0 - a
    if L < W:
        raise ValueError("L = d0 - a must satisfy L >= W")
    return d0, L, W


def mealy_q(a, b, tt):
    """Exact Myhill-Nerode state count q_min of (a,b,tt) with exact labels."""
    d0, L, W = machine_params(a, b)
    if L == 0:
        return 1, [0]

    n = 1 << L

    def bits(w):
        return [(w >> (L - 1 - j)) & 1 for j in range(L)]

    def out(w, v):
        bs = bits(w)
        if L == W:
            z = bs + [v]
        else:
            z = bs[:W + 1]
        return tt_eval(W, tt, z)

    def trans(w, v):
        return ((w << 1) | v) & (n - 1)

    cls = [(out(w, 0), out(w, 1)) for w in range(n)]
    for _ in range(n + 2):
        sigs = [(cls[w], cls[trans(w, 0)], cls[trans(w, 1)]) for w in range(n)]
        uniq = {}
        new = []
        for s in sigs:
            if s not in uniq:
                uniq[s] = len(uniq)
            new.append(uniq[s])
        if new == cls:
            break
        cls = new
    return len(set(cls)), cls


# ---------------------------------------------------------------------------
# suffix-profile formula (Theorem R18CNL4-02), an independent computation
# ---------------------------------------------------------------------------


def profile_signature(a, b, tt, w):
    """Exact suffix-profile signature of state w (L bits, oldest first)."""
    d0, L, W = machine_params(a, b)
    bits_w = [(w >> (L - 1 - j)) & 1 for j in range(L)]
    sig = []
    # s < L-W : window lies entirely inside the state -> single bit condition
    for s in range(0, L - W):
        sig.append(("bit", tt_eval(W, tt, bits_w[s:s + W + 1])))
    # s = L-r for r = min(W, L) down to 1 : truncated cofactor profile
    r_hi = min(W, L)
    for r in range(r_hi, 0, -1):
        alpha = bits_w[L - r:]
        ulen = W + 1 - r
        tbl = []
        for ui in range(1 << ulen):
            u = [(ui >> (ulen - 1 - j)) & 1 for j in range(ulen)]
            tbl.append(tt_eval(W, tt, alpha + u))
        sig.append(("prof", tuple(tbl)))
    return tuple(sig)


def profile_q(a, b, tt):
    """q_min computed from suffix-profile signatures (no refinement)."""
    d0, L, W = machine_params(a, b)
    if L == 0:
        return 1, []
    sigs = {}
    labels = []
    for w in range(1 << L):
        s = profile_signature(a, b, tt, w)
        if s not in sigs:
            sigs[s] = len(sigs)
        labels.append(sigs[s])
    return len(sigs), labels


# ---------------------------------------------------------------------------
# symmetric (weight-based) rules: class-graph path formula (Theorem R18CNL4-03)
# ---------------------------------------------------------------------------


def symmetric_tt(W, F):
    """Truth table of the symmetric rule with weight sequence F (length W+2)."""
    m = W + 1
    out = []
    for idx in range(1 << m):
        args = [(idx >> (m - 1 - j)) & 1 for j in range(m)]
        out.append(F[sum(args)] & 1)
    return tuple(out)


def weight_sequence(W, tt):
    """Weight sequence F(k) = f(z) for any z with sum z = k (checks symmetry)."""
    m = W + 1
    F = [None] * (m + 1)
    for idx in range(1 << m):
        args = [(idx >> (m - 1 - j)) & 1 for j in range(m)]
        k = sum(args)
        v = tt[idx]
        if F[k] is None:
            F[k] = v
        elif F[k] != v:
            return None
    return F


def sym_class_levels(W, F):
    """Level classes for a symmetric rule on window [0,W] (L = W).

    Level r (1..W) classes the suffix weight k in 0..r by the truncated
    cofactor profile k' -> (F(k'+j))_{j=0..W+1-r}.
    """
    levels = []
    for r in range(1, W + 1):
        J = W + 1 - r
        rep = {}
        lab = []
        for k in range(r + 1):
            tail = tuple(F[k + j] for j in range(J + 1))
            if tail not in rep:
                rep[tail] = len(rep)
            lab.append(rep[tail])
        levels.append(lab)
    return levels


def sym_path_count(W, F):
    """Number of directed class-graph paths (exact q_min for symmetric rules)."""
    levels = sym_class_levels(W, F)
    cur = {eta: 1 for eta in range(max(levels[0]) + 1)}
    for r in range(2, W + 1):
        lp, lc = levels[r - 2], levels[r - 1]
        edges = set()
        for kp in range(r):
            for k in (kp, kp + 1):
                if k <= r:
                    edges.add((lp[kp], lc[k]))
        nxt = {}
        for e0, e1 in edges:
            nxt[e1] = nxt.get(e1, 0) + cur.get(e0, 0)
        cur = nxt
    return sum(cur.values())


def has_three_consecutive_equal(F):
    for i in range(len(F) - 2):
        if F[i] == F[i + 1] == F[i + 2]:
            return True
    return False


# ---------------------------------------------------------------------------
# threshold rules (Theorem R18CNL4-05)
# ---------------------------------------------------------------------------


def threshold_F(W, theta):
    m = W + 1
    return [1 if k >= theta else 0 for k in range(m + 1)]


def binom(n, k):
    if k < 0 or k > n:
        return 0
    num = 1
    den = 1
    for i in range(k):
        num *= n - i
        den *= i + 1
    return num // den


def threshold_closed(W, theta):
    """C(W,theta-2) + C(W,theta-1) + C(W,theta) with C(W,k)=0 off-range."""
    return binom(W, theta - 2) + binom(W, theta - 1) + binom(W, theta)


def threshold_s_decomposition(W, theta):
    """Exact absorbing-class decomposition (N_exact, N_Lexit, N_Hexit)."""
    def t(r):
        return theta - W - 1 + r

    e = {}
    for k in (0, 1):
        if max(t(1), 0) <= k <= theta - 1:
            e[k] = e.get(k, 0) + 1
    Nl = 0
    Nh = 0
    for r in range(1, W):
        Nl += e.get(t(r), 0)
        Nh += e.get(theta - 1, 0)
        ne = {}
        for k, c in e.items():
            for k2 in (k, k + 1):
                if max(t(r + 1), 0) <= k2 <= min(theta - 1, r + 1):
                    ne[k2] = ne.get(k2, 0) + c
        e = ne
    Nex = sum(e.values())
    return Nex, Nl, Nh


# ---------------------------------------------------------------------------
# class-A rules: f = z_W xor psi(z_0..z_{W-1})  (Theorem R18CNL4-06)
# ---------------------------------------------------------------------------


def class_a_tt(W, psi):
    """Truth table of z_W xor psi(z_0..z_{W-1}) from psi on W variables."""
    m = W + 1
    out = []
    for idx in range(1 << m):
        args = [(idx >> (m - 1 - j)) & 1 for j in range(m)]
        pref = args[:W]
        pi = 0
        for v in pref:
            pi = (pi << 1) | v
        out.append((args[W] ^ psi[pi]) & 1)
    return tuple(out)


def single_point_psi(W, pattern):
    """psi = indicator of the single point ``pattern`` in {0,1}^W."""
    n = 1 << W
    return tuple(1 if i == pattern else 0 for i in range(n))


def and_shift_tt(W):
    """f = z_W xor z_0 z_1 ... z_{W-1}."""
    return class_a_tt(W, single_point_psi(W, (1 << W) - 1))


def or_shift_tt(W):
    """f = z_W xor prod_{j<W} (1 - z_j)."""
    return class_a_tt(W, single_point_psi(W, 0))


def polarity_shift_tt(W, pattern):
    """f = z_W xor [z_0..z_{W-1} = pattern bits]."""
    return class_a_tt(W, single_point_psi(W, pattern))


# ---------------------------------------------------------------------------
# integer helpers
# ---------------------------------------------------------------------------


def fibonacci(n):
    """F_1 = F_2 = 1, F_n = F_{n-1} + F_{n-2}; returns list F_1..F_n."""
    if n <= 0:
        return []
    out = [1, 1]
    while len(out) < max(n, 2):
        out.append(out[-1] + out[-2])
    return out[:n]


def exact_ratio_str(num, den):
    r = Fraction(num, den)
    return "%d/%d" % (r.numerator, r.denominator)


@lru_cache(maxsize=None)
def binary_strings_no_three_equal(n):
    """Exact count of binary strings of length n with no 3 consecutive equal."""
    if n <= 0:
        return 1
    # DP over (last bit, current run length in {1,2}) counting length-n strings
    cur = {(0, 1): 1, (1, 1): 1}
    for _ in range(1, n):
        nxt = {}
        for (b, run), c in cur.items():
            if run < 2:
                nxt[(b, run + 1)] = nxt.get((b, run + 1), 0) + c
            nxt[(1 - b, 1)] = nxt.get((1 - b, 1), 0) + c
        cur = nxt
    return sum(cur.values())
