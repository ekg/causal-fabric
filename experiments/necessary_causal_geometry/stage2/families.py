"""Parametric family generator for Necessary Causal Geometry Stage 2."""
from __future__ import annotations

def _truth(inputs,fn):
    k=len(inputs); tab=[]
    for m in range(1<<k):
        vals=[(m>>p)&1 for p in range(k)]
        tab.append(1 if fn(*vals) else 0)
    return {'inputs':list(inputs),'table':tab}
def _all(n): return list(range(1<<n))
def _events(n,extra=None):
    ev=[{'name':str(i),'kind':'local','site':i} for i in range(n)]
    if extra: ev+=extra
    return ev
def _world(wid,fam,n,rules,edges,V,initial=0,intervention=None,read=None,base_filter=None,events=None,traits=None,params=None):
    if intervention is None: intervention=list(range(n))
    if read is None: read=list(range(n))
    return {'id':wid,'family':fam,'n':n,'rules':rules,'supplied_edges':edges,
      'viable_states':V,'initial':initial,'intervention_sites':sorted(intervention),'read_sites':sorted(read),
      'base_state_filter':base_filter,'events':events or _events(n),
      'traits':traits or {},'params':params or {}}

def chain_rules(n):
    return [_truth([0],lambda a:0)]+[_truth([i-1],lambda a:a) for i in range(1,n)]
def cycle_rules(n):
    return [_truth([(i-1)%n],lambda a:a) for i in range(n)]
def star_or_rules(n):
    return [_truth(list(range(1,n)),lambda *xs: 1 if any(xs) else 0)]+[_truth([0],lambda a:a) for _ in range(1,n)]

def generate_world(params):
    mode=params['structure']; n=params['n']; rules_p=params.get('rule_mode',mode)
    edges=params.get('edges'); V=params.get('viable_states'); init=params.get('initial',0)
    inter=params.get('intervention_sites'); read=params.get('read_sites'); filt=params.get('base_state_filter')
    events=params.get('events'); traits=params.get('traits',{})
    if rules_p=='copy_chain':
        rules=chain_rules(n); def_edges=[[i-1,i] for i in range(1,n)]
    elif rules_p=='copy_cycle':
        rules=cycle_rules(n); def_edges=[[(i-1)%n,i] for i in range(n)]
    elif rules_p=='star_or':
        rules=star_or_rules(n); def_edges=[[0,i] for i in range(1,n)]+[[i,0] for i in range(1,n)]
    elif rules_p=='guarded_chain':
        g=params['gate_site']; rules=[_truth([0],lambda a:a)]
        for i in range(1,n):
            if i==g: rules.append(_truth([g],lambda a:0))
            else: rules.append(_truth([i-1,g,i],lambda pred,gate,selfv: pred if gate else selfv))
        def_edges=[[i-1,i] for i in range(1,n)]
    elif rules_p=='xornb':
        rules=[_truth([(i-1)%n,(i+1)%n],lambda a,b:a^b) for i in range(n)]; def_edges=[[i,(i+1)%n] for i in range(n)]+[[i,(i-1)%n] for i in range(n)]
    elif rules_p=='star_oneway':
        rules=[_truth([0],lambda a:0)]+[_truth([0],lambda a:a) for _ in range(1,n)]; def_edges=[[0,i] for i in range(1,n)]
    elif rules_p=='identity':
        rules=[_truth([i],lambda a:a) for i in range(n)]; def_edges=[]
    elif rules_p=='noisy_not':
        rules=[_truth([i],lambda a:1-a) for i in range(n)]; def_edges=[]
    else: raise ValueError(rules_p)
    if edges is None: edges=def_edges
    if V is None: V=_all(n)
    if events is None: events=_events(n)
    if params.get('broadcast'):
        events=_events(n,[{'name':'B','kind':'broadcast_copy','source':0}])
    return _world(params['id'],params['family'],n,rules,edges,V,init,inter,read,filt,events,traits,params)

def stochastic_repair_model(params):
    # 4-state exact rational damage/repair chain: 0 healthy target,1 damaged,2 severe,3 dead trap
    p=params['p_repair']; q=params['p_noise']; p2=params.get('p2_repair',p)
    # rows sum 1:
    rows={
      '0':{'0':'1'},
      '1':{'0':p,'1':params['stay1'],'2':q},
      '2':{'1':p2,'2':params['stay2'],'3':params.get('q2','0')},
      '3':{'3':'1'}}
    return {'id':params['id'],'params':dict(params),'states':4,'target':[0],'start':1,'rows':rows}

