"""Exact finite worlds for Sustained Organization Stage 1."""
from __future__ import annotations
from itertools import product
from fractions import Fraction
import random, json, hashlib

# ---------------------------------------------------------------------------
# 1. Exhaustive 4-state two-component organization worlds F:{0,1,2,3}->{0,1,2,3}
# State s encodes (x,y) with x=(s>>1)&1, y=s&1. Viable distinction V={1,2}.
# Damage = single-component bit flips (one bit toggled).
# ---------------------------------------------------------------------------
V=(1,2)
def bits(s): return ((s>>1)&1, s&1)
def damage_states(s): return (s^2, s^1)
def iterate(F,s,k):
    for _ in range(k): s=F[s]
    return s
def reaches_V(F,s,maxk=4):
    x=s
    for k in range(maxk+1):
        if x in V: return k
        x=F[x]
    return None
def cycles_of(F):
    seen=set(); cycles=[]
    for st in range(4):
        path=[]; cur=st; pos={}
        while cur not in pos and cur not in seen:
            pos[cur]=len(path); path.append(cur); cur=F[cur]
        if cur in pos:
            cyc=tuple(path[pos[cur]:])
            # canonical rotate
            mn=min(range(len(cyc)),key=lambda i:cyc[i:]+cyc[:i])
            cyc=cyc[mn:]+cyc[:mn]
            if cyc not in cycles: cycles.append(cyc)
        seen.update(path)
    return cycles

def classify_map(F):
    fixed=[s for s in range(4) if F[s]==s]
    fixed_viable=[s for s in fixed if s in V]
    cycles=cycles_of(F)
    periodic_viable=[c for c in cycles if len(c)>=2 and all(s in V for s in c)]
    distinction_closed=all(F[s] in V for s in V)
    repair_all=all(reaches_V(F,d,4) is not None for s in V for d in damage_states(s))
    repair_step=all(F[d] in V for s in V for d in damage_states(s)) if False else all(F[d] in V for s in V for d in damage_states(s))
    # more accurate: one-step repair from every damage
    repair_one=all(F[d] in V for s in V for d in damage_states(s))
    static_viable=bool(fixed_viable)
    periodic_viable_flag=bool(periodic_viable)
    # noise control: a 4-cycle containing both V and non-V states (no stable viable cycle)
    noise_full_cycle=any(len(c)==4 for c in cycles)
    viable_attractor = distinction_closed and (static_viable or periodic_viable_flag or all(F[s] in V for s in V))
    return {'F':list(F),'fixed_points':fixed,'fixed_viable':fixed_viable,
            'cycles':[list(c) for c in cycles],'periodic_viable':[list(c) for c in periodic_viable],
            'distinction_closed':distinction_closed,'repairable':repair_all,
            'repair_one_step':repair_one,'static_viable':static_viable,
            'periodic_viable_flag':periodic_viable_flag,'noise_full_cycle':noise_full_cycle,
            'sustained_distinction':distinction_closed}

def enumerate_organization_worlds():
    worlds=[]
    for vals in product(range(4),repeat=4):
        F=list(vals); worlds.append(classify_map(F))
    assert len(worlds)==256
    def count(pred): return sum(1 for w in worlds if pred(w))
    summary={
      'total_worlds':len(worlds),
      'distinction_closed':count(lambda w:w['distinction_closed']),
      'static_viable':count(lambda w:w['static_viable']),
      'periodic_viable':count(lambda w:w['periodic_viable_flag']),
      'repairable':count(lambda w:w['repairable']),
      'repair_one_step':count(lambda w:w['repair_one_step']),
      'distinction_closed_and_repairable':count(lambda w:w['distinction_closed'] and w['repairable']),
      'distinction_closed_not_repairable':count(lambda w:w['distinction_closed'] and not w['repairable']),
      'repairable_not_distinction_closed':count(lambda w:w['repairable'] and not w['distinction_closed']),
      'static_not_repairable':count(lambda w:w['static_viable'] and not w['repairable']),
      'periodic_not_repairable':count(lambda w:w['periodic_viable_flag'] and not w['repairable']),
      'noise_full_cycle':count(lambda w:w['noise_full_cycle']),
    }
    # minimal witnesses for important separations
    def witness(pred):
        for w in worlds:
            if pred(w): return w
        return None
    witnesses={
      'static_nonrepairable':witness(lambda w:w['static_viable'] and not w['repairable']),
      'static_repairable':witness(lambda w:w['static_viable'] and w['repairable']),
      'periodic_repairable':witness(lambda w:w['periodic_viable_flag'] and w['repairable']),
      'periodic_nonrepairable':witness(lambda w:w['periodic_viable_flag'] and not w['repairable']),
      'distinction_closed_not_repairable':witness(lambda w:w['distinction_closed'] and not w['repairable']),
      'repairable_not_distinction_closed':witness(lambda w:w['repairable'] and not w['distinction_closed']),
      'noise_full_cycle':witness(lambda w:w['noise_full_cycle']),
    }
    # Verify each witness reclassifies identically
    for k,w in witnesses.items():
        assert w is not None and classify_map(w['F'])==w
    return {'summary':summary,'witnesses':witnesses,'worlds':worlds}

