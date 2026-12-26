"""Round-32 additive refinement: k=2 minimal-profile factorization, k>=3
projection hierarchy, cutoff-tightness / n_i<=R refutation, and committed
worker-harness evidence."""
from __future__ import annotations
import json
from itertools import product
from experiments.round26_round28.core import spec_from_model
from experiments.round26_round29.core import from_availability_spec
from experiments.round26_round30.core import build_context, local_family_options, joint_profile_feasible, chain_spec
from experiments.round26_round30 import verifier as v30
from experiments.round26_round31 import core as c31

# ---------------- k=2 factorization diagnostics ----------------
def factorization_diagnostics(RS):
    ctx = build_context(RS)
    ms, opts = c31.marginal_minima(ctx)
    if ms is None:
        return {'marginal': False, 'm': None, 'ok': True,
                'gc_pairs': 0, 'joint': False, 'factorization_ok': True}
    g = c31.gc_exists(ctx, ms, opts)
    j = joint_profile_feasible(ctx, tuple(ms), distinct_only=True)
    cert = {'marginal': True, 'm': list(ms), 'marginal_option_counts': [len(o) for o in opts],
            'pair_count': g['pair_count'], 'gc_pairs': g['gc_pairs'],
            'joint': bool(j.get('feasible')), 'order_ok': bool((g['gc_pairs'] > 0) == bool(j.get('feasible')))}
    if not j.get('feasible'):
        cert['factorization_ok'] = True
        return cert
    w = j['witness']
    sm0, sm1 = w['support_masks'][0], w['support_masks'][1]
    reach = {tuple(st) for q, st in w['reachable_joint']}
    compat = [(i, k) for i in range(len(sm0)) for k in range(len(sm1)) if sm0[i] & sm1[k]]
    unreach = [(i, k) for i, k in compat if (i, k) not in reach]
    multi = [(i, k, (sm0[i] & sm1[k]).bit_count()) for i, k in compat if (sm0[i] & sm1[k]).bit_count() != 1]
    if g['families'] is None:
        # Jointly feasible at marginal minima but no guard-compatible family:
        # this is exactly a counterexample to the factorization criterion.
        cert.update({'gc_pair_families': False, 'compatible_pairs': len(compat),
                     'reachable_pairs': len(reach), 'unreachable_compatible_pairs': len(unreach),
                     'non_singleton_intersections': len(multi),
                     'factorization_ok': False,
                     'reason': 'joint_feasible_without_gc_family'})
        return cert
    F0, F1 = g['families']
    gc = c31.gc_pair(ctx, F0, F1)
    cert.update({'gc_pair_families': bool(gc), 'compatible_pairs': len(compat),
                 'reachable_pairs': len(reach), 'unreachable_compatible_pairs': len(unreach),
                 'non_singleton_intersections': len(multi),
                 'factorization_ok': bool(gc and not unreach and not multi and len(reach) == len(compat))})
    return cert

def k2_factorization_sweep():
    from experiments.round26_round30.duplicate_search import enumerate_r2_all_specs
    specs = enumerate_r2_all_specs()
    tested = 0; gc_true = 0; joint_true = 0; mismatch = 0; fac_bad = 0; fac_checked = 0
    for RS in specs:
        d = factorization_diagnostics(RS)
        if not d.get('marginal'):
            continue
        tested += 1; gc_true += int(d['gc_pairs'] > 0); joint_true += int(d['joint'])
        if not d['order_ok']:
            mismatch += 1
        if d['joint']:
            fac_checked += 1
            if not d['factorization_ok']:
                fac_bad += 1
    return {'exhaustive_r2': {'spec_count': len(specs), 'marginal_specs': tested,
                              'gc_true': gc_true, 'joint_true': joint_true,
                              'mismatch_count': mismatch,
                              'factorization_checked': fac_checked,
                              'factorization_violations': fac_bad}}

