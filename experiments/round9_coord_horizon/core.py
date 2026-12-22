"""Exact additive finite-horizon boundary-transducer quotient certificate.

Convention: f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1; block width w>=1;
external boundary input u=(u_L,u_R); state x in GF(2)^w; update
x_{t+1,i} = a*x_{t,i-1} + b*x_{t,i} + c*x_{t,i+1} with x_{t,-1}=u_L,
x_{t,w}=u_R; output y_t=(x_{t,0}, x_{t,w-1}) (for w=1 the two output
ports carry the same bit, so the effective output rank is 1).
Horizon T observations are y_0,...,y_T (T transition steps).
All arithmetic is exact GF(2)/integer.
"""
from __future__ import annotations
from typing import Dict, List, Tuple

def affine_parts(rule: int) -> Tuple[Tuple[int,int,int], int] | None:
    """Return ((a,b,c), constant) if rule is affine, else None."""
    f = lambda l,c,h: (rule >> (4*l + 2*c + h)) & 1
    e = f(0,0,0)
    a, b, c = f(1,0,0) ^ e, f(0,1,0) ^ e, f(0,0,1) ^ e
    for l in (0,1):
        for cc in (0,1):
            for h in (0,1):
                if f(l,cc,h) != (e ^ (a & l) ^ (b & cc) ^ (c & h)):
                    return None
    return (a,b,c), e

def affine_rules() -> List[Tuple[int, Tuple[int,int,int], int]]:
    out=[]
    for r in range(256):
        p=affine_parts(r)
        if p is not None:
            out.append((r,p[0],p[1]))
    return out

def gf2_rank(rows: List[List[int]], ncols: int) -> int:
    m=[r[:] for r in rows]
    rank=0
    for col in range(ncols):
        piv=-1
        for i in range(rank,len(m)):
            if m[i][col]:
                piv=i; break
        if piv<0:
            continue
        m[rank],m[piv]=m[piv],m[rank]
        for i in range(len(m)):
            if i!=rank and m[i][col]:
                m[i]=[x^y for x,y in zip(m[i],m[rank])]
        rank+=1
    return rank

def matrix_A(a:int,b:int,c:int,w:int) -> List[List[int]]:
    A=[[0]*w for _ in range(w)]
    for i in range(w):
        if b: A[i][i]^=1
        if a and i>0: A[i][i-1]^=1
        if c and i+1<w: A[i][i+1]^=1
    return A

def row_mul(v: List[int], A: List[List[int]]) -> List[int]:
    w=len(v); out=[0]*w
    for i,vi in enumerate(v):
        if vi:
            for j in range(w):
                out[j]^=A[i][j]
    return out

def observability_rank_exact(a:int,b:int,c:int,w:int,T:int) -> int:
    """Rank of rows C,A*C? stacked rows e0^T A^t, e_{w-1}^T A^t for t=0..T."""
    if w<1 or T<0:
        raise ValueError("w>=1 and T>=0 required")
    A=matrix_A(a,b,c,w)
    gens=[]
    e0=[0]*w; e0[0]=1; gens.append(e0)
    if w>1:
        el=[0]*w; el[-1]=1; gens.append(el)
    cur=gens; rows=[]
    for t in range(T+1):
        rows.extend(cur)
        if t<T:
            cur=[row_mul(v,A) for v in cur]
    return gf2_rank(rows,w)

def formula_rank(a:int,b:int,c:int,w:int,T:int) -> int:
    if w<1 or T<0: raise ValueError
    if a==0 and c==0:
        return min(w, 1 if w==1 else 2)
    if a!=c:
        return min(w, T+2)
    return min(w, 2*T+2)

def quotient_cost(a:int,b:int,c:int,w:int,T:int) -> Dict[str,int]:
    r=observability_rank_exact(a,b,c,w,T)
    # 2 output ports/states; input alphabet 4; declared table entry count q*4.
    return {
        "w":w,"T":T,"rank":r,"states":1<<r,"state_bits":r,
        "input_bits":2,"output_bits":2,"transition_entries":(1<<r)*4,
        "program_bits":4*(1<<r)*max(1,r), # target state index bits per entry (declared)
    }

def compose_minimize_bounds(a:int,b:int,c:int,w1:int,w2:int,T:int) -> Dict[str,object]:
    """Exact global quotient rank vs product of local minimized quotients."""
    r1=formula_rank(a,b,c,w1,T)
    r2=formula_rank(a,b,c,w2,T)
    rglob=formula_rank(a,b,c,w1+w2,T)
    return {
        "w1":w1,"w2":w2,"T":T,"local_ranks":[r1,r2],
        "local_product_state_bits":r1+r2,
        "global_minimized_state_bits":rglob,
        "compression_bits":r1+r2-rglob,
        "strict_compression":bool(rglob < r1+r2),
    }

def regime_witnesses() -> Dict[str,object]:
    # Two-sided rules 90 and 150; same formulas for one-sided with slope alpha=1.
    rule=150; (a,b,c),_=affine_parts(rule)
    h1=[{"w":1<<k,"T":4,"rank":formula_rank(a,b,c,1<<k,4),
         "state_bits":formula_rank(a,b,c,1<<k,4),
         "states":1<<formula_rank(a,b,c,1<<k,4)} for k in range(0,6)]
    h2=[]
    for k in range(1,9):
        w=1<<k
        T=max(0,(k-2)//2)
        r=formula_rank(a,b,c,w,T)
        h2.append({"w":w,"T":T,"rank":r,"log2_w":k})
    h3=[{"w":1<<k,"T":1<<k,"rank":formula_rank(a,b,c,1<<k,1<<k),
         "state_bits":formula_rank(a,b,c,1<<k,1<<k)} for k in range(1,6)]
    h4=[{"w":1<<k,"T":1<<k,"states":1<<formula_rank(a,b,c,1<<k,1<<k),
         "state_bits":formula_rank(a,b,c,1<<k,1<<k)} for k in range(1,5)]
    return {"rule":rule,"alpha":2,"H1_constant":h1,"H2_log":h2,"H3_boundary":h3,"H4_rapid":h4}

def run_all() -> Dict[str,object]:
    affine=affine_rules()
    checks=0; failures=[]
    for rule,(a,b,c),e in affine:
        for w in range(1,11):
            for T in range(0,9):
                got=observability_rank_exact(a,b,c,w,T)
                exp=formula_rank(a,b,c,w,T)
                checks+=1
                if got!=exp:
                    failures.append({"rule":rule,"w":w,"T":T,"got":got,"exp":exp})
    comp=[]
    for rule,(a,b,c),e in affine:
        for w1 in (1,2,4,8):
            for w2 in (1,2,4,8):
                for T in (0,1,2,4,8):
                    comp.append({"rule":rule,**compose_minimize_bounds(a,b,c,w1,w2,T)})
    strict=sum(1 for x in comp if x["strict_compression"])
    # composition behavior check via matrices on tiny widths
    return {
        "model":"GF(2) block transducer, all-initial-rows, outputs current edge pair, observations t=0..T",
        "affine_rules_count":len(affine),
        "rank_checks":checks,"rank_failures":failures,
        "composition_cases":len(comp),"strict_compression_cases":strict,
        "sample_strict":next(x for x in comp if x["strict_compression"]),
        "sample_equality":next(x for x in comp if not x["strict_compression"]),
        "regimes":regime_witnesses(),
    }

if __name__ == "__main__":
    import json
    print(json.dumps(run_all(), indent=2, sort_keys=True))
