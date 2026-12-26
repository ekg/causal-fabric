"""Round-28 finite asynchronous distributed realization laboratory.

Finite components with local states/outputs, owned private actions and shared
communication/commitment actions with participant sets. Local partial guarded
tables determine enabledness; a disabled action is a declared self-loop in the
total observation semantics. Execution order is the local action order chosen
by an action word; there is no global clock, simultaneous global update or free
scheduler state. All search and arithmetic are exact finite integer/hash steps.
"""
from __future__ import annotations
from dataclasses import dataclass
from itertools import product
from collections import deque
import hashlib, json, math, random

CAPS = {
    "small_bounds": (2, 2),
    "k3_bounds": (2, 2, 2),
    "protocols": ["availability", "outputs", "parity", "silent"],
    "generated_seed": 2801,
    "generated_k3_cases": 4,
    "search_region_note": "Canonical local state sets 0..n_i-1 with initial state 0 (state relabeling WLOG), binary local outputs where declared, all local partial tables over participating actions; bounds declared per instance.",
}

# ---------------------------------------------------------------------------
# Signatures, local machines, networks, specifications

@dataclass(frozen=True)
class Signature:
    k: int
    owners: tuple[int, ...]          # owner in 0..k-1
    parts: tuple[frozenset[int], ...]  # participant set per action, nonempty
    def __post_init__(self):
        assert self.k >= 1
        assert len(self.owners) == len(self.parts)
        for a,(o,ps) in enumerate(zip(self.owners,self.parts)):
            assert 0 <= o < self.k, (a,o)
            assert o in ps, (a,ps)
            assert all(0 <= i < self.k for i in ps), (a,ps)
    @property
    def A(self): return len(self.parts)
    def participating_actions(self, i):
        return tuple(a for a,ps in enumerate(self.parts) if i in ps)
    def action_pos(self, i, a):
        acts=self.participating_actions(i)
        return acts.index(a)
    def is_private(self, a): return len(self.parts[a]) == 1
    def shared_actions(self): return tuple(a for a,ps in enumerate(self.parts) if len(ps)>1)
    def private_actions(self): return tuple(a for a,ps in enumerate(self.parts) if len(ps)==1)

@dataclass(frozen=True)
class LocalChoice:
    n: int
    outs: tuple[int, ...]           # n local output values
    tables: tuple[tuple[int, ...], ...]  # per participating action (in ascending action order), entries -1 (None) or target state

@dataclass(frozen=True)
class Network:
    sig: Signature
    locals: tuple[LocalChoice, ...]
    def init(self): return tuple(0 for _ in range(self.sig.k))
    def local_trans(self,i,a,s):
        pos=self.sig.action_pos(i,a)
        return self.locals[i].tables[pos][s]
    def enabled(self,c,a):
        for i in self.sig.parts[a]:
            t=self.local_trans(i,a,c[i])
            if t < 0: return False
        return True
    def step(self,c,a):
        if not self.enabled(c,a): return c
        out=list(c)
        for i in self.sig.parts[a]:
            out[i]=self.local_trans(i,a,c[i])
        return tuple(out)
    def local_outputs(self,c):
        return tuple(self.locals[i].outs[c[i]] for i in range(self.sig.k))
    def enabled_mask(self,c):
        mask=0
        for a in range(self.sig.A):
            if self.enabled(c,a): mask |= (1<<a)
        return mask
    def obs(self,protocol,c):
        lo=self.local_outputs(c)
        if protocol == 'availability':
            return (lo, self.enabled_mask(c))
        if protocol == 'outputs':
            return lo
        if protocol == 'parity':
            return sum(lo) % 2
        if protocol == 'silent':
            return 0
        raise ValueError(protocol)
    def reachable(self):
        init=self.init(); seen={init}; dq=deque([init]); edges={}
        while dq:
            c=dq.popleft(); row=[]
            for a in range(self.sig.A):
                nc=self.step(c,a); row.append(nc)
                if nc not in seen: seen.add(nc); dq.append(nc)
            edges[c]=tuple(row)
        return seen,edges

@dataclass(frozen=True)
class Spec:
    A: int
    q: int
    init: int
    step: tuple[tuple[int, ...], ...]  # q x A
    obs: tuple[object, ...]            # hashable/JSON-friendly observations
    def run(self,s,w):
        for a in w: s=self.step[s][a]
        return s
    def trace(self,w):
        s=self.init; out=[self.obs[s]]
        for a in w:
            s=self.step[s][a]; out.append(self.obs[s])
        return tuple(out)

