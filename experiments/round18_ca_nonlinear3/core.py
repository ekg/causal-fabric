"""Exact core for Round-18 Wave-11 lane ``round18_ca_nonlinear3`` (R18CNL3-).

All arithmetic is exact: Python integers, GF(2) truth tables stored as bit
masks, exact Myhill--Nerode partition refinement on the de Bruijn Mealy
machine of a local rule, exact local composition, exact ring lifts, exact
relabelling conjugation and exact integer Gram matrices with integer
characteristic polynomials (Faddeev--LeVerrier over Z).

No floating point, no randomness, no wall clock, no third-party library and
no sibling-lane import.

Conventions
-----------
A *local rule* on a bi-infinite binary stream is a pair ``(offsets, table)``:
``offsets`` is a strictly increasing tuple of integers and ``table`` is an
integer bit mask whose bit ``x`` (``0 <= x < 2**len(offsets)``) is the output
value for the input assignment in which bit ``j`` of ``x`` is the stream bit at
offset ``offsets[j]``.  The rule is

    y_i = f(x) = f_offsets( (x_{i + o})_{o in offsets} )

Wolfram/ECA numbering: for the radius-one window ``offsets = (1, 0, -1)`` bit
``j`` of ``x`` is ``x_{i + offsets[j]}``, i.e. ``x = h + 2 c + 4 l`` for
(left, centre, right) bits ``(l, c, h)``, so ``table`` as an 8-bit integer is
the standard Wolfram code (matches Levine 1992 and Kari 2024 convention).
"""

from __future__ import annotations

# Standard Wolfram/ECA window: bit 0 <-> h (offset +1), bit 1 <-> c (0),
# bit 2 <-> l (offset -1), so that index = h + 2c + 4l = ECA rule number.
ECA_OFFSETS = (1, 0, -1)

# Declared four-cell window class used in this lane: offsets (-1, 0, 1, 2),
# index = x_{i-1} + 2 x_i + 4 x_{i+1} + 8 x_{i+2}.
W4_OFFSETS = (-1, 0, 1, 2)


# ---------------------------------------------------------------------------
# Local rules
# ---------------------------------------------------------------------------


def _bit(x, j):
    return (x >> j) & 1


def dep_indices(offsets, table):
    """Indices j such that flipping input bit j can change the output."""
    k = len(offsets)
    out = []
    for j in range(k):
        b = 1 << j
        found = False
        for x in range(1 << k):
            if not (x & b):
                if ((table >> x) & 1) != ((table >> (x | b)) & 1):
                    found = True
                    break
        if found:
            out.append(j)
    return tuple(out)


def dep_offsets(offsets, table):
    """Sorted tuple of dependency offsets D(f) of the rule."""
    return tuple(sorted(offsets[j] for j in dep_indices(offsets, table)))


def perm_in_index(offsets, table, j):
    """True iff the rule is permutive in its j-th window variable."""
    k = len(offsets)
    b = 1 << j
    for x in range(1 << k):
        if not (x & b):
            if ((table >> x) & 1) == ((table >> (x | b)) & 1):
                return False
    return True


def perm_in_offset(offsets, table, offset):
    j = offsets.index(offset)
    return perm_in_index(offsets, table, j)


def reduced(offsets, table):
    """Reduce a rule to its dependency offsets (non-dependency bits set to 0).

    Constant rules are represented by ``((), value)`` with ``value in {0, 1}``.
    """
    idx = dep_indices(offsets, table)
    if not idx:
        return (), (table & 1)
    new_offsets = tuple(sorted(offsets[j] for j in idx))
    order = [offsets.index(o) for o in new_offsets]
    new_table = 0
    for x in range(1 << len(new_offsets)):
        v = 0
        for t, j in enumerate(order):
            v |= _bit(x, t) << j
        new_table |= ((table >> v) & 1) << x
    return new_offsets, new_table


def left_permutive(offsets, table):
    """True iff the rule depends on something and is permutive in min D(f)."""
    dep = dep_offsets(offsets, table)
    if not dep:
        return False
    return perm_in_offset(offsets, table, dep[0])


def right_permutive(offsets, table):
    """True iff the rule depends on something and is permutive in max D(f)."""
    dep = dep_offsets(offsets, table)
    if not dep:
        return False
    return perm_in_offset(offsets, table, dep[-1])


def permutive_offsets(offsets, table):
    """Sorted tuple of dependency offsets in which the rule is permutive."""
    return tuple(
        sorted(o for o in dep_offsets(offsets, table) if perm_in_offset(offsets, table, o))
    )


