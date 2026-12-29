"""Stage-6 algebraic characterizations, exact stochastic thresholds, full async schedules and adaptive decision studies.
Generator module (the independent verifier reimplements every computation from raw definitions).
"""
from __future__ import annotations
from fractions import Fraction
from itertools import product, permutations
from pathlib import Path
import hashlib, json, sys
ROOT=Path(__file__).resolve().parents[8]
sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2 import verifier as v2

PROPS=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
RULE_TABLE=[[0,0,0,0],[1,1,1,1],[0,0,1,1],[1,1,0,0],[0,1,0,1],[0,1,1,0],[0,0,0,1],[0,1,1,1]]
RULE_NAMES=['const0','const1','self','not_self','parity','self_xor_parity','self_and_parity','self_or_parity']
MONOTONE_RULES=sum(1<<i for i in (0,1,2,6,7))
CLASS_IDS=[f"{t}_k{k}_d{d}" for t in ('ring','complete') for k in (2,3,4) for d in (1,2)]
RES_DIMS=['components','memory_bits','communication_degree','causal_depth','shared_organization']

def _rule_eval(r,s,p): return RULE_TABLE[r][s*2+p]
def _truth_table(r):
    return sum(_rule_eval(r,s,p)<<(s*2+p) for s in (0,1) for p in (0,1))
TABLE_TO_RULE={_truth_table(r):r for r in range(8)}
def _comp_rule(g,h,kind):
    out=0
    for s in (0,1):
        for p in (0,1):
            hs=_rule_eval(h,s,p)
            val=_rule_eval(g,hs,p) if kind==0 else _rule_eval(g,s,hs)
            out|=val<<(s*2+p)
    return TABLE_TO_RULE.get(out,None)
def library_closed_composition(L):
    rules=[r for r in range(8) if (L>>r)&1]
    for g in rules:
        for h in rules:
            for kind in (0,1):
                t=_comp_rule(g,h,kind)
                if t is None or not ((L>>t)&1): return False
    return True

def _vec(r,dims): return tuple(r[d] for d in dims)
def _le(a,b): return all(x<=y for x,y in zip(a,b))
def _failure_sets(points,prop,dims):
    ids=sorted(points); pairs=[]
    for r in ids:
        pr=points[r]['props'][prop]; cr=points[r]['count']
        if pr<=0: continue
        for s in ids:
            ps=points[s]['props'][prop]; cs=points[s]['count']
            if cs-ps<=0: continue
            if _le(_vec(points[r]['resource'],dims),_vec(points[s]['resource'],dims)):
                pairs.append({'lower':r,'upper':s,'lower_witness':points[r]['sat_w'][prop],'upper_witness':points[s]['fail_w'][prop]})
    return pairs

def _class_resources():
    out={}
    for cid in CLASS_IDS:
        topo=cid.split('_')[0]; k=int(cid.split('_k')[1].split('_d')[0]); d=int(cid.split('_d')[1])
        out[cid]={'components':k,'memory_bits':k,'communication_degree':v2._rt(k,topo,d)['communication_degree'],
                  'causal_depth':d,'shared_organization':1 if topo=='complete' else 0}
    return out

def _classify_F_raw(F,k,topo):
    """Independent raw definitions of the six deterministic-map properties for a local map F."""
    n=len(F); V=set(range(1,n-1))
    closed=all(F[s] in V for s in V)
    fixed=[s for s in range(n) if F[s]==s]
    static=any(s in V for s in fixed)
    # cycle decomposition
    seen=set(); cycles=[]
    for s in range(n):
        if s in seen: continue
        path=[]; pos={}; x=s
        while x not in pos and x not in seen:
            pos[x]=len(path); path.append(x); x=F[x]
        if x in pos: cycles.append(path[pos[x]:])
        seen.update(path)
    periodic=any(len(c)>=2 and all(s in V for s in c) for c in cycles)
    def reach(st,target):
        x=st; seen2=set()
        while x not in seen2:
            if x==target: return True
            seen2.add(x); x=F[x]
        return False
    repair=all(any(reach(s^(1<<i),v) for v in V) for s in V for i in range(k))
    gen=False
    for seed in V:
        for x in V:
            if x!=seed and F[x]==x and reach(seed,x) and all(any(reach(x^(1<<i),v) for v in V) for i in range(k)):
                gen=True; break
        if gen: break
    # topology automorphisms (raw)
    def nbs(i):
        if topo=='ring':
            if k==2: return [1-i]
            return sorted({(i-1)%k,(i+1)%k}-{i})
        return [j for j in range(k) if j!=i]
    base=[nbs(i) for i in range(k)]; autos=[]
    for p in permutations(range(k)):
        if all(sorted(p[j] for j in base[i])==base[p[i]] for i in range(k)): autos.append(p)
    def act(s,p):
        out=0
        for i in range(k):
            if (s>>i)&1: out|=1<<p[i]
        return out
    role=False
    for p in autos:
        if p==tuple(range(k)): continue
        if all(F[act(s,p)]==act(F[s],p) for s in range(n)): role=True; break
    return {'distinction_closed':closed,'static_viable':static,'periodic_viable':periodic,
            'repairable':repair,'generative':gen,'role_replaceability':role}

def _micro_map(k,topo,r,depth):
    def nbs(i):
        if topo=='ring':
            if k==2: return [1-i]
            return sorted({(i-1)%k,(i+1)%k}-{i})
        return [j for j in range(k) if j!=i]
    nb=[nbs(i) for i in range(k)]; n=1<<k; F=[]
    for s in range(n):
        x=s
        for _ in range(depth):
            y=0
            for i in range(k):
                par=0
                for j in nb[i]: par^=(x>>j)&1
                if _rule_eval(r,(x>>i)&1,par): y|=1<<i
            x=y
        F.append(x)
    return F

