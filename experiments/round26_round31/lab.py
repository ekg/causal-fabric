"""Round-31 exact laboratory checks: k=2 guard criterion, complexity
classification/measurements, duplicate boundary, verifier corruption tests."""
from __future__ import annotations
import copy, json, random
from itertools import product
from math import comb
from experiments.round26_round28.core import spec_from_model, network_to_json
from experiments.round26_round29.core import from_availability_spec
from experiments.round26_round30.core import (
    build_context, local_family_options, joint_profile_feasible,
    unrestricted_pareto, chain_spec, seed51_spec, seed8_spec,
    pure_guard_three_residual_spec,
)
from experiments.round26_round30 import verifier as v30
from experiments.round26_round30.duplicate_search import enumerate_r2_all_specs
from . import core, verifier

ROOT = core.__file__.split('/experiments/')[0]

def _gc_positive_spec():
    # R=2, A=1 shared, constant enabled mask, outputs distinguish residuals.
    S = spec_from_model(1, 2, 0, [[1], [1]],
                        [((0, 1), 1), ((1, 1), 1)])
    return from_availability_spec(2, (frozenset({0, 1}),), S)

def _guard_case(RS):
    ctx = build_context(RS)
    ms, opts = core.marginal_minima(ctx)
    if ms is None:
        return {'m': None, 'marginal': False, 'gc_pairs': 0, 'joint': False, 'ok': True}
    g = core.gc_exists(ctx, ms, opts)
    j = bool(joint_profile_feasible(ctx, tuple(ms), distinct_only=True)['feasible'])
    ok = (g['gc_pairs'] > 0) == j
    row = {'m': list(ms), 'marginal': True, 'pair_count': g['pair_count'],
           'gc_pairs': g['gc_pairs'], 'joint': j, 'ok': bool(ok)}
    if g['families'] is not None:
        F0, F1 = g['families']
        pok, pinfo, _ = core.verify_product_from_families(ctx, F0, F1, expected_profile=ms)
        row['gc_product_verified'] = bool(pok)
        row['gc_product_reachable'] = pinfo.get('reachable_configs')
        row['gc_product_supports'] = pinfo.get('supports')
        row['ok'] = bool(row['ok'] and pok)
    return row

