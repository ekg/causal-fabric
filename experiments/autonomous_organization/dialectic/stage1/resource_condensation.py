"""Stage-1 dialogue study B: local resource condensation and cumulative catalysts.

Distinct rule family from scaffold/role: sites carry token stages 0 empty,
1 raw resource, 2 condensed double resource, 3 persistent catalyst condensate,
4 organized role. Uniform local one-site-write rules:
- gather: 0 -> 2 if at least gather_threshold raw (1) neighbors
- condense: 2 -> 3 if at least condense_threshold raw (1) neighbors
- grow_catalyst: 0/1/2 -> 3 if adjacent catalyst 3
- organize: 0/2 -> 4 if adjacent catalyst 3 or role 4
- disrupt: -> 0
No structures are supplied or installed; raw sites are not copied/spread.
"""
from __future__ import annotations
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT=Path(__file__).resolve().parents[3]; BASE=Path(__file__).resolve().parents[2]
for p in (str(ROOT),str(BASE)):
    if p not in sys.path: sys.path.append(p)
from autonomy_core import AutonomyEvent, AutonomyWorld, apply_event, reachable_within, shortest_to_goal  # noqa: E402

VAC, RAW, DOUBLE, CAT, ROLE = 0,1,2,3,4


def topology(graph: str, n: int=6):
    if graph=="path": edges=[(i,i+1) for i in range(n-1)]
    elif graph=="cycle": edges=[(i,(i+1)%n) for i in range(n)]
    elif graph=="star": edges=[(0,i) for i in range(1,n)]
    elif graph=="grid2x3": edges=[(0,1),(1,2),(3,4),(4,5),(0,3),(1,4),(2,5)]
    else: raise ValueError(graph)
    adj=[set() for _ in range(n)]
    for u,v in edges: adj[u].add(v); adj[v].add(u)
    return n,edges,tuple(tuple(sorted(a)) for a in adj)


def counts(st: Tuple[int,...]) -> Dict[str,int]:
    return {"raw":st.count(RAW),"double":st.count(DOUBLE),"catalyst":st.count(CAT),"role":st.count(ROLE),"vacant":st.count(VAC)}


def build_world(graph: str, init: Tuple[int,...], gather_threshold: int=2, condense_threshold: int=2, allow_grow: bool=True, allow_organize: bool=True) -> AutonomyWorld:
    n,_e,neigh=topology(graph,len(init)); events={}
    for i in range(n):
        nb=neigh[i]
        events[f"gather_{i}"]=AutonomyEvent(f"gather_{i}",nb,i,
            lambda reads,old,k=gather_threshold: DOUBLE if (old==VAC and sum(1 for v in reads if v==RAW)>=k) else None)
        events[f"condense_{i}"]=AutonomyEvent(f"condense_{i}",nb,i,
            lambda reads,old,k=condense_threshold: CAT if (old==DOUBLE and sum(1 for v in reads if v==RAW)>=k) else None)
        if allow_grow:
            events[f"grow_catalyst_{i}"]=AutonomyEvent(f"grow_catalyst_{i}",nb,i,
                lambda reads,old: CAT if (old in (VAC,RAW,DOUBLE) and any(v==CAT for v in reads)) else None)
        if allow_organize:
            events[f"organize_{i}"]=AutonomyEvent(f"organize_{i}",nb,i,
                lambda reads,old: ROLE if (old in (VAC,RAW,DOUBLE) and any(v in (CAT,ROLE) for v in reads)) else None)
        events[f"disrupt_{i}"]=AutonomyEvent(f"disrupt_{i}",(),i,lambda reads,old: VAC)
    return AutonomyWorld(n=n,initial=init,events=events,neighbors=neigh,description=f"{graph} condensation")


def goal(st): return counts(st)["catalyst"]>=3 and counts(st)["role"]>=2

def initial_states(graph):
    if graph=="star":
        ini=[0]*6; ini[1]=RAW; ini[2]=RAW; prev=[0]*6; prev[2]=RAW; seed=0
    else:
        ini=[0]*6; ini[0]=RAW; ini[2]=RAW; prev=[0]*6; prev[2]=RAW; seed=1
    return {"intact":tuple(ini),"prevented":tuple(prev),"seed":seed}


def growth_trace(world, witness, goal_fn):
    st=world.initial; trace=[{"step":0,"event":None,"state":list(st),**counts(st)}]
    for k,a in enumerate(witness,1):
        st=apply_event(world,st,a)
        if st is None: raise RuntimeError(a)
        trace.append({"step":k,"event":a,"state":list(st),**counts(st)})
    return {"steps":trace,"final_goal":goal_fn(st)}