# ---------------------------------------------------------------------------
# 2. Constructed generativity witness vs static/noise controls (interventional)
# A finite organization world: states 0..4, observable role output, autonomous F,
# declared local action 'assemble' and damage 'damage'.
# q0 = single motif A (role 0), q1 = assembled new stable role AB (role 1),
# q2 = damaged/collapsed (role 2), q3 = alternative nonviable/noise state.
# Generativity certificate: from seed q0, there exists a finite action sequence
# (assemble) reaching a new organization q1 with role != role(q0), q1 is
# repairable under damage (damage(q1)=q2, then repair action restore(q2)=q1),
# and the new role remains distinguishable after returning to seed.
# Controls: static world with no transition to new role; noise world whose
# action merely cycles outputs without a repair-stable new role.
# ---------------------------------------------------------------------------
def _is_generative(role, F, actions, viable, seed=0, new_state=1):
    # reachability under declared actions
    seen={seed}; stack=[seed]
    while stack:
        u=stack.pop()
        for name,mp in actions.items():
            v=mp[u]
            if v not in seen: seen.add(v); stack.append(v)
    if new_state not in seen: return False
    if not (viable(seed) and viable(new_state)): return False
    if role[new_state]==role[seed]: return False
    if F[new_state]!=new_state: return False  # new role must be autonomously stable
    # repair-stability: damage then restore returns to same-role viable state
    d=actions['damage'][new_state]; r=actions['restore'][d]
    return role[r]==role[new_state] and viable(r)

def generativity_witnesses():
    states=5
    role=[0,1,2,0,1]
    F=[0,1,1,4,4]
    actions={'assemble':[1,1,2,4,4],'damage':[3,2,2,3,2],'restore':[0,1,1,4,4]}
    viable=lambda s: s in (0,1)
    generative=_is_generative(role,F,actions,viable)
    # static control: identity actions, no new role reachable
    static_F=[0,1,2,3,4]
    static_actions={k:list(static_F) for k in actions}
    static_generative=_is_generative(role,static_F,static_actions,viable)
    # noise control: action cycles outputs but new role state is not autonomously stable
    noise_role=[0,1,2,0,1]
    noise_F=[0,0,2,3,4]
    noise_actions={'assemble':[3,4,2,0,1],'damage':[0,1,2,3,4],'restore':[0,1,2,3,4]}
    noise_generative=_is_generative(noise_role,noise_F,noise_actions,viable)
    return {'states':states,'observable_role':role,'autonomous_F':F,'actions':actions,
            'damage_targets':[actions['damage'][s] for s in range(states)],'seed':0,'new_role_state':1,
            'generativity_certificate':generative,
            'controls':{'static':{'generative':static_generative,'role':role,'autonomous_F':static_F,'actions':static_actions},
                        'noise':{'generative':noise_generative,'role':noise_role,'autonomous_F':noise_F,'actions':noise_actions}},
            'definition':'new distinct role state reachable by declared actions, autonomously fixed, viable, and damage/restore repair-stable'}

# ---------------------------------------------------------------------------
# 3. Finite Moore-machine blinded corpus (behavioral traces up to depth D).
# ---------------------------------------------------------------------------
def moore_trace_table(delta,out,start,D):
    # delta: list[list[int]] shape n x 2, out list[int]
    traces={}
    for length in range(D+1):
        for word in product((0,1),repeat=length):
            s=start; seq=[str(out[s])]
            for a in word:
                s=delta[s][a]; seq.append(str(out[s]))
            traces[''.join(map(str,word))]=''.join(seq)
    return traces


def self_maintaining_structural(delta):
    """Computed hidden organization predicate: unique terminal SCC of the
    input-labelled transition graph (all inputs considered), including any
    unreachable states."""
    n=len(delta)
    adj=[set() for _ in range(n)]
    for u in range(n):
        for a in range(2): adj[u].add(delta[u][a])
    # reverse graph + reachability
    reach=[]
    for s in range(n):
        seen={s}; st=[s]
        while st:
            u=st.pop()
            for v in adj[u]:
                if v not in seen: seen.add(v); st.append(v)
        reach.append(seen)
    comps=[]; assigned=set()
    for u in range(n):
        if u in assigned: continue
        C={v for v in range(n) if v in reach[u] and u in reach[v]}
        assigned |= C; comps.append(C)
    terminal=[]
    for C in comps:
        out=set().union(*(adj[u] for u in C)) if C else set()
        if out <= C: terminal.append(C)
    return len(terminal)==1

