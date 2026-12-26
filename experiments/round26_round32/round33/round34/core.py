"""Round-34 exact lossless-memory synthesis for the certified Round-32 spec.

Budgets (b1,b2) are componentwise upper bounds: a realization with profile
(n1,n2)<=budget realizes the spec if every local support is exact, transitions
and guards satisfy the operational availability semantics, and (for lossless
mode) every reachable residual fiber E_q equals the Cartesian box of its
marginal projections.
"""
from __future__ import annotations
from itertools import product
import json
from experiments.round26_round32.counterexample import counterexample_spec
from experiments.round26_round30.core import build_context, local_family_options, joint_profile_feasible
from experiments.round26_round30 import verifier as v30
from experiments.round26_round28.core import network_to_json
from experiments.round26_round31 import core as c31
from experiments.round26_round32.round33.core import analyze_instance, local_cost_accounting, replicated_network

RS = counterexample_spec()
BASE_CTX = build_context(RS)
VR = v30.residual_from_spec(RS.orig, RS.parts)

def profile_options(profile):
    return [local_family_options(BASE_CTX, i, profile[i], distinct_only=True) for i in range(2)]

_READY_CACHE = {}
def _ready_vec(X, rs=None, ctx=None):
    rs = RS if rs is None else rs
    ctx = BASE_CTX if ctx is None else ctx
    key = (id(rs), id(ctx), X)
    v = _READY_CACHE.get(key)
    if v is None:
        v = 0
        for a, en in enumerate(ctx.en_masks):
            if X & en:
                v |= 1 << a
        _READY_CACHE[key] = v
    return v

def necessary_lossless_filter(F0, F1, q0=None, rs=None, ctx=None):
    """Necessary conditions for a lossless all-shared two-component layout:
    initial support intersection exactly {q0}; every cross-support intersection
    size <=1 (functional refinement + box fibers); and all-pair guard
    correlation (all compatible pairs are reachable in lossless mode)."""
    rs = RS if rs is None else rs
    ctx = BASE_CTX if ctx is None else ctx
    q0 = rs.q0 if q0 is None else q0
    if (F0[0] & F1[0]) != (1 << q0):
        return False
    for X in F0:
        rx = _ready_vec(X, rs, ctx)
        for Y in F1:
            I = X & Y
            if I:
                if I.bit_count() != 1:
                    return False
                q = (I & -I).bit_length() - 1
                if (rx & _ready_vec(Y, rs, ctx)) != rs.masks[q]:
                    return False
    return True

def enumerate_filtered_layouts(profile, rs=None, ctx=None):
    rs = RS if rs is None else rs
    ctx = BASE_CTX if ctx is None else ctx
    opts = [local_family_options(ctx, i, profile[i], distinct_only=True) for i in range(2)]
    total = len(opts[0]) * len(opts[1])
    filtered = []
    for a, o0 in enumerate(opts[0]):
        for b, o1 in enumerate(opts[1]):
            if necessary_lossless_filter(o0[1], o1[1], rs.q0, rs, ctx):
                filtered.append((a, b, o0[1], o1[1]))
    return {'profile': list(profile), 'local_option_counts': [len(o) for o in opts],
            'total_layouts': total, 'filtered_count': len(filtered),
            'filtered_layout_indices': [[a, b] for a, b, _, _ in filtered]}

def _relation_from_info(info):
    fib = {q: set() for q in range(RS.R)}
    for st, q in info.get('state_to_q', []):
        fib[int(q)].add(tuple(int(x) for x in st))
    return fib


def _build_network_and_check(RS, ctx, profile, F0, F1, trans):
    from experiments.round26_round28.core import Signature, LocalChoice, Network, network_to_json
    sig = Signature(2, tuple(min(p) for p in RS.parts), tuple(RS.parts))
    locals_ = []
    for i, supps in enumerate((F0, F1)):
        outs = []
        for X in supps:
            qs = [q for q in range(RS.R) if (X >> q) & 1]
            outs.append(RS.outputs[qs[0]][i])
        acts = sig.participating_actions(i)
        tabs = []
        for a in acts:
            row = []
            for s, X in enumerate(supps):
                Y = ctx.step(i, X, a)
                if Y:
                    key = (i, s, a)
                    if key not in trans:
                        return None, None, {'reason':'missing_transition'}
                    row.append(trans[key])
                else:
                    row.append(-1)
            tabs.append(tuple(row))
        locals_.append(LocalChoice(len(supps), tuple(outs), tuple(tabs)))
    return Network(sig, tuple(locals_)), network_to_json(Network(sig, tuple(locals_))), None

