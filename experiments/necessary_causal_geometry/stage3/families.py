"""All-n symbolic families and Stage-3 raw definitions."""
from __future__ import annotations
from fractions import Fraction

def _truth(inputs,fn):
    k=len(inputs); tab=[]
    for m in range(1<<k):
        vals=[(m>>p)&1 for p in range(k)]
        tab.append(1 if fn(*vals) else 0)
    return {'inputs':list(inputs),'table':tab}
def _all(n): return list(range(1<<n))
def _events(n): return [{'name':str(i),'kind':'local','site':i} for i in range(n)]
def _ring_edges(n): return sorted({tuple(sorted((i,(i+1)%n))) for i in range(n)})
def _ring_pred_edges(n): return [[(i-1)%n,i] for i in range(n)]
def _chain_rules(n): return [_truth([0],lambda a:0)]+[_truth([i-1],lambda a:a) for i in range(1,n)]
def _cycle_rules(n): return [_truth([(i-1)%n],lambda a:a) for i in range(n)]
def _star_rules(n): return [_truth(list(range(1,n)),lambda *xs:1 if any(xs) else 0)]+[_truth([0],lambda a:a) for _ in range(1,n)]
def _guarded_rules(n):
    g=n-1; r=[_truth([0],lambda a:a)]
    for i in range(1,n):
        if i==g: r.append(_truth([g],lambda a:0))
        else: r.append(_truth([i-1,g,i],lambda pred,gate,selfv: pred if gate else selfv))
    return r

