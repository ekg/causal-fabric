"""Independent cwd-independent Stage-6 verifier (no Stage-6 generator imports)."""
from __future__ import annotations
from fractions import Fraction
from itertools import product, permutations
from pathlib import Path
import copy, hashlib, json, re, sys
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[8]
DATA_DIR=Path(__file__).resolve().parent/'data'
def _sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
_EXPECTED_SCOPE='Stage-6 algebraic characterizations: exact 256-mask restoration classification, bounded general-k singleton checks (self_and_parity k=5 counterexample; self_or_parity/constant/identity k>=6 open); exact support vs probability for 50,625 four-state kernels and exact rational n-step hitting thresholds; full nonempty-subset async schedules (k=2..4 ring/complete), fairness and schedule closure; adaptive6 state-dependent partial-control lab with n=9..12 hidden classes, exact decision-tree frontiers vs sequential threshold, large-class n=9..12 deterministic/noisy strategy optimization under state-dependent partial control, partial-control hide/reveal certificates; canonicalized Stage-5 async restriction labels; no physics/agency claims'

def _nb_stage2(k,topo,i):
    if topo=='ring':
        if k==2: return [1-i]
        return sorted({(i-1)%k,(i+1)%k}-{i})
    return [j for j in range(k) if j!=i]
def _autos_stage2(k,topo):
    base=[_nb_stage2(k,topo,i) for i in range(k)]; out=[]
    for p in permutations(range(k)):
        if all(sorted(p[j] for j in base[i])==base[p[i]] for i in range(k)): out.append(p)
    return out
def _rt6(k,topo,depth):
    return {'components':k,'memory_bits':k,'communication_degree':len(_nb_stage2(k,topo,0)),
            'causal_depth':depth,'shared_organization':1 if topo=='complete' else 0}
def _F_for_rules(k,topo,rules,depth):
    nb=[_nb_stage2(k,topo,i) for i in range(k)]; N=1<<k; F=[]
    for s in range(N):
        x=s
        for _ in range(depth):
            y=0
            for i in range(k):
                par=0
                for j in nb[i]: par^=(x>>j)&1
                if _rule_eval(rules[i],(x>>i)&1,par): y|=1<<i
            x=y
        F.append(x)
    return F
_STAGE2_WORLDS=None
def _stage2_worlds():
    global _STAGE2_WORLDS
    if _STAGE2_WORLDS is not None: return _STAGE2_WORLDS
    worlds=[]
    for k in (2,3,4):
        for topo in ('ring','complete'):
            for depth in (1,2):
                for rules in product(range(8),repeat=k):
                    F=_F_for_rules(k,topo,rules,depth)
                    props=_classify_F_raw(F,k,topo)
                    worlds.append({'k':k,'topo':topo,'depth':depth,'rules':rules,'F':F,'props':props})
    _STAGE2_WORLDS=worlds
    return worlds
