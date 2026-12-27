#!/usr/bin/env python3
import argparse, csv, hashlib, json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[7]
LANE = ROOT / 'experiments/round26_round32/round33/round34/round35/round36/round37'
BASE = subprocess.check_output(['git', 'rev-parse', 'ddfcf32'], cwd=str(ROOT), text=True).strip()
ALLOWED = ('experiments/round26_round32/round33/round34/round35/round36/round37/',
           'notes/round26_round32_round33_round34_round35_round36_round37_',
           'proofs/lean_mathlib/round26_metadata/Round32/Round33/Round34/Round35/Round36/Round37/',
           'sources/round26/round32/round33/round34/round35/round36/round37/')
LEAN = 'proofs/lean_mathlib/round26_metadata/Round32/Round33/Round34/Round35/Round36/Round37/CausalArbitraryWidth.lean'
P = 'NecessaryOrganizationMathlib.Round37.BoundedConsistency.'
KEY = {
    P + 'genuine_restrictions_closed': ['Closed Viable k {a | Agrees f a ∧ size a ≤ k}'],
    P + 'genuine_survives_all_pruning': ['∀ n : Nat, a ∈ Iter Viable k n'],
    P + 'genuine_accepts_width': ['Accept Viable BaseOK k'],
    P + 'accept_two_implies_one': ['Accept Viable BaseOK 2', 'Accept Viable BaseOK 1'],
    P + 'accept_one_implies_zero': ['Accept0 BaseOK'],
    P + 'genuineReach_subset_compat': ['CompatReach nextR en allow0 allow1 X Y q0 s0 t0 alpha c'],
    P + 'genuine_lossless_viable': ['ConcreteViable nextR en allow0 allow1 X Y q0 s0 t0 alpha'],
    P + 'genuine_lossless_restrictions_closed': ['Closed (ConcreteViable nextR en allow0 allow1 X Y q0 s0 t0) k'],
    P + 'genuine_lossless_survives_all_pruning': ['Iter (ConcreteViable nextR en allow0 allow1 X Y q0 s0 t0) k n'],
    P + 'genuine_lossless_accepts_width': ['Accept (ConcreteViable nextR en allow0 allow1 X Y q0 s0 t0) BaseOK k'],
    P + 'accept_arbitrary_width_nesting': ['Accept Viable BaseOK k2', 'Accept Viable BaseOK k1'],
    P + 'accept_card_iff_exists_total_viable': ['Accept Viable BaseOK (Fintype.card D)', '∃ a : Partial D V, Total a ∧ Viable a'],
    P + 'total_viable_implies_genuine_lossless': ['ConcreteViable nextR en allow0 allow1 X Y q0 s0 t0 alpha', 'AllowedFull allow0 allow1 g0 g1', 'E q = boxAt X Y q'],
    P + 'full_width_accept_iff_exists_total_covering': ['Accept (ConcreteViableFull nextR en allow0 allow1 X Y q0 s0 t0) BaseOK', 'Total alpha ∧ AllowedPartial allow0 allow1 alpha'],
    P + 'full_width_accept_implies_genuine_lossless': ['Accept (ConcreteViableFull nextR en allow0 allow1 X Y q0 s0 t0) BaseOK', 'AllowedFull allow0 allow1 g0 g1'],
}
DOCS = ['notes/round26_round32_round33_round34_round35_round36_round37_manuscript.md',
        'notes/round26_round32_round33_round34_round35_round36_round37_report.md',
        'notes/round26_round32_round33_round34_round35_round36_round37_STATUS.md',
        'notes/round26_round32_round33_round34_round35_round36_round37_workers.md',
        'notes/round26_round32_round33_round34_round35_round36_round37_audit.md',
        'notes/round26_round32_round33_round34_round35_round36_round37_adversarial_worker.md',
        'notes/round26_round32_round33_round34_round35_round36_round37_adversarial_worker_final.md',
        'notes/round26_round32_round33_round34_round35_round36_round37_adversarial_worker_final2.md',
        'notes/round26_round32_round33_round34_round35_round36_round37_adversarial_worker_final3.md',
        'notes/round26_round32_round33_round34_round35_round36_round37_quick_gate.txt',
        'notes/round26_round32_round33_round34_round35_round36_round37_claims_union.tsv',
        'notes/round26_round32_round33_round34_round35_round36_round37_theorem_map.tsv',
        'sources/round26/round32/round33/round34/round35/round36/round37/source_validation.json',
        'experiments/round26_round32/round33/round34/round35/round36/round37/check_round26_round37.py',
        'experiments/round26_round32/round33/round34/round35/round36/round37/test_round37_contract.py']

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def strip(t):
    t = re.sub(r'/-.*?-/', '', t, flags=re.S)
    return re.sub(r'--[^\n]*', '', t)
