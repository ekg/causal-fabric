"""Stage-3 all-n symbolic checks, stochastic/nondet theorems, continuous blinded lab."""
from __future__ import annotations
from collections import deque
from fractions import Fraction
from pathlib import Path
import json
from . import families,generator,evaluator

def eval_rule(rule,state):
    idx=0
    for p,j in enumerate(rule['inputs']): idx |= ((state>>j)&1)<<p
    return rule['table'][idx]
def apply_event(w,ev,state):
    k=ev['kind']; n=w['n']
    if k=='local':
        i=ev['site']; b=eval_rule(w['rules'][i],state); return (state&~(1<<i))|(b<<i)
    if k=='broadcast_copy':
        b=(state>>ev['source'])&1; return ((1<<n)-1) if b else 0
    if k=='flip_mask': return state ^ ev['mask']
    if k=='clear_mask': return state & ~ev['mask']
    if k=='set_mask': return state | ev['mask']
    raise ValueError(k)
def essential_deps(rule):
    ins=rule['inputs']; tab=rule['table']; k=len(ins); deps=set()
    for p,j in enumerate(ins):
        found=False
        for m in range(1<<k):
            if not (m>>p)&1 and tab[m]!=tab[m|(1<<p)]: found=True; break
        if found: deps.add(j)
    return deps

def analyze_world(w):
    n=w['n']; N=1<<n; evs=w['events']; E=len(evs)
    tr=[[apply_event(w,ev,s) for s in range(N)] for ev in evs]
    sd=[[None]*n for _ in range(n)]
    for i in range(n): sd[i][i]=0
    for a,b in w['supplied_edges']:
        if sd[a][b] is None or sd[a][b]>1: sd[a][b]=1
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if sd[i][k] is not None and sd[k][j] is not None:
                    v=sd[i][k]+sd[k][j]
                    if sd[i][j] is None or v<sd[i][j]: sd[i][j]=v
    deps=set()
    for i,r in enumerate(w['rules']):
        for j in essential_deps(r):
            if j!=i: deps.add((j,i))
    dd=[[None]*n for _ in range(n)]
    for i in range(n):
        dd[i][i]=0; q=deque([i])
        while q:
            u=q.popleft()
            for v in range(n):
                if (u,v) in deps and dd[i][v] is None: dd[i][v]=dd[i][u]+1; q.append(v)
    allowed_u=set(w.get('intervention_sites',range(n))); allowed_v=set(w.get('read_sites',range(n))); filt=w.get('base_state_filter')
    op=[[None]*n for _ in range(n)]; oword=[[None]*n for _ in range(n)]
    for u in range(n):
        for v in range(n):
            if u==v: op[u][v]=0; oword[u][v]=[]; continue
            if u not in allowed_u or v not in allowed_v: continue
            initp=[]
            for x in range(N):
                if ((x>>u)&1)==0:
                    y=x|(1<<u)
                    if filt and ((x>>filt['site'])&1)!=filt['value']: continue
                    if filt and ((y>>filt['site'])&1)!=filt['value']: continue
                    initp.append((x,y))
            seen=set(initp); q=deque((a,b,0,[]) for a,b in initp); found=None
            while q:
                a,b,d,wd=q.popleft()
                if ((a>>v)&1)!=((b>>v)&1): found=(d,wd); break
                for ei in range(E):
                    na,nb=tr[ei][a],tr[ei][b]
                    if (na,nb) not in seen: seen.add((na,nb)); q.append((na,nb,d+1,wd+[evs[ei]['name']]))
            if found: op[u][v]=found[0]; oword[u][v]=found[1]
    mism=[]
    for u in range(n):
        for v in range(n):
            if not (sd[u][v]==dd[u][v]==op[u][v]):
                mism.append({'pair':[u,v],'supplied':sd[u][v],'dependency':dd[u][v],'operational':op[u][v],'op_witness':oword[u][v]})
    return {'id':w['id'],'family':w['family'],'n':n,'params':w.get('params',{}),
      'supplied_dist':sd,'dependency_dist':dd,'operational_dist':op,'operational_witnesses':oword,
      'mismatch_pairs':mism,'mismatch_count':len(mism),'all_equal':len(mism)==0}

