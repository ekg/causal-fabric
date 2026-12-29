"""Independent verifier for Sustained Organization Stage 1 (rework)."""
from __future__ import annotations
from itertools import product
from pathlib import Path
import copy,json,re
BASELINE='348152d5'; V={1,2}
def _enum():
    ws=[]
    for vals in product(range(4),repeat=4):
        F=list(vals)
        def cyc(s):
            seen={}; p=[]
            while s not in seen: seen[s]=len(p); p.append(s); s=F[s]
            return p[seen[s]:]
        fixed=[s for s in range(4) if F[s]==s]
        cycles=[]; seen=set()
        for s in range(4):
            if s in seen: continue
            c=cyc(s); seen.update(c)
            if len(c)>=2 and all(x in V for x in c): cycles.append(c)
        closed=all(F[s] in V for s in V)
        def reach(s):
            x=s
            for _ in range(5):
                if x in V: return True
                x=F[x]
            return False
        repair=all(reach(s^2) and reach(s^1) for s in V)
        ws.append({'closed':closed,'repair':repair,'static':bool([x for x in fixed if x in V]),'periodic':bool(cycles),'noise':any(len(cyc(s))==4 for s in range(4))})
    c=lambda f:sum(1 for w in ws if f(w))
    return {'total_worlds':256,'distinction_closed':c(lambda w:w['closed']),'static_viable':c(lambda w:w['static']),'periodic_viable':c(lambda w:w['periodic']),'repairable':c(lambda w:w['repair']),'static_not_repairable':c(lambda w:w['static'] and not w['repair']),'periodic_not_repairable':c(lambda w:w['periodic'] and not w['repair']),'distinction_closed_not_repairable':c(lambda w:w['closed'] and not w['repair']),'repairable_not_distinction_closed':c(lambda w:w['repair'] and not w['closed']),'noise_full_cycle':c(lambda w:w['noise'])}
def _trace_table(delta,out,D):
    tr={}
    for L in range(D+1):
        for w in product((0,1),repeat=L):
            s=0; seq=[str(out[s])]
            for a in w: s=delta[s][a]; seq.append(str(out[s]))
            tr[''.join(map(str,w))]=''.join(seq)
    return tr
def _selfmaint(delta):
    n=len(delta); adj=[set() for _ in range(n)]
    for u in range(n):
        for a in range(2): adj[u].add(delta[u][a])
    reach=[]
    for s0 in range(n):
        seen={s0}; st=[s0]
        while st:
            u=st.pop()
            for v in adj[u]:
                if v not in seen: seen.add(v); st.append(v)
        reach.append(seen)
    comps=[]; used=set()
    for u in range(n):
        if u in used: continue
        C={v for v in range(n) if v in reach[u] and u in reach[v]}; used|=C; comps.append(C)
    term=[C for C in comps if set().union(*(adj[u] for u in C)) <= C]
    return len(term)==1
