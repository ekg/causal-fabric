"""Stage-2 adaptive adversary: unseen n=2..5 cases and explicit no-bounded-query pair."""
from __future__ import annotations
import json,random,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parents[3]))
from experiments.sustained_organization.stage1.stage2 import adaptive_generator as ag, adaptive_evaluator as ae

def build_adversarial():
    rng=random.Random(202702); pub=[]; hid={}
    for i in range(8):
        n=[2,3,4,5][i%4]
        delta=[[rng.randrange(n) for _ in range(2)] for _ in range(n)]
        out=[rng.randrange(2) for _ in range(n)]
        p,h=ag.make_case(f'unseen_{i:02d}',delta,out); pub.append(p); hid[p['case_id']]=h
    # generalized pair n=4 vs n=5: identical reachable behavior forever; n5 adds unreachable absorbing state
    delta4=[[1,1],[2,2],[3,3],[0,0]]; out4=[0,1,0,1]
    delta5=[[1,1],[2,2],[3,3],[0,0],[4,4]]; out5=[0,1,0,1,0]
    p4,h4=ag.make_case('pair45_a',delta4,out4); p5,h5=ag.make_case('pair45_b',delta5,out5)
    pub += [p4,p5]; hid['pair45_a']=h4; hid['pair45_b']=h5
    # n=2 vs n=3 generalized stage-1 pair
    p2,h2=ag.make_case('pair23_a',[[1,1],[0,0]],[0,1]); p3,h3=ag.make_case('pair23_b',[[1,1],[0,0],[2,2]],[0,1,0])
    pub += [p2,p3]; hid['pair23_a']=h2; hid['pair23_b']=h3
    return {'corpus_version':'sustained-org-adaptive-adv-v1','cases':pub},{'corpus_version':'sustained-org-adaptive-adv-v1','cases':hid}

def unreachable_states(delta,start=0):
    n=len(delta); seen={start}; st=[start]
    while st:
        u=st.pop()
        for a in range(2):
            v=delta[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return sorted(set(range(n))-seen)

def run_and_eval():
    pub,hid=build_adversarial(); base=HERE/'data'
    (base/'adaptive_adv_public.json').write_text(json.dumps(pub,indent=2,sort_keys=True)+'\n')
    (base/'adaptive_adv_hidden.json').write_text(json.dumps(hid,indent=2,sort_keys=True)+'\n')
    out={'cases':len(pub['cases']),'modes':{},'pair_certificates':{}}
    for mode,budget in (('passive',0),('active',3)):
        preds,trans=ae.run_observer(base/'adaptive_adv_public.json',hid,mode,budget)
        ev=ae.evaluate(pub,hid,preds,trans,mode,budget)
        bp=base/f'adaptive_adv_{mode}_predictions.json'; bp.write_text(json.dumps({'predictions':preds},indent=2,sort_keys=True)+'\n')
        bt=base/f'adaptive_adv_{mode}_transcript.json'; bt.write_text(json.dumps({'transcript':trans},indent=2,sort_keys=True)+'\n')
        out['modes'][mode]={'evaluation':ev,'transcript':trans,'predictions_path':bp.name,'transcript_path':bt.name}
    # certify pair45: same behavior on reachable states, unreachable absorbing state gives different terminal SCC class
    a,b=hid['cases']['pair45_a'],hid['cases']['pair45_b']
    same_on_reach=all(a['delta'][s]==b['delta'][s] and a['output'][s]==b['output'][s] for s in range(4))
    unreach=unreachable_states(b['delta'],0)
    class_diff=a['hidden_repair_class']!=b['hidden_repair_class']
    same_queries=a['query_outputs']==b['query_outputs'] and a['full_traces_up_to_4']==b['full_traces_up_to_4']
    out['pair_certificates']['pair45']={'same_behavior_on_reachable':same_on_reach,'unreachable_states_b':unreach,
       'same_full_traces_up_to_4':same_queries,'hidden_classes':[a['hidden_repair_class'],b['hidden_repair_class']],
       'different_hidden_classes':class_diff,'no_bounded_query_resolves_class':bool(same_on_reach and unreach==[4] and same_queries and class_diff)}
    a2,b2=hid['cases']['pair23_a'],hid['cases']['pair23_b']
    out['pair_certificates']['pair23']={'same_full_traces_up_to_4':a2['full_traces_up_to_4']==b2['full_traces_up_to_4'],
       'hidden_classes':[a2['hidden_repair_class'],b2['hidden_repair_class']],
       'different_hidden_classes':a2['hidden_repair_class']!=b2['hidden_repair_class'],
       'unreachable_states_b':unreachable_states(b2['delta'],0)}
    (base/'adaptive_adv_eval.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print('ADV',out['cases'],out['modes']['passive']['evaluation']['summary'],out['modes']['active']['evaluation']['summary'],out['pair_certificates'])
    return out

if __name__=='__main__': run_and_eval()
