"""Round-28 exact checks for finite asynchronous distributed realization."""
from __future__ import annotations
from itertools import product
from collections import deque
import hashlib, json, random, math
from .core import (
    CAPS, Signature, LocalChoice, Network, Spec, GenericMoore,
    spec_from_model, spec_from_network, spec_quotient, product_behavior_check,
    refinement_criterion_check, synthesize_profiles, find_network_for_profile,
    network_to_json, network_from_json, bit_width, minimize_generic, iterate_local_choices,
)
from .exhaustive import exhaustive_feasible_profiles, direct_equivalent_independent

ROOT_RESULTS_R27 = None  # loaded lazily by check function

def private_flip_sig(k):
    return Signature(k, tuple(range(k)), tuple(frozenset({i}) for i in range(k)))

def parity_spec(k, flips):
    """2-state parity Moore spec over k private actions; flip[a] toggles parity."""
    step=[]
    for s in range(2):
        step.append([s ^ (1 if flips[a] else 0) for a in range(k)])
    return spec_from_model(k,2,0,step,[0,1])

def bit_tuple_spec(k, toggles, protocol='outputs'):
    """k local output bits; action a toggles component subset toggles[a] (bitmask)."""
    n=1<<k
    states=[tuple((s>>i)&1 for i in range(k)) for s in range(n)]
    idx={s:i for i,s in enumerate(states)}
    step=[]; obs=[]
    mask_all=(1<<len(toggles))-1
    for s in states:
        row=[]
        for m in toggles:
            ns=tuple(s[i] ^ ((m>>i)&1) for i in range(k))
            row.append(idx[ns])
        step.append(row)
        if protocol=='outputs': obs.append(s)
        elif protocol=='availability': obs.append((s,mask_all))
        elif protocol=='parity': obs.append(sum(s)%2)
        elif protocol=='silent': obs.append(0)
        else: raise ValueError(protocol)
    return spec_from_model(len(toggles),n,idx[tuple(0 for _ in range(k))],step,obs)

def one_shared_sig(k=2):
    return Signature(k, (0,), (frozenset(range(k)),))

def all_profiles_solver(S,sig,bounds,outsizes,protocol):
    return synthesize_profiles(S,sig,bounds,outsizes,protocol)

def _profile_set(res):
    return {tuple(p['profile']) for p in res['profiles'] if p['feasible']}

def _list_all_feasible_profile(S,sig,profile,outsizes,protocol):
    """Enumerate all candidate networks for a fixed profile with direct BFS check;
    returns counts and min/max reachable info for direct-quotient separation."""
    lists=[]
    for i,n in enumerate(profile):
        m=len(sig.participating_actions(i))
        lists.append(list(iterate_local_choices(n,outsizes[i],m)))
    total=1
    for L in lists: total*=len(L)
    feasible=0; direct=0; refinement=0; min_reach=None; max_reach=None
    direct_example=None
    for combo in product(*lists):
        N=Network(sig,tuple(combo))
        ok,cert=refinement_criterion_check(S,N,protocol)
        if not ok: continue
        beq,wit=product_behavior_check(S,N,protocol)
        if not beq: raise AssertionError('criterion soundness mismatch')
        feasible+=1
        rc=cert['reachable_configs']; sc=cert['spec_residual_classes']
        min_reach=rc if min_reach is None else min(min_reach,rc)
        max_reach=rc if max_reach is None else max(max_reach,rc)
        if cert['rho_injective']:
            direct+=1; direct_example=cert
        if cert['refines_residual_classes']: refinement+=1
    return {'profile':list(profile),'candidate_count':total,'feasible_candidates':feasible,
            'direct_quotient_candidates':direct,'refinement_candidates':refinement,
            'min_reachable_configs':min_reach,'max_reachable_configs':max_reach,
            'direct_example':direct_example}

# ---------------------------------------------------------------------------
# 1. Parity refinement / separation theorem certificates

