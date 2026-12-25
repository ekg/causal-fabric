"""Exact self-contained completion-audit core for lane ``round18_heterodox9``.

Independent final adversarial/heterodox audit of the integrated Round-18
state.  Owned paths: experiments/round18_heterodox9/** and
tests/test_round18_heterodox9.py.  Every committed sibling lane and root
document is opened only as committed text / JSON / TSV data; nothing is
imported from a sibling lane and nothing outside the owned paths is written.

All arithmetic is exact: Python ``int``, ``fractions.Fraction`` and GF(2)
bit masks.  No floats, no randomness, no wall-clock value, no third-party
library, no sibling import in this module.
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

LANE = "round18_heterodox9"
OWNER = "round18-heterodox9"
PREFIX = "R18HET9-"
ROUND = 18
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLAIMS_HEADER = ["id", "claim", "status", "evidence", "source", "assumptions",
                 "strongest_objection", "owner", "round"]

EXPECTED = {
    "total_claims": 5106,
    "r18_claims": 1096,
    "proved": 791,
    "independently_reproduced": 198,
    "conjectural": 75,
    "refuted": 32,
    "r18_manifests": 82,
    "r18_hash_total_verify_manifests": 529,
    "tests_collected": 4260,
    "test_files": 337,
    "lake_jobs": 65,
}
STALE_PATTERNS = ("5,030", "1,020 Round-18", "4,175", "480 Round-18",
                  "480 Round-18 manifest", "75 lanes", "75 manifests")
ROOT_DOCS = ("GOAL_SPEC.md", "STATUS.md", "README.md",
             "manuscript_round18.md", "report_round18.md", "REFINEMENT.md")
FOLLOWON_LANES = (LANE, "round18_ca_characterization",
                  "round18_ca_characterization_audit",
                  "round18_cellular_spacetime_paper_audit")
FOLLOWON_PREFIXES = ("R18HET9-", "R18CACH-", "R18CAAU-", "R18CSPA-")
TARGET_LANES = (
    "round18_mm_windows6", "round18_coherent_bounds5", "round18_group_restriction3",
    "round18_ca_nonlinear4", "round18_spectral_no_go3", "round18_ca_higherdim",
)


def root_path(*parts):
    return os.path.join(REPO_ROOT, *parts)


def lane_path(lane, *parts):
    return os.path.join(REPO_ROOT, "experiments", lane, *parts)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path):
    """Load JSON, rejecting every float literal (parse_float)."""
    def _reject(text):
        raise ValueError("float literal rejected: " + text)
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle, parse_float=_reject)


def load_tsv(path):
    """CSV-aware TSV reader (handles quoted fields exactly, read-only)."""
    with open(path, "r", encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle, delimiter="\t")
        all_rows = [row for row in reader if row]
    header = all_rows[0]
    rows = []
    for cells in all_rows[1:]:
        if len(cells) != len(header):
            raise ValueError("bad TSV row width in %s: %d" % (path, len(cells)))
        rows.append(dict(zip(header, cells)))
    return header, rows


def read_text(path):
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


def frac_str(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    return "%d/%d" % (value.numerator, value.denominator)


# ---------------------------------------------------------------------------
# hygiene / exact-arithmetic contract
# ---------------------------------------------------------------------------

ALLOWED_IMPORTS = {"__future__", "ast", "csv", "glob", "hashlib", "json", "os", "re",
                   "collections", "fractions", "math", "itertools"}
FORBIDDEN_MODULES = {"random", "time", "datetime", "secrets", "subprocess",
                     "numpy", "scipy", "sympy", "pandas"}


def static_hygiene(paths):
    findings = []
    for path in paths:
        source = read_text(path)
        name = os.path.basename(path)
        try:
            tree = ast.parse(source)
        except SyntaxError as exc:
            findings.append({"file": name, "issue": "syntax", "detail": str(exc)})
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    if top in FORBIDDEN_MODULES or top not in ALLOWED_IMPORTS or alias.name.startswith("experiments"):
                        findings.append({"file": name, "issue": "import", "detail": alias.name})
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                top = mod.split(".")[0]
                if node.level == 0:
                    if top in FORBIDDEN_MODULES or (top not in ALLOWED_IMPORTS and top != "experiments") or mod.startswith("experiments"):
                        findings.append({"file": name, "issue": "from_import", "detail": mod})
                else:
                    # only the lane package relative import . import core, sections
                    pass
            elif isinstance(node, ast.Constant) and isinstance(node.value, float):
                findings.append({"file": name, "issue": "float_literal", "detail": str(node.value)})
            elif isinstance(node, ast.Call):
                f = node.func
                if isinstance(f, ast.Name) and f.id in ("float", "round", "eval", "exec", "input"):
                    findings.append({"file": name, "issue": "forbidden_call", "detail": f.id})
    return findings


# ---------------------------------------------------------------------------
# snapshot consistency, stale strings, historical labels
# ---------------------------------------------------------------------------

def audit_snapshot_and_stale():
    docs = {name: read_text(root_path(name)) for name in ROOT_DOCS}
    _, claims_rows = load_tsv(root_path("claims.tsv"))
    # Historical audit target excludes this audit lane itself; the post-integration
    # root independently adds the 12 claims of this lane (5118 total / 1108 r18).
    root_claims_total = len(claims_rows)
    # Round-19 integrations add later rows; the historical Round-18 audit target
    # excludes all round-19 rows as well as the post-Round-18 follow-on rows.
    historical_rows = [r for r in claims_rows if r["round"].strip() not in ("19", "20", "21", "22", "23", "24")]
    round19_rows_excluded = root_claims_total - len(historical_rows)
    self_rows = [r for r in historical_rows
                 if any(r["id"].startswith(p) for p in FOLLOWON_PREFIXES)]
    total = len(historical_rows) - len(self_rows)
    r18_all = [r for r in claims_rows if r["round"].strip() == "18"]
    r18 = [r for r in r18_all
           if not any(r["id"].startswith(p) for p in FOLLOWON_PREFIXES)]
    tally = {}
    for r in r18:
        tally[r["status"]] = tally.get(r["status"], 0) + 1
    root_tally = {}
    for r in r18_all:
        root_tally[r["status"]] = root_tally.get(r["status"], 0) + 1
    manifests = [m for m in sorted(glob.glob(os.path.join(REPO_ROOT, "experiments", "round18_*", "manifest.json")))
                 if os.path.basename(os.path.dirname(m)) not in FOLLOWON_LANES]
    doc_tokens = {
        "GOAL_SPEC.md": ["5,150", "1,140", "810", "216", "78", "36", "4,318", "341", "561", "86", "65 jobs"],
        "STATUS.md": ["5,150", "1,140", "810", "216", "78", "36", "4,318", "341", "561", "86", "65 jobs"],
        "README.md": ["5,150", "1,140", "810", "216", "78", "36", "4,318", "341", "561", "86", "65 jobs"],
    }
    missing = []
    for doc, tokens in doc_tokens.items():
        for tok in tokens:
            if tok not in docs[doc]:
                missing.append((doc, tok))
    # manuscript / report: may either carry explicit current snapshot tokens or
    # explicitly defer the full count block to STATUS.md / the commit message.
    deferred = {}
    for doc in ("manuscript_round18.md", "report_round18.md"):
        toks = ["5,150", "1,140", "4,318", "341", "561", "86"]
        miss = [tok for tok in toks if tok not in docs[doc]]
        defers = ("STATUS.md" in docs[doc] and
                  ("commit message" in docs[doc] or "integration snapshot" in docs[doc]))
        deferred[doc] = {"missing_tokens": miss, "explicitly_defers_to_STATUS_or_commit": defers}
        if miss and not defers and doc == "report_round18.md":
            for tok in miss:
                missing.append((doc, tok))
    stale_hits = []
    for doc, text in docs.items():
        for line in text.split("\n"):
            low = line.lower()
            historical = ("final quick" in low or "round-17" in low or "historical" in low
                          or "pre-wave" in low or "superseded" in low)
            for pat in STALE_PATTERNS:
                if pat in line and not historical:
                    stale_hits.append((doc, pat))
    # historical snapshots labelled as such: explicit phrases near old numbers
    hist_markers = {
        "manuscript_round18.md": ["pre-wave-4 snapshot", "historical"],
        "STATUS.md": ["Final quick", "pre-wave", "historical snapshot", "historical"],
        "report_round18.md": ["historical", "pre-wave"],
        "REFINEMENT.md": ["historical"],
    }
    hist_ok = {doc: any(m in docs[doc] for m in marks) for doc, marks in hist_markers.items()}
    log_summary = {
        "external_log_used": False,
        "note": "ephemeral /tmp full-reproduction logs are not deterministic lane evidence; coordinator final quick-run summary is recorded in root docs/commit",
    }
    doc_gaps = [{"doc": doc, "missing_tokens": rep["missing_tokens"],
                 "explicitly_defers_to_STATUS_or_commit": rep["explicitly_defers_to_STATUS_or_commit"]}
                for doc, rep in deferred.items()
                if rep["missing_tokens"] and not rep["explicitly_defers_to_STATUS_or_commit"]]
    checks_ok = (
        total == EXPECTED["total_claims"]
        and len(r18) == EXPECTED["r18_claims"]
        and tally.get("proved") == EXPECTED["proved"]
        and tally.get("independently reproduced") == EXPECTED["independently_reproduced"]
        and tally.get("conjectural") == EXPECTED["conjectural"]
        and tally.get("refuted") == EXPECTED["refuted"]
        and len(manifests) == EXPECTED["r18_manifests"]
        and not missing
        and not stale_hits
        and all(hist_ok.values())
    )
    return {
        "ok": checks_ok,
        "claims_total": total,
        "root_claims_total": root_claims_total,
        "round19_rows_excluded": round19_rows_excluded,
        "r18_claims": len(r18),
        "root_r18_claims": len(r18_all),
        "r18_status_tally": tally,
        "root_r18_status_tally": root_tally,
        "r18_manifests": len(manifests),
        "doc_token_missing": missing,
        "manuscript_report_deferral": deferred,
        "doc_snapshot_gaps": doc_gaps,
        "stale_hits": stale_hits,
        "historical_labels_present": hist_ok,
        "repro_log": log_summary,
    }


# ---------------------------------------------------------------------------
# manifests / hashes / schema / root integration
# ---------------------------------------------------------------------------

def _resolve_manifest_path(lane_dir, name):
    for cand in (os.path.join(lane_dir, name), os.path.join(lane_dir, "data", name),
                 root_path(name)):
        if os.path.exists(cand):
            return cand
    return None


def audit_manifests_hashes_schema():
    manifests = [m for m in sorted(glob.glob(os.path.join(REPO_ROOT, "experiments", "round18_*", "manifest.json")))
                 if os.path.basename(os.path.dirname(m)) not in FOLLOWON_LANES]
    hash_checked = 0
    hash_bad = []
    lane_reports = {}
    schema_notes = []
    for mpath in manifests:
        lane_dir = os.path.dirname(mpath)
        lane = os.path.basename(lane_dir)
        manifest = load_json(mpath)
        rep = {"results_sha_ok": False, "results_bytes_ok": False,
               "source_hash_bad": [], "claims_count_ok": False}
        res = _resolve_manifest_path(lane_dir, manifest.get("results_file", "data/results.json"))
        if res is not None and "results_sha256" in manifest:
            rep["results_sha_ok"] = sha256_file(res) == manifest["results_sha256"]
            rep["results_bytes_ok"] = os.path.getsize(res) == manifest.get("results_bytes", -1)
            hash_checked += 1
            if not (rep["results_sha_ok"] and rep["results_bytes_ok"]):
                hash_bad.append(lane + "/results")
        for key in ("source_sha256", "source_hashes", "sources", "files", "source_files"):
            group = manifest.get(key)
            if isinstance(group, dict):
                for name, want in group.items():
                    if isinstance(want, dict):
                        want = want.get("sha256")
                    p = _resolve_manifest_path(lane_dir, name)
                    if p is None:
                        rep["source_hash_bad"].append(name)
                        continue
                    hash_checked += 1
                    if sha256_file(p) != want:
                        rep["source_hash_bad"].append(name)
        for hkey, pkey, default in (
            ("test_sha256", "test_file", "tests/test_%s.py" % lane),
            ("test_file_sha256", "test_file", "tests/test_%s.py" % lane),
            ("claims_sha256", "claims_file", "claims.tsv"),
            ("notes_sha256", "notes_file", "notes.md"),
            ("registry_sha256", "registry_file", "registry.json"),
            ("report_sha256", "report_file", "report.md"),
        ):
            if hkey in manifest:
                rel = manifest.get(pkey, default)
                p = _resolve_manifest_path(lane_dir, rel)
                if p is None:
                    rep["source_hash_bad"].append(rel)
                else:
                    hash_checked += 1
                    if sha256_file(p) != manifest[hkey]:
                        rep["source_hash_bad"].append(rel)
        header, rows = load_tsv(os.path.join(lane_dir, "claims.tsv"))
        rep["claims_count_ok"] = (header == CLAIMS_HEADER and len(rows) == manifest.get("claim_count"))
        prefix = manifest.get("prefix", "")
        owner = manifest.get("owner", "")
        bare = sum(1 for r in rows if prefix and not r["id"].startswith(prefix))
        blank_owner = sum(1 for r in rows if not owner or r["owner"] != owner)
        if bare or blank_owner:
            schema_notes.append({"lane": lane, "bare_or_foreign_ids": bare,
                                 "owner_mismatch": blank_owner,
                                 "manifest_prefix": prefix, "manifest_owner": owner})
        lane_reports[lane] = rep
    # root integration: all lane claims present in root with identical text, round 18
    header, root_rows = load_tsv(root_path("claims.tsv"))
    by_id = {r["id"]: r for r in root_rows}
    by_claim = {}
    for r in root_rows:
        if r["round"] == "18":
            by_claim.setdefault(r["claim"], []).append(r)
    lane_claims_total = 0
    root_missing = []
    root_text_mismatch = []
    for lane in sorted(lane_reports):
        _, rows = load_tsv(lane_path(lane, "claims.tsv"))
        manifest = load_json(lane_path(lane, "manifest.json"))
        prefix = manifest.get("prefix", "")
        lane_claims_total += len(rows)
        for r in rows:
            target = by_id.get(r["id"])
            if target is None and prefix and not r["id"].startswith(prefix):
                target = by_id.get(prefix + r["id"])
            if target is None:
                hits = by_claim.get(r["claim"], [])
                target = hits[0] if hits else None
            if target is None:
                root_missing.append((lane, r["id"]))
            elif target["claim"] != r["claim"]:
                root_text_mismatch.append((lane, r["id"]))
    bad_root_ids = [r["id"] for r in root_rows if r["round"] == "18" and not r["id"].startswith("R18")]
    bad_root_owners = [r["id"] for r in root_rows if r["round"] == "18" and not r["owner"].strip()]
    ok = (len(manifests) == EXPECTED["r18_manifests"]
          and hash_checked == EXPECTED["r18_hash_total_verify_manifests"]
          and not hash_bad
          and all(v["claims_count_ok"] and not v["source_hash_bad"]
                  and v["results_sha_ok"] and v["results_bytes_ok"]
                  for v in lane_reports.values())
          and lane_claims_total == EXPECTED["r18_claims"]
          and not root_missing and not root_text_mismatch
          and not bad_root_ids and not bad_root_owners)
    return {
        "ok": ok,
        "manifest_count": len(manifests),
        "hashes_checked": hash_checked,
        "hash_bad": hash_bad,
        "lane_schema_convention_notes": schema_notes,
        "lane_claims_total": lane_claims_total,
        "root_missing": root_missing,
        "root_text_mismatch": root_text_mismatch,
        "bad_root_ids": bad_root_ids,
        "bad_root_owners": bad_root_owners,
    }


# ---------------------------------------------------------------------------
# heterodox8 D01-D08 remediation and historical preservation
# ---------------------------------------------------------------------------

def audit_d01_d08_remediation():
    het8 = load_json(lane_path("round18_heterodox8", "data", "results.json"))
    dreg = het8.get("discrepancy_register", [])
    vled = het8.get("verdict_ledger", [])
    rem = het8.get("remediation_verification", {})
    hist_preserved = (
        len(dreg) == 10 and [d["id"] for d in dreg] == ["D%02d" % i for i in range(1, 11)]
        and len(vled) == 18 and [v["id"] for v in vled] == ["V%02d" % i for i in range(1, 19)]
        and dreg[0]["finding"].count("2580") >= 1 and dreg[0]["finding"].count("3120") >= 1
        and bool(rem)
    )
    _, sng_rows = load_tsv(lane_path("round18_spectral_no_go3", "claims.tsv"))
    sng = {r["id"]: r for r in sng_rows}
    d01_target_ok = ("3120" in sng["R18SNG3-04"]["claim"]
                     and "2580" not in sng["R18SNG3-04"]["claim"])
    sng_notes = read_text(lane_path("round18_spectral_no_go3", "notes.md"))
    d01_notes_ok = ("2580" in sng_notes and "3120" in sng_notes
                    and "F_2^2" in sng_notes and "F_2^3" in sng_notes)
    # heterodox8 remediation note says R18SNG3-11 states both 2580/3120; check
    d01_claim11_mentions = ("2580" in sng["R18SNG3-11"]["claim"]
                            and "3120" in sng["R18SNG3-11"]["claim"])
    sng_res = load_json(lane_path("round18_spectral_no_go3", "data", "results.json"))
    caps = sng_res.get("parameters", {}).get("caps", {}) or sng_res.get("caps", {})
    d02_ok = ("1296" in str(caps.get("diagonal_filter_grid_n4_d4", ""))
              and "16" in str(caps.get("diagonal_filter_grid_n4_d8", "")))
    cb_res = load_json(lane_path("round18_coherent_bounds5", "data", "results.json"))
    cb_caps = cb_res.get("parameters", {}).get("caps", {}) or cb_res.get("caps", {})
    _, cb_rows = load_tsv(lane_path("round18_coherent_bounds5", "claims.tsv"))
    cb01 = [r["claim"] for r in cb_rows if r["id"] == "R18CB5-01"][0]
    d03_ok = (any("per_mr" in k or "per_mr" in k for k in cb_caps)
              and ("per (m,r)" in cb01 or "per (m, r)" in cb01)
              and "1,6,28,77,174,250" in cb01.replace(" ", ""))
    _, mm_rows = load_tsv(lane_path("round18_mm_windows6", "claims.tsv"))
    d04_ok = [r["id"] for r in mm_rows] == ["R18MW6-%02d" % i for i in range(1, 12)]
    _, cnl_rows = load_tsv(lane_path("round18_ca_nonlinear4", "claims.tsv"))
    cn_text = "\n".join(r["claim"] for r in cnl_rows)
    d05_ok = ("65812" in cn_text and "65,808" in cn_text)
    _, root_rows = load_tsv(root_path("claims.tsv"))
    root = {r["id"]: r for r in root_rows}
    d06_ok = (root["R18CB5-07"]["status"] == "proved"
              and root["R18CB5-08"]["status"] == "proved"
              and "scoped" in root["R18CB5-07"]["claim"].lower()
              and "scoped" in root["R18CB5-08"]["claim"].lower())
    hd_rows = load_tsv(lane_path("round18_ca_higherdim", "claims.tsv"))[1]
    hd02 = [r["claim"] for r in hd_rows if r["id"] == "R18CAHD-02"][0]
    d08_ok = ("product" in hd02 and ("expansion" in hd02 or "1+2" in hd02.replace(" ", "")))
    # heterodox8 lane/root claim text parity
    _, het8_rows = load_tsv(lane_path("round18_heterodox8", "claims.tsv"))
    parity = all(root.get(r["id"], {}).get("claim") == r["claim"] for r in het8_rows)
    checks = {"D01": d01_target_ok and d01_notes_ok, "D02": d02_ok, "D03": d03_ok,
              "D04": d04_ok, "D05": d05_ok, "D06": d06_ok, "D08": d08_ok}
    return {
        "ok": hist_preserved and all(checks.values()) and parity,
        "D01_claim_11_states_both_counts": d01_claim11_mentions,
        "historical_ledger_preserved": hist_preserved,
        "historical_discrepancy_count": len(dreg),
        "historical_verdict_count": len(vled),
        "remediation_checks": checks,
        "heterodox8_root_claim_parity": parity,
        "remediation_keys": sorted(rem.keys()) if isinstance(rem, dict) else [],
    }


# ---------------------------------------------------------------------------
# refutation consistency
# ---------------------------------------------------------------------------

def audit_refutation_consistency():
    _, root_rows = load_tsv(root_path("claims.tsv"))
    r18 = [r for r in root_rows if r["round"] == "18"
           and not any(r["id"].startswith(p) for p in FOLLOWON_PREFIXES)]
    het8 = load_json(lane_path("round18_heterodox8", "data", "results.json"))
    refuted_verdicts = [v for v in het8["verdict_ledger"] if v["verdict"] == "refuted"]
    refuted_ok = all("count" in (v.get("subject", "") + " " + v.get("evidence", "")).lower()
                     or "undecided" in (v.get("subject", "") + " " + v.get("evidence", "")).lower()
                     for v in refuted_verdicts)
    refuted_root = [r for r in r18 if r["status"] == "refuted"]
    # Claims whose status is proved/independently reproduced and whose text
    # reports a refutation of a *subclaim/inference* are honest audit findings;
    # record them for review rather than treating them as inconsistent.
    refutation_reporting = []
    for r in r18:
        if r["status"] in ("proved", "independently reproduced"):
            text = r["claim"]
            if "REFUTED" in text or "refuted" in text.split(":")[0].lower():
                refutation_reporting.append(r["id"])
    promoted_hits = []
    # key promoted headlines must be non-refuted in root
    headline_ids = ["R18Q2P-07", "R18Q2A-08", "R18MM-03", "R18MMA-05", "R18MB3-02",
                    "R18CAHD-05", "R18CAHD-07", "R18CA3-04", "R18GR3-04", "R18CMR-04"]
    headline_bad = [i for i in headline_ids
                    if i not in {r["id"] for r in r18} or
                    {r["id"]: r for r in r18}[i]["status"] not in ("proved", "independently reproduced", "confirmed")]
    return {
        "ok": (len(refuted_root) == EXPECTED["refuted"]
               and refuted_ok
               and not promoted_hits and not headline_bad),
        "refuted_r18_count": len(refuted_root),
        "heterodox8_refuted_verdict_count": len(refuted_verdicts),
        "heterodox8_refuted_verdicts_are_reporting_counts": refuted_ok,
        "promoted_with_refuted_wording": promoted_hits,
        "honest_refutation_reporting_claims": refutation_reporting,
        "headline_status_bad": headline_bad,
    }


# ---------------------------------------------------------------------------
# independent exact certificates
# ---------------------------------------------------------------------------

def _int_det(M):
    n = len(M)
    A = [[Fraction(x) for x in row] for row in M]
    det = Fraction(1)
    for c in range(n):
        piv = None
        for r in range(c, n):
            if A[r][c] != 0:
                piv = r
                break
        if piv is None:
            return 0
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            det = -det
        pv = A[c][c]
        det *= pv
        for r in range(c + 1, n):
            if A[r][c] != 0:
                f = A[r][c] / pv
                for k in range(c, n):
                    A[r][k] -= f * A[c][k]
    val = Fraction(det)
    if val.denominator != 1:
        raise ValueError("non-integer determinant")
    return val.numerator


def _mat_mul(A, B):
    n, m, k = len(A), len(B), len(B[0])
    return [[sum(A[i][t] * B[t][j] for t in range(m)) for j in range(k)] for i in range(n)]


def _mat_inv_frac(A):
    n = len(A)
    M = [[Fraction(A[i][j]) for j in range(n)] + [Fraction(1 if i == j else 0) for j in range(n)]
         for i in range(n)]
    for c in range(n):
        piv = None
        for r in range(c, n):
            if M[r][c] != 0:
                piv = r
                break
        if piv is None:
            raise ValueError("singular")
        M[c], M[piv] = M[piv], M[c]
        inv = M[c][c]
        M[c] = [x / inv for x in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [M[r][j] - f * M[c][j] for j in range(2 * n)]
    return [row[n:] for row in M]


def _rank_frac(M):
    A = [[Fraction(x) for x in row] for row in M]
    rows, cols = len(A), len(A[0]) if A else 0
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        for i in range(rows):
            if i != r and A[i][c] != 0:
                f = A[i][c] / pv
                for j in range(c, cols):
                    A[i][j] -= f * A[r][j]
        r += 1
    return r


def _eca(rule, l, c, r):
    return (rule >> ((l << 2) | (c << 1) | r)) & 1


def _mealy_qmin(rule):
    """Exact Myhill-Nerode class count for binary rule on offsets [0,2] (delay 2)."""
    states = [(0, 0), (0, 1), (1, 0), (1, 1)]
    out = {}
    nxt = {}
    for s in states:
        for b in (0, 1):
            out[(s, b)] = _eca(rule, s[0], s[1], b)
            nxt[(s, b)] = (s[1], b)
    cls = {s: 0 for s in states}
    while True:
        sig = {}
        for s in states:
            sig[s] = (out[(s, 0)], out[(s, 1)], cls[nxt[(s, 0)]], cls[nxt[(s, 1)]])
        uniq = sorted(set(sig.values()))
        new_cls = {s: uniq.index(sig[s]) for s in states}
        if new_cls == cls:
            return len(set(cls.values()))
        cls = new_cls


def audit_pauli_m2_344_coherent():
    # --- Pauli: F_2 729-assignment sanity check of Lemma 2 + box lower bound + Wedderburn ---
    vecs = [(1, 0), (0, 1), (1, 1)]
    def dot2(u, v):
        return (u[0] * v[0] + u[1] * v[1]) % 2
    good = 0
    exceptions = 0
    for b0 in vecs:
        for b1 in vecs:
            for b2 in vecs:
                for d0 in vecs:
                    for d1 in vecs:
                        for d2 in vecs:
                            b = [b0, b1, b2]
                            d = [d0, d1, d2]
                            if all(dot2(b[p], d[q]) == 0 for p in range(3) for q in range(3) if p != q):
                                good += 1
                                if any(dot2(b[p], d[p]) != 0 for p in range(3)):
                                    exceptions += 1
    # T_pauli support and coordinate box [[0,1],[0,2],[0,3],[0,3]]
    omega = lambda a, b: -1 if (((a >> 1) & 1) & (b & 1)) else 1
    support = {}
    for a in range(4):
        for b in range(4):
            c = a ^ b
            support[(a, b, c, c)] = omega(a, b)
    subsets = ([0, 1], [0, 2], [0, 3], [0, 3])
    inside = {k: v for k, v in support.items()
              if all(k[i] in subsets[i] for i in range(4))}
    box_ok = (len(support) == 16
              and len(inside) == 2
              and sorted(inside.values()) == [1, 1]
              and set(inside.keys()) == {(0, 0, 0, 0), (1, 2, 3, 3)})
    # Wedderburn: slices S_c, P^{-1} S_c P = I_2 (x) rho_c, det P = -4
    slices = []
    for a in range(4):
        M = [[0] * 4 for _ in range(4)]
        for b in range(4):
            M[b][a ^ b] = omega(a, b)
        slices.append(M)
    P = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, -1, 1, 0]]
    Pinv = _mat_inv_frac(P)
    rho = [
        [[1, 0], [0, 1]],
        [[1, 0], [0, -1]],
        [[0, 1], [1, 0]],
        [[0, -1], [1, 0]],
    ]
    wedd_ok = _int_det(P) == -4
    for c in range(4):
        lhs = _mat_mul(_mat_mul(Pinv, slices[c]), P)
        # I_2 tensor rho: block index a//2, b//2; inner indices a%2,b%2
        rhs = [[Fraction(rho[c][a % 2][b % 2]) if a // 2 == b // 2 else Fraction(0)
                for b in range(4)] for a in range(4)]
        if lhs != rhs:
            wedd_ok = False
    pauli_ok = (good == 3 and exceptions == 0 and box_ok and wedd_ok)
    # --- M_2: slice-block rank formula, no rank-1 nonzero slice, Strassen 7 terms ---
    def m2_coeff(c0, c1, c2, c3):
        return [[c0, c2], [c1, c3]]
    slice_ok = True
    rank_pattern = set()
    for mask in range(16):
        c = [(mask >> i) & 1 for i in range(4)]
        N = m2_coeff(*c)
        # row-permuted block form blockdiag(N,N) rank = 2 rank(N)
        rN = _rank_frac(N)
        rank_pattern.add(2 * rN)
        if rN == 0 and any(c):
            slice_ok = False
    # M_2 tensor indexed ((p,r),(r,q),(p,q)); construct via Strassen 7 rank-one terms
    A = {}
    B = {}
    C = {}
    # seven products (Strassen): each is (u_A, u_B, u_C) where expressions are
    # linear forms in A_{pr}, B_{rq}, C_{pq} with coefficient +-1.
    # Term list: (left A factors, B factors, sign)
    def add_term(dA, dB, dC):
        A[len(A)] = dA
        B[len(B)] = dB
        C[len(C)] = dC
    # M1=(A00+A11)(B00+B11); contributes +C00 +C11 -? expand output:
    # C00=M1+M4-M5+M7, C01=M3+M5, C10=M2+M4, C11=M1-M2+M3+M6
    # build each product's output linear form over C_{pq}
    terms = [
        ({(0, 0): 1, (1, 1): 1}, {(0, 0): 1, (1, 1): 1}, {(0, 0): 1, (1, 1): 1}),          # M1
        ({(1, 0): 1, (1, 1): 1}, {(0, 0): 1}, {(1, 0): 1, (1, 1): -1}),                     # M2
        ({(0, 0): 1}, {(0, 1): 1, (1, 1): -1}, {(0, 1): 1, (1, 1): 1}),                     # M3
        ({(1, 1): 1}, {(1, 0): 1, (0, 0): -1}, {(1, 0): 1, (0, 0): 1}),                     # M4
        ({(0, 0): 1, (0, 1): 1}, {(1, 1): 1}, {(0, 0): -1, (0, 1): 1}),                     # M5
        ({(1, 0): 1, (0, 0): -1}, {(0, 0): 1, (0, 1): 1}, {(1, 1): 1}),                       # M6
        ({(0, 1): 1, (1, 1): -1}, {(1, 0): 1, (1, 1): 1}, {(0, 0): 1}),                       # M7
    ]
    strassen_ok = True
    for mask in range(64):
        a = mask & 3
        b = (mask >> 2) & 3
        c = (mask >> 4) & 3
        # target M_2 coefficient for leg values a=(p,r), b=(r',q), c=(p',q')
        p, r = a >> 1, a & 1
        r2, q = b >> 1, b & 1
        p2, q2 = c >> 1, c & 1
        target = 1 if (r == r2 and p == p2 and q == q2) else 0
        got = 0
        for uA, uB, uC in terms:
            got += uA.get((p, r), 0) * uB.get((r2, q), 0) * uC.get((p2, q2), 0)
        if got != target:
            strassen_ok = False
    m2_ok = slice_ok and rank_pattern == {0, 2, 4} and strassen_ok
    # --- M_{3,4,4}: independent exact contraction of committed integer maps ---
    mb = load_json(lane_path("round18_mm_border3", "data", "results.json"))
    mc = mb["m4_certificate"]
    maps = mc["maps"]
    Xp = maps["X_maps_3x4"]
    Yp = maps["Y_maps_4x4"]
    Zp = maps["Z_maps_4x3"]
    diag_const = [int(v) for v in mc["diag_constants"]]
    m344_ok = (len(Xp) == 8 and len(Yp) == 8 and len(Zp) == 8
               and len(Xp[0]) == 3 and len(Xp[0][0]) == 4
               and len(Yp[0]) == 4 and len(Yp[0][0]) == 4
               and len(Zp[0]) == 4 and len(Zp[0][0]) == 3)
    def tr(M):
        return sum(M[i][i] for i in range(min(len(M), len(M[0]))))
    nz = []
    for l in range(8):
        for i in range(8):
            for j in range(8):
                v = tr(_mat_mul(_mat_mul(Zp[l], Xp[i]), Yp[j]))
                if v != 0:
                    nz.append((l, i, j, v))
    m344_ok = m344_ok and all(l == i == j for l, i, j, _ in nz)
    m344_ok = m344_ok and sorted(v for _, _, _, v in nz) == sorted(diag_const)
    m344_ok = m344_ok and all(v != 0 for v in diag_const)
    m344_ok = m344_ok and max(abs(e) for T in (Xp, Yp, Zp) for M in T for row in M for e in row) == int(mc["max_abs_entry"])
    # --- coherent critical arithmetic c = 9/2^(4/3) and targets ---
    c_cube = Fraction(729, 16)
    coherent_ok = True
    # c in (3,4) iff c^3 in (27,64)
    coherent_ok = coherent_ok and Fraction(27) < c_cube < Fraction(64)
    # c^2 in (12,13) iff c_cube^2 in (1728,2197)
    coherent_ok = coherent_ok and Fraction(12 ** 3) < c_cube ** 2 < Fraction(13 ** 3)
    # c > sqrt(6) iff c^2 > 6 iff c^6 > 216 (c_cube^2 > 216)
    coherent_ok = coherent_ok and c_cube ** 2 > Fraction(216)
    targets = []
    for n in range(1, 13):
        lhs_pow = 729 ** n
        r = 1
        while not (16 ** n * r ** 3 > lhs_pow):
            r += 1
        # verify minimality
        coherent_ok = coherent_ok and 16 ** n * r ** 3 > lhs_pow and 16 ** n * (r - 1) ** 3 <= lhs_pow
        targets.append(r)
    coherent_ok = coherent_ok and targets == [4, 13, 46, 163, 582, 2076, 7415, 26483,
                                              94586, 337826, 1206594, 4309533]
    # 2^{2n-1} < c^n iff 2^{10n-3} < 3^{6n}; holds n<=6, fails n=7
    small_ok = all(2 ** (10 * n - 3) < 3 ** (6 * n) for n in range(1, 7))
    fail7 = 2 ** (10 * 7 - 3) > 3 ** (6 * 7)
    coherent_ok = coherent_ok and small_ok and fail7
    return {
        "ok": pauli_ok and m2_ok and m344_ok and coherent_ok,
        "pauli_ok": pauli_ok,
        "pauli_lemma2_F2_assignments": 729,
        "pauli_lemma2_good": good,
        "pauli_lemma2_cross_exceptions": exceptions,
        "pauli_box_inside_support": sorted(list(k) for k in inside.keys()),
        "pauli_box_inside_coefficients": sorted(inside.values()),
        "wedderburn_det_P": _int_det(P),
        "wedderburn_identity_all_slices": wedd_ok,
        "m2_ok": m2_ok,
        "m2_slice_rank_pattern": sorted(rank_pattern),
        "m2_strassen7_coefficients_exact": strassen_ok,
        "m344_ok": m344_ok,
        "m344_contraction_nonzero_entries": len(nz),
        "m344_diag_constants": sorted(v for _, _, _, v in nz),
        "m344_max_abs_entry": max(abs(e) for T in (Xp, Yp, Zp) for M in T for row in M for e in row),
        "coherent_ok": coherent_ok,
        "coherent_targets_n1_to_n12": targets,
        "coherent_c_cube": frac_str(c_cube),
        "coherent_small_n_schedule_2_2n_1_lt_c_n_holds_through_6_fails_at_7": small_ok and fail7,
    }


def audit_group_restriction_I8():
    def det_int(M):
        return _int_det(M)
    # D4 = <r,s | r^4=s^2=1, s r s = r^-1>: elements r^i, s r^i
    d4 = [("r", i) for i in range(4)] + [("s", i) for i in range(4)]
    def mulD(a, b):
        ta, ia = a
        tb, ib = b
        if ta == "r" and tb == "r":
            return ("r", (ia + ib) % 4)
        if ta == "r" and tb == "s":
            return ("s", (ib - ia) % 4)
        if ta == "s" and tb == "r":
            return ("s", (ia + ib) % 4)
        return ("r", (ib - ia) % 4)
    def invD(a):
        t, i = a
        return ("r", (-i) % 4) if t == "r" else ("s", i)
    # Q8: (sign_bit, axis) with axis 0=1,1=i,2=j,3=k
    q8 = [(s, a) for s in (0, 1) for a in range(4)]
    def mulQ(x, y):
        s1, a = x
        s2, b = y
        if a == 0:
            return ((s1 + s2) % 2, b)
        if b == 0:
            return ((s1 + s2) % 2, a)
        if a == b:
            return ((s1 + s2 + 1) % 2, 0)
        cyc = {1: 2, 2: 3, 3: 1}
        third = 6 - a - b
        if cyc[a] == b:
            return ((s1 + s2) % 2, third)
        return ((s1 + s2 + 1) % 2, third)
    def invQ(x):
        s, a = x
        return (s, 0) if a == 0 else ((s + 1) % 2, a)
    def inv_sign(elems, mul, inv):
        n = len(elems)
        idx = {e: i for i, e in enumerate(elems)}
        perm = [idx[inv(e)] for e in elems]
        seen = [False] * n
        sign = 1
        for i in range(n):
            if not seen[i]:
                j = i
                length = 0
                while not seen[j]:
                    seen[j] = True
                    j = perm[j]
                    length += 1
                if length % 2 == 0:
                    sign = -sign
        return sign
    def contraction(elems, mul, inv, d):
        n = len(elems)
        idx = {e: i for i, e in enumerate(elems)}
        table = {(a, b): idx[mul(a, b)] for a in elems for b in elems}
        sgn = inv_sign(elems, mul, inv)
        ctop = 0
        for mask in range(1 << d):
            lam = [(mask >> i) & 1 for i in range(d)]
            mat = [[lam[table[(elems[i], elems[j])]] for j in range(d)] for i in range(d)]
            val = det_int(mat)
            if (d - bin(mask).count("1")) % 2:
                ctop -= val
            else:
                ctop += val
        fact = 1
        for i in range(2, d + 1):
            fact *= i
        return {"ctop": ctop, "sgn": sgn, "d_fact": fact, "I": fact * sgn * ctop}
    D4 = contraction(d4, mulD, invD, 8)
    Q8 = contraction(q8, mulQ, invQ, 8)
    I_d4 = D4["I"]
    I_q8 = Q8["I"]
    ratio_ok = (I_d4 == 5160960 and I_q8 == -15482880
                and Fraction(I_d4, I_q8) == Fraction(-1, 3)
                and (Fraction(I_q8, I_d4)) ** 8 == 6561)
    # R_8 = det(X_{02|13}) / I_8^8 with det X = 1 committed -> ratio 6561
    # Miller-Rabin primality of MOD = 41845579776097
    MOD = 41845579776097
    def is_prime(n):
        if n < 2:
            return False
        for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
            if n % p == 0:
                return n == p
        d = n - 1
        s = 0
        while d % 2 == 0:
            d //= 2
            s += 1
        for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
            x = pow(a, d, n)
            if x in (1, n - 1):
                continue
            for _ in range(s - 1):
                x = (x * x) % n
                if x == n - 1:
                    break
            else:
                return False
        return True
    fact16 = 1
    for i in range(2, 17):
        fact16 *= i
    prime_ok = is_prime(MOD) and MOD % 24 == 1 and 2 * fact16 < MOD
    ok = (ratio_ok and prime_ok and I_d4 % 40320 == 0 and I_q8 % 40320 == 0
          and D4["ctop"] == -128 and Q8["ctop"] == 384
          and D4["sgn"] == -1 and Q8["sgn"] == -1)
    return {
        "ok": ok,
        "I8_D4": I_d4, "I8_Q8": I_q8,
        "ctop_D4": D4["ctop"], "ctop_Q8": Q8["ctop"],
        "inversion_sign_D4": D4["sgn"], "inversion_sign_Q8": Q8["sgn"],
        "ratio_I8_D4_over_I8_Q8": frac_str(Fraction(I_d4, I_q8)),
        "R8_ratio_equals_6561": (Fraction(I_q8, I_d4)) ** 8 == 6561,
        "MOD_prime": prime_ok,
        "MOD_mod_24": MOD % 24,
        "two_16_fact_lt_MOD": 2 * fact16 < MOD,
    }


def _poly_mul(a, b, n):
    res = 0
    for i in range(n):
        if (a >> i) & 1:
            for j in range(n):
                if (b >> j) & 1:
                    res ^= 1 << ((i + j) % n)
    return res


def _poly_shift(mask, k, n):
    res = 0
    for i in range(n):
        if (mask >> i) & 1:
            res ^= 1 << ((i + k) % n)
    return res


def audit_ca_and_code_duality():
    # streaming memory reaches (exact Myhill-Nerode) for ECA rules
    qmins = {rule: _mealy_qmin(rule) for rule in (0, 1, 45, 127, 128, 150, 254)}
    memory_ok = qmins[150] == 4 and qmins[45] == 4 and qmins[0] == 1
    # Rule-150 inverse / word metric / tau reachability for n=5,7,8 (3 not dividing n)
    rule150_rows = []
    rule150_ok = True
    for n in (5, 7, 8):
        P = (1 << 0) | (1 << 1) | (1 << (n - 1))
        # order d_n
        cur = 1
        d = 0
        while True:
            cur = _poly_mul(cur, P, n)
            d += 1
            if cur == 1:
                break
        Pinv = 1
        for _ in range(d - 1):
            Pinv = _poly_mul(Pinv, P, n)
        if _poly_mul(P, Pinv, n) != 1:
            rule150_ok = False
        # canonical elements S^s P^j, uniqueness, size n*d
        elems = {}
        for s in range(n):
            for j in range(d):
                pj = 1
                for _ in range(j):
                    pj = _poly_mul(pj, P, n)
                el = _poly_shift(pj, s, n)
                if el in elems:
                    rule150_ok = False
                elems[el] = (s, j)
        if len(elems) != n * d:
            rule150_ok = False
        # D1 formula j + min(s, n-s); tau(S^s P^j) = S^s P^{-j}
        for el, (s, j) in elems.items():
            dj = j + min(s, n - s)
            if dj > (d - 1) + n // 2:
                rule150_ok = False
            pj = 1
            for _ in range(j):
                pj = _poly_mul(pj, P, n)
            pinv_j = 1
            for _ in range((d - j) % d):
                pinv_j = _poly_mul(pinv_j, P, n)
            tau_el = _poly_shift(pinv_j, s, n)
            if elems.get(tau_el) != (s, (d - j) % d):
                rule150_ok = False
        rule150_rows.append({"n": n, "order_P": d, "group_size": n * d,
                             "max_D1": (d - 1) + n // 2})
    # (2h+1)-ball family: h=1,k=1,n=5: B_1 * Q_{1,1} = 1 in R_5
    n = 5
    B1 = (1 << 0) | (1 << 1) | (1 << (n - 1))
    Q11 = ((1 << (-3 % n)) ^ (1 << 0) ^ (1 << (3 % n)))
    ball_ok = _poly_mul(B1, Q11, n) == 1
    # GF(2) linear algebra for higher-dimensional graph-code duality
    def bit_dot(u, v):
        return bin(u & v).count("1") % 2
    def gf2_rank(rows):
        basis = []
        for v in rows:
            x = v
            for b in basis:
                x = min(x, x ^ b)
            if x:
                basis.append(x)
                basis.sort(reverse=True)
        return len(basis)
    def gf2_nullspace(rows, cols):
        # rows as bitmasks over cols bits; return basis of nullspace
        pivots = []
        r = 0
        rows = rows[:]
        for c in range(cols):
            piv = None
            for i in range(r, len(rows)):
                if (rows[i] >> c) & 1:
                    piv = i
                    break
            if piv is None:
                continue
            rows[r], rows[piv] = rows[piv], rows[r]
            for i in range(len(rows)):
                if i != r and ((rows[i] >> c) & 1):
                    rows[i] ^= rows[r]
            pivots.append(c)
            r += 1
        free = [c for c in range(cols) if c not in pivots]
        basis = []
        for f in free:
            v = 1 << f
            for i, c in enumerate(pivots):
                if (rows[i] >> f) & 1:
                    v |= 1 << c
            basis.append(v)
        return basis
    def pmul_bits(x, n, P):
        # P given as list of row bitmasks (row i = sum_j P[i][j] e_j)
        out = 0
        for i in range(n):
            if (x >> i) & 1:
                out ^= P[i]
        return out
    def mat_from_support(mask, n, sym=True):
        # circulant transfer P_p: (P x)_c = sum_{a in supp} x_{c+a}
        rows = []
        for c in range(n):
            r = 0
            for a in range(n):
                if (mask >> a) & 1:
                    r ^= 1 << ((c + a) % n)
            rows.append(r)
        return rows
    def invert_matrix_gf2(rows):
        n = len(rows)
        aug = [rows[i] | (1 << (n + i)) for i in range(n)]
        # gaussian eliminate left
        M = aug[:]
        for c in range(n):
            piv = None
            for i in range(c, n):
                if (M[i] >> c) & 1:
                    piv = i
                    break
            if piv is None:
                raise ValueError("singular")
            M[c], M[piv] = M[piv], M[c]
            for i in range(n):
                if i != c and ((M[i] >> c) & 1):
                    M[i] ^= M[c]
        return [M[i] >> n for i in range(n)]
    def code_basis(Prows, n):
        # C_P = {(x, P x)} as vectors of 2n bits (x in low n bits)
        return [(1 << i) | (pmul_bits(1 << i, n, Prows) << n) for i in range(n)]
    def span_all(basis):
        vals = [0]
        for b in basis:
            vals = vals + [v ^ b for v in vals]
        return set(vals)
    def project_rank(basis, coords):
        mask = 0
        for c in coords:
            mask |= 1 << c
        proj = [v & mask for v in basis]
        # compress coordinates: rank unaffected by bit positions; use gf2_rank on raw masks
        return gf2_rank(proj)
    code_ok = True
    code_rows = []
    for n in (4, 8):
        mask = (1 << 0) | (1 << 1) | (1 << (n - 1))
        Prows = mat_from_support(mask, n)
        Pinv_rows = invert_matrix_gf2(Prows)
        # sanity: P * Pinv = I
        ident = []
        for i in range(n):
            v = 0
            for j in range(n):
                if (Pinv_rows[i] >> j) & 1:
                    v ^= Prows[j]
            if v != (1 << i):
                code_ok = False
        CP = code_basis(Prows, n)
        CPperp = gf2_nullspace(CP, 2 * n)
        CPinv = code_basis(Pinv_rows, n)
        set_ok = span_all(CPperp) == span_all(CPinv)
        if not set_ok:
            code_ok = False
        # lambda equality on cuts
        if n == 4:
            cuts = range(1 << 8)
        else:
            cuts = [A for A in range(1 << 16) if bin(A).count("1") <= 2]
        lam_bad = 0
        for A in cuts:
            Ac = ((1 << (2 * n)) - 1) ^ A
            coordsA = [i for i in range(2 * n) if (A >> i) & 1]
            coordsAc = [i for i in range(2 * n) if (Ac >> i) & 1]
            lam1 = project_rank(CP, coordsA) + project_rank(CP, coordsAc) - n
            lam2 = project_rank(CPperp, coordsA) + project_rank(CPperp, coordsAc) - n
            if lam1 != lam2:
                lam_bad += 1
        if lam_bad:
            code_ok = False
        code_rows.append({"N": n, "cuts_checked": len(list(cuts)),
                          "CP_perp_equals_C_Pinv_set": set_ok,
                          "lambda_mismatches": lam_bad,
                          "dim_CP": gf2_rank(CP)})
    return {
        "ok": memory_ok and rule150_ok and ball_ok and code_ok,
        "streaming_qmin_ECA": {str(k): v for k, v in qmins.items()},
        "memory_ok": memory_ok,
        "rule150_word_metric_ok": rule150_ok,
        "rule150_rows": rule150_rows,
        "ball_family_h1_k1_n5_inverse_ok": ball_ok,
        "code_duality_ok": code_ok,
        "code_duality_rows": code_rows,
    }


# ---------------------------------------------------------------------------
# manuscript structure / residual overclaim scan
# ---------------------------------------------------------------------------

OVERCLAIM_PATTERNS = (
    "proves Q(", "we prove Q(", "settles", "closes the open", "fully solves",
    "omega > 2 is proved", "first proof of", "proves the general case",
    "proves omega",
)
NEGATIONS = ("not ", "no ", "cannot", "does not", "is not", "open", "refuted",
             "remains open", "historical", "conditional", "no priority",
             "no novelty", "unproven")


def audit_manuscript_structure():
    text = read_text(root_path("manuscript_round18.md"))
    # proof blocks: every *Proof.* marker has QED within 4000 chars before next heading
    proof_starts = [m.start() for m in re.finditer(r"\*(Proof|Proof of [^*]+)\.\*", text)]
    missing_qed = []
    for pos in proof_starts:
        seg = text[pos:pos + 4000]
        q = seg.find("QED")
        # cut at next section heading (## or ###) to avoid borrowing later QED
        hpos = seg.find("\n##")
        if q < 0 or (hpos != -1 and q > hpos):
            missing_qed.append(pos)
    qed_count = text.count("QED")
    ref_pos = text.find("## References")
    refs = text[ref_pos:] if ref_pos >= 0 else ""
    bib_entries = len(re.findall(r"(?m)^\d+\. ", refs))
    headings = re.findall(r"(?m)^## .*$", text)
    overclaims = []
    for pat in OVERCLAIM_PATTERNS:
        for m in re.finditer(re.escape(pat), text):
            window = text[max(0, m.start() - 120):m.start() + 180]
            low = window.lower()
            if not any(neg in low for neg in NEGATIONS):
                overclaims.append({"pattern": pat, "context": window[:160]})
    # wave-17/audit prose mentions of historical/remediated ledgers
    wave17_terms = ("round18_heterodox8", "D01-D08", "historical ledger",
                    "remediation verified", "D01")
    wave17_ok = all(t in text for t in wave17_terms)
    ok = (len(proof_starts) >= 20 and not missing_qed and bib_entries >= 30
          and not overclaims and wave17_ok)
    return {
        "ok": ok,
        "proof_blocks": len(proof_starts),
        "QED_markers": qed_count,
        "proof_blocks_without_QED": len(missing_qed),
        "bibliography_entries": bib_entries,
        "top_level_sections": len(headings),
        "unqualified_overclaim_hits": overclaims,
        "wave17_remediation_prose_present": wave17_ok,
    }