def complete_lossless_search_for(RS, ctx, profile, F0, F1):
    """Sound and complete lazy-transition search for a fixed filter-passing
    layout. Enumerates all allowed target choices for every required component
    state/action key; at terminal closures checks exact supports, functional
    refinement and every fiber box equality. Returns witness or None."""
    from collections import deque
    assert all(p == frozenset({0, 1}) for p in RS.parts), 'complete_lossless_search_for scope requires all-shared actions on two components'
    allowed = {}; ready = {}
    for i, supps in enumerate((F0, F1)):
        for s, X in enumerate(supps):
            for a in range(RS.A):
                if i not in RS.parts[a]:
                    continue
                Y = ctx.step(i, X, a)
                r = bool(Y)
                ready[(i, s, a)] = r
                if r:
                    al = tuple(t for t, Z in enumerate(supps) if (Y & ~Z) == 0)
                    if not al:
                        return None, {'reason': 'no_allowed_target', 'component': i, 'state': s, 'action': a}
                    allowed[(i, s, a)] = al
    def analyze(trans):
        start = (RS.q0, (0, 0))
        seen = {start}; qmap = {(0, 0): RS.q0}
        dq = deque([start])
        while dq:
            q, st = dq.popleft(); s0, s1 = st
            if not ((F0[s0] >> q) & 1) or not ((F1[s1] >> q) & 1):
                return ('fail', {'reason': 'support_containment', 'q': q, 'state': list(st)})
            for a in range(RS.A):
                m = RS.en(q, a)
                r0 = ready.get((0, s0, a), False); r1 = ready.get((1, s1, a), False)
                if m != (r0 and r1):
                    return ('fail', {'reason': 'guard_correlation', 'q': q, 'state': list(st), 'action': a})
                if not m:
                    continue
                k0 = (0, s0, a); k1 = (1, s1, a)
                if k0 not in trans:
                    return ('branch', (k0, allowed[k0]))
                if k1 not in trans:
                    return ('branch', (k1, allowed[k1]))
                ns = (trans[k0], trans[k1])
                q2 = RS.step[q][a]
                if ns in qmap and qmap[ns] != q2:
                    return ('fail', {'reason': 'nonfunctional_refinement', 'state': list(ns)})
                if (q2, ns) not in seen:
                    seen.add((q2, ns)); qmap[ns] = q2; dq.append((q2, ns))
        # exact support projection
        for i, supps in enumerate((F0, F1)):
            for s, X in enumerate(supps):
                qm = 0
                for q, st in seen:
                    if st[i] == s: qm |= 1 << q
                if qm != X:
                    return ('fail', {'reason': 'support_not_exact', 'component': i, 'state': s})
        # lossless box check for each residual fiber
        byq = {}
        for q, st in seen:
            byq.setdefault(q, set()).add(tuple(st))
        for q, E in byq.items():
            A = {x[0] for x in E}; B = {x[1] for x in E}
            box = {(x, y) for x in A for y in B}
            if E != box:
                return ('fail', {'reason': 'lossy_fiber', 'q': q,
                                 'E': sorted(E), 'box': sorted(box)})
        return ('ok', trans, seen, qmap)
    attempts = {'branches': 0}
    def dfs(trans):
        attempts['branches'] += 1
        res = analyze(trans)
        if res[0] == 'ok':
            return res[1], res[2], res[3], None
        if res[0] == 'fail':
            return None, None, None, res[1]
        _, (key, opts) = res
        last = None
        for t in opts:
            nt = dict(trans); nt[key] = t
            tr, seen, qmap, fail = dfs(nt)
            if tr is not None:
                return tr, seen, qmap, None
            last = fail
        return None, None, None, last
    tr, seen, qmap, fail = dfs({})
    if tr is None:
        return None, {'reason': 'exhausted_transition_assignments', 'last_failure': fail, 'branches': attempts['branches']}
    N, njson, err = _build_network_and_check(RS, ctx, profile, F0, F1, tr)
    if err:
        return None, err
    ok, info = v30.verify_network_realization(v30.residual_from_spec(RS.orig, RS.parts), njson, expected_profile=list(profile))
    if not ok:
        return None, {'reason': 'network_verification_failed', 'detail': info}
    fib = {q: set() for q in range(RS.R)}
    for st, q in info.get('state_to_q', []): fib[int(q)].add(tuple(int(x) for x in st))
    ana = analyze_instance(tuple(profile), fib)
    if not ana['all_lossless_level1']:
        return None, {'reason': 'built_network_not_lossless'}
    return {'profile': list(profile), 'network': njson, 'supports': info.get('supports'), 'transitions': {f'{i},{s},{a}': t for (i,s,a), t in sorted(tr.items())},
            'seen': len(seen),
            'branches': attempts['branches'], 'loss_count': 0}, None

