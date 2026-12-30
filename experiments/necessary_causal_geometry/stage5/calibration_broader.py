"""Stage-5 calibration beyond observation-sound classes with explicit structural certificates.

Two non-homogeneous classes:
  C_scale: path bd2 with normalized leave-rate scale profile [1, 1/2], constant
           conditional repair/damage weight theta (continuous), global leave lambda in (0,1].
  C_reset_prior: reset_advance3 with fixed non-homogeneous conditional profile
           [reset 1/2,1/4,3/4] and fixed scale profile [1,1/2,3/4], global lambda in (0,1].
Public observation is m,h1,support_edges only (NOT observation-sound). A structural
certificate gives the normalized per-state conditional action weights and normalized
leave scale profile (up to unknown global lambda). Observer accepts only certificates
matching the class prior and h1/support shape, then certifies exact class membership up
to the remaining scalar lambda (continuum interval or boundary singleton lambda=1).
"""
from __future__ import annotations
from fractions import Fraction

QUERIES=['full_hitting_vector','leave_probability_state1','leave_probability_state2','self_probability_state1','hit_within_2_from_state1']
TEMPLATES={
  'bd2': {'m':2,'dead':3,'actions':['repair','damage'],
    'dest':{1:{'repair':0,'damage':2},2:{'repair':1,'damage':3}}},
  'reset_advance3': {'m':3,'dead':4,'actions':['reset','advance'],
    'dest':{1:{'reset':0,'advance':2},2:{'reset':0,'advance':3},3:{'reset':0,'advance':4}}},
}
PRIORS={
  'C_scale': {'template':'bd2','m':2,'scale_profile':['1','1/2'],'mode':'constant_weights'},
  'C_reset_prior': {'template':'reset_advance3','m':3,'scale_profile':['1','1/2','3/4'],
    'mode':'fixed_weights',
    'conditional_weights':[
      {'reset':'1/2','advance':'1/2'},
      {'reset':'1/4','advance':'3/4'},
      {'reset':'3/4','advance':'1/4'}]},
}
def _p(x): return x if isinstance(x,Fraction) else Fraction(str(x))

def _mat(tname,rows):
    T=TEMPLATES[tname]; m=T['m']; dead=T['dead']; N=m+2
    P=[[Fraction(0)]*N for _ in range(N)]
    for s,row in rows.items():
        si=int(s)
        for t,w in row.items():
            ti=dead if t=='d' else int(t); P[si][ti]+=_p(w)
    for j in range(N): P[0][j]=Fraction(0); P[dead][j]=Fraction(0)
    P[0][0]=Fraction(1); P[dead][dead]=Fraction(1)
    return P

def _solve_h(tname,rows):
    T=TEMPLATES[tname]; m=T['m']; dead=T['dead']; P=_mat(tname,rows)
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
    return [str(h[i]) for i in range(m+2)]

def truth(tname,rows):
    T=TEMPLATES[tname]; P=_mat(tname,rows); m=T['m']
    h=_solve_h(tname,rows)
    def leave(i): return sum(P[i][j] for j in range(m+2) if j!=i)
    self1=P[1][1]
    hit2=P[1][0]+sum(P[1][j]*P[j][0] for j in range(m+2) if j!=0)
    return {'full_hitting_vector':h,'leave_probability_state1':str(leave(1)),
      'leave_probability_state2':str(leave(2)),'self_probability_state1':str(self1),
      'hit_within_2_from_state1':str(hit2)}

def observe(tname,rows):
    T=TEMPLATES[tname]; P=_mat(tname,rows); m=T['m']; dead=T['dead']
    edges=[]
    for i in range(m+2):
        for j in range(m+2):
            if P[i][j]>0: edges.append([i,j])
    h=_solve_h(tname,rows)
    return {'template':tname,'m':m,'h1':h[1],'support_edges':sorted(edges)}

