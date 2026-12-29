"""Stage-3 Pareto tradeoff atlas over Stage-2 family + explicit centralized classes."""
from __future__ import annotations
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[5]))
from experiments.sustained_organization.stage1.stage2 import family as fam2
PROPS=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
DIMS=['components','memory_bits','communication_degree','causal_depth','shared_organization']

def classify_arbitrary(F,V,bits):
    V=set(V); N=len(F)
    cs=fam2.cycles(F); fixed=[s for s in range(N) if F[s]==s]
    closed=all(F[s] in V for s in V)
    static=any(s in V for s in fixed)
    periodic=any(len(c)>=2 and all(s in V for s in c) for c in cs)
    repair=all(fam2.reach_V(F,V,s^(1<<i)) is not None for s in V for i in range(bits))
    gen=False
    for seed in V:
        seen=set(); x=F[seed]
        for _ in range(1,N+1):
            if x in seen: break
            seen.add(x)
            if x in V and x!=seed and F[x]==x and all(fam2.reach_V(F,V,x^(1<<i)) is not None for i in range(bits)):
                gen=True; break
            x=F[x]
        if gen: break
    return {'distinction_closed':closed,'static_viable':static,'periodic_viable':periodic,'repairable':repair,'generative':gen,'role_replaceability':False}

def extra_classes():
    out=[]
    F=[1,1,1,1]; props=classify_arbitrary(F,{1,2},2)
    out.append({'class':'centralized_1site_2bit','resource':{'components':1,'memory_bits':2,'communication_degree':0,'causal_depth':1,'shared_organization':1},
                'F':F,'viable':[1,2],'props':props,'count':1,'witness':{'F':F,'rules':None,'class':'centralized_1site_2bit'}})
    F2=[1]*16; props2=classify_arbitrary(F2,list(range(1,15)),4)
    out.append({'class':'centralized_1site_4bit','resource':{'components':1,'memory_bits':4,'communication_degree':0,'causal_depth':1,'shared_organization':1},
                'F':F2,'viable':list(range(1,15)),'props':props2,'count':1,'witness':{'F':F2,'rules':None,'class':'centralized_1site_4bit'}})
    return out