# ---------------- k>=3 projection hierarchy ----------------
def k3_witness_spec():
    # R=2, A=2; actions: a0 shared {0,1,2}, a1 shared {1,2}.
    S = spec_from_model(2, 2, 0, [[0, 1], [0, 1]],
                        [((0, 1, 1), 2), ((0, 0, 0), 1)])
    return from_availability_spec(3, (frozenset({0, 1, 2}), frozenset({1, 2})), S)

def pair_gc_exists(ctx, i, j, ni, nj):
    oi = local_family_options(ctx, i, ni, distinct_only=True)
    oj = local_family_options(ctx, j, nj, distinct_only=True)
    if not oi or not oj:
        return False, None
    for ai, Fi in oi:
        for aj, Fj in oj:
            good = True
            for a in range(ctx.RS.A):
                if i not in ctx.RS.parts[a] or j not in ctx.RS.parts[a]:
                    continue
                en = ctx.en_masks[a]
                for X in Fi:
                    rx = bool(X & en)
                    for Y in Fj:
                        ry = bool(Y & en)
                        inter = X & Y
                        if not inter:
                            continue
                        want = bool(rx and ry)
                        for q in range(ctx.RS.R):
                            if (inter >> q) & 1 and bool(ctx.RS.en(q, a)) != want:
                                good = False
            if good:
                return True, {'support_masks': [list(Fi), list(Fj)]}
    return False, None

def k3_projection_check():
    RSneg = k3_witness_spec(); ctx = build_context(RSneg)
    p = (2, 2, 2)
    pair_certs = {}
    for (i, j) in [(0, 1), (0, 2), (1, 2)]:
        ok, wit = pair_gc_exists(ctx, i, j, p[i], p[j])
        pair_certs[f'{i},{j}'] = {'ok': bool(ok), 'witness': wit}
    full = joint_profile_feasible(ctx, p, distinct_only=True)
    neg_ok = all(v['ok'] for v in pair_certs.values()) and not full.get('feasible')
    RSpos = chain_spec(3, 2); cpos = build_context(RSpos)
    ppos = (1, 1, 2)
    jpos = joint_profile_feasible(cpos, ppos, distinct_only=True)
    pos_ok = bool(jpos.get('feasible'))
    return {'ok': bool(neg_ok and pos_ok), 'negative': {
                'R': RSneg.R, 'A': RSneg.A, 'masks': list(RSneg.masks),
                'step': [list(r) for r in RSneg.step],
                'outputs': [list(o) for o in RSneg.outputs], 'profile': list(p),
                'pair_gc': pair_certs, 'full_feasible': bool(full.get('feasible')),
                'full_reason': full.get('reason'), 'full_stats': full.get('stats')},
            'positive': {'name': 'chain_L2_k3', 'profile': list(ppos),
                         'feasible': pos_ok, 'network': jpos.get('witness', {}).get('network'),
                         'reachable_joint': jpos.get('witness', {}).get('reachable_joint')},
            'hierarchy': ['r=1: each component has a locally valid support family (necessary);',
                          'r=2 existential pairwise GC: neither necessary nor sufficient in general; negative witness shows not sufficient at (2,2,2); positive chain_L2_k3 (1,1,2) is jointly feasible while pair (0,1) has no pair-GC family, showing not necessary;',
                          'r=k: full reachable support-tuple closure with tuple guard correlation, exact supports and functional refinement is the exact criterion/decision procedure (Round30 joint_profile_feasible);',
                          'intermediate r<k existential projection GC levels are in general neither necessary nor sufficient; projection-then-intersection loses conditional joint correlation information.']}

# ---------------- cutoff tightness and n_i<=R refutation ----------------
def cutoff_tight_spec():
    S = spec_from_model(2, 3, 0, [[1, 0], [0, 2], [2, 2]],
                        [((1, 1), 1), ((1, 1), 3), ((0, 1), 0)])
    return from_availability_spec(2, (frozenset({0}), frozenset({0, 1})), S)