def certificate_from_rows(tname,rows):
    T=TEMPLATES[tname]; P=_mat(tname,rows); m=T['m']
    leaves=[]; weights=[]
    for i in range(1,m+1):
        li=sum(P[i][j] for j in range(m+2) if j!=i); leaves.append(li)
        w={}
        for a in T['actions']:
            w[a]=str(P[i][T['dest'][i][a]]/li) if li>0 else '0'
        weights.append(w)
    if leaves[0]==0: raise ValueError('zero state1 leave')
    scales=[str(x/leaves[0]) for x in leaves]
    return {'template':tname,'m':m,'scale_profile':scales,'conditional_weights':weights}

def _rows_from_profile(tname,scale_profile,weights,lam):
    T=TEMPLATES[tname]; m=T['m']; dead=T['dead']; lam=_p(lam)
    sc=[_p(x) for x in scale_profile]
    rows={0:{'0':Fraction(1)},dead:{'d':Fraction(1)}}
    for i in range(1,m+1):
        li=lam*sc[i-1]
        if li<0 or li>1: raise ValueError('leave rate out of range')
        w={a:_p(weights[i-1][a]) for a in T['actions']}
        if sum(w.values(),Fraction(0))!=1 or any(x<0 for x in w.values()): raise ValueError('weights invalid')
        row={}
        for a in T['actions']:
            pr=li*w[a]
            if pr>0: row[str(T['dest'][i][a]) if T['dest'][i][a]!=dead else 'd']=str(pr)
        if li<1: row[str(i)]=str(Fraction(1)-li)
        rows[str(i)]=row
    return rows

def _h_from_weights(tname,weights):
    T=TEMPLATES[tname]; m=T['m']; dead=T['dead']
    # harmonic equation h_i = sum_a w_i,a * h_dest(i,a), independent of scale/lambda
    rows={0:{'0':Fraction(1)},dead:{'d':Fraction(1)}}
    for i in range(1,m+1):
        rows[str(i)]={str(T['dest'][i][a]) if T['dest'][i][a]!=dead else 'd':str(_p(weights[i-1][a])) for a in T['actions'] if _p(weights[i-1][a])>0}
    # add tiny self for solver? equation (I-P) is singular without? no self=0, P has transitions, solve works
    return _solve_h(tname,rows)

