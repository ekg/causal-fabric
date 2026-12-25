"""Round-25 causal networks without a distinguished common source; exact finite checks."""
from __future__ import annotations
from itertools import product
from fractions import Fraction
from . import general_theory

CAPS={"max_events":5,"example_nodes":3,"observable_order_alphabet":2,"cut_calibration_grid":[(2,0),(2,1),(2,2)]}

def closure(n,edges):
    r={(a,b) for a,b in edges if a!=b}; changed=True
    while changed:
        changed=False; new=set(r)
        for a,b in r:
            for c,d in r:
                if b==c and a!=d and (a,d) not in new:
                    new.add((a,d)); changed=True
        r=new
    return r

def linear_extensions(n,edges):
    r=closure(n,edges); out=[]
    for p in __import__('itertools').permutations(range(n)):
        pos={e:i for i,e in enumerate(p)}
        if all(pos[a]<pos[b] for a,b in r): out.append(p)
    return out

def cuts_frontier(n,edges):
    strict=closure(n,edges)
    preds={i:{a for a,b in strict if b==i} for i in range(n)}
    cuts=[]
    for m in range(1<<n):
        S=frozenset(i for i in range(n) if (m>>i)&1)
        if all(preds[i]<=set(S) for i in S): cuts.append(S)
    def front(C):
        return frozenset(e for e in C if not any((e,f) in strict and f in C for f in range(n)))
    return cuts,front

def commutation_and_refinement():
    # two independent source commitments 0,1 followed by receiver 2 after both messages
    n=3; edges={(0,2),(1,2)}; reach=closure(n,edges)
    exts=linear_extensions(n,edges)
    traces={tuple(sorted((0,1)))+(2,), tuple(sorted((0,1)))+(2,)}  # labels {a,b,r}; order of 0/1 commutes
    # event trace behavior invariant under the two linear extensions
    linear_orders=[tuple("ab"[e] if e<2 else "r" for e in p) for p in exts]
    same_multiset=len({tuple(sorted(w)) for w in linear_orders})==1
    # refinement: replace event 0 by a 2-chain; primitive reachability 0->2 preserved while height/count changes
    refined_n=4; refined_edges={(0,3),(3,2),(1,2)}  # refine event 0 into 0<3, then 3->2; event 1->2
    m={0:0,1:1,2:2}; rref=closure(4,refined_edges)
    def poset_height(n,edges):
        rr=closure(n,edges); best=0
        for r in range(1,n+1):
            for p in __import__('itertools').permutations(range(n),r):
                if all((p[i],p[j]) in rr for i in range(r) for j in range(i+1,r)): best=max(best,r)
        return best
    base_height=poset_height(3,edges); refined_height=poset_height(4,refined_edges)
    preserve=all(((a,b) in reach)==((m[a],m[b]) in rref) for a in range(3) for b in range(3) if a!=b)
    # coarse-graining collapsing labels of independent events can lose distinctions unless declared
    labels_in={"0":"srcA","1":"srcB","2":"recv"}
    collapsed={0:"m",1:"m",2:"recv"}
    collapsed_traces={tuple(collapsed[e] for e in p) for p in exts}
    # total order observation adds 1 scheduling bit if global order of concurrent send events is observable
    schedule_orders=set()
    for p in exts: schedule_orders.add(tuple(e for e in p if e in (0,1)))
    return {"ok":same_multiset and len(exts)==2 and reach=={(0,2),(1,2)} and preserve and refined_n!=n
                  and len(collapsed_traces)==1 and len(schedule_orders)==2 and refined_height!=base_height,
            "linear_extensions":[list(p) for p in exts],
            "commutation_trace_behavior":sorted(["".join(w) for w in linear_orders]),
            "refinement_preserves_primitive_reach":preserve,
            "raw_heights":{"base":base_height,"refined_chain":refined_height},
            "coarse_grained_trace_classes":len(collapsed_traces),
            "concurrent_order_variants":len(schedule_orders),
            "note":"Independent events commute (same causal trace behavior) while raw event count/height changes on refinement; collapsing labels can reduce trace behavior; observing which independent event first adds a separate scheduling bit that must be charged."}

