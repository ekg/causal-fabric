"""Static baseline-snapshot audit for the Round-20 baseline repair.

The baseline commit ``2fa96cc...`` is read exclusively via ``git show`` /
``git grep`` as text, JSON and TSV.  No sibling lane module is imported, and no
root or sibling file is edited.  This module records the compatibility-bug
scan, stale-claim scan, historical-ledger preservation checks, the Round-18
Proposition 6.1 / Theorem 6.2 repair audit, a verdict ledger and a discrepancy
register with remediation statuses.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
from functools import lru_cache
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
BASELINE_COMMIT = "2fa96cc96317e4f113d5481de472f872978705ec"

STALE_ROOT_DOCS = [
    "README.md",
    "GOAL_SPEC.md",
    "STATUS.md",
    "REFINEMENT.md",
    "ASSUMPTIONS.md",
    "COUNTEREXAMPLES.md",
    "report_round19.md",
]

REQUIRED_BASELINE_FILES = [
    "README.md",
    "GOAL_SPEC.md",
    "STATUS.md",
    "REFINEMENT.md",
    "ASSUMPTIONS.md",
    "COUNTEREXAMPLES.md",
    "report_round19.md",
    "claims.tsv",
    "manuscript_necessary_organization.md",
    "manuscript_cellular_spacetime.md",
    "experiments/round19_gap/core.py",
    "experiments/round19_gap/claims.tsv",
    "experiments/round19_gap/notes.md",
    "experiments/round19_gap/historical_ledger.md",
    "experiments/round19_gap/sections.py",
    "experiments/round19_gap/data/results.json",
    "experiments/round19_core_audit/core.py",
    "experiments/round19_core_audit/claims.tsv",
    "experiments/round19_core_audit/notes.md",
    "experiments/round19_core_audit/sections.py",
    "experiments/round19_core_audit/data/results.json",
    "experiments/round19_manuscript_audit/sections.py",
    "experiments/round19_manuscript_audit/claims.tsv",
    "experiments/round19_manuscript_audit/notes.md",
    "experiments/round19_manuscript_audit/data/results.json",
    "experiments/round18_cellular_spacetime_paper_audit/sections.py",
    "experiments/round18_cellular_spacetime_paper_audit/data/results.json",
    "tests/test_round19_gap.py",
    "tests/test_round19_core_audit.py",
]


# ---------------------------------------------------------------------------
# baseline snapshot access (committed text / JSON / TSV only)
# ---------------------------------------------------------------------------


def _git(args):
    proc = subprocess.run(
        ["git", "-C", str(ROOT)] + list(args),
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.returncode, proc.stdout, proc.stderr


@lru_cache(maxsize=None)
def baseline_show(rel):
    rc, out, err = _git(["show", "%s:%s" % (BASELINE_COMMIT, rel)])
    if rc != 0:
        raise RuntimeError("cannot read baseline %s: %s" % (rel, err.strip()))
    return out


@lru_cache(maxsize=None)
def baseline_bytes(rel):
    rc = subprocess.run(
        ["git", "-C", str(ROOT), "show", "%s:%s" % (BASELINE_COMMIT, rel)],
        capture_output=True,
        check=False,
    )
    if rc.returncode != 0:
        raise RuntimeError("cannot read baseline bytes %s" % rel)
    return rc.stdout


def baseline_grep(pattern, paths):
    return _baseline_grep(pattern, tuple(paths))


@lru_cache(maxsize=None)
def _baseline_grep(pattern, paths):
    rc, out, err = _git(
        ["grep", "-n", "-I", "-E", pattern, BASELINE_COMMIT, "--"] + list(paths)
    )
    if rc not in (0, 1):
        raise RuntimeError("git grep failed: %s" % err.strip())
    if rc == 1:
        return tuple()
    hits = []
    prefix = BASELINE_COMMIT + ":"
    for line in out.splitlines():
        if not line.startswith(prefix):
            continue
        rest = line[len(prefix):]
        parts = rest.split(":", 2)
        if len(parts) != 3:
            continue
        rel, lineno, text = parts
        hits.append({"file": rel, "line": int(lineno), "text": text})
    return tuple(hits)


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def line_of(text, needle):
    for idx, line in enumerate(text.splitlines(), 1):
        if needle in line:
            return idx
    return None


def parse_tsv_text(text):
    return list(csv.DictReader(text.splitlines(), delimiter="\t"))


# ---------------------------------------------------------------------------
# static check 1: baseline snapshot and hashes
# ---------------------------------------------------------------------------


def check_baseline_snapshot():
    rows = []
    ok = True
    for rel in REQUIRED_BASELINE_FILES:
        try:
            text = baseline_show(rel)
            digest = sha256_hex(baseline_bytes(rel))
        except RuntimeError as exc:
            rows.append({"file": rel, "present": False, "error": str(exc)})
            ok = False
            continue
        rows.append({
            "file": rel,
            "present": True,
            "bytes": len(baseline_bytes(rel)),
            "sha256": digest,
        })
    return {
        "name": "baseline_snapshot_text_json_tsv_read_only",
        "passed": bool(ok and len(rows) == len(REQUIRED_BASELINE_FILES)),
        "baseline_commit": BASELINE_COMMIT,
        "file_count": len(rows),
        "files": rows,
    }


# ---------------------------------------------------------------------------
# static check 2: compatibility-bug scan
# ---------------------------------------------------------------------------


def check_compatibility_bug_scan():
    gap_core = baseline_show("experiments/round19_gap/core.py")
    audit_core = baseline_show("experiments/round19_core_audit/core.py")
    repaired_patterns = [
        ("experiments/round19_gap/core.py",
         "def _orthogonality_bitsets(n, include_self=False):"),
        ("experiments/round19_gap/core.py",
         "if include_self and pairwise_orthogonal(parts[i], parts[i], n):"),
        ("experiments/round19_gap/core.py",
         "parts, bits = _get_bitsets(n, include_self=not distinct_only)"),
        ("experiments/round19_gap/core.py",
         "if q == n and not distinct_only:"),
        ("experiments/round19_gap/core.py",
         "def pairwise_min_product(n, m, cap_nodes=400000, distinct_only=False):"),
        ("experiments/round19_gap/core.py",
         "def pairwise_min_product_distinct(n, m, cap_nodes=400000):"),
        ("experiments/round19_core_audit/core.py",
         "combinations_with_replacement(range(len(P4)), 7)"),
        ("experiments/round19_core_audit/core.py",
         "orth = [[meet(a, b) == idp for b in P4] for a in P4]"),
        ("experiments/round19_core_audit/core.py",
         "P, B = 2048, 2048"),
        ("experiments/round19_core_audit/core.py",
         "P_HIST, B_HIST = 2916, 1458"),
    ]
    repaired_sites = []
    all_present = True
    for rel, needle in repaired_patterns:
        text = gap_core if rel.endswith("round19_gap/core.py") else audit_core
        row = line_of(text, needle)
        present = row is not None
        all_present = all_present and present
        repaired_sites.append({
            "file": rel,
            "line": row,
            "pattern": needle,
            "present": present,
        })

    graph_defs = baseline_grep(r"_orthogonality_graph", ["*.py"])
    graph_calls = [
        h for h in graph_defs
        if not h["text"].lstrip().startswith("def _orthogonality_graph")
    ]

    residual_sites = [
        {
            "file": "experiments/round19_gap/core.py",
            "line": line_of(gap_core, "def _orthogonality_graph(n):"),
            "symbol": "_orthogonality_graph",
            "finding": "unused irreflexive orthogonality graph helper remains in baseline source",
            "call_sites_found": len(graph_calls),
            "classification": "dead helper; no live optimum or count uses it",
            "remediation_status": "informational (not a live bug; label/remove in a future cleanup)",
        },
        {
            "file": "experiments/round19_gap/core.py",
            "line": line_of(gap_core, "def max_clique_size(n):"),
            "symbol": "max_clique_size",
            "finding": "uses irreflexive bitsets and strict cand_low; computes the simple-clique number of distinct partitions",
            "classification": "correct as a distinct-partition graph invariant (n=4 returns 7); does not model repeated-discrete multisets and is not used for the product optimum",
            "remediation_status": "informational/accepted; no live optimum affected",
        },
    ]

    partition_orth_hits = baseline_grep(
        r"pairwise_orthogonal|_orthogonality_graph|combinations_with_replacement",
        ["*.py"],
    )
    seen_files = sorted({h["file"] for h in partition_orth_hits})
    expected_files = {
        "experiments/round19_gap/core.py",
        "experiments/round19_core_audit/core.py",
        "experiments/round19_gap/sections.py",
        "experiments/round13_cybernetics/cybernetics.py",
        "experiments/round13_spec_adv/core.py",
        "experiments/round14_org_discovery/run_all.py",
        "experiments/round16_ca_lab/core.py",
        "experiments/round17_audit2/core.py",
        "tests/test_round19_gap.py",
    }
    unexpected_ort_files = [f for f in seen_files if f not in expected_files]
    file_classifications = {}
    for rel in seen_files:
        if rel == "experiments/round19_gap/core.py":
            file_classifications[rel] = "repaired repeated-discrete solver plus dead irreflexive helper"
        elif rel == "experiments/round19_core_audit/core.py":
            file_classifications[rel] = "repaired with-replacement multiset audit"
        elif rel == "experiments/round19_gap/sections.py":
            file_classifications[rel] = "pairwise_orthogonal checks on F2^2/F2^4 distinct spread partitions; no repeat search"
        elif rel == "tests/test_round19_gap.py":
            file_classifications[rel] = "asserts corrected 2048/2916/1458 values and orthogonality examples"
        elif rel == "experiments/round16_ca_lab/core.py":
            file_classifications[rel] = "unrelated quantum row-orthogonal check; not a partition compatibility graph"
        else:
            file_classifications[rel] = "unrelated use of combinations_with_replacement; no partition compatibility graph"

    other_graph_hits = baseline_grep(
        r"def max_fooling_set|def exact_clique_cover|def max_clique_size|def meet_rgs|def meet_partitions",
        ["*.py"],
    )
    other_sites = []
    for hit in other_graph_hits:
        rel = hit["file"]
        if rel == "experiments/round19_gap/core.py":
            classification = "repaired gap solver's simple-clique helper listed above"
        elif rel == "experiments/round19_distinctions/core.py":
            classification = "simple-clique over distinct fooling-set cells; irreflexive adjacency is appropriate"
        elif rel == "experiments/round6_feedback_bounds/core.py":
            classification = "compatibility clique cover; compatibility masks exclude self and clique cover treats vertices as self-compatible, as required"
        elif rel == "experiments/round7_adversarial/core.py":
            classification = "incompatibility graph maximum clique; simple irreflexive graph is appropriate"
        elif rel == "experiments/r5b_lower_bounds/core.py":
            classification = "fooling-set clique; simple distinct-cell graph is appropriate"
        elif rel in ("experiments/round19_foundation/core.py",
                     "experiments/round19_applied_audit/core.py"):
            classification = "partition lattice meet/refinement helper only; no compatibility graph or repeated-family search"
        else:
            classification = "checked; no partition-orthogonality repeat search"
        other_sites.append({
            "file": rel,
            "line": hit["line"],
            "text": hit["text"].strip(),
            "classification": classification,
        })

    reflexive_guards = {
        "gap_include_self_guarded":
            "if include_self and pairwise_orthogonal(parts[i], parts[i], n):" in gap_core,
        "core_audit_flat_orth_matrix":
            "orth = [[meet(a, b) == idp for b in P4] for a in P4]" in audit_core,
        "no_unguarded_include_self_true":
            "include_self=True" not in gap_core,
    }
    strict_index_notes = {
        "gap_special_cases_q_equals_n":
            "if q == n and not distinct_only:" in gap_core,
        "gap_uses_strict_low_only_for_repeated_class_counts":
            "if pos > 0 and prof[pos] == prof[pos - 1]:" in gap_core,
        "max_clique_simple_graph_strict_low": "cand_low" in gap_core,
    }
    live_bugs = []
    if unexpected_ort_files:
        live_bugs.append("unexpected partition-orthogonality files: %s" % unexpected_ort_files)
    if not all_present:
        live_bugs.append("a repaired-semantics pattern is missing at baseline")
    if len(graph_calls) != 0:
        live_bugs.append("residual irreflexive helper has call sites")
    passed = bool(
        all_present
        and not live_bugs
        and not unexpected_ort_files
        and all(reflexive_guards.values())
    )
    return {
        "name": "compatibility_bug_scan_irreflexive_simple_clique_strict_index_reflexive",
        "passed": passed,
        "repaired_sites": repaired_sites,
        "residual_sites": residual_sites,
        "other_graph_or_lattice_sites": other_sites,
        "partition_orthogonality_files": seen_files,
        "partition_orthogonality_file_classifications": file_classifications,
        "unexpected_partition_orthogonality_files": unexpected_ort_files,
        "reflexive_guards": reflexive_guards,
        "strict_index_notes": strict_index_notes,
        "live_compatibility_bugs_found": live_bugs,
    }


# ---------------------------------------------------------------------------
# static check 3: stale 2916/1458/unbounded claim scan
# ---------------------------------------------------------------------------


def check_stale_claims_scan():
    stale_root_findings = []
    stale_token_re = re.compile(
        r"2916|1458|Delta\(tG\*\)|unbounded total gap|unbounded gap|"
        r"grows without bound|1/\(2\+6 ?log2 ?3\)"
    )
    qualifier_re = re.compile(
        r"historical|refuted|distinct-only|distinct-only variant|all-distinct|variant|"
        r"labeled|diagnostic|not the message model|corrected|1024/729|no unbounded gap|"
        r"not one bit",
        re.I,
    )
    stale_root_re = re.compile(
        r"2916\s*=\s*2|2916.*1458|Delta\(tG\*\)=t|unbounded total gap|grows without bound"
    )
    for rel in STALE_ROOT_DOCS:
        text = baseline_show(rel)
        for lineno, line in enumerate(text.splitlines(), 1):
            if stale_root_re.search(line):
                tokens = sorted(set(stale_token_re.findall(line)))
                stale_root_findings.append({
                    "file": rel,
                    "line": lineno,
                    "matched_tokens": tokens,
                    "excerpt": line[:320],
                    "severity": "moderate",
                    "issue": "unqualified refuted baseline-repair value/claim remains in root document",
                    "remediation_status": (
                        "open at baseline 2fa96cc; root coordinator-owned file, not edited by this audit lane"
                    ),
                })

    # all arithmetic-typo occurrences 2916 = 2*3^6 / 2·3^6 across baseline text
    typo_re = re.compile(r"2916\s*=\s*2\s*[·*]\s*3\^6")
    token_re = re.compile(r"2\s*[·*]\s*3\^6")
    typo_hits = []
    for hit in baseline_grep(r"2\s*[\*·]\s*3\^6", ["*.md", "*.tsv", "*.py"]):
        rel = hit["file"]
        line = hit["text"]
        if typo_re.search(line):
            kind = "arithmetic typo 2916 = 2*3^6 (2*3^6=1458; 2916=4*3^6)"
        elif "2916" in line and "2·3^6" in line:
            kind = "arithmetic typo 2916 = 2·3^6 (2·3^6=1458; 2916=4·3^6)"
        elif rel.endswith("round19_manuscript_audit/sections.py") and token_re.search(line):
            kind = "cross-check token encodes the wrong 2·3^6 expression"
        else:
            kind = "occurrence of 2*3^6"
        if rel == "manuscript_necessary_organization.md":
            status = (
                "open at baseline 2fa96cc; within a qualified all-distinct variant sentence; "
                "correct 2916=4·3^6 (owned by other lane/coordinator)"
            )
        elif rel in ("claims.tsv", "experiments/round19_gap/claims.tsv",
                     "experiments/round19_gap/historical_ledger.md"):
            status = (
                "open at baseline 2fa96cc inside preserved refuted historical record; "
                "correct arithmetic while preserving refuted status"
            )
        elif rel in STALE_ROOT_DOCS:
            status = (
                "open at baseline 2fa96cc; root document outside audit ownership"
            )
        elif rel.endswith("round19_manuscript_audit/sections.py"):
            status = (
                "open at baseline 2fa96cc; token check would fail after the correct 4·3^6 "
                "remediation; sibling lane/coordinator-owned"
            )
        else:
            status = "open at baseline 2fa96cc"
        typo_hits.append({
            "file": rel,
            "line": hit["line"],
            "kind": kind,
            "excerpt": line[:260],
            "remediation_status": status,
        })

    manuscript = baseline_show("manuscript_necessary_organization.md")
    manuscript_typo_lines = [
        lineno for lineno, line in enumerate(manuscript.splitlines(), 1)
        if typo_re.search(line)
    ]
    manuscript_stale_unqualified = []
    for lineno, line in enumerate(manuscript.splitlines(), 1):
        if (stale_token_re.search(line)
                and not qualifier_re.search(line)
                and not typo_re.search(line)):
            manuscript_stale_unqualified.append({
                "file": "manuscript_necessary_organization.md",
                "line": lineno,
                "excerpt": line[:240],
            })

    # classify every baseline 2916 mention to ensure no unqualified survivor outside root docs
    stale_2916_other = []
    preserved_2916_files = {}
    for hit in baseline_grep(r"2916", ["*.md", "*.tsv", "*.py"]):
        rel = hit["file"]
        line = hit["text"]
        if rel in STALE_ROOT_DOCS:
            category = "stale_root_document"
        elif rel == "experiments/round19_gap/historical_ledger.md":
            category = "preserved_historical_ledger"
        elif rel in ("claims.tsv", "experiments/round19_gap/claims.tsv"):
            category = "preserved_or_corrected_claim_ledger"
        elif rel.startswith("experiments/round19_gap/") or \
                rel.startswith("experiments/round19_core_audit/") or \
                rel.startswith("experiments/round19_manuscript_audit/") or \
                rel.startswith("tests/test_round19_"):
            category = "qualified_lane_or_test"
        elif rel == "manuscript_necessary_organization.md":
            category = "qualified_manuscript_or_typo"
        else:
            category = "unexpected"
            stale_2916_other.append({
                "file": rel,
                "line": hit["line"],
                "excerpt": line[:240],
            })
        preserved_2916_files.setdefault(category, 0)
        preserved_2916_files[category] += 1

    stale_files_present = sorted({f["file"] for f in stale_root_findings})
    expected_stale_files = sorted(STALE_ROOT_DOCS)
    typo_files_present = sorted({h["file"] for h in typo_hits})
    expected_typo_files = sorted([
        "COUNTEREXAMPLES.md",
        "GOAL_SPEC.md",
        "README.md",
        "report_round19.md",
        "claims.tsv",
        "experiments/round19_gap/claims.tsv",
        "experiments/round19_gap/historical_ledger.md",
        "manuscript_necessary_organization.md",
        "experiments/round19_manuscript_audit/sections.py",
    ])
    passed = bool(
        stale_files_present == expected_stale_files
        and not manuscript_stale_unqualified
        and not stale_2916_other
        and len(manuscript_typo_lines) == 2
        and typo_files_present == expected_typo_files
        and any(h["file"].endswith("round19_manuscript_audit/sections.py")
                for h in typo_hits)
    )
    return {
        "name": "stale_2916_1458_unbounded_claim_scan",
        "passed": passed,
        "baseline_commit": BASELINE_COMMIT,
        "stale_root_claim_count": len(stale_root_findings),
        "stale_root_claims": stale_root_findings,
        "arithmetic_typo_hits": typo_hits,
        "manuscript_typo_lines": manuscript_typo_lines,
        "manuscript_unqualified_stale_lines": manuscript_stale_unqualified,
        "unqualified_2916_outside_root_docs": stale_2916_other,
        "2916_hit_categories": preserved_2916_files,
        "stale_root_files": stale_files_present,
        "typo_files": typo_files_present,
    }


# ---------------------------------------------------------------------------
# static check 4: historical refuted ledger preservation
# ---------------------------------------------------------------------------


def check_historical_ledger_preserved():
    root_claims = parse_tsv_text(baseline_show("claims.tsv"))
    lane_claims = parse_tsv_text(baseline_show("experiments/round19_gap/claims.tsv"))
    root_status = {row["id"]: row["status"] for row in root_claims}
    lane_status = {row["id"]: row["status"] for row in lane_claims}
    expected_refuted = ["R19GAP-07", "R19GAP-08", "R19GAP-09", "R19GAP-11"]
    corrected_ids = ["R19GAP-13", "R19GAP-14", "R19GAP-15", "R19GAP-16"]
    root_refuted = sorted(k for k, v in root_status.items()
                          if k.startswith("R19GAP-") and v == "refuted")
    lane_refuted = sorted(k for k, v in lane_status.items()
                          if k.startswith("R19GAP-") and v == "refuted")

    ledger_text = baseline_show("experiments/round19_gap/historical_ledger.md")
    ledger_checks = {
        "mentions_refuted_07_08_09_11":
            all(x in ledger_text for x in ["R19GAP-08", "R19GAP-07", "R19GAP-09/11"]),
        "mentions_witness_2048": "2048" in ledger_text and "0011" in ledger_text,
        "mentions_collision_bound": "R4c" in ledger_text or "collision" in ledger_text,
        "mentions_ratio_1024_729": "1024/729" in ledger_text,
        "mentions_distinct_only_variant": (
            "distinct-partitions-only" in ledger_text
            or "distinct-only" in ledger_text
        ),
        "mentions_corrected_claims_13_16": "R19GAP-13..16" in ledger_text,
    }
    header_overincludes_gap10 = "R19GAP-07/08/09/10/11" in ledger_text
    inconsistencies = []
    if header_overincludes_gap10:
        inconsistencies.append(
            "historical_ledger header includes R19GAP-10 among rows asserting G* 2916/Delta=1/unbounded; "
            "R19GAP-10 is status proved and asserts linear-vs-nonlinear messages, not the old G* gap"
        )
    if "2916 = 2·3^6" in ledger_text or "2916=2·3^6" in ledger_text:
        inconsistencies.append(
            "historical_ledger states 2916 = 2·3^6; 2·3^6 is 1458 and 2916 = 4·3^6"
        )
    if root_status.get("R19GAP-10") != "proved" or lane_status.get("R19GAP-10") != "proved":
        inconsistencies.append("R19GAP-10 is not status proved in root/lane claims")

    core_claims = parse_tsv_text(
        baseline_show("experiments/round19_core_audit/claims.tsv")
    )
    core_ids = {row["id"]: row["status"] for row in core_claims}
    core_results = json.loads(
        baseline_show("experiments/round19_core_audit/data/results.json")
    )
    core_verdicts = {v["id"]: v for v in core_results.get("verdict_ledger", [])}
    core_verdict_checks = {
        "R19GAP-07_refuted": core_verdicts.get("R19GAP-07", {}).get("verdict") == "refuted",
        "R19GAP-08_refuted": core_verdicts.get("R19GAP-08", {}).get("verdict") == "refuted",
        "R19GAP-09_refuted": core_verdicts.get("R19GAP-09", {}).get("verdict") == "refuted",
        "R19GAP-11_refuted": core_verdicts.get("R19GAP-11", {}).get("verdict") == "refuted",
        "R19GAP-10_not_refuted": core_verdicts.get("R19GAP-10", {}).get("verdict") != "refuted",
        "R19GAP-13_16_confirmed": all(
            core_verdicts.get(cid, {}).get("verdict") == "confirmed"
            for cid in corrected_ids
        ),
        "R19CAUD-07_present": "R19CAUD-07" in core_ids,
    }
    manuscript_notes = baseline_show("experiments/round19_manuscript_audit/notes.md")
    manuscript_addendum = "Baseline repair addendum" in manuscript_notes
    preserved_rows = {
        "R19GAP-07": {
            "root_status": root_status.get("R19GAP-07"),
            "lane_status": lane_status.get("R19GAP-07"),
            "historical_summary_present": "R19GAP-07 (historical)" in ledger_text,
        },
        "R19GAP-08": {
            "root_status": root_status.get("R19GAP-08"),
            "lane_status": lane_status.get("R19GAP-08"),
            "historical_summary_present": "R19GAP-08 (historical)" in ledger_text,
        },
        "R19GAP-09": {
            "root_status": root_status.get("R19GAP-09"),
            "lane_status": lane_status.get("R19GAP-09"),
            "historical_summary_present": "R19GAP-09/11 (historical)" in ledger_text,
        },
        "R19GAP-11": {
            "root_status": root_status.get("R19GAP-11"),
            "lane_status": lane_status.get("R19GAP-11"),
            "historical_summary_present": "R19GAP-09/11 (historical)" in ledger_text,
        },
    }
    preserved = bool(
        sorted(root_refuted) == sorted(expected_refuted)
        and sorted(lane_refuted) == sorted(expected_refuted)
        and all(ledger_checks.values())
        and all(
            core_verdict_checks[k]
            for k in ["R19GAP-07_refuted", "R19GAP-08_refuted",
                      "R19GAP-09_refuted", "R19GAP-11_refuted",
                      "R19GAP-10_not_refuted", "R19GAP-13_16_confirmed",
                      "R19CAUD-07_present"]
        )
        and manuscript_addendum
        and all(v["root_status"] == "refuted" and v["lane_status"] == "refuted"
                for v in preserved_rows.values())
    )
    return {
        "name": "historical_refuted_ledger_preservation",
        "passed": preserved,
        "root_refuted_ids": root_refuted,
        "lane_refuted_ids": lane_refuted,
        "expected_refuted_ids": expected_refuted,
        "corrected_ids": corrected_ids,
        "R19GAP_10_proved_not_refuted": (
            root_status.get("R19GAP-10") == "proved"
            and lane_status.get("R19GAP-10") == "proved"
            and core_verdict_checks["R19GAP-10_not_refuted"]
        ),
        "preserved_rows": preserved_rows,
        "ledger_checks": ledger_checks,
        "core_verdict_checks": core_verdict_checks,
        "manuscript_audit_addendum_present": bool(manuscript_addendum),
        "preserved_refuted_values": {
            "G_star_historical_product": 2916,
            "distinct_only_profile": [3, 3, 3, 3, 3, 3, 4],
            "R4_star_product": 1458,
            "historical_delta_bits": 1,
            "historical_product_rows": "2916^t versus 1458^t",
            "corrected_message_model_product": 2048,
            "corrected_profile": [2, 2, 2, 4, 4, 4, 4],
            "collision_bound_product": 2048,
        },
        "inconsistencies": inconsistencies,
        "remediation_status": (
            "historical refuted rows preserved; ledger header over-inclusion and arithmetic typo "
            "recorded as open baseline findings"
        ),
    }


# ---------------------------------------------------------------------------
# static check 5: Round-18 Proposition 6.1 / Theorem 6.2 repair audit
# ---------------------------------------------------------------------------


def _section_block(text, heading):
    lines = text.splitlines()
    start = None
    for idx, line in enumerate(lines):
        if line.strip() == heading:
            start = idx
            break
    if start is None:
        return None
    end = len(lines)
    for idx in range(start + 1, len(lines)):
        if lines[idx].startswith("### ") or lines[idx].startswith("## "):
            end = idx
            break
    return "\n".join(lines[start:end])


def check_round18_repair_audit():
    manuscript = baseline_show("manuscript_cellular_spacetime.md")
    prop61_block = _section_block(
        manuscript, "### 6.1 Radius-one word metric and composition defects"
    )
    thm62_block = _section_block(
        manuscript, "### 6.2 Unbounded subadditivity defects and disjoint layouts"
    )
    repair_presence = {
        "proposition_6_1_header":
            "**Proposition 6.1 (radius-one word metric and duality gap).**" in manuscript,
        "theorem_6_2_header":
            "**Theorem 6.2 (composition defects;" in manuscript,
        "theorem_6_3_header":
            "**Theorem 6.3 (repeated execution and Frobenius).**" in manuscript,
        "old_placeholder_absent": "P^jS^t=S^{t-j?}" not in manuscript,
        "proposition_6_1_proof_block_qed": (
            prop61_block is not None
            and "*Proof.*" in prop61_block
            and "QED" in prop61_block
        ),
        "theorem_6_2_proof_block_qed": (
            thm62_block is not None
            and thm62_block.count("*Proof.*") >= 2
            and thm62_block.count("QED") >= 2
        ),
        "commutation_statement_in_prop61_proof": (
            prop61_block is not None and "polynomials in `S`, hence commute" in prop61_block
        ),
        "commutation_statement_in_thm62_proof": (
            thm62_block is not None and "both are polynomials in `S`" in thm62_block
        ),
    }
    paper_results = json.loads(
        baseline_show(
            "experiments/round18_cellular_spacetime_paper_audit/data/results.json"
        )
    )
    remediation = paper_results.get("remediation_verification", {})
    expected_flags = [
        "D04_word_metric_placeholder_and_commutation_fixed",
        "D08_theorem_headers_and_certificate_wording",
        "all_remediated",
        "historical_discrepancy_register_preserved",
    ]
    flag_status = {key: bool(remediation.get(key)) for key in expected_flags}
    verdict_ledger_obj = paper_results.get("verdict_ledger", {})
    verdict_items = (
        verdict_ledger_obj.get("items", [])
        if isinstance(verdict_ledger_obj, dict)
        else verdict_ledger_obj
    )
    verdicts = {item["id"]: item for item in verdict_items}
    expected_verdict_targets = {
        "V19": "Section 6.1 radius-one word metric and duality word gap",
        "V20": "Theorem 6.2 composition defects and disjoint layouts",
        "V21": "Theorem 6.3 repeated execution and Frobenius",
    }
    actual_targets = {
        key: verdicts.get(key, {}).get("target")
        for key in ("V19", "V20", "V21")
    }
    stale_verdict_findings = []
    for key, expected in expected_verdict_targets.items():
        actual = actual_targets.get(key)
        if actual != expected:
            stale_verdict_findings.append({
                "id": key,
                "actual_target": actual,
                "expected_target": expected,
                "issue": "verdict target still uses pre-repair theorem/section numbering",
                "remediation_status": (
                    "open in round18_cellular_spacetime_paper_audit (sibling lane); "
                    "historical discrepancy register preserved intentionally"
                ),
            })
    v19_evidence = verdicts.get("V19", {}).get("evidence", "")
    if "must be fixed" in v19_evidence and flag_status["D04_word_metric_placeholder_and_commutation_fixed"]:
        stale_verdict_findings.append({
            "id": "V19",
            "actual_target": actual_targets.get("V19"),
            "expected_target": expected_verdict_targets["V19"],
            "issue": "V19 evidence says placeholder must be fixed while remediation_verification records D04 fixed",
            "remediation_status": "open in sibling paper-audit results; refresh evidence or mark historical",
        })

    numeric = core.round18_ca_audit()
    passed = bool(
        all(repair_presence.values())
        and all(flag_status.values())
        and numeric["passed"]
    )
    return {
        "name": "round18_prop61_thm62_repair_audit",
        "passed": passed,
        "repair_files": {
            "manuscript_cellular_spacetime.md": sha256_hex(
                baseline_bytes("manuscript_cellular_spacetime.md")
            ),
            "experiments/round18_cellular_spacetime_paper_audit/data/results.json": (
                sha256_hex(baseline_bytes(
                    "experiments/round18_cellular_spacetime_paper_audit/data/results.json"
                ))
            ),
        },
        "repair_presence": repair_presence,
        "remediation_verification_flags": flag_status,
        "paper_audit_verdict_targets_actual": actual_targets,
        "paper_audit_verdict_targets_expected": expected_verdict_targets,
        "stale_verdict_label_findings": stale_verdict_findings,
        "numeric_recomputation_passed": numeric["passed"],
        "numeric_summary": {
            "order_rows": numeric["n_order_rows"],
            "order_max_d": numeric["order_max_d"],
            "bfs_rows": len(numeric["bfs_rows"]),
            "weight7_rows": len(numeric["weight7_rows"]),
            "layout_rows": len(numeric["layout_rows"]),
        },
    }


# ---------------------------------------------------------------------------
# static check aggregation
# ---------------------------------------------------------------------------


def check_baseline_results_consistency():
    gap_results = json.loads(
        baseline_show("experiments/round19_gap/data/results.json")
    )
    gap_checks = {c.get("name"): c for c in gap_results.get("checks", [])}
    pg = gap_checks.get("pairwise_gap_table", {})
    base_rows = {(r["n"], r["m"]): r for r in pg.get("rows", [])}
    independent = core.independent_pairwise_table()
    mismatches = []
    for row in independent:
        key = (row["n"], row["m"])
        base = base_rows.get(key)
        if base is None:
            mismatches.append("missing baseline row %s" % (key,))
            continue
        expected_fields = {
            "realizable_product": row["realizable_product"],
            "realizable_class_profile": row["realizable_class_profile"],
            "r4_star_product": row["r4_star_qmin1_product"],
            "r4_star_nonconstant_product": row["r4_star_qmin2_product"],
            "collision_bound_product": row["collision_bound_product"],
            "combined_local_bound_product": row["combined_bound_product"],
        }
        for field, want in expected_fields.items():
            if base.get(field) != want:
                mismatches.append("%s field %s baseline=%r independent=%r" % (
                    key, field, base.get(field), want
                ))
        # baseline profiles may be one of the tied optima
        if base.get("r4_star_profile") != row["r4_star_qmin1_profile"]:
            if base.get("r4_star_product") == row["r4_star_qmin1_product"]:
                # profile tie is allowed; record if value profiles disagree completely
                pass
            else:
                mismatches.append("%s r4 profile/product mismatch" % (key,))
    canon = pg.get("canonical_gadget", {})
    canon_expected = {
        "realizable_product": 2048,
        "realizable_class_profile": [2, 2, 2, 4, 4, 4, 4],
        "distinct_only_variant_product": 2916,
        "distinct_only_variant_profile": [3, 3, 3, 3, 3, 3, 4],
        "r4_star_product": 1458,
        "r4_star_nonconstant_product": 1458,
        "collision_bound_product": 2048,
        "combined_bound_product": 2048,
        "gap_vs_r4_star_ratio": "1024/729",
        "delta_vs_combined_bits": 0,
    }
    for field, want in canon_expected.items():
        if canon.get(field) != want:
            mismatches.append("canonical_gadget %s baseline=%r want=%r" % (
                field, canon.get(field), want
            ))
    if len(base_rows) != 22:
        mismatches.append("baseline pairwise row count %d != 22" % len(base_rows))
    if pg.get("positive_gap_rows") != []:
        mismatches.append("baseline positive_gap_rows is not empty")
    if len(pg.get("positive_gap_vs_r4_star_only_rows", [])) != 12:
        mismatches.append("baseline positive_gap_vs_r4_star_only_rows count != 12")

    scal = gap_checks.get("scalable_family_and_additivity", {})
    if scal.get("gadget", {}).get("realizable_product") != 2048:
        mismatches.append("baseline scalable gadget realizable_product != 2048")
    if scal.get("additivity_bruteforce_check", {}).get("product_min_product") != 4:
        mismatches.append("baseline additivity brute force product_min_product != 4")
    if scal.get("additivity_bruteforce_check", {}).get("single_min_product") != 2:
        mismatches.append("baseline additivity brute force single_min_product != 2")

    core_results = json.loads(
        baseline_show("experiments/round19_core_audit/data/results.json")
    )
    core_checks = {c.get("name"): c for c in core_results.get("checks", [])}
    g = core_checks.get("check_gap_canonical_gadget_additivity_unbounded", {}).get("G_star", {})
    core_expected = {
        "min_realizable_product": 2048,
        "optimal_profile": [2, 2, 2, 4, 4, 4, 4],
        "r4_star_product_q1_to_4": 1458,
        "r4_star_product_q2_to_4": 1458,
        "collision_bound_product": 2048,
        "combined_bound_product": 2048,
        "gap_vs_r4_star_ratio": "1024/729",
        "collision_min_a": {"1": 6, "2": 2, "3": 1, "4": 0},
        "delta_vs_combined_bits": 0,
        "optimal_multiset_count": 1,
    }
    for field, want in core_expected.items():
        if g.get(field) != want:
            mismatches.append("core_audit G_star %s baseline=%r want=%r" % (
                field, g.get(field), want
            ))
    if g.get("multisets_of_7_from_15_scanned") != 116280:
        mismatches.append("core_audit G_star multiset scan count != 116280")
    if g.get("distinct_only_historical", {}).get("min_realizable_product") != 2916:
        mismatches.append("core_audit distinct_only historical != 2916")
    for row in core_checks.get(
        "check_gap_canonical_gadget_additivity_unbounded", {}
    ).get("product_rows", []):
        if row.get("gap_bits") != 0 or row.get("gap_ratio") != "1":
            mismatches.append("core_audit corrected product row mismatch")
    for row in core_checks.get(
        "check_gap_canonical_gadget_additivity_unbounded", {}
    ).get("historical_distinct_only_rows", []):
        if row.get("historical_gap_bits") != row.get("t"):
            mismatches.append("core_audit historical distinct row mismatch")

    return {
        "name": "baseline_repair_stored_results_consistency",
        "passed": len(mismatches) == 0,
        "baseline_pairwise_rows_checked": len(base_rows),
        "mismatch_count": len(mismatches),
        "mismatches": mismatches,
        "canonical_gadget_checked": canon_expected,
        "core_audit_G_star_checked": core_expected,
    }


def all_static_checks():
    return [
        check_baseline_snapshot(),
        check_compatibility_bug_scan(),
        check_stale_claims_scan(),
        check_historical_ledger_preserved(),
        check_round18_repair_audit(),
        check_baseline_results_consistency(),
    ]


# ---------------------------------------------------------------------------
# verdict ledger, discrepancy register, definitions and residual risks
# ---------------------------------------------------------------------------


def definitions_report():
    return {
        "baseline_snapshot": BASELINE_COMMIT,
        "read_policy": (
            "baseline artifacts read only via git show/git grep of the committed "
            "baseline commit as text/JSON/TSV; no sibling Python module imported; "
            "no root or sibling file edited"
        ),
        "message_semantics": (
            "finite deterministic message network on X=range(n); an edge message is a "
            "partition of X; local/output compatibility is meet refinement; repeated "
            "discrete partitions are self-orthogonal and allowed"
        ),
        "cost": (
            "exact integer product of class counts; exact log-product comparisons "
            "use integer powers; ceiling-bit convention reported separately"
        ),
    }


def startup_provenance():
    return {
        "external_web_search_required": False,
        "basis": (
            "internal exact audit of committed baseline commit 2fa96cc; no primary "
            "literature retrieval was needed for these algebraic/CA recomputations"
        ),
    }


def verdict_ledger():
    return [
        {
            "id": "R19GAP-07",
            "claim_status_at_baseline": "refuted",
            "subject": "historical pairwise-injective table (2916/1458 values)",
            "verdict": "refuted",
            "evidence": (
                "independent 116280-multiset search gives unique optimum 2048 profile "
                "(2,2,2,4,4,4,4); distinct-only 6435-subset search gives 2916 profile "
                "(3,3,3,3,3,3,4); old table values are not the standard message-model optima"
            ),
        },
        {
            "id": "R19GAP-08",
            "claim_status_at_baseline": "refuted",
            "subject": "historical G* minimum 2916 versus R4* 1458",
            "verdict": "refuted",
            "evidence": (
                "explicit witness rows 0011,0101,0110,0123,0123,0123,0123 have pairwise "
                "discrete meets and product 2048; R4*=1458; R4c=2048 and combined=2048"
            ),
        },
        {
            "id": "R19GAP-09",
            "claim_status_at_baseline": "refuted",
            "subject": "historical product additivity and unbounded Delta(tG*)=t",
            "verdict": "refuted",
            "evidence": (
                "product additivity brute force gives 4=2*2 and remains confirmed, but "
                "combined local bound 2048^t gives zero gap; historical distinct-only "
                "2916^t/1458^t=2^t is a labeled non-model variant"
            ),
        },
        {
            "id": "R19GAP-10",
            "claim_status_at_baseline": "proved",
            "subject": "linear versus nonlinear messages",
            "verdict": "qualified",
            "evidence": (
                "independent exact table confirms (6,5)=243 nonlinear product and "
                "F_2^2 three-subspace product 8; F_2^4 five-plane spread not separately "
                "rebuilt in this lane; no refutation"
            ),
        },
        {
            "id": "R19GAP-11",
            "claim_status_at_baseline": "refuted",
            "subject": "historical gap density 1/(2+6 log2 3) and regularization",
            "verdict": "refuted",
            "evidence": (
                "historical density applies only to distinct-only variant; combined "
                "R4*+R4c closes every declared row; naive joint AM-GM fraction exceeds "
                "2048^2 and is invalid across copies"
            ),
        },
        {
            "id": "R19GAP-13",
            "claim_status_at_baseline": "independently reproduced",
            "subject": "corrected repeated-discrete message semantics and 2048 witness",
            "verdict": "confirmed",
            "evidence": "independent witness, multiset enumeration (116280), and constants-allowed search reproduce 2048/profile",
        },
        {
            "id": "R19GAP-14",
            "claim_status_at_baseline": "proved",
            "subject": "integer collision bound R4c and R4* domains",
            "verdict": "confirmed",
            "evidence": "a=(6,2,1,0), sum<=6, 2^22 bound, R4*(qmin 1 and 2)=1458, combined=2048",
        },
        {
            "id": "R19GAP-15",
            "claim_status_at_baseline": "proved",
            "subject": "corrected pairwise exact table with constants",
            "verdict": "confirmed",
            "evidence": "all 22 declared rows independently solved by exact profile feasibility; combined=exact; 12 positive rows vs R4* alone",
        },
        {
            "id": "R19GAP-16",
            "claim_status_at_baseline": "proved",
            "subject": "composition/product correction and historical refutation ledger",
            "verdict": "confirmed",
            "evidence": "tiny product additivity 4=2*2; combined product rows gap 0; historical refuted rows preserved",
        },
        {
            "id": "R19CAUD-07",
            "claim_status_at_baseline": "independently reproduced",
            "subject": "Round-19 core audit corrected G* and collision-bound audit",
            "verdict": "confirmed",
            "evidence": "all primary numbers independently reproduced; arithmetic typo 2916=2*3^6 remains a recorded baseline finding",
        },
        {
            "id": "R19MANA-06",
            "claim_status_at_baseline": "proved",
            "subject": "Round-19 manuscript audit corrected organization-gap cross-check",
            "verdict": "confirmed",
            "evidence": "corrected values match independent table; manuscript carries arithmetic typo 2916=2·3^6 and token check encodes it",
        },
        {
            "id": "R18CSPA-D04-D08",
            "claim_status_at_baseline": "independently reproduced",
            "subject": "Round-18 Proposition 6.1 / Theorem 6.2 repair state",
            "verdict": "confirmed_with_stale_verdict_labels",
            "evidence": (
                "repair present in manuscript (Prop 6.1, Thm 6.2, Thm 6.3; proof/QED blocks; "
                "placeholder gone); order/BFS/composition/weight-7/layout numerics match; "
                "paper-audit verdict targets V19-V21 still use old numbering"
            ),
        },
    ]


def discrepancy_register():
    return [
        {
            "id": "D-01",
            "severity": "moderate",
            "finding": (
                "seven root documents still state the refuted baseline values/claims without "
                "qualification: README.md:107, GOAL_SPEC.md:285, STATUS.md:47, REFINEMENT.md:59, "
                "ASSUMPTIONS.md:174, COUNTEREXAMPLES.md:204, report_round19.md:15 "
                "(2916/1458, Delta=1 bit, Delta(tG*)=t/unbounded density)"
            ),
            "remediation": (
                "coordinator updates root documents to corrected 2048 profile (2,2,2,4,4,4,4), "
                "R4*=1458 diagnostic log2(1024/729), R4c/combined=2048, Delta_combined=0, and labels "
                "distinct-only 2916/1458 as historical variant"
            ),
            "status": (
                "open at baseline 2fa96cc; root files outside lane ownership; "
                "no root file edited by this lane"
            ),
        },
        {
            "id": "D-02",
            "severity": "moderate",
            "finding": (
                "arithmetic typo 2916=2·3^6 (2·3^6=1458; 2916=4·3^6) appears in "
                "manuscript_necessary_organization.md:432,466, historical_ledger.md:4, "
                "root/lane R19GAP-08 historical rows, and the root stale documents"
            ),
            "remediation": "replace 2·3^6 by 4·3^6 while preserving refuted historical status/values",
            "status": "open at baseline 2fa96cc; owned by manuscript/ledger/coordinator lanes",
        },
        {
            "id": "D-03",
            "severity": "low",
            "finding": (
                "historical_ledger.md header lists R19GAP-07/08/09/10/11 as asserting the old G* "
                "2916/Delta=1/unbounded claim, but R19GAP-10 is status proved (linear-vs-nonlinear) "
                "and none of its claim text asserts 2916 or the unbounded gap"
            ),
            "remediation": "narrow header to R19GAP-07/08/09/11; keep R19GAP-10 outside refuted ledger",
            "status": "open at baseline 2fa96cc; historical-ledger owner",
        },
        {
            "id": "D-04",
            "severity": "low",
            "finding": (
                "round19_manuscript_audit/sections.py:904 checks that the manuscript token "
                "'2·3^6' is present, thereby certifying the arithmetic typo"
            ),
            "remediation": "check '4·3^6' instead and regenerate the lane results/manifest hashes",
            "status": "open at baseline 2fa96cc; sibling lane/coordinator-owned",
        },
        {
            "id": "D-05",
            "severity": "low",
            "finding": (
                "round18_cellular_spacetime_paper_audit verdict ledger V20/V21 still target "
                "'Theorem 6.1 composition defects' and 'Theorem 6.2 repeated execution' after the "
                "repair renumbered them to Theorem 6.2/Theorem 6.3; V19 evidence still says the "
                "placeholder 'must be fixed' while remediation_verification records D04 fixed"
            ),
            "remediation": (
                "refresh current verdict target labels/evidence to Proposition 6.1 / Theorem 6.2 / "
                "Theorem 6.3; keep the historical discrepancy register intact"
            ),
            "status": "open at baseline 2fa96cc; sibling paper-audit lane-owned",
        },
        {
            "id": "D-06",
            "severity": "informational",
            "finding": (
                "experiments/round19_gap/core.py retains the unused irreflexive helper "
                "_orthogonality_graph and the simple-clique max_clique_size helper (irreflexive "
                "bitsets plus strict cand_low); max_clique_size(4)=7 is correct for distinct "
                "partitions and neither is used by the repaired product optimizer"
            ),
            "remediation": (
                "optional cleanup: remove or clearly label the dead irreflexive helper and "
                "document that max_clique_size is the distinct-partition simple graph invariant"
            ),
            "status": "informational/accepted at baseline 2fa96cc; no live optimum bug",
        },
        {
            "id": "D-07",
            "severity": "informational",
            "finding": (
                "R19GAP-10 F_2^4 five-plane linear spread and F_2^2 spread were not rebuilt in "
                "this lane (n=6,m=5=243 and the independent table were); recorded as qualified"
            ),
            "remediation": "optional independent linear-spread certificate in a future lane",
            "status": "open residual qualification; no refutation",
        },
    ]


def residual_risks():
    return [
        "This is an in-lane independent reimplementation, not an external third-party replication.",
        "Baseline files are read from git commit 2fa96cc rather than the live shared working tree; live uncommitted edits are intentionally ignored.",
        "Round-18 Proposition 6.1/Theorem 6.2 numeric checks are bounded (order n<=44, BFS n<=16, composition n<=16, weight-7 family n<=44, layout conflict n in {7,11,13,17}); analytic all-n claims are not re-proved here.",
        "The F_2^4 linear spread certificate in R19GAP-10 was not independently rebuilt; n=6,m=5=243 and F_2^2 n=4 rows were verified.",
        "Root-document stale claims and sibling-lane typos/labels remain open until their owners remediate them; this lane edits only its own paths.",
        "Finite exact certificates certify only declared finite instances; no asymptotic claim is made.",
    ]
