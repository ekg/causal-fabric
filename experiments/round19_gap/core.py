"""Exact core for the Round-19 lane ``round19_gap``.

Model (Round-19 BRIEF Section 1, single boundary input, deterministic):
  * finite nonempty set X = range(n); a message on edge e is a finite map
    m_e: X -> A_e, identified with its kernel partition pi_e of X;
  * a finite DAG with one boundary source vertex s (holding all of X), internal
    vertices v (each outgoing message factors through the joint incoming tuple:
    meet of incoming partitions refines every outgoing partition), and boundary
    output vertices j with incoming edges In(j) and required kernel theta_j =
    ker(F_j) (meet of In(j) refines theta_j);
  * edge capacities cap_e bound |pi_e| (class count);
  * declared scalar cost: total bits sum_e log2 |pi_e| (equivalently the exact
    integer product P = prod_e |pi_e|, since every message class count is an
    integer >= 1; cost = log2(P)).

All arithmetic is exact (int / fractions.Fraction).  Log-costs are handled
symbolically: a cost is stored as an exact rational product P (cost = log2 P),
or, for relaxations with fractional LP solutions, as a pair (Fraction exponent,
Fraction base) meaning exponent * log2(base); comparisons raise to exact integer
powers and never evaluate a logarithm.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product

# ---------------------------------------------------------------------------
# partitions of a finite set (restricted growth strings)
# ---------------------------------------------------------------------------


def gen_partitions(n):
    """All set partitions of range(n) as canonical restricted growth strings."""
    out = []

    def rec(prefix):
        if len(prefix) == n:
            out.append(tuple(prefix))
            return
        mx = max(prefix) if prefix else -1
        for v in range(mx + 2):
            rec(prefix + [v])

    rec([])
    return tuple(out)


_BELL = {0: 1, 1: 1, 2: 2, 3: 5, 4: 15, 5: 52, 6: 203, 7: 877}


def bell(n):
    return _BELL[n]


def class_count(p):
    return max(p) + 1 if p else 0


def identity_partition(n):
    return tuple(range(n))


def trivial_partition(n):
    return tuple([0] * n)


def _canon(ids):
    seen = {}
    out = []
    for v in ids:
        if v not in seen:
            seen[v] = len(seen)
        out.append(seen[v])
    return tuple(out)


def meet(p, q):
    """Common refinement (finer partition): x ~ y iff p(x)=p(y) and q(x)=q(y)."""
    return _canon([(p[i], q[i]) for i in range(len(p))])


def join(p, q):
    """Common coarsening: connected components of the graph of p- and q-blocks."""
    n = len(p)
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)

    first = {}
    for i in range(n):
        for key in ((0, p[i]), (1, q[i])):
            if key in first:
                union(first[key], i)
            else:
                first[key] = i
    return _canon([find(i) for i in range(n)])


def refines(p, q):
    """True iff p <= q in the refinement order (every p-class inside a q-class)."""
    return all(q[i] == q[j] for i in range(len(p)) for j in range(len(p)) if p[i] == p[j])


def meet_all(parts, n):
    """Common refinement of a family; empty family -> trivial (top) partition."""
    cur = trivial_partition(n)
    for p in parts:
        cur = meet(cur, p)
    return cur


def pairwise_orthogonal(p, q, n):
    """meet(p,q) is the discrete (identity) partition of range(n)."""
    return class_count(meet(p, q)) == n


# ---------------------------------------------------------------------------
# exact comparison of symbolic log-costs
# ---------------------------------------------------------------------------


def logcost(exp, base):
    """Symbolic cost exp * log2(base); base > 0 rational, exp rational."""
    return (Fraction(exp), Fraction(base))


def _pow_frac(base, e):
    """Exact base**e for rational base > 0 and rational e >= 0."""
    base = Fraction(base)
    e = Fraction(e)
    p, q = base.numerator, base.denominator
    k = e.numerator
    d = e.denominator
    return Fraction(pow(p, k), pow(q, k)) ** (1,) if d == 1 else _root(Fraction(pow(p, k), pow(q, k)), d)


def _root(x, d):
    """Return the exact rational d-th root of Fraction x, error if irrational."""
    num, den = x.numerator, x.denominator
    rn, rd = _iroot(num, d), _iroot(den, d)
    if rn is None or rd is None:
        raise ValueError("irrational root requested: exp %d of %s" % (d, x))
    return Fraction(rn, rd)


def _iroot(x, d):
    if d == 1:
        return x
    lo, hi = 0, x + 1
    while lo < hi:
        mid = (lo + hi) // 2
        if mid ** d < x:
            lo = mid + 1
        else:
            hi = mid
    return lo if lo ** d == x else None


def cmp_logcost(a, b):
    """Exact sign of (a - b) for two symbolic log-costs (exponent * log2(base)).

    Compares base_a**exp_a with base_b**exp_b by raising both sides to a common
    integer power: exact rational comparison, no floating point.
    """
    (ea, ba), (eb, bb) = a, b
    ea, ba, eb, bb = Fraction(ea), Fraction(ba), Fraction(eb), Fraction(bb)
    d = ea.denominator * eb.denominator // _gcd(ea.denominator, eb.denominator)
    la = ba ** (ea * d) if (ea * d).denominator == 1 else None
    lb = bb ** (eb * d) if (eb * d).denominator == 1 else None
    if la is None or lb is None:
        raise ValueError("non-integer exponent after clearing denominators")
    la = Fraction(la)
    lb = Fraction(lb)
    if la == lb:
        return 0
    return 1 if la > lb else -1


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def bits_of_product(P):
    """Symbolic total-bit cost log2(P) of an exact rational product P."""
    return logcost(1, Fraction(P))


# ---------------------------------------------------------------------------
# exact rational LP by vertex enumeration (small declared instances only)
# ---------------------------------------------------------------------------


def _solve_linear(A, b):
    """Exact Gaussian elimination over Fraction.  A is m x m, b length m."""
    m = len(A)
    M = [[Fraction(A[i][j]) for j in range(m)] + [Fraction(b[i])] for i in range(m)]
    for col in range(m):
        piv = None
        for r in range(col, m):
            if M[r][col] != 0:
                piv = r
                break
        if piv is None:
            return None
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [v / pv for v in M[col]]
        for r in range(m):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                M[r] = [M[r][k] - f * M[col][k] for k in range(m + 1)]
    return [M[i][m] for i in range(m)]


def lp_min(obj, ineqs, nvars, cap=200000):
    """Exact minimum of obj . x over x in Q^nvars, x >= 0, and ineqs a.x >= rhs.

    Vertex enumeration: every basic feasible point satisfies nvars independent
    tight constraints; nonnegativity x_i >= 0 is included as a tight candidate.
    Raises if the declared enumeration cap is exceeded.
    """
    cons = []
    for a, rhs in ineqs:
        cons.append((tuple(Fraction(v) for v in a), Fraction(rhs)))
    for i in range(nvars):
        a = [Fraction(0)] * nvars
        a[i] = Fraction(1)
        cons.append((tuple(a), Fraction(0)))
    if _comb_count(len(cons), nvars) > cap:
        raise ValueError("LP vertex-enumeration cap exceeded")
    best = None
    best_point = None
    for idx in combinations(range(len(cons)), nvars):
        A = [cons[i][0] for i in idx]
        b = [cons[i][1] for i in idx]
        sol = _solve_linear([list(r) for r in A], b)
        if sol is None:
            continue
        if any(v < 0 for v in sol):
            continue
        ok = True
        for a, rhs in cons:
            if sum(a[j] * sol[j] for j in range(nvars)) < rhs:
                ok = False
                break
        if not ok:
            continue
        val = sum(Fraction(obj[j]) * sol[j] for j in range(nvars))
        if best is None or val < best:
            best = val
            best_point = tuple(sol)
    if best is None:
        return None, None
    return best, best_point


def _comb_count(n, k):
    if k > n:
        return 0
    r = 1
    for i in range(k):
        r = r * (n - i) // (i + 1)
    return r


# ---------------------------------------------------------------------------
# networks, exact realizable optimum, local relaxations
# ---------------------------------------------------------------------------


class Network:
    """Finite deterministic partition network on X = range(n).

    edges: list of edge names (index = variable order for the LP).
    src_out: edges leaving the boundary source vertex s.
    internal: list of (vname, in_edges, out_edges) internal vertices.
    outputs: list of (jname, in_edges, kernel_partition).
    caps: dict edge -> integer class cap |pi_e| <= caps[e].
    """

    def __init__(self, n, edges, src_out, internal, outputs, caps=None):
        self.n = n
        self.edges = list(edges)
        self.eidx = {e: i for i, e in enumerate(self.edges)}
        self.src_out = list(src_out)
        self.internal = [(v, list(i), list(o)) for v, i, o in internal]
        self.outputs = [(j, list(i), k) for j, i, k in outputs]
        self.caps = dict(caps or {})
        for e in self.edges:
            self.caps.setdefault(e, n)

    # -- graph helpers ------------------------------------------------------

    def tails(self):
        t = {}
        for e in self.src_out:
            t[e] = "__source__"
        for v, ins, outs in self.internal:
            for e in outs:
                t[e] = v
        return t

    def heads(self):
        """edge -> list of head vertices (free fan-out/broadcast allowed)."""
        h = {e: [] for e in self.edges}
        for v, ins, _outs in self.internal:
            for e in ins:
                h[e].append(v)
        for j, ins, _k in self.outputs:
            for e in ins:
                h[e].append(j)
        return h

    def arcs(self):
        """Directed adjacency on vertex names with broadcast edges."""
        tails, heads = self.tails(), self.heads()
        adj = {}
        for e in self.edges:
            for w in heads[e]:
                adj.setdefault(tails[e], []).append((e, w))
        return adj

    def reachable_outputs(self, blocked_vertices=(), blocked_edges=()):
        adj = self.arcs()
        seen = {"__source__"}
        stack = ["__source__"]
        while stack:
            v = stack.pop()
            for e, w in adj.get(v, []):
                if e in blocked_edges or w in blocked_vertices:
                    continue
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        return seen

    def minimal_separators(self):
        """For each output j: minimal edge sets meeting every source->j path."""
        adj = self.arcs()
        res = {}
        for j, ins, _k in self.outputs:
            # output j is reached through its in-edges; a path ends by an in-edge
            subs = []
            for r in range(1, len(self.edges) + 1):
                for A in combinations(self.edges, r):
                    Aset = set(A)
                    seen = {"__source__"}
                    stack = ["__source__"]
                    while stack:
                        v = stack.pop()
                        for e, w in adj.get(v, []):
                            if e in Aset or w in seen:
                                continue
                            seen.add(w)
                            stack.append(w)
                    if j not in seen:
                        if not any(set(B) < Aset for B in subs):
                            subs.append(Aset)
            res[j] = [tuple(sorted(A)) for A in subs]
        return res

    def dominator_outputs(self, vname):
        seen = self.reachable_outputs(blocked_vertices=(vname,))
        return [j for j, _i, _k in self.outputs if j not in seen]

    # -- exact global optimum by bounded enumeration -------------------------

    def realizable(self, enumeration_cap=2_000_000):
        """Exact minimum product P = prod_e |pi_e| over global realizations.

        Returns dict with feasible, min_product (int or None), one optimal
        edge-partition assignment, counts of feasible assignments, and the
        enumeration size.  Bounded by enumeration_cap.
        """
        n = self.n
        parts = gen_partitions(n)
        by_cap = {e: [p for p in parts if class_count(p) <= self.caps[e]] for e in self.edges}
        size = 1
        for e in self.edges:
            size *= len(by_cap[e])
        if size > enumeration_cap:
            raise ValueError("realizable enumeration cap exceeded: %d" % size)
        best = None
        best_assign = None
        feasible = 0
        infeasible = 0
        for assign in product(*[by_cap[e] for e in self.edges]):
            A = dict(zip(self.edges, assign))
            ok = True
            for v, ins, outs in self.internal:
                J = meet_all([A[e] for e in ins], n) if ins else identity_partition(n)
                for e in outs:
                    if not refines(J, A[e]):
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                for j, ins, ker in self.outputs:
                    J = meet_all([A[e] for e in ins], n) if ins else identity_partition(n)
                    if not refines(J, ker):
                        ok = False
                        break
            if not ok:
                infeasible += 1
                continue
            feasible += 1
            prod = 1
            for e in self.edges:
                prod *= class_count(A[e])
            if best is None or prod < best:
                best = prod
                best_assign = {e: list(A[e]) for e in self.edges}
        return {
            "enumeration_size": size,
            "feasible_assignments": feasible,
            "infeasible_assignments": infeasible,
            "feasible": best is not None,
            "min_product": best,
            "optimal_assignment": best_assign,
        }


# ---------------------------------------------------------------------------
# local relaxations (each a valid lower bound on log2 min_product)
# ---------------------------------------------------------------------------


def _bit_rhs(class_count_value):
    """log2(k) as a symbolic cost (exact only when k is a power of two)."""
    k = Fraction(class_count_value)
    assert k.denominator == 1 and k.numerator > 0
    v = k.numerator
    b = 0
    while v % 2 == 0:
        v //= 2
        b += 1
    if v != 1:
        raise ValueError("kernel class count %d is not a power of two" % k.numerator)
    return Fraction(b)


def relax_separator_lp(net, with_dmb=False, with_coarsening=True):
    """R1 (and R1+R3): exact separator/cut scalar LP in bits.

    Variables b_e = declared bit budget of edge e.  Constraints (all sound):
      * caps:        b_e <= log2 cap_e
      * coarsening:  b_e <= sum_{i in In(v)} b_i for internal v, e in Out(v)
      * separators:  sum_{e in A} b_e >= log2 |ker F_j| for each output j and
                     each minimal edge separator A of source->j
      * DMB (opt.):  sum_{i in In(v)} b_i >= log2 |meet_{j dominated by v} ker F_j|
    Objective: min sum_e b_e.
    """
    eidx = net.eidx
    nvars = len(net.edges)
    ineqs = []  # a.x >= rhs  (in bits)
    for e in net.edges:
        a = [Fraction(0)] * nvars
        a[eidx[e]] = Fraction(-1)
        ineqs.append((a, -_bit_rhs_allow_inf(net.caps[e])))
    if with_coarsening:
        for v, ins, outs in net.internal:
            for e in outs:
                a = [Fraction(0)] * nvars
                a[eidx[e]] = Fraction(-1)
                for i in ins:
                    a[eidx[i]] += Fraction(1)
                ineqs.append((a, Fraction(0)))
    seps = net.minimal_separators()
    for j, ins, ker in net.outputs:
        rhs = _bit_rhs_allow_inf(class_count(ker))
        for A in seps[j]:
            a = [Fraction(0)] * nvars
            for e in A:
                a[eidx[e]] += Fraction(1)
            ineqs.append((a, rhs))
    if with_dmb:
        for v, ins, outs in net.internal:
            doms = net.dominator_outputs(v)
            if not doms:
                continue
            ker = None
            for j, ins_j, k in net.outputs:
                if j in doms:
                    ker = k if ker is None else meet(ker, k)
            a = [Fraction(0)] * nvars
            for i in ins:
                a[eidx[i]] += Fraction(1)
            ineqs.append((a, _bit_rhs_allow_inf(class_count(ker))))
    obj = [Fraction(1)] * nvars
    val, point = lp_min(obj, ineqs, nvars)
    return {
        "relaxation": "R1+R3 separator/cut+DMB scalar LP" if with_dmb else "R1 separator/cut scalar LP",
        "feasible": val is not None,
        "value_bits": None if val is None else str(val),
        "value_exact": None if val is None else [val.numerator, val.denominator],
        "optimal_bits": None if point is None else [str(x) for x in point],
    }


def _bit_rhs_allow_inf(k):
    return _bit_rhs(k)


def relax_decoupled_lp(net):
    """R2: incidence-decoupled scalar relaxation.

    Each (vertex, edge) incidence carries its own shadow bit budget b_{v,e} and
    each edge carries a charged budget m_e >= b_{v,e} at every incidence (in a
    global realization all shadows equal b_e).  Local constraints are imposed
    per vertex (cardinality form of the exact partition constraint):
      * output j:  sum_{i in In(j)} b_{j,i} >= log2 |ker F_j|
      * internal v: b_{v,e} <= sum_{i in In(v)} b_{v,i} for each e in Out(v)
      * source:    no constraint (source holds X)
    Objective: min sum_e m_e.  Variables: all incidence budgets + all m_e.
    """
    inc = []
    for e in net.edges:
        inc.append(("__source__", e))
    for v, ins, outs in net.internal:
        for e in ins:
            if (v, e) not in inc:
                inc.append((v, e))
        for e in outs:
            if (v, e) not in inc:
                inc.append((v, e))
    for j, ins, _k in net.outputs:
        for e in ins:
            if (j, e) not in inc:
                inc.append((j, e))
    var = {("b", v, e): i for i, (v, e) in enumerate(inc)}
    off = len(inc)
    for i, e in enumerate(net.edges):
        var[("m", e)] = off + i
    nvars = off + len(net.edges)
    ineqs = []
    for e in net.edges:
        for v, ee in inc:
            if ee == e:
                a = [Fraction(0)] * nvars
                a[var[("b", v, ee)]] += Fraction(1)
                a[var[("m", e)]] += Fraction(-1)
                ineqs.append((a, Fraction(0)))
        a = [Fraction(0)] * nvars
        a[var[("m", e)]] = Fraction(-1)
        ineqs.append((a, -_bit_rhs(net.caps[e])))
    for v, ins, outs in net.internal:
        for e in outs:
            a = [Fraction(0)] * nvars
            a[var[("b", v, e)]] -= Fraction(1)
            for i in ins:
                a[var[("b", v, i)]] += Fraction(1)
            ineqs.append((a, Fraction(0)))
    for j, ins, ker in net.outputs:
        a = [Fraction(0)] * nvars
        for e in ins:
            a[var[("b", j, e)]] += Fraction(1)
        ineqs.append((a, _bit_rhs(class_count(ker))))
    obj = [Fraction(0)] * nvars
    for e in net.edges:
        obj[var[("m", e)]] = Fraction(1)
    val, point = lp_min(obj, ineqs, nvars, cap=400000)
    return {
        "relaxation": "R2 incidence-decoupled scalar relaxation",
        "feasible": val is not None,
        "value_bits": None if val is None else str(val),
        "value_exact": None if val is None else [val.numerator, val.denominator],
    }


def vertexwise_bound(net):
    """R5: sum over vertices of the vertexwise relaxed optimum divided by the
    maximum number of incidences of an edge.

    Every global realization satisfies sum_e deg(e)*b_e >= sum_v L(v) where
    L(v) is the vertexwise minimum of the sum of incident half-edge budgets, so
    sum_e b_e >= sum_v L(v) / max_e deg(e).  (A weak but valid local bound.)
    """
    deg = {e: 0 for e in net.edges}
    for e in net.edges:
        deg[e] += 1  # source incidence
    for v, ins, outs in net.internal:
        for e in ins:
            deg[e] += 1
        for e in outs:
            deg[e] += 1
    for j, ins, _k in net.outputs:
        for e in ins:
            deg[e] += 1
    total = Fraction(0)
    # internal vertex local minima
    for v, ins, outs in net.internal:
        local = {}
        for e in ins + outs:
            local[e] = len(local)
        nv = len(local)
        ineqs = []
        for e in outs:
            a = [Fraction(0)] * nv
            a[local[e]] += Fraction(1)
            for i in ins:
                a[local[i]] -= Fraction(1)
            ineqs.append((a, Fraction(0)))
        val, _ = lp_min([Fraction(1)] * nv, ineqs, nv, cap=50000)
        total += val if val is not None else Fraction(0)
    for j, ins, ker in net.outputs:
        local = {e: i for i, e in enumerate(ins)}
        nv = len(ins)
        a = [Fraction(0)] * nv
        for i in range(nv):
            a[i] = Fraction(1)
        val, _ = lp_min([Fraction(1)] * nv, [(a, _bit_rhs(class_count(ker)))], nv, cap=50000)
        total += val if val is not None else Fraction(0)
    maxdeg = max([1] + [d for d in deg.values() if d > 0])
    return {
        "relaxation": "R5 vertexwise relaxed-optimum sum over max incidence degree",
        "feasible": True,
        "value_bits": str(total / maxdeg),
        "value_exact": [(total / maxdeg).numerator, (total / maxdeg).denominator],
        "half_edge_sum": str(total),
        "max_incidence_degree": maxdeg,
    }


# ---------------------------------------------------------------------------
# R4: pairwise-injective averaging (Plotkin / Bush-type) bound
# ---------------------------------------------------------------------------


def bush_bound_product(n, m, qmax=None):
    """Sharp integer-product form of the averaging bound for m pairwise
    orthogonal partitions of an n-set.

    Sound inequality (counting pair--coordinate agreements, each pair of
    distinct points agrees in at most one coordinate):
        sum_{i=1..m} 1/q_i <= (n-1)/n + m/n.
    Returns the exact minimum of prod_i q_i over integers q_i in [2, qmax]
    satisfying it (a lower bound on every realizable product), or None if no
    integer tuple satisfies it.
    """
    qmax = qmax or n
    rhs = Fraction(n - 1, n) + Fraction(m, n)
    best = None
    # monotone in each q_i, so search nondecreasing tuples (exact, bounded)
    def rec(start, left, cur, prod):
        nonlocal best
        if best is not None and prod >= best:
            return
        if left == 0:
            if cur <= rhs:
                best = prod if best is None else min(best, prod)
            return
        for q in range(start, qmax + 1):
            rec(q, left - 1, cur + Fraction(1, q), prod * q)

    rec(2, m, Fraction(0), 1)
    return {"n": n, "m": m, "agreement_rhs": str(rhs), "min_product": best}


def bush_bound_float_guard(n, m):
    """The exact inequality sum 1/q_i <= (n-1)/n+m/n used by R4 (documented)."""
    return {"inequality": "sum_i 1/q_i <= (n-1)/n + m/n", "n": n, "m": m}


def fractional_matching_number(m_vertices, edges):
    """Exact nu*(G) = min sum_i x_i s.t. x_i+x_j >= 1 for (i,j) in E, x >= 0.

    Half-integrality (Nemhauser-Trotter) gives an exact finite search over
    x_i in {0, 1/2, 1} for small graphs.
    """
    best = None
    best_x = None
    opts = (Fraction(0), Fraction(1, 2), Fraction(1))
    for x in product(opts, repeat=m_vertices):
        ok = True
        for (i, j) in edges:
            if x[i] + x[j] < 1:
                ok = False
                break
        if not ok:
            continue
        s = sum(x)
        if best is None or s < best:
            best = s
            best_x = x
    return best, best_x


def independence_number(m_vertices, edges):
    best = 0
    for r in range(m_vertices, 0, -1):
        for S in combinations(range(m_vertices), r):
            Sset = set(S)
            if all(not (i in Sset and j in Sset) for (i, j) in edges):
                return r
    return 0


def clique_number(m_vertices, edges):
    eset = {tuple(sorted(e)) for e in edges}
    best = 1
    for r in range(2, m_vertices + 1):
        found = False
        for S in combinations(range(m_vertices), r):
            if all(tuple(sorted((a, b))) in eset for a, b in combinations(S, 2)):
                found = True
                break
        if found:
            best = r
    return best


def bush_bound_graph(n, m_vertices, edges):
    """General graph version of the averaging bound (R4g).

    For a family of partitions of an n-set with pairwise meets = identity on
    the edges of G, any two distinct points agree in a set of coordinates that
    is independent in G, hence
        sum_i 1/q_i <= alpha(G)*(n-1)/n + m/n,
    and, applied to every clique K of G,
        sum_{i in K} 1/q_i <= (n-1)/n + |K|/n.
    Returns the exact minimum integer product prod_i q_i satisfying all clique
    inequalities (and q_i in [2, n]).
    """
    cliques = []
    eset = {tuple(sorted(e)) for e in edges}
    for r in range(2, m_vertices + 1):
        for S in combinations(range(m_vertices), r):
            if all(tuple(sorted((a, b))) in eset for a, b in combinations(S, 2)):
                cliques.append(S)
    alpha = independence_number(m_vertices, edges)
    rhs_all = Fraction(alpha * (n - 1), n) + Fraction(m_vertices, n)
    best = None

    def rec(i, cur, prod, vec):
        nonlocal best
        if best is not None and prod >= best:
            return
        if i == m_vertices:
            if cur > rhs_all:
                return
            for K in cliques:
                s = sum(Fraction(1, vec[j]) for j in K)
                if s > Fraction(n - 1, n) + Fraction(len(K), n):
                    return
            best = prod if best is None else min(best, prod)
            return
        for q in range(2, n + 1):
            vec.append(q)
            rec(i + 1, cur + Fraction(1, q), prod * q, vec)
            vec.pop()

    rec(0, Fraction(0), 1, [])
    return {
        "n": n,
        "m": m_vertices,
        "edges": [list(e) for e in edges],
        "alpha": alpha,
        "clique_number": clique_number(m_vertices, edges),
        "nu_star": str(fractional_matching_number(m_vertices, edges)[0]),
        "agreement_rhs_all": str(rhs_all),
        "min_product": best,
    }


# ---------------------------------------------------------------------------
# pairwise-injective 2-layer exact solver (clique search over partitions)
# ---------------------------------------------------------------------------


def _orthogonality_graph(n):
    parts = gen_partitions(n)
    adj = {}
    for i, p in enumerate(parts):
        adj[i] = set()
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            if pairwise_orthogonal(parts[i], parts[j], n):
                adj[i].add(j)
                adj[j].add(i)
    return parts, adj


def _orthogonality_bitsets(n, include_self=False):
    parts = gen_partitions(n)
    m = len(parts)
    bits = [0] * m
    for i in range(m):
        if include_self and pairwise_orthogonal(parts[i], parts[i], n):
            bits[i] |= 1 << i
        for j in range(i + 1, m):
            if pairwise_orthogonal(parts[i], parts[j], n):
                bits[i] |= 1 << j
                bits[j] |= 1 << i
    return parts, bits


_BITSET_CACHE = {}


def _get_bitsets(n, include_self=False):
    key = (n, bool(include_self))
    if key not in _BITSET_CACHE:
        _BITSET_CACHE[key] = _orthogonality_bitsets(n, include_self=include_self)
    return _BITSET_CACHE[key]


def _profiles(n, m, qmin=1):
    """Nondecreasing class-count profiles q_1 <= ... <= q_m in [qmin, n].
    The default qmin=1 includes the constant partition (one class)."""
    out = []

    def rec(start, left, cur):
        if left == 0:
            out.append(tuple(cur))
            return
        for q in range(start, n + 1):
            rec(q, left - 1, cur + [q])

    rec(qmin, m, [])
    return out


def _profile_feasible(n, profile, cap_nodes=400000, counter=None,
                      distinct_only=False):
    """Exact existence test for pairwise-orthogonal partitions with the given
    class counts (one partition per profile entry).

    Under the message model a discrete partition is pairwise orthogonal to
    itself, so it may be reused on several edges.  Non-discrete partitions
    cannot repeat on a constrained pair because meet(p,p)=p is not discrete.
    ``distinct_only=True`` keeps the historical all-distinct variant.
    """
    parts, bits = _get_bitsets(n, include_self=not distinct_only)
    groups = {}
    for i, p in enumerate(parts):
        groups[class_count(p)] = groups.get(class_count(p), 0) | (1 << i)
    prof = list(profile)
    result = [None]

    def dfs(pos, mask, chosen, low):
        if counter is not None:
            counter[0] += 1
            if counter[0] > cap_nodes:
                raise ValueError("profile-search cap exceeded")
        if pos == len(prof):
            result[0] = chosen
            return True
        need = {}
        for q in prof[pos:]:
            need[q] = need.get(q, 0) + 1
        for q, r in need.items():
            if q == n and not distinct_only:
                if not (mask & groups[q]):
                    return False
            elif bin(mask & groups[q]).count("1") < r:
                return False
        q = prof[pos]
        cand_mask = mask & groups[q]
        if q == n and not distinct_only:
            if not cand_mask:
                return False
            i = (cand_mask & -cand_mask).bit_length() - 1
            return dfs(pos + 1, mask & bits[i], chosen + [i],
                       low if pos > 0 and prof[pos - 1] == q else i)
        if pos > 0 and prof[pos] == prof[pos - 1]:
            cand_mask &= ~((1 << (low + 1)) - 1)
        while cand_mask:
            lowbit = cand_mask & (-cand_mask)
            i = lowbit.bit_length() - 1
            cand_mask ^= lowbit
            if dfs(pos + 1, mask & bits[i], chosen + [i], i):
                return True
        return False

    ok = dfs(0, (1 << len(parts)) - 1, [], -1)
    return ok, result[0]


def pairwise_min_product(n, m, cap_nodes=400000, distinct_only=False):
    """Exact minimum prod_i |pi_i| for m partitions of range(n) with all
    pairwise meets = identity (the 2-layer pairwise-injective gadget), or None
    if infeasible.

    With standard message semantics a discrete partition may repeat because it
    is self-orthogonal; non-discrete partitions cannot repeat on a constrained
    pair.  ``distinct_only=True`` returns the historical all-distinct variant.
    """
    counter = [0]
    best = None
    best_profile = None
    best_chosen = None
    best_parts = None
    parts = gen_partitions(n)
    for prof in sorted(_profiles(n, m), key=lambda t: (prod_of(t), t)):
        if best is not None and prod_of(prof) >= best:
            break
        ok, chosen = _profile_feasible(
            n, prof, cap_nodes=cap_nodes, counter=counter,
            distinct_only=distinct_only)
        if ok:
            best = prod_of(prof)
            best_profile = prof
            best_chosen = chosen
            best_parts = [list(parts[i]) for i in chosen]
            break
    return {
        "n": n,
        "m": m,
        "feasible": best is not None,
        "min_product": best,
        "min_class_profile": None if best_profile is None else list(best_profile),
        "optimal_partitions": best_parts,
        "optimal_class_counts": None
        if best_chosen is None
        else [class_count(parts[i]) for i in best_chosen],
        "search_nodes": counter[0],
        "num_partitions": len(parts),
        "max_clique_size": max_clique_size(n) if n <= 6 else None,
        "distinct_only": bool(distinct_only),
        "allow_repeated_discrete": not distinct_only,
    }


def pairwise_min_product_distinct(n, m, cap_nodes=400000):
    """Historical all-partitions-distinct variant (not the message model)."""
    return pairwise_min_product(
        n, m, cap_nodes=cap_nodes, distinct_only=True)


def prod_of(t):
    out = 1
    for v in t:
        out *= v
    return out


_MAX_CLIQUE_CACHE = {}


def max_clique_size(n):
    """Exact maximum clique size of the pairwise-orthogonality graph."""
    if n in _MAX_CLIQUE_CACHE:
        return _MAX_CLIQUE_CACHE[n]
    parts, bits = _get_bitsets(n)
    best = [0]
    order = sorted(range(len(parts)), key=lambda i: -bin(bits[i]).count("1"))

    def expand(size, cand_low, cand_mask):
        if cand_mask == 0:
            if size > best[0]:
                best[0] = size
            return
        cand = [i for i in order if (cand_mask >> i) & 1 and i >= cand_low]
        if size + len(cand) <= best[0]:
            return
        for idx, c in enumerate(cand):
            if size + len(cand) - idx <= best[0]:
                return
            expand(size + 1, c + 1, cand_mask & bits[c])

    expand(0, 0, (1 << len(parts)) - 1)
    _MAX_CLIQUE_CACHE[n] = best[0]
    return best[0]


def sharp_pairwise_bound(n, m, qmin=1):
    """R4*: sharp integer local bound combining the LP pairwise capacity
    constraints q_i*q_j >= n, the averaging (Plotkin/Bush) inequality
        sum_i 1/q_i <= (n-1)/n + m/n,
    and integrality q_i in [qmin, n].  Default qmin=1 includes constants
    (q=1); qmin=2 reproduces the historical nonconstant domain (for which
    the n=4,m=7 minimum is 1458; with qmin=1 it is also 1458).

    Every realizable pairwise-injective family satisfies all three, hence its
    product prod_i q_i is at least the minimum computed here (a valid lower
    bound).  Exact integer search.
    """
    rhs = Fraction(n - 1, n) + Fraction(m, n)
    best = None
    best_prof = None

    def rec(start, left, cur, prof):
        nonlocal best, best_prof
        if left == 0:
            if cur > rhs:
                return
            prod = prod_of(prof)
            if best is None or prod < best:
                best = prod
                best_prof = tuple(prof)
            return
        for q in range(start, n + 1):
            if any(q * p < n for p in prof):
                continue
            rec(q, left - 1, cur + Fraction(1, q), prof + [q])

    rec(qmin, m, Fraction(0), [])
    return {
        "n": n,
        "m": m,
        "q_min": qmin,
        "agreement_rhs": str(rhs),
        "min_product": best,
        "min_class_profile": None if best_prof is None else list(best_prof),
    }


def min_collisions_for_classes(n, q):
    """Minimum unordered input pairs identified by any q-class partition of
    an n-set: balanced block sizes minimize sum_i C(s_i,2) by convexity."""
    if q < 1 or q > n:
        raise ValueError("q must be in 1..n")
    base, extra = divmod(n, q)
    sizes = [base + (1 if i < extra else 0) for i in range(q)]
    return sum(s * (s - 1) // 2 for s in sizes)


def collision_bound_product(n, m, include_constants=True):
    """Integer collision-set lower bound for m pairwise-injective partitions.

    For a partition with q classes let a(q) be the number of unordered input
    pairs it identifies.  Pairwise injectivity makes the m collision sets
    pairwise disjoint, so sum_i a(q_i) <= C(n,2).  Minimizing prod_i q_i over
    integer profiles satisfying this inequality is a valid lower bound; the
    default includes q=1 (constant partition), which is also covered by the
    same collision argument.
    """
    qmin = 1 if include_constants else 2
    cap_collisions = n * (n - 1) // 2
    best = None
    best_prof = None

    def rec(start, left, collisions, prof):
        nonlocal best, best_prof
        if left == 0:
            if collisions <= cap_collisions:
                p = prod_of(prof)
                if best is None or p < best or (p == best and tuple(prof) < best_prof):
                    best = p
                    best_prof = tuple(prof)
            return
        for q in range(start, n + 1):
            a = min_collisions_for_classes(n, q)
            if collisions + a > cap_collisions:
                continue
            rec(q, left - 1, collisions + a, prof + [q])

    rec(qmin, m, 0, [])
    return {
        "n": n,
        "m": m,
        "include_constants": bool(include_constants),
        "min_collisions": {str(q): min_collisions_for_classes(n, q)
                           for q in range(1, n + 1)},
        "min_product": best,
        "min_class_profile": None if best_prof is None else list(best_prof),
    }


# ---------------------------------------------------------------------------
# report helpers
# ---------------------------------------------------------------------------


def definitions_report():
    return {
        "model": (
            "finite deterministic partition network on X = range(n): finite DAG, boundary source "
            "vertex holding X, internal vertices v with In(v), Out(v) satisfying "
            "meet_{In(v)} pi_i <= pi_e for all e in Out(v), boundary outputs j with In(j) and "
            "required kernel ker F_j satisfying meet_{In(j)} pi_i <= ker F_j, free fan-out of an "
            "outgoing message to several heads, declared per-edge caps q_e = |pi_e| <= cap_e"
        ),
        "partition_lattice": (
            "messages identified with kernel partitions of X; pi <= sigma iff pi refines sigma; "
            "meet = common refinement, join = common coarsening (Gacs-Korner common part); "
            "Bell numbers Bell(4)=15, Bell(5)=52, Bell(6)=203"
        ),
        "scalar_cost": (
            "total bits sum_e log2 q_e = log2 prod_e q_e; exact comparison of log costs is done "
            "by exact integer exponentiation of class-count products (no floating point)"
        ),
        "relaxation_validity_principle": (
            "a relaxation is valid iff every global realization induces a feasible relaxed object "
            "with relaxed value <= realized cost; all five declared relaxations (R1, R1+DMB, R2, "
            "R4/R4*, R5) satisfy this, hence C_local_bounds <= C_realizable and Delta >= 0"
        ),
    }
