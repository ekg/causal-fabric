"""Independent exact reimplementation for foundation/CA audit."""
from __future__ import annotations
from collections import deque
from itertools import product

def parts4():
    out=[]
    def rec(p,mx):
        if len(p)==4: out.append(tuple(p)); return
        for c in range(mx+2): p.append(c); rec(p,max(mx,c)); p.pop()
    rec([0],0); return tuple(out)
P4=parts4()
def ncls(p): return len(set(p))
def md(a,b,n=4): return len(set(zip(a,b)))==n
def local_ok(inmaps,out):
    seen={}
    for x in range(len(out)):
        key=tuple(m[x] for m in inmaps)
        if key in seen and seen[key]!=out[x]: return False
        seen[key]=out[x]
    return True
def kernel_ok(inmaps,out):
    for x in range(len(out)):
        for y in range(len(out)):
            if all(m[x]==m[y] for m in inmaps) and out[x]!=out[y]: return False
    return True
def maps(n,a): return tuple(product(range(a),repeat=n))

def ring_mul(a,b,n):
    mask=(1<<n)-1; out=0; e=0; x=a&mask; b&=mask
    while x:
        if x&1:
            out ^= b if e==0 else (((b<<e)|(b>>(n-e)))&mask)
        x>>=1; e+=1
    return out&mask
def ring_pow(a,k,n):
    out=1; base=a&((1<<n)-1)
    while k:
        if k&1: out=ring_mul(out,base,n)
        base=ring_mul(base,base,n); k>>=1
    return out
def Pmask(n): return 1|(1<<1)|(1<<(n-1))
def Qmask(n):
    k=(n-1)//3; m=1
    for i in range(1,k+1):
        m|=1<<((3*i)%n); m|=1<<((-3*i)%n)
    return m&((1<<n)-1)
def order(P,n):
    cur=1
    for d in range(1,10000):
        cur=ring_mul(cur,P,n)
        if cur==1: return d
    return None
def bfs(n,cap=1000):
    P=Pmask(n); gens=[1<<1,1<<(n-1),P]
    # careful shift S = bit at 1; mask 2; for n=2 maybe but n>=4
    dist={1:0}; q=deque([1])
    while q:
        c=q.popleft()
        if len(dist)>cap: return None
        for g in gens:
            nxt=ring_mul(c,g,n)
            if nxt not in dist:
                dist[nxt]=dist[c]+1; q.append(nxt)
    return dist
