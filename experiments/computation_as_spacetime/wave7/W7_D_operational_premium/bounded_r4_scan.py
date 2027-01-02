"""Bounded filter-level diagnostic scan (R=4, A=1, all-shared two-component class).
BOUNDED DIAGNOSTIC ONLY -- not a theorem; not part of automated checks.
Observed single-run output is stored in r4_bounded_summary.json.  Brute-force
search was stopped per Wave-7 steering."""
import sys, itertools, json, time, collections
from itertools import combinations, product
R=4; Qm=(1<<R)-1

def partitions(n):
    def rec(i, blocks):
        if i==n: yield tuple(blocks); return
        bit=1<<i
        for j in range(len(blocks)):
            nb=list(blocks); nb[j]=nb[j]|bit
            yield from rec(i+1, nb)
        yield from rec(i+1, blocks+[bit])
    yield from rec(0, [])

PARTS=list(partitions(R))

def out_from_part(part):
    o=[0]*R
    for i,b in enumerate(part):
        for q in range(R):
            if (b>>q)&1: o[q]=i
    return tuple(o)

def orbit_covers(f):
    seen={0}; q=0
    while True:
        nxt=f[q]
        if nxt is None or nxt in seen: break
        seen.add(nxt); q=nxt
    return len(seen)==R

def all_partial_maps():
    for M in range(1<<R):
        qs=[q for q in range(R) if (M>>q)&1]
        for tgt in product(range(R), repeat=len(qs)):
            f=[None]*R
            for q,t in zip(qs,tgt): f[q]=t
            yield M,f

maps=[(M,f) for M,f in all_partial_maps() if orbit_covers(f)]
print("reachable partial maps", len(maps))

def cands_for(o_comp):
    cls={}
    for q in range(R): cls.setdefault(o_comp[q], []).append(q)
    cands=[]
    for v,qs in cls.items():
        for m in range(1,1<<len(qs)):
            X=0
            for i,q in enumerate(qs):
                if (m>>i)&1: X|=1<<q
            cands.append(X)
    return sorted(set(cands))

def ready(spec, X):
    b=0
    for q in range(R):
        if (X>>q)&1: b|=spec.masks[q]
    return b

def sigma(spec, X, a):
    b=0
    for q in range(R):
        if ((X>>q)&1) and ((spec.masks[q]>>a)&1):
            b|=1<<spec.step[q][a]
    return b

def build(mask, f, o0, o1):
    outputs=[(o0[q],o1[q]) for q in range(R)]
    step=[[q] for q in range(R)]
    masks=[0]*R
    for q in range(R):
        if (mask>>q)&1:
            masks[q]=1; step[q][0]=f[q]
    return R,1,masks,step,outputs

# cache candidate lists per o_comp tuple
cand_cache={}
def get_cands(o_comp):
    o=tuple(o_comp)
    if o not in cand_cache: cand_cache[o]=cands_for(o)
    return cand_cache[o]

def valid_families(cands, masks, step, spec_out, comp):
    # returns dict size-> list of frozenset/tuple of candidate indices? use tuples of support ints
    n=len(cands)
    # precompute sigma image for each X,a and containment target bitmask
    # A=1 always here
    img=[]
    for X in cands:
        Y=sigma_raw(X, masks, step)
        tm=0
        if Y:
            for j,Z in enumerate(cands):
                if (Y & ~Z)==0: tm|=1<<j
        img.append((Y,tm))
    res=collections.defaultdict(list)
    # enumerate subsets
    for sub in range(1,1<<n):
        u=0; ok=True
        # initial support contains q0: some candidate with bit0 and in sub
        has0=False
        for j in range(n):
            if (sub>>j)&1:
                X=cands[j]; u|=X
                if X&1: has0=True
        if u!=Qm or not has0: continue
        for j in range(n):
            if (sub>>j)&1:
                Y,tm=img[j]
                if Y and (tm & sub)==0:
                    ok=False; break
        if ok:
            res[sub.bit_count()].append(tuple(cands[j] for j in range(n) if (sub>>j)&1))
    return img, res

def sigma_raw(X, masks, step):
    b=0
    for q in range(R):
        if ((X>>q)&1) and masks[q]:
            b|=1<<step[q][0]
    return b

def comp_pair(X,Y,masks):
    I=X&Y
    if not I: return True
    if I.bit_count()!=1: return False
    q=(I&-I).bit_length()-1
    def rd(Z):
        b=0
        for x in range(R):
            if (Z>>x)&1: b|=masks[x]
        return b
    return (rd(X)&rd(Y))==masks[q]

t0=time.time()
stats=collections.Counter()
outcomes=collections.Counter()
interesting=[]
count=0
# group specs by (o0,o1) to reuse cands
for p0 in PARTS:
    o0=out_from_part(p0)
    c0=get_cands(o0)
    for p1 in PARTS:
        o1=out_from_part(p1)
        c1=get_cands(o1)
        for M,f in maps:
            count+=1
            masks=[0]*R; step=[[q] for q in range(R)]
            for q in range(R):
                if (M>>q)&1:
                    masks[q]=1; step[q][0]=f[q]
            spec_out=[(o0[q],o1[q]) for q in range(R)]
            # valid families comp0
            _,vf0=valid_families(c0, masks, step, spec_out, 0)
            _,vf1=valid_families(c1, masks, step, spec_out, 1)
            if not vf0 or not vf1: continue
            c0min=min(vf0); c1min=min(vf1)
            # compat bitsets over c1
            compat={X: sum((1<<j) for j,Y in enumerate(c1) if comp_pair(X,Y,masks)) for X in c0}
            best_peak=99; best_total=99; prof={}
            for n0,fams0 in vf0.items():
                for n1,fams1 in vf1.items():
                    if max(n0,n1)>best_peak and n0+n1>best_total: continue
                    okc=0
                    for F0 in fams0:
                        allow=(1<<len(c1))-1
                        for X in F0: allow&=compat[X]
                        if allow.bit_count()<n1: continue
                        for F1 in fams1:
                            m=0
                            for Y in F1:
                                m|=1<<c1.index(Y)
                            if (m&~allow)==0: okc+=1
                    if okc:
                        prof[(n0,n1)]=okc
                        best_peak=min(best_peak,max(n0,n1)); best_total=min(best_total,n0+n1)
            outcomes[(best_peak,best_total)]+=1
            if best_peak==R and min(c0min,c1min)<R:
                interesting.append(dict(c0min=c0min,c1min=c1min,best_peak=best_peak,best_total=best_total,
                    profiles={f"{a},{b}":v for (a,b),v in sorted(prof.items())},
                    p0=p0,p1=p1,M=M,f=f))
print("scanned", count, "time", round(time.time()-t0,2))
print("outcomes", sorted(outcomes.items()))
print("interesting (best_peak=R, cmin<R):", len(interesting))
for r in interesting[:10]:
    print(r)
