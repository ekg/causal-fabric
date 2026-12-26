"""Round-30 exact laboratory checks: joint cover characterization, six-event
reproduction, unrestricted Pareto frontiers, independent verification and
counterexample corruption tests."""
from __future__ import annotations
import copy, json, random, hashlib
from pathlib import Path
from itertools import product
from experiments.round26_round28.core import (
    Spec, Signature, LocalChoice, Network, spec_from_model, spec_quotient,
    product_behavior_check, refinement_criterion_check, network_from_json,
    network_to_json, bit_width,
)
from experiments.round26_round28.exhaustive import exhaustive_feasible_profiles
from experiments.round26_round29.core import from_availability_spec
from .core import (
    CAPS, build_context, candidate_supports_mask, closure_mask, step_local_mask,
    local_family_options, marginal_profile_feasible, joint_profile_feasible,
    unrestricted_pareto, local_cover_certificate, chain_spec, chain_expected_frontier,
    seed51_spec, seed8_spec, shared_three_residual_collective_spec,
    pure_guard_three_residual_spec, six_event_rs,
)
from . import verifier
from .duplicate_search import bounded_r2_search

ROOT = Path(__file__).resolve().parents[2]

def _sig_for(RS):
    return Signature(RS.k, tuple(min(p) for p in RS.parts), RS.parts)

def _out_sizes(RS):
    return tuple(max(int(RS.outputs[q][i]) for q in range(RS.R)) + 1 for i in range(RS.k))

def _verifier_rs(RS):
    return verifier.residual_from_spec(RS.orig, RS.parts)

def _profile_verdicts(ctx, profiles):
    out = {}
    for p in profiles:
        r = joint_profile_feasible(ctx, p)
        out[tuple(p)] = r
    return out

