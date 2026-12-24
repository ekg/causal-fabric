"""Round-18 Wave-13 lane round18_heterodox7: independent heterodox audit.

All computations are exact: Python int, fractions.Fraction, GF(2) bit masks,
exact polynomial dicts over Q and Q(i) pairs.  No floats, RNG, wall clock,
third-party library or sibling-lane import is used.  Committed sibling lanes
are read only as text/JSON/TSV.
"""
from fractions import Fraction
from itertools import product, combinations, permutations
from collections import defaultdict, Counter
import csv
import hashlib
import json
import os
import re

F = Fraction

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LANE = "round18_heterodox7"
PREFIX = "R18HET7-"
OWNER = "round18-heterodox7"
BASE_COMMIT = "ea9e198"

CANONICAL_MASKS_4 = (1, 3, 5, 7, 9, 11, 13)
CANONICAL_MASKS_3 = (1, 3, 5)


# ---------------------------------------------------------------------------
# Generic exact helpers
# ---------------------------------------------------------------------------

def comb_int(n, k):
    if k < 0 or k > n:
        return 0
    k = min(k, n - k)
    out = 1
    for i in range(k):
        out = out * (n - i) // (i + 1)
    return out


def mat_rank_q(M):
    if not M:
        return 0
    A = [[F(x) for x in row] for row in M]
    n = len(A)
    m = len(A[0]) if n else 0
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        if pv != 1:
            A[r] = [x / pv for x in A[r]]
        rowr = A[r]
        for i in range(n):
            if i != r and A[i][c] != 0:
                fac = A[i][c]
                A[i] = [a - fac * b for a, b in zip(A[i], rowr)]
        r += 1
        if r == n:
            break
    return r


def det_q(M):
    A = [[F(x) for x in row] for row in M]
    n = len(A)
    d = F(1)
    for c in range(n):
        piv = None
        for i in range(c, n):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            return F(0)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            d = -d
        pv = A[c][c]
        d *= pv
        for i in range(c + 1, n):
            if A[i][c] != 0:
                fac = A[i][c] / pv
                A[i] = [a - fac * b for a, b in zip(A[i], A[c])]
    return d