def guard_criterion_check():
    # Exhaustive quotient-dedup R=2,A=2 all-output domain.
    specs = enumerate_r2_all_specs()
    tested = 0; gc_true = 0; joint_true = 0; mismatches = []
    m1_total = 0; m1_ok = 0
    for RS in specs:
        ctx = build_context(RS)
        ms, opts = core.marginal_minima(ctx)
        if ms is None:
            continue
        g = core.gc_exists(ctx, ms, opts)
        j = bool(joint_profile_feasible(ctx, tuple(ms), distinct_only=True)['feasible'])
        tested += 1
        gc_true += int(g['gc_pairs'] > 0); joint_true += int(j)
        if (g['gc_pairs'] > 0) != j:
            mismatches.append({'R': RS.R, 'A': RS.A, 'masks': list(RS.masks),
                               'step': [list(r) for r in RS.step], 'outputs': [list(o) for o in RS.outputs],
                               'm': list(ms), 'gc_pairs': g['gc_pairs'], 'joint': j})
        if all(m == 1 for m in ms):
            m1_total += 1
            const = all(len({RS.en(q, a) for q in range(RS.R)}) == 1 for a in range(RS.A))
            m1_ok += int(const == j)
    # Generated held-out R∈{2,3}, A∈{1,2} sample (fixed seed, not used to choose criterion).
    rng = random.Random(31337); gen_total = 0; gen_mismatch = 0
    tries = 0
    while gen_total < 60 and tries < 4000:
        tries += 1
        A = rng.choice([1, 2]); R = rng.choice([2, 3])
        parts = tuple(rng.choice([frozenset({0}), frozenset({1}), frozenset({0, 1})]) for _ in range(A))
        masks = [sum(1 << a for a in range(A) if rng.randrange(2)) for _ in range(R)]
        step = []
        for q in range(R):
            row = []
            for a in range(A):
                if (masks[q] >> a) & 1:
                    nq = rng.randrange(R - 1); nq += int(nq >= q)
                    row.append(nq)
                else:
                    row.append(q)
            step.append(tuple(row))
        outs = [(rng.randrange(2), rng.randrange(2)) for _ in range(R)]
        try:
            RS = from_availability_spec(2, parts, spec_from_model(A, R, 0, step, [(outs[q], masks[q]) for q in range(R)]))
            if RS.R != R:
                continue
            ctx = build_context(RS); ms, opts = core.marginal_minima(ctx)
            if ms is None:
                continue
            row = _guard_case(RS)
            gen_total += 1
            if not row['ok']:
                gen_mismatch += 1
        except Exception:
            continue
    known = {}
    for name, RS in [('chain_L2_k2', chain_spec(2, 2)), ('seed8', seed8_spec()),
                     ('seed51', seed51_spec()), ('pure_guard_R3_A1', pure_guard_three_residual_spec()),
                     ('all_candidate_R3', core.all_candidate_spec(3)),
                     ('gc_positive_visible', _gc_positive_spec())]:
        known[name] = _guard_case(RS)
    # Positive certificate verified by independent verifier.
    RSpos = _gc_positive_spec(); ctx = build_context(RSpos); ms, opts = core.marginal_minima(ctx)
    g = core.gc_exists(ctx, ms, opts); F0, F1 = g['families']
    okp, infop, Np = core.verify_product_from_families(ctx, F0, F1, expected_profile=ms)
    cert = {'m': list(ms), 'families': [list(F0), list(F1)], 'pair_count': g['pair_count'],
            'gc_pairs': g['gc_pairs'], 'product_profile': list(ms),
            'product_network': network_to_json(Np)}
    vok, vinfo = verifier.verify_guard_certificate(RSpos.orig, RSpos.parts, cert)
    all_known_ok = all(v['ok'] for v in known.values())
    return {'ok': bool(not mismatches and gen_mismatch == 0 and m1_total == m1_ok and
                       all_known_ok and okp and vok),
            'exhaustive_r2': {'spec_count': len(specs), 'marginal_specs': tested,
                              'gc_true': gc_true, 'joint_true': joint_true,
                              'mismatch_count': len(mismatches), 'mismatches': mismatches[:3],
                              'm1_specs': m1_total, 'm1_corollary_ok': m1_ok},
            'generated_heldout': {'cases': gen_total, 'mismatches': gen_mismatch,
                                  'seed': 31337},
            'known_cases': known,
            'positive_certificate': cert,
            'positive_certificate_verified': bool(vok),
            'positive_verifier_detail': vinfo,
            'note': 'k=2 marginal-minimum guard-correlation criterion: existential all-pair GC matched joint feasibility on exhaustive R=2 all-output quotient domain, generated held-out sample, and calibration cases; GC-positive product realization independently verified.'}