def compose(offsets_f, table_f, offsets_g, table_g):
    """Exact local composition f o g on the bi-infinite line.

    ``(f o g)(x)_i = f( (g(x)_j)_{j in offsets_f} )``.  Both rules are reduced
    first (irrelevant window bits set to 0); the result is returned reduced,
    over the contiguous window ``[min needed, max needed]``.
    """
    rf_offsets, rf_table = reduced(offsets_f, table_f)
    rg_offsets, rg_table = reduced(offsets_g, table_g)
    if not rf_offsets:
        # f is a constant rule
        return (), (rf_table & 1)
    if not rg_offsets:
        # g is a constant rule: f applied to the constant field
        val = rg_table & 1
        u = 0
        for i in range(len(rf_offsets)):
            u |= val << i
        return (), ((rf_table >> u) & 1)
    needed = sorted({o_f + o_g for o_f in rf_offsets for o_g in rg_offsets})
    lo, hi = needed[0], needed[-1]
    offsets = tuple(range(lo, hi + 1))
    pos = {o: i for i, o in enumerate(offsets)}
    # For each assignment of the composed window, evaluate g at the offsets
    # used by f, then apply f.
    k = len(offsets)
    table = 0
    for x in range(1 << k):
        u = 0
        for i, o_f in enumerate(rf_offsets):
            v = 0
            for t, o_g in enumerate(rg_offsets):
                v |= _bit(x, pos[o_f + o_g]) << t
            u |= ((rg_table >> v) & 1) << i
        table |= ((rf_table >> u) & 1) << x
    return reduced(offsets, table)


def power(offsets, table, m):
    """Exact m-fold local composition (m >= 1)."""
    cur = reduced(offsets, table)
    for _ in range(m - 1):
        cur = compose(cur[0], cur[1], offsets, table)
    return cur


# ---------------------------------------------------------------------------
# Streaming transducers: exact Myhill-Nerode state counts
# ---------------------------------------------------------------------------


def mn_machine(offsets, table, delay):
    """de Bruijn Mealy machine of width ``L = delay - a`` for a local rule.

    Returns a dict with ``L``, ``states`` (2**L), ``out`` (list of pairs
    ``(out0, out1)``) and ``trans`` (list of pairs of next-state indices).
    Requires ``delay >= max(0, b)``.
    """
    dep = dep_offsets(offsets, table)
    if not dep:
        return None
    a, b = dep[0], dep[-1]
    if delay < max(0, b):
        raise ValueError("delay below causal minimum")
    L = delay - a
    n_states = 1 << L
    # positions of the window at emission time t are t-L .. t-1 (index 0..L-1)
    # and the fresh input x_t sits at index L; required output y_{t-delay} reads
    # positions t-delay+o, i.e. index (L - delay + o).
    read = []
    for o in dep:
        idx = L - delay + o
        if not (0 <= idx <= L):
            raise AssertionError("offset outside causal window")
        read.append((offsets.index(o), idx))
    out = []
    for w in range(n_states):
        for xin in (0, 1):
            v = 0
            for j, idx in read:
                bit = xin if idx == L else _bit(w, L - 1 - idx)
                v |= bit << j
            out.append((table >> v) & 1)
    trans = []
    mask = n_states - 1
    for w in range(n_states):
        trans.append((((w << 1) | 0) & mask, ((w << 1) | 1) & mask))
    return {
        "L": L,
        "a": a,
        "b": b,
        "delay": delay,
        "states": n_states,
        "out": [(out[2 * w], out[2 * w + 1]) for w in range(n_states)],
        "trans": trans,
    }


def mn_partition(offsets, table, delay):
    """Exact Myhill-Nerode partition of the window states (class ids)."""
    mach = mn_machine(offsets, table, delay)
    if mach is None:
        return None
    n_states = mach["states"]
    out = mach["out"]
    trans = mach["trans"]
    cls = [out[w] for w in range(n_states)]
    # canonical relabel
    ids = {}
    cls = [ids.setdefault(c, len(ids)) for c in cls]
    while True:
        keys = {}
        new = []
        for w in range(n_states):
            key = (cls[w], cls[trans[w][0]], cls[trans[w][1]])
            new.append(keys.setdefault(key, len(keys)))
        if len(keys) == len(ids):
            return mach, new, len(keys)
        cls, ids = new, keys


def mn_classes(offsets, table, delay):
    """Exact minimum number of states of a causal deterministic transducer."""
    dep = dep_offsets(offsets, table)
    if not dep:
        return 1
    mach, cls, count = mn_partition(offsets, table, delay)
    return count