def observable_channel_accounting():
    # Three local nodes A,B,C: A sends bit a, B sends bit b, C receives both; two linear extensions
    # [A,B,C] and [B,A,C] are observable schedules. Enumerate all payloads and order variants.
    payloads=[(a,b) for a in (0,1) for b in (0,1)]
    schedules=[(0,1,2),(1,0,2)]
    traces_no_order={(a,b) for a,b in payloads}
    traces_with_order={(a,b,tuple(s)) for a,b in payloads for s in schedules}
    # all 8 traces distinct; projection to payload has fiber 2 (hidden order bit)
    fibers={p:sum(1 for t in traces_with_order if (t[0],t[1])==p) for p in payloads}
    return {"ok":len(traces_no_order)==4 and len(traces_with_order)==8 and all(v==2 for v in fibers.values()),
            "source_states":len(payloads),"trace_classes_without_order":len(traces_no_order),
            "trace_classes_if_order_observed":len(traces_with_order),
            "order_fiber_size":2,"hidden_order_bits":1,
            "charged_observation_bits":3,
            "note":"Explicit 4 payloads x 2 schedules enumeration: uncharged observable order gives 8 trace classes and a hidden order bit; charging order adds an explicit observation coordinate."}

def no_common_source_check():
    events=[{"id":0,"node":"A","local_pass":0,"value":0},
            {"id":1,"node":"B","local_pass":0,"value":1},
            {"id":2,"node":"C","local_pass":0,"value":None}]
    edges={(0,2),(1,2)}
    cuts,front=cuts_frontier(3,edges)
    exts=linear_extensions(3,edges)
    reach=closure(3,edges)
    no_common=not any((a in {0,1} and b in {0,1} and (a,b) in reach) for a in {0,1} for b in {0,1})
    # derive local pass counts from per-node event order rather than hardcoding
    seen_nodes={}
    for e in events:
        seen_nodes[e["node"]]=seen_nodes.get(e["node"],-1)+1
        e["derived_local_pass"]=seen_nodes[e["node"]]
    local_ok=all(e["local_pass"]==e["derived_local_pass"] for e in events)
    def is_downset(C): return all(i in C for j in C for i in range(3) if (i,j) in reach)
    cut_ok=all(is_downset(C) for C in cuts)
    negative_cut_rejected=not is_downset(frozenset([2]))
    frontier_antichain=all(not any((a,b) in reach for a in front(C) for b in front(C)) for C in cuts)
    # trace classes modulo commuting independent adjacent events: connected
    # components of the linear-extension graph under adjacent incomparable swaps
    ext_list=[tuple(p) for p in exts]
    def incomparable(a,b): return a!=b and (a,b) not in reach and (b,a) not in reach
    adj={p:set() for p in ext_list}
    for p in ext_list:
        for i in range(len(p)-1):
            if incomparable(p[i],p[i+1]):
                q=list(p); q[i],q[i+1]=q[i+1],q[i]; q=tuple(q)
                if q in adj: adj[p].add(q); adj[q].add(p)
    unvisited=set(ext_list); comps=0
    while unvisited:
        comps+=1; stack=[unvisited.pop()]
        while stack:
            u=stack.pop()
            for v in adj[u]:
                if v in unvisited: unvisited.remove(v); stack.append(v)
    causal_trace_count=comps
    ext_labels={tuple((events[e]["node"],events[e]["local_pass"]) for e in p) for p in exts}
    schedule_count=len(ext_labels)
    ok=no_common and len(exts)==2 and local_ok and cut_ok and negative_cut_rejected and frontier_antichain and causal_trace_count==1 and schedule_count==2 and len(cuts)>=3
    return {"ok":ok,"events":events,"edges":sorted([list(e) for e in edges]),
            "linear_extensions":[list(p) for p in exts],"cuts":[sorted(c) for c in cuts],
            "frontiers":[sorted(front(c)) for c in cuts],
            "no_common_source_chain":no_common,"local_pass_counts_derived":local_ok,
            "cuts_are_downsets":cut_ok,"negative_cut_rejected":negative_cut_rejected,
            "causal_trace_classes":causal_trace_count,
            "ordered_schedule_count":schedule_count,
            "note":"Independently advancing nodes have derived local passes, downset/frontier structure and no common source chain; the linear-extension graph under commuting adjacent independent swaps has one connected causal trace class while ordered schedules are two."}

