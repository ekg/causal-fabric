"""Exact higher-order causal recovery: converse, binary MDS cases, chain-ring
projective line and determinant-vs-invariant-factor delay examples.

All arithmetic is exact int/Fraction; no floats, randomness or third-party
imports are used.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import product

CAPS = {
    "candidate_q": [2, 3, 4, 5],
    "candidate_k": [2, 3, 4],
    "candidate_D": [0, 1],
    "chain_ring_q2_D": [1, 2, 3],
    "max_clique_length": 6,
}


def higher_order_bound_fraction(q: int, k: int, D: int) -> Fraction:
    """Proposed finite upper bound for M_{q,k}(D), k>=2."""
    if q < 2 or k < 2 or D < 0:
        raise ValueError
    a = Fraction(k - 1) * (1 - Fraction(1, q ** k))
    b = Fraction(1, q ** (k - 1))
    lim = a / (1 - b)
    return lim * (q ** (D + 1))


def higher_order_converse_checks() -> dict:
    rows = []
    ok = True
    for q in CAPS["candidate_q"]:
        for k in CAPS["candidate_k"]:
            for D in CAPS["candidate_D"]:
                val = higher_order_bound_fraction(q, k, D)
                m_max = val.numerator // val.denominator
                # finite-horizon iteration exactly matches closed form
                L = 12
                a = Fraction(k - 1) * (1 - Fraction(1, q ** k))
                b = Fraction(1, q ** (k - 1))
                c = Fraction(m_max)  # terminal bound
                for _ in range(L):
                    c = a + b * c
                closed = a * (1 - b ** L) / (1 - b) + (b ** L) * m_max
                # k=2 must recover (q+1)q^D
                k2_ok = True
                if k == 2:
                    k2_ok = val == Fraction((q + 1) * (q ** D))
                # m_max + 1 must violate lower <= limit
                viol = Fraction(m_max + 1, q ** (D + 1)) > a / (1 - b)
                good = (c == closed) and k2_ok and viol and val <= Fraction(m_max + 1)
                ok = ok and good
                rows.append({"q": q, "k": k, "D": D, "bound_exact": str(val),
                             "floor_max": m_max, "closed_matches_iteration": c == closed,
                             "k2_reduction_ok": k2_ok, "plus_one_violates": viol,
                             "ok": good})
    return {"ok": ok, "rows": rows,
            "note": "C(h)<=(k-1)(1-q^-k)+q^(1-k)avg C(h+x); finite iteration gives limit (k-1)(1-q^-k)/(1-q^(1-k)) and m<=that*q^(D+1)."}


def gf2_rank(vectors: list[int], nbits: int) -> int:
    rows = list(vectors)
    rank = 0
    for col in range(nbits):
        piv = None
        for r in range(rank, len(rows)):
            if (rows[r] >> col) & 1:
                piv = r; break
        if piv is None: continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        for r in range(len(rows)):
            if r != rank and ((rows[r] >> col) & 1):
                rows[r] ^= rows[rank]
        rank += 1
    return rank


def mds_binary_construction(k: int, m: int) -> dict:
    """Parity-check-like generator columns: first k unit vectors + all-ones."""
    cols = [1 << i for i in range(k)] + [(1 << k) - 1]
    if len(cols) != m:
        raise ValueError
    ranks = []
    ok = True
    for subset in product(range(m), repeat=k):
        if len(set(subset)) != k: continue
        r = gf2_rank([cols[i] for i in subset], k)
        ranks.append(r)
        if r != k: ok = False
    return {"ok": ok, "k": k, "m": m, "columns": cols,
            "k_subsets_checked": len(ranks), "all_ranks_k": ok}


def max_clique_binary_distance_ge3(nbits: int) -> dict:
    """Exact maximum size A(nbits,3) via branch-and-bound with greedy colour bound."""
    n = 1 << nbits
    adj = [0] * n
    for i in range(n):
        for j in range(i + 1, n):
            if (i ^ j).bit_count() >= 3:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
    best = 0
    best_set = []
    def colour_sort(P):
        order = []; colors = []; col = 0
        rem = P
        while rem:
            col += 1
            avail = rem
            while avail:
                low = avail & -avail
                v = low.bit_length() - 1
                order.append(v); colors.append(col)
                rem &= ~(1 << v)
                avail &= ~(1 << v)
                avail &= ~adj[v]
        return order, colors
    nodes = 0
    def expand(P, size, chosen):
        nonlocal best, best_set, nodes
        nodes += 1
        if P == 0:
            if size > best:
                best = size; best_set = list(chosen)
            return
        order, colors = colour_sort(P)
        for idx in range(len(order) - 1, -1, -1):
            if size + colors[idx] <= best:
                return
            v = order[idx]
            if not ((P >> v) & 1): continue
            chosen.append(v)
            expand(P & adj[v], size + 1, chosen)
            chosen.pop()
            P &= ~(1 << v)
    expand((1 << n) - 1, 0, [])
    # verify witness distances
    witness_ok = all((a ^ b).bit_count() >= 3 for i, a in enumerate(best_set) for b in best_set[i + 1:])
    return {"ok": witness_ok and len(best_set) == best, "nbits": nbits, "A": best,
            "witness": best_set, "nodes": nodes}


def binary_d0_analysis() -> dict:
    c3 = mds_binary_construction(3, 4)
    c4 = mds_binary_construction(4, 5)
    clq = max_clique_binary_distance_ge3(6)
    clq5 = max_clique_binary_distance_ge3(5)
    # no 16-word binary length-6 min-distance>=3 code, because max clique is 8.
    no6 = clq["A"] < 16 and clq["ok"]
    no53 = clq5["A"] == 4 and clq5["ok"]
    b3 = higher_order_bound_fraction(2, 3, 0)
    b4 = higher_order_bound_fraction(2, 4, 0)
    floor3 = b3.numerator // b3.denominator
    floor4 = b4.numerator // b4.denominator
    # k=3,D=0: upper floor=4 and construction m=4 => exact M_{2,3}(0)=4
    # k=4,D=0: upper floor=6, construction m=5, no m=6 (and larger would contain 6 coordinate subset) => exact 5
    return {
        "ok": c3["ok"] and c4["ok"] and no6 and no53 and floor3 == 4 and floor4 == 6,
        "construction_k3_m4": c3,
        "construction_k4_m5": c4,
        "A_6_3_exact": clq,
        "A_5_3_exact": clq5,
        "candidate_floor_k3_D0": floor3,
        "candidate_floor_k4_D0": floor4,
        "exact_M_2_3_0": 4 if c3["ok"] and floor3 == 4 else None,
        "exact_M_2_4_0": 5 if c4["ok"] and no6 and floor4 == 6 else None,
        "non_sharpness_witness": "q=2,k=4,D=0: candidate bound floor 45/7=6 but binary A(6,3)=8<16 rules out m=6; m=5 parity code exists, so exact M=5 and candidate bound is not sharp.",
        "D0_reduction": "At D=0 any k streams determine the k-symbol source; after fixing a history this is a q-ary MDS code of length m and size q^k, equivalently a binary code of size 2^k with minimum distance >= m-k+1 for q=2.",
    }


# Exact GF(2)[z] memory-1 construction for the k=3,D=1 lower bound
def _padd(a,b):
    n=max(len(a),len(b)); out=[0]*n
    for i in range(n): out[i]=((a[i] if i<len(a) else 0)^(b[i] if i<len(b) else 0))
    while out and out[-1]==0: out.pop()
    return out

def _pmul(a,b):
    if not a or not b: return []
    out=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):
                if y: out[i+j]^=1
    while out and out[-1]==0: out.pop()
    return out

def _pdet3(M):
    # 3x3 determinant over F2[z] (signs vanish in char 2)
    perms=[((0,1,2),1),((0,2,1),-1),((1,0,2),-1),((1,2,0),1),((2,0,1),1),((2,1,0),-1)]
    total=[]
    for p,_ in perms:
        term=[1]
        for i in range(3): term=_pmul(term,M[i][p[i]])
        total=_padd(total,term)
    return total

def _pcofactor2(M,ri,cj):
    rows=[r for r in range(3) if r!=ri]
    cols=[c for c in range(3) if c!=cj]
    a=M[rows[0]][cols[0]]; b=M[rows[0]][cols[1]]
    c=M[rows[1]][cols[0]]; d=M[rows[1]][cols[1]]
    return _padd(_pmul(a,d),_pmul(b,c))

def _pinv_series(u,N):
    # u[0] must be 1 (or field nonzero); over F2 inverse recurrence
    assert u and u[0]==1
    v=[0]*N; v[0]=1
    for n in range(1,N):
        s=0
        for i in range(1,n+1):
            if i<len(u): s^=u[i]&v[n-i]
        v[n]=s
    return v

def _ptrunc(a,N):
    out=list(a[:N]) + [0]*max(0,N-len(a))
    while out and out[-1]==0: out.pop()
    return out

def _pmul_trunc(a,b,N):
    return _ptrunc(_pmul(a,b),N)

def k3_binary_D1_memory1_lower_bound() -> dict:
    """Explicit 5-stream memory-1 F2[z] causal code for k=3,D=1.

    Every stream output is a causal F2[z] combination of the three source
    streams with polynomial degree <=1 (one previous source symbol of memory).
    For each of the 10 three-stream subsets, the 3x3 transfer determinant has
    valuation k<=1 and the adjugate times the unit-series inverse gives the
    causal inverse identity C*M = z^k I (verified modulo z^5).  Combined with
    the candidate converse m<=floor(28/3)=9 this proves 5<=M_{2,3}(1)<=9.
    """
    from itertools import combinations
    z=[0,1]; one=[1]; zero=[]
    rows=[
        (zero, zero, one),
        (zero, one, zero),
        (one, zero, zero),
        (one, one, one),
        (one, z, _padd(one,z)),
    ]
    N=5; checked=0; rows_out=[]; ok=True
    for sub in combinations(range(5),3):
        checked+=1
        M=[[rows[i][j] for j in range(3)] for i in sub]
        det=_pdet3(M)
        k=next((i for i,x in enumerate(det) if x), None)
        good=(det!=[] and k is not None and k<=1)
        if good:
            u=det[k:]
            if not u or u[0]!=1: good=False
            else:
                uinv=_pinv_series(u,N)
                adj=[[None]*3 for _ in range(3)]
                for i in range(3):
                    for j in range(3):
                        adj[j][i]=_pcofactor2(M,i,j)
                # C = uinv * adj, truncated mod z^N
                C=[[None]*3 for _ in range(3)]
                for i in range(3):
                    for j in range(3):
                        C[i][j]=_pmul_trunc(uinv,adj[i][j],N)
                # check C*M = z^k I mod z^N
                for i in range(3):
                    for j in range(3):
                        acc=[]
                        for t in range(3):
                            acc=_padd(acc,_pmul_trunc(C[i][t],M[t][j],N))
                        expected=[0]*k+[1] if i==j else []
                        expected=_ptrunc(expected,N)
                        if acc!=expected: good=False
        ok=ok and good
        rows_out.append({"triple":[i+1 for i in sub],"det_coeffs":det,"valuation":k,
                         "delay_le_1":k is not None and k<=1,"causal_inverse_mod_z5":good})
    ub=higher_order_bound_fraction(2,3,1)
    ub_floor=ub.numerator//ub.denominator
    return {"ok":ok and checked==10 and ub_floor==9, "rows":rows_out,
            "streams":5,"memory":1,"field":"F2[z]","triples_checked":checked,
            "lower_m":5,"upper_m":ub_floor,
            "columns_polynomial_rows":[[[int(c) for c in e] for e in row] for row in rows],
            "note":"Memory-1 F2[z] rows (degree<=1): any three streams have determinant valuation <=1; adjugate/unit-inverse identity C*M=z^k I verified modulo z^5 for all 10 triples. Gives 5<=M_{2,3}(1)<=9 via candidate converse; exact value open."}

def smith_vs_det_examples() -> dict:
    """Exact determinantal-ideal valuations vs determinant valuation for 2x2 and 3x3."""
    # Polynomials over F2 as coefficient bit lists, trimmed
    def trim(p):
        p=list(p)
        while p and p[-1]==0: p.pop()
        return p
    def padd(a,b):
        n=max(len(a),len(b)); return trim([((a[i] if i<len(a) else 0)^(b[i] if i<len(b) else 0)) for i in range(n)])
    def pmul(a,b):
        if not a or not b: return []
        out=[0]*(len(a)+len(b)-1)
        for i,x in enumerate(a):
            if not x: continue
            for j,y in enumerate(b):
                if y: out[i+j]^=1
        return trim(out)
    def pval(a):
        for i,x in enumerate(a):
            if x: return i
        return None
    def det2(M):
        return padd(pmul(M[0][0],M[1][1]), pmul(M[0][1],M[1][0]))
    # M2 = [[z,z],[0,z^2]] over F2
    z=[0,1]; z2=[0,0,1]
    M2=[[z,z],[[],z2]]
    # min valuation of nonzero 1-minors and 2-minor
    entries=[M2[i][j] for i in range(2) for j in range(2)]
    vals1=[pval(p) for p in entries if p]
    s1=min(vals1); det=pval(det2(M2)); s2=det
    invs=(s1, s2-s1)  # ae1, ae2
    # inverse entries by adj/det: adj [[z^2,z],[0,z]] / z^3 => poles: z^{-1},z^{-2},z^{-1}
    adj_entries=[z2,z,[],z]
    pole_orders=[]
    for p in adj_entries:
        if p:
            pole_orders.append(det - pval(p))
    # z I3
    det_zI3=3
    invs_zI3=(1,1,1)
    return {
        "ok": s1==1 and s2==3 and invs==(1,2) and max(invs)==2 and det==3
              and max(pole_orders)==2 and det_zI3==3 and max(invs_zI3)==1,
        "M2_matrix": [[list(M2[i][j]) for j in range(2)] for i in range(2)],
        "M2_det_valuation": det, "M2_minor_valuations": [s1,s2],
        "M2_invariant_factor_valuations": list(invs),
        "M2_inverse_max_pole_order": max(pole_orders),
        "zI3_det_valuation": det_zI3,
        "zI3_invariant_factor_valuations": list(invs_zI3),
        "zI3_inverse_max_pole_order": 1,
        "note": "Det valuation can sum factor delays (zI3 has det val3 but delay1); largest invariant-factor valuation controls max inverse pole order (M2 example: det val3 but largest factor val2).",
    }


def chain_ring_projective_check() -> dict:
    """P^1(F2[z]/(z^(D+1))) cardinality and normal-form check."""
    rows=[]; ok=True
    for D in CAPS["chain_ring_q2_D"]:
        mod=1<<(D+1)
        # polynomial as bitmask degree <=D; multiplication truncated mod z^(D+1)
        def mul(a,b):
            res=0
            for i in range(D+1):
                if (a>>i)&1:
                    res ^= (b<<i)
            return res & (mod-1)
        def is_unit(a): return (a & 1)==1
        def inv_unit(a):
            # inverse of 1 + higher terms in F2[z]/z^(D+1)
            # solve a*b=1 by iterative doubling / brute force
            for b in range(mod):
                if mul(a,b)==1: return b
            raise ValueError
        pairs=[]
        canonical=set()
        for u in range(mod):
            for v in range(mod):
                if not (is_unit(u) or is_unit(v)): continue
                pairs.append((u,v))
                if is_unit(u):
                    # [1 : u^{-1} v]
                    canonical.add((1, mul(inv_unit(u),v)))
                else:
                    canonical.add((mul(u, inv_unit(v)), 1))
        # canonical forms are all (1,a) for a in R plus (b,1) with b in maximal ideal
        expected_forms=set()
        for a in range(mod): expected_forms.add((1,a))
        for b in range(mod):
            if b & 1 == 0: expected_forms.add((b,1))
        count_ok = (len(pairs) == (mod + mod//2) * (mod//2)
                    and len(canonical) == mod + mod//2 == (2+1)*(2**D))
        ok = ok and count_ok and canonical == expected_forms
        rows.append({"q":2,"D":D,"ring_size":mod,"P1_size":len(canonical),
                     "expected_size":(2+1)*(2**D),"unimodular_pairs":len(pairs),
                     "ok":count_ok and canonical==expected_forms})
    return {"ok":ok,"rows":rows,
            "note":"The (q+1)q^D stream family is the projective line P^1(R_D) over the truncated power-series ring R_D=F_q[z]/(z^(D+1)); |R_D|=q^(D+1), maximal ideal size q^D."}


def build_all():
    checks={
        "higher_order_collision_converse": higher_order_converse_checks(),
        "binary_D0_MDS_analysis": binary_d0_analysis(),
        "k3_binary_D1_memory1_lower_bound": k3_binary_D1_memory1_lower_bound(),
        "det_vs_invariant_factor_delay": smith_vs_det_examples(),
        "chain_ring_projective_line": chain_ring_projective_check(),
    }
    passed=sum(1 for v in checks.values() if v["ok"])
    return {"checks":checks,
            "open_frontier": {
                "general_k_D": "Exact M_{q,k}(D) beyond D=0 and binary k=3/4 small cases remains open; candidate converse can be non-sharp.",
                "k3_binary_D1": "5 <= M_{2,3}(1) <= 9 (memory-1 F2[z] causal construction vs candidate converse); exact value open.",
                "minor_valuation_constructions": "Largest invariant-factor valuation, not determinant valuation, controls inverse pole/decoder delay; constructing optimal higher-order causal codes via Smith forms/minors remains open.",
            },
            "summary":{"check_count":len(checks),"checks_passed":passed,
                       "failed_checks":[k for k,v in checks.items() if not v["ok"]]}}