@dataclass(frozen=True)
class GenericMoore:
    A: int
    q: int
    init: int
    step: tuple[tuple[int,...],...]
    obs: tuple[object,...]
    def trace(self,s,w):
        out=[self.obs[s]]
        for a in w:
            s=self.step[s][a]; out.append(self.obs[s])
        return tuple(out)

def minimize_generic(M):
    """Exact reachable Moore minimization for arbitrary hashable observations.
    Returns (quotient GenericMoore, class_map list over reachable raw states,
    raw_class_of_state, certificate)."""
    n=M.q
    reach=[]; seen={M.init}; dq=deque([M.init])
    while dq:
        s=dq.popleft(); reach.append(s)
        for a in range(M.A):
            t=M.step[s][a]
            if t not in seen: seen.add(t); dq.append(t)
    # partition refinement over reachable states, indexed by raw state id
    outgroups={}; cls={}
    for s in reach:
        key=M.obs[s]
        if key not in outgroups: outgroups[key]=len(outgroups)
        cls[s]=outgroups[key]
    changed=True
    while changed:
        changed=False; sigs={}; new={}
        for s in reach:
            sig=(M.obs[s], tuple(cls[M.step[s][a]] for a in range(M.A)))
            if sig not in sigs: sigs[sig]=len(sigs)
            new[s]=sigs[sig]
        if new!=cls: cls=new; changed=True
    # classes order by BFS from init
    c0=cls[M.init]; order=[]; seen_c={c0}; dq=deque([c0])
    while dq:
        c=dq.popleft(); order.append(c)
        rep=next(s for s in reach if cls[s]==c)
        for a in range(M.A):
            nc=cls[M.step[rep][a]]
            if nc not in seen_c: seen_c.add(nc); dq.append(nc)
    remap={c:i for i,c in enumerate(order)}
    reps=[next(s for s in reach if cls[s]==c) for c in order]
    stepQ=tuple(tuple(remap[cls[M.step[rep][a]]] for a in range(M.A)) for rep in reps)
    obsQ=tuple(M.obs[rep] for rep in reps)
    Q=GenericMoore(M.A,len(order),remap[c0],stepQ,obsQ)
    raw_to_class={s: remap[cls[s]] for s in reach}
    # shortest distinguishing words for all quotient class pairs (certificate)
    dist={}; maxdist=0
    for c1 in range(Q.q):
        for c2 in range(c1+1,Q.q):
            start=(c1,c2); qd=deque([(start,())]); seenp={start}; found=None
            while qd:
                (a,b),w=qd.popleft()
                if Q.obs[a]!=Q.obs[b]: found=w; break
                for x in range(Q.A):
                    na,nb=Q.step[a][x],Q.step[b][x]
                    st=(na,nb) if na<=nb else (nb,na)
                    if st not in seenp: seenp.add(st); qd.append((st,w+(x,)))
            if found is None: raise AssertionError('quotient classes not distinguishable')
            dist[(c1,c2)]=found; maxdist=max(maxdist,len(found))
    return Q, raw_to_class, {'reachable_raw':len(reach),'quotient_classes':Q.q,
                             'distinguishing_words':dist,'max_distinguishing_length':maxdist}

def spec_quotient(S):
    M=GenericMoore(S.A,S.q,S.init,S.step,S.obs)
    Q,raw,cert=minimize_generic(M)
    return Q,raw,cert

def spec_from_model(A,q,init,step,obs):
    return Spec(A,q,init,tuple(tuple(r) for r in step),tuple(obs))

def spec_from_network(net, protocol):
    """Derive the reachable minimal spec of a known hidden network under protocol."""
    seen,edges=net.reachable(); states=sorted(seen); idx={c:i for i,c in enumerate(states)}
    step=tuple(tuple(idx[edges[c][a]] for a in range(net.sig.A)) for c in states)
    obs=tuple(net.obs(protocol,c) for c in states)
    M=GenericMoore(net.sig.A,len(states),idx[net.init()],step,obs)
    Q,_,_=minimize_generic(M)
    return Spec(net.sig.A,Q.q,Q.init,Q.step,Q.obs)

# ---------------------------------------------------------------------------
# Exact behavior equivalence and constructive refinement criterion

def product_behavior_check(S:Spec,N:Network,protocol):
    """Exact Moore trace equivalence via product BFS. Returns (bool,witness_word)."""
    if S.A != N.sig.A: return False,()
    start=(S.init,N.init()); dq=deque([(start,())]); seen={start}
    while dq:
        (sq,c),w=dq.popleft()
        so=S.obs[sq]; no=N.obs(protocol,c)
        if so!=no: return False,w
        for a in range(S.A):
            ns=(S.step[sq][a],N.step(c,a))
            if ns not in seen:
                seen.add(ns); dq.append((ns,w+(a,)))
    return True,None