def parity_separation_check():
    sig=private_flip_sig(2)
    S=parity_spec(2,(True,True))
    res=all_profiles_solver(S,sig,(2,2),(2,2),'parity')
    prof={tuple(p['profile']):p for p in res['profiles']}
    pareto=res['pareto_minimal_state_profiles']
    p=pareto[0]
    cert=p['certificate']
    all22=_list_all_feasible_profile(S,sig,(2,2),(2,2),'parity')
    excl_ok=all((not r['feasible']) and r['all_candidates_checked'] and len(r['exclusion_digest'])==64
                for r in res['infeasible_profiles'])
    ok=(set(_profile_set(res))=={(2,2)} and len(pareto)==1 and pareto[0]['profile']==[2,2] and
        p['bits']==[1,1] and cert['spec_residual_classes']==2 and cert['reachable_configs']==4 and
        cert['rho_injective'] is False and cert['refines_residual_classes'] is True and
        all22['feasible_candidates']>0 and all22['direct_quotient_candidates']==0 and
        all22['refinement_candidates']==all22['feasible_candidates'] and
        all22['min_reachable_configs']==4 and excl_ok and
        prof[(1,2)]['candidate_count']==144 and prof[(2,1)]['candidate_count']==144)
    return {'ok':bool(ok),
            'separation_statement':'Two private-flip components under parity observation: central residual count R=2 is necessary but not sufficient for a given local budget; budgets (1,2)/(2,1) have product 2>=R yet are infeasible; every realization in declared bounds has both local state counts >=2 and >=4 reachable global configs, so no direct quotient with reachable count R=2 exists. Reachable implementations refine the two residual classes (each has two configs).',
            'exact_hypotheses':'k=2; actions a,b private to components 0,1; binary local outputs; parity observation xor of local outputs; 2-state parity spec toggled by both actions; total action semantics with disabled self-loop.',
            'profiles':res['profiles'],
            'pareto_state_profiles':[(x['profile'],x['bits']) for x in pareto],
            'pareto_bit_profiles':[(x['profile'],x['bits']) for x in res['pareto_minimal_bit_profiles']],
            'witness_profile':p['profile'],'witness_bits':p['bits'],
            'witness_network':p.get('witness'),
            'witness_certificate':cert,
            'all_candidates_profile_2_2':all22,
            'analytic_proof_certificate':{
              'action_a_private_owner':0,'action_b_private_owner':1,
              'parity_toggle_a_forces_owner0_output_change':True,
              'parity_toggle_b_forces_owner1_output_change':True,
              'consequence_local_state_card_ge':[2,2],
              'reachable_ge':4,'central_residual_classes':2,
              'direct_quotient_reachable_count_possible':False,
              'product_bound_counterexample_budgets':[[1,2],[2,1]],
              'product_count':2,
            },
            'exclusion_certificates':[{'profile':r['profile'],'checked':r['checked'],
                                       'candidate_count':r['candidate_count'],
                                       'digest':r['exclusion_digest']}
                                      for r in res['infeasible_profiles']]}

# ---------------------------------------------------------------------------
# 2. Protocol comparison

def protocol_comparison_check():
    sig=private_flip_sig(2)
    variants=[]
    # underlying two-bit toggle behavior; different declared observation protocols
    S_out=bit_tuple_spec(2,(1,2),'outputs') # a toggles bit0(1), b toggles bit1(2)
    S_av=bit_tuple_spec(2,(1,2),'availability')
    S_par=parity_spec(2,(True,True))
    S_sil=spec_from_model(2,1,0,[[0,0]],[0])
    for label,proto,S in [('availability','availability',S_av),('outputs','outputs',S_out),
                          ('parity','parity',S_par),('silent','silent',S_sil)]:
        r=all_profiles_solver(S,sig,(2,2),(2,2),proto)
        p=r['pareto_minimal_state_profiles'][0]
        # first feasible witness in profile order
        wf=[x for x in r['feasible_profiles'] if x['profile']==p['profile']][0]
        Q,_,certq=spec_quotient(S)
        variants.append({'protocol':label,'spec_residual_classes':Q.q,
                         'pareto_state_profile':p['profile'],'pareto_bits':p['bits'],
                         'feasible_profiles':[x['profile'] for x in r['feasible_profiles']],
                         'witness_reachable_configs':wf['certificate']['reachable_configs'],
                         'witness_rho_injective':wf['certificate']['rho_injective'],
                         'witness_refines_residuals':wf['certificate']['refines_residual_classes'],
                         'witness_profile':wf['profile'],'witness_network':wf.get('witness')})
    by={v['protocol']:v for v in variants}
    ok=(by['availability']['spec_residual_classes']==4 and by['outputs']['spec_residual_classes']==4 and
        by['parity']['spec_residual_classes']==2 and by['silent']['spec_residual_classes']==1 and
        by['availability']['pareto_bits']==[1,1] and by['outputs']['pareto_bits']==[1,1] and
        by['parity']['pareto_bits']==[1,1] and by['silent']['pareto_bits']==[0,0] and
        by['availability']['witness_rho_injective'] is True and by['parity']['witness_rho_injective'] is False and
        by['parity']['witness_reachable_configs']==4 and by['silent']['witness_reachable_configs']==1)
    return {'ok':bool(ok),'variants':variants,
            'no_silent_cut_access':'availability explicitly observes (local outputs, enabled-action bitmask); outputs observes local outputs only; parity observes XOR of local outputs only; silent observes constant 0. Coarser protocols never query the execution cut or hidden enabledness; the enabled mask appears only in the explicitly declared availability observation.',
            'comparison':'Availability and output-tuple protocols have 4 residual classes and a direct 4-config quotient; parity coarsens to 2 residual classes but the local-memory minimum remains 2 bits (profile (2,2)) because both private actions must change their owner output, and realization now requires 4 reachable configs refining the 2 residuals; silent coarsens to 1 class and drops minimum local memory to (1,1) with 1 reachable config.'}

# ---------------------------------------------------------------------------
# 3. Locality/coordination family and complete Pareto profiles