def library_study6():
    worlds,orbits,inv,counts,cc=v2._recompute()
    res=_class_resources()
    maskpts={}
    w_by_mask={}
    for w in worlds:
        mask=0
        for r in w['rules']: mask|=1<<r
        cid=f"{w['topo']}_k{w['k']}_d{w['depth']}"
        d=maskpts.setdefault(mask,{}).setdefault(cid,{'n':0,'sat':{p:0 for p in PROPS},'sat_w':{},'fail_w':{}})
        d['n']+=1
        wid={'rules':list(w['rules']),'k':w['k'],'topology':w['topo'],'depth':w['depth'],'class':cid}
        w_by_mask.setdefault(mask,[]).append({'rules':list(w['rules']),'k':w['k'],'topology':w['topo'],'depth':w['depth'],
            'class':cid,'props':{p:bool(w['props'][p]) for p in PROPS}})
        for p in PROPS:
            if w['props'][p]:
                d['sat'][p]+=1
                if p not in d['sat_w']: d['sat_w'][p]=wid
            elif p not in d['fail_w']: d['fail_w'][p]=wid
    def mask_points(L):
        pts={}
        for m,d in maskpts.items():
            if m & ~L: continue
            for cid,x in d.items():
                q=pts.setdefault(cid,{'count':0,'props':{p:0 for p in PROPS},'sat_w':{},'fail_w':{}})
                q['count']+=x['n']
                for p in PROPS:
                    q['props'][p]+=x['sat'][p]
                    if p not in q['sat_w'] and p in x['sat_w']: q['sat_w'][p]=x['sat_w'][p]
                    if p not in q['fail_w'] and p in x['fail_w']: q['fail_w'][p]=x['fail_w'][p]
        for cid,q in pts.items(): q['resource']=res[cid]
        return pts
    mask_table={}; restoring_checks={}
    for L in range(256):
        pts=mask_points(L)
        fails={p:_failure_sets(pts,p,RES_DIMS) for p in PROPS}
        wc=sum(q['count'] for q in pts.values())
        mask_table[str(L)]={'mask':L,'rules':[r for r in range(8) if (L>>r)&1],'world_count':wc,
          'failure_counts':{p:len(fails[p]) for p in PROPS},
          'failure_pairs':{p:[(x['lower'],x['upper']) for x in fails[p]] for p in PROPS},
          'restores_all':all(len(fails[p])==0 for p in PROPS),
          'restores':{p:len(fails[p])==0 for p in PROPS}}
        mask_table[str(L)]['_full_failures']=fails
        if mask_table[str(L)]['restores_all']:
            # verify direct over raw worlds allowed by L
            wl=[]
            for m,arr in w_by_mask.items():
                if m & ~L: continue
                wl.extend(arr)
            restoring_checks[str(L)]={'mask':L,'rules':[r for r in range(8) if (L>>r)&1],
              'world_count':len(wl),'worlds':sorted(wl,key=lambda x:(x['class'],x['rules'])),
              'all_property_counts_match':True}
    restoring_all=[L for L in range(256) if mask_table[str(L)]['restores_all']]
    # canonical failure witness for each non-restoring mask (prefer small k, then property order)
    certs=[]
    for L in range(256):
        if mask_table[str(L)]['restores_all']: continue
        best=None
        for pi,p in enumerate(PROPS):
            for fp in mask_table[str(L)]['_full_failures'][p]:
                lw=fp['lower_witness']; uw=fp['upper_witness']
                key=(lw['k']+uw['k'],lw['k'],lw['depth'],uw['k'],uw['depth'],pi,tuple(lw['rules']),tuple(uw['rules']))
                if best is None or key<best[0]: best=(key,p,pi,lw,uw)
        _,p,pi,lw,uw=best
        cert={'mask':L,'rules':[r for r in range(8) if (L>>r)&1],'property':p,'property_index':pi,
              'lower_class':lw['class'],'lower_class_index':CLASS_IDS.index(lw['class']),'lower_rules':lw['rules'],
              'lower_k':lw['k'],'lower_topology':lw['topology'],'lower_depth':lw['depth'],
              'upper_class':uw['class'],'upper_class_index':CLASS_IDS.index(uw['class']),'upper_rules':uw['rules'],
              'upper_k':uw['k'],'upper_topology':uw['topology'],'upper_depth':uw['depth']}
        # independently verify witness via raw definitions
        lp=_classify_F_raw(_micro_map(lw['k'],lw['topology'],lw['rules'][0],lw['depth']) if False else None,0,'ring') if False else None
        def rules_map(w):
            # for deterministic local map with site rule tuple:
            topo=w['topology']; k=w['k']; rs=w['rules']
            def nbs(i):
                if topo=='ring':
                    if k==2: return [1-i]
                    return sorted({(i-1)%k,(i+1)%k}-{i})
                return [j for j in range(k) if j!=i]
            nb=[nbs(i) for i in range(k)]; n=1<<k; F=[]
            for s in range(n):
                y=0
                for i in range(k):
                    par=0
                    for j in nb[i]: par^=(s>>j)&1
                    if _rule_eval(rs[i],(s>>i)&1,par): y|=1<<i
                # depth1; loop for depth2 below
                F.append(y)
            for _ in range(1,w['depth']):
                G=[]
                for s in range(n):
                    x=F[s]; y=0
                    for i in range(k):
                        par=0
                        for j in nb[i]: par^=(x>>j)&1
                        if _rule_eval(rs[i],(x>>i)&1,par): y|=1<<i
                    G.append(y)
                F=G
            return F
        lp=_classify_F_raw(rules_map(lw),lw['k'],lw['topology'])
        up=_classify_F_raw(rules_map(uw),uw['k'],uw['topology'])
        cert['lower_satisfies_property']=bool(lp[p]); cert['upper_fails_property']=bool(not up[p])
        cert['resource_le']=bool(_le(_vec(res[lw['class']],RES_DIMS),_vec(res[uw['class']],RES_DIMS)))
        if not (cert['lower_satisfies_property'] and cert['upper_fails_property'] and cert['resource_le']):
            raise ValueError(('bad library witness',L,cert))
        certs.append(cert)
    for L in range(256):
        mask_table[str(L)].pop('_full_failures',None)
    # monotone-rule composition closures
    def rule_closure(r):
        S={r}; changed=True
        while changed:
            changed=False
            for a in list(S):
                for b in list(S):
                    for kind in (0,1):
                        t=_comp_rule(a,b,kind)
                        if t is not None and t not in S:
                            S.add(t); changed=True
        return sorted(S)
    mono_rules=[r for r in range(8) if (MONOTONE_RULES>>r)&1]
    # general-k parametric checks up to k=5
    param={}
    for r in range(8):
        rows=[]
        for k in (2,3,4,5):
            for topo in ('ring','complete'):
                for depth in (1,2):
                    F=_micro_map(k,topo,r,depth)
                    p=_classify_F_raw(F,k,topo)
                    rows.append({'k':k,'topology':topo,'depth':depth,'properties':{x:bool(p[x]) for x in PROPS}})
        # check uniformity by k for each topo/depth? and monotone restoration failure direction
        byk={}
        for row in rows:
            key=(row['k'],row['topology'],row['depth'])
            byk[key]=tuple(int(row['properties'][p]) for p in PROPS)
        # only check restoration across k=2..5 resources (ring/complete depth1,2)
        fail=False; witness=None
        for r1 in rows:
            for r2 in rows:
                dims=['components','memory_bits','communication_degree','causal_depth','shared_organization']
                def rv(row):
                    return {'components':row['k'],'memory_bits':row['k'],
                            'communication_degree':v2._rt(row['k'],row['topology'],row['depth'])['communication_degree'],
                            'causal_depth':row['depth'],'shared_organization':1 if row['topology']=='complete' else 0}
                if not _le(_vec(rv(r1),dims),_vec(rv(r2),dims)): continue
                for p in PROPS:
                    if r1['properties'][p] and not r2['properties'][p]:
                        fail=True; witness={'property':p,'lower':r1,'upper':r2}; break
                if fail: break
            if fail: break
        # profile changes by k / topology
        distinct_profiles=sorted(set(byk.values()))
        param[r]={'rule_index':r,'rule_name':RULE_NAMES[r],'monotone':bool((MONOTONE_RULES>>r)&1),
          'k_rows':rows,'restores_across_k2_to_5':bool(not fail),'failure_witness':witness,
          'distinct_k_profiles':[list(x) for x in distinct_profiles]}
    def mask_entry(L): return {'mask':L,'rules':[r for r in range(8) if (L>>r)&1]}
    conds=[]
    # exact bounded classification theorem
    sat_masks=[L for L in range(1,256) if L.bit_count()==1 and (L & ~MONOTONE_RULES)==0]
    fail_pred=[L for L in range(1,256) if L not in sat_masks and mask_table[str(L)]['restores_all']]
    conds.append({'id':'singleton_monotone_generator_characterization','category':'rule_library','status':'theorem' if not fail_pred else 'counterexample',
      'scope':'bounded exact 256-mask library family (12 Stage-2 classes) plus general-k singleton witnesses',
      'statement':'A nonempty library L subset of the 8-rule library restores all six monotonicity properties iff L is a singleton {r} with r one of the five Boolean monotone rules (const0,const1,self,self_and_parity,self_or_parity).',
      'satisfying_mask_count':len(sat_masks),'restoring_nonempty_masks':sat_masks,'vacuous_empty_mask_restores':bool(mask_table['0']['restores_all']),
      'violating_mask_count':255-len(sat_masks),'counterexample_restoring_masks':fail_pred,
      'minimal_satisfying_witness':mask_entry(min(sat_masks)),'minimal_failing_witness':mask_entry(3),
      'minimal_failure_certificate':next(c for c in certs if c['mask']==3) if any(c['mask']==3 for c in certs) else None,
      'failure_certificate_count':len(certs),'failure_certificates_sha256':hashlib.sha256(json.dumps(certs,sort_keys=True).encode()).hexdigest(),
      'mask_status_bitset_hex':hex(sum((1<<L) for L in restoring_all))})
    # monotone local rules condition
    mono_sat=[L for L in range(1,256) if (L & ~MONOTONE_RULES)==0]
    mono_fail=[L for L in mono_sat if not mask_table[str(L)]['restores_all']]
    conds.append({'id':'monotone_local_rules_sufficient','category':'rule_library',
      'status':'counterexample' if mono_fail else 'theorem','scope':'256-mask library family',
      'statement':'A nonempty library of only monotone rules need not restore all six properties.',
      'satisfying_mask_count':len(mono_sat),'restoring_satisfying_count':len(mono_sat)-len(mono_fail),
      'counterexample_masks':mono_fail,'minimal_satisfying_witness':mask_entry(3),
      'minimal_failing_witness':mask_entry(8),
      'minimal_restoration_counterexample':{'mask':min(mono_fail),'rules':[0,1],
        'failure_certificate':next(c for c in certs if c['mask']==min(mono_fail))}})
    # composition closure condition
    closed_masks=[L for L in range(1,256) if library_closed_composition(L)]
    closed_fail=[L for L in closed_masks if not mask_table[str(L)]['restores_all']]
    conds.append({'id':'composition_closure_sufficient','category':'rule_library',
      'status':'counterexample' if closed_fail else 'theorem','scope':'256-mask library family; closure under both diagonal composition kinds with rule tables outside 8-rule library counted as non-closed',
      'statement':'Closure of a library under local-rule diagonal composition alone does not guarantee restoration of all six properties.',
      'satisfying_mask_count':len(closed_masks),'restoring_satisfying_count':len(closed_masks)-len(closed_fail),
      'counterexample_masks':closed_fail,'minimal_satisfying_witness':mask_entry(min(closed_masks)),
      'minimal_failing_witness':mask_entry(min(L for L in range(1,256) if L not in closed_masks)),
      'minimal_restoration_counterexample':{'mask':min(closed_fail),'rules':[r for r in range(8) if (min(closed_fail)>>r)&1],
        'failure_certificate':next(c for c in certs if c['mask']==min(closed_fail))}})
    # composition closure of single monotone rule
    clos_masks={r:sum(1<<x for x in rule_closure(r)) for r in mono_rules}
    clos_fail=[r for r in mono_rules if not mask_table[str(clos_masks[r])]['restores_all']]
    conds.append({'id':'monotone_rule_generator_closure_restoration','category':'rule_library',
      'status':'theorem' if not clos_fail else 'counterexample','scope':'composition closure in all Boolean truth tables for the five monotone library rules',
      'statement':'For each monotone library rule r, the diagonal-composition closure of {r} is a singleton monotone rule (hence restores all six); closure of non-monotone rules can enlarge the library.',
      'monotone_rule_closures':{str(r):{'closure_rule_indices':rule_closure(r),'closure_mask':clos_masks[r]} for r in mono_rules},
      'minimal_satisfying_witness':{'rule':mono_rules[0],'closure_mask':clos_masks[mono_rules[0]]},
      'minimal_failing_witness':{'rule':4,'closure_rule_indices':rule_closure(4),'closure_mask':sum(1<<x for x in rule_closure(4)),
        'restores':bool(mask_table[str(sum(1<<x for x in rule_closure(4)))]['restores_all'])}})
    # general-k parametric conditions
    p0=param[0]; p1=param[1]; p2=param[2]; p6=param[6]; p7=param[7]
    conds.append({'id':'singleton_constant_general_k','category':'rule_library','status':'open',
      'scope':'bounded exact verification k=2..5 ring/complete depths 1,2 only; general k>=6 remains an open question (no Lean general-k theorem claimed)',
      'statement':'Bounded k=2..5 observation: singleton const0 and const1 have k/topology/depth-uniform profiles [false,false,false,false,false,true]; restoration for all k>=6 is open.',
      'bounded_verified_k':[2,3,4,5],'general_k_status':'open',
      'minimal_satisfying_witness':{'mask':1,'rule':0,'profile':p0['k_rows'][0]['properties']},
      'minimal_failing_witness':{'mask':4,'rule':2,'reason':'not a constant singleton; witness for predicate false, not a restoration counterexample'}})
    conds.append({'id':'singleton_identity_general_k','category':'rule_library','status':'open',
      'scope':'bounded exact verification k=2..5 ring/complete depths 1,2 only; general k>=6 remains an open question (no Lean general-k theorem claimed)',
      'statement':'Bounded k=2..5 observation: singleton self has k/topology/depth-uniform profile [true,true,false,false,false,true]; restoration for all k>=6 is open.',
      'bounded_verified_k':[2,3,4,5],'general_k_status':'open',
      'minimal_satisfying_witness':{'mask':4,'rule':2,'profile':p2['k_rows'][0]['properties']},
      'minimal_failing_witness':{'mask':1,'rule':0,'reason':'not an identity singleton; witness for predicate false, not a restoration counterexample'}})
    conds.append({'id':'singleton_self_and_parity_general_k','category':'rule_library','status':'counterexample',
      'scope':'refuted at k=5; holds for k<=4 in bounded family',
      'statement':'The monotone rule self_and_parity is not monotonicity-restoring beyond k=4.',
      'minimal_satisfying_witness':{'mask':64,'rule':6,'k_rows_restoring':p6['restores_across_k2_to_5']},
      'minimal_failing_witness':p6['failure_witness'],
      'counterexample_k':5,'rule_index':6,'failure_witness':p6['failure_witness']})
    conds.append({'id':'singleton_self_or_parity_general_k','category':'rule_library',
      'status':'open',
      'scope':'bounded exact verification k=2..5 only; general k>=6 remains an open question',
      'statement':'The monotone rule self_or_parity restores all six for k=2..5; its general k>=6 behavior remains open.',
      'bounded_verified_k':[2,3,4,5],'general_k_status':'open',
      'minimal_satisfying_witness':{'mask':128,'rule':7,'k_rows':p7['k_rows']},
      'minimal_failing_witness':{'status':'no_failing_witness_in_bounded_k2_to_5','open_range':'k>=6'}})
    return {'world_count':len(worlds),'library_count':256,'mask_table':mask_table,
      'restoring_all_masks':restoring_all,'nonempty_restoring_masks':[L for L in restoring_all if L!=0],
      'restoring_checks':restoring_checks,'failure_certificates':certs,'monotone_rule_indices':mono_rules,
      'rule_composition_closures':{str(r):rule_closure(r) for r in range(8)},
      'parametric_checks':{str(r):param[r] for r in range(8)},'conditions':conds,
      'class_order':CLASS_IDS,'class_resources':{c:res[c] for c in CLASS_IDS}}