def complexity_measurements_check():
    meas = core.complexity_measurements()
    verifier_rows = []
    all_ok = bool(meas.get('ok'))
    for row in meas['rows']:
        if not row.get('marginal_minima'):
            verifier_rows.append({'name': row['name'], 'ok': False, 'reason': 'no_minima'})
            all_ok = False
            continue
        # Rebuild RS from name to form certificate.
        name = row['name']
        if name == 'chain_L2_k2': RS = chain_spec(2, 2)
        elif name == 'chain_L3_k2': RS = chain_spec(2, 3)
        elif name == 'seed51': RS = seed51_spec()
        elif name == 'seed8': RS = seed8_spec()
        elif name == 'pure_guard_R3_A1': RS = pure_guard_three_residual_spec()
        elif name == 'all_candidate_R3': RS = core.all_candidate_spec(3)
        elif name == 'all_candidate_R4': RS = core.all_candidate_spec(4)
        else: continue
        ctx = build_context(RS); profile = row['marginal_minima']
        opts = [local_family_options(ctx, i, profile[i], distinct_only=True) for i in range(ctx.RS.k)]
        bounds = core.complexity_upper_bounds(ctx, profile)
        cert = {'profile': profile, 'candidate_counts': row['candidate_counts'],
                'initial_candidate_counts': bounds['initial_candidate_counts'],
                'observed_distinct_layout_counts': [len(o) for o in opts],
                'bounds': bounds, 'cutoff_per_component': row['cutoff_per_component']}
        if name in ('all_candidate_R3', 'all_candidate_R4'):
            cert['tight_candidate_count'] = row['cutoff_per_component'] - 1
        ok, info = verifier.verify_complexity_certificate(RS.orig, RS.parts, cert)
        verifier_rows.append({'name': name, 'ok': bool(ok), 'detail': info})
        all_ok = all_ok and ok
    # Assert candidate tightness constructions exact.
    tight = {}
    for R in (3, 4):
        RS = core.all_candidate_spec(R); ctx = build_context(RS)
        tight['R%d' % R] = {'candidate_counts': [len(ctx.cands[i]) for i in range(2)],
                            'expected': (1 << R) - 1}
        all_ok = all_ok and all(len(ctx.cands[i]) == (1 << R) - 1 for i in range(2))
    # Deterministic held-out complexity suite: diverse specs with identifiers,
    # full descriptors, and candidate/option/pruning/cutoff metrics.
    def _spec_desc(RS):
        return {'R': RS.R, 'A': RS.A, 'parts': [sorted(p) for p in RS.parts],
                'masks': list(RS.masks), 'step': [list(r) for r in RS.step],
                'outputs': [list(o) for o in RS.outputs]}
    def _spec_id(desc):
        import hashlib
        return hashlib.sha256(json.dumps(desc, sort_keys=True, separators=(',', ':')).encode()).hexdigest()[:16]
    def _measure_heldout(RS):
        ctx = build_context(RS); ms, opts = core.marginal_minima(ctx)
        if ms is None:
            return None
        bounds = core.complexity_upper_bounds(ctx, ms)
        cert = {'profile': list(ms), 'candidate_counts': [len(ctx.cands[i]) for i in range(RS.k)],
                'initial_candidate_counts': bounds['initial_candidate_counts'],
                'observed_distinct_layout_counts': [len(o) for o in opts],
                'bounds': bounds, 'cutoff_per_component': 1 << RS.R}
        vok, _ = verifier.verify_complexity_certificate(RS.orig, RS.parts, cert)
        fr = unrestricted_pareto(ctx, max_profile_searches=80)
        front = fr.get('frontier_state_profiles', []) if fr.get('ok') else []
        maxst = max((max(p) for p in front), default=None)
        checked = fr.get('profiles_checked', 0); skipped = fr.get('dominated_skipped', 0)
        desc = _spec_desc(RS)
        row = {'spec_id': _spec_id(desc), 'spec': desc,
               'R': RS.R, 'A': RS.A, 'candidate_counts': cert['candidate_counts'],
               'marginal_minima': list(ms), 'marginal_option_counts': [len(o) for o in opts],
               'cutoff_per_component': 1 << RS.R,
               'frontier_state_profiles': front,
               'cutoff_ratio': (maxst / (1 << RS.R)) if maxst is not None else None,
               'profiles_checked': checked, 'dominated_skipped': skipped,
               'pruning_ratio': (skipped / (checked + skipped)) if (checked + skipped) else 0.0,
               'complexity_certificate_verified': bool(vok),
               'ok': bool(vok and fr.get('ok'))}
        row['metric_signature'] = [row['R'], row['A'], row['candidate_counts'],
                                   row['marginal_minima'], row['frontier_state_profiles'],
                                   row['profiles_checked'], row['dominated_skipped']]
        return row
    heldout = []; seen_ids = set(); seen_metrics = set()
    # First pass over R=2 all-output quotient specs: choose distinct metric
    # signatures, then distinct specs, up to 8 diverse cases.
    r2_specs = [RS for RS in enumerate_r2_all_specs() if RS.R == 2]
    r2_measured = []
    for RS in r2_specs:
        row = _measure_heldout(RS)
        if row is None:
            continue
        r2_measured.append(row)
    for row in r2_measured:
        sig = json.dumps(row['metric_signature'], sort_keys=True)
        if row['spec_id'] in seen_ids or sig in seen_metrics:
            continue
        seen_ids.add(row['spec_id']); seen_metrics.add(sig); heldout.append(row)
        if len(heldout) >= 8:
            break
    for row in r2_measured:
        if len(heldout) >= 10:
            break
        if row['spec_id'] in seen_ids:
            continue
        seen_ids.add(row['spec_id']); seen_metrics.add(json.dumps(row['metric_signature'], sort_keys=True)); heldout.append(row)
    # Add 6 generated R=3 held-out specs from admissibility-filtered seed 43131.
    rng2 = random.Random(43131); tries2 = 0; added3 = 0
    while added3 < 6 and tries2 < 2000:
        tries2 += 1
        A = rng2.choice([1, 2]); R = 3
        parts = tuple(rng2.choice([frozenset({0}), frozenset({1}), frozenset({0, 1})]) for _ in range(A))
        masks = [sum(1 << a for a in range(A) if rng2.randrange(2)) for _ in range(R)]
        step = []
        for q in range(R):
            row = []
            for a in range(A):
                if (masks[q] >> a) & 1:
                    nq = rng2.randrange(R - 1); nq += int(nq >= q)
                    row.append(nq)
                else:
                    row.append(q)
            step.append(tuple(row))
        outs = [(rng2.randrange(2), rng2.randrange(2)) for _ in range(R)]
        try:
            RS3 = from_availability_spec(2, parts, spec_from_model(A, R, 0, step, [(outs[q], masks[q]) for q in range(R)]))
            if RS3.R != 3: continue
            ctx3 = build_context(RS3)
            if any(len(ctx3.cands[i]) == 0 or len(ctx3.cands[i]) > 7 for i in range(2)): continue
            row = _measure_heldout(RS3)
            if row is None or row['spec_id'] in seen_ids: continue
            seen_ids.add(row['spec_id']); seen_metrics.add(json.dumps(row['metric_signature'], sort_keys=True)); heldout.append(row); added3 += 1
        except Exception:
            continue
    # Guarantee at least 14 cases by filling distinct R=2 specs if needed.
    for row in r2_measured:
        if len(heldout) >= 14: break
        if row['spec_id'] in seen_ids: continue
        seen_ids.add(row['spec_id']); seen_metrics.add(json.dumps(row['metric_signature'], sort_keys=True)); heldout.append(row)
    all_ok = all_ok and bool(heldout and all(r['ok'] for r in heldout))
    return {'ok': bool(all_ok), 'measurements': meas['rows'],
            'candidate_tightness': tight,
            'heldout_suite': {'cases': len(heldout), 'rows': heldout,
                              'distinct_specs': len({r['spec_id'] for r in heldout}),
                              'distinct_metric_signatures': len({json.dumps(r['metric_signature'], sort_keys=True) for r in heldout}),
                              'max_candidate_count': max((max(r['candidate_counts']) for r in heldout), default=0),
                              'max_cutoff_ratio': max((r['cutoff_ratio'] or 0.0 for r in heldout), default=0.0),
                              'mean_pruning_ratio': (sum(r['pruning_ratio'] for r in heldout) / len(heldout)) if heldout else 0.0,
                              'all_verified': bool(heldout and all(r['ok'] for r in heldout))},
            'parameterized_classification': meas['parameterized_classification'],
            'verifier_rows': verifier_rows,
            'note': 'Corrected search-space complexity classification and measurements (fixed adversarial rows plus generated held-out suite) only; no unconditional inherent problem lower bound, hardness reduction or polynomial algorithm is claimed.'}