def generate_moore_corpus(seed=20261229):
    rng=random.Random(seed); specs=[]
    for i in range(18):
        n=rng.choice([1,2,3,3])
        delta=[[rng.randrange(n) for _ in range(2)] for _ in range(n)]
        out=[rng.randrange(2) for _ in range(n)]
        specs.append((n,delta,out,self_maintaining_structural(delta)))
    public=[]; hidden={}
    D=3; query_words=[''.join(map(str,w)) for w in product((0,1),repeat=4)]
    for i,(n,delta,out,hrep) in enumerate(specs):
        cid=f'world_{i:02d}'
        full=moore_trace_table(delta,out,0,4)
        obs={w:seq for w,seq in full.items() if len(w)<=D}
        public.append({'case_id':cid,'max_depth':D,'queries':query_words,'traces':obs})
        qout={w:full[w][-1] for w in query_words}
        hidden[cid]={'n_states':n,'delta':delta,'output':out,'start':0,
                     'hidden_repair_class':('self-maintaining' if hrep else 'not-self-maintaining'),
                     'query_outputs':qout}
    return {'corpus_version':'sustained-org-blinded-v2','cases':public},{'corpus_version':'sustained-org-blinded-v2','cases':hidden}

def centralized_degeneracy_control():
    """Exact control: one central site with 2-bit memory repairs all 4 states in one action."""
    V={1,2}; central_repair={s:1 for s in range(4)}
    repaired_all=all(central_repair[s] in V for s in range(4))
    return {'sites':1,'local_memory_bits':2,'communication_rounds_to_repair':0,
            'central_repair_actions':1,'all_four_states_restored_to_V':repaired_all,
            'note':'unbounded/centralized memory+global repair collapses distributed component/redundancy necessity'}

def residual_profile_from_traces(public_case):
    """Exact finite-horizon residual classes from public output traces.
    At each prefix depth d, prefixes u of length d are equivalent iff for every
    suffix x of length <= D-d the final output after ux is identical.
    """
    traces=public_case['traces']; D=public_case['max_depth']
    words=[w for w in traces if len(w)==D]
    profile={}
    for d in range(D+1):
        prefixes=sorted({w[:d] for w in words})
        sigs={}
        for p in prefixes:
            resp={}
            for w in words:
                if w.startswith(p):
                    resp[w[d:]]=traces[w][-1]  # final output after full word
            sigs[p]=json.dumps(resp,sort_keys=True)
        profile[str(d)]=len(set(sigs.values()))
    return profile

if __name__=='__main__':
    r=enumerate_organization_worlds(); print(r['summary']); print(json.dumps(generativity_witnesses(),indent=2))

def moore_behavioral_classes(delta,out):
    n=len(delta); blocks={}
    for s in range(n): blocks.setdefault((out[s],),set()).add(s)
    parts=list(blocks.values())
    changed=True
    while changed:
        changed=False; newparts=[]
        for B in parts:
            sub={}
            for s in B:
                sig=tuple(next((i for i,P in enumerate(parts) if delta[s][a] in P),-1) for a in range(2))
                sub.setdefault(sig,set()).add(s)
            newparts.extend(sub.values())
            if len(sub)>1: changed=True
        parts=newparts
    return [sorted(p) for p in parts]

def encoding_invariance():
    from itertools import permutations
    worlds=[list(v) for v in product(range(4),repeat=4)]
    def props(F):
        c=classify_map(F)
        return (c['distinction_closed'],c['repairable'],c['static_viable'],c['periodic_viable_flag'],c['noise_full_cycle'])
    # allowed re-encodings preserve viable distinction V and the single-bit damage graph
    perms=[]
    for perm in permutations(range(4)):
        if {perm[x] for x in V}!=set(V): continue
        if all(all(perm[d] in damage_states(perm[x]) for d in damage_states(x)) for x in range(4)):
            perms.append(perm)
    orbits=set(); inv=True
    for F in worlds:
        canon=None; p0=props(F)
        for perm in perms:
            invp=[0]*4
            for x in range(4): invp[perm[x]]=perm[F[x]]
            if props(invp)!=p0: inv=False
            t=tuple(invp)
            if canon is None or t<canon: canon=t
        orbits.add(canon)
    return {'allowed_state_permutations':len(perms),'conjugacy_orbits_of_256_maps':len(orbits),
            'properties_invariant_under_allowed_reencodings':inv,
            'role':'finite re-encoding/renaming invariance preserving viable/distinction and damage structure'}
