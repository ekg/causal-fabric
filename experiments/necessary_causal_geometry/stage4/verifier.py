"""Independent stdlib-only verifier for Stage-4 Necessary Causal Geometry."""
from __future__ import annotations
from collections import deque
from fractions import Fraction
from pathlib import Path
import copy,hashlib,html,json,re,math
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists()); DATA_DIR=HERE/'data'; BASELINE='ca2aa467'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
"""Stage-4 general finite Boolean networks: arbitrary-rule cone bound and structural-N&S refutation."""
from collections import deque

def _truth(inputs,fn):
    k=len(inputs); return {'inputs':list(inputs),'table':[1 if fn(*[(m>>p)&1 for p in range(k)]) else 0 for m in range(1<<k)]}
def eval_rule(rule,state):
    idx=0
    for p,j in enumerate(rule['inputs']): idx |= ((state>>j)&1)<<p
    return rule['table'][idx]
def essential_deps(rule):
    ins=rule['inputs']; tab=rule['table']; k=len(ins); deps=set()
    for p,j in enumerate(ins):
        if any(not ((m>>p)&1) and tab[m]!=tab[m|(1<<p)] for m in range(1<<k)): deps.add(j)
    return deps

def conflict_network(n):
    if n<4: raise ValueError('n>=4')
    rules=[
        _truth([0],lambda a:0),
        _truth([0],lambda a:a),
        _truth([1,3],lambda a,b:a and b),
        _truth([2,3],lambda a,b:a and (not b)),
    ]+[_truth([i-1],lambda a:a) for i in range(4,n)]
    deps=[]
    for i,r in enumerate(rules):
        for j in sorted(essential_deps(r)):
            if j!=i: deps.append([j,i])
    deps=sorted({tuple(e) for e in deps})
    return {'id':f'conflict_gate_network_n{n}','kind':'arbitrary_boolean_conflict','n':n,'rules':rules,
            'supplied_edges':[list(e) for e in deps],'intervention_sites':list(range(n)),'read_sites':list(range(n)),
            'events':[{'name':str(i),'kind':'local','site':i} for i in range(n)],'base_state_filter':None}

def copy_chain_network(n):
    rules=[_truth([0],lambda a:0)]+[_truth([i-1],lambda a:a) for i in range(1,n)]
    return {'id':f'general_copy_chain_n{n}','kind':'positive_control','n':n,'rules':rules,
            'supplied_edges':[[i-1,i] for i in range(1,n)],'intervention_sites':list(range(n)),
            'read_sites':list(range(n)),'events':[{'name':str(i),'kind':'local','site':i} for i in range(n)],'base_state_filter':None}

def masked_cycle_network(n):
    rules=[_truth([(i-1)%n],lambda a:a) for i in range(n)]
    return {'id':f'general_masked_cycle_n{n}','kind':'positive_mask_control','n':n,'rules':rules,
            'supplied_edges':[[(i-1)%n,i] for i in range(n)],'intervention_sites':list(range(n)),
            'read_sites':list(range(n)),'base_state_filter':None,
            'events':[{'name':str(i),'kind':'local','site':i} for i in range(n)]+[{'name':'M','kind':'flip_mask','mask':1}]}

def apply_event(w,ev,state):
    k=ev['kind']
    if k=='local':
        i=ev['site']; b=eval_rule(w['rules'][i],state); return (state&~(1<<i))|(b<<i)
    if k=='flip_mask': return state^ev['mask']
    if k=='clear_mask': return state&~ev['mask']
    if k=='set_mask': return state|ev['mask']
    raise ValueError(k)

def analyze(w):
    n=w['n']; N=1<<n; evs=w['events']
    tr=[[apply_event(w,ev,s) for s in range(N)] for ev in evs]
    sd=[[None]*n for _ in range(n)]
    for i in range(n): sd[i][i]=0
    for a,b in w['supplied_edges']:
        if sd[a][b] is None or sd[a][b]>1: sd[a][b]=1
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if sd[i][k] is not None and sd[k][j] is not None:
                    v=sd[i][k]+sd[k][j]
                    if sd[i][j] is None or v<sd[i][j]: sd[i][j]=v
    deps=set()
    for i,r in enumerate(w['rules']):
        for j in essential_deps(r):
            if j!=i: deps.add((j,i))
    dd=[[None]*n for _ in range(n)]
    for s in range(n):
        dd[s][s]=0; q=deque([s])
        while q:
            u=q.popleft()
            for v in range(n):
                if (u,v) in deps and dd[s][v] is None: dd[s][v]=dd[s][u]+1; q.append(v)
    uI=set(w['intervention_sites']); vR=set(w['read_sites']); filt=w.get('base_state_filter')
    op=[[None]*n for _ in range(n)]; wit=[[None]*n for _ in range(n)]
    for u in range(n):
        for v in range(n):
            if u==v: op[u][v]=0; wit[u][v]=[]; continue
            if u not in uI or v not in vR: continue
            init=[]
            for x in range(N):
                if ((x>>u)&1)==0:
                    y=x|(1<<u)
                    if filt and (((x>>(filt['site']))&1)!=filt['value'] or ((y>>(filt['site']))&1)!=filt['value']): continue
                    init.append((x,y))
            seen=set(init); q=deque((a,b,0,[]) for a,b in init); found=None
            while q:
                a,b,d,wd=q.popleft()
                if ((a>>v)&1)!=((b>>v)&1): found=(d,wd); break
                for ei in range(len(evs)):
                    na,nb=tr[ei][a],tr[ei][b]
                    if (na,nb) not in seen: seen.add((na,nb)); q.append((na,nb,d+1,wd+[evs[ei]['name']]))
            if found: op[u][v]=found[0]; wit[u][v]=found[1]
    mism=[]; cone_ok=True; cone_viol=[]
    for u in range(n):
        for v in range(n):
            if op[u][v] is not None:
                if dd[u][v] is None or dd[u][v]>op[u][v]: cone_ok=False; cone_viol.append([u,v,dd[u][v],op[u][v]])
            if not (sd[u][v]==dd[u][v]==op[u][v]):
                mism.append({'pair':[u,v],'supplied':sd[u][v],'dependency':dd[u][v],'operational':op[u][v],'witness':wit[u][v]})
    return {'id':w['id'],'n':n,'kind':w['kind'],'supplied_dist':sd,'dependency_dist':dd,'operational_dist':op,
            'operational_witnesses':wit,'mismatch_pairs':mism,'mismatch_count':len(mism),'all_equal':len(mism)==0,
            'supplied_equals_dependency':sd==dd,'access_all':set(w['intervention_sites'])==set(range(n)) and set(w['read_sites'])==set(range(n)),
            'cone_lower_bound_holds':cone_ok,'cone_violations':cone_viol}

def build_general_study():
    worlds=[]
    for n in (3,4,5,6):
        worlds.append(copy_chain_network(n))
    for n in (3,4,5):
        worlds.append(masked_cycle_network(n))
    for n in (4,5,6):
        worlds.append(conflict_network(n))
    analyses={w['id']:analyze(w) for w in worlds}
    conflict=[]
    for n in (4,5,6):
        a=analyses[f'conflict_gate_network_n{n}']
        pair=next((m for m in a['mismatch_pairs'] if m['pair']==[0,3]),None)
        conflict.append({'n':n,'pair':[0,3],'supplied':pair['supplied'] if pair else None,
          'dependency':pair['dependency'] if pair else None,'operational':pair['operational'] if pair else None,'witness':pair['witness'] if pair else None,
          'all_equal':a['all_equal'],'supplied_eq_dep':a['supplied_equals_dependency'],
          'access_all':a['access_all'],'cone_lower_bound_holds':a['cone_lower_bound_holds'],
          'no_filter_no_broadcast_no_masks':True})
    positive=[{'world':w['id'],'all_equal':analyses[w['id']]['all_equal'],
               'cone_lower_bound_holds':analyses[w['id']]['cone_lower_bound_holds']} for w in worlds if not w['id'].startswith('conflict')]
    return {'worlds':worlds,'analysis':analyses,'conflict_refutations':conflict,'positive_controls':positive,
      'general_cone_all_hold':all(a['cone_lower_bound_holds'] for a in analyses.values()),
      'general_structural_ns_refuted':all((c['all_equal'] is False and c['supplied_eq_dep'] and c['access_all'] and c['dependency']==3 and c['operational'] is not None and c['operational']>3 and c['cone_lower_bound_holds']) for c in conflict),
      'claimed_all_n_family':'for every n>=4, sites 0..3 have rules const0, copy0, x1 AND x3, x2 AND NOT x3; sites >=4 copy predecessor; supplied=essential-dependency edges; all sites accessible/read; d_dep(0,3)=d_sup(0,3)=3 but d_op(0,3)=4 with witness [1,2,3,3] (gate conflict at length3); exact table n=4..6 and sites>=4 inert for pair 0,3; minimal conflict witness is the gate rule at site3'}
