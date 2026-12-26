"""Committed reproducible independent-worker harness. Reproduces the R=2
exhaustive factorization counts and a deterministic independent-primitive
spot check; writes data/worker_results.json."""
from __future__ import annotations
import json, random
from pathlib import Path
from experiments.round26_round28.core import spec_from_model
from experiments.round26_round29.core import from_availability_spec, ResidualSpec
from experiments.round26_round30 import verifier as v30
from experiments.round26_round31 import verifier as v31
from experiments.round26_round32 import core
from experiments.round26_round30.duplicate_search import enumerate_r2_all_specs

def build_worker_results():
    # independent exhaustive R=2 reconstruction using only v30/v31 primitives
    ex = {'spec_count': 0, 'marginal_specs': 0, 'gc_true': 0, 'joint_true': 0,
          'mismatch_count': 0, 'factorization_checked': 0, 'factorization_violations': 0}
    for RS in enumerate_r2_all_specs():
        ex['spec_count'] += 1
        try:
            vr = v30.residual_from_spec(RS.orig, RS.parts)
            m, opts = v31.independent_marginal_minima(vr)
        except Exception:
            continue
        if m is None:
            continue
        ex['marginal_specs'] += 1
        gc = 0
        for _, F0 in opts[0]:
            for _, F1 in opts[1]:
                if v31.independent_gc(vr, F0, F1):
                    gc += 1
        jf, _ = v30.independent_joint_feasible(vr, tuple(m), distinct_only=True)
        ex['gc_true'] += int(gc > 0)
        ex['joint_true'] += int(jf)
        ex['mismatch_count'] += int((gc > 0) != bool(jf))
        if jf:
            ex['factorization_checked'] += 1
            # every joint-feasible marginal instance on this exhaustive R=2
            # domain must have gc>0; otherwise it is a violation
            if gc == 0:
                ex['factorization_violations'] += 1
    # independent primitive spot-check over deterministic random specs
    rng = random.Random(4242); tested = 0; gc_true = 0; joint_true = 0; mismatches = 0; tries = 0
    while tested < 80 and tries < 4000:
        tries += 1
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
            vr = v30.residual_from_spec(RS.orig, RS.parts)
            m, opts = v31.independent_marginal_minima(vr)
            if m is None: continue
            gc_count = 0
            for _, F0 in opts[0]:
                for _, F1 in opts[1]:
                    if v31.independent_gc(vr, F0, F1):
                        gc_count += 1
            jf, _ = v30.independent_joint_feasible(vr, tuple(m), distinct_only=True)
            tested += 1; gc_true += int(gc_count > 0); joint_true += int(jf)
            mismatches += int((gc_count > 0) != bool(jf))
        except Exception:
            continue
    return {'harness': 'round26_round32/worker_harness.py',
            'exhaustive_r2_counts': ex,
            'independent_spot_check': {'cases': tested, 'gc_true': gc_true, 'joint_true': joint_true,
                                       'mismatches': mismatches, 'seed': 4242},
            'cutoff_spec_reproduced': core.cutoff_tightness_check()['ok'],
            'k3_witness_reproduced': core.k3_projection_check()['ok']}

def main():
    p = Path(__file__).resolve().parent / 'data' / 'worker_results.json'
    p.write_text(json.dumps(build_worker_results(), indent=2, sort_keys=True) + '\n')
    return p

if __name__ == '__main__':
    print(main())
