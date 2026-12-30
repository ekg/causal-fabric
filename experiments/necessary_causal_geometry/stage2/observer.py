#!/usr/bin/env python3
"""Public-only observer for Stage-2 parametric blinded lab."""
import argparse,json
from collections import deque
from pathlib import Path
def eval_rule(rule,state):
    idx=0
    for p,j in enumerate(rule['inputs']): idx |= ((state>>j)&1)<<p
    return rule['table'][idx]
def apply_event(w,ev,state):
    k=ev['kind']; n=w['n']
    if k=='local':
        i=ev['site']; b=eval_rule(w['rules'][i],state); return (state&~(1<<i))|(b<<i)
    if k=='broadcast_copy':
        b=(state>>ev['source'])&1; return ((1<<n)-1) if b else 0
    raise ValueError(k)
def query_value(w,q):
    init,u,b,word,v=q; x=(init&~(1<<u))|((1 if b else 0)<<u); em={e['name']:e for e in w['events']}
    for name in word: x=apply_event(w,em[name],x)
    return (x>>v)&1
def geometry_signature(w):
    n=w['n']; N=1<<n; evs=w['events']; E=len(evs)
    tr=[[apply_event(w,ev,s) for s in range(N)] for ev in evs]
    op=[[None]*n for _ in range(n)]
    allowed_u=set(w.get('intervention_sites',range(n))); allowed_v=set(w.get('read_sites',range(n))); filt=w.get('base_state_filter')
    for u in range(n):
        for v in range(n):
            if u==v: op[u][v]=0; continue
            if u not in allowed_u or v not in allowed_v: continue
            initp=[]
            for x in range(N):
                if ((x>>u)&1)==0:
                    y=x|(1<<u)
                    if filt and ((x>>filt['site'])&1)!=filt['value']: continue
                    if filt and ((y>>filt['site'])&1)!=filt['value']: continue
                    initp.append((x,y))
            seen=set(initp); q=deque((a,b,0) for a,b in initp); found=None
            while q:
                a,b,d=q.popleft()
                if ((a>>v)&1)!=((b>>v)&1): found=d; break
                for ei in range(E):
                    na,nb=tr[ei][a],tr[ei][b]
                    if (na,nb) not in seen: seen.add((na,nb)); q.append((na,nb,d+1))
            op[u][v]=found
    V=set(w['viable_states']); init=w['initial']
    def reach(st):
        seen={st}; q=deque([st])
        while q:
            x=q.popleft()
            for ei in range(E):
                y=tr[ei][x]
                if y not in seen: seen.add(y); q.append(y)
        return seen
    r0=reach(init); persistent=all(x in V for x in r0); generative=any(x in V and x!=init for x in r0)
    repairable=all(any(y in V for y in reach(init^(1<<i))) for i in range(n))
    return {'operational_dist':op,'persistent':persistent,'generative':generative,'repairable':repairable}
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--public-dir',required=True); ap.add_argument('--out',required=True); a=ap.parse_args()
    pd=Path(a.public_dir); cand=json.loads((pd/'candidates.json').read_text()); corpus=json.loads((pd/'public_corpus.json').read_text())
    wm={w['id']:w for w in cand['worlds']}; classes=cand['world_class']; allowed=cand['allowed_queries']; held=cand['heldout_queries']
    out={'schema':'nrg-stage2-observer-v1','cases':{}}
    for cid,rec in sorted(corpus['cases'].items()):
        pub=rec['allowed_outputs']; compat=[]
        for wid in cand['hypothesis_ids']:
            if [query_value(wm[wid],q) for q in allowed]==pub: compat.append(wid)
        cp=None
        if compat:
            cls={classes[w] for w in compat}
            if len(cls)==1: cp=next(iter(cls))
        gp=None
        if compat:
            gs=[]
            for w in compat:
                sig=geometry_signature(wm[w])
                if sig not in gs: gs.append(sig)
            if len(gs)==1: gp=gs[0]
        hp=[]
        for q in held:
            vals={query_value(wm[w],q) for w in compat}
            hp.append(next(iter(vals)) if len(vals)==1 else None)
        out['cases'][cid]={'version_space':compat,'compatible_count':len(compat),'class_prediction':cp,
          'geometry_prediction':gp,'heldout_predictions':hp,'out_of_class_detected':len(compat)==0,
          'confidence':'out_of_class' if len(compat)==0 else ('exact_candidate_match' if len(compat)==1 else 'compatible_set')}
    Path(a.out).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
if __name__=='__main__': main()