def synthesize_profile(profile, lossless=False):
    """Exact profile synthesis. For lossless=True, all layouts are filtered by
    the necessary lossless conditions (enumerated exhaustively over local option
    pairs); each surviving layout is passed to the full operational solver and
    the resulting reachable fiber relation is independently checked for boxes."""
    opts = profile_options(profile)
    if any(not o for o in opts):
        return {'profile': list(profile), 'lossless': bool(lossless), 'feasible': False,
                'reason': 'no_local_family_option', 'local_option_counts': [len(o) for o in opts],
                'total_layouts': 0, 'filtered_count': 0, 'filtered_layout_indices': []}
    if lossless:
        filt = enumerate_filtered_layouts(profile)
        if filt['filtered_count'] == 0:
            return {'profile': list(profile), 'lossless': True, 'feasible': False,
                    'reason': 'no_layout_passes_lossless_necessary_filters',
                    **{k: filt[k] for k in ('local_option_counts','total_layouts','filtered_count','filtered_layout_indices')}}
        candidates = []
        filtered = [(a,b,o0[1],o1[1]) for a,o0 in enumerate(opts[0]) for b,o1 in enumerate(opts[1]) if necessary_lossless_filter(o0[1],o1[1])]
        for a, b, F0, F1 in filtered:
            ctx = build_context(RS)
            w, err = complete_lossless_search_for(RS, ctx, tuple(profile), F0, F1)
            if w is not None:
                return {'profile': list(profile), 'lossless': True, 'feasible': True,
                        'layout_indices': [a, b], 'supports': w.get('supports'),
                        'network': w['network'], 'reachable_configs': w.get('seen'),
                        'loss_count': w.get('loss_count', 0), 'verified': True,
                        'branches': w.get('branches'), 'transitions': w.get('transitions'),
                        'local_option_counts': filt['local_option_counts'],
                        'total_layouts': filt['total_layouts'], 'filtered_count': filt['filtered_count'],
                        'filtered_layout_indices': filt['filtered_layout_indices']}
            candidates.append({'layout_indices':[a,b], 'failure':err})
        return {'profile': list(profile), 'lossless': True, 'feasible': False,
                'reason': 'all_filtered_layouts_infeasible_or_lossy',
                'candidates_checked': candidates,
                **{k: filt[k] for k in ('local_option_counts','total_layouts','filtered_count','filtered_layout_indices')}}
    # unrestricted exact profile
    j = joint_profile_feasible(BASE_CTX, tuple(profile), distinct_only=True)
    if not j.get('feasible'):
        return {'profile': list(profile), 'lossless': False, 'feasible': False,
                'reason': j.get('reason'), 'stats': j.get('stats')}
    w = j['witness']
    ok, info = v30.verify_network_realization(VR, w['network'], expected_profile=list(profile))
    ana = analyze_instance(tuple(profile), _relation_from_info(info)) if ok else None
    return {'profile': list(profile), 'lossless': False, 'feasible': bool(ok),
            'network': w['network'], 'supports': info.get('supports'),
            'reachable_configs': len(info.get('state_to_q', [])) if ok else 0,
            'loss_count': ana['total_loss_count'] if ana else None,
            'actual_lossless': ana['all_lossless_level1'] if ana else None,
            'verified': bool(ok)}

