"""Independent exact checks for Round-21 graph/model extension audit."""

from __future__ import annotations

from fractions import Fraction
from itertools import permutations, product

MODS = {(2,2): [1,1,1], (2,3): [1,1,0,1], (3,2): [1,0,1]}

def parts4():
    out=[]
    def rec(p,mx):
        if len(p)==4: out.append(tuple(p)); return
        for c in range(mx+2):
            p.append(c); rec(p,max(mx,c)); p.pop()
    rec([0],0); return tuple(out)
P4=parts4()
def ncls(p): return len(set(p))
def md(a,b,n): return len(set(zip(a,b)))==n
def cl2(n): return 0 if n<=1 else (n-1).bit_length()

def to_ds(a,p,t):
    ds=[]
    for _ in range(t): ds.append(a%p); a//=p
    return ds
def from_ds(ds,p):
    v=0; m=1
    for d in ds: v+=(d%p)*m; m*=p
    return v
def pmod(ds,mod,p):
    t=len(mod)-1; ds=ds[:]
    while len(ds)>t and ds:
        deg=len(ds)-1; co=ds[deg]%p
        if co:
            sh=deg-t
            for i in range(t+1): ds[sh+i]=(ds[sh+i]-co*mod[i])%p
        ds.pop()
    while len(ds)<t: ds.append(0)
    return [x%p for x in ds[:t]]
def add(a,b,p,t):
    da,db=to_ds(a,p,t),to_ds(b,p,t)
    return from_ds([(x+y)%p for x,y in zip(da,db)],p)
def mul(a,b,p,t):
    if t==1: return a*b%p
    da,db=to_ds(a,p,t),to_ds(b,p,t)
    cv=[0]*(2*t-1)
    for i,x in enumerate(da):
        for j,y in enumerate(db):
            cv[i+j]=(cv[i+j]+x*y)%p
    return from_ds(pmod(cv,MODS[(p,t)],p),p)
def powf(a,e,p,t):
    r=1
    while e:
        if e&1: r=mul(r,a,p,t)
        a=mul(a,a,p,t); e>>=1
    return r
def field_ok(p,t):
    q=p**t
    return all(powf(a,q-1,p,t)==1 for a in range(1,q))
def dirs(p,t):
    q=p**t; N=q*q; out=[]
    for c in range(q):
        labs=[]
        for s in range(N):
            x,y=divmod(s,q); labs.append(add(x,mul(c,y,p,t),p,t))
        mp={}; can=[]
        for z in labs:
            if z not in mp: mp[z]=len(mp)
            can.append(mp[z])
        out.append(tuple(can))
    labs=[s%q for s in range(N)]; mp={}; can=[]
    for z in labs:
        if z not in mp: mp[z]=len(mp)
        can.append(mp[z])
    out.append(tuple(can)); return tuple(out)
def verify_dirs(p,t):
    D=dirs(p,t); q=p**t; N=q*q
    bad=[]
    for i in range(len(D)):
        if ncls(D[i])!=q: bad.append(('c',i))
        for j in range(i+1,len(D)):
            if not md(D[i],D[j],N): bad.append((i,j))
    return len(D),bad,field_ok(p,t)
def atlas(n):
    pairs=[(i,j) for i in range(n) for j in range(i+1,n)]; seen={}
    for mask in range(1<<len(pairs)):
        es=tuple(pairs[k] for k in range(len(pairs)) if (mask>>k)&1)
        best=None
        for pm in permutations(range(n)):
            c=tuple(sorted((min(pm[u],pm[v]),max(pm[u],pm[v])) for u,v in es))
            if best is None or c<best: best=c
        if best not in seen: seen[best]=(n,es)
    return tuple(seen.values())
def bip(n,edges):
    adj=[[] for _ in range(n)]
    for u,v in edges: adj[u].append(v); adj[v].append(u)
    col=[-1]*n
    for s in range(n):
        if col[s]!=-1: continue
        col[s]=0; st=[s]
        while st:
            v=st.pop()
            for u in adj[v]:
                if col[u]==-1: col[u]=1-col[v]; st.append(u)
                elif col[u]==col[v]: return False
    return True