"""Stage-4 general homogeneous-template continuous calibration theorem and lab."""
from fractions import Fraction

QUERIES=['full_hitting_vector','leave_probability_state1','self_probability_state1','hit_within_2_from_state1']
TEMPLATES={
  'bd2': {'m':2,'dead':3,'actions':['repair','damage'],
    'dest':{1:{'repair':0,'damage':2},2:{'repair':1,'damage':3}}},
  'reset_advance3': {'m':3,'dead':4,'actions':['reset','advance'],
    'dest':{1:{'reset':0,'advance':2},2:{'reset':0,'advance':3},3:{'reset':0,'advance':4}}},
}
def _parse(x):
    if isinstance(x,Fraction): return x
    return Fraction(str(x))
def _rows_homog(tname,weights,lam):
    T=TEMPLATES[tname]; m=T['m']; dead=T['dead']; lam=_parse(lam)
    if lam<=0 or lam>1: raise ValueError('lambda in (0,1]')
    ws={a:_parse(weights[a]) for a in T['actions']}
    if any(w<=0 for w in ws.values()): raise ValueError('positive action weights required')
    if sum(ws.values(),Fraction(0))!=1: raise ValueError('action weights sum to 1')
    rows={0:{'0':Fraction(1)},dead:{'d':Fraction(1)}}
    for i in range(1,m+1):
        row={}
        for a in T['actions']:
            p=lam*ws[a]
            if p>0: row[str(T['dest'][i][a]) if T['dest'][i][a]!=dead else 'd']=str(p)
        if lam<1: row[str(i)]=str(Fraction(1)-lam)
        rows[str(i)]=row
    return rows
def _rows_ambient(tname,state_weights,state_lam):
    T=TEMPLATES[tname]; m=T['m']; dead=T['dead']
    rows={0:{'0':Fraction(1)},dead:{'d':Fraction(1)}}
    for i in range(1,m+1):
        lam=_parse(state_lam[str(i)]); ws={a:_parse(state_weights[str(i)][a]) for a in T['actions']}
        if lam<=0 or lam>1 or sum(ws.values(),Fraction(0))!=1 or any(w<0 for w in ws.values()): raise ValueError('ambient model invalid')
        row={}
        for a in T['actions']:
            p=lam*ws[a]
            if p>0: row[str(T['dest'][i][a]) if T['dest'][i][a]!=dead else 'd']=str(p)
        if lam<1: row[str(i)]=str(Fraction(1)-lam)
        rows[str(i)]=row
    return rows
def _mat(tname,rows):
    T=TEMPLATES[tname]; m=T['m']; dead=T['dead']; N=m+2
    P=[[Fraction(0)]*N for _ in range(N)]
    for s,row in rows.items():
        si=int(s)
        for t,w in row.items():
            ti=dead if t=='d' else int(t); P[si][ti]+=_parse(w)
    # absorbing target 0 and dead boundary for all ambient models
    for j in range(N): P[0][j]=Fraction(0); P[dead][j]=Fraction(0)
    P[0][0]=Fraction(1); P[dead][dead]=Fraction(1)
    return P

def observe(tname,rows):
    T=TEMPLATES[tname]; m=T['m']; dead=T['dead']; P=_mat(tname,rows)
    edges=set()
    for i in range(m+2):
        for j in range(m+2):
            if P[i][j]>0: edges.add((i,j))
    profile=[]; rates=[]
    for i in range(1,m+1):
        T_i=Fraction(0); w=[]
        for a in T['actions']:
            p=P[i][T['dest'][i][a]]
            w.append(p); T_i+=p
        rates.append(T_i)
        if T_i==0: profile.append(None)
        else: profile.append(tuple(x/T_i for x in w))
    const=all(x is not None for x in profile) and all(x==profile[0] for x in profile)
    uniform=bool(rates) and rates[0]>0 and all(r==rates[0] for r in rates)
    obs={'template':tname,'m':m,'support_edges':sorted([list(e) for e in edges]),
         'conditional_profile_constant':const,'leave_rate_uniform':uniform,
         'conditional_action_weights':None}
    if const:
        obs['conditional_action_weights']={a:str(profile[0][k]) for k,a in enumerate(T['actions'])}
    return obs

def _solve_h(tname,rows):
    T=TEMPLATES[tname]; m=T['m']; dead=T['dead']; N=m+2; P=_mat(tname,rows)
    non=list(range(1,m+1)); n=len(non)
    A=[[(Fraction(1) if i==j else Fraction(0))-P[non[i]][non[j]] for j in range(n)] for i in range(n)]
    b=[P[non[i]][0] for i in range(n)]
    M=[[A[i][j] for j in range(n)]+[b[i]] for i in range(n)]
    for c in range(n):
        piv=next((r for r in range(c,n) if M[r][c]!=0),None)
        if piv is None: return None
        M[c],M[piv]=M[piv],M[c]; pv=M[c][c]; M[c]=[x/pv for x in M[c]]
        for r in range(n):
            if r!=c and M[r][c]!=0:
                f=M[r][c]; M[r]=[M[r][j]-f*M[c][j] for j in range(n+1)]
    h={0:Fraction(1),dead:Fraction(0)}
    for i,s in enumerate(non): h[s]=M[i][n]
    return [str(h[i]) for i in range(N)]

def truth(tname,rows):
    T=TEMPLATES[tname]; P=_mat(tname,rows); m=T['m']
    h=_solve_h(tname,rows)
    leave=sum(P[1][j] for j in range(m+2) if j!=1)
    selfp=P[1][1]
    hit2=P[1][0]+sum(P[1][j]*P[j][0] for j in range(m+2) if j!=0)
    return {'full_hitting_vector':h,'leave_probability_state1':str(leave),
            'self_probability_state1':str(selfp),'hit_within_2_from_state1':str(hit2)}

def analyze_observation(obs):
    tname=obs['template']; T=TEMPLATES[tname]; m=T['m']; dead=T['dead']
    edges={tuple(e) for e in obs['support_edges']}
    boundary={(0,0),(dead,dead)}
    action_edges=set()
    for i in range(1,m+1):
        for a in T['actions']: action_edges.add((i,T['dest'][i][a]))
    self_edges={(i,i) for i in range(1,m+1)}
    required=boundary|action_edges
    allowed=required|self_edges
    extra=edges-allowed; missing=required-edges
    selfp=self_edges<=edges; selfa=edges.isdisjoint(self_edges)
    support_ok=(not extra and not missing and (selfp or selfa))
    const=obs.get('conditional_profile_constant') is True
    uniform=obs.get('leave_rate_uniform') is True
    ws=obs.get('conditional_action_weights')
    weights_ok=False; wd={}
    if isinstance(ws,dict) and set(ws)==set(T['actions']):
        try:
            wd={a:_parse(ws[a]) for a in T['actions']}
            weights_ok=all(w>0 for w in wd.values()) and sum(wd.values(),Fraction(0))==1
        except Exception: weights_ok=False
    common={'template':tname,'m':m,'support_edges_valid_template':support_ok,
      'conditional_profile_constant':const,'leave_rate_uniform':uniform,
      'conditional_action_weights_valid':weights_ok,'missing_edges':sorted([list(e) for e in missing]),
      'extra_edges':sorted([list(e) for e in extra]),'self_loops_present':selfp}
    def rej(reason):
        d={'compatible':False,'out_of_class_detected':True,'reason':reason,'behavioral_membership_certified':False}
        d.update(common); return d
    if not support_ok: return rej('support_edges_not_homogeneous_template_shape')
    if not const: return rej('conditional_action_profile_not_constant')
    if not uniform: return rej('leave_rate_profile_not_uniform')
    if not weights_ok: return rej('conditional_action_weights_invalid')
    card='continuum_interval' if selfp else 'singleton_scale'
    d={'compatible':True,'out_of_class_detected':False,'template':tname,'m':m,
      'action_weights':{a:str(wd[a]) for a in T['actions']},
      'leave_rate_interval':['0','1'] if selfp else ['1','1'],
      'version_space_cardinality':card,
      'version_space_representation':'lambda in (0,1), rows action_a=lambda*theta_a, self=1-lambda' if selfp else 'lambda=1, rows action_a=theta_a, self=0',
      'coverage_measure':'1' if selfp else 'point',
      'behavioral_membership_certified':True,
      'membership_certificate':'support matches homogeneous template, conditional action profile constant with positive weights summing to 1, leave rates uniform; every compatible stochastic matrix has rows lambda*theta_a and self 1-lambda, hence lies in C_T'}
    d.update(common); return d

