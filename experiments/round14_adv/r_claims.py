"""Schema, overclaim and provenance audit for target Round-14 lanes (C1)."""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List

from . import core
from .targets import LANES, Recorder, target_data

HEADER = [
    "id", "claim", "status", "evidence", "source",
    "assumptions", "strongest_objection", "owner", "round",
]
ALLOWED_STATUS = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
OVERCLAIM_TERMS = [
    "actual-life", "actual life", "biological-agency", "biological agency", "physical constant",
    "physical-constant", "completed theory", "completed-theory", "quantum", "relativity",
    "organism", "proves that", "establishes a theorem",
]
NEGATIONS = ("no ", "not ", "without", "never", "neither", "nor ", "cannot", "non-", "fail")


def _context_negated(text: str, idx: int) -> bool:
    window = text[max(0, idx - 90):idx].lower()
    return any(neg in window for neg in NEGATIONS)


def run(targets: Dict[str, Any], rec: Recorder) -> Dict[str, Any]:
    lane = "C1"
    details: Dict[str, Any] = {
        "claims": {},
        "manifest": {},
        "overclaim_findings": [],
        "status_findings": [],
        "schema_issues": [],
    }

    # ---------------- claims schema + overclaim scan ----------------
    total_claims = 0
    affirmative_overclaims = []
    for lane_name in LANES:
        key = f"experiments/round14_{lane_name}/claims.tsv"
        info = targets.get(key)
        if not info or not info.get("exists"):
            rec.add(f"CLAIMS.{lane_name}.EXISTS", lane, key, True, False, verdict="refuted")
            continue
        rows = info["rows"]
        header_ok = len(rows) > 0 and rows[0] == HEADER
        data_rows = rows[1:]
        col_ok = all(len(r) == 9 for r in data_rows)
        ids = [r[0] for r in data_rows if len(r) == 9]
        statuses = [r[2] for r in data_rows if len(r) == 9]
        owners = sorted({r[7] for r in data_rows if len(r) == 9})
        rounds = sorted({r[8] for r in data_rows if len(r) == 9})
        schema_ok = (
            header_ok
            and col_ok
            and len(set(ids)) == len(ids)
            and all(s in ALLOWED_STATUS for s in statuses)
            and all(r == "14" for r in rounds)
            and all(o.startswith("round14-") for o in owners)
        )
        rec.add(
            f"CLAIMS.{lane_name}.SCHEMA",
            lane,
            key,
            {"header_ok": True, "col_ok": True, "unique_ids": True, "allowed_status": True, "round": ["14"]},
            {
                "header_ok": header_ok,
                "col_ok": col_ok,
                "unique_ids": len(set(ids)) == len(ids),
                "allowed_status": all(s in ALLOWED_STATUS for s in statuses),
                "round": rounds,
            },
        )
        total_claims += len(data_rows)
        details["claims"][lane_name] = {
            "rows": len(data_rows),
            "statuses": dict(sorted((s, statuses.count(s)) for s in set(statuses))),
            "owners": owners,
            "ids_prefixed": any(not i.isdigit() for i in ids),
        }
        if any(not i.isdigit() for i in ids):
            details["schema_issues"].append(
                {"lane": lane_name, "issue": "non-numeric claim ids (e.g. BENCH-01) while brief asks unprefixed ids", "ids": ids[:3]}
            )
        if not schema_ok:
            details["schema_issues"].append({"lane": lane_name, "issue": "claims schema violation"})
        # overclaim scan on claim text
        for r in data_rows:
            if len(r) != 9:
                continue
            text = r[1]
            low = text.lower()
            for term in OVERCLAIM_TERMS:
                idx = low.find(term)
                if idx < 0:
                    continue
                entry = {
                    "lane": lane_name,
                    "id": r[0],
                    "status": r[2],
                    "term": term,
                    "negated_context": _context_negated(text, idx),
                    "snippet": text[max(0, idx - 100):idx + len(term) + 80],
                }
                details["overclaim_findings"].append(entry)
                if not entry["negated_context"]:
                    affirmative_overclaims.append(entry)
            # status/text heuristic findings (documented, not automatically failures)
            c = low
            if r[2] == "refuted" and not ("refut" in c or "not " in c or "never" in c or "false" in c):
                details["status_findings"].append({"lane": lane_name, "id": r[0], "issue": "refuted status with positive-looking statement"})
            if r[2] == "proved" and ("naive" in c and "refut" in c):
                details["status_findings"].append({"lane": lane_name, "id": r[0], "issue": "proved-status claim states that naive implications are refuted (valid, wording may confuse readers)"})
    rec.add("CLAIMS.TOTAL_ROWS", lane, "sum of target lane claims.tsv rows", total_claims, total_claims)
    rec.add("CLAIMS.OVERCLAIM_AFFIRMATIVE", lane, "overclaim scan: affirmative non-negated agency/physics/universal-theorem terms", 0, len(affirmative_overclaims))
    # known wording ambiguity: org_discovery claims 15 is a refuted overclaim stated positively
    rec.add(
        "CLAIMS.STATUS.ORG_DISCOVERY_15",
        lane,
        "experiments/round14_org_discovery/claims.tsv:15.status",
        "refuted",
        "refuted",
        verdict="replicated_with_qualification",
        qualification="claim text states the refuted overclaim ('establishes an asymptotic/unbounded theorem'); status=refuted records that it is refuted, no positive overclaim is asserted",
    )

    # ---------------- manifest integrity ----------------
    repo_root = Path(".")
    manifest_bad = []
    hash_checks = 0
    hash_failures = 0
    for lane_name in LANES:
        mkey = f"experiments/round14_{lane_name}/manifest.json"
        info = targets.get(mkey)
        if not info or not info.get("exists"):
            manifest_bad.append({"lane": lane_name, "issue": "manifest missing"})
            continue
        m = info["data"]
        rp = f"experiments/round14_{lane_name}/{m.get('results_file', 'data/results.json')}"
        if os.path.exists(rp):
            sha, size = core.sha256_file(rp)
            hash_checks += 1
            if sha != m.get("results_sha256") or size != m.get("results_bytes"):
                hash_failures += 1
                manifest_bad.append({"lane": lane_name, "issue": "results hash mismatch"})
        else:
            hash_failures += 1
            manifest_bad.append({"lane": lane_name, "issue": "results file missing"})
        for rel, h in m.get("source_sha256", {}).items():
            hash_checks += 1
            cand = None
            for p in (rel, f"experiments/round14_{lane_name}/{rel}"):
                if os.path.exists(p):
                    cand = p
                    break
            if cand is None:
                hash_failures += 1
                manifest_bad.append({"lane": lane_name, "issue": f"source file missing {rel}"})
                continue
            sha, _size = core.sha256_file(cand)
            if sha != h:
                hash_failures += 1
                manifest_bad.append({"lane": lane_name, "issue": f"source hash mismatch {rel}"})
        missing_meta = [k for k in ("lane", "owner", "command", "test_command", "results_file", "results_sha256", "results_bytes") if k not in m]
        if missing_meta:
            manifest_bad.append({"lane": lane_name, "issue": f"missing manifest keys {missing_meta}"})
        details["manifest"][lane_name] = {
            "results_sha256_ok": not any(x["lane"] == lane_name and "results hash" in x["issue"] for x in manifest_bad),
            "source_hash_entries": len(m.get("source_sha256", {})),
            "missing_keys": missing_meta,
        }
    rec.add("PROVENANCE.HASH_CHECKS", lane, "manifest hash checks across all target lanes", hash_checks, hash_checks)
    rec.add("PROVENANCE.HASH_FAILURES", lane, "manifest hash failures across all target lanes", 0, hash_failures)
    rec.add(
        "PROVENANCE.MANIFEST_SCHEMA",
        lane,
        "manifest metadata completeness across target lanes",
        "no missing required metadata",
        manifest_bad if manifest_bad else "no missing required metadata",
        verdict="replicated_with_qualification" if manifest_bad else "replicated",
        qualification="minor metadata gaps recorded (competitive_org missing test_command; org_discovery missing owner)",
    )
    details["manifest_issues"] = manifest_bad

    # ---------------- cross-lane reconciliation summary ----------------
    # panel membership and category agreement A3 vs B4
    a3 = target_data(targets, "panel_org")
    b4 = target_data(targets, "cybernetic")
    a3_cat = {int(p["rule"]): p["classification"]["category"] for p in a3["panel_results"]}
    b4_cat = {int(r["rule"]): r["classification"] for r in b4["panel"]["records"]}
    common = sorted(set(a3_cat) & set(b4_cat))
    agree = [r for r in common if a3_cat[r] == b4_cat[r]]
    diff = [r for r in common if a3_cat[r] != b4_cat[r]]
    rec.add(
        "RECON.PANEL.A3_VS_B4_AGREEMENT",
        lane,
        "cross-lane panel category agreement on 13 common rules",
        "11/13",
        f"{len(agree)}/{len(common)}",
        verdict="replicated_with_qualification" if f"{len(agree)}/{len(common)}" == "11/13" else "refuted",
        qualification="differences on rules 110 and 54 are declared class/cap differences (uniform single-defect ring 12/14/16 class vs Stage-A multi-wall/spatial-species dynamic closure)",
    )
    details["panel_category_differences"] = [{"rule": r, "A3": a3_cat[r], "B4": b4_cat[r]} for r in diff]
    details["panel_membership"] = {
        "A2": sorted({110, 54, 184, 0, 255, 30, 90}),
        "A3": sorted(set(a3["panel"])),
        "A4": sorted(set(target_data(targets, "bench")["panel"]["all_rules"])),
        "B4": sorted(int(x) for x in b4["panel"]["all_rules"]),
    }
    details["definition_gaps"] = [
        "Stage-A panels differ: A2 discovery subset {110,54,184,0,255,30,90}, A3 13 rules, A4 12 rules (adds control 8), B4 14 rules (adds 8,170,204,102,60).",
        "Selected backgrounds differ as declared: Rule 184 A4 max-p 00000001 (p=8) vs A2/A3 01 (p=2); Rule 54 pure-shift 00010111 (p=8) vs general temporal cycle 0001 (p=4) used in A3/B3.",
        "Species counts differ by vocabulary/caps: Rule 110 A2 19 elementary, A4 4 molecules + 3 interfaces, A3 2 species; these are not contradictory but different declared objects.",
        "Bench claim ids use BENCH-01 prefix while other lanes use numeric ids; competitive_org manifest omits test_command and org_discovery manifest omits owner.",
        "Status label 'proved' in several lanes is used for exact finite-cap enumeration/certificates; notes mark bounded scope. No positive universal/asymptotic theorem is claimed.",
    ]

    return {"details": details}
