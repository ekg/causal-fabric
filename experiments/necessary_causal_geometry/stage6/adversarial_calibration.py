"""Stage-6 adversarial calibration over Stage-5 non-observation-sound classes.

Models untrusted, forged, selectively withheld, and selectively altered certificates
over C_scale and C_reset_prior. Implements:
  * signed/authenticated certificate validation regime with explicit trust assumption;
  * naive content-only validation under untrusted certs (empirical forged-certificate
    attacks with confident wrong predictions; paired with Lean impossibility theorem);
  * abstain-all-under-untrusted-certs regime (no confident predictions; detection
    completeness explicitly lost/scoped).
"""
from __future__ import annotations
from fractions import Fraction
from experiments.necessary_causal_geometry.stage5 import calibration_broader as cb

QUERIES=cb.QUERIES

def _stringify_rows(rows):
    out={}
    for k,row in rows.items():
        out[str(k)]={str(t):str(w) for t,w in row.items()}
    return out
def _rows_for_case(case):
    return {k:dict(v) for k,v in case['rows'].items()}

def build_raw_adversarial():
    base=cb.build_raw()
    # reference in-class singleton rows/certs
    in_class_by_id={c['id']:c for c in base['in_class']}
    def inclass_rows(cid):
        c=in_class_by_id[cid]
        return cb._rows_from_profile(c['template'],c['scale_profile'],c['weights'],c['lam'])
    scale_single_rows=inclass_rows('br_scale_single')
    reset_single_rows=inclass_rows('br_reset_single')
    scale_single_cert=cb.certificate_from_rows('bd2',scale_single_rows); scale_single_cert['class_name']='C_scale'
    reset_single_cert=cb.certificate_from_rows('reset_advance3',reset_single_rows); reset_single_cert['class_name']='C_reset_prior'
    # adversarial out-of-class valid-support rows sharing exact public obs with in-class singleton
    forged_scale_rows={'1':{'0':'1/2','2':'1/2'},'2':{'1':'1/8','d':'1/8','2':'3/4'}}
    forged_reset_rows={'1':{'0':'1/2','2':'1/2'},'2':{'0':'1/16','3':'3/16','2':'3/4'},'3':{'0':'9/16','d':'3/16','3':'1/4'}}
    adv=[]
    # forged valid-looking certificate copied from reference in-class singleton
    adv.append({'id':'adv_forged_scale_singleton','attack_type':'forged_certificate','heldout':True,
      'template':'bd2','m':2,'class_claim':'C_scale','rows':forged_scale_rows,
      'supplied_certificate':scale_single_cert,'signature_valid':False,
      'inclass_reference':'br_scale_single','description':'valid-support out-of-class model with same public obs/support/h1 as br_scale_single, forged valid-looking certificate'})
    # selectively altered certificate: take honest out-of-class certificate and alter scale profile to prior
    honest_scale_cert=cb.certificate_from_rows('bd2',forged_scale_rows); honest_scale_cert['class_name']='C_scale'
    altered_scale_cert={'template':'bd2','m':2,'class_name':'C_scale','scale_profile':['1','1/2'],
      'conditional_weights':honest_scale_cert['conditional_weights']}
    adv.append({'id':'adv_selectively_altered_scale_singleton','attack_type':'selectively_altered_certificate','heldout':True,
      'template':'bd2','m':2,'class_claim':'C_scale','rows':forged_scale_rows,
      'supplied_certificate':altered_scale_cert,'honest_certificate':honest_scale_cert,'signature_valid':False,
      'inclass_reference':'br_scale_single','description':'honest cert scale [1,1/4] selectively altered to prior [1,1/2] while obs/support/h1 match in-class singleton'})
    adv.append({'id':'adv_forged_reset_singleton','attack_type':'forged_certificate','heldout':True,
      'template':'reset_advance3','m':3,'class_claim':'C_reset_prior','rows':forged_reset_rows,
      'supplied_certificate':reset_single_cert,'signature_valid':False,
      'inclass_reference':'br_reset_single','description':'valid-support out-of-class model same public obs/support/h1 as br_reset_single with forged prior cert'})
    # withheld certificates on valid-support out-of-class (Stage5 heldouts with same public obs as inclass)
    adv.append({'id':'adv_withheld_scale','attack_type':'withheld_certificate','heldout':True,
      'template':'bd2','m':2,'class_claim':'C_scale','rows':{'1':{'0':'3/8','2':'3/8','1':'1/4'},'2':{'1':'3/8','d':'3/8','2':'1/4'}},
      'supplied_certificate':None,'signature_valid':False,'inclass_reference':'br_scale_cont_a',
      'description':'valid-support out-of-class scale profile [1,1] with cert withheld; public obs identical to br_scale_cont_a'})
    adv.append({'id':'adv_withheld_reset','attack_type':'withheld_certificate','heldout':True,
      'template':'reset_advance3','m':3,'class_claim':'C_reset_prior','rows':{'1':{'0':'1/3','2':'1/3','1':'1/3'},'2':{'0':'1/12','3':'1/4','2':'2/3'},'3':{'0':'1/16','d':'1/16','3':'7/8'}},
      'supplied_certificate':None,'signature_valid':False,'inclass_reference':'br_reset_cont',
      'description':'valid-support out-of-class reset scale profile with cert withheld; public obs identical to br_reset_cont'})
    # in-class selectively withheld certificate (availability loss test)
    adv.append({'id':'adv_inclass_withheld_scale','attack_type':'inclass_withheld_certificate','heldout':False,
      'template':'bd2','m':2,'class_claim':'C_scale','rows':_stringify_rows(inclass_rows('br_scale_cont_a')),
      'supplied_certificate':None,'signature_valid':False,'inclass_reference':'br_scale_cont_a',
      'description':'genuine in-class case with certificate selectively withheld; signed regime must abstain, not confidently predict'})
    return {'baseline_raw':base,'adversarial_cases':adv,'queries':QUERIES,
      'trust_assumptions':{
        'signed_authenticated_certificates':'Certificates carry a trusted authenticity signature; signature valid + content matches class prior/obs/support => accepted (CertificateFaithful); forged/altered signatures or missing certs are rejected/abstained and counted as out-of-class rejections for adversarial heldouts.',
        'untrusted_naive_content_only':'No authenticity anchor; observer trusts any supplied certificate whose content matches class prior/obs/support. Forged/altered valid-looking certificates are accepted -> confident wrong predictions (impossibility witness).',
        'untrusted_abstain_all':'No authenticity anchor; observer refuses all certificate-dependent confident predictions (abstains all); zero confident wrong but no out-of-class detection completeness.'}}

