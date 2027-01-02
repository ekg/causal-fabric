#!/usr/bin/env python3
"""
W7-J deterministic lab: local-view protocol complexes for asynchronous computability.

Stdlib only (fractions, itertools). Exact rational linear algebra for simplicial
homology; exhaustive finite enumeration of colour-preserving carried maps for
small protocol complexes.

Primary-source definitions used:
  * chromatic simplicial complexes, tasks (I, O, Delta), protocols (I, P, Xi),
    decision maps: Herlihy-Kozlov-Rajsbaum, *Distributed Computing through
    Combinatorial Topology* (2013), Defs. 8.2.1, 8.4.1, 8.4.2, pp. 211, 221-222.
  * standard chromatic subdivision Ch: ibid., Def. 3.6.3, pp. 93-94.
  * Asynchronous Computability Theorem: Herlihy-Shavit, JACM 46(6) (1999),
    Theorem 3.1, p. 875; book Theorem 11.2.1, p. 291.

What the script verifies (all exact, deterministic):
  1. Chromatic subdivision of a 2-simplex: f-vector (12, 24, 13), contractible.
  2. Chromatic subdivision of the 2-process binary-consensus input 4-cycle:
     f-vector (12, 12), connected, Betti (1, 1); output complex disconnected.
     Exhaustive search over all 16 vertexwise-carrier-preserving colour maps:
     0 are carried/simplicial.
  3. Positive control, same input complex and same one-round protocol complex:
     quasi-consensus (an extra allowed mixed output edge) has 3 carried maps
     out of the same 16 candidates.
  4. Three-process 2-set agreement on the fixed input 2-simplex with distinct
     inputs (0,1,2): output complex O_T has f-vector (9, 27, 21) and Betti
     (1, 1, 3).  The boundary loop gamma = P0-Q1-R2-P0 is a 1-cycle that is
     not a 1-boundary.  Every one of the 1728 vertexwise-carrier-preserving
     colour maps Ch(T) -> O_T fails on at least one triangle (Sperner).
  5. Two-round subdivision preserves the Betti numbers on both test complexes
     (C4 -> (1,1); T -> (1,0,0)).
"""

from fractions import Fraction
from itertools import combinations, product
import sys


# ---------------------------------------------------------------------------
# Simplicial complex utilities (abstract complexes, closed under faces)
# ---------------------------------------------------------------------------

def faces_of(simplex):
    """All non-empty faces of a simplex (a sorted tuple of vertices)."""
    s = tuple(sorted(simplex))
    return [tuple(sorted(c)) for k in range(1, len(s) + 1)
            for c in combinations(s, k)]


def closure(simplices):
    """Downward closure (includes all non-empty faces)."""
    out = set()
    for s in simplices:
        for f in faces_of(s):
            out.add(f)
    return out


def maximal_simplices(K):
    """Maximal simplices of a closed complex K."""
    K = set(K)
    return sorted([s for s in K
                   if not any(set(s) < set(t) for t in K)])


def vertex_set(K):
    return sorted({v for s in K for v in s})


def color_of(v):
    """Protocol-complex vertices are (colour, data) pairs; output vertices are
    (process, value) pairs.  In both cases the colour/process is element 0."""
    return v[0]


# ---------------------------------------------------------------------------
# Standard chromatic subdivision (book Def. 3.6.3)
# ---------------------------------------------------------------------------

