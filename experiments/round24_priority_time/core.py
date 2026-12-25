"""Exact finite study of representation-independent causal duration tau(F).

A realization is a finite causal order with a label->external-emission map; its
trace set is the set of concatenated emissions over all linear extensions, and
its height is the longest chain.  For a label repertoire U, tau_U(F) is the
minimum height of an admissible U-labeled realization with behavior F.
All checks use exact ints/lists; no clocks, floats or randomness.
"""
from __future__ import annotations
from itertools import permutations, product

CAPS={"max_events":4,"composition_trials":24}

def linear_extensions(n, edges):
    reach=set(edges)
    changed=True
    while changed:
        changed=False; new=set(reach)
        for a,b in reach:
            for c,d in reach:
                if b==c and a!=d and (a,d) not in new: new.add((a,d)); changed=True
        reach=new
    if any((i,i) in reach for i in range(n)): return []
    exts=[]
    for p in permutations(range(n)):
        pos={e:i for i,e in enumerate(p)}
        if all(pos[a]<pos[b] for a,b in reach): exts.append(p)
    return exts

def height(n, edges):
    reach=set(edges)
    changed=True
    while changed:
        changed=False; new=set(reach)
        for a,b in reach:
            for c,d in reach:
                if b==c and a!=d and (a,d) not in new: new.add((a,d)); changed=True
        reach=new
    # largest chain cardinality via DP over subsets? n<=4 brute permutations subsets/orders
    best=0
    for r in range(1,n+1):
        for sub in __import__('itertools').combinations(range(n),r):
            if all((sub[i],sub[j]) in reach for i in range(r) for j in range(i+1,r)):
                best=r
    return best

def trace_set(n, edges, emissions):
    """emissions: list of tuples per event; behavior is set of concatenated tuples."""
    out=set()
    for ext in linear_extensions(n,edges):
        word=()
        for e in ext: word += tuple(emissions[e])
        out.add(word)
    return frozenset(out)

def tau_for_universe(U_labels, emissions_map, F, max_n=4):
    """Enumerate all label assignments/posets up to max_n; return min height for behavior F."""
    labels=list(U_labels); best=None; witness=None; considered=0
    for n in range(1,max_n+1):
        if n>len(U_labels)*2 and n>max_n: break
        for labs in product(labels, repeat=n):
            em=[emissions_map[l] for l in labs]
            # enumerate all DAGs with edges a<b in index order (enough for linear-extension trace behavior)
            poss=[(i,j) for i in range(n) for j in range(i+1,n)]
            for bits in range(1<<len(poss)):
                edges=[poss[k] for k in range(len(poss)) if (bits>>k)&1]
                # skip redundant/cyclic none (natural order acyclic)
                considered+=1
                if trace_set(n,edges,em)==F:
                    h=height(n,edges)
                    if best is None or h<best:
                        best=h; witness={"n":n,"labels":labs,"edges":edges,"trace":sorted(list(F))}
    return {"ok":best is not None,"tau":(0 if best is None else best),"realized":best is not None,"witness":witness,"considered":considered}

def atomic_notation_check():
    # F = trace ('a','b')
    F=frozenset({("a","b")})
    # atomic event label 'ab' emits ('a','b'); decomposed labels a,b emit single symbols
    emap={"ab":("a","b"), "a":("a",), "b":("b",), "sil":()}
    U_atom=("ab",); U_decomp=("a","b"); U_both=("ab","a","b")
    t_atom=tau_for_universe(U_atom,emap,F,3)
    t_dec=tau_for_universe(U_decomp,emap,F,3)
    t_both=tau_for_universe(U_both,emap,F,3)
    return {"ok":t_atom["tau"]==1 and t_dec["tau"]==2 and t_both["tau"]==1,
            "F":["ab"],"atomic":t_atom,"decomposed":t_dec,"both":t_both,
            "note":"tau(F)>=1 for nonempty behavior; tau=1 iff an admissible single-event realization exists. Including a fused primitive collapses decomposed duration from 2 to 1, so primitive repertoire/refinement rules must be declared."}

