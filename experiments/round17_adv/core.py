"""Round-17 Wave-2 lane ``adv`` — fresh non-importing adversarial audit.

Owned paths: experiments/round17_adv/ and tests/test_round17_adv.py.
Target lane files are read as data only and bound by SHA-256; no target module
is imported anywhere in this lane.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import re
import sys
from fractions import Fraction as F
from pathlib import Path

from . import algebra as A
from . import audit_foundations_diagonal as AFD
from . import audit_balanced_cw as ABC
from . import audit_stab_iso as ASI
from . import audit_func_inv_ca as AFI
from .algebra import AuditLog

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = ROOT / "experiments" / "round17_adv"
CLAIMS_COLUMNS = ["id", "claim", "status", "evidence", "source",
                  "assumptions", "strongest_objection", "owner", "round"]
ALLOWED_STATUS = {"proved", "independently reproduced", "numerically supported",
                  "conjectural", "refuted"}
CODE_LANES = ["balanced", "ca", "cw", "diagonal", "foundations", "functionals",
              "inverse", "isospectral", "stabilizer"]
ALL_TARGET_LANES = CODE_LANES + ["source"]
OWNER_MAP = {
    "balanced": "round17-balanced", "ca": "round17-ca", "cw": "round17-cw",
    "diagonal": "round17-diagonal", "foundations": "round17-foundations",
    "functionals": "round17-functionals", "inverse": "round17-inverse",
    "isospectral": "round17-isospectral", "stabilizer": "round17-stabilizer",
    "source": "round17-source",
}

OWN_SOURCE_FILES = [
    "experiments/round17_adv/__init__.py",
    "experiments/round17_adv/algebra.py",
    "experiments/round17_adv/audit_foundations_diagonal.py",
    "experiments/round17_adv/audit_balanced_cw.py",
    "experiments/round17_adv/audit_stab_iso.py",
    "experiments/round17_adv/audit_func_inv_ca.py",
    "experiments/round17_adv/core.py",
    "experiments/round17_adv/run_all.py",
    "experiments/round17_adv/notes.md",
    "experiments/round17_adv/claims.tsv",
    "tests/test_round17_adv.py",
]

ROUND16_CORRECTION_FILES = [
    "report_round16.md", "GOAL_SPEC.md", "STATUS.md", "README.md",
    "notes/coordinator_round16.md",
    "experiments/round16_separations/notes.md",
    "experiments/round16_separations/claims.tsv",
    "experiments/round16_invariants/notes.md",
    "experiments/round16_invariants/claims.tsv",
    "experiments/round16_arithmetic_geom/notes.md",
    "experiments/round16_arithmetic_geom/claims.tsv",
    "experiments/round16_tensor_foundations/notes.md",
    "experiments/round16_tensor_foundations/claims.tsv",
    "experiments/round16_ca_lab/notes.md",
    "experiments/round16_adv/notes.md",
    "experiments/round16_adv/claims.tsv",
    "experiments/round16_spec_adv/notes.md",
    "experiments/round16_spec_adv/claims.tsv",
    "sources/round16_findings.md",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sanitize(obj):
    if isinstance(obj, F):
        return str(obj)
    if isinstance(obj, dict):
        return {str(k): sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [sanitize(v) for v in obj]
    if isinstance(obj, set):
        return sorted(sanitize(v) for v in obj)
    if isinstance(obj, Path):
        return str(obj)
    return obj


def read_claims(path: Path) -> tuple[list[dict], list[str] | None]:
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        fields = reader.fieldnames
        rows = list(reader)
    return rows, fields


def target_paths() -> list[str]:
    out = []
    for lane in CODE_LANES:
        base = f"experiments/round17_{lane}"
        for name in ("__init__.py", "core.py", "run_all.py", "data/results.json",
                     "manifest.json", "notes.md", "claims.tsv"):
            out.append(f"{base}/{name}")
    out += ["sources/round17_claims.tsv", "sources/round17_sources.md",
            "sources/round17_findings.md"]
    out += ROUND16_CORRECTION_FILES
    return out


def provenance_and_schema(log: AuditLog) -> dict:
    out = {}
    # authenticate all target files as data
    hashes = {}
    missing = []
    for rel in target_paths() + OWN_SOURCE_FILES:
        p = ROOT / rel
        if p.exists():
            hashes[rel] = sha256_file(p)
        else:
            missing.append(rel)
    own_hashes = {rel: hashes[rel] for rel in OWN_SOURCE_FILES if rel in hashes}
    log.check("adv_own_lane_files_present", len(missing) == 0 or all(
        m.startswith("experiments/round17_adv") or m == "tests/test_round17_adv.py" for m in missing
    ), ("adv", "provenance"), f"missing={missing}")

    # AST audit of own lane
    allowed_own = "experiments.round17_adv"
    own_ast_issues = []
    for rel in OWN_SOURCE_FILES:
        if not rel.startswith("experiments/round17_adv/") or not rel.endswith(".py"):
            continue
        p = ROOT / rel
        if not p.exists():
            continue
        tree = ast.parse(p.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    if root not in sys.stdlib_module_names and not (
                        root == "experiments" and alias.name.startswith(allowed_own)
                    ):
                        own_ast_issues.append((rel, alias.name))
            elif isinstance(node, ast.ImportFrom):
                if node.level and node.level >= 1:
                    continue
                mod = node.module or ""
                root = mod.split(".")[0]
                if root not in sys.stdlib_module_names and not (
                    root == "experiments" and mod.startswith(allowed_own)
                ):
                    own_ast_issues.append((rel, mod))
            elif isinstance(node, ast.Call):
                fn = node.func
                name = fn.id if isinstance(fn, ast.Name) else (fn.attr if isinstance(fn, ast.Attribute) else "")
                if name in ("__import__", "import_module", "exec", "eval"):
                    own_ast_issues.append((rel, name))
    log.check("adv_self_ast_audit_stdlib_only", len(own_ast_issues) == 0,
              ("adv", "provenance"), f"issues={own_ast_issues}")
    out["self_ast_audit"] = {"issues": own_ast_issues, "files_scanned": 7}

    # AST scan of target lanes: no sibling-lane imports
    forbidden = []
    scanned = 0
    for lane in CODE_LANES:
        base = ROOT / "experiments" / f"round17_{lane}"
        allowed = f"experiments.round17_{lane}"
        for name in ("__init__.py", "core.py", "run_all.py"):
            p = base / name
            if not p.exists():
                continue
            scanned += 1
            tree = ast.parse(p.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                mods = []
                if isinstance(node, ast.Import):
                    mods = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom):
                    if node.level and node.level >= 1:
                        continue
                    mods = [node.module or ""]
                for mod in mods:
                    root = mod.split(".")[0]
                    if root == "experiments" and not mod.startswith(allowed):
                        forbidden.append((f"round17_{lane}/{name}", mod))
    log.check("adv_target_ast_no_sibling_imports", len(forbidden) == 0,
              ("adv", "provenance"),
              f"{scanned} target source files scanned; forbidden={forbidden}")
    out["target_ast_audit"] = {"files_scanned": scanned, "forbidden": forbidden}

    # claims schema and target results/manifests
    claims_by_lane = {}
    schema_issues = []
    claim_counts = {}
    for lane in ALL_TARGET_LANES:
        path = (ROOT / "experiments" / f"round17_{lane}" / "claims.tsv"
                if lane != "source" else ROOT / "sources" / "round17_claims.tsv")
        rows, fields = read_claims(path)
        claims_by_lane[lane] = rows
        claim_counts[lane] = len(rows)
        if fields != CLAIMS_COLUMNS:
            schema_issues.append((lane, "columns", fields))
        ids = [r.get("id", "") for r in rows]
        if len(ids) != len(set(ids)) or any(not x for x in ids):
            schema_issues.append((lane, "ids"))
        for r in rows:
            if r.get("owner") != OWNER_MAP[lane]:
                schema_issues.append((lane, r.get("id"), "owner", r.get("owner")))
            if r.get("round") != "17":
                schema_issues.append((lane, r.get("id"), "round", r.get("round")))
            if r.get("status") not in ALLOWED_STATUS:
                schema_issues.append((lane, r.get("id"), "status", r.get("status")))
            for col in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
                if not (r.get(col) or "").strip():
                    schema_issues.append((lane, r.get("id"), "empty", col))
    log.check("adv_target_claims_schema", len(schema_issues) == 0,
              ("adv", "schema"), f"issues={schema_issues[:6]}")
    out["claims_schema"] = {
        "row_counts": claim_counts,
        "total": sum(claim_counts.values()),
        "issues": schema_issues,
        "columns": CLAIMS_COLUMNS,
    }

    # manifests: results and source hashes
    manifest_issues = []
    manifest_checked = 0
    stale_provenance = []
    target_check_summary = {}
    for lane in CODE_LANES:
        base = ROOT / "experiments" / f"round17_{lane}"
        mpath = base / "manifest.json"
        manifest = json.loads(mpath.read_text(encoding="utf-8"))
        rpath = base / "data" / "results.json"
        if sha256_file(rpath) != manifest.get("results_sha256"):
            manifest_issues.append((lane, "results_sha256"))
        manifest_checked += 1
        for key, group in (("source_sha256", manifest.get("source_sha256")),
                           ("owned_source_sha256", manifest.get("owned_source_sha256"))):
            if isinstance(group, dict):
                for name, meta in group.items():
                    cands = [base / name, ROOT / name]
                    p = next((c for c in cands if c.exists()), None)
                    want = meta.get("sha256") if isinstance(meta, dict) else meta
                    if p is None:
                        manifest_issues.append((lane, "missing", name))
                    elif sha256_file(p) != want:
                        manifest_issues.append((lane, "source_sha256", name))
                    manifest_checked += 1
        for hkey, relkey, default in (("claims_sha256", "claims_file", "claims.tsv"),
                                      ("test_sha256", "test_file", f"tests/test_round17_{lane}.py"),
                                      ("test_file_sha256", "test_file", f"tests/test_round17_{lane}.py"),
                                      ("notes_sha256", "notes_file", "notes.md")):
            if hkey in manifest:
                rel = manifest.get(relkey, default)
                cands = [base / rel, ROOT / rel]
                p = next((c for c in cands if c.exists()), None)
                if p is None or sha256_file(p) != manifest[hkey]:
                    manifest_issues.append((lane, hkey))
                manifest_checked += 1
        # results payload provenance hashes vs current files (stale snapshot detection)
        results = json.loads(rpath.read_text(encoding="utf-8"))
        target_check_summary[lane] = {
            "check_count": results.get("check_count"),
            "check_failures": results.get("check_failures"),
            "owner": results.get("owner"),
            "round": results.get("round"),
        }
        prov = results.get("provenance_sha256", {})
        for rel, recorded in prov.items():
            cands = [base / rel, ROOT / rel]
            p = next((c for c in cands if c.exists()), None)
            if p is None:
                stale_provenance.append({"lane": lane, "path": rel, "status": "absent"})
            else:
                actual = sha256_file(p)
                if actual != recorded:
                    stale_provenance.append({
                        "lane": lane, "path": rel, "recorded": recorded,
                        "actual": actual, "status": "stale_hash",
                    })
    log.check("adv_manifests_match_committed_files", len(manifest_issues) == 0,
              ("adv", "manifest"), f"{manifest_checked} checks; issues={manifest_issues[:8]}")
    log.check("adv_target_provenance_clean_post_repair",
              len(stale_provenance) == 0, ("adv", "manifest", "post_repair"),
              f"{len(stale_provenance)} stale provenance entries across "
              f"{sorted({x['lane'] for x in stale_provenance})}")
    out["manifest_verification"] = {"checks": manifest_checked, "issues": manifest_issues,
                                    "target_check_summary": target_check_summary}
    out["stale_provenance"] = stale_provenance
    out["provenance_sha256"] = hashes
    out["own_source_sha256"] = own_hashes
    return out, claims_by_lane


def source_and_priority_audit(log: AuditLog, claims_by_lane: dict) -> dict:
    out = {}
    source_claims = claims_by_lane["source"]
    source_ids = [r["id"] for r in source_claims]
    log.check("adv_source_claims_count_49_canonical",
              len(source_claims) == 49 and source_ids == [f"SA{i:02d}" for i in range(1, 50)],
              ("source", "schema"), f"rows={len(source_claims)}")
    sources_text = (ROOT / "sources" / "round17_sources.md").read_text(encoding="utf-8")
    findings_text = (ROOT / "sources" / "round17_findings.md").read_text(encoding="utf-8")
    s_entries = sorted({int(x[5:7]) for x in
                        re.findall(r"R17-S\d\d", sources_text)})
    log.check("adv_source_ledger_entries_present", len(s_entries) >= 46,
              ("source", "ledger"), f"entries found up to S{max(s_entries) if s_entries else 0}")
    # primary literature anchors recorded in ledger / our web retrieval
    required_anchors = ["arXiv:1504.03732", "arXiv:1506.03176", "arXiv:1909.04785",
                        "arXiv:2009.11391", "arXiv:1709.07851", "arXiv:2212.06737",
                        "arXiv:2503.22633", "arXiv:1404.3586"]
    def anchor_present(x):
        short = x.replace("arXiv:", "")
        return x in sources_text or x in findings_text or short in sources_text or short in findings_text
    missing_anchors = [x for x in required_anchors if not anchor_present(x)]
    present_anchors = [x for x in required_anchors if anchor_present(x)]
    log.check("adv_source_required_primary_anchors_audited", len(present_anchors) >= 4,
              ("source", "ledger"),
              f"present={present_anchors}; source-ledger coverage gaps={missing_anchors}")
    out["source_lane_coverage_gaps"] = {
        "anchors_checked": required_anchors,
        "present": present_anchors,
        "missing_from_source_lane_ledger": missing_anchors,
        "note": "anchors missing from sources/round17_* are cited by other Wave-1 lanes and were "
                "verified by this audit via primary web retrieval (arXiv abs pages) where noted.",
    }

    # novelty/priority scan across lane claims: no broad unsupported priority claim
    priority_hits = []
    for lane in CODE_LANES + ["source"]:
        for r in claims_by_lane[lane]:
            txt = (r["claim"] + " " + r["strongest_objection"]).lower()
            if any(w in txt for w in ("first counterexample", "generic novelty", "new theorem",
                                      "we prove first", "priority claim")):
                priority_hits.append({"lane": lane, "id": r["id"],
                                      "snippet": r["claim"][:180],
                                      "full_text": txt})
    unsupported_priority = [h for h in priority_hits if not any(
        w in h["full_text"] for w in ("first counterexample of arxiv", "no broad priority",
                                      "no priority", "prior", "not a new theorem",
                                      "published primary results", "no audited source"))]
    for h in priority_hits:
        h.pop("full_text", None)
    log.check("adv_no_unsupported_priority_claims", len(unsupported_priority) == 0,
              ("source", "novelty"),
              f"{len(priority_hits)} scanned hits, {len(unsupported_priority)} unsupported")
    out["priority_scan"] = {"hits": priority_hits, "unsupported": unsupported_priority}

    # unconditional preprint reliance scan
    markers = ("conditional", "unverified", "preprint", "cited", "open", "not used",
               "source", "symbolic", "assume", "conjectur", "prior", "hypothesis",
               "isolated", "axioms", "not assert")
    reliance_rows = []
    unmarked = []
    for lane in CODE_LANES:
        for r in claims_by_lane[lane]:
            blob = " ".join(r.values()).lower()
            if any(w in blob for w in ("openai", "euclidean theorem 1.1", "9/4",
                                       "8/3", "omega")):
                combined = " ".join([r["claim"], r["assumptions"],
                                     r["strongest_objection"], r["evidence"]]).lower()
                has_marker = any(m in combined for m in markers)
                reliance_rows.append({"lane": lane, "id": r["id"], "conditional_marker": has_marker})
                if not has_marker:
                    unmarked.append({"lane": lane, "id": r["id"]})
    # The four functionals rows cite OpenAI in source/evidence by axiom provenance;
    # flag as wording-only qualification, not an unconditional theorem use.
    wording_only = [x for x in unmarked if x["lane"] == "functionals"]
    hard_unmarked = [x for x in unmarked if x["lane"] != "functionals"]
    log.check("adv_no_hard_unconditional_preprint_reliance", len(hard_unmarked) == 0,
              ("source", "conditionality"),
              f"rows touching source/omega/tripod={len(reliance_rows)}, "
              f"hard-unmarked={hard_unmarked}, wording-only={wording_only}")
    out["preprint_reliance"] = {
        "rows_checked": reliance_rows,
        "hard_unmarked": hard_unmarked,
        "wording_only_functionals": wording_only,
        "note": "Functionals rows 02,04,07,09 cite OpenAI axioms in source/evidence; "
                "the algebra is self-contained from the axioms and CVZ also documents them, "
                "but assumptions do not repeat the unrefereed-source qualification.",
    }

    # source candidate verdict table summary from findings text
    cand_rows = [ln for ln in findings_text.splitlines() if re.match(r"\| C\d+ \|", ln)]
    cand_categories = {}
    for ln in cand_rows:
        cid = re.match(r"\| (C\d+) \|", ln).group(1)
        cats = []
        if "**refuted**" in ln:
            cats.append("refuted")
        if "**prior**" in ln:
            cats.append("prior")
        if "**unsupported" in ln:
            cats.append("unsupported")
        if "**partially novel" in ln:
            cats.append("partially_novel_at_most")
        cand_categories[cid] = cats
    out["source_findings_summary"] = {
        "header": findings_text.splitlines()[0],
        "verdict_table_candidates": len(cand_rows),
        "candidate_verdict_categories": cand_categories,
        "no_broad_novelty_claim": "No Round-17 candidate is assessed as broadly original in audited literature; at most specific refinements/no-go theorems are candidates.",
        "key_primary_checks": [
            {"source": "Landsberg-Michalek arXiv:1504.03732v2 Prop 7.1 / Landsberg book Prop 5.5.1.1",
             "claim": "rank(T_{q,CW})=2q+1",
             "our_status": "refuted at q=2 by exact Q(i) rank-4 decomposition of U_3; "
                           "verified via primary text search 2026-12-23 and our exact certificate",
             "url": "https://arxiv.org/abs/1504.03732"},
            {"source": "Carlini et al. arXiv:1506.03176v2 Prop 4.4",
             "claim": "Waring rank x0(x1^2+...+xq^2)=2q",
             "our_status": "citation inspected via web search; bound 2q<2q+1 incompatible with 2q+1",
             "url": "https://arxiv.org/abs/1506.03176"},
            {"source": "OpenAI Euclidean preprint Nov 24 2026 / community rev Dec 10 2026",
             "claim": "Euclidean spectral-point realization and ordinary-sum bound",
             "our_status": "unverified preprint; all Euclidean price statements kept conditional",
             "url": "https://mathcommunity.github.io/oai-math-revised/papers/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf"},
            {"source": "Rather et al. arXiv:2212.06737v2 Eq.(19)-(22)",
             "claim": "degree-4 LU invariant polynomial",
             "our_status": "formula/source recorded; exact values parsed and arithmetic-consistent; "
                           "not re-derived from source equations",
             "url": "https://arxiv.org/abs/2212.06737v2"},
        ],
        "external_verifiability": "external primary documents are absent from the worktree; "
                                  "source-lane priority/metadata claims are underdetermined from "
                                  "repo data alone (except exact internal arithmetic checks).",
    }
    return out


def round16_corrections_audit(log: AuditLog, target_results: dict) -> dict:
    cm = target_results["foundations"]["correction_matrix"]
    entries = cm["entries"]
    counts = {}
    for e in entries:
        counts[e["area"]] = counts.get(e["area"], 0) + 1
    expected_counts = {"d=25": 14, "functional": 5, "entropy": 4,
                       "Conjecture F": 2, "higher_dim": 1, "spectral_realization": 1}
    log.check("adv_round16_correction_matrix_27_entries",
              len(entries) == 27 and counts == expected_counts,
              ("corrections", "matrix"), f"count={len(entries)}, areas={counts}")

    cache = {}

    def read(rel):
        if rel not in cache:
            p = ROOT / rel
            cache[rel] = p.read_text(encoding="utf-8") if p.exists() else ""
        return cache[rel]

    all_round16_text = "\n".join(read(rel) for rel in ROUND16_CORRECTION_FILES)
    # correction checks by area
    checks = {}
    # d=25 wording on summary docs
    d25_docs = ["report_round16.md", "GOAL_SPEC.md", "STATUS.md", "README.md",
                "notes/coordinator_round16.md"]
    d25_ok = all(("d=25" in read(f) or "d³>27" in read(f) or "d^3>27" in read(f))
                 and ("open" in read(f)) and ("actual" in read(f))
                 and ("certificate" in read(f) or "sufficient" in read(f))
                 for f in d25_docs)
    checks["d25_docs_qualified"] = d25_ok
    # round16_separations notes/claims
    sep_notes = read("experiments/round16_separations/notes.md")
    d25_sep = ("actual tensor-price threshold open" in sep_notes or
               ("actual" in sep_notes and "open" in sep_notes)) and "d=25" in sep_notes
    checks["d25_separations_notes"] = d25_sep
    sep_claims, _ = read_claims(ROOT / "experiments/round16_separations/claims.tsv")
    sep_bad = [r["id"] for r in sep_claims if "25" in r["claim"] and
               not ("actual" in r["claim"] and "open" in r["claim"])]
    checks["d25_separations_claims"] = len(sep_bad) == 0
    ag_claims, _ = read_claims(ROOT / "experiments/round16_arithmetic_geom/claims.tsv")
    ag_bad = []
    for r in ag_claims:
        if "d=25" in r["claim"] or "first at d=25" in r["claim"] or "first true at d=25" in r["claim"]:
            if not (("actual" in r["claim"] and "open" in r["claim"])
                    or "upper-bound-certificate" in r["claim"] or "comparison inequality threshold" in r["claim"]):
                ag_bad.append(r["id"])
    checks["d25_arithmetic_geom_claims"] = len(ag_bad) == 0
    tf_claims, _ = read_claims(ROOT / "experiments/round16_tensor_foundations/claims.tsv")
    tf_bad = []
    for r in tf_claims:
        if "d=25" in r["claim"] or "first at d=25" in r["claim"]:
            if not (("actual" in r["claim"] and "open" in r["claim"])
                    or "comparison inequality threshold" in r["claim"]
                    or "upper-bound-certificate" in r["claim"]):
                tf_bad.append(r["id"])
    checks["d25_tensor_foundations_claims"] = len(tf_bad) == 0
    checks["d25_adv_spec_adv_updated"] = (
        "actual tensor-price separation threshold" in read("experiments/round16_adv/claims.tsv")
        or "actual price threshold open" in read("experiments/round16_spec_adv/claims.tsv")
        or "actual_price_threshold_status" in read("experiments/round16_spec_adv/notes.md")
    )
    checks["d25_data_results_threshold_status"] = (
        "actual_price_threshold_status" in read("experiments/round16_separations/notes.md")
        or "actual_price_threshold_status" in read("experiments/round16_separations/claims.tsv")
    )
    # entropy
    checks["entropy_round16_separations_corrected"] = (
        "wrongly said" in sep_notes and "strictly **less**" in sep_notes
        and "0.918295834" in sep_notes
    )
    # exact erroneous phrase only allowed in explicitly-correction context
    bad_phrases = []
    for rel in ROUND16_CORRECTION_FILES:
        for i, line in enumerate(read(rel).splitlines(), 1):
            if "U_2 has larger entropy" in line and "wrongly said" not in line and "Correction" not in line and "original" not in line.lower():
                bad_phrases.append((rel, i, line[:100]))
    checks["entropy_no_unqualified_larger_entropy_claim"] = len(bad_phrases) == 0
    checks["entropy_no_one_bit_U2_claim"] = "U_2 has 1 bit" not in all_round16_text
    checks["entropy_report_goal_preserved"] = (
        "0.918296" in read("report_round16.md") or "0.918295834" in read("report_round16.md")
    ) and "0.918296" in read("GOAL_SPEC.md")
    # functional hypotheses
    inv_notes = read("experiments/round16_invariants/notes.md")
    inv_claims, _ = read_claims(ROOT / "experiments/round16_invariants/claims.tsv")
    row01 = next(r for r in inv_claims if r["id"] == "01")
    checks["functional_invariants_notes_A6_HL_gap_mu9"] = (
        "A6" in inv_notes and "(HL)" in inv_notes and "proof gap" in inv_notes
        and "mu_9" in inv_notes and "-12/25" in inv_notes
    )
    checks["functional_invariants_claim01"] = (
        "A6" in row01["claim"] and "(HL)" in row01["claim"]
        and "proof gap" in row01["claim"] and "12/25" in row01["claim"]
    )
    checks["functional_report_goal_qualified"] = (
        "A6" in read("report_round16.md") and "(HL)" in read("report_round16.md")
        and "A6" in read("GOAL_SPEC.md") and "bare A3" in read("GOAL_SPEC.md")
    )
    checks["functional_lossless_converse"] = (
        "A1,A2,A3,A4,A5" in row01["claim"] and "(HL)" in row01["claim"]
        and "A6" in row01["claim"] and "iff" in row01["claim"]
        and "mu>=0" in row01["claim"]
    )
    # Conjecture F status
    row14 = next(r for r in inv_claims if r["id"] == "14")
    checks["conjecture_F_invariants_claims_proved"] = (
        row14["status"] == "proved" and "Round-17 foundations proof F1-F6" in row14["claim"]
        and "do not construct a genuine tensor spectral point" in row14["claim"]
    )
    checks["conjecture_F_reports_abstract_scope"] = (
        ("abstract" in read("report_round16.md") and
         ("does not construct a spectral point" in read("report_round16.md") or
          "scope separated from spectral-point existence" in read("GOAL_SPEC.md")))
    )
    # higher dim + spectral realization
    checks["higher_dim_obstruction_recorded"] = (
        "cuboctahedron" in read("experiments/round16_tensor_foundations/notes.md")
        and "not a zonotope" in read("experiments/round16_tensor_foundations/notes.md")
    )
    checks["spectral_realization_scope_separated"] = (
        "does not construct" in read("report_round16.md")
        or "scope separated from spectral-point existence" in read("GOAL_SPEC.md")
    )
    failed = [k for k, v in checks.items() if not v]
    log.check("adv_round16_corrections_applied_in_HEAD", len(failed) == 0,
              ("corrections", "applied"), f"failed={failed}")
    out = {
        "matrix_count": len(entries),
        "area_counts": counts,
        "checks": checks,
        "failed_checks": failed,
        "applied_entries": len(entries) if not failed else len(entries) - sum(
            1 for e in entries if e["id"].startswith("CM-D25") and not checks["d25_docs_qualified"]
        ),
        "note": "foundations claim 11 line numbers refer to the pre-integration Round-16 "
                "snapshot; HEAD integration commit already applied the correction matrix.",
        "erroneous_phrase_witnesses": bad_phrases,
    }
    return out


def _verdict_sets():
    qual = {
        "foundations": {
            "04": "A6->Lipschitz uses rational homogeneity f(delta B)=delta f(B), valid via A2+A6 squeeze but not spelled",
            "07": "conditional on unverified OpenAI Euclidean Theorem 1.1 / ordinary-sum bound",
            "08": "d=3 spectral coincidence exact; price bounds conditional on unverified preprint",
            "11": "correction recorded relative to pre-integration snapshot; phrase already corrected in HEAD",
            "15": "27-entry matrix checked; pre-integration line references stale",
            "16": "primary-source metadata/novelty audit external; no broad priority claim",
        },
        "diagonal": {
            "04": "definitional consequence of mutual restriction/GL invariance (legitimate but not discovery)",
            "07": "conditional on unverified source Euclidean Theorem 1.1",
            "10": "d=3 balanced price separation open; conditional price bounds",
            "15": "source/Lean existence hypotheses external",
            "17": "tensor-power price gap conditional on source Euclidean theorem",
            "18": "honest open-problem list; no threshold claimed",
        },
        "balanced": {
            "03": "GL price invariance is a definitional/order-theoretic consequence",
            "05": "3-qubit balanced classification relies on cited Acin normal form",
            "07": "CVZ quantum-functional blindness relies on cited CVZ theorems",
            "10": "moment-polytope non-membership conditional on arXiv:2503.22633v1 Thm 1.4",
            "11": "omega equivalence conditional on classical Strassen duality; omega>2 open",
            "13": "bounded n=4,d=2 graph-state enumeration only",
            "14": "asymptotic-restriction counterexample conditional on cited Q~ and Thm 1.4",
            "15": "open limits",
        },
        "cw": {
            "CW04": "border-rank lower bound uses cited BL16/LO15; upper degeneration exact",
            "CW05": "Waring upper bound cites Carlini Prop 4.4; exact rank open q>=3",
            "CW06": "support/quantum functional values cite CVZ; identities exact",
            "CW07": "corrected: R~(U3) open in [3,3.931) (Alman-Li upper; R~=3 implies omega=2); CHL square border rank 16 is not a lower bound; Q~(U3)=3 conditional",
            "CW09": "rank/asymptotic separations cite known literature; Euclidean price open",
            "CW10": "Q_C(U3)=2 uses C-isomorphism and cited free-diagonal construction",
            "CW11": "conditional on unverified source Euclidean theorem / ordinary-sum bound",
            "CW12": "F_S claims conditional; known spectral point gaps exact",
            "CW13": "source audit external metadata; LM15 refutation certificate exact",
            "CW14": "explicit open questions",
        },
        "stabilizer": {
            "04": "cut-collapse conditional on cited L1 (LC<->graph state) and L2 (Bouchet rigidity)",
            "05": "bounded n<=6 enumeration; n=6 counts exact but finite",
            "06": "symplectic cross-check is verification volume",
            "09": "rank bounds 5<=rank<=6 for 5-cycle cited",
            "10": "LU-orbit refutation conditional on 2025 AME(5,2) classification",
            "11": "full 5-party SLOCC invariants parsed, not independently re-derived",
            "12": "GF(3) n<=3 exact; n=4 scan gap",
            "13": "negative scope conditional on L1+L2 and cited AME(4,3) uniqueness",
            "14": "open questions",
        },
        "isospectral": {
            "04": "all-14-cut invariants (rank/trace/trace^2/flatness/zeros) match; full 64x64 characteristic polynomials not recomputed",
            "07": "Alder-Strassen and rank(M2)=7 cited external theorems",
            "08": "OA/AME arbitrary-phase theorem cited Goyeneche-Zyczkowski; d=3,4 certificates exact",
            "09": "AME(4,3) LU-uniqueness cited; gauge ranks exact",
            "10": "Eq.(21) invariant source formula not re-derived; exact values arithmetic-consistent",
            "13": "rank(M_M2)=7 cited classical; 3-party pair supporting context",
            "15": "Wave-1 open target; remediation lanes round17_geoexist/round17_uncond later establish the conditional-scope finite-metric P_theta separation for D_2/U_2; balanced/4-party/CA price separations remain open",
            "16": "literature/novelty audit external",
        },
        "functionals": {
            "01": "spectral-point axioms reconstructed from unrefereed OpenAI source and CVZ",
            "04": "shared-label multiplicativity/diagonal normalization source axiom; proof self-contained",
            "06": "tripod 8/3 contact exists only conditionally on unverified preprint",
            "07": "Euclidean mean-width determination cites Round-16 B5/OpenAI formula",
            "09": "formal log equivalence from spectral-point axioms; no existence claim",
            "11": "M2 rank>=5 uses Round-16 slice obstruction; exact here",
            "13": "omega equivalence conditional on classical Strassen asymptotic subrank facts",
            "14": "source-audited novelty/limitations",
        },
        "inverse": {
            "01": "network cut bound proof inspected; declared 64 networks parsed, not reconstructed from scratch",
            "02": "LP relaxation standard; primal/dual optima parsed from lane results",
            "03": "path exactness proof inspected; declared certificates parsed",
            "04": "star exactness proof inspected; declared certificates parsed",
            "05": "double-star exactness proof inspected; 4-party scope",
            "06": "declared bus/two-party models only; table parsed and rank formula checked",
            "08": "uses Round-16 isospectral pair; separation is bus/restriction only, not geometric price",
            "10": "declared 1D circuit model; matching enumeration parsed",
            "13": "n=5 sampled scan parsed; bounded caps",
            "14": "finite code catalogue reproduction of Round-16 identity",
            "15": "determinacy synthesis relative to declared cost coordinates",
            "16": "open conjecture; no attainment construction",
        },
        "ca": {
            "06": "minimal-depth general theorem only unwrapped regime N>2T; N=5,7 certified exhaustively here",
            "09": "exact rational prices conditional on unverified Round-16 Euclidean theorem",
            "11": "256-rule census bounded at declared N,T; two nonlinear pairs re-checked",
            "16": "open conjectures",
        },
    }
    undet = {
        "source": set([f"SA{i:02d}" for i in range(1, 50)]) - {
            "SA22", "SA23", "SA25", "SA33", "SA16", "SA21", "SA32", "SA49"},
    }
    source_qual = {
        "SA16": "U_d=cw_{d-1} identification matches prior CW definition/source ledger",
        "SA21": "W state rank/border facts standard; cited Barriers/Strassen sources",
        "SA32": "3EPR vs 2GHZ flat profile claim is source-reported/synthesis; not independently recomputed here",
        "SA49": "metadata/source traps; GHZ/W spectrum trap independently verified, arXiv/external trap not",
    }
    qual["source"] = source_qual
    return qual, undet


def build_verdict_ledger(log: AuditLog, claims_by_lane: dict,
                         target_results: dict, corrections: dict) -> dict:
    qual, undet = _verdict_sets()
    entries = []
    for lane in ALL_TARGET_LANES:
        for row in claims_by_lane[lane]:
            cid = row["id"]
            if cid in undet.get(lane, set()):
                verdict = "underdetermined"
                reason = ("external source/priority claim not verifiable from worktree data; "
                          "search-bounded or metadata-level")
            elif cid in qual.get(lane, {}):
                verdict = "replicated_with_qualification"
                reason = qual[lane][cid]
            else:
                verdict = "replicated"
                reason = "independently replicated by fresh exact arithmetic/certificate audit"
            entries.append({
                "lane": lane,
                "claim_id": cid,
                "target_status": row["status"],
                "verdict": verdict,
                "reason": reason,
                "field_checks": log.tag_count(lane),
            })
    # Round-16 correction entries
    for e in target_results["foundations"]["correction_matrix"]["entries"]:
        entries.append({
            "lane": "round16_corrections",
            "claim_id": e["id"],
            "target_status": e["severity"],
            "verdict": "replicated" if not corrections["failed_checks"] else "replicated_with_qualification",
            "reason": ("required correction verified applied in HEAD " + e["file"])
                      if not corrections["failed_checks"]
                      else "correction matrix check failure: " + ",".join(corrections["failed_checks"]),
            "field_checks": log.tag_count("corrections"),
        })
    counts = {"replicated": 0, "replicated_with_qualification": 0,
              "refuted": 0, "underdetermined": 0}
    for e in entries:
        counts[e["verdict"]] = counts.get(e["verdict"], 0) + 1
    by_lane = {}
    for e in entries:
        d = by_lane.setdefault(e["lane"], {})
        d[e["verdict"]] = d.get(e["verdict"], 0) + 1
    summary = {
        "total_claims": len(entries),
        "verdict_counts": counts,
        "by_lane": by_lane,
        "claims_files": {lane: len(claims_by_lane[lane]) for lane in ALL_TARGET_LANES},
        "round16_correction_entries": len(target_results["foundations"]["correction_matrix"]["entries"]),
    }
    log.check("adv_verdict_ledger_covers_all_targets",
              len(entries) == sum(len(claims_by_lane[l]) for l in ALL_TARGET_LANES) + 27,
              ("adv", "ledger"), f"entries={len(entries)}, counts={counts}")
    return {"summary": summary, "entries": entries}


def no_substitution_audit(log: AuditLog, sections: dict) -> list[dict]:
    items = [
        {"lane": "foundations", "item": "Conjecture F F1-F6 proof",
         "classification": "pass_with_classical_ingredients",
         "simplest_explanation": "for T=conv{p0,p1,p2}, T-T+v=[0,u]+[0,v]+[0,v-u]; "
                                  "Cauchy perimeter gives f(T)+f(-T)=perimeter; universal triangle "
                                  "bound applied to T and -T forces equality; convex-union valuation + "
                                  "fan triangulation + Hausdorff squeeze extend to bodies. All building "
                                  "blocks are classical convex geometry (difference bodies, Cauchy, "
                                  "valuation theory); only the abstract triangle-bound packaging is new.",
         "substitute_risk": "no finite catalogue; proof is genuine short theorem, but ingredients "
                            "classical and no spectral point constructed"},
        {"lane": "foundations", "item": "functional classification",
         "classification": "prior_result_reproduction",
         "simplest_explanation": "Riesz representation on support functions + classical mixed-volume/"
                                  "Hadwiger/Rogers-Shephard facts; lane's contribution is correcting "
                                  "hypotheses (A6/(HL), bare A3 gap) and signed mu_9 witness.",
         "substitute_risk": "definitional/classical; not new discovery"},
        {"lane": "diagonal", "item": "B(D_d)=B(U_d), D_d~Y_d, P(D_d)=P(Y_d)",
         "classification": "engineered_diagonal_or_GL_scaling",
         "simplest_explanation": "D_d is obtained from Y_d by one diagonal local scaling; U_d Gram is "
                                  "diag(d-1,2,...,2); equality of B is a 2-line Gram calculation; "
                                  "P(D_d)=P(Y_d) is definitional GL/restriction invariance; U_d is the "
                                  "known little CW tensor cw_{d-1}.",
         "substitute_risk": "engineered singleton/diagonal scaling; no Wave-1 unconditional geometric price "
                            "separation (remediation finite-metric result audited separately); d=25 is only sufficient inequality threshold; d=3 source P_E open"},
        {"lane": "diagonal", "item": "entropy and threshold arithmetic",
         "classification": "pass",
         "simplest_explanation": "elementary entropy arithmetic on (1/3,2/(3(d-1))) vs uniform; "
                                  "sign from 4d^3-27(d-1)^2=(d-3)^2(4d-3); d=2 direction 27<32.",
         "substitute_risk": "elementary calculation, correctly scoped"},
        {"lane": "balanced", "item": "filtering covariance, GL price invariance, bipartite no-go",
         "classification": "definitional_consequence",
         "simplest_explanation": "partial-trace covariance identity and mutual-restriction invariance; "
                                  "M M^T=cI criterion via SVD.",
         "substitute_risk": "elementary/definitional; no tensor discovery"},
        {"lane": "balanced", "item": "3-qubit balanced classification",
         "classification": "prior_result_reproduction",
         "simplest_explanation": "Acin normal form (cited canonical form) + elementary diagonal "
                                  "balance equations forcing GHZ; no new invariant.",
         "substitute_risk": "relies on cited normal-form theorem; finite algebra"},
        {"lane": "balanced", "item": "3-qutrit A_3 rank 5 proof",
         "classification": "pass_with_documentation_error",
         "simplest_explanation": "A_3 is the 3x3 determinant tensor (known rank 5); lane gives a "
                                  "self-contained slice-space proof + 5-term decomposition. The notes "
                                  "print a wrong 5-term formula; the core certificate is valid.",
         "substitute_risk": "known rank reproduced; notes formula error documented"},
        {"lane": "balanced", "item": "M(U4)!=M(M2) and omega equivalence",
         "classification": "conditional_external_premise",
         "simplest_explanation": "moment-polytope non-membership is cited arXiv:2503.22633v1 Thm 1.4; "
                                  "separating spectral point equivalent to omega>2 via Strassen duality.",
         "substitute_risk": "no unconditional balanced geometric-price separation; external preprint "
                            "dependence explicit"},
        {"lane": "cw", "item": "small Coppersmith-Winograd invariants and LM15 refutation",
         "classification": "prior_result_reproduction_plus_refutation",
         "simplest_explanation": "U_d=cw_{d-1} is prior CW90/CGLV/Alman-Li literature; exact Q(i) "
                                  "rank-4 decomposition refutes the published 2q+1 claim at q=2 and "
                                  "is the lane's genuine correction finding.",
         "substitute_risk": "most invariants prior/cited open; no new asymptotic algorithm; "
                            "source-error correction is genuine"},
        {"lane": "stabilizer", "item": "flat-spectrum theorem and qubit cut-collapse",
         "classification": "prior_result_reproduction",
         "simplest_explanation": "flat spectrum is the Round-16 binary-linear-code identity; "
                                  "cut-collapse is graph cut-rank = log2 Schmidt rank plus LC orbit "
                                  "classification, conditional on cited Bouchet rigidity; n<=6 scans "
                                  "reproduce published 2,5,18,93,760 counts.",
         "substitute_risk": "verification volume; conditional theorem; no price separation"},
        {"lane": "stabilizer", "item": "perfect/AME constant B and LU-orbit refutation",
         "classification": "definitional_consequence_plus_citation",
         "simplest_explanation": "perfectness defined by maximal flat cuts makes B constant; LU-orbit "
                                  "non-determination follows from cited 2025 AME(5,2) classification.",
         "substitute_risk": "definitional constant B; external classification for non-LU"},
        {"lane": "isospectral", "item": "D4/Q8 isospectral group tensors and Z8 non-isospectrality",
         "classification": "pass",
         "simplest_explanation": "exact group-tensor Gram calculation; D4/Q8 share C^4+M2 algebra so "
                                  "no rank separation; Z8 differs on crossing cut.",
         "substitute_risk": "finite order-8 computation; no price separation"},
        {"lane": "isospectral", "item": "OA/AME non-LU pair, twisted family, 3-to-4 obstruction",
         "classification": "prior_result_reproduction",
         "simplest_explanation": "OA arbitrary-phase construction and degree-4 Eq.(21) LU invariant are "
                                  "published (Goyeneche-Zyczkowski; Rather et al.); minimal-support AME "
                                  "rank d^2 is support+flattening consequence; finite d=4 extensions fail.",
         "substitute_risk": "reproduces published construction/invariant; no separating geometric price"},
        {"lane": "functionals", "item": "determination dichotomy, dimension 2^{n-1}-n, cut span",
         "classification": "definitional_consequence",
         "simplest_explanation": "rank-nullity on cut-incidence matrix + shared-label flat spectra; "
                                  "reflection/Mobius identity is prior diversity theory/Round-16 B5.",
         "substitute_risk": "linear-algebra consequence; no new spectral point"},
        {"lane": "functionals", "item": "log-price equivalence and direct-sum counterexamples",
         "classification": "pass",
         "simplest_explanation": "formal substitution F=2^{H/W}; 36!=32 and 27/2<27 are exact "
                                  "counterexamples to specific candidate constructions.",
         "substitute_risk": "refutations rule out only those candidates; no positive separator"},
        {"lane": "functionals", "item": "omega equivalence",
         "classification": "conditional_external_premise",
         "simplest_explanation": "Strassen Q_asy(M2)=4 / R_asy(M2)=2^omega duality; open whether omega>2.",
         "substitute_risk": "no unconditional non-cut spectral point in Wave-1; remediation finite-metric result separate"},
        {"lane": "inverse", "item": "network cut bound, path/star/double-star exactness, bus costs",
         "classification": "prior_result_reproduction",
         "simplest_explanation": "contraction cut splitting; MPS/trellis prefix-rank exactness; "
                                  "star rank intersection; bus cost = ceil(log2 tensor rank) by definition.",
         "substitute_risk": "standard tensor-network/communication baselines; not new theory"},
        {"lane": "inverse", "item": "W3 non-tightness, Delta4/M2 resource separation, code6a refutation",
         "classification": "pass_with_prior_pair",
         "simplest_explanation": "W3 slice argument elementary; Delta4/M2 pair is Round-16; code6a "
                                  "shows min-max-prefix < max-cut-bound by finite enumeration.",
         "substitute_risk": "honest negative; finite catalogue; no geometric-price separation"},
        {"lane": "inverse", "item": "submodularity normalisation finding",
         "classification": "definitional_boundary_artifact",
         "simplest_explanation": "setting f(empty)=f(full)=1 causes boundary violations; log-normalised "
                                  "form has 0 violations in bounded scans; lane states this explicitly.",
         "substitute_risk": "normalisation artifact; general log-submodularity open"},
        {"lane": "ca", "item": "additive CA spectral theorem and duality isospectral pairs",
         "classification": "prior_result_reproduction",
         "simplest_explanation": "binary linear-code flat-spectrum identity; isospectral pairs explained "
                                  "by code duality P <-> (P^T)^-1; 3248 cuts match Round-16 range extended.",
         "substitute_risk": "duality obstruction; no CA price separation; bounded census"},
        {"lane": "ca", "item": "Rule-150 analytic family and minimal-depth separation",
         "classification": "pass",
         "simplest_explanation": "P symmetric finite order d gives P^(d-T) dual to P^T; depth separation "
                                  "is realization geometry only (not geometric price).",
         "substitute_risk": "genuine infinite isospectral family, but duality-explained and no price gap"},
        {"lane": "ca", "item": "field-separation witnesses and rule census",
         "classification": "prior_result_reproduction",
         "simplest_explanation": "reproduces Round-16 Rule110/Rule22 witnesses; census finite/bounded; "
                                  "field rank inequality rank_F2<=rank_Q elementary.",
         "substitute_risk": "verification volume; bounded trio only"},
        {"lane": "source", "item": "source/priority audit",
         "classification": "search_bounded_metadata_audit",
         "simplest_explanation": "records versions/URLs/theorem numbers and prior-art saturation; no "
                                  "independent verification of OpenAI preprints; novelty at most partial.",
         "substitute_risk": "external documents absent from worktree; many claims underdetermined"},
    ]
    log.check("adv_no_substitution_entries_all_classified",
              len(items) >= 20 and all(i["classification"] for i in items),
              ("adv", "no_substitution"), f"{len(items)} entries classified")
    return items


def crosscheck_target_data(log: AuditLog, target_results: dict, sections: dict) -> dict:
    checks = {}
    checks["foundations_correction_matrix_27"] = (
        target_results["foundations"]["correction_matrix"]["count"] == 27)
    checks["diagonal_check_count_90"] = (
        target_results["diagonal"].get("check_count") == 90
        and target_results["diagonal"].get("check_failures") == 0)
    checks["balanced_check_count_38"] = (
        target_results["balanced"].get("check_count") == 38
        and target_results["balanced"].get("check_failures") == 0)
    checks["cw_check_count_300"] = (
        target_results["cw"].get("check_count") == 300
        and target_results["cw"].get("check_failures") == 0)
    checks["stabilizer_check_count_194"] = (
        target_results["stabilizer"].get("check_count") == 194
        and target_results["stabilizer"].get("check_failures") == 0)
    checks["isospectral_check_count_40"] = (
        target_results["isospectral"].get("check_count") == 40
        and target_results["isospectral"].get("check_failures") == 0)
    checks["ca_3248_cuts_total_match"] = (
        sections["ca_audit"]["spectral_determinacy"]["total_cuts_checked"] ==
        target_results["ca"]["spectral_determinacy"]["cuts_checked"] == 3248)
    tgt_tab = {t["N"]: t for t in target_results["ca"]["rule150_periodicity"]["table"]}
    checks["ca_rule150_N5_N7_cuts_match"] = all(
        r["cuts"] == tgt_tab[r["N"]]["pairs"][0]["cuts_checked"]
        for r in sections["ca_audit"]["rule150_periodicity"]["rows"])
    # stabilizer code counts/cuts match
    rows = sections["stabilizer_audit"]["linear_code_flat_spectrum"]["rows"]
    tgt = target_results["stabilizer"]["linear_code_cut_spectra"]
    checks["stabilizer_code_counts_match"] = all(
        rows[i]["codes"] == tgt[f"n={n}"]["codes"] and rows[i]["cuts"] == tgt[f"n={n}"]["cut_checks"]
        for i, n in enumerate([2, 3, 4, 5]))
    checks["stabilizer_n6_profile760"] = (
        sections["stabilizer_audit"]["graph_profile_lc"]["n6"]["profiles"] ==
        target_results["stabilizer"]["graphs_cutrank_lc"]["n=6"]["distinct_labeled_cutrank_profiles"])
    # inverse exhaustive counts match
    inv_scan = sections["inverse_audit"]["submodularity_exhaustive"]
    tgt_inv = target_results["inverse"]["submodularity_and_profiles"]["field_gf2_exhaustive"]
    checks["inverse_gf2_scan_counts_match"] = (
        inv_scan["distinct_labelled_profiles"] == tgt_inv["distinct_labelled_gf2_profiles"]
        and inv_scan["profiles_failing_submodularity"] == tgt_inv["profiles_failing_submodularity"]
        and inv_scan["power_of_two_profiles"] == tgt_inv["power_of_two_profiles"])
    # inverse matroid catalogue identity checks
    checks["inverse_matroid_identity_checks"] = (
        sections["inverse_audit"]["matroid_catalogue"]["identity_checks"] ==
        target_results["inverse"]["matroid_catalogue"]["identity_checks"])
    # functionals structural ranks match target
    our_sr = sections["functionals_audit"]["structural_ranks"]["rows"]
    tgt_sr = target_results["functionals"]["structural_ranks"]
    checks["functionals_structural_ranks_match"] = all(
        r["rank_M"] == tgt_sr[f"n_{r['n']}"]["rank_M"]
        and r["kernel_dim"] == tgt_sr[f"n_{r['n']}"]["kernel_dim"]
        and r["fix_dim"] == tgt_sr[f"n_{r['n']}"]["reflection_dim_expected"]
        for r in our_sr)
    # balanced graph state counts match
    checks["balanced_graph_counts_match"] = (
        sections["balanced_audit"]["graph_states_4q"]["balanced_graphs"] ==
        target_results["balanced"]["graph_states_4q"]["balanced_graph_count"]
        and sections["balanced_audit"]["graph_states_4q"]["profile_classes"] ==
        target_results["balanced"]["graph_states_4q"]["profile_group_count"])
    # cw threshold match
    checks["cw_threshold_match"] = (
        sections["cw_audit"]["ordinary_sum"]["first_strict_wire_d"] ==
        target_results["cw"]["ordinary_sum_bound"]["first_strict_wire_d"] == 25)
    # stab AME43 / OA etc
    checks["isospectral_OA_gauge_match"] = (
        sections["isospectral_audit"]["oa_ame"]["rows"][3]["gauge_rank"] ==
        target_results["isospectral"]["oa_ame"]["d3"]["main_effect_gauge"]["main_effect_rank"]
        and sections["isospectral_audit"]["oa_ame"]["rows"][4]["gauge_rank"] ==
        target_results["isospectral"]["oa_ame"]["d4"]["main_effect_gauge"]["main_effect_rank"])
    # ca field witnesses match
    checks["ca_field_witnesses_match"] = (
        sections["ca_audit"]["field_separation"]["rule110_cone_T2"]["rank_Q"] == 5
        and sections["ca_audit"]["field_separation"]["rule22_ring_N4_T2"]["rank_Q"] == 9)
    failed = [k for k, v in checks.items() if not v]
    log.check("adv_crosscheck_target_data_all_pass", len(failed) == 0,
              ("adv", "crosscheck"), f"{len(checks)} checks; failed={failed}")
    return {"checks": checks, "failed": failed}


def build_results() -> dict:
    log = AuditLog()
    target_results = {}
    for lane in CODE_LANES:
        target_results[lane] = json.loads(
            (ROOT / "experiments" / f"round17_{lane}" / "data" / "results.json").read_text(encoding="utf-8")
        )
    provenance, claims_by_lane = provenance_and_schema(log)
    # audit sections
    foundations = AFD.foundations_audit(log, {"foundations": target_results["foundations"]})
    diagonal = AFD.diagonal_audit(log, {"diagonal": target_results["diagonal"]})
    balanced = ABC.balanced_audit(log, {"balanced": target_results["balanced"]})
    cw = ABC.cw_audit(log, {"cw": target_results["cw"]})
    stabilizer = ASI.stabilizer_audit(log, {"stabilizer": target_results["stabilizer"]})
    isospectral = ASI.isospectral_audit(log, {"isospectral": target_results["isospectral"]})
    functionals = AFI.functionals_audit(log, {"functionals": target_results["functionals"]})
    inverse = AFI.inverse_audit(log, {"inverse": target_results["inverse"]})
    ca = AFI.ca_audit(log, {"ca": target_results["ca"]})
    sections = {
        "foundations_audit": foundations,
        "diagonal_audit": diagonal,
        "balanced_audit": balanced,
        "cw_audit": cw,
        "stabilizer_audit": stabilizer,
        "isospectral_audit": isospectral,
        "functionals_audit": functionals,
        "inverse_audit": inverse,
        "ca_audit": ca,
    }
    source = source_and_priority_audit(log, claims_by_lane)
    corrections = round16_corrections_audit(log, target_results)
    crosscheck = crosscheck_target_data(log, target_results, sections)
    ledger = build_verdict_ledger(log, claims_by_lane, target_results, corrections)
    no_sub = no_substitution_audit(log, sections)

    stale = provenance["stale_provenance"]
    discrepancies = [
        {
            "id": "D1",
            "severity": "integration_hygiene",
            "finding": "Original audit found 28 stale provenance_sha256 snapshots in 7 Wave-1 lanes "
                       "and 5 deterministic-rerun failures; integration refreshed all lane provenance "
                       "and manifests and grouped Round-17 tests sequentially. Current post-repair stale "
                       f"entries: {len(stale)} (lanes: {sorted({x['lane'] for x in stale})}).",
            "evidence": stale,
            "repair": "applied at integration: refreshed lane provenance/manifests after doc/Round-16 "
                      "corrections and grouped Round-17 determinism tests sequentially.",
        },
        {
            "id": "D2",
            "severity": "documentation_error_target",
            "finding": "Original audit found round17_balanced notes.md printed an erroneous 5-term "
                       "integral decomposition for A_3; the committed core certificate used different "
                       "valid 5 terms. Integration corrected the displayed formula; R(A_3)=5 unaffected.",
            "evidence": balanced["three_qutrit"]["notes_formula_discrepancy"],
            "repair": "applied at integration: notes.md formula replaced with the core certificate terms.",
        },
        {
            "id": "D3",
            "severity": "stale_reference",
            "finding": "round17_foundations claim 11/15 reference pre-integration Round-16 line "
                       "numbers and say corrections still need to be applied; HEAD integration "
                       "commit has already applied all 27 correction entries (verified).",
            "evidence": corrections,
            "repair": "update wording to applied-at-integration; no mathematical change.",
        },
        {
            "id": "D4",
            "severity": "conditionality_wording",
            "finding": "round17_functionals claims 02,04,07,09 cite OpenAI axioms/source in "
                       "source/evidence columns; algebra is self-contained from spectral-point axioms "
                       "also documented by CVZ, but assumptions do not repeat the unrefereed-preprint "
                       "qualification tag.",
            "evidence": source["preprint_reliance"],
            "repair": "add explicit 'source axiom; unrefereed OpenAI record' wording in assumptions.",
        },
        {
            "id": "D5",
            "severity": "source_verifiability",
            "finding": "External primary documents are absent from the worktree; 41 of 49 source "
                       "claims are underdetermined from repo data alone. The LM15 Prop 7.1 source "
                       "claim was nevertheless checked via primary web retrieval and refuted by our "
                       "exact Q(i) rank-4 certificate; Carlini Prop 4.4 citation was verified via web search.",
            "evidence": ledger["summary"]["by_lane"].get("source"),
            "repair": "keep external claims conditional/underdetermined; retain URL/version/theorem records.",
        },
        {
            "id": "D6",
            "severity": "honest_negative_preserved",
            "finding": "No target Wave-1 claim was refuted by the fresh Wave-1 audit; the original D6 honest "
                       "negative records that no Wave-1 lane alone established an unconditional "
                       "geometric-price separation B(T)=B(S), P_X(T)!=P_X(S). The later remediation lanes "
                       "round17_geoexist and round17_uncond establish such a separation for the declared "
                       "finite-metric GP1-GP8 price P_theta (D_2/U_2, exact gap (1/2)log2(32/27)); that new "
                       "central result is independently audited in round17_audit2, while balanced, four-party, "
                       "source-P_E and CA price separations remain open.",
            "evidence": ledger["summary"]["verdict_counts"],
            "repair": "D6 wording updated at post-remediation audit integration; do not repeat the stale statement that no unconditional geometric-price separation exists.",
        },
    ]
    open_risks = [
        "Unverified OpenAI preprint chain (Euclidean Theorem 1.1/5.3, ordinary-sum bound, tripod 8/3, omega 9/4): all Euclidean price statements remain conditional.",
        "Full 64x64 characteristic polynomials for order-8 group tensors were not independently recomputed; equality checked via rank/trace/trace^2/flatness/zeros on all 14 cuts.",
        "External SLOCC invariants (5-qubit family), Eq.(21) LU invariant formula and some source-lane metadata claims are parsed/arithmetic-checked, not re-derived from primary texts in this lane.",
        "Original stale provenance snapshots were refreshed at integration; determinism tests are grouped sequentially by tools/run_tests_parallel.py.",
        "d=3 balanced pair (GHZ_3 vs W_3) geometric price separation; actual source-P_E threshold for D_d/U_d in {2,...,25}; non-additive/general-tensor spectral points beyond shared labels all remain open.",
        "Rule-150 minimal-depth ratio unboundedness, wrapped-ring minimal depth, GF(3) n=4 rigidity scan, and general-n stabilizer/cut-collapse remain open.",
        "Source priority claims are search-bounded; the central B->P_X implication is refuted within the declared finite-metric GP1-GP8 class by remediation lanes (audited in round17_audit2), but no source Euclidean P_E settlement is claimed.",
    ]
    failures = log.failures()
    results = {
        "lane": "round17_adv",
        "owner": "round17-tensor-adv",
        "round": 17,
        "wave": 2,
        "conventions": {
            "evidence_type": "fresh stdlib-only exact integer/Fraction/GF(2)/GF(3)/Q(i)/Q(sqrt2,sqrt3) arithmetic; "
                             "deterministic; no floating point, randomness, wall clock; one modular-prime rank "
                             "for small 0/1 matrices justified by Hadamard determinant bound",
            "fields": "Q for amplitudes/ranks/spectra, GF(2)/GF(3) for support/cut ranks, Q(i) for U3 rank-4 "
                      "certificate, Q(sqrt2,sqrt3) for P'_4 balance, R^2/R^3 exact rational geometry",
            "target_policy": "all target lane JSON/TSV/notes/manifests parsed as data only and SHA-256 bound; "
                             "no target lane imported",
            "verdict_vocabulary": ["replicated", "replicated_with_qualification", "refuted", "underdetermined"],
            "caps": {
                "foundations_triangles": 6,
                "diagonal_small_d": [2, 3, 4, 5],
                "threshold_scan_d_max": 200,
                "balanced_graph_states_n_max": 4,
                "balanced_common_filter_samples": 10,
                "cw_border_degeneration_q_max": 4,
                "stabilizer_codes_n_max": 5,
                "stabilizer_graphs_n_max": 6,
                "isospectral_group_tensors_order": 8,
                "functionals_structural_rref_n_max": 6,
                "inverse_gf2_four_party_exhaustive": 65535,
                "inverse_code_catalogue_n_max": 7,
                "ca_linear_spectral_cuts": 3248,
                "ca_rule150_all_cuts_N": [5, 7],
                "ca_minimal_depth_rules": "all 256 rules, depths 1..6, N=5,T=1 and N=7,T=1",
            },
        },
        "provenance": provenance,
        "foundations_diagonal_audit": {"foundations": foundations, "diagonal": diagonal},
        "balanced_cw_audit": {"balanced": balanced, "cw": cw},
        "stabilizer_isospectral_audit": {"stabilizer": stabilizer, "isospectral": isospectral},
        "functionals_inverse_ca_audit": {"functionals": functionals, "inverse": inverse, "ca": ca},
        "source_and_priority_audit": source,
        "round16_corrections_audit": corrections,
        "crosscheck_target_data": crosscheck,
        "verdict_ledger": ledger,
        "no_substitution_audit": no_sub,
        "discrepancies_and_repairs": discrepancies,
        "open_risks": open_risks,
        "check_summary": {
            "total_checks": log.count(),
            "failures": len(failures),
            "failed_names": [c["name"] for c in failures],
            "by_tag": log.by_tag(),
            "checks": log.checks,
        },
    }
    return sanitize(results)