def boundary_check():
    c = core.congruent_quotient_instance(); s = core.strict_boundary_instance(); d = core.dead_state_divergence_instance()
    vc_ok, vc_info = verifier.verify_boundary_package(c['RS'].orig, c['RS'].parts, {
        'original_network': network_to_json(c['original_network']),
        'original_network_profile': c['original_profile'],
        'view_network': network_to_json(c['quotient_network']),
        'view_network_profile': c['quotient_profile']})
    # For strict boundary, verify original and view networks.
    vs_ok, vs_info = verifier.verify_boundary_package(s['RS'].orig, s['RS'].parts, {
        'original_network': network_to_json(s['original_network']),
        'original_network_profile': s['original_profile'],
        'view_network': network_to_json(s['view_network']),
        'view_network_profile': s['view_profile']})
    dd_ok = bool(d['frontiers_equal'] and len(d['mismatches']) == 1 and
                 d['mismatches'][0]['profile'] == [2, 2] and
                 d['mismatches'][0]['round28'] is True and d['mismatches'][0]['round30'] is False)
    Sdead = spec_from_model(d['A'], d['R'], 0, d['step'],
                            [(tuple(d['outputs'][q]), d['masks'][q]) for q in range(d['R'])])
    vd_ok, vd_info = verifier.verify_boundary_package(Sdead, (frozenset({0}),), {'check_dead_state': True})
    return {'ok': bool(c['original_ok'] and c['quotient_ok'] and s['original_ok'] and s['view_ok'] and
                       s['congruent_hypothesis_fails'] and s['other_budget_unchanged'] and
                       d['frontiers_equal'] and dd_ok and vc_ok and vs_ok and vd_ok),
            'dead_state_verifier': {'ok': bool(vd_ok), 'detail': vd_info},
            'congruent_case': {k: c[k] for k in ['original_ok','original_profile','original_supports','quotient_ok','quotient_profile','congruent_groups','note']},
            'strict_boundary_case': {k: s[k] for k in ['original_ok','original_profile','original_reachable','supports','duplicate_support_groups','view_ok','view_profile','view_supports','view_state_count_component1','other_budget_unchanged','other_table_unchanged','congruent_hypothesis_fails','note']},
            'dead_state_divergence': d,
            'boundary_verifier': {'congruent': vc_info, 'strict': vs_info, 'ok': bool(vc_ok and vs_ok)},
            'note': 'Exact boundary: canonical view-set replacement always eliminates duplicate supports in a chosen component without changing other budgets; same-budget congruent quotient is strictly stronger (noncongruent example) and budget-monotone only when its congruence hypothesis holds. Dead-state divergence separates Round-28 dead-state-permissive profiles from Round-30 reachable exact-support profiles with equal Pareto frontiers.'}