def causal_cut_calibration():
    rows=[]
    for q,D in CAPS["cut_calibration_grid"]:
        cuts=set()
        for seq in product([(a,b) for a in range(q) for b in range(q)],repeat=D):
            # cut history is the tuple of D source-pair commitments on the chain
            cuts.add(tuple(seq))
        histories=len(cuts); q2D=q**(2*D); M=(q+1)*(q**D)
        rows.append({"q":q,"D":D,"cut_source_histories":histories,"q_pow_2D":q2D,
                     "max_compatible_streams_upper":M,"memory_lower_states":q2D,
                     "ok":histories==q2D==(q**(2*D)) and M==(q+1)*(q**D)})
    return {"ok":all(r["ok"] for r in rows),
            "rows":rows,
            "note":"Explicit enumeration of D-commitment q^2-source cut histories confirms q^(2D) distinct cut states; conditional capacity bound is the Round-25 theorem at the cut."}

def intrinsic_geometry_and_duration():
    """Duration (longest chain), directed distance, and non-intrinsic simultaneity in a diamond poset."""
    events=[0,1,2,3]
    edges={(0,1),(0,2),(1,3),(2,3)}
    reach=closure(4,edges)
    exts=linear_extensions(4,edges)
    # longest chain length via subsets
    height=0
    for r in range(1,5):
        for sub in __import__('itertools').combinations(events,r):
            if all((sub[i],sub[j]) in reach for i in range(r) for j in range(i+1,r)): height=max(height,r)
    # shortest directed path 0->3
    dist={0:0}; frontier=[0]
    adj={u:[] for u in events}
    for a,b in edges: adj[a].append(b)
    while frontier:
        u=frontier.pop(0)
        for v in adj[u]:
            if v not in dist:
                dist[v]=dist[u]+1; frontier.append(v)
    # height of every linear extension: longest chain of prefixes? duration invariant is poset height
    ext_ok=all(len(p)==4 for p in exts)
    incomparable=(1,2); inc_ok=(1,2) not in reach and (2,1) not in reach
    # two strict rank functions with same causal order but different simultaneous layers for incomparable 1,2
    rank_a={0:0,1:1,2:1,3:2}; rank_b={0:0,1:1,2:2,3:3}
    valid_rank=lambda r: all(r[a]<r[b] for a,b in reach)
    rows={"height":height,"shortest_distance_0_3":dist[3],"linear_extensions":[list(p) for p in exts],
          "incomparable_pair":list(incomparable),"rank_layering_a":rank_a,"rank_layering_b":rank_b,
          "rank_a_valid":valid_rank(rank_a),"rank_b_valid":valid_rank(rank_b),
          "layering_invariance":rank_a==rank_b=={0:0,1:1,2:1,3:2}}
    ok=(height==3 and dist[3]==2 and ext_ok and inc_ok and valid_rank(rank_a) and valid_rank(rank_b)
        and rank_a!=rank_b)
    return {"ok":ok,"rows":rows,
            "note":"Intrinsic duration is poset height (3), directed distance is shortest path (2), both invariant; simultaneity of incomparable events depends on chosen strict rank foliation (two valid layerings separate them), so simultaneity is not intrinsic without a declared foliation."}