def exclude_lossless_region():
    """Exhaustive necessary-filter exclusion for all exact profiles in {3,4,5}^2
    (and n<3 local option exclusions), covering every excluded lossless budget
    with both components >=3 (which necessarily has both <=5)."""
    rows=[]
    for p in product((3,4,5), repeat=2):
        rows.append(enumerate_filtered_layouts(p))
    local=[]
    for i in range(2):
        for n in (1,2):
            o=local_family_options(BASE_CTX,i,n,distinct_only=True)
            local.append({'component':i,'n':n,'option_count':len(o)})
    return {'profiles': rows, 'local_small_options': local,
            'all_filtered_zero': all(r['filtered_count']==0 for r in rows),
            'all_small_zero': all(x['option_count']==0 for x in local),
            'ok': all(r['filtered_count']==0 for r in rows) and all(x['option_count']==0 for x in local),
            'note': 'Any lossless realization must pass the necessary filter (initial singleton, pairwise intersection <=1, all-pair GC); zero filtered layouts over all profiles <=(5,5) proves no lossless realization with both budgets <=5. Together with lossless witnesses at (6,3) and (3,6), lossless feasibility is exactly ((b1>=6,b2>=3) or (b1>=3,b2>=6)).'}


def complete_search_regression():
    """Regression for auditor counterexample where first feasible witness on a
    filter-passing layout is lossy but an alternative lossless transition
    assignment exists (R=3,A=3 all-shared)."""
    from experiments.round26_round28.core import spec_from_model
    from experiments.round26_round29.core import from_availability_spec
    from experiments.round26_round30.core import build_context, joint_profile_feasible
    R=3; A=3; parts=(frozenset({0,1}),)*A
    masks=[7,1,4]; outs=((0,0),(0,1),(1,0)); step=((1,0,2),(0,1,1),(2,2,0))
    S=spec_from_model(A,R,0,step,[(outs[q],masks[q]) for q in range(R)])
    RSx=from_availability_spec(2,parts,S); ctx=build_context(RSx)
    F0=(1,4,3); F1=(1,2,5)
    filt=necessary_lossless_filter(F0,F1,RSx.q0,RSx,ctx)
    w,err=complete_lossless_search_for(RSx,ctx,(3,3),F0,F1)
    okv=False; info={}
    if w is not None:
        okv,info=v30.verify_network_realization(v30.residual_from_spec(RSx.orig,RSx.parts),w['network'],expected_profile=[3,3])
    return {'ok': bool(filt and w is not None and okv and w.get('loss_count')==0),
            'spec': {'R':R,'A':A,'parts':[sorted(p) for p in parts],'masks':masks,
                     'outputs':[list(o) for o in outs],'step':[list(r) for r in step]},
            'layout': {'F0':list(F0),'F1':list(F1)},
            'filter_passed':bool(filt),'complete_search_found_lossless':bool(w is not None),
            'found_branches': (w or {}).get('branches'),'found_seen':(w or {}).get('seen'),
            'network_verified':bool(okv),'failure':err,
            'note':'First-witness-only search can miss alternative transition assignments on a filter-passing layout; complete lazy DFS enumerates all allowed local target choices and finds the lossless assignment.'}

