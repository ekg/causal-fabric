#!/usr/bin/env python3
"""Public-only blinded observer: reads only public_dir/candidates.json and public_dir/public_corpus.json."""
import argparse,json
from pathlib import Path

def eval_rule(rule,state):
    idx=0
    for p,j in enumerate(rule['inputs']): idx |= ((state>>j)&1)<<p
    return rule['table'][idx]

def apply_event(world,ev,state):
    k=ev['kind']; n=world['n']
    if k=='local':
        i=ev['site']; b=eval_rule(world['rules'][i],state)
        return (state & ~(1<<i)) | (b<<i)
    if k=='broadcast_copy':
        b=(state>>ev['source'])&1
        return ((1<<n)-1) if b else 0
    raise ValueError(k)

def query_value(world,q):
    init,u,b,word,v=q
    x=(init & ~(1<<u)) | ((1 if b else 0)<<u)
    evmap={e['name']:e for e in world['events']}
    for name in word:
        x=apply_event(world,evmap[name],x)
    return (x>>v)&1

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--public-dir',required=True); ap.add_argument('--out',required=True)
    a=ap.parse_args(); pd=Path(a.public_dir)
    cand=json.loads((pd/'candidates.json').read_text())
    corpus=json.loads((pd/'public_corpus.json').read_text())
    worlds={w['id']:w for w in cand['worlds']}
    classes=cand['world_class']; allowed=cand['allowed_queries']; held=cand['heldout_queries']
    out={'schema':'nrg-observer-predictions-v1','cases':{}}
    for cid,rec in sorted(corpus['cases'].items()):
        pub=rec['allowed_outputs']
        compat=[]
        for wid in cand['hypothesis_ids']:
            w=worlds[wid]
            if [query_value(w,q) for q in allowed]==pub: compat.append(wid)
        cp=None
        if compat:
            cls={classes[w] for w in compat}
            if len(cls)==1: cp=next(iter(cls))
        hp=[]
        for q in held:
            vals={query_value(worlds[wid],q) for wid in compat}
            hp.append(next(iter(vals)) if len(vals)==1 else None)
        out['cases'][cid]={'version_space':compat,'compatible_count':len(compat),
          'class_prediction':cp,'heldout_predictions':hp}
    Path(a.out).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')

if __name__=='__main__': main()