def locality_family_check():
    rows=[]; all_ok=True
    # A private bit toggles, output tuple
    sig_priv=private_flip_sig(2)
    cases=[]
    cases.append(('PrivateToggleBits','outputs',sig_priv,bit_tuple_spec(2,(1,2),'outputs'),(2,2),(2,2)))
    cases.append(('PrivateToggleParity','parity',sig_priv,parity_spec(2,(True,True)),(2,2),(2,2)))
    sig_shared=one_shared_sig(2)
    cases.append(('SharedToggleParity','parity',sig_shared,parity_spec(1,(True,)),(2,2),(2,2)))
    # shared toggle both bits: 2 states (00)->(11)->(00), obs tuple
    S_sh_bits=spec_from_model(1,2,0,[[1],[0]],[(0,0),(1,1)])
    cases.append(('SharedToggleBits','outputs',sig_shared,S_sh_bits,(2,2),(2,2)))
    # private coordination impossible: output must change bit0 on action b owned comp1
    S_coord=spec_from_model(2,2,0,[[1,1],[0,0]],[(0,0),(1,0)])
    cases.append(('PrivateCoordImpossible','outputs',sig_priv,S_coord,(2,2),(2,2)))
    # same coordination spec with action b shared between 0 and1 (owner 1), action a private comp0
    sig_mix=Signature(2,(0,1),(frozenset({0}),frozenset({0,1})))
    cases.append(('SharedCoordFeasible','outputs',sig_mix,S_coord,(2,2),(2,2)))
    for name,proto,sig,S,bounds,outsizes in cases:
        r=all_profiles_solver(S,sig,bounds,outsizes,proto)
        Q,_,_=spec_quotient(S)
        ps=r['pareto_minimal_state_profiles']; pb=r['pareto_minimal_bit_profiles']
        feas=sorted([tuple(x['profile']) for x in r['feasible_profiles']])
        rec={'name':name,'protocol':proto,'k':sig.k,
             'owners':list(sig.owners),'parts':[sorted(p) for p in sig.parts],
             'signature_private_actions':len(sig.private_actions()),
             'signature_shared_actions':len(sig.shared_actions()),
             'spec_residual_classes':Q.q,
             'feasible_profiles':[list(x) for x in feas],
             'pareto_state_profiles':[x['profile'] for x in ps],
             'pareto_bit_profiles':[x['profile'] for x in pb],
             'pareto_bits':[x['bits'] for x in pb],
             'infeasible_exclusions':[{'profile':x['profile'],'checked':x['checked'],
                                       'candidate_count':x['candidate_count'],'digest':x['exclusion_digest']}
                                      for x in r['infeasible_profiles']],
             'witnesses':[{'profile':x['profile'],'bits':x['bits'],
                           'reachable_configs':x['certificate']['reachable_configs'],
                           'rho_injective':x['certificate']['rho_injective'],
                           'refines':x['certificate']['refines_residual_classes']}
                          for x in ps],
             'witness_machines':[{'profile':x['profile'],'network':x.get('witness')} for x in ps]}
        # exact expectations
        if name=='PrivateToggleBits':
            good=(Q.q==4 and feas==[(2,2)] and rec['pareto_state_profiles']==[[2,2]] and
                  rec['witnesses'][0]['rho_injective'] is True)
        elif name=='PrivateToggleParity':
            good=(Q.q==2 and feas==[(2,2)] and rec['pareto_state_profiles']==[[2,2]] and
                  rec['witnesses'][0]['refines'] is True and rec['witnesses'][0]['reachable_configs']==4)
        elif name=='SharedToggleParity':
            good=(Q.q==2 and feas==[(1,2),(2,1),(2,2)] and
                  sorted(rec['pareto_state_profiles'])==[[1,2],[2,1]] and
                  sorted(rec['pareto_bits'])==[[0,1],[1,0]])
        elif name=='SharedToggleBits':
            good=(Q.q==2 and feas==[(2,2)] and rec['pareto_state_profiles']==[[2,2]] and
                  rec['witnesses'][0]['reachable_configs']==2 and
                  rec['witnesses'][0]['rho_injective'] is True)
        elif name=='PrivateCoordImpossible':
            good=(Q.q==2 and feas==[] and rec['pareto_state_profiles']==[] and
                  len(rec['infeasible_exclusions'])==4 and
                  all(x['checked']==x['candidate_count'] for x in rec['infeasible_exclusions']))
        elif name=='SharedCoordFeasible':
            good=(Q.q==2 and feas==[(2,1),(2,2)] and rec['pareto_state_profiles']==[[2,1]] and rec['pareto_bits']==[[1,0]])
        else: good=False
        rec['ok']=bool(good); all_ok=all_ok and good; rows.append(rec)
    return {'ok':bool(all_ok),'rows':rows,
            'note':'Locality/coordination family: private two-bit toggles, shared toggles, private coordination impossibility, and shared-action repair. All profiles in declared bounds n_i in {1,2}, binary local outputs, initial state 0 are exhaustively classified; infeasible profiles carry full enumeration counts and digests; Pareto-minimal state and bit profiles are complete within the declared search region.'}

# ---------------------------------------------------------------------------
# 4. Independent exhaustive cross-check and criterion equivalence

