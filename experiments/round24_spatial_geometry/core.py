"""Exact finite spatial/geometric causal checks (std::lib ints only).

Covers: layout-conflict gap (Round-18/Round-23 recovery), store-and-forward
path propagation vs organizational delay, a simultaneous-constraint
counterexample, dedicated-relay additivity, intrinsic causal-path metric,
Rule-150 finite-ring invertibility/order/causal-cone checks.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import permutations

CAPS = {
    "path_L": [1, 2, 3, 4],
    "path_k": [1, 2, 3],
    "layout_sites": 4,
    "rule150_n": [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
    "rule150_spacetime_n": 5,
    "rule150_spacetime_T": 3,
}


def layout_conflict_check() -> dict:
    def layout(perm, edges):
        pos={v:i for i,v in enumerate(perm)}
        return sum(abs(pos[u]-pos[v]) for u,v in edges)
    G1=[(0,1),(1,2),(2,3)]
    G2=[(0,2),(2,1),(1,3)]
    perms=list(permutations(range(4)))
    vals=[(layout(p,G1),layout(p,G2)) for p in perms]
    min1=min(a for a,b in vals); min2=min(b for a,b in vals)
    min_both=min(a+b for a,b in vals)
    return {"ok": min1==3 and min2==3 and min_both==8 and len(perms)==24
                  and min_both-(min1+min2)==2,
            "sites":4, "permutations":len(perms), "min_G1":min1,
            "min_G2":min2, "min_combined":min_both, "separate_sum":min1+min2,
            "conflict_gap":min_both-(min1+min2),
            "note":"Recovers Round-18/Round-23 four-site conflicting-layout gap 2."}


def path_burst_schedule(L: int, k: int, T_max: int | None = None) -> dict:
    """Store-and-forward synchronous path; one token/edge/tick; k tokens at site0 time 0."""
    if T_max is None: T_max = L + k + 2
    q=[0]*(L+1); q[0]=k
    first_arrival=None
    traj=[]
    for t in range(T_max+1):
        traj.append(list(q))
        if q[L]==k and first_arrival is None:
            first_arrival=t; break
        if t==T_max: break
        # simultaneous one-hop moves: each edge sends <=1 from queue snapshot
        new=q[:]
        for site in range(L):
            if q[site]>0:
                new[site]-=1; new[site+1]+=1
        q=new
    formula = 0 if k==0 else L + k - 1
    return {"ok": first_arrival is not None and first_arrival == formula,
            "L":L,"k":k,"min_arrival_time":first_arrival,"formula":formula,
            "trajectory_first":traj[:5]}


def path_propagation_checks() -> dict:
    rows=[]; ok=True
    for L in CAPS["path_L"]:
        for k in CAPS["path_k"]:
            r=path_burst_schedule(L,k)
            ok=ok and r["ok"]; rows.append(r)
    # counterexample: L=2,k=2,T=2
    L,k,T=2,2,2
    sched=path_burst_schedule(L,k,T_max=T+1)
    # explicit schedule simulation by state enumeration: at T=2 can source send 2 tokens to target?
    # Compute reachable queue states up to T with nondeterministic edge moves (each edge sends 0/1)
    states={(k,)+(0,)*L}
    for _ in range(T):
        new=set()
        for st in states:
            # choose for each edge whether send one if available (node capacity unbounded; synchronous)
            options=[]
            for site in range(L):
                options.append([0,1] if st[site]>0 else [0])
            # enumerate product, but a node can both send and receive simultaneous; one departing per edge
            from itertools import product as iprod
            for sends in iprod(*options):
                q=list(st)
                for site in range(L):
                    if sends[site]:
                        q[site]-=1; q[site+1]+=1
                new.add(tuple(q))
        states=new
    joint_T2=any(st[L]>=k for st in states)
    causal_cone_ok = L <= T
    aggregate_info_bound_ok = k <= T
    # T=3 must be feasible
    sched3=path_burst_schedule(L,k,T_max=3)
    return {"ok":ok and (not joint_T2) and causal_cone_ok and aggregate_info_bound_ok
                  and sched3["ok"] and sched3["min_arrival_time"]==3,
            "rows":rows,
            "counterexample":{
                "L":L,"k":k,"T":T,
                "causal_cone_single_token_ok":causal_cone_ok,
                "aggregate_edge_slots_ok":aggregate_info_bound_ok,
                "joint_schedule_exists_by_T":joint_T2,
                "min_joint_time":3,
                "note":"Single-token propagation (L<=T) and aggregate slot count (k<=T) hold separately at T=2, but two tokens on a single lane require serialization L+k-1=3; joint attainment impossible at T=2.",
            }}


def dedicated_additivity_check() -> dict:
    """Raw stream over L-hop pipe plus organizational latency D equals D+L."""
    rows=[]; ok=True
    for L in (0,1,2,3):
        for D in (0,1,2):
            horizon=10
            # source X_t=t (encoded as value t); message M_t=X_t; receiver receives
            # M_{t-L} at time t; organizational decoder waits D and outputs
            # X_{t-L-D} at time t.  Latest recovered source index at time t is
            # t-L-D (or None if negative).
            row_ok=True
            for t in range(horizon+1):
                latest=None
                for tt in range(t+1):
                    idx=tt-L-D
                    if idx>=0:
                        latest=idx
                expected=t-L-D
                if expected>=0:
                    if latest != expected:
                        row_ok=False
                else:
                    if latest is not None:
                        row_ok=False
            ok = ok and row_ok
            rows.append({"L":L,"D":D,"total_delay":L+D,
                         "checked_horizon":horizon,"ok":row_ok})
    return {"ok":ok,"rows":rows,
            "note":"In a dedicated capacity-sufficient pipeline, raw source relay adds exactly L propagation ticks and D organizational latency: D_total=D+L."}


def intrinsic_metric_check() -> dict:
    """Causal reachability graph shortest-path metric on small event networks."""
    # representative causal networks: path chain 5, diamond, cycle4 undirected interaction graph
    graphs={
      "chain5":(5,{(i,i+1) for i in range(4)}),
      "diamond":(4,{(0,1),(0,2),(1,3),(2,3)}),
      "cycle4":(4,{(0,1),(1,2),(2,3),(3,0)}),
    }
    rows=[]; ok=True
    for name,(n,undirected_edges) in graphs.items():
        # intrinsic distance = undirected shortest path length in declared causal interaction graph
        INF=10**6
        dist=[[INF]*n for _ in range(n)]
        for i in range(n): dist[i][i]=0
        for a,b in undirected_edges:
            dist[a][b]=dist[b][a]=1
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    if dist[i][k]+dist[k][j]<dist[i][j]:
                        dist[i][j]=dist[i][k]+dist[k][j]
        metric_ok=all(dist[i][j]==dist[j][i] for i in range(n) for j in range(n))
        metric_ok=metric_ok and all(dist[i][j]<=dist[i][k]+dist[k][j] for i in range(n) for j in range(n) for k in range(n))
        metric_ok=metric_ok and all(dist[i][j]>=0 and (dist[i][j]==0)==(i==j) for i in range(n) for j in range(n))
        ok=ok and metric_ok
        rows.append({"name":name,"n":n,"metric_axioms_ok":metric_ok,
                     "diameter":max(dist[i][j] for i in range(n) for j in range(n) if i!=j)})
    return {"ok":ok,"rows":rows,
            "note":"Interaction-graph causal distance satisfies metric axioms on declared finite networks; no claim of reconstructing a unique spacetime."}


def rule150_rank_and_order(n: int) -> dict:
    def step(v):
        # bits i; rule 150: y_i = v_i xor v_{i-1} xor v_{i+1} (cyclic)
        out=0
        for i in range(n):
            b=((v>>i)&1)^((v>>((i-1)%n))&1)^((v>>((i+1)%n))&1)
            out |= b<<i
        return out
    # rank by image of basis
    images=[step(1<<i) for i in range(n)]
    # gf2 rank
    rows=images[:]; rank=0
    for col in range(n):
        piv=None
        for r in range(rank,len(rows)):
            if (rows[r]>>col)&1: piv=r;break
        if piv is None: continue
        rows[rank],rows[piv]=rows[piv],rows[rank]
        for r in range(len(rows)):
            if r!=rank and ((rows[r]>>col)&1): rows[r]^=rows[rank]
        rank+=1
    invertible=(rank==n)
    order=None
    if invertible:
        cur=0
        for i in range(n): cur |= 1<<i  # all-ones vector? identity map is basis; need matrix order
        # compute identity matrix order by iterating map on all basis; order is lcm of orbit periods
        # easier: iterate matrix as list of column images
        M=[1<<i for i in range(n)]
        for k in range(1,4097):
            M=[step(col) for col in M]
            if M==[1<<i for i in range(n)]:
                order=k; break
        if order is None: order=-1
    return {"n":n,"rank":rank,"invertible":invertible,"order":order,
            "gcd_rule_ok": (not invertible) == (n%3==0)}


def rule150_checks() -> dict:
    rows=[rule150_rank_and_order(n) for n in CAPS["rule150_n"]]
    ok=all(r["gcd_rule_ok"] for r in rows) and all(r["order"] is not None and r["order"]>0 for r in rows if r["invertible"])
    # causal cone in finite ring spacetime
    n=CAPS["rule150_spacetime_n"]; T=CAPS["rule150_spacetime_T"]
    # ancestors of (t,i) under dependency radius1: recursively
    def ancestors(t,i):
        S={(t,i)}
        while True:
            new=set(S)
            for tt,ii in list(S):
                if tt>0:
                    new.add((tt-1,ii)); new.add((tt-1,(ii-1)%n)); new.add((tt-1,(ii+1)%n))
            if new==S: break
            S=new
        return S
    anc=ancestors(T,0)
    # at each earlier layer t', reachable positions are those with cyclic distance <= T-t'
    cone_ok=True
    for tp in range(T+1):
        layer={ii for tt,ii in anc if tt==tp}
        rad=T-tp
        expect={ (0+d)%n for d in range(-rad,rad+1) }
        if layer!=expect: cone_ok=False
    return {"ok":ok and cone_ok,"rows":rows,
            "spacetime":{"n":n,"T":T,"ancestor_count":len(anc),"cone_ok":cone_ok},
            "note":"Rule-150 ring operator invertible iff 3 does not divide n over checked n=2..12; causal cone on cyclic radius-1 spacetime matches interval distance bound."}


def build_all():
    checks={
        "layout_conflict_gap2": layout_conflict_check(),
        "path_propagation_and_joint_counterexample": path_propagation_checks(),
        "dedicated_relay_additivity": dedicated_additivity_check(),
        "intrinsic_causal_metric": intrinsic_metric_check(),
        "rule150_ring_and_causal_cone": rule150_checks(),
    }
    passed=sum(1 for v in checks.values() if v["ok"])
    return {"checks":checks,
            "open_frontier":{
                "geometry_emergence": "Finite interaction metrics and the dedicated-relay additivity are verified; general reconstruction/uniqueness of geometry from causal order remains open.",
                "resource_regions": "Exact finite path/burst schedules and layout conflict region are checked; general simultaneous information+causal-cone non-attainment families and arbitrary metric graphs remain open.",
                "cellular": "Rule-150 finite-ring invertibility/orders and radius-1 cones are verified; general multidim CA layout/order classifications remain open.",
            },
            "summary":{"check_count":len(checks),"checks_passed":passed,
                       "failed_checks":[k for k,v in checks.items() if not v["ok"]]}}