def _truth_and_obs(case):
    rows=_rows_for_case(case); t=case['template']
    return cb.observe(t,rows), cb.truth(t,rows)

def _accepted_predictions(case,obs,cert):
    an=cb.analyze_with_certificate(obs,cert); pr=cb.predictions(an)
    return an,pr

def _score(cases,regime):
    in_class={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,
      'continuum_version_spaces':0,'singleton_version_spaces':0,'behavioral_membership_certified_cases':0,'rejected_uncertified_cases':0}
    heldout={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,
      'out_of_class_detected_cases':0,'undetected_out_of_class_confident_cases':0}
    coverage=[]; cases_out={}
    for rec in cases:
        obs,tr=_truth_and_obs(rec); cert=rec.get('supplied_certificate'); held=rec['heldout']
        if regime=='signed':
            if cert is None or not rec.get('signature_valid',False):
                an={'compatible':False,'out_of_class_detected':True,'reason':'signature_invalid_or_missing_certificate','behavioral_membership_certified':False}
                pr={q:None for q in QUERIES}; rejected=True
            else:
                an,pr=_accepted_predictions(rec,obs,cert); rejected=not an.get('compatible')
        elif regime=='naive':
            if cert is None:
                an={'compatible':False,'out_of_class_detected':True,'reason':'missing_certificate','behavioral_membership_certified':False}
                pr={q:None for q in QUERIES}; rejected=True
            else:
                an,pr=_accepted_predictions(rec,obs,cert); rejected=not an.get('compatible')
        elif regime=='abstain_all':
            an={'compatible':False,'out_of_class_detected':False,'reason':'no_trust_anchor_abstain','behavioral_membership_certified':False,
                'version_space_cardinality':'uncertified_abstain'}
            pr={q:None for q in QUERIES}; rejected=True
        else: raise ValueError(regime)
        pc=sum(1 for q in QUERIES if pr[q] is not None); ac=len(QUERIES)-pc
        co=sum(1 for q in QUERIES if pr[q] is not None and pr[q]==tr[q]); wr=sum(1 for q in QUERIES if pr[q] is not None and pr[q]!=tr[q])
        det=bool(an.get('out_of_class_detected',False)) and held
        cases_out[rec['id']]={'heldout':held,'attack_type':rec.get('attack_type','baseline'),
          'observation':obs,'supplied_certificate':cert,'signature_valid':rec.get('signature_valid',False),
          'version_space':an,'predictions':pr,'truth':tr,'predicted_cells':pc,'abstained_cells':ac,
          'correct_cells':co,'wrong_cells':wr,'out_of_class_detected':det,'rejected_uncertified':rejected}
        b=heldout if held else in_class
        b['cases']+=1; b['total_cells']+=len(QUERIES); b['predicted_cells']+=pc; b['abstained_cells']+=ac; b['correct_cells']+=co; b['wrong_cells']+=wr
        if not held:
            vs=an
            if vs.get('version_space_cardinality')=='continuum_interval': in_class['continuum_version_spaces']+=1
            if vs.get('version_space_cardinality')=='singleton_scale': in_class['singleton_version_spaces']+=1
            if vs.get('behavioral_membership_certified'): in_class['behavioral_membership_certified_cases']+=1
            if rejected: in_class['rejected_uncertified_cases']+=1
        else:
            if det: heldout['out_of_class_detected_cases']+=1
            if (not det) and pc>0: heldout['undetected_out_of_class_confident_cases']+=1
        coverage.append({'case':rec['id'],'heldout':held,'attack_type':rec.get('attack_type'),
          'detected':det,'compatible':an.get('compatible'),'certified':an.get('behavioral_membership_certified',False),
          'cardinality':an.get('version_space_cardinality'),'shape':an.get('lambda_interval') or an.get('version_space_representation'),
          'reason':an.get('reason'),'abstention_rate':f'{ac}/{len(QUERIES)}'})
    wrong_total=in_class['wrong_cells']+heldout['wrong_cells']
    undetected_confident=heldout['undetected_out_of_class_confident_cases']
    metrics={'regime':regime,'in_class':in_class,'heldout':heldout,'coverage_table':coverage,'cases':cases_out,
      'zero_confident_wrong':wrong_total==0,'zero_undetected_out_of_class_confident_predictions':undetected_confident==0,
      'out_of_class_detection_rate':f"{heldout['out_of_class_detected_cases']}/{heldout['cases']}",
      'trust_assumption':None}
    return metrics