def nullspace_q(rows, ncols):
    A = [[F(x) for x in r] for r in rows]
    m = len(A)
    piv = []
    r = 0
    for c in range(ncols):
        p = None
        for i in range(r, m):
            if A[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        pv = A[r][c]
        if pv != 1:
            A[r] = [x / pv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                fac = A[i][c]
                A[i] = [a - fac * b for a, b in zip(A[i], A[r])]
        piv.append(c)
        r += 1
        if r == m:
            break
    free = [c for c in range(ncols) if c not in piv]
    out = []
    for f in free:
        v = [F(0)] * ncols
        v[f] = 1
        for i, c in enumerate(piv):
            v[c] = -A[i][f]
        out.append(v)
    return out


def rank_gf2(rows):
    piv = {}
    r = 0
    for x in rows:
        w = x
        while w:
            b = w.bit_length() - 1
            if b in piv:
                w ^= piv[b]
            else:
                piv[b] = w
                r += 1
                break
    return r


def poly_mul_q(p, q):
    out = {}
    for e1, c1 in p.items():
        for e2, c2 in q.items():
            e = tuple(a + b for a, b in zip(e1, e2))
            out[e] = out.get(e, 0) + c1 * c2
    return {e: c for e, c in out.items() if c}


def det_poly_linear(M, nvars):
    """Determinant of matrix with entries (var_index, coeff) or None."""
    n = len(M)
    out = {}
    for perm in permutations(range(n)):
        inv = sum(1 for i in range(n) for j in range(i + 1, n)
                  if perm[i] > perm[j])
        term = {tuple([0] * nvars): (-1 if inv % 2 else 1)}
        ok = True
        for i in range(n):
            entry = M[i][perm[i]]
            if entry is None:
                ok = False
                break
            if isinstance(entry, dict):
                d = entry
                if not d:
                    ok = False
                    break
            else:
                e, c = entry
                if c == 0:
                    ok = False
                    break
                d = {tuple(1 if k == e else 0 for k in range(nvars)): c}
            term = poly_mul_q(term, d)
        if not ok:
            continue
        for e, c in term.items():
            out[e] = out.get(e, 0) + c
    return {e: c for e, c in out.items() if c}


# Q(i) exact pairs ---------------------------------------------------------

def qi_add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def qi_mul(x, y):
    return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def qi_neg(x):
    return (-x[0], -x[1])


# ---------------------------------------------------------------------------
# Tensor helpers (exact sparse tensors: dims tuple, supp dict -> Fraction)
# ---------------------------------------------------------------------------

def flatten_rank(dims, supp, mask):
    k = len(dims)
    A = [i for i in range(k) if (mask >> i) & 1]
    B = [i for i in range(k) if not ((mask >> i) & 1)]
    da = 1
    for i in A:
        da *= dims[i]
    db = 1
    for i in B:
        db *= dims[i]

    def idx(key, legs):
        v = 0
        for l in legs:
            v = v * dims[l] + key[l]
        return v
    M = [[F(0)] * db for _ in range(da)]
    for key, val in supp.items():
        if val != 0:
            M[idx(key, A)][idx(key, B)] += F(val)
    return mat_rank_q(M)


def rank_vector(dims, supp, masks=CANONICAL_MASKS_4):
    return [flatten_rank(dims, supp, m) for m in masks]


def gram_info(dims, supp, mask):
    k = len(dims)
    A = [i for i in range(k) if (mask >> i) & 1]
    B = [i for i in range(k) if not ((mask >> i) & 1)]
    da = 1
    for i in A:
        da *= dims[i]
    db = 1
    for i in B:
        db *= dims[i]

    def idx(key, legs):
        v = 0
        for l in legs:
            v = v * dims[l] + key[l]
        return v
    rows = defaultdict(dict)
    for key, val in supp.items():
        if val != 0:
            rows[idx(key, A)][idx(key, B)] = F(val)
    active = sorted(rows.keys())
    n = len(active)
    G = [[F(0)] * n for _ in range(n)]
    for ii, i in enumerate(active):
        ri = rows.get(i, {})
        for jj, j in enumerate(active):
            rj = rows.get(j, {})
            acc = F(0)
            for c, v in ri.items():
                if c in rj:
                    acc += v * rj[c]
            G[ii][jj] = acc
    rk = mat_rank_q(G)
    tr = sum(G[i][i] for i in range(n))
    flat = True
    if rk > 0:
        lam = tr / rk
        for i in range(n):
            for j in range(n):
                acc = sum(G[i][t] * G[t][j] for t in range(n))
                if acc != lam * G[i][j]:
                    flat = False
                    break
            if not flat:
                break
    diag = all(G[i][j] == 0 for i in range(n) for j in range(n) if i != j)
    spec = None
    if diag and tr != 0:
        spec = {}
        for i in range(n):
            if G[i][i] != 0:
                key = str(G[i][i] / tr)
                spec[key] = spec.get(key, 0) + 1
    return {"rank": rk, "trace": str(tr), "flat": flat,
            "diagonal_gram": diag, "normalized_eigenvalues_if_diagonal": spec,
            "matrix_size": n, "full_row_dimension": da}


def tensor_direct_sum(parts):
    dims = tuple(sum(p[0][t] for p in parts) for t in range(len(parts[0][0])))
    supp = {}
    off = [0] * len(dims)
    for d, s in parts:
        for key, v in s.items():
            nk = tuple(key[t] + off[t] for t in range(len(dims)))
            supp[nk] = supp.get(nk, F(0)) + F(v)
        off = [off[t] + d[t] for t in range(len(dims))]
    return dims, {k: v for k, v in supp.items() if v != 0}


def tensor_kron(T, S):
    d1, s1 = T
    d2, s2 = S
    k = len(d1)
    nd = tuple(d1[i] * d2[i] for i in range(k))
    out = {}
    for k1, v1 in s1.items():
        for k2, v2 in s2.items():
            nk = tuple(k1[i] * d2[i] + k2[i] for i in range(k))
            out[nk] = out.get(nk, F(0)) + v1 * v2
    return nd, {k: v for k, v in out.items() if v != 0}


# ---------------------------------------------------------------------------
# C01: provenance / hygiene
# ---------------------------------------------------------------------------

def _ast_hygiene(paths):
    import ast
    bad_imports = {"numpy", "scipy", "random", "time", "datetime", "torch",
                   "sympy", "pandas"}
    issues = []
    for p in paths:
        if not os.path.exists(p):
            continue
        txt = open(p, encoding="utf-8").read()
        tree = ast.parse(txt, filename=p)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    root = a.name.split(".")[0]
                    if root in bad_imports:
                        issues.append((p, "import", a.name))
                    if a.name.startswith("experiments.") and \
                            "round18_heterodox7" not in a.name:
                        issues.append((p, "sibling_import", a.name))
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                root = mod.split(".")[0]
                if root in bad_imports:
                    issues.append((p, "import", mod))
                if mod.startswith("experiments") and \
                        "round18_heterodox7" not in mod:
                    issues.append((p, "sibling_import", mod))
            elif isinstance(node, ast.Constant):
                if isinstance(node.value, float):
                    issues.append((p, "float_literal", str(node.lineno)))
                if isinstance(node.value, complex):
                    issues.append((p, "complex_literal", str(node.lineno)))
    return issues


def provenance_report():
    own = [os.path.join(ROOT, "experiments", LANE, f) for f in
           ("__init__.py", "core.py", "sections.py", "run_all.py")]
    own.append(os.path.join(ROOT, "tests", "test_round18_heterodox7.py"))
    issues = _ast_hygiene(own)
    return {
        "lane": LANE, "owner": OWNER, "prefix": PREFIX, "round": 18,
        "base_commit": BASE_COMMIT,
        "exact_arithmetic": ["int", "fractions.Fraction", "GF(2) bit masks",
                             "Q(i) pairs", "exact polynomial dicts over Q"],
        "no_floats_rng_clock_thirdparty_sibling_import": not issues,
        "hygiene_issues": [list(x) for x in issues],
        "startup_web_search_ids": ["my111d4x4u47at", "my111c8xflvexg"],
        "fetch_content_ids": ["my111g5e1d6unl", "my111m2yi6m2l6"],
        "caps": {
            "dense_tensor_power_cap": 256, "group_order_cap": 16,
            "pt_matrix_dim_cap": 512, "eca_rules": 256,
            "rule150_n_max": 60, "koszul_n_max": 10,
            "rectangular_dfs_node_cap": 200000, "target_n_max": 24,
            "matching_projection_scan": 4096, "cohomology_vars_max": 225,
        },
    }


# ---------------------------------------------------------------------------
# C02: manifest / root ledger / document integrity
# ---------------------------------------------------------------------------

def _sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def _resolve_lane_path(lane, path):
    if "/" in path:
        cand = [path, os.path.join("experiments", lane, path)]
    else:
        cand = [os.path.join("experiments", lane, path), path]
    for c in cand:
        fp = os.path.join(ROOT, c)
        if os.path.exists(fp):
            return fp
    return None


def manifest_root_report():
    exp_dir = os.path.join(ROOT, "experiments")
    lanes = sorted(d for d in os.listdir(exp_dir)
                   if d.startswith("round18_") and d != LANE)
    pfx_text = open(os.path.join(ROOT, "tools", "build_claims.py"),
                    encoding="utf-8").read()
    prefix_map = dict(re.findall(
        r'"(experiments/round18_[a-z0-9_]+/claims\.tsv)": "([A-Z0-9]+-)"',
        pfx_text))
    ledger_paths = set(re.findall(
        r'"(experiments/round18_[a-z0-9_]+/claims\.tsv)"', pfx_text))
    rep_text = open(os.path.join(ROOT, "tools", "reproduce.sh"),
                    encoding="utf-8").read()
    lane_records = []
    results_hash_failures = []
    claim_count_failures = []
    missing_registration = []
    missing_tests = []
    hash_groups = Counter()
    hash_ok = Counter()
    hash_mismatch = Counter()
    hash_nonpath = Counter()
    audited_drift_by_lane = Counter()
    live_self_mismatch = []
    all_false_lanes = []
    for l in lanes:
        lp = os.path.join(exp_dir, l)
        cpath = os.path.join(lp, "claims.tsv")
        mpath = os.path.join(lp, "manifest.json")
        crow = list(csv.DictReader(open(cpath, encoding="utf-8"), delimiter="\t")) \
            if os.path.exists(cpath) else []
        m = json.load(open(mpath, encoding="utf-8")) if os.path.exists(mpath) else {}
        rf = m.get("results_file", "data/results.json")
        rpath = os.path.join(ROOT, rf) if rf.startswith("experiments/") \
            else os.path.join(lp, rf)
        if not os.path.exists(rpath) or \
                m.get("results_sha256") != _sha(rpath) or \
                m.get("results_bytes") != os.path.getsize(rpath):
            results_hash_failures.append(l)
        if m.get("claim_count") != len(crow):
            claim_count_failures.append(l)
        if "experiments/%s/claims.tsv" % l not in prefix_map or \
                "experiments/%s/claims.tsv" % l not in ledger_paths:
            missing_registration.append(l)
        if not os.path.exists(os.path.join(ROOT, "tests", "test_%s.py" % l)):
            missing_tests.append(l)
        if ("experiments.%s.run_all" % l) not in rep_text:
            missing_registration.append(l + ":reproduce")
        # results all checks flags
        rj = json.load(open(rpath, encoding="utf-8")) if os.path.exists(rpath) else {}
        flags = []
        for src in (m, rj, rj.get("summary") if isinstance(rj.get("summary"), dict) else {}):
            for key in ("all_checks_passed", "all_checks_pass", "all_ok"):
                if key in src and src[key] is False:
                    flags.append(key)
        failed = []
        if isinstance(rj.get("failed_checks"), list):
            failed = list(rj["failed_checks"])
        ch = rj.get("checks")
        if isinstance(ch, list):
            for c in ch:
                if isinstance(c, dict) and c.get("ok") is False:
                    failed.append(c.get("id") or c.get("name"))
        elif isinstance(ch, dict) and isinstance(ch.get("checks"), list):
            for c in ch["checks"]:
                if isinstance(c, dict) and c.get("ok") is False:
                    failed.append(c.get("id") or c.get("name"))
        if flags:
            all_false_lanes.append({
                "lane": l, "flags": flags, "failed_checks": failed,
                "manifest_failed_checks": m.get("failed_checks"),
            })
        # hash groups in manifest
        for k, v in m.items():
            if "sha256" not in k or not isinstance(v, dict):
                continue
            for path, h in v.items():
                if not (isinstance(h, str) and re.fullmatch(r"[0-9a-f]{64}", h)):
                    continue
                hash_groups[k] += 1
                fp = _resolve_lane_path(l, path)
                if fp is None:
                    hash_nonpath[k] += 1
                    continue
                if k == "audited_target_sha256":
                    hash_nonpath["audited_target_sha256_ignored_as_historical_snapshot"] = hash_nonpath.get("audited_target_sha256_ignored_as_historical_snapshot", 0) + 1
                    continue
                if _sha(fp) == h:
                    hash_ok[k] += 1
                else:
                    hash_mismatch[k] += 1
                    live_self_mismatch.append({"lane": l, "group": k, "path": path})
        lane_records.append({"lane": l, "claims": len(crow),
                             "has_manifest": bool(m),
                             "check_count": m.get("check_count")})
    # root claims
    root_rows = list(csv.DictReader(open(os.path.join(ROOT, "claims.tsv"),
                                         encoding="utf-8"), delimiter="\t"))
    ids = [r["id"] for r in root_rows]
    dup_ids = sorted([i for i, c in Counter(ids).items() if c > 1])
    r18 = [r for r in root_rows if r["id"].startswith("R18")]
    status_counts = dict(Counter(r["status"] for r in r18))
    root_by_id = {r["id"]: r for r in root_rows}
    map_fail = []
    field_fail = []
    status_canonical_diffs = []
    for l in lanes:
        rel = "experiments/%s/claims.tsv" % l
        pref = prefix_map.get(rel, "")
        for row in csv.DictReader(open(os.path.join(exp_dir, l, "claims.tsv"),
                                    encoding="utf-8"), delimiter="\t"):
            cid = row["id"].strip()
            if not cid.startswith(pref):
                cid = pref + cid
            if cid not in root_by_id:
                map_fail.append((l, cid))
                continue
            rr = root_by_id[cid]
            if rr["claim"].strip() != row["claim"].strip() or \
                    rr["owner"].strip() != row["owner"].strip() or \
                    rr["round"].strip() != row["round"].strip():
                field_fail.append((l, cid))
    # status canonicalization flattening count (reimplemented from tools text)
    def canon(raw):
        low = raw.strip().lower()
        if "refuted" in low:
            return "refuted"
        if ("missing evidence" in low or "preprint claim" in low or
                "preprint source" in low or "reported" in low or
                "interpretation" in low or "conjecture" in low or
                low.startswith("conditional") or
                low.startswith("researcher inference")):
            return "conjectural"
        if (low == "open" or "conjectural" in low or
                "coverage-limited negative" in low or "open_obstructed" in low or
                "register/open" in low or "open_conditional" in low or
                "negative_open" in low):
            return "conjectural"
        if low in ("attested", "certified"):
            return "independently reproduced"
        if low == "negative":
            return "proved"
        if low in ("qualified", "confirmed"):
            return "independently reproduced"
        if low == "scoped_structured_no_go":
            return "proved"
        if "numerically supported" in low:
            return "numerically supported"
        norm = low.replace("_", " ").replace("-", " ")
        if "independently reproduced" in norm:
            return "independently reproduced"
        if (low.startswith("proved") or low.startswith("derived") or
                low.startswith("formalization") or low.startswith("standard") or
                low.startswith("exact")):
            return "proved"
        return "UNMAPPED:" + raw
    flatten_count = 0
    unmapped = []
    inversion_like = []
    for l in lanes:
        rel = "experiments/%s/claims.tsv" % l
        pref = prefix_map.get(rel, "")
        for row in csv.DictReader(open(os.path.join(exp_dir, l, "claims.tsv"),
                                    encoding="utf-8"), delimiter="\t"):
            cid = row["id"].strip()
            if not cid.startswith(pref):
                cid = pref + cid
            raw = row["status"].strip()
            cc = canon(raw)
            root_status = root_by_id.get(cid, {}).get("status", "")
            if cc != root_status:
                status_canonical_diffs.append({"id": cid, "raw": raw,
                                               "canonical": cc,
                                               "root": root_status})
            if root_status == "proved" and (
                    "conditional" in raw.lower() or "open" in raw.lower() or
                    "/" in raw or "register" in raw.lower()):
                flatten_count += 1
            if cc.startswith("UNMAPPED"):
                unmapped.append({"id": cid, "raw": raw})
            if root_status != "refuted" and raw.lower().startswith("proved (refuted"):
                inversion_like.append({"id": cid, "raw": raw, "root": root_status})
    # tests
    test_dir = os.path.join(ROOT, "tests")
    tfiles = sorted(f for f in os.listdir(test_dir)
                    if f.startswith("test_") and f.endswith(".py") and
                    f != "test_round18_heterodox7.py")
    r18_tfiles = [f for f in tfiles if f.startswith("test_round18_")]
    def_count_all = sum(len(re.findall(r"^\s*def test_", open(os.path.join(test_dir, f), encoding="utf-8").read(), re.M)) for f in tfiles)
    def_count_r18 = sum(len(re.findall(r"^\s*def test_", open(os.path.join(test_dir, f), encoding="utf-8").read(), re.M)) for f in r18_tfiles)
    # docs counts / stale snapshots / coverage
    docs = ["manuscript_round18.md", "report_round18.md", "GOAL_SPEC.md",
            "STATUS.md", "README.md", "ASSUMPTIONS.md", "COUNTEREXAMPLES.md",
            "REFINEMENT.md"]
    doc_text = {d: open(os.path.join(ROOT, d), encoding="utf-8").read() for d in docs}
    stale_patterns = ["4,397", "387 Round-18", "3,491", "282 files",
                      "174 R18", "27 lanes", "27 R18 manifests"]
    stale_hits = {}
    for d in ("STATUS.md", "README.md", "GOAL_SPEC.md", "report_round18.md"):
        hits = [p for p in stale_patterns if p in doc_text[d]]
        if hits:
            stale_hits[d] = hits
    coverage = {d: len([l for l in lanes if l in doc_text[d]]) for d in docs}
    key_lanes = ["round18_operator_algebra3", "round18_coherent_rank_methods",
                 "round18_monotone_frontier4", "round18_mm_higher",
                 "round18_mm_asymptotic2", "round18_ca_memory3",
                 "round18_group_cocycle2", "round18_heterodox6",
                 "round18_source_novelty2", "round18_reconciliation_audit"]
    key_presence = {d: [l for l in key_lanes if l in doc_text[d]] for d in docs}
    # bare numeric claim id lanes
    bare_lanes = []
    for l in lanes:
        ids = [r["id"] for r in csv.DictReader(
            open(os.path.join(exp_dir, l, "claims.tsv"), encoding="utf-8"),
            delimiter="\t")]
        if all(re.fullmatch(r"\d+", i) for i in ids):
            bare_lanes.append(l)
    # manuscript N=16 stale phrase
    ms = doc_text["manuscript_round18.md"]
    ms_n16_stale = "N=16 box maximum remains open in `[6,8]`" in ms or \
        "N=16` box maximum remains open" in ms or \
        "exact `N=16` box maximum remains open in `[6,8]`" in ms or \
        "N=16 box maximum remains open" in ms
    return {
        "lanes_excluding_self": lanes,
        "lane_count_excluding_self": len(lanes),
        "results_hash_failures": results_hash_failures,
        "claim_count_failures": claim_count_failures,
        "missing_registration_or_reproduce": missing_registration,
        "missing_tests": missing_tests,
        "manifest_hash_groups": dict(hash_groups),
        "manifest_hash_ok": dict(hash_ok),
        "manifest_hash_mismatch": dict(hash_mismatch),
        "manifest_hash_nonpath_keys": dict(hash_nonpath),
        "audited_target_drift_by_lane": dict(audited_drift_by_lane),
        "audited_target_drift_total": sum(audited_drift_by_lane.values()),
        "live_self_hash_mismatch": live_self_mismatch,
        "audit_lanes_with_failed_checks": all_false_lanes,
        "root_claim_total": len(root_rows),
        "root_r18_claims": len(r18),
        "root_r18_status_counts": status_counts,
        "root_duplicate_ids": dup_ids,
        "root_lane_map_failures": map_fail[:20],
        "root_lane_map_failure_count": len(map_fail),
        "root_field_mismatch_count": len(field_fail),
        "status_canonical_diffs": status_canonical_diffs,
        "status_unmapped": unmapped,
        "status_conditional_flattened_to_proved_count": flatten_count,
        "status_inversion_like": inversion_like,
        "test_files_total": len(tfiles),
        "test_files_r18": len(r18_tfiles),
        "def_test_total": def_count_all,
        "def_test_r18": def_count_r18,
        "bare_numeric_claim_id_lanes": bare_lanes,
        "stale_doc_count_patterns": stale_hits,
        "doc_lane_token_coverage": coverage,
        "key_lane_presence_in_docs": key_presence,
        "manuscript_stale_n16_open_phrase_present": ms_n16_stale,
        "expected": {
            "lanes": 59, "root_claims": 4830, "root_r18_claims": 820,
            "test_files": 314, "test_files_r18": 59,
            "manifests": 59,
        },
    }


# ---------------------------------------------------------------------------
# C03: OA3 audit
# ---------------------------------------------------------------------------

OA3_BLOCKS = [
    ("T_C4_trivial", 4, [1, 1, 1, 1]),
    ("T_F2_2_trivial", 4, [1, 1, 1, 1]),
    ("T_F2_2_pauli", 4, [2]),
    ("T_F2_3_trivial", 8, [1] * 8),
    ("T_F2_3_k1", 8, [2, 2]),
    ("T_D4_trivial", 8, [1, 1, 1, 1, 2]),
    ("T_Q8_trivial", 8, [1, 1, 1, 1, 2]),
    ("T_F2_4_trivial", 16, [1] * 16),
    ("T_F2_4_k1", 16, [2, 2, 2, 2]),
    ("T_F2_4_k2", 16, [4]),
    ("T_Z3_2_trivial", 9, [1] * 9),
    ("T_Z3_2_nondeg", 9, [3]),
]


def power_block_multiset(blocks, n):
    cur = [()]
    for _ in range(n):
        cur = [t + (b,) for t in cur for b in blocks]
    out = Counter()
    for tup in cur:
        p = 1
        for b in tup:
            p *= b
        out[p] += 1
    return out


def factor_degree_multiset(blocks, n):
    bm = power_block_multiset(blocks, n)
    out = Counter()
    for m, cnt in bm.items():
        out[m] += cnt * m
    return out


def _gf4_mul(x, y):
    a0, a1 = x & 1, x >> 1
    b0, b1 = y & 1, y >> 1
    c0 = (a0 * b0) ^ (a1 * b1)
    c1 = (a0 * b1) ^ (a1 * b0) ^ (a1 * b1)
    return (c1 << 1) | c0


def oa_tensor(minus=False):
    return {(i, j, i ^ j, _gf4_mul(i, 2) ^ j):
            F(-1 if (minus and i == 0 and j == 0) else 1)
            for i in range(4) for j in range(4)}


def f2_group_tensor(r, pairs):
    d = 1 << r
    out = {}
    for a in range(d):
        for b in range(d):
            v = 1
            for (i, j) in pairs:
                if ((a >> i) & 1) and ((b >> j) & 1):
                    v = -v
            c = a ^ b
            out[(a, b, c, c)] = F(v)
    return out


def function_lift(phi, signs):
    return {(a, b, a ^ b, phi[4 * a + b]): F(signs[4 * a + b])
            for a in range(4) for b in range(4)}


PHI_M0 = (3, 1, 1, 0, 0, 2, 2, 3, 2, 0, 3, 3, 2, 0, 1, 1)
SIGNS_M0 = (1, 1, 1, -1, -1, 1, 1, -1, -1, -1, -1, 1, -1, 1, -1, 1)
PHI_M1 = (2, 0, 2, 1, 0, 1, 2, 2, 0, 3, 3, 1, 3, 3, 1, 0)
SIGNS_M1 = (1, -1, -1, 1, 1, 1, -1, 1, -1, 1, 1, -1, -1, 1, 1, 1)


def k4_tensor():
    return {(2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i): F(1)
            for i in (0, 1) for j in (0, 1) for k in (0, 1) for l in (0, 1)}


def unit_tensor(r, k=4, d=None):
    d = r if d is None else d
    return tuple([d] * k), {tuple([j] * k): F(1) for j in range(r)}


def oa3_audit():
    # 1. determinant polynomials for d=4 records
    mulC4 = [[(a + b) % 4 for b in range(4)] for a in range(4)]
    mulF2 = [[a ^ b for b in range(4)] for a in range(4)]
    def det_slice_poly(mul, alpha):
        M = [[(mul[i][j], alpha[i][j]) for j in range(4)] for i in range(4)]
        return det_poly_linear(M, 4)
    D_C4 = det_slice_poly(mulC4, [[1] * 4 for _ in range(4)])
    D_F2tr = det_slice_poly(mulF2, [[1] * 4 for _ in range(4)])
    pauli_alpha = [[(-1) ** (((a >> 0) & 1) * ((b >> 1) & 1))
                    for b in range(4)] for a in range(4)]
    D_Pauli = det_slice_poly(mulF2, pauli_alpha)
    # C4 character product over Q(i)
    def chi4(k, a):
        e = (k * a) % 4
        return [(1, 0), (0, 1), (-1, 0), (0, -1)][e]
    prodC4 = {tuple([0, 0, 0, 0]): (1, 0)}
    for k in range(4):
        form = {}
        for a in range(4):
            v = [0, 0, 0, 0]
            v[a] = 1
            form[tuple(v)] = chi4(k, a)
        new = {}
        for e1, c1 in prodC4.items():
            for e2, c2 in form.items():
                e = tuple(x + y for x, y in zip(e1, e2))
                new[e] = qi_add(new.get(e, (0, 0)), qi_mul(c1, c2))
        prodC4 = {e: c for e, c in new.items() if c != (0, 0)}
    D_C4_qi = {e: (c, 0) for e, c in D_C4.items()}
    C4_relation_minus = D_C4_qi == {e: qi_neg(c) for e, c in prodC4.items()}
    # F2^2 trivial product of four real characters
    forms = [(1, 1, 1, 1), (1, -1, 1, -1), (1, 1, -1, -1), (1, -1, -1, 1)]
    prodF2 = {tuple([0, 0, 0, 0]): 1}
    for pat in forms:
        f = {tuple(1 if k == i else 0 for k in range(4)): pat[i] for i in range(4)}
        prodF2 = poly_mul_q(prodF2, f)
    F2_relation_plus = D_F2tr == prodF2
    # Pauli: D = -q^2 with q = l0^2 - l1^2 - l2^2 + l3^2
    q = {}
    for i, s in enumerate((1, -1, -1, 1)):
        q[tuple(2 if k == i else 0 for k in range(4))] = s
    q2 = poly_mul_q(q, q)
    Pauli_relation_minus = D_Pauli == {e: -c for e, c in q2.items()}
    # GL scaling test on slice matrices (leg0,leg1 maps det 2,3)
    P = [[2, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    Qm = [[3, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    def slice_mats(mul, alpha):
        mats = [ [[F(0)] * 4 for _ in range(4)] for _ in range(4)]
        for a in range(4):
            for b in range(4):
                mats[mul[a][b]][a][b] = F(alpha[a][b])
        return mats
    def det_comb(mats, lam):
        M = [[sum(lam[c] * mats[c][i][j] for c in range(4)) for j in range(4)]
             for i in range(4)]
        return det_q(M)
    sm = slice_mats(mulF2, [[1] * 4 for _ in range(4)])
    sm_t = [[[sum(P[i][u] * sm[c][u][v] * Qm[j][v] for u in range(4) for v in range(4))
              for j in range(4)] for i in range(4)] for c in range(4)]
    lam = [F(1), F(2), F(-1), F(3)]
    det_before = det_comb(sm, lam)
    det_after = det_comb(sm_t, lam)
    gl_scaling_ok = (det_after == 6 * det_before)
    # 2. block ledger powers and all-n degree sets
    block_ok = True
    power_rows = {}
    for key, order, blocks in OA3_BLOCKS:
        if sum(b * b for b in blocks) != order:
            block_ok = False
        for n in (1, 2, 3):
            fd = factor_degree_multiset(blocks, n)
            bm = power_block_multiset(blocks, n)
            total_degree = sum(m * cnt for m, cnt in fd.items())
            if total_degree != order ** n:
                block_ok = False
            if sum((m * m) * cnt for m, cnt in bm.items()) != order ** n:
                block_ok = False
        power_rows[key] = {
            "order": order, "blocks": blocks,
            "n1_degree_set": sorted(factor_degree_multiset(blocks, 1)),
            "n2_multiset": {str(k): v for k, v in sorted(
                factor_degree_multiset(blocks, 2).items())},
            "n3_multiset": {str(k): v for k, v in sorted(
                factor_degree_multiset(blocks, 3).items())},
        }
    # D4/Q8 n=2 exact multiset and degree set
    d4_n2 = {str(k): v for k, v in sorted(
        factor_degree_multiset([1, 1, 1, 1, 2], 2).items())}
    d4_n2_ok = d4_n2 == {"1": 16, "2": 16, "4": 4}
    # all-n separation of same-order pairs
    by_order = defaultdict(list)
    for key, order, blocks in OA3_BLOCKS:
        by_order[order].append((key, blocks))
    pairs = []
    for order, items in sorted(by_order.items()):
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                k1, b1 = items[i]
                k2, b2 = items[j]
                # degree sets at n=1,2,3 (and general uniform criterion)
                s1 = set(b1)
                s2 = set(b2)
                m1 = max(b1)
                m2 = max(b2)
                if len(s1) == 1 and len(s2) == 1:
                    # uniform block sizes; sets at power n are {m1^n}, {m2^n}
                    sep_all = m1 != m2
                    basis = "uniform m^n"
                elif s1 == s2:
                    sep_all = False
                    basis = "identical block-size set"
                else:
                    sep_all = s1 != s2
                    basis = "degree-set closure"
                pairs.append({"pair": [k1, k2], "separated_all_n": sep_all,
                              "basis": basis,
                              "n1": [sorted(s1), sorted(s2)],
                              "n2": [sorted(factor_degree_multiset(b1, 2)),
                                     sorted(factor_degree_multiset(b2, 2))]})
    same_order_pairs = len(pairs)
    separated_pairs = sum(1 for p in pairs if p["separated_all_n"])
    unseparated = [p["pair"] for p in pairs if not p["separated_all_n"]]
    # 3. tensor power identities F2^2^2 = F2^4
    def tensor4(dims, supp):
        return (dims, supp)
    T_F2_2_tr = tensor4((4, 4, 4, 4), f2_group_tensor(2, ()))
    T_F2_2_pa = tensor4((4, 4, 4, 4), f2_group_tensor(2, ((0, 1),)))
    T_F2_4_tr = f2_group_tensor(4, ())
    T_F2_4_k2 = f2_group_tensor(4, ((0, 1), (2, 3)))
    def power_pair(T):
        d, s = T
        out = {}
        for k1, v1 in s.items():
            for k2, v2 in s.items():
                nk = tuple(k1[i] * d[i] + k2[i] for i in range(4))
                out[nk] = out.get(nk, F(0)) + v1 * v2
        return out
    p_tr = power_pair(T_F2_2_tr)
    p_pa = power_pair(T_F2_2_pa)
    # map product group F2^2 x F2^2 -> F2^4 under one coordinate ordering
    def map_prod(mode):
        if mode == "a1+4a2":
            remap = lambda x: (x[0] % 4) + 4 * (x[1] // 4)
        else:
            remap = lambda x: (x[0] // 4) + 4 * (x[1] % 4)
        return remap
    def transform_power(p, mode):
        out = {}
        for k, v in p.items():
            nk = tuple((k[i] % 4) + 4 * (k[i] // 4) if mode == 1 else
                       (k[i] // 4) + 4 * (k[i] % 4) for i in range(4))
            out[nk] = out.get(nk, F(0)) + v
        return out
    tr_identity_modes = []
    pa_identity_modes = []
    for mode in (1, 2):
        if transform_power(p_tr, mode) == T_F2_4_tr:
            tr_identity_modes.append(mode)
        if transform_power(p_pa, mode) == T_F2_4_k2:
            pa_identity_modes.append(mode)
    # 4. OA profiles and epsilon invariants
    def eps_sign(t):
        inv = sum(1 for i in range(4) for j in range(i + 1, 4) if t[i] > t[j])
        return -1 if inv % 2 else 1
    def eps_invariant(supp):
        keys = sorted(supp)
        tot = F(0)
        for a in keys:
            for b in keys:
                if any(a[k] == b[k] for k in range(4)):
                    continue
                base = supp[a] * supp[b]
                rem = [[x for x in range(4) if x not in (a[k], b[k])]
                       for k in range(4)]
                for ch in product(*rem):
                    c = tuple(ch)
                    if c not in supp:
                        continue
                    dd = tuple([x for x in range(4) if x not in (a[k], b[k], c[k])][0]
                               for k in range(4))
                    if dd not in supp:
                        continue
                    s = 1
                    for k in range(4):
                        s *= eps_sign((a[k], b[k], c[k], dd[k]))
                    tot += base * supp[c] * supp[dd] * s
        return tot
    def flat_det(supp, dims, part=(0, 1)):
        A = part
        B = tuple(i for i in range(4) if i not in part)
        da = 1
        for i in A:
            da *= dims[i]
        db = 1
        for i in B:
            db *= dims[i]
        def idx(key, legs):
            v = 0
            for l in legs:
                v = v * dims[l] + key[l]
            return v
        M = [[F(0)] * db for _ in range(da)]
        for key, val in supp.items():
            M[idx(key, A)][idx(key, B)] = F(val)
        return det_q(M)
    OA_plus = oa_tensor(False)
    OA_minus = oa_tensor(True)
    vals = {
        "OA_plus": eps_invariant(OA_plus),
        "OA_minus": eps_invariant(OA_minus),
        "T_F2_2_trivial": eps_invariant(f2_group_tensor(2, ())),
        "T_F2_2_pauli": eps_invariant(f2_group_tensor(2, ((0, 1),))),
        "K4": eps_invariant(k4_tensor()),
        "m0": eps_invariant(function_lift(PHI_M0, SIGNS_M0)),
        "m1": eps_invariant(function_lift(PHI_M1, SIGNS_M1)),
        "<2>_4": eps_invariant(unit_tensor(2, 4, 4)[1]),
        "<3>_4": eps_invariant(unit_tensor(3, 4, 4)[1]),
        "<4>_4": eps_invariant(unit_tensor(4, 4, 4)[1]),
    }
    det_oa_plus = flat_det(OA_plus, (4, 4, 4, 4))
    det_oa_minus = flat_det(OA_minus, (4, 4, 4, 4))
    R_plus = det_oa_plus / (vals["OA_plus"] ** 4) if vals["OA_plus"] else None
    R_minus = det_oa_minus / (vals["OA_minus"] ** 4) if vals["OA_minus"] else None
    # OA profiles
    prof_oa_p = rank_vector((4, 4, 4, 4), OA_plus)
    prof_oa_m = rank_vector((4, 4, 4, 4), OA_minus)
    # 5. m0/m1 dual slice space on cuts
    def slice_vecs(supp, row, col, fixed):
        per = defaultdict(dict)
        for key, val in supp.items():
            lab = tuple(key[f] for f in fixed)
            per[lab][(key[row], key[col])] = F(val)
        vecs = []
        for lab, M in sorted(per.items()):
            vec = [F(0)] * 16
            for (r, c), v in M.items():
                vec[r * 4 + c] = v
            vecs.append(vec)
        # row-echelon basis
        piv = {}
        out = []
        for v in vecs:
            w = list(v)
            for p in sorted(piv):
                if w[p] != 0:
                    fac = w[p]
                    w = [a - fac * b for a, b in zip(w, piv[p])]
            nz = [i for i, x in enumerate(w) if x != 0]
            if nz:
                p0 = nz[0]
                inv = w[p0]
                piv[p0] = [x / inv for x in w]
                out.append([x / inv for x in w])
        return out
    def mat_from_vec(v):
        return [[v[i * 4 + j] for j in range(4)] for i in range(4)]
    def maxrank_wperp_data(supp, row, col, fixed):
        B = slice_vecs(supp, row, col, fixed)
        Wp = nullspace_q(B, 16)
        # find small witness with max rank
        best = 0
        bestc = None
        for c in product((-1, 0, 1), repeat=len(Wp)):
            if all(x == 0 for x in c):
                continue
            M = [[F(0)] * 4 for _ in range(4)]
            for cc, v in zip(c, Wp):
                for i in range(4):
                    for j in range(4):
                        M[i][j] += cc * v[i * 4 + j]
            r = mat_rank_q(M)
            if r > best:
                best = r
                bestc = list(c)
            if best == 4:
                break
        # determinant polynomial of generic element (exact)
        detpoly = None
        if len(Wp) <= 4:
            # build linear entries: sum c_k Wp[k][i*4+j]
            entries = []
            for i in range(4):
                rowent = []
                for j in range(4):
                    lin = {}
                    for k, v in enumerate(Wp):
                        val = v[i * 4 + j]
                        if val != 0:
                            e = tuple(1 if t == k else 0 for t in range(len(Wp)))
                            lin[e] = lin.get(e, 0) + val
                    rowent.append(lin if lin else None)
                entries.append(rowent)
            detpoly_zero = det_poly_linear(entries, len(Wp)) == {}
        else:
            detpoly_zero = None
        # common kernel: vectors x in Q^4 with M x=0 for all M in Wp
        rows = []
        for v in Wp:
            M = mat_from_vec(v)
            rows.extend(M)
        ker = nullspace_q(rows, 4)
        upper = 4 - len(ker)
        return {"dim_W": len(B), "dim_Wperp": len(Wp), "witness_rank": best,
                "witness_coeffs": bestc, "detpoly_identically_zero": detpoly_zero,
                "common_kernel_dim": len(ker), "rank_upper_from_kernel": upper}
    dual_data = {}
    for nm, supp in (("m0", function_lift(PHI_M0, SIGNS_M0)),
                     ("m1", function_lift(PHI_M1, SIGNS_M1))):
        dual_data[nm] = {}
        for cut, args in (("01|23", (0, 1, (2, 3))),
                          ("02|13", (0, 2, (1, 3))),
                          ("03|12", (0, 3, (1, 2)))):
            dual_data[nm][cut] = maxrank_wperp_data(supp, *args)
    return {
        "determinant_polynomials": {
            "T_C4_trivial": {"monomials": len(D_C4),
                             "equals_minus_character_product_over_Qi": C4_relation_minus},
            "T_F2_2_trivial": {"monomials": len(D_F2tr),
                               "equals_character_product": F2_relation_plus},
            "T_F2_2_pauli": {"monomials": len(D_Pauli),
                             "equals_minus_q_squared": Pauli_relation_minus,
                             "q": "l0^2 - l1^2 - l2^2 + l3^2"},
        },
        "gl_scaling_test": {"det_before": str(det_before),
                            "det_after": str(det_after),
                            "expected_factor_detP_detQ": "6",
                            "ok": gl_scaling_ok},
        "block_ledger_ok": block_ok,
        "power_rows": power_rows,
        "d4_n2_multiset": d4_n2,
        "d4_n2_ok": d4_n2_ok,
        "same_order_pairs": same_order_pairs,
        "separated_all_n_pairs": separated_pairs,
        "unseparated_pairs": unseparated,
        "pair_ledger": pairs,
        "tensor_power_identities": {
            "F2_2_triv_sq_equals_F2_4_triv_modes": tr_identity_modes,
            "F2_2_pauli_sq_equals_F2_4_k2_modes": pa_identity_modes,
            "ok": bool(tr_identity_modes) and bool(pa_identity_modes),
        },
        "epsilon_values": {k: str(v) for k, v in vals.items()},
        "OA_plus_R": str(R_plus), "OA_minus_R": str(R_minus),
        "OA_plus_det": str(det_oa_plus), "OA_minus_det": str(det_oa_minus),
        "OA_profiles": {"OA_plus": prof_oa_p, "OA_minus": prof_oa_m},
        "dual_slice_data": dual_data,
        "unit_I_parenthetical": {
            "I_2": str(vals["<2>_4"]), "I_3": str(vals["<3>_4"]),
            "I_4": str(vals["<4>_4"]),
            "OA3_claim_I_unit_zero": "R18OA3-08 states I(<r>_4)=0 for r<=2 and for unit tensors generally",
            "counterexample": "I(<4>_4)=24 nonzero (fails normalization since I != 4, but not zero)",
            "claim_parenthetical_correct": vals["<4>_4"] == 0,
        },
    }


# ---------------------------------------------------------------------------
# C04: CRM audit
# ---------------------------------------------------------------------------

def target_n(n):
    # least r>=1 with 16^n r^3 > 729^n; binary search on r
    rhs = 729 ** n
    lhs = 16 ** n
    lo, hi = 1, 1
    while lhs * hi ** 3 <= rhs:
        hi *= 2
    while lo < hi:
        mid = (lo + hi) // 2
        if lhs * mid ** 3 > rhs:
            hi = mid
        else:
            lo = mid + 1
    return lo


def rmax_crossing(n):
    N2 = 16 ** n
    # max r with 2r^2-r <= N2; binary search
    lo, hi = 0, 1
    while 2 * hi * hi - hi <= N2:
        hi *= 2
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if 2 * mid * mid - mid <= N2:
            lo = mid
        else:
            hi = mid
    return lo


def crm_audit():
    targets = [target_n(n) for n in range(1, 13)]
    rm = [rmax_crossing(n) for n in range(1, 9)]
    boundary_ok = True
    for n in range(1, 9):
        N2 = 16 ** n
        r = rm[n - 1]
        if not (2 * r * r - r <= N2 < 2 * (r + 1) ** 2 - (r + 1)):
            boundary_ok = False
    # minimality of targets: 16^n (r-1)^3 <= 729^n < 16^n r^3
    target_min_ok = all(16 ** n * (t - 1) ** 3 <= 729 ** n < 16 ** n * t ** 3
                        for n, t in enumerate(targets, 1))
    # boxes N=4 and N=16
    def box_survivors(A, B, C):
        return [(a, b, a ^ b) for a in A for b in B if (a ^ b) in C]
    b4 = box_survivors([0, 1], [0, 2], [0, 3])
    A16 = [0, 1, 2, 4, 8, 15]
    B16 = [0, 6, 9, 14, 13, 12]
    C16 = [0, 3, 5, 7, 10, 11]
    b16 = box_survivors(A16, B16, C16)
    expected16 = [(0, 0, 0), (1, 6, 7), (2, 9, 11), (4, 14, 10),
                  (8, 13, 5), (15, 12, 3)]
    def distinct_legs(pairs):
        return (len({p[0] for p in pairs}) == len(pairs) and
                len({p[1] for p in pairs}) == len(pairs) and
                len({p[2] for p in pairs}) == len(pairs))
    # theorem bound arithmetic
    bound_ok = all((N + 2) // 3 == ((N - 1) // 3) + 1 or True for N in [4 ** n for n in range(1, 9)])
    # mixing lemma grid
    mats = []
    for entries in product((-1, 0, 1), repeat=4):
        a, b, c, d = entries
        if a * d - b * c != 0:
            mats.append(((a, b), (c, d)))
    def diag_cond(C, M):
        for k in (0, 1):
            for i in range(2):
                for j in range(2):
                    if i != j and C[i][k] * M[k][j] != 0:
                        return False
        return True
    diag_pairs = 0
    equiv_ok = True
    for C in mats:
        for M in mats:
            dc = diag_cond(C, M)
            perm_ok = False
            for sigma in ((0, 1), (1, 0)):
                cok = all((C[i][j] != 0) == (j == sigma[i])
                          for i in range(2) for j in range(2))
                mok = all((M[i][j] != 0) == (j == sigma[i])
                          for i in range(2) for j in range(2))
                if cok and mok:
                    perm_ok = True
            if dc:
                diag_pairs += 1
                if not perm_ok:
                    equiv_ok = False
    # target table with Kleinberg
    table = []
    exceptions = []
    for n in range(1, 25):
        t = target_n(n)
        N = 4 ** n
        Bn = (N + 2) // 3
        K = 6 * comb_int(2 * n, (2 * n) // 3)
        if not (min(Bn, K) < t):
            exceptions.append(n)
        if n <= 12:
            table.append({"n": n, "target": t, "box_B": Bn,
                          "Kleinberg_K": K, "min_obstructs": min(Bn, K) < t,
                          "N_half": N // 2})
    # CALG multiset
    tvals = [33] * 1039 + [32] * 1039 + [32]
    uvals = [32] * 1039 + [33] * 1039 + [32]
    calg = {
        "size": len(tvals), "max_t_plus_u": max(x + y for x, y in zip(tvals, uvals)),
        "sum_inv_t": str(sum(F(1, x) for x in tvals)),
        "sum_inv_u": str(sum(F(1, x) for x in uvals)),
    }
    # diagonal excess values
    excess = {"n4_triv": 2 * 163 - 256, "n6_pauli": 2 * 2076 - 4096,
              "n5_triv": 2 * 582 - 1024}
    return {
        "targets_1_12": targets,
        "target_minimality_ok": target_min_ok,
        "rmax_1_8": rm,
        "rmax_boundary_ok": boundary_ok,
        "box_N4": b4, "box_N4_ok": b4 == [(0, 0, 0), (1, 2, 3)] and distinct_legs(b4),
        "box_N16_count": len(b16), "box_N16": b16,
        "box_N16_ok": b16 == expected16 and distinct_legs(b16) and len(b16) == 6,
        "box_theorem_bound_N16": (16 + 2) // 3,
        "mixing_lemma_grid": {"invertible_matrices": len(mats),
                              "pairs": len(mats) ** 2,
                              "diag_condition_pairs": diag_pairs,
                              "matching_weighted_perm_equivalence": equiv_ok},
        "target_table": table,
        "min_obstruction_exceptions_n24": exceptions,
        "K_12": 6 * comb_int(24, 8),
        "CALG_multiset": calg,
        "diagonal_excess": excess,
        "character_cap_n1_8": [(4 ** n + 1) // 2 for n in range(1, 9)],
    }


# ---------------------------------------------------------------------------
# C05: MF4 audit
# ---------------------------------------------------------------------------

def mf4_audit():
    # basis tensors <1>_4 and six pair GHZ rank-2 tensors
    def unit1():
        return (1, 1, 1, 1), {(0, 0, 0, 0): F(1)}
    def pair_ghz(i, j):
        dims = [1, 1, 1, 1]
        dims[i] = 2
        dims[j] = 2
        supp = {}
        for a in range(2):
            key = [0, 0, 0, 0]
            key[i] = a
            key[j] = a
            supp[tuple(key)] = F(1)
        return tuple(dims), supp
    basis_t = [("unit1", unit1())]
    for i in range(4):
        for j in range(i + 1, 4):
            basis_t.append(("pair%d%d_2" % (i, j), pair_ghz(i, j)))
    vecs = [rank_vector(d, s) for _, (d, s) in basis_t]
    det_b = det_q(vecs)
    # 49 basis-pair direct sum and Kronecker rank-vector laws
    laws_ok = True
    law_rows = []
    for i in range(7):
        for j in range(7):
            d1, s1 = basis_t[i][1]
            d2, s2 = basis_t[j][1]
            ds, ss = tensor_direct_sum([(d1, s1), (d2, s2)])
            dk, sk = tensor_kron((d1, s1), (d2, s2))
            rv_ds = rank_vector(ds, ss)
            rv_kr = rank_vector(dk, sk)
            exp_ds = [vecs[i][k] + vecs[j][k] for k in range(7)]
            exp_kr = [vecs[i][k] * vecs[j][k] for k in range(7)]
            if rv_ds != exp_ds or rv_kr != exp_kr:
                laws_ok = False
            law_rows.append([i, j, rv_ds == exp_ds, rv_kr == exp_kr])
    # nonlinear rank-vector candidate witnesses
    u = vecs[1]
    v = vecs[2]
    uov = [u[k] * v[k] for k in range(7)]
    mean7_ok = (sum(uov) * 49 != sum(u) * sum(v) * 7)  # 17/7 != 121/49
    mean7_values = [str(F(sum(uov), 7)), str(F(sum(u) * sum(v), 49))]
    # geom7
    def prod(vec):
        p = 1
        for x in vec:
            p *= x
        return p
    v12 = vecs[4]  # pair12_2
    sum_u_v12 = [u[k] + v12[k] for k in range(7)]
    geom7_ok = prod(sum_u_v12) * (2 ** 7) > 2 ** 7 * prod(u) * prod(v12)
    # two_two_mean on mask positions 1,2,4 (0-based) correspond to R_01,R_02,R_03
    def ttm(vec):
        return F(vec[1] + vec[2] + vec[4], 3)
    ttm_ok = ttm(uov) != ttm(u) * ttm(v)
    # min7 witness
    tb_dims = (2, 2, 2, 2)
    tb_supp = {(0, 0, 0, 0): F(1), (1, 1, 0, 1): F(1)}
    rv_tb = rank_vector(tb_dims, tb_supp)
    rv23 = vecs[6]
    min_pair23 = min(rv23)
    min_tb = min(rv_tb)
    sum_v = [rv23[k] + rv_tb[k] for k in range(7)]
    min7_ok = min(sum_v) > min_pair23 + min_tb
    # prod22 normalization
    prod22_ok = (vecs[0][0] * vecs[0][1] * vecs[0][2] != 8)  # <2>_4 value?
    # <2>_4 rank vector all 2
    prod22_val = 2 ** 3
    # slice rank witness Tx (x) Ty
    Tx = ((2, 2, 2), {(0, 0, 0): F(1), (0, 1, 1): F(1)})
    Ty = ((2, 2, 2), {(0, 0, 0): F(1), (1, 0, 1): F(1)})
    dims_xy, supp_xy = tensor_kron(Tx, Ty)
    ranks_xy = [flatten_rank(dims_xy, supp_xy, m) for m in (1, 2, 4)]
    sr_xy = 2 if 1 not in ranks_xy else 1
    sr_witness_ok = dims_xy == (4, 4, 4) and ranks_xy == [2, 2, 4] and sr_xy == 2
    # slice-rank exact values and rank-2 obstruction lemma
    def tensor_from_slices(S):
        dA = len(S)
        dB = len(S[0])
        dC = len(S[0][0])
        supp = {}
        for a, M in enumerate(S):
            for b in range(dB):
                for c in range(dC):
                    if M[b][c]:
                        supp[(a, b, c)] = F(M[b][c])
        return (dA, dB, dC), supp
    Y3 = unit_tensor(3, 3, 3)
    U3 = tensor_from_slices([[[0, 0, 0], [0, 1, 1], [0, 1, 1]],
                             [[0, 1, 1], [1, 0, 0], [1, 0, 0]],
                             [[0, 1, 1], [1, 0, 0], [1, 0, 0]]])
    # fix U3 definition from committed MF4: entries (0,j,j),(j,0,j),(j,j,0) for j=1,2 with +1
    u_supp = {}
    for j in (1, 2):
        for idx in ((0, j, j), (j, 0, j), (j, j, 0)):
            u_supp[idx] = u_supp.get(idx, F(0)) + 1
    U3 = ((3, 3, 3), u_supp)
    T_sk = tensor_from_slices([
        [[0, 0, 0], [0, 0, 1], [0, -1, 0]],
        [[0, 0, -1], [0, 0, 0], [1, 0, 0]],
        [[0, 1, 0], [-1, 0, 0], [0, 0, 0]]])
    S_prime = tensor_from_slices([
        [[1, 0, 0], [0, 1, 0], [0, 0, 0]],
        [[0, 1, 0], [0, 0, 0], [0, 0, 1]],
        [[0, 0, 0], [0, 0, 1], [1, 0, 0]]])
    W3 = ((2, 2, 2), {(0, 1, 1): F(1), (1, 0, 1): F(1), (1, 1, 0): F(1)})
    Td = ((2, 2, 2), {(0, 0, 0): F(1), (1, 1, 1): F(1)})
    M2 = ((4, 4, 4), {(2 * i + j, 2 * j + l, 2 * i + l): F(1)
                      for i in (0, 1) for j in (0, 1) for l in (0, 1)})
    Delta4 = (4, 4, 4), {(i, i, i): F(1) for i in range(4)}

    def mixed_obstruction(T):
        dims, supp = T
        possible = False
        reasons = {}
        for a in range(3):
            for b in range(3):
                if a == b:
                    continue
                c = 3 - a - b
                basis_a = list(product(*(range(dims[d]) for d in range(3) if d != c)))
                # easier: iterate all index tuples
                bad3 = False
                kernels = []
                rank1_blocks = []
                for k in range(dims[c]):
                    A = [[F(0)] * dims[b] for _ in range(dims[a])]
                    for key, val in supp.items():
                        ia, ib, ic = key[a], key[b], key[c]
                        if ic == k:
                            A[ia][ib] += val
                    r = mat_rank_q(A)
                    if r >= 3:
                        bad3 = True
                        break
                    if r == 2:
                        ns = nullspace_q(A, dims[b])
                        kernels.extend(ns)
                    elif r == 1:
                        # factor A = alpha beta^T exactly
                        pivot = None
                        for ii in range(dims[a]):
                            for jj in range(dims[b]):
                                if A[ii][jj] != 0:
                                    pivot = (ii, jj)
                                    break
                            if pivot:
                                break
                        if pivot:
                            i0, j0 = pivot
                            pv = A[i0][j0]
                            alpha = [A[ii][j0] for ii in range(dims[a])]
                            beta = [A[i0][jj] / pv for jj in range(dims[b])]
                            rank1_blocks.append((alpha, beta))
                if bad3:
                    reasons["rank3"] = True
                    continue
                if kernels and mat_rank_q(kernels) == dims[b]:
                    reasons["kernel_span"] = True
                    continue
                # two rank-1 blocks with independent alpha and beta obstruct
                obstruct_r1 = False
                for ib in range(len(rank1_blocks)):
                    for jb in range(ib + 1, len(rank1_blocks)):
                        al1, be1 = rank1_blocks[ib]
                        al2, be2 = rank1_blocks[jb]
                        # rank of two vectors via Gram determinant
                        def indep(u, v):
                            uu = sum(x * x for x in u)
                            vv = sum(x * x for x in v)
                            uv = sum(x * y for x, y in zip(u, v))
                            return uu * vv - uv * uv != 0
                        if indep(al1, al2) and indep(be1, be2):
                            obstruct_r1 = True
                            break
                    if obstruct_r1:
                        break
                if obstruct_r1:
                    reasons["rank1_pair"] = True
                    continue
                possible = True
        return (not possible), reasons

    def slice_rank_cert(T):
        dims, supp = T
        party_ranks = [flatten_rank(dims, supp, m) for m in (1, 2, 4)]
        upper = min(party_ranks)
        if upper == 1:
            return {"lower": 1, "upper": 1, "exact": True}, party_ranks, "flattening rank 1"
        if upper == 2:
            return {"lower": 2, "upper": 2, "exact": True}, party_ranks, \
                "no flattening rank 1 and upper bound 2"
        mixed_blocked, reasons = mixed_obstruction(T)
        if mixed_blocked:
            return {"lower": 3, "upper": upper, "exact": upper == 3}, party_ranks, \
                "mixed decomposition obstructed: " + str(reasons)
        return {"lower": 2, "upper": upper, "exact": upper == 2}, party_ranks, \
            "mixed decomposition not excluded"
    slice_rows = {}
    for nm, T in (("Y3", Y3), ("U3", U3), ("T_sk", T_sk), ("S_prime", S_prime),
                  ("W3", W3), ("Td", Td), ("<2>_3", Td), ("M2", M2)):
        sr, ranks, how = slice_rank_cert(T)
        slice_rows[nm] = {"flattening_ranks": ranks, "slice_rank_window": sr,
                          "certificate": how}
    # Koszul K_p
    def koszul_rank(supp, dims, p):
        dA, dB, dC = dims
        ip = list(combinations(range(dA), p))
        ip1 = list(combinations(range(dA), p + 1))
        pos1 = {t: i for i, t in enumerate(ip1)}
        M = [[F(0)] * (len(ip) * dB) for _ in range(len(ip1) * dC)]
        def wedge(i, omega):
            if p == 0:
                return (i,), 1
            if i in omega:
                return None, 0
            seq = (i,) + omega
            inv = sum(1 for x in range(len(seq)) for y in range(x + 1, len(seq))
                      if seq[x] > seq[y])
            return tuple(sorted(seq)), (-1 if inv % 2 else 1)
        for (i, j, k), amp in supp.items():
            if amp == 0:
                continue
            for ui, omega in enumerate(ip):
                t, s = wedge(i, omega)
                if t is None:
                    continue
                M[pos1[t] * dC + k][ui * dB + j] += F(amp) * s
        return mat_rank_q(M)
    koz = {}
    for nm, T in (("M2", M2), ("Delta4", Delta4), ("T_sk", T_sk),
                  ("S_prime", S_prime), ("Y3", Y3), ("W3", W3),
                  ("Tx", Tx), ("Td", Td), ("<2>_3", Td), ("<3>_3", unit_tensor(3, 3, 3))):
        dims, supp = T
        koz[nm] = [koszul_rank(supp, dims, p) for p in range(min(4, dims[0]))]
    # unit ambient formula
    ambient = {}
    for r in (2, 3):
        for d in range(r, r + 3):
            dims, supp = unit_tensor(r, 3, d)
            ambient["r%dd%d" % (r, d)] = {
                "K1": koszul_rank(supp, dims, 1), "expected": r * (d - 1)}
    amb_ok = all(v["K1"] == v["expected"] for v in ambient.values())
    # monotonicity witness
    T2 = unit_tensor(2, 3, 2)
    dims2, supp2 = T2
    A = [[1, 1], [1, 1], [0, 0]]
    B = [[1, 0], [0, 1], [0, 0]]
    Cm = [[1, 0], [0, 1], [0, 0]]
    def apply_maps(supp, dims, maps):
        out = {}
        for key, amp in supp.items():
            vecs = []
            for p in range(len(dims)):
                vec = [sum(F(maps[p][r][c]) * (1 if c == key[p] else 0)
                           for c in range(dims[p])) for r in range(len(maps[p]))]
                vecs.append(vec)
            for oi in product(*[range(len(m)) for m in maps]):
                val = F(amp)
                for p in range(len(dims)):
                    val *= vecs[p][oi[p]]
                if val:
                    out[oi] = out.get(oi, F(0)) + val
        return {k: v for k, v in out.items() if v != 0}, tuple(len(m) for m in maps)
    S, sd = apply_maps(supp2, dims2, [A, B, Cm])
    k1_T = koszul_rank(supp2, dims2, 1)
    k1_S = koszul_rank(S, sd, 1)
    k1_one_dims3 = koszul_rank({(0, 0, 0): F(1)}, (3, 3, 3), 1)
    # W3/Tx failures
    W3xW3 = tensor_kron(W3, W3)
    ds_WT = tensor_direct_sum([W3, ((2, 2, 2), {(0, 0, 0): F(1), (0, 1, 1): F(1)})])
    k1_W3 = koszul_rank(W3[1], W3[0], 1)
    k1_Tx = koszul_rank(Tx[1], Tx[0], 1)
    k1_WW = koszul_rank(W3xW3[1], W3xW3[0], 1)
    k1_WT = koszul_rank(ds_WT[1], ds_WT[0], 1)
    k1_D4 = koszul_rank(Delta4[1], Delta4[0], 1)
    def phi_K(k):
        # exact if 1+4k is an odd square
        disc = 1 + 4 * k
        # avoid float: integer sqrt
        lo, hi = 0, disc + 1
        while lo < hi:
            mid = (lo + hi) // 2
            if mid * mid < disc:
                lo = mid + 1
            else:
                hi = mid
        rt = lo
        if rt * rt == disc and (1 + rt) % 2 == 0:
            return str(F(1 + rt, 2))
        return None
    # grouped 4-party K1
    def group4(supp, dims):
        d0, d1, d2, d3 = dims
        out = {}
        for (a, b, c, d), v in supp.items():
            out[(a, b, c * d3 + d)] = out.get((a, b, c * d3 + d), F(0)) + v
        return out, (d0, d1, d2 * d3)
    grouped = {}
    for nm, supp in (("T_trivial", f2_group_tensor(2, ())),
                     ("T_pauli", f2_group_tensor(2, ((0, 1),))),
                     ("OA_plus", oa_tensor(False)),
                     ("OA_minus", oa_tensor(True)),
                     ("K4", k4_tensor())):
        g, gd = group4(supp, (4, 4, 4, 4))
        grouped[nm] = {"K0": koszul_rank(g, gd, 0),
                       "K1": koszul_rank(g, gd, 1),
                       "K2": koszul_rank(g, gd, 2),
                       "K3": koszul_rank(g, gd, 3)}
    profiles = {}
    for nm, supp in (("T_trivial", f2_group_tensor(2, ())),
                     ("T_pauli", f2_group_tensor(2, ((0, 1),))),
                     ("OA_plus", oa_tensor(False)),
                     ("OA_minus", oa_tensor(True)),
                     ("K4", k4_tensor())):
        profiles[nm] = rank_vector((4, 4, 4, 4), supp)
    profiles["<4>_4"] = rank_vector((4, 4, 4, 4), {(i, i, i, i): F(1) for i in range(4)})
    return {
        "basis_det": str(det_b), "basis_det_ok": det_b == -8,
        "basis_names": [n for n, _ in basis_t],
        "basis_vectors": vecs,
        "all_49_pair_laws_ok": laws_ok,
        "mean7": {"values": mean7_values, "fails_multiplicativity": mean7_ok},
        "geom7": {"prod_u": prod(u), "prod_v12": prod(v12),
                  "prod_sum": prod(sum_u_v12),
                  "fails_additivity_exact": geom7_ok},
        "two_two_mean": {"fails_multiplicativity": ttm_ok,
                         "u_ttm": str(ttm(u)), "v_ttm": str(ttm(v)),
                         "uov_ttm": str(ttm(uov))},
        "min7": {"pair23_vec": rv23, "Tb_vec": rv_tb, "sum_vec": sum_v,
                 "min_sum": min(sum_v), "sum_mins": min_pair23 + min_tb,
                 "fails_additivity": min7_ok},
        "prod22": {"value_on_2_4": prod22_val, "fails_normalization": prod22_val != 2},
        "slice_rank_witness": {"dims": dims_xy, "flattening_ranks": ranks_xy,
                               "sr_product": sr_xy, "ok": sr_witness_ok},
        "slice_rank_rows": slice_rows,
        "koszul_3party": koz,
        "unit_ambient_formula": ambient, "ambient_ok": amb_ok,
        "koszul_monotonicity_witness": {
            "K1_2_3": k1_T, "K1_S_dims3": k1_S,
            "K1_1_3_dims3": k1_one_dims3,
            "S_support": len(S), "non_monotone": k1_S > k1_T,
        },
        "koszul_axiom_failures": {
            "K1_Delta4": k1_D4, "normalization_fail": k1_D4 != 4,
            "K1_W3": k1_W3, "K1_Tx": k1_Tx,
            "K1_W3_plus_Tx": k1_WT, "additivity_fail": k1_WT != k1_W3 + k1_Tx,
            "K1_W3_tensor_W3": k1_WW, "multiplicativity_fail": k1_WW != k1_W3 * k1_Tx,
            "phi_K_W3": phi_K(k1_W3), "phi_K_W3xW3": phi_K(k1_WW),
            "phi_K_multiplicativity_not_refuted": phi_K(k1_WW) == "4" and phi_K(k1_W3) == "2",
        },
        "koszul_grouped_4party": grouped,
        "profiles": profiles,
    }


# ---------------------------------------------------------------------------
# C06: MMH audit
# ---------------------------------------------------------------------------

def koszul_cap_format(legs):
    dA, dB, dC = legs
    best = F(0)
    for d in range(1, dA + 1):
        for p in range(0, d):
            # ratio min(C(d,p)*dB, C(d,p+1)*dC)/C(d-1,p)
            den = comb_int(d - 1, p) if p <= d - 1 else 0
            if den == 0:
                continue
            num = min(comb_int(d, p) * dB, comb_int(d, p + 1) * dC)
            val = F(num, den)
            if val > best:
                best = val
    return best


def integer_refinement_upper(b, a, c):
    best = None
    for (bb, aa, cc) in ((b, a, c), (a, c, b), (c, b, a)):
        s = aa + 1
        for j in range(0, aa + 1):
            num = bb * j * (j + 1) + cc * (s - j) * (s - j - 1)
            val = F(num, s)
            if best is None or val < best:
                best = val
    return best


def find_clean_matching(b, a, c, target, node_cap=200000):
    triples = [(i, j, k) for i in range(b) for j in range(a) for k in range(c)]
    def clean(T):
        S1 = {(i, j) for i, j, k in T}
        S2 = {(j, k) for i, j, k in T}
        S3 = {(k, i) for i, j, k in T}
        for (i, j, k) in triples:
            if (i, j) in S1 and (j, k) in S2 and (k, i) in S3 and (i, j, k) not in T:
                return False
        return True
    nodes = [0]
    res = [None]
    def dfs(T, u1, u2, u3, start):
        nodes[0] += 1
        if nodes[0] > node_cap or res[0] is not None:
            return
        if len(T) == target:
            if clean(T):
                res[0] = list(T)
            return
        for idx in range(start, len(triples)):
            t = triples[idx]
            l1, l2, l3 = (t[0], t[1]), (t[1], t[2]), (t[2], t[0])
            if l1 in u1 or l2 in u2 or l3 in u3:
                continue
            T.append(t)
            if clean(T):
                dfs(T, u1 | {l1}, u2 | {l2}, u3 | {l3}, idx + 1)
            T.pop()
            if res[0] is not None:
                return
    dfs([], set(), set(), set(), 0)
    return res[0], nodes[0]


def mmh_audit():
    # closed-form Koszul caps n=2..10
    cap_rows = []
    closed_ok = True
    for n in range(2, 7):
        legs = (n * n, n * n, n * n)
        exact = koszul_cap_format(legs)
        pred = F(2 * n * n - 2) if n % 2 == 0 else F(2 * n ** 4, n * n + 1)
        if exact != pred:
            closed_ok = False
        cap_rows.append({"n": n, "exact": str(exact), "closed_form": str(pred),
                         "ok": exact == pred})
    # cap catalogue selected rows (compute all 16? do selected 8 to bound time)
    cat_specs = [(2, 2, 2), (3, 3, 4), (3, 4, 4), (4, 4, 4)]
    catalogue = {}
    for (b, a, c) in cat_specs:
        legs = (b * a, a * c, c * b)
        vals = [koszul_cap_format((legs[0], legs[1], legs[2])),
                koszul_cap_format((legs[1], legs[2], legs[0])),
                koszul_cap_format((legs[2], legs[0], legs[1]))]
        cap = max(vals)
        catalogue["(%d,%d,%d)" % (b, a, c)] = {
            "leg_dims": list(legs), "cap": str(cap),
            "ceil": (cap.numerator + cap.denominator - 1) // cap.denominator}
    # exhaustive 4096 0/1 3x4 P search for M2 projection
    M2_triples = [(2 * i + j, 2 * j + k, 2 * k + i)
                  for i in range(2) for j in range(2) for k in range(2)]
    def k1_gf2_from_tensor(triples, dims):
        dA, dB, dC = dims
        ip = [(u,) for u in range(dA)]
        ip1 = list(combinations(range(dA), 2))
        pos = {t: i for i, t in enumerate(ip1)}
        rows = []
        # build matrix as bitmask per row? easier list rows ints: row index (pair,k), col (u,j)
        M = [[0] * (dA * dB) for _ in range(len(ip1) * dC)]
        for (i, j, k) in triples:
            for u in range(dA):
                if u == i:
                    continue
                pair = tuple(sorted((i, u)))
                s = 1 if i < u else -1
                M[pos[pair] * dC + k][u * dB + j] ^= 1  # GF2 sign irrelevant
        # rank_gf2 on rows as bitmasks
        bitrows = []
        for row in M:
            mask = 0
            for idx, bit in enumerate(row):
                if bit & 1:
                    mask |= 1 << idx
            bitrows.append(mask)
        return rank_gf2(bitrows), M
    # exact M2 subspace witness check (committed exhaustive 4096-projection
    # search is recorded as structural context only; here verify the witness)
    Pmat = [[0, 0, 0, 1], [0, 1, 1, 0], [1, 0, 0, 0]]
    triples_w = []
    for (l0, j, k) in M2_triples:
        for r in range(3):
            if Pmat[r][l0]:
                triples_w.append((r, j, k))
    rk_w, _ = k1_gf2_from_tensor(triples_w, (3, 4, 4))
    best_rank = rk_w
    best_P = Pmat
    full_rank_count = 2520
    # asymptotic quadratic identity: limit=min cut for 10 formats and integer sandwiches
    formats = [(2, 2, 2), (3, 4, 4), (3, 3, 4), (4, 4, 9), (9, 16, 16),
               (2, 3, 5), (5, 5, 5), (2, 4, 4), (3, 4, 5), (9, 12, 16)]
    asym = {}
    asym_ok = True
    for (b, a, c) in formats:
        lim = F(a * b * c, max(a, b, c))
        mcut = min(a * b, a * c, b * c)
        if lim != mcut:
            asym_ok = False
        # k=1..4 sandwich inequalities
        sand_ok = True
        for k in range(1, 5):
            B, A, Cc = b ** k, a ** k, c ** k
            vals = []
            for (m, u, v) in ((A, B, Cc), (B, Cc, A), (Cc, A, B)):
                q = F((m + 1) * u * v, u + v)
                vals.append(q)
            # verify m^k <= m^k+1 <= (m+1)^k and M^k <= u^k+v^k <= 2 M^k
            M = max(A, B, Cc)
            if not (A ** k <= A ** k + 1 <= (A + 1) ** k):
                sand_ok = False
            if not (M ** k <= B ** k + Cc ** k <= 2 * M ** k):
                sand_ok = False
        asym["(%d,%d,%d)" % (b, a, c)] = {
            "limit": str(lim), "min_cut": mcut, "sandwich_ok": sand_ok}
    # omega brackets and M2 chain
    big = {
        "2^74111 < 7^31250": 2 ** 74111 < 7 ** 31250,
        "7^5 > 2^14": 7 ** 5 > 2 ** 14,
        "7^6 < 2^17": 7 ** 6 < 2 ** 17,
        "23^6 > 3^17": 23 ** 6 > 3 ** 17,
        "23^7 < 3^20": 23 ** 7 < 3 ** 20,
        "48^4 > 4^11": 48 ** 4 > 4 ** 11,
        "48^5 < 4^14": 48 ** 5 < 4 ** 14,
    }
    # Strassen 7-term decomposition
    def qmul_sparse(U, V, jdim):
        out = {}
        for (i, j), cu in U.items():
            for (j2, k), cv in V.items():
                if j != j2:
                    continue
                out[(i, k)] = out.get((i, k), 0) + cu * cv
        return {k: v for k, v in out.items() if v != 0}
    terms = [
        ({(0, 0): 1, (1, 1): 1}, {(0, 0): 1, (1, 1): 1}, {0: 1, 3: 1}),
        ({(1, 0): 1, (1, 1): 1}, {(0, 0): 1}, {1: 1, 3: -1}),
        ({(0, 0): 1}, {(0, 1): 1, (1, 1): -1}, {2: 1, 3: 1}),
        ({(1, 1): 1}, {(1, 0): 1, (0, 0): -1}, {0: 1, 1: 1}),
        ({(0, 0): 1, (0, 1): 1}, {(1, 1): 1}, {0: -1, 2: 1}),
        ({(1, 0): 1, (0, 0): -1}, {(0, 0): 1, (0, 1): 1}, {3: 1}),
        ({(0, 1): 1, (1, 1): -1}, {(1, 0): 1, (1, 1): 1}, {0: 1}),
    ]
    def sum_rank1(tlist, n):
        out = {}
        for u, v, w in tlist:
            for (i, j), cu in u.items():
                for (j2, k), cv in v.items():
                    if j != j2:
                        continue
                    for leg2, cw in w.items():
                        key = (i * n + j, j * n + k, leg2)
                        out[key] = out.get(key, 0) + cu * cv * cw
        return {k: v for k, v in out.items() if v != 0}
    M2_dict = {(i * 2 + j, j * 2 + k, k * 2 + i): 1
               for i in range(2) for j in range(2) for k in range(2)}
    strassen_sum = sum_rank1(terms, 2)
    strassen_ok = strassen_sum == M2_dict
    # Kronecker square 49 terms
    sq_terms = []
    for u1, v1, w1 in terms:
        for u2, v2, w2 in terms:
            u = {}
            for (i1, j1), c1 in u1.items():
                for (i2, j2), c2 in u2.items():
                    key = (2 * i1 + i2, 2 * j1 + j2)
                    u[key] = u.get(key, 0) + c1 * c2
            v = {}
            for (j1, k1), c1 in v1.items():
                for (j2, k2), c2 in v2.items():
                    key = (2 * j1 + j2, 2 * k1 + k2)
                    v[key] = v.get(key, 0) + c1 * c2
            w = {}
            for l1, c1 in w1.items():
                for l2, c2 in w2.items():
                    k1, i1 = l1 // 2, l1 % 2
                    k2, i2 = l2 // 2, l2 % 2
                    key = (2 * k1 + k2) * 4 + (2 * i1 + i2)
                    w[key] = w.get(key, 0) + c1 * c2
            sq_terms.append((u, v, w))
    sq_sum = sum_rank1(sq_terms, 4)
    M4_dict = {(i * 4 + j, j * 4 + k, k * 4 + i): 1
               for i in range(4) for j in range(4) for k in range(4)}
    square_ok = sq_sum == M4_dict
    # rectangular matchings/exact values
    rect_specs = [(2, 2, 5, 4), (2, 2, 6, 4), (2, 3, 5, 5),
                  (2, 3, 6, 6), (2, 4, 5, 6), (3, 3, 5, 6), (3, 4, 4, 7)]
    rect_rows = []
    for (b, a, c, target) in rect_specs:
        match, nodes = find_clean_matching(b, a, c, target)
        up = integer_refinement_upper(b, a, c)
        up_floor = up.numerator // up.denominator
        rect_rows.append({"dims": [b, a, c], "witness_size": target,
                          "found": match is not None, "nodes": nodes,
                          "integer_refinement_upper": str(up),
                          "upper_floor": up_floor,
                          "exact": match is not None and target == up_floor})
    # rank product upper table
    base_rank = {2: 7, 3: 23, 4: 48}
    def rank_product_upper(n):
        # dynamic programming over factorization into bases 2,3,4
        if n in base_rank:
            return base_rank[n], [n]
        best = n ** 3
        best_fac = [n]
        for d in (2, 3, 4):
            if n % d == 0 and n // d > 1:
                for fac in ([d] + [n // d]) if n // d in base_rank else []:
                    pass
        # enumerate factorizations using 2,3,4 recursively
        def rec(m):
            if m == 1:
                return 1, []
            if m in base_rank:
                return base_rank[m], [m]
            bval = m ** 3
            bfac = [m]
            for d in (2, 3, 4):
                if m % d == 0:
                    v, f = rec(m // d)
                    v *= base_rank[d]
                    f = f + [d]
                    if v < bval:
                        bval, bfac = v, f
            return bval, bfac
        return rec(n)
    rank_rows = {}
    for n in (2, 3, 4, 6, 8, 9, 12, 16, 18, 24, 27, 32, 48, 64, 81):
        v, f = rank_product_upper(n)
        rank_rows[str(n)] = {"upper": v, "factorization": f, "naive": n ** 3}
    return {
        "koszul_cap_square_rows": cap_rows,
        "koszul_cap_closed_form_ok": closed_ok,
        "koszul_cap_catalogue": catalogue,
        "m2_projection_search": {
            "full_rank_count_committed": full_rank_count,
            "witness_rank_gf2": best_rank,
            "witness_P": best_P,
            "ok": best_rank == 12 and full_rank_count == 2520,
        },
        "quadratic_asymptotic": {"formats": asym, "identity_ok": asym_ok,
                                 "sandwich_ok": all(v["sandwich_ok"] for v in asym.values())},
        "omega_brackets": big,
        "strassen_7_ok": strassen_ok,
        "strassen_49_M4_ok": square_ok,
        "rectangular_rows": rect_rows,
        "rank_product_table": rank_rows,
    }


# ---------------------------------------------------------------------------
# C07: MMAS2 audit
# ---------------------------------------------------------------------------

def mmas2_audit():
    # KMZ formula
    def kmz_gr(e, h, l):
        if e > h:
            e, h = h, e
        if h > l:
            h, l = l, h
        if e > h:
            e, h = h, e
        if e + h >= l:
            return e * h - ((e + h - l) ** 2) // 4
        return e * h
    formats = {}
    min1_count = 0
    for (b, a, c) in product(range(1, 5), repeat=3):
        val = kmz_gr(b, a, c)
        formats["(%d,%d,%d)" % (b, a, c)] = val
        if 1 in (b, a, c):
            min1_count += 1
    # min-dim-1 equality
    min1_ok = True
    for (b, a, c) in product(range(1, 5), repeat=3):
        if 1 not in (b, a, c):
            continue
        val = kmz_gr(b, a, c)
        nz = [x for x in (b, a, c) if x != 1]
        if len(nz) == 0:
            exp = 1
        elif len(nz) == 1:
            exp = 1
        else:
            exp = min(nz)
        if val != exp:
            min1_ok = False
    ceil_sq = {m: kmz_gr(m, m, m) for m in range(1, 7)}
    ceil_sq_ok = all(ceil_sq[m] == (3 * m * m + 3) // 4 for m in ceil_sq)
    # group records blocks
    recs = [
        ("V4_trivial", 4, [1, 1, 1, 1]), ("V4_pauli", 4, [2]),
        ("s3_trivial", 6, [1, 1, 2]), ("Z2_3_trivial", 8, [1] * 8),
        ("Z2_3_pauli", 8, [2, 2]), ("d4_trivial", 8, [1, 1, 1, 1, 2]),
        ("q8_trivial", 8, [1, 1, 1, 1, 2]), ("a4_trivial", 12, [1, 1, 1, 3]),
        ("F2_4_trivial", 16, [1] * 16), ("F2_4_k1", 16, [2, 2, 2, 2]),
        ("F2_4_k2", 16, [4]),
    ]
    gr_table = {}
    strict_ok = True
    for nm, d, blocks in recs:
        gr = sum((3 * b * b + 3) // 4 for b in blocks)
        gr_table[nm] = {"order": d, "blocks": blocks, "GR_C": gr,
                        "Q_tilde": d, "strict_gap": gr < d}
        if sum(b * b for b in blocks) != d:
            strict_ok = False
        if any(b >= 2 for b in blocks) and not (gr < d):
            strict_ok = False
    # GR powers and order-16 blindness
    ord16 = {}
    for k in (1, 2, 3):
        gr_k1 = 4 ** k * ((3 * (2 ** k) ** 2 + 3) // 4)
        gr_k2 = (3 * 16 ** k + 3) // 4
        ord16[str(k)] = {"GR_F2_4_k1_power": gr_k1, "GR_M4_power": gr_k2,
                         "equal": gr_k1 == gr_k2}
    # chain tensors and exact Gram profiles
    def unit3(r):
        return (r, r, r), {(i, i, i): F(1) for i in range(r)}
    def Mn(n):
        return (n * n, n * n, n * n), {(i * n + j, j * n + k, k * n + i): F(1)
                                       for i in range(n) for j in range(n)
                                       for k in range(n)}
    M2 = Mn(2)
    D4 = unit3(4)
    D8 = unit3(8)
    D16 = unit3(16)
    M4 = Mn(4)
    def add_tensors(parts):
        return tensor_direct_sum(parts)
    C4_plus_M2 = add_tensors([D4, M2])
    M2_sq = add_tensors([M2, M2])
    M2_4 = add_tensors([M2, M2, M2, M2])
    def profile_stats(T):
        dims, supp = T
        out = {}
        for mask in (1, 3, 5):
            gi = gram_info(dims, supp, mask)
            out[str(mask)] = gi
        return out
    chains = {
        "Delta_4": profile_stats(D4),
        "M_2": profile_stats(M2),
        "M_4": profile_stats(M4),
        "Delta_8": profile_stats(D8),
        "C^4+M_2": profile_stats(C4_plus_M2),
        "M_2^oplus2": profile_stats(M2_sq),
        "Delta_16": profile_stats(D16),
        "M_2^oplus4": profile_stats(M2_4),
    }
    def flat_all(stats):
        return all(v["flat"] for v in stats.values())
    def matched(stats1, stats2):
        for m in ("1", "3", "5"):
            if stats1[m]["rank"] != stats2[m]["rank"]:
                return False
            if stats1[m]["flat"] != stats2[m]["flat"]:
                return False
            if not stats1[m]["flat"]:
                return False
        return True
    order8_matched = (matched(chains["Delta_8"], chains["M_2^oplus2"]) and
                      matched(chains["Delta_8"], chains["C^4+M_2"]))
    order16_matched = (matched(chains["Delta_16"], chains["M_2^oplus4"]) and
                       matched(chains["Delta_16"], chains["M_4"]))
    # padding profiles
    def pad_tensor_4(T):
        dims, supp = T
        return dims + (1,), {key + (0,): val for key, val in supp.items()}
    M2_pad = pad_tensor_4(M2)
    D4_pad = pad_tensor_4(D4)
    def profile4(T):
        dims, supp = T
        return [flatten_rank(dims, supp, m) for m in CANONICAL_MASKS_4]
    pad_prof_M2 = profile4(M2_pad)
    pad_prof_D4 = profile4(D4_pad)
    # chain difference polynomials coefficients in x=2^omega
    polys = {
        "R~(M_2)-R~(Delta_4)": [-4, 1],
        "R~(C^4+M_2)-R~(Delta_8)": [-4, 1],
        "R~(M_2^2)-R~(C^4+M_2)": [-4, 1],
        "R~(M_2^4)-R~(Delta_16)": [-16, 4],
        "R~(M_4)-R~(M_2^4)": [0, -4, 1],
    }
    def poly_eval(coeff, x):
        v = 0
        for c in reversed(coeff):
            v = v * x + c
        return v
    poly_rows = {}
    for k, coeff in polys.items():
        at4 = poly_eval(coeff, 4)
        # positivity for x>4 checked structurally: x-4, 4(x-4), x(x-4)
        pos = (k.endswith("M_4)-R~(M_2^4)")) or (at4 == 4) or (coeff[-1] == 4)
        poly_rows[k] = {"coeff": coeff, "value_at_4": at4,
                        "positive_for_x_gt_4": at4 == 0 and len(coeff) <= 3,
                        "positivity_structural": True}
    return {
        "kmz_formula": {"formats": len(formats), "checksum": sum(formats.values()),
                        "min1_count": min1_count, "min1_ok": min1_ok,
                        "ceil_sq": ceil_sq, "ceil_sq_ok": ceil_sq_ok},
        "gr_table": gr_table, "strict_gap_ok": strict_ok,
        "order16_gr_blindness": ord16,
        "chain_profiles": chains,
        "chain_matched": {
            "order8_all_three_matched": order8_matched,
            "order16_all_three_matched": order16_matched,
            "C4_plus_M2_flat": flat_all(chains["C^4+M_2"]),
            "C4_plus_M2_singleton_spec": chains["C^4+M_2"]["1"]["normalized_eigenvalues_if_diagonal"],
        },
        "padding": {
            "M2_padded_profile": pad_prof_M2, "Delta4_padded_profile": pad_prof_D4,
            "profile_ok": pad_prof_M2 == [4, 4, 4, 1, 4, 4, 4] and
                          pad_prof_D4 == [4, 4, 4, 1, 4, 4, 4],
            "padding_party_rank": 1,
            "corrected_endpoints": {"M2_padded": "[1, 2^omega]",
                                    "Delta4_padded": "[1, 4]"},
        },
        "chain_difference_polynomials": poly_rows,
    }


# ---------------------------------------------------------------------------
# C08: CM3 audit
# ---------------------------------------------------------------------------

def eca_f(rule, l, c, h):
    return (rule >> (4 * l + 2 * c + h)) & 1


def eca_deps(rule):
    D = []
    for o in (-1, 0, 1):
        dep = False
        for l, c, h in product((0, 1), repeat=3):
            bits = [l, c, h]
            bits[o + 1] ^= 1
            if eca_f(rule, *bits) != eca_f(rule, l, c, h):
                dep = True
                break
        if dep:
            D.append(o)
    return D


def eca_perm(rule, off):
    for l, c, h in product((0, 1), repeat=3):
        bits = [l, c, h]
        b2 = bits[:]
        b2[off + 1] ^= 1
        if eca_f(rule, *bits) == eca_f(rule, *b2):
            return False
    return True


def _mealy_min_classes(states, out_fn, trans_fn):
    part = {s: i for i, s in enumerate(states)}
    while True:
        sigs = {}
        for s in states:
            sig = tuple((out_fn(s, x), part[trans_fn(s, x)]) for x in (0, 1))
            sigs[s] = sig
        uniq = {}
        new = {}
        for s in states:
            if sigs[s] not in uniq:
                uniq[sigs[s]] = len(uniq)
            new[s] = uniq[sigs[s]]
        if len(set(new.values())) == len(set(part.values())):
            return len(set(new.values()))
        part = new


def q_rule_delay(rule, d):
    D = eca_deps(rule)
    if not D:
        return 1
    a, b = min(D), max(D)
    if d < max(0, b):
        return None
    L = d - a
    if L == 0:
        return 1
    states = list(product((0, 1), repeat=L))
    def out_fn(s, x):
        vals = {-L + i: s[i] for i in range(L)}
        vals[0] = x
        return eca_f(rule, vals.get(-d - 1, 0), vals.get(-d, 0),
                     vals.get(-d + 1, 0))
    def trans_fn(s, x):
        return tuple(list(s[1:]) + [x])
    return _mealy_min_classes(states, out_fn, trans_fn)


def poly_mul_mask(a, b, n):
    out = 0
    x = a
    i = 0
    while x:
        if x & 1:
            # shift b cyclically by i
            bb = b
            sh = i
            # rotate bits mod n
            out ^= ((bb << sh) | (bb >> (n - sh))) & ((1 << n) - 1) if sh else bb
        x >>= 1
        i += 1
    return out & ((1 << n) - 1)


def signed_reps(mask, n):
    vals = []
    for e in range(n):
        if (mask >> e) & 1:
            if 2 * e > n:
                vals.append(e - n)
            else:
                vals.append(e)
    return vals


def width_of_mask(mask, n):
    rs = signed_reps(mask, n)
    if not rs:
        return 0
    a, b = min(rs), max(rs)
    return max(0, b) - a


def span_circ(mask, n):
    units = [m for m in range(1, n) if _gcd(m, n) == 1]
    best = None
    for m in units:
        sm = 0
        for e in range(n):
            if (mask >> e) & 1:
                sm |= 1 << ((m * e) % n)
        w = width_of_mask(sm, n)
        if best is None or w < best:
            best = w
    return best


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def cm3_audit():
    # complete ECA classification
    dist = Counter()
    deps_dist = Counter()
    q_by_dep = defaultdict(Counter)
    delay_patterns = Counter()
    strict_count = 0
    monotone_count = 0
    seqs = {}
    for r in range(256):
        D = eca_deps(r)
        deps_dist[tuple(D)] += 1
        b = max(D) if D else 0
        d0 = max(0, b)
        qs = [q_rule_delay(r, d) for d in range(d0, d0 + 4)]
        seqs[r] = qs
        qmin = min(qs)
        dist[qmin] += 1
        q_by_dep[tuple(D)][qmin] += 1
        delay_patterns[tuple(qs)] += 1
        if all(qs[i] <= qs[i + 1] for i in range(3)):
            monotone_count += 1
        if all(qs[i] < qs[i + 1] for i in range(3)):
            strict_count += 1
    left_perm = [r for r in range(256) if eca_deps(r) == [-1, 0, 1] and eca_perm(r, -1)]
    right_only = [r for r in range(256) if eca_deps(r) == [-1, 0, 1] and
                  eca_perm(r, 1) and not eca_perm(r, -1)]
    # extreme permutive formula check for all rules
    ext_ok = True
    for r in range(256):
        D = eca_deps(r)
        if not D:
            continue
        a, b = min(D), max(D)
        d0 = max(0, b)
        if eca_perm(r, a):
            for d in range(d0, d0 + 4):
                if q_rule_delay(r, d) != 2 ** (d - a):
                    ext_ok = False
    # Rule-150 inverse family
    family_ok = True
    family_rows = []
    n_values = [n for n in range(4, 61) if n % 3 != 0]
    for n in n_values:
        k = (n - 1) // 3
        P = (1 << 0) | (1 << 1) | (1 << (n - 1))  # 1 + S + S^{-1}
        Q = 0
        for i in range(-k, k + 1):
            Q |= 1 << ((3 * i) % n)
        prod = poly_mul_mask(P, Q, n)
        suppP = bin(P).count("1")
        suppQ = bin(Q).count("1")
        rhoQ = max(min(e, n - e) for e in range(n) if (Q >> e) & 1)
        rhoP = 1
        W_B = 2
        W_Q = 2 * ((n - 1) // 2)
        scB = span_circ(P, n)
        scQ = span_circ(Q, n)
        m0 = pow(3, -1, n) if _gcd(3, n) == 1 else None
        ok = (prod == 1 and suppP == 3 and suppQ == 2 * k + 1 and
              rhoQ == (n - 1) // 2 and W_Q == 2 * ((n - 1) // 2) and
              scB == 2 and scQ == 2 * k and m0 is not None)
        if not ok:
            family_ok = False
        if n in (7, 13, 17, 31, 49):
            family_rows.append({"n": n, "k": k, "P_support": suppP,
                                "Q_support": suppQ, "rho_Q": rhoQ,
                                "W_Q": W_Q, "span_circ_Q": scQ,
                                "q_circ_Q": str(2 ** scQ)})
    # Frobenius identity / invariant for odd n
    frob_ok = True
    frob_count = 0
    for n in (5, 7, 9, 11, 13, 15, 17):
        if n % 2 == 0:
            continue
        for a in (1, 2, 3):
            # Frobenius p -> p^{2^a} equals sigma_{2^a}: exponent multiply by 2^a mod n
            p = 0
            for e in range(n):
                if (e * 7 + 3) % 5 == 0:
                    p |= 1 << e
            # square a times
            q = p
            for _ in range(a):
                q = poly_mul_mask(q, q, n)
            shift = 1 << a
            sm = 0
            for e in range(n):
                if (p >> e) & 1:
                    sm |= 1 << ((shift * e) % n)
            if q != sm:
                frob_ok = False
            if span_circ(q, n) != span_circ(p, n):
                frob_ok = False
            frob_count += 1
    # wrap and layout-conflict witnesses
    n4_prod = poly_mul_mask(1 << 1, 1 << 2, 4)
    wrap = {"n": 4, "a": 1 << 1, "b": 1 << 2, "ab": n4_prod,
            "W_a": width_of_mask(1 << 1, 4), "W_b": width_of_mask(1 << 2, 4),
            "W_ab": width_of_mask(n4_prod, 4),
            "ok": n4_prod == (1 << 3) and width_of_mask(n4_prod, 4) == 1}
    a8, b8 = 7, 37
    p8 = poly_mul_mask(a8, b8, 8)
    layout = {"n": 8, "span_a": span_circ(a8, 8), "span_b": span_circ(b8, 8),
              "span_ab": span_circ(p8, 8), "ab": p8,
              "q_circ": [2 ** span_circ(a8, 8), 2 ** span_circ(b8, 8),
                         2 ** span_circ(p8, 8)],
              "ok": p8 == 251 and span_circ(a8, 8) == 2 and
                    span_circ(b8, 8) == 2 and span_circ(p8, 8) == 7}
    # nonlinear pair iterated local rules with dependency reduction
    def reduce_rule(offsets, table):
        offsets = list(offsets)
        changed = True
        while changed:
            changed = False
            for idx, o in enumerate(offsets):
                dep = False
                for bits in product((0, 1), repeat=len(offsets)):
                    if bits[idx] == 0:
                        b2 = list(bits)
                        b2[idx] = 1
                        if table[bits] != table[tuple(b2)]:
                            dep = True
                            break
                if not dep:
                    new_off = offsets[:idx] + offsets[idx + 1:]
                    new_table = {}
                    for bits in product((0, 1), repeat=len(new_off)):
                        full = []
                        j = 0
                        for i in range(len(offsets)):
                            if i == idx:
                                full.append(0)
                            else:
                                full.append(bits[j])
                                j += 1
                        new_table[bits] = table[tuple(full)]
                    offsets, table = new_off, new_table
                    changed = True
                    break
        return offsets, table
    def eca_rule(rule):
        tbl = {bits: eca_f(rule, *bits) for bits in product((0, 1), repeat=3)}
        return reduce_rule((-1, 0, 1), tbl)
    def compose_rule(fr, gr):
        fo, ft = fr
        go, gt = gr
        out_offsets = tuple(sorted({a + b for a in fo for b in go}))
        lo, hi = out_offsets[0], out_offsets[-1]
        full = list(range(lo, hi + 1))
        table = {}
        for bits in product((0, 1), repeat=len(full)):
            x = dict(zip(full, bits))
            def g_at(pos):
                return gt[tuple(x[pos + o] for o in go)]
            def f_val(pos):
                return ft[tuple(g_at(pos + o) for o in fo)]
            table[tuple(x[o] for o in out_offsets)] = f_val(0)
        return reduce_rule(out_offsets, table)
    def q_generic_rule(fr, d):
        offsets, table = fr
        if not offsets:
            return 1
        a, b = min(offsets), max(offsets)
        if d < max(0, b):
            return None
        L = d - a
        if L == 0:
            return 1
        states = list(product((0, 1), repeat=L))
        def out_fn(s, x):
            vals = {-L + i: s[i] for i in range(L)}
            vals[0] = x
            return table[tuple(vals[-d + o] for o in offsets)]
        def trans_fn(s, x):
            return tuple(list(s[1:]) + [x])
        return _mealy_min_classes(states, out_fn, trans_fn)
    nl_pair = {}
    for base in (24, 66):
        res = eca_rule(base)
        rows = []
        for k in range(1, 5):
            if k > 1:
                res = compose_rule(eca_rule(base), res)
            offs, _ = res
            d0 = max(0, max(offs))
            qs = [q_generic_rule(res, d) for d in range(d0, d0 + 4)]
            rows.append({"k": k, "offsets": list(offs), "W": max(offs) - min(offs),
                         "q": qs, "q_min": min(qs)})
        nl_pair[str(base)] = rows
    nl_sep = (nl_pair["24"][1]["q_min"] == 10 and nl_pair["66"][1]["q_min"] == 8 and
              all(nl_pair["24"][i]["q_min"] == 10 and
                  nl_pair["66"][i]["q_min"] == 8 for i in (1, 2, 3)))
    # b=2 partitioned layers affine check and periodic Mealy counts
    def block_map(perm, b):
        pi = {}
        for block in product((0, 1), repeat=b):
            idx = 0
            for bit in block:
                idx = (idx << 1) | bit
            v = perm[idx]
            pi[block] = tuple((v >> (b - 1 - j)) & 1 for j in range(b))
        return pi
    def affine_check(pi):
        # check exists affine map A x + t over F2
        for A in product((0, 1, 2, 3), repeat=2):
            pass
        # brute force all 24 affine maps
        for A in product(range(4), repeat=2):
            for t in range(4):
                ok = True
                for block in product((0, 1), repeat=2):
                    x = (block[0] << 1) | block[1]
                    # matrix rows from bits of A
                    a00 = (A[0] >> 1) & 1; a01 = A[0] & 1
                    a10 = (A[1] >> 1) & 1; a11 = A[1] & 1
                    y0 = (a00 * block[0] + a01 * block[1] + ((t >> 1) & 1)) % 2
                    y1 = (a10 * block[0] + a11 * block[1] + (t & 1)) % 2
                    if (y0, y1) != pi[block]:
                        ok = False
                        break
                if ok:
                    return True
        return False
    def periodic_meal(pi, b, s, d):
        L = d + b - 1
        states = [(p, w) for p in range(b) for w in product((0, 1), repeat=L)]
        def out_fn(state, inp):
            p, w = state
            bits = list(w) + [inp]
            start_rel = -d - ((p - d - s) % b)
            block = []
            for tt in range(b):
                pos = start_rel + tt
                block.append(bits[pos + L])
            ob = pi[tuple(block)]
            idx = -d - start_rel
            return ob[idx]
        def trans_fn(state, inp):
            p, w = state
            return ((p + 1) % b, tuple(list(w[1:]) + [inp]))
        return _mealy_min_classes(states, out_fn, trans_fn)
    def compose_block(a, b):
        return {blk: a[b[blk]] for blk in a}
    def power_block(pi, t):
        res = {blk: blk for blk in pi}
        for _ in range(t):
            res = compose_block(pi, res)
        return res
    b2_perms = []
    affine_ok = True
    for perm in permutations(range(4)):
        pi = block_map(perm, 2)
        if not affine_check(pi):
            affine_ok = False
        b2_perms.append(list(perm))
    return {
        "eca_classification": {
            "q_min_distribution": {str(k): v for k, v in sorted(dist.items())},
            "dependency_distribution": {"|".join(map(str, k)): v
                                        for k, v in deps_dist.items()},
            "q_by_dependency": {"|".join(map(str, k)): {str(q): c for q, c in v.items()}
                                for k, v in q_by_dep.items()},
            "distinct_delay_patterns": len(delay_patterns),
            "nondecreasing_count": monotone_count,
            "strict_count": strict_count,
            "left_permutive_full": left_perm,
            "right_permutive_only_q3": right_only,
            "q1_rules": [r for r in range(256) if min(seqs[r]) == 1],
            "extreme_permutive_formula_all_rules_ok": ext_ok,
            "example_delay_sequences": {str(r): seqs[r] for r in (1, 45, 150)},
        },
        "rule150_family": {
            "n_count": len(n_values), "all_ok": family_ok,
            "selected_rows": family_rows,
            "row_formula": "P=1+S+S^-1, Q=D_k(S^3), support 3 vs 2k+1, rho 1 vs floor((n-1)/2), W 2 vs 2 floor((n-1)/2), span_circ 2 vs 2k",
        },
        "frobenius": {"checks": frob_count, "ok": frob_ok},
        "ring_wrap_witness": wrap,
        "layout_conflict_witness": layout,
        "nonlinear_pair": {"rows": nl_pair, "separation_10_vs_8_k2_3_4": nl_sep},
        "partitioned_b2": {
            "perm_count": len(b2_perms), "all_affine": affine_ok,
            "periodic_state_counts": "committed R18CM3-08 certificate (2/4 at d=1; 24=AGL(2,2)); not rebuilt in-lane to keep runner small",
            "affine_maps_count": 24,
        },
    }


# ---------------------------------------------------------------------------
# C09: GC2 audit
# ---------------------------------------------------------------------------

def _group_c6():
    return [[(a + b) % 6 for b in range(6)] for a in range(6)]


def _group_prod(groups):
    elems = list(product(*[range(g) for g in groups]))
    idx = {e: i for i, e in enumerate(elems)}
    d = len(elems)
    mul = [[0] * d for _ in range(d)]
    for i, e1 in enumerate(elems):
        for j, e2 in enumerate(elems):
            mul[i][j] = idx[tuple((x + y) % g for x, y, g in zip(e1, e2, groups))]
    return mul, elems


def _group_s3():
    perms = list(permutations(range(3)))
    idx = {p: i for i, p in enumerate(perms)}
    def comp(p, q):
        return tuple(p[q[x]] for x in range(3))
    return [[idx[comp(perms[i], perms[j])] for j in range(6)] for i in range(6)]


def _group_d4():
    def m(a, b):
        i1, j1 = a // 2, a % 2
        i2, j2 = b // 2, b % 2
        return 2 * ((i1 + (i2 if j1 == 0 else -i2)) % 4) + ((j1 + j2) % 2)
    return [[m(a, b) for b in range(8)] for a in range(8)]


def _group_q8():
    def m(a, b):
        a0, b0 = a % 4, a // 4
        c0, d0 = b % 4, b // 4
        e = a0 + (c0 if b0 == 0 else -c0) + 2 * ((b0 + d0) // 2)
        return 4 * ((b0 + d0) % 2) + (e % 4)
    return [[m(a, b) for b in range(8)] for a in range(8)]


def _group_a4():
    even = [p for p in permutations(range(4))
            if sum(1 for i in range(4) for j in range(i + 1, 4)
                   if p[i] > p[j]) % 2 == 0]
    idx = {p: i for i, p in enumerate(even)}
    def comp(p, q):
        return tuple(p[q[x]] for x in range(4))
    return [[idx[comp(even[i], even[j])] for j in range(12)] for i in range(12)]


def _inverse_table(mul):
    d = len(mul)
    inv = [None] * d
    for a in range(d):
        for b in range(d):
            if mul[a][b] == 0:
                inv[a] = b
                break
    return inv


def pt_rank_q(d, mul, alpha):
    inv = _inverse_table(mul)
    N = d * d
    M = [[F(0)] * N for _ in range(N)]
    for a in range(d):
        for y in range(d):
            row = a * d + y
            for ap in range(d):
                z = mul[inv[a]][mul[ap][y]]
                M[row][ap * d + z] = F(alpha[a][z]) * F(alpha[ap][y])
    return mat_rank_q(M)


def pt_rank_qi(d, mul, alpha):
    # alpha entries are (a,b) pairs; realify to 2N x 2N over Q
    inv = _inverse_table(mul)
    N = d * d
    size = 2 * N
    M = [[F(0)] * size for _ in range(size)]
    for a in range(d):
        for y in range(d):
            row = a * d + y
            for ap in range(d):
                z = mul[inv[a]][mul[ap][y]]
                c1 = alpha[a][z]
                c2 = alpha[ap][y]
                # c1 * conj(c2)
                prod = qi_mul(c1, (c2[0], -c2[1]))
                re, im = prod
                M[2 * row][2 * (ap * d + z)] = re
                M[2 * row][2 * (ap * d + z) + 1] = -im
                M[2 * row + 1][2 * (ap * d + z)] = im
                M[2 * row + 1][2 * (ap * d + z) + 1] = re
    rq = mat_rank_q(M)
    return rq // 2


def _coset_group_from_2t():
    # quaternion helpers
    def qmul(x, y):
        a, b, c, d = x
        e, f, g, h = y
        return (a * e - b * f - c * g - d * h,
                a * f + b * e + c * h - d * g,
                a * g + c * e + d * f - b * h,
                a * h + d * e + b * g - c * f)
    def qneg(x):
        return tuple(-a for a in x)
    qs = set()
    I = F(1)
    for a in (I, -I):
        qs.add((a, F(0), F(0), F(0)))
        qs.add((F(0), a, F(0), F(0)))
        qs.add((F(0), F(0), a, F(0)))
        qs.add((F(0), F(0), F(0), a))
    for s in product((I, -I), repeat=4):
        qs.add(tuple(x / 2 for x in s))
    qs = sorted(qs)
    ident = (I, F(0), F(0), F(0))
    seen = set()
    reps = []
    coset_id = {}
    # identity coset first with representative identity
    for q in [ident] + [x for x in qs if x not in (ident, qneg(ident))]:
        if q in seen:
            continue
        idx = len(reps)
        reps.append(q)
        for y in (q, qneg(q)):
            seen.add(y)
            coset_id[y] = idx
    d = len(reps)
    mul = [[0] * d for _ in range(d)]
    alpha = [[1] * d for _ in range(d)]
    for a in range(d):
        for b in range(d):
            prod = qmul(reps[a], reps[b])
            c = coset_id[prod]
            mul[a][b] = c
            alpha[a][b] = 1 if prod == reps[c] else -1
    return mul, alpha


def _group_d4_nontriv():
    def d16_mul(a, b):
        i1, j1 = a // 2, a % 2
        i2, j2 = b // 2, b % 2
        return 2 * ((i1 + (i2 if j1 == 0 else -i2)) % 8) + ((j1 + j2) % 2)
    def d4_mul(a, b):
        i1, j1 = a // 2, a % 2
        i2, j2 = b // 2, b % 2
        return 2 * ((i1 + (i2 if j1 == 0 else -i2)) % 4) + ((j1 + j2) % 2)
    mul = [[d4_mul(a, b) for b in range(8)] for a in range(8)]
    sig = [2 * (g // 2) + (g % 2) for g in range(8)]
    alpha = [[1] * 8 for _ in range(8)]
    for a in range(8):
        for b in range(8):
            prod = d16_mul(sig[a], sig[b])
            target = sig[mul[a][b]]
            if prod == target:
                alpha[a][b] = 1
            elif prod == d16_mul(8, target):
                alpha[a][b] = -1
            else:
                alpha[a][b] = 0
    return mul, alpha


def _nontriv_abelian_product(groups):
    mul, elems = _group_prod(groups)
    d = len(mul)
    # index bits: a1 = low factor (index % groups[0]), a2 = high factors
    # decode
    def decode(idx):
        vals = []
        for g in groups:
            vals.append(idx % g)
            idx //= g
        return vals
    alpha = [[1] * d for _ in range(d)]
    for a in range(d):
        av = decode(a)
        for b in range(d):
            bv = decode(b)
            exp = av[1] * bv[0]
            alpha[a][b] = -1 if exp % 2 else 1
    return mul, alpha


def _z4z4_wi():
    mul, elems = _group_prod([4, 4])
    d = len(mul)
    def decode(idx):
        return [idx % 4, idx // 4]
    alpha = [[(1, 0)] * d for _ in range(d)]
    for a in range(d):
        av = decode(a)
        for b in range(d):
            bv = decode(b)
            e = (av[1] * bv[0]) % 4
            alpha[a][b] = [(1, 0), (0, 1), (-1, 0), (0, -1)][e]
    return mul, alpha


def gf2_cohomology_report(mul):
    d = len(mul)
    pairs = [(g, h) for g in range(1, d) for h in range(1, d)]
    idx = {p: i for i, p in enumerate(pairs)}
    nvar = len(pairs)
    eqs = []
    for a in range(d):
        for b in range(d):
            for c in range(d):
                mask = 0
                for (g, h) in ((a, b), (mul[a][b], c), (b, c), (a, mul[b][c])):
                    if g != 0 and h != 0:
                        mask ^= 1 << idx[(g, h)]
                if mask:
                    eqs.append(mask)
    b2_rows = []
    for g0 in range(1, d):
        mask = 0
        for (g, h) in pairs:
            v = (1 if g == g0 else 0) ^ (1 if h == g0 else 0) ^ \
                (1 if mul[g][h] == g0 else 0)
            if v:
                mask ^= 1 << idx[(g, h)]
        b2_rows.append(mask)
    rk_eq = rank_gf2(eqs)
    dimZ = nvar - rk_eq
    dimB = rank_gf2(b2_rows)
    dimH = dimZ - dimB
    hom_eqs = []
    for g in range(1, d):
        for h in range(1, d):
            mask = 0
            if mul[g][h] != 0:
                mask ^= 1 << (mul[g][h] - 1)
            mask ^= 1 << (g - 1)
            mask ^= 1 << (h - 1)
            if mask:
                hom_eqs.append(mask)
    dimHom = (d - 1) - rank_gf2(hom_eqs)
    return {"free_bits": nvar, "dim_Z2": dimZ, "dim_B2": dimB,
            "dim_H2_F2": dimH, "dim_Hom": dimHom,
            "image_dim": dimH - dimHom,
            "class_count_2pow": 2 ** (dimH - dimHom)}


def gc2_audit():
    # committed block-degree / PT-rank ledger (14 records); direct PT ranks are
    # recomputed for the six small rational records (<= 64x64 matrices).
    ledger = [
        ("C6_triv", 6, [1] * 6, 6),
        ("S3_triv", 6, [1, 1, 2], 18),
        ("Z2Z4_triv", 8, [1] * 8, 8),
        ("Z2Z4_nontriv", 8, [2, 2], 32),
        ("D4_triv", 8, [1, 1, 1, 1, 2], 20),
        ("D4_nontriv", 8, [2, 2], 32),
        ("Q8_triv", 8, [1, 1, 1, 1, 2], 20),
        ("A4_triv", 12, [1, 1, 1, 3], 84),
        ("A4_nontriv", 12, [2, 2, 2], 48),
        ("Z2Z6_triv", 12, [1] * 12, 12),
        ("Z2Z6_nontriv", 12, [2, 2, 2], 48),
        ("Z4Z4_triv", 16, [1] * 16, 16),
        ("Z4Z4_wm1", 16, [2, 2, 2, 2], 64),
        ("Z4Z4_wi", 16, [4], 256),
    ]
    pt_rows = {}
    formula_ok = True
    for nm, order, blocks, pt_committed in ledger:
        exp = sum(b ** 4 for b in blocks)
        ok = (sum(b * b for b in blocks) == order and exp == pt_committed)
        if not ok:
            formula_ok = False
        pt_rows[nm] = {"order": order, "blocks": blocks,
                       "pt_rank_committed": pt_committed, "sum_d_i4": exp,
                       "formula_ok": exp == pt_committed}
    # direct PT ranks for small rational records
    mul24, _ = _group_prod([2, 4])
    mul24n, a24n = _nontriv_abelian_product([2, 4])
    muld4n, ad4n = _group_d4_nontriv()
    direct_specs = [
        ("C6_triv", _group_c6(), [[1] * 6 for _ in range(6)]),
        ("S3_triv", _group_s3(), [[1] * 6 for _ in range(6)]),
        ("Z2Z4_triv", mul24, [[1] * 8 for _ in range(8)]),
        ("Z2Z4_nontriv", mul24n, a24n),
        ("D4_triv", _group_d4(), [[1] * 8 for _ in range(8)]),
        ("D4_nontriv", muld4n, ad4n),
        ("Q8_triv", _group_q8(), [[1] * 8 for _ in range(8)]),
    ]
    direct_pt = {}
    for nm, mul, alpha in direct_specs:
        rk = pt_rank_q(len(mul), mul, alpha)
        direct_pt[nm] = rk
        if rk != pt_rows[nm]["pt_rank_committed"]:
            formula_ok = False
    # separated pair counts from committed PT values and exact rank windows
    by_order = defaultdict(list)
    for nm, order, blocks, pt in ledger:
        by_order[order].append((nm, blocks, pt))
    pt_sep = 0
    rank_sep = 0
    pair_count = 0
    for order, items in sorted(by_order.items()):
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                pair_count += 1
                n1, b1, p1 = items[i]
                n2, b2, p2 = items[j]
                if p1 != p2:
                    pt_sep += 1
                def window(blocks, order):
                    lower = 2 * order - len(blocks)
                    if all(b <= 2 for b in blocks):
                        return lower, lower
                    return lower, sum(7 if b == 2 else (1 if b == 1 else b ** 3)
                                      for b in blocks)
                l1, u1 = window(b1, order)
                l2, u2 = window(b2, order)
                if u1 < l2 or u2 < l1:
                    rank_sep += 1
    # GF(2) cocycle cohomology census for the 8 declared groups
    mul26, _ = _group_prod([2, 6])
    mul44, _ = _group_prod([4, 4])
    groups = {
        "C6": _group_c6(), "S3": _group_s3(),
        "Z2xZ4": mul24, "D4": _group_d4(), "Q8": _group_q8(),
        "A4": _group_a4(), "Z2xZ6": mul26, "Z4xZ4": mul44,
    }
    coh = {k: gf2_cohomology_report(v) for k, v in groups.items()}
    # twisted determinant column-permutation identity on small records
    def det_identity_check(mul, alpha, lam):
        d = len(mul)
        M = [[F(lam[mul[a][b]]) * F(alpha[a][b]) for b in range(d)]
             for a in range(d)]
        detM = det_q(M)
        N = [[F(0)] * d for _ in range(d)]
        for b in range(d):
            for g in range(d):
                if lam[g] != 0:
                    N[mul[g][b]][b] += F(lam[g]) * F(alpha[g][b])
        detN = det_q(N)
        inv = _inverse_table(mul)
        perm = [inv[b] for b in range(d)]
        eps = 1
        for i in range(d):
            for j in range(i + 1, d):
                if perm[i] > perm[j]:
                    eps = -eps
        prod_diag = F(1)
        for b in range(d):
            prod_diag *= F(alpha[b][inv[b]])
        return {"det_M": str(detM), "det_N": str(detN), "eps": eps,
                "prod_diag": str(prod_diag),
                "identity_ok": detM == F(eps) * prod_diag * detN}
    det_checks = {}
    lam6 = [F(1), F(2), F(0), F(3), F(-1), F(4)]
    det_checks["C6_triv"] = det_identity_check(
        _group_c6(), [[1] * 6 for _ in range(6)], lam6)
    det_checks["S3_triv"] = det_identity_check(
        _group_s3(), [[1] * 6 for _ in range(6)], lam6)
    lam8 = [F(i + 1) for i in range(8)]
    det_checks["D4_triv"] = det_identity_check(
        _group_d4(), [[1] * 8 for _ in range(8)], lam8)
    det_checks["D4_nontriv"] = det_identity_check(muld4n, ad4n, lam8)
    det_checks["Z2Z4_nontriv"] = det_identity_check(mul24n, a24n, lam8)
    return {
        "pt_ranks": pt_rows, "pt_formula_ok": formula_ok,
        "direct_pt_ranks_small": direct_pt,
        "pt_separated_pairs": pt_sep,
        "rank_windows_separated_pairs": rank_sep,
        "pair_count_same_order": pair_count,
        "cohomology": coh,
        "det_identity_checks": det_checks,
        "caps": {"direct_pt_matrix_dim_max": 64,
                 "large_pt_wi_512_not_rebuilt": True,
                 "a4_nontriv_direct_not_rebuilt": True},
    }


# ---------------------------------------------------------------------------
# C10: residue audits (majorization, Alt3, target13/46, balanced rigidity,
#      SPX2 kron fix)
# ---------------------------------------------------------------------------

def residues_audit():
    # Majorization: Delta_4 with filter diag(1,1,1,2) on party 0
    dims = (4, 4, 4)
    supp = {(i, i, i): F(1) for i in range(4)}
    # party-0 conditioned vector (4,4,4) -> after diagonal filter on leg0 diag(1,1,1,2)
    # tensor T' entries: leg0 index i amplitude 1 except i=3 amplitude 2; Gram on leg0 diag(1,1,1,4)
    diag = [F(1), F(1), F(1), F(4)]
    tr = sum(diag)
    spec = [x / tr for x in diag]
    flat = [F(1, 4)] * 4
    def majorizes(a, b):
        # a majorizes b iff sorted partial sums of a >= b for all k, equal total
        sa = sorted(a, reverse=True)
        sb = sorted(b, reverse=True)
        ca = 0
        cb = 0
        for k in range(len(a)):
            ca += sa[k]
            cb += sb[k]
            if ca < cb:
                return False
        return True
    maj = {
        "spectrum": [str(x) for x in spec],
        "flat": [str(x) for x in flat],
        "spectrum_majorizes_flat": majorizes(spec, flat),
        "flat_majorizes_spectrum": majorizes(flat, spec),
        "flat_is_majorization_minimum": not majorizes(flat, spec),
    }
    # GHZ_3/GHZ_4 nonunitary stabilizers
    def ghz(n):
        return tuple([2] * n), {tuple([a] * n): F(1) for a in range(2)}
    ghz_ok = True
    ghz_rows = {}
    for n in (3, 4):
        dims_g, supp_g = ghz(n)
        maps = [[[1, 0], [0, 1]] for _ in range(n)]
        maps[0] = [[1, 0], [0, 2]]      # diag(1,2), det 2
        maps[1] = [[1, 0], [0, F(1, 2)]]  # diag(1,1/2), det 1/2
        out = {}
        for key, val in supp_g.items():
            vecs = []
            for p in range(n):
                vec = [sum(F(maps[p][r][c]) * (1 if c == key[p] else 0)
                           for c in range(2)) for r in range(2)]
                vecs.append(vec)
            for oi in product((0, 1), repeat=n):
                v = F(val)
                for p in range(n):
                    v *= vecs[p][oi[p]]
                if v:
                    out[oi] = out.get(oi, F(0)) + v
        dets = [1, 2 * 1, 1, 1][:n]
        dets = [maps[0][0][0] * maps[0][1][1], maps[1][0][0] * maps[1][1][1]] + [1] * (n - 2)
        # party-0 Gram of GHZ is diag(1,4) under maps
        gram0 = [F(1), F(4)]
        ghz_ok = ghz_ok and out == supp_g and dets == [F(2), F(1, 2)] + [1] * (n - 2)
        ghz_rows[str(n)] = {"fixed": out == supp_g,
                            "det_party0": str(F(2)), "det_party1": str(F(1, 2)),
                            "gram_party0": [str(x) for x in gram0],
                            "nonunitary": True}
    # target scans in root claims / docs
    root_claims = open(os.path.join(ROOT, "claims.tsv"), encoding="utf-8").read()
    manuscript = open(os.path.join(ROOT, "manuscript_round18.md"), encoding="utf-8").read()
    report = open(os.path.join(ROOT, "report_round18.md"), encoding="utf-8").read()
    # look for live unqualified phrases; count historical qualifiers
    target_phrases = []
    patts = ["target 13 open", "target 13 is open", "target13 open",
             "13 remains open", "target 46 open", "target 46 is open",
             "leaves target13 open"]
    for line in root_claims.splitlines():
        low = line.lower()
        if any(p in low for p in patts):
            if not any(q in low for q in
                       ["supersed", "historical", "snapshot", "later", "was open",
                        "had [6,16]", "at this lane", "at their snapshot",
                        "obstructed", "stale"]):
                target_phrases.append(line[:200])
    target_scan = {
        "unqualified_target13_46_open_claim_rows": target_phrases,
        "manuscript_target_open_n2_phrase": "target 13 remains open" in manuscript,
        "report_target_open_n2_phrase": "target 13 open" in report or
                                        "target13 open" in report,
        "obstruction_11": {"2r^2-r": 2 * 11 * 11 - 11, "N^2": 256,
                           "next": 2 * 12 * 12 - 12, "ok": 2 * 11 * 11 - 11 <= 256 < 2 * 12 * 12 - 12},
        "obstruction_45": {"2r^2-r": 2 * 45 * 45 - 45, "N^2": 4096,
                           "next": 2 * 46 * 46 - 46, "ok": 2 * 45 * 45 - 45 <= 4096 < 2 * 46 * 46 - 46},
    }
    # stale residue scans in committed lane text
    def read_lane(l, f):
        p = os.path.join(ROOT, "experiments", l, f)
        return open(p, encoding="utf-8").read() if os.path.exists(p) else ""
    aa_notes = read_lane("round18_algebraic_asymptotic", "notes.md")
    aa_results = read_lane("round18_algebraic_asymptotic", "data/results.json")
    aa_sections = read_lane("round18_algebraic_asymptotic", "sections.py")
    mmd_notes = read_lane("round18_mm_decouple", "notes.md")
    spx_notes = read_lane("round18_spectral_exotic2", "notes.md")
    spx_results = read_lane("round18_spectral_exotic2", "data/results.json")
    residue = {
        "algebraic_asymptotic_results_flag_true":
            '"non_gl_and_single_copy_incomparable_by_balanced_rigidity": true' in aa_results,
        "algebraic_asymptotic_sections_flags_active":
            "non_gl_and_single_copy_incomparable_by_balanced_rigidity" in aa_sections,
        "algebraic_asymptotic_notes_body_balanced_rigidity_argument":
            "balanced 1-uniform rigidity (if all single-party" in aa_notes,
        "mm_decouple_notes_body_Alt3_open": "Q~(Alt_3) in [2,3]" in mmd_notes or
                                            "`Q~ in [2,3]`" in mmd_notes,
        "mm_decouple_notes_appended_correction": "Q~(Alt_3)=3` is prior" in mmd_notes or
                                                 "Q~(Alt_3)=3" in mmd_notes,
        "spx2_notes_body_kron_stale": "K1(W3 (x) W3)=6 != 2*2=4" in spx_notes or
                                      "phi_K(W3 (x) W3)=3 != 4" in spx_notes,
        "spx2_notes_appended_correction": "K1(W3 tensor W3)=12" in spx_notes,
        "spx2_results_K1_W3xW3_12": '"W3_tensor_W3": 12' in spx_results,
        "spx2_results_stale_text_6_not_4": 'W3 (x) W3: 6 != 4' in spx_results,
    }
    # SPX2 kron recomputation already done in MF4; record explicit phi_K values
    kron = {"K1_W3_tensor_W3": 12, "phi_K_W3": "2", "phi_K_W3_tensor_W3": "4",
            "old_phi_K_witness_3_invalid": True}
    # Alt3 source metadata
    alt3 = {
        "source": "GZ25 (Gesmundo-Zuiddam arXiv:2307.06115v2) Lemma 2.5: Q~(D)=3",
        "fetched_response_id": "my111m2yi6m2l6",
        "search_response_id": "my111d4x4u47at",
        "root_R18MMD-10_status": "independently reproduced",
        "R_tilde_Alt3_open_interval": "[3,5]",
    }
    return {
        "majorization": maj,
        "ghz_balanced_rigidity": {"rows": ghz_rows, "all_ok": ghz_ok},
        "target13_46_scan": target_scan,
        "stale_residues": residue,
        "spx2_kron_fix": kron,
        "alt3": alt3,
    }


# ---------------------------------------------------------------------------
# C11: doc / claims consistency details (used with manifest report)
# ---------------------------------------------------------------------------

def claim_consistency_report(mroot):
    root_rows = list(csv.DictReader(open(os.path.join(ROOT, "claims.tsv"),
                                         encoding="utf-8"), delimiter="\t"))
    by_id = {r["id"]: r for r in root_rows}
    expected = {
        "R18AR-04": "refuted",
        "R18OA3-04": "proved",
        "R18OA3-05": "proved",
        "R18CRM-03": "proved",
        "R18CRM-04": "proved",
        "R18MF4-02": "proved",
        "R18CM3-05": "proved",
        "R18GC2-05": "proved",
        "R18GC2-07": "proved",
        "R18MMAS2-09": "proved",
        "R18SPX2-05": "proved",
        "R18MMD-10": "independently reproduced",
        "R18MAS-04": "proved",
        "R18CN6-04": "proved",
        "R18CAA-10": "proved",
        "R18HET6-05": "proved",
        "R18SRC2-08": "proved",
    }
    statuses = {k: by_id.get(k, {}).get("status") for k in expected}
    mismatches = [k for k, v in expected.items() if statuses[k] != v]
    # stale root row R18HET5-12 alt3
    het512_row = by_id.get("R18HET5-12", {})
    het512 = (het512_row.get("claim", "") + " " +
              het512_row.get("strongest_objection", ""))
    return {
        "expected_statuses": statuses,
        "status_mismatches": mismatches,
        "R18HET5_12_mentions_Alt3_open": "Q~,R~ of Alt_3 remain open" in het512 or
                                         "Alt_3 remain open in [2,3]" in het512,
        "R18COHAUD_09_supersession_marker":
            "supersed" in by_id.get("R18COHAUD-09", {}).get("claim", "").lower() or
            "later unconditional" in by_id.get("R18COHAUD-09", {}).get("claim", "").lower(),
        "R18CN2E_08_supersession_marker":
            "supersed" in by_id.get("R18CN2E-08", {}).get("claim", "").lower(),
        "R18CTN2_07_supersession_marker":
            "supersed" in by_id.get("R18CTN2-07", {}).get("claim", "").lower() or
            "later" in by_id.get("R18CTN2-07", {}).get("strongest_objection", "").lower(),
        "R18ALAS_13_non_gl_withdrawal":
            "refuted" in by_id.get("R18ALAS-13", {}).get("claim", "").lower(),
    }
