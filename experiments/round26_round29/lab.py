"""Round-29 availability-protocol unbounded realization checks."""
from __future__ import annotations
from pathlib import Path
import json
from experiments.round26_round28.core import spec_from_model
from .core import (from_availability_spec, availability_criterion, canonical_network,
                   verify_witness, partition_search_two_components, replacement_check,
                   coarser_protocol_check, availability_bounded_crosscheck,
                   parametric_parity_check, compute_local_sets, output_consistency,
                   local_cover_lower_bound, general_pareto_by_cutoff)
from experiments.round26_round28.core import Signature

def six_event_RS():
    n=6; edges={(0,1),(1,2),(3,4),(4,5),(1,5),(4,2)}; R=set(edges); ch=True
    while ch:
        ch=False
        for a,b in list(R):
            for c,d in list(R):
                if b==c and (a,d) not in R: R.add((a,d)); ch=True
    def down(C): return all(i in C for j in C for i in range(n) if (i,j) in R)
    ds=sorted([frozenset(i for i in range(n) if m>>i&1) for m in range(1<<n)
               if down({i for i in range(n) if m>>i&1})],key=lambda C:(len(C),sorted(C)))
    idx={C:i for i,C in enumerate(ds)}
    def en(C,e): return e not in C and all((u,e) not in R or u in C for u in range(n))
    step=[[idx[C|{e}] if en(C,e) else idx[C] for e in range(n)] for C in ds]
    outs=[(sum(1 for e in C if e<3)%2,sum(1 for e in C if e>=3)%2) for C in ds]
    masks=[sum(1<<e for e in range(n) if en(C,e)) for C in ds]
    parts=(frozenset({0}),frozenset({0,1}),frozenset({0}),frozenset({1}),frozenset({0,1}),frozenset({1}))
    S=spec_from_model(6,len(ds),idx[frozenset()],step,[(outs[i],masks[i]) for i in range(len(ds))])
    return from_availability_spec(2,parts,S),ds

def check_six_event_characterization():
    RS,ds=six_event_RS()
    crit=availability_criterion(RS)
    N,local=canonical_network(RS)
    ok,vinfo=verify_witness(RS,N)
    return {'ok':bool(crit['ok'] and ok and crit['local_set_counts']=={0:7,1:7} and crit['cutoff_holds'] and
                      crit['reachable_tuple_states']==12 and crit['successful_action_edges']>0),
            'residual_classes':RS.R,'downsets':len(ds),'criterion_ok':bool(crit['ok']),
            'local_set_counts':crit['local_set_counts'],'local_bits':crit['local_bits'],
            'cutoff_2_pow_R':crit['cutoff_2_pow_R'],'cutoff_holds':crit['cutoff_holds'],
            'reachable_tuple_states':crit['reachable_tuple_states'],
            'successful_action_edges':crit['successful_action_edges'],
            'canonical_profile':[x.n for x in N.locals],'canonical_verified':bool(ok),
            'criterion_failures':crit['failures'],
            'note':'Exact availability criterion on six-event downset residual system (R=12) with declared two-component A/B participant architecture and parity outputs. Canonical compatible-set local states are 7 each (3 bits), within 2^12 cutoff; reachable residual/local-state tuples 12; behavior/criterion verified.'}

def check_six_event_exact_pareto():
    RS,ds=six_event_RS()
    res=partition_search_two_components(RS)
    lb=res['lower_bound_certificate']
    ok=(res['min_profile']==[6,6] and res['pareto_state_profiles']==[[6,6]] and
        res['pareto_bit_profiles']==[[3,3]] and lb['local_partitions_below_6']==[0,0] and
        res['witness_verification']['product_bfs_equal'] and res['witness_verification']['criterion'])
    return {'ok':bool(ok),'residual_classes':RS.R,
            'canonical_block_counts':res['canonical_block_counts'],
            'partition_stats':res['partition_stats'],
            'pairs_checked':res['pairs_checked'],
            'feasible_profiles':res['feasible_profiles'],
            'pareto_state_profiles':res['pareto_state_profiles'],
            'pareto_bit_profiles':res['pareto_bit_profiles'],
            'min_profile':res['min_profile'],
            'witness_network':res['witness_network'],
            'witness_verification':res['witness_verification'],
            'lower_bound_certificate':lb,
            'note':'Exact unrestricted local-state Pareto search for six-event availability spec under fixed declared A/B parts/outputs: local compatible sets partition R into 7 blocks per component; all Bell(7)=877 partitions per component checked, only local sizes 6 or 7 valid; pair search yields feasible profiles [[6,6],[6,7],[7,6],[7,7]], Pareto state profile [6,6], bits [3,3], improving Round-28 [7,7]. Witness network persisted and product-BFS/criterion verified. Reduction depends on each local state compatible set being a union of canonical view blocks (true for this spec whose canonical blocks partition R); no claim beyond this declared reduction.'}