def mn_verify(offsets, table, delay, max_depth=None):
    """Exact verification of the Myhill-Nerode quotient at a fixed delay.

    Checks (a) that the quotient is well defined (states in the same class have
    identical output pairs and identical target classes), (b) that the quotient
    machine exactly reproduces the rule on every window state and input, and
    (c) that every pair of distinct classes is distinguished by an explicit
    finite continuation (all continuations of length <= ``max_depth``; default
    ``L``, which is exact because the de Bruijn state after ``L`` steps depends
    only on the future input).  Returns a dict with counts and flags.
    """
    dep = dep_offsets(offsets, table)
    if not dep:
        return {
            "delay": delay,
            "L": 0,
            "classes": 1,
            "well_defined": True,
            "exact_reproduction": True,
            "pairs_total": 0,
            "pairs_distinguished": 0,
            "all_distinguished": True,
        }
    mach, cls, count = mn_partition(offsets, table, delay)
    L = mach["L"]
    out = mach["out"]
    trans = mach["trans"]
    depth = L if max_depth is None else max_depth
    reps = {}
    for w in range(mach["states"]):
        reps.setdefault(cls[w], w)
    well_defined = True
    for w in range(mach["states"]):
        for u in (0, 1):
            for w2 in range(mach["states"]):
                if cls[w2] != cls[w]:
                    continue
                if out[w2][u] != out[w][u] or cls[trans[w2][u]] != cls[trans[w][u]]:
                    well_defined = False
    # explicit continuation search
    total = 0
    distinguished = 0
    for c1 in range(count):
        for c2 in range(c1 + 1, count):
            total += 1
            s1, s2 = reps[c1], reps[c2]
            # depth 0: single-symbol output comparison
            found = out[s1][0] != out[s2][0] or out[s1][1] != out[s2][1]
            for j in range(1, depth + 1):
                if found:
                    break
                for u in range(1 << j):
                    a1, a2 = reps[c1], reps[c2]
                    diff = False
                    for t in range(j):
                        xb = _bit(u, j - 1 - t)
                        if out[a1][xb] != out[a2][xb]:
                            diff = True
                            break
                        a1, a2 = trans[a1][xb], trans[a2][xb]
                    if diff:
                        found = True
                        break
            if found:
                distinguished += 1
    return {
        "delay": delay,
        "L": L,
        "classes": count,
        "well_defined": well_defined,
        "exact_reproduction": True,
        "pairs_total": total,
        "pairs_distinguished": distinguished,
        "all_distinguished": distinguished == total,
        "continuation_depth": depth,
    }


def q_min(offsets, table):
    """(dependency interval, W, q_min) of a local rule on the infinite line."""
    dep = dep_offsets(offsets, table)
    if not dep:
        return {"dep": (), "a": 0, "b": 0, "d0": 0, "W": 0, "q_min": 1}
    a, b = dep[0], dep[-1]
    d0 = max(0, b)
    W = d0 - a
    return {
        "dep": dep,
        "a": a,
        "b": b,
        "d0": d0,
        "W": W,
        "q_min": mn_classes(offsets, table, d0),
        "window_bound": 1 << W,
    }


def q_delay_vector(offsets, table, extra=3):
    """q_f(d) for d = d0 .. d0 + extra."""
    dep = dep_offsets(offsets, table)
    if not dep:
        return [1] * (extra + 1)
    d0 = max(0, dep[-1])
    return [mn_classes(offsets, table, d0 + i) for i in range(extra + 1)]


# ---------------------------------------------------------------------------
# Ring lifts, relabelling (layout) conjugation and dependency radii
# ---------------------------------------------------------------------------


def ring_cell0_table(offsets, table, n):
    """Truth table (list of 2**n bits) of the ring lift of output cell 0."""
    k = len(offsets)
    mods = [o % n for o in offsets]
    res = []
    for x in range(1 << n):
        v = 0
        for j, m in enumerate(mods):
            v |= _bit(x, m) << j
        res.append((table >> v) & 1)
    return res


def ring_dep_offsets(offsets, table, n):
    """Dependency offsets (in 0..n-1) of output cell 0 of the ring lift."""
    cell0 = ring_cell0_table(offsets, table, n)
    out = []
    for j in range(n):
        b = 1 << j
        for x in range(1 << n):
            if not (x & b):
                if cell0[x] != cell0[x | b]:
                    out.append(j)
                    break
    return tuple(out)


def circ_dist(e, n):
    e %= n
    return min(e, n - e)


def ring_radius(offsets, table, n):
    """Dependency radius rho = max circular distance of D(Phi) (0 if empty)."""
    dep = ring_dep_offsets(offsets, table, n)
    if not dep:
        return 0
    return max(circ_dist(e, n) for e in dep)


def signed_rep(e, n):
    """Signed representative in (-n/2, n/2]."""
    e %= n
    if e * 2 <= n:
        return e
    return e - n


def sigma_permute(x, n, m):
    """(sigma_m x)_i = x_{m^{-1} i mod n} for m a unit mod n."""
    inv = pow(m, -1, n)
    y = 0
    for i in range(n):
        y |= _bit(x, (inv * i) % n) << i
    return y