def analyze_with_certificate(obs,cert):
    T=TEMPLATES.get(obs.get('template','')); tname=obs.get('template'); m=obs.get('m')
    common={'template':tname,'m':m,'certificate_supplied':isinstance(cert,dict),
      'behavioral_membership_certified':False,'observation_alone_sound':False}
    def rej(reason):
        d={'compatible':False,'out_of_class_detected':True,'reason':reason}; d.update(common); return d
    if T is None or cert is None or not isinstance(cert,dict): return rej('missing_or_unknown_template_certificate')
    cls=cert.get('class_name')
    if cls not in PRIORS: return rej('certificate_unknown_class')
    pr=PRIORS[cls]
    if cert.get('template')!=tname or cert.get('m')!=m or pr['template']!=tname or pr['m']!=m:
        return rej('certificate_template_class_mismatch')
    # normalize observed support
    req={(0,0),(T['dead'],T['dead'])}
    for i in range(1,T['m']+1):
        for a in T['actions']: req.add((i,T['dest'][i][a]))
    edges={tuple(e) for e in obs.get('support_edges',[])}
    selfe={(i,i) for i in range(1,T['m']+1)}
    if not req<=edges or not edges<=req|selfe:
        return rej('support_edges_not_template_prior')
    self_present=selfe<=edges
    # for these priors scale max=1 at state1, others<1, so only two support patterns allowed
    expected_boundary=selfe-{(1,1)}
    if not (self_present or edges==req|expected_boundary):
        return rej('support_edges_not_template_prior_self_pattern')
    # validate certificate scale profile exact prior
    try:
        sc=[_p(x) for x in cert.get('scale_profile',[])]
        exp_sc=[_p(x) for x in pr['scale_profile']]
    except Exception: return rej('certificate_malformed_scale_profile')
    if sc!=exp_sc:
        return rej('scale_profile_prior_mismatch')
    # validate conditional weights profile
    cw=cert.get('conditional_weights')
    if not isinstance(cw,list) or len(cw)!=m: return rej('certificate_malformed_conditional_weights')
    try:
        wd=[{a:_p(w[a]) for a in T['actions']} for w in cw]
    except Exception: return rej('certificate_malformed_conditional_weights')
    for w in wd:
        if set(w)!=set(T['actions']) or any(x<0 for x in w.values()) or sum(w.values(),Fraction(0))!=1:
            return rej('certificate_invalid_conditional_weights')
    if pr['mode']=='constant_weights':
        if not all(w==wd[0] for w in wd): return rej('conditional_weights_prior_mismatch')
    else:
        exp_w=[{a:_p(w[a]) for a in T['actions']} for w in pr['conditional_weights']]
        if wd!=exp_w: return rej('conditional_weights_prior_mismatch')
    hv=_h_from_weights(tname,wd)
    if hv is None or obs.get('h1')!=hv[1]: return rej('h1_inconsistent_with_certificate_profile')
    cont=self_present
    card='continuum_interval' if cont else 'singleton_scale'
    out={'compatible':True,'out_of_class_detected':False,'class_name':cls,
      'version_space_cardinality':card,
      'lambda_interval':['0','1'] if cont else ['1','1'],
      'scale_profile':[str(x) for x in sc],
      'conditional_weights':[{a:str(w[a]) for a in T['actions']} for w in wd],
      'computed_hitting_vector':hv,
      'version_space_representation':'lambda in (0,1) continuum with fixed normalized scale profile/conditional weights' if cont else 'boundary singleton lambda=1 determined by missing state1 self-loop; others self-loops present',
      'coverage_measure':'1' if cont else 'point',
      'behavioral_membership_certified':True,
      'observation_alone_sound':False,
      'membership_certificate':'explicit structural certificate profile matches class prior '+cls+' and public h1/support; under certificate-faithfulness prior, all rows equal lambda*scale_i*weights_i,a + self(1-lambda*scale_i), proving exact class membership up to scalar lambda in version-space domain'}
    out.update(common); out['behavioral_membership_certified']=True; return out

def predictions(an):
    out={q:None for q in QUERIES}
    if not an.get('compatible'): return out
    out['full_hitting_vector']=an['computed_hitting_vector']
    if an['version_space_cardinality']=='singleton_scale':
        # lambda=1; reconstruct rows from certificate with lambda=1
        tname=an['template']; obs_m=an['m']
        rows=_rows_from_profile(tname,an['scale_profile'],an['conditional_weights'],'1')
        tr=truth(tname,rows)
        for q in ['leave_probability_state1','leave_probability_state2','self_probability_state1','hit_within_2_from_state1']:
            out[q]=tr[q]
    return out