# ---------------------------------------------------------------------------
def support_characterization_check():
    specs = {
        'shared_chain_L2_k2': (chain_spec(2, 2), [(1,1),(1,2),(2,1),(2,2)]),
        'shared_chain_L3_k2': (chain_spec(2, 3), [(1,1),(1,2),(2,1),(2,2),(1,3),(3,1),(2,3),(3,2)]),
        'seed51_shared_L3': (seed51_spec(), [(2,1),(3,1),(2,3),(2,2),(3,2)]),
        'seed8_private_shared': (seed8_spec(), [(1,1),(2,1),(1,2),(2,2)]),
        'collective_C3_shared_private': (shared_three_residual_collective_spec(), [(1,3),(2,3),(3,1)]),
        'pure_guard_R3_A1': (pure_guard_three_residual_spec(), [(1,1),(2,2),(2,3),(3,2)]),
    }
    summary = {}; all_ok = True
    for name, (RS, profiles) in specs.items():
        ctx = build_context(RS)
        vrs = _verifier_rs(RS)
        rows = []
        for p in profiles:
            mf, counts = marginal_profile_feasible(ctx, p)
            r = joint_profile_feasible(ctx, p)
            row = {'profile': list(p), 'marginal_feasible': bool(mf),
                   'marginal_option_counts': counts,
                   'joint_feasible': bool(r['feasible']),
                   'layouts_checked': r['stats']['layouts_checked'],
                   'dfs_nodes': r['stats']['dfs_nodes']}
            if r['feasible']:
                w = r['witness']
                okv, info = verifier.verify_network_realization(vrs, w['network'], expected_profile=p)
                row['independent_verification'] = bool(okv)
                row['reachable_configs'] = info.get('reachable_configs')
                if not okv:
                    all_ok = False
            rows.append(row)
        # expected exact marginal failure + joint feasibility checks
        by = {tuple(x['profile']): x for x in rows}
        if name == 'shared_chain_L2_k2':
            good = (by[(1,1)]['marginal_feasible'] and not by[(1,1)]['joint_feasible'] and
                    by[(1,2)]['joint_feasible'] and by[(2,1)]['joint_feasible'])
        elif name == 'shared_chain_L3_k2':
            good = (by[(1,1)]['marginal_feasible'] and not by[(1,1)]['joint_feasible'] and
                    not by[(1,2)]['joint_feasible'] and not by[(2,1)]['joint_feasible'] and
                    not by[(2,2)]['joint_feasible'] and by[(1,3)]['joint_feasible'] and by[(3,1)]['joint_feasible'] and
                    by[(2,3)]['joint_feasible'] and by[(3,2)]['joint_feasible'])
        elif name == 'seed51_shared_L3':
            good = (by[(2,1)]['marginal_feasible'] and not by[(2,1)]['joint_feasible'] and
                    by[(2,3)]['joint_feasible'] and by[(3,1)]['joint_feasible'] and
                    not by[(2,2)]['joint_feasible'])
        elif name == 'seed8_private_shared':
            good = (by[(1,1)]['marginal_feasible'] and not by[(1,1)]['joint_feasible'] and
                    by[(2,1)]['joint_feasible'] and not by[(1,2)]['joint_feasible'] and
                    by[(2,2)]['joint_feasible'])
        elif name == 'collective_C3_shared_private':
            good = (by[(1,3)]['marginal_feasible'] and by[(1,3)]['joint_feasible'] and
                    by[(2,3)]['joint_feasible'] and not by[(3,1)]['joint_feasible'] and
                    not by[(3,1)]['marginal_feasible'])
        elif name == 'pure_guard_R3_A1':
            good = (by[(2,2)]['marginal_feasible'] and not by[(2,2)]['joint_feasible'] and
                    by[(2,3)]['joint_feasible'] and by[(3,2)]['joint_feasible'] and
                    not by[(1,1)]['joint_feasible'])
        else:
            good = False
        good = good and all(x.get('independent_verification', True) for x in rows)
        summary[name] = {'ok': bool(good), 'R': RS.R, 'A': RS.A,
                         'parts': [sorted(p) for p in RS.parts], 'rows': rows}
        all_ok = all_ok and good
    return {'ok': bool(all_ok), 'cases': summary,
            'marginal_failure_statement': 'Marginal local support conditions are necessary but not sufficient: shared_chain_L2_k2, shared_chain_L3_k2, seed51_shared_L3, seed8_private_shared and pure_guard_R3_A1 each admit local families at a marginal profile with no joint realization; independent component minima cannot always be attained simultaneously.',
            'note': 'Exact support-family solver plus independent network verifier on counterexample and calibration specs. Marginal conditions omit reachable joint guard/correlation information.'}

# ---------------------------------------------------------------------------
def unrestricted_frontier_check():
    cases = [
        ('chain_L2_k2', chain_spec(2, 2), chain_expected_frontier(2, 2)),
        ('chain_L3_k2', chain_spec(2, 3), chain_expected_frontier(2, 3)),
        ('chain_L2_k3', chain_spec(3, 2), chain_expected_frontier(3, 2)),
        ('chain_L3_k3', chain_spec(3, 3), chain_expected_frontier(3, 3)),
        ('seed51', seed51_spec(), [(2,3),(3,1)]),
        ('seed8', seed8_spec(), [(2,1)]),
    ]
    rows = []; all_ok = True
    for name, RS, expected in cases:
        ctx = build_context(RS)
        r = unrestricted_pareto(ctx)
        front = [tuple(x) for x in r.get('frontier_state_profiles', [])]
        exp = sorted([tuple(x) for x in expected])
        # witness collection and verifier summary
        witnesses = []
        for p in front:
            rr = joint_profile_feasible(ctx, p)
            witnesses.append({'profile': list(p), 'network': rr['witness']['network']})
        infeasible = [x['profile'] for x in r.get('check_log', []) if not x['feasible']]
        okv, vinfo = verifier.verify_frontier_summary(_verifier_rs(RS), [list(x) for x in front],
                                                      witnesses, [{'profile': p} for p in infeasible],
                                                      cutoff_per_component=r.get('cutoff_per_component'),
                                                      completeness_total_weight=r.get('stopped_at_total_weight'))
        bits = r.get('frontier_bit_profiles', [])
        ok = bool(r.get('ok') and front == exp and okv)
        rows.append({'name': name, 'k': RS.k, 'R': RS.R, 'A': RS.A,
                     'cutoff_per_component': r.get('cutoff_per_component'),
                     'profiles_checked': r.get('profiles_checked'),
                     'dominated_skipped': r.get('dominated_skipped'),
                     'stopped_at_total_weight': r.get('stopped_at_total_weight'),
                     'frontier_state_profiles': r.get('frontier_state_profiles'),
                     'expected_frontier': [list(x) for x in exp],
                     'frontier_bit_profiles': bits,
                     'independent_frontier_verification': bool(okv),
                     'verifier_detail': vinfo,
                     'ok': bool(ok)})
        all_ok = all_ok and ok
    return {'ok': bool(all_ok), 'rows': rows,
            'note': 'Unrestricted Pareto computation within the proved Round-29 2^r cutoff; weight-layer dominance termination; frontier witnesses independently rechecked.'}