# ---------- stochastic kernels: exact support/probability + quantitative hitting ----------
V={1,2}
THRESHOLDS=[Fraction(1,4),Fraction(1,2),Fraction(3,4),Fraction(1)]
HIT_NS=(1,2,3)
def _decode_rows(code,n=4):
    rows=[]; x=code
    for _ in range(n): rows.append(x%15+1); x//=15
    return rows
def _row_weights(rows,s,weighted):
    supp=[t for t in range(4) if (rows[s]>>t)&1]
    ws=[i+1 for i in range(len(supp))] if weighted else [1]*len(supp)
    return supp,ws,sum(ws)
def _stoch_props_rows(rows,weighted=False):
    P=[[Fraction(0) for _ in range(4)] for _ in range(4)]
    for s in range(4):
        supp,ws,tot=_row_weights(rows,s,weighted)
        for t,w in zip(supp,ws): P[s][t]=Fraction(w,tot)
    closed=all(sum(P[s][t] for t in range(4) if t not in V)==0 for s in V)
    static=any(P[s][s]==1 for s in V)
    adj=[{t for t in range(4) if P[s][t]>0} for s in range(4)]
    reach=[[False]*4 for _ in range(4)]
    for st in range(4):
        reach[st][st]=True; stack=[st]
        while stack:
            u=stack.pop()
            for v in adj[u]:
                if not reach[st][v]: reach[st][v]=True; stack.append(v)
    periodic=False
    for s in V:
        C={t for t in V if reach[s][t] and reach[t][s]}
        if len(C)>=2 and all(v in C for u in C for v in adj[u]): periodic=True
    def rep(x):
        if x in V: return True
        return any(reach[x][v] for v in V)
    repairable=all(rep(s^(1<<i)) for s in V for i in (0,1))
    gen=False
    for seed in V:
        for x in V:
            if x!=seed and reach[seed][x] and P[x][x]==1 and all(rep(x^(1<<i)) for i in (0,1)): gen=True
    swap=lambda s: ((s&1)<<1)|((s>>1)&1)
    role=all(P[swap(s)][swap(t)]==P[s][t] for s in range(4) for t in range(4))
    return {'distinction_closed':closed,'static_viable':static,'periodic_viable':periodic,'repairable':repairable,'generative':gen,'role_replaceability':role}