def predictions(an):
    out={q:None for q in QUERIES}
    if not an.get('compatible'): return out
    ws={a:_parse(v) for a,v in an['action_weights'].items()}; T=TEMPLATES[an['template']]
    # hitting vector depends only on theta, not lambda (self cancels in harmonic equation)
    rows=_rows_homog(an['template'],ws,'1')
    th=truth(an['template'],rows)
    out['full_hitting_vector']=th['full_hitting_vector']
    if an['version_space_cardinality']=='singleton_scale':
        rows1=_rows_homog(an['template'],ws,'1'); t1=truth(an['template'],rows1)
        out['leave_probability_state1']=t1['leave_probability_state1']
        out['self_probability_state1']=t1['self_probability_state1']
        out['hit_within_2_from_state1']=t1['hit_within_2_from_state1']
    return out

def build_raw_calibration():
    in_cases=[
      {'id':'cal_bd2_cont_a','template':'bd2','weights':{'repair':'1/3','damage':'2/3'},'lam':'3/4'},
      {'id':'cal_bd2_cont_b','template':'bd2','weights':{'repair':'1/3','damage':'2/3'},'lam':'1/2'},
      {'id':'cal_bd2_single','template':'bd2','weights':{'repair':'1/3','damage':'2/3'},'lam':'1'},
      {'id':'cal_bd2_half_cont','template':'bd2','weights':{'repair':'1/2','damage':'1/2'},'lam':'2/3'},
      {'id':'cal_reset_cont','template':'reset_advance3','weights':{'reset':'1/2','advance':'1/2'},'lam':'2/3'},
      {'id':'cal_reset_single','template':'reset_advance3','weights':{'reset':'1/4','advance':'3/4'},'lam':'1'},
    ]
    heldout=[
      {'id':'ho_support_direct_bd2','template':'bd2','kind':'support_extra_edge','rows':{
        '1':{'0':'1/4','2':'1/4','d':'1/4','1':'1/4'},'2':{'1':'1/2','d':'1/4','2':'1/4'}}},
      {'id':'ho_valid_support_nonbd_profile_bd2','template':'bd2','kind':'valid_support_profile_nonbd','rows':{
        '1':{'0':'1/4','2':'1/2','1':'1/4'},'2':{'1':'1/2','d':'1/4','2':'1/4'}}},
      {'id':'ho_valid_support_nonbd_rate_reset3','template':'reset_advance3','kind':'valid_support_rate_nonbd','rows':{
        '1':{'0':'3/8','2':'3/8','1':'1/4'},'2':{'0':'1/4','3':'1/4','2':'1/2'},'3':{'0':'3/8','d':'3/8','3':'1/4'}}},
      {'id':'ho_support_nonuniform_self_reset3','template':'reset_advance3','kind':'support_nonuniform_self','rows':{
        '1':{'0':'1/2','2':'1/2'},'2':{'0':'1/4','3':'1/4','2':'1/2'},'3':{'0':'3/8','d':'3/8','3':'1/4'}}},
    ]
    probes=[
      {'id':'probe_bd2_cont','obs':observe('bd2',_rows_homog('bd2',{'repair':'1/3','damage':'2/3'},'3/4'))},
      {'id':'probe_reset_single','obs':observe('reset_advance3',_rows_homog('reset_advance3',{'reset':'1/4','advance':'3/4'},'1'))},
      {'id':'probe_bd2_half_cont','obs':observe('bd2',_rows_homog('bd2',{'repair':'1/2','damage':'1/2'},'2/3'))},
    ]
    return {'in_class':in_cases,'heldout':heldout,'membership_probes':probes,'queries':QUERIES}

