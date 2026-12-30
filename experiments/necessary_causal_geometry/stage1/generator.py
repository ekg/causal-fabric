"""Generator team: writes public candidate/signature files and secret private truth from raw definitions."""
import json
from collections import deque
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

def geometry_signature(w):
    n=w['n']; N=1<<n; evs=w['events']; E=len(evs)
    tr=[[apply_event(w,ev,s) for s in range(N)] for ev in evs]
    op=[[None]*n for _ in range(n)]
    for u in range(n):
        init_pairs=[(x,x|(1<<u)) for x in range(N) if ((x>>u)&1)==0]
        for v in range(n):
            if u==v: op[u][v]=0; continue
            seen=set(init_pairs); q=deque((a,b,0) for a,b in init_pairs); found=None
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

def generate(raw,public_dir,private_dir):
    public_dir=Path(public_dir); private_dir=Path(private_dir)
    public_dir.mkdir(parents=True,exist_ok=True); private_dir.mkdir(parents=True,exist_ok=True)
    wm={w['id']:w for w in raw['worlds']}
    hyp=raw['hypothesis_ids']; classes=raw['world_class']
    cand={'schema':'nrg-candidates-v1','hypothesis_ids':list(hyp),'world_class':{k:classes[k] for k in hyp},
      'worlds':[wm[i] for i in hyp],'allowed_queries':raw['allowed_queries'],'heldout_queries':raw['heldout_queries']}
    cases_public={}; hidden={}
    for cid,wid in zip(raw['blinded_cases'],raw['case_order']):
        w=wm[wid]
        allowed=[query_value(w,q) for q in raw['allowed_queries']]
        held=[query_value(w,q) for q in raw['heldout_queries']]
        cases_public[cid]={'allowed_outputs':allowed}
        hidden[cid]={'world_id':wid,'world_class':classes[wid],'heldout_outputs':held,
          'family':w['family'],'n':w['n'],'geometry_signature':geometry_signature(w)}
    pub={'schema':'nrg-public-corpus-v1','cases':cases_public}
    done={'schema':'nrg-hidden-truth-v1','cases':hidden}
    (public_dir/'candidates.json').write_text(json.dumps(cand,indent=2,sort_keys=True)+'\n')
    (public_dir/'public_corpus.json').write_text(json.dumps(pub,indent=2,sort_keys=True)+'\n')
    (private_dir/'hidden_truth.json').write_text(json.dumps(done,indent=2,sort_keys=True)+'\n')
    return {'public_files':['candidates.json','public_corpus.json'],'private_files':['hidden_truth.json'],'case_ids':list(raw['blinded_cases']),'unseen_ids':list(raw.get('unseen_ids',[]))}