def refinement_criterion_check(S:Spec,N:Network,protocol,return_certificate=True,Q=None):
    """Sound-and-complete refinement abstraction criterion.
    Constructs rho from reachable network configurations to minimal residual
    classes of S, checks init/obs/action commutation and surjectivity; rho may
    be noninjective (reachable implementation refines residual classes)."""
    if Q is None: Q,_,_=spec_quotient(S)
    if N.sig.A != Q.A: return False,{'error':'action_arity'}
    init=N.init(); rho={init:Q.init}
    if N.obs(protocol,init) != Q.obs[Q.init]:
        return False,{'error':'initial_observation','net_obs':N.obs(protocol,init),'spec_obs':Q.obs[Q.init]}
    dq=deque([init]); edges={}; order=[init]
    while dq:
        c=dq.popleft(); row=[]
        qc=rho[c]
        for a in range(Q.A):
            nc=N.step(c,a); nq=Q.step[qc][a]
            row.append(nc)
            if N.obs(protocol,nc) != Q.obs[nq]:
                return False,{'error':'observation_mismatch','word_context':True,'config':c,'action':a,
                              'next_config':nc,'net_obs':N.obs(protocol,nc),'spec_obs':Q.obs[nq]}
            if nc in rho:
                if rho[nc] != nq:
                    return False,{'error':'abstraction_conflict','config':c,'action':a,'next_config':nc,
                                  'assigned':rho[nc],'required':nq}
            else:
                rho[nc]=nq; dq.append(nc); order.append(nc)
        edges[c]=tuple(row)
    # every action word from init reaches a config, so rho should hit all reachable Q classes
    hit=set(rho.values())
    if len(hit) != Q.q:
        return False,{'error':'not_surjective_onto_spec_residuals','hit':len(hit),'spec_classes':Q.q}
    cert={
      'reachable_configs':len(rho),
      'reachable_config_list':[list(c) for c in order],
      'spec_residual_classes':Q.q,
      'rho':[[list(c),rho[c]] for c in order],
      'rho_injective':len(rho)==Q.q,
      'refines_residual_classes':len(rho)>Q.q,
      'rho_image_size':len(hit),
      'criterion_passed':True,
    }
    return True,cert

# ---------------------------------------------------------------------------
# Local machine enumeration and exact bounded synthesis

def local_choice_count(n,o,m):
    return (o**n) * (((n+1)**n)**m)

def iterate_local_choices(n,o,m,tables_only=None):
    outs_iter=product(range(o),repeat=n)
    # table choices per one action: tuple length n of -1..n-1
    tab_opts=list(product(range(-1,n),repeat=n))
    if m==0:
        for outs in outs_iter:
            yield LocalChoice(n,tuple(outs),())
        return
    for outs in outs_iter:
        for tabs in product(tab_opts,repeat=m):
            yield LocalChoice(n,tuple(outs),tuple(tuple(t) for t in tabs))

def canonical_candidate_digest(sig,bounds,output_sizes):
    h=hashlib.sha256()
    counts=[]
    for i in range(sig.k):
        acts=len(sig.participating_actions(i)); cnt=0
        for n in range(1,bounds[i]+1):
            for lc in iterate_local_choices(n,output_sizes[i],acts):
                h.update(json.dumps({'i':i,'n':lc.n,'outs':lc.outs,'tables':lc.tables},separators=(',',':')).encode()); cnt+=1
        counts.append(cnt)
    return h.hexdigest(), counts

def find_network_for_profile(S:Spec,sig:Signature,profile,output_sizes,protocol,stop_at_first=True,Q=None):
    """Exact enumeration for a fixed local state-count profile.
    Checks every candidate (or stops at first witness when stop_at_first) using
    refinement_criterion_check; returns witness/exclusion certificate."""
    lists=[]
    for i,n in enumerate(profile):
        acts=len(sig.participating_actions(i))
        lists.append(list(iterate_local_choices(n,output_sizes[i],acts)))
    counts=[len(x) for x in lists]
    total=1
    for c in counts: total*=c
    checked=0; h=hashlib.sha256()
    witness=None; first_cert=None
    for combo in product(*lists):
        checked+=1
        N=Network(sig,tuple(combo))
        # digest all checked candidates only when full exclusion; for witness use canonical metadata
        ok,cert=refinement_criterion_check(S,N,protocol,Q=Q)
        if ok:
            if stop_at_first:
                # verify independently by product BFS
                beq,wit=product_behavior_check(S,N,protocol)
                if not beq:
                    raise AssertionError(('criterion_soundness_failed',S,sig,profile,protocol,wit))
                return {'profile':list(profile),'feasible':True,'checked':checked,'candidate_count':total,
                        'witness':network_to_json(N),'certificate':cert,
                        'product_bfs_equal':True,
                        'note':'first witness found by deterministic canonical enumeration'}
            elif witness is None:
                witness=network_to_json(N); first_cert=cert
        if not stop_at_first:
            h.update(json.dumps([lc.n for lc in combo]+[lc.outs for lc in combo]+[lc.tables for lc in combo],separators=(',',':')).encode())
    if not stop_at_first and witness is not None:
        return {'profile':list(profile),'feasible':True,'checked':checked,'candidate_count':total,
                'witness':witness,'certificate':first_cert,'exclusion_digest':h.hexdigest(),
                'all_candidates_checked':True}
    return {'profile':list(profile),'feasible':False,'checked':checked,'candidate_count':total,
            'exclusion_digest':h.hexdigest(),'all_candidates_checked':checked==total,
            'search_space_product':total}