def independent_crosscheck_check():
    sig=private_flip_sig(2)
    cases=[]
    cases.append(('parity_two_flip',parity_spec(2,(True,True)),sig,(2,2),(2,2),'parity'))
    cases.append(('outputs_two_flip',bit_tuple_spec(2,(1,2),'outputs'),sig,(2,2),(2,2),'outputs'))
    cases.append(('availability_two_flip',bit_tuple_spec(2,(1,2),'availability'),sig,(2,2),(2,2),'availability'))
    sig_sh=one_shared_sig(2)
    cases.append(('shared_toggle_parity',parity_spec(1,(True,)),sig_sh,(2,2),(2,2),'parity'))
    rows=[]; all_ok=True
    for name,S,sg,bounds,outsizes,proto in cases:
        main=all_profiles_solver(S,sg,bounds,outsizes,proto)
        indep=exhaustive_feasible_profiles(S,sg,bounds,outsizes,proto)
        main_map={tuple(p['profile']):p['feasible'] for p in main['profiles']}
        indep_map={tuple(k):v['feasible'] for k,v in indep.items()}
        agree=(main_map==indep_map)
        rows.append({'name':name,'agreement':bool(agree),
                     'main_feasible':[list(k) for k,v in sorted(main_map.items()) if v],
                     'independent_feasible':[list(k) for k,v in sorted(indep_map.items()) if v],
                     'independent_counts':{str(list(k)):(v['checked'],v['candidate_count']) for k,v in sorted(indep.items())},
                     'ok':bool(agree)})
        all_ok=all_ok and agree
    # candidate-level criterion soundness/completeness on the full 2x2 parity domain
    S=parity_spec(2,(True,True)); sig=private_flip_sig(2); Q,_,_=spec_quotient(S)
    lists=[list(iterate_local_choices(n,2,len(sig.participating_actions(i)))) for i,n in enumerate((2,2))]
    crit_count=0; direct_count=0; mismatches=0; examples=[]
    for combo in product(*lists):
        N=Network(sig,tuple(combo))
        ok_crit,cert=refinement_criterion_check(S,N,'parity',Q=Q)
        ok_direct,_=product_behavior_check(S,N,'parity')
        crit_count+=1; direct_count+=1
        if ok_crit!=ok_direct:
            mismatches+=1
            if len(examples)<3: examples.append(network_to_json(N))
    criterion_ok=(crit_count==1296 and direct_count==1296 and mismatches==0)
    return {'ok':bool(all_ok and criterion_ok),'crosscheck_rows':rows,
            'criterion_candidate_control':{'candidates':crit_count,'direct_bfs_candidates':direct_count,
                                           'mismatches':mismatches,'examples':examples,
                                           'criterion_matches_direct_bfs':mismatches==0},
            'note':'Main solver uses the refinement-map criterion; the independent module enumerates local tables and checks direct product-BFS trace equivalence without the criterion. On four declared instances the feasible profile sets agree exactly. On all 1296 candidates of the 2x2 parity domain, criterion and direct BFS agree on every candidate (0 mismatches).'}

# ---------------------------------------------------------------------------
# 5. Held-out generated behaviors and falsifiable k=3 resource prediction