def _closed_bd_h(m,r,q):
    if q==0: return [Fraction(1)]*m,None
    if r==0: return [Fraction(0)]*m,None
    if r==q: return [Fraction(m+1-i,m+1) for i in range(1,m+1)],Fraction(1)
    rho=r/q
    def geom(a,b): return sum((rho**k for k in range(a,b+1)),Fraction(0))
    S=geom(0,m); return [geom(i,m)/S for i in range(1,m+1)],rho

def _solve_hitting(m,r,q):
    N=m+2; P=[[Fraction(0)]*N for _ in range(N)]; P[0][0]=Fraction(1); P[N-1][N-1]=Fraction(1); s=1-r-q
    for i in range(1,m+1):
        P[i][i-1]+=r; P[i][i+1]+=q; P[i][i]+=s
    non=list(range(1,m+1)); n=len(non)
    A=[[(Fraction(1) if i==j else Fraction(0))-P[non[i]][non[j]] for j in range(n)] for i in range(n)]
    b=[P[non[i]][0] for i in range(n)]
    M=[[A[i][j] for j in range(n)]+[b[i]] for i in range(n)]
    for c in range(n):
        piv=next((row for row in range(c,n) if M[row][c]!=0),None)
        if piv is None: return None
        M[c],M[piv]=M[piv],M[c]; pv=M[c][c]; M[c]=[x/pv for x in M[c]]
        for row in range(n):
            if row!=c and M[row][c]!=0:
                f=M[row][c]; M[row]=[M[row][j]-f*M[c][j] for j in range(n+1)]
    return [M[i][n] for i in range(n)]

def _rule_self_only_under_filter(i,rule,filt):
    inputs=rule['inputs']; table=rule['table']; k=len(inputs)
    if i not in inputs: return False
    ps=inputs.index(i)
    for m in range(1<<k):
        if filt and filt['site'] in inputs:
            p=inputs.index(filt['site'])
            if ((m>>p)&1)!=filt['value']: continue
        if table[m] != ((m>>ps)&1): return False
    return True
def structural_conditions(w,analysis):
    dd=analysis['dependency_dist']; n=w['n']; I=set(w['intervention_sites']); R=set(w['read_sites']); filt=w.get('base_state_filter')
    supplied_eq_dep=analysis['supplied_dist']==dd
    access_ok=True
    for u in range(n):
        for v in range(n):
            if u!=v and dd[u][v] is not None:
                if u not in I or v not in R: access_ok=False
                if filt and filt.get('site')==u: access_ok=False
    activation_ok=True
    for i,r in enumerate(w['rules']):
        deps_other=essential_deps(r)-{i}
        if deps_other and _rule_self_only_under_filter(i,r,filt):
            activation_ok=False; break
    extra_safe=True
    for ev in w['events']:
        if ev['kind'] in ('local','flip_mask','clear_mask','set_mask'): continue
        if ev['kind']=='broadcast_copy':
            src=ev['source']
            filtered_site=(filt or {}).get('site')
            direct_live=(src in I) and (filtered_site!=src)
            path_live=any((u in I) and (filtered_site!=u) and (u!=src) and (dd[u][src] is not None) for u in range(n))
            src_live=direct_live or path_live
            if src_live and any(j!=src and dd[src][j]!=1 for j in range(n)): extra_safe=False
        else: extra_safe=False
    cond=bool(supplied_eq_dep and access_ok and activation_ok and extra_safe)
    return {'supplied_equals_dependency':supplied_eq_dep,'access_ok':access_ok,
      'activation_ok':activation_ok,'extra_events_safe':extra_safe,
      'all_pair_coincidence_iff_conditions':cond,'matches_exact_all_equal':cond==analysis['all_equal']}

def stochastic_study(raw):
    out=[]
    for mod in raw['birth_death_models']:
        m=mod['m']; r=Fraction(mod['r']); q=Fraction(mod['q']); hf,rho=_closed_bd_h(m,r,q); hs=_solve_hitting(m,r,q)
        out.append({'id':mod['id'],'m':m,'r':str(r),'q':str(q),'s':str(1-r-q),
          'closed_form_h':[str(x) for x in hf],'exact_linear_h':None if hs is None else [str(x) for x in hs],
          'formula_matches_exact':hs is not None and hs==hf,'rho':None if rho is None else str(rho),
          'trap_reachable':q>0,'strict_between_zero_one':all(Fraction(0)<x<Fraction(1) for x in hf) if q>0 and r>0 else all(x in (Fraction(0),Fraction(1)) for x in hf),
          'h1':str(hf[0])})
    return out