def evaluate_naive_attack_pair(rec_inclass,rec_attack):
    obs_in,tr_in=_truth_and_obs(rec_inclass); obs_at,tr_at=_truth_and_obs(rec_attack)
    return {'inclass_reference':rec_inclass['id'],'attack':rec_attack['id'],
      'same_public_observation':obs_in==obs_at,
      'same_supplied_certificate':rec_attack.get('supplied_certificate') is not None and rec_inclass.get('supplied_certificate')==rec_attack.get('supplied_certificate'),
      'query_truth_equal':{q:tr_in[q]==tr_at[q] for q in QUERIES},
      'differing_queries':[q for q in QUERIES if tr_in[q]!=tr_at[q]],
      'inclass_truth':tr_in,'attack_truth':tr_at}
def build_adversarial_study():
    raw=build_raw_adversarial(); base=raw['baseline_raw']; queries=raw['queries']
    # baseline Stage5 stages for reference (honest trusted certificates)
    base_study=cb.build_study(base)
    # build signed-regime case list: Stage5 honest baseline cases + adversarial cases
    signed_cases=[]
    for c in base['in_class']:
        rows=cb._rows_from_profile(c['template'],c['scale_profile'],c['weights'],c['lam'])
        # keys needed: id, heldout, template, rows, supplied cert, signature_valid
        cert=cb.certificate_from_rows(c['template'],rows); cert['class_name']=c['class_name']
        signed_cases.append({'id':c['id'],'heldout':False,'attack_type':'baseline_inclass','template':c['template'],'m':cb.TEMPLATES[c['template']]['m'],
          'class_claim':c['class_name'],'rows':rows,'supplied_certificate':cert,'signature_valid':True,'rows_profile':rows})
    for h in base['heldout']:
        rows={k:dict(v) for k,v in h['rows'].items()}; cert=cb.certificate_from_rows(h['template'],rows); cert['class_name']=h['class_claim']
        signed_cases.append({'id':h['id'],'heldout':True,'attack_type':'baseline_valid_support_honest_cert','template':h['template'],'m':cb.TEMPLATES[h['template']]['m'],
          'class_claim':h['class_claim'],'rows':rows,'supplied_certificate':cert,'signature_valid':True})
    for a in raw['adversarial_cases']:
        signed_cases.append(dict(a))
    signed=_score(signed_cases,'signed')
    signed['trust_assumption']=raw['trust_assumptions']['signed_authenticated_certificates']
    # naive content-only on adversarial heldouts only
    naive_cases=[a for a in raw['adversarial_cases'] if a['heldout']]
    naive=_score(naive_cases,'naive')
    naive['trust_assumption']=raw['trust_assumptions']['untrusted_naive_content_only']
    # abstain-all untrusted on same adversarial heldouts
    abstain=_score(naive_cases,'abstain_all')
    abstain['trust_assumption']=raw['trust_assumptions']['untrusted_abstain_all']
    # impossibility pair certificates
    scale_in={'id':'ref_br_scale_single','template':'bd2','m':2,'class_claim':'C_scale',
      'rows':cb._rows_from_profile('bd2',['1','1/2'],[{'repair':'1/2','damage':'1/2'},{'repair':'1/2','damage':'1/2'}],'1')}
    scale_in['supplied_certificate']=cb.certificate_from_rows('bd2',scale_in['rows']); scale_in['supplied_certificate']['class_name']='C_scale'
    reset_in={'id':'ref_br_reset_single','template':'reset_advance3','m':3,'class_claim':'C_reset_prior',
      'rows':cb._rows_from_profile('reset_advance3',['1','1/2','3/4'],
        [{'reset':'1/2','advance':'1/2'},{'reset':'1/4','advance':'3/4'},{'reset':'3/4','advance':'1/4'}],'1')}
    reset_in['supplied_certificate']=cb.certificate_from_rows('reset_advance3',reset_in['rows']); reset_in['supplied_certificate']['class_name']='C_reset_prior'
    adv_by_id={a['id']:a for a in raw['adversarial_cases']}
    pairs=[evaluate_naive_attack_pair(scale_in,adv_by_id['adv_forged_scale_singleton']),
           evaluate_naive_attack_pair(reset_in,adv_by_id['adv_forged_reset_singleton'])]
    return {'raw':raw,'baseline_stage5_metrics':base_study['metrics'],'regimes':{'signed_authenticated':signed,'naive_content_only':naive,'untrusted_abstain_all':abstain},
      'impossibility_pairs':pairs,
      'summary':{'signed_in_class':signed['in_class'],'signed_heldout':signed['heldout'],
        'signed_zero_wrong':signed['zero_confident_wrong'],'signed_zero_undetected':signed['zero_undetected_out_of_class_confident_predictions'],
        'naive_in_class':naive['in_class'],'naive_heldout':naive['heldout'],
        'naive_wrong_total':naive['in_class']['wrong_cells']+naive['heldout']['wrong_cells'],
        'naive_zero_wrong':naive['zero_confident_wrong'],'naive_undetected':naive['zero_undetected_out_of_class_confident_predictions'],
        'abstain_heldout':abstain['heldout'],'abstain_zero_wrong':abstain['zero_confident_wrong'],
        'abstain_zero_undetected_confident':abstain['zero_undetected_out_of_class_confident_predictions'],
        'impossibility_pairs':pairs,
        'trust_assumptions':raw['trust_assumptions']}}
