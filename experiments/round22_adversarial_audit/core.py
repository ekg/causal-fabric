"""Independent adversarial recomputations for Round-22 central claims."""
from __future__ import annotations
from fractions import Fraction
from itertools import combinations, permutations, product


def partitions(n):
    out = []
    def go(i, cur, mx):
        if i == n:
            out.append(tuple(cur)); return
        for c in range(mx + 1):
            cur.append(c); go(i + 1, cur, max(mx, c + 1)); cur.pop()
    go(0, [], 0)
    return out


def meet(p, q):
    return len({(p[i], q[i]) for i in range(len(p))}) == len(p)


def k4_forbidden_min():
    ps = [p for p in partitions(4) if len(set(p)) >= 2]
    q = [len(set(p)) for p in ps]
    compat = [[meet(ps[i], ps[j]) for j in range(len(ps))] for i in range(len(ps))]
    best = None
    for i in range(len(ps)):
        for j in range(len(ps)):
            if not compat[i][j]: continue
            for k in range(len(ps)):
                if not (compat[i][k] and compat[j][k]): continue
                for l in range(len(ps)):
                    if compat[i][l] and compat[j][l] and compat[k][l]:
                        prod = q[i]*q[j]*q[k]*q[l]
                        if best is None or prod < best: best = prod
    return best


def k3_t1_threshold_check():
    # state count 4, graph K3; half cover all-half x2=1; chi=3 -> dir threshold1;
    # v1 empty => affine threshold1; required1. Verify partitions actual directions 3 matchings.
    ps = partitions(4)
    dirs = []
    for p in ps:
        counts = sorted([p.count(0), p.count(1)])
        if len(set(p)) == 2 and p.count(0) == 2 and p.count(1) == 2:
            dirs.append(p)
    pairwise = any(meet(p, q) and meet(p, r) and meet(q, r)
                   for p, q, r in combinations(dirs, 3))
    return {"required_t_expected": 1, "pairwise_ok": pairwise,
            "balanced_binary_partition_count": len(dirs)}


def prime_power_star_min(p=3,t=1):
    N = p ** (2*t)
    best = None
    for m in range(2, N+1):
        val = m*m*((N+m-1)//m)
        if best is None or val < best: best = val
    return best, 2*N


def xor_enum(t):
    n = 1 << t
    ps = partitions(n)
    best = None
    for p in ps:
        for q in ps:
            seen = {}
            ok = True
            for x in range(n):
                for y in range(n):
                    k = (p[x],q[y]); v = (x+y)%n
                    if k in seen and seen[k] != v: ok=False; break
                    seen[k]=v
                if not ok: break
            if ok:
                prod = len(set(p))*len(set(q))
                if best is None or prod < best: best = prod
    return best, n


def zy_witness():
    H = {():0,(0,):2,(1,):2,(2,):2,(3,):2,(0,1):4,
         (0,2):3,(0,3):3,(1,2):3,(1,3):3,(2,3):3,
         (0,1,2):4,(0,1,3):4,(0,2,3):4,(1,2,3):4,(0,1,2,3):4}
    h = {frozenset(k):Fraction(v) for k,v in H.items()}
    subs=[frozenset(c) for r in range(5) for c in combinations(range(4),r)]
    shannon=all(h[A]+h[B]>=h[A&B]+h[A|B] for A in subs for B in subs)
    def I(A,B,C=frozenset()):
        A,B,C=frozenset(A),frozenset(B),frozenset(C)
        if C: return h[A|C]+h[B|C]-h[A|B|C]-h[C]
        return h[A]+h[B]-h[A|B]
    val=I((0,),(1,))+I((0,),(2,3))+3*I((2,),(3,),(0,))+I((2,),(3,),(1,))-2*I((2,),(3,))
    return shannon and val == -1


def vamos():
    nb={frozenset((0,1,2,3)),frozenset((0,1,4,5)),frozenset((0,1,6,7)),frozenset((2,3,4,5)),frozenset((2,3,6,7))}
    def r(S):
        S=frozenset(S)
        if len(S)<=3:return len(S)
        if len(S)==4 and S in nb:return 3
        return min(4,len(S))
    subs=[frozenset(c) for k in range(9) for c in combinations(range(8),k)]
    submod=all(r(A)+r(B)>=r(A&B)+r(A|B) for A in subs for B in subs)
    A,B,C,D=frozenset((0,1)),frozenset((2,3)),frozenset((4,5)),frozenset((6,7))
    lhs=r(A|B)+r(A|C)+r(A|D)+r(B|C)+r(B|D)
    rhs=r(A)+r(B)+r(C|D)+r(A|B|C)+r(A|B|D)
    return submod and lhs==15 and rhs==16


def ac_path_all():
    def rel(m): return {(a,b) for a in (0,1) for b in (0,1) if m&(1<<(2*a+b))}
    mism=0
    for m1 in range(16):
        for m2 in range(16):
            r1,r2=rel(m1),rel(m2); d=[{0,1},{0,1},{0,1}]; changed=True
            while changed:
                changed=False
                for u,v,rr in ((0,1,r1),(1,2,r2)):
                    nu={a for a in d[u] if any((a,b) in rr for b in d[v])}
                    nv={b for b in d[v] if any((a,b) in rr for a in d[u])}
                    if nu!=d[u] or nv!=d[v]: d[u],d[v],changed=nu,nv,True
            sols=any((a[0],a[1]) in r1 and (a[1],a[2]) in r2 for a in product((0,1),repeat=3))
            if all(d)!=sols: mism+=1
    return mism==0


def layout_conflict():
    G1=[(0,1),(1,2),(2,3)]; G2=[(0,2),(2,1),(1,3)]
    def cost(p,G):
        pos={v:i for i,v in enumerate(p)}
        return sum(abs(pos[u]-pos[v]) for u,v in G)
    ps=list(permutations(range(4)))
    m1=min(cost(p,G1) for p in ps); m2=min(cost(p,G2) for p in ps)
    comb=min(cost(p,G1)+cost(p,G2) for p in ps)
    return m1==3 and m2==3 and comb==8
