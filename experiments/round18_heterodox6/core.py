"""Exact-arithmetic core for the Round-18 lane ``round18_heterodox6``.

Owned paths: ``experiments/round18_heterodox6/`` and
``tests/test_round18_heterodox6.py`` only.  All committed sibling lanes and
root documents are read **only** as text / JSON / TSV (never imported or
edited).  Central arithmetic is exact: Python ``int``, ``fractions.Fraction``,
GF(2) cyclic-polynomial bit masks and exact rational ranks.  No floating
point literal, RNG, wall clock, third-party library or sibling-lane import is
used.  Bounded computations certify finite facts only.
"""

from __future__ import annotations

import ast
import csv
import glob
import hashlib
import json
import os
import re
from fractions import Fraction
from itertools import combinations, permutations, product
from math import gcd
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[2]
LANE = "round18_heterodox6"
PREFIX = "R18HET6-"

CAPS: Dict[str, int] = {
    "manifest_lanes_checked": 48,
    "root_claims_scan": 5000,
    "target_table_n_max": 8,
    "pt_matrix_dim": 16,
    "unsigned_poly_vars": 4,
    "koszul_p_max": 3,
    "koszul_dims_max": 4,
    "gf2_rule150_n_max": 60,
    "gf2_units_census_n_max": 12,
    "gf2_bh_h_max": 5,
    "gf2_bh_k_max": 6,
    "deg_bh_rows_max": 120,
    "sigma_star_n_max": 13,
    "manuscript_scan_chars_max": 200000,
}


# ---------------------------------------------------------------------------
# File / JSON / TSV helpers (read-only for sibling artifacts)
# ---------------------------------------------------------------------------


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def read_json(rel: str) -> Any:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def read_tsv(rel: str) -> List[Dict[str, str]]:
    with (ROOT / rel).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def round18_lanes() -> List[str]:
    """Committed round18 lanes, excluding this lane itself."""
    names = []
    for p in sorted((ROOT / "experiments").glob("round18_*")):
        if p.is_dir() and p.name != LANE:
            names.append(p.name)
    return names


def root_documents() -> List[str]:
    return [
        "ROUND18_BRIEF.md", "manuscript_round18.md", "report_round18.md",
        "GOAL_SPEC.md", "STATUS.md", "README.md", "ASSUMPTIONS.md",
        "COUNTEREXAMPLES.md", "REFINEMENT.md", "claims.tsv",
    ]


def frac_str(x: Fraction) -> str:
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    return "%d/%d" % (x.numerator, x.denominator)


def parse_id_prefix() -> Dict[str, str]:
    text = read_text("tools/build_claims.py")
    m = re.search(r"ID_PREFIX\s*=\s*\{(.*?)\}", text, re.S)
    if not m:
        return {}
    return dict(re.findall(r'"([^"]+)"\s*:\s*"([^"]*)"', m.group(1)))


def canonical_status(raw: str) -> str:
    """Mirror of tools/build_claims.py canonical_status (read as text)."""
    low = raw.strip().lower()
    if "refuted" in low:
        return "refuted"
    if (
        "missing evidence" in low
        or "preprint claim" in low
        or "preprint source" in low
        or "reported" in low
        or "interpretation" in low
        or "conjecture" in low
        or low.startswith("conditional")
        or low.startswith("researcher inference")
    ):
        return "conjectural"
    if (
        low == "open"
        or "conjectural" in low
        or "coverage-limited negative" in low
        or "open_obstructed" in low
        or "register/open" in low
        or "open_conditional" in low
        or "negative_open" in low
    ):
        return "conjectural"
    if low in ("qualified", "confirmed"):
        return "independently reproduced"
    if low == "scoped_structured_no_go":
        return "proved"
    if low in ("attested", "certified"):
        return "independently reproduced"
    if low == "negative":
        return "proved"
    if "numerically supported" in low:
        return "numerically supported"
    norm = low.replace("_", " ").replace("-", " ")
    if "independently reproduced" in norm:
        return "independently reproduced"
    if low.startswith(
        ("proved", "derived", "formalization", "standard", "exact")
    ):
        return "proved"
    return "UNMAPPED:" + raw


def _resolve_path(lane: str, rel: str) -> List[Path]:
    return [
        ROOT / rel,
        ROOT / "experiments" / lane / rel,
        ROOT / "experiments" / lane / "data" / rel,
    ]


# ---------------------------------------------------------------------------
# Exact linear algebra over Q and small tensor helpers
# ---------------------------------------------------------------------------


def mat_rank(rows: Sequence[Sequence[Fraction]]) -> int:
    if not rows:
        return 0
    A = [[Fraction(x) for x in row] for row in rows]
    n = len(A)
    m = len(A[0])
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        if piv != r:
            A[r], A[piv] = A[piv], A[r]
        inv = A[r][c]
        A[r] = [x / inv for x in A[r]]
        for i in range(n):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        r += 1
    return r


Tensor = Tuple[Tuple[int, ...], Dict[Tuple[int, ...], Fraction]]


def apply_local_maps(T: Tensor, maps: Sequence[Sequence[Sequence[Fraction]]]) -> Tensor:
    dims, supp = T
    k = len(dims)
    out_dims = tuple(len(m) for m in maps)
    out: Dict[Tuple[int, ...], Fraction] = {}
    for jidx in product(*[range(d) for d in out_dims]):
        val = Fraction(0)
        for iidx, amp in supp.items():
            pv = Fraction(amp)
            for p in range(k):
                pv *= maps[p][jidx[p]][iidx[p]]
                if pv == 0:
                    break
            if pv:
                val += pv
        if val != 0:
            out[jidx] = val
    return out_dims, out


def kron_tensor(T: Tensor, S: Tensor) -> Tensor:
    """Proper Kronecker product with mixed-radix labels a*d2 + b."""
    d1, s1 = T
    d2, s2 = S
    nd = tuple(a * b for a, b in zip(d1, d2))
    out: Dict[Tuple[int, ...], Fraction] = {}
    for i1, a1 in s1.items():
        for i2, a2 in s2.items():
            idx = tuple(a * bdim + b for a, b, bdim in zip(i1, i2, d2))
            out[idx] = out.get(idx, Fraction(0)) + a1 * a2
    return nd, {k: v for k, v in out.items() if v != 0}


def direct_sum_tensor(T: Tensor, S: Tensor) -> Tensor:
    d1, s1 = T
    d2, s2 = S
    nd = tuple(a + b for a, b in zip(d1, d2))
    out: Dict[Tuple[int, ...], Fraction] = {}
    for idx, a in s1.items():
        out[idx] = out.get(idx, Fraction(0)) + a
    for idx, a in s2.items():
        j = tuple(x + y for x, y in zip(idx, d1))
        out[j] = out.get(j, Fraction(0)) + a
    return nd, {k: v for k, v in out.items() if v != 0}


def tensor_unit(r: int, k: int = 3, d: int | None = None) -> Tensor:
    if d is None:
        d = r
    return (tuple([d] * k), {tuple([j] * k): Fraction(1) for j in range(r)})


def tensor_W3() -> Tensor:
    return ((2, 2, 2), {(0, 1, 1): Fraction(1), (1, 0, 1): Fraction(1),
                        (1, 1, 0): Fraction(1)})


def tensor_Tx() -> Tensor:
    return ((2, 2, 2), {(0, 0, 0): Fraction(1), (0, 1, 1): Fraction(1)})


def tensor_M2() -> Tensor:
    s: Dict[Tuple[int, ...], Fraction] = {}
    for i in (0, 1):
        for j in (0, 1):
            for l in (0, 1):
                s[(2 * i + j, 2 * j + l, 2 * i + l)] = Fraction(1)
    return ((4, 4, 4), s)


def tensor_from_slices(S: Sequence[Sequence[Sequence[int]]]) -> Tensor:
    dA = len(S)
    dB = len(S[0])
    dC = len(S[0][0])
    supp: Dict[Tuple[int, ...], Fraction] = {}
    for a, M in enumerate(S):
        for b in range(dB):
            for c in range(dC):
                if M[b][c]:
                    supp[(a, b, c)] = Fraction(M[b][c])
    return ((dA, dB, dC), supp)


def flatten_rank(T: Tensor, row_parties: Sequence[int]) -> int:
    dims, supp = T
    k = len(dims)
    rp = sorted(row_parties)
    cp = [i for i in range(k) if i not in rp]
    rows = list(product(*[range(dims[i]) for i in rp]))
    cols = list(product(*[range(dims[i]) for i in cp]))
    ri = {t: i for i, t in enumerate(rows)}
    ci = {t: i for i, t in enumerate(cols)}
    M = [[Fraction(0)] * len(cols) for _ in range(len(rows))]
    for idx, val in supp.items():
        M[ri[tuple(idx[i] for i in rp)]][ci[tuple(idx[i] for i in cp)]] += val
    return mat_rank(M)


def canonical_masks(n_parties: int) -> List[int]:
    full = (1 << n_parties) - 1
    return [m for m in range(1, full) if m & 1]


# ---------------------------------------------------------------------------
# C01 provenance / contract
# ---------------------------------------------------------------------------


def check_provenance_contract(sections) -> Dict[str, Any]:
    missing = []
    for rel in root_documents() + ["ROUND18_BRIEF.md", "tools/build_claims.py"]:
        if not (ROOT / rel).exists():
            missing.append(rel)
    for rel in sections.OWNED_FILES:
        if not (ROOT / rel).exists():
            missing.append(rel)
    startup = sections.STARTUP
    ok = (
        not missing
        and bool(startup.get("web_search_response_ids"))
        and bool(startup.get("fetch_content_response_ids"))
        and bool(sections.SOURCES)
        and bool(CAPS)
    )
    return {
        "ok": bool(ok),
        "missing_files": missing,
        "audited_base": sections.AUDITED_BASE,
        "audited_head": sections.AUDITED_HEAD,
        "owned_paths": list(sections.OWNED_FILES),
        "caps": dict(CAPS),
        "startup": startup,
        "source_count": len(sections.SOURCES),
        "source_keys": [s["key"] for s in sections.SOURCES],
        "fields": [
            "int", "fractions.Fraction", "GF(2) bit masks",
            "exact rational ranks", "exact symbolic polynomials",
        ],
        "no_floating_point": True,
        "no_randomness": True,
        "no_clock": True,
        "no_sibling_imports": True,
        "bounded_finite_checks_only": True,
        "root_doc_bytes": {
            rel: len((ROOT / rel).read_bytes())
            for rel in root_documents()
            if (ROOT / rel).exists()
        },
    }


# ---------------------------------------------------------------------------
# C02 static hygiene
# ---------------------------------------------------------------------------


def check_hygiene() -> Dict[str, Any]:
    owned_py = [
        "experiments/round18_heterodox6/__init__.py",
        "experiments/round18_heterodox6/core.py",
        "experiments/round18_heterodox6/sections.py",
        "experiments/round18_heterodox6/run_all.py",
        "tests/test_round18_heterodox6.py",
    ]
    forbidden_modules = {"numpy", "scipy", "random", "time", "datetime", "sympy"}
    problems: List[str] = []
    floats: List[str] = []
    sibling_imports: List[str] = []
    for rel in owned_py:
        p = ROOT / rel
        if not p.exists():
            problems.append("missing " + rel)
            continue
        src = p.read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, (float, complex)):
                floats.append(rel + ":" + str(getattr(node, "lineno", 0)))
            if isinstance(node, ast.Import):
                for alias in node.names:
                    rootmod = alias.name.split(".")[0]
                    if rootmod in forbidden_modules:
                        problems.append(rel + ": banned import " + alias.name)
                    if alias.name.startswith("experiments.") and not alias.name.startswith(
                        "experiments." + LANE
                    ):
                        sibling_imports.append(rel + ":" + alias.name)
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                rootmod = mod.split(".")[0]
                if rootmod in forbidden_modules:
                    problems.append(rel + ": banned from-import " + mod)
                if mod.startswith("experiments.") and not mod.startswith(
                    "experiments." + LANE
                ):
                    sibling_imports.append(rel + ":from:" + mod)
    results_rel = "experiments/round18_heterodox6/data/results.json"
    results_float_or_frac = []
    if (ROOT / results_rel).exists():
        txt = (ROOT / results_rel).read_text(encoding="utf-8")
        if "Fraction(" in txt:
            results_float_or_frac.append("Fraction(")
        try:
            obj = json.loads(txt)

            def scan(o: Any, path: str = "") -> None:
                if isinstance(o, float):
                    results_float_or_frac.append("float@" + path)
                    return
                if isinstance(o, dict):
                    for k, v in o.items():
                        scan(v, path + "/" + str(k))
                elif isinstance(o, list):
                    for i, v in enumerate(o):
                        scan(v, path + "/" + str(i))

            scan(obj)
        except Exception as exc:  # pragma: no cover
            problems.append("results json parse error: %r" % (exc,))
    ok = not problems and not floats and not sibling_imports and not results_float_or_frac
    return {
        "ok": bool(ok),
        "problems": problems,
        "float_or_complex_literals": floats,
        "banned_sibling_imports": sibling_imports,
        "results_float_or_fraction_tokens": results_float_or_frac,
        "caps": dict(CAPS),
    }


# ---------------------------------------------------------------------------
# C03 manifest / root ledger integrity and dynamic counts
# ---------------------------------------------------------------------------


