import hashlib,json
from fractions import Fraction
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
def _support_bd(m,r,q):
    from fractions import Fraction
    dead=m+1; st=1-r-q; edges={(0,0),(dead,dead)}
    for i in range(1,m+1):
        if r>0: edges.add((i,i-1))
        if q>0: edges.add((i,i+1 if i<m else dead))
        if st>0: edges.add((i,i))
    return sorted([list(e) for e in edges])
def _support_rows(m,rows):
    dead=m+1; edges={(0,0),(dead,dead)}
    for s,row in rows.items():
        si=int(s)
        for t,w in row.items():
            if Fraction(w)>0: edges.add((si,dead if t=='d' else int(t)))
    return sorted([list(e) for e in edges])

def _bd_rows(m,r,q):
    st=1-r-q; dead=m+1; rows={}
    for i in range(1,m+1):
        row={}
        if r>0: row[str(i-1)]=str(r)
        if q>0: row['d' if i==m else str(i+1)]=str(q)
        if st>0: row[str(i)]=str(st)
        rows[str(i)]=row
    return rows
def _profile_bools(m,rows):
    dead=m+1
    conds=[]; rates=[]
    for i in range(1,m+1):
        row=rows.get(str(i),{})
        rr=sum((Fraction(w) for t,w in row.items() if t==str(i-1)),Fraction(0))
        qq=sum((Fraction(w) for t,w in row.items() if t!=str(i-1) and t!=str(i)),Fraction(0))
        T=rr+qq; rates.append(T)
        if T==0: conds.append(None)
        else: conds.append(rr/T)
    if any(c is None for c in conds) or not rates or rates[0]==0: return False,False
    return (all(c==conds[0] for c in conds), all(r==rates[0] for r in rates))
def _public_obs_bd(m,r,q):
    h,_=_bd_h(m,r,q)
    return {'m':m,'h1':str(h[0]),'support_edges':_support_bd(m,r,q),
      'conditional_leave_constant':True,'leave_rate_ratio_uniform':True}
def _public_obs_rows(m,rows):
    hmap=_general_hitting(rows,m+2,[0],m+1)
    lc,ru=_profile_bools(m,rows)
    return {'m':m,'h1':str(hmap[1]),'support_edges':_support_rows(m,rows),
      'conditional_leave_constant':lc,'leave_rate_ratio_uniform':ru}

def _heldout_truth(m,rows):
    dead=m+1; N=m+2; P=[[Fraction(0)]*N for _ in range(N)]
    for s,row in rows.items():
        si=int(s)
        for t,w in row.items(): P[si][dead if t=='d' else int(t)]+=Fraction(w)
    hmap=_general_hitting(rows,N,[0],dead)
    full=[str(hmap[i]) for i in range(N)]
    repair1=str(P[1][0])
    damage1=str(sum(P[1][j] for j in range(N) if j not in (0,1)))
    hit2=P[1][0]+sum(P[1][j]*P[j][0] for j in range(N) if j!=0)
    return {'full_hitting_vector':full,'repair_prob_from_state1':repair1,'damage_prob_from_state1':damage1,'hit_within_2_from_state1':str(hit2)}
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
    log=json.loads(Path(log_path).read_text()); public_cases={}; hidden={}
    for case in raw['bd_in_class_cases']:
        cid=case['id']; m=case['m']; r=Fraction(case['r']); q=Fraction(case['q']); h,rho=_bd_h(m,r,q)
        public_cases[cid]={'observation':_public_obs_bd(m,r,q)}
        truth={'full_hitting_vector':[str(x) for x in [Fraction(1)]+h+[Fraction(0)]],
          'repair_prob_from_state1':str(r),'damage_prob_from_state1':str(q),'hit_within_2_from_state1':str(r*(1+(1-r-q)))}
        hidden[cid]={'kind':'in_class','m':m,'r':str(r),'q':str(q),'heldout_truth':truth,'heldout_family':False,'h1':str(h[0])}
    for fam in raw['bd_heldout_families']:
        cid=fam['id']; m=fam['m']; rows=fam['rows']; N=m+2; dead=N-1
        obs=_public_obs_rows(m,rows); h1=obs['h1']
        public_cases[cid]={'observation':obs}
        trust=_heldout_truth(m,rows)
        hidden[cid]={'kind':'heldout_out_of_class','family_kind':fam['kind'],'m':m,'rows':rows,'heldout_truth':trust,'heldout_family':True,'h1':h1}
    (public_dir/'public_corpus.json').write_text(json.dumps({'schema':'nrg-stage3-public-corpus-v1','cases':public_cases},indent=2,sort_keys=True)+'\n')
    (private_dir/'hidden_truth.json').write_text(json.dumps({'schema':'nrg-stage3-hidden-truth-v1','cases':hidden},indent=2,sort_keys=True)+'\n')
    log['steps'].append({'step':2,'action':'generate_heldout_continuous_lab_cases','commitment_sha256':_canon(commit),'in_class_ids':[c['id'] for c in raw['bd_in_class_cases']],'heldout_ids':[f['id'] for f in raw['bd_heldout_families']]})
    Path(log_path).write_text(json.dumps(log,indent=2,sort_keys=True)+'\n')
    return {'case_order':[c['id'] for c in raw['bd_in_class_cases']]+[f['id'] for f in raw['bd_heldout_families']],'heldout_ids':[f['id'] for f in raw['bd_heldout_families']]}