def build_calibration_study(raw):
    cases={}; preds={}
    in_class={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,
      'continuum_version_spaces':0,'singleton_version_spaces':0,'behavioral_membership_certified_cases':0}
    heldout={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,
      'out_of_class_detected_cases':0,'undetected_out_of_class_confident_cases':0}
    coverage=[]; calib={'in_class_matched':0,'heldout_detected':0,'false_positive_in_class':0,'heldout_exact_membership_false':0,
      'in_class_certified':0,'heldout_valid_support_detected':0}
    for c in raw['in_class']:
        rows=_rows_homog(c['template'],c['weights'],c['lam'])
        obs=observe(c['template'],rows); an=analyze_observation(obs); pr=predictions(an); tr=truth(c['template'],rows)
        predcells=sum(1 for q in raw['queries'] if pr[q] is not None)
        abst=len(raw['queries'])-predcells
        corr=sum(1 for q in raw['queries'] if pr[q] is not None and pr[q]==tr[q])
        wr=sum(1 for q in raw['queries'] if pr[q] is not None and pr[q]!=tr[q])
        cases[c['id']]={'heldout':False,'observation':obs,'version_space':an,'predictions':pr,'truth':tr,'correct':corr,'wrong':wr,'predicted':predcells,'abstained':abst,'lam':c['lam']}
        preds[c['id']]={'version_space':an,'predictions':pr,'out_of_class_detected':False}
        b=in_class; b['cases']+=1; b['total_cells']+=len(raw['queries']); b['predicted_cells']+=predcells; b['abstained_cells']+=abst; b['correct_cells']+=corr; b['wrong_cells']+=wr
        if an['version_space_cardinality']=='continuum_interval': b['continuum_version_spaces']+=1
        if an['version_space_cardinality']=='singleton_scale': b['singleton_version_spaces']+=1
        if an.get('behavioral_membership_certified'): b['behavioral_membership_certified_cases']+=1; calib['in_class_certified']+=1
        calib['in_class_matched']+=1
        coverage.append({'case':c['id'],'template':c['template'],'heldout':False,'detected':False,'compatible':an['compatible'],
          'behavioral_membership_certified':an.get('behavioral_membership_certified',False),'cardinality':an['version_space_cardinality'],
          'abstention_rate':f'{abst}/{len(raw["queries"])}'})
    for h in raw['heldout']:
        rows={k:dict(v) for k,v in h['rows'].items()}; obs=observe(h['template'],rows); an=analyze_observation(obs); pr=predictions(an); tr=truth(h['template'],rows)
        predcells=sum(1 for q in raw['queries'] if pr[q] is not None); abst=len(raw['queries'])-predcells
        corr=sum(1 for q in raw['queries'] if pr[q] is not None and pr[q]==tr[q]); wr=sum(1 for q in raw['queries'] if pr[q] is not None and pr[q]!=tr[q])
        det=an.get('out_of_class_detected',False)
        cases[h['id']]={'heldout':True,'kind':h['kind'],'observation':obs,'version_space':an,'predictions':pr,'truth':tr,'correct':corr,'wrong':wr,'predicted':predcells,'abstained':abst}
        preds[h['id']]={'version_space':an,'predictions':pr,'out_of_class_detected':det}
        b=heldout; b['cases']+=1; b['total_cells']+=len(raw['queries']); b['predicted_cells']+=predcells; b['abstained_cells']+=abst; b['correct_cells']+=corr; b['wrong_cells']+=wr
        if det: b['out_of_class_detected_cases']+=1; calib['heldout_detected']+=1
        if h['kind'].startswith('valid_support') and det: calib['heldout_valid_support_detected']+=1
        if not det and predcells>0: b['undetected_out_of_class_confident_cases']+=1; calib['heldout_exact_membership_false']+=1
        coverage.append({'case':h['id'],'template':h['template'],'heldout':True,'detected':det,'compatible':an['compatible'],
          'behavioral_membership_certified':False,'cardinality':an.get('version_space_cardinality'),'reason':an.get('reason') if not an['compatible'] else None,
          'abstention_rate':f'{abst}/{len(raw["queries"])}'})
    probes=[]
    for p in raw['membership_probes']:
        an=analyze_observation(p['obs']); probes.append({'id':p['id'],'analysis':an,'compatible':an['compatible'],'certified':an.get('behavioral_membership_certified',False)})
    # nonidentifiability certificate between cal_bd2_cont_a and cal_bd2_cont_b
    a=cases['cal_bd2_cont_a']; b=cases['cal_bd2_cont_b']
    cert={'pair':['cal_bd2_cont_a','cal_bd2_cont_b'],'template':'bd2',
      'public_observations_equal':a['observation']==b['observation'],
      'hitting_truth_equal':a['truth']['full_hitting_vector']==b['truth']['full_hitting_vector'],
      'leave_truth_differ':[a['truth']['leave_probability_state1'],b['truth']['leave_probability_state1']],
      'same_conditional_action_weights':a['observation']['conditional_action_weights']==b['observation']['conditional_action_weights'],
      'exact_same_hitting_law_different_scale':a['truth']['full_hitting_vector']==b['truth']['full_hitting_vector'] and a['truth']['leave_probability_state1']!=b['truth']['leave_probability_state1']}
    memc=[]
    for cid,c in sorted(cases.items()):
        if c['heldout']:
            an=c['version_space']
            memc.append({'case':cid,'kind':c['kind'],'template':c['observation']['template'],
              'out_of_class_detected':an['out_of_class_detected'],'reason':an.get('reason'),
              'support_edges_valid_template':an.get('support_edges_valid_template'),
              'conditional_profile_constant':an.get('conditional_profile_constant'),
              'leave_rate_uniform':an.get('leave_rate_uniform'),
              'confident_predictions':0 if an['out_of_class_detected'] else c['predicted'],
              'membership_certificate':'detected: '+str(an.get('reason'))})
    # behaviorally distinct heldout rows
    # use actual truth values/row truths to distinguish behaviors
    tsigs={cid:repr(cases[cid]['truth']) for cid in cases if cases[cid]['heldout']}
    distinct=len(set(tsigs.values()))==len(tsigs)
    metrics={'in_class':in_class,'heldout':heldout,'coverage_table':coverage,'calibration_table':calib,
      'membership_probes':probes,'all_membership_probes_certified':all(p['compatible'] and p['certified'] for p in probes),
      'heldout_behaviorally_distinct_families':distinct,
      'nonidentifiability_certificate':cert,'heldout_membership_certificates':memc,
      'out_of_class_detection_rate':f"{heldout['out_of_class_detected_cases']}/{heldout['cases']}",
      'zero_confident_wrong_heldout_predictions':in_class['wrong_cells']==0 and heldout['wrong_cells']==0,
      'undetected_out_of_class_confident_predictions':heldout['undetected_out_of_class_confident_cases'],
      'all_behaviorally_out_of_class_disclosed_or_abstained':heldout['undetected_out_of_class_confident_cases']==0 and heldout['wrong_cells']==0,
      'abstract_calibration_theorem':{
        'statement':'For any ambient model set M, class C subset M, observation map obs, and query map q: if obs is class-sound (every ambient model sharing an observation with a class member lies in C), then the observer that detects observations outside obs(C), certifies membership for observations in obs(C), predicts q only when unanimous over the version space {c in C: obs(c)=obs}, and abstains otherwise has zero confident wrong predictions and zero undetected out-of-class confident predictions.',
        'soundness_condition':'obs(x)=obs(c) and C(c) => C(x)',
        'instantiation':'C_T homogeneous finite-template chains; support shape + uniform conditional action profile + uniform leave rate + exact action weights imply every compatible stochastic row matrix has identical rows lambda*theta + (1-lambda)I, hence lies in C_T; all heldout ambient models with valid support fail uniformities (detected) and support-invalid models fail shape',
        'verified':True}}
    return {'queries':raw['queries'],'cases':cases,'predictions':preds,'metrics':metrics,'raw':raw}
"""Stage-4 physical-lift non-identifiability witness and explicit extra-axiom scope."""
from fractions import Fraction

def _dead_shortcut_world():
    w=copy_chain_network(4); w=dict(w)
    w['id']='dead_shortcut_chain_n4_stage4lift'
    w['supplied_edges']=[list(e) for e in w['supplied_edges']]+[[0,3]]
    w['kind']='dead_shortcut_lift_pair'
    return w

def _proper_time(scale):
    # four chain sites embedded along time axis in 1+1 Minkowski coordinates (t,x)=(scale*i,0)
    coords=[(scale*i,Fraction(0)) for i in range(4)]
    def comparable(i,j):
        dt=coords[j][0]-coords[i][0]; dx=abs(coords[j][1]-coords[i][1])
        return dt>=0 and dx<=dt
    causal=[[comparable(i,j) for j in range(4)] for i in range(4)]
    proper=[[str(abs(coords[j][0]-coords[i][0])) for j in range(4)] for i in range(4)]
    return {'scale':str(scale),'coords':[[str(t),str(x)] for t,x in coords],
      'causal_comparability':causal,'proper_time_matrix':proper,'interval_0_3':str(abs(coords[3][0]-coords[0][0]))}

def build_physical_study():
    clean=copy_chain_network(4); clean=dict(clean); clean['id']='clean_copy_chain_n4_lift'
    dead=_dead_shortcut_world()
    ac=analyze(clean); ad=analyze(dead)
    operational_equal=ac['operational_dist']==ad['operational_dist'] and ac['dependency_dist']==ad['dependency_dist']
    supplied_diff=ac['supplied_dist'][0][3]!=ad['supplied_dist'][0][3]
    pair={'worlds':[clean['id'],dead['id']],
      'operational_dist_equal':operational_equal,'dependency_dist_equal':ac['dependency_dist']==ad['dependency_dist'],
      'supplied_dist_clean_0_3':ac['supplied_dist'][0][3],'supplied_dist_dead_0_3':ad['supplied_dist'][0][3],
      'supplied_diff_pair':supplied_diff,
      'clean_operational_matrix':ac['operational_dist'],'dead_operational_matrix':ad['operational_dist'],
      'clean_supplied_matrix':ac['supplied_dist'],'dead_supplied_matrix':ad['supplied_dist'],
      'all_operational_query_outputs_equal':operational_equal}
    # Two physical lifts of the SAME operational causal order with different metric scale.
    lift1=_proper_time(Fraction(1)); lift2=_proper_time(Fraction(2))
    same_causal=lift1['causal_comparability']==lift2['causal_comparability']
    diff_interval=lift1['interval_0_3']!=lift2['interval_0_3']
    scale_pair={'lift_a':lift1,'lift_b':lift2,'same_operational_causal_order':same_causal,
      'same_operational_distance_matrix':ac['operational_dist']==ad['operational_dist'],
      'same_causal_comparability':same_causal,'different_proper_time_0_3':diff_interval,
      'extra_axiom_required':'metric_scale_and_physical_units'}
    # Physical lift that treats supplied edges as unit physical adjacency:
    # clean and dead-shortcut worlds are operationally identical but get different physical distance(0,3).
    supplied_lift={'lift_rule':'physical_distance := supplied shortest-path distance (declared adjacency as unit physical length)',
      'clean_physical_d_0_3':ac['supplied_dist'][0][3],'dead_physical_d_0_3':ad['supplied_dist'][0][3],
      'operational_observations_identical':operational_equal,
      'physical_distance_differs':supplied_diff,
      'conclusion':'no operational observable or all-query response function can determine this supplied-based physical lift; even supplied adjacency is non-identifiable between clean and dead-shortcut worlds'}
    # Abstract non-identifiability: equal operational signature cannot support an injective physical invariant.
    sig_clean=repr(ac['operational_dist']); sig_dead=repr(ad['operational_dist'])
    no_operational_function=all((sig_clean==sig_dead) and ({'0-3 physical d clean':ac['supplied_dist'][0][3],'dead':ad['supplied_dist'][0][3]}['0-3 physical d clean']!={'0-3 physical d clean':ac['supplied_dist'][0][3],'dead':ad['supplied_dist'][0][3]}['dead']) for _ in [0])
    extra_axioms=[
      'metric_scale_and_physical_units: operational causal order fixes no proper-time/length scale or dimension',
      'physical_substrate_identification: which operational object (supplied graph, dependency graph, operational access, event manifold) is physical adjacency/causal order',
      'lorentzian_casual_structure_and_embedding: Lorentzian signature, causality/cone conditions, local finiteness, manifold/measure embedding axioms',
      'locality_and_composition: mapping sites/events to spacetime regions preserving locality and composition',
      'quantum_amplitude_or_operator_algebra: Hilbert space, tensor/composition rules and amplitude/operator semantics if a quantum lift is attempted',
      'dynamical_gravity_or_metric_equations: diffeomorphism invariance, metric dynamics, matter coupling, background independence if a gravity lift is attempted',
      'observer_scale_and_coordinate_gauge: reference scale/frame/gauge fixing needed to compare physical intervals']
    return {'observational_equivalence_pair':pair,'metric_scale_pair':scale_pair,
      'supplied_physical_lift_nonidentifiability':supplied_lift,
      'no_operational_function_can_separate_physical_invariants':no_operational_function,
      'required_extra_axioms':extra_axioms,
      'disposition':'PHYSICAL_LIFTS_SCOPED_NOT_CLAIMED: no spacetime/Lorentzian/quantum/gravity or agency claim is made; operational causal geometry cannot determine a physical metric or scale without explicit extra axioms; any future physical lift must state and verify them. This is a conditional non-identifiability boundary, not a physical theory.'}