def cutoff_tightness_check():
    RS = cutoff_tight_spec(); ctx = build_context(RS)
    pm = (8, 1); pd = (3, 1)
    jm = joint_profile_feasible(ctx, pm, distinct_only=False)
    jd = joint_profile_feasible(ctx, pd, distinct_only=True)
    okm = bool(jm.get('feasible')); okd = bool(jd.get('feasible'))
    wm = jm.get('witness') if okm else None; wd = jd.get('witness') if okd else None
    # verify network realizations independently
    vr = v30.residual_from_spec(RS.orig, RS.parts)
    vm = v30.verify_network_realization(vr, wm['network'], expected_profile=list(pm)) if okm else (False, {})
    vd = v30.verify_network_realization(vr, wd['network'], expected_profile=list(pd)) if okd else (False, {})
    B = 1 << RS.R
    return {'ok': bool(okm and okd and vm[0] and vd[0] and B == 8),
            'R': RS.R, 'A': RS.A, 'cutoff_per_component': B,
            'spec': {'masks': list(RS.masks), 'step': [list(r) for r in RS.step],
                     'outputs': [list(o) for o in RS.outputs],
                     'parts': [sorted(p) for p in RS.parts]},
            'multiset_profile': list(pm), 'multiset_feasible': okm,
            'multiset_reachable_count': len(wm['reachable_joint']) if wm else 0,
            'multiset_distinct_supports': len(set(wm['support_masks'][0])) if wm else 0,
            'multiset_supports': wm['support_masks'] if wm else None,
            'multiset_network': wm['network'] if wm else None,
            'distinct_profile': list(pd), 'distinct_feasible': okd,
            'distinct_network': wd['network'] if wd else None,
            'distinct_reachable': len(wd['reachable_joint']) if wd else 0,
            'multiset_profile_hits_2R': bool(okm and pm[0] == B),
            'cutoff_attained': False,
            'cutoff_tightness_established': False,
            'dominated_by_distinct': bool(okm and okd),
            'n_le_R_refuted_multiset': False,
            'n_le_R_refuted_distinct': False,
            'candidate_counts': [len(ctx.cands[i]) for i in range(2)],
            'note': 'The (8,1) multiset profile hits the 2^R box edge but is dominated by feasible distinct-only (3,1) (and (4,1),(5,1),(6,1)); cutoff tightness is RETRACTED. n_i<=R is refuted only on feasible distinct-only profiles by a separate R=2 (2,3) witness, not on the Pareto frontier.'}

# ---------------- corrected complexity-gap checks ----------------
def n_gt_R_feasible_spec():
    """R=2 spec with a distinct-only feasible profile (2,3), so n_1=3>R=2."""
    S = spec_from_model(2, 2, 0, [[0, 1], [0, 0]],
                        [((1, 0), 2), ((0, 0), 3)])
    return from_availability_spec(2, (frozenset({0, 1}), frozenset({0, 1})), S)