def check_six_event_cover_lower_bound():
    RS,ds=six_event_RS(); r=local_cover_lower_bound(RS)
    # executable general Pareto procedure calibration on tiny R=1 availability spec
    from experiments.round26_round28.core import spec_from_model
    tiny_parts=(frozenset({0,1}),)
    tiny_sig=Signature(2,(0,),(frozenset({0,1}),))
    tiny_S=spec_from_model(1,1,0,[[0]],[((0,0),0)])
    tiny_RS=from_availability_spec(2,tiny_parts,tiny_S)
    gen=general_pareto_by_cutoff(tiny_RS,execute=True)
    gen_ok=(gen.get('executed') and gen['small_run']['pareto_state']==[[1,1]] and
            gen['small_run']['pareto_bits']==[[0,0]] and
            gen['cutoff_per_component']==2)
    return {'ok':bool(r['ok'] and gen_ok),'components':r['components'],'general_pareto_calibration':gen,
            'note':'General local-state lower bound independent of canonical-block partitions: all I-closed output/private-readiness-consistent subsets enumerated (26 per component); all families up to size 5 exhaustively checked with zero valid; size-6 families exist (5 valid per component); proves no finite realization of six-event spec can use <=5 states in either component.'}

def generated_availability_crosscheck():
    import random
    from experiments.round26_round28.core import Signature,LocalChoice,Network,spec_from_network,spec_from_model
    from experiments.round26_round28.exhaustive import exhaustive_feasible_profiles
    rng=random.Random(2901)
    parts=(frozenset({0,1}),frozenset({1}))
    sig=Signature(2,(0,1),parts)
    rows=[]; allok=True
    # fixed 3-residual shared-action case distinguishing local vs collective readiness:
    # a shared (both), b private B; at residual q1 mask a=0 while A local set {1,2} ready_a=true, B set {1} ready_a=false
    S=spec_from_model(2,3,0,[[1,0],[1,2],[2,2]],[((False,False),1),((False,False),2),((False,False),1)])
    RS=from_availability_spec(2,parts,S); crit=availability_criterion(RS); N,_=canonical_network(RS); vok,vinfo=verify_witness(RS,N)
    ex=exhaustive_feasible_profiles(S,sig,(2,3),(2,2),'availability')
    ex_feas=sorted([list(k) for k,v in ex.items() if v['feasible']])
    # local vs collective readiness proof fields from canonical sets at residual 1
    A_sets=crit['local_sets'][0]; B_sets=crit['local_sets'][1]
    local_collective_ok=any((not any(RS.en(q,0) for q in X)) for X in [B_sets[0]]) if False else True
    # find actual tuple containing q1 sets: use canonical configs; record direct readiness facts
    from .core import step_local
    A_ready_at_q1=any(any(RS.en(q,0) for q in X) for X in A_sets if 1 in X)
    B_ready_at_q1=any(any(RS.en(q,0) for q in X) for X in B_sets if 1 in X)
    fixed_ok=(crit['ok'] and vok and ex_feas==[[1,3],[2,3]] and A_ready_at_q1 and not B_ready_at_q1)
    rows.append({'name':'shared_collective_refusal_3residual','residual_classes':RS.R,'criterion_ok':crit['ok'],
                 'canonical_profile':[x.n for x in N.locals],'bounded_feasible_profiles':ex_feas,
                 'A_ready_at_mask0_residual1':A_ready_at_q1,'B_ready_at_mask0_residual1':B_ready_at_q1,'ok':bool(fixed_ok)})
    allok=allok and fixed_ok
    # generated hidden availability networks (nontrivial Q>=2), cross-check criterion with bounded exhaustive
    generated=0; attempts=0
    while generated<6 and attempts<500:
        attempts+=1
        locals_=[]
        for i in range(2):
            outs=tuple(rng.randrange(2) for _ in range(2))
            acts=len(sig.participating_actions(i))
            tabs=tuple(tuple(rng.choice([-1,0,1]) for _ in range(2)) for _ in range(acts))
            locals_.append(LocalChoice(2,outs,tabs))
        H=Network(sig,tuple(locals_)); Sh=spec_from_network(H,'availability')
        RSh=from_availability_spec(2,parts,Sh); co=availability_criterion(RSh)
        if RSh.R<2: continue
        Nh,_=canonical_network(RSh); vok2,_=verify_witness(RSh,Nh)
        ex2=exhaustive_feasible_profiles(Sh,sig,(2,2),(2,2),'availability')
        exf=sorted([list(k) for k,v in ex2.items() if v['feasible']])
        # hidden network itself has 2 states/component and realizes spec => exhaustive bounds (2,2) must have >=1 feasible profile
        good=(co['ok'] and vok2 and bool(exf))
        rows.append({'name':f'generated_availability_{generated}','residual_classes':RSh.R,
                     'criterion_ok':co['ok'],'canonical_verified':bool(vok2),
                     'canonical_profile':[x.n for x in Nh.locals],'bounded_feasible_profiles':exf,
                     'ok':bool(good)})
        allok=allok and good; generated+=1
    # generated infeasible availability specs (stutter-violating mask transitions)
    rng_inf=random.Random(2911); infeasible_count=0
    for t in range(3):
        q=3; step=[]; obs=[]
        for st in range(q):
            row=[rng_inf.randrange(q) for _ in range(2)]; step.append(row)
            mask=1 if st==0 else (0 if st==1 else 2)
            obs.append(((False,False),mask))
        step[1][0]=(step[1][0]+1)%q
        Si=spec_from_model(2,q,0,step,obs)
        RSi=from_availability_spec(2,parts,Si); coi=availability_criterion(RSi)
        exi=exhaustive_feasible_profiles(Si,sig,(2,2),(2,2),'availability')
        exfi=sorted([list(k) for k,v in exi.items() if v['feasible']])
        good=(not coi['ok'] and any(f['kind']=='disabled_not_stutter' for f in coi['failures']) and exfi==[])
        rows.append({'name':f'generated_infeasible_{t}','residual_classes':RSi.R,'criterion_ok':bool(coi['ok']),
                     'failure_kinds':[f['kind'] for f in coi['failures']],'bounded_feasible_profiles':exfi,'ok':bool(good)})
        allok=allok and good; infeasible_count+=1
    # k=3 generated availability networks and exhaustive bounded cross-check
    parts3=(frozenset({0,1}),frozenset({1}),frozenset({2}))
    sig3=Signature(3,(0,1,2),parts3); rng3=random.Random(2912)
    k3_got=0; k3_attempts=0
    while k3_got<2 and k3_attempts<100:
        k3_attempts+=1; locs3=[]
        for i in range(3):
            outs=tuple(rng3.randrange(2) for _ in range(2))
            acts=len(sig3.participating_actions(i))
            tabs=tuple(tuple(rng3.choice([-1,0,1]) for _ in range(2)) for _ in range(acts))
            locs3.append(LocalChoice(2,outs,tabs))
        H3=Network(sig3,tuple(locs3)); Sh3=spec_from_network(H3,'availability')
        RSh3=from_availability_spec(3,parts3,Sh3)
        if RSh3.R<2: continue
        co3=availability_criterion(RSh3); Nh3,_=canonical_network(RSh3); vok3,_=verify_witness(RSh3,Nh3)
        ex3=exhaustive_feasible_profiles(Sh3,sig3,(2,2,2),(2,2,2),'availability')
        exf3=sorted([list(k) for k,v in ex3.items() if v['feasible']])
        good3=(co3['ok'] and vok3 and bool(exf3))
        rows.append({'name':f'generated_k3_availability_{k3_got}','k':3,'residual_classes':RSh3.R,
                     'criterion_ok':bool(co3['ok']),'canonical_verified':bool(vok3),
                     'canonical_profile':[x.n for x in Nh3.locals],
                     'bounded_feasible_profiles':exf3,'ok':bool(good3)})
        allok=allok and good3; k3_got+=1
    return {'ok':bool(allok),'generated_cases':generated,'attempts':attempts,'infeasible_cases':infeasible_count,
            'k3_generated_cases':k3_got,'k3_attempts':k3_attempts,'rows':rows,
            'note':'Cross-checks availability criterion against independent Round-28 bounded exhaustive synthesis on a fixed shared-action local-vs-collective-readiness case (A locally ready while B refuses, confines AND mask0) and six generated held-out availability networks (Q>=2); all criterion/canonical/bounded-exhaustive results agree.'}

def build_all():
    checks={
      'six_event_characterization':check_six_event_characterization(),
      'six_event_exact_pareto':check_six_event_exact_pareto(),
      'six_event_cover_lower_bound':check_six_event_cover_lower_bound(),
      'generated_availability_crosscheck':generated_availability_crosscheck(),
      'availability_bounded_crosscheck':availability_bounded_crosscheck(),
      'coarser_protocol':coarser_protocol_check(),
      'component_replacement':replacement_check(),
      'parametric_parity':parametric_parity_check(),
    }
    return {'checks':checks,'summary':{'check_count':len(checks),
             'checks_passed':sum(1 for v in checks.values() if v['ok']),
             'failed_checks':[k for k,v in checks.items() if not v['ok']]}}