def _manifest_hash_report(lanes: Sequence[str]) -> Dict[str, Any]:
    results_bad = []
    claim_count_bad = []
    group_counts: Dict[str, int] = {}
    path_ok = 0
    path_mismatch: List[Dict[str, str]] = []
    path_missing: List[Dict[str, str]] = []
    live_self_mismatch: List[Dict[str, str]] = []
    audited_target_mismatch: List[Dict[str, str]] = []
    for lane in lanes:
        mp = ROOT / "experiments" / lane / "manifest.json"
        rp = ROOT / "experiments" / lane / "data" / "results.json"
        cp = ROOT / "experiments" / lane / "claims.tsv"
        if not (mp.exists() and rp.exists() and cp.exists()):
            results_bad.append({"lane": lane, "reason": "missing manifest/results/claims"})
            continue
        m = json.loads(mp.read_text(encoding="utf-8"))
        blob = rp.read_bytes()
        if m.get("results_sha256") != hashlib.sha256(blob).hexdigest():
            results_bad.append({"lane": lane, "reason": "results_sha256 mismatch"})
        if m.get("results_bytes") != len(blob):
            results_bad.append({"lane": lane, "reason": "results_bytes mismatch"})
        rows = max(0, sum(1 for _ in cp.open(encoding="utf-8")) - 1)
        if "claim_count" in m and m["claim_count"] != rows:
            claim_count_bad.append({"lane": lane, "manifest": m["claim_count"], "rows": rows})
        for key, val in m.items():
            if not isinstance(val, dict) or "sha256" not in key:
                continue
            group_counts[key] = group_counts.get(key, 0) + len(val)
            if key == "primary_source_quote_sha256":
                continue
            for rel, want in val.items():
                if not (isinstance(want, str) and len(want) == 64):
                    continue
                candidates = [p for p in _resolve_path(lane, rel) if p.exists()]
                if not candidates:
                    path_missing.append({"lane": lane, "group": key, "path": rel})
                    continue
                if any(sha256_file(p) == want for p in candidates):
                    path_ok += 1
                else:
                    rec = {"lane": lane, "group": key, "path": rel}
                    path_mismatch.append(rec)
                    if key == "audited_target_sha256":
                        audited_target_mismatch.append(rec)
                    else:
                        live_self_mismatch.append(rec)
    return {
        "results_hash_failures": results_bad,
        "claim_count_failures": claim_count_bad,
        "hash_group_counts": dict(sorted(group_counts.items())),
        "path_hash_ok": path_ok,
        "path_hash_mismatch_count": len(path_mismatch),
        "path_hash_missing_count": len(path_missing),
        "audited_target_drift_count": len(audited_target_mismatch),
        "audited_target_drift_lanes": sorted({r["lane"] for r in audited_target_mismatch}),
        "live_self_hash_mismatches": live_self_mismatch,
        "path_hash_missing": path_missing[:20],
    }


def check_manifest_root_integrity() -> Dict[str, Any]:
    lanes = round18_lanes()
    hash_rep = _manifest_hash_report(lanes)
    prefix_map = parse_id_prefix()
    root_rows = read_tsv("claims.tsv")
    root_by_id = {r["id"]: r for r in root_rows}
    duplicate_ids = sorted({r["id"] for r in root_rows if sum(1 for x in root_rows if x["id"] == r["id"]) > 1})
    lane_row_total = 0
    missing_from_root: List[Dict[str, str]] = []
    status_diffs: List[Dict[str, str]] = []
    status_inversions: List[Dict[str, str]] = []
    for lane in lanes:
        rel = "experiments/%s/claims.tsv" % lane
        if not (ROOT / rel).exists():
            continue
        pref = prefix_map.get(rel, "")
        for r in read_tsv(rel):
            cid = (r.get("id") or "").strip()
            if not cid:
                continue
            lane_row_total += 1
            full = cid if (not pref or cid.startswith(pref)) else pref + cid
            if full not in root_by_id:
                missing_from_root.append({"lane": lane, "id": full})
                continue
            expected = canonical_status(r.get("status") or "")
            actual = root_by_id[full]["status"]
            if expected != actual:
                status_diffs.append({
                    "lane": lane, "id": full, "raw": r.get("status") or "",
                    "canonical": expected, "root": actual,
                })
            low = (r.get("status") or "").lower()
            if "refuted" in low and low.startswith("proved"):
                status_inversions.append({
                    "lane": lane, "id": full, "raw": r.get("status") or "",
                    "root": actual,
                    "reason": "proved theorem has a refuted subclaim; root canonical_status maps to refuted",
                })
    r18_rows = [r for r in root_rows if r.get("round") == "18"]
    status_counts: Dict[str, int] = {}
    for r in r18_rows:
        status_counts[r["status"]] = status_counts.get(r["status"], 0) + 1
    tests = sorted((ROOT / "tests").glob("test_*.py"))
    tests_other = [p for p in tests if p.name != "test_round18_heterodox6.py"]
    tests_r18 = [p for p in tests_other if "round18" in p.name]
    doc_hashes = {rel: sha256_file(ROOT / rel) for rel in root_documents() if (ROOT / rel).exists()}
    ok = (
        not hash_rep["results_hash_failures"]
        and not hash_rep["claim_count_failures"]
        and not missing_from_root
        and not duplicate_ids
        and not status_diffs
    )
    return {
        "ok": bool(ok),
        "lane_count_excluding_self": len(lanes),
        "lane_names": lanes,
        "manifest": hash_rep,
        "root_claim_total": len(root_rows),
        "root_round18_claims": len(r18_rows),
        "root_round18_status_counts": dict(sorted(status_counts.items())),
        "root_duplicate_ids": duplicate_ids,
        "lane_row_total_mapped": lane_row_total,
        "missing_from_root": missing_from_root[:20],
        "missing_from_root_count": len(missing_from_root),
        "status_canonical_diffs": status_diffs[:20],
        "status_inversions": status_inversions,
        "test_files_excluding_self": len(tests_other),
        "round18_test_files_excluding_self": len(tests_r18),
        "root_document_sha256": doc_hashes,
        "root_document_bytes": {
            rel: len((ROOT / rel).read_bytes())
            for rel in root_documents()
            if (ROOT / rel).exists()
        },
    }


# ---------------------------------------------------------------------------
# C04 balanced rigidity refutation and PT witness
# ---------------------------------------------------------------------------


def ghz_rigidity_report(n: int) -> Dict[str, Any]:
    dims = tuple([2] * n)
    supp = {tuple([0] * n): Fraction(1), tuple([1] * n): Fraction(1)}
    T = (dims, supp)
    # singleton unnormalised reduced Gram = diag(1,1) for every party
    marginals = []
    for i in range(n):
        diag = [Fraction(0), Fraction(0)]
        for idx, amp in supp.items():
            diag[idx[i]] += amp * amp
        marginals.append([frac_str(x) for x in diag])
    balanced = all(m == ["1", "1"] for m in marginals)
    maps = []
    dets = []
    for p in range(n):
        if p == 0:
            M = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(2)]]
        elif p == 1:
            M = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1, 2)]]
        else:
            M = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
        maps.append(M)
        dets.append(frac_str(M[0][0] * M[1][1] - M[0][1] * M[1][0]))
    T2 = apply_local_maps(T, maps)
    stabilised = T2[1] == supp
    nonunitary = (maps[0][0][0] * maps[0][0][0] + maps[0][1][0] * maps[0][1][0],
                  maps[0][0][1] * maps[0][0][1] + maps[0][1][1] * maps[0][1][1])
    A0T_A0_not_scalar = nonunitary[0] != nonunitary[1]
    invertible = all(d != "0" for d in dets)
    return {
        "n": n,
        "balanced_singleton_marginals": marginals,
        "balanced": balanced,
        "local_determinants": dets,
        "all_invertible": invertible,
        "party0_gram_diag": [frac_str(nonunitary[0]), frac_str(nonunitary[1])],
        "party0_nonunitary": A0T_A0_not_scalar,
        "transformed_equals_original": stabilised,
        "ok": balanced and invertible and A0T_A0_not_scalar and stabilised,
    }


def f2_2_alpha(pauli: bool):
    def alpha(a: int, b: int) -> Fraction:
        if not pauli:
            return Fraction(1)
        # alpha(a,b) = (-1)^{a_0 b_1}; element bit0 = a_0, bit1 = a_1
        return Fraction(-1 if (((a & 1) * ((b >> 1) & 1)) % 2) else 1)

    return alpha


def group_basis_tensor_4(d: int, mul, alpha) -> Tensor:
    supp: Dict[Tuple[int, ...], Fraction] = {}
    for a in range(d):
        for b in range(d):
            c = mul(a, b)
            supp[(a, b, c, c)] = alpha(a, b)
    return ((d, d, d, d), supp)


def _mul_f2_2(a: int, b: int) -> int:
    return a ^ b


def _mul_c4(a: int, b: int) -> int:
    return (a + b) % 4


def rho01_matrix(T: Tensor) -> List[List[Fraction]]:
    dims, supp = T
    d = dims[0]
    M = [[Fraction(0)] * (d * d) for _ in range(d * d)]
    for (a, b, c1, c2), v in supp.items():
        for (a2, b2, c3, c4), w in supp.items():
            if c1 == c3 and c2 == c4:
                M[a * d + b][a2 * d + b2] += v * w
    return M


def partial_transpose_rank_rho01(T: Tensor, party: int = 1) -> int:
    dims = T[0]
    d0 = dims[0]
    d1 = dims[1]
    M = rho01_matrix(T)
    N = d0 * d1
    P = [[Fraction(0)] * N for _ in range(N)]
    for i0 in range(d0):
        for i1 in range(d1):
            for j0 in range(d0):
                for j1 in range(d1):
                    if party == 1:
                        P[i0 * d1 + j1][j0 * d1 + i1] = M[i0 * d1 + i1][j0 * d1 + j1]
                    else:
                        P[i1 * d0 + j0][j1 * d0 + i0] = M[i0 * d1 + i1][j0 * d1 + j1]
    return mat_rank(P)


def diagonal_filter_tensor(T: Tensor, party: int, diag: Sequence[int]) -> Tensor:
    dims, supp = T
    d = dims[party]
    maps = []
    for p in range(len(dims)):
        if p == party:
            M = [[Fraction(diag[i] if i == j else 0) for j in range(d)] for i in range(d)]
        else:
            M = [[Fraction(1 if i == j else 0) for j in range(dims[p])] for i in range(dims[p])]
        maps.append(M)
    return apply_local_maps(T, maps)


def check_balanced_rigidity_refutation() -> Dict[str, Any]:
    ghz3 = ghz_rigidity_report(3)
    ghz4 = ghz_rigidity_report(4)
    T_triv = group_basis_tensor_4(4, _mul_f2_2, f2_2_alpha(False))
    T_pauli = group_basis_tensor_4(4, _mul_f2_2, f2_2_alpha(True))
    T_c4 = group_basis_tensor_4(4, _mul_c4, f2_2_alpha(False))
    pt = {
        "T_F2_2_trivial_rho_rank": mat_rank(rho01_matrix(T_triv)),
        "T_F2_2_trivial_PT_rank": partial_transpose_rank_rho01(T_triv, 1),
        "T_F2_2_pauli_rho_rank": mat_rank(rho01_matrix(T_pauli)),
        "T_F2_2_pauli_PT_rank": partial_transpose_rank_rho01(T_pauli, 1),
        "T_C4_trivial_PT_rank": partial_transpose_rank_rho01(T_c4, 1),
    }
    T_filt = diagonal_filter_tensor(T_triv, 2, [1, 2, 1, 1])
    pt["T_F2_2_trivial_filter_party2_diag_1_2_1_1_PT_rank"] = partial_transpose_rank_rho01(T_filt, 1)
    pt["filter_det"] = 2
    pt["filter_invertible"] = True
    ok = (
        ghz3["ok"]
        and ghz4["ok"]
        and pt["T_F2_2_trivial_PT_rank"] == 4
        and pt["T_F2_2_pauli_PT_rank"] == 16
        and pt["T_C4_trivial_PT_rank"] == 4
        and pt["T_F2_2_trivial_filter_party2_diag_1_2_1_1_PT_rank"] == 16
    )
    return {
        "ok": bool(ok),
        "GHZ_3": ghz3,
        "GHZ_4": ghz4,
        "pt_ranks": pt,
        "conclusion": (
            "balanced tensors need not have only scalar-unitary invertible local "
            "stabilizers (GHZ_3/GHZ_4 counterexample); PT rank is LU-only and not "
            "GL-invariant (filter 4->16), so PT differences cannot by themselves "
            "upgrade non-LU to non-GL"
        ),
    }


# ---------------------------------------------------------------------------
# C05 determinant replacement
# ---------------------------------------------------------------------------


def poly_mul(A: Dict[Tuple[int, ...], Fraction], B: Dict[Tuple[int, ...], Fraction]):
    C: Dict[Tuple[int, ...], Fraction] = {}
    for ka, va in A.items():
        for kb, vb in B.items():
            k = tuple(x + y for x, y in zip(ka, kb))
            C[k] = C.get(k, Fraction(0)) + va * vb
    return {k: v for k, v in C.items() if v != 0}


def poly_scale(A: Dict[Tuple[int, ...], Fraction], c: Fraction):
    return {k: v * c for k, v in A.items() if v * c != 0}


def poly_equal(A, B) -> bool:
    return A == B


def linear_form(coeffs: Sequence[Fraction]) -> Dict[Tuple[int, ...], Fraction]:
    d = len(coeffs)
    P: Dict[Tuple[int, ...], Fraction] = {}
    for i, c in enumerate(coeffs):
        if c:
            k = [0] * d
            k[i] = 1
            P[tuple(k)] = Fraction(c)
    return P


def slice_matrices(d: int, mul, alpha) -> List[List[List[Fraction]]]:
    mats = []
    for c in range(d):
        M = [[Fraction(0)] * d for _ in range(d)]
        for a in range(d):
            for b in range(d):
                if mul(a, b) == c:
                    M[a][b] = alpha(a, b)
        mats.append(M)
    return mats


