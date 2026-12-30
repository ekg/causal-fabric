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

def symbolic_world(n,family='copy_chain_full',*,supplied_edges=None,intervention_sites=None,read_sites=None,base_state_filter='default',noise_mask=0,damage_mask=0,repair_mask=0,repair_policy='clear',control=None,gate_site=None,**extra):
    if family=='copy_chain_full':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    elif family=='copy_cycle_full':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_cycle_rules(n),'supplied_edges':_ring_pred_edges(n),
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    elif family=='dead_shortcut_chain':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)]+[[0,n-1]],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    elif family=='hidden_edge_chain':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n-1)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    elif family=='restricted_access_chain':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':[0],'read_sites':[0,n-1],'base_state_filter':None,'events':_events(n)}
    elif family=='guarded_slice_chain':
        g=n-1 if gate_site is None else gate_site
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_guarded_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':{'site':g,'value':0},'events':_events(n)}
    elif family=='guarded_unrestricted_chain':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_guarded_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    elif family=='star_full':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_star_rules(n),'supplied_edges':[[0,i] for i in range(1,n)]+[[i,0] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    elif family=='static_identity':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':[_truth([i],lambda a:a) for i in range(n)],'supplied_edges':[],
          'viable_states':[0],'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    elif family=='noisy_flip':
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':[_truth([i],lambda a:1-a) for i in range(n)],'supplied_edges':[],
          'viable_states':[0],'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':_events(n)}
    elif family=='broadcast_star':
        ev=_events(n)+[{'name':'B','kind':'broadcast_copy','source':0}]
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':[_truth([0],lambda a:0)]+[_truth([0],lambda a:a) for _ in range(1,n)],'supplied_edges':[[0,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':ev}
    elif family=='damage_repair_chain':
        dm=damage_mask or (1<<(n-1)); rm=repair_mask or dm
        ev=_events(n)
        if noise_mask: ev.append({'name':'N','kind':'flip_mask','mask':noise_mask})
        if repair_policy not in ('clear','set'): raise ValueError('repair_policy must be clear or set')
        if dm: ev.append({'name':'D','kind':'flip_mask','mask':dm})
        if rm: ev.append({'name':'R','kind':'clear_mask' if repair_policy=='clear' else 'set_mask','mask':rm})
        w={'id':f'{family}_n{n}','family':family,'n':n,'rules':_chain_rules(n),'supplied_edges':[[i-1,i] for i in range(1,n)],
          'viable_states':_all(n),'initial':0,'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,'events':ev,
          'traits':{'noise_mask':noise_mask,'damage_mask':dm,'repair_mask':rm,'repair_policy':repair_policy}}
    else: raise ValueError(family)
    if control=='static':
        w['rules']=[_truth([i],lambda a:a) for i in range(n)]; w['viable_states']=[w.get('initial',0)]; w['events']=[e for e in w['events'] if e['kind']=='local']
    if control=='centralized' and n>=2:
        w['rules']=_star_rules(n); w['supplied_edges']=[[0,i] for i in range(1,n)]+[[i,0] for i in range(1,n)]
    if supplied_edges is not None: w['supplied_edges']=[list(e) for e in supplied_edges]
    if intervention_sites is not None: w['intervention_sites']=list(intervention_sites)
    if read_sites is not None: w['read_sites']=list(read_sites)
    if base_state_filter!='default': w['base_state_filter']=base_state_filter
    if control=='broadcast' and not any(e['kind']=='broadcast_copy' for e in w['events']):
        w['events']=w['events']+[{'name':'B','kind':'broadcast_copy','source':0}]
    if family!='damage_repair_chain':
        if repair_policy not in ('clear','set'): raise ValueError('repair_policy must be clear or set')
        em={e['name']:e for e in w['events']}
        if noise_mask and 'N' not in em: w['events'].append({'name':'N','kind':'flip_mask','mask':noise_mask})
        if damage_mask and 'D' not in em: w['events'].append({'name':'D','kind':'flip_mask','mask':damage_mask})
        if repair_mask and 'R' not in em: w['events'].append({'name':'R','kind':'clear_mask' if repair_policy=='clear' else 'set_mask','mask':repair_mask})
        if noise_mask or damage_mask or repair_mask:
            w['traits']={'noise_mask':noise_mask,'damage_mask':damage_mask,'repair_mask':repair_mask,'repair_policy':repair_policy}
    w['control']=control or ('centralized' if family=='star_full' else ('global_broadcast' if family=='broadcast_star' else ('static' if family=='static_identity' else 'local')))
    w['params']={'n':n,'family':family,'structure':family,'supplied_edges':w['supplied_edges'],
      'intervention_sites':w['intervention_sites'],'read_sites':w['read_sites'],'base_state_filter':w['base_state_filter'],
      'noise_mask':noise_mask,'damage_mask':damage_mask,'repair_mask':repair_mask,'repair_policy':repair_policy,'control':w['control'],'gate_site':gate_site}
    return w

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
            elif family=='damage_repair_chain':
                t=chaind(u,v); D[(u,v)]=(t,t,t)
            elif family in ('__never__',):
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
      'nondeterministic_repair':'for m>=1, damage option can reach dead trap => not guaranteed repair; guaranteed iff no reachable closed trap disjoint target; least fixed-point attractor exact',
      'distance_coincidence_necessary_sufficient':'For declared structured parametric class: all-pair equality d_op=d_dep=d_sup iff supplied shortest-distance matrix equals essential dependency matrix, access covers all finite-dependency ordered pairs and fixed-filter sites do not block intervention, no filtered dependency-bearing rule becomes self-only under the base filter, and added noise/damage/repair/broadcast events introduce no dependency outside the essential graph (fixed-mask flip/clear/set safe; broadcast source live iff intervention at unfiltered source or dependency path from unfiltered accessible u to source; live broadcast requires source direct essential dependency distance1 to every other site, otherwise shortcut witness; filtered/unreachable source broadcast carries no pair difference and is safe). Proof: cone lower bound for local rules+coordinatewise masks gives d_dep<=d_op; template induction/word constructions give d_op<=d_dep for all declared families; each failed condition yields exact pair witness. All-n proof in report.'}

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
    params=[(1,Fraction(0),Fraction(1,4)),(1,Fraction(1,2),Fraction(1,4)),(1,Fraction(1,3),Fraction(1,3)),(1,Fraction(2,3),Fraction(0)),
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
      {'id':'bd_case_2','m':2,'r':'1/3','q':'1/3'},
      {'id':'bd_case_3','m':2,'r':'2/3','q':'1/6'},
      {'id':'bd_case_4','m':2,'r':'1/2','q':'0'},
      {'id':'bd_case_5','m':3,'r':'1/2','q':'1/4'},
      {'id':'bd_case_6','m':1,'r':'1/2','q':'1/4'},
      {'id':'bd_case_7','m':1,'r':'1/2','q':'1/2'},
      {'id':'bd_case_8','m':2,'r':'1/2','q':'1/2'},
      {'id':'bd_case_9','m':1,'r':'1','q':'0'},
    ]
    heldout_families=[
      {'id':'ho_direct_jump_m2','kind':'direct_jump','m':2,'rows':{'1':{'0':'1/4','d':'1/4','1':'1/2'},'2':{'1':'1/2','d':'1/2'}}},
      {'id':'ho_direct_repair_m2','kind':'direct_repair','m':2,'rows':{'1':{'0':'1/2','2':'1/4','1':'1/4'},'2':{'0':'1/2','d':'1/4','2':'1/4'}}},
      {'id':'ho_valid_support_nonbd_leave_m2','kind':'valid_support_nonbd_leave','m':2,'rows':{'1':{'0':'1/4','2':'1/2','1':'1/4'},'2':{'1':'1/2','d':'1/4','2':'1/4'}}},
      {'id':'ho_valid_support_nonbd_rate_m2','kind':'valid_support_nonbd_rate','m':2,'rows':{'1':{'0':'1/4','2':'1/2','1':'1/4'},'2':{'1':'1/8','d':'1/4','2':'5/8'}}},
    ]
    heldout_queries=['full_hitting_vector','repair_prob_from_state1','damage_prob_from_state1','hit_within_2_from_state1']
    pvars=[
      {'id':'param_chain_missing_edge_n5','n':5,'family':'copy_chain_full','supplied_edges':[[0,1],[1,2],[2,3]],'intervention_sites':[0,1,2,3,4],'read_sites':[0,1,2,3,4],'base_state_filter':None},
      {'id':'param_chain_dead_shortcut_n7','n':7,'family':'dead_shortcut_chain','supplied_edges':[[i-1,i] for i in range(1,7)]+[[0,6]],'intervention_sites':[0,1,2,3,4,5,6],'read_sites':[0,1,2,3,4,5,6],'base_state_filter':None},
      {'id':'param_chain_restricted_access_n6','n':6,'family':'copy_chain_full','supplied_edges':[[i-1,i] for i in range(1,6)],'intervention_sites':[0],'read_sites':[0,5],'base_state_filter':None},
      {'id':'param_guarded_block_override_n5','n':5,'family':'guarded_unrestricted_chain','supplied_edges':[[0,1],[1,2],[2,3],[4,1],[4,2],[4,3]],'intervention_sites':[0,1,2,3,4],'read_sites':[0,1,2,3,4],'base_state_filter':{'site':4,'value':0}},
      {'id':'param_damage_noise_repair_n6','n':6,'family':'damage_repair_chain','supplied_edges':[[i-1,i] for i in range(1,6)],'intervention_sites':[0,1,2,3,4,5],'read_sites':[0,1,2,3,4,5],'base_state_filter':None,'noise_mask':4,'damage_mask':32,'repair_mask':32,'repair_policy':'clear'},
      {'id':'param_broadcast_control_n5','n':5,'family':'broadcast_star','supplied_edges':[[0,i] for i in range(1,5)],'intervention_sites':[0,1,2,3,4],'read_sites':[0,1,2,3,4],'base_state_filter':None,'control':'broadcast'},
      {'id':'param_static_control_n5','n':5,'family':'static_identity','supplied_edges':[],'intervention_sites':[0,1,2,3,4],'read_sites':[0,1,2,3,4],'base_state_filter':None,'control':'static'},
      {'id':'param_chain_broadcast_control_n3','n':3,'family':'copy_chain_full','supplied_edges':[[0,1],[1,2]],'intervention_sites':[0,1,2],'read_sites':[0,1,2],'base_state_filter':None,'control':'broadcast'},
      {'id':'param_noisy_broadcast_restricted_n3','n':3,'family':'noisy_flip','supplied_edges':[],'intervention_sites':[1],'read_sites':[0,1,2],'base_state_filter':None,'damage_mask':1,'repair_mask':6,'control':'broadcast'},
      {'id':'param_guarded_active_override_n5','n':5,'family':'guarded_unrestricted_chain','supplied_edges':[[0,1],[1,2],[2,3],[4,1],[4,2],[4,3]],'intervention_sites':[0,1,2,3,4],'read_sites':[0,1,2,3,4],'base_state_filter':{'site':4,'value':1}},
      {'id':'param_damage_repair_set_policy_n5','n':5,'family':'damage_repair_chain','supplied_edges':[[i-1,i] for i in range(1,5)],'intervention_sites':[0,1,2,3,4],'read_sites':[0,1,2,3,4],'base_state_filter':None,'noise_mask':4,'damage_mask':16,'repair_mask':16,'repair_policy':'set'},
      {'id':'param_static_broadcast_filtered_source_n3','n':3,'family':'static_identity','supplied_edges':[],'intervention_sites':[0,1,2],'read_sites':[0,1,2],'base_state_filter':{'site':0,'value':0},'control':'broadcast'},
    ]
    pworlds=[]
    for pv in pvars:
        kw={k:v for k,v in pv.items() if k not in ('id','n','family')}
        w=symbolic_world(pv['n'],pv['family'],**kw); w['id']=pv['id']; w['family']=pv['family']
        # keep explicit params but mark id
        pworlds.append(w)
    return {'schema':'necessary-causal-geometry-stage3-v1','baseline':'89ac7ec5','worlds':worlds,'parameter_variants':pworlds,
      'symbolic_formulas':symbolic_formula_text(),'birth_death_models':bd,'nondet_models':nondet,
      'bd_hypothesis_class':{'name':'BD_m(r,q)','domain':'m in Z>=1 declared per case; r>0,q>=0,r+q<=1 continuous rational/real','committed_parameters':['m','r','q'],'version_space_representation':'ratio rho=r/q plus q interval (0,1/(1+rho)); support self loop presence distinguishes open continuum interval from s=0 singleton scale; public record includes m,h1,support_edges,conditional_leave_constant,leave_rate_ratio_uniform'},
      'bd_in_class_cases':bd_cases,'bd_heldout_families':heldout_families,'bd_heldout_queries':heldout_queries}