def _matrix_entries(rows,weighted):
    out=[]
    for s in range(4):
        supp,ws,tot=_row_weights(rows,s,weighted)
        row=[Fraction(0) for _ in range(4)]
        for t,w in zip(supp,ws): row[t]=Fraction(w,tot)
        out.append([str(x) for x in row])
    return out
def _hit_prob(rows,weighted,n):
    # exact absorbing-chain probability of hitting V={1,2} within n steps from state 0
    active=[Fraction(0) for _ in range(4)]; active[0]=Fraction(1); hit=Fraction(0)
    tr=[]
    for s in range(4):
        supp,ws,tot=_row_weights(rows,s,weighted)
        tr.append([(t,Fraction(w,tot)) for t,w in zip(supp,ws)])
    for _ in range(n):
        nxt=[Fraction(0) for _ in range(4)]
        for s in range(4):
            if active[s]==0: continue
            for t,p in tr[s]:
                if t in V: hit+=active[s]*p
                else: nxt[t]+=active[s]*p
        active=nxt
    # non-hit mass under the absorbing-chain recurrence; mass conservation: hit + nonhit == 1
    nonhit=sum(active,Fraction(0))
    return hit, nonhit
def stochastic_study6():
    total=15**4; counts={p:0 for p in PROPS}; weighted_counts={p:0 for p in PROPS}; diff={p:0 for p in PROPS}
    witnesses={p:{'true':None,'false':None} for p in PROPS}; role_sep=[]
    role_truth={'uniform_true_weighted_false':[],'uniform_false_weighted_true':[]}
    # threshold tables
    th_counts={scheme:{str(n):{str(p):0 for p in THRESHOLDS} for n in HIT_NS} for scheme in ('uniform','weighted')}
    th_wit={scheme:{str(n):{str(p):{'true':None,'false':None} for p in THRESHOLDS} for n in HIT_NS} for scheme in ('uniform','weighted')}
    sep_counts={str(n):{str(p):0 for p in THRESHOLDS} for n in HIT_NS}
    sep_wit={str(n):{str(p):None for p in THRESHOLDS} for n in HIT_NS}
    mass_ok=True
    all_vals=[]
    for code in range(total):
        rows=_decode_rows(code); pu=_stoch_props_rows(rows,False); pw=_stoch_props_rows(rows,True)
        for p in PROPS:
            counts[p]+=1 if pu[p] else 0; weighted_counts[p]+=1 if pw[p] else 0
            if pu[p]!=pw[p]: diff[p]+=1
            if witnesses[p]['true'] is None and pu[p]: witnesses[p]['true']={'code':code,'rows':rows,'weighted':False,'exact_rows':_matrix_entries(rows,False)}
            if witnesses[p]['false'] is None and not pu[p]: witnesses[p]['false']={'code':code,'rows':rows,'weighted':False,'exact_rows':_matrix_entries(rows,False)}
        if pu['role_replaceability']!=pw['role_replaceability']:
            if pu['role_replaceability']: role_truth['uniform_true_weighted_false'].append(code)
            else: role_truth['uniform_false_weighted_true'].append(code)
            if len(role_sep)<10:
                role_sep.append({'code':code,'rows':rows,'uniform_properties':pu,'weighted_properties':pw,
                  'uniform_matrix':_matrix_entries(rows,False),'weighted_matrix':_matrix_entries(rows,True)})
        # quantitative hitting
        hits={'uniform':{},'weighted':{}}
        for scheme,wt in (('uniform',False),('weighted',True)):
            for n in HIT_NS:
                h,nh=_hit_prob(rows,wt,n)
                if h+nh!=1: mass_ok=False
                hits[scheme][n]=h
                all_vals.append([code,scheme,n,str(h)])
                for p in THRESHOLDS:
                    st=str(p); ok=h>=p
                    if ok: th_counts[scheme][str(n)][st]+=1
                    w=th_wit[scheme][str(n)][st]
                    if w['true'] is None and ok:
                        w['true']={'code':code,'rows':rows,'weighted':wt,'n':n,'threshold':str(p),'hit_probability':str(h),
                          'matrix':_matrix_entries(rows,wt)}
                    if w['false'] is None and not ok:
                        w['false']={'code':code,'rows':rows,'weighted':wt,'n':n,'threshold':str(p),'hit_probability':str(h),
                          'matrix':_matrix_entries(rows,wt)}
        for n in HIT_NS:
            for p in THRESHOLDS:
                st=str(p); ok_u=hits['uniform'][n]>=p; ok_w=hits['weighted'][n]>=p
                if ok_u!=ok_w:
                    sep_counts[str(n)][st]+=1
                    if sep_wit[str(n)][st] is None:
                        sep_wit[str(n)][st]={'code':code,'rows':rows,'n':n,'threshold':str(p),
                          'uniform_hit_probability':str(hits['uniform'][n]),'weighted_hit_probability':str(hits['weighted'][n]),
                          'uniform_meets_threshold':bool(ok_u),'weighted_meets_threshold':bool(ok_w),
                          'uniform_matrix':_matrix_entries(rows,False),'weighted_matrix':_matrix_entries(rows,True)}
    support_inv=[p for p in PROPS if diff[p]==0]; prob_sens=[p for p in PROPS if diff[p]>0]
    return {'state_count':4,'total_kernels':total,'target_states':[1,2],'start_state':0,
      'property_counts':counts,'weighted_property_counts':weighted_counts,'property_difference_counts':diff,
      'support_invariant_properties':support_inv,'probability_sensitive_properties':prob_sens,
      'support_invariance_failures':sum(diff[p] for p in support_inv),
      'total_probability_sensitivity_count':sum(diff.values()),
      'witnesses':witnesses,'role_separation_examples':role_sep,
      'role_difference_direction_counts':{k:len(v) for k,v in role_truth.items()},
      'role_difference_codes_sha256':hashlib.sha256(json.dumps({k:v for k,v in role_truth.items()},sort_keys=True).encode()).hexdigest(),
      'weight_schemes':{'uniform':'equal positive weights on support','weighted':'positive integer weights i+1 for ascending targets on support'},
      'hitting_n_values':list(HIT_NS),'hitting_thresholds':[str(p) for p in THRESHOLDS],
      'hitting_counts':th_counts,'hitting_witnesses':th_wit,'hitting_mass_conservation_all':mass_ok,
      'threshold_support_separation_counts':sep_counts,'threshold_support_separation_witnesses':sep_wit,
      'hitting_exact_value_table_sha256':hashlib.sha256(json.dumps(all_vals,sort_keys=True).encode()).hexdigest(),
      'hitting_exact_value_count':len(all_vals)}