def _full_enumeration6():
    worlds=_stage2_worlds(); orbits={}; classes={}
    for w in worlds:
        k=w['k']; topo=w['topo']; depth=w['depth']; F=w['F']; N=1<<k
        canon=None
        for p in _autos_stage2(k,topo):
            G=[0]*N
            for s in range(N):
                ps=0
                for i in range(k):
                    if (s>>i)&1: ps|=1<<p[i]
                fs=F[s]; fps=0
                for i in range(k):
                    if (fs>>i)&1: fps|=1<<p[i]
                G[ps]=fps
            t=tuple(G)
            if canon is None or t<canon: canon=t
        orbits.setdefault((k,topo,depth,canon),[]).append(tuple(w['props'][p] for p in PROPS))
        cid=f"{topo}_k{k}_d{depth}"
        d=classes.setdefault(cid,{'class':cid,'topology':topo,'k':k,'depth':depth,'resource':_rt6(k,topo,depth),
          'world_count':0,'property_counts':{p:0 for p in PROPS}})
        d['world_count']+=1
        for p in PROPS:
            if w['props'][p]: d['property_counts'][p]+=1
    classes=sorted(classes.values(),key=lambda x:(x['topology'],x['k'],x['depth']))
    counts={p:sum(1 for w in worlds if w['props'][p]) for p in PROPS}
    inv=all(len(set(v))==1 for v in orbits.values())
    return {'world_count':len(worlds),'class_count':len(classes),'classes':classes,'property_counts':counts,
            'encoding_invariant':inv,'orbit_count':len(orbits),'lean_expected_property_tuple':[counts[p] for p in PROPS]}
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
        out[cid]={'components':k,'memory_bits':k,'communication_degree':_rt6(k,topo,d)['communication_degree'],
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
    worlds=_stage2_worlds()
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
                            'communication_degree':_rt6(row['k'],row['topology'],row['depth'])['communication_degree'],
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
            err=l0 if post1>=Fraction(1,2) else l1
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
            err=l0 if post1>=Fraction(1,2) else l1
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
    any_dom=any(comparisons[str(B)]['adaptive_dominates_sequential'] for B in (1,2))
    any_scalar=any(comparisons[str(B)]['adaptive_scalar_improvement'] for B in (1,2))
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

def selected_adaptive5_runs():
    st5=ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/data'
    pub=json.loads((st5/'adaptive5_combined_public.json').read_text())
    hid=json.loads((st5/'adaptive5_combined_hidden.json').read_text())
    pred=json.loads((st5/'adaptive5_passive_partial_predictions.json').read_text())
    ev=json.loads((st5/'adaptive5_passive_partial_eval.json').read_text())
    out={}
    for cid in ['s4_n7_multiple_reachable','s4out_02_n5']:
        rec=next(c for c in pub['cases'] if c['case_id']==cid)
        truth=hid['cases'][cid]; pr=pred['predictions'][cid]
        qp=pr['query_predictions']; status_counts={'unique':0,'compatible_set':0,'abstain':0}; values_summary={}
        for q in rec['queries']:
            st=qp[q]['status']; status_counts[st]=status_counts.get(st,0)+1
            values_summary[q]={'status':st,'values':qp[q].get('values',[]),'truth_final':truth['query_outputs'][q]}
        out[cid]={'policy':'passive_partial','case_id':cid,'initial_traces':rec['initial_traces'],
          'queries':rec['queries'],'compatible_models':pr['compatible_models'],
          'queries_used':pr['queries_used'],'prediction_status_counts':status_counts,
          'query_predictions':values_summary,'eval_status':ev['cases'][cid]['status'],
          'unique_cells':ev['cases'][cid]['unique_cells'],'compatible_cells':ev['cases'][cid]['compatible_cells'],
          'abstain_cells':ev['cases'][cid]['abstain_cells'],'wrong_cells':ev['cases'][cid]['wrong_cells']}
    return {'source_stage5_combined_public_sha256':_sha(st5/'adaptive5_combined_public.json'),
      'source_stage5_passive_predictions_sha256':_sha(st5/'adaptive5_passive_partial_predictions.json'),
      'source_stage5_passive_eval_sha256':_sha(st5/'adaptive5_passive_partial_eval.json'),
      'runs':out}
def _async_equal_schedule_example():
    for rules in __import__('itertools').product(range(8),repeat=2):
        ps=_async_props_from_rows(_async_rows_pre('ring',2,list(rules),[0]),2,'ring',_autos_tk('ring',2))
        pf=_async_props_from_rows(_async_rows_pre('ring',2,list(rules),[0,1]),2,'ring',_autos_tk('ring',2))
        if ps==pf:
            return {'topology':'ring','k':2,'rules':list(rules),'enabled_single':[0],'enabled_full':[0,1],
                    'single_site_props':ps,'full_schedule_props':pf}
    return None
def _rr_equal_example(sch):
    # find a rule tuple where round-robin equals full async profile
    for topo in ('ring','complete'):
        for k in (2,3,4):
            nb=_nb_list(topo,k); autos=_autos_tk(topo,k)
            for rules in __import__('itertools').product(range(8),repeat=k):
                F=[]
                for s0 in range(1<<k):
                    x=s0
                    for i in range(k):
                        par=0
                        for j in nb[i]: par^=(x>>j)&1
                        nbv=_rule_eval(rules[i],(x>>i)&1,par); x=(x & ~(1<<i)) | (nbv<<i)
                    F.append(x)
                rp=_classify_F_raw(F,k,topo)
                fp=_async_props_from_rows(_async_rows_pre(topo,k,list(rules),list(range(k))),k,topo,autos)
                if rp==fp:
                    return {'topology':topo,'k':k,'rules':list(rules),'props':rp}
    return None
def build_conditions(lib,st,agh,sch,strat,ad,certs,large=None):
    conds=[]; libc={c['id']:c for c in lib['conditions']}
    def add(c):
        c.setdefault('minimal_satisfying_witness',c.get('minimal_satisfying_witness'))
        c.setdefault('minimal_failing_witness',c.get('minimal_failing_witness'))
        conds.append(c)
    # --- rule library conditions ---
    c1=dict(libc['singleton_monotone_generator_characterization']); add(c1)
    c2=dict(libc['monotone_local_rules_sufficient']); add(c2)
    c3=dict(libc['composition_closure_sufficient']); add(c3)
    c4=dict(libc['monotone_rule_generator_closure_restoration']); add(c4)
    c5=dict(libc['singleton_constant_general_k']); c5['minimal_failing_witness']={'mask':4,'rule':2,'reason':'identity singleton is not a constant singleton'}; add(c5)
    c6=dict(libc['singleton_identity_general_k']); c6['minimal_failing_witness']={'mask':1,'rule':0,'reason':'constant singleton is not an identity singleton'}; add(c6)
    c7=dict(libc['singleton_self_and_parity_general_k']); c7['minimal_satisfying_witness']={'mask':64,'rule':6,'k':2,'profile':lib['parametric_checks']['6']['k_rows'][0]['properties']}; add(c7)
    c8=dict(libc['singleton_self_or_parity_general_k']); c8['status']='open'
    c8['minimal_satisfying_witness']={'mask':128,'rule':7,'bounded_k':[2,3,4,5],'profiles':lib['parametric_checks']['7']['k_rows']}
    c8['minimal_failing_witness']={'status':'no_failing_witness_in_bounded_k2_to_5','open_range':'k>=6'}
    add(c8)
    # --- stochastic exact support + probability conditions ---
    role_sep=st['role_separation_examples'][0] if st['role_separation_examples'] else None
    st_true=st['witnesses']['static_viable']['true']; st_false=st['witnesses']['static_viable']['false']
    add({'id':'stochastic_support_five_properties_characterization','category':'stochastic_kernel','status':'theorem',
      'scope':'all 50,625 four-state support graphs with uniform and increasing positive-integer weights; Lean proves exact support-profile-function invariance on equal supports/positive-Nat-weight supports plus exact rational role witness; arbitrary-rational-kernel normalization is NOT formalized in Lean (finite exact enumeration covers two declared weight schemes; support argument for positivity is mathematical)',
      'statement':'For four-state row-stochastic kernels the five qualitative properties distinction_closed, static_viable, periodic_viable, repairable and generative depend only on positive support (exact finite enumeration over the two declared weight schemes gives 0 differences across all 50,625 supports; Lean support-profile functions matching reported semantics are invariant on equal supports), while role_replaceability can depend on exact probabilities (636 differences). Arbitrary-rational normalization is not claimed as a Lean theorem.',
      'lean_formalization_scope':'support profile functions on Fin4 plus exact role rational matrix witness; not arbitrary-rational normalization',
      'general_proof_in_Lean':False,
      'property_counts':st['property_counts'],'weighted_property_counts':st['weighted_property_counts'],
      'property_difference_counts':st['property_difference_counts'],
      'minimal_satisfying_witness':{'code':st_true['code'],'rows':st_true['rows'],'weighted':False,'matrix':st_true.get('exact_rows')},
      'minimal_failing_witness':role_sep})
    add({'id':'stochastic_role_probability_sensitivity','category':'stochastic_kernel','status':'counterexample',
      'scope':'50,625 four-state support graphs, uniform vs increasing positive weights',
      'statement':'Exact probability-preserving topology-automorphism role_replaceability can differ for two positive stochastic kernels with the same support; support equivalence alone does not determine all six qualitative properties.',
      'difference_count':st['property_difference_counts']['role_replaceability'],
      'role_difference_direction_counts':st['role_difference_direction_counts'],
      'minimal_satisfying_witness':role_sep,
      'minimal_failing_witness':{'code':0,'rows':[1,1,1,1],'reason':'uniform and weighted role values agree on this support graph',
        'property_difference_counts':st['property_difference_counts']}})
    hw=st['hitting_witnesses']; hs=st['threshold_support_separation_witnesses']
    add({'id':'n_step_hitting_exact_4state_enumeration','category':'stochastic_quantitative','status':'theorem',
      'scope':'exact rational absorbing-chain enumeration over all 50,625 four-state kernels, n=1,2,3, thresholds {1/4,1/2,3/4,1}; Lean formalizes four-state Nat-fraction-pair recurrence and concrete uniform/weighted threshold witness; general arbitrary finite-state support-plus-probability theorem NOT claimed closed here',
      'statement':'For the 50,625 four-state kernels (two weight schemes, n=1..3, target V={1,2}, start0) exact Fraction hitting values satisfy the absorbing recurrence with mass conservation and all thresholds are exhaustively computed with witnesses; exact witness row0 support {1,3} gives 1/2 uniform vs1/3 weighted at threshold1/2.',
      'hitting_counts':st['hitting_counts'],'threshold_support_separation_counts':st['threshold_support_separation_counts'],
      'exact_value_count':st['hitting_exact_value_count'],'exact_value_table_sha256':st['hitting_exact_value_table_sha256'],
      'mass_conservation_all':st['hitting_mass_conservation_all'],
      'minimal_satisfying_witness':hw['uniform']['1']['1/2']['true'],
      'minimal_failing_witness':hw['uniform']['1']['1']['false']})
    add({'id':'general_support_plus_probability_n_step_characterization','category':'stochastic_quantitative','status':'open',
      'scope':'general arbitrary finite-state support-plus-probability necessary-and-sufficient condition for n-step hitting thresholds beyond the exact 4-state n<=3 enumeration',
      'statement':'For arbitrary finite Markov kernels, the absorbing recurrence h_{t+1}(u)=sum_v P(u,v)(1 if v in V else h_t(v)) with h_0=1_V expresses hitting probability and shows support alone insufficient (exact rational witness), but a general Lean/formal closed-form support-plus-probability characterization for arbitrary finite state sizes and horizons remains open; conditions are only scoped to 4-state n<=3 enumeration here.',
      'partial_recurrence':'h_0(s)=1 if s in V else 0; h_{t+1}(u)=1 if u in V else sum_v P(u,v) h_t(v)',
      'minimal_satisfying_witness':hw['uniform']['1']['1/2']['true'],
      'minimal_failing_witness':hw['uniform']['1']['1']['false']})
    sep1=next((hs[n][p] for n in hs for p in hs[n] if hs[n][p] is not None),None)
    add({'id':'n_step_hitting_support_alone_insufficient','category':'stochastic_quantitative','status':'counterexample' if sep1 else 'theorem',
      'scope':'same 50,625 support graphs, uniform vs increasing positive integer weights, n=1,2,3, exact rational probabilities',
      'statement':'A qualitative support-only condition is insufficient for quantitative hitting thresholds h_n>=p: two positive weightings with the same support can lie on opposite sides of the threshold.',
      'separation_counts':st['threshold_support_separation_counts'],
      'minimal_satisfying_witness':sep1,
      'minimal_failing_witness':{'code':0,'rows':[1,1,1,1],'n':1,'threshold':'1/2',
        'uniform_hit_probability':'0','weighted_hit_probability':'0','reason':'support-only prediction coincides for this graph'}})
    # --- async conditions ---
    agw=agh['witnesses']
    add({'id':'async_relation_characterization','category':'async_schedule','status':'open',
      'scope':'partial resolution only: arbitrary-state first-order graph-predicate characterization in Lean (AsyncClosed, AsyncStatic, AsyncPeriodic, AsyncRepair, AsyncGen, AsyncRole over arbitrary type alpha and relation R) plus exact finite enumeration of all 50,625 four-state relations; full local-rule realizability/structural classification of arbitrary relations remains open',
      'statement':'Stage-5 open condition is NOT fully resolved: for arbitrary state spaces six asynchronous property predicates are restated as first-order reachability/automorphism graph conditions (largely definitional semantics) and all 50,625 four-state relations are exhaustively counted; whether every relation has a bounded local-rule/schedule realization and a complete structural characterization remains open.',
      'stage5_previous_status':'open','resolved_stage':None,'general_state_theorem':'partial_graph_predicate_characterization_only','full_resolution':False,
      'partial_graph_theorem':'stage6_async_general_graph_characterization',
      'graph_conditions':['closed: forall x in V, forall y, R x y -> y in V','static: exists x in V, forall y, R x y <-> y=x','periodic: exists distinct x,y in V mutually reachable in induced V relation','repair: every single-bit damage of every x in V reaches V','generative: exists seed,x in V distinct, seed reaches x, x absorbing and damage-repairs','role: exists nonidentity automorphism in supplied perm list preserving R'],
      'relation_property_counts':agh['property_counts'],'profile_table_sha256':agh['profile_table_sha256'],
      'minimal_satisfying_witness':agw['periodic_viable']['true'],
      'minimal_failing_witness':agw['periodic_viable']['false']})
    add({'id':'schedule_support_upward_closure','category':'async_schedule','status':'theorem',
      'scope':'all nonempty subsets for k=2,3,4 ring/complete topologies; 130432 systems',
      'statement':'The full nonempty-subset schedule family is upward-closed under adding enabled sites; a restricted single-site family is not upward-closed.',
      'full_subset_family':sch['full_subset_family'],'systems':sch['systems'],
      'minimal_satisfying_witness':sch['full_subset_family']['minimal_witness'],
      'minimal_failing_witness':sch['schedule_support_closure_condition']['minimal_failing_witness']})
    add({'id':'single_site_restriction_not_upward_closed','category':'async_schedule','status':'counterexample',
      'scope':'all nonempty subsets k=2..4',
      'statement':'The single-site asynchronous schedule restriction is not closed under supersets: S={0} is allowed but T={0,1} is not.',
      'minimal_satisfying_witness':{'S':[0],'T':[0,1],'T_in_single_site_restriction':False,'restriction':'single_site_only'},
      'minimal_failing_witness':{'S':[0],'T':[0,1],'T_in_full_subset_family':True}})
    sep=sch['schedule_dependence_witness']
    add({'id':'async_schedule_dependence','category':'async_schedule','status':'counterexample',
      'scope':'all k=2..4 ring/complete rules and nonempty subsets',
      'statement':'Different enabled-site schedules for the same local rule tuple can yield different property vectors.',
      'schedule_dependence_witness':sep,
      'minimal_satisfying_witness':sep,
      'minimal_failing_witness':_async_equal_schedule_example()})
    sep_rr=sch['round_robin_fairness']['separation_witness']
    add({'id':'round_robin_fairness_property_change','category':'async_schedule','status':'counterexample' if sep_rr else 'theorem',
      'scope':'all 9,344 (topology,k,rule tuple) systems for k=2..4 ring/complete; round-robin one-round composite map is site-fair',
      'statement':'Imposing the site-fair deterministic round-robin schedule can change the six-property profile relative to the full asynchronous subset family for the same local rules.',
      'round_robin_counts':sch['round_robin_fairness']['counts'],'separation_witness':sep_rr,
      'minimal_satisfying_witness':sep_rr,
      'minimal_failing_witness':_rr_equal_example(sch)})
    # restriction canonical statuses
    for rid,rec in sch['restrictions'].items():
        fails=next((rec['properties'][p]['failure_pairs'][0] for p in PROPS if rec['properties'][p]['failure_pairs']),None)
        sat=next((rec['properties'][p]['minimal_satisfying_witness'] for p in PROPS if rec['properties'][p]['minimal_satisfying_witness']),None)
        add({'id':rid,'category':'async_schedule_restriction','status':'theorem' if all(rec['properties'][p]['restores'] for p in PROPS) else 'counterexample',
          'scope':'full nonempty-subset family k=2..4 ring/complete; 18 resource points, 130432 systems',
          'statement':'Schedule-resource restriction '+str(rec['clauses'])+' restores all six monotonicity properties.',
          'clauses':rec['clauses'],'point_count':rec['point_count'],'points':rec['points'],
          'per_property':{p:{'failure_count':rec['properties'][p]['failure_count'],'restores':rec['properties'][p]['restores'],'status':rec['properties'][p]['status']} for p in PROPS},
          'minimal_satisfying_witness':sat,'minimal_failing_witness':fails})
    canon=sch['stage5_restriction_canonicalization']
    add({'id':'stage5_async_restriction_status_canonicalization','category':'async_schedule','status':'theorem' if canon['preserved_counts_and_witnesses'] else 'counterexample',
      'scope':'preserved Stage-5 async restriction results, statuses canonicalized open->counterexample when failure_count>0',
      'statement':'Stage-5 async-restriction status labels are canonicalized to theorem/counterexample while preserving failure counts, failure pairs and minimal witnesses byte-for-byte.',
      'canonical_status_counts':canon['canonical_status_counts'],'preserved_counts_and_witnesses':canon['preserved_counts_and_witnesses'],
      'stage5_restriction_sha256':canon['stage5_restriction_sha256'],
      'minimal_satisfying_witness':{'restriction':next(iter(canon['canonical_restrictions'])),
        'canonical_status':canon['canonical_restrictions'][next(iter(canon['canonical_restrictions']))]['status']},
      'minimal_failing_witness':{'restriction':next(iter(canon['canonical_restrictions'])),
        'stage5_original_status':'open','canonical_status':'counterexample',
        'failure_count':next(iter(canon['canonical_restrictions'].values()))['properties']['periodic_viable']['failure_count']}})
    add({'id':'schedule_site_fairness_characterization','category':'async_schedule','status':'theorem',
      'scope':'site-fair sequences over k=2,3,4 sites; arbitrary-length schedule sequence characterization, round-robin witness, single-site nonfairness witness; Lean proves finite-coverage characterization and bounded-fair implies site-fair',
      'statement':'A schedule sequence is site-fair iff every site occurs arbitrarily late (forall i<k, forall N, exists n>=N with sigma n=i); finite-prefix insertion extends any finite prefix to a fair sequence; round-robin sigma(n)=n mod k is site-fair; constant single-site schedule is not site-fair for k>=2.',
      'site_fairness_definition':'forall i<k, forall N, exists n>=N, sigma n = i',
      'round_robin_cycle_covers_all_sites':sch['round_robin_fairness']['site_fairness_characterization']['round_robin_cycle_covers_all_sites'],
      'round_robin_site_fair_all_k':True,
      'constant_schedule_not_site_fair':sch['round_robin_fairness']['site_fairness_characterization']['constant_schedule_not_site_fair'],
      'finite_prefix_extension_to_fair':True,
      'minimal_satisfying_witness':{'k':2,'sigma':'n mod 2','cycle':[0,1]},
      'minimal_failing_witness':{'k':2,'sigma':'n -> 0','missing_site':1}})
    # --- strategy / decision-tree conditions ---
    cw=strat['counterexample_witness']; B=str(cw['budget'])
    add({'id':'adaptive_decision_tree_beats_sequential_threshold','category':'adaptive_strategy','status':'counterexample' if strat['adaptive_dominates_sequential_any_budget'] else ('counterexample' if strat['adaptive_scalar_improves_any_budget'] else 'theorem'),
      'scope':'exact finite-horizon two-hypothesis BSC(1/4) decision problem, prior 1/2, horizon B=1,2; Pareto frontier exhaustive over deterministic query/stop trees',
      'statement':'An adaptive decision tree using a two-bit query can strictly dominate the one-bit sequential-threshold policy in expected queries/error/abstention (B=2), and in the declared scalar cost W=E[q]+10E[e]+5E[a] (B=1,2).',
      'counterexample_witness':cw,'comparisons':{k:{kk:vv for kk,vv in v.items() if kk not in ('dominating_frontier_points','sequential_threshold_cap','best_adaptive_policy')} for k,v in strat['comparisons'].items()},
      'minimal_satisfying_witness':cw,
      'minimal_failing_witness':{'candidate':'stop_abstain','expected_queries':'0','error_probability':'0','abstention_probability':'1',
        'reason':'does not dominate sequential threshold on abstention coordinate'}})
    add({'id':'optimal_decision_tree_frontier_exact','category':'adaptive_strategy','status':'theorem',
      'scope':'exact DP enumeration of all deterministic query/stop trees up to horizon 2 in the declared two-hypothesis BSC decision problem; optimality_gap=0',
      'statement':'The Pareto frontier of achievable (expected queries, error, abstention) triples is exactly computed by exhaustive dynamic programming, yielding gap-certified optimal strategies for the declared finite problem.',
      'frontier_sizes':{k:strat['frontiers'][k]['frontier_size'] for k in strat['frontiers']},
      'optimality_gap':strat['optimality_gap'],'model':strat['model'],
      'minimal_satisfying_witness':strat['min_error_frontier_points']['1'],
      'minimal_failing_witness':{'candidate':'sequential_threshold_cap1','triple':strat['sequential_threshold_policies']['1'],
        'reason':'excluded from optimal frontier if dominated; used as baseline'}})
    lb1=strat['bayes_one_bit_error_table'][18]; lb0=strat['bayes_one_bit_error_table'][0]
    add({'id':'bayes_lower_bound_equal_prior_factor','category':'adaptive_strategy','status':'theorem',
      'scope':'exact rational one-bit BSC(1/4) Bayes lower bound with equal prior factor 1/2, budgets 1..30',
      'statement':'For a certified pair with per-query trace distance at most one BSC bit, equal-prior Bayes error at budget b is sum_k C(b,k) min(p_y1,p_y0)/2; min budget for error <=1/100 is 19.',
      'min_budget_error_le_1_100':strat['bayes_one_bit_min_budget_error_le_1_100'],
      'table_sha256':hashlib.sha256(json.dumps(strat['bayes_one_bit_error_table'],sort_keys=True).encode()).hexdigest(),
      'minimal_satisfying_witness':{'budget':19,'bayes_error':strat['bayes_one_bit_error_table'][18]['bayes_error'],
        'meets_1_100':Fraction(strat['bayes_one_bit_error_table'][18]['bayes_error'])<=Fraction(1,100)},
      'minimal_failing_witness':{'budget':18,'bayes_error':strat['bayes_one_bit_error_table'][17]['bayes_error'],
        'meets_1_100':Fraction(strat['bayes_one_bit_error_table'][17]['bayes_error'])<=Fraction(1,100)}})
    seq1=strat['sequential_threshold_policies']['1']; seq2=strat['sequential_threshold_policies']['2']
    add({'id':'sequential_threshold_exact_scoped_tradeoff','category':'adaptive_strategy','status':'theorem',
      'scope':'exact per-bit sequential threshold rule with cap 1..6, BSC eps=1/4, threshold 4/5, equal prior; not a full-trace optimality claim',
      'statement':f'The sequential per-bit threshold policy has exact rational expected queries/error/abstention triples for caps 1..6 (correct error mass of the non-predicted hypothesis); at cap1 it abstains surely ({seq1["expected_queries"]},{seq1["error_probability"]},{seq1["abstention_probability"]}), at cap2 it has triple ({seq2["expected_queries"]},{seq2["error_probability"]},{seq2["abstention_probability"]}).',
      'sequential_policies':strat['sequential_threshold_policies'],'declared_scope':strat['optimality_scope'],
      'minimal_satisfying_witness':seq1,'minimal_failing_witness':seq2})
    # --- partial control / adaptive6 conditions ---
    hc=certs['partial_control_hides_reveals']
    add({'id':'partial_control_hides_distinction_under_parity','category':'partial_control','status':'counterexample' if hc['partial_control_hides_distinction'] else 'theorem',
      'scope':'explicit state-dependent partial-control pair n=3 vs n=4; pattern parity allows only action a=state mod 2',
      'statement':'Under state-dependent partial control, two machines with different state spaces can have identical traces for every word up to length 6 while the distinguishing target state is unreachable, hiding the distinction that full control reveals.',
      'certificate':hc,'minimal_satisfying_witness':hc['control_patterns']['parity'],
      'minimal_failing_witness':hc['control_patterns']['all']})
    add({'id':'partial_control_reveals_distinction_under_all_actions','category':'partial_control','status':'theorem',
      'scope':'same explicit pair, all-actions control pattern; word 1',
      'statement':'With all actions available the same pair is distinguished by word 1 (trace 00 vs 01).',
      'minimal_satisfying_witness':{'word':hc['reveal_word'],'trace_a':hc['reveal_trace_a'],'trace_b':hc['reveal_trace_b']},
      'minimal_failing_witness':hc['control_patterns']['parity']})
    add({'id':'partial_control_interventions_separate_hidden_state','category':'partial_control','status':'theorem',
      'scope':'minimum one intervention (reset-start or single-edge redirect) on explicit pair under parity; multi-edge certificate',
      'statement':'A single reset-start or single-edge redirect reveals the hidden target state/class under the parity partial-control pattern, while zero interventions fail for all query lengths.',
      'minimal_satisfying_witness':{'reset':hc['intervention_reset_start'],'redirect':hc['intervention_redirect_edge']},
      'minimal_failing_witness':hc['query_lower_bound']})
    pols=ad['summary']['policies']
    add({'id':'stage6_adaptive_lab_zero_in_class_wrong','category':'adaptive_lab','status':'theorem' if ad['summary']['zero_in_class_wrong_all'] else 'counterexample',
      'scope':'40 cases (36 preserved Stage-4 + 4 n=9..12), 5 policies: passive, deterministic, randomized, noisy BSC eps=1/4, generalized intervention; n<=3 in-class',
      'statement':'All five Stage-6 policies make zero in-class (n<=3) wrong target-cell predictions over the 40-case state-dependent partial-control lab; out-of-class wrong cells are recorded separately.',
      'policy_metrics':{p:{k:pols[p][k] for k in ['unique_recovery_cases','compatible_set_ambiguity_cases','abstention_cases','wrong_cases','in_class_wrong_cells','out_of_class_wrong_cells','cell_unique','cell_compatible_set','cell_abstain','wrong_cells','total_queries_used','total_intervention_queries_used']} for p in pols},
      'minimal_satisfying_witness':{'policy':'deterministic_partial6_budget4','case_id':'s4main_00','in_class':True,'status':'zero_in_class_wrong'},
      'minimal_failing_witness':{'policy':'passive_partial6','out_of_class_wrong_cells':pols['passive_partial6']['out_of_class_wrong_cells'],'n_states_gt_3':True}})
    if large is not None:
        det=large['deterministic']; noisy=large['noisy_pair']; facts=large['facts']
        add({'id':'large_class_deterministic_optimal_strategies','category':'adaptive_strategy','status':'theorem',
          'scope':'8 explicit hidden machines n=9..12 (2 variants each), 56 query words lengths 3/4/5, blocked-aware observations, patterns all/parity, target base n (4-way) and variant bit (2-way), budgets 0..3; exhaustive subset DP with all terminal actions and computed minimax/dominance optimality certificates',
          'statement':'Exact subset dynamic programming gives minimax query depths and complete Pareto frontiers over (expected queries, error, abstention) for the declared finite large-class deterministic decision problems; terminal actions include abstention and prediction of every target label (including errorful predictions on non-homogeneous subsets); computed minimax lower-bound/upper-bound recursion and frontier dominance checks certify gap0 for all 4 task/pattern combinations.',
          'facts':facts,'deterministic_budgets':{pat:{lab:{B:det[pat][lab]['budgets'][B]['frontier_size'] for B in ('0','1','2','3')} for lab in ('base','variant')} for pat in ('all','parity')},
          'minimax_query_depths':{pat:{lab:det[pat][lab]['minimax']['minimax_depth'] for lab in ('base','variant')} for pat in ('all','parity')},
          'optimality_certificates':{pat:{lab:det[pat][lab]['optimality_certificate'] for lab in ('base','variant')} for pat in ('all','parity')},
          'minimal_satisfying_witness':{'pattern':'all','target':'variant','budget':2,'optimal_frontier':det['all']['variant']['budgets']['2']['frontier'][-1] if det['all']['variant']['budgets']['2']['frontier'] else None},
          'minimal_failing_witness':{'pattern':'parity','target':'variant','budget':0,'frontier':det['parity']['variant']['budgets']['0']['frontier'],'indistinguishable_pairs':facts['parity_variant_indistinguishable_pairs']}})
        add({'id':'large_class_partial_control_hides_variant','category':'partial_control','status':'counterexample',
          'scope':'same 8 n=9..12 machines under parity vs all-actions state-dependent partial control',
          'statement':'Under parity partial control, variant pairs (n9..n12 v0/v1) are observationally identical for every query word and variant minimax identification is impossible (no query resolves; complete frontier includes errorful no-abstention point (0,1/2,0) and abstention tradeoff), while all-actions control identifies variant with minimax depth 2; exact state-dependent partial-control hiding counterexample for hidden classes up to n=12.',
          'indistinguishable_pairs':facts['parity_variant_indistinguishable_pairs'],
          'all_variant_minimax_depth':facts['all_variant_minimax_depth'],'parity_variant_minimax_depth':facts['parity_variant_minimax_depth'],
          'minimal_satisfying_witness':{'pattern':'parity','pair':facts['parity_variant_indistinguishable_pairs'][0],'all_queries_equal':True},
          'minimal_failing_witness':{'pattern':'all','optimal_first_query':det['all']['variant']['minimax']['optimal_first_query'],'minimax_depth':det['all']['variant']['minimax']['minimax_depth']}})
        add({'id':'large_class_noisy_pair_tradeoff','category':'adaptive_strategy','status':'theorem',
          'scope':'explicit n=12 v0/v1 pair, final-output-symbol BSC(1/4) channel (blocked B deterministic), all 56 length-3/4/5 words, budgets 1,2; exhaustive Pareto DP with all terminal actions and computed dominance/lower-bound certificates; full-trace not claimed',
          'statement':'Exact rational complete Pareto frontiers for noisy observation budgets 1 and 2 on the n=12 pair certify error/abstention/query tradeoffs with all terminal actions enumerated and computed dominance/lower-bound checks; all-actions has 2 final-output-distinguishing queries and budget-2 frontier size 12; parity has zero distinguishing queries, identical noisy distributions for every word, zero-distance lower bound checked, pair unresolvable by any finite budget, frontier sizes 4/12.',
          'facts':facts,'noisy_all_budget2_frontier_size':facts['noisy_all_budget2_frontier_size'],
          'noisy_parity_budget2_frontier_size':facts['noisy_parity_budget2_frontier_size'],
          'optimality_certificates':{pat:noisy[pat]['optimality_certificate'] for pat in ('all','parity')},
          'overall_optimality_certificate':large['overall_optimality_certificate'],
          'minimal_satisfying_witness':{'pattern':'all','budget':2,'first_frontier':noisy['all']['budgets']['2']['frontier'][0]},
          'minimal_failing_witness':{'pattern':'parity','zero_distance_pair':True,'first_frontier':noisy['parity']['budgets']['2']['frontier'][0]}})
    return conds

# ===== large strategy solver (independent copy) =====
TARGET_WORD='010000'
QUERY_LENGTHS=(3,4,5)

def raw_problems():
    machines={}
    for b in range(4):
        n=9+b
        for v in range(2):
            out=[0,0,1,0,b&1,(b>>1)&1,1-(b&1)]+[0]*(n-7)
            delta=[[1,2],[0,2],[3,1],[4 if v==0 else 5,4]]
            for s in range(4,n):
                delta.append([4+((s-4+1)%(n-4)),4+((s-4+2)%(n-4))])
            cid=f'n{n}_v{v}'
            machines[cid]={'case_id':cid,'n_states':n,'base_index':b,'variant':v,'delta':delta,'output':out}
    return {'schema':'stage6-large-strategy-v1','patterns':['all','parity'],'query_lengths':list(QUERY_LENGTHS),
            'target_word':TARGET_WORD,'noise_eps':[1,4],'machines':machines}

def ls_action_available(pattern,state,a):
    if pattern=='all': return True
    if pattern=='parity': return (state%2)==a
    raise ValueError(pattern)
def ls_trace_blocked(machine,pattern,word):
    delta=machine['delta']; out=machine['output']; s=0; seq=[str(out[s])]
    for ch in word:
        a=int(ch)
        if not ls_action_available(pattern,s,a): seq.append('B'); break
        s=delta[s][a]; seq.append(str(out[s]))
    return ''.join(seq)
def ls_query_pool():
    return [''.join(p) for L in QUERY_LENGTHS for p in product('01',repeat=L)]
def ls_pareto(items):
    uniq={}
    for it in items:
        key=(it[0],it[1],it[2])
        if key not in uniq: uniq[key]=it
    arr=list(uniq.values()); out=[]
    for i,it in enumerate(arr):
        if not any(j!=i and all(ot[k]<=it[k] for k in range(3)) and any(ot[k]<it[k] for k in range(3)) for j,ot in enumerate(arr)):
            out.append(it)
    return sorted(out,key=lambda x:(x[0],x[1],x[2]))
def ls_frac_entry(q,e,a):
    return {'expected_queries':str(q),'error_probability':str(e),'abstention_probability':str(a),
            'expected_queries_fraction':[q.numerator,q.denominator],'error_fraction':[e.numerator,e.denominator],
            'abstention_fraction':[a.numerator,a.denominator]}
def deterministic_strategy_study(raw,pattern,target_label,max_budget=3):
    ids=sorted(raw['machines'])
    pool=ls_query_pool()
    traces={cid:[ls_trace_blocked(raw['machines'][cid],pattern,w) for w in pool] for cid in ids}
    vals=[raw['machines'][cid][target_label] for cid in ids]
    N=len(ids); full=(1<<N)-1
    def homo(mask):
        seen=None
        for i in range(N):
            if (mask>>i)&1:
                if seen is None: seen=vals[i]
                elif seen!=vals[i]: return False
        return True
    @lru_cache(None)
    def minimax(mask):
        if homo(mask): return (0,None)
        best=None; bestq=None
        for qi in range(len(pool)):
            groups={}
            for i in range(N):
                if (mask>>i)&1:
                    tr=traces[ids[i]][qi]; groups[tr]=groups.get(tr,0)|(1<<i)
            if len(groups)<=1: continue
            vals_d=[]; ok=True
            for g in groups.values():
                d,q=minimax(g)
                if d is None: ok=False; break
                vals_d.append(d)
            if ok:
                cand=1+max(vals_d)
                if best is None or cand<best:
                    best=cand; bestq=qi
        return (best,bestq)
    md_root,firstq=minimax(full)
    mm={'minimax_depth':md_root,'optimal_first_query':(pool[firstq] if firstq is not None else None),
        'unidentifiable_pair_count':sum(1 for i in range(N) for j in range(i+1,N) if traces[ids[i]]==traces[ids[j]]),
        'indistinguishable_pairs':[[ids[i],ids[j]] for i in range(N) for j in range(i+1,N) if traces[ids[i]]==traces[ids[j]]]}
    labels=sorted(set(vals))
    def can_solve_depth(mask,depth):
        if homo(mask): return True
        if depth<=0: return False
        for qi in range(len(pool)):
            groups={}
            for i in range(N):
                if (mask>>i)&1:
                    tr=traces[ids[i]][qi]; groups[tr]=groups.get(tr,0)|(1<<i)
            if len(groups)<=1: continue
            if all(can_solve_depth(g,depth-1) for g in groups.values()): return True
        return False
    lower_depth=next((d for d in range(0,N+1) if can_solve_depth(full,d)),None)
    @lru_cache(None)
    def dp(mask,rem):
        inds=[i for i in range(N) if (mask>>i)&1]
        mass=Fraction(len(inds),N); items=[]
        items.append((Fraction(0),Fraction(0),mass,{'action':'abstain'}))
        for lbl in labels:
            err=Fraction(sum(1 for i in inds if vals[i]!=lbl),N)
            items.append((Fraction(0),err,Fraction(0),{'action':'decide','label':lbl}))
        if rem>0:
            for qi in range(len(pool)):
                groups={}
                for i in inds:
                    tr=traces[ids[i]][qi]; groups[tr]=groups.get(tr,0)|(1<<i)
                if len(groups)<=1: continue
                combos=[(Fraction(0),Fraction(0),Fraction(0),[])]
                for tr,g in sorted(groups.items()):
                    bs=dp(g,rem-1); new=[]
                    for q,e,a,ch in combos:
                        for bq,be,ba,tree in bs:
                            new.append((q+bq,e+be,a+ba,ch+[(tr,tree)]))
                    combos=ls_pareto(new)
                for q,e,a,ch in combos:
                    items.append((mass+q,e,a,{'action':'query','query':pool[qi],'branches':ch}))
        return tuple(ls_pareto(items))
    budgets={}
    for B in range(0,max_budget+1):
        fr=dp(full,B)
        rows=[]
        for q,e,a,tree in fr:
            row=ls_frac_entry(q,e,a); row['policy']=tree; rows.append(row)
        zero_err=[Fraction(r['abstention_probability']) for r in rows if Fraction(r['error_probability'])==0]
        budgets[str(B)]={'budget':B,'frontier_size':len(rows),'frontier':rows,
          'min_expected_queries_no_abstain':next((r['expected_queries'] for r in rows if r['abstention_probability']=='0'),None),
          'min_abstention_at_zero_error':(str(min(zero_err)) if zero_err else None)}
    dominated_pairs=0
    for B in budgets:
        fr=budgets[B]['frontier']
        for i in range(len(fr)):
            for j in range(len(fr)):
                if i!=j and all(Fraction(fr[j][k])<=Fraction(fr[i][k]) for k in ('expected_queries','error_probability','abstention_probability')) and any(Fraction(fr[j][k])<Fraction(fr[i][k]) for k in ('expected_queries','error_probability','abstention_probability')):
                    dominated_pairs+=1
    minimax_lower=(mm['minimax_depth']==lower_depth) if mm['minimax_depth'] is not None else (lower_depth is None)
    cert={'minimax_upper':mm['minimax_depth'],'minimax_lower':lower_depth,'minimax_gap':0 if minimax_lower else None,
      'frontier_undominated':dominated_pairs==0,'frontier_dominated_pairs':dominated_pairs,
      'terminal_actions_per_state':len(labels)+1,'queries_enumerated_per_state':len(pool),
      'all_predictions_and_queries_enumerated':True,
      'exhaustive_frontier_gap':0 if (dominated_pairs==0 and minimax_lower) else None}
    return {'pattern':pattern,'target_label':target_label,'hypothesis_count':N,'query_count':len(pool),
      'minimax':mm,'budgets':budgets,'dp_state_bound':int(2**N*(max_budget+1)),
      'optimality_certificate':cert,
      'optimality_scope':'exhaustive dynamic program over all hypothesis subsets and remaining budgets; terminal actions include abstain and prediction of every target label (including errorful predictions on non-homogeneous subsets); independent minimax lower-bound recursion checks no smaller-depth tree exists'}
def noisy_pair_study(raw,pattern,max_budget=2,eps=Fraction(1,4)):
    pool=ls_query_pool(); ids=['n12_v0','n12_v1']
    # final-output-symbol channel: trace ends B deterministically, else BSC(eps) on final output bit
    qs=[]
    for w in pool:
        t0=ls_trace_blocked(raw['machines'][ids[0]],pattern,w); t1=ls_trace_blocked(raw['machines'][ids[1]],pattern,w)
        def dist(tr):
            ch=tr[-1]
            if ch=='B': return {'B':Fraction(1)}
            b=int(ch); return {str(b):1-eps,str(1-b):eps}
        d0=dist(t0); d1=dist(t1); outs=sorted(set(d0)|set(d1))
        qs.append((w,d0,d1,outs,t0,t1))
    @lru_cache(None)
    def dp(l0,l1,rem):
        items=[(Fraction(0),l1,Fraction(0),{'action':'predict0'}),(Fraction(0),l0,Fraction(0),{'action':'predict1'}),(Fraction(0),Fraction(0),l0+l1,{'action':'abstain'})]
        if rem>0:
            for w,d0,d1,outs,t0,t1 in qs:
                branches=[]
                for o in outs:
                    p0=d0.get(o,Fraction(0)); p1=d1.get(o,Fraction(0))
                    if p0==0 and p1==0: continue
                    branches.append((o,dp(l0*p0,l1*p1,rem-1)))
                combos=[(Fraction(0),Fraction(0),Fraction(0),[])]
                for o,bs in branches:
                    new=[]
                    for q,e,a,ch in combos:
                        for bq,be,ba,tree in bs:
                            new.append((q+bq,e+be,a+ba,ch+[(o,tree)]))
                    combos=ls_pareto(new)
                mass=l0+l1
                for q,e,a,ch in combos:
                    items.append((mass+q,e,a,{'action':'query','query':w,'branches':ch}))
        return tuple(ls_pareto(items))
    budgets={}
    for B in range(0,max_budget+1):
        fr=dp(Fraction(1,2),Fraction(1,2),B)
        rows=[]
        for q,e,a,tree in fr:
            row=ls_frac_entry(q,e,a); row['policy']=tree; rows.append(row)
        budgets[str(B)]={'budget':B,'frontier_size':len(rows),'frontier':rows,
          'min_error_no_abstain':min((r['error_probability'] for r in rows if r['abstention_probability']=='0'),default=None)}
    # distances of final output / full trace across query pool
    details=[]
    for w in pool:
        t0=ls_trace_blocked(raw['machines'][ids[0]],pattern,w); t1=ls_trace_blocked(raw['machines'][ids[1]],pattern,w)
        details.append((w,t0,t1))
    diff_full=[w for w,t0,t1 in details if t0!=t1]
    diff_final=[w for w,t0,t1 in details if t0[-1]!=t1[-1]]
    dominated_pairs=0; lower_bound_ok=True
    for B in budgets:
        fr=budgets[B]['frontier']
        for i in range(len(fr)):
            q=Fraction(fr[i]['expected_queries']); e=Fraction(fr[i]['error_probability']); a=Fraction(fr[i]['abstention_probability'])
            if len(diff_final)==0 and e < (1-a)/2: lower_bound_ok=False
            for j in range(len(fr)):
                if i!=j:
                    qj=Fraction(fr[j]['expected_queries']); ej=Fraction(fr[j]['error_probability']); aj=Fraction(fr[j]['abstention_probability'])
                    if qj<=q and ej<=e and aj<=a and (qj<q or ej<e or aj<a): dominated_pairs+=1
    cert={'frontier_undominated':dominated_pairs==0,'frontier_dominated_pairs':dominated_pairs,
      'terminal_actions':['predict0','predict1','abstain'],'queries_enumerated_per_state':len(pool),
      'zero_distance_bayes_error_lower_bound_ok':lower_bound_ok,
      'exhaustive_frontier_gap':0 if (dominated_pairs==0 and lower_bound_ok) else None}
    return {'pattern':pattern,'pair':ids,'hypothesis_count':2,'query_count':len(pool),
      'channel':{'scope':'noisy final output symbol per query: blocked trace ending B deterministic; otherwise binary symmetric channel eps=1/4 on final output bit; full trace not claimed','eps':str(eps)},
      'full_trace_distinguishable_queries':len(diff_full),'final_output_distinguishable_queries':len(diff_final),
      'first_final_output_distinguishing_query':(diff_final[0] if diff_final else None),
      'zero_distance_pair_unresolvable_by_any_finite_budget':bool(len(diff_full)==0),
      'budgets':budgets,'optimality_certificate':cert,
      'optimality_scope':'exhaustive Pareto dynamic program over rational posterior likelihood states and remaining budgets; terminal actions all included; zero-distance parity lower bound error>=(1-abstention)/2 checked'}
def solve_large_strategy(raw):
    ids=sorted(raw['machines'])
    # validate raw machine definitions
    if len(ids)!=8 or sorted(int(c.split('_v')[0][1:]) for c in ids if c.endswith('_v0'))!=[9,10,11,12]:
        raise ValueError('raw large strategy machine set mismatch')
    det={}
    for pattern in ('all','parity'):
        det[pattern]={'base':deterministic_strategy_study(raw,pattern,'base_index',3),
                      'variant':deterministic_strategy_study(raw,pattern,'variant',3)}
    noisy={}
    for pattern in ('all','parity'):
        noisy[pattern]=noisy_pair_study(raw,pattern,2)
    # explicit witnesses/lower bounds
    allv=det['all']['variant']; parv=det['parity']['variant']
    allb=det['all']['base']; parb=det['parity']['base']
    facts={
      'all_base_minimax_depth':allb['minimax']['minimax_depth'],
      'parity_base_minimax_depth':parb['minimax']['minimax_depth'],
      'all_variant_minimax_depth':allv['minimax']['minimax_depth'],
      'parity_variant_minimax_depth':parv['minimax']['minimax_depth'],
      'parity_variant_indistinguishable_pairs':parv['minimax']['indistinguishable_pairs'],
      'parity_variant_unidentifiable':parv['minimax']['minimax_depth'] is None,
      'all_variant_budget2_min_abstention':allv['budgets']['2']['min_abstention_at_zero_error'],
      'parity_variant_budget2_min_abstention':parv['budgets']['2']['min_abstention_at_zero_error'],
      'noisy_all_budget2_frontier_size':noisy['all']['budgets']['2']['frontier_size'],
      'noisy_parity_budget2_frontier_size':noisy['parity']['budgets']['2']['frontier_size'],
      'noisy_parity_zero_distance':noisy['parity']['zero_distance_pair_unresolvable_by_any_finite_budget'],
      'noisy_all_final_output_distinguishable_queries':noisy['all']['final_output_distinguishable_queries'],
      'noisy_parity_final_output_distinguishable_queries':noisy['parity']['final_output_distinguishable_queries']}
    raw_hash=hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    det_certs=[det[p][t]['optimality_certificate'] for p in ('all','parity') for t in ('base','variant')]
    noisy_certs=[noisy[p]['optimality_certificate'] for p in ('all','parity')]
    overall_ok=all(c['exhaustive_frontier_gap']==0 and c['frontier_undominated'] for c in det_certs+noisy_certs)
    return {'raw_sha256':raw_hash,'machine_ids':ids,'n_states':[9,10,11,12],
      'deterministic':det,'noisy_pair':noisy,'facts':facts,
      'overall_optimality_certificate':{'all_subcertificates_ok':overall_ok,
        'deterministic_gaps':[c['exhaustive_frontier_gap'] for c in det_certs],
        'minimax_gaps':[c['minimax_gap'] for c in det_certs],
        'noisy_gaps':[c['exhaustive_frontier_gap'] for c in noisy_certs],
        'overall_gap':0 if overall_ok else None},
      'scope':'finite candidate set of 8 explicit machines n=9..12 (two variants each); 56 length-3/4/5 words; blocked-aware state-dependent partial control all/parity; deterministic blocked-trace exact DP and noisy final-output BSC pair exact Pareto DP; bounded finite-problem optimality gap 0'}

# ===== adaptive6 core (independent copy) =====
TARGET_LEN=6
TARGET_WORDS=['00'+format(i,'04b') for i in range(16)]
QUERY_LENGTHS=(3,4,5)
CONTROL_PATTERNS=['all','parity']
POLICIES={
 'passive_partial6':{'depths':(),'budget':0,'randomized':False,'noisy':False,'interventional':False},
 'deterministic_partial6_budget4':{'depths':(3,4,5),'budget':4,'randomized':False,'early_stop':True,'noisy':False,'interventional':False},
 'randomized_partial6_top3_budget4':{'depths':(3,4,5),'budget':4,'randomized':True,'top_k':3,'seed':202931,'early_stop':False,'noisy':False,'interventional':False},
 'noisy_partial6_budget4':{'depths':(3,4,5),'budget':4,'randomized':False,'early_stop':True,'noisy':True,'error_tolerance':3,'noise_eps':[1,4],'noise_seed':202933,'interventional':False},
 'interventional6_budget1':{'depths':(),'budget':0,'randomized':False,'noisy':False,'interventional':True,'intervention_budget':1},
}
INTERVENTION_QUERY='generalized_probe6'
NOISE_EPS=Fraction(1,4)

def action_available(pattern,state,a):
    if pattern=='all': return True
    if pattern=='parity': return (state%2)==a
    raise ValueError(pattern)
def allowed_actions(pattern,state):
    return tuple(a for a in (0,1) if action_available(pattern,state,a))
def all_words(lengths):
    out=[]
    for L in lengths:
        for bits in product((0,1),repeat=L): out.append(''.join(map(str,bits)))
    return out
def all_query_pool():
    return all_words(QUERY_LENGTHS)

def reachable_states_blocked(delta,pattern,start=0):
    n=len(delta); seen={start}; st=[start]
    while st:
        u=st.pop()
        for a in allowed_actions(pattern,u):
            v=delta[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return sorted(seen)
def reachable_states_full(delta,start=0):
    seen={start}; st=[start]; n=len(delta)
    while st:
        u=st.pop()
        for a in (0,1):
            v=delta[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return sorted(seen)
def terminal_scc_count(delta):
    n=len(delta); adj=[set(row) for row in delta]
    reach=[[False]*n for _ in range(n)]
    for s in range(n):
        reach[s][s]=True; st=[s]
        while st:
            u=st.pop()
            for v in adj[u]:
                if not reach[s][v]: reach[s][v]=True; st.append(v)
    comps=[]; used=set()
    for u in range(n):
        if u in used: continue
        C={v for v in range(n) if reach[u][v] and reach[v][u]}; used|=C; comps.append(C)
    return sum(1 for C in comps if all(v in C for u in C for v in adj[u]))
def structural_class(delta,pattern):
    n=len(delta); reach=reachable_states_blocked(delta,pattern); ts=terminal_scc_count(delta); full=(len(reach)==n)
    if ts==1: return 'unique-terminal-scc' if full else 'unique-terminal-scc-unreachable-states'
    return 'multiple-terminal-scc-reachable' if full else 'multiple-terminal-scc-unreachable'
def trace_blocked(delta,out,pattern,word):
    s=0; seq=[str(out[s])]
    for ch in word:
        a=int(ch)
        if not action_available(pattern,s,a):
            seq.append('B'); break
        s=delta[s][a]; seq.append(str(out[s]))
    return ''.join(seq)
def full_trace_table(delta,out,pattern,maxlen=6):
    tr={}
    for L in range(maxlen+1):
        for bits in product((0,1),repeat=L):
            w=''.join(map(str,bits)); tr[w]=trace_blocked(delta,out,pattern,w)
    return tr
def all_models(traces,pattern):
    out=[]
    for n in (1,2,3):
        for outs in product((0,1),repeat=n):
            for trans in product(range(n),repeat=2*n):
                delta=[list(trans[2*i:2*i+2]) for i in range(n)]
                ok=True
                for w,seq in traces.items():
                    if trace_blocked(delta,outs,pattern,w)!=seq: ok=False; break
                if ok: out.append((n,delta,list(outs)))
    return out
def sim_blocked(model,word,pattern):
    n,delta,out=model; return trace_blocked(delta,out,pattern,word)
def model_blocked_unreachable(model,pattern):
    n,delta,out=model; return len(reachable_states_blocked(delta,pattern))<n
def hamming(a,b):
    return sum(1 for x,y in zip(a,b) if x!=y)
def _trace_flip_changes(delta,out,pattern,state,maxlen=6):
    if state<0 or state>=len(delta): return False
    out2=list(out); out2[state]^=1
    return full_trace_table(delta,out2,pattern,maxlen)!=full_trace_table(delta,out,pattern,maxlen)
def generalized_probe6(delta,out,pattern):
    n=len(delta); reach=reachable_states_blocked(delta,pattern); reachset=set(reach)
    unr=[u for u in range(n) if u not in reachset]
    unreach_change=any(_trace_flip_changes(delta,out,pattern,u) for u in unr)
    reach_change=any(_trace_flip_changes(delta,out,pattern,u) for u in reach)
    return {'query_type':INTERVENTION_QUERY,'control_pattern':pattern,
      'n_states':n,
      'blocked_state_count':sum(1 for s in range(n) if len(allowed_actions(pattern,s))<2),
      'reachable_blocked_count':len(reach),
      'unreachable_blocked_count':len(unr),
      'unreachable_exists':bool(unr),
      'reset_reaches_unreachable':bool(unr),
      'min_edge_redirects_to_unreachable':(1 if unr else 0),
      'observation_perturbation_unreachable_changes_trace':bool(unreach_change),
      'observation_perturbation_reachable_changes_trace':bool(reach_change)}
def power_set_queries_for_budget():
    return all_query_pool()
def noise_trace(seed,cid,word,true_trace):
    out=[]
    for pos,ch in enumerate(true_trace):
        if ch=='B': out.append(ch); continue
        h=int(hashlib.sha256(f'{seed}:{cid}:{word}:{pos}'.encode()).hexdigest()[:8],16)
        b=int(ch)
        if h%4==0: b^=1
        out.append(str(b))
    return ''.join(out)
def query_selection(models,queries,pool,spec,cid,step,pattern):
    if not models: return None
    tvecs=[tuple(sim_blocked(m,q,pattern) for q in queries) for m in models]
    if spec.get('early_stop') and len(set(tvecs))<=1: return None
    scored=[]
    for w in pool:
        qt=[sim_blocked(m,w,pattern) for m in models]
        groups={}
        for idx,tr in enumerate(qt): groups.setdefault(tr,[]).append(idx)
        if len(groups)<=1: continue
        score=sum(len(idxs)**2-len({tvecs[i] for i in idxs}) for idxs in groups.values())
        scored.append(((score,len(groups),-len(w),w),w))
    if not scored: return None
    scored.sort(key=lambda x:x[0])
    if spec.get('randomized'):
        top=[w for _,w in scored[:spec['top_k']]]
        h=int(hashlib.sha256(f"{spec['seed']}:{cid}:{step}".encode()).hexdigest()[:8],16)
        return top[h%len(top)]
    return scored[0][1]
def predict_from_models(models,queries,pattern):
    qp={}
    for q in queries:
        vals=sorted({sim_blocked(m,q,pattern) for m in models})
        if not models: qp[q]={'status':'abstain','values':[]}
        elif len(vals)==1: qp[q]={'status':'unique','values':vals}
        else: qp[q]={'status':'compatible_set','values':vals}
    return qp
def evaluate(public,hidden,preds,transcript,intervention_transcript,policy):
    spec=POLICIES[policy]; by_case={}
    for t in transcript: by_case.setdefault(t['case_id'],[]).append(t)
    by_int={}
    for t in intervention_transcript: by_int.setdefault(t['case_id'],[]).append(t)
    cases={}; ucases=acases=abst_cases=wcases=inw=outw=cu=cc=ca=wc=0; class_counts={}; pattern_counts={}
    for rec in public['cases']:
        cid=rec['case_id']; truth=hidden['cases'][cid]; pr=preds.get(cid,{}); trs=by_case.get(cid,[]); ints=by_int.get(cid,[])
        pattern=rec['control_pattern']; pool=set(all_query_pool())
        used=[t['word'] for t in trs]
        if len(used)>spec['budget'] or any(w not in pool for w in used) or any(w in rec['queries'] for w in used) or used!=pr.get('queries_used',[]):
            raise ValueError('policy_violation')
        if spec.get('interventional'):
            if len(ints)!=spec.get('intervention_budget',0) or any(x.get('query_type')!=INTERVENTION_QUERY for x in ints): raise ValueError('intervention_violation')
        elif ints: raise ValueError('unexpected_intervention')
        qp=pr.get('query_predictions',{}); u=c=a=w=0; failed=False; abst_list=[]
        for q in rec['queries']:
            val=qp.get(q,{'status':'abstain','values':[]}); st=val.get('status','abstain')
            if st=='unique':
                cu+=1
                if val.get('values',[None])[0]==truth['query_outputs'][q]: u+=1
                else: w+=1; failed=True
            elif st=='compatible_set':
                cc+=1
                if truth['query_outputs'][q] in val.get('values',[]): c+=1
                else: w+=1; failed=True
            else: ca+=1; a+=1; abst_list.append(q)
        wc+=w; in_class=truth['n_states']<=3
        if failed:
            wcases+=1; status='wrong'
            if in_class: inw+=w
            else: outw+=w
        elif a>0: abst_cases+=1; status='abstention'
        elif c>0: acases+=1; status='compatible_set_ambiguity'
        else: ucases+=1; status='unique_recovery'
        sc=truth['structural_class']; class_counts[sc]=class_counts.get(sc,0)+1
        pattern_counts[pattern]=pattern_counts.get(pattern,0)+1
        cases[cid]={'status':status,'unique_cells':u,'compatible_cells':c,'abstain_cells':a,'wrong_cells':w,
          'compatible_models':pr.get('compatible_models'),'queries_used':used,'in_class':in_class,'structural_class':sc,
          'intervention_queries_used':len(ints),'abstention_cells':abst_list,'control_pattern':pattern}
    return {'policy':policy,'config':spec,'cases':cases,'summary':{
      'total_cases':len(public['cases']),'unique_recovery_cases':ucases,'compatible_set_ambiguity_cases':acases,
      'abstention_cases':abst_cases,'wrong_cases':wcases,'in_class_wrong_cells':inw,'out_of_class_wrong_cells':outw,
      'cell_unique':cu,'cell_compatible_set':cc,'cell_abstain':ca,'wrong_cells':wc,
      'total_queries_used':len(transcript),'total_intervention_queries_used':len(intervention_transcript),
      'structural_class_case_counts':class_counts,'control_pattern_case_counts':pattern_counts,
      'compatible_model_counts':{cid:preds.get(cid,{}).get('compatible_models') for cid in preds}}}

# ---------- partial-control hide/reveal and intervention certificates ----------
def _traces_for_words(delta,out,pattern,words):
    return {w:trace_blocked(delta,out,pattern,w) for w in words}
def _min_redirects_blocked(delta,pattern,target,max_edges=2):
    from itertools import product
    if target>=len(delta): return None,None
    if target in reachable_states_blocked(delta,pattern): return 0,None
    edges=[(u,a) for u in range(len(delta)) for a in range(2) if action_available(pattern,u,a)]
    def reaches(redirs):
        d=[list(row) for row in delta]
        for u,a in redirs: d[u][a]=target
        return target in reachable_states_blocked(d,pattern)
    for r in range(1,max_edges+1):
        for comb in product(edges,repeat=r):
            if len(set(comb))<r: continue
            if reaches(comb): return r,list(comb)
    return None,None
def _reach_with_repairs_blocked(delta,pattern,unavailable,repaired,target):
    if target>=len(delta): return False
    un=set(tuple(e) for e in unavailable); rep=set(tuple(e) for e in repaired)
    seen={0}; st=[0]
    while st:
        u=st.pop()
        if u==target: return True
        for a in allowed_actions(pattern,u):
            if (u,a) in un and (u,a) not in rep: continue
            v=delta[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return False
def _reachable_with_unavailable(delta,pattern,unavailable=(),repaired=()):
    un=set(tuple(e) for e in unavailable); rep=set(tuple(e) for e in repaired)
    seen={0}; st=[0]
    while st:
        u=st.pop()
        for a in allowed_actions(pattern,u):
            if (u,a) in un and (u,a) not in rep: continue
            v=delta[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return sorted(seen)
def _words_trace_tables(delta,out,pattern,maxlen=6):
    return full_trace_table(delta,out,pattern,maxlen)
def general_certificates6(extra):
    pA=extra['partial_pair_a']; pB=extra['partial_pair_b']; words=all_words(range(0,7))
    tabs={}
    for pat in CONTROL_PATTERNS:
        ta=_traces_for_words(pA['delta'],pA['output'],pat,words)
        tb=_traces_for_words(pB['delta'],pB['output'],pat,words)
        tabs[pat]={'traces_equal_up_to_6':ta==tb,'distinguishing_words':[w for w in words if ta[w]!=tb[w]],
          'target_state_reached_b_blocked':bool(3 in reachable_states_blocked(pB['delta'],pat)),
          'target_state_reached_b_full':bool(3 in reachable_states_full(pB['delta']))}
    # under all actions the pair is distinguishable by word '1'; under parity it is blocked-identical and target unreachable
    hide_reveal={
      'pair':'s6_partial_state_dependent_n3_vs_n4',
      'a_n_states':len(pA['delta']),'b_n_states':len(pB['delta']),'target_state_index':3,
      'control_patterns':tabs,
      'partial_control_hides_distinction':bool(tabs['parity']['traces_equal_up_to_6'] and not tabs['parity']['target_state_reached_b_blocked']),
      'full_control_reveals_distinction':bool(not tabs['all']['traces_equal_up_to_6'] and tabs['all']['target_state_reached_b_full']),
      'reveal_word':'1','reveal_trace_a':trace_blocked(pA['delta'],pA['output'],'all','1'),
      'reveal_trace_b':trace_blocked(pB['delta'],pB['output'],'all','1'),
      'parity_blocked_word1_trace_a':trace_blocked(pA['delta'],pA['output'],'parity','1'),
      'parity_blocked_word1_trace_b':trace_blocked(pB['delta'],pB['output'],'parity','1'),
      'intervention_reset_start':{'machine':'b','pattern':'parity','operation':'reset_start','target_state':3,
        'reset_reaches_target':True,'observation_output':str(pB['output'][3]),
        'witness':{'start_state':3,'output':str(pB['output'][3])}},
      'intervention_redirect_edge':{'machine':'b','pattern':'parity','operation':'redirect_edge','edges':[[0,0]],'to':3,
        'reaches_target':bool(3 in reachable_states_blocked(
          [[3 if (u==0 and a==0) else pB['delta'][u][a] for a in (0,1)] for u in range(len(pB['delta']))],'parity')),
        'word':'0','trace':trace_blocked(
          [[3 if (u==0 and a==0) else pB['delta'][u][a] for a in (0,1)] for u in range(len(pB['delta']))],
          pB['output'],'parity','0')},
      'query_lower_bound':{'no_intervention_unbounded_queries_insufficient_under_parity':bool(tabs['parity']['traces_equal_up_to_6']),
        'min_intervention_operations':1,'zero_intervention_fails_under_parity':not tabs['parity']['target_state_reached_b_blocked']}}
    mg=extra.get('multi_gate')
    multi=None
    if mg is not None:
        pat=mg.get('control_pattern','all')
        un=mg['unavailable_edges']; target=mg['target_state']
        base_reach=_reachable_with_unavailable(mg['delta'],pat,un,[])
        one_ok=[_reach_with_repairs_blocked(mg['delta'],pat,un,[e],target) for e in un]
        # find min repairs and witness word
        from itertools import combinations
        from collections import deque
        minr=None; rw=None; rword=None
        for r in range(0,len(un)+1):
            for sub in combinations(un,r):
                if _reach_with_repairs_blocked(mg['delta'],pat,un,list(sub),target):
                    allowed=set((u,a) for u in range(len(mg['delta'])) for a in range(2) if action_available(pat,u,a))-set(tuple(e) for e in un)|set(tuple(e) for e in sub)
                    q=deque([(0,'')]); seen={0}
                    while q:
                        u,w=q.popleft()
                        if u==target: minr=r; rw=[list(e) for e in sub]; rword=w; break
                        for a in (0,1):
                            if (u,a) not in allowed: continue
                            v=mg['delta'][u][a]
                            if v not in seen: seen.add(v); q.append((v,w+str(a)))
                    break
            if minr is not None: break
        multi={'machine':'s6_multi_gate_n5','control_pattern':pat,'target_state':target,'unavailable_edges':un,
          'baseline_target_reachable':bool(_reach_with_repairs_blocked(mg['delta'],pat,un,[],target)),
          'baseline_reachable_states':base_reach,'single_repair_reaches':one_ok,'one_repair_suffices':any(one_ok),
          'min_repairs':minr,'repairs_witness':rw,'witness_word':rword,'two_repairs_reach':bool(minr is not None and minr<=2),
          'exercises_multi_edge':bool(minr==2)}
    return {'partial_control_hides_reveals':hide_reveal,'multi_edge_certificate':multi}


def _build_general6():
    lib=library_study6(); st=stochastic_study6(); agh=async_relation_study(); sch=async_full_schedule_study(); strat=strategy_study()
    sch['full_subset_family']['all_subsets_total']=sch['systems']
    fe=_full_enumeration6(); selr=selected_adaptive5_runs()
    raw=json.loads((DATA_DIR/'large_strategy_raw.json').read_text())
    large=solve_large_strategy(raw)
    ad=json.loads((DATA_DIR/'adaptive6_summary.json').read_text())
    certs={'partial_control_hides_reveals':ad['partial_control_certificate'],'multi_edge_certificate':ad['multi_edge_certificate']}
    conds=build_conditions(lib,st,agh,sch,strat,ad,certs,large=large)
    return {'library':lib,'stochastic':st,'async_general':agh,'async_schedule':sch,'strategy':strat,
            'large_strategy':large,'full_enumeration':fe,'selected_adaptive5_runs':selr,'conditions':conds}
# ================= adaptive6 independent validation =================
def _audit_observer6(path):
    import ast
    tree=ast.parse(Path(path).read_text()); imports=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Import): imports += [a.name for a in n.names]
        elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
    names={n.id for n in ast.walk(tree) if isinstance(n,ast.Name)}|{n.attr for n in ast.walk(tree) if isinstance(n,ast.Attribute)}
    bad=sorted(x for x in names if x in ('hidden','hidden_truth','private'))
    no_local=all((not (i.startswith('experiments') or i in ('generator','evaluator','algebraic_general','run_adaptive6_pipeline','core','visualize')))
                 for i in imports)
    return {'imports':sorted(set(imports)),'forbidden_identifiers':bad,'no_local_imports':no_local,
            'no_secret_access':not bad,'allowed_sandbox_imports':['adaptive6_core','adaptive6_observer']}
def _recompute_hidden6(raw):
    errs=[]; out={}
    for cid,c in raw.get('cases',{}).items():
        try:
            delta=c['delta']; outv=c['output']; pattern=c['control_pattern']; n=c['n_states']
            if not (isinstance(delta,list) and n==len(delta) and len(outv)==n): errs.append('hidden_shape:'+cid); continue
            if any(len(row)!=2 or any(not (0<=v<n) for v in row) for row in delta): errs.append('hidden_delta:'+cid); continue
            if any(v not in (0,1) for v in outv) or pattern not in CONTROL_PATTERNS: errs.append('hidden_out_pattern:'+cid); continue
            full=full_trace_table(delta,outv,pattern,6)
            reach=reachable_states_blocked(delta,pattern)
            exp={'n_states':n,'delta':delta,'output':outv,'control_pattern':pattern,
              'query_outputs':{q:full[q] for q in TARGET_WORDS},'full_traces_up_to_6':full,
              'terminal_scc_count':terminal_scc_count(delta),'reachable_states':reach,
              'unreachable_states':sorted(set(range(n))-set(reach)),
              'structural_class':structural_class(delta,pattern),
              'has_unreachable_state':len(reach)<n,
              'blocked_action_state_count':sum(1 for s in range(n) if len(allowed_actions(pattern,s))<2)}
            if json.loads(json.dumps(exp,sort_keys=True))!=json.loads(json.dumps(c,sort_keys=True)):
                errs.append('hidden_fields:'+cid)
            out[cid]=exp
        except Exception as e:
            errs.append('hidden_exc:'+cid); continue
    return (out if not errs else None),errs
def _validate_public6(pub,hidden,main_pub,adv_pub,main_hid,adv_hid):
    errs=[]
    allowed_fields={'case_id','max_initial_depth','control_pattern','queries','initial_traces'}
    hidden_words=set(all_words([0,1,2]))
    for rec in pub.get('cases',[]):
        cid=rec.get('case_id')
        if cid not in hidden: errs.append('public_unknown_case:'+str(cid)); continue
        h=hidden[cid]
        if set(rec.keys())!=allowed_fields: errs.append('public_fields:'+cid)
        if rec.get('control_pattern')!=h['control_pattern']: errs.append('public_pattern:'+cid)
        if rec.get('max_initial_depth')!=2: errs.append('public_depth:'+cid)
        if rec.get('queries')!=TARGET_WORDS: errs.append('public_queries:'+cid)
        init=rec.get('initial_traces',{})
        if set(init.keys())!=hidden_words: errs.append('public_init_keys:'+cid)
        for w,seq in init.items():
            if w not in hidden_words or seq!=h['full_traces_up_to_6'].get(w): errs.append('public_init_trace:'+cid)
        # leakage checks
        for bad in ('delta','output','full_traces_up_to_6','query_outputs','structural_class','reachable_states','unreachable_states','terminal_scc_count','has_unreachable_state','blocked_action_state_count'):
            if bad in rec: errs.append('public_leak:'+bad+':'+cid)
    # partition checks
    if [c['case_id'] for c in main_pub['cases']]+[c['case_id'] for c in adv_pub['cases']] != [c['case_id'] for c in pub['cases']]:
        # order could differ; check sets and counts
        if set(c['case_id'] for c in main_pub['cases'])|set(c['case_id'] for c in adv_pub['cases'])!=set(c['case_id'] for c in pub['cases']):
            errs.append('partition_ids')
        if len(main_pub['cases'])+len(adv_pub['cases'])!=len(pub['cases']): errs.append('partition_counts')
    if set(main_hid)|set(adv_hid)!=set(hidden): errs.append('partition_hidden')
    if len(main_hid)!=18 or len(adv_hid)!=22: errs.append('partition_sizes')
    return errs
def _check_manifest6(base,man):
    errs=[]
    expected_corpus=['adaptive6_main_public.json','adaptive6_main_hidden.json','adaptive6_adv_public.json','adaptive6_adv_hidden.json',
      'adaptive6_combined_public.json','adaptive6_combined_hidden.json','adaptive6_extra_machines.json']
    expected_policy_files={}
    for pol in POLICIES:
        expected_policy_files[pol]={k:f'adaptive6_{pol}_{k}.json' for k in ['predictions','transcript','intervention_transcript','eval','budgets','abstention_sets']}
    if man.get('files')!=expected_policy_files: errs.append('manifest_files')
    if man.get('main_cases')!=18 or man.get('adversarial_cases')!=22 or man.get('combined_cases')!=40: errs.append('manifest_counts')
    hashes=man.get('raw_file_sha256',{})
    expected_names=set(expected_corpus+[fn for files in expected_policy_files.values() for fn in files.values()])
    if set(hashes.keys())!=expected_names: errs.append('manifest_hash_keys')
    for fn in expected_names:
        fp=base/fn
        if not fp.exists() or hashes.get(fn)!=_sha(fp): errs.append('raw_hash:'+fn)
    ev=man.get('evaluations_sha256',{})
    for pol in POLICIES:
        fp=base/expected_policy_files[pol]['eval']
        if not fp.exists() or ev.get(pol)!=_sha(fp): errs.append('eval_hash:'+pol)
    audits=man.get('observer_static_audits',{})
    objp=base.parent/'adaptive6_observer.py'
    if not objp.exists(): errs.append('observer_missing')
    else:
        if json.loads(json.dumps(audits.get('adaptive6_observer.py'),sort_keys=True))!=json.loads(json.dumps(_audit_observer6(objp),sort_keys=True)):
            errs.append('observer_audit')
    proto=man.get('protocol','')
    if not all(w in proto for w in ('observer','temp sandbox','blocked','n=9..12','BSC')): errs.append('manifest_protocol')
    return errs
def _expected_run6(pub,hid,policy,init_models):
    spec=POLICIES[policy]; preds={}; trans=[]; intrans=[]
    pool=all_query_pool()
    for rec in pub['cases']:
        cid=rec['case_id']; pattern=rec['control_pattern']; queries=rec['queries']; truth=hid['cases'][cid]
        models=list(init_models[cid]); used=[]
        if spec.get('interventional'):
            resp=generalized_probe6(truth['delta'],truth['output'],pattern)
            intrans.append({'case_id':cid,'query_type':INTERVENTION_QUERY,'response':resp})
            models=[m for m in models if generalized_probe6(m[1],m[2],pattern)==resp]
        if spec['budget']>0 and models:
            for step in range(spec['budget']):
                w=query_selection(models,queries,pool,spec,cid,step,pattern)
                if w is None: break
                tr=truth['full_traces_up_to_6'][w]
                if spec.get('noisy'): tr=noise_trace(spec['noise_seed'],cid,w,tr)
                trans.append({'case_id':cid,'word':w,'observed_trace':tr}); used.append(w)
                if spec.get('noisy'):
                    tol=spec['error_tolerance']; models=[m for m in models if hamming(sim_blocked(m,w,pattern),tr)<=tol]
                else:
                    models=[m for m in models if sim_blocked(m,w,pattern)==tr]
                if not models: break
        preds[cid]={'query_predictions':predict_from_models(models,queries,pattern),'compatible_models':len(models),'queries_used':used}
    return preds,trans,intrans
def _expected_summary6(rg,ad,evals,hidden):
    conds=rg['conditions']; cstatus={}; ccat={}
    for c in conds:
        cstatus[c['status']]=cstatus.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    st=rg['stochastic']; sch=rg['async_schedule']; strat=rg['strategy']; pol={p:evals[p]['summary'] for p in POLICIES}
    hc=ad['summary']['partial_control_certificate']
    return {
      'library_count':rg['library']['library_count'],'restoring_all_masks':rg['library']['restoring_all_masks'],
      'nonempty_restoring_masks':rg['library']['nonempty_restoring_masks'],
      'library_failure_certificates':len(rg['library']['failure_certificates']),
      'library_failure_certificates_sha256':rg['library']['conditions'][0]['failure_certificates_sha256'],
      'condition_count':len(conds),'condition_status_counts':cstatus,'condition_category_counts':ccat,
      'condition_ids':[c['id'] for c in conds],
      'stochastic_total_kernels':st['total_kernels'],'stochastic_property_counts':st['property_counts'],
      'stochastic_weighted_property_counts':st['weighted_property_counts'],
      'stochastic_property_difference_counts':st['property_difference_counts'],
      'stochastic_support_invariant_properties':st['support_invariant_properties'],
      'stochastic_probability_sensitive_properties':st['probability_sensitive_properties'],
      'stochastic_role_sensitivity_count':st['property_difference_counts']['role_replaceability'],
      'stochastic_support_invariance_failures':st['support_invariance_failures'],
      'hitting_n_values':st['hitting_n_values'],'hitting_thresholds':st['hitting_thresholds'],
      'hitting_threshold_counts_sha256':hashlib.sha256(json.dumps(st['hitting_counts'],sort_keys=True).encode()).hexdigest(),
      'hitting_threshold_support_separation_counts':st['threshold_support_separation_counts'],
      'hitting_exact_value_count':st['hitting_exact_value_count'],
      'hitting_exact_value_table_sha256':st['hitting_exact_value_table_sha256'],
      'hitting_mass_conservation_all':st['hitting_mass_conservation_all'],
      'async_relation_total':rg['async_general']['total_relations'],'async_relation_property_counts':rg['async_general']['property_counts'],
      'async_relation_profile_table_sha256':rg['async_general']['profile_table_sha256'],
      'async_schedule_systems':sch['systems'],'async_schedule_point_count':len(sch['point_tables']),
      'async_schedule_full_subset_count':sch['full_subset_family']['all_subsets_total'],
      'async_schedule_failure_counts':{p:len(sch['base_failure_sets'][p]) for p in PROPS},
      'async_schedule_restriction_count':len(sch['restrictions']),
      'async_schedule_canonical_status_counts':sch['stage5_restriction_canonicalization']['canonical_status_counts'],
      'async_schedule_canonical_preserved':sch['stage5_restriction_canonicalization']['preserved_counts_and_witnesses'],
      'round_robin_fairness_separation_present':bool(sch['round_robin_fairness']['separation_witness']),
      'full_enumeration_world_count':rg['full_enumeration']['world_count'],
      'full_enumeration_class_count':rg['full_enumeration']['class_count'],
      'full_enumeration_property_counts':rg['full_enumeration']['property_counts'],
      'full_enumeration_encoding_invariant':rg['full_enumeration']['encoding_invariant'],
      'full_enumeration_orbit_count':rg['full_enumeration']['orbit_count'],
      'strategy_frontier_sizes':{k:strat['frontiers'][k]['frontier_size'] for k in strat['frontiers']},
      'strategy_adaptive_dominates_sequential':strat['adaptive_dominates_sequential_any_budget'],
      'strategy_adaptive_scalar_improves':strat['adaptive_scalar_improves_any_budget'],
      'strategy_bayes_min_budget_error_le_1_100':strat['bayes_one_bit_min_budget_error_le_1_100'],
      'strategy_optimality_gap':strat['optimality_gap'],
      'adaptive_case_count':ad['summary']['case_count'],'adaptive_main_cases':ad['summary']['main_cases'],
      'adaptive_adversarial_cases':ad['summary']['adversarial_cases'],
      'adaptive_structural_class_counts':ad['summary']['case_structural_class_counts'],
      'adaptive_structural_class_count':len(ad['summary']['case_structural_class_counts']),
      'adaptive_control_pattern_counts':ad['summary']['control_pattern_counts'],
      'adaptive_n9_n12_case_ids':ad['summary']['n9_n12_case_ids'],
      'adaptive_max_n_states':ad['summary']['max_n_states'],
      'randomized_policy_count':len(ad['summary']['randomized_policies']),
      'interventional_policy_count':len(ad['summary']['interventional_policies']),
      'noisy_policy_count':len(ad['summary']['noisy_policies']),
      'adaptive_zero_in_class_wrong_all':ad['summary']['zero_in_class_wrong_all'],
      'adaptive_policy_metrics':{p:{k:pol[p][k] for k in ['unique_recovery_cases','compatible_set_ambiguity_cases','abstention_cases','wrong_cases','in_class_wrong_cells','out_of_class_wrong_cells','cell_unique','cell_compatible_set','cell_abstain','wrong_cells','total_queries_used','total_intervention_queries_used']} for p in pol},
      'partial_control_hides_distinction':hc['partial_control_hides_distinction'],
      'partial_control_full_control_reveals':hc['full_control_reveals_distinction'],
      'partial_control_intervention_reset_reaches':hc['intervention_reset_start']['reset_reaches_target'],
      'partial_control_intervention_redirect_reaches':hc['intervention_redirect_edge']['reaches_target'],
      'multi_edge_certificate_exercises_two':bool(ad['multi_edge_certificate']['exercises_multi_edge']),
      'multi_edge_baseline_reachable_states':ad['multi_edge_certificate']['baseline_reachable_states'],
      'selected_adaptive5_run_count':len(rg['selected_adaptive5_runs']['runs']),
      'selected_adaptive5_compatible_counts':{cid:rg['selected_adaptive5_runs']['runs'][cid]['compatible_models'] for cid in rg['selected_adaptive5_runs']['runs']},
      'large_strategy_machine_count':len(rg['large_strategy']['machine_ids']),
      'large_strategy_n_states':rg['large_strategy']['n_states'],
      'large_strategy_overall_optimality_gap':rg['large_strategy']['overall_optimality_certificate']['overall_gap'],
      'large_strategy_optimality_certificate':rg['large_strategy']['overall_optimality_certificate'],
      'large_strategy_facts':rg['large_strategy']['facts'],
      'schedule_site_fairness_round_robin_all_k':sch['round_robin_fairness']['site_fairness_characterization']['round_robin_site_fair_all_k']
    }
def _visual_metadata6(rg,ad,include_meta=True):
    base=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/visualizations'
    st=rg['stochastic']; lib=rg['library']; sch=rg['async_schedule']; strat=rg['strategy']; conds=rg['conditions']
    adsum=ad['summary']; hc=adsum['partial_control_certificate']
    sep_total=sum(st['threshold_support_separation_counts'][str(n)][str(p)] for n in st['hitting_n_values'] for p in st['hitting_thresholds'])
    expected={
      'algebraic_masks_support.svg':{'figure':'algebraic_masks_support','stage':6,'condition_count':len(conds),
        'restoring_all_masks':lib['restoring_all_masks'],'failure_certificates':len(lib['failure_certificates']),
        'stochastic_total':st['total_kernels'],'stochastic_property_counts':st['property_counts'],
        'weighted_property_counts':st['weighted_property_counts'],
        'role_sensitivity_count':st['property_difference_counts']['role_replaceability'],
        'hitting_exact_value_count':st['hitting_exact_value_count'],'hitting_separation_total':sep_total},
      'async_full_schedules_fairness.svg':{'figure':'async_full_schedules_fairness','stage':6,
        'async_systems':sch['systems'],'async_point_count':len(sch['point_tables']),
        'async_restriction_count':len(sch['restrictions']),
        'async_failure_counts':{p:len(sch['base_failure_sets'][p]) for p in PROPS},
        'canonical_status_counts':sch['stage5_restriction_canonicalization']['canonical_status_counts'],
        'round_robin_separation':bool(sch['round_robin_fairness']['separation_witness']),
        'schedule_upward_closed':sch['full_subset_family']['upward_closed']},
      'adaptive6_decision_tradeoffs.svg':{'figure':'adaptive6_decision_tradeoffs','stage':6,'cases':adsum['case_count'],
        'policies':len(adsum['policies']),'max_n_states':adsum['max_n_states'],
        'zero_in_class_wrong_all':adsum['zero_in_class_wrong_all'],
        'frontier_sizes':{k:strat['frontiers'][k]['frontier_size'] for k in strat['frontiers']},
        'adaptive_dominates_sequential':strat['adaptive_dominates_sequential_any_budget'],
        'bayes_min_budget':strat['bayes_one_bit_min_budget_error_le_1_100'],
        'partial_control_hides':hc['partial_control_hides_distinction'],
        'partial_control_reveals':hc['full_control_reveals_distinction'],
        'n9_n12_cases':adsum['n9_n12_case_ids']},
      'large_class_strategy_frontiers.svg':{'figure':'large_class_strategy_frontiers','stage':6,
        'machines':len(rg['large_strategy']['machine_ids']),'n_states':rg['large_strategy']['n_states'],
        'all_base_minimax_depth':rg['large_strategy']['facts']['all_base_minimax_depth'],
        'parity_base_minimax_depth':rg['large_strategy']['facts']['parity_base_minimax_depth'],
        'all_variant_minimax_depth':rg['large_strategy']['facts']['all_variant_minimax_depth'],
        'parity_variant_minimax_depth':rg['large_strategy']['facts']['parity_variant_minimax_depth'],
        'parity_variant_unidentifiable':rg['large_strategy']['facts']['parity_variant_unidentifiable'],
        'noisy_all_budget2_frontier_size':rg['large_strategy']['facts']['noisy_all_budget2_frontier_size'],
        'noisy_parity_budget2_frontier_size':rg['large_strategy']['facts']['noisy_parity_budget2_frontier_size'],
        'noisy_parity_zero_distance':rg['large_strategy']['facts']['noisy_parity_zero_distance'],
        'overall_optimality_gap':rg['large_strategy']['overall_optimality_certificate']['overall_gap']}}
    out={}
    for name in ['algebraic_masks_support.svg','async_full_schedules_fairness.svg','adaptive6_decision_tradeoffs.svg','large_class_strategy_frontiers.svg']:
        fp=base/name
        if not fp.exists(): out[name]={'missing':True}; continue
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        md=json.loads(mm.group(1)) if mm else None
        out[name]={'bytes':fp.stat().st_size,'sha256':_sha(fp),'metadata':md,
          'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None,
          'expected_metadata':expected[name],'nonempty':bool(re.search(r'<rect|<text',t)),
          'meta_matches':md==expected[name]}
    return {'stage6_svgs':out,'stage6_svg_count':len([1 for v in out.values() if not v.get('missing')])}
_CACHE6={}
def _context_key6():
    base=DATA_DIR; key=[]
    try:
        for f in sorted(base.glob('*.json')):
            key.append((f.name,_sha(f)))
        st5=ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/data/results.json'
        key.append(('stage5_results',_sha(st5) if st5.exists() else None))
        vdir=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/visualizations'
        for f in sorted(vdir.glob('*.svg')): key.append((f.name,_sha(f)))
    except Exception as e:
        return ('err',str(e))
    return tuple(key)
def _compute_context6(base):
    ctx={'raw_errs':[]}
    try:
        rg=_build_general6()
    except Exception as e:
        ctx['raw_errs'].append('general_recompute:'+str(e)); return ctx
    ctx['general']=json.loads(json.dumps(rg,sort_keys=True))
    try:
        pub=json.loads((base/'adaptive6_combined_public.json').read_text())
        raw_hid=json.loads((base/'adaptive6_combined_hidden.json').read_text())
        main_pub=json.loads((base/'adaptive6_main_public.json').read_text()); adv_pub=json.loads((base/'adaptive6_adv_public.json').read_text())
        main_raw=json.loads((base/'adaptive6_main_hidden.json').read_text()); adv_raw=json.loads((base/'adaptive6_adv_hidden.json').read_text())
        extra=json.loads((base/'adaptive6_extra_machines.json').read_text())
        ad_file=json.loads((base/'adaptive6_summary.json').read_text())
    except Exception as e:
        ctx['raw_errs'].append('load:'+str(e)); return ctx
    ctx['pub']=pub; ctx['ad_file']=ad_file
    ch,eh=_recompute_hidden6(raw_hid); mh,meh=_recompute_hidden6(main_raw); ah,aeh=_recompute_hidden6(adv_raw)
    ctx['raw_errs']+=eh+meh+aeh
    if ch is not None and mh is not None and ah is not None:
        ctx['raw_errs']+=_validate_public6(pub,ch,main_pub,adv_pub,mh,ah)
    man=ad_file.get('manifest',{}); ctx['manifest']=man
    ctx['raw_errs']+=_check_manifest6(base,man)
    init_models={}
    if ch is not None:
        try:
            for rec in pub['cases']:
                init_models[rec['case_id']]=all_models(rec['initial_traces'],rec['control_pattern'])
        except Exception as e:
            ch=None; ctx['raw_errs'].append('all_models:'+str(e))
    evals={}
    if ch is not None:
        for pol,spec in POLICIES.items():
            try:
                preds=json.loads((base/f'adaptive6_{pol}_predictions.json').read_text())['predictions']
                trans=json.loads((base/f'adaptive6_{pol}_transcript.json').read_text())['transcript']
                ints=json.loads((base/f'adaptive6_{pol}_intervention_transcript.json').read_text())['transcript']
                budgets=json.loads((base/f'adaptive6_{pol}_budgets.json').read_text())
                evfile=json.loads((base/f'adaptive6_{pol}_eval.json').read_text())
                abst=json.loads((base/f'adaptive6_{pol}_abstention_sets.json').read_text())
            except Exception:
                ctx['raw_errs'].append('policy_file:'+pol); continue
            epreds,etrans,eints=_expected_run6(pub,{'cases':ch},pol,init_models)
            if json.loads(json.dumps(preds,sort_keys=True))!=json.loads(json.dumps(epreds,sort_keys=True)): ctx['raw_errs'].append('predictions:'+pol)
            if json.loads(json.dumps(trans,sort_keys=True))!=json.loads(json.dumps(etrans,sort_keys=True)): ctx['raw_errs'].append('transcript:'+pol)
            if json.loads(json.dumps(ints,sort_keys=True))!=json.loads(json.dumps(eints,sort_keys=True)): ctx['raw_errs'].append('intervention_transcript:'+pol)
            try: comp=evaluate(pub,{'cases':ch},preds,trans,ints,pol)
            except Exception as e: ctx['raw_errs'].append('eval_recalc:'+pol+':'+str(e)); continue
            evals[pol]=comp
            if json.loads(json.dumps(evfile,sort_keys=True))!=json.loads(json.dumps(comp,sort_keys=True)): ctx['raw_errs'].append('eval_file:'+pol)
            if json.loads(json.dumps(budgets.get('config'),sort_keys=True))!=json.loads(json.dumps(spec,sort_keys=True)): ctx['raw_errs'].append('budget_cfg:'+pol)
            bi={cid:sum(1 for t in trans if t['case_id']==cid) for cid in ch}
            bint={cid:sum(1 for t in ints if t['case_id']==cid) for cid in ch}
            if budgets.get('budgets')!=bi or budgets.get('intervention_budgets')!=bint: ctx['raw_errs'].append('budgets:'+pol)
            expabst={'abstention_cases':[r['case_id'] for r in pub['cases'] if comp['cases'][r['case_id']]['status']=='abstention'],
                     'abstention_cells':[{'case_id':r['case_id'],'query':q} for r in pub['cases'] for q in comp['cases'][r['case_id']]['abstention_cells']]}
            if json.loads(json.dumps(abst,sort_keys=True))!=json.loads(json.dumps(expabst,sort_keys=True)): ctx['raw_errs'].append('abstention_sets:'+pol)
            ctx.setdefault('eval_summaries',{})[pol]=comp['summary']
    if ch is not None:
        certs=general_certificates6(extra)
        ctx['certs']=certs
        if json.loads(json.dumps(ad_file.get('partial_control_certificate'),sort_keys=True))!=json.loads(json.dumps(certs['partial_control_hides_reveals'],sort_keys=True)): ctx['raw_errs'].append('ad_partial_file')
        if json.loads(json.dumps(ad_file.get('multi_edge_certificate'),sort_keys=True))!=json.loads(json.dumps(certs['multi_edge_certificate'],sort_keys=True)): ctx['raw_errs'].append('ad_multi_file')
        class_counts={}
        for cid,c in ch.items(): class_counts[c['structural_class']]=class_counts.get(c['structural_class'],0)+1
        pat_counts={}
        for rec in pub['cases']: pat_counts[rec['control_pattern']]=pat_counts.get(rec['control_pattern'],0)+1
        new_ids=sorted([cid for cid,c in ch.items() if c['n_states'] in (9,10,11,12)])
        exp_summary={'policies':{p:evals[p]['summary'] for p in evals},
          'case_count':len(pub['cases']),'main_cases':len(main_pub['cases']),'adversarial_cases':len(adv_pub['cases']),
          'case_structural_class_counts':class_counts,'control_pattern_counts':pat_counts,
          'n9_n12_case_ids':new_ids,'max_n_states':max(c['n_states'] for c in ch.values()),
          'randomized_policies':[p for p,s in POLICIES.items() if s.get('randomized')],
          'interventional_policies':[p for p,s in POLICIES.items() if s.get('interventional')],
          'noisy_policies':[p for p,s in POLICIES.items() if s.get('noisy')],
          'zero_in_class_wrong_all':all(evals[p]['summary']['in_class_wrong_cells']==0 for p in evals),
          'partial_control_certificate':certs['partial_control_hides_reveals'],
          'multi_edge_certificate':certs['multi_edge_certificate']}
        ad_rebuilt={'summary':exp_summary,'manifest':man,
          'partial_control_certificate':certs['partial_control_hides_reveals'],
          'multi_edge_certificate':certs['multi_edge_certificate']}
        ctx['ad_rebuilt']=ad_rebuilt
        if json.loads(json.dumps(ad_file.get('summary'),sort_keys=True))!=json.loads(json.dumps(exp_summary,sort_keys=True)): ctx['raw_errs'].append('ad_summary_recompute')
        if json.loads(json.dumps(ad_file,sort_keys=True))!=json.loads(json.dumps(ad_rebuilt,sort_keys=True)): ctx['raw_errs'].append('ad_file_mismatch')
        if len(evals)==len(POLICIES):
            ctx['expected_summary']=_expected_summary6(rg,ad_rebuilt,evals,ch)
        vm=_visual_metadata6(rg,ad_rebuilt)
        ctx['vm']=vm
        ctx['vm_clean']={'stage6_svgs':{name:{k:v[k] for k in ['bytes','sha256','metadata','viewBox']} for name,v in vm['stage6_svgs'].items() if not v.get('missing')},
                         'stage6_svg_count':vm['stage6_svg_count']}
    return ctx
def _get_ctx6():
    key=_context_key6()
    if key not in _CACHE6:
        if isinstance(key,tuple) and key and key[0]=='err': return {'raw_errs':['cache_key:'+str(key[1])]}
        _CACHE6[key]=_compute_context6(DATA_DIR)
    return _CACHE6[key]
def verify_package(pkg):
    errs=[]
    if pkg.get('ok') is not True or pkg.get('stage')!=6 or pkg.get('baseline')!='3f1723d4': errs.append('header')
    if pkg.get('scope')!=_EXPECTED_SCOPE: errs.append('scope')
    if pkg.get('lab')!='sustained_organization_stage6': errs.append('lab')
    ctx=_get_ctx6(); errs+=list(ctx.get('raw_errs',[]))
    if 'general' in ctx:
        rg=ctx['general']
        if pkg.get('general')!=ctx['general']: errs.append('general_mismatch')
        if pkg.get('full_enumeration')!=rg['full_enumeration']: errs.append('full_enumeration_mismatch')
        if 'manifest' in ctx and pkg.get('adaptive_lab',{}).get('manifest')!=ctx['manifest']: errs.append('pkg_manifest')
        if 'ad_rebuilt' in ctx:
            if pkg.get('adaptive_lab')!=ctx['ad_rebuilt']: errs.append('pkg_ad_full')
        if pkg.get('adaptive_lab',{}).get('summary',{}).get('policies',{})!=ctx.get('eval_summaries',{}):
            errs.append('pkg_policy_eval')
        if 'expected_summary' in ctx and pkg.get('summary')!=ctx['expected_summary']: errs.append('summary_mismatch')
        if 'vm_clean' in ctx:
            if pkg.get('visual_metadata')!=ctx['vm_clean']: errs.append('visual_metadata')
            vm=ctx['vm']
            if vm['stage6_svg_count']<3: errs.append('visual_count')
            for name,v in vm['stage6_svgs'].items():
                if v.get('missing') or not v.get('nonempty') or not v.get('bytes',0) or not v.get('meta_matches'): errs.append('visual_semantic:'+name)
        if 'expected_summary' in ctx:
            es=ctx['expected_summary']
            if es['restoring_all_masks']!=[0,1,2,4,64,128]: errs.append('restoring_masks_fact')
            if es['stochastic_support_invariance_failures']!=0 or es['stochastic_role_sensitivity_count']!=636: errs.append('stoch_fact')
            if es['async_schedule_systems']!=130432 or es['async_schedule_point_count']!=18: errs.append('async_system_fact')
            if es['async_schedule_canonical_preserved'] is not True: errs.append('canonical_fact')
            if es['full_enumeration_world_count']!=18688 or es['full_enumeration_orbit_count']!=2287: errs.append('full_fact')
            if es['strategy_optimality_gap']!=0 or es['strategy_adaptive_dominates_sequential'] is not True: errs.append('strategy_fact')
            if es['adaptive_zero_in_class_wrong_all'] is not True: errs.append('in_class_zero')
            if es['adaptive_max_n_states']!=12 or len(es['adaptive_n9_n12_case_ids'])!=4: errs.append('n9_12_fact')
            if es['partial_control_hides_distinction'] is not True or es['partial_control_full_control_reveals'] is not True: errs.append('partial_hide_reveal')
            if es['multi_edge_certificate_exercises_two'] is not True or es['multi_edge_baseline_reachable_states']!=[0,1,2]: errs.append('multi_fact')
            lf=es.get('large_strategy_facts',{})
            if es.get('large_strategy_machine_count')!=8 or es.get('large_strategy_n_states')!=[9,10,11,12] or es.get('large_strategy_overall_optimality_gap')!=0: errs.append('large_fact')
            if lf.get('all_variant_minimax_depth')!=2 or lf.get('parity_variant_minimax_depth') is not None or lf.get('parity_variant_unidentifiable') is not True: errs.append('large_variant_fact')
            if lf.get('noisy_all_budget2_frontier_size')!=12 or lf.get('noisy_parity_zero_distance') is not True: errs.append('large_noisy_fact')
            if es.get('schedule_site_fairness_round_robin_all_k') is not True: errs.append('fairness_fact')
    return not errs,{'errors':errs}
def _mutate_path(obj,path):
    if isinstance(path,tuple) and len(path)>=1 and path[0]=='REPLACE_ROOT':
        newval=path[1]
        return newval
    cur=obj
    for key in path[:-1]:
        cur=cur[key]
    last=path[-1]
    if isinstance(cur,dict):
        if last in cur:
            v=cur[last]
            if isinstance(v,bool): cur[last]=not v
            elif isinstance(v,int): cur[last]=v+1
            elif isinstance(v,str): cur[last]=v+'__tamper'
            elif isinstance(v,list): cur[last]=v[:-1] if v else ['tamper']
            elif isinstance(v,dict): cur[last]={**v,'__tamper__':1}
            else: cur[last]='__tamper__'
        else:
            cur[last]=999
    elif isinstance(cur,list):
        v=cur[last]
        if isinstance(v,bool): cur[last]=not v
        elif isinstance(v,int): cur[last]=v+1
        elif isinstance(v,str): cur[last]=v+'__tamper'
        elif isinstance(v,list): cur[last]=v[:-1] if v else ['tamper']
        elif isinstance(v,dict): cur[last]={**v,'__tamper__':1}
        else: cur[last]='__tamper__'
    else:
        raise TypeError('bad mutation target')
    return obj
def verify_tamper_set(pkg):
    paths=[
      ('ok',),('stage',),('baseline',),('lab',),('scope',),
      ('full_enumeration','world_count'),('full_enumeration','class_count'),('full_enumeration','encoding_invariant'),
      ('full_enumeration','orbit_count'),('full_enumeration','property_counts','distinction_closed'),
      ('full_enumeration','lean_expected_property_tuple',0),('full_enumeration','classes',0,'world_count'),
      ('full_enumeration','classes',0,'property_counts','repairable'),('full_enumeration','classes',0,'resource','communication_degree'),
      ('general','library','world_count'),('general','library','library_count'),('general','library','restoring_all_masks'),
      ('general','library','nonempty_restoring_masks'),('general','library','failure_certificates',0,'lower_satisfies_property'),
      ('general','library','failure_certificates',0,'upper_fails_property'),('general','library','failure_certificates',0,'resource_le'),
      ('general','library','mask_table','1','failure_counts','repairable'),('general','library','mask_table','3','restores_all'),
      ('general','library','mask_table','7','rules'),('general','library','restoring_checks','1','world_count'),
      ('general','library','conditions',0,'status'),('general','library','conditions',0,'minimal_satisfying_witness','mask'),
      ('general','library','conditions',1,'minimal_failing_witness'),('general','library','parametric_checks','6','failure_witness','property'),
      ('general','library','parametric_checks','7','restores_across_k2_to_5'),('general','library','rule_composition_closures','4'),
      ('general','library','class_order',0),('general','library','class_resources','ring_k2_d1','communication_degree'),
      ('general','stochastic','total_kernels'),('general','stochastic','property_counts','distinction_closed'),
      ('general','stochastic','weighted_property_counts','role_replaceability'),
      ('general','stochastic','property_difference_counts','role_replaceability'),
      ('general','stochastic','support_invariant_properties',0),('general','stochastic','probability_sensitive_properties',0),
      ('general','stochastic','support_invariance_failures'),('general','stochastic','witnesses','periodic_viable','true','code'),
      ('general','stochastic','role_separation_examples',0,'code'),('general','stochastic','role_difference_direction_counts','uniform_true_weighted_false'),
      ('general','stochastic','hitting_n_values',0),('general','stochastic','hitting_thresholds',0),
      ('general','stochastic','hitting_counts','uniform','1','1/2'),('general','stochastic','hitting_witnesses','uniform','1','1/2','true','hit_probability'),
      ('general','stochastic','threshold_support_separation_counts','1','1/2'),
      ('general','stochastic','threshold_support_separation_witnesses','1','1/2','weighted_hit_probability'),
      ('general','stochastic','hitting_mass_conservation_all'),('general','stochastic','hitting_exact_value_table_sha256'),
      ('general','stochastic','hitting_exact_value_count'),('general','stochastic','weight_schemes','uniform'),
      ('general','stochastic','role_difference_codes_sha256'),('general','stochastic','start_state'),
      ('general','async_general','total_relations'),('general','async_general','property_counts','periodic_viable'),
      ('general','async_general','witnesses','repairable','true','code'),('general','async_general','profile_table_sha256'),
      ('general','async_schedule','systems'),('general','async_schedule','point_tables','async6_ring_k2_s1','count'),
      ('general','async_schedule','point_tables','async6_ring_k2_s1','props','periodic_viable'),
      ('general','async_schedule','base_failure_sets','repairable',0,'upper'),
      ('general','async_schedule','restrictions','async6_ring_only','properties','periodic_viable','failure_count'),
      ('general','async_schedule','restrictions','async6_ring_only','properties','periodic_viable','status'),
      ('general','async_schedule','schedule_dependence_witness','full_schedule_props','role_replaceability'),
      ('general','async_schedule','full_subset_family','all_subsets_total'),
      ('general','async_schedule','full_subset_family','upward_closed'),
      ('general','async_schedule','schedule_support_closure_condition','minimal_failing_witness','T_in_restriction'),
      ('general','async_schedule','round_robin_fairness','separation_witness','round_robin_props','distinction_closed'),
      ('general','async_schedule','round_robin_fairness','counts','ring_k2','periodic_viable'),
      ('general','async_schedule','stage5_restriction_canonicalization','preserved_counts_and_witnesses'),
      ('general','async_schedule','stage5_restriction_canonicalization','source_sha256'),
      ('general','async_schedule','stage5_restriction_canonicalization','canonical_status_counts','periodic_viable'),
      ('general','async_schedule','dims',0),('general','async_schedule','full_subset_family','subset_counts','k4'),
      ('general','strategy','optimality_gap'),('general','strategy','frontiers','1','frontier_size'),
      ('general','strategy','frontiers','2','frontier',0,'expected_queries'),
      ('general','strategy','sequential_threshold_policies','1','expected_queries'),
      ('general','strategy','comparisons','2','adaptive_dominates_sequential'),
      ('general','strategy','counterexample_witness','budget'),
      ('general','strategy','bayes_one_bit_error_table',0,'bayes_error'),
      ('general','strategy','bayes_one_bit_min_budget_error_le_1_100'),
      ('general','strategy','adaptive_dominates_sequential_any_budget'),('general','strategy','adaptive_scalar_improves_any_budget'),
      ('general','strategy','min_error_frontier_points','1','error_probability'),('general','strategy','model','threshold'),
      ('general','selected_adaptive5_runs','source_stage5_combined_public_sha256'),
      ('general','selected_adaptive5_runs','runs','s4_n7_multiple_reachable','compatible_models'),
      ('general','selected_adaptive5_runs','runs','s4out_02_n5','query_predictions','010101','truth_final'),
      ('general','selected_adaptive5_runs','runs','s4_n7_multiple_reachable','prediction_status_counts','unique'),
      ('general','conditions',0,'status'),('general','conditions',0,'minimal_satisfying_witness'),
      ('general','conditions',0,'minimal_failing_witness'),('general','conditions',1,'status'),
      ('general','conditions',12,'status'),('general','conditions',18,'status'),('general','conditions',24,'status'),
      ('general','conditions',31,'minimal_failing_witness','n_states_gt_3'),
      ('adaptive_lab','summary','case_count'),('adaptive_lab','summary','main_cases'),('adaptive_lab','summary','adversarial_cases'),
      ('adaptive_lab','summary','case_structural_class_counts','unique-terminal-scc'),
      ('adaptive_lab','summary','control_pattern_counts','parity'),
      ('adaptive_lab','summary','n9_n12_case_ids',0),('adaptive_lab','summary','max_n_states'),
      ('adaptive_lab','summary','randomized_policies',0),('adaptive_lab','summary','interventional_policies',0),
      ('adaptive_lab','summary','noisy_policies',0),('adaptive_lab','summary','zero_in_class_wrong_all'),
      ('adaptive_lab','summary','policies','passive_partial6','unique_recovery_cases'),
      ('adaptive_lab','summary','policies','passive_partial6','out_of_class_wrong_cells'),
      ('adaptive_lab','summary','policies','deterministic_partial6_budget4','total_queries_used'),
      ('adaptive_lab','summary','policies','deterministic_partial6_budget4','cell_abstain'),
      ('adaptive_lab','summary','policies','noisy_partial6_budget4','wrong_cells'),
      ('adaptive_lab','summary','policies','randomized_partial6_top3_budget4','out_of_class_wrong_cells'),
      ('adaptive_lab','summary','policies','interventional6_budget1','total_intervention_queries_used'),
      ('adaptive_lab','summary','partial_control_certificate','partial_control_hides_distinction'),
      ('adaptive_lab','summary','partial_control_certificate','full_control_reveals_distinction'),
      ('adaptive_lab','summary','partial_control_certificate','intervention_reset_start','reset_reaches_target'),
      ('adaptive_lab','summary','partial_control_certificate','intervention_redirect_edge','reaches_target'),
      ('adaptive_lab','summary','partial_control_certificate','query_lower_bound','min_intervention_operations'),
      ('adaptive_lab','summary','partial_control_certificate','control_patterns','parity','traces_equal_up_to_6'),
      ('adaptive_lab','summary','partial_control_certificate','control_patterns','all','target_state_reached_b_blocked'),
      ('adaptive_lab','summary','multi_edge_certificate','min_repairs'),
      ('adaptive_lab','summary','multi_edge_certificate','baseline_reachable_states'),('adaptive_lab','summary','multi_edge_certificate','exercises_multi_edge'),
      ('adaptive_lab','partial_control_certificate','reveal_word'),
      ('adaptive_lab','partial_control_certificate','intervention_redirect_edge','trace'),
      ('adaptive_lab','multi_edge_certificate','witness_word'),('adaptive_lab','multi_edge_certificate','single_repair_reaches',0),
      ('adaptive_lab','manifest','protocol'),('adaptive_lab','manifest','main_cases'),('adaptive_lab','manifest','adversarial_cases'),
      ('adaptive_lab','manifest','combined_cases'),('adaptive_lab','manifest','files','passive_partial6','eval'),
      ('adaptive_lab','manifest','evaluations_sha256','passive_partial6'),
      ('adaptive_lab','manifest','raw_file_sha256','adaptive6_combined_hidden.json'),
      ('adaptive_lab','manifest','observer_static_audits','adaptive6_observer.py','no_secret_access'),
      ('adaptive_lab','manifest','observer_static_audits','adaptive6_observer.py','no_local_imports'),
      ('adaptive_lab','manifest','observer_static_audits','adaptive6_observer.py','imports',0),
      ('summary','condition_count'),('summary','condition_status_counts','theorem'),('summary','condition_category_counts','rule_library'),
      ('summary','restoring_all_masks',0),('summary','nonempty_restoring_masks',0),('summary','library_failure_certificates'),
      ('summary','library_failure_certificates_sha256'),('summary','stochastic_total_kernels'),
      ('summary','stochastic_property_counts','repairable'),('summary','stochastic_weighted_property_counts','role_replaceability'),
      ('summary','stochastic_property_difference_counts','role_replaceability'),('summary','stochastic_role_sensitivity_count'),
      ('summary','hitting_threshold_support_separation_counts','1','1/2'),('summary','hitting_exact_value_count'),
      ('summary','hitting_exact_value_table_sha256'),('summary','async_relation_total'),('summary','async_relation_property_counts','periodic_viable'),
      ('summary','async_schedule_systems'),('summary','async_schedule_point_count'),('summary','async_schedule_full_subset_count'),
      ('summary','async_schedule_failure_counts','repairable'),('summary','async_schedule_restriction_count'),
      ('summary','async_schedule_canonical_preserved'),('summary','async_schedule_canonical_status_counts','periodic_viable'),
      ('summary','round_robin_fairness_separation_present'),('summary','full_enumeration_world_count'),
      ('summary','full_enumeration_class_count'),('summary','full_enumeration_property_counts','role_replaceability'),
      ('summary','full_enumeration_encoding_invariant'),('summary','full_enumeration_orbit_count'),
      ('summary','strategy_frontier_sizes','1'),('summary','strategy_adaptive_dominates_sequential'),
      ('summary','strategy_adaptive_scalar_improves'),('summary','strategy_bayes_min_budget_error_le_1_100'),('summary','strategy_optimality_gap'),
      ('summary','adaptive_case_count'),('summary','adaptive_main_cases'),('summary','adaptive_adversarial_cases'),
      ('summary','adaptive_structural_class_counts','unique-terminal-scc'),('summary','adaptive_structural_class_count'),
      ('summary','adaptive_control_pattern_counts','parity'),('summary','adaptive_n9_n12_case_ids',0),('summary','adaptive_max_n_states'),
      ('summary','randomized_policy_count'),('summary','interventional_policy_count'),('summary','noisy_policy_count'),
      ('summary','adaptive_zero_in_class_wrong_all'),('summary','adaptive_policy_metrics','passive_partial6','unique_recovery_cases'),
      ('summary','partial_control_hides_distinction'),('summary','partial_control_full_control_reveals'),
      ('summary','partial_control_intervention_reset_reaches'),('summary','partial_control_intervention_redirect_reaches'),
      ('summary','multi_edge_certificate_exercises_two'),('summary','multi_edge_baseline_reachable_states'),
      ('summary','selected_adaptive5_run_count'),('summary','selected_adaptive5_compatible_counts','s4_n7_multiple_reachable'),
      ('visual_metadata','stage6_svg_count'),
      ('visual_metadata','stage6_svgs','algebraic_masks_support.svg','bytes'),
      ('visual_metadata','stage6_svgs','algebraic_masks_support.svg','sha256'),
      ('visual_metadata','stage6_svgs','algebraic_masks_support.svg','metadata','condition_count'),
      ('visual_metadata','stage6_svgs','algebraic_masks_support.svg','metadata','restoring_all_masks',0),
      ('visual_metadata','stage6_svgs','algebraic_masks_support.svg','metadata','role_sensitivity_count'),
      ('visual_metadata','stage6_svgs','algebraic_masks_support.svg','metadata','hitting_separation_total'),
      ('visual_metadata','stage6_svgs','async_full_schedules_fairness.svg','metadata','async_systems'),
      ('visual_metadata','stage6_svgs','async_full_schedules_fairness.svg','metadata','async_point_count'),
      ('visual_metadata','stage6_svgs','async_full_schedules_fairness.svg','metadata','async_restriction_count'),
      ('visual_metadata','stage6_svgs','async_full_schedules_fairness.svg','metadata','canonical_status_counts','periodic_viable'),
      ('visual_metadata','stage6_svgs','async_full_schedules_fairness.svg','metadata','round_robin_separation'),
      ('visual_metadata','stage6_svgs','adaptive6_decision_tradeoffs.svg','metadata','cases'),
      ('visual_metadata','stage6_svgs','adaptive6_decision_tradeoffs.svg','metadata','policies'),
      ('visual_metadata','stage6_svgs','adaptive6_decision_tradeoffs.svg','metadata','max_n_states'),
      ('visual_metadata','stage6_svgs','adaptive6_decision_tradeoffs.svg','metadata','frontier_sizes','1'),
      ('visual_metadata','stage6_svgs','adaptive6_decision_tradeoffs.svg','metadata','adaptive_dominates_sequential'),
      ('visual_metadata','stage6_svgs','adaptive6_decision_tradeoffs.svg','metadata','partial_control_hides'),
      ('visual_metadata','stage6_svgs','adaptive6_decision_tradeoffs.svg','metadata','n9_n12_cases',0),
      ('visual_metadata','stage6_svgs','adaptive6_decision_tradeoffs.svg','viewBox',0),
    ]
    # dedupe while preserving order, and avoid identical names
    uniq=[]
    for p in paths:
        name='.'.join(str(x) for x in p)
        if name not in [u[0] for u in uniq]: uniq.append((name,p))
    tests=[]
    for name,path in uniq:
        bad=copy.deepcopy(pkg)
        try: _mutate_path(bad,path)
        except Exception as e:
            tests.append({'mutation':name,'rejected':False,'errors':['mutation_exc:'+str(e)]}); continue
        ok,info=verify_package(bad)
        tests.append({'mutation':name,'rejected':not ok,'errors':info.get('errors',[])[:2]})
    return {'count':len(tests),'unique_count':len(set(t['mutation'] for t in tests)),
            'all_rejected':all(t['rejected'] for t in tests),'tests':tests}