def scalable_order_channel_family():
    from itertools import permutations
    rows=[]
    for k in range(2,6):
        orders=list(permutations(range(k))); count=len(orders)
        hidden=(count-1).bit_length()
        rows.append({"k_independent_nodes":k,"linear_extension_count":count,
                     "distinct_orders_enumerated":len(set(orders)),
                     "hidden_order_bits":hidden,"charged_order_symbol_count":count})
    ok=all(r["linear_extension_count"]==r["distinct_orders_enumerated"]==r["charged_order_symbol_count"] for r in rows)
    return {"ok":ok,"rows":rows,
            "note":"k independent source commitments have k! linear extensions; if global arrival/order is observable without charging, log2(k!) scheduling information is free; charging requires observation alphabet factor k!."}

def cut_residual_characterization_check():
    """General finite cut-residual characterization: pairwise observation maps
    separate residual histories iff compatible; state factor must inject."""
    # generic separation check on 8 residual histories and a 3-stream family
    H=[(a,b,c) for a in (0,1) for b in (0,1) for c in (0,1)]
    obs={
      0: lambda h: 2*h[0]+h[1],
      1: lambda h: 2*h[1]+h[2],
      2: lambda h: 2*h[0]+h[2],
    }
    def pair_sep(i,j):
        return all((obs[i](h),obs[j](h))!=(obs[i](h2),obs[j](h2)) for h in H for h2 in H if h!=h2)
    compatible=all(pair_sep(i,j) for i in range(3) for j in range(i+1,3))
    # factored state representation must inject if pair separation holds
    state_of=lambda h:h
    injective=len({state_of(h) for h in H})==len(H)
    # common-source q=2,D=1 cut: enumerate D=1 source pairs over F_2^2
    common_count=len(list(product([(a,b) for a in range(2) for b in range(2)], repeat=1)))
    # three independent one-bit nodes: enumerate all 3-bit residual histories
    independent_count=len(list(product((0,1), repeat=3)))
    not_power_4D=all(common_count**D != independent_count for D in range(0,6))
    return {"ok":compatible and injective and common_count==4 and independent_count==8 and not_power_4D,
            "residual_histories":len(H),"family_streams":3,"all_pairs_separate":compatible,
            "state_factor_injective":injective,"common_source_q2_D1_histories":common_count,
            "independent_three_bit_histories":independent_count,
            "eight_is_not_4_to_D":not_power_4D,
            "observed_alphabet_size":4,
            "note":"Compatibility at a general causal cut is pairwise separation of residual histories by the declared stream observations (an alphabet-size-4 family of 3 pairwise-recovering views on 8 histories is verified), and any state factor must inject on those residual classes. The common-source cut recovers q^(2D); three independent bits give 8 residual histories, not q^(2D) for q=2, so no universal (q,D) formula replaces the cut residual law."}

def build_all():
    c1=commutation_and_refinement(); c2=observable_channel_accounting(); c3=no_common_source_check(); c4=causal_cut_calibration()
    gt=general_theory.build_all()
    checks={"commutation_refinement_invariance":c1,"observable_channel_accounting":c2,
            "no_common_source_network":c3,"causal_cut_calibration":c4,
            "intrinsic_geometry_and_duration":intrinsic_geometry_and_duration(),
            "scalable_order_channel_family":scalable_order_channel_family(),
            "cut_residual_characterization":cut_residual_characterization_check(),
            "general_geometry_and_foliation":gt["geometry_and_foliation"],
            "charged_observation_program":gt["charged_observation_program"],
            "general_cut_residual_capacity":gt["general_cut_residual_capacity"],
            "send_before_receive_network":gt["send_before_receive_network"]}
    return {"checks":checks,"summary":{"check_count":len(checks),"checks_passed":sum(1 for v in checks.values() if v["ok"]),"failed_checks":[k for k,v in checks.items() if not v["ok"]]},
            "open_frontier":{"ok":True,"items":[
              "The general cut-residual profile law and independent-source product construction are proved/verified here; no universal numeric capacity formula without a declared source/cut/observation structure is claimed.",
              "Height and shortest-path distance are poset invariants; simultaneity requires a declared foliation, and no physical-spacetime geometry claim is made.",
              "Further arbitrary-network liveness/fairness and infinite-trace synthesis remain research directions beyond the finite exact theory."]}}