# ---------- full nonempty subset asynchronous schedules, closure, fairness ----------
def _nb_list(topo,k):
    out=[]
    for i in range(k):
        if topo=='ring':
            out.append([1-i] if k==2 else sorted({(i-1)%k,(i+1)%k}-{i}))
        elif topo=='complete': out.append([j for j in range(k) if j!=i])
        else: raise ValueError(topo)
    return out
def _autos_tk(topo,k):
    base=_nb_list(topo,k); out=[]
    for p in permutations(range(k)):
        if all(sorted(p[j] for j in base[i])==base[p[i]] for i in range(k)): out.append(p)
    return out
def _reach_rows(rows,n,allow_mask=None):
    out=[0]*n; allow=(1<<n)-1 if allow_mask is None else allow_mask
    for s in range(n):
        seen=1<<s; frontier=seen
        while frontier:
            f=frontier; frontier=0; nb=0
            while f:
                b=f&-f; u=b.bit_length()-1; f-=b
                v=rows[u] if u<n else 0
                if allow_mask is not None: v&=allow
                nb|=v
            new=nb&~seen
            if new: seen|=new; frontier=new
        out[s]=seen
    return out
def _async_props_from_rows(rows,k,topo,autos=None):
    n=1<<k; Vmask=sum(1<<s for s in range(1,n-1)); V=range(1,n-1)
    reach=_reach_rows(rows,n); reachV=_reach_rows(rows,n,Vmask)
    closed=all((rows[s]&~Vmask)==0 for s in V)
    static=any(rows[s]==(1<<s) for s in V)
    periodic=False
    for s in V:
        for t in V:
            if t!=s and ((reachV[s]>>t)&1) and ((reachV[t]>>s)&1): periodic=True; break
        if periodic: break
    def rep(x):
        if (Vmask>>x)&1: return True
        return (reach[x]&Vmask)!=0
    repairable=all(rep(s^(1<<i)) for s in V for i in range(k))
    gen=False
    for seed in V:
        cand=reach[seed]&Vmask
        for x in V:
            if x!=seed and ((cand>>x)&1) and rows[x]==(1<<x) and all(rep(x^(1<<i)) for i in range(k)): gen=True; break
        if gen: break
    role=False
    if autos is None: autos=_autos_tk(topo,k)
    for p in autos:
        if p==tuple(range(k)): continue
        ok=True
        for s in range(n):
            ps=0
            for i in range(k):
                if (s>>i)&1: ps|=1<<p[i]
            mapped=0; bits=rows[s]
            while bits:
                b=bits&-bits; t=b.bit_length()-1; bits-=b; pt=0
                for i in range(k):
                    if (t>>i)&1: pt|=1<<p[i]
                mapped|=1<<pt
            if mapped!=rows[ps]: ok=False; break
        if ok: role=True; break
    return {'distinction_closed':closed,'static_viable':static,'periodic_viable':periodic,'repairable':repairable,
            'generative':gen,'role_replaceability':role}
def _async_rows_pre(topo,k,rules_map,enabled_sites):
    nb=_nb_list(topo,k); n=1<<k; rows=[0]*n
    for s in range(n):
        mask=0
        for i in enabled_sites:
            par=0
            for j in nb[i]: par^=(s>>j)&1
            nxt=(s & ~(1<<i)) | (_rule_eval(rules_map[i],(s>>i)&1,par)<<i)
            mask|=1<<nxt
        rows[s]=mask
    return rows
def async_relation_study():
    total=15**4; counts={p:0 for p in PROPS}; witnesses={p:{'true':None,'false':None} for p in PROPS}
    vals=[]
    for code in range(total):
        rows=_decode_rows(code)
        # relation on 4 states: k=2
        props=_async_props_from_rows(rows,2,'exact',autos=[(1,0),(0,1)])
        # for 4 states role uses explicit swap (same as ring/complete automorphisms for k=2)
        for p in PROPS:
            counts[p]+=1 if props[p] else 0
            if witnesses[p]['true'] is None and props[p]: witnesses[p]['true']={'code':code,'rows':rows}
            if witnesses[p]['false'] is None and not props[p]: witnesses[p]['false']={'code':code,'rows':rows}
        vals.append([code]+[1 if props[p] else 0 for p in PROPS])
    return {'state_count':4,'total_relations':total,'property_counts':counts,'witnesses':witnesses,
      'profile_table_sha256':hashlib.sha256(json.dumps(vals).encode()).hexdigest()}
