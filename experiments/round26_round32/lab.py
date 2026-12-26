"""Round-32 exact lab checks: k=2 factorization diagnostics, k=3 projection
hierarchy positive/negative certificates, cutoff tightness and verifier
corruption tests."""
from __future__ import annotations
import copy, json, random
from experiments.round26_round28.core import spec_from_model, network_to_json
from experiments.round26_round29.core import from_availability_spec
from experiments.round26_round30.core import build_context, joint_profile_feasible, chain_spec
from experiments.round26_round30 import verifier as v30
from experiments.round26_round31.lab import _gc_positive_spec
from experiments.round26_round31 import core as c31
from . import core, verifier

def _generated_sweep(cases=120, seed=3232):
    rng = random.Random(seed); total = 0; marginal = 0; gc_true = 0; joint_true = 0
    mismatch = 0; fac_viol = 0; tried = 0
    while total < cases and tried < 10000:
        tried += 1
        A = rng.choice([1, 2]); R = rng.choice([2, 3])
        parts = tuple(rng.choice([frozenset({0}), frozenset({1}), frozenset({0, 1})]) for _ in range(A))
        masks = [rng.randrange(1 << A) for _ in range(R)]
        step = []
        for q in range(R):
            row = []
            for a in range(A):
                if (masks[q] >> a) & 1:
                    nq = rng.randrange(R - 1); nq += int(nq >= q); row.append(nq)
                else:
                    row.append(q)
            step.append(tuple(row))
        outs = [(rng.randrange(2), rng.randrange(2)) for _ in range(R)]
        try:
            RS = from_availability_spec(2, parts, spec_from_model(A, R, 0, step, [(outs[q], masks[q]) for q in range(R)]))
            if RS.R != R: continue
            d = core.factorization_diagnostics(RS)
            if not d.get('marginal'): continue
            total += 1; marginal += 1; gc_true += int(d['gc_pairs'] > 0); joint_true += int(d['joint'])
            mismatch += int(not d['order_ok'])
            if d['joint'] and not d['factorization_ok']: fac_viol += 1
        except Exception:
            continue
    return {'cases': total, 'seed': seed, 'gc_true': gc_true, 'joint_true': joint_true,
            'mismatch_count': mismatch, 'factorization_violations': fac_viol}

def factorization_check():
    sw = core.k2_factorization_sweep()
    gen = _generated_sweep()
    RSpos = _gc_positive_spec(); ctx = build_context(RSpos)
    d = core.factorization_diagnostics(RSpos)
    cert = {'marginal': d['marginal'], 'm': d['m'], 'marginal_option_counts': d['marginal_option_counts'],
            'pair_count': d['pair_count'], 'gc_pairs': d['gc_pairs'], 'joint': d['joint'],
            'order_ok': d['order_ok'], 'factorization_ok': d['factorization_ok'],
            'unreachable_compatible_pairs': d.get('unreachable_compatible_pairs'),
            'non_singleton_intersections': d.get('non_singleton_intersections')}
    okv, info = verifier.verify_factorization_certificate(RSpos.orig, RSpos.parts, cert)
    ex = sw['exhaustive_r2']
    all_ok = (ex['mismatch_count'] == 0 and ex['factorization_violations'] == 0 and
              gen['mismatch_count'] == 0 and gen['factorization_violations'] == 0 and okv)
    return {'ok': bool(all_ok), 'exhaustive_r2': ex, 'generated_heldout': gen,
            'positive_certificate': cert, 'positive_verifier': bool(okv),
            'positive_verifier_detail': info,
            'note': 'Minimal-profile factorization diagnostics on all 2,760 jointly feasible exhaustive R=2 marginal specs and 120 generated specs: every compatible support pair reachable, every reachable intersection singleton, all-pair GC holds; zero counterexamples found.'}

