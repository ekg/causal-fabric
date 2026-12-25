"""Exact weighted collision bound, D=0 characterization and graph separations.

All graph enumerations, colorability checks, independent-set weights and
fractional-coloring certificates use exact int/Fraction arithmetic and stdlib
only.  No floats or random sampling are used.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from typing import Iterable, List, Set, Tuple

CAPS = {
    "exhaustive_d0_n_max": 5,
    "kg_vertices": 15,
    "kg_independent_masks": 1 << 15,
    "weighted_recurrence_q": [2, 3, 4, 5],
    "weighted_recurrence_D": [0, 1, 2],
}


def norm_edges(n: int, edges: Iterable[Tuple[int, int]]) -> Set[Tuple[int, int]]:
    out = set()
    for a, b in edges:
        if a == b or not (0 <= a < n and 0 <= b < n):
            raise ValueError(("bad_edge", a, b))
        out.add((a, b) if a < b else (b, a))
    return out


def all_edges(n: int) -> List[Tuple[int, int]]:
    return [(i, j) for i in range(n) for j in range(i + 1, n)]


def graph_from_bits(n: int, bits: int) -> Tuple[int, frozenset]:
    es = all_edges(n)
    return n, frozenset(es[k] for k in range(len(es)) if (bits >> k) & 1)


def adjacency(n: int, edges: Set[Tuple[int, int]]) -> List[Set[int]]:
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b); adj[b].add(a)
    return adj


def independent_mask(n: int, edges: Set[Tuple[int, int]], mask: int) -> bool:
    for a, b in edges:
        if ((mask >> a) & 1) and ((mask >> b) & 1):
            return False
    return True


def independent_sets(n: int, edges: Set[Tuple[int, int]]) -> List[int]:
    return [m for m in range(1 << n) if independent_mask(n, edges, m)]


def max_independent_size(n: int, edges: Set[Tuple[int, int]]) -> int:
    best = 0
    for m in range(1 << n):
        if m.bit_count() <= best: continue
        if independent_mask(n, edges, m): best = m.bit_count()
    return best


def three_colorable(n: int, edges: Set[Tuple[int, int]]) -> bool:
    adj = adjacency(n, edges)
    col = [-1] * n
    def bt():
        best = -1; best_sat = -1; best_deg = -1
        for v in range(n):
            if col[v] != -1: continue
            sat = len({col[u] for u in adj[v] if col[u] != -1})
            deg = len(adj[v])
            if sat > best_sat or (sat == best_sat and deg > best_deg):
                best, best_sat, best_deg = v, sat, deg
        if best == -1: return True
        used = {col[u] for u in adj[best] if col[u] != -1}
        for c in range(3):
            if c not in used:
                col[best] = c
                if bt(): return True
                col[best] = -1
        return False
    return bt()


def k_colorable(n: int, edges: Set[Tuple[int, int]], k: int) -> bool:
    adj = adjacency(n, edges)
    col = [-1] * n
    def bt():
        best = -1; best_sat = -1; best_deg = -1
        for v in range(n):
            if col[v] != -1: continue
            sat = len({col[u] for u in adj[v] if col[u] != -1})
            deg = len(adj[v])
            if sat > best_sat or (sat == best_sat and deg > best_deg):
                best, best_sat, best_deg = v, sat, deg
        if best == -1: return True
        used = {col[u] for u in adj[best] if col[u] != -1}
        for c in range(k):
            if c not in used:
                col[best] = c
                if bt(): return True
                col[best] = -1
        return False
    return bt()


def d0_partitions_2() -> List[Tuple[frozenset, frozenset]]:
    """The three balanced binary partitions of {0,1,2,3} into two pairs."""
    return [
        (frozenset({0, 1}), frozenset({2, 3})),
        (frozenset({0, 2}), frozenset({1, 3})),
        (frozenset({0, 3}), frozenset({1, 2})),
    ]


def orthogonal_partitions(P, Q) -> bool:
    return all(len(a & b) == 1 for a in P for b in Q)


def d0_partition_graph_2() -> dict:
    P = d0_partitions_2()
    ok = all(len(a) == 2 and len(b) == 2 for a, b in P)
    orth = [[orthogonal_partitions(P[i], P[j]) for j in range(3)] for i in range(3)]
    all_pairs = all(orth[i][j] for i in range(3) for j in range(3) if i != j)
    return {"ok": ok and all_pairs, "partitions": [[sorted(a), sorted(b)] for a, b in P],
            "orthogonality_matrix": orth}


def d0_homomorphism_feasible(n: int, edges: Set[Tuple[int, int]], orth_adj: List[Set[int]]) -> bool:
    """Does H admit a homomorphism assigning a partition in orth_adj to each vertex?"""
    adj = adjacency(n, edges)
    k = len(orth_adj)
    assign = [-1] * n
    def bt():
        # choose unassigned vertex with most assigned neighbours
        best = -1; best_score = -1
        for v in range(n):
            if assign[v] != -1: continue
            score = sum(1 for u in adj[v] if assign[u] != -1) * 100 + len(adj[v])
            if score > best_score:
                best, best_score = v, score
        if best == -1: return True
        forbidden = {assign[u] for u in adj[best] if assign[u] != -1}
        for p in range(k):
            if p in forbidden: continue
            if any(assign[u] != -1 and p not in orth_adj[assign[u]] for u in adj[best]):
                continue
            assign[best] = p
            if bt(): return True
            assign[best] = -1
        return False
    return bt()


def d0_exhaustive_q2(max_n: int = CAPS["exhaustive_d0_n_max"]) -> dict:
    P = d0_partitions_2()
    orth_adj = [{j for j in range(3) if j != i and orthogonal_partitions(P[i], P[j])}
                for i in range(3)]
    checked = 0; mismatches = []
    for n in range(1, max_n + 1):
        es = all_edges(n)
        for bits in range(1 << len(es)):
            _, edges = graph_from_bits(n, bits)
            # direct partition-homomorphism test, independent of the coloring routine
            feasible = d0_homomorphism_feasible(n, edges, orth_adj)
            col = three_colorable(n, edges)
            if feasible != col:
                mismatches.append({"n": n, "edges": sorted(edges)})
            checked += 1
    return {"ok": not mismatches and checked > 100 and orth_adj == [{1,2}, {0,2}, {0,1}],
            "checked_graphs": checked, "mismatches": mismatches[:5],
            "orthogonality_graph": [sorted(x) for x in orth_adj],
            "note": "For q=2, Orth_2=K3, and every graph on <=5 labelled vertices has a D=0 causal realization iff it is 3-colourable."}


def d0_affine_q3() -> dict:
    """Explicit affine-plane q=3 family of 4 pairwise orthogonal partitions of F3^2."""
    states = [(x, y) for x in range(3) for y in range(3)]
    parts = []
    # vertical: x = c
    parts.append(tuple(frozenset(s for s in states if s[0] == c) for c in range(3)))
    # slopes m=0,1,2: y = m x + c
    for m in range(3):
        parts.append(tuple(frozenset(s for s in states if (s[1] - m * s[0]) % 3 == c) for c in range(3)))
    checks = []
    ok = True
    for i in range(4):
        bal = all(len(cell) == 3 for cell in parts[i])
        ok = ok and bal
        checks.append(bal)
    orth = [[orthogonal_partitions(parts[i], parts[j]) for j in range(4)] for i in range(4)]
    all_orth = all(orth[i][j] for i in range(4) for j in range(4) if i != j)
    return {"ok": ok and all_orth, "partition_count": 4, "balanced_ok": checks,
            "orthogonality_matrix": orth,
            "note": "F3 affine plane gives 4 pairwise orthogonal partitions (clique K4 in Orth_3); general D=0 feasibility is graph homomorphism into Orth_q."}


def kg62_data() -> dict:
    verts = list(combinations(range(6), 2))
    n = len(verts)
    edges = set()
    for i in range(n):
        for j in range(i + 1, n):
            if set(verts[i]).isdisjoint(verts[j]):
                edges.add((i, j))
    return {"verts": verts, "n": n, "edges": edges}


def kg62_separation() -> dict:
    d = kg62_data(); n = d["n"]; edges = d["edges"]; verts = d["verts"]
    inds = independent_sets(n, edges)
    alpha = max(m.bit_count() for m in inds)
    max_inds = [m for m in inds if m.bit_count() == alpha]
    # Uniform dual weights 1/5 on each of 15 vertices: every independent set <=5 => weight <=1
    dual_ok = all(Fraction(m.bit_count(), 5) <= 1 for m in inds)
    dual_sum = Fraction(n, 5)
    # Primal fractional coloring: six 5-vertex stars (all edges of K6 through point p)
    stars = []
    for p in range(6):
        star_indices = [i for i in range(n) if p in verts[i]]
        mask = sum(1 << i for i in star_indices)
        assert mask in inds and len(star_indices) == 5
        stars.append(mask)
    cover = [sum(1 for m in stars if (m >> v) & 1) for v in range(n)]
    primal_ok = all(c * Fraction(1, 2) == 1 for c in cover)
    primal_sum = len(stars) * Fraction(1, 2)
    exact_chi_f = primal_sum == dual_sum and primal_ok and dual_ok and alpha == 5
    col3 = three_colorable(n, edges)
    col4 = k_colorable(n, edges, 4)
    # explicit uniform weight bound: sum=15, alpha_w=5, q=2,D=0 => 15 <= 3*5
    weighted_bound_holds = Fraction(n) <= Fraction((2 + 1) * (2 ** 0) * alpha)
    # weighted fractional ratio = n/alpha = 3
    ratio = Fraction(n, alpha)
    return {
        "ok": exact_chi_f and (not col3) and col4 and weighted_bound_holds and ratio == 3,
        "n": n, "m": len(edges), "alpha": alpha, "independent_set_count": len(inds),
        "max_independent_set_count": len(max_inds),
        "fractional_chromatic_exact": str(dual_sum),
        "primal_star_count": len(stars), "primal_cover_counts": cover,
        "dual_uniform_weight": "1/5", "dual_ok": dual_ok,
        "3_colorable": col3, "4_colorable": col4,
        "weighted_bound_q2_D0": weighted_bound_holds,
        "fractional_ratio": str(ratio),
        "separation": "chi_f=3 <= (q+1)q^D=3 satisfies the weighted-collision necessary condition at q=2,D=0, yet KG(6,2) is 4-chromatic and therefore has no D=0 realization (which equals 3-colourability).",
    }


def named_graph_checks() -> dict:
    # C5: chi=3, chi_f=5/2, alpha=2 (vertex-transitive)
    n=5; c5=set()
    for i in range(5): c5.add((i,(i+1)%5) if i<(i+1)%5 else ((i+1)%5,i))
    c5=frozenset(c5)
    c5_alpha=max_independent_size(n,c5)
    c5_3=three_colorable(n,c5)
    # primal fractional coloring of C5: 5 independent sets of size 2 (maximal) each weight 1/2
    inds5=independent_sets(n,c5)
    max5=[m for m in inds5 if m.bit_count()==2]
    cover5=[sum(1 for m in max5 if (m>>v)&1) for v in range(5)]
    c5_chi_f_ub=Fraction(len(max5),2)  # 5 * 1/2 = 5/2
    # dual uniform weight 1/2: every independent set size<=2 => weight<=1; sum=5/2
    c5_chi_f_lb=Fraction(n,2)
    c5_ok=(c5_alpha==2 and c5_3 and cover5==[2]*5 and c5_chi_f_ub==c5_chi_f_lb==Fraction(5,2))
    # K3, K4
    k3={ (0,1),(0,2),(1,2) }
    k4={ (i,j) for i in range(4) for j in range(i+1,4) }
    k3_ok=(max_independent_size(3,k3)==1 and three_colorable(3,k3) and
           d0_homomorphism_feasible(3,k3,[{0,1,2}]*3))
    k4_ok=(not three_colorable(4,k4) and not d0_homomorphism_feasible(4,k4,[{0,1,2}]*3) and
           max_independent_size(4,k4)==1)
    return {"ok": c5_ok and k3_ok and k4_ok,
            "C5": {"alpha": c5_alpha, "three_colorable": c5_3, "chi_f": str(c5_chi_f_ub),
                   "maximal_independent_sets": len(max5), "primal_cover": cover5},
            "K3_D0_feasible": k3_ok, "K4_D0_infeasible": k4_ok}


def weighted_recurrence_checks() -> dict:
    """Verify the weighted-collision algebra exactly for q,D grids."""
    rows=[]; ok=True
    for q in CAPS["weighted_recurrence_q"]:
        for D in CAPS["weighted_recurrence_D"]:
            # equality test for arbitrary W/alpha: limit condition W/q^(D+1) <= (1+1/q) alpha
            # is equivalent to W <= (q+1) q^D alpha; check representative integer ratio example
            alpha=Fraction(3); W=Fraction((q+1)*(q**D))*alpha
            lower=W/Fraction(q**(D+1))
            lim=Fraction(1)+Fraction(1,q)
            eq=(lower==lim*alpha)
            viol=(W+1)/Fraction(q**(D+1)) > lim*alpha
            ok=ok and eq and viol
            rows.append({"q":q,"D":D,"W":str(W),"alpha":str(alpha),
                         "bound_ratio":str(lower/alpha),"violation_on_plus_one":viol})
    return {"ok":ok and len(rows)==len(CAPS["weighted_recurrence_q"])*len(CAPS["weighted_recurrence_D"]),
            "rows":rows,
            "note": "For all q>=2, alpha>=0, W/q^(D+1) <= (1+1/q)alpha iff W <= (q+1)q^D alpha; weights are arbitrary nonnegative (linearity of collision sum)."}



def grotzsch_and_w5_separations() -> dict:
    """Exact fractional/chromatic checks for the 11-vertex Grötzsch graph and
    the 6-vertex odd wheel W_5.

    Grötzsch (Mycielski of C5) is 4-chromatic but has exact fractional
    chromatic number 29/10 < 3, giving a smaller separation than KG(6,2).
    W_5 has exact fractional chromatic 7/2 (join K1 + C5); its uniform ratio
    |V|/alpha = 3 is only a lower bound, not chi_f, so W_5 is not a separation
    for the q=2,D=0 threshold 3.
    """
    def solve_primal_dual(n,edges,primal,dual):
        inds=independent_sets(n,edges)
        is_ind=set(inds)
        # primal: all masks independent; weights sum = total; every vertex covered >=1
        coverage=[Fraction(0)]*n; total=Fraction(0)
        ok=True
        for mask,w in primal:
            if mask not in is_ind or w<0: ok=False
            total+=w
            for v in range(n):
                if (mask>>v)&1: coverage[v]+=w
        if any(c<1 for c in coverage): ok=False
        # dual: nonnegative weights; every independent set has weight <=1; sum = total
        if any(y<0 for y in dual): ok=False
        max_w=Fraction(0)
        for m in inds:
            ww=sum(dual[v] for v in range(n) if (m>>v)&1)
            if ww>max_w: max_w=ww
        if max_w>1: ok=False
        if sum(dual)!=total: ok=False
        return {"ok":ok,"primal_total":str(total),"coverage":[str(x) for x in coverage],
                "dual_sum":str(sum(dual)),"dual_max_independent_weight":str(max_w),
                "independent_sets":len(inds)}
    # Groetzsch: 0..4 rim C5, 5..9 copies, 10 apex
    ge=set()
    for i in range(5):
        j=(i+1)%5
        ge.add(tuple(sorted((i,j))))
        ge.add(tuple(sorted((i,5+j))))
        ge.add(tuple(sorted((j,5+i))))
        ge.add((5+i,10))
    g=norm_edges(11,ge)
    g_primal=[(165,Fraction(3,10)),(297,Fraction(3,10)),(330,Fraction(3,10)),
              (594,Fraction(3,10)),(660,Fraction(3,10)),(992,Fraction(2,5)),
              (1029,Fraction(1,5)),(1033,Fraction(1,5)),(1034,Fraction(1,5)),
              (1042,Fraction(1,5)),(1044,Fraction(1,5))]
    g_dual=[Fraction(3,10)]*5+[Fraction(1,5)]*5+[Fraction(2,5)]
    gs=solve_primal_dual(11,g,g_primal,g_dual)
    g3=three_colorable(11,g); g4=k_colorable(11,g,4)
    gs.update({"chi_f":str(Fraction(29,10)),"chi":4 if (not g3 and g4) else None,
               "3_colorable":g3,"4_colorable":g4})
    gs["ok"]=gs["ok"] and (not g3) and g4
    # Odd wheel W5: 0..4 rim C5, hub 5
    we=set((5,i) for i in range(5))|{tuple(sorted((i,(i+1)%5))) for i in range(5)}
    w=norm_edges(6,we)
    # W5 join K1+C5: chi_f = 1 + 5/2 = 7/2; primal hub1 + five rim pairs each 1/2
    w_primal=[(1<<5,Fraction(1))]+[(sum(1<<i for i in pair),Fraction(1,2)) for pair in [(0,2),(1,3),(2,4),(3,0),(4,1)]]
    w_dual=[Fraction(1,2)]*5+[Fraction(1)]
    ws=solve_primal_dual(6,w,w_primal,w_dual)
    w3=three_colorable(6,w); w4=k_colorable(6,w,4)
    ws.update({"chi_f":"7/2","uniform_n_over_alpha":"3","chi":4 if (not w3 and w4) else None,
               "3_colorable":w3,"4_colorable":w4,
               "note":"W5 has chi_f=7/2, not 3; uniform ratio n/alpha=3 is only a lower bound, so W5 is not a separation for threshold 3."})
    ws["ok"]=ws["ok"] and (not w3) and w4
    return {"ok":gs["ok"] and ws["ok"],"grotzsch_11_vertex":gs,"odd_wheel_w5":ws,
            "note":"Explicit 11-vertex Groetzsch graph separates chi_f=29/10<3 from chi=4 at q=2,D=0; W5 is checked and corrected (chi_f=7/2)."}

def build_all():
    c2=d0_partition_graph_2()
    d0=d0_exhaustive_q2()
    a3=d0_affine_q3()
    kg=kg62_separation()
    named=named_graph_checks()
    wr=weighted_recurrence_checks()
    gs=grotzsch_and_w5_separations()
    checks={
        "d0_partition_graph_q2": {
            "ok": c2["ok"], "row": c2,
            "note": "Three balanced binary partitions of 4 points; all distinct pairs orthogonal; Orth_2=K3."},
        "d0_exhaustive_q2_3colourability": d0,
        "d0_affine_q3_partial": a3,
        "kg62_fractional_vs_chromatic_separation": kg,
        "named_graph_checks": named,
        "weighted_fractional_chromatic_bound_algebra": wr,
        "grotzsch_and_w5_separations": gs,
    }
    passed=sum(1 for v in checks.values() if v["ok"])
    return {"checks":checks,
            "open_frontier": {
                "general_characterization": "For arbitrary graph H and q,D, exact causal feasibility remains between weighted/fractional chromatic condition (necessary) and ordinary chromatic sufficiency; general invariant unknown.",
                "D0_general_q": "D=0 feasibility is exact graph homomorphism into Orth_q; for q=2 this is 3-colourability; general Orth_q homomorphism complexity/classification open.",
                "time_memory": "Time-varying encoders and finite-state memory bounds at D=0 reduce to partition assignment; D>0 graph tradeoffs with memory remain open.",
            },
            "summary":{"check_count":len(checks),"checks_passed":passed,
                       "failed_checks":[k for k,v in checks.items() if not v["ok"]]}}