def symbolic_world(n,family):
    if family=='copy_chain_full':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    if family=='copy_cycle_full':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':_cycle_rules(n),'supplied_edges':_ring_pred_edges(n),
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    if family=='dead_shortcut_chain':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)]+[[0,n-1]],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    if family=='hidden_edge_chain':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n-1)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    if family=='restricted_access_chain':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':[0],'read_sites':[0,n-1],'base_state_filter':None,'events':_events(n)}
    if family=='guarded_slice_chain':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':_guarded_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':{'site':n-1,'value':0},'events':_events(n)}
    if family=='guarded_unrestricted_chain':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':_guarded_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    if family=='star_full':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':_star_rules(n),'supplied_edges':[[0,i] for i in range(1,n)]+[[i,0] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    if family=='static_identity':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':[_truth([i],lambda a:a) for i in range(n)],'supplied_edges':[],
          'viable_states':[0],'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    if family=='noisy_flip':
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':[_truth([i],lambda a:1-a) for i in range(n)],'supplied_edges':[],
          'viable_states':[0],'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n),'traits':{'noise':'flip_all'}}
    if family=='broadcast_star':
        ev=_events(n)+[{'name':'B','kind':'broadcast_copy','source':0}]
        return {'id':f'{family}_n{n}','family':family,'n':n,'rules':[_truth([0],lambda a:0)]+[_truth([0],lambda a:a) for _ in range(1,n)],'supplied_edges':[[0,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':ev}
    raise ValueError(family)

def formula_distances(family,n):
    # returns dict (u,v)->(sup,dep,op), exact closed-form all-n formulas
    def chaind(u,v): return 0 if u==v else (v-u if u<v else None)
    def cycled(u,v): return (v-u)%n
    D={}
    for u in range(n):
        for v in range(n):
            if family=='copy_chain_full': t=chaind(u,v); D[(u,v)]=(t,t,t)
            elif family=='copy_cycle_full': t=cycled(u,v); D[(u,v)]=(t,t,t)
            elif family=='dead_shortcut_chain':
                t=chaind(u,v); sup=1 if (u==0 and v==n-1) else t; D[(u,v)]=(sup,t,t)
            elif family=='hidden_edge_chain':
                t=chaind(u,v); sup=None if (v==n-1 and u<n-1) else t; D[(u,v)]=(sup,t,t)
            elif family=='restricted_access_chain':
                t=chaind(u,v)
                if u==v: o=0
                elif u==0 and v in (0,n-1): o=n-1
                else: o=None
                D[(u,v)]=(t,t,o)
            elif family=='guarded_slice_chain':
                sup=chaind(u,v)
                if u==v: dep=0; op=0
                else:
                    if v<n-1 and u<v: dep=v-u
                    elif u==n-1 and 1<=v<=n-2: dep=1
                    else: dep=None
                    op=None
                D[(u,v)]=(sup,dep,op)
            elif family=='guarded_unrestricted_chain':
                sup=chaind(u,v)
                if u==v: dep=op=0
                else:
                    if v<n-1 and u<v: dep=op=v-u
                    elif u==n-1 and 1<=v<=n-2: dep=op=1
                    else: dep=op=None
                D[(u,v)]=(sup,dep,op)
            elif family=='star_full':
                t=0 if u==v else (1 if (u==0 or v==0) else 2); D[(u,v)]=(t,t,t)
            elif family in ('static_identity','noisy_flip'):
                t=0 if u==v else None; D[(u,v)]=(t,t,t)
            elif family=='broadcast_star':
                if u==v: t=0
                elif u==0: t=1
                else: t=None
                D[(u,v)]=(t,t,t)
            else: raise ValueError(family)
    return D

def symbolic_formula_text():
    return {
      'copy_chain_full':'for n>=2, u<v: d_op=d_dep=d_sup=v-u; u=v:0; u>v: all None (boundary const0)',
      'copy_cycle_full':'for n>=2 all u,v: d_op=d_dep=d_sup=(v-u) mod n',
      'dead_shortcut_chain':'for n>=3 all pairs equal chain distances except (0,n-1): d_sup=1, d_dep=d_op=n-1, linear gap n-2, witness word [1,2,...,n-1]',
      'hidden_edge_chain':'for n>=3 pairs (u,n-1), u<n-1: d_sup=None, d_dep=d_op=n-1-u; others chain equal; n-1 mismatch pairs',
      'restricted_access_chain':'for n>=3 dep=sup chain; op=0 diagonal, (0,n-1)=n-1, all other off-diagonal None; mismatch count n(n-1)/2-1',
      'guarded_slice_chain':'for n>=4 gate=n-1 const0 slice gate=0 blocks all off-diagonal operational influence (op None); supplied chain finite u<v; dependency finite u<v<n-1 (v-u) plus gate->i distance1; witness (0,1): sup=dep=1, op=None',
      'guarded_unrestricted_chain':'for n>=4 same rules no slice: non-gate forward u<v<n-1 dep=op=v-u; gate->v<n-1 dep=op=1; supplied chain u<v including gate targets; mismatch for gate targets/outgoing',
      'star_full':'for n>=2 star distances 0 diag/1 hub-leaf/2 leaf-leaf, all three equal',
      'static_identity':'diagonal0 only all three equal; no off-diagonal influence',
      'noisy_flip':'diagonal0 only all three equal; deterministic flip noise does not add cross-site dependence',
      'broadcast_star':'hub0 const0 leaves copy hub + broadcast event B: diag0, hub->leaf1, leaf->hub None, leaf->leaf None; all three equal',
      'birth_death_stochastic':'m>=1, r>0,q>=0,r+q<=1: if q=0 h_i=1; if r=0 h_i=0; if r=q h_i=(m+1-i)/(m+1); else h_i=(sum_{k=i}^m rho^k)/(sum_{k=0}^m rho^k), rho=r/q; trap reachable iff q>0; 0<h_i<1 iff q>0,r>0',
      'nondeterministic_repair':'for m>=1, damage option can reach dead trap => not guaranteed repair; guaranteed iff no reachable closed trap disjoint target; least fixed-point attractor exact'}

def raw_stage3():
    # exact world grid n=3..6 all families (parallel access etc.)
    world_fams=['copy_chain_full','copy_cycle_full','dead_shortcut_chain','hidden_edge_chain','restricted_access_chain','guarded_slice_chain','guarded_unrestricted_chain','star_full','static_identity','noisy_flip','broadcast_star']
    worlds=[]
    for n in (3,4,5,6):
        for fam in world_fams:
            if fam=='guarded_slice_chain' and n<4: continue
            if fam=='guarded_unrestricted_chain' and n<4: continue
            if fam=='dead_shortcut_chain' and n<3: continue
            if fam=='broadcast_star' and n<3: continue
            w=symbolic_world(n,fam); w['params']={'n':n,'family':fam}; worlds.append(w)
    # stochastic birth-death parameter grid (m≥1, exact rationals)
    bd=[]
    params=[(1,Fraction(1,2),Fraction(1,4)),(1,Fraction(1,3),Fraction(1,3)),(1,Fraction(2,3),Fraction(0)),
            (2,Fraction(1,2),Fraction(1,4)),(2,Fraction(1,3),Fraction(1,6)),(2,Fraction(1,4),Fraction(1,4)),
            (3,Fraction(2,5),Fraction(1,5)),(3,Fraction(1,2),Fraction(1,3)),(4,Fraction(3,4),Fraction(1,8)),
            (5,Fraction(1,5),Fraction(2,5)),(6,Fraction(2,3),Fraction(1,3)),(2,Fraction(0),Fraction(1,4))]
    for i,(m,r,q) in enumerate(params):
        bd.append({'id':f'bd_m{m}_r{r}_q{q}','m':m,'r':str(r),'q':str(q),'s':str(1-r-q)})
    # nondeterministic chain models
    nondet=[]
    for m in range(1,7):
        nondet.append({'id':f'nd_m{m}_both','m':m,'damage_enabled':True,'repair_enabled':True,'damage_cutoff':m})
        nondet.append({'id':f'nd_m{m}_nodamage','m':m,'damage_enabled':False,'repair_enabled':True,'damage_cutoff':m})
        nondet.append({'id':f'nd_m{m}_cutoff1','m':m,'damage_enabled':True,'repair_enabled':True,'damage_cutoff':1})
    # continuous birth-death blinded lab: hypothesis class BD_m(r,q), m public, r,q continuous
    # public observations are exact h-vector; held-out queries include scale-dependent transition probabilities
    bd_cases=[
      {'id':'bd_case_0','m':2,'r':'1/2','q':'1/4'},
      {'id':'bd_case_1','m':2,'r':'1/3','q':'1/6'},
      {'id':'bd_case_2','m':1,'r':'1/3','q':'1/3'},
      {'id':'bd_case_3','m':3,'r':'2/5','q':'1/5'},
    ]
    heldout_families=[
      {'id':'ho_direct_jump_m2','kind':'direct_jump','m':2,'rows':{'1':{'0':'1/4','d':'1/4','1':'1/2'},'2':{'1':'1/2','d':'1/2'}}},
      {'id':'ho_nonrenewal_m2','kind':'nonrenewal','m':2,'rows':{'1':{'0':'2/3','2':'1/6','1':'1/6'},'2':{'1':'1/2','d':'1/4','2':'1/4'}}},
    ]
    heldout_queries=['hitting_probability_vector','repair_prob_from_state1','damage_prob_from_state1','hit_within_2_from_state1']
    return {'schema':'necessary-causal-geometry-stage3-v1','baseline':'89ac7ec5','worlds':worlds,
      'symbolic_formulas':symbolic_formula_text(),'birth_death_models':bd,'nondet_models':nondet,
      'bd_hypothesis_class':{'name':'BD_m(r,q)','domain':'m in Z>=1 declared per case; r>0,q>=0,r+q<=1 continuous rational/real','committed_parameters':['m','r','q'],'version_space_representation':'ratio rho=r/q plus q interval (0,1/(1+rho)]'},
      'bd_in_class_cases':bd_cases,'bd_heldout_families':heldout_families,'bd_heldout_queries':heldout_queries}