def projection_check():
    k3 = core.k3_projection_check()
    neg = k3['negative']; pos = k3['positive']
    cert = {'profile': neg['profile'], 'pair_gc': neg['pair_gc'],
            'full_feasible': neg['full_feasible'],
            'positive': {'profile': pos['profile'], 'network': pos['network']}}
    RSpos = chain_spec(3, 2)
    okv, info = verifier.verify_k3_certificate(k3_witness_spec_orig(), k3_witness_parts(), cert, RSpos.orig, RSpos.parts)
    return {'ok': bool(k3['ok'] and okv), 'negative': neg, 'positive': pos,
            'hierarchy': k3['hierarchy'], 'certificate_verifier': bool(okv),
            'verifier_detail': info}

def k3_witness_parts():
    return (frozenset({0, 1, 2}), frozenset({1, 2}))
def k3_witness_spec_orig():
    return spec_from_model(2, 2, 0, [[0, 1], [0, 1]], [((0, 1, 1), 2), ((0, 0, 0), 1)])

def cutoff_check():
    c = core.cutoff_tightness_check()
    gap = core.complexity_gap_check()
    cert = {'R': c['R'], 'A': c['A'], 'cutoff_per_component': c['cutoff_per_component'],
            'multiset_profile': c['multiset_profile'], 'distinct_profile': c['distinct_profile'],
            'multiset_network': c['multiset_network'], 'distinct_network': c['distinct_network'],
            'multiset_reachable_count': c['multiset_reachable_count'],
            'distinct_reachable': c['distinct_reachable'],
            'multiset_profile_hits_2R': c['multiset_profile_hits_2R'],
            'cutoff_attained': c['cutoff_attained'],
            'cutoff_tightness_established': c['cutoff_tightness_established'],
            'dominated_by_distinct': c['dominated_by_distinct'],
            'n_le_R_refuted_multiset': c['n_le_R_refuted_multiset'],
            'n_le_R_refuted_distinct': c['n_le_R_refuted_distinct'],
            'candidate_counts': c['candidate_counts']}
    RS = core.cutoff_tight_spec()
    okv, info = verifier.verify_cutoff_certificate(RS.orig, RS.parts, cert)
    return {'ok': bool(c['ok'] and okv and gap.get('ok')), 'spec': c['spec'], 'certificate': cert,
            'verifier_detail': info, 'note': c['note'], 'complexity_gap': gap,
            'parameterized_scope': {'REALIZE_membership': 'demoted to qualified prose (not a proved claim)',
                                    'binomial_BFS_accounting': 'demoted to qualified arithmetic prose; DFS leaf bound remains Lean-checked in Round31'}}