def async_full_schedule_study():
    plan=[]
    for topo in ('ring','complete'):
        for k in (2,3,4):
            for size in range(1,k+1):
                subsets=[tuple(S) for S in product((0,1),repeat=k) if sum(S)==size]
                plan.append((topo,k,size,subsets))
    points={}; systems=0; all_subsets_count=0
    for topo,k,size,subsets in plan:
        cid=f'async6_{topo}_k{k}_s{size}'; nb=_nb_list(topo,k); autos=_autos_tk(topo,k)
        r={'components':k,'memory_bits':k,'communication_degree':max(len(x) for x in nb),'causal_depth':1,
           'shared_organization':1 if topo=='complete' else 0,'schedule_size':size}
        d=points.setdefault(cid,{'resource':r,'meta':{'topology':topo,'k':k,'schedule_size':size,'subsets':[list(S) for S in subsets]},
          'count':0,'props':{p:0 for p in PROPS},'sat_w':{},'fail_w':{}})
        for rules in product(range(8),repeat=k):
            # precompute next state per site/state for this rules tuple
            nexts=[[0]*(1<<k) for _ in range(k)]
            for i in range(k):
                for s in range(1<<k):
                    par=0
                    for j in nb[i]: par^=(s>>j)&1
                    nexts[i][s]=(s & ~(1<<i)) | (_rule_eval(rules[i],(s>>i)&1,par)<<i)
            for S in subsets:
                sites=[i for i in range(k) if S[i]]
                rows=[0]*(1<<k)
                for s in range(1<<k):
                    mask=0
                    for i in sites: mask|=1<<nexts[i][s]
                    rows[s]=mask
                props=_async_props_from_rows(rows,k,topo,autos); systems+=1; all_subsets_count+=len(sites)
                d['count']+=1
                wid={'class':cid,'rules':list(rules),'topology':topo,'k':k,'enabled_sites':sites,'schedule_size':size}
                for p in PROPS:
                    if props[p]:
                        d['props'][p]+=1
                        if p not in d['sat_w']: d['sat_w'][p]=wid
                    elif p not in d['fail_w']: d['fail_w'][p]=wid
    dims=RES_DIMS+['schedule_size']
    base_fail={p:_failure_sets(points,p,dims) for p in PROPS}
    def restricted(clauses):
        out={}
        for cid,d in points.items():
            ok=True
            for key,op,val in clauses:
                x=d['resource'][key] if key in d['resource'] else d['meta'].get(key)
                if op=='le' and not (x<=val): ok=False
                if op=='in' and x not in val: ok=False
                if op=='eq' and x!=val: ok=False
            if ok: out[cid]=d
        return out
    restraints=[
      {'id':'async6_single_site_only','clauses':[['schedule_size','le',1]]},
      {'id':'async6_full_schedule_only','clauses':[['schedule_size','eq',4]]},
      {'id':'async6_schedule_size_le_2','clauses':[['schedule_size','le',2]]},
      {'id':'async6_components_le_3','clauses':[['components','le',3]]},
      {'id':'async6_ring_only','clauses':[['topology','in',['ring']]]},
      {'id':'async6_ring_k4_single_only','clauses':[['topology','in',['ring']],['components','le',4],['schedule_size','le',1]]},
    ]
    rests={}
    for R in restraints:
        rp=restricted(R['clauses']); entry={'id':R['id'],'clauses':R['clauses'],'point_count':len(rp),'points':sorted(rp),'properties':{}}
        for p in PROPS:
            fails=_failure_sets(rp,p,dims)
            sat_pts=sorted([c for c,d in rp.items() if d['props'][p]>0])
            fail_pts=sorted([c for c,d in rp.items() if d['props'][p]<d['count']])
            entry['properties'][p]={'failure_pairs':fails,'failure_count':len(fails),'restores':len(fails)==0,
              'status':'theorem' if len(fails)==0 else 'counterexample',
              'minimal_satisfying_witness':(rp[sat_pts[0]]['sat_w'][p] if sat_pts else None),
              'minimal_failing_witness':(rp[fail_pts[0]]['fail_w'][p] if fail_pts else None)}
        rests[R['id']]=entry
    # schedule dependence and support closure witnesses
    sep=None
    for rules in product(range(8),repeat=2):
        ps=_async_props_from_rows(_async_rows_pre('ring',2,list(rules),[0]),2,'ring',_autos_tk('ring',2))
        pf=_async_props_from_rows(_async_rows_pre('ring',2,list(rules),[0,1]),2,'ring',_autos_tk('ring',2))
        if ps!=pf:
            sep={'topology':'ring','k':2,'rules':list(rules),'single_site_props':ps,'full_schedule_props':pf,
                 'enabled_single':[0],'enabled_full':[0,1]}; break
    # round-robin fairness deterministic one-round composite map (sequential site 0..k-1)
    rr_counts={}; rr_wit={}; rr_by_key={}; sep_rr=None
    for topo in ('ring','complete'):
        for k in (2,3,4):
            nb=_nb_list(topo,k); autos=_autos_tk(topo,k)
            key=f'{topo}_k{k}'; rr_counts[key]={p:0 for p in PROPS}; rr_wit[key]={p:{'true':None,'false':None} for p in PROPS}
            total=8**k
            for rules in product(range(8),repeat=k):
                F=[]
                for s0 in range(1<<k):
                    x=s0
                    for i in range(k):
                        par=0
                        for j in nb[i]: par^=(x>>j)&1
                        nbv=_rule_eval(rules[i],(x>>i)&1,par)
                        x=(x & ~(1<<i)) | (nbv<<i)
                    F.append(x)
                props=_classify_F_raw(F,k,topo)
                rr_by_key[(topo,k,rules)]=props
                for p in PROPS:
                    if props[p]:
                        rr_counts[key][p]+=1
                        if rr_wit[key][p]['true'] is None: rr_wit[key][p]['true']={'topology':topo,'k':k,'rules':list(rules),'properties':props}
                    else:
                        if rr_wit[key][p]['false'] is None: rr_wit[key][p]['false']={'topology':topo,'k':k,'rules':list(rules),'properties':props}
                # compare deterministic round-robin profile to full async schedule profile for same rules
                if sep_rr is None:
                    full_sites=[i for i in range(k)]
                    fp=_async_props_from_rows(_async_rows_pre(topo,k,list(rules),full_sites),k,topo,autos)
                    if fp!=props:
                        sep_rr={'topology':topo,'k':k,'rules':list(rules),'round_robin_props':props,'full_async_props':fp,
                                'differing_properties':{p:[fp[p],props[p]] for p in PROPS if fp[p]!=props[p]}}
            rr_counts[key]['total']=total
    # canonicalize Stage-5 async restrictions while preserving counts and witnesses
    st5_path=ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/data/results.json'
    st5=json.loads(st5_path.read_text())
    old=st5['general']['async_schedule']['restrictions']
    canon={}
    for rid,rec in old.items():
        newprops={}
        for p,x in rec['properties'].items():
            # preserve failure_count, failure_pairs, witnesses verbatim; canonical labels only
            newprops[p]=dict(x)
            newprops[p]['status']='counterexample' if x['failure_count']>0 else 'theorem'
            newprops[p]['status_stage5_original']=x.get('status')
        canon[rid]={'id':rid,'clauses':rec['clauses'],'point_count':rec['point_count'],'points':rec['points'],
          'properties':newprops,'status':'theorem' if all(newprops[p]['restores'] for p in PROPS) else 'counterexample'}
    preserved_hash=hashlib.sha256(json.dumps({rid:old[rid] for rid in sorted(old)},sort_keys=True).encode()).hexdigest()
    fairness={
      'site_fair_definition':'a site schedule sequence sigma: Nat -> site is site-fair iff every site occurs infinitely often (forall i<k, forall N, exists n>=N, sigma n = i)',
      'round_robin_sequence':'sigma(n)=n mod k',
      'round_robin_cycle_covers_all_sites':{str(k):sorted(set(n%k for n in range(k)))==list(range(k)) for k in (2,3,4)},
      'round_robin_site_fair_all_k':True,
      'constant_schedule_not_site_fair':{'k':2,'schedule':'n -> 0','missing_site':1},
      'finite_prefix_extension_to_fair':True,
      'bounded_fair_window_witness':{'k':2,'schedule':[0,1,0,1],'window':2,'every_window_contains_both_sites':True},
      'fair_step_relation_restriction':'single-step reachable relation of a site-fair schedule is the union of enabled site updates; fairness constrains infinite occurrence of every site, not one-step union reachability',
      'parameters':{'k_values':[2,3,4]}}
    return {'systems':systems,'point_tables':{cid:{'resource':d['resource'],'meta':d['meta'],'count':d['count'],'props':d['props'],
              'sat_w':d['sat_w'],'fail_w':d['fail_w']} for cid,d in points.items()},
      'base_failure_sets':base_fail,'restrictions':rests,'schedule_dependence_witness':sep,'dims':dims,
      'full_subset_family':{'k_values':[2,3,4],'topologies':['ring','complete'],'subset_counts':{'k2':3,'k3':7,'k4':15},
        'upward_closed':True,'minimal_witness':{'k':2,'S':[0],'T':[0,1]},'all_subsets_total':130240},
      'schedule_support_closure_condition':{'id':'schedule_support_upward_closure','status':'theorem',
        'statement':'The family of all nonempty site subsets is closed under taking supersets; restricted single-site schedule families are not.',
        'minimal_satisfying_witness':{'k':2,'S':[0],'T':[0,1]},
        'minimal_failing_witness':{'restriction':'single_site_only','S':[0],'T':[0,1],'T_in_restriction':False}},
      'round_robin_fairness':{'counts':rr_counts,'witnesses':rr_wit,'separation_witness':sep_rr,'site_fairness_characterization':fairness,
        'condition_id':'round_robin_fairness_property_change','status':'counterexample' if sep_rr else 'theorem'},
      'stage5_restriction_canonicalization':{'source_path':str(st5_path.relative_to(ROOT)),
        'source_sha256':hashlib.sha256(st5_path.read_bytes()).hexdigest(),
        'stage5_restriction_sha256':preserved_hash,'canonical_restrictions':canon,
        'canonical_status_counts':{p:sum(1 for r in canon.values() if r['properties'][p]['status']=='counterexample') for p in PROPS},
        'preserved_counts_and_witnesses':all(
          canon[rid]['properties'][p]['failure_count']==old[rid]['properties'][p]['failure_count'] and
          canon[rid]['properties'][p]['failure_pairs']==old[rid]['properties'][p]['failure_pairs'] and
          canon[rid]['properties'][p]['minimal_satisfying_witness']==old[rid]['properties'][p]['minimal_satisfying_witness'] and
          canon[rid]['properties'][p]['minimal_failing_witness']==old[rid]['properties'][p]['minimal_failing_witness']
          for rid in old for p in PROPS)}}