# ---------------------------------------------------------------------------
def six_event_optimum_check():
    RS, ds = six_event_rs()
    ctx = build_context(RS)
    cand_counts = [len(ctx.cands[i]) for i in range(2)]
    certs = [local_cover_certificate(ctx, i, max_m=CAPS['six_event_cover_max_m']) for i in range(2)]
    # load Round-29 six-event witness network
    r29 = json.loads((ROOT/'experiments/round26_round29/data/results.json').read_text())
    w29 = r29['checks']['six_event_exact_pareto']['witness_network']
    vrs = _verifier_rs(RS)
    okv, vinfo = verifier.verify_network_realization(vrs, w29, expected_profile=[6, 6])
    # recompute cover certificates independently from original spec
    cover_ok = []
    for i in range(2):
        vok, vinfo_cover = verifier.verify_cover_lower_bound(vrs, i, CAPS['six_event_cover_max_m'], expected=certs[i])
        cover_ok.append(bool(vok))
    ok = (RS.R == 12 and cand_counts == [26, 26] and
          all(c['min_local_family_size'] == 6 for c in certs) and
          all(c['valid_families_by_size'].get('5', 0) == 0 for c in certs) and
          all(c['valid_families_by_size'].get('6', 0) > 0 for c in certs) and
          okv and vinfo.get('profile') == [6, 6] and
          vinfo.get('reachable_configs') == 12 and all(cover_ok))
    return {'ok': bool(ok), 'R': RS.R, 'candidate_support_counts': cand_counts,
            'cover_lower_bound': certs,
            'round29_witness_verified': bool(okv),
            'witness_profile': vinfo.get('profile'),
            'witness_reachable_configs': vinfo.get('reachable_configs'),
            'witness_supports': vinfo.get('supports'),
            'independent_cover_verification': cover_ok,
            'round29_stored_frontier': r29['checks']['six_event_exact_pareto']['pareto_state_profiles'],
            'note': 'Independent local cover lower bound gives n_i >= 6 for both components (exhaustive candidate families; multiplicities add no coverage/transition power beyond distinct support subsets); persisted Round-29 6x6 network independently replayed and verified by verifier.py; hence exact six-event Pareto optimum is [6,6].'}