def chromatic_subdivision(max_simplices):
    """Return the closed abstract complex Ch K.

    Input vertices must be tuples whose first coordinate is the colour.
    A vertex of Ch K is (colour, tau) where tau is a non-empty face of a
    simplex of K containing that colour.  A set S of such vertices with
    distinct colours is a simplex of Ch K iff
      (i) the tau's are totally ordered by inclusion;
      (ii) for any (c, tau), (d, sigma) in S with c in colours(sigma),
           the face attached to colour c in S is contained in sigma.
    """
    K = closure(max_simplices)
    maxK = maximal_simplices(K)
    ch = set()
    for f in maxK:
        local = []
        for sub in faces_of(f):
            for v in sub:
                local.append((color_of(v), sub))
        # all subsets with distinct colours
        for k in range(1, len(local) + 1):
            for subv in combinations(local, k):
                cols = [c for c, _ in subv]
                if len(set(cols)) < k:
                    continue
                taus = [tau for _, tau in subv]
                ok = True
                for a in range(len(taus)):
                    for b in range(a + 1, len(taus)):
                        if not (set(taus[a]) <= set(taus[b]) or
                                set(taus[b]) <= set(taus[a])):
                            ok = False
                            break
                    if not ok:
                        break
                if not ok:
                    continue
                cmap = {c: tau for c, tau in subv}
                for c, tau in subv:
                    tau_cols = [color_of(v) for v in tau]
                    for d in cols:
                        if d in tau_cols and not set(cmap[d]) <= set(tau):
                            ok = False
                            break
                    if not ok:
                        break
                if ok:
                    ch.add(tuple(sorted(subv)))
    return closure(ch)


def carrier_face(simplex_of_ch, I_closure):
    """Minimal face of the input complex I containing the union of the tau's."""
    union = set()
    for c, tau in simplex_of_ch:
        union.update(tau)
    union = tuple(sorted(union))
    candidates = [f for f in I_closure if set(union) <= set(f)]
    if not candidates:
        raise ValueError("no carrier face for %r" % (simplex_of_ch,))
    candidates.sort(key=len)
    return candidates[0]


# ---------------------------------------------------------------------------
# Exact rational homology
# ---------------------------------------------------------------------------