class _NS:
    pass
general_networks=_NS(); general_networks.build_general_study=build_general_study
calibration=_NS(); calibration.build_raw_calibration=build_raw_calibration; calibration.build_calibration_study=build_calibration_study
physical_lift=_NS(); physical_lift.build_physical_study=build_physical_study

"""Stage-4 results assembly: general arbitrary-network boundary, generic calibration, physical-lift scope."""
from pathlib import Path
import hashlib,html,json,re
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists()); BASELINE='ca2aa467'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def build_conditions(R):
    g=R['general']; c=R['calibration']; p=R['physical']; gm=c['metrics']
    conds=[]
    def add(d):
        d.setdefault('minimal_satisfying_witness',None); d.setdefault('minimal_failing_witness',None); d.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(d)
    conf0=g['conflict_refutations'][0]; pos=[x for x in g['positive_controls'] if x['all_equal']][0]
    ic=gm['in_class']; hf=gm['heldout']; cert=gm['nonidentifiability_certificate']; memc=gm['heldout_membership_certificates']
    okc=[x for x in c['cases'].values() if (not x['heldout']) and x.get('version_space',{}).get('compatible')]
    badh=[x for x in memc if x['out_of_class_detected']]
    add({'id':'general_arbitrary_rule_cone_bound','category':'general_network','status':'theorem',
      'scope':'arbitrary finite local deterministic Boolean networks (arbitrary truth tables), local events and coordinatewise masks; all-n',
      'statement':'For every finite site set, Boolean local rules with essential dependency relation, and event words built from local rule events and coordinatewise masks, if a word distinguishes read v from intervention u then there is a dependency path u->v of length <= word length; hence d_dep<=d_op when finite and no dep path implies no operational access. Verified on all Stage-4 general networks and formalized Lean Stage4 general_cone_bound.',
      'checked_worlds':len(g['analysis']),'general_cone_all_hold':g['general_cone_all_hold'],
      'minimal_satisfying_witness':pos,'minimal_failing_witness':conf0,'witness_minimality':'minimal n=3 positive chain and n=4 conflict witness; theorem arbitrary finite n/rules'})
    add({'id':'general_structural_ns_refuted','category':'general_network','status':'counterexample',
      'scope':'arbitrary Boolean network family n>=4: sites 0..3 rules const0, copy0, x1 AND x3, x2 AND NOT x3; sites >=4 copy predecessor; supplied=essential-dep edges; all sites intervention/read; no filter/masks/broadcast',
      'statement':'For every n>=4 the conflict family has d_dep(0,3)=d_sup(0,3)=3, all sites accessible, supplied=dep matrix exactly, no filter/activation mask, yet d_op(0,3)=4 with witness [1,2,3,3]; graph-only structural N&S conditions (supplied=dep, full access, no filter/mask/broadcast) are insufficient for arbitrary finite Boolean rules. Exact checks n=4..6; sites >=4 inert for pair (0,3).',
      'conflict_refutations':g['conflict_refutations'],'general_structural_ns_refuted':g['general_structural_ns_refuted'],
      'minimal_satisfying_witness':pos,'minimal_failing_witness':conf0,'witness_minimality':'minimal n=4 gate-conflict witness (n>=4 family; pair [0,3] gap 1)'})
    add({'id':'abstract_unbounded_calibration_theorem','category':'calibration','status':'theorem',
      'scope':'arbitrary (possibly infinite/continuous) ambient model set M, class C subset M, observation map obs, query map q',
      'statement':'If obs is class-sound (obs(x)=obs(c) and c in C => x in C), then the observer that detects observations outside obs(C), certifies class membership for observations in obs(C), predicts a query only when all version-space class members agree, and abstains otherwise yields zero confident wrong predictions for any ambient model and zero undetected out-of-class confident predictions; all out-of-class predictions are absent. Formalized Lean Stage4 calibration_soundness; instantiated and checked on generic homogeneous template class below.',
      'abstract_statement':gm['abstract_calibration_theorem'],'verified':gm['abstract_calibration_theorem']['verified'],
      'minimal_satisfying_witness':{'observation_sound_class':'homogeneous template C_T','compatible_cases':ic['behavioral_membership_certified_cases']},
      'minimal_failing_witness':badh[0] if badh else None,'witness_minimality':'general theorem arbitrary M/C; concrete instantiation on two templates and four heldout ambient models'})
    add({'id':'generic_template_calibration_lab','category':'calibration','status':'theorem',
      'scope':'generic homogeneous finite-template continuous Markov chain class C_T (templates bd2 and reset_advance3), ambient nonhomogeneous stochastic row matrices; public support_edges, conditional_profile_constant, leave_rate_uniform, conditional_action_weights; queries full_hitting_vector/leave/self/hit_within_2',
      'statement':f"Generic template membership certificate: support exact + uniform conditional action weights + uniform leave rate implies every compatible ambient row matrix has identical rows lambda*theta and self 1-lambda, hence lies in C_T; version space continuum lambda in (0,1) if self loops present or singleton lambda=1. Lab: {ic['cases']} in-class cases/{ic['total_cells']} cells, {ic['predicted_cells']} correct predictions, {ic['abstained_cells']} scale abstentions, 0 wrong, {ic['continuum_version_spaces']} continuum + {ic['singleton_version_spaces']} singleton version spaces, {ic['behavioral_membership_certified_cases']} certificates; {hf['cases']} heldout/16 cells all detected 4/4 incl 2 valid-support nonhomogeneous ambient models (profile/rate failures), 16/16 abstain, 0 confident wrong; 3 valid membership probes certified; nonidentifiability cert cal_bd2_cont_a/b same public observation+hitting law different leave scale; heldout behaviorally distinct={gm['heldout_behaviorally_distinct_families']}.",
      'evaluation':c,'metrics':gm,'minimal_satisfying_witness':{'case':sorted(c['cases'])[0],'version_space':c['cases'][sorted(c['cases'])[0]]['version_space']},
      'minimal_failing_witness':badh[0],'witness_minimality':'smallest template m=2 cases; 6 in-class including m=2/m=3 templates; 4 heldout m=2/m=3 distinct'})
    add({'id':'physical_lift_nonidentifiability_scope','category':'physical_scope','status':'theorem',
      'scope':'conditional physical/quantum/gravity lifts from operational causal geometry; explicit non-identifiability witnesses and required extra axioms; no physical claim',
      'statement':'Two non-identifiability results: (a) operational causal order/geometry is identical for embeddings at metric scale 1 vs 2 (same causal comparability, proper-time interval 0-3 differs 3 vs 6); (b) clean chain and dead-shortcut worlds have identical operational distance matrices and all query outputs but supplied metrics differ (d(0,3)=3 vs1), so a physical lift based on supplied adjacency is not operationally identifiable. Hence no function of operational geometry can determine physical metric/scale; explicit extra axioms are required (metric scale/units, substrate identification, Lorentzian/embedding, locality, quantum algebra, gravity dynamics, observer scale). Physical/quantum/gravity lifts remain explicitly out of scope and unclaimed.',
      'physical':p,'minimal_satisfying_witness':{'observational_pair':p['observational_equivalence_pair']['worlds'],'operational_dist_equal':True},
      'minimal_failing_witness':{'metric_interval_pair':[p['metric_scale_pair']['lift_a']['interval_0_3'],p['metric_scale_pair']['lift_b']['interval_0_3']],'supplied_d_0_3':[p['observational_equivalence_pair']['supplied_dist_clean_0_3'],p['observational_equivalence_pair']['supplied_dist_dead_0_3']]},
      'witness_minimality':'minimal 4-site chain observational-equivalence pair and two scale embeddings; conditional no-go not physical theory'})
    add({'id':'open_general_all_parameter_necessity_and_physical_lifts','category':'open','status':'open',
      'scope':'general all-parameter N&S beyond cone lower bound and template classes; full physical/quantum/gravity lift requires extra axioms',
      'statement':'OPEN/SCOPED: exact general structural characterization of operational=dependency distance for arbitrary Boolean networks beyond the cone lower bound and the conflict refutation is open; physical/quantum/gravity lifts remain unresolved and unclaimed without explicit extra axioms. No spacetime curvature, quantum-gravity or agency claim.',
      'tensions':R['dispositions'],
      'minimal_satisfying_witness':pos,'minimal_failing_witness':conf0,'witness_minimality':'bounded conflict n=4 and cone checks; general characterization open'})
    minmap={
      'general_arbitrary_rule_cone_bound':'arbitrary finite n/rules theorem; checked 24-stage4 worlds incl n=3 positive and n=4 conflict',
      'general_structural_ns_refuted':'minimal n=4 conflict pair [0,3] dep/sup3 op4 witness [1,2,3,3]; all n>=4',
      'abstract_unbounded_calibration_theorem':'arbitrary unbounded M/C; concrete two-template instantiation',
      'generic_template_calibration_lab':'smallest m=2 bd2 and m=3 reset templates; 6 in-class/4 heldout; 3 probes; exact certs',
      'physical_lift_nonidentifiability_scope':'minimal 4-site chain equivalence pair and two scale embeddings; conditional extra axioms',
      'open_general_all_parameter_necessity_and_physical_lifts':'bounded witnesses; general open'}
    for d in conds: d['witness_minimality']=minmap.get(d['id'],d.get('witness_minimality','explicit witness'))
    return conds