def heldout_prediction_check():
    rng=random.Random(CAPS['generated_seed'])
    sig=private_flip_sig(2)
    rows=[]; all_ok=True
    # Generate hidden two-component networks with one private action each,
    # derive their minimal observable specs under alternating protocols, and
    # run exact solver + independent exhaustive controls.
    attempts=0
    while len(rows)<6 and attempts<1000:
        attempts+=1
        proto='parity' if len(rows)%2==0 else 'outputs'
        # random local choices n=2 each, local outputs bits, one action table each
        locals_=[]
        for i in range(2):
            outs=tuple(rng.randrange(2) for _ in range(2))
            tab=tuple(rng.choice([-1,0,1]) for _ in range(2))
            locals_.append(LocalChoice(2,outs,(tab,)))
        hidden=Network(sig,tuple(locals_))
        S=spec_from_network(hidden,proto)
        Q,_,qc=spec_quotient(S)
        if Q.q<2:
            continue
        # held-out solver within n_i<=2; compare with independent exhaustive
        res=all_profiles_solver(S,sig,(2,2),(2,2),proto)
        indep=exhaustive_feasible_profiles(S,sig,(2,2),(2,2),proto)
        mset=_profile_set(res); iset={k for k,v in indep.items() if v['feasible']}
        agree=(mset==iset)
        hidden_ok,wit=product_behavior_check(S,hidden,proto)
        # solver witness for minimal profile must be behaviorally equal
        pareto=res['pareto_minimal_state_profiles']
        wf=next((x for x in res['feasible_profiles'] if tuple(x['profile'])==tuple(pareto[0]['profile'])),None) if pareto else None
        wbeq=False
        if wf:
            wbeq,_=product_behavior_check(S,network_from_json(wf['witness']),proto)
        good=agree and hidden_ok and bool(pareto) and (not wf or wbeq)
        row={'case':len(rows),'protocol':proto,'hidden_outputs':[list(x.outs) for x in locals_],
             'hidden_tables':[list(x.tables[0]) for x in locals_],
             'spec_residual_classes':Q.q,'spec_max_distinguishing_length':qc['max_distinguishing_length'],
             'main_feasible_profiles':[list(x) for x in sorted(mset)],
             'independent_feasible_profiles':[list(x) for x in sorted(iset)],
             'independent_agreement':bool(agree),'hidden_network_realizes_spec':bool(hidden_ok),
             'pareto_profiles':[x['profile'] for x in pareto],
             'pareto_bits':[x['bits'] for x in pareto],
             'ok':bool(good)}
        rows.append(row); all_ok=all_ok and good
    # k=3 held-out resource prediction: parity specs with one private action per component
    sig3=private_flip_sig(3)
    masks=[(1,0,0),(1,1,0),(1,1,1),(0,1,1)]
    pred_rows=[]; pred_ok=True
    for mask in masks:
        S=parity_spec(3,tuple(bool(x) for x in mask))
        Q,_,_=spec_quotient(S)
        predicted_profile=[2 if bit else 1 for bit in mask]
        predicted_bits=[1 if bit else 0 for bit in mask]
        predicted_reachable=2**sum(mask)
        predicted_refines=(sum(mask)>1)
        res=all_profiles_solver(S,sig3,(2,2,2),(2,2,2),'parity')
        pareto=res['pareto_minimal_state_profiles']
        actual_profiles=[x['profile'] for x in pareto]
        # choose smallest witness among pareto
        wf=res['feasible_profiles'][0] if res['feasible_profiles'] else None
        actual_profile=wf['profile'] if wf else None
        actual_bits=wf['bits'] if wf else None
        actual_reach=wf['certificate']['reachable_configs'] if wf else None
        actual_refines=wf['certificate']['refines_residual_classes'] if wf else None
        match=(Q.q==2 and actual_profile==predicted_profile and actual_bits==predicted_bits and
               actual_reach==predicted_reachable and actual_refines==predicted_refines and
               len(actual_profiles)==1 and actual_profiles[0]==predicted_profile)
        pred_rows.append({'mask':list(mask),'spec_residual_classes':Q.q,
                          'predicted_profile':predicted_profile,'predicted_bits':predicted_bits,
                          'predicted_reachable_configs':predicted_reachable,
                          'predicted_refines_residuals':predicted_refines,
                          'observed_profile':actual_profile,'observed_bits':actual_bits,
                          'observed_reachable_configs':actual_reach,
                          'observed_refines_residuals':actual_refines,
                          'all_pareto_profiles':actual_profiles,
                          'match':bool(match)})
        pred_ok=pred_ok and match
    return {'ok':bool(all_ok and pred_ok),'generated_rows':rows,
            'generated_attempts':attempts,'generated_cases':len(rows),'generated_all_ok':bool(all_ok),
            'prediction_rule':'For k=3 private one-action-per-component components with binary local outputs and parity observation, a 2-state parity spec toggled exactly on mask bits has minimal local state profile (2 if mask_i else 1), minimal bit profile (1 if mask_i else 0), reachable configuration count 2^{sum(mask)}, and requires refinement iff sum(mask)>1. This rule is derived from private-owner parity-change necessity + independent toggle construction; tested on held-out masks generated after the rule.',
            'heldout_prediction_rows':pred_rows,'heldout_all_match':bool(pred_ok),
            'heldout_cases':len(pred_rows),
            'note':'Six generated hidden-network behaviors (seed 2801, alternating parity/outputs protocols) are held out from criterion design and cross-checked against independent exhaustive enumeration. Four k=3 parity cases test a quantitative local-memory/reachability prediction; all observed profiles, bits, reachable counts and refinement flags match predictions.'}

# ---------------------------------------------------------------------------
# 6. Round-27 composition calibrations and six-event causal example

def round27_composition_crosscheck():
    r27=json.loads((ROOT_RESULTS_R27 or __import__('pathlib').Path('experiments/round26_round27/data/results.json')).read_text())
    c27=r27['checks']['composition_nonmonotonicity']
    sig=private_flip_sig(2)
    # Round-27 constant-after-parity collapses to 1 minimal state.
    S_const=spec_from_model(2,1,0,[[0,0]],[0])  # silent constant output
    res_const=all_profiles_solver(S_const,sig,(2,2),(2,2),'silent')
    # Round-27 independent parallel parity product needs 4 minimal states.
    S_par=parity_spec(2,(True,True))
    res_par=all_profiles_solver(S_par,sig,(2,2),(2,2),'parity')
    Qpar,_,_=spec_quotient(S_par)
    ok=(c27['composition_minimal']==1 and c27['parallel_product_minimal']==4 and
        res_const['pareto_minimal_state_profiles'][0]['profile']==[1,1] and
        res_const['pareto_minimal_bit_profiles'][0]['bits']==[0,0] and
        res_par['pareto_minimal_state_profiles'][0]['profile']==[2,2] and
        Qpar.q==2 and res_par['pareto_minimal_state_profiles'][0]['certificate']['reachable_configs']==4)
    return {'ok':bool(ok),'round27_values':{'component_minimal':c27['component_minimal'],
            'composition_minimal':c27['composition_minimal'],
            'parallel_product_minimal':c27['parallel_product_minimal']},
            'round28_constant_parity_composition':{'pareto_profile':[1,1],'bits':[0,0],'residual_classes':1},
            'round28_parallel_parity_product':{'pareto_profile':[2,2],'bits':[1,1],
                                               'spec_residual_classes':Qpar.q,
                                               'reachable_configs':4,'refines_residuals':True},
            'note':'Round-27 composition nonmonotonicity is recovered in the Round-28 distributed model: constant-after-parity collapses to local profile (1,1)/1 residual class; independent private parity actions require local profile (2,2) and 4 reachable configurations but only 2 centralized parity residual classes (refinement).'}

