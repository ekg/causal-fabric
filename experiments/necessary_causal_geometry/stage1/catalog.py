"""Raw definitions for Necessary Causal Geometry Stage 1."""
from __future__ import annotations

def _truth(inputs, fn):
    k=len(inputs); tab=[]
    for m in range(1<<k):
        vals=[(m>>p)&1 for p in range(k)]
        tab.append(1 if fn(*vals) else 0)
    return {'inputs':list(inputs),'table':tab}

def _ring_edges(n):
    e=set()
    for i in range(n):
        e.add((i,(i+1)%n)); e.add(((i+1)%n,i))
    return sorted([list(x) for x in e])

def _ring_pred_edges(n):
    return [[(i-1)%n,i] for i in range(n)]

def _all_states(n): return list(range(1<<n))

def _world(wid,family,n,rules,edges,viable,initial=0,events=None,description=''):
    if events is None:
        events=[{'name':str(i),'kind':'local','site':i} for i in range(n)]
    return {'id':wid,'family':family,'n':n,'rules':rules,'supplied_edges':edges,
            'viable_states':viable,'initial':initial,'events':events,'description':description}

def raw_stage1():
    w=[]
    # Candidate hypothesis family H: nine n=4 local-event worlds.
    w.append(_world('h01_ring_xor_c4','ring_local',4,
        [_truth([(i-1)%4,(i+1)%4],lambda a,b:a^b) for i in range(4)],
        _ring_edges(4),_all_states(4),1,description='Local XOR ring C4; operational cycle geometry'))
    w.append(_world('h03_ring_majority_c4','ring_local',4,
        [_truth([i,(i-1)%4,(i+1)%4],lambda s,a,b:1 if s+a+b>=2 else 0) for i in range(4)],
        _ring_edges(4),_all_states(4),1,description='Local majority ring C4; transient organisation'))
    w.append(_world('h04_star_or_c4','low_diameter_star',4,
        [_truth([1,2,3],lambda a,b,c:a|b|c)]+[_truth([0],lambda a:a) for _ in range(3)],
        [[0,1],[1,0],[0,2],[2,0],[0,3],[3,0]],_all_states(4),1,
        description='Star hub OR leaves copying hub; low-diameter non-geometric'))
    w.append(_world('h05_star_oneway_c4','low_diameter_star',4,
        [_truth([0],lambda a:0)]+[_truth([0],lambda a:a) for _ in range(3)],
        [[0,1],[0,2],[0,3]],_all_states(4),1,
        description='One-way star hub const0 leaves copy; low-diameter control'))
    w.append(_world('h06_dead_shortcut_c4','dead_edge_shortcut',4,
        [_truth([(i-1)%4],lambda a:a) for i in range(4)],
        _ring_pred_edges(4)+[[0,3]],_all_states(4),1,
        description='Forward copy cycle with supplied dead shortcut edge 0->3 ignored by rule3'))
    w.append(_world('h07_no_shortcut_c4','directed_cycle',4,
        [_truth([(i-1)%4],lambda a:a) for i in range(4)],
        _ring_pred_edges(4),_all_states(4),1,
        description='Forward copy directed cycle without supplied shortcut'))
    w.append(_world('h08_static_identity_c4','static_control',4,
        [_truth([i],lambda a:a) for i in range(4)],
        _ring_edges(4),[0],0,description='Static identity world V={0}; persistent but non-generative'))
    w.append(_world('h09_noisy_flip_c4','noisy_control',4,
        [_truth([i],lambda a:1-a) for i in range(4)],
        _ring_edges(4),[0],0,description='Noisy NOT-self world V={0}; nonpersistent but repairable'))
    w.append(_world('h10_centralized_const_c4','centralized_control',4,
        [_truth([0],lambda a:0)]+[_truth([0],lambda a:a) for _ in range(3)],
        [[0,1],[0,2],[0,3]],[0],0,
        description='Centralized hub const0 leaves copy; no local ring geometry'))
    # Three unseen n=4 worlds/families excluded from the public candidate class.
    w.append(_world('u01_ring_xnor_c4','unseen_ring_xnor',4,
        [_truth([(i-1)%4,(i+1)%4],lambda a,b:1-(a^b)) for i in range(4)],
        _ring_edges(4),_all_states(4),1,description='Unseen n=4 ring XNOR family'))
    w.append(_world('u02_complete_or_c4','unseen_dense_or',4,
        [_truth([j for j in range(4) if j!=i],lambda a,b,c:a|b|c) for i in range(4)],
        _ring_edges(4)+[[0,2],[2,0],[1,3],[3,1]],_all_states(4),1,description='Unseen n=4 dense OR family'))
    w.append(_world('u03_chain_and_c4','unseen_chain',4,
        [_truth([0],lambda a:0)]+[_truth([i-1],lambda a:a) for i in range(1,4)],
        [[0,1],[1,2],[2,3]],_all_states(4),1,description='Unseen n=4 directed chain const/copy family'))
    # Larger controls, not in the blinded n=4 candidate class.
    w.append(_world('c01_ring_xor_c5','ring_local_control',5,
        [_truth([(i-1)%5,(i+1)%5],lambda a,b:a^b) for i in range(5)],
        _ring_edges(5),_all_states(5),1,description='Local XOR ring C5 control'))
    w.append(_world('c02_star_or_c5','low_diameter_control',5,
        [_truth([1,2,3,4],lambda a,b,c,d:a|b|c|d)]+[_truth([0],lambda a:a) for _ in range(4)],
        [[0,i] for i in range(1,5)]+[[i,0] for i in range(1,5)],_all_states(5),1,
        description='Star OR hub C5 low-diameter non-geometric control'))
    bev=[{'name':str(i),'kind':'local','site':i} for i in range(4)]+[{'name':'B','kind':'broadcast_copy','source':0}]
    w.append(_world('c03_broadcast_c4','global_broadcast_control',4,
        [_truth([0],lambda a:0)]+[_truth([0],lambda a:a) for _ in range(3)],
        [[0,1],[0,2],[0,3]],[0],0,events=bev,
        description='Explicit broadcast event B copies hub bit to all sites'))
    n=4
    allowed=[]
    for init in [0]:
        for u in range(n):
            for b in (0,1):
                for word in ([],['0']):
                    for v in range(n):
                        allowed.append([init,u,b,list(word),v])
    heldout=[]
    for init in [0,2,5]:
        for u in range(n):
            for word in ([str(i),str(j)] for i in range(n) for j in range(n)):
                for v in range(n):
                    heldout.append([init,u,1,list(word),v])
    classes={
      'h01_ring_xor_c4':'ring_local','h03_ring_majority_c4':'ring_local',
      'h04_star_or_c4':'low_diameter_star','h05_star_oneway_c4':'low_diameter_star',
      'h06_dead_shortcut_c4':'dead_edge_shortcut','h07_no_shortcut_c4':'directed_cycle',
      'h08_static_identity_c4':'static_control','h09_noisy_flip_c4':'noisy_control',
      'h10_centralized_const_c4':'centralized_control'}
    unseen_classes={'u01_ring_xnor_c4':'unseen_ring_xnor','u02_complete_or_c4':'unseen_dense_or','u03_chain_and_c4':'unseen_chain'}
    all_classes={**classes,**unseen_classes}
    hyp_ids=list(classes.keys()); unseen_ids=list(unseen_classes.keys())
    case_order=hyp_ids+unseen_ids
    return {'schema':'necessary-causal-geometry-stage1-v2','baseline':'17227950',
      'n_hypothesis_states':4,'hypothesis_ids':hyp_ids,'unseen_ids':unseen_ids,
      'world_class':all_classes,'worlds':w,'allowed_queries':allowed,'heldout_queries':heldout,
      'blinded_cases':[f'case_{i}' for i in range(len(case_order))],
      'in_class_case_count':len(hyp_ids),'unseen_case_count':len(unseen_ids),
      'case_order':case_order,
      'controls':['c01_ring_xor_c5','c02_star_or_c5','c03_broadcast_c4'],
      'allowed_depth_cap':1,'heldout_depth_cap':2,
      'prior_checker_allowed_note':'fresh program prefix experiments/necessary_causal_geometry/'}
