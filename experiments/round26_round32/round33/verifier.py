"""Independent verifier for Round-33 projection-loss certificates."""
from __future__ import annotations
from itertools import product, combinations
from fractions import Fraction
from experiments.round26_round32.round33.core import (
    round32_counterexample_instance, parity_instance, diagonal_instance,
    replicated_network, relation_from_network_verify, box_closure, r_closure,
    analyze_fiber, analyze_instance, exhaustive_bipartite_checks,
    exhaustive_k3_hierarchy, parity_hierarchy_samples, invariant_checks,
    diagonal_family_check, memory_examples,
)

def _independent_closure(E, sizes, r):
    E = {tuple(s) for s in E}
    inds = list(combinations(range(len(sizes)), r))
    p = {I: {tuple(s[i] for i in I) for s in E} for I in inds}
    out = set()
    for s in product(*[range(n) for n in sizes]):
        if all(tuple(s[i] for i in I) in p[I] for I in inds):
            out.add(s)
    return out

def verify_counterexample(cert):
    if cert.get('loss_count') != 1: return False, {'error':'loss_count_mismatch'}
    if cert.get('lossless') is not False: return False, {'error':'lossless_flag_mismatch'}
    if cert.get('worst_loss') != 1: return False, {'error':'worst_loss_mismatch'}
    # independent recomputation from the raw relation
    sizes = tuple(cert['sizes'])
    fibers = {int(q): {tuple(x) for x in E} for q, E in cert['fibers'].items()}
    total = 0; worst = 0; corners = []
    for q, E in fibers.items():
        box = _independent_closure(E, sizes, 1)
        loss = box - E
        total += len(loss); worst = max(worst, len(loss))
        if len(sizes) == 2:
            for a, b in sorted(loss):
                bs = [t[1] for t in sorted(E) if t[0] == a]
                as_ = [t[0] for t in sorted(E) if t[1] == b]
                corners.extend([a, b, bs[0] if bs else None, as_[0] if as_ else None])
    if total != 1 or worst != 1: return False, {'error':'recomputed_loss_mismatch'}
    if cert.get('corner_witness') is None: return False, {'error':'corner_missing'}
    if cert.get('minimal_star_size') != 2: return False, {'error':'minimal_star_size_mismatch'}
    # box criterion on the unique loss fiber: missing (2,2), witnesses (2,1)/(1,2)
    c = cert['corner_witness']
    if c.get('q') != '5' or c.get('missing') != [2, 2] or sorted([c.get('edge_left'), c.get('edge_right')]) != [[1,2],[2,1]]:
        return False, {'error':'corner_witness_mismatch'}
    return True, {'total_loss': total, 'worst_loss': worst}

