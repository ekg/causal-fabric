#!/usr/bin/env python3
import argparse, csv, hashlib, json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[6]
LANE = ROOT / 'experiments/round26_round32/round33/round34/round35/round36'
BASE = subprocess.check_output(['git', 'rev-parse', '5805795'], cwd=str(ROOT), text=True).strip()
ALLOWED = ('experiments/round26_round32/round33/round34/round35/round36/',
           'notes/round26_round32_round33_round34_round35_round36_',
           'proofs/lean_mathlib/round26_metadata/Round32/Round33/Round34/Round35/Round36/',
           'sources/round26/round32/round33/round34/round35/round36/')
LEAN = 'proofs/lean_mathlib/round26_metadata/Round32/Round33/Round34/Round35/Round36/CausalBoundedConsistency.lean'
P = 'NecessaryOrganizationMathlib.Round36.BoundedConsistency.'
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
}
DOCS = ['notes/round26_round32_round33_round34_round35_round36_manuscript.md',
        'notes/round26_round32_round33_round34_round35_round36_report.md',
        'notes/round26_round32_round33_round34_round35_round36_STATUS.md',
        'notes/round26_round32_round33_round34_round35_round36_workers.md',
        'notes/round26_round32_round33_round34_round35_round36_audit.md',
        'notes/round26_round32_round33_round34_round35_round36_adversarial_worker.md',
        'notes/round26_round32_round33_round34_round35_round36_adversarial_worker_final.md',
        'notes/round26_round32_round33_round34_round35_round36_adversarial_worker_final2.md',
        'notes/round26_round32_round33_round34_round35_round36_quick_gate.txt',
        'notes/round26_round32_round33_round34_round35_round36_claims_union.tsv',
        'notes/round26_round32_round33_round34_round35_round36_theorem_map.tsv',
        'sources/round26/round32/round33/round34/round35/round36/source_validation.json',
        'experiments/round26_round32/round33/round34/round35/round36/check_round26_round36.py',
        'experiments/round26_round32/round33/round34/round35/round36/test_round36_contract.py']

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
    if res.get('round') != 36 or res.get('prefix') != 'R36BND' or res.get('lane') != 'round26_round32.round33.round34.round35.round36': errs.append('lane_meta')
    cert = json.loads(cp.read_text())
    if cert.get('ok') is not True: errs.append('cert_ok')
    wc = cert.get('width_counts', {})
    exp_wc = {'w0_survivors': 937, 'w1_survivors': 835, 'w2_survivors': 833,
              'lossless_total': 825, 'lossless_w2_survivors': 825,
              'w1_improvement_over_w0': 102, 'w2_improvement_over_w1': 2,
              'w2_improvement_over_w0': 104, 'unrestricted_only_total': 36,
              'unrestricted_only_w2_survivors': 8, 'operational_impossible_total': 321,
              'operational_impossible_w2_survivors': 0}
    if wc != exp_wc: errs.append('width_counts')
    if cert.get('layout_count') != 1182 or len(cert.get('layout_outcomes', [])) != 1182: errs.append('layout_count')
    pc = cert.get('pruning_by_ground_truth_class', {})
    exp_cum = {'operational_impossible': [76, 0, 0], 'unrestricted_only': [36, 10, 8], 'lossless': [825, 825, 825]}
    for c, vals in exp_cum.items():
        row = pc.get('cumulative', {}).get(c, {})
        if [row.get('w0_survivors'), row.get('w1_survivors'), row.get('w2_survivors')] != vals:
            errs.append('pruning_cum:' + c)
    conv = cert.get('convergence_statistics', {})
    if conv.get('w1', {}).get('histogram_elimination_rounds') != {'0': 853, '2': 84}: errs.append('conv_w1_hist')
    if conv.get('w2', {}).get('histogram_elimination_rounds') != {'0': 760, '2': 175, '4': 2}: errs.append('conv_w2_hist')
    if [conv.get('w1', {}).get('max_elimination_rounds'), conv.get('w1', {}).get('max_fixed_point_checks'),
        conv.get('w2', {}).get('max_elimination_rounds'), conv.get('w2', {}).get('max_fixed_point_checks')] != [2, 3, 4, 5]:
        errs.append('conv_max')
    ab = cert.get('absence_certificates', {})
    if ab.get('lossless_pruned_by_width1', {}).get('count') != 0 or ab.get('lossless_pruned_by_width2', {}).get('count') != 0:
        errs.append('absence_lossless')
    if ab.get('operational_impossible_surviving_width2', {}).get('count') != 0: errs.append('absence_impossible')
    if ab.get('width2_survivor_failure_classes', {}).get('unrestricted_only') != 8: errs.append('remaining_unres')
    sep = cert.get('separations', {})
    exp_sep = {'w1_strict_improvement': (102, 25), 'w2_strict_improvement': (2, 57),
               'w2_strict_improvement_over_w0': (104, 25),
               'remaining_failure_width2_unrestricted_only': (8, 47)}
    for k, (cnt, si) in exp_sep.items():
        s = sep.get(k, {}); ex = s if 'spec_index' in s else (s.get('example') or {})
        if s.get('qualifying_count') != cnt or ex.get('spec_index') != si or ex.get('minimal_under_ordering') is not True:
            errs.append('sep:' + k)
    # independent verifier + tamper
    try:
        sys.path.insert(0, str(ROOT))
        from experiments.round26_round32.round33.round34.round35.round36 import verifier
        if cert != res['synthesis_detail']['certificate']: errs.append('cert_results_mismatch')
        ok, info = verifier.verify_package(cert)
        if not ok: errs.append('verifier:' + ','.join(info.get('errors', [])))
        tam = verifier.verify_tamper_set(cert)
        if not (tam['all_rejected'] and tam['count'] == 20): errs.append('tamper')
    except Exception as e:
        errs.append('verifier_error:' + str(e))
    # filtering source audit
    src = (LANE / 'decision_filter.py').read_text()
    for tok in ('complete_search_for', 'first_completion_search', 'layout_outcomes', 'ground_truth', 'R35_CERT'):
        if tok in src: errs.append('filtering_leakage:' + tok)
    # claims/sources
    rows = list(csv.DictReader((LANE / 'claims.tsv').open(encoding='utf-8'), delimiter='\t'))
    if len(rows) != 8 or man.get('claim_count') != 8 or sha(LANE / 'claims.tsv') != man.get('claim_sha256'): errs.append('claims_meta')
    if [r['id'] for r in rows] != [f'R36BND-{i:02d}' for i in range(1, 9)]: errs.append('claims_ids')
    if any(r.get('owner') != 'round36-bounded-consistency' or r.get('round') != '36' or r.get('status') not in {'proved', 'qualified', 'refuted'} for r in rows): errs.append('claims_rows')
    union = ROOT / 'notes/round26_round32_round33_round34_round35_round36_claims_union.tsv'
    if not union.exists() or union.read_bytes() != (LANE / 'claims.tsv').read_bytes(): errs.append('claims_union')
    sd = json.loads((ROOT / 'sources/round26/round32/round33/round34/round35/round36/source_validation.json').read_text())
    if len(sd.get('records', [])) != 11 or len(sd.get('novelty_matrix', [])) != 12: errs.append('sources_meta')
    # Lean
    lp = ROOT / LEAN
    if not lp.exists(): errs.append('lean_missing')
    else:
        src = lp.read_text(); clean = strip(src)
        for tok in ['sorry', 'admit', 'native_decide', 'unsafe', 'axiom']:
            if re.search(r'\b' + tok + r'\b', clean): errs.append('forbidden:' + tok)
        ns = names(src); det['lean_theorems'] = len(ns)
        if len(ns) != 10: errs.append('lean_count:' + str(len(ns)))
        tm_rows = list(csv.DictReader((ROOT / 'notes/round26_round32_round33_round34_round35_round36_theorem_map.tsv').open(encoding='utf-8'), delimiter='\t'))
        tm = set(r['theorem'] for r in tm_rows)
        if any(n not in tm for n in ns) or len(tm) != 10: errs.append('theorem_map')
        if set(KEY) != set(ns): errs.append('key_map')
        okc = 0; norm = lambda s: ' '.join(s.split()); src_norm = norm(clean)
        for n, toks in KEY.items():
            if all(norm(t) in src_norm for t in toks): okc += 1
            else: errs.append('lean_stmt_tokens:' + n)
        det['lean_statement_checks'] = okc
        if okc != 10: errs.append('lean_stmt_count')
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
        if len(parts) >= 2: paths.append(parts[-1])
    for p in paths + unt:
        if '__pycache__' in p or p.endswith('.pyc'): continue
        if not any(p.startswith(a) for a in ALLOWED): errs.append('disallowed_path:' + p)
    root_claims = subprocess.run(['git', 'show', BASE + ':claims.tsv'], cwd=str(ROOT), capture_output=True).stdout
    if root_claims != (ROOT / 'claims.tsv').read_bytes(): errs.append('root_claims_changed')
    det.update({'claims': 8, 'sources': 11, 'novelty_rows': 12, 'layouts': 1182,
                'diff_paths': len([p for p in paths if '__pycache__' not in p]),
                'untracked_paths': len([p for p in unt if '__pycache__' not in p])})
    return {'overall': 'PASS' if not errs else 'FAIL', 'errors': errs, 'details': det}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--json', action='store_true'); a = ap.parse_args()
    d = check(); print(json.dumps(d, indent=2, sort_keys=True) if a.json else d)
    raise SystemExit(0 if d['overall'] == 'PASS' else 1)