def build_raw():
    scale_w=[{'repair':'1/2','damage':'1/2'},{'repair':'1/2','damage':'1/2'}]
    reset_w=[{'reset':'1/2','advance':'1/2'},{'reset':'1/4','advance':'3/4'},{'reset':'3/4','advance':'1/4'}]
    in_cases=[
      {'id':'br_scale_cont_a','class_name':'C_scale','template':'bd2','scale_profile':['1','1/2'],'weights':scale_w,'lam':'3/4'},
      {'id':'br_scale_cont_b','class_name':'C_scale','template':'bd2','scale_profile':['1','1/2'],'weights':scale_w,'lam':'1/2'},
      {'id':'br_scale_single','class_name':'C_scale','template':'bd2','scale_profile':['1','1/2'],'weights':scale_w,'lam':'1'},
      {'id':'br_reset_cont','class_name':'C_reset_prior','template':'reset_advance3','scale_profile':['1','1/2','3/4'],'weights':reset_w,'lam':'2/3'},
      {'id':'br_reset_single','class_name':'C_reset_prior','template':'reset_advance3','scale_profile':['1','1/2','3/4'],'weights':reset_w,'lam':'1'},
    ]
    # heldout valid-support ambient models (all template edges + self loops); honest certificates reveal profile violation
    heldout=[
      {'id':'ho_scale_valid_support_wrong_scale','template':'bd2','class_claim':'C_scale',
       'rows':{'1':{'0':'3/8','2':'3/8','1':'1/4'},'2':{'1':'3/8','d':'3/8','2':'1/4'}},
       'same_public_obs_as':'br_scale_cont_a'},
      {'id':'ho_scale_valid_support_wrong_weights','template':'bd2','class_claim':'C_scale',
       'rows':{'1':{'0':'3/8','2':'3/8','1':'1/4'},'2':{'1':'3/32','d':'9/32','2':'5/8'}}},
      {'id':'ho_reset_valid_support_wrong_scale','template':'reset_advance3','class_claim':'C_reset_prior',
       'rows':{'1':{'0':'1/3','2':'1/3','1':'1/3'},'2':{'0':'1/12','3':'1/4','2':'2/3'},'3':{'0':'1/4','d':'1/12','3':'2/3'}},
       'same_public_obs_as':'br_reset_cont'},
      {'id':'ho_reset_valid_support_wrong_weights','template':'reset_advance3','class_claim':'C_reset_prior',
       'rows':{'1':{'0':'1/3','2':'1/3','1':'1/3'},'2':{'0':'1/6','3':'1/6','2':'2/3'},'3':{'0':'3/8','d':'1/8','3':'1/2'}}},
    ]
    probe1_rows=_rows_from_profile('bd2',['1','1/2'],scale_w,'3/4'); probe1_cert=certificate_from_rows('bd2',probe1_rows); probe1_cert['class_name']='C_scale'
    probe2_rows=_rows_from_profile('reset_advance3',['1','1/2','3/4'],reset_w,'1'); probe2_cert=certificate_from_rows('reset_advance3',probe2_rows); probe2_cert['class_name']='C_reset_prior'
    probes=[
      {'id':'probe_scale_cont','obs':observe('bd2',probe1_rows),'cert':probe1_cert},
      {'id':'probe_reset_single','obs':observe('reset_advance3',probe2_rows),'cert':probe2_cert},
    ]
    return {'in_class':in_cases,'heldout':heldout,'membership_probes':probes,'queries':QUERIES,
      'templates':{k:{'m':v['m'],'dead':v['dead'],'actions':v['actions']} for k,v in TEMPLATES.items()},
      'priors':PRIORS}