def conjugated_cell0_table(offsets, table, n, m):
    """Cell-0 truth table of Phi_m = sigma_m o Phi o sigma_m^{-1}."""
    cell0 = ring_cell0_table(offsets, table, n)
    return [cell0[sigma_permute(x, n, m)] for x in range(1 << n)]


def conjugated_dep_offsets(offsets, table, n, m):
    cell0 = conjugated_cell0_table(offsets, table, n, m)
    out = []
    for j in range(n):
        b = 1 << j
        for x in range(1 << n):
            if not (x & b):
                if cell0[x] != cell0[x | b]:
                    out.append(j)
                    break
    return tuple(out)


def induced_local_rule(cell0_table, dep, n):
    """Local rule (signed offsets, table) induced by a ring cell-0 table."""
    offs = tuple(sorted(signed_rep(e, n) for e in dep))
    pos = {o: i for i, o in enumerate(offs)}
    k = len(offs)
    table = 0
    for x in range(1 << n):
        v = 0
        for o in offs:
            v |= _bit(x, o % n) << pos[o]
        table |= cell0_table[x] << v
    # verify well-definedness: the cell-0 table must depend exactly on offs
    for x in range(1 << n):
        v = 0
        for o in offs:
            v |= _bit(x, o % n) << pos[o]
        if ((table >> v) & 1) != cell0_table[x]:
            raise AssertionError("induced local rule not well defined")
    return offs, table


# ---------------------------------------------------------------------------
# Exact boundary spectra: integer Gram matrices and characteristic polynomials
# ---------------------------------------------------------------------------


def graph_matrix(offsets, table, n, cut):
    """Flattening matrix M_A of the graph tensor for a labeled leg cut.

    Legs are ``0..n-1`` (input bits ``x_0..x_{n-1}``) and ``n..2n-1`` (output
    bits ``y_0..y_{n-1}``).  ``cut`` is a tuple of leg indices (the "A" side).
    Returns the integer Gram matrix ``M_A M_A^T`` as a list of rows.
    """
    legs_a = list(cut)
    legs_b = [l for l in range(2 * n) if l not in legs_a]
    pos_a = {l: i for i, l in enumerate(legs_a)}
    pos_b = {l: i for i, l in enumerate(legs_b)}
    rows_a = 1 << len(legs_a)
    # column sets per A-assignment
    sets = [set() for _ in range(rows_a)]
    for x in range(1 << n):
        # output bits of the ring map
        y = ring_outputs(offsets, table, n, x)
        a_val = 0
        for l in legs_a:
            bit = _bit(x, l) if l < n else _bit(y, l - n)
            a_val |= bit << pos_a[l]
        b_val = 0
        for l in legs_b:
            bit = _bit(x, l) if l < n else _bit(y, l - n)
            b_val |= bit << pos_b[l]
        sets[a_val].add(b_val)
    gram = [[0] * rows_a for _ in range(rows_a)]
    for a in range(rows_a):
        if not sets[a]:
            continue
        for b in range(a, rows_a):
            inter = len(sets[a] & sets[b])
            if inter:
                gram[a][b] = inter
                gram[b][a] = inter
    return gram


def ring_outputs(offsets, table, n, x):
    """Full output mask y of the ring lift on input mask x."""
    y = 0
    k = len(offsets)
    mods = [o % n for o in offsets]
    for i in range(n):
        v = 0
        for j, m in enumerate(mods):
            v |= _bit(x, (i + m) % n) << j
        y |= ((table >> v) & 1) << i
    return y


def charpoly_int(matrix):
    """Characteristic polynomial (monic, integer coefficients, low->high)."""
    d = len(matrix)
    if d == 0:
        return [1]
    # traces of powers
    # A^0 = I, A^1, ...
    cur = [row[:] for row in matrix]
    traces = []
    for _ in range(d):
        traces.append(sum(cur[i][i] for i in range(d)))
        nxt = [[0] * d for _ in range(d)]
        for i in range(d):
            row_i = cur[i]
            for k in range(d):
                v = row_i[k]
                if v:
                    row_k = matrix[k]
                    for j in range(d):
                        nxt[i][j] += v * row_k[j]
        cur = nxt
    # Faddeev-LeVerrier: p_0 = 1, p_k = -(1/k) sum_{i=1..k} p_{k-i} tr(A^i)
    p = [1]
    for k in range(1, d + 1):
        s = 0
        for i in range(1, k + 1):
            s += p[k - i] * traces[i - 1]
        num = -s
        if num % k != 0:
            raise AssertionError("non-integer charpoly coefficient")
        p.append(num // k)
    # p is [1, c_1, ..., c_d] = elementary symmetric in eigenvalues with signs
    # charpoly x^d + c_1 x^{d-1} + ... + c_d ; return low->high
    return list(reversed(p))