def _rank_fraction(rows, ncols):
    """Rank over Q of a matrix given as list of rows of Fractions."""
    if not rows or ncols == 0:
        return 0
    m = [row[:] for row in rows]
    nrows = len(m)
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, nrows):
            if m[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        m[r], m[piv] = m[piv], m[r]
        pv = m[r][c]
        m[r] = [x / pv for x in m[r]]
        for i in range(nrows):
            if i != r and m[i][c] != 0:
                fac = m[i][c]
                m[i] = [a - fac * b for a, b in zip(m[i], m[r])]
        r += 1
        if r == nrows:
            break
    return r


def dims_dict(K):
    dims = {}
    for s in K:
        dims.setdefault(len(s) - 1, []).append(s)
    for d in dims:
        dims[d] = sorted(dims[d])
    return dims


def boundary_matrix(K, d):
    """Matrix of the boundary map C_{d+1}(K) -> C_d(K).
    Rows are indexed by sorted d-simplices, columns by sorted (d+1)-simplices."""
    dims = dims_dict(K)
    sd = dims.get(d, [])
    sd1 = dims.get(d + 1, [])
    idx = {s: i for i, s in enumerate(sd)}
    mat = [[Fraction(0) for _ in sd1] for _ in sd]
    for j, t in enumerate(sd1):
        for k in range(len(t)):
            face = t[:k] + t[k + 1:]
            sign = -1 if k % 2 else 1
            mat[idx[face]][j] = Fraction(sign)
    return mat, len(sd), len(sd1), sd, sd1


def betti_numbers(K):
    dims = dims_dict(K)
    maxd = max(dims) if dims else -1
    ranks = {}
    for d in range(0, maxd + 1):
        if d == maxd or not dims.get(d + 1):
            ranks[d] = 0
        else:
            mat, nr, nc, _, _ = boundary_matrix(K, d)
            ranks[d] = _rank_fraction(mat, nc)
    b = {}
    for d in range(0, maxd + 1):
        nd = len(dims.get(d, []))
        b[d] = nd - ranks[d] - (ranks[d - 1] if d >= 1 else 0)
    f = {d: len(dims.get(d, [])) for d in range(0, maxd + 1)}
    return b, f


def solve_exact(A, b):
    """Solve A x = b over Q.  Returns (consistent, solution_or_None)."""
    m = len(A)
    n = len(A[0]) if m else 0
    aug = [A[i][:] + [b[i]] for i in range(m)]
    r = 0
    pivcols = []
    for c in range(n):
        piv = None
        for i in range(r, m):
            if aug[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        aug[r], aug[piv] = aug[piv], aug[r]
        pv = aug[r][c]
        aug[r] = [x / pv for x in aug[r]]
        for i in range(m):
            if i != r and aug[i][c] != 0:
                fac = aug[i][c]
                aug[i] = [a - fac * bb for a, bb in zip(aug[i], aug[r])]
        pivcols.append(c)
        r += 1
        if r == m:
            break
    for i in range(r, m):
        if all(aug[i][c] == 0 for c in range(n)) and aug[i][n] != 0:
            return False, None
    x = [Fraction(0) for _ in range(n)]
    for i, c in enumerate(pivcols):
        x[c] = aug[i][n]
    return True, x


def chain_boundary(K, chain):
    """Boundary of a d-chain given as dict {sorted_simplex: Fraction}."""
    out = {}
    for t, coeff in chain.items():
        if coeff == 0:
            continue
        for k in range(len(t)):
            face = t[:k] + t[k + 1:]
            sign = -1 if k % 2 else 1
            out[face] = out.get(face, Fraction(0)) + coeff * sign
    return {s: c for s, c in out.items() if c != 0}


def is_cycle(K, chain):
    return len(chain_boundary(K, chain)) == 0


def is_boundary(K, d, chain):
    """Is a d-chain the boundary of a (d+1)-chain in K?"""
    mat, nr, nc, sd, sd1 = boundary_matrix(K, d)
    idx = {s: i for i, s in enumerate(sd)}
    b = [Fraction(0) for _ in range(nr)]
    for s, coeff in chain.items():
        if s not in idx:
            return False, None
        b[idx[s]] += coeff
    ok, x = solve_exact(mat, b)
    if not ok:
        return False, None
    witness = {}
    for j, c in enumerate(sd1):
        if x[j] != 0:
            witness[c] = x[j]
    return True, witness


def oriented_walk_chain(walk):
    """Orient a closed walk of vertices into a 1-chain using sorted-edge
    orientation.  walk is a list of vertices v0,...,vk with vk = v0."""
    chain = {}
    for a, b in zip(walk, walk[1:]):
        e = tuple(sorted((a, b)))
        coeff = Fraction(1) if a < b else Fraction(-1)
        if a == b:
            continue
        chain[e] = chain.get(e, Fraction(0)) + coeff
    return {s: c for s, c in chain.items() if c != 0}


# ---------------------------------------------------------------------------
# Connectivity
# ---------------------------------------------------------------------------

def connected_components(K):
    V = vertex_set(K)
    parent = {v: v for v in V}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for s in K:
        if len(s) >= 2:
            for v in s[1:]:
                union(s[0], v)
    roots = {}
    for v in V:
        roots.setdefault(find(v), []).append(v)
    return list(roots.values())


# ---------------------------------------------------------------------------
# Exhaustive search for carried colour-preserving simplicial maps
# ---------------------------------------------------------------------------

def search_carried_maps(P, I_closure, O, delta, limit=100000):
    """Exhaustively search colour-preserving vertex maps m: P -> O such that
    m(rho) in delta(carrier(rho)) for every maximal simplex rho of P.

    Candidate outputs for a vertex (c, tau) of P are output vertices w of
    colour c such that the singleton (w,) belongs to delta(tau).  This is
    the vertexwise part of the carrier condition; the full check below also
    enforces the simplexwise condition.
    """
    P_vertices = sorted([s[0] for s in P if len(s) == 1])
    P_max = maximal_simplices(P)
    O_vertices = sorted([s[0] for s in O if len(s) == 1])
    opts = []
    for v in P_vertices:
        c, tau = v
        D = delta(tau)
        cand = [w for w in O_vertices if color_of(w) == c and (w,) in D]
        opts.append(cand)
    total = 1
    for o in opts:
        total *= len(o)
    if total > limit:
        return {"total": total, "valid": None, "capped": True,
                "searched": 0, "example": None}
    valid = 0
    example = None
    searched = 0
    for choices in product(*opts):
        searched += 1
        m = dict(zip(P_vertices, choices))
        ok = True
        for rho in P_max:
            img = tuple(sorted(m[v] for v in rho))
            car = carrier_face(rho, I_closure)
            if img not in delta(car):
                ok = False
                break
        if ok:
            valid += 1
            if example is None:
                example = {v: m[v] for v in P_vertices}
    return {"total": total, "valid": valid, "capped": False,
            "searched": searched, "example": example}


# ---------------------------------------------------------------------------
# Tasks and models
# ---------------------------------------------------------------------------

P, Q, R = 0, 1, 2


def task_consensus_binary():
    """Two-process binary consensus (book Sec. 8.3.1, pp. 214-215)."""
    I_edges = [((P, 0), (Q, 0)), ((P, 0), (Q, 1)),
               ((P, 1), (Q, 0)), ((P, 1), (Q, 1))]
    I = closure(I_edges)
    O = closure([((P, 0), (Q, 0)), ((P, 1), (Q, 1))])

    def delta(sigma):
        vals = {v[1] for v in sigma}
        if len(sigma) == 1:
            return {sigma}
        if vals == {0}:
            return closure([((P, 0), (Q, 0))])
        if vals == {1}:
            return closure([((P, 1), (Q, 1))])
        return closure([((P, 0), (Q, 0)), ((P, 1), (Q, 1))])

    return {"name": "2-process binary consensus",
            "I_max": I_edges, "I": I, "O": O, "delta": delta}


def task_quasi_consensus():
    """Two-process quasi-consensus (book Sec. 11.2, p. 292; Herlihy-Shavit
    Sec. 3.2).  Output edges O00, O10, O11; the mixed edge O01 is forbidden."""
    I_edges = [((P, 0), (Q, 0)), ((P, 0), (Q, 1)),
               ((P, 1), (Q, 0)), ((P, 1), (Q, 1))]
    I = closure(I_edges)
    O = closure([((P, 0), (Q, 0)), ((P, 1), (Q, 0)), ((P, 1), (Q, 1))])

    def delta(sigma):
        vals = {v[1] for v in sigma}
        if len(sigma) == 1:
            return {sigma}
        if vals == {0}:
            allowed = [((P, 0), (Q, 0))]
        elif vals == {1}:
            allowed = [((P, 1), (Q, 1))]
        else:
            allowed = [((P, 0), (Q, 0)), ((P, 1), (Q, 0)),
                       ((P, 1), (Q, 1))]
        out = set()
        for e in allowed:
            out.update(faces_of(e))
        return out

    return {"name": "2-process quasi-consensus (positive control)",
            "I_max": I_edges, "I": I, "O": O, "delta": delta}


def output_2set_agreement_3proc():
    """O_T: 3 processes, values {0,1,2}, at most 2 distinct output values."""
    simplices = []
    for k in range(1, 4):
        for names in combinations([P, Q, R], k):
            for vals in product([0, 1, 2], repeat=k):
                if len(set(vals)) <= 2:
                    simplices.append(tuple(sorted((names[i], vals[i])
                                                  for i in range(k))))
    return closure(simplices)


def task_fixed_edge_consensus_pair():
    """Two abstract tasks on the fixed mixed input edge {P0,Q1} whose
    full-edge allowed output complex is the same (O_cons = O00 union O11)
    but whose singleton faces differ:

      A: singleton {P0} -> (P,0), {Q1} -> (Q,1)  (consensus; impossible)
      B: singleton {P0} -> (P,0), {Q1} -> (Q,0)  (abstract task; solvable)

    This is the finite witness that total full-participation output data does
    not determine the realization fiber; face-indexed carrier data does.
    """
    edge = ((P, 0), (Q, 1))
    I_edges = [edge]
    I = closure(I_edges)
    O = closure([((P, 0), (Q, 0)), ((P, 1), (Q, 1))])

    def delta_A(sigma):
        if len(sigma) == 1:
            return {sigma}
        return O

    def delta_B(sigma):
        if len(sigma) == 1:
            if sigma[0] == (P, 0):
                return {((P, 0),)}
            return {((Q, 0),)}
        return O

    return {"I_max": I_edges, "I": I, "O": O,
            "delta_A": delta_A, "delta_B": delta_B}


def task_2set_restricted_to_face(face):
    """Restriction of the 3-process 2-set-agreement task to a face of T."""
    O_full = output_2set_agreement_3proc()

    def delta(sigma):
        nn = {v[0] for v in sigma}
        vv = {v[1] for v in sigma}
        return {t for t in O_full
                if {v[0] for v in t} <= nn and {v[1] for v in t} <= vv}

    return {"I_max": [face], "I": closure([face]),
            "O": delta(face), "delta": delta}


def task_2set_agreement_3proc_fixed():
    """Fixed-input 3-process 2-set agreement on the 2-simplex T with three
    distinct inputs P:0, Q:1, R:2.  I = {T and its faces}; Delta(sigma) is
    the subcomplex of O_T with names subset names(sigma) and values subset
    values(sigma)."""
    T = ((P, 0), (Q, 1), (R, 2))
    I = closure([T])
    O = output_2set_agreement_3proc()

    def delta(sigma):
        nn = {v[0] for v in sigma}
        vv = {v[1] for v in sigma}
        return {t for t in O
                if {v[0] for v in t} <= nn and {v[1] for v in t} <= vv}

    return {"name": "3-process 2-set agreement on fixed distinct-input 2-simplex",
            "I_max": [T], "I": I, "O": O, "delta": delta}


# ---------------------------------------------------------------------------
# Main checks
# ---------------------------------------------------------------------------

def main():
    out = []
    ok_all = True

    def check(cond, label, detail=""):
        nonlocal ok_all
        tag = "PASS" if cond else "FAIL"
        out.append("%s %s %s" % (tag, label, detail))
        if not cond:
            ok_all = False

    out.append("W7-J deterministic lab: local-view protocol complexes")
    out.append("=" * 66)

    # 1. Chromatic subdivision of a 2-simplex
    T = ((P, 0), (Q, 1), (R, 2))
    ChiT = chromatic_subdivision([T])
    bT, fT = betti_numbers(ChiT)
    compsT = connected_components(ChiT)
    check(fT == {0: 12, 1: 24, 2: 13},
          "Chi(T) f-vector = (12,24,13)", "got %r" % (fT,))
    check(bT == {0: 1, 1: 0, 2: 0} and len(compsT) == 1,
          "Chi(T) connected and contractible", "Betti=%r, components=%d"
          % (bT, len(compsT)))

    # 2. Two-process binary consensus
    cons = task_consensus_binary()
    Pcons = chromatic_subdivision(cons["I_max"])
    bP, fP = betti_numbers(Pcons)
    bO, fO = betti_numbers(cons["O"])
    cO = connected_components(cons["O"])
    check(fP == {0: 12, 1: 12}, "Chi(C4) f-vector = (12,12)", "got %r" % (fP,))
    check(bP == {0: 1, 1: 1} and len(connected_components(Pcons)) == 1,
          "Chi(C4) connected with Betti (1,1)", "Betti=%r" % (bP,))
    check(bO.get(0) == 2 and bO.get(1, 0) == 0 and len(cO) == 2,
          "consensus output complex disconnected with 2 components",
          "Betti=%r, components=%d" % (bO, len(cO)))
    res_cons = search_carried_maps(Pcons, cons["I"], cons["O"], cons["delta"])
    check(res_cons["total"] == 16 and res_cons["valid"] == 0,
          "2-process consensus: 0 carried maps out of 16 candidates",
          "total=%d, valid=%r" % (res_cons["total"], res_cons["valid"]))

    # 3. Positive control: quasi-consensus
    quasi = task_quasi_consensus()
    Pquasi = chromatic_subdivision(quasi["I_max"])
    bQO, fQO = betti_numbers(quasi["O"])
    res_quasi = search_carried_maps(Pquasi, quasi["I"], quasi["O"],
                                    quasi["delta"])
    check(bQO == {0: 1, 1: 0},
          "quasi-consensus output complex path, Betti (1,0)", "got %r" % (bQO,))
    check(res_quasi["total"] == 16 and res_quasi["valid"] == 3,
          "quasi-consensus: 3 carried maps out of 16 candidates",
          "total=%d, valid=%r" % (res_quasi["total"], res_quasi["valid"]))
    check(res_quasi["example"] is not None,
          "quasi-consensus carried map witness found", "")

    # 4. Three-process 2-set agreement on fixed distinct 2-simplex
    sa = task_2set_agreement_3proc_fixed()
    Osa = sa["O"]
    bOsa, fOsa = betti_numbers(Osa)
    check(fOsa == {0: 9, 1: 27, 2: 21},
          "O_T f-vector = (9,27,21)", "got %r" % (fOsa,))
    check(bOsa == {0: 1, 1: 1, 2: 3},
          "O_T Betti = (1,1,3)", "got %r" % (bOsa,))

    # boundary loop gamma = P0 -> Q1 -> R2 -> P0
    gamma = oriented_walk_chain([(P, 0), (Q, 1), (R, 2), (P, 0)])
    check(is_cycle(Osa, gamma), "gamma is a 1-cycle in O_T", "")
    gb, _ = is_boundary(Osa, 1, gamma)
    check(not gb, "gamma is NOT a 1-boundary in O_T", "")
    check(bOsa.get(1) == 1,
          "dim H_1(O_T)=1, so non-boundary gamma generates H_1", "")

    # each boundary 4-cycle lies in a 2-value subcomplex and is a boundary in O_T
    all_4cycles_bound = True
    for (u, v) in [(P, Q), (Q, R), (P, R)]:
        for a, b in [(0, 1), (1, 2), (0, 2)]:
            walk = [(u, a), (v, a), (u, b), (v, b), (u, a)]
            cyc = oriented_walk_chain(walk)
            cyc_in_O = all(e in Osa for e in cyc)
            iscyc = is_cycle(Osa, cyc)
            isb, _ = is_boundary(Osa, 1, cyc)
            if not (cyc_in_O and iscyc and isb):
                all_4cycles_bound = False
    check(all_4cycles_bound,
          "all 9 two-name/two-value 4-cycles are 1-boundaries in O_T", "")

    res_sa = search_carried_maps(ChiT, sa["I"], Osa, sa["delta"])
    check(res_sa["total"] == 1728 and res_sa["valid"] == 0,
          "3-process 2-set agreement: 0 carried maps out of 1728 candidates",
          "total=%d, valid=%r" % (res_sa["total"], res_sa["valid"]))

    # 4b. Local-to-global witness: every proper 1-face of T is solvable
    T_edges = [((P, 0), (Q, 1)), ((Q, 1), (R, 2)), ((P, 0), (R, 2))]
    local_valid = []
    local_totals = []
    for e in T_edges:
        task_e = task_2set_restricted_to_face(e)
        Pe = chromatic_subdivision(task_e["I_max"])
        re = search_carried_maps(Pe, task_e["I"], task_e["O"], task_e["delta"])
        local_valid.append(re["valid"])
        local_totals.append(re["total"])
    check(all(v is not None and v > 0 for v in local_valid),
          "every proper 1-face of T has a nonempty 2-set-agreement fiber",
          "valid=%r, totals=%r" % (local_valid, local_totals))

    # 4c. Face-structure witness: same full-edge outputs, different fibers
    fb = task_fixed_edge_consensus_pair()
    Pfb = chromatic_subdivision(fb["I_max"])
    res_A = search_carried_maps(Pfb, fb["I"], fb["O"], fb["delta_A"])
    res_B = search_carried_maps(Pfb, fb["I"], fb["O"], fb["delta_B"])
    check(res_A["valid"] == 0 and res_B["valid"] is not None
          and res_B["valid"] > 0,
          "same full-edge outputs: task A fiber empty, task B fiber nonempty",
          "A valid=%r/%d; B valid=%r/%d"
          % (res_A["valid"], res_A["total"],
             res_B["valid"], res_B["total"]))

    # 5. Two-round subdivisions preserve Betti numbers on both test complexes
    ChiC4 = Pcons
    Chi2C4 = chromatic_subdivision(maximal_simplices(ChiC4))
    b2C4, f2C4 = betti_numbers(Chi2C4)
    Chi2T = chromatic_subdivision(maximal_simplices(ChiT))
    b2T, f2T = betti_numbers(Chi2T)
    check(b2C4 == {0: 1, 1: 1},
          "Chi^2(C4) Betti = (1,1)", "f=%r, Betti=%r" % (f2C4, b2C4))
    check(b2T == {0: 1, 1: 0, 2: 0},
          "Chi^2(T) Betti = (1,0,0)", "f=%r, Betti=%r" % (f2T, b2T))

    # Raw input complexes for comparison
    bC4in, fC4in = betti_numbers(cons["I"])
    bTin, fTin = betti_numbers(sa["I"])
    check(bC4in == {0: 1, 1: 1},
          "input 4-cycle Betti = (1,1) (subdivision invariant)", "")
    check(bTin == {0: 1, 1: 0, 2: 0},
          "input 2-simplex Betti = (1,0,0) (subdivision invariant)", "")

    out.append("")
    out.append("SUMMARY")
    out.append("Chi(T) f=%r Betti=%r" % (fT, bT))
    out.append("Chi(C4) f=%r Betti=%r; O_cons Betti=%r"
               % (fP, bP, bO))
    out.append("O_quasi Betti=%r; quasi carried maps=%r/%d"
               % (bQO, res_quasi["valid"], res_quasi["total"]))
    out.append("quasi-consensus carried-map witness (vertex -> output vertex):")
    if res_quasi["example"] is not None:
        for v in sorted(res_quasi["example"]):
            out.append("  %r -> %r" % (v, res_quasi["example"][v]))
    out.append("gamma 1-chain in O_T: %r" % (sorted(gamma.items()),))
    out.append("consensus carried maps=%r/%d"
               % (res_cons["valid"], res_cons["total"]))
    out.append("O_T f=%r Betti=%r" % (fOsa, bOsa))
    out.append("2-set agreement carried maps=%r/%d"
               % (res_sa["valid"], res_sa["total"]))
    out.append("proper 1-face fibers of T: valid=%r totals=%r"
               % (local_valid, local_totals))
    out.append("same-full-edge tasks: A=%r/%d, B=%r/%d"
               % (res_A["valid"], res_A["total"],
                  res_B["valid"], res_B["total"]))
    out.append("Chi^2(C4) f=%r Betti=%r" % (f2C4, b2C4))
    out.append("Chi^2(T) f=%r Betti=%r" % (f2T, b2T))
    out.append("ALL CHECKS PASSED" if ok_all else "SOME CHECKS FAILED")

    print("\n".join(out))
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
