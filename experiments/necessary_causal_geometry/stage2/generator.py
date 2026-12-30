"""Generator team for Stage-2 parametric blinded lab: commits public H class before generating held-out families."""
import hashlib,json
from pathlib import Path
from . import families

def _sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def _canon(o): return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def _eval_rule(rule,state):
    idx=0
    for p,j in enumerate(rule['inputs']): idx|=((state>>j)&1)<<p
    return rule['table'][idx]
def _apply(w,ev,state):
    k=ev['kind']; n=w['n']
    if k=='local':
        i=ev['site']; b=_eval_rule(w['rules'][i],state); return (state&~(1<<i))|(b<<i)
    if k=='broadcast_copy':
        b=(state>>ev['source'])&1; return ((1<<n)-1) if b else 0
    raise ValueError(k)
def _qv(w,q):
    init,u,b,word,v=q; x=(init&~(1<<u))|((1 if b else 0)<<u); em={e['name']:e for e in w['events']}
    for nm in word: x=_apply(w,em[nm],x)
    return (x>>v)&1
def write_commitment(public_dir,raw,observer_path,commit_path,log_path):
    public_dir=Path(public_dir); public_dir.mkdir(parents=True,exist_ok=True)
    wm={w['id']:w for w in raw['worlds']}; H=raw['H_ids']; classes=raw['world_class']
    cand={'schema':'nrg-stage2-candidates-v1','hypothesis_ids':list(H),
      'world_class':{k:classes[k] for k in H},'worlds':[wm[i] for i in H],
      'allowed_queries':raw['allowed_queries'],'heldout_queries':raw['heldout_queries']}
    cp=public_dir/'candidates.json'; cp.write_text(json.dumps(cand,indent=2,sort_keys=True)+'\n')
    commit={'schema':'nrg-stage2-commitment-v1','candidate_class_sha256':_canon(cand),
      'observer_sha256':_sha(observer_path),'hypothesis_ids':list(H),
      'committed_before_heldout_generation':True,'heldout_generation_started':False}
    Path(commit_path).write_text(json.dumps(commit,indent=2,sort_keys=True)+'\n')
    log=[{'step':1,'action':'commit_observer_hypothesis_class','commit_sha256':_canon(commit),
      'candidate_class_sha256':commit['candidate_class_sha256'],'observer_sha256':commit['observer_sha256']}]
    Path(log_path).write_text(json.dumps({'schema':'nrg-stage2-generation-log-v1','steps':log},indent=2,sort_keys=True)+'\n')
    return cand,commit
def generate_after_commitment(public_dir,private_dir,raw,commit_path,log_path):
    public_dir=Path(public_dir); private_dir=Path(private_dir); private_dir.mkdir(parents=True,exist_ok=True)
    cand=json.loads((public_dir/'candidates.json').read_text()); commit=json.loads(Path(commit_path).read_text())
    if commit.get('candidate_class_sha256')!=_canon(cand): raise RuntimeError('commitment hash mismatch')
    log=json.loads(Path(log_path).read_text())
    wm={w['id']:w for w in raw['worlds']}; classes=dict(raw['world_class']); hclasses=raw.get('heldout_class',{})
    # Generate held-out parametric worlds only now, after commitment file exists.
    heldout_worlds=[]; case_order=list(raw['H_ids'])
    for p in raw['heldout_params']:
        w=families.generate_world(p); heldout_worlds.append(w); wm[w['id']]=w; classes[w['id']]=hclasses.get(w['id'],'heldout_family'); case_order.append(w['id'])
    cases_pub={}; hidden={}
    for cid,wid in zip(['case_'+str(i) for i in range(len(case_order))],case_order):
        w=wm[wid]; pub=[_qv(w,q) for q in raw['allowed_queries']]; ht=[_qv(w,q) for q in raw['heldout_queries']]
        cases_pub[cid]={'allowed_outputs':pub}
        hidden[cid]={'world_id':wid,'world_class':classes[wid],'heldout_outputs':ht,
          'family':w['family'],'n':w['n'],'is_heldout_family':wid not in raw['H_ids']}
    (public_dir/'public_corpus.json').write_text(json.dumps({'schema':'nrg-stage2-public-corpus-v1','cases':cases_pub},indent=2,sort_keys=True)+'\n')
    (private_dir/'hidden_truth.json').write_text(json.dumps({'schema':'nrg-stage2-hidden-truth-v1','cases':hidden,'heldout_ids':[p['id'] for p in raw['heldout_params']]},indent=2,sort_keys=True)+'\n')
    log['steps'].append({'step':2,'action':'generate_heldout_parametric_families',
      'commitment_sha256':_canon(commit),'heldout_ids':[p['id'] for p in raw['heldout_params']],
      'heldout_worlds_sha256':_canon(heldout_worlds),'heldout_worlds_evaluated_against_committed_H':list(raw['H_ids'])})
    Path(log_path).write_text(json.dumps(log,indent=2,sort_keys=True)+'\n')
    return {'case_order':case_order,'heldout_ids':[p['id'] for p in raw['heldout_params']],'heldout_worlds':heldout_worlds,'candidate_hash':_canon(cand),'commitment_hash':_canon(commit)}