def analyze_graph(graph, budget=7):
    info=initial_states(graph); ini=info["intact"]; prev=info["prevented"]; seed=info["seed"]
    w=build_world(graph,ini)
    res=shortest_to_goal(w,ini,goal)
    tr=growth_trace(w,res["witness"],goal) if res["reachable"] else None
    wp=build_world(graph,prev); resp=shortest_to_goal(wp,prev,goal)
    prefix=[f"gather_{seed}",f"condense_{seed}",f"disrupt_{seed}"]
    st=ini
    for a in prefix: st=apply_event(w,st,a)
    remres=shortest_to_goal(w,st,goal)
    rw=reachable_within(w,st,max(0,budget-len(prefix)))
    rem_goal=any(goal(x) for x in rw); maxcats=max((counts(x)["catalyst"] for x in rw),default=0); maxroles=max((counts(x)["role"] for x in rw),default=0)
    first_cat=shortest_to_goal(w,ini,lambda s: counts(s)["catalyst"]>=1)
    first_role=shortest_to_goal(w,ini,lambda s: counts(s)["role"]>=1)
    first_role_prev=shortest_to_goal(wp,prev,lambda s: counts(s)["role"]>=1)
    first_role_post=shortest_to_goal(w,st,lambda s: counts(s)["role"]>=1)
    recovery=[]
    if tr:
        final=tuple(tr["steps"][-1]["state"])
        for i in range(6):
            if final[i] in (CAT,ROLE):
                dmg=apply_event(w,final,f"disrupt_{i}")
                rep=shortest_to_goal(w,dmg,goal)
                recovery.append({"site":i,"value":final[i],"recoverable":rep["reachable"],"min_repair_events":rep["min_events"],"repair_witness":rep["witness"]})
    return {"graph":graph,"initial":list(ini),"seed":seed,"budget":budget,"goal":"catalyst>=3 and role>=2",
            "intact":{"optimal":res,"growth_trace":tr},"prevented":{"optimal":resp},
            "removed":{"prefix":prefix,"prefix_cost":len(prefix),"post_equals_initial":st==ini,"remaining_goal":remres,"total_min":None if remres["min_events"] is None else len(prefix)+remres["min_events"],"at_matched_budget":{"goal_reached":rem_goal,"max_catalyst":maxcats,"max_role":maxroles,"states":len(rw)}},
            "causal_enablement":{"first_catalyst_intact":first_cat,"first_role_intact":first_role,"first_role_prevented":first_role_prev,"first_role_removed_post":first_role_post,"first_role_removed_total":None if first_role_post["min_events"] is None else len(prefix)+first_role_post["min_events"]},
            "recovery":recovery,"all_single_site_recoverable":bool(recovery) and all(r["recoverable"] for r in recovery),"max_repair_cost":max((r["min_repair_events"] for r in recovery if r["min_repair_events"] is not None),default=None)}


def rule_variants():
    info=initial_states("path"); ini=info["intact"]; prev=info["prevented"]; out={}
    # threshold1 single raw can condense
    w1=build_world("path",prev,gather_threshold=1,condense_threshold=1); r=shortest_to_goal(w1,prev,goal)
    out["path_threshold1_prevented"]={"goal_reachable":r["reachable"],"min_events":r["min_events"],"witness":r["witness"]}
    # threshold3 path degree2 impossible
    w3=build_world("path",ini,condense_threshold=3); r3=shortest_to_goal(w3,ini,goal)
    out["path_threshold3_intact"]={"goal_reachable":r3["reachable"],"min_events":r3["min_events"],"witness":r3["witness"]}
    # no catalyst growth
    wng=build_world("path",ini,allow_grow=False); rng=shortest_to_goal(wng,ini,goal)
    out["path_no_grow_intact"]={"goal_reachable":rng["reachable"],"min_events":rng["min_events"],"witness":rng["witness"]}
    # no organize roles -> goal unreachable
    wno=build_world("path",ini,allow_organize=False); rno=shortest_to_goal(wno,ini,goal)
    out["path_no_organize_intact"]={"goal_reachable":rno["reachable"],"min_events":rno["min_events"],"witness":rno["witness"]}
    return out