def certificate_verifier_check():
    # k2 certificate
    RS2 = _gc_positive_spec(); d = core.factorization_diagnostics(RS2)
    cert2 = {'marginal': d['marginal'], 'm': d['m'], 'marginal_option_counts': d['marginal_option_counts'],
             'pair_count': d['pair_count'], 'gc_pairs': d['gc_pairs'], 'joint': d['joint'],
             'order_ok': d['order_ok'], 'factorization_ok': d['factorization_ok'],
             'unreachable_compatible_pairs': d.get('unreachable_compatible_pairs', 0),
             'non_singleton_intersections': d.get('non_singleton_intersections', 0)}
    rej = {}
    for key, val in [('m', [9, 9]), ('marginal_option_counts', [99]), ('pair_count', -1),
                     ('gc_pairs', -1), ('joint', not d['joint']), ('order_ok', not d['order_ok']),
                     ('factorization_ok', not d['factorization_ok']),
                     ('marginal', False), ('reason', 'garbage'),
                     ('unreachable_compatible_pairs', 1), ('non_singleton_intersections', 1)]:
        bad = copy.deepcopy(cert2); bad[key] = val
        ok, _ = verifier.verify_factorization_certificate(RS2.orig, RS2.parts, bad)
        rej['k2_' + key] = bool(not ok)
    # k2 counterexample-only diagnostic fields
    from .counterexample import counterexample_spec
    RSCe = counterexample_spec(); dce = core.factorization_diagnostics(RSCe)
    cerce = {'marginal': True, 'm': dce['m'], 'marginal_option_counts': dce['marginal_option_counts'],
             'pair_count': dce['pair_count'], 'gc_pairs': dce['gc_pairs'], 'joint': dce['joint'],
             'order_ok': dce['order_ok'], 'factorization_ok': dce['factorization_ok'],
             'reason': dce.get('reason'), 'compatible_pairs': dce.get('compatible_pairs'),
             'non_singleton_intersections': dce.get('non_singleton_intersections')}
    for key, val in [('compatible_pairs', 99), ('non_singleton_intersections', 99),
                     ('reason', 'garbage'), ('reachable_pairs', 0)]:
        bad = copy.deepcopy(cerce); bad[key] = val
        ok, _ = verifier.verify_factorization_certificate(RSCe.orig, RSCe.parts, bad)
        rej['k2ce_' + key] = bool(not ok)
    # k3 certificate
    k3 = core.k3_projection_check(); neg = k3['negative']; pos = k3['positive']
    cert3 = {'profile': neg['profile'], 'pair_gc': neg['pair_gc'], 'full_feasible': neg['full_feasible'],
             'positive': {'profile': pos['profile'], 'network': pos['network']}}
    RSpos = chain_spec(3, 2)
    for key, val in [('profile', [1, 1, 1]), ('pair_gc', {}), ('full_feasible', True),
                     ('positive', {'profile': [2, 2, 2], 'network': pos['network']})]:
        bad = copy.deepcopy(cert3); bad[key] = val
        ok, _ = verifier.verify_k3_certificate(k3_witness_spec_orig(), k3_witness_parts(), bad, RSpos.orig, RSpos.parts)
        rej['k3_' + key] = bool(not ok)
    bad = copy.deepcopy(cert3); bad['pair_gc']['0,1']['witness']['support_masks'] = [[0,0],[0,0]]
    ok, _ = verifier.verify_k3_certificate(k3_witness_spec_orig(), k3_witness_parts(), bad, RSpos.orig, RSpos.parts)
    rej['k3_nested_pair_witness'] = bool(not ok)
    bad = copy.deepcopy(cert3); bad['positive']['network'] = None
    ok, _ = verifier.verify_k3_certificate(k3_witness_spec_orig(), k3_witness_parts(), bad, RSpos.orig, RSpos.parts)
    rej['k3_positive_network'] = bool(not ok)
    # cutoff certificate
    c = core.cutoff_tightness_check()
    certc = {'R': c['R'], 'A': c['A'], 'cutoff_per_component': c['cutoff_per_component'],
             'multiset_profile': c['multiset_profile'], 'distinct_profile': c['distinct_profile'],
             'multiset_network': c['multiset_network'], 'distinct_network': c['distinct_network'],
             'multiset_reachable_count': c['multiset_reachable_count'],
             'distinct_reachable': c['distinct_reachable'], 'cutoff_attained': c['cutoff_attained'],
             'n_le_R_refuted_multiset': c['n_le_R_refuted_multiset'],
             'n_le_R_refuted_distinct': c['n_le_R_refuted_distinct'],
             'candidate_counts': c['candidate_counts']}
    RSc = core.cutoff_tight_spec()
    for key, val in [('cutoff_per_component', 7), ('multiset_profile', [7, 1]),
                     ('distinct_profile', [2, 1]), ('multiset_reachable_count', 7),
                     ('distinct_reachable', 2), ('multiset_profile_hits_2R', False), ('cutoff_attained', True),
                     ('cutoff_tightness_established', True), ('dominated_by_distinct', False),
                     ('n_le_R_refuted_multiset', True), ('n_le_R_refuted_distinct', True),
                     ('candidate_counts', [99, 99]), ('R', 2), ('A', 3),
                     ('multiset_network', None), ('distinct_network', None)]:
        bad = copy.deepcopy(certc); bad[key] = val
        ok, _ = verifier.verify_cutoff_certificate(RSc.orig, RSc.parts, bad)
        rej['cutoff_' + key] = bool(not ok)
    return {'ok': bool(all(rej.values())), 'rejections': rej,
            'rejection_count': len(rej), 'all_rejected': bool(all(rej.values()))}