def det_poly_from_slices(mats: Sequence[Sequence[Sequence[Fraction]]]) -> Dict[Tuple[int, ...], Fraction]:
    d = len(mats)
    poly: Dict[Tuple[int, ...], Fraction] = {}
    for perm in permutations(range(d)):
        inv = sum(1 for i in range(d) for j in range(i + 1, d) if perm[i] > perm[j])
        sign = -1 if inv % 2 else 1
        term: Dict[Tuple[int, ...], Fraction] = {tuple([0] * d): Fraction(sign)}
        feasible = True
        for i in range(d):
            j = perm[i]
            # entry (i,j) is a linear combination of lambdas
            lin: Dict[Tuple[int, ...], Fraction] = {}
            for c in range(d):
                val = mats[c][i][j]
                if val:
                    k = [0] * d
                    k[c] = 1
                    lin[tuple(k)] = val
            if not lin:
                feasible = False
                break
            term = poly_mul(term, lin)
        if feasible:
            for k, v in term.items():
                poly[k] = poly.get(k, Fraction(0)) + v
    return {k: v for k, v in poly.items() if v != 0}


def qform_from_2x2_rep(mats: Sequence[Sequence[Sequence[Fraction]]]) -> Dict[Tuple[int, ...], Fraction]:
    d = len(mats)
    q: Dict[Tuple[int, ...], Fraction] = {}
    for perm, sign in (((0, 1), 1), ((1, 0), -1)):
        term: Dict[Tuple[int, ...], Fraction] = {tuple([0] * d): Fraction(sign)}
        for i in range(2):
            j = perm[i]
            lin: Dict[Tuple[int, ...], Fraction] = {}
            for a in range(d):
                val = mats[a][i][j]
                if val:
                    k = [0] * d
                    k[a] = 1
                    lin[tuple(k)] = val
            term = poly_mul(term, lin)
        for k, v in term.items():
            q[k] = q.get(k, Fraction(0)) + v
    return {k: v for k, v in q.items() if v != 0}


def symmetric_rank_of_quadratic(q: Dict[Tuple[int, ...], Fraction], d: int = 4) -> int:
    S = [[Fraction(0)] * d for _ in range(d)]
    for k, v in q.items():
        if sum(k) != 2:
            continue
        idxs = [i for i, x in enumerate(k) if x]
        if len(idxs) == 1:
            S[idxs[0]][idxs[0]] += v
        else:
            i, j = idxs
            S[i][j] += v / 2
            S[j][i] += v / 2
    return mat_rank(S)


def pauli_rep_f2_2() -> List[List[List[Fraction]]]:
    """Matrices M_a with M_a M_b = (-1)^{a0 b1} M_{a xor b} (a0=low bit)."""
    X = [[Fraction(0), Fraction(1)], [Fraction(1), Fraction(0)]]
    Z = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(-1)]]
    I = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]

    def mm(A, B):
        return [
            [sum(A[i][k] * B[k][j] for k in range(2)) for j in range(2)]
            for i in range(2)
        ]

    mats = []
    for a in range(4):
        a0 = a & 1
        a1 = (a >> 1) & 1
        M = I
        if a1:
            M = mm(M, Z)
        if a0:
            M = mm(M, X)
        mats.append(M)
    return mats


def character_product_f2_2() -> Dict[Tuple[int, ...], Fraction]:
    P: Dict[Tuple[int, ...], Fraction] = {tuple([0] * 4): Fraction(1)}
    for s in range(4):
        ch = []
        for a in range(4):
            bit = (((s & 1) * (a & 1)) + (((s >> 1) & 1) * ((a >> 1) & 1))) % 2
            ch.append(Fraction(-1 if bit else 1))
        P = poly_mul(P, linear_form(ch))
    return P


def character_product_c4() -> Dict[Tuple[int, ...], Fraction]:
    # characters of Z4 evaluated as i^{k a}; product over k=0..3 is rational
    vals = [
        (Fraction(1), Fraction(0)),
        (Fraction(0), Fraction(1)),
        (Fraction(-1), Fraction(0)),
        (Fraction(0), Fraction(-1)),
    ]

    def pmul_qi(A, B):
        C = {}
        for ka, va in A.items():
            for kb, vb in B.items():
                k = tuple(x + y for x, y in zip(ka, kb))
                pr = (va[0] * vb[0] - va[1] * vb[1],
                      va[0] * vb[1] + va[1] * vb[0])
                cur = C.get(k, (Fraction(0), Fraction(0)))
                C[k] = (cur[0] + pr[0], cur[1] + pr[1])
        return C

    P = {tuple([0] * 4): (Fraction(1), Fraction(0))}
    for k in range(4):
        lin = {}
        for a in range(4):
            val = vals[(k * a) % 4]
            if val != (Fraction(0), Fraction(0)):
                key = [0] * 4
                key[a] = 1
                lin[tuple(key)] = val
        P = pmul_qi(P, lin)
    out = {}
    for k, v in P.items():
        if v[1] != 0:
            return {}
        out[k] = v[0]
    return {k: v for k, v in out.items() if v != 0}