def network_to_json(N:Network):
    return {'k':N.sig.k,'owners':list(N.sig.owners),
            'parts':[sorted(ps) for ps in N.sig.parts],
            'local_states':[lc.n for lc in N.locals],
            'local_outputs':[list(lc.outs) for lc in N.locals],
            'local_tables':[[list(t) for t in lc.tables] for lc in N.locals]}

def network_from_json(d):
    sig=Signature(d['k'],tuple(d['owners']),tuple(frozenset(p) for p in d['parts']))
    locs=tuple(LocalChoice(int(d['local_states'][i]),tuple(d['local_outputs'][i]),
                 tuple(tuple(int(x) for x in t) for t in d['local_tables'][i])) for i in range(sig.k))
    return Network(sig,locs)

def bit_width(n):
    return 0 if n<=1 else (n-1).bit_length()

def pareto_minimal(items,key):
    """Return items whose key is componentwise minimal among items."""
    out=[]
    for x in items:
        kx=key(x)
        if not any(all(yi<=xi for yi,xi in zip(key(y),kx)) and any(yi<xi for yi,xi in zip(key(y),kx))
                   for y in items):
            # include duplicates? dedup later
            out.append(x)
    # dedup identical profiles
    seen=set(); res=[]
    for x in out:
        k=tuple(key(x))
        if k not in seen: seen.add(k); res.append(x)
    return res

def synthesize_profiles(S:Spec,sig:Signature,bounds,output_sizes,protocol,full_exhaustion_infeasible=True):
    """Enumerate all profiles within bounds, find all feasible profile witnesses
    and complete Pareto-minimal local-memory profiles. Infeasible profiles are
    fully enumerated with digest certificates."""
    profiles=[]; all_feasible=[]; infeasible=[]
    Q,_,_=spec_quotient(S)
    for profile in product(*[range(1,b+1) for b in bounds]):
        # For feasible profiles stop at first witness; for infeasible enumerate all.
        res=find_network_for_profile(S,sig,profile,output_sizes,protocol,stop_at_first=True,Q=Q)
        if res['feasible']:
            res['bits']=[bit_width(n) for n in profile]
            all_feasible.append(res)
            profiles.append({'profile':list(profile),'feasible':True,'checked':res['checked'],
                             'candidate_count':res['candidate_count'],'bits':res['bits']})
        else:
            # complete exclusion certificate
            exc=find_network_for_profile(S,sig,profile,output_sizes,protocol,stop_at_first=False,Q=Q)
            exc['bits']=[bit_width(n) for n in profile]
            infeasible.append(exc)
            profiles.append({'profile':list(profile),'feasible':False,'checked':exc['checked'],
                             'candidate_count':exc['candidate_count'],'bits':[bit_width(n) for n in profile],
                             'exclusion_digest':exc['exclusion_digest']})
    # Pareto minimal by state-count profile and by bit profile
    fstate=[r for r in all_feasible]; fbits=[r for r in all_feasible]
    pstate=pareto_minimal(fstate,key=lambda r:tuple(r['profile']))
    pbits=pareto_minimal(fbits,key=lambda r:tuple(bit_width(n) for n in r['profile']))
    return {'profiles':profiles,
            'feasible_profiles':all_feasible,
            'infeasible_profiles':infeasible,
            'pareto_minimal_state_profiles':pstate,
            'pareto_minimal_bit_profiles':pbits,
            'bounds':list(bounds),
            'search_region_complete':True,
            'search_space_cardinality':sum(r['candidate_count'] for r in all_feasible+infeasible),
            'note':'Complete enumeration over all local state sets 0..n_i-1 with init 0 (WLOG by local state relabeling), declared local output alphabets, and all partial local transition tables over participating actions. Feasible profiles stop at the first witness after exhaustive-order deterministic enumeration; infeasible profiles enumerate all candidates and record checked count/digest.'}