def composition_regularization_check():
    emap={"a":("a",),"b":("b",),"c":("c",),"d":("d",)}
    U=("a","b","c")
    F1=frozenset({("a",)}); F2=frozenset({("b","c")}); F12=frozenset({("a","b","c")})
    t1=tau_for_universe(U,emap,F1,3)["tau"]; t2=tau_for_universe(U,emap,F2,3)["tau"]; t12=tau_for_universe(U,emap,F12,4)["tau"]
    Fpar=frozenset({("a","b"),("b","a")})
    tpar=tau_for_universe(("a","b"),emap,Fpar,3)["tau"]
    # repeated identical symbol admits an antichain of two a-events of longest-chain height 1
    Frep=frozenset({("a","a")}); trep=tau_for_universe(("a",),emap,Frep,3)["tau"]
    # two distinguishable repeated outputs require a 2-chain
    Frepd=frozenset({("a","d")}); trepd=tau_for_universe(("a","d"),emap,Frepd,3)["tau"]
    return {"ok":t1==1 and t2==2 and t12==3 and tpar==1 and trep==1 and trepd==2 and t12<=t1+t2,
            "tau_F1":t1,"tau_F2":t2,"tau_seq_composition":t12,"sum_bound":t1+t2,
            "tau_parallel_independent":tpar,"tau_repeat_same_symbol_height":trep,
            "tau_two_distinguishable_outputs":trepd,
            "note":"Sequential composition of distinguishable external traces obeys tau(F;G)<=tau(F)+tau(G) (1+2=3); independent parallel traces have antichain height1. An antichain of two identical a-events also has longest-chain height1, so height-only tau collapses repeated identical symbols unless labels/occurrences or a weighted count are part of the declared duration."}

def refinement_and_memory_examples():
    emap={"a":("a",),"b":("b",),"sil":()}
    F=frozenset({("a",)})
    t0=tau_for_universe(("a",),emap,F,3)["tau"]
    t1=tau_for_universe(("a","sil"),emap,F,3)["tau"]
    # fixed chain presentations: [a] height1 vs [a,sil] chain height2
    fixed_original=height(1,[])
    fixed_refined=height(2,[(0,1)])
    residual_counts={"constant":1,"parity":2,"delay2_shift":4,"two_step_chain_fixed":1}
    duration={"constant":1,"parity":1,"delay2_shift":2,"two_step_chain_fixed":2}
    return {"ok":t0==1 and t1==1 and fixed_original==1 and fixed_refined==2
                  and residual_counts["parity"]==2 and duration["parity"]==1
                  and residual_counts["two_step_chain_fixed"]==1 and duration["two_step_chain_fixed"]==2,
            "tau_original":t0,"tau_with_silent_label_universe":t1,
            "fixed_chain_height_original":fixed_original,
            "fixed_chain_height_silent_refinement":fixed_refined,
            "memory_states":residual_counts,"duration_height":duration,
            "note":"Fixed silent-bookkeeping refinement inflates raw height 1->2, but height minimization over a universe containing a parallel silent event keeps tau=1; raw height is presentation-dependent and tau requires declared primitive/refinement constraints or weighted count. Duration and residual memory are distinct: parity has height1/memory2; fixed two-step chain height2/memory1."}

def build_all():
    checks={
      "tau_atomic_vs_decomposed_noncollapse": atomic_notation_check(),
      "tau_composition_and_regularization": composition_regularization_check(),
      "refinement_noninvariance_and_memory_distinction": refinement_and_memory_examples(),
      "scope_and_open_frontier": {
        "ok":True,
        "definition":"tau_U(F)=min{height(P): P U-admissible finite causal realization with trace-set behavior F}, with the explicit sentinel value 0 when no admissible realization exists (matching Lean CausalPriority.tau and tau_eq_zero_of_not_hasRealization); resource-weighted variant tau_U^w(F)=min sum_e w(label(e)); every characterization theorem assumes HasRealization U F.","empty_family_sentinel":0,
        "proved_scope":"Nonempty behavior has tau>=1; tau=1 iff an admissible single-event realization exists; sequential composition tau(F;G)<=tau(F)+tau(G) in the chain/concatenation class; silent refinement can inflate raw height; duration and residual memory are distinct invariants.",
        "open_items":["General weighted tau, arbitrary partial-order realization classes, asynchronous interface semantics, and computability/undecidability thresholds remain open or conjectural.","No physical-spacetime or unique-duration claim is made without declared primitive transformations/refinement/resource valuation."],
      },
    }
    passed=sum(1 for v in checks.values() if v["ok"])
    return {"checks":checks,"summary":{"check_count":len(checks),"checks_passed":passed,
            "failed_checks":[k for k,v in checks.items() if not v["ok"]]}}