def names(src):
    t = strip(src); ns = []; out = []
    for line in t.splitlines():
        line = line.strip()
        m = re.match(r'namespace\s+([A-Za-z0-9_.]+)', line)
        if m: ns.append(m.group(1)); continue
        m = re.match(r'end\s+([A-Za-z0-9_.]+)?', line)
        if m:
            if m.group(1) and ns and ns[-1] == m.group(1): ns.pop()
            elif not m.group(1) and ns: ns.pop()
            continue
        m = re.match(r'(?:@\[[^\]]*\]\s*)?(?:theorem|lemma)\s+([A-Za-z0-9_.\']+)', line)
        if m and not line.startswith('private '): out.append('.'.join(ns + [m.group(1)]))
    return out

def check():
    errs = []; det = {}
    mp = LANE / 'manifest.json'
    if not mp.exists(): return {'overall': 'FAIL', 'errors': ['manifest_missing'], 'details': {}}
    man = json.loads(mp.read_text())
    rp = LANE / 'data/results.json'; cp = LANE / 'data/certificate.json'; wp = LANE / 'data/worker_results.json'
    for name, path, key in [('results', rp, 'results_sha256'), ('certificate', cp, 'certificate_sha256'), ('worker', wp, 'worker_results_sha256')]:
        if not path.exists() or sha(path) != man.get(key): errs.append(name + '_hash')
    res = json.loads(rp.read_text()); summ = res.get('summary', {}); ch = res.get('checks', {})
    if summ.get('check_count') != 4 or summ.get('checks_passed') != 4 or summ.get('failed_checks') or len(ch) != 4: errs.append('lane_checks')
    if not all(v.get('ok') is True for v in ch.values()): errs.append('lane_ok_flags')
    if res.get('round') != 37 or res.get('prefix') != 'R37AWK' or res.get('lane') != 'round26_round32.round33.round34.round35.round36.round37': errs.append('lane_meta')
    cert = json.loads(cp.read_text())
    if cert.get('ok') is not True: errs.append('cert_ok')
    br = cert.get('baseline_reproduction', {})
    if br.get('layouts') != 1182 or br.get('width_survivors') != {'w0': 937, 'w1': 835, 'w2': 833} or br.get('mismatches') != []: errs.append('baseline')
    eight = cert.get('eight_serial', {})
    if eight.get('count') != 8 or len(eight.get('layouts', [])) != 8: errs.append('eight_count')
    if not eight.get('all_have_D14') or not eight.get('all_width2_pass_width3_pass_width4_reject') or eight.get('full_width_survivor_count') != 0: errs.append('eight_flags')
    if any(r.get('least_rejecting_width') != 4 or r.get('width_outcomes') != {'2': True, '3': True, '4': False} for r in eight.get('layouts', [])): errs.append('eight_widths')
    if any(len(r.get('preceding_survival_certificates', {}).get('width2', {}).get('final_surviving_assignments', [])) != 106 or len(r.get('preceding_survival_certificates', {}).get('width3', {}).get('final_surviving_assignments', [])) != 470 for r in eight.get('layouts', [])): errs.append('eight_survival_counts')
    if any(r.get('rejection_trace_width4', {}).get('rejection_certificate', {}).get('node_count') != 9 or r.get('rejection_trace_width4', {}).get('rejection_certificate', {}).get('max_depth') != 4 for r in eight.get('layouts', [])): errs.append('eight_tree_meta')
    fw = cert.get('full_width_lossless_survivors', {})
    if fw.get('count') != 825 or len(fw.get('layouts', [])) != 825 or fw.get('ok') is not True or fw.get('all_operative_lossless_verified') is not True: errs.append('full_width_witnesses')
    bs = cert.get('benchmark_sufficiency', {})
    if bs.get('width_survivors') != {'0': 937, '1': 835, '2': 833, '3': 833, '4': 825} or bs.get('least_benchmark_sufficient_width') != 4: errs.append('benchmark_sufficiency')
    if bs.get('no_full_width_survivor_among_eight') is not True or bs.get('all_eight_least_rejecting_width4') is not True: errs.append('benchmark_flags')
    ab = cert.get('absence_certificates', {})
    if ab.get('full_width_survivor_among_eight', {}).get('count') != 0 or ab.get('nonlossless_full_width_survivor_in_benchmark', {}).get('count') != 0: errs.append('absence')
    ia = cert.get('filtering_input_audit', {})
    if ia.get('forbidden_complete_search_tokens_absent') is not True or ia.get('forbidden_tokens_found') != []: errs.append('filter_audit')
    # source audit + verifier
    try:
        sys.path.insert(0, str(ROOT))
        from experiments.round26_round32.round33.round34.round35.round36.round37 import verifier, worker_harness
        if cert != res['synthesis_detail']['certificate']: errs.append('cert_results_mismatch')
        ok, info = verifier.verify_package(cert)
        if not ok: errs.append('verifier:' + ','.join(info.get('errors', [])))
        tam = verifier.verify_tamper_set(cert)
        if not (tam['all_rejected'] and tam['count'] == 27): errs.append('tamper')
        worker_calc = worker_harness.build_worker_results()
        if json.loads(json.dumps(worker_calc, sort_keys=True)) != json.loads(wp.read_text()): errs.append('worker_repro')
    except Exception as e:
        errs.append('verifier_error:' + str(e))
    src = (LANE / 'width_filter.py').read_text()
    for tok in ('complete_search_for', 'first_completion_search', 'layout_outcomes', 'ground_truth', 'R36_CERT'):
        if tok in src: errs.append('filtering_leakage:' + tok)
    # claims/sources
    rows = list(csv.DictReader((LANE / 'claims.tsv').open(encoding='utf-8'), delimiter='\t'))
    if len(rows) != 8 or man.get('claim_count') != 8 or sha(LANE / 'claims.tsv') != man.get('claim_sha256'): errs.append('claims_meta')
    if [r['id'] for r in rows] != [f'R37AWK-{i:02d}' for i in range(1, 9)]: errs.append('claims_ids')
    if any(r.get('owner') != 'round37-arbitrary-width' or r.get('round') != '37' or r.get('status') not in {'proved', 'qualified', 'refuted'} for r in rows): errs.append('claims_rows')
    union = ROOT / 'notes/round26_round32_round33_round34_round35_round36_round37_claims_union.tsv'
    if not union.exists() or union.read_bytes() != (LANE / 'claims.tsv').read_bytes(): errs.append('claims_union')
    sd = json.loads((ROOT / 'sources/round26/round32/round33/round34/round35/round36/round37/source_validation.json').read_text())
    if len(sd.get('records', [])) != 11 or len(sd.get('novelty_matrix', [])) != 12: errs.append('sources_meta')
    # Lean
    lp = ROOT / LEAN
    if not lp.exists(): errs.append('lean_missing')
    else:
        src = lp.read_text(); clean = strip(src)
        for tok in ['sorry', 'admit', 'native_decide', 'unsafe', 'axiom']:
            if re.search(r'\b' + tok + r'\b', clean): errs.append('forbidden:' + tok)
        ns = names(src); det['lean_theorems'] = len(ns)
        if len(ns) != 15: errs.append('lean_count:' + str(len(ns)))
        tm_rows = list(csv.DictReader((ROOT / 'notes/round26_round32_round33_round34_round35_round36_round37_theorem_map.tsv').open(encoding='utf-8'), delimiter='\t'))
        tm = set(r['theorem'] for r in tm_rows)
        if any(n not in tm for n in ns) or len(tm) != 15: errs.append('theorem_map')
        if set(KEY) != set(ns): errs.append('key_map')
        okc = 0; norm = lambda s: ' '.join(s.split()); src_norm = norm(clean)
        for n, toks in KEY.items():
            if all(norm(t) in src_norm for t in toks): okc += 1
            else: errs.append('lean_stmt_tokens:' + n)
        det['lean_statement_checks'] = okc
        if okc != 15: errs.append('lean_stmt_count')
        rb = subprocess.run(['lake', 'env', 'lean', str(lp)], cwd=str(ROOT / 'proofs/lean_mathlib'), capture_output=True, text=True)
        out = rb.stdout + rb.stderr
        if rb.returncode != 0 or 'error:' in out: errs.append('lean_compile')
        if 'sorryAx' in out: errs.append('sorryAx')
        for m in re.finditer(r"'([^']+)' depends on axioms:\s*\[(.*?)\]", out, flags=re.S):
            used = {x.strip() for x in m.group(2).split(',') if x.strip()}
            if used - {'propext', 'Classical.choice', 'Quot.sound'}: errs.append('bad_axioms')
    # docs/source hashes
    dh = man.get('docs_sha256', {})
    for d in DOCS:
        if not (ROOT / d).exists(): errs.append('doc_missing:' + d)
        elif d not in dh or sha(ROOT / d) != dh[d]: errs.append('doc_hash:' + d)
    for rel, want in man.get('source_sha256', {}).items():
        if not (ROOT / rel).exists() or sha(ROOT / rel) != want: errs.append('source_hash:' + rel)
    # additive preservation
    r = subprocess.run(['git', 'diff', '--name-status', BASE, '--'], cwd=str(ROOT), capture_output=True, text=True)
    unt = subprocess.run(['git', 'ls-files', '--others', '--exclude-standard'], cwd=str(ROOT), capture_output=True, text=True).stdout.splitlines()
    paths = []
    for line in r.stdout.splitlines():
        parts = line.split('\t')
        if len(parts) >= 2: paths.extend(parts[1:])
    for p in paths + unt:
        if '__pycache__' in p or p.endswith('.pyc'): continue
        if not any(p.startswith(a) for a in ALLOWED): errs.append('disallowed_path:' + p)
    root_claims = subprocess.run(['git', 'show', BASE + ':claims.tsv'], cwd=str(ROOT), capture_output=True).stdout
    if root_claims != (ROOT / 'claims.tsv').read_bytes(): errs.append('root_claims_changed')
    det.update({'claims': 8, 'sources': 11, 'novelty_rows': 12, 'layouts': 1182, 'eight': 8,
                'full_width_lossless': 825, 'least_sufficient_width': 4,
                'diff_paths': len([p for p in paths if '__pycache__' not in p]),
                'untracked_paths': len([p for p in unt if '__pycache__' not in p])})
    return {'overall': 'PASS' if not errs else 'FAIL', 'errors': errs, 'details': det}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--json', action='store_true'); a = ap.parse_args()
    d = check(); print(json.dumps(d, indent=2, sort_keys=True) if a.json else d)
    raise SystemExit(0 if d['overall'] == 'PASS' else 1)