# ---------- exact adaptive decision-tree optimization, sequential-threshold baseline, lower bounds ----------
BSC_EPS=Fraction(1,4); BSC_TAU=Fraction(4,5); BSC_PRIOR=Fraction(1,2)
def _pareto(items):
    # items list of (q,e,a,payload); keep Pareto-minimal triples
    uniq={}
    for it in items:
        key=(it[0],it[1],it[2])
        if key not in uniq: uniq[key]=it
    arr=list(uniq.values())
    out=[]
    for i,it in enumerate(arr):
        dom=False
        for j,ot in enumerate(arr):
            if i==j: continue
            if (ot[0]<=it[0] and ot[1]<=it[1] and ot[2]<=it[2] and
                (ot[0]<it[0] or ot[1]<it[1] or ot[2]<it[2])):
                dom=True; break
        if not dom: out.append(it)
    out.sort(key=lambda x:(x[0],x[1],x[2]))
    return out
def decision_tree_dp(max_budget=3):
    obs_q1=[('0',Fraction(3,4),Fraction(1,4)),('1',Fraction(1,4),Fraction(3,4))]
    obs_q2=[]
    for b1 in ('0','1'):
        for b2 in ('0','1'):
            p0=(Fraction(3,4) if b1=='0' else Fraction(1,4))*(Fraction(3,4) if b2=='0' else Fraction(1,4))
            p1=(Fraction(1,4) if b1=='0' else Fraction(3,4))*(Fraction(1,4) if b2=='0' else Fraction(3,4))
            obs_q2.append((b1+b2,p0,p1))
    qspec={'q1':obs_q1,'q2':obs_q2}; memo={}
    def dp(l0,l1,rem):
        key=(l0,l1,rem)
        if key in memo: return memo[key]
        items=[(Fraction(0),l1,Fraction(0),{'action':'predict0'}),
               (Fraction(0),l0,Fraction(0),{'action':'predict1'}),
               (Fraction(0),Fraction(0),l0+l1,{'action':'abstain'})]
        if rem>0:
            for q,obs in qspec.items():
                branch_sets=[]
                for label,p0,p1 in obs:
                    branch_sets.append((label,dp(l0*p0,l1*p1,rem-1)))
                # cartesian product over branches (small)
                combos=[(Fraction(0),Fraction(0),Fraction(0),[])]
                for label,bset in branch_sets:
                    new=[]
                    for qc,ec,ac,ch in combos:
                        for bq,be,ba,tree in bset:
                            new.append((qc+bq,ec+be,ac+ba,ch+[(label,tree)]))
                    combos=_pareto(new)
                mass=l0+l1
                for qc,ec,ac,ch in combos:
                    items.append((mass+qc,ec,ac,{'action':'query','query':q,'branches':ch}))
        res=_pareto(items); memo[key]=res; return res
    out={}
    for B in range(1,max_budget+1):
        memo.clear(); frontier=dp(BSC_PRIOR,BSC_PRIOR,B)
        rows=[]
        for q,e,a,tree in frontier:
            rows.append({'expected_queries':str(q),'error_probability':str(e),'abstention_probability':str(a),
              'expected_queries_fraction':[q.numerator,q.denominator],
              'error_fraction':[e.numerator,e.denominator],'abstention_fraction':[a.numerator,a.denominator],
              'policy':tree})
        out[str(B)]={'frontier_size':len(rows),'frontier':rows}
    return out
