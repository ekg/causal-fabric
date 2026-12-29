"""Stage-2 adaptive intervention lab generator."""
from __future__ import annotations
from itertools import product
from pathlib import Path
import json, random

def trace_table(delta,out,D):
    tr={}
    for L in range(D+1):
        for w in product((0,1),repeat=L):
            s=0; seq=[str(out[s])]
            for a in w: s=delta[s][a]; seq.append(str(out[s]))
            tr[''.join(map(str,w))]=''.join(seq)
    return tr

def self_maintaining(delta):
    n=len(delta); adj=[set() for _ in range(n)]
    for u in range(n):
        for a in range(2): adj[u].add(delta[u][a])
    reach=[]
    for s0 in range(n):
        seen={s0}; st=[s0]
        while st:
            u=st.pop()
            for v in adj[u]:
                if v not in seen: seen.add(v); st.append(v)
        reach.append(seen)
    comps=[]; used=set()
    for u in range(n):
        if u in used: continue
        C={v for v in range(n) if v in reach[u] and u in reach[v]}; used|=C; comps.append(C)
    term=[C for C in comps if set().union(*(adj[u] for u in C)) <= C]
    return len(term)==1

def make_case(cid,delta,out,init_depth=2):
    full=trace_table(delta,out,4)
    queries=[''.join(map(str,w)) for w in product((0,1),repeat=4)]
    initial={w:s for w,s in full.items() if len(w)<=init_depth}
    public={'case_id':cid,'max_initial_depth':init_depth,'queries':queries,'initial_traces':initial}
    hidden={'n_states':len(delta),'delta':delta,'output':out,'query_outputs':{q:full[q][-1] for q in queries},
            'hidden_repair_class':('self-maintaining' if self_maintaining(delta) else 'not-self-maintaining'),
            'full_traces_up_to_4':full}
    return public,hidden

def generate_corpus(seed=202701):
    rng=random.Random(seed); pub=[]; hid={}
    for i in range(18):
        n=rng.choice([2,3,3]); delta=[[rng.randrange(n) for _ in range(2)] for _ in range(n)]
        out=[rng.randrange(2) for _ in range(n)]
        p,h=make_case(f'aworld_{i:02d}',delta,out); pub.append(p); hid[p['case_id']]=h
    return {'corpus_version':'sustained-org-adaptive-v1','cases':pub},{'corpus_version':'sustained-org-adaptive-v1','cases':hid}

def query_pool():
    return [''.join(map(str,w)) for L in (3,4) for w in product((0,1),repeat=L)]