# ---------------------------------------------------------------------------
def _generated_small_specs():
    """Deterministic held-out small availability specs generated after fixing the
    Round-30 characterization; used only for cross-check agreement."""
    cases = []
    seen_descriptions = set()
    rng = random.Random(3001)
    tries = 0
    while len(cases) < CAPS['generated_cases'] and tries < 500:
        tries += 1
        A = 1 if len(cases) % 2 == 0 else 2
        R = 2
        parts = [frozenset({0,1})] if A == 1 else [rng.choice([frozenset({0,1}), frozenset({0}), frozenset({1})]) for _ in range(2)]
        outs = [(rng.randrange(2), rng.randrange(2)) for _ in range(R)]
        masks = []
        nxt = []
        for q in range(R):
            m = 0
            for a in range(A):
                if rng.randrange(2): m |= 1 << a
            masks.append(m)
        for q in range(R):
            row = []
            for a in range(A):
                row.append(rng.randrange(R) if (masks[q] >> a) & 1 else q)
            nxt.append(tuple(row))
        obs = [(outs[q], masks[q]) for q in range(R)]
        S = spec_from_model(A, R, 0, nxt, obs)
        RS = from_availability_spec(2, tuple(parts), S)
        if RS.R != 2: continue
        if any(not RS.en(q,a) and RS.step[q][a] != q for q in range(RS.R) for a in range(RS.A)):
            continue
        ctx = build_context(RS)
        if any(len(ctx.cands[i]) == 0 or len(ctx.cands[i]) > 7 for i in range(2)):
            continue
        desc = {'seed_case': len(cases), 'k': 2, 'A': A, 'R': RS.R,
                'parts': [sorted(p) for p in parts],
                'masks': list(RS.masks), 'step': [list(r) for r in RS.step],
                'outputs': [list(o) for o in RS.outputs]}
        key = (tuple(map(tuple, desc['parts'])), tuple(desc['masks']),
               tuple(map(tuple, desc['step'])), tuple(map(tuple, desc['outputs'])))
        if key in seen_descriptions:
            continue
        seen_descriptions.add(key)
        cases.append(desc)
    return cases

def _spec_from_description(desc):
    k = desc['k']; A = desc['A']; R = desc['R']
    parts = tuple(frozenset(p) for p in desc['parts'])
    step = tuple(tuple(r) for r in desc['step'])
    masks = tuple(desc['masks'])
    outputs = tuple(tuple(o) for o in desc['outputs'])
    obs = [(outputs[q], masks[q]) for q in range(R)]
    S = spec_from_model(A, R, 0, step, obs)
    RS = from_availability_spec(k, parts, S)
    return RS

def round28_crosscheck():
    rows = []; all_ok = True
    # explicit adversarial / shared-action specs
    fixed = [
        ('chain_L2_k2', chain_spec(2, 2), (2, 2)),
        ('seed8', seed8_spec(), (2, 2)),
        ('collective_C3', shared_three_residual_collective_spec(), (2, 3)),
        ('chain_L2_k3', chain_spec(3, 2), (2, 2, 2)),
    ]
    for name, RS, bounds in fixed:
        sig = _sig_for(RS)
        ex = exhaustive_feasible_profiles(RS.orig, sig, bounds, _out_sizes(RS), 'availability')
        ctx = build_context(RS)
        mism = []
        for p in product(*[range(1, b + 1) for b in bounds]):
            our = bool(joint_profile_feasible(ctx, p)['feasible'])
            exv = bool(ex[tuple(p)]['feasible'])
            if our != exv:
                mism.append({'profile': list(p), 'round30': our, 'round28_exhaustive': exv})
        ok = not mism
        rows.append({'name': name, 'bounds': list(bounds), 'profiles': len(list(product(*[range(1, b + 1) for b in bounds]))),
                     'mismatches': mism, 'ok': bool(ok)})
        all_ok = all_ok and ok
    # held-out generated small specs
    descs = _generated_small_specs()
    for d in descs:
        RS = _spec_from_description(d)
        bounds = (2, 2)
        sig = _sig_for(RS)
        ex = exhaustive_feasible_profiles(RS.orig, sig, bounds, _out_sizes(RS), 'availability')
        ctx = build_context(RS)
        mism = []
        for p in product(range(1, 3), repeat=2):
            our = bool(joint_profile_feasible(ctx, p)['feasible'])
            exv = bool(ex[p]['feasible'])
            if our != exv:
                mism.append({'profile': list(p), 'round30': our, 'round28_exhaustive': exv})
        ok = not mism
        rows.append({'name': f'heldout_{d["seed_case"]}', 'description': d, 'bounds': [2, 2],
                     'mismatches': mism, 'ok': bool(ok)})
        all_ok = all_ok and ok
    return {'ok': bool(all_ok), 'rows': rows,
            'generated_cases': len(descs),
            'note': 'Joint-cover solver compared with independent Round-28 exhaustive local-table synthesis over declared bounded grids, including k=3 shared-action and held-out generated specs.'}