def complexity_gap_check():
    """Re-evaluated cutoff/universal-bound checks after external audit plus an
    explicit enumeration lower bound: on all_candidate_spec(R), every proper
    nonempty subset X yields a valid size-2 local family {R, X} (initial R,
    target closure trivial inside R), hence at least 2^R-2 valid size-2
    layouts on top of the 2^R-1 candidate supports.  This is a provable
    worst-case lower bound on explicit support-family enumeration/search space
    (not a complexity-class hardness claim).

    - 2^R cutoff is *not* attained as a tight marginal/Pareto bound: duplicate
      supports cannot be essential for local-family validity (dedup preserves
      cover/initial/target obligations), so minimal distinct families have size
      <= 2^R-1; all_candidate_spec attains 2^R-1 candidate supports.
    - Universal n_i<=R is refuted on feasible distinct-only profiles by an
      R=2 spec with profile (2,3) (n=3>2); this profile is dominated by (2,1),
      so no Pareto-frontier >R claim is made.
    - The R=3 (8,1) multiset witness is dominated by distinct (3,1), so it is
      not a cutoff-tightness witness.
    """
    RSc = cutoff_tight_spec(); cc = build_context(RSc)
    c_m = joint_profile_feasible(cc, (8, 1), distinct_only=False)
    c_d = joint_profile_feasible(cc, (3, 1), distinct_only=True)
    tight = True
    cand_counts = {}
    for R in (3, 4):
        RS = c31.all_candidate_spec(R); ctx = build_context(RS)
        cand_counts[str(R)] = [len(ctx.cands[0]), len(ctx.cands[1])]
        tight = tight and all(len(ctx.cands[i]) == (1 << R) - 1 for i in range(2))
    RSn = n_gt_R_feasible_spec(); cn = build_context(RSn)
    n_gt = joint_profile_feasible(cn, (2, 1), distinct_only=True).get('feasible', False)
    ndom = joint_profile_feasible(cn, (2, 3), distinct_only=True).get('feasible', False)
    vr = v30.residual_from_spec(RSn.orig, RSn.parts)
    jn = joint_profile_feasible(cn, (2, 3), distinct_only=True)
    okn = bool(jn.get('feasible'))
    net_ok = False
    if okn:
        net_ok = bool(v30.verify_network_realization(vr, jn['witness']['network'], expected_profile=[2, 3])[0])
    # explicit lower bound verification for all_candidate_spec(R), R=3/4
    lb_rows = {}
    for R in (3, 4):
        RS = c31.all_candidate_spec(R); ctxx = build_context(RS)
        o2 = [len(local_family_options(ctxx, i, 2, distinct_only=True)) for i in range(2)]
        lb = (1 << R) - 2
        lb_rows[str(R)] = {'valid_size2_options': o2, 'constructed_lower_bound_2R_minus_2': lb,
                           'ok': bool(all(x >= lb for x in o2))}
        tight = tight and all(x >= lb for x in o2)
    return {
        'ok': bool(c_m.get('feasible') and c_d.get('feasible') and tight and okn and n_gt and net_ok and all(v['ok'] for v in lb_rows.values())),
        'cutoff_2R': {
            'multiset_profile_8_1_feasible': bool(c_m.get('feasible')),
            'distinct_profile_3_1_feasible': bool(c_d.get('feasible')),
            'dominated_by_distinct': bool(c_m.get('feasible') and c_d.get('feasible')),
            'cutoff_tightness_established': False,
        },
        'candidate_count_lower_bound': {
            'all_candidate_R3': cand_counts['3'], 'all_candidate_R4': cand_counts['4'],
            'expected_2R_minus_1': True, 'verified': bool(tight),
            'note': '2^R-1 nonempty candidate supports are attained by all_candidate_spec; duplicate local supports are removable for local-family validity, so minimal state count is <= 2^R-1 and 2^R is not a tight minimal-profile bound.'
        },
        'explicit_enumeration_lower_bound': {
            'rows': lb_rows,
            'argument': 'all_candidate_spec(R) has 2^R-1 candidate supports; every proper nonempty X gives valid size-2 family {R,X}, so >=2^R-2 valid size-2 layouts and worst-case explicit enumeration cost is Omega(2^R) (not a complexity-class hardness claim).',
        },
        'n_le_R': {
            'feasible_distinct_profile_refuted': bool(okn and 3 > RSn.R),
            'R': RSn.R, 'profile': [2, 3], 'dominating_profile_2_1_feasible': bool(n_gt),
            'network_verified': bool(net_ok),
            'frontier_claim': False,
            'note': 'Feasible distinct-only profile n_1=3 > R=2 refutes the universal feasible-profile n_i<=R bound; it is dominated by (2,1), so no Pareto frontier >R is claimed.'
        },
    }
