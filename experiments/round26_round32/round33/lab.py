"""Round-33 exact laboratory checks and certificate construction."""
from __future__ import annotations
import copy, json
from experiments.round26_round32.round33 import core, verifier

def build_certificate():
    sizes, fibers = core.round32_counterexample_instance()
    ana = core.analyze_instance(sizes, fibers)
    q5 = ana['per_residual']['5']
    corner = q5['corners'][0] if q5['corners'] else None
    ce = {'sizes': list(sizes),
          'fibers': {str(q): [list(t) for t in sorted(E)] for q, E in sorted(fibers.items())},
          'loss_count': ana['total_loss_count'], 'worst_loss': ana['worst_fiber_loss'],
          'lossless': ana['all_lossless_level1'],
          'minimal_star_size': q5['witnesses'][0]['minimal_star_size'] if q5['witnesses'] else None,
          'star_witness': q5['witnesses'][0]['star_witness_by_coordinate'] if q5['witnesses'] else None,
          'q5_levels': q5['levels'],
          'corner_witness': (None if corner is None else {
              'q': '5', 'missing': corner['missing'],
              'edge_left': corner['edge_match_left'], 'edge_right': corner['edge_match_right']})}
    h = core.exhaustive_k3_hierarchy()
    par = core.parity_hierarchy_samples(6)
    hier = {'k3_nesting_ok': h['nesting_ok'], 'k3_relations': h['relations'],
            'k3_counts': h['counts'], 'parity_relation_3': h['parity_relation'],
            'parity_samples': par['rows'], 'parity_ok': par['ok']}
    return {'schema': 'round26_round33_projection_v1',
            'counterexample': ce,
            'bipartite_exhaustive': core.exhaustive_bipartite_checks(),
            'hierarchy': hier,
            'intermediate_obstructions': core.intermediate_obstruction_certificate(),
            'invariants': core.invariant_checks(),
            'memory': core.memory_examples(),
            'profile_budget': core.profile_budget_analysis(),
            'diagonal_family': core.diagonal_family_check(),
            'causal_parity_family': core.causal_parity_family_check()}

def run_checks():
    cert = build_certificate()
    rok, rinfo = verifier.verify_package(cert)
    tam = verifier.verify_tamper_set(cert)
    # also check memory example exact lossless upper bound and diagonal formula
    all_ok = bool(rok and tam['all_rejected'])
    return {'ok': all_ok,
            'certificate_verifier': bool(rok), 'verifier_detail': rinfo,
            'tamper_tests': tam,
            'summary': {
                'counterexample_loss': cert['counterexample']['loss_count'],
                'counterexample_lossless': cert['counterexample']['lossless'],
                'bipartite_relations': sum(r['relations'] for r in cert['bipartite_exhaustive']['rows']),
                'k3_relations': cert['hierarchy']['k3_relations'],
                'parity_k3': cert['hierarchy']['parity_relation_3'],
                'diagonal_rows': len(cert['diagonal_family']['rows']),
                'memory_ok': cert['memory']['ok'],
                'cost_accounting': cert['memory']['cost_accounting']['delta_replicated_minus_correlated'],
                'profile_budget_forced': cert['profile_budget']['correlation_forced_by_this_profile_budget'],
                'intermediate_obstruction_rows': len(cert['intermediate_obstructions']['rows']),
                'causal_parity_ok': cert['causal_parity_family']['ok'],
            },
            'checks': {
                'projection_loss': {
                    'ok': bool(cert['counterexample']['loss_count']==1 and cert['counterexample']['lossless'] is False and cert['bipartite_exhaustive']['ok'] and cert['invariants']['ok']),
                    'counterexample_loss': cert['counterexample']['loss_count'],
                    'bipartite_exhaustive': cert['bipartite_exhaustive'],
                    'invariants': cert['invariants'],
                },
                'projection_hierarchy': {
                    'ok': bool(cert['hierarchy']['k3_nesting_ok'] and cert['hierarchy']['parity_ok'] and cert['hierarchy']['parity_relation_3']['r1_decomp'] is False and cert['hierarchy']['parity_relation_3']['r2_decomp'] is False and cert['intermediate_obstructions']['ok']),
                    'k3': {'nesting_ok': cert['hierarchy']['k3_nesting_ok'], 'relations': cert['hierarchy']['k3_relations'], 'parity_relation': cert['hierarchy']['parity_relation_3']},
                    'parity_samples': cert['hierarchy']['parity_samples'],
                },
                'correlation_memory': {
                    'ok': bool(cert['memory']['ok'] and cert['diagonal_family']['ok'] and cert['profile_budget']['ok'] and cert['causal_parity_family']['ok']),
                    'replicated': cert['memory'],
                    'diagonal_family': cert['diagonal_family'],
                    'profile_budget': cert['profile_budget'],
                    'causal_parity_family': cert['causal_parity_family'],
                },
                'certificate_verifier': {
                    'ok': bool(rok and tam['all_rejected']),
                    'certificate_verifier_ok': bool(rok),
                    'tamper_tests': tam,
                },
            },
            'certificate': cert}