def raw_stage2():
    worlds=[]; params_list=[]
    def addp(p):
        params_list.append(p); worlds.append(generate_world(p))
    # positive equality family: copy chain / cycle all sites accessible, no slice
    for n in (3,4,5):
        addp({'id':f'chain_full_n{n}','family':'copy_chain_full','structure':'chain','n':n,'rule_mode':'copy_chain','edges':[[i-1,i] for i in range(1,n)],
              'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,
              'noise':'none','damage':'none','repair':'none','control':'local',
              'theorem_claim':'op=dependency=supplied chain distance'})
        addp({'id':f'cycle_full_n{n}','family':'copy_cycle_full','structure':'cycle','n':n,'rule_mode':'copy_cycle','edges':[[(i-1)%n,i] for i in range(n)],
              'intervention_sites':list(range(n)),'read_sites':list(range(n)),'base_state_filter':None,
              'noise':'none','damage':'none','repair':'none','control':'local',
              'theorem_claim':'op=dependency=supplied directed cycle distance'})
    # obstructions
    for n in (3,4,5):
        addp({'id':f'hidden_edge_n{n}','family':'hidden_dependency','structure':'chain','n':n,'rule_mode':'copy_chain',
              'edges':[[i-1,i] for i in range(1,n-1)],'intervention_sites':list(range(n)),'read_sites':list(range(n)),
              'base_state_filter':None,'noise':'none','damage':'none','repair':'none','control':'local'})
        addp({'id':f'dead_shortcut_n{n}','family':'dead_supplied_shortcut','structure':'chain','n':n,'rule_mode':'copy_chain',
              'edges':[[i-1,i] for i in range(1,n)]+[[0,n-1]],'intervention_sites':list(range(n)),'read_sites':list(range(n)),
              'base_state_filter':None,'noise':'none','damage':'none','repair':'none','control':'local'})
        addp({'id':f'restricted_access_n{n}','family':'restricted_access','structure':'chain','n':n,'rule_mode':'copy_chain',
              'edges':[[i-1,i] for i in range(1,n)],'intervention_sites':[0],'read_sites':[0,n-1],
              'base_state_filter':None,'noise':'none','damage':'none','repair':'none','control':'local'})
    # activation/state dependence guarded chain with gate site const0; slice gate=0 vs unrestricted
    for n in (4,5):
        g=n-1
        addp({'id':f'guarded_slice_n{n}','family':'guarded_state_dependence','structure':'chain','n':n,'rule_mode':'guarded_chain','gate_site':g,
              'edges':[[i-1,i] for i in range(1,n)],'intervention_sites':list(range(n)),'read_sites':list(range(n)),
              'base_state_filter':{'site':g,'value':0},'noise':'none','damage':'none','repair':'none','control':'local'})
    addp({'id':'guarded_unrestricted_n4','family':'guarded_state_dependence','structure':'chain','n':4,'rule_mode':'guarded_chain','gate_site':3,
          'edges':[[0,1],[1,2],[2,3]],'intervention_sites':[0,1,2,3],'read_sites':[0,1,2,3],
          'base_state_filter':None,'noise':'none','damage':'none','repair':'none','control':'local'})
    # controls central/broadcast/static/noisy
    for n in (4,5):
        addp({'id':f'star_full_n{n}','family':'centralized_star','structure':'star','n':n,'rule_mode':'star_or',
              'edges':[[0,i] for i in range(1,n)]+[[i,0] for i in range(1,n)],'intervention_sites':list(range(n)),'read_sites':list(range(n)),
              'base_state_filter':None,'noise':'none','damage':'none','repair':'none','control':'centralized'})
    addp({'id':'broadcast_star_n4','family':'global_broadcast_control','structure':'star','n':4,'rule_mode':'guarded_chain','gate_site':3,
          'edges':[[0,1],[0,2],[0,3]],'intervention_sites':[0,1,2,3],'read_sites':[0,1,2,3],'base_state_filter':{'site':3,'value':0},
          'events':_events(4,[{'name':'B','kind':'broadcast_copy','source':0}]),'noise':'none','damage':'none','repair':'none','control':'global_broadcast'})
    addp({'id':'static_identity_n3','family':'static_control','structure':'none','n':3,'rule_mode':'identity','edges':[],
          'intervention_sites':[0,1,2],'read_sites':[0,1,2],'base_state_filter':None,'viable_states':[0],
          'noise':'none','damage':'none','repair':'none','control':'local'})
    addp({'id':'noisy_flip_n3','family':'noisy_control','structure':'none','n':3,'rule_mode':'noisy_not','edges':[],
          'intervention_sites':[0,1,2],'read_sites':[0,1,2],'base_state_filter':None,'viable_states':[0],
          'noise':'deterministic_flip_event','damage':'single_bit','repair':'single_event_toggle','control':'local'})
    # stochastic damage/repair exact Fraction models
    stoch=[
      stochastic_repair_model({'id':'sto_repair_p1_2','n_states':4,'p_repair':'1/2','p_noise':'1/4','stay1':'1/4','p2_repair':'1/2','stay2':'1/4','q2':'1/4'}),
      stochastic_repair_model({'id':'sto_repair_p2_3','n_states':4,'p_repair':'2/3','p_noise':'1/6','stay1':'1/6','p2_repair':'1/2','stay2':'1/4','q2':'1/4'}),
      stochastic_repair_model({'id':'sto_repair_p1','n_states':4,'p_repair':'1','p_noise':'0','stay1':'0','p2_repair':'1','stay2':'0','q2':'0'}),
    ]
    n=4
    allowed=[]; held=[]
    for init in [0]:
        for u in range(n):
            for b in (0,1):
                for word in ([],['0']):
                    for v in range(n): allowed.append([init,u,b,list(word),v])
    for init in [0,2,5]:
        for u in range(n):
            for word in ([str(i),str(j)] for i in range(n) for j in range(n)):
                for v in range(n): held.append([init,u,1,list(word),v])
    # H2 public candidate world ids (n=4)
    H_ids=['chain_full_n4','cycle_full_n4','hidden_edge_n4','dead_shortcut_n4','guarded_slice_n4','star_full_n4','restricted_access_n4','static_identity_n3']
    # candidate class must share query interface n=4; drop n=3 static from H; use H n=4 only
    H_ids=[x for x in H_ids if x.endswith('_n4')]
    # add a clean copy n=4 (no shortcut/supplied chain) as supplied-indistinguishable mate of dead_shortcut_n4
    addp({'id':'clean_chain_n4','family':'copy_chain_full','structure':'chain','n':4,'rule_mode':'copy_chain','edges':[[0,1],[1,2],[2,3]],
          'intervention_sites':[0,1,2,3],'read_sites':[0,1,2,3],'base_state_filter':None,'noise':'none','damage':'none','repair':'none','control':'local'})
    H_ids.append('clean_chain_n4')
    addp({'id':'dead_cycle_n4','family':'dead_supplied_shortcut','structure':'cycle','n':4,'rule_mode':'copy_cycle','edges':[[3,0],[0,1],[1,2],[2,3],[0,3]],'intervention_sites':[0,1,2,3],'read_sites':[0,1,2,3],'base_state_filter':None,'noise':'none','damage':'none','repair':'none','control':'local'})
    H_ids.append('dead_cycle_n4')
    # held-out parametric families generated after commitment (n=4 worlds not in H): xor cycle, majority cycle, star one-way, identity noisy
    heldout_params=[
      {'id':'ho_xor_cycle_n4','family':'heldout_ring_xor','structure':'cycle','n':4,'rule_mode':'xornb','edges':[[i,(i+1)%4] for i in range(4)]+[[i,(i-1)%4] for i in range(4)],'intervention_sites':[0,1,2,3],'read_sites':[0,1,2,3],'base_state_filter':None,'noise':'none','damage':'none','repair':'none','control':'local'},
      {'id':'ho_star_oneway_n4','family':'heldout_star_oneway','structure':'star','n':4,'rule_mode':'star_or','edges':[[0,1],[0,2],[0,3]],'intervention_sites':[0,1,2,3],'read_sites':[0,1,2,3],'base_state_filter':None,'noise':'none','damage':'none','repair':'none','control':'centralized'},
    ]
    # generator support for xornb/star_oneway modes
    classes={
      'chain_full_n4':'copy_chain_full','clean_chain_n4':'copy_chain_full','cycle_full_n4':'copy_cycle_full',
      'hidden_edge_n4':'hidden_dependency','dead_shortcut_n4':'dead_supplied_shortcut',
      'guarded_slice_n4':'guarded_state_dependence','star_full_n4':'centralized_star','restricted_access_n4':'restricted_access','clean_chain_n4':'copy_chain_full','dead_cycle_n4':'dead_supplied_shortcut'}
    return {'schema':'necessary-causal-geometry-stage2-v1','baseline':'771167a4','worlds':worlds,'params':params_list,
      'stochastic_repair_models':stoch,'allowed_queries':allowed,'heldout_queries':held,
      'H_ids':H_ids,'world_class':classes,'heldout_params':heldout_params,
      'case_order':H_ids+[p['id'] for p in heldout_params],
      'heldout_class':{'ho_xor_cycle_n4':'heldout_ring_xor','ho_star_oneway_n4':'heldout_star_oneway'},
      'in_class_case_count':len(H_ids),'heldout_family_case_count':len(heldout_params),
      'commitment_note':'observer candidate class committed before heldout parametric families generated'}

if __name__=='__main__':
    import json
    print(json.dumps(raw_stage2(),sort_keys=True)[:200])
