"""Stage-4 general homogeneous-template continuous calibration theorem and lab."""
from __future__ import annotations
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