# ---------------------------------------------------------------------------
def certificate_verifier_check():
    # Build a complete frontier certificate for chain2 and test corruption rejection.
    RS = chain_spec(2, 2)
    ctx = build_context(RS)
    vrs = _verifier_rs(RS)
    front = [(1,2),(2,1)]
    wits = []
    for p in front:
        r = joint_profile_feasible(ctx, p)
        wits.append({'profile': list(p), 'network': r['witness']['network']})
    infeasible = [{'profile':[1,1]}]
    ok1, info1 = verifier.verify_frontier_summary(vrs, [list(x) for x in front], wits, infeasible,
                                                  cutoff_per_component=4, completeness_total_weight=3)
    # corruption 1: network local table tampered
    bad_wits = copy.deepcopy(wits)
    tbls = bad_wits[0]['network']['local_tables'][0][0]
    old = tbls[0]
    tbls[0] = 0 if old != 0 else 1
    ok_bad1, _ = verifier.verify_frontier_summary(vrs, [list(x) for x in front], bad_wits, infeasible)
    # corruption 2: wrong expected profile
    ok_bad2, _ = verifier.verify_network_realization(vrs, wits[0]['network'], expected_profile=[1,1])
    # corruption 3: claim a feasible profile infeasible
    ok_bad3, _ = verifier.verify_frontier_summary(vrs, [list(x) for x in front], wits, [{'profile':[1,2]}])
    # corruption 4-6: cover logical certificate tamper
    RS6, _ = six_event_rs(); ctx6 = build_context(RS6); vrs6 = _verifier_rs(RS6)
    cert0 = local_cover_certificate(ctx6, 0, max_m=CAPS['six_event_cover_max_m'])
    corrupt = copy.deepcopy(cert0); corrupt['candidate_masks'][0] ^= 1
    ok_bad4, _ = verifier.verify_cover_lower_bound(vrs6, 0, CAPS['six_event_cover_max_m'], expected=corrupt)
    corrupt2 = copy.deepcopy(cert0); corrupt2['families_checked_by_size']['5'] += 1
    ok_bad5, _ = verifier.verify_cover_lower_bound(vrs6, 0, CAPS['six_event_cover_max_m'], expected=corrupt2)
    corrupt3 = copy.deepcopy(cert0); corrupt3['min_local_family_size'] = 5
    ok_bad6, _ = verifier.verify_cover_lower_bound(vrs6, 0, CAPS['six_event_cover_max_m'], expected=corrupt3)
    # corruption 7-11: secondary cover metadata fields must also be bound
    corrupt_subsets = copy.deepcopy(cert0); corrupt_subsets['candidate_subsets'][0] = [9]
    ok_bad7, _ = verifier.verify_cover_lower_bound(vrs6, 0, CAPS['six_event_cover_max_m'], expected=corrupt_subsets)
    corrupt_ic = copy.deepcopy(cert0); corrupt_ic['initial_closure'] = [9]
    ok_bad8, _ = verifier.verify_cover_lower_bound(vrs6, 0, CAPS['six_event_cover_max_m'], expected=corrupt_ic)
    corrupt_dig = copy.deepcopy(cert0); corrupt_dig['enumeration_digest'] = '0' * 64
    ok_bad9, _ = verifier.verify_cover_lower_bound(vrs6, 0, CAPS['six_event_cover_max_m'], expected=corrupt_dig)
    corrupt_ex = copy.deepcopy(cert0); corrupt_ex['example_family_masks_by_size'] = {'6': [1]}
    ok_bad10, _ = verifier.verify_cover_lower_bound(vrs6, 0, CAPS['six_event_cover_max_m'], expected=corrupt_ex)
    corrupt_note = copy.deepcopy(cert0); corrupt_note['note'] = 'tampered'
    ok_bad11, _ = verifier.verify_cover_lower_bound(vrs6, 0, CAPS['six_event_cover_max_m'], expected=corrupt_note)
    # corruption 12: omitted incomparable frontier point under cutoff/layer certificate
    ok_bad12, _ = verifier.verify_frontier_summary(vrs, [[1,2]], [wits[0]], infeasible,
                                                   cutoff_per_component=4, completeness_total_weight=3)
    # corruption 13: dominated profile claimed as frontier
    r22 = joint_profile_feasible(ctx, (2,2))
    ok_bad13, _ = verifier.verify_frontier_summary(vrs, [[2,2]],
                                                   [{'profile':[2,2], 'network': r22['witness']['network']}], infeasible)
    # corruption 14: empty frontier rejected
    ok_bad14, _ = verifier.verify_frontier_summary(vrs, [], [], [])
    # corruption 15: invalid profile arity rejected by independent oracle
    ok_bad15, _ = verifier.independent_joint_feasible(vrs, (1,1,1))
    # corruption 16: disabled non-stuttering spec rejected at verifier parse boundary
    bad_S = Spec(2, 2, 0, ((1, 0), (1, 1)), (((0, 0), 0), ((1, 0), 0)))
    try:
        verifier.residual_from_spec(bad_S, (frozenset({0,1}), frozenset({0,1})))
        bad_stutter_rejected = False
    except ValueError:
        bad_stutter_rejected = True
    # corruption 17: owner mismatch rejected
    bad_owner = copy.deepcopy(wits[0]); bad_owner['network']['owners'][0] = 1
    ok_bad17, _ = verifier.verify_network_realization(vrs, bad_owner['network'], expected_profile=[1,2])
    # corruption 18: solver-supplied cutoff must equal independently derived 2^R
    ok_bad18, _ = verifier.verify_frontier_summary(vrs, [list(x) for x in front], wits, infeasible,
                                                    cutoff_per_component=2, completeness_total_weight=3)
    rejects = {
        'tampered_network_table': not ok_bad1,
        'wrong_profile': not ok_bad2,
        'feasible_claimed_infeasible': not ok_bad3,
        'tampered_candidate_mask': not ok_bad4,
        'tampered_family_count': not ok_bad5,
        'tampered_min_size': not ok_bad6,
        'tampered_candidate_subsets': not ok_bad7,
        'tampered_initial_closure': not ok_bad8,
        'tampered_enumeration_digest': not ok_bad9,
        'tampered_example_families': not ok_bad10,
        'tampered_note': not ok_bad11,
        'omitted_incomparable_frontier': not ok_bad12,
        'dominated_claimed_frontier': not ok_bad13,
        'empty_frontier': not ok_bad14,
        'invalid_profile_arity': not ok_bad15,
        'disabled_nonstutter_spec': bad_stutter_rejected,
        'owner_mismatch': not ok_bad17,
        'tampered_cutoff': not ok_bad18,
    }
    ok = ok1 and all(rejects.values())
    return {'ok': bool(ok), 'frontier_ok': bool(ok1),
            'completeness_certificate_verified': bool(info1.get('completeness_verified')),
            'frontier_detail': info1, 'rejections': rejects,
            'note': 'Verifier reconstructs candidates/initial closures/step obligations/joint closure from original spec, validates stutter/arity/owner well-formedness, independently checks frontier completeness down-set and cutoff/layer coverage, and rejects all 18 tampered certificate categories.'}