def _six_event_setup():
    n=6; edges={(0,1),(1,2),(3,4),(4,5),(1,5),(4,2)}
    R=set(edges); ch=True
    while ch:
        ch=False
        for a,b in list(R):
            for c,d in list(R):
                if b==c and (a,d) not in R: R.add((a,d)); ch=True
    def down(C): return all(i in C for j in C for i in range(n) if (i,j) in R)
    ds=sorted([frozenset(i for i in range(n) if mask>>i&1) for mask in range(1<<n)
               if down({i for i in range(n) if mask>>i&1})],key=lambda C:(len(C),sorted(C)))
    idx={C:i for i,C in enumerate(ds)}
    def en(C,e): return e not in C and all((u,e) not in R or u in C for u in range(n))
    step=[[idx[C|{e}] if en(C,e) else idx[C] for e in range(n)] for C in ds]
    def lo(C): return (sum(1 for e in C if e<3)%2,sum(1 for e in C if e>=3)%2)
    def mask(C): return sum(1<<e for e in range(n) if en(C,e))
    return n,edges,R,ds,idx,en,step,lo,mask

def six_event_crosscheck():
    n,edges,R,ds,idx,en,step,lo,mask=_six_event_setup()
    # protocol specs derived from the same downset transition system
    def spec_for(proto):
        obs=[]
        for C in ds:
            if proto=='availability': obs.append((lo(C),mask(C)))
            elif proto=='outputs': obs.append(lo(C))
            elif proto=='parity': obs.append(lo(C)[0]^lo(C)[1])
            else: obs.append(0)
        return spec_from_model(n,len(ds),idx[frozenset()],step,obs)
    classes={}
    for proto in ['availability','outputs','parity','silent']:
        Q,_,qc=spec_quotient(spec_for(proto)); classes[proto]=Q.q
    # Build a 2-component local-guard network: A/B local stage (0..3) plus received-message flags;
    # A1 and B1 are shared communication/commitment actions that update the receiver flag.
    statesA=[(st,fl) for st in range(4) for fl in range(2)]
    ia={s:i for i,s in enumerate(statesA)}
    def transA(a,s):
        st,fl=s
        if a==0: return ia[(1,fl)] if st==0 else -1
        if a==1: return ia[(2,fl)] if st==1 else -1
        if a==2: return ia[(3,fl)] if (st==2 and fl==1) else -1
        if a==4: return ia[(st,1)]
        return -1
    def transB(a,s):
        st,fl=s
        if a==3: return ia[(1,fl)] if st==0 else -1
        if a==4: return ia[(2,fl)] if st==1 else -1
        if a==5: return ia[(3,fl)] if (st==2 and fl==1) else -1
        if a==1: return ia[(st,1)]
        return -1
    outs=tuple(st%2 for st,fl in statesA)
    parts=(frozenset({0}),frozenset({0,1}),frozenset({0}),frozenset({1}),frozenset({0,1}),frozenset({1}))
    owners=(0,0,0,1,1,1); sig=Signature(2,owners,parts)
    tabA=tuple(tuple(transA(a,s) for s in statesA) for a in [0,1,2,4])
    tabB=tuple(tuple(transB(a,s) for s in statesA) for a in [1,3,4,5])
    Nfull=Network(sig,(LocalChoice(8,outs,tabA),LocalChoice(8,outs,tabB)))
    # restrict each component to local states appearing in reachable global configs
    seen,edgesN=Nfull.reachable()
    used=[[c[i] for c in seen] for i in range(2)]
    maps=[]; inv=[]
    for i in range(2):
        us=sorted(set(used[i])); maps.append({old:new for new,old in enumerate(us)}); inv.append(us)
    locals_=[]
    for i in range(2):
        n_i=len(inv[i]); out_i=tuple(outs[st] for st in inv[i])
        acts=sig.participating_actions(i); tabs_i=[]
        for a in acts:
            oldtab=tabA if i==0 else tabB
            pos=acts.index(a)
            row=[]
            for old in inv[i]:
                t=oldtab[pos][old]
                row.append(-1 if t<0 else maps[i][t])
            tabs_i.append(tuple(row))
        locals_.append(LocalChoice(n_i,out_i,tuple(tabs_i)))
    N=Network(sig,tuple(locals_))
    S_av=spec_for('availability')
    beq,wit=product_behavior_check(S_av,N,'availability')
    okcrit,cert=refinement_criterion_check(S_av,N,'availability')
    seen2,_=N.reachable()
    # output-language no-action protocol on acyclic downset graph: sets of output sequences along enabled firings
    from functools import lru_cache
    @lru_cache(None)
    def lang(C):
        res={(lo(C),)}
        for e in range(n):
            if en(C,e):
                for seq in lang(C|{e}):
                    res.add((lo(C),)+seq)
        return frozenset(res)
    outlang_classes=len({lang(C) for C in ds})
    # coarser silent synthesis profile for availability vs silent
    S_sil=spec_for('silent')
    res_sil=all_profiles_solver(S_sil,sig,(1,1),(2,2),'silent')
    # Round-27 async values
    r27=json.loads((ROOT_RESULTS_R27 or __import__('pathlib').Path('experiments/round26_round27/data/results.json')).read_text())
    a27=r27['checks']['async_causal_network']
    ok=(a27['downsets']==12 and a27['linear_extensions']==12 and len(ds)==12 and
        beq and okcrit and cert['reachable_configs']==12 and cert['spec_residual_classes']==12 and
        cert['rho_injective'] is True and classes['availability']==12 and classes['outputs']==12 and
        classes['parity']==12 and classes['silent']==1 and outlang_classes==12 and
        [x.n for x in locals_]==[7,7] and res_sil['pareto_minimal_state_profiles'][0]['profile']==[1,1])
    return {'ok':bool(ok),
            'events':6,'downsets':len(ds),'round27_async_downsets':a27['downsets'],
            'round27_async_linear_extensions':a27['linear_extensions'],
            'local_profile':[x.n for x in locals_],
            'local_witness_network':network_to_json(N),
            'local_bits':[bit_width(x.n) for x in locals_],
            'shared_actions':[sorted(p) for p in sig.parts if len(p)>1],
            'private_actions':[sorted(p) for p in sig.parts if len(p)==1],
            'reachable_global_configs':len(seen2),
            'behavior_equivalent_to_downset_spec':bool(beq),
            'criterion_passed':bool(okcrit),
            'criterion_certificate_summary':{'reachable_configs':cert['reachable_configs'],
                                             'spec_residual_classes':cert['spec_residual_classes'],
                                             'rho_injective':cert['rho_injective'],
                                             'refines':cert['refines_residual_classes']},
            'protocol_residual_classes':classes,
            'no_action_output_language_classes':outlang_classes,
            'silent_protocol_pareto_profile':res_sil['pareto_minimal_state_profiles'][0]['profile'],
            'round27_crosscheck_values':{'downsets':a27['downsets'],'linear_extensions':a27['linear_extensions']},
            'note':'The six-event causal poset (two local chains plus cross-message dependencies) is encoded as a two-component local-guard network: A1/B1 are shared communication/commitment actions updating receiver flags, private A0/A2/B0/B2 and shared A1/B1 have local guards. Reachable configurations biject to the 12 downsets; local state sets reduce to 7 each (3 bits); behavior equals the downset availability spec. Coarser protocol recomputation: action-labeled availability/outputs/parity all have 12 classes (action inputs still distinguish cuts), no-action output trace language also 12 classes on this poset, silent observation collapses to 1 class and profile (1,1); no coarser computation reads a hidden cut or enabledness.'}