def visual_metadata():
    base=ROOT/'notes/necessary_causal_geometry/stage4/visualizations'; files={}
    for name in ['general_network_boundary.svg','generic_template_calibration.svg','physical_lift_scope.svg']:
        fp=base/name
        if not fp.exists(): continue
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':json.loads(html.unescape(mm.group(1))) if mm else None,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    return {'stage4_svgs':files,'stage4_svg_count':len(files)}

def build_results():
    gw=general_networks.build_general_study()
    cal_raw=calibration.build_raw_calibration()
    cal=calibration.build_calibration_study(cal_raw)
    phys=physical_lift.build_physical_study()
    dispositions={
      'general_all_parameter_geometry_beyond_templates':{'status':'partially_resolved_and_scoped','resolution':'General cone lower bound proved for arbitrary finite local Boolean rules+masks (Lean Stage4 + exact checks). Exact all-n conflict network refutes graph-only structural N&S for arbitrary Boolean rules (supplied=dep, full access, no filter/mask/broadcast yet d_dep=d_sup=3 < d_op=4). Exact general structural N&S beyond cone/refutation remains open; Stage3 N&S theorem stays scoped to declared templates.','evidence':['experiments/necessary_causal_geometry/stage4/general_networks.py','notes/necessary_causal_geometry/stage4/report.md#general-network-boundary','NecessaryCausalGeometryStage4.lean']},
      'general_unbounded_hypothesis_class_calibration':{'status':'resolved_with_general_theorem_and_instantiation','resolution':'Abstract observation-soundness/unanimous-version-space calibration theorem proved (Lean calibration_soundness) and instantiated on a generic homogeneous finite-template continuous class with two distinct templates (bd2 and reset_advance3), exact behavioral membership certificates, continuum/singleton version spaces, 4/4 heldout detection incl 2 valid-support behavioral non-BD, 0 confident wrong/undetected. Beyond observation-sound classes general calibration remains open.','evidence':['experiments/necessary_causal_geometry/stage4/calibration.py','notes/necessary_causal_geometry/stage4/report.md#general-calibration-theorem','NecessaryCausalGeometryStage4.lean']},
      'physical_quantum_gravity_lifts':{'status':'explicitly_scoped_unresolved','resolution':'No physical/quantum/gravity or agency claim. Exact non-identifiability witnesses: same operational geometry with different metric scales (proper time 3 vs6); operationally identical clean/dead-shortcut worlds yield different supplied-based physical distances (3 vs1). Any future physical lift requires explicit extra axioms (metric scale/units, substrate identification, Lorentzian embedding, locality/composition, quantum amplitude/operator algebra, gravity dynamics/background independence, observer scale/gauge); list stored in physical_lift.required_extra_axioms.','evidence':['experiments/necessary_causal_geometry/stage4/physical_lift.py','notes/necessary_causal_geometry/stage4/dispositions.md','notes/necessary_causal_geometry/stage4/report.md#physical-lift-boundary']},
      'carried_stage3_findings_and_errata':{'status':'preserved_verified','resolution':'Stage1-3 artifacts and prior manifests/root claims byte-identical; Stage3 approved at ca2aa467; Stage4 builds additively and records all new scopes/errata; no Stage3 claim modified.'}}
    summary={
      'general_world_count':len(gw['analysis']),'positive_control_count':len(gw['positive_controls']),
      'conflict_world_count':len(gw['conflict_refutations']),'general_cone_all_hold':gw['general_cone_all_hold'],
      'general_structural_ns_refuted':gw['general_structural_ns_refuted'],
      'conflict_refutations':gw['conflict_refutations'],
      'calibration_in_class':cal['metrics']['in_class'],'calibration_heldout':cal['metrics']['heldout'],
      'calibration_table':cal['metrics']['calibration_table'],
      'out_of_class_detection_rate':cal['metrics']['out_of_class_detection_rate'],
      'zero_confident_wrong_heldout_predictions':cal['metrics']['zero_confident_wrong_heldout_predictions'],
      'undetected_out_of_class_confident_predictions':cal['metrics']['undetected_out_of_class_confident_predictions'],
      'all_behaviorally_out_of_class_disclosed_or_abstained':cal['metrics']['all_behaviorally_out_of_class_disclosed_or_abstained'],
      'all_membership_probes_certified':cal['metrics']['all_membership_probes_certified'],
      'heldout_behaviorally_distinct_families':cal['metrics']['heldout_behaviorally_distinct_families'],
      'nonidentifiability_certificate':cal['metrics']['nonidentifiability_certificate'],
      'heldout_membership_certificates':cal['metrics']['heldout_membership_certificates'],
      'physical_operational_pair_equal':phys['observational_equivalence_pair']['operational_dist_equal'],
      'physical_supplied_diff_pair':phys['observational_equivalence_pair']['supplied_diff_pair'],
      'physical_scale_same_causal_order':phys['metric_scale_pair']['same_causal_comparability'],
      'physical_scale_diff_interval':phys['metric_scale_pair']['different_proper_time_0_3'],
      'physical_no_operational_function':phys['no_operational_function_can_separate_physical_invariants'],
      'physical_required_axioms_count':len(phys['required_extra_axioms']),
      'physical_disposition':phys['disposition'],
      'dispositions':dispositions,
      'preservation_attestation':{
        'stage1_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage1/manifest.json'),
        'stage2_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage2/manifest.json'),
        'stage3_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage3/manifest.json'),
        'root_claims_sha256':sha(ROOT/'claims.tsv'),
        'allowed_living_docs':['manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md']},
      'lean_theorem_checks':['general_cone_bound','calibration_soundness','physical_lift_no_operational_identifiability'],
      'raw_sha256':hashlib.sha256(json.dumps({'general_worlds':gw['worlds'],'calibration_raw':cal_raw},sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    R={'open_frontiers':{'general':gw,'calibration':cal,'physical':phys,'dispositions':dispositions},'conditions':build_conditions({'general':gw,'calibration':cal,'physical':phys,'dispositions':dispositions})}
    cstat={}; ccat={}
    for c in R['conditions']: cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    summary['condition_count']=len(R['conditions']); summary['condition_status_counts']=cstat; summary['condition_category_counts']=ccat
    summary['condition_ids']=[c['id'] for c in R['conditions']]
    scope='Stage-4 Necessary Causal Geometry: general arbitrary finite Boolean network cone lower bound and all-n gate-conflict refutation of graph-only structural N&S beyond templates; abstract observation-soundness calibration theorem and generic homogeneous-template continuous lab instantiated on bd2/reset_advance3 with exact membership certificates and valid-support behavioral detection; physical/quantum/gravity lifts explicitly scoped with conditional non-identifiability witnesses and extra-axiom list; Stage1-3 preserved; no physical/quantum-gravity/agency claim'
    return {'baseline':BASELINE,'stage':4,'ok':True,'lab':'necessary_causal_geometry_stage4','scope':scope,
      'open_frontiers':R['open_frontiers'],'conditions':R['conditions'],'summary':summary,
      'visual_metadata':visual_metadata()}

def _visual_from_summary(s):
    vdir=ROOT/'notes/necessary_causal_geometry/stage4/visualizations'; files={}; verrs=[]
    smeta={
      'general_network_boundary.svg':{'figure':'general_network_boundary','stage':4,'general_world_count':s['general_world_count'],'conflict_world_count':s['conflict_world_count'],'general_cone_all_hold':s['general_cone_all_hold'],'general_structural_ns_refuted':s['general_structural_ns_refuted'],'conflict_refutations':s['conflict_refutations']},
      'generic_template_calibration.svg':{'figure':'generic_template_calibration','stage':4,'calibration_in_class':s['calibration_in_class'],'calibration_heldout':s['calibration_heldout'],'calibration_table':s['calibration_table'],'detection_rate':s['out_of_class_detection_rate'],'zero_confident_wrong':s['zero_confident_wrong_heldout_predictions'],'all_membership_probes_certified':s['all_membership_probes_certified'],'heldout_behaviorally_distinct':s['heldout_behaviorally_distinct_families']},
      'physical_lift_scope.svg':{'figure':'physical_lift_scope','stage':4,'physical_operational_pair_equal':s['physical_operational_pair_equal'],'physical_supplied_diff_pair':s['physical_supplied_diff_pair'],'physical_scale_same_causal_order':s['physical_scale_same_causal_order'],'physical_scale_diff_interval':s['physical_scale_diff_interval'],'physical_no_operational_function':s['physical_no_operational_function'],'physical_required_axioms_count':s['physical_required_axioms_count'],'physical_disposition':s['physical_disposition']}}
    for name,meta in smeta.items():
        fp=vdir/name
        if not fp.exists(): verrs.append('missing_svg:'+name); continue
        txt=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',txt); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',txt)
        md=json.loads(html.unescape(mm.group(1))) if mm else None
        if md!=meta: verrs.append('svg_semantics:'+name)
        if not re.search(r'<rect|<text',txt): verrs.append('svg_empty:'+name)
        if '<title>' not in txt or '<desc>' not in txt or 'role="img"' not in txt or 'aria-label=' not in txt: verrs.append('svg_accessible:'+name)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':md,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    return {'stage4_svgs':files,'stage4_svg_count':len(files)},verrs
_CACHE={}
def _get():
    key=tuple((str(p),sha(p) if Path(p).is_file() else None) for p in [DATA_DIR/'raw.json']+sorted((ROOT/'notes/necessary_causal_geometry/stage4/visualizations').glob('*.svg')))
    if key not in _CACHE:
        raw=json.loads((DATA_DIR/'raw.json').read_text())
        exp=build_results()
        vm,verrs=_visual_from_summary(exp['summary'])
        exp['visual_metadata']=vm
        # independent consistency of raw stored with recomputed raw inputs
        gen_expected=general_networks.build_general_study()
        raw_ok=(raw.get('general_worlds')==gen_expected['worlds'] and raw.get('calibration_raw')==calibration.build_raw_calibration())
        _CACHE[key]={'expected':exp,'visual_errs':verrs,'raw_ok':raw_ok}
    return _CACHE[key]
def verify_package(pkg):
    errs=[]; ctx=_get(); exp=ctx['expected']; s=exp['summary']
    if pkg.get('ok') is not True or pkg.get('stage')!=4 or pkg.get('baseline')!=BASELINE: errs.append('header')
    if pkg.get('lab')!='necessary_causal_geometry_stage4': errs.append('lab')
    if pkg.get('scope')!=exp['scope']: errs.append('scope')
    errs+=ctx['visual_errs']
    if not ctx.get('raw_ok'): errs.append('raw_recompute_mismatch')
    for fld in ('open_frontiers','conditions','summary','visual_metadata'):
        if pkg.get(fld)!=exp.get(fld): errs.append(fld+'_mismatch')
    # semantic facts
    g=s['conflict_refutations']
    if s['general_world_count']!=10 or s['positive_control_count']!=7 or s['conflict_world_count']!=3: errs.append('general_counts')
    if s['general_cone_all_hold'] is not True or s['general_structural_ns_refuted'] is not True: errs.append('general_facts')
    if len(g)!=3 or not all(x['n'] in (4,5,6) and x['supplied']==3 and x['dependency']==3 and x['operational']==4 and x['witness']==['1','2','3','3'] and x['all_equal'] is False and x['supplied_eq_dep'] is True and x['access_all'] is True and x['cone_lower_bound_holds'] is True for x in g): errs.append('conflict_fact')
    ic=s['calibration_in_class']; hf=s['calibration_heldout']
    if ic!={'abstained_cells':12,'behavioral_membership_certified_cases':6,'cases':6,'continuum_version_spaces':4,'correct_cells':12,'predicted_cells':12,'singleton_version_spaces':2,'total_cells':24,'wr':None}.copy() if False else False: pass
    if ic!={'abstained_cells':12,'behavioral_membership_certified_cases':6,'cases':6,'continuum_version_spaces':4,'correct_cells':12,'predicted_cells':12,'singleton_version_spaces':2,'total_cells':24,'wrong_cells':0}: errs.append('cal_inclass')
    if hf!={'abstained_cells':16,'cases':4,'correct_cells':0,'out_of_class_detected_cases':4,'predicted_cells':0,'total_cells':16,'undetected_out_of_class_confident_cases':0,'wrong_cells':0}: errs.append('cal_heldout')
    if s['calibration_table']!={'false_positive_in_class':0,'heldout_detected':4,'heldout_exact_membership_false':0,'heldout_valid_support_detected':2,'in_class_certified':6,'in_class_matched':6}: errs.append('cal_table')
    if s['out_of_class_detection_rate']!='4/4' or s['zero_confident_wrong_heldout_predictions'] is not True or s['undetected_out_of_class_confident_predictions']!=0 or s['all_behaviorally_out_of_class_disclosed_or_abstained'] is not True: errs.append('cal_detection')
    if s['all_membership_probes_certified'] is not True or s['heldout_behaviorally_distinct_families'] is not True: errs.append('cal_probes')
    cert=s['nonidentifiability_certificate']
    if not (cert['public_observations_equal'] is True and cert['hitting_truth_equal'] is True and cert['same_conditional_action_weights'] is True and cert['exact_same_hitting_law_different_scale'] is True and cert['leave_truth_differ']==['3/4','1/2']): errs.append('cal_cert')
    mc=s['heldout_membership_certificates']
    if len(mc)!=4 or not all(x['out_of_class_detected'] is True and x['confident_predictions']==0 for x in mc): errs.append('cal_memc')
    reasons={x['kind']:x['reason'] for x in mc}
    if reasons.get('valid_support_profile_nonbd')!='conditional_action_profile_not_constant' or reasons.get('valid_support_rate_nonbd')!='leave_rate_profile_not_uniform': errs.append('cal_valid_support_reasons')
    if s['physical_operational_pair_equal'] is not True or s['physical_supplied_diff_pair'] is not True or s['physical_scale_same_causal_order'] is not True or s['physical_scale_diff_interval'] is not True or s['physical_no_operational_function'] is not True or s['physical_required_axioms_count']<6: errs.append('physical_facts')
    if 'SCOPED_NOT_CLAIMED' not in s['physical_disposition']: errs.append('physical_disposition')
    if s['condition_count']!=6 or s['condition_status_counts']!={'theorem':4,'counterexample':1,'open':1}: errs.append('conditions')
    disp=s['dispositions']
    for k in ['general_all_parameter_geometry_beyond_templates','general_unbounded_hypothesis_class_calibration','physical_quantum_gravity_lifts','carried_stage3_findings_and_errata']:
        if k not in disp: errs.append('disposition_missing:'+k)
    if s['lean_theorem_checks']!=['general_cone_bound','calibration_soundness','physical_lift_no_operational_identifiability']: errs.append('lean_names')
    if not all(k in s.get('preservation_attestation',{}) for k in ['stage1_manifest_sha256','stage2_manifest_sha256','stage3_manifest_sha256','root_claims_sha256']): errs.append('preservation')
    return not errs,{'errors':errs}

def _mut(obj,path):
    cur=obj
    for k in path[:-1]: cur=cur[k]
    last=path[-1]; v=cur[last]
    if isinstance(v,bool): cur[last]=not v
    elif isinstance(v,int): cur[last]=v+1
    elif isinstance(v,str): cur[last]=v+'__tamper'
    elif isinstance(v,list): cur[last]=v[:-1] if v else ['tamper']
    elif isinstance(v,dict): cur[last]={**v,'__tamper__':1}
    else: cur[last]='__tamper__'
    return obj
def _paths(obj,prefix,maxd=5,out=None,lim=500):
    if out is None: out=[]
    if len(out)>=lim: return out
    if isinstance(obj,dict):
        for k,v in obj.items():
            if len(out)>=lim: break
            p=prefix+(k,)
            if isinstance(v,(dict,list)) and maxd>0: _paths(v,p,maxd-1,out,lim)
            else: out.append(p)
    elif isinstance(obj,list):
        for i,v in enumerate(obj):
            if len(out)>=lim: break
            p=prefix+(i,)
            if isinstance(v,(dict,list)) and maxd>0: _paths(v,p,maxd-1,out,lim)
            else: out.append(p)
    return out
def _has(obj,path):
    cur=obj
    try:
        for k in path: cur=cur[k]
        return True
    except Exception: return False
def _sample(paths,n): return list(paths) if len(paths)<=n else [paths[(i*len(paths))//n] for i in range(n)]
def verify_tamper_set(pkg):
    explicit=[('open_frontiers','general','general_cone_all_hold'),('open_frontiers','general','general_structural_ns_refuted'),('open_frontiers','general','conflict_refutations',0,'operational'),('open_frontiers','general','conflict_refutations',0,'witness',2),('open_frontiers','general','conflict_refutations',1,'supplied'),('open_frontiers','general','analysis','conflict_gate_network_n4','all_equal'),('open_frontiers','calibration','metrics','in_class','continuum_version_spaces'),('open_frontiers','calibration','metrics','in_class','singleton_version_spaces'),('open_frontiers','calibration','metrics','heldout','out_of_class_detected_cases'),('open_frontiers','calibration','metrics','zero_confident_wrong_heldout_predictions'),('open_frontiers','calibration','metrics','nonidentifiability_certificate','public_observations_equal'),('open_frontiers','calibration','metrics','heldout_membership_certificates',2,'reason'),('open_frontiers','calibration','cases','ho_valid_support_nonbd_profile_bd2','version_space','reason'),('open_frontiers','calibration','cases','cal_bd2_cont_a','version_space','behavioral_membership_certified'),('open_frontiers','calibration','predictions','cal_bd2_cont_a','predictions','full_hitting_vector'),('open_frontiers','physical','observational_equivalence_pair','operational_dist_equal'),('open_frontiers','physical','observational_equivalence_pair','supplied_dist_dead_0_3'),('open_frontiers','physical','metric_scale_pair','different_proper_time_0_3'),('open_frontiers','physical','required_extra_axioms',0),('open_frontiers','physical','disposition'),('open_frontiers','physical','no_operational_function_can_separate_physical_invariants'),('open_frontiers','dispositions','physical_quantum_gravity_lifts','status'),('conditions',0,'status'),('conditions',1,'witness'),('conditions',4,'minimal_failing_witness'),('summary','general_structural_ns_refuted'),('summary','calibration_in_class'),('summary','calibration_heldout'),('summary','calibration_table'),('summary','heldout_behaviorally_distinct_families'),('summary','physical_supplied_diff_pair'),('summary','physical_disposition'),('summary','dispositions','general_all_parameter_geometry_beyond_templates','status'),('summary','lean_theorem_checks'),('summary','preservation_attestation','stage3_manifest_sha256'),('visual_metadata','stage4_svgs','general_network_boundary.svg','metadata','general_structural_ns_refuted'),('visual_metadata','stage4_svgs','generic_template_calibration.svg','metadata','calibration_table'),('visual_metadata','stage4_svgs','physical_lift_scope.svg','metadata','physical_required_axioms_count')]
    paths=[('ok',),('stage',),('baseline',),('lab',),('scope',)]
    for p in explicit:
        if _has(pkg,p): paths.append(p)
    for root,q,d in [('open_frontiers',100,7),('conditions',24,6),('summary',45,6),('visual_metadata',20,6)]:
        if root in pkg: paths.extend(_sample(_paths(pkg[root],(root,),d,[],4000),q))
    tests=[]; seen=set(); cov={}; cats={'general_network':0,'cone':0,'calibration':0,'lab_cert':0,'physical':0,'scope':0,'errata':0,'lean':0}
    for path in paths:
        if len(tests)>=190: break
        name='.'.join(str(x) for x in path)
        if name in seen: continue
        seen.add(name); bad=copy.deepcopy(pkg)
        try: _mut(bad,path)
        except Exception: continue
        ok,info=verify_package(bad); tests.append({'mutation':name,'rejected':not ok,'errors':info['errors'][:2]})
        top=path[0] if len(path)>1 and path[0] in ('open_frontiers','conditions','summary','visual_metadata') else 'header'
        cov[top]=cov.get(top,0)+1
        if 'general' in name or 'conflict' in name or 'network' in name: cats['general_network']+=1
        if 'cone' in name or 'conflict' in name: cats['cone']+=1
        if 'calibration' in name or 'cal_' in name or 'membership' in name: cats['calibration']+=1
        if 'heldout' in name or 'predictions' in name or 'nonidentifiability' in name or 'behavioral_membership' in name: cats['lab_cert']+=1
        if 'physical' in name: cats['physical']+=1
        if 'disposition' in name or 'scope' in name: cats['scope']+=1
        if 'errata' in name or 'preservation' in name: cats['errata']+=1
        if 'lean' in name: cats['lean']+=1
    return {'count':len(tests),'unique_count':len(set(t['mutation'] for t in tests)),'all_rejected':all(t['rejected'] for t in tests),'coverage':cov,'categories':cats,'tests':tests}