# ---------------------------------------------------------------------------
def parametric_chain_check():
    # Post-hoc generated chain cases beyond the exact two used in frontier check
    cases = [(2,2),(2,3),(3,2),(3,3)]
    rows=[]; all_ok=True
    for k,L in cases:
        RS=chain_spec(k,L); ctx=build_context(RS)
        r=unrestricted_pareto(ctx)
        exp=chain_expected_frontier(k,L)
        front=[tuple(x) for x in r.get('frontier_state_profiles',[])]
        # check marginal minima all 1 for every component
        marg1=[local_family_options(ctx,i,1) for i in range(k)]
        m_ok=all(len(x)>0 for x in marg1)
        ok=(r.get('ok') and front==exp and m_ok and r['frontier_bit_profiles']==sorted([[bit_width(n) for n in p] for p in exp]))
        rows.append({'k':k,'L':L,'R':RS.R,'marginal_component_min':1 if m_ok else None,
                     'frontier':r.get('frontier_state_profiles'),'expected':[list(x) for x in exp],
                     'bit_frontier':r.get('frontier_bit_profiles'),'profiles_checked':r.get('profiles_checked'),'ok':bool(ok)})
        all_ok=all_ok and ok
    return {'ok':bool(all_ok),'rows':rows,
            'law':'For k>=2 components and shared single-action chain of length L>=2 (q0->...->q_{L-1}; action enabled until q_{L-1}; constant outputs), each component has marginal local minimum 1, but any realization needs some component with >=L states (fresh refusing state at q_{L-1} along deterministic orbit), and exact-support bounds n_i<=L; the Pareto frontier is exactly the k unit profiles with L in one coordinate and 1 elsewhere. Thus marginal reasoning fails, component minima are not simultaneously attainable, and k mutually incomparable Pareto tradeoff profiles arise for all k,L. Verified computationally for (k,L) in declared grid.'}