def scale_study():
    rows=[]
    for graph in ("path","cycle","star"):
        for n in (6,8,10,12):
            if graph=="star":
                ini=[0]*n; ini[1]=RAW; ini[2]=RAW
                edges=[(0,i) for i in range(1,n)]
            else:
                ini=[0]*n; ini[0]=RAW; ini[2]=RAW
                edges=[(i,(i+1)%n) for i in range(n)] if graph=="cycle" else [(i,i+1) for i in range(n-1)]
            adj=[set() for _ in range(n)]
            for u,v in edges: adj[u].add(v); adj[v].add(u)
            nbs=tuple(tuple(sorted(x)) for x in adj)
            def step_local(st,kind,i):
                arr=list(st); old=st[i]; reads=[st[j] for j in nbs[i]]
                if kind=="gather":
                    if old==VAC and sum(1 for v in reads if v==RAW)>=2: arr[i]=DOUBLE; return tuple(arr)
                elif kind=="condense":
                    if old==DOUBLE and sum(1 for v in reads if v==RAW)>=2: arr[i]=CAT; return tuple(arr)
                elif kind=="grow":
                    if old in (VAC,RAW,DOUBLE) and any(v==CAT for v in reads): arr[i]=CAT; return tuple(arr)
                elif kind=="role":
                    if old in (VAC,RAW,DOUBLE) and any(v in (CAT,ROLE) for v in reads): arr[i]=ROLE; return tuple(arr)
                return None
            for k in range(1, min(4,n-1)+1):
                for r in range(0, min(3,n-k)+1):
                    if graph=="star":
                        seed=0
                        # catalysts: center + leaves (prefer leaf1 raw, then vacant leaves)
                        cat_leaves=([1]+list(range(3,n)))[:k-1]
                        role_candidates=[i for i in range(1,n) if i not in cat_leaves]
                        word=["gather_0","condense_0"]+[f"grow_catalyst_{i}" for i in cat_leaves]+[f"organize_{i}" for i in role_candidates[:r]]
                    else:
                        seed=1
                        word=["gather_1","condense_1"]+[f"grow_catalyst_{i}" for i in range(2,k+1)]
                        candidates=[0]+list(range(k+1,n))
                        word += [f"organize_{i}" for i in candidates[:r]]
                    st=tuple(ini); ok=True
                    for act in word:
                        if act.startswith("grow_catalyst_"):
                            kind = "grow"; i = int(act.rsplit("_", 1)[1])
                        elif act.startswith("organize_"):
                            kind = "role"; i = int(act.rsplit("_", 1)[1])
                        else:
                            kind, i_s = act.rsplit("_", 1); i = int(i_s)
                        ns=step_local(st,kind,i)
                        if ns is None: ok=False; break
                        st=ns
                    c=counts(st)
                    expected=k+r+1
                    rows.append({"graph":graph,"n":n,"target_catalyst":k,"target_role":r,"events":word,"event_count":len(word),"expected_lower_bound_k_plus_r_plus_1":expected,"achieved_counts":{"catalyst":c["catalyst"],"role":c["role"]},"schedule_optimal":ok and c["catalyst"]==k and c["role"]==r and len(word)==expected,"capacity_k_plus_r_le_n":k+r<=n})
    # exact BFS checks n6 path for goal thresholds k,r
    ini=initial_states("path")["intact"]; w=build_world("path",ini)
    exact=[]
    for k,r in ((1,0),(2,0),(2,1),(3,1),(3,2)):
        go=lambda s,kk=k,rr=r: counts(s)["catalyst"]>=kk and counts(s)["role"]>=rr
        res=shortest_to_goal(w,ini,go)
        exact.append({"k":k,"r":r,"min_events":res["min_events"],"expected_k_plus_r_plus_1":k+r+1,"matches":res["min_events"]==k+r+1,"witness":res["witness"]})
    return {"principle":"For condensation rule family, reaching k catalyst sites and r role sites from initial raw pair requires at least k+r+1 events (first catalyst needs gather write plus condense write =2 on one site; each other final catalyst/role site at least one write), and explicit local schedules achieve k+r+1 when k>=1 and capacity holds.","rows":rows,"checks_total":len(rows),"all_schedules_optimal":all(x["schedule_optimal"] for x in rows),"exact_n6_bfs_checks":exact,"exact_n6_all_match":all(x["matches"] for x in exact)}


def build_study():
    by_graph={g:analyze_graph(g) for g in ("path","cycle","star","grid2x3")}
    return {"study":"local_resource_condensation_cumulative_catalysts","rule_summary":"gather increments local token stage from local raw neighbors; condense requires double local resource plus >=2 raw neighbors -> catalyst; grow catalyst from adjacent catalyst; organize role from catalyst/role neighbor; disrupt resets.","by_graph":by_graph,"rule_variants_path6":rule_variants(),"scale":scale_study(),"counterexamples":[
        {"name":"threshold_exceeds_local_degree","evidence":"path_threshold3_intact goal unreachable","lesson":"condensation threshold must fit local raw-neighbor capacity."},
        {"name":"single_raw_seeds_under_threshold1","evidence":"path_threshold1_prevented goal reachable","lesson":"threshold1 removes threshold/prevention boundary."},
        {"name":"no_catalyst_growth_stops_goal","evidence":"path_no_grow_intact goal unreachable","lesson":"catalyst propagation/repair is required for multi-catalyst accumulation."},
        {"name":"no_role_rule_blocks_product","evidence":"path_no_organize_intact goal unreachable","lesson":"role organization rule required for cumulative catalyst+role goal."},
    ],"scope":"Finite exact local-event worlds with integer token/catalyst/role states; deterministic; no physical/quantum/gravity claim."}
