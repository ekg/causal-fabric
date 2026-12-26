#!/usr/bin/env python3
import argparse, csv, hashlib, json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
LANE = ROOT / 'experiments/round26_round32/round33/round34/round35'
BASE = subprocess.check_output(['git', 'rev-parse', '99ff65a'], cwd=str(ROOT), text=True).strip()
ALLOWED = ('experiments/round26_round32/round33/round34/round35/',
           'notes/round26_round32_round33_round34_round35_',
           'proofs/lean_mathlib/round26_metadata/Round32/Round33/Round34/Round35/',
           'sources/round26/round32/round33/round34/round35/')
LEAN = 'proofs/lean_mathlib/round26_metadata/Round32/Round33/Round34/Round35/CausalTransitionFilter.lean'
P = 'NecessaryOrganizationMathlib.Round35.TransitionFilter.'
KEY = {
    P + 'genuineReach_subset_overapprox': ['OverReach nextR en allow0 allow1 X Y q0 s0 t0 c'],
    P + 'overapprox_cell_is_genuine_of_lossless': ['E q = boxAt X Y q'],
    P + 'lossless_implies_transition_filter': ['EnabledTargetsExist nextR en allow0 allow1 X Y q0 s0 t0',
                                               'SupportCoverage nextR en allow0 allow1 X Y q0 s0 t0'],
}
DOCS = ['notes/round26_round32_round33_round34_round35_manuscript.md',
        'notes/round26_round32_round33_round34_round35_report.md',
        'notes/round26_round32_round33_round34_round35_STATUS.md',
        'notes/round26_round32_round33_round34_round35_workers.md',
        'notes/round26_round32_round33_round34_round35_audit.md',
        'notes/round26_round32_round33_round34_round35_adversarial_worker.md',
        'notes/round26_round32_round33_round34_round35_adversarial_worker_final.md',
        'notes/round26_round32_round33_round34_round35_quick_gate.txt',
        'notes/round26_round32_round33_round34_round35_claims_union.tsv',
        'notes/round26_round32_round33_round34_round35_theorem_map.tsv',
        'sources/round26/round32/round33/round34/round35/source_validation.json',
        'experiments/round26_round32/round33/round34/round35/check_round26_round35.py',
        'experiments/round26_round32/round33/round34/round35/test_round35_contract.py']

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
    if res.get('round') != 35 or res.get('prefix') != 'R35TRN' or res.get('lane') != 'round26_round32.round33.round34.round35': errs.append('lane_meta')
    cert = json.loads(cp.read_text())
    if cert.get('ok') is not True: errs.append('cert_ok')
    fam = cert.get('family', {})
    for k, v in [('raw_assignments', 243), ('raw_reachable_valid', 150), ('raw_kept_before_dedup', 150),
                 ('retained_specs', 150), ('unique_canonical_specs', 150), ('duplicates', 0),
                 ('reindexed_specs', 75), ('no_symmetry_reduction', True), ('base_in_family', True)]:
        if fam.get(k) != v: errs.append('family:' + k)
    if len(cert.get('specs', [])) != 150: errs.append('specs_len')
    lt = cert.get('layout_totals', {})
    if [lt.get('layouts'), lt.get('static_pass'), lt.get('refined_pass'), lt.get('unrestricted_pass'), lt.get('lossless_pass')] != [1182, 1182, 937, 861, 825]: errs.append('layout_totals')
    if len(cert.get('layout_outcomes', [])) != 1182: errs.append('layout_rows')
    if len(cert.get('budget_rows_by_spec', [])) != 150 or any(len(r.get('budget_rows', [])) != 9 for r in cert.get('budget_rows_by_spec', [])): errs.append('budget_rows')
    sep = cert.get('separations', {})
    exp_sep = {'static_pass_operational_impossible': (321, 12, [2, 3]),
               'static_pass_refined_fail': (245, 12, [2, 3]),
               'refined_pass_operational_impossible': (76, 25, [2, 3]),
               'unrestricted_realizable_but_lossless_impossible': (36, 17, [3, 3])}
    for k, (cnt, si, prof) in exp_sep.items():
        s = sep.get(k, {}); ex = s.get('example') or {}
        if s.get('count') != cnt or not ex or ex.get('spec_index') != si or ex.get('profile') != prof or ex.get('minimal_under_ordering') is not True:
            errs.append('sep:' + k)
    ab = cert.get('absence_certificates', {})
    if ab.get('budget_static_without_lossless_at_any_permitted_profile', {}).get('count') != 0: errs.append('ab_budget')
    if ab.get('refined_false_unrestricted_true', {}).get('count') != 0: errs.append('ab_ref_unres')
    reg = cert.get('regression_replay', {})
    if not (reg.get('ok') is True and reg['first_completion']['reachable_configs'] == 5
            and reg['first_completion']['loss_count'] == 1
            and reg['complete_lossless']['reachable_configs'] == 6
            and reg['complete_lossless']['branches'] == 28): errs.append('regression')
    # independent verifier/tamper/bindings
    try:
        sys.path.insert(0, str(ROOT))
        from experiments.round26_round32.round33.round34.round35 import verifier
        if cert != res['synthesis_detail']['certificate']: errs.append('cert_results_mismatch')
        ok, info = verifier.verify_package(cert)
        if not ok: errs.append('verifier:' + ','.join(info.get('errors', [])))
        tam = verifier.verify_tamper_set(cert)
        if not (tam['all_rejected'] and tam['count'] == 17): errs.append('tamper')
        okb, infob = verifier.verify_round34_layer()
        if not (okb and infob['tamper']['all_rejected'] and infob['tamper']['count'] == 10): errs.append('round34_bindings')
    except Exception as e:
        errs.append('verifier_error:' + str(e))
    # claims/sources
    rows = list(csv.DictReader((LANE / 'claims.tsv').open(encoding='utf-8'), delimiter='\t'))
    if len(rows) != 8 or man.get('claim_count') != 8 or sha(LANE / 'claims.tsv') != man.get('claim_sha256'): errs.append('claims_meta')
    if [r['id'] for r in rows] != [f'R35TRN-{i:02d}' for i in range(1, 9)]: errs.append('claims_ids')
    if any(r.get('owner') != 'round35-transition-filter' or r.get('round') != '35' or r.get('status') not in {'proved', 'qualified', 'refuted'} for r in rows): errs.append('claims_rows')
    union = ROOT / 'notes/round26_round32_round33_round34_round35_claims_union.tsv'
    if not union.exists() or union.read_bytes() != (LANE / 'claims.tsv').read_bytes(): errs.append('claims_union')
    sd = json.loads((ROOT / 'sources/round26/round32/round33/round34/round35/source_validation.json').read_text())
    if len(sd.get('records', [])) != 11 or len(sd.get('novelty_matrix', [])) != 11: errs.append('sources_meta')
    # Lean
    lp = ROOT / LEAN
    if not lp.exists(): errs.append('lean_missing')
    else:
        src = lp.read_text(); clean = strip(src)
        for tok in ['sorry', 'admit', 'native_decide', 'unsafe', 'axiom']:
            if re.search(r'\b' + tok + r'\b', clean): errs.append('forbidden:' + tok)
        ns = names(src); det['lean_theorems'] = len(ns)
        if len(ns) != 3: errs.append('lean_count:' + str(len(ns)))
        tm_rows = list(csv.DictReader((ROOT / 'notes/round26_round32_round33_round34_round35_theorem_map.tsv').open(encoding='utf-8'), delimiter='\t'))
        tm = set(r['theorem'] for r in tm_rows)
        if any(n not in tm for n in ns) or len(tm) != 3: errs.append('theorem_map')
        if set(KEY) != set(ns): errs.append('key_map')
        okc = 0; norm = lambda s: ' '.join(s.split()); src_norm = norm(clean)
        for n, toks in KEY.items():
            if all(norm(t) in src_norm for t in toks): okc += 1
            else: errs.append('lean_stmt_tokens:' + n)
        det['lean_statement_checks'] = okc
        if okc != 3: errs.append('lean_stmt_count')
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
    det.update({'claims': 8, 'sources': 11, 'novelty_rows': 11, 'budget_rows': 1350,
                'diff_paths': len([p for p in paths if '__pycache__' not in p]),
                'untracked_paths': len([p for p in unt if '__pycache__' not in p])})
    return {'overall': 'PASS' if not errs else 'FAIL', 'errors': errs, 'details': det}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--json', action='store_true'); a = ap.parse_args()
    d = check(); print(json.dumps(d, indent=2, sort_keys=True) if a.json else d)
    raise SystemExit(0 if d['overall'] == 'PASS' else 1)