# ---------------------------------------------------------------------------
def duplicate_support_scope_check():
    """Scoped exact finite evidence for duplicate-support states; not a proof of
    universal elimination.  Compares multiset and distinct-only Pareto frontiers
    on calibration specs and exhausts the declared R=2,A=2,k=2 raw-model domain."""
    cases = [
        ('chain_L2_k2', chain_spec(2, 2)),
        ('chain_L3_k2', chain_spec(2, 3)),
        ('chain_L2_k3', chain_spec(3, 2)),
        ('chain_L3_k3', chain_spec(3, 3)),
        ('seed51', seed51_spec()),
        ('seed8', seed8_spec()),
        ('collective_C3', shared_three_residual_collective_spec()),
    ]
    rows = []; all_ok = True
    for name, RS in cases:
        ctx = build_context(RS)
        pm = unrestricted_pareto(ctx, distinct_only=False)
        pd = unrestricted_pareto(ctx, distinct_only=True)
        fm = pm.get('frontier_state_profiles', [])
        fd = pd.get('frontier_state_profiles', [])
        ok = bool(pm.get('ok') and pd.get('ok') and fm == fd)
        rows.append({'name': name, 'multiset_frontier': fm, 'distinct_frontier': fd, 'ok': ok})
        all_ok = all_ok and ok
    r2 = bounded_r2_search()
    r2_ok = (r2.get('result') == 'no_essential_duplicate_found' and
             not r2.get('counterexamples') and not r2.get('layout_caps') and
             r2.get('unique_quotient_specs') == 6012 and
             r2.get('status_counts', {}).get('ok') == 6012)
    return {'ok': bool(all_ok and r2_ok), 'calibration': rows,
            'exhaustive_r2_all_outputs': r2,
            'note': 'Duplicate elimination without changing other budgets is given by manuscript Theorem 4 (canonical view-set replacement); this check adds finite evidence: multiset and distinct-only Pareto frontiers agree on calibration specs, and the exhaustive quotient-dedup R=2,A=2,k=2 all-output domain has 6012 specs and zero fixed-profile essential duplicate supports.'}

# ---------------------------------------------------------------------------
def build_all():
    checks = {
        'support_characterization': support_characterization_check(),
        'unrestricted_frontier': unrestricted_frontier_check(),
        'six_event_optimum': six_event_optimum_check(),
        'round28_crosscheck': round28_crosscheck(),
        'certificate_verifier': certificate_verifier_check(),
        'parametric_chain': parametric_chain_check(),
        'duplicate_support_scope': duplicate_support_scope_check(),
    }
    return {'checks': checks,
            'summary': {'check_count': len(checks),
                        'checks_passed': sum(1 for v in checks.values() if v.get('ok')),
                        'failed_checks': [k for k, v in checks.items() if not v.get('ok')]}}