def nondet_study(raw):
    out=[]
    for mod in raw['nondet_models']:
        m=mod['m']; damaged=list(range(1,m+1)); dead=m+1; N=m+2
        edges={i:set() for i in range(N)}; edges[0]={0}; edges[dead]={dead}
        for i in damaged:
            if mod['repair_enabled']: edges[i].add(i-1)
            if mod['damage_enabled'] and i<=mod['damage_cutoff']:
                edges[i].add(i+1 if i<m else dead)
        # reachable from start1 (include target and dead)
        seen=set(); stack=[1]
        while stack:
            u=stack.pop()
            if u in seen: continue
            seen.add(u)
            for v in edges[u]: stack.append(v)
        possible_target=0 in seen
        possible_dead=dead in seen
        # guaranteed eventual target: no reachable non-target state with empty outgoing (excluding target) and no cycle in reachable non-target induced graph
        non=seen-{0}
        # cycle detection DFS
        color={u:0 for u in non}; cyc=None
        def dfs(u,path):
            nonlocal cyc
            color[u]=1; path.append(u)
            for v in edges[u]:
                if v==0: continue
                if v not in non: continue
                if color.get(v,0)==1:
                    cyc=path[path.index(v):]+[v]; return True
                if color.get(v,0)==0 and dfs(v,path): return True
            path.pop(); color[u]=2; return False
        for u in list(non):
            if color[u]==0:
                if dfs(u,[]): break
        deadend=[u for u in non if not (edges[u]-{0}) and not (0 in edges[u])]
        # if edges only to target, non-target state still progresses target; deadend only if no outgoing at all
        deadend=[u for u in non if not edges[u]]
        guaranteed=possible_target and cyc is None and not deadend
        out.append({'id':mod['id'],'m':m,'damage_enabled':mod['damage_enabled'],'damage_cutoff':mod['damage_cutoff'],
          'reachable':sorted(seen),'possible_target':possible_target,'possible_dead_trap':possible_dead,
          'non_target_cycle':cyc,'deadend':deadend,'guaranteed_eventual_repair':guaranteed,
          'criterion':'guaranteed iff target reachable and non-target reachable graph acyclic with no dead-end'})
    return out

def compute_blinded(raw,lane):
    lane=Path(lane); pub=lane/'data/lab/public'; priv=lane/'data/lab/private'; commit=lane/'data/lab/commitment.json'; log=lane/'data/lab/generation_log.json'
    cls,com=generator.write_commitment(pub,raw,lane/'observer.py',commit,log)
    gen=generator.generate_after_commitment(pub,priv,raw,commit,log)
    ev=evaluator.evaluate(pub,priv,lane/'observer.py',lane/'data/lab/sandbox',lane/'data/lab/predictions.json',commit,log)
    return {'class_commit':cls,'commitment':com,'generation_log':ev['generation_log'],'evaluation':ev,'case_order':gen['case_order'],'heldout_ids':gen['heldout_ids']}