def build_atlas():
    worlds,orbits,inv=fam2.enumerate_family()
    extras=extra_classes()
    # points: class_id -> resource vector and worlds records
    points={}
    for w in worlds:
        cid=f"{w['topology']}_k{w['k']}_d{w['causal_depth']}"
        r=fam2.resource_tuple(w['k'],w['topology'],w['causal_depth'])
        d=points.setdefault(cid,{'class':cid,'resource':r,'count':0,'props':{p:0 for p in PROPS},'witness_sat':{},'witness_fail':{}})
        d['count']+=1
        for p in PROPS:
            if w[p]:
                d['props'][p]+=1
                if p not in d['witness_sat']:
                    d['witness_sat'][p]={'class':cid,'rules':w['rules'],'k':w['k'],'topology':w['topology'],'depth':w['causal_depth']}
            else:
                if p not in d['witness_fail']:
                    d['witness_fail'][p]={'class':cid,'rules':w['rules'],'k':w['k'],'topology':w['topology'],'depth':w['causal_depth']}
    for ex in extras:
        d=points[ex['class']]={'class':ex['class'],'resource':ex['resource'],'count':1,'props':{p:(1 if ex['props'][p] else 0) for p in PROPS},
            'witness_sat':{p:ex['witness'] for p in PROPS if ex['props'][p]},'witness_fail':{p:ex['witness'] for p in PROPS if not ex['props'][p]},'extra':True}
    def vec(r): return tuple(r[d] for d in DIMS)
    def le(r,s): return all(a<=b for a,b in zip(r,s))
    def dominates(r,s): return le(r,s) and r!=s
    atlas={}
    for p in PROPS:
        sat_points=[cid for cid,d in points.items() if d['props'][p]>0]
        frontier=[]; dominated={}
        for cid in sat_points:
            r=vec(points[cid]['resource'])
            doms=[oid for oid in sat_points if dominates(vec(points[oid]['resource']),r)]
            if not doms: frontier.append(cid)
            else: dominated[cid]=sorted(doms)
        frontier=sorted(frontier,key=lambda c: vec(points[c]['resource']))
        per_point={}
        for cid,d in points.items():
            total=d['count']; sat=d['props'][p]; fail=total-sat
            necessary=(sat==total and total>0)
            sufficient=(sat>0)
            contingent=(sat>0 and fail>0)
            label='necessary' if necessary else ('implementation_contingent' if contingent else 'insufficient')
            # upward cone sufficiency: all points >= this resource vector that exist have property in all worlds
            up=[oid for oid,od in points.items() if le(vec(d['resource']),vec(od['resource']))]
            sufficient_up=all(points[oid]['props'][p]==points[oid]['count'] for oid in up)
            per_point[cid]={'count':total,'satisfy':sat,'fail':fail,'label':label,
                'classification':{'necessary':necessary,'sufficient':sufficient,'implementation_contingent':contingent,
                                  'resource_bound_sufficient':sufficient_up,
                                  'status':'necessary' if necessary else ('implementation_contingent' if contingent else 'insufficient')},
                'necessary_at_point':necessary,'sufficient_at_point':sufficient,'implementation_contingent':contingent,
                'sufficient_upward_bound':sufficient_up,
                'satisfying_witness':d['witness_sat'].get(p),'failing_witness':d['witness_fail'].get(p),
                'on_pareto_frontier':cid in frontier}
        frontier_rows=[{'class':cid,'resource':points[cid]['resource'],'satisfy':points[cid]['props'][p],'count':points[cid]['count'],
                        'necessary_at_point':per_point[cid]['necessary_at_point'],'sufficient_at_point':per_point[cid]['sufficient_at_point'],
                        'implementation_contingent':per_point[cid]['implementation_contingent'],
                        'necessary_witness':points[cid]['witness_sat'].get(p)} for cid in frontier]
        frontier_by_dim={d:{'min':min(points[c]['resource'][d] for c in frontier),
                            'values':sorted({points[c]['resource'][d] for c in frontier}),
                            'argmin_classes':sorted(c for c in frontier if points[c]['resource'][d]==min(points[o]['resource'][d] for o in frontier))} for d in DIMS} if frontier else {}
        atlas[p]={'points':per_point,'pareto_frontier':frontier,'frontier_rows':frontier_rows,
                  'dominated_points':dominated,'frontier_by_dimension':frontier_by_dim,
                  'minimal_satisfying_witness':frontier_rows[0] if frontier_rows else None,
                  'minimal_failing_withers_count':sum(1 for cid,d in points.items() if per_point[cid]['fail']>0),
                  'sufficiency_points':[cid for cid in points if per_point[cid]['sufficient_upward_bound']],
                  'necessary_points':[cid for cid in points if per_point[cid]['necessary_at_point']],
                  'contingent_points':[cid for cid in points if per_point[cid]['implementation_contingent']]}
    return {'family_worlds':len(worlds),'family_orbits':len(orbits),'encoding_invariant':inv,
            'additional_classes':[e['class'] for e in extras],'resource_points':list(points.keys()),
            'point_count':len(points),'world_instances_total':len(worlds)+len(extras),'atlas':atlas,
            'resources':{cid:d['resource'] for cid,d in points.items()}}

if __name__=='__main__':
    a=build_atlas(); print(json.dumps({p:{'frontier':a['atlas'][p]['pareto_frontier'],'fbm':a['atlas'][p]['frontier_by_dimension'],'necessary':a['atlas'][p]['necessary_points'],'contingent':a['atlas'][p]['contingent_points'],'sufficiency':a['atlas'][p]['sufficiency_points']} for p in PROPS},indent=2))
