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
def _ready_vec(X):
    v = _READY_CACHE.get(X)
    if v is None:
        v = 0
        for a, en in enumerate(BASE_CTX.en_masks):
            if X & en:
                v |= 1 << a
        _READY_CACHE[X] = v
    return v

def necessary_lossless_filter(F0, F1, q0=None):
    """Necessary conditions for a lossless all-shared two-component layout:
    initial support intersection exactly {q0}; every cross-support intersection
    size <=1 (functional refinement + box fibers); and all-pair guard
    correlation (all compatible pairs are reachable in lossless mode)."""
    q0 = RS.q0 if q0 is None else q0
    if (F0[0] & F1[0]) != (1 << q0):
        return False
    for X in F0:
        rx = _ready_vec(X)
        for Y in F1:
            I = X & Y
            if I:
                if I.bit_count() != 1:
                    return False
                q = (I & -I).bit_length() - 1
                if (rx & _ready_vec(Y)) != RS.masks[q]:
                    return False
    return True

def enumerate_filtered_layouts(profile):
    opts = profile_options(profile)
    total = len(opts[0]) * len(opts[1])
    filtered = []
    for a, o0 in enumerate(opts[0]):
        for b, o1 in enumerate(opts[1]):
            if necessary_lossless_filter(o0[1], o1[1]):
                filtered.append((a, b, o0[1], o1[1]))
    return {'profile': list(profile), 'local_option_counts': [len(o) for o in opts],
            'total_layouts': total, 'filtered_count': len(filtered),
            'filtered_layout_indices': [[a, b] for a, b, _, _ in filtered]}

def _relation_from_info(info):
    fib = {q: set() for q in range(RS.R)}
    for st, q in info.get('state_to_q', []):
        fib[int(q)].add(tuple(int(x) for x in st))
    return fib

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
            ctx._options[("opt", 0, profile[0], True)] = [opts[0][a]]
            ctx._options[("opt", 1, profile[1], True)] = [opts[1][b]]
            j = joint_profile_feasible(ctx, tuple(profile), distinct_only=True)
            if not j.get('feasible'):
                continue
            w = j['witness']
            ok, info = v30.verify_network_realization(VR, w['network'], expected_profile=list(profile))
            if not ok:
                continue
            ana = analyze_instance(tuple(profile), _relation_from_info(info))
            if ana['all_lossless_level1']:
                return {'profile': list(profile), 'lossless': True, 'feasible': True,
                        'layout_indices': [a, b], 'supports': info.get('supports'),
                        'network': w['network'], 'reachable_configs': len(info.get('state_to_q', [])),
                        'loss_count': ana['total_loss_count'], 'verified': True,
                        'local_option_counts': filt['local_option_counts'],
                        'total_layouts': filt['total_layouts'], 'filtered_count': filt['filtered_count'],
                        'filtered_layout_indices': filt['filtered_layout_indices']}
            candidates.append({'layout_indices':[a,b], 'loss_count':ana['total_loss_count']})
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
            rows.append({'budget':[b1,b2],'sum':s,'unrestricted_feasible':bool(u_ok),'restricted_left':True,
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
    return {'ok': bool(w_u['feasible'] and w_l63['feasible'] and w_l36['feasible'] and w_l77['feasible'] and ex['ok'] and okr and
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
            'region_sufficiency_proof':region_proof,
            'scope_note':'All budgets interpreted as componentwise upper bounds; private/proper-subset-action specs are outside the all-shared operational theorem (Round33 negative test retained). No unrestricted Pareto frontier beyond the stated exact budget criterion is claimed.'}