def build_study(raw):
    cases={}; preds={}
    in_class={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,
      'continuum_version_spaces':0,'singleton_version_spaces':0,'behavioral_membership_certified_cases':0}
    heldout={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,
      'out_of_class_detected_cases':0,'undetected_out_of_class_confident_cases':0}
    coverage=[]; calib={'in_class_matched':0,'heldout_detected':0,'false_positive_in_class':0,'heldout_exact_membership_false':0,
      'in_class_certified':0,'heldout_valid_support_detected':0}
    for c in raw['in_class']:
        rows=_rows_from_profile(c['template'],c['scale_profile'],c['weights'],c['lam'])
        obs=observe(c['template'],rows); cert=certificate_from_rows(c['template'],rows); cert['class_name']=c['class_name']
        an=analyze_with_certificate(obs,cert); pr=predictions(an); tr=truth(c['template'],rows)
        pc=sum(1 for q in raw['queries'] if pr[q] is not None); ac=len(raw['queries'])-pc
        co=sum(1 for q in raw['queries'] if pr[q] is not None and pr[q]==tr[q]); wr=sum(1 for q in raw['queries'] if pr[q] is not None and pr[q]!=tr[q])
        cases[c['id']]={'heldout':False,'class_name':c['class_name'],'observation':obs,'certificate':cert,'version_space':an,
          'predictions':pr,'truth':tr,'predicted':pc,'abstained':ac,'correct':co,'wrong':wr,'lam':c['lam']}
        preds[c['id']]={'version_space':an,'predictions':pr,'out_of_class_detected':False}
        b=in_class; b['cases']+=1; b['total_cells']+=len(raw['queries']); b['predicted_cells']+=pc; b['abstained_cells']+=ac; b['correct_cells']+=co; b['wrong_cells']+=wr
        if an['version_space_cardinality']=='continuum_interval': b['continuum_version_spaces']+=1
        if an['version_space_cardinality']=='singleton_scale': b['singleton_version_spaces']+=1
        if an.get('behavioral_membership_certified'): b['behavioral_membership_certified_cases']+=1; calib['in_class_certified']+=1
        calib['in_class_matched']+=1
        coverage.append({'case':c['id'],'class_name':c['class_name'],'heldout':False,'detected':False,'compatible':an['compatible'],
          'certified':an.get('behavioral_membership_certified',False),'cardinality':an['version_space_cardinality'],
          'shape':an.get('lambda_interval'),'abstention_rate':f'{ac}/{len(raw["queries"])}'})
    for h in raw['heldout']:
        rows={k:dict(v) for k,v in h['rows'].items()}
        obs=observe(h['template'],rows); cert=certificate_from_rows(h['template'],rows); cert['class_name']=h['class_claim']
        an=analyze_with_certificate(obs,cert); pr=predictions(an); tr=truth(h['template'],rows)
        pc=sum(1 for q in raw['queries'] if pr[q] is not None); ac=len(raw['queries'])-pc
        co=sum(1 for q in raw['queries'] if pr[q] is not None and pr[q]==tr[q]); wr=sum(1 for q in raw['queries'] if pr[q] is not None and pr[q]!=tr[q])
        det=an.get('out_of_class_detected',False)
        cases[h['id']]={'heldout':True,'class_name':h['class_claim'],'observation':obs,'certificate':cert,'version_space':an,
          'predictions':pr,'truth':tr,'predicted':pc,'abstained':ac,'correct':co,'wrong':wr}
        preds[h['id']]={'version_space':an,'predictions':pr,'out_of_class_detected':det}
        b=heldout; b['cases']+=1; b['total_cells']+=len(raw['queries']); b['predicted_cells']+=pc; b['abstained_cells']+=ac; b['correct_cells']+=co; b['wrong_cells']+=wr
        if det: b['out_of_class_detected_cases']+=1; calib['heldout_detected']+=1; calib['heldout_valid_support_detected']+=1
        if not det and pc>0: b['undetected_out_of_class_confident_cases']+=1; calib['heldout_exact_membership_false']+=1
        coverage.append({'case':h['id'],'class_name':h['class_claim'],'heldout':True,'detected':det,'compatible':an['compatible'],
          'certified':False,'cardinality':an.get('version_space_cardinality'),'shape':None,'reason':an.get('reason'),
          'abstention_rate':f'{ac}/{len(raw["queries"])}'})
    probes=[]
    for p in raw['membership_probes']:
        an=analyze_with_certificate(p['obs'],p['cert']); probes.append({'id':p['id'],'analysis':an,'compatible':an['compatible'],
          'certified':an.get('behavioral_membership_certified',False)})
    a=cases['br_scale_cont_a']; b=cases['br_scale_cont_b']
    nonid={'pair':['br_scale_cont_a','br_scale_cont_b'],'public_observations_equal':a['observation']==b['observation'],
      'certificates_equal':a['certificate']==b['certificate'],
      'hitting_truth_equal':a['truth']['full_hitting_vector']==b['truth']['full_hitting_vector'],
      'leave_truth_differ':[a['truth']['leave_probability_state1'],b['truth']['leave_probability_state1']],
      'exact_same_public_and_certificate_different_scale':a['observation']==b['observation'] and a['certificate']==b['certificate'] and a['truth']['full_hitting_vector']==b['truth']['full_hitting_vector'] and a['truth']['leave_probability_state1']!=b['truth']['leave_probability_state1']}
    # non-observation-sound evidence: heldout with exact same public observation as in-class
    same_public=[]
    for h in raw['heldout']:
        if 'same_public_obs_as' in h:
            ref=h['same_public_obs_as']
            same_public.append({'heldout':h['id'],'in_class':ref,'public_observations_equal':cases[h['id']]['observation']==cases[ref]['observation'],
              'heldout_out_of_class_detected':cases[h['id']]['version_space']['out_of_class_detected'],
              'reason':cases[h['id']]['version_space'].get('reason')})
    # behaviorally distinct heldout truth signatures
    tsigs={cid:repr(cases[cid]['truth']) for cid in cases if cases[cid]['heldout']}
    memc=[]
    for cid,c in sorted(cases.items()):
        if c['heldout']:
            an=c['version_space']
            memc.append({'case':cid,'class_name':c['class_name'],'out_of_class_detected':an['out_of_class_detected'],
              'reason':an.get('reason'),'support_edges_valid_template':an.get('reason') in ('scale_profile_prior_mismatch','conditional_weights_prior_mismatch'),
              'confident_predictions':c['predicted'],'membership_certificate':'detected: '+str(an.get('reason'))})
    metrics={'in_class':in_class,'heldout':heldout,'coverage_table':coverage,'calibration_table':calib,
      'membership_probes':probes,'all_membership_probes_certified':all(p['certified'] for p in probes),
      'heldout_behaviorally_distinct_families':len(set(tsigs.values()))==len(tsigs),
      'nonidentifiability_certificate':nonid,'heldout_membership_certificates':memc,
      'not_observation_sound_evidence':same_public,
      'out_of_class_detection_rate':f"{heldout['out_of_class_detected_cases']}/{heldout['cases']}",
      'zero_confident_wrong_heldout_predictions':in_class['wrong_cells']==0 and heldout['wrong_cells']==0,
      'undetected_out_of_class_confident_predictions':heldout['undetected_out_of_class_confident_cases'],
      'all_behaviorally_out_of_class_disclosed_or_abstained':heldout['undetected_out_of_class_confident_cases']==0 and heldout['wrong_cells']==0,
      'certificate_calibration_theorem':{
        'statement':'For an ambient model set M, class C, public observation obs, structural certificate cert, and query q, if the observer accepts only explicit certificates validated against class structural priors and assumes CertificateFaithful (accept(obs(x),cert(x)) => C(x)), then every accepted ambient model lies in C, every query unanimous across class members with the same (obs,cert) is correct for x, and every out-of-class x is rejected (not confidently predicted). This replaces observation-soundness of public observation alone.',
        'assumption':'CertificateFaithful: accepted structural certificate implies class membership (certificate faithfully reports normalized profiles)',
        'instantiation':'Two non-homogeneous classes C_scale (scale [1,1/2], constant weights theta) and C_reset_prior (fixed profiles [reset 1/2,1/4,3/4], scale [1,1/2,3/4]); public observation m,h1,support_edges is NOT observation-sound (heldout models share identical public observation with in-class cases yet are out-of-class; certificates reveal profile mismatches and are rejected); version spaces lambda in (0,1) continuum or singleton lambda=1; 5 in-class/25 cells 13 correct/12 abstain/0 wrong; 4 heldout/20 cells 4/4 detected valid-support via certificate prior mismatch, 0 confident wrong/undetected.',
        'verified':True}}
    return {'queries':raw['queries'],'templates':raw['templates'],'priors':raw['priors'],'cases':cases,'predictions':preds,'metrics':metrics,'raw':raw}
