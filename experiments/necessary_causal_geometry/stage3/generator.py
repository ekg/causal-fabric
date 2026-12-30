import hashlib,json
from pathlib import Path
from . import families
def _sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def _canon(o): return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def _bd_h(m,r,q):
    # formula via ratio; q=0 -> all1; r=0 -> all0; r=q -> linear; else geometric
    if q==0: return [1]*m,None
    if r==0: return [0]*m,None
    rho=r/q; full=[]
    if r==q:
        for i in range(1,m+1): full.append(__import__('fractions').Fraction(m+1-i,m+1))
    else:
        def geom(a,b): return sum((rho**k for k in range(a,b+1)),__import__('fractions').Fraction(0))
        S=geom(0,m)
        for i in range(1,m+1): full.append(geom(i,m)/S)
    return full,rho
def _frame_to_fracs(n,start,end,rep,dam,dead_idx):
    # returns rows dict state -> {target/dead/...: Fraction} for general BD or out-of-class rows strings
    pass
def _general_hitting(rows,states,target,dead):
    from fractions import Fraction
    N=states; T=set(target)
    P=[[Fraction(0)]*N for _ in range(N)]
    for s,row in rows.items():
        for t,w in row.items():
            ti=dead if t=='d' else int(t); P[int(s)][ti]+=Fraction(w)
    non=[i for i in range(N) if i not in T]; idx={s:i for i,s in enumerate(non)}
    # solve (I-P_NN)h=P_NT
    A=[[(Fraction(1) if i==j else Fraction(0))-P[non[i]][non[j]] for j in range(len(non))] for i in range(len(non))]
    b=[sum(P[non[i]][t] for t in T) for i in range(len(non))]
    M=[[A[i][j] for j in range(len(non))]+[b[i]] for i in range(len(non))]
    n=len(non)
    for c in range(n):
        piv=next((r for r in range(c,n) if M[r][c]!=0),None)
        if piv is None: return None
        M[c],M[piv]=M[piv],M[c]; pv=M[c][c]; M[c]=[x/pv for x in M[c]]
        for r in range(n):
            if r!=c and M[r][c]!=0:
                f=M[r][c]; M[r]=[M[r][j]-f*M[c][j] for j in range(n+1)]
    h={t:Fraction(1) for t in T}; h.update({i:Fraction(0) for i in range(N) if i not in T and i not in idx})
    for i,s in enumerate(non): h[s]=M[i][n]
    return h
def write_commitment(public_dir,raw,observer_path,commit_path,log_path):
    public_dir=Path(public_dir); public_dir.mkdir(parents=True,exist_ok=True)
    cls={'schema':'nrg-stage3-class-commit-v1','hypothesis_class':raw['bd_hypothesis_class'],
      'heldout_queries':raw['bd_heldout_queries'],'committed_before_heldout_generation':True}
    (public_dir/'class_commit.json').write_text(json.dumps(cls,indent=2,sort_keys=True)+'\n')
    commit={'schema':'nrg-stage3-commitment-v1','class_commit_sha256':_canon(cls),'observer_sha256':_sha(observer_path),
      'class_name':'BD_m(r,q)','infinite_or_continuous':True,'committed_before_heldout_generation':True}
    Path(commit_path).write_text(json.dumps(commit,indent=2,sort_keys=True)+'\n')
    log=[{'step':1,'action':'commit_continuous_hypothesis_class','commitment_sha256':_canon(commit),'observer_sha256':commit['observer_sha256']}]
    Path(log_path).write_text(json.dumps({'schema':'nrg-stage3-generation-log-v1','steps':log},indent=2,sort_keys=True)+'\n')
    return cls,commit
def generate_after_commitment(public_dir,private_dir,raw,commit_path,log_path):
    from fractions import Fraction
    public_dir=Path(public_dir); private_dir=Path(private_dir); private_dir.mkdir(parents=True,exist_ok=True)
    cls=json.loads((public_dir/'class_commit.json').read_text()); commit=json.loads(Path(commit_path).read_text())
    if commit['class_commit_sha256']!=_canon(cls): raise RuntimeError('class commitment mismatch')
    log=json.loads(Path(log_path).read_text())
    public_cases={}; hidden={}
    # in-class BD cases: public obs m + h vector; heldout truth scale-dependent + hitting vector
    queries=raw['bd_heldout_queries']
    for case in raw['bd_in_class_cases']:
        cid=case['id']; m=case['m']; r=Fraction(case['r']); q=Fraction(case['q']); h,rho=_bd_h(m,r,q)
        public_cases[cid]={'observation':{'m':m,'h':[str(x) for x in h]}}
        truth={'hitting_probability_vector':[str(x) for x in [Fraction(1)]+h+[Fraction(0)]],
          'repair_prob_from_state1':str(r),'damage_prob_from_state1':str(q),
          'hit_within_2_from_state1':str(r*(1+(1-r-q)))}
        hidden[cid]={'kind':'in_class','m':m,'r':str(r),'q':str(q),'heldout_truth':truth,'heldout_family':False}
    # heldout out-of-class families (different transition supports)
    for fam in raw['bd_heldout_families']:
        cid=fam['id']; m=fam['m']; N=m+2; dead=N-1; rows=fam['rows']
        hmap=_general_hitting(rows,N,[0],dead)
        h=[hmap[i] for i in range(1,m+1)]
        public_cases[cid]={'observation':{'m':m,'h':[str(x) for x in h]}}
        # heldout truth transition/hitting summaries for these families (all abstained expected)
        truth={'hitting_probability_vector':[str(hmap[i]) for i in range(N)],
          'repair_prob_from_state1':str(Fraction(rows['1'].get('0','0'))),
          'damage_prob_from_state1':str(Fraction(rows['1'].get('d','0'))+Fraction(rows['1'].get('2','0'))),
          'hit_within_2_from_state1':None}
        hidden[cid]={'kind':'heldout_out_of_class','family_kind':fam['kind'],'m':m,'rows':rows,'heldout_truth':truth,'heldout_family':True,'h':[str(x) for x in h]}
    (public_dir/'public_corpus.json').write_text(json.dumps({'schema':'nrg-stage3-public-corpus-v1','cases':public_cases},indent=2,sort_keys=True)+'\n')
    (private_dir/'hidden_truth.json').write_text(json.dumps({'schema':'nrg-stage3-hidden-truth-v1','cases':hidden},indent=2,sort_keys=True)+'\n')
    log['steps'].append({'step':2,'action':'generate_heldout_continuous_lab_cases','commitment_sha256':_canon(commit),'in_class_ids':[c['id'] for c in raw['bd_in_class_cases']],'heldout_ids':[f['id'] for f in raw['bd_heldout_families']]})
    Path(log_path).write_text(json.dumps(log,indent=2,sort_keys=True)+'\n')
    return {'case_order':[c['id'] for c in raw['bd_in_class_cases']]+[f['id'] for f in raw['bd_heldout_families']],'heldout_ids':[f['id'] for f in raw['bd_heldout_families']]}