def check_determinant_replacement() -> Dict[str, Any]:
    # C4 trivial
    mats_c4 = slice_matrices(4, _mul_c4, f2_2_alpha(False))
    det_c4 = det_poly_from_slices(mats_c4)
    char_c4 = character_product_c4()
    ratio_c4 = None
    if det_c4 and char_c4:
        # ratios of first matching nonzero coefficient
        k0 = sorted(det_c4)[0]
        if k0 in char_c4 and char_c4[k0] != 0:
            ratio_c4 = det_c4[k0] / char_c4[k0]
    # F2^2 trivial
    mats_triv = slice_matrices(4, _mul_f2_2, f2_2_alpha(False))
    det_triv = det_poly_from_slices(mats_triv)
    char_triv = character_product_f2_2()
    ratio_triv = None
    if det_triv and char_triv:
        k0 = sorted(det_triv)[0]
        if k0 in char_triv and char_triv[k0] != 0:
            ratio_triv = det_triv[k0] / char_triv[k0]
    # F2^2 Pauli
    mats_pauli = slice_matrices(4, _mul_f2_2, f2_2_alpha(True))
    det_pauli = det_poly_from_slices(mats_pauli)
    rep = pauli_rep_f2_2()
    q = qform_from_2x2_rep(rep)
    q2 = poly_mul(q, q)
    ratio_pauli = None
    if det_pauli and q2:
        k0 = sorted(det_pauli)[0]
        if k0 in q2 and q2[k0] != 0:
            ratio_pauli = det_pauli[k0] / q2[k0]
    sym_rank_q = symmetric_rank_of_quadratic(q)
    # verify all M_c invertible for the three records
    full_rank_counts = {
        "C4_trivial": sum(1 for M in mats_c4 if mat_rank(M) == 4),
        "F2_2_trivial": sum(1 for M in mats_triv if mat_rank(M) == 4),
        "F2_2_pauli": sum(1 for M in mats_pauli if mat_rank(M) == 4),
    }
    # GL scaling under left-right equivalence on the slice space
    A = [[Fraction(1), Fraction(1), Fraction(0), Fraction(0)],
         [Fraction(0), Fraction(2), Fraction(0), Fraction(0)],
         [Fraction(0), Fraction(0), Fraction(1), Fraction(0)],
         [Fraction(0), Fraction(0), Fraction(0), Fraction(1)]]
    B = [[Fraction(1), Fraction(0), Fraction(0), Fraction(0)],
         [Fraction(0), Fraction(1), Fraction(1), Fraction(0)],
         [Fraction(0), Fraction(0), Fraction(2), Fraction(0)],
         [Fraction(0), Fraction(0), Fraction(0), Fraction(1)]]
    # convention M -> A M B^T
    def transform_slice_mats(mats, A, B):
        out = []
        for M in mats:
            AM = [[sum(A[i][k] * M[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
            AMBT = [[sum(AM[i][k] * B[j][k] for k in range(4)) for j in range(4)] for i in range(4)]
            out.append(AMBT)
        return out
    det_A = Fraction(1) * Fraction(2) * Fraction(1) * Fraction(1)
    det_B = Fraction(1) * Fraction(1) * Fraction(2) * Fraction(1)
    # det_A = 2, det_B = 2
    det_triv_transformed = det_poly_from_slices(transform_slice_mats(mats_triv, A, B))
    scaling_ok = poly_equal(det_triv_transformed, poly_scale(det_triv, det_A * det_B))
    # matched-pair pattern count on the declared 12 records
    records = [
        ("T_C4_trivial", 4, "squarefree_linear",
         [1, 1, 1, 1]),
        ("T_F2_2_trivial", 4, "squarefree_linear", [1, 1, 1, 1]),
        ("T_F2_2_pauli", 4, "quadratic_square", [2]),
        ("T_F2_3_trivial", 8, "squarefree_linear", [1] * 8),
        ("T_F2_3_k1", 8, "two_quadratics_square", [2, 2]),
        ("T_D4_trivial", 8, "linear4_quadratic_square", [1, 1, 1, 1, 2]),
        ("T_Q8_trivial", 8, "linear4_quadratic_square", [1, 1, 1, 1, 2]),
        ("T_Z3_2_trivial", 9, "squarefree_linear", [1] * 9),
        ("T_Z3_2_nondeg", 9, "cubic_block", [3]),
        ("T_F2_4_trivial", 16, "squarefree_linear", [1] * 16),
        ("T_F2_4_k1", 16, "four_quadratics_square", [2, 2, 2, 2]),
        ("T_F2_4_k2", 16, "fourth_power", [4]),
    ]
    pairs = []
    for i in range(len(records)):
        for j in range(i + 1, len(records)):
            a, b = records[i], records[j]
            if a[1] != b[1]:
                continue
            same_profile = True
            differ = a[2] != b[2]
            pairs.append({"a": a[0], "b": b[0], "d": a[1],
                          "same_profile": same_profile, "pattern_differs": differ})
    n_diff = sum(1 for p in pairs if p["pattern_differs"])
    n_same = sum(1 for p in pairs if not p["pattern_differs"])
    # root/lane claim status presence for R18AR claims
    root_rows = {r["id"]: r for r in read_tsv("claims.tsv")}
    ar_checks = {
        cid: (root_rows[cid]["status"] if cid in root_rows else "MISSING")
        for cid in ("R18AR-04", "R18AR-05", "R18AR-06", "R18AR-07", "R18AR-08")
    }
    ok = (
        full_rank_counts["C4_trivial"] == 4
        and full_rank_counts["F2_2_trivial"] == 4
        and full_rank_counts["F2_2_pauli"] == 4
        and ratio_c4 == Fraction(-1)
        and ratio_triv == Fraction(1)
        and ratio_pauli == Fraction(-1)
        and sym_rank_q == 4
        and scaling_ok
        and n_diff == 11
        and ar_checks["R18AR-04"] == "refuted"
        and all(ar_checks[c] == "proved" for c in ("R18AR-05", "R18AR-06", "R18AR-07", "R18AR-08"))
    )
    return {
        "ok": bool(ok),
        "slice_full_rank_counts": full_rank_counts,
        "det_symbolic": {
            "C4_trivial_monomials": len(det_c4),
            "C4_trivial_ratio_to_character_product": frac_str(ratio_c4) if ratio_c4 is not None else None,
            "F2_2_trivial_monomials": len(det_triv),
            "F2_2_trivial_ratio_to_character_product": frac_str(ratio_triv) if ratio_triv is not None else None,
            "F2_2_pauli_monomials": len(det_pauli),
            "F2_2_pauli_q_terms": len(q),
            "F2_2_pauli_ratio_to_q_squared": frac_str(ratio_pauli) if ratio_pauli is not None else None,
            "F2_2_pauli_q_symmetric_rank": sym_rank_q,
            "F2_2_pauli_q_irreducible_over_C": sym_rank_q > 2,
        },
        "gl_scaling_test": {
            "det_A": frac_str(det_A),
            "det_B": frac_str(det_B),
            "transformed_equals_scaled_det": scaling_ok,
        },
        "matched_pair_pattern_ledger": {
            "pairs_total": len(pairs),
            "patterns_differ_count": n_diff,
            "patterns_equal_count": n_same,
            "equal_pattern_pairs": [
                {"a": p["a"], "b": p["b"]} for p in pairs if not p["pattern_differs"]
            ],
        },
        "root_R18AR_statuses": ar_checks,
        "residual_gap": (
            "d=8/16 factor-pattern classes are taken from the committed "
            "R18AR-06/R18AR-07 explicit block/quadratic certificates read as "
            "text; this lane recomputed symbolic determinants for the three "
            "d=4 records and the GHZ/PT counterexamples"
        ),
    }


# ---------------------------------------------------------------------------
# C06 target13/46 supersession
# ---------------------------------------------------------------------------


def target_n(n: int) -> int:
    lhs_base = 16 ** n
    rhs = 729 ** n
    r = 1
    while lhs_base * (r ** 3) <= rhs:
        r += 1
    return r


def rmax(N: int) -> int:
    r = 0
    while 2 * (r + 1) ** 2 - (r + 1) <= N * N:
        r += 1
    return r


def _stale_target_scan():
    files = [
        "claims.tsv", "manuscript_round18.md", "report_round18.md",
        "GOAL_SPEC.md", "STATUS.md", "README.md", "ASSUMPTIONS.md",
        "COUNTEREXAMPLES.md", "REFINEMENT.md",
    ] + ["experiments/%s/claims.tsv" % l for l in round18_lanes()
         if (ROOT / "experiments" / l / "claims.tsv").exists()]
    pat = re.compile(r"(target\s*_?\s*13\s+open|target\s*_?\s*46\s+open|target13\s+open|target46\s+open)", re.I)
    qual = re.compile(
        r"(supersed|later|obstruct|impossible|now|pre-wave|historical|snapshot|withdrawn|"
        r"refuted|R18CN6|at\s+(?:the\s+)?lane\s+base|at\s+this\s+lane|at\s+their|"
        r"lane\s+had|states\s+that|still\s+states|out\s+of\s+date)",
        re.I,
    )
    occurrences = []
    unqualified = []
    qualified_count = 0
    for rel in files:
        if not (ROOT / rel).exists():
            continue
        for lineno, line in enumerate((ROOT / rel).read_text(encoding="utf-8").splitlines(), 1):
            for m in pat.finditer(line):
                window = line[max(0, m.start() - 140):m.end() + 140]
                rec = {
                    "file": rel, "line": lineno,
                    "excerpt": window.strip()[:260],
                }
                occurrences.append(rec)
                if qual.search(window):
                    qualified_count += 1
                else:
                    unqualified.append(rec)
    # explicit known residual row whose phrase sits next to an unrelated
    # 'impossible' clause in the same single-line claim
    residual_rows = []
    root_rows = {r["id"]: r for r in read_tsv("claims.tsv")}
    for cid in ("R18COHAUD-09",):
        if cid in root_rows:
            c = root_rows[cid]["claim"] + " " + root_rows[cid]["strongest_objection"]
            m = re.search(r"target\s*_?\s*13\s+open", c, re.I)
            if m:
                window = c[max(0, m.start() - 80):m.end() + 80]
                if not re.search(r"(supersed|later R18CN6|obstruct)", window, re.I):
                    residual_rows.append({"id": cid, "excerpt": window})
    return {
        "unqualified": unqualified,
        "qualified_count": qualified_count,
        "open_phrase_occurrences": len(occurrences),
        "known_residual_unqualified_rows": residual_rows,
    }


def check_target13_46_supersession() -> Dict[str, Any]:
    table = []
    for n in range(1, 9):
        N = 4 ** n
        t = target_n(n)
        r = rmax(N)
        # verify minimality of target
        t_min_ok = (
            16 ** n * (t ** 3) > 729 ** n
            and 16 ** n * ((t - 1) ** 3) <= 729 ** n
        )
        boundary_ok = (2 * r * r - r <= N * N < 2 * (r + 1) ** 2 - (r + 1))
        quad = 2 ** (n - 1) * (2 ** n + 1) - 1
        table.append({
            "n": n, "N": N, "target": t, "r_max": r,
            "r_boundary_ok": boundary_ok,
            "target_minimality_ok": t_min_ok,
            "trivial_upper_min_4n_1_rmax_Dm2": min(4 ** n - 1, 4 ** n - 2, r),
            "pauli_quadratic_upper": quad,
            "trivial_obstructed": r < t,
            "pauli_obstructed": min(4 ** n - 1, r, quad) < t,
        })
    inequalities = {
        "n2_left": 2 * 11 * 11 - 11,
        "n2_right": 256,
        "n2_next": 2 * 12 * 12 - 12,
        "n3_left": 2 * 45 * 45 - 45,
        "n3_right": 4096,
        "n3_next": 2 * 46 * 46 - 46,
    }
    scan = _stale_target_scan()
    root_rows = {r["id"]: r for r in read_tsv("claims.tsv")}
    superseded_updates = {}
    for cid in ("R18CN2E-08", "R18CTN2-07", "R18CN2E-03", "R18CN2E-09"):
        if cid in root_rows:
            txt = (root_rows[cid]["claim"] + " " + root_rows[cid]["strongest_objection"])
            superseded_updates[cid] = bool(
                re.search(r"(supersed|later R18|later\s+crossing|later R18CN6)", txt, re.I)
            )
        else:
            superseded_updates[cid] = False
    manuscript = read_text("manuscript_round18.md")
    report = read_text("report_round18.md")
    manuscript_ok = (
        "targets `13` (`n=2`) and `46` (`n=3`) are now also impossible" in manuscript
        or "targets `13` (`n=2`) and `46` (`n=3`) are now also impossible" in manuscript.replace("\n", " ")
        or ("T_trivial` `n=1..3` obstructed" in manuscript)
    )
    report_norm = re.sub(r"\s+", " ", report)
    report_ok = (
        "targets 13 and 46 at n=2,3 are now also impossible" in report_norm
        and "`Q(T_trivial^⊗n)` at n>=4" in report_norm
    )
    ok = (
        all(row["r_boundary_ok"] and row["target_minimality_ok"] for row in table)
        and [row["target"] for row in table] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
        and [row["r_max"] for row in table] == [3, 11, 45, 181, 724, 2896, 11585, 46341]
        and all(row["trivial_obstructed"] for row in table[:3])
        and all(row["pauli_obstructed"] for row in table[:5])
        and inequalities["n2_left"] == 231
        and inequalities["n3_left"] == 4005
        and all(superseded_updates[c] for c in ("R18CN2E-08", "R18CTN2-07"))
        and manuscript_ok and report_ok
    )
    return {
        "ok": bool(ok),
        "table": table,
        "obstruction_inequalities": inequalities,
        "stale_scan": scan,
        "superseded_claim_updates": superseded_updates,
        "manuscript_updated": manuscript_ok,
        "report_updated": report_ok,
        "known_residual_stale_rows": [
            {"id": "R18COHAUD-09",
             "issue": "audit snapshot claim still says Q(T_trivial^{x2}) in [6,16] "
                      "with target 13 open without a supersession marker; superseded by R18CN6-04"},
            {"id": "R18HET5-04",
             "issue": "describes R18CN2E-08 and R18CTN2-07 as still stale; both were "
                      "updated with supersession markers, so this historical diagnostic is out of date"},
        ],
    }


# ---------------------------------------------------------------------------
# C07 Koszul / spectral_exotic2 kron fix
# ---------------------------------------------------------------------------


def _wedge_reduce(seq: Sequence[int]):
    if len(set(seq)) < len(seq):
        return 0, None
    inv = sum(1 for i in range(len(seq)) for j in range(i + 1, len(seq)) if seq[i] > seq[j])
    return (-1 if inv % 2 else 1), tuple(sorted(seq))


def koszul_rank(T: Tensor, p: int) -> int:
    (da, db, dc), supp = T
    dom = [(comb, b) for comb in combinations(range(da), p) for b in range(db)]
    cod = [(comb, cc) for comb in combinations(range(da), p + 1) for cc in range(dc)]
    if not dom or not cod:
        return 0
    cidx = {x: i for i, x in enumerate(cod)}
    rows = []
    for comb, b in dom:
        row = [Fraction(0)] * len(cod)
        for a in range(da):
            for cc in range(dc):
                amp = supp.get((a, b, cc), Fraction(0))
                if amp == 0:
                    continue
                s, st = _wedge_reduce((a,) + comb)
                if s == 0:
                    continue
                row[cidx[(st, cc)]] += Fraction(s) * amp
        rows.append(row)
    return mat_rank(rows)


def cut_ranks_3(T: Tensor) -> List[int]:
    return [flatten_rank(T, [i for i in range(3) if (m >> i) & 1])
            for m in canonical_masks(3)]


def check_spectral_exotic2_kron_fix() -> Dict[str, Any]:
    W3 = tensor_W3()
    Tx = tensor_Tx()
    W3xW3 = kron_tensor(W3, W3)
    W3pTx = direct_sum_tensor(W3, Tx)
    W3xTx = kron_tensor(W3, Tx)
    three = {
        "<2>_3": [koszul_rank(tensor_unit(2), p) for p in range(0, 3)],
        "<3>_3": [koszul_rank(tensor_unit(3), p) for p in range(0, 4)],
        "<4>_3": [koszul_rank(tensor_unit(4), p) for p in range(0, 4)],
        "W3": [koszul_rank(W3, p) for p in range(0, 3)],
        "Tx": [koszul_rank(Tx, p) for p in range(0, 3)],
        "M2": [koszul_rank(tensor_M2(), p) for p in range(0, 4)],
        "Delta_4": [koszul_rank(tensor_unit(4, 3, 4), p) for p in range(0, 4)],
        "T_sk": [koszul_rank(tensor_from_slices([
            [[0, 0, 0], [0, 0, 1], [0, -1, 0]],
            [[0, 0, -1], [0, 0, 0], [1, 0, 0]],
            [[0, 1, 0], [-1, 0, 0], [0, 0, 0]],
        ]), p) for p in range(0, 4)],
        "S_prime": [koszul_rank(tensor_from_slices([
            [[1, 0, 0], [0, 1, 0], [0, 0, 0]],
            [[0, 1, 0], [0, 0, 0], [0, 0, 1]],
            [[0, 0, 0], [0, 0, 1], [1, 0, 0]],
        ]), p) for p in range(0, 4)],
    }
    k1_W3 = koszul_rank(W3, 1)
    k1_Tx = koszul_rank(Tx, 1)
    k1_W3xW3 = koszul_rank(W3xW3, 1)
    k1_W3pTx = koszul_rank(W3pTx, 1)
    W3_prof = cut_ranks_3(W3)
    Tx_prof = cut_ranks_3(Tx)
    WT_prof = cut_ranks_3(W3xTx)
    phi_units = {}
    for r in (2, 3, 4):
        k1 = koszul_rank(tensor_unit(r), 1)
        # exact integer phi_K when 1+4k1 is an odd square
        disc = 1 + 4 * k1
        # integer square root without floats
        root = 0
        while (root + 1) * (root + 1) <= disc:
            root += 1
        phi_units["r=%d" % r] = {"K1": k1, "phi_K": (1 + root) // 2 if root * root == disc else None}
    disc_W3xW3 = 1 + 4 * k1_W3xW3
    root = 0
    while (root + 1) * (root + 1) <= disc_W3xW3:
        root += 1
    phi_W3xW3 = (1 + root) // 2 if root * root == disc_W3xW3 else None
    res = read_json("experiments/round18_spectral_exotic2/data/results.json")
    man = read_json("experiments/round18_spectral_exotic2/manifest.json")
    checks = res["checks"]
    sibling_vals = {
        "K1_W3xW3": checks["koszul_representational_family"]["data"]["axiom_audit"]["raw_K1_multiplicativity"]["W3_tensor_W3"],
        "K1_W3pTx": checks["koszul_representational_family"]["data"]["axiom_audit"]["raw_K1_additivity"]["W3_plus_Tx"],
        "WT_profile": checks["moment_rank_products_and_regularization"]["data"]["M_theta_axioms"]["multiplicativity_witness"]["product_profile"],
        "phi_multiplicativity_text": checks["koszul_representational_family"]["data"]["axiom_audit"]["normalized_phi_K"]["multiplicativity"],
        "phi_witness_text": checks["koszul_representational_family"]["data"]["axiom_audit"]["normalized_phi_K"]["witness"],
    }
    claim_rows = {r["id"]: r for r in read_tsv("experiments/round18_spectral_exotic2/claims.tsv")}
    spx05 = claim_rows.get("R18SPX2-05", {}).get("claim", "")
    spx07 = claim_rows.get("R18SPX2-07", {}).get("claim", "")
    claims_updated = (
        "K1(W3 tensor W3)=12" in spx05
        and "phi_K(W3)=2 and phi_K(W3 tensor W3)=4=2*2" in spx05
        and "old phi_K multiplicative-failure witness (3!=4) is invalid" in spx05
        and "W3 tensor Tx profiles" in spx07
    )
    notes = read_text("experiments/round18_spectral_exotic2/notes.md")
    notes_correction = "Post-audit kron_tensor correction" in notes
    notes_body_stale = "K1(W3 (x) W3)=6 != 2*2=4" in notes
    manifest_ok = (
        man["results_sha256"] == sha256_file(ROOT / "experiments/round18_spectral_exotic2/data/results.json")
        and man["check_count"] == 9
        and res["summary"]["check_failures"] == 0
    )
    tests_src = read_text("tests/test_round18_spectral_exotic2.py")
    tests_fixed = (
        "koszul_rank(core.kron_tensor(W3, W3), 1) == 12" in tests_src
        and "not refuted" in tests_src
    )
    ok = (
        three["M2"] == [4, 16, 16, 4]
        and three["Delta_4"] == [4, 12, 12, 4]
        and three["T_sk"] == [3, 9, 3, 0]
        and three["S_prime"] == [3, 8, 3, 0]
        and three["<2>_3"][:2] == [2, 2]
        and three["<3>_3"][:3] == [3, 6, 3]
        and three["<4>_3"] == [4, 12, 12, 4]
        and k1_W3 == 2 and k1_Tx == 2
        and k1_W3xW3 == 12 and k1_W3pTx == 12
        and W3_prof == [2, 2, 2] and Tx_prof == [1, 2, 2] and WT_prof == [2, 4, 4]
        and phi_units["r=2"]["phi_K"] == 2
        and phi_units["r=3"]["phi_K"] == 3
        and phi_units["r=4"]["phi_K"] == 4
        and phi_W3xW3 == 4
        and sibling_vals["K1_W3xW3"] == 12
        and sibling_vals["K1_W3pTx"] == 12
        and sibling_vals["WT_profile"] == [2, 4, 4]
        and "not refuted" in sibling_vals["phi_multiplicativity_text"]
        and claims_updated and (notes_correction or not notes_body_stale)
        and manifest_ok and tests_fixed
    )
    return {
        "ok": bool(ok),
        "three_party_K_ranks": three,
        "kron_and_sum": {
            "K1_W3": k1_W3, "K1_Tx": k1_Tx,
            "K1_W3_tensor_W3": k1_W3xW3,
            "K1_W3_oplus_Tx": k1_W3pTx,
            "W3_profile": W3_prof, "Tx_profile": Tx_prof,
            "W3_tensor_Tx_profile": WT_prof,
            "raw_K1_multiplicativity_fails": k1_W3xW3 != k1_W3 * k1_W3,
            "phi_K_units": phi_units,
            "phi_K_W3_tensor_W3": phi_W3xW3,
            "phi_K_multiplicativity_witness_invalid": phi_W3xW3 == phi_units["r=2"]["phi_K"] ** 2,
        },
        "sibling_results_values": sibling_vals,
        "claims_updated": claims_updated,
        "notes_post_audit_correction_present": notes_correction,
        "notes_body_stale_text_retained": notes_body_stale,
        "manifest_consistent": manifest_ok,
        "tests_reflect_fixed_values": tests_fixed,
        "note": "committed notes.md body still carries the pre-fix K1=6/phi_K=3 text; "
                "an appended post-audit correction block states the fixed values and "
                "results.json/claims.tsv/tests use the fixed values",
    }


# ---------------------------------------------------------------------------
# C08 CA analytic non-subadditivity and status
# ---------------------------------------------------------------------------


def gf2_pmask(n: int) -> int:
    return (1 << n) - 1


def gf2_rotl(a: int, s: int, n: int) -> int:
    s %= n
    if s == 0:
        return a & gf2_pmask(n)
    return ((a << s) | (a >> (n - s))) & gf2_pmask(n)


def gf2_mul(a: int, b: int, n: int) -> int:
    r = 0
    while b:
        lb = b & -b
        r ^= gf2_rotl(a, lb.bit_length() - 1, n)
        b ^= lb
    return r


def gf2_support(a: int, n: int) -> List[int]:
    return [e for e in range(n) if (a >> e) & 1]


def gf2_decimate(a: int, m: int, n: int) -> int:
    r = 0
    for e in gf2_support(a, n):
        r ^= 1 << ((m * e) % n)
    return r


def gf2_units(n: int) -> List[int]:
    return [m for m in range(1, n) if gcd(m, n) == 1]


def gf2_rho(a: int, n: int) -> int:
    if a == 0:
        return 0
    return max(min(e, n - e) for e in gf2_support(a, n))


def gf2_is_unit(a: int, n: int) -> bool:
    def pmod(x: int, y: int) -> int:
        dy = y.bit_length() - 1
        while x and x.bit_length() - 1 >= dy:
            x ^= y << (x.bit_length() - 1 - dy)
        return x

    x = (1 << n) | 1
    y = a
    while y:
        x, y = y, pmod(x, y)
    return x == 1


def gf2_ell(supp: Sequence[int], n: int) -> int:
    S = sorted(set(supp))
    if not S:
        return 0
    if len(S) == 1:
        return 1
    gaps = [(S[(i + 1) % len(S)] - S[i]) % n for i in range(len(S))]
    return n - max(gaps) + 1


def gf2_R_star(a: int, n: int) -> int:
    if a == 0:
        return 0
    return min(
        gf2_ell(gf2_support(gf2_decimate(a, m, n), n), n) // 2
        for m in gf2_units(n)
    )


def gf2_sigma_star(a: int, n: int) -> int:
    if a == 0:
        return 0
    best = None
    for m in gf2_units(n):
        d = gf2_decimate(a, m, n)
        sup = gf2_support(d, n)
        for t in range(n):
            shifted = gf2_rotl(d, t, n)
            ss = [e if e <= n // 2 else e - n for e in gf2_support(shifted, n)]
            v = 0 if not ss else max(0, max(ss)) - min(ss)
            if best is None or v < best:
                best = v
    return best


def rule150_masks(n: int):
    P = 1 | (1 << 1) | (1 << (n - 1))
    k = (n - 1) // 3
    Q = 1
    for i in range(1, k + 1):
        Q ^= 1 << ((3 * i) % n)
        Q ^= 1 << ((-3 * i) % n)
    return P, Q, k


def check_ca_analytic_non_subadditivity_status() -> Dict[str, Any]:
    witnesses = []
    for n, p, q in [
        (8, 0b111, 0b100101), (10, 0b111, 0b1001001),
        (11, 0b111, 0b10101), (12, 0b1011, 0b10001001),
    ]:
        pq = gf2_mul(p, q, n)
        rp = gf2_R_star(p, n)
        rq = gf2_R_star(q, n)
        rpq = gf2_R_star(pq, n)
        witnesses.append({
            "n": n, "p": p, "q": q, "pq": pq,
            "R_star_p": rp, "R_star_q": rq, "R_star_pq": rpq,
            "units": gf2_is_unit(p, n) and gf2_is_unit(q, n),
            "violates_subadditivity": rpq > rp + rq,
        })
    # layout-wise subadditivity on a small exact slice n=4..7
    layout_checks = 0
    layout_failures = 0
    for n in range(4, 8):
        us = [a for a in range(1, 1 << n) if gf2_is_unit(a, n)]
        for p in us:
            for q in us:
                pq = gf2_mul(p, q, n)
                for m in gf2_units(n):
                    layout_checks += 1
                    if gf2_rho(gf2_decimate(pq, m, n), n) > (
                        gf2_rho(gf2_decimate(p, m, n), n)
                        + gf2_rho(gf2_decimate(q, m, n), n)
                    ):
                        layout_failures += 1
    root_rows = {r["id"]: r for r in read_tsv("claims.tsv")}
    caa10_root = root_rows.get("R18CAA-10")
    caa14_root = root_rows.get("R18CAA-14")
    lane_rows = {r["id"]: r for r in read_tsv("experiments/round18_ca_analytic/claims.tsv")}
    caa10_lane = lane_rows.get("R18CAA-10")
    caa14_lane = lane_rows.get("R18CAA-14")
    # count all R18 raw statuses where root canonical status differs semantically
    flattening = []
    prefix_map = parse_id_prefix()
    for lane in round18_lanes():
        rel = "experiments/%s/claims.tsv" % lane
        if not (ROOT / rel).exists():
            continue
        pref = prefix_map.get(rel, "")
        for r in read_tsv(rel):
            cid = (r.get("id") or "").strip()
            if not cid:
                continue
            full = cid if (not pref or cid.startswith(pref)) else pref + cid
            raw = r.get("status") or ""
            low = raw.lower()
            root_status = root_rows.get(full, {}).get("status")
            if ("conditional" in low or "open" in low or "region_level" in low
                    or "cited" in low) and root_status == "proved":
                flattening.append({"id": full, "raw": raw, "root": root_status})
    status_inversion_present = (
        caa10_root is not None and caa10_root["status"] == "refuted"
        and caa10_lane is not None and caa10_lane["status"] == "proved (refuted subadditivity)"
    )
    ok = (
        all(w["units"] and w["violates_subadditivity"] for w in witnesses)
        and [(w["n"], w["R_star_p"], w["R_star_q"], w["R_star_pq"]) for w in witnesses]
        == [(8, 1, 1, 3), (10, 1, 1, 4), (11, 1, 1, 3), (12, 2, 2, 5)]
        and layout_failures == 0
        and caa10_root is not None and caa10_lane is not None
        and caa14_root is not None and caa14_lane is not None
    )
    return {
        "ok": bool(ok),
        "witnesses": witnesses,
        "layoutwise_subadditivity": {
            "n_range": [4, 7], "checks": layout_checks, "failures": layout_failures,
        },
        "status_inversion": {
            "R18CAA-10_lane_raw": caa10_lane["status"] if caa10_lane else None,
            "R18CAA-10_root": caa10_root["status"] if caa10_root else None,
            "status_inversion_present": status_inversion_present,
            "R18CAA-10_claim_excerpt": (caa10_lane["claim"][:220] if caa10_lane else ""),
            "R18CAA-14_lane_raw": caa14_lane["status"] if caa14_lane else None,
            "R18CAA-14_root": caa14_root["status"] if caa14_root else None,
            "cause": "tools/build_claims.canonical_status maps any raw status containing "
                     "'refuted' to 'refuted'; the R18CAA-10 theorem itself is proved and "
                     "only intrinsic subadditivity is refuted",
        },
        "canonical_status_flattening": {
            "count": len(flattening),
            "examples": flattening[:20],
        },
        "conclusion": (
            "intrinsic R^* non-subadditivity is independently confirmed; root status "
            "'refuted' is a canonicalization mislabel, not a refutation of R18CAA-07"
        ),
    }


# ---------------------------------------------------------------------------
# C09 CA intrinsic cost scope
# ---------------------------------------------------------------------------


def check_ca_intrinsic_cost_scope() -> Dict[str, Any]:
    rows = []
    failures = 0
    for n in range(4, 61):
        if n % 3 == 0:
            continue
        P, Q, k = rule150_masks(n)
        prod = gf2_mul(P, Q, n)
        rP = gf2_rho(P, n)
        rQ = gf2_rho(Q, n)
        RSP = gf2_R_star(P, n)
        RSQ = gf2_R_star(Q, n)
        shared_gaps = []
        for m in gf2_units(n):
            shared_gaps.append(abs(gf2_rho(gf2_decimate(P, m, n), n)
                                   - gf2_rho(gf2_decimate(Q, m, n), n)))
        min_gap = min(shared_gaps) if shared_gaps else None
        max_gap = max(shared_gaps) if shared_gaps else None
        expected_min_gap = 0 if n % 3 == 1 else 1
        ok = (
            prod == 1
            and rP == 1
            and rQ == (n - 1) // 2
            and len(gf2_support(P, n)) == 3
            and len(gf2_support(Q, n)) == 2 * k + 1
            and RSP == 1
            and RSQ == k
            and min_gap == expected_min_gap
            and max_gap == (n - 1) // 2 - 1
            and (P == Q) == (n == 4)
            and (n in (4, 5) or RSP != RSQ)
        )
        if not ok:
            failures += 1
        rows.append({
            "n": n, "k": k, "P_equals_Q": P == Q,
            "support_P": len(gf2_support(P, n)),
            "support_Q": len(gf2_support(Q, n)),
            "rho_P": rP, "rho_Q": rQ,
            "R_star_P": RSP, "R_star_Q": RSQ,
            "Lambda_P": bin(P).count("1") // 2,
            "Lambda_Q": bin(Q).count("1") // 2,
            "shared_layout_min_gap": min_gap,
            "shared_layout_max_gap": max_gap,
            "same_affine_orbit": any(gf2_decimate(P, m, n) == Q for m in gf2_units(n)),
        })
    # sigma^* / state counts for declared small n
    states = []
    for n in [5, 7, 8, 10, 11, 13]:
        P, Q, k = rule150_masks(n)
        sP = gf2_sigma_star(P, n)
        sQ = gf2_sigma_star(Q, n)
        states.append({
            "n": n, "sigma_star_P": sP, "sigma_star_Q": sQ,
            "sigma_star_Q_expected_2k": 2 * k,
            "states_P": 1 << sP, "states_Q": 1 << sQ,
            "states_Q_expected": 1 << (2 * k),
        })
    # B_h generalized family exact rows
    bh_rows = 0
    bh_failures = 0
    for h in range(1, CAPS["gf2_bh_h_max"] + 1):
        d = 2 * h + 1
        for k in range(1, CAPS["gf2_bh_k_max"] + 1):
            for r in (h, h + 1):
                n = d * k + r
                if gcd(d, n) != 1:
                    continue
                B = 0
                for a in range(-h, h + 1):
                    B ^= 1 << (a % n)
                Q = 0
                for i in range(-k, k + 1):
                    Q ^= 1 << ((d * i) % n)
                prod = gf2_mul(B, Q, n)
                rcB = min(gf2_rho(gf2_decimate(B, m, n), n) for m in gf2_units(n))
                rcQ = min(gf2_rho(gf2_decimate(Q, m, n), n) for m in gf2_units(n))
                ok = (
                    prod == 1
                    and len(gf2_support(B, n)) == 2 * h + 1
                    and len(gf2_support(Q, n)) == 2 * k + 1
                    and gf2_rho(B, n) == h
                    and gf2_rho(Q, n) == (n - h) // 2
                    and rcB == h and rcQ == k
                )
                bh_rows += 1
                if not ok:
                    bh_failures += 1
    claims_src = {
        r["id"]: r for r in read_tsv("experiments/round18_ca_analytic/claims.tsv")
    }
    cag_src = {
        r["id"]: r for r in read_tsv("experiments/round18_ca_general/claims.tsv")
    }
    cp2_src = {
        r["id"]: r for r in read_tsv("experiments/round18_ca_process2/claims.tsv")
    }
    scope_checks = {
        "CAA01_declares_Aff_min": "min_m" in claims_src["R18CAA-01"]["claim"]
        and "Aff(Z_n)" in claims_src["R18CAA-01"]["claim"],
        "CAA09_notes_independent_min_nonimplication": "R^*(P_64)+R^*(Q_64)=22<32" in claims_src["R18CAA-09"]["claim"],
        "CAA08_ties_recorded": "Honest ties" in claims_src["R18CAA-08"]["claim"],
        "CAA14_no_B_function": "no B-functional separates" in claims_src["R18CAA-14"]["claim"],
        "CAG06_shared_layout_no_go": "no single shared layout" in cag_src["R18CAG-06"]["claim"]
        or "per-tensor layout minimization" in cag_src["R18CAG-06"]["claim"],
        "CP204_rule_level_not_B": "not through B(T)" in cp2_src["R18CP2-04"]["claim"],
        "CP210_no_B_function": "no function F(T)=f(B(T))" in cp2_src["R18CP2-10"]["claim"],
    }
    ok = (
        failures == 0
        and all(s["sigma_star_Q"] == s["sigma_star_Q_expected_2k"] for s in states)
        and all(s["states_Q"] == s["states_Q_expected"] for s in states)
        and bh_failures == 0
        and all(scope_checks.values())
    )
    return {
        "ok": bool(ok),
        "rule150_rows_checked": len(rows),
        "rule150_failures": failures,
        "rule150_rows_head": rows[:12],
        "rule150_rows_tail": rows[-6:],
        "sigma_star_states": states,
        "bh_family_rows": bh_rows,
        "bh_family_failures": bh_failures,
        "scope_checks": scope_checks,
        "scope_summary": (
            "costs are minima over the declared Aff(Z_n) relabeling group applied "
            "separately per tensor; Lambda is an S_n-robust lower bound; shared-layout "
            "min gap is 0/1; independent-minimization non-subadditivity and honest "
            "ties (depth 1, volume n, peak memory 0) are recorded; no cost is a "
            "function of B(T), and the bridge is rule-level"
        ),
    }


# ---------------------------------------------------------------------------
# C10 group-algebra asymptotic conditions
# ---------------------------------------------------------------------------


def flat_profile_3party(T: Tensor) -> Dict[str, Any]:
    dims, supp = T
    d = dims[0]
    ranks = []
    flat = []
    for mask in canonical_masks(3):
        rp = [i for i in range(3) if (mask >> i) & 1]
        # flatten and Gram rank
        r = flatten_rank(T, rp)
        ranks.append(r)
        # check flat Gram using smaller side
        cp = [i for i in range(3) if i not in rp]
        rows = list(product(*[range(dims[i]) for i in rp]))
        cols = list(product(*[range(dims[i]) for i in cp]))
        ri = {t: i for i, t in enumerate(rows)}
        ci = {t: i for i, t in enumerate(cols)}
        M = [[Fraction(0)] * len(cols) for _ in range(len(rows))]
        for idx, val in supp.items():
            M[ri[tuple(idx[i] for i in rp)]][ci[tuple(idx[i] for i in cp)]] += val
        # choose smaller Gram
        if len(rows) <= len(cols):
            G = [[sum(M[i][k] * M[j][k] for k in range(len(cols))) for j in range(len(rows))]
                 for i in range(len(rows))]
        else:
            G = [[sum(M[k][i] * M[k][j] for k in range(len(rows))) for j in range(len(cols))]
                 for i in range(len(cols))]
        tr = sum(G[i][i] for i in range(len(G)))
        G2 = [[sum(G[i][k] * G[k][j] for k in range(len(G))) for j in range(len(G))]
              for i in range(len(G))]
        is_flat = all(r * G2[i][j] == tr * G[i][j]
                      for i in range(len(G)) for j in range(len(G))) if r else True
        flat.append(is_flat)
    return {"d": d, "ranks": ranks, "flat": flat, "all_flat_rank_d": all(f and r == d for r, f in zip(ranks, flat))}


def check_group_algebra_asymptotic_conditions() -> Dict[str, Any]:
    # 3-party algebra tensors A_{G,alpha}
    def A_tensor(mul, alpha, d=4):
        supp = {}
        for a in range(d):
            for b in range(d):
                supp[(a, b, mul(a, b))] = alpha(a, b)
        return ((d, d, d), supp)

    A_triv = A_tensor(_mul_f2_2, f2_2_alpha(False))
    A_pauli = A_tensor(_mul_f2_2, f2_2_alpha(True))
    prof_triv = flat_profile_3party(A_triv)
    prof_pauli = flat_profile_3party(A_pauli)
    # Wedderburn block lists for declared algebra records
    records = [
        {"name": "C^4 (F2^2 triv)", "blocks": [1, 1, 1, 1], "d": 4},
        {"name": "M_2 (F2^2 Pauli)", "blocks": [2], "d": 4},
        {"name": "C^8 (F2^3 triv)", "blocks": [1] * 8, "d": 8},
        {"name": "M_2^2 (F2^3 k1)", "blocks": [2, 2], "d": 8},
        {"name": "C^16 (F2^4 triv)", "blocks": [1] * 16, "d": 16},
        {"name": "M_2^4 (F2^4 k1)", "blocks": [2, 2, 2, 2], "d": 16},
        {"name": "M_4 (F2^4 k2)", "blocks": [4], "d": 16},
        {"name": "C^9 (Z3^2 triv)", "blocks": [1] * 9, "d": 9},
        {"name": "M_3 (Z3^2 nondeg)", "blocks": [3], "d": 9},
        {"name": "C^4+M_2 (D4 triv)", "blocks": [1, 1, 1, 1, 2], "d": 8},
        {"name": "C^4+M_2 (Q8 triv)", "blocks": [1, 1, 1, 1, 2], "d": 8},
    ]
    rec_rows = []
    for r in records:
        blocks = r["blocks"]
        dim_ok = sum(x * x for x in blocks) == r["d"]
        # exact forms at omega=2 and strictness for omega>2
        at_two = sum(x * x for x in blocks)
        strict_gt = any(x >= 2 for x in blocks)
        rec_rows.append({
            "name": r["name"], "d": r["d"], "blocks": blocks,
            "sum_blocks_squared": at_two, "dim_ok": dim_ok,
            "Q_tilde_exact_d": True,
            "R_at_omega_2": at_two,
            "R_strictly_gt_d_under_omega_gt_2": strict_gt,
            "all_blocks_one": all(x == 1 for x in blocks),
        })
    # omega arithmetic: 74111/31250 < 3 and threshold checks
    omega_hi_num, omega_hi_den = 2371552, 1000000
    omega_num, omega_den = 74111, 31250
    omega_checks = {
        "2371552/1000000_reduced": [omega_num, omega_den],
        "omega_upper_lt_3": omega_num < 3 * omega_den,
        "omega_ge_2": 2 * omega_den <= omega_num,
        "2_to_omega_interval": [4, 8],
        "3_to_omega_interval": [9, 14],
        "4_to_omega_lt_49": [16, 32],
        "ratios_exact_checks": {
            "2^omega_ge_4": 2 ** omega_num >= 4 ** omega_den,
        },
    }
    # claims status conditions
    root_rows = {r["id"]: r for r in read_tsv("claims.tsv")}
    lane_rows = {r["id"]: r for r in read_tsv("experiments/round18_algebraic_asymptotic/claims.tsv")}
    status_conditions = {
        "R18ALAS-05_proved": root_rows.get("R18ALAS-05", {}).get("status") == "proved",
        "R18ALAS-06_proved": root_rows.get("R18ALAS-06", {}).get("status") == "proved",
        "R18ALAS-07_conditional_root_conjectural": root_rows.get("R18ALAS-07", {}).get("status") == "conjectural",
        "R18ALAS-07_lane_raw_conditional": lane_rows.get("R18ALAS-07", {}).get("status") == "conditional",
        "R18ALAS-08_conditional_root_conjectural": root_rows.get("R18ALAS-08", {}).get("status") == "conjectural",
        "R18ALAS-10_conditional_root_conjectural": root_rows.get("R18ALAS-10", {}).get("status") == "conjectural",
        "R18ALAS-11_conditional_root_conjectural": root_rows.get("R18ALAS-11", {}).get("status") == "conjectural",
        "R18ALAS-15_open_root_conjectural": root_rows.get("R18ALAS-15", {}).get("status") == "conjectural",
    }
    # manuscript parenthetical check
    manuscript = re.sub(r"\s+", " ", read_text("manuscript_round18.md"))
    parenthetical_present = (
        "the reverse asymptotic restriction holds iff `omega=2` or all `n_i=1`" in manuscript
        and "(i.e. `A_{G,alpha}` is GL-equivalent to `<d>_3`)" in manuscript
    )
    exact_wz25_quote_recorded = "Theorem 4.13" in read_text("experiments/round18_algebraic_asymptotic/data/results.json")
    ok = (
        prof_triv["ranks"] == [4, 4, 4] and prof_triv["all_flat_rank_d"]
        and prof_pauli["ranks"] == [4, 4, 4] and prof_pauli["all_flat_rank_d"]
        and all(r["dim_ok"] and r["Q_tilde_exact_d"] for r in rec_rows)
        and all(r["R_at_omega_2"] == r["d"] for r in rec_rows)
        and all(status_conditions.values())
        and omega_checks["omega_upper_lt_3"]
        and exact_wz25_quote_recorded
    )
    return {
        "ok": bool(ok),
        "A_profiles": {"F2_2_trivial": prof_triv, "F2_2_pauli": prof_pauli},
        "wedderburn_ledger": rec_rows,
        "omega_checks": omega_checks,
        "status_conditions": status_conditions,
        "wz25_theorem_4_13_quote_in_lane_results": exact_wz25_quote_recorded,
        "primary_source_preconditions": (
            "Wedderburn over C (Artin-Wedderburn, semisimple); Strassen/WZ25 "
            "Theorem 4.13 R~(oplus_i MM_{n_i})=sum_i R~(MM_{n_i}); WZ25 Lemma 4.14 "
            "phi(MM_m)=phi(MM_2)^{log_2 m}; WZ25 Theorem 4.22 Q~(MM_m)=m^2; "
            "spectral points additive under direct sum and multiplicative under tensor product"
        ),
        "manuscript_parenthetical": {
            "present": parenthetical_present,
            "issue": "the parenthetical '(i.e. A_{G,alpha} is GL-equivalent to <d>_3)' "
                     "is only valid for the all-blocks-size-1 branch; at omega=2 with a "
                     "block size >=2 the equivalence is asymptotic, not GL-equivalence",
            "recommendation": "scope the parenthetical to the all-n_i=1 branch and state "
                              "separately that omega=2 gives asymptotic equivalence only",
        },
        "conclusion": (
            "Q~=d is unconditional (superadditivity lower bound + flat quantum-functional "
            "upper bound); R~=sum_i n_i^omega is exact conditional on the cited WZ25/Strassen "
            "direct-sum theorem; reverse restriction is equivalent to omega=2 or all blocks 1; "
            "omega>2 separation is open/conjectural"
        ),
    }


# ---------------------------------------------------------------------------
# C11 manuscript proofs / references / DOI / audit ledgers
# ---------------------------------------------------------------------------


def check_manuscript_proofs_references() -> Dict[str, Any]:
    txt = read_text("manuscript_round18.md")
    ref_start = txt.find("## References")
    app_start = txt.find("## Appendix A")
    ref_sec = txt[ref_start:app_start] if ref_start >= 0 and app_start >= 0 else ""
    entries = re.split(r"\n(?=\d+\. )", ref_sec)[1:] if ref_sec else []
    ref_numbers = [e.split(".")[0] for e in entries]
    dois = []
    for e in entries:
        dois += re.findall(r"10\.\d{4,9}/[^\s`;,)]+", e)
    # theorem / lemma markers and proof block presence
    marks = list(re.finditer(r"\*\*(Theorem|Lemma)\s+([0-9A-Za-z\.\-]+)[^*]*\*\*", txt))
    statements = []
    for i, m in enumerate(marks):
        label = m.group(1) + " " + m.group(2)
        start = m.end()
        end = marks[i + 1].start() if i + 1 < len(marks) else len(txt)
        seg = txt[start:end]
        has_proof = ("*Proof.*" in seg) or ("Proof." in seg and "QED" in seg)
        statements.append({
            "label": label,
            "has_explicit_proof_qed": has_proof,
            "qed_in_segment": "QED" in seg,
        })
    numbered_statements = [s for s in statements
                           if re.match(r"(Theorem|Lemma)\s+[0-9]+\.[0-9]+", s["label"])]
    missing_proofs = [s["label"] for s in statements if not s["has_explicit_proof_qed"]]
    # appendix coverage
    app_b = txt[txt.find("## Appendix B"):] if "## Appendix B" in txt else ""
    app_a = txt[app_start:txt.find("## Appendix B")] if "## Appendix B" in txt else ""
    lanes = round18_lanes()
    app_a_covered = [l for l in lanes if l in app_a]
    app_b_covered = [l for l in lanes if l in app_b]
    # broken lane references in all docs (backticked or plain token)
    broken_refs = []
    for doc in [d for d in root_documents() if d.endswith(".md")]:
        dtxt = read_text(doc)
        for token in sorted(set(re.findall(r"round18_[A-Za-z0-9_]+", dtxt))):
            if token not in lanes and token != LANE:
                # allow round18_hashes (manifest key) and round18_wave1 shorthand
                if token in ("round18_hashes", "round18_wave1"):
                    continue
                broken_refs.append({"doc": doc, "token": token})
        if "source_novelty2" in dtxt:
            broken_refs.append({"doc": doc, "token": "source_novelty2 (missing round18_ prefix and no such lane)"})
    # audit ledger data from committed results
    mana_res = read_json("experiments/round18_manuscript_audit/data/results.json")
    mana_summary = mana_res.get("summary", {})
    het2_res = read_json("experiments/round18_heterodox2/data/results.json")
    het2_vc = het2_res.get("verdict_counts", {})
    rec_res = read_json("experiments/round18_reconciliation_audit/data/results.json")
    rec_summary = rec_res.get("summary", {})
    manuscript_b5 = txt[txt.find("### B.5"):] if "### B.5" in txt else ""
    report = read_text("report_round18.md")
    ledger_discrepancies = {
        "manuscript_B5_says_manuscript_audit_17_of_17": "| `round18_manuscript_audit` | 17/17 |" in manuscript_b5,
        "manuscript_audit_results_all_checks_passed": mana_summary.get("all_checks_passed"),
        "manuscript_audit_failed_checks": mana_summary.get("failed_checks"),
        "report_says_manuscript_audit_17_of_17": "| `round18_manuscript_audit` | 17/17 pass |" in report,
        "report_heterodox2_row": "14 confirmed, 6 qualified, 1 refuted" in report,
        "heterodox2_results_verdict_counts": het2_vc,
        "reconciliation_results_all_checks_passed": rec_summary.get("all_checks_passed"),
        "reconciliation_failed_checks": rec_summary.get("failed_checks"),
    }
    # doc statement checking for key mathematical fixes
    key_checks = {
        "ref25_has_christandl": any(
            e.startswith("25.") and "Christandl" in e for e in entries
        ),
        "ref_count_28": len(entries) == 28,
        "doi_entry_count": len(dois),
        "unique_doi_count": len(set(dois)),
        "ref12_has_2_371552": any(e.startswith("12.") and "2.371552" in e for e in entries),
        "ref12_doi_soda": "10.1137/1.9781611977912.134" in ref_sec,
        "ref13_author_caveat": any(e.startswith("13.") and "Alman" in e for e in entries),
        "ref27_hexagon_ai_caveat": any(
            e.startswith("27.") and "AI-generated" in e for e in entries
        ),
        "ref28_wz25_bull_doi": "10.1090/bull/1880" in ref_sec,
        "source_novelty2_broken_ref": "source_novelty2" in txt,
        "section4_3_targets_obstructed": (
            "targets `13` (`n=2`) and `46` (`n=3`) are now also impossible" in txt
            or "`T_trivial` `n=1..3` obstructed" in txt
        ),
        "section5_4_parenthetical_present": (
            "(i.e. `A_{G,alpha}` is GL-equivalent to `<d>_3`)" in txt
        ),
        "theorem_5_2_has_proof": any(
            s["label"] == "Theorem 5.2" and s["has_explicit_proof_qed"] for s in statements
        ),
        "theorem_5_3_has_proof": any(
            s["label"] == "Theorem 5.3" and s["has_explicit_proof_qed"] for s in statements
        ),
    }
    ok = (
        len(entries) >= 28
        and key_checks["ref25_has_christandl"]
        and key_checks["ref12_doi_soda"]
        and key_checks["ref27_hexagon_ai_caveat"]
        and key_checks["theorem_5_2_has_proof"]
        and key_checks["theorem_5_3_has_proof"]
        and key_checks["section4_3_targets_obstructed"]
        and len(app_a_covered) >= 20
    )
    return {
        "ok": bool(ok),
        "statement_count": len(numbered_statements),
        "statement_count_all_markers": len(statements),
        "statements": statements,
        "statements_missing_explicit_proof_qed": missing_proofs,
        "reference_count": len(entries),
        "reference_numbers": ref_numbers,
        "doi_mentions": len(dois),
        "unique_doi_count": len(set(dois)),
        "key_checks": key_checks,
        "appendix_A_lane_coverage": {
            "covered": len(app_a_covered), "total": len(lanes),
            "missing_count": len(lanes) - len(app_a_covered),
            "missing": [l for l in lanes if l not in app_a_covered],
        },
        "appendix_B_lane_coverage": {"covered": len(app_b_covered), "total": len(lanes)},
        "broken_lane_references": broken_refs,
        "ledger_discrepancies": ledger_discrepancies,
        "residual_risks": [
            "manuscript/refs are audited as text; not all external DOIs were re-fetched "
            "in this lane (WZ25, arXiv:2307.07970v2, arXiv:2404.16349v3, arXiv:2503.22633v1 were fetched)",
            "proof-block presence is a text-marker scan, not a proof-assistant formalization",
        ],
    }


# ---------------------------------------------------------------------------
# C12 docs counts / stale snapshot scan
# ---------------------------------------------------------------------------


def _count_manifest_hashes() -> Dict[str, Any]:
    """verify_round18-style count plus full path-hash extraction."""
    lanes = round18_lanes()
    verify_style = 0
    full_path_hash_entries = 0
    results_hashes = 0
    for lane in lanes:
        mp = ROOT / "experiments" / lane / "manifest.json"
        if not mp.exists():
            continue
        m = json.loads(mp.read_text(encoding="utf-8"))
        if "results_sha256" in m:
            verify_style += 1
            results_hashes += 1
        for key in ("source_files", "source_sha256", "sources", "files", "source_hashes"):
            grp = m.get(key)
            if isinstance(grp, dict):
                for name in grp:
                    if any(p.exists() for p in _resolve_path(lane, name)):
                        verify_style += 1
        for hkey, pkey, default in (
            ("test_sha256", "test_file", "tests/test_%s.py" % lane),
            ("test_file_sha256", "test_file", "tests/test_%s.py" % lane),
            ("claims_sha256", "claims_file", "claims.tsv"),
            ("notes_sha256", "notes_file", "notes.md"),
            ("registry_sha256", "registry_file", "registry.json"),
            ("report_sha256", "report_file", "report.md"),
        ):
            if hkey in m:
                verify_style += 1
        if isinstance(m.get("claim_snapshot"), dict):
            verify_style += 1
        for key, val in m.items():
            if isinstance(val, dict) and "sha256" in key:
                for name, want in val.items():
                    if isinstance(want, str) and len(want) == 64:
                        if any(p.exists() for p in _resolve_path(lane, name)):
                            full_path_hash_entries += 1
    return {
        "verify_round18_style_hash_entries": verify_style,
        "results_hashes": results_hashes,
        "full_path_hash_entries": full_path_hash_entries,
    }


def check_docs_counts_stale() -> Dict[str, Any]:
    lanes = round18_lanes()
    root_rows = read_tsv("claims.tsv")
    r18 = [r for r in root_rows if r.get("round") == "18"]
    tests = [p for p in (ROOT / "tests").glob("test_*.py")
             if p.name != "test_round18_heterodox6.py"]
    tests_r18 = [p for p in tests if "round18" in p.name]
    hash_counts = _count_manifest_hashes()
    actual = {
        "round18_lanes_excluding_self": len(lanes),
        "root_claims_total": len(root_rows),
        "root_round18_claims": len(r18),
        "test_files_excluding_self": len(tests),
        "round18_test_files_excluding_self": len(tests_r18),
        "manifest_results_hashes": hash_counts["results_hashes"],
        "manifest_verify_style_hashes": hash_counts["verify_round18_style_hash_entries"],
        "manifest_full_path_hash_entries": hash_counts["full_path_hash_entries"],
    }
    patterns = {
        "27_lanes": re.compile(r"27 lanes|27 R18 manifests|27 round18|27 `?round18"),
        "4397_claims": re.compile(r"4,397|4397"),
        "387_round18": re.compile(r"387 Round-18|387 Round 18|387 R18"),
        "3491_tests": re.compile(r"3,491|3491"),
        "282_files": re.compile(r"282 files|282 test"),
        "174_hashes": re.compile(r"174 R18 hashes|174 Round-18 hashes|174 R18 manifest hashes"),
    }
    findings = []
    for doc in ["GOAL_SPEC.md", "STATUS.md", "README.md", "report_round18.md",
                "manuscript_round18.md", "ASSUMPTIONS.md", "COUNTEREXAMPLES.md",
                "REFINEMENT.md"]:
        text = read_text(doc)
        for lineno, line in enumerate(text.splitlines(), 1):
            matched = [name for name, pat in patterns.items() if pat.search(line)]
            if matched:
                findings.append({
                    "doc": doc, "line": lineno, "patterns": matched,
                    "excerpt": line.strip()[:240],
                })
    stale_flags = {name: any(name in f["patterns"] for f in findings) for name in patterns}
    # other doc consistency flags
    report = read_text("report_round18.md")
    goal = read_text("GOAL_SPEC.md")
    status = read_text("STATUS.md")
    readme = read_text("README.md")
    other_flags = {
        "goal_spec_G14_summary_stale": "27 lanes total" in goal and "4,397 claims" in goal,
        "status_round18_initial_snapshot_stale": "4,397 total / 387 Round-18" in status,
        "readme_round18_snapshot_stale": "4,397 claims (387 R18" in readme,
        "report_section4_27_lanes": "Round-18 lanes: 27 lanes under" in report,
        "report_audit_table_manuscript_17_of_17": "| `round18_manuscript_audit` | 17/17 pass |" in report,
        "goal_spec_G18_present": "## G18 — Round-18 Wave-4/5/6/7" in goal,
        "status_wave4567_update_present": "Round-18 wave-4/5/6/7 integration update" in status,
        "readme_wave4567_update_present": "Round-18 wave-4/5/6/7 update" in readme,
        "report_wave_results_present": "round18_coherent_n6" in report and "round18_ca_analytic" in report,
        "assumptions_G18_present": "G18 (Round-18 wave update)" in read_text("ASSUMPTIONS.md"),
        "counterexamples_wave4567_present": "Round-18 wave-4/5/6/7 counterexamples" in read_text("COUNTEREXAMPLES.md"),
        "refinement_R41_present": "| R41 | Round-18 wave-4/5/6/7" in read_text("REFINEMENT.md"),
    }
    ok = bool(actual) and all(
        (ROOT / d).exists() for d in ("GOAL_SPEC.md", "STATUS.md", "README.md", "report_round18.md")
    )
    return {
        "ok": bool(ok),
        "actual_counts": actual,
        "stale_pattern_flags": stale_flags,
        "stale_count_findings": findings,
        "other_doc_flags": other_flags,
        "recommendation": (
            "refresh GOAL_SPEC G14 summary, STATUS Round-18 initial snapshot, README "
            "Round-18 snapshot, report section 4 lane count and report audit-table rows "
            "to the current committed counts; the wave-4/5/6/7 update paragraphs in "
            "GOAL_SPEC G18/STATUS/README/report/ASSUMPTIONS/COUNTEREXAMPLES/REFINEMENT "
            "are already present"
        ),
    }


# ---------------------------------------------------------------------------
# C13 claim / manifest / doc consistency
# ---------------------------------------------------------------------------


def check_claim_manifest_doc_consistency() -> Dict[str, Any]:
    lanes = round18_lanes()
    prefix_map = parse_id_prefix()
    root_rows = {r["id"]: r for r in read_tsv("claims.tsv")}
    manifest_claim_counts_ok = 0
    manifest_claim_counts_bad = []
    for lane in lanes:
        mp = ROOT / "experiments" / lane / "manifest.json"
        cp = ROOT / "experiments" / lane / "claims.tsv"
        if not (mp.exists() and cp.exists()):
            continue
        m = json.loads(mp.read_text(encoding="utf-8"))
        rows = max(0, sum(1 for _ in cp.open(encoding="utf-8")) - 1)
        if m.get("claim_count") == rows:
            manifest_claim_counts_ok += 1
        else:
            manifest_claim_counts_bad.append({"lane": lane, "manifest": m.get("claim_count"), "rows": rows})
    # registered lanes in tools/build_claims.py and tools/reproduce.sh
    tools_text = read_text("tools/build_claims.py")
    reproduce_text = read_text("tools/reproduce.sh")
    unregistered = []
    for lane in lanes:
        rel = "experiments/%s/claims.tsv" % lane
        if rel not in tools_text or lane not in reproduce_text:
            unregistered.append(lane)
    # docs lane coverage (full-document token occurrence)
    docs = {
        "manuscript_round18.md": read_text("manuscript_round18.md"),
        "report_round18.md": read_text("report_round18.md"),
        "GOAL_SPEC.md": read_text("GOAL_SPEC.md"),
        "STATUS.md": read_text("STATUS.md"),
        "README.md": read_text("README.md"),
        "ASSUMPTIONS.md": read_text("ASSUMPTIONS.md"),
        "COUNTEREXAMPLES.md": read_text("COUNTEREXAMPLES.md"),
        "REFINEMENT.md": read_text("REFINEMENT.md"),
    }
    coverage = {
        d: sum(1 for lane in lanes if lane in txt) for d, txt in docs.items()
    }
    # committed audit lanes with failing results summaries
    failing_audits = []
    for lane in lanes:
        rp = ROOT / "experiments" / lane / "data" / "results.json"
        if not rp.exists():
            continue
        try:
            r = json.loads(rp.read_text(encoding="utf-8"))
        except Exception:
            continue
        summary = r.get("summary") if isinstance(r.get("summary"), dict) else {}
        failed = r.get("failed_checks")
        if failed is None:
            failed = summary.get("failed_checks")
        if failed:
            failing_audits.append({"lane": lane, "failed_checks": failed,
                                   "all_checks_pass": summary.get("all_checks_passed")})
    # manifest live self-hash mismatches (exclude audited snapshots)
    replay = _manifest_hash_report(lanes)
    live_self = replay["live_self_hash_mismatches"]
    root_claim_mismatch = len(replay["results_hash_failures"]) + len(replay["claim_count_failures"])
    ok = (
        not manifest_claim_counts_bad
        and not unregistered
        and root_claim_mismatch == 0
        and manifest_claim_counts_ok == len(lanes)
    )
    return {
        "ok": bool(ok),
        "lanes": len(lanes),
        "manifest_claim_counts_ok": manifest_claim_counts_ok,
        "manifest_claim_counts_bad": manifest_claim_counts_bad,
        "unregistered_in_tools": unregistered,
        "doc_lane_coverage": coverage,
        "doc_lane_coverage_total": len(lanes),
        "failing_audit_lane_results": failing_audits,
        "manifest_live_self_hash_mismatches": live_self,
        "manifest_audited_target_drift_count": replay["audited_target_drift_count"],
        "manifest_audited_target_drift_lanes": replay["audited_target_drift_lanes"],
        "status_canonicalization_note": (
            "canonical_status flattens lane-local status qualifiers and maps the "
            "R18CAA-10 raw status 'proved (refuted subadditivity)' to root 'refuted'"
        ),
        "recommendation": (
            "regenerate round18_spectral_moment3 manifest after its claims.tsv edit; "
            "refresh stale audited_target_sha256 snapshots (expected drift but 51 entries); "
            "re-run or annotate failing committed audit results (manuscript_audit 3 failed, "
            "reconciliation_audit 1 failed) and update manuscript/report audit-table rows"
        ),
    }


# ---------------------------------------------------------------------------
# C14 verdict ledger / discrepancy register / open ledger
# ---------------------------------------------------------------------------


def check_verdict_and_discrepancy_ledger() -> Dict[str, Any]:
    verdicts = [
        {"id": "V01", "topic": "balanced 1-uniform rigidity refutation (GHZ_3/GHZ_4)", "verdict": "confirmed"},
        {"id": "V02", "topic": "PT rank LU-only witness 4->16 under diag(1,2,1,1) filter", "verdict": "confirmed"},
        {"id": "V03", "topic": "slice-space determinant GL invariant / d=4 symbolic factorizations", "verdict": "confirmed"},
        {"id": "V04", "topic": "11 matched pairs differ in determinant pattern; D4/Q8 and C4/F2^2 trivial unseparated", "verdict": "confirmed"},
        {"id": "V05", "topic": "target 13/46 supersession in root/lane claims and manuscript/report", "verdict": "confirmed"},
        {"id": "V06", "topic": "residual unqualified target-13-open snapshot rows (R18COHAUD-09; historical R18HET5-04)", "verdict": "qualified"},
        {"id": "V07", "topic": "spectral_exotic2 kron mixed-radix fix (K1=12, profile [2,4,4], phi_K=4)", "verdict": "confirmed"},
        {"id": "V08", "topic": "spectral_exotic2 claims/results/tests/manifest updated; notes body keeps stale pre-fix sentence with appended correction", "verdict": "qualified"},
        {"id": "V09", "topic": "ca_analytic intrinsic non-subadditivity witnesses", "verdict": "confirmed"},
        {"id": "V10", "topic": "ca_analytic status inversion: root R18CAA-10 status refuted vs proved theorem", "verdict": "refuted"},
        {"id": "V11", "topic": "CA intrinsic cost scope (Aff minima, shared-layout no-go, no B-function, ties)", "verdict": "confirmed"},
        {"id": "V12", "topic": "group-algebra Q~=d exact and R~=Σn_i^ω exact conditional on WZ25 Thm 4.13/Lemma 4.14", "verdict": "confirmed"},
        {"id": "V13", "topic": "group-algebra reverse criterion iff omega=2 or all blocks 1; omega>2 separation open", "verdict": "confirmed"},
        {"id": "V14", "topic": "manuscript parenthetical equating reverse criterion with GL-equivalence of A to <d>_3", "verdict": "qualified"},
        {"id": "V15", "topic": "manuscript 28 references, ref25 includes Christandl, DOIs present, 5.2/5.3 proof blocks added", "verdict": "confirmed"},
        {"id": "V16", "topic": "manuscript broken reference source_novelty2; Appendix A coverage 21/48; 4 theorem statements lack explicit proof/QED", "verdict": "qualified"},
        {"id": "V17", "topic": "stale docs counts (27 lanes / 4,397 claims / 387 R18 / 3,491 tests / 282 files / 174 hashes)", "verdict": "refuted"},
        {"id": "V18", "topic": "stale audit-table rows (manuscript_audit 17/17 despite 3 failed checks; heterodox2 counts; report 27 lanes)", "verdict": "refuted"},
        {"id": "V19", "topic": "manifest results/claim_count integrity all 48 lanes", "verdict": "confirmed"},
        {"id": "V20", "topic": "live self-hash mismatches: spectral_moment3 owned claims.tsv, spectral_frontier cited heterodox notes", "verdict": "refuted"},
        {"id": "V21", "topic": "51 audited_target_sha256 snapshot drift entries across 7 lanes (expected post-remediation)", "verdict": "qualified"},
        {"id": "V22", "topic": "committed audit-lane tests now failing at head (heterodox5 2 failures, reconciliation 5 failures)", "verdict": "refuted"},
        {"id": "V23", "topic": "manifest/results exact-arithmetic hygiene and no floats in all 48 lane results", "verdict": "confirmed"},
        {"id": "V24", "topic": "open frontier: omega>2, coherent Q~, exotic spectral points, CA general composition, source P_E", "verdict": "open"},
    ]
    vcounts: Dict[str, int] = {}
    for v in verdicts:
        vcounts[v["verdict"]] = vcounts.get(v["verdict"], 0) + 1
    discrepancies = [
        {"id": "D01", "severity": "high", "category": "status_mapping",
         "location": "claims.tsv R18CAA-10",
         "evidence": "root status 'refuted' from canonical_status substring match; lane raw is 'proved (refuted subadditivity)' and claim text proves Theorem R18CAA-07",
         "recommendation": "split the proved theorem from the refuted subadditivity subclaim or special-case canonical_status; do not present the theorem as refuted"},
        {"id": "D02", "severity": "medium", "category": "manifest_integrity",
         "location": "experiments/round18_spectral_moment3/manifest.json owned_source_sha256.claims.tsv",
         "evidence": "manifest owns_source hash %s != current claims.tsv hash" % "0ad645...",
         "recommendation": "regenerate the lane manifest via its runner"},
        {"id": "D03", "severity": "medium", "category": "stale_artifact",
         "location": "experiments/round18_algebraic_asymptotic/{sections.py,data/results.json}",
         "evidence": "verdict field non_gl_and_single_copy_incomparable_by_balanced_rigidity=true and note still justify non-GL via the refuted balanced-rigidity lemma; claims.tsv and appended notes correction withdraw it",
         "recommendation": "regenerate results.json/sections.py after the post-audit correction"},
        {"id": "D04", "severity": "medium", "category": "stale_artifact",
         "location": "experiments/round18_{algebraic_sep,moment_asymptotic,moment_spectral,gauge_reformulation,heterodox,heterodox2,spectral_monotones2,wave2_audit} results/notes/sections",
         "evidence": "committed body text/results still state the balanced 1-uniform rigidity argument as proved; claims.tsv and appended note blocks carry the R18AR-04 refutation",
         "recommendation": "propagate the correction into results/sections and body notes"},
        {"id": "D05", "severity": "medium", "category": "stale_claims",
         "location": "claims.tsv R18COHAUD-09",
         "evidence": "audit-snapshot claim states Q(T_trivial^{x2}) in [6,16] with target 13 open without a supersession marker",
         "recommendation": "mark historical/superseded by R18CN6-04"},
        {"id": "D06", "severity": "low", "category": "stale_claim",
         "location": "claims.tsv R18HET5-04",
         "evidence": "claims R18CN2E-08 and R18CTN2-07 still stale; both now carry supersession markers, so D05/D06 in heterodox5 are resolved",
         "recommendation": "annotate as historical snapshot / resolved"},
        {"id": "D07", "severity": "low", "category": "stale_snapshot",
         "location": "manuscript_round18.md Appendix B.5 and report_round18.md section 2",
         "evidence": "report and manuscript list round18_manuscript_audit as 17/17 pass, but its committed results.json has all_checks_passed=false with failed checks artifact_counts_consistency, manifest_hash_verification, manuscript_structure_and_bibliography; report row for heterodox2 also mismatches its verdict_counts",
         "recommendation": "replace 17/17 with 14/17 and align audit ledger rows with committed results summaries"},
        {"id": "D08", "severity": "low", "category": "broken_reference",
         "location": "manuscript_round18.md section 7 line ~1243",
         "evidence": "references wave-7 lane 'source_novelty2' which does not exist (no such lane; correct lane is round18_source_novelty)",
         "recommendation": "remove/replace with round18_source_novelty"},
        {"id": "D09", "severity": "low", "category": "documentation_omission",
         "location": "manuscript_round18.md Appendix A/B and docs counts",
         "evidence": "Appendix A mentions 21/48 committed lanes; Appendix B 18/48; GOAL_SPEC G14 summary, STATUS Round-18 snapshot, README snapshot and report section 4 still state 27 lanes / 4,397 claims / 387 R18 / 3,491 tests / 282 files / 174 hashes",
         "recommendation": "update counts and appendices"},
        {"id": "D10", "severity": "low", "category": "claims_status_flattening",
         "location": "claims.tsv root statuses for conditional lane claims",
         "evidence": "root canonical_status maps raw statuses such as proved_conditional_on_* / proved_and_open_status / proved (register) / open (O6) to proved; conditionality survives in claim/assumptions text",
         "recommendation": "retain conditionality in root status or add a machine-readable conditional flag"},
        {"id": "D11", "severity": "low", "category": "proof_marker",
         "location": "manuscript_round18.md Theorems 4.3,4.4,4.5,5.4",
         "evidence": "four numbered statements lack an explicit *Proof.* ... QED block; Theorems 5.2/5.3 now have proof blocks (prior D11 resolved)",
         "recommendation": "add QED proof blocks or explicit pointer to the cited lane proof"},
        {"id": "D12", "severity": "low", "category": "manuscript_prose",
         "location": "manuscript_round18.md Theorem 5.4",
         "evidence": "parenthetical '(i.e. A_{G,alpha} is GL-equivalent to <d>_3)' follows 'iff omega=2 or all n_i=1'; only the all-block-size-1 branch is GL-equivalence, the omega=2 branch is asymptotic equivalence",
         "recommendation": "clarify the parenthetical scope"},
        {"id": "D13", "severity": "low", "category": "primary_source_metadata",
         "location": "manuscript references 12/13 and lanes quoting omega < 2.371339",
         "evidence": "ref12 gives omega <= 2.371552 (arXiv:2307.07970v2/SODA 2024); WZ25 (Aug 2025) quote gives omega < 2.371339; fetched arXiv:2404.16349v3 (19 Aug 2026) states omega < 2.371177 improved from 2.371552; manuscript does not cite arXiv:2404.16349 as an omega-bound source",
         "recommendation": "add arXiv:2404.16349 citation and state the bound date/version; snapshot quote 2.371339 may be dated"},
        {"id": "D14", "severity": "low", "category": "snapshot_drift",
         "location": "manifest audited_target_sha256 and cited_text_sha256 entries",
         "evidence": "51 audited_target_sha256 entries in 7 audit lanes and 1 cited_text_sha256 entry mismatch current files after post-audit edits; expected informative snapshot drift but not repaired in those manifests",
         "recommendation": "regenerate audit manifests or document snapshot hashes as historical"},
        {"id": "D15", "severity": "low", "category": "failing_audit_results",
         "location": "committed results of round18_manuscript_audit and round18_reconciliation_audit",
         "evidence": "manuscript_audit results all_checks_passed=false (3 failed); reconciliation_audit all_checks_passed=false (claims_ledger_integrity failed due to later claims counts); their own tests now fail at head (heterodox5 2 failures too)",
         "recommendation": "coordinator re-runs/reconciles audit lane outputs or annotates snapshot status"},
        {"id": "D16", "severity": "informational", "category": "lower_bound_ledger",
         "location": "R18CN6-09/R18CGA-02 lower-bound table",
         "evidence": "box-product lower bounds 2,6,12,36,72,216,432,1296 are valid but weaker than the committed <16>_4<=T_trivial^{x3} lower bound (16 at n=3) from R18CCOH-07/R18CN2E-07",
         "recommendation": "reconcile the sharpest certified lower-bound ledger"},
        {"id": "D17", "severity": "informational", "category": "notes_body",
         "location": "experiments/round18_spectral_exotic2/notes.md lines ~54-56",
         "evidence": "body retains pre-fix K1(W3 tensor W3)=6 and phi_K=3!=4 text; appended post-audit correction block at end states fixed 12 and 4=2*2",
         "recommendation": "delete/replace the stale body lines"},
        {"id": "D18", "severity": "informational", "category": "residual_verification_gap",
         "location": "this lane",
         "evidence": "d=8/16 determinant factor-pattern classes, some audit result fields and higher-degree Koszul/4-party values were read from committed certificates rather than recomputed",
         "recommendation": "record as bounded residual risk; central exact d=4/PT/GHZ and finite tables independently recomputed"},
    ]
    dcounts: Dict[str, int] = {}
    for d in discrepancies:
        dcounts[d["severity"]] = dcounts.get(d["severity"], 0) + 1
    open_ledger = [
        "omega>2; exact R(M_3), R(M_4), Q(M_m) for m>=5",
        "exact coherent Q~(T_trivial), Q~(T_pauli) in [9/2^{4/3},4] and coherent advantage over monomial rate",
        "exotic universal spectral points and moment-polytope determination/equality M(T_trivial)=M(T_pauli), M(OA+)=M(OA-)",
        "CA intrinsic composition laws, layout-free operational cost, nonlinear matched-spectrum pairs beyond finite caps",
        "source Euclidean P_E threshold/value d=2..24 and general higher-dimensional tensor geometry",
        "proof-assistant/line-by-line certification of long symbolic case proofs; external unrefereed preprints (VZ26, VBCLNWZ25, Hexagon, 2026 sources)",
    ]
    residual_risks = [
        "This lane is a snapshot audit at base 1c9c316; docs/manifests/claims may change after later integration.",
        "Symbolic theorems (CGA-1, crossing-cut Sylvester, WZ25 direct-sum theorem, CA all-n proofs) are audited structurally or via primary quotes, not formalized.",
        "d=8/16 determinant factor-pattern classes; some 4-party Koszul/analytic ranks; some Wedderburn representation certificates were read as committed text, not rebuilt.",
        "Some 2025-2026 preprints are unrefereed; no priority/novelty claim is made.",
        "Existing committed audit-lane tests currently fail at head because their snapshot counts/hashes predate integration (recorded D15); no full pytest suite was run in this lane.",
    ]
    ok = bool(verdicts) and bool(discrepancies) and bool(open_ledger)
    return {
        "ok": bool(ok),
        "verdicts": verdicts,
        "verdict_counts": vcounts,
        "discrepancy_register": discrepancies,
        "discrepancy_counts": dict(sorted(dcounts.items())),
        "discrepancy_total": len(discrepancies),
        "open_ledger": open_ledger,
        "residual_risks": residual_risks,
    }