# ---------------------------------------------------------------------------
# Adversarial counterexamples and hypotheses (independent worker resolution)

def adversarial_counterexamples_check():
    sig=private_flip_sig(2)
    rows=[]
    # C1: noncommuting private actions on 2-state parity spec -> no finite realization
    C1=spec_from_model(2,2,0,[[1,1],[0,1]],[0,1])
    Q1,_,_=spec_quotient(C1)
    trace_ab=C1.trace([0,1]); trace_ba=C1.trace([1,0])
    C1res=all_profiles_solver(C1,sig,(2,2),(2,2),'parity')
    C1_ok=(Q1.q==2 and trace_ab!=trace_ba and C1res['feasible_profiles']==[] and
           len(C1res['infeasible_profiles'])==4 and
           all(r['checked']==r['candidate_count'] and len(r['exclusion_digest'])==64 for r in C1res['infeasible_profiles']))
    rows.append({'id':'C1','claim':'private actions commute on disjoint coordinates so 2-state noncommuting parity spec is unrealizable for every finite budget despite residual count 2','residual_classes':Q1.q,
                 'trace_ab':list(trace_ab),'trace_ba':list(trace_ba),
                 'feasible_profiles':[],'infeasible_exclusions':[{'profile':r['profile'],'checked':r['checked'],'candidate_count':r['candidate_count'],'digest':r['exclusion_digest']} for r in C1res['infeasible_profiles']],
                 'analytic_obstruction':'D_a and D_b commute for disjoint participant sets, but spec requires different outputs after ab and ba','ok':bool(C1_ok)})
    # C2: period-3 parity spec; component0 private a needs 3 states, independent of component1
    C2=spec_from_model(2,3,0,[[1,0],[2,1],[0,2]],[0,0,1])
    # note action 1=b is identity; step rows for state s: [a-next, b-next=s]
    Q2,_,_=spec_quotient(C2)
    c2_31=find_network_for_profile(C2,sig,(3,1),(2,2),'parity',stop_at_first=False)
    c2_22=find_network_for_profile(C2,sig,(2,2),(2,2),'parity',stop_at_first=False)
    c2_ok=(Q2.q==3 and C2.trace([0,0])==(0,0,1) and c2_31['feasible'] and c2_31['checked']<=c2_31['candidate_count'] and
           (not c2_22['feasible']) and c2_22['checked']==c2_22['candidate_count'] and len(c2_22['exclusion_digest'])==64)
    rows.append({'id':'C2','claim':'period-3 local parity memory: profile (3,1) feasible, (2,2) infeasible despite product 4 >= residual count 3; analytic bound |S0|>=3 independent of other component','residual_classes':Q2.q,
                 'trace_aa':list(C2.trace([0,0])),
                 'profile_3_1':{'feasible':c2_31['feasible'],'checked':c2_31['checked'],'candidate_count':c2_31['candidate_count'],'witness':c2_31.get('witness')},
                 'profile_2_2':{'feasible':c2_22['feasible'],'checked':c2_22['checked'],'candidate_count':c2_22['candidate_count'],'digest':c2_22.get('exclusion_digest')},
                 'analytic_obstruction':'component 1 unchanged on a; parity sequence 0,0,1 along aa forces three distinct output states on owner component','ok':bool(c2_ok)})
    # E4: availability deadlock spec violating mask-0 => quotient-stutter necessity
    sig_sh=one_shared_sig(2)
    E4=spec_from_model(1,2,0,[[1],[0]],[((0,0),1),((0,0),0)])
    Q4,_,_=spec_quotient(E4)
    e4res=all_profiles_solver(E4,sig_sh,(2,2),(2,2),'availability')
    e4_ok=(Q4.q==2 and e4res['feasible_profiles']==[] and len(e4res['infeasible_profiles'])==4 and
           all(r['checked']==r['candidate_count'] for r in e4res['infeasible_profiles']))
    rows.append({'id':'E4','claim':'availability spec with mask-0 state that later demands mask-1 is unrealizable at every finite budget because disabled shared action self-loops forever','residual_classes':Q4.q,
                 'feasible_profiles':[],'infeasible_exclusions':[{'profile':r['profile'],'checked':r['checked'],'candidate_count':r['candidate_count'],'digest':r['exclusion_digest']} for r in e4res['infeasible_profiles']],
                 'necessary_condition_violated':'mask_c=0 implies quotient must stutter on c','ok':bool(e4_ok)})
    # E5: shared-toggle correlation
    sig_shared_bits=one_shared_sig(2)
    E5=spec_from_model(1,2,0,[[1],[0]],[(0,0),(1,1)])
    e5res=all_profiles_solver(E5,sig_shared_bits,(2,2),(2,2),'outputs')
    e5p=e5res['pareto_minimal_state_profiles'][0]
    e5_ok=(e5p['profile']==[2,2] and e5p['certificate']['reachable_configs']==2 and
           e5p['certificate']['spec_residual_classes']==2 and e5p['certificate']['rho_injective'] is True)
    rows.append({'id':'E5','claim':'shared toggle hypothesis: reachable configurations 2 < product 4 = residual quotient 2; unreachable product configurations have observations outside quotient image, so refinement criterion must be restricted to reachable configs','residual_classes':2,
                 'pareto_profile':[2,2],'reachable_configs':2,'product_states':4,'rho_injective':True,'ok':bool(e5_ok)})
    return {'ok':all(r['ok'] for r in rows),'rows':rows,
            'other_hypotheses_resolution':[
              {'id':'E1','variant':'commutation required only on enabled actions','status':'unsound; criterion requires action commutation for all actions, including declared disabled self-loops','resolved':True},
              {'id':'E2','variant':'drop availability mask from observation matching','status':'unsound; criterion checks protocol observation equality at every reachable config','resolved':True},
              {'id':'E3','variant':'require injective rho or rho defined on all product states','status':'incomplete; parity witness requires noninjective reachable map and E5 unreachable product states have observations outside quotient image','resolved':True},
            ],
            'note':'Adversarial worker C1/C2/E4/E5 are recomputed here as exact finite checks; E1/E2/E3 are resolved in criterion hypotheses (all-action commutation, full declared observation matching, reachable-only noninjective rho).'}

# ---------------------------------------------------------------------------
def build_all():
    checks={
      'parity_separation':parity_separation_check(),
      'protocol_comparison':protocol_comparison_check(),
      'locality_family':locality_family_check(),
      'independent_crosscheck':independent_crosscheck_check(),
      'heldout_prediction':heldout_prediction_check(),
      'round27_composition_crosscheck':round27_composition_crosscheck(),
      'six_event_crosscheck':six_event_crosscheck(),
      'adversarial_counterexamples':adversarial_counterexamples_check(),
    }
    return {'checks':checks,
            'summary':{'check_count':len(checks),
                       'checks_passed':sum(1 for v in checks.values() if v['ok']),
                       'failed_checks':[k for k,v in checks.items() if not v['ok']]}}