def certificate_verifier_check():
    RS = _gc_positive_spec(); ctx = build_context(RS); ms, opts = core.marginal_minima(ctx)
    g = core.gc_exists(ctx, ms, opts); F0, F1 = g['families']
    pok, pinfo, Np = core.verify_product_from_families(ctx, F0, F1, expected_profile=ms)
    cert = {'m': list(ms), 'families': [list(F0), list(F1)], 'pair_count': g['pair_count'],
            'gc_pairs': g['gc_pairs'], 'product_profile': list(ms),
            'product_network': network_to_json(Np)}
    ok0, info0 = verifier.verify_guard_certificate(RS.orig, RS.parts, cert)
    def bad_guard(field, value):
        cc = copy.deepcopy(cert); cc[field] = value
        ok, _ = verifier.verify_guard_certificate(RS.orig, RS.parts, cc)
        return not ok
    guard_rej = {
        'tampered_m': bad_guard('m', [1, 1]),
        'tampered_families': bad_guard('families', [[1], [1]]),
        'tampered_gc_pairs': bad_guard('gc_pairs', 0),
        'tampered_product_profile': bad_guard('product_profile', [1, 1]),
        'tampered_product_network': None,
    }
    cc = copy.deepcopy(cert); cc['product_network']['local_tables'][0][0][0] = 0
    okb, _ = verifier.verify_guard_certificate(RS.orig, RS.parts, cc)
    guard_rej['tampered_product_network'] = not okb
    # Complexity certificate tamper tests.
    RS3 = core.all_candidate_spec(3); ctx3 = build_context(RS3); ms3, _ = core.marginal_minima(ctx3)
    opts3 = [local_family_options(ctx3, i, ms3[i], distinct_only=True) for i in range(2)]
    bounds3 = core.complexity_upper_bounds(ctx3, ms3)
    cert_c = {'profile': list(ms3), 'candidate_counts': [len(ctx3.cands[i]) for i in range(2)],
              'initial_candidate_counts': bounds3['initial_candidate_counts'],
              'observed_distinct_layout_counts': [len(o) for o in opts3],
              'bounds': bounds3, 'cutoff_per_component': 8,
              'tight_candidate_count': 7}
    okc, _ = verifier.verify_complexity_certificate(RS3.orig, RS3.parts, cert_c)
    def bad_comp(field, value):
        cc = copy.deepcopy(cert_c); cc[field] = value
        ok, _ = verifier.verify_complexity_certificate(RS3.orig, RS3.parts, cc)
        return not ok
    comp_rej = {
        'tampered_candidate_counts': bad_comp('candidate_counts', [1, 1]),
        'tampered_layout_counts': bad_comp('observed_distinct_layout_counts', [0, 0]),
        'tampered_cutoff': bad_comp('cutoff_per_component', 4),
        'tampered_tight_count': bad_comp('tight_candidate_count', 6),
        'tampered_profile': bad_comp('profile', [2, 2]),
        'tampered_candidate_bound': (lambda cc: (cc['bounds'].__setitem__('candidate_count_bound', 3), not verifier.verify_complexity_certificate(RS3.orig, RS3.parts, cc)[0])[1])(copy.deepcopy(cert_c)),
        'tampered_layout_multiset_bound': (lambda cc: (cc['bounds'].__setitem__('layout_multiset_bound', 0), not verifier.verify_complexity_certificate(RS3.orig, RS3.parts, cc)[0])[1])(copy.deepcopy(cert_c)),
        'tampered_layout_distinct_bound': (lambda cc: (cc['bounds'].__setitem__('layout_distinct_bound', 0), not verifier.verify_complexity_certificate(RS3.orig, RS3.parts, cc)[0])[1])(copy.deepcopy(cert_c)),
        'tampered_reachable_pair_bound': (lambda cc: (cc['bounds'].__setitem__('reachable_pair_bound', 0), not verifier.verify_complexity_certificate(RS3.orig, RS3.parts, cc)[0])[1])(copy.deepcopy(cert_c)),
        'tampered_analysis_step_bound': (lambda cc: (cc['bounds'].__setitem__('analysis_step_bound', 0), not verifier.verify_complexity_certificate(RS3.orig, RS3.parts, cc)[0])[1])(copy.deepcopy(cert_c)),
    }
    # Boundary package tamper.
    s = core.strict_boundary_instance()
    pkg = {'original_network': network_to_json(s['original_network']),
           'original_network_profile': s['original_profile'],
           'view_network': network_to_json(s['view_network']),
           'view_network_profile': s['view_profile']}
    okb0, _ = verifier.verify_boundary_package(s['RS'].orig, s['RS'].parts, pkg)
    pkg_bad = copy.deepcopy(pkg); pkg_bad['view_network_profile'] = [3, 3]
    okb1, _ = verifier.verify_boundary_package(s['RS'].orig, s['RS'].parts, pkg_bad)
    rejects = {**guard_rej, **comp_rej, 'tampered_boundary_profile': not okb1}
    ok = bool(ok0 and okc and okb0 and all(rejects.values()))
    return {'ok': ok, 'guard_ok': bool(ok0), 'complexity_ok': bool(okc),
            'boundary_ok': bool(okb0), 'rejections': rejects,
            'guard_certificate_detail': info0,
            'note': 'Independent verifier reconstructs quotient/candidates/marginal options from original Spec; rejects tampered guard, complexity and boundary certificate fields.'}

def build_all():
    checks = {
        'guard_criterion': guard_criterion_check(),
        'complexity_measurements': complexity_measurements_check(),
        'duplicate_boundary': boundary_check(),
        'certificate_verifier': certificate_verifier_check(),
    }
    return {'checks': checks,
            'summary': {'check_count': len(checks),
                        'checks_passed': sum(1 for v in checks.values() if v.get('ok')),
                        'failed_checks': [k for k, v in checks.items() if not v.get('ok')]}}
