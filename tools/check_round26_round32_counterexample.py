#!/usr/bin/env python3
"""Standalone verifier for the certified Round-32 k=2 factorization counterexample.

Reconstructs the residual quotient from raw specification fields, independently
checks the supplied realizing network and rho on all 9*7 config/action pairs,
recomputes marginal minima/options/GC/joint feasibility through the preserved
Round-30/Round-31 independent primitives, and checks the fixed Round-32 diagnostic.
"""
from __future__ import annotations
import hashlib, json, sys
from itertools import product
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.round26_round28.core import spec_from_model, Signature, LocalChoice, Network, network_to_json
from experiments.round26_round29.core import from_availability_spec
from experiments.round26_round30 import verifier as v30
from experiments.round26_round31 import core as c31
from experiments.round26_round31 import verifier as v31
from experiments.round26_round32 import core as c32
from experiments.round26_round32.counterexample import verify_direct

PARTS = [[0,1]] * 7
MASKS = [126,62,62,94,94,30,31]
OUTPUTS = [[1,1],[0,1],[0,1],[1,0],[1,0],[0,0],[0,0]]
STEP = [[0,1,2,3,4,0,0],[1,1,1,5,6,0,1],[2,2,2,5,5,2,2],[3,5,5,3,3,3,3],[4,6,5,4,4,4,0],[5,5,5,5,5,5,5],[6,6,6,6,6,6,6]]
LOCAL_OUTPUTS = [[1,0,0],[1,0,0]]
LOCAL_TABLES = [
 [[-1,-1,2],[2,1,2],[1,1,2],[0,1,2],[0,1,2],[0,1,0],[0,-1,-1]],
 [[-1,-1,2],[0,1,2],[0,1,2],[1,1,2],[2,1,2],[0,-1,-1],[0,1,0]],
]
RHO = [[0,3,4],[2,5,5],[1,5,6]]
EXPECTED_OPTIONS = [[[25,36,98],[25,98,100]], [[7,40,112],[7,104,112]]]

def check():
    errs=[]
    parts=tuple(frozenset(p) for p in PARTS)
    S=spec_from_model(7,7,0,STEP,[(tuple(OUTPUTS[q]),MASKS[q]) for q in range(7)])
    RS=from_availability_spec(2,parts,S)
    # direct 63 config/action replay from raw fields
    if RS.R!=7 or RS.A!=7 or RS.q0!=0 or RS.k!=2: errs.append('dimension_mismatch')
    # network direct tables (raw -1 -> 9 in counterexample module)
    sig=Signature(2,(0,)*7,parts)
    # LocalChoice uses -1 for locally disabled; keep raw tables preserved
    t0=tuple(tuple(row) for row in LOCAL_TABLES[0])
    t1=tuple(tuple(row) for row in LOCAL_TABLES[1])
    N=Network(sig,(LocalChoice(3,tuple(LOCAL_OUTPUTS[0]),t0),LocalChoice(3,tuple(LOCAL_OUTPUTS[1]),t1)))
    # all 9 local pairs reached
    seen,_=N.reachable()
    if len(seen)!=9: errs.append('reachable_count_mismatch')
    # replay each of 9 pairs x 7 actions against rho and residual spec
    q_of={}
    for i,j in product(range(3),repeat=2):
        r=RHO[i][j]
        q_of[(i,j)]=r
        if list(RS.outputs[r]) != [LOCAL_OUTPUTS[0][i],LOCAL_OUTPUTS[1][j]]:
            errs.append(f'output_mismatch:{i},{j}')
        for a in range(7):
            i2=t0[a][i] if a < len(t0) else -1
            j2=t1[a][j] if a < len(t1) else -1
            enabled=(i2>=0 and j2>=0)
            if enabled != bool(RS.en(r,a)):
                errs.append(f'mask_mismatch:{i},{j},{a}')
            ni,nj=(i2,j2) if enabled else (i,j)
            if RHO[ni][nj] != RS.step[r][a]:
                errs.append(f'step_mismatch:{i},{j},{a}')
    # independent solver primitives
    vr=v30.residual_from_spec(S,parts)
    m,opts=v31.independent_marginal_minima(vr)
    opt_masks=[[list(o[1]) for o in op] for op in opts] if opts else None
    if opt_masks != EXPECTED_OPTIONS: errs.append('option_masks_mismatch')
    if m != [3,3]: errs.append('marginal_minima_mismatch')
    pair_count=len(opts[0])*len(opts[1])
    gc=sum(1 for _,F0 in opts[0] for _,F1 in opts[1] if v31.independent_gc(vr,F0,F1))
    jf,jinfo=v30.independent_joint_feasible(vr,(3,3),distinct_only=True)
    oknet, netinfo=v30.verify_network_realization(vr,network_to_json(N),expected_profile=[3,3])
    diag=c32.factorization_diagnostics(RS)
    direct=verify_direct(); okdirect=direct.get('ok', False)
    if pair_count!=4 or gc!=0 or not jf or not oknet or not okdirect: errs.append('solver_verification_mismatch')
    if diag.get('order_ok') is not False or diag.get('factorization_ok') is not False or diag.get('reason')!='joint_feasible_without_gc_family':
        errs.append('diagnostic_fix_mismatch')
    # all 9 reachable and compatible intersections: report joint diagnostics
    return {
        'ok': not errs, 'errors': errs,
        'spec_sha256': hashlib.sha256(json.dumps({'parts':PARTS,'masks':MASKS,'outputs':OUTPUTS,'step':STEP},sort_keys=True,separators=(',',':')).encode()).hexdigest(),
        'R':RS.R,'A':RS.A,'k':RS.k,'q0':RS.q0,
        'marginal_minima':m,'marginal_option_counts':[len(o) for o in opts],
        'marginal_option_masks':opt_masks,
        'pair_count':pair_count,'gc_pairs':gc,'joint_feasible':bool(jf),
        'order_ok':diag.get('order_ok'),'factorization_ok':diag.get('factorization_ok'),
        'reason':diag.get('reason'),'reachable_configs':len(seen),
        'compatible_pairs':diag.get('compatible_pairs'),
        'reachable_pairs':diag.get('reachable_pairs'),
        'unreachable_compatible_pairs':diag.get('unreachable_compatible_pairs'),
        'non_singleton_intersections':diag.get('non_singleton_intersections'),
        'supports':netinfo.get('supports'),
        'rho':RHO,
        'network_verifier_ok':bool(oknet),
        'direct_verifier_ok':bool(okdirect),
    }

if __name__=='__main__':
    out=check()
    p=Path('experiments/round26_round32/data/counterexample_certificate.json')
    p.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print(json.dumps(out,indent=2,sort_keys=True))
    raise SystemExit(0 if out['ok'] else 1)
