"""Generator team: writes public candidate/signature files and secret private truth from raw definitions."""
import json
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
    init,u,b,word,v=q; x=(init & ~(1<<u)) | ((1 if b else 0)<<u)
    evmap={e['name']:e for e in world['events']}
    for name in word: x=apply_event(world,evmap[name],x)
    return (x>>v)&1

def generate(raw,public_dir,private_dir):
    public_dir=Path(public_dir); private_dir=Path(private_dir)
    public_dir.mkdir(parents=True,exist_ok=True); private_dir.mkdir(parents=True,exist_ok=True)
    wm={w['id']:w for w in raw['worlds']}
    hyp=raw['hypothesis_ids']; classes=raw['world_class']
    cand={'schema':'nrg-candidates-v1','hypothesis_ids':list(hyp),'world_class':dict(classes),
      'worlds':[wm[i] for i in hyp],'allowed_queries':raw['allowed_queries'],'heldout_queries':raw['heldout_queries']}
    cases_public={}; hidden={}
    for cid,wid in zip(raw['blinded_cases'],raw['case_order']):
        w=wm[wid]
        allowed=[query_value(w,q) for q in raw['allowed_queries']]
        held=[query_value(w,q) for q in raw['heldout_queries']]
        cases_public[cid]={'allowed_outputs':allowed}
        hidden[cid]={'world_id':wid,'world_class':classes[wid],'heldout_outputs':held,
          'family':w['family'],'n':w['n']}
    pub={'schema':'nrg-public-corpus-v1','cases':cases_public}
    done={'schema':'nrg-hidden-truth-v1','cases':hidden}
    (public_dir/'candidates.json').write_text(json.dumps(cand,indent=2,sort_keys=True)+'\n')
    (public_dir/'public_corpus.json').write_text(json.dumps(pub,indent=2,sort_keys=True)+'\n')
    (private_dir/'hidden_truth.json').write_text(json.dumps(done,indent=2,sort_keys=True)+'\n')
    return {'public_files':['candidates.json','public_corpus.json'],'private_files':['hidden_truth.json'],'case_ids':list(raw['blinded_cases'])}