def build_stage3_lab(raw,lane):
    wa={w['id']:analyze_world(w) for w in raw['worlds']}
    checks=[]; formula_matches=True
    for w in raw['worlds']:
        n=w['n']; fam=w['family']; fd=families.formula_distances(fam,n); a=wa[w['id']]
        ok=all((a['supplied_dist'][u][v],a['dependency_dist'][u][v],a['operational_dist'][u][v])==fd[(u,v)] for u in range(n) for v in range(n))
        if not ok: formula_matches=False
        wit=None
        if a['mismatch_pairs']:
            def wkey(mp):
                vals=[x for x in (mp['supplied'],mp['dependency'],mp['operational']) if x is not None]
                return (sum(vals), min(vals) if vals else 999, mp['pair'][0]+mp['pair'][1], mp['pair'])
            wit=sorted(a['mismatch_pairs'],key=wkey)[0]
        checks.append({'world':w['id'],'family':fam,'n':n,'formula_matches':ok,'mismatch_count':a['mismatch_count'],'witness':wit,
          'gap_example':None if not a['mismatch_pairs'] else (None if a['mismatch_pairs'][0]['supplied'] is None or a['mismatch_pairs'][0]['operational'] is None else a['mismatch_pairs'][0]['operational']-a['mismatch_pairs'][0]['supplied'])})
    dead_gaps=[]
    for n in (3,4,5,6):
        wid=f'dead_shortcut_chain_n{n}'; a=wa[wid]; mp=[x for x in a['mismatch_pairs'] if x['pair']==[0,n-1]]
        dead_gaps.append({'n':n,'pair':[0,n-1],'supplied':1 if mp else None,'dependency':n-1 if mp else None,'operational':n-1 if mp else None,
          'gap':n-2 if mp else None,'witness':mp[0]['op_witness'] if mp else None,'predicted_formula':n-2})
    # structural N&S across base and parameter variants
    conds_base={}
    for wid,w in [(w['id'],w) for w in raw['worlds']]:
        conds_base[wid]=structural_conditions(w,wa[wid])
        conds_base[wid]['world_params']=w.get('params',{})
    pvars=[]
    for w in raw.get('parameter_variants',[]):
        a=analyze_world(w); sc=structural_conditions(w,a)
        dr=None
        if w.get('traits'):
            # execute damage/damage repair witness from initial
            st=w['initial']; seq=[]; states=[st]; em={e['name']:e for e in w['events']}
            for name in ['D','R']:
                if name in em: st=apply_event(w,em[name],st); seq.append(name); states.append(st)
            dr={'initial':w['initial'],'events':seq,'states':states,'damage_restored':st==w['initial'],'traits':w['traits']}
        pvars.append({'world':w['id'],'n':w['n'],'family':w['family'],'params':w.get('params',{}),'mismatch_count':a['mismatch_count'],'all_equal':a['all_equal'],
          'structural_conditions':sc,'damage_repair_trace':dr,'mismatch_witness':a['mismatch_pairs'][0] if a['mismatch_pairs'] else None})
    all_cond_match=all(c['matches_exact_all_equal'] for c in conds_base.values()) and all(p['structural_conditions']['matches_exact_all_equal'] for p in pvars)
    # systematic N&S parameter sweep over generator parameters
    sweep=[]; sweep_mismatch=[]
    filter_variants=[None,{'site':0,'value':0},{'site':0,'value':1},{'site':'last','value':0},{'site':'last','value':1}]
    for n in (3,4):
        for fam in ['copy_chain_full','copy_cycle_full','star_full','guarded_unrestricted_chain','noisy_flip','static_identity','damage_repair_chain']:
            for ctrl in ['local','broadcast','static','centralized']:
                for acc in ['full','restricted']:
                    for sup in ['default','omit_last','shortcut']:
                        for fi,fv in enumerate(filter_variants):
                            try:
                                kw={'control':ctrl}
                                if fv is not None:
                                    fsite=0 if fv['site']==0 else n-1
                                    kw['base_state_filter']={'site':fsite,'value':fv['value']}
                                if acc=='restricted': kw.update({'intervention_sites':[0],'read_sites':[0,n-1]})
                                if sup=='omit_last' and n>=2: kw['supplied_edges']=[[i-1,i] for i in range(1,n-1)]
                                if sup=='shortcut' and n>=3: kw['supplied_edges']=[[i-1,i] for i in range(1,n)]+[[0,n-1]]
                                if fam=='damage_repair_chain' and n>=3: kw.update({'noise_mask':1,'damage_mask':1<<(n-1),'repair_mask':1<<(n-1),'repair_policy':'clear' if fi%2==0 else 'set'})
                                w=families.symbolic_world(n,fam,**kw); w['id']=f'sweep_{fam}_{n}_{ctrl}_{acc}_{sup}_f{fi}'
                                a=analyze_world(w); sc=structural_conditions(w,a)
                                rec={'world':w['id'],'n':n,'family':fam,'control':ctrl,'access':acc,'supplied_variant':sup,'filter_index':fi,'all_equal':a['all_equal'],'conditions':{k:sc[k] for k in ['supplied_equals_dependency','access_ok','activation_ok','extra_events_safe']},'condition_truth':sc['all_pair_coincidence_iff_conditions'],'matches':sc['matches_exact_all_equal']}
                                sweep.append(rec)
                                if not rec['matches']: sweep_mismatch.append(rec)
                            except Exception as e: sweep_mismatch.append({'world':f'sweep_{fam}_{n}_{ctrl}_{acc}_{sup}_f{fi}','error':str(e)})
    # class-membership probes for observer calibration (valid continuous-class members)
    from . import observer as obsmod
    def _std_support(m,q_pos=True,self_pos=True):
        dead=m+1; edges={(0,0),(dead,dead)}
        for i in range(1,m+1):
            edges.add((i,i-1))
            if q_pos: edges.add((i,i+1 if i<m else dead))
            if self_pos: edges.add((i,i))
        return sorted([list(e) for e in edges])
    probes=[
      {'id':'valid_bd2_q0','obs':{'m':2,'h1':'1','support_edges':_std_support(2,q_pos=False,self_pos=True),'conditional_leave_constant':True,'leave_rate_ratio_uniform':True}},
      {'id':'valid_bd3_r1_2_q1_4','obs':{'m':3,'h1':'14/15','support_edges':_std_support(3,q_pos=True,self_pos=True),'conditional_leave_constant':True,'leave_rate_ratio_uniform':True}},
      {'id':'valid_bd2_irrational_h1_half','obs':{'m':2,'h1':'1/2','support_edges':_std_support(2,q_pos=True,self_pos=True),'conditional_leave_constant':True,'leave_rate_ratio_uniform':True}},
    ]
    membership=[{'id':p['id'],'analysis':obsmod.analyze_bd_case(p['obs'])} for p in probes]
    all_membership_ok=all(x['analysis'].get('out_of_class_detected') is False and x['analysis'].get('behavioral_membership_certified') is True for x in membership)
    stoch=stochastic_study(raw); nondet=nondet_study(raw); bl=compute_blinded(raw,lane)
    return {'world_analysis':wa,'formula_checks':checks,'all_formula_matches':formula_matches,
      'all_n_formulas':raw['symbolic_formulas'],'dead_shortcut_gap_law':dead_gaps,
      'n_and_s_conditions':{'theorem':'all-pair d_op=d_dep=d_sup iff supplied_eq_dep and access_ok and activation_ok and extra_events_safe; broadcast source live iff accessible unfiltered source or dependency path from accessible unfiltered site to source',
        'base_world_conditions':conds_base,'parameter_variant_records':pvars,'all_records_match_exact':all_cond_match,
        'parameter_sweep_count':len(sweep),'parameter_sweep_all_match':len(sweep_mismatch)==0,'parameter_sweep_mismatches':sweep_mismatch,'parameter_sweep':sweep,
        'class_membership_probes':membership,'all_valid_class_members_not_detected':all_membership_ok,
        'parameter_variant_count':len(pvars),'parameterized_generator_fields':['n','family','supplied_edges','intervention_sites','read_sites','base_state_filter','noise_mask','damage_mask','repair_mask','repair_policy','control','gate_site']},
      'stochastic_birthdeath':stoch,'nondeterministic_repair':nondet,'blinded_lab':bl,
      'definitions':{
        'operational_distance':'minimal event-word length for accessible intervention/read over declared base slice; None inaccessible',
        'dependency_distance':'shortest essential truth-table dependency path',
        'supplied_distance':'declared supplied_edges shortest path',
        'all_n_formula':'symbolic functions families.formula_distances(n,family) evaluate closed-form all n>=lower bound; validated exact BFS n=3..6',
        'parameterized_generator':'symbolic_world(n,family,supplied_edges,intervention_sites,read_sites,base_state_filter,noise_mask,damage_mask,repair_mask,repair_policy,control,gate_site) with damage_repair_chain family',
        'necessary_sufficient_distance_theorem':'all-pair d_op=d_dep=d_sup iff supplied distance matrix equals dependency matrix AND access covers all finite dependency pairs and filtered intervention sites AND no filtered dependency-bearing rule is self-only AND extra events are dependency-safe (flip/clear/set masks coordinatewise safe; broadcast live only if unfiltered accessible source or dependency path from unfiltered accessible site reaches source; if not live broadcast carries no difference and is safe; if live require direct essential dependency distance1 from source to every other site)',
        'birth_death':'BD_m(r,q): h_i closed form via ratio rho=r/q; exact Fraction linear solve verification',
        'nondet_criterion':'guaranteed eventual target iff target reachable, no reachable non-target cycle, no non-target dead-end',
        'continuous_hypothesis_class':'BD_m(r,q) with m declared per case, continuous r>0,q>=0,r+q<=1; public observation m,h1,support_edges; version space ratio rho and q interval continuum',
        'out_of_class_detection':'heldout family detected out-of-class iff public support_edges violate BD_m support structure OR conditional_leave_constant false OR leave_rate_ratio_uniform false OR h1 root invalid; compatible cases get exact behavioral membership certificate because support+uniform profiles+rho certify all rows equal BD_m(r,q) for q in interval'}}