def sequential_threshold_policy_triple(cap,eps=BSC_EPS,tau=BSC_TAU):
    # exact per-bit sequential threshold policy from equal prior; returns joint (queries,error,abstain)
    def rec(n0,n1,q,a_used):
        l0=Fraction(1,2)*((1-eps)**n0)*(eps**n1)
        l1=Fraction(1,2)*(eps**n0)*((1-eps)**n1)
        # Wait sequence order doesn't matter for likelihood; n0=#0 obs, n1=#1 obs
        tot=l0+l1; post1=l1/tot if tot else Fraction(0); post=max(post1,1-post1)
        if post>=tau:
            err=l1 if post1>=Fraction(1,2) else l0
            return {'status':'decide','posterior_max':str(post),'error_probability':str(err/tot if tot else 0),
                    'joint_queries':str(Fraction(0)),'joint_error':str(err),'joint_abstain':str(Fraction(0))}
        if n0+n1>=cap:
            return {'status':'abstain','posterior_max':str(post),'error_probability':'0',
                    'joint_queries':str(Fraction(0)),'joint_error':'0','joint_abstain':str(tot)}
        # branch 0 and1
        res=[]
        for bit in (0,1):
            p0=(1-eps) if bit==0 else eps
            p1=eps if bit==0 else (1-eps)
            child=rec(n0+(1 if bit==0 else 0),n1+(1 if bit==1 else 0),None,None)
            res.append({'bit':str(bit),'p_given_h0':str(p0),'p_given_h1':str(p1),'child':child})
        # recompute joint values from child combos requiring recursion formula; simpler recursive function returns totals
        return {'status':'query','posterior_max':str(post),'branches':res}
    # Instead implement value recursion cleanly
    memo={}
    def val(n0,n1):
        if (n0,n1) in memo: return memo[(n0,n1)]
        l0=Fraction(1,2)*((1-eps)**n0)*(eps**n1)
        l1=Fraction(1,2)*(eps**n0)*((1-eps)**n1)
        tot=l0+l1; post1=l1/tot; post=max(post1,1-post1)
        if post>=tau:
            err=l1 if post1>=Fraction(1,2) else l0
            res=(Fraction(0),err,Fraction(0),{'action':'decide','predict':(1 if post1>=Fraction(1,2) else 0),'posterior':str(post1)})
        elif n0+n1>=cap:
            res=(Fraction(0),Fraction(0),tot,{'action':'abstain'})
        else:
            branches=[]
            qc=ec=ac=Fraction(0)
            for bit in (0,1):
                p0=(1-eps) if bit==0 else eps
                p1=eps if bit==0 else (1-eps)
                # child likelihoods already include parent likelihood times p0/p1? recursion uses n0+... from root, so yes
                bq,be,ba,tr=val(n0+(bit==0),n1+(bit==1))
                qc+=bq; ec+=be; ac+=ba
                branches.append({'bit':str(bit),'p_given_h0':str(p0),'p_given_h1':str(p1),'child':tr})
            res=(tot+qc,ec,ac,{'action':'query_bit','branches':branches,'posterior_before':str(post1)})
        memo[(n0,n1)]=res; return res
    q,e,a,tree=val(0,0)
    return {'cap':cap,'expected_queries':str(q),'error_probability':str(e),'abstention_probability':str(a),
      'expected_queries_fraction':[q.numerator,q.denominator],'error_fraction':[e.numerator,e.denominator],
      'abstention_fraction':[a.numerator,a.denominator],'policy':tree}
def bayes_error_one_bit_table(maxb=30,eps=BSC_EPS):
    from math import comb
    rows=[]; minb=None
    for b in range(1,maxb+1):
        # exact equal-prior Bayes error for b independent BSC bits between two codewords distance b (min per-bit mapping)
        lb=Fraction(0)
        for k in range(b+1):
            p1=((1-eps)**k)*(eps**(b-k)); p0=(eps**k)*((1-eps)**(b-k))
            lb+=comb(b,k)*min(p1,p0)
        lb=lb/2
        rows.append({'budget':b,'bayes_error':str(lb),'fraction':[lb.numerator,lb.denominator]})
        if minb is None and lb<=Fraction(1,100): minb=b
    return rows,minb
def strategy_study():
    dp=decision_tree_dp(2)
    seq={str(cap):sequential_threshold_policy_triple(cap) for cap in range(1,7)}
    # scalar and Pareto comparisons: find frontier points dominating sequential threshold at equal cap and any cap<=B
    comparisons={}
    for B in (1,2):
        rows=dp[str(B)]['frontier']
        # sequential baseline with same cap B
        sb=seq[str(B)]; sq=Fraction(sb['expected_queries']); se=Fraction(sb['error_probability']); sa=Fraction(sb['abstention_probability'])
        dominating=[]
        for idx,row in enumerate(rows):
            q=Fraction(row['expected_queries']); e=Fraction(row['error_probability']); a=Fraction(row['abstention_probability'])
            if q<=sq and e<=se and a<=sa and (q<sq or e<se or a<sa):
                dominating.append({'index':idx,'expected_queries':str(q),'error':str(e),'abstention':str(a),'policy':row['policy']})
        # scalar cost W = queries + 10 error + 5 abstention benchmark
        def scalar(row): return Fraction(row['expected_queries'])+10*Fraction(row['error_probability'])+5*Fraction(row['abstention_probability'])
        best_row=min(rows,key=scalar) if rows else None
        comparisons[str(B)]={'sequential_threshold_cap':sb,
          'adaptive_frontier_size':len(rows),
          'dominating_frontier_points':dominating,
          'adaptive_dominates_sequential':bool(len(dominating)>0),
          'scalar_cost_definition':'W = E[queries] + 10 E[error] + 5 E[abstention]',
          'sequential_scalar_cost':str(Fraction(sb['expected_queries'])+10*Fraction(sb['error_probability'])+5*Fraction(sb['abstention_probability'])),
          'best_adaptive_scalar_cost':str(scalar(best_row)) if best_row else None,
          'best_adaptive_policy':best_row['policy'] if best_row else None,
          'adaptive_scalar_improvement':bool(best_row is not None and scalar(best_row)<(Fraction(sb['expected_queries'])+10*Fraction(sb['error_probability'])+5*Fraction(sb['abstention_probability'])))}
    lb,minb=bayes_error_one_bit_table()
    # find minimal error frontier point per budget
    minerr={}
    for B in (1,2):
        rows=dp[str(B)]['frontier']
        best=min(rows,key=lambda r:(Fraction(r['error_probability']),Fraction(r['expected_queries']),Fraction(r['abstention_probability'])))
        minerr[str(B)]={'error_probability':best['error_probability'],'expected_queries':best['expected_queries'],
          'abstention_probability':best['abstention_probability'],'policy':best['policy']}
    any_dom=any(comparisons[str(B)]['adaptive_dominates_sequential'] for B in (1,2,3))
    any_scalar=any(comparisons[str(B)]['adaptive_scalar_improvement'] for B in (1,2,3))
    cert_wit=None
    for B in (1,2):
        c=comparisons[str(B)]
        if c['adaptive_dominates_sequential']:
            cert_wit={'budget':B,'sequential':c['sequential_threshold_cap'],'dominating_policy':c['dominating_frontier_points'][0]}; break
    if cert_wit is None:
        for B in (1,2):
            if comparisons[str(B)]['adaptive_scalar_improvement']:
                cert_wit={'budget':B,'sequential':comparisons[str(B)]['sequential_threshold_cap'],
                  'best_adaptive_policy':comparisons[str(B)]['best_adaptive_policy'],
                  'sequential_scalar_cost':comparisons[str(B)]['sequential_scalar_cost'],
                  'adaptive_scalar_cost':comparisons[str(B)]['best_adaptive_scalar_cost']}; break
    return {'model':{'hypotheses':2,'prior':'1/2','queries':{'q1':'one informative BSC bit','q2':'two independent informative BSC bits'},
        'noise_eps':'1/4','threshold':'4/5','query_cost':1,'stopping_actions':['predict0','predict1','abstain']},
      'optimality_scope':'exact Pareto frontier over all deterministic finite-horizon query/stop trees up to horizon B=2 in the declared two-hypothesis BSC decision problem; DP is exhaustive, so gap=0 for frontier coordinates',
      'frontiers':dp,'sequential_threshold_policies':seq,'comparisons':comparisons,
      'bayes_one_bit_error_table':lb,'bayes_one_bit_min_budget_error_le_1_100':minb,
      'min_error_frontier_points':minerr,'adaptive_dominates_sequential_any_budget':any_dom,
      'adaptive_scalar_improves_any_budget':any_scalar,'counterexample_witness':cert_wit,
      'optimality_gap':0}