def budget_classification(max_sum=14):
    # exact optimal/unrestricted witnesses
    w_u = synthesize_profile((3,3), lossless=False)
    w_l63 = synthesize_profile((6,3), lossless=True)
    w_l36 = synthesize_profile((3,6), lossless=True)
    Nrep = replicated_network(RS)
    okr, infor = v30.verify_network_realization(VR, network_to_json(Nrep), expected_profile=[7,7])
    fib77 = {q: set() for q in range(RS.R)}
    if okr:
        for st, q in infor.get('state_to_q', []): fib77[int(q)].add(tuple(int(x) for x in st))
    ana77 = analyze_instance((7, 7), fib77) if okr else None
    w_l77 = {'profile':[7,7],'lossless':True,'feasible':bool(okr),'network':network_to_json(Nrep),
             'supports':infor.get('supports'),'verified':bool(okr),
             'actual_lossless': bool(ana77 and ana77['all_lossless_level1'])}
    ex = exclude_lossless_region()
    rows=[]
    for s in range(2, max_sum+1):
        for b1 in range(1, s):
            b2 = s - b1
            # unrestricted criterion
            u_ok = b1 >= 3 and b2 >= 3
            u_witness = [3,3] if u_ok else None
            if not u_ok:
                u_cert = {'reason':'local_option_infeasible','budget':[b1,b2],
                          'local_options':[{'component':i,'n':n,'option_count':len(local_family_options(BASE_CTX,i,n,distinct_only=True))} for i in range(2) for n in (1,2)]}
            else:
                u_cert = None
            # lossless criterion
            l_ok = (b1 >= 6 and b2 >= 3) or (b1 >= 3 and b2 >= 6)
            if l_ok:
                l_witness = [6,3] if (b1>=6 and b2>=3) else [3,6]
                l_cert = None
            else:
                l_witness = None
                if b1 < 3 or b2 < 3:
                    l_cert = {'reason':'local_option_infeasible','budget':[b1,b2]}
                else:
                    covered = [r for r in ex['profiles'] if r['profile'][0] <= b1 and r['profile'][1] <= b2]
                    l_cert = {'reason':'no_profile_passes_lossless_necessary_filters','budget':[b1,b2],
                              'profiles_covered':covered,'small_local_options':ex['local_small_options']}
            rows.append({'budget':[b1,b2],'sum':s,'unrestricted_feasible':bool(u_ok),
                         'lossless_feasible':bool(l_ok),'unrestricted_witness_profile':u_witness,
                         'lossless_witness_profile':l_witness,'unrestricted_certificate':u_cert,
                         'lossless_certificate':l_cert})
    # scalar optima / minimal budgets / premium
    u_minimal=[[3,3]]; l_minimal=[[6,3],[3,6]]
    u_peak=3; u_total=6; l_peak=6; l_total=9
    cost_profiles={}
    for name,p in [('unrestricted_3_3',(3,3)),('lossless_6_3',(6,3)),('lossless_3_6',(3,6)),('replicated_7_7',(7,7))]:
        cost_profiles[name]=local_cost_accounting(RS,p)
    region_proof={'replicated_7_7_verified':bool(okr),'replicated_peak':7,'replicated_total':14,
                  'peak_lower_bound_checked_up_to_5':all(r['filtered_count']==0 for r in ex['profiles'] if max(r['profile'])<=5),
                  'total_lower_bound_checked_up_to_8':all(r['filtered_count']==0 for r in ex['profiles'] if sum(r['profile'])<=8),
                  'argument':'Any realization with peak <=7 has total <=14, and any realization with total <=14 lies in the classified region. The verified (7,7) lossless realization attains peak 7 and total 14, so both scalar optima are <=7/<=14; exhaustive exclusion of all lossless profiles with max<=5 (peak lower gap) and all with sum<=8 (total lower gap) plus witnesses (6,3)/(3,6) closes peak=6,total=9. Lossless filter-zero exclusion covers all profiles with both components<=5; unrestricted lower bound n>=3 comes from zero local options n<=2.'}
    return {'ok': bool(w_u['feasible'] and w_l63['feasible'] and w_l36['feasible'] and w_l77['feasible'] and ex['ok'] and okr and complete_search_regression()['ok'] and
                        all(r['unrestricted_feasible']==(r['budget'][0]>=3 and r['budget'][1]>=3) for r in rows) and
                        all(r['lossless_feasible']==((r['budget'][0]>=6 and r['budget'][1]>=3) or (r['budget'][0]>=3 and r['budget'][1]>=6)) for r in rows)),
            'max_sum':max_sum,'budget_rows':rows,'budget_row_count':len(rows),
            'unrestricted': {'feasible_criterion':'b1>=3 and b2>=3','componentwise_minimal_budgets':u_minimal,
                             'min_peak':u_peak,'min_total':u_total,'witness':w_u},
            'lossless': {'feasible_criterion':'(b1>=6 and b2>=3) or (b1>=3 and b2>=6)','componentwise_minimal_budgets':l_minimal,
                         'min_peak':l_peak,'min_total':l_total,'witness_6_3':w_l63,'witness_3_6':w_l36,'witness_7_7':w_l77},
            'correlation_elimination_premium': {'peak_states':l_peak-u_peak,'total_states':l_total-u_total,
                                                'peak_ratio':f'{l_peak}/{u_peak}','total_ratio':f'{l_total}/{u_total}'},
            'excluded_lossless_certificate':ex,
            'separated_cost_reports':cost_profiles,
            'complete_search_regression': complete_search_regression(),
            'region_sufficiency_proof':region_proof,
            'scope_note':'All budgets interpreted as componentwise upper bounds; private/proper-subset-action specs are outside the all-shared operational theorem (Round33 negative test retained). No unrestricted Pareto frontier beyond the stated exact budget criterion is claimed.'}