def verify_package(pkg):
    errs=[]; s=pkg.get('summary',{})
    if pkg.get('ok') is not True or pkg.get('stage')!=1 or pkg.get('baseline')!=BASELINE: errs.append('header')
    es=_enum()
    for k,v in es.items():
        if pkg.get('enumeration',{}).get('summary',{}).get(k)!=v: errs.append('enum:'+k)
        if s.get('world_count' if k=='total_worlds' else k)!=v: errs.append('summary_enum:'+k)
    gen=pkg.get('generativity',{})
    def isgen(role,F,acts,viable):
        seen={0}; st=[0]
        while st:
            u=st.pop()
            for mp in acts.values():
                v=mp[u]
                if v not in seen: seen.add(v); st.append(v)
        if 1 not in seen or not (viable(0) and viable(1)): return False
        if role[1]==role[0] or F[1]!=1: return False
        d=acts['damage'][1]; r=acts['restore'][d]
        return role[r]==role[1] and viable(r)
    if gen.get('generativity_certificate') is not True: errs.append('generativity')
    if gen.get('controls',{}).get('static',{}).get('generative') is not False or gen.get('controls',{}).get('noise',{}).get('generative') is not False: errs.append('gen_controls')
    if s.get('generativity_witness_true') is not True: errs.append('summary_gen')
    # centralized control
    cen=pkg.get('centralized_degeneracy',{})
    if not (cen.get('sites')==1 and cen.get('local_memory_bits')==2 and cen.get('communication_rounds_to_repair')==0 and cen.get('all_four_states_restored_to_V') is True): errs.append('centralized')
    if s.get('centralized_all_restored') is not True: errs.append('summary_central')
    # pipeline
    base=Path(__file__).resolve().parent/'data'
    try:
        pub=json.loads((base/'public_corpus.json').read_text()); hid=json.loads((base/'private/hidden_truth.json').read_text())
        obs={k:json.loads((base/f'observations_{k}.json').read_text()) for k in ('observer_a','observer_b')}
        ev={k:json.loads((base/f'evaluation_{k}.json').read_text()) for k in ('observer_a','observer_b')}
        adv=json.loads((base/'adversarial_evaluation.json').read_text()); pm=json.loads((base/'blinded_pipeline_manifest.json').read_text())
    except Exception as e: return False,{'errors':['pipeline:'+str(e)]}
    if len(pub['cases'])!=18 or s.get('moore_cases')!=18: errs.append('moore_count')
    tots={k: {'predicted':0,'correct':0,'wrong':0,'abstain':0} for k in obs}
    for rec in pub['cases']:
        if set(rec.keys())!={'case_id','max_depth','queries','traces'}: errs.append('schema')
        if not re.fullmatch(r'world_\d{2}',rec.get('case_id','')): errs.append('id')
        cid=rec['case_id']; D=rec['max_depth']; qs=rec['queries']; tr=rec['traces']; truth=hid['cases'][cid]
        for k in obs:
            pred=obs[k]['cases'].get(cid,{}).get('query_predictions',{})
            for q in qs:
                v=pred.get(q,'abstain')
                if v=='abstain': tots[k]['abstain']+=1
                elif v in ('0','1'):
                    tots[k]['predicted']+=1
                    if v==truth['query_outputs'][q]: tots[k]['correct']+=1
                    else: tots[k]['wrong']+=1
                else: errs.append('bad_pred:%s:%s'%(k,cid))
    for k,tv in tots.items():
        if tv['predicted']!=284 or tv['correct']!=284 or tv['wrong']!=0 or tv['abstain']!=4: errs.append('prediction_totals:'+k)
    for k in ev:
        esum=ev[k]['summary']
        if esum.get('predicted')!=284 or esum.get('correct_predicted')!=284 or esum.get('wrong_predicted')!=0 or esum.get('abstain')!=4 or esum.get('wrong_on_in_class')!=0: errs.append('eval_summary:'+k)
    # check hidden structural labels independently from delta
    for cid,tr in hid['cases'].items():
        lab='self-maintaining' if _selfmaint(tr['delta']) else 'not-self-maintaining'
        if tr['hidden_repair_class']!=lab: errs.append('hidden_class:'+cid)
    # adversarial pair recompute
    ap=json.loads((base/'adversarial_public_corpus.json').read_text()); aht=json.loads((base/'adversarial_truth.json').read_text())
    r0=next(c for c in ap['cases'] if c['case_id']=='pair_0'); r1=next(c for c in ap['cases'] if c['case_id']=='pair_1')
    same=(r0['traces']==r1['traces'] and r0['queries']==r1['queries'])
    c0=_selfmaint(aht['cases']['pair_0']['delta']); c1=_selfmaint(aht['cases']['pair_1']['delta'])
    if not (same and c0!=c1 and aht['cases']['pair_0']['hidden_repair_class']==('self-maintaining' if c0 else 'not-self-maintaining') and aht['cases']['pair_1']['hidden_repair_class']==('self-maintaining' if c1 else 'not-self-maintaining')): errs.append('pair_recompute')
    if adv.get('indistinguishable_pair_certified') is not True or adv.get('pair_certificate',{}).get('same_public_traces') is not same or adv.get('pair_certificate',{}).get('different_hidden_classes') is not (c0!=c1): errs.append('pair_cert')
    # adversarial unseen predictions: check no wrong in-class / errors
    for k in ('observer_a','observer_b'):
        eva=adv['observers'][k]['evaluation']['summary']
        if eva.get('wrong_on_in_class')!=0: errs.append('adv_wrong:'+k)
    # passive/active gap recompute
    active=len({json.dumps(c['traces'],sort_keys=True)+json.dumps(c['queries']) for c in pub['cases']})
    if s.get('active_classes')!=active: errs.append('active')
    for w,key in (('000','passive_word_000_classes'),('111','passive_word_111_classes')):
        if s.get(key)!=len({c['traces'][w] for c in pub['cases']}): errs.append(key)
    for k in ('observer_a','observer_b'):
        a=pm.get('observer_static_audits',{}).get(k+'.py',{})
        if not (a.get('no_local_imports') and a.get('no_secret_access')): errs.append('audit:'+k)
    # summary mirrors
    for k in ('observer_a','observer_b'):
        esm=ev[k]['summary']
        for key,val in [('predicted','observer_%s_predicted'%k[-1]),('correct_predicted','observer_%s_correct_predicted'%k[-1]),('wrong_predicted','observer_%s_wrong_predicted'%k[-1]),('abstain','observer_%s_abstain'%k[-1]),('wrong_on_in_class','observer_%s_wrong_on_in_class'%k[-1])]:
            if s.get(val)!=esm[key]: errs.append('mirror:'+val)
    if s.get('adversarial_cases')!=adv.get('adversarial_cases') or s.get('adversarial_pair_certified')!=adv.get('indistinguishable_pair_certified'): errs.append('mirror_adv')
    return not errs,{'errors':errs}
def verify_tamper_set(pkg):
    tests=[]
    def add(n,fn):
        bad=copy.deepcopy(pkg); fn(bad); ok,info=verify_package(bad); tests.append({'mutation':n,'rejected':not ok,'errors':info.get('errors',[])[:2]})
    add('header',lambda p:p.__setitem__('ok',False)); add('baseline',lambda p:p.__setitem__('baseline','x'))
    add('enum_count',lambda p:p['enumeration']['summary'].__setitem__('repairable',0))
    add('summary_enum',lambda p:p['summary'].__setitem__('distinction_closed',0))
    add('gen',lambda p:p['generativity'].__setitem__('generativity_certificate',False))
    add('gen_control',lambda p:p['generativity']['controls']['static'].__setitem__('generative',True))
    add('central',lambda p:p['centralized_degeneracy'].__setitem__('all_four_states_restored_to_V',False))
    add('summary_central',lambda p:p['summary'].__setitem__('centralized_all_restored',False))
    add('pred',lambda p:p['summary'].__setitem__('observer_a_predicted',0))
    add('correct',lambda p:p['summary'].__setitem__('observer_b_correct_predicted',0))
    add('wrong',lambda p:p['summary'].__setitem__('observer_a_wrong_predicted',1))
    add('abstain',lambda p:p['summary'].__setitem__('observer_b_abstain',0))
    add('adv_pair',lambda p:p['summary'].__setitem__('adversarial_pair_certified',False))
    add('passive',lambda p:p['summary'].__setitem__('passive_word_000_classes',0))
    add('active',lambda p:p['summary'].__setitem__('active_classes',0))
    return {'count':len(tests),'all_rejected':all(x['rejected'] for x in tests),'tests':tests}