def verify_package(pkg):
    errs = []
    ce = pkg.get('counterexample', {})
    ok, info = verify_counterexample(ce)
    if not ok: errs.append('counterexample:' + info.get('error','bad'))
    # compare raw counterexample fibers with Round32 RHO independently
    from experiments.round26_round32.counterexample import RHO
    exp = {str(q): [] for q in range(7)}
    for i,j in product(range(3),repeat=2): exp[str(RHO[i][j])].append([i,j])
    if {q:[list(x) for x in sorted(map(tuple,E))] for q,E in ce.get('fibers',{}).items()} != {q:sorted(E) for q,E in exp.items()}:
        errs.append('counterexample_fibers_vs_rho_mismatch')
    # hierarchy certificates
    h = pkg.get('hierarchy', {})
    if h.get('k3_nesting_ok') is not True or h.get('k3_relations') != 256: errs.append('k3_hierarchy_meta')
    p = h.get('parity_relation_3', {})
    if p.get('E_size') != 4 or p.get('J1_size') != 8 or p.get('J2_size') != 8 or p.get('J1_loss') != 4 or p.get('J2_loss') != 4 or p.get('r1_decomp') is not False or p.get('r2_decomp') is not False:
        errs.append('parity3_certificate')
    # recompute parity samples independently for k=2..5 small
    for row in h.get('parity_samples', []):
        k = row['k']
        if k > 6: continue
        E = {s for s in product(range(2), repeat=k) if sum(s) % 2 == 0}
        for r, lev in row['levels'].items():
            J = _independent_closure(E, (2,)*k, int(r))
            loss = len(J - E)
            if loss != lev['loss_count'] or (loss == 0) != lev['decomposable']:
                errs.append(f'parity_sample_mismatch:{k}:{r}')
                break
    # exhaustive bipartite check
    b = pkg.get('bipartite_exhaustive', {})
    if b.get('ok') is not True or not b.get('rows'): errs.append('bipartite_exhaustive')
    # diagnostics / invariants independence
    if pkg.get('invariants', {}).get('ok') is not True: errs.append('invariant_check')
    if pkg.get('memory', {}).get('ok') is not True: errs.append('memory_check')
    if pkg.get('diagonal_family', {}).get('ok') is not True: errs.append('diagonal_family')
    # cost-separation / budget / parity / obstruction checks
    mem = pkg.get('memory', {})
    delta = mem.get('cost_accounting', {}).get('delta_replicated_minus_correlated', {})
    if delta.get('state_count') != 8 or delta.get('state_bits') != 2 or delta.get('table_entries') != 56 or delta.get('table_bits') != 210 or delta.get('output_bits_per_step') != 0 or delta.get('external_interface_bits_per_step') != 0 or delta.get('synchronization_clock_bits') != 0:
        errs.append('cost_accounting_mismatch')
    pb = pkg.get('profile_budget', {})
    if not (pb.get('ok') is True and pb.get('correlation_forced_by_this_profile_budget') is True and len(pb.get('feasible', [])) == 1 and pb['feasible'][0].get('profile') == [3, 3] and pb['feasible'][0].get('lossless_layout_count') == 0):
        errs.append('profile_budget_mismatch')
    io = pkg.get('intermediate_obstructions', {})
    if io.get('ok') is not True or len(io.get('rows', [])) < 5: errs.append('intermediate_obstructions_missing')
    cp = pkg.get('causal_parity_family', {})
    if cp.get('ok') is not True or len(cp.get('rows', [])) != 3: errs.append('causal_parity_family_missing')
    return not errs, {'errors': errs}

def verify_tamper_set(pkg):
    import copy
    tests = []
    def m(rel, key):
        tests.append((rel, key))
    for key, val in [
        ('counterexample.loss_count', 0), ('counterexample.lossless', True),
        ('counterexample.worst_loss', 0), ('counterexample.corner_witness', {'q':'5','missing':[0,0],'edge_left':[0,0],'edge_right':[0,0]}),
        ('hierarchy.k3_nesting_ok', False), ('hierarchy.parity_relation_3.E_size', 0),
        ('hierarchy.parity_relation_3.J2_size', 4), ('hierarchy.parity_relation_3.J1_loss', 0),
        ('invariants.ok', False), ('memory.ok', False), ('diagonal_family.ok', False),
        ('bipartite_exhaustive.ok', False),
    ]:
        bad = copy.deepcopy(pkg)
        cur = bad
        parts = key.split('.')
        for part in parts[:-1]: cur = cur[part]
        cur[parts[-1]] = val
        ok, _ = verify_package(bad)
        tests.append({'field': key, 'rejected': bool(not ok)})
    # corrupt a parity sample row (k=6 is independently recomputed after cutoff change)
    bad = copy.deepcopy(pkg)
    bad['hierarchy']['parity_samples'][-1]['levels']['1']['loss_count'] = 0
    ok, _ = verify_package(bad)
    tests.append({'field': 'hierarchy.parity_samples', 'rejected': bool(not ok)})
    bad = copy.deepcopy(pkg); bad['memory']['cost_accounting']['delta_replicated_minus_correlated']['table_bits'] = 0
    ok, _ = verify_package(bad); tests.append({'field': 'memory.cost_accounting.table_bits', 'rejected': bool(not ok)})
    bad = copy.deepcopy(pkg); bad['profile_budget']['correlation_forced_by_this_profile_budget'] = False
    ok, _ = verify_package(bad); tests.append({'field': 'profile_budget.forced', 'rejected': bool(not ok)})
    bad = copy.deepcopy(pkg); bad['causal_parity_family']['ok'] = False
    ok, _ = verify_package(bad); tests.append({'field': 'causal_parity_family.ok', 'rejected': bool(not ok)})
    return {'all_rejected': all(t['rejected'] for t in tests), 'tests': tests,
            'count': len(tests)}
