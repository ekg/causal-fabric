"""Section assembly for the Round-18 reconciliation audit lane.

Builds the check ledger, the discrepancy register, correction
recommendations and the record of the live status of the prior
``round18_manuscript_audit`` findings (D01-D17).  Everything is recomputed
from committed text/JSON/TSV files on every run.
"""

from __future__ import annotations

import re

from . import core

STARTUP = {
    "web_search_response_ids": ["my0zbml9vv8ug8"],
    "fetch_content_response_ids": ["my0zbpje1snznp", "my0zd8wtr1k4ap"],
    "queries": [
        "arXiv 2307.07970 abstract omega <= 2.371552 (SODA 2024)",
        "arXiv 2404.16349 improvement from omega < 2.371552",
        "arXiv:2002.09472v3 geometric rank / border subrank of matrix multiplication",
    ],
    "primary_checks": [
        {
            "source": "arXiv:2307.07970v2",
            "url": "https://arxiv.org/abs/2307.07970",
            "submitted": "v2 Sat, 4 Nov 2023",
            "metadata": "SODA 2024, DOI 10.1137/1.9781611977912.134",
            "quote": "the new bound on omega is omega <= 2.371552 (improved from omega <= 2.371866)",
            "used_for": (
                "confirms manuscript ref 12 / R18MM-06 / R18MMA-10 omega certificate "
                "and contradicts round18_manuscript_audit D09 sub-item attributing "
                "omega < 2.371552 to arXiv:2404.16349"
            ),
        },
        {
            "source": "arXiv:2404.16349",
            "url": "https://arxiv.org/abs/2404.16349",
            "metadata": "Alman, Duan, Vassilevska Williams, Xu, Xu, Zhou; SODA 2025, DOI 10.1137/1.9781611978322.63",
            "quote": "improved from the previous bound of omega < 2.371552",
            "used_for": "shows 2404.16349 improves further from 2.371552",
        },
        {
            "source": "arXiv:2002.09472v3",
            "url": "https://arxiv.org/abs/2002.09472",
            "submitted": "v3 Wed, 26 Apr 2023",
            "metadata": "Discrete Analysis 2023:1, DOI 10.19086/da.73322; LIPIcs CCC 2020 Art. 35",
            "quote": (
                "we use geometric rank to prove a tight upper bound on the "
                "(border) subrank of the matrix multiplication tensors, matching "
                "Strassen's well-known lower bound from 1987"
            ),
            "used_for": (
                "confirms manuscript ref 5 metadata (S. Kopparty, G. Moshkovitz, "
                "J. Zuiddam) and the Q(M_2)<=Qbar(M_2)=GR(M_2)=3 bound"
            ),
        },
    ],
}

RECOMMENDATIONS = {
    "stale_snapshot_counts": (
        "recompute the snapshot from the committed tree (lanes, claims, status "
        "vector, test files and static test count, manifest hash entries with "
        "the counting rule stated) in GOAL_SPEC G14 / STATUS Round-18 / README "
        "Round-18 / report section 4 in the same commit as the next integration"
    ),
    "stale_mathematical_claim": (
        "replace the stale bound/status by the current unconditional result "
        "(R18CN6-03/04 crossing-cut Sylvester bound Q(T_trivial^x2)<=11<13, "
        "Q(T_trivial^x3)<=45<46; open ranges T_trivial n=4..8, T_pauli n>=6; "
        "Q(M_5) in [12,14]; determinant GL invariants R18AR-06/08) and list the "
        "historical bounds explicitly as superseded"
    ),
    "broken_reference": (
        "delete the non-existent wave-7 lane names or replace them with the "
        "lanes that actually exist under experiments/round18_*"
    ),
    "stale_pointer": (
        "update the integration pointer (manuscript header) to the current base "
        f"{core.BASE_COMMIT} plus this audit lane, and the STATUS header to the "
        "active goal my0rmxio-n1hkoc"
    ),
    "wrong_count": "correct the count to the lane claims.tsv / manifest value",
    "claims_status_mapping": (
        "either use a canonical lane status (e.g. 'proved' with the refuted "
        "conjecture in the claim text) or extend tools/build_claims.canonical_status "
        "so 'proved_conditional_*' / 'proved_and_open_status' keep their "
        "conditionality and no proved theorem is mapped to 'refuted'"
    ),
    "documentation_omission": (
        "add the wave-4..7 result and/or lane names to the document so each doc "
        "names the lanes it relies on"
    ),
    "superseded_claim_without_marker": (
        "append an explicit supersession pointer inside the claim row (e.g. "
        "'superseded by R17TCSF-06' / 'superseded by R18Q2P-01')"
    ),
    "residual_lane_artifact": (
        "regenerate or patch the lane artifact so labels/field names match the "
        "corrected statement (text-only patch if the lane runner is not re-run)"
    ),
    "id_convention": (
        "prefix the lane-local claim ids (e.g. R18XXX-01) so lane ledgers are "
        "self-identifying"
    ),
    "manifest_integrity": (
        "re-run the affected lane runner (python3 -m experiments.<lane>.run_all) "
        "so its manifest self-hashes match the remediated claims/notes"
    ),
    "manifest_schema": (
        "add check_count / failed_checks / per-check entries for uniform "
        "verifiability, and record the counting rule for hash snapshots"
    ),
    "primary_source_metadata": (
        "correct the secondary attribution against the fetched primary abstract "
        "and keep the fetched version/DOI/quote in the lane provenance block"
    ),
    "registration": (
        "coordinator action: register the auditor lane prefix and runner line in "
        "tools/build_claims.py and tools/reproduce.sh on landing"
    ),
    "audit_ledger_mismatch": (
        "reconcile the report section 2 / manuscript Appendix B.5 audit-ledger row "
        "with the lane manifest check_count and results.json verdict_counts / summary "
        "flags (add the missing audit and heterodox rows, and report the "
        "round18_manuscript_audit row as 14/17 with the three snapshot-dependent "
        "failed checks or as 17/17-at-base)"
    ),
}


def _mk_check(name: str, kind: str, ok: bool, detail: str, metrics: dict | None = None) -> dict:
    out = {"name": name, "kind": kind, "ok": bool(ok), "detail": detail}
    if metrics is not None:
        out["metrics"] = metrics
    return out


# --------------------------------------------------------------------------
# block builders
# --------------------------------------------------------------------------

def block_exact_arithmetic() -> dict:
    thresholds = core.threshold_table()
    mm = core.mm_windows()
    omega = core.omega_certificate()
    r150 = core.rule150_family()
    b4 = core.manuscript_b4_table_check()
    layout = core.layout_radius_family()
    eca = core.eca_rule_labels()
    ms_thr = core.manuscript_threshold_table_check()
    ms_mm = core.manuscript_mm_table_check()
    return {
        "threshold_table": thresholds,
        "manuscript_threshold_table_check": ms_thr,
        "mm_windows": mm,
        "manuscript_mm_table_check": ms_mm,
        "omega_certificate": omega,
        "rule150_family": {
            "n_checked": r150["n_checked"],
            "failures": r150["failures"],
            "appendix_b4_rows": r150["appendix_b4_rows"],
            "rows": r150["rows"],
        },
        "manuscript_b4_table_check": b4,
        "layout_radius_family": layout,
        "eca_rule_labels": eca,
    }


def block_ledgers() -> dict:
    ledger = core.claims_ledger_audit()
    return {
        "claims_ledger": {k: v for k, v in ledger.items() if k != "status_mapping_rows"},
        "status_mapping_row_count": len(ledger["status_mapping_rows"]),
        "status_vector": core.claims_status_vector(),
        "manifest_integrity": core.manifest_integrity_audit(),
        "tools_registration": {
            k: v
            for k, v in core.tools_registration_audit().items()
            if k != "lanes"
        },
        "snapshot_counts": core.snapshot_counts(),
    }


def block_documents() -> dict:
    return {
        "manuscript_structure": core.manuscript_structure_audit(),
        "audit_ledger_consistency": core.audit_ledger_consistency(),
        "results_flag_audit": core.all_results_flag_audit(),
        "doc_lane_coverage": core.doc_lane_coverage(),
        "doc_topic_coverage": core.doc_topic_coverage(),
    }


def prior_findings_status() -> list[dict]:
    """Live status of the 17 discrepancies recorded by round18_manuscript_audit."""
    ms = core.read_text("manuscript_round18.md")
    gm_notes = core.read_text("experiments/round18_geometry_monotones/notes.md")
    cab_notes = core.read_text("experiments/round18_ca_bridge/notes.md")
    cab_res = core.read_text("experiments/round18_ca_bridge/data/results.json")
    cc_res = core.read_text("experiments/round18_coherent_construction/data/results.json")
    gs = core.read_text("GOAL_SPEC.md")
    rep = core.read_text("report_round18.md")
    refs = ms[ms.index("## References"): ms.index("## Appendix A")]
    integ = core.manifest_integrity_audit()
    bare = [
        lane
        for lane in core.round18_lane_dirs()
        if core.load_tsv(f"experiments/{lane}/claims.tsv")[0]["id"].startswith("0")
    ]
    out = []

    def add(did, was, status, evidence):
        out.append({"id": did, "prior_severity": was, "current_status": status, "evidence": evidence})

    add(
        "D01",
        "medium",
        "fixed (correction banner)" if "_gf4_mul" in gm_notes or "GF(4)" in gm_notes else "open",
        "geometry_monotones/notes.md carries the corrected GF(4) OA block (profile "
        "[4,16,16,4,16,4,4], PT16, Mat_4); corrects the pre-audit prose",
    )
    add(
        "D02",
        "medium",
        "partially fixed" if "P_102 = I + S^{-1}" in cab_notes else "fixed",
        "ca_bridge notes section 7.3/claims R18CAB-08 are corrected (permutation-shift "
        "subclass), but notes section 7.2 still states P_102 = I + S^{-1}, which is "
        "ECA rule 60 under the declared ring convention",
    )
    add(
        "D03",
        "low",
        "fixed" if "NOT PROMOTED" in cc_res else "open",
        "coherent_construction results finite_bound_theorem records "
        "'NOT PROMOTED (conditional only on open Theorem 2)'",
    )
    m = re.search(r"`round18_wave2_audit` \((\d+)\)", gs)
    add(
        "D04",
        "low",
        "open" if m and m.group(1) != "15" else "fixed",
        f"GOAL_SPEC G14 still lists round18_wave2_audit with {m.group(1) if m else '?'} claims (actual 15)",
    )
    add(
        "D05",
        "low",
        "open",
        "snapshot test counts are still bare numbers (3,491 tests / 282 files) and the "
        "counting rule is not stated; static 'def test_' count now "
        f"{core.snapshot_counts()['static_test_functions']} across "
        f"{core.snapshot_counts()['test_files']} files",
    )
    add(
        "D06",
        "low",
        "open",
        "hash snapshot counting rule still implicit; current R18 manifest hash entries: "
        + str({k: v["entries"] for k, v in integ["hash_groups"].items()}),
    )
    add(
        "D07",
        "informational",
        "expected drift (documented)",
        f"{len(integ['hash_groups']['audited_target_sha256']['mismatch'])} of "
        f"{integ['hash_groups']['audited_target_sha256']['entries']} audited_target_sha256 "
        "entries differ from post-remediation targets; snapshot hashes are pinned to the "
        "audited head commit recorded in each audit manifest",
    )
    add(
        "D08",
        "medium",
        "fixed" if "1809.08185" in refs else "open",
        "CLVW20 (arXiv:1809.08185v2, DOI 10.21468/SciPostPhys.9.3.042) now appears as reference 14",
    )
    add(
        "D09",
        "low",
        "partially fixed" if "M. van den Berg, M. Christandl" in refs else "fixed",
        "refs 5/18/21 metadata corrected (S. Kopparty; Hernandez Serrano; Piroli-Cirac), "
        "but ref 25 still lists M. Christandl as an author of arXiv:2503.22633v1 "
        "(the lane's own D09 text gives van den Berg, Lysikov, Nieuwboer, Walter, Zuiddam)",
    )
    add(
        "D10",
        "low",
        "fixed" if "hexagonmath.org" in refs else "open",
        "hexagon note cited with the resolvable hexagonmath.org URLs and the unrefereed/AI caveat",
    )
    thm52 = "Theorem 5.2" in ms and "Theorem 5.3" in ms
    add(
        "D11",
        "low",
        "open" if thm52 else "open",
        "Theorems 5.2 and 5.3 still have no explicit 'Proof.' block / QED marker "
        "(QED occurrences in manuscript: " + str(len(re.findall("QED", ms))) + ")",
    )
    tail = ms[ms.index("*The exact response ids"): ms.index("## Appendix A")]
    add(
        "D12",
        "low",
        "fixed" if tail.strip().rstrip().endswith("*") else "open",
        "the closing italic block of the References section is terminated",
    )
    add(
        "D13",
        "low",
        "partially fixed",
        "manuscript section 5.3 now states the unnormalized Gram trace 6 alongside the "
        "charpolys while section 6.1 uses normalized 2^-lambda spectra; no single "
        "normalization statement in section 1",
    )
    add(
        "D14",
        "low",
        "open" if "Target claims/entries" in rep else "fixed",
        "report section 2 column is still labelled 'Target claims/entries' although the "
        "q2_audit/ca_bridge_audit rows count audited target components",
    )
    add(
        "D15",
        "informational",
        f"open ({len(bare)} lanes)" if bare else "fixed",
        "lanes with bare numeric claim ids: " + ", ".join(bare),
    )
    add(
        "D16",
        "informational",
        "open" if integ["lanes_without_check_count"] else "fixed",
        "manifests without check_count: " + ", ".join(integ["lanes_without_check_count"]),
    )
    reg = core.tools_registration_audit()
    add(
        "D17",
        "informational",
        "fixed" if any(
            r["lane"] == "round18_manuscript_audit" and r["in_id_prefix_map"] and r["in_reproduce_sh"]
            for r in reg["lanes"]
        ) else "open",
        "round18_manuscript_audit (R18MANA-) is registered in tools/build_claims.py and "
        "tools/reproduce.sh",
    )
    return out


def build_register() -> list[dict]:
    """Assemble the discrepancy register from live scans."""
    findings: list[dict] = []
    findings.extend(core.doc_stale_scan()["findings"])
    findings.extend(core.status_mapping_findings())
    findings.extend(core.doc_lane_coverage_findings())
    findings.extend(core.doc_topic_findings())
    findings.extend(core.superseded_claim_scan()["findings"])

    # manifest-level findings
    integ = core.manifest_integrity_audit()
    owned = integ["hash_groups"]["owned_source_sha256"]
    if owned["mismatch"]:
        lanes = sorted({m.split(":")[0] for m in owned["mismatch"]})
        findings.append(
            {
                "key": "manifest_owned_source_hash_stale",
                "severity": "medium",
                "category": "manifest_integrity",
                "location": ", ".join(owned["mismatch"]),
                "observation": (
                    f"{len(owned['mismatch'])} owned_source_sha256 entries in "
                    f"{len(lanes)} lane manifests ({', '.join(lanes)}) no longer match "
                    "the committed claims.tsv/notes.md: the lanes were remediated after "
                    "their manifests were generated, and tools/verify_manifests.py does "
                    "not verify the owned_source_sha256 / audited_target_sha256 / "
                    "cited_text_sha256 / primary_source_quote_sha256 groups"
                ),
            }
        )
    aud = integ["hash_groups"]["audited_target_sha256"]
    if aud["mismatch"]:
        findings.append(
            {
                "key": "manifest_audited_target_snapshot_drift",
                "severity": "informational",
                "category": "manifest_integrity",
                "location": f"{len(aud['mismatch'])} entries across audit-lane manifests",
                "observation": (
                    f"{len(aud['mismatch'])} of {aud['entries']} audited_target_sha256 "
                    "entries differ from the committed targets: expected post-remediation "
                    "snapshot drift (each audit manifest pins the audited head commit); "
                    "not a live contradiction but the hashes are not re-verifiable"
                ),
            }
        )
    cited = integ["hash_groups"]["cited_text_sha256"]
    if cited["mismatch"]:
        findings.append(
            {
                "key": "manifest_cited_text_snapshot_drift",
                "severity": "informational",
                "category": "manifest_integrity",
                "location": ", ".join(cited["mismatch"]),
                "observation": (
                    "cited_text_sha256 snapshot for a sibling notes file changed after "
                    "that lane ran (expected drift)"
                ),
            }
        )
    quote = integ["hash_groups"]["primary_source_quote_sha256"]
    if quote["non_path_keyed"]:
        findings.append(
            {
                "key": "manifest_quote_hashes_not_path_keyed",
                "severity": "informational",
                "category": "manifest_schema",
                "location": "audit-lane manifests (primary_source_quote_sha256)",
                "observation": (
                    f"{quote['non_path_keyed']} primary_source_quote_sha256 entries are "
                    "content hashes of quoted primary-source strings rather than worktree "
                    "paths, so they cannot be re-verified from the repository alone"
                ),
            }
        )
    if integ["lanes_without_check_count"]:
        findings.append(
            {
                "key": "manifest_missing_check_count",
                "severity": "informational",
                "category": "manifest_schema",
                "location": ", ".join(
                    f"experiments/{l}/manifest.json" for l in integ["lanes_without_check_count"]
                ),
                "observation": (
                    "manifests without check_count/failed_checks: "
                    + ", ".join(integ["lanes_without_check_count"])
                    + f"; {len(integ['lanes_with_repo_relative_results_file'])} of "
                    f"{integ['lane_count']} manifests store a repo-relative results_file "
                    "path and the rest a lane-relative one (two conventions)"
                ),
            }
        )

    # registration of the auditor itself
    reg = core.tools_registration_audit()
    if reg["audit_lane_row"] is None or not (
        reg["audit_lane_row"]["in_id_prefix_map"] and reg["audit_lane_row"]["in_reproduce_sh"]
    ):
        findings.append(
            {
                "key": "auditor_lane_not_registered",
                "severity": "informational",
                "category": "registration",
                "location": "tools/build_claims.py (ID_PREFIX, LEDGERS), tools/reproduce.sh",
                "observation": (
                    "round18_reconciliation_audit (prefix R18RECA-) is not registered in "
                    "the tools scripts: registration is a coordinator action outside this "
                    "lane's ownership; until then the lane is not part of claims.tsv"
                ),
            }
        )
    if reg["unregistered_other_lanes"]:
        findings.append(
            {
                "key": "other_lane_not_registered",
                "severity": "medium",
                "category": "registration",
                "location": ", ".join(reg["unregistered_other_lanes"]),
                "observation": (
                    "committed Round-18 lanes missing from the tools registration: "
                    + ", ".join(reg["unregistered_other_lanes"])
                ),
            }
        )

    # audit-ledger consistency (report / Appendix B.5)
    alc = core.audit_ledger_consistency()
    for issue in alc["issues"]:
        findings.append(
            {
                "key": issue["key"],
                "severity": "low",
                "category": "audit_ledger_mismatch",
                "location": f"report_round18.md section 2 ({issue['lane']})",
                "observation": issue["problem"],
            }
        )
    if alc["audit_lanes_missing_from_report"]:
        findings.append(
            {
                "key": "report_audit_ledger_missing_rows",
                "severity": "low",
                "category": "audit_ledger_mismatch",
                "location": "report_round18.md section 2",
                "observation": (
                    "audit/heterodox lanes absent from the report audit ledger: "
                    + ", ".join(alc["audit_lanes_missing_from_report"])
                ),
            }
        )
    for issue in alc["appendix_b5_issues"]:
        findings.append(
            {
                "key": issue["key"],
                "severity": "medium",
                "category": "audit_ledger_mismatch",
                "location": "manuscript_round18.md Appendix B.5",
                "observation": issue["problem"],
            }
        )

    # manuscript bibliography residual
    msa = core.manuscript_structure_audit()
    if msa["ref25_christandl_attribution_present"]:
        findings.append(
            {
                "key": "manuscript_ref25_author_misattribution",
                "severity": "low",
                "category": "primary_source_metadata",
                "location": "manuscript_round18.md reference 25",
                "observation": (
                    "reference 25 lists 'M. van den Berg, M. Christandl, V. Lysikov et "
                    "al.' for arXiv:2503.22633v1; round18_manuscript_audit D09 records "
                    "the author list as M. van den Berg, V. Lysikov, H. Nieuwboer, "
                    "M. Walter, J. Zuiddam (Christandl is not an author)"
                ),
            }
        )
    if msa["unresolved_clusters"]:
        findings.append(
            {
                "key": "manuscript_unresolved_citation_clusters",
                "severity": "medium",
                "category": "broken_reference",
                "location": "manuscript_round18.md",
                "observation": "body citations without a reference entry: "
                + ", ".join(msa["unresolved_clusters"]),
            }
        )
    if msa["malformed_doi"] or msa["malformed_arxiv"] or msa["placeholder_tokens"]:
        findings.append(
            {
                "key": "manuscript_bibliography_format",
                "severity": "medium",
                "category": "broken_reference",
                "location": "manuscript_round18.md References",
                "observation": (
                    f"malformed DOI {msa['malformed_doi']}, malformed arXiv "
                    f"{msa['malformed_arxiv']}, placeholder tokens "
                    f"{msa['placeholder_tokens']}"
                ),
            }
        )

    # primary-source metadata conflict between lanes
    findings.append(
        {
            "key": "omega_attribution_conflict_between_lanes",
            "severity": "low",
            "category": "primary_source_metadata",
            "location": (
                "experiments/round18_manuscript_audit/data/results.json (D09) vs "
                "experiments/round18_mm_connection|mm_audit and manuscript ref 12"
            ),
            "observation": (
                "round18_manuscript_audit D09 states the 2024 improvement giving "
                "omega < 2.371552 is arXiv:2404.16349; primary fetch of "
                "arXiv:2307.07970v2 (4 Nov 2023, SODA 2024) gives omega <= 2.371552 "
                "(improved from 2.371866), and arXiv:2404.16349 improves further from "
                "2.371552. The manuscript ref 12 / mm_connection / mm_audit attribution "
                "is correct; the audit lane's sub-item is wrong"
            ),
        }
    )

    # dedupe by key, assign IDs deterministically
    seen: dict[str, dict] = {}
    for f in findings:
        if f["key"] in seen:
            continue
        seen[f["key"]] = f
    ordered = sorted(seen.values(), key=lambda x: (x["category"], x["key"]))
    register = []
    for i, f in enumerate(ordered, 1):
        register.append(
            {
                "id": f"D{i:02d}",
                "key": f["key"],
                "severity": f.get("severity", "informational"),
                "category": f["category"],
                "location": f["location"],
                "observation": f["observation"],
                "recommendation": RECOMMENDATIONS.get(f["category"], "review"),
            }
        )
    return register


def register_summary(register: list[dict]) -> dict:
    by_sev: dict[str, int] = {}
    by_cat: dict[str, int] = {}
    for entry in register:
        by_sev[entry["severity"]] = by_sev.get(entry["severity"], 0) + 1
        by_cat[entry["category"]] = by_cat.get(entry["category"], 0) + 1
    return {
        "total": len(register),
        "by_severity": dict(sorted(by_sev.items())),
        "by_category": dict(sorted(by_cat.items())),
    }


# --------------------------------------------------------------------------
# top level
# --------------------------------------------------------------------------

def build_all() -> dict:
    exact = block_exact_arithmetic()
    ledgers = block_ledgers()
    documents = block_documents()
    register = build_register()
    prior = prior_findings_status()
    hygiene = core.arithmetic_hygiene()

    checks = [
        _mk_check(
            "arithmetic_hygiene",
            "invariant",
            hygiene["ok"],
            "no floats/RNG/clock/banned imports in owned modules; text-only reads",
            {"owned_modules": hygiene["owned_modules"], "floats": hygiene["float_literals"]},
        ),
        _mk_check(
            "claims_ledger_integrity",
            "invariant",
            ledgers["claims_ledger"]["ok"],
            "root claims.tsv matches every lane claims.tsv row (text/evidence/owner/round); "
            "no duplicate ids; every R18 root row traced to a lane",
            {
                "total_claims": ledgers["claims_ledger"]["total_claims"],
                "r18_claims": ledgers["claims_ledger"]["r18_claims"],
                "lane_row_total": ledgers["claims_ledger"]["lane_row_total"],
                "duplicate_ids": ledgers["claims_ledger"]["duplicate_ids"],
            },
        ),
        _mk_check(
            "claims_status_vector",
            "invariant",
            bool(ledgers["status_vector"]["r18_total"]),
            "status vector recomputed from the integrated ledger",
            ledgers["status_vector"],
        ),
        _mk_check(
            "manifest_results_integrity",
            "invariant",
            not ledgers["manifest_integrity"]["results_sha256_mismatch"]
            and not ledgers["manifest_integrity"]["results_bytes_mismatch"]
            and not ledgers["manifest_integrity"]["missing_manifest"]
            and not ledgers["manifest_integrity"]["missing_results_file"],
            f"{ledgers['manifest_integrity']['results_sha256_match']}/"
            f"{ledgers['manifest_integrity']['lane_count']} round18 results_sha256 and "
            "results_bytes match their manifests",
            {
                "lanes": ledgers["manifest_integrity"]["lane_count"],
                "results_sha256_match": ledgers["manifest_integrity"]["results_sha256_match"],
            },
        ),
        _mk_check(
            "manifest_source_hash_integrity",
            "invariant",
            not ledgers["manifest_integrity"]["hash_groups"]["source_sha256"]["mismatch"]
            and not ledgers["manifest_integrity"]["hash_groups"]["read_only_provenance_sha256"]["mismatch"],
            "all path-keyed source_sha256 / read_only_provenance_sha256 entries match disk; "
            "owned_source_sha256 / audited_target_sha256 / cited_text_sha256 mismatches are "
            "registered as findings",
            {
                k: {
                    "entries": v["entries"],
                    "match": v["match"],
                    "mismatches": len(v["mismatch"]),
                    "non_path_keyed": v["non_path_keyed"],
                }
                for k, v in ledgers["manifest_integrity"]["hash_groups"].items()
            },
        ),
        _mk_check(
            "manifest_schema",
            "invariant",
            not ledgers["manifest_integrity"]["claim_count_mismatch"],
            "every round18 manifest claim_count equals its claims.tsv row count; schema "
            "heterogeneity (check_count, results_file style, hash-group names) recorded",
            {
                "lanes_without_check_count": ledgers["manifest_integrity"]["lanes_without_check_count"],
                "repo_relative_results_file_lanes": len(
                    ledgers["manifest_integrity"]["lanes_with_repo_relative_results_file"]
                ),
            },
        ),
        _mk_check(
            "tools_registration",
            "invariant",
            ledgers["tools_registration"]["ok"],
            "every committed round18 lane except this auditor lane is registered in "
            "tools/build_claims.py (ID_PREFIX + LEDGERS) and tools/reproduce.sh and has a "
            "test file",
            {
                "unregistered_other_lanes": ledgers["tools_registration"]["unregistered_other_lanes"],
                "audit_lane_row": ledgers["tools_registration"]["audit_lane_row"],
            },
        ),
        _mk_check(
            "snapshot_counts",
            "register",
            True,
            "recomputed committed-tree snapshot versus the documented snapshot",
            ledgers["snapshot_counts"],
        ),
        _mk_check(
            "threshold_table_exact",
            "invariant",
            exact["manuscript_threshold_table_check"]["ok"],
            "target_n = min{r: 16^n r^3 > 729^n}, crossing-cut bound "
            "C_n = max{r: 2r^2-r <= 16^n}, quadratic upper U_n = 2^{n-1}(2^n+1)-1 and the "
            "n=1..8 verdicts recomputed exactly and matched to manuscript Appendix B.1",
            {
                "rows": [
                    {
                        "n": r["n"],
                        "target": r["target"],
                        "C_n": r["crossing_bound_C_n"],
                        "U_n": r["pauli_quadratic_upper_U_n"],
                        "trivial": r["trivial_verdict"],
                        "pauli": r["pauli_verdict"],
                    }
                    for r in exact["threshold_table"]["rows"]
                ],
                "mismatches": exact["manuscript_threshold_table_check"]["mismatches"],
            },
        ),
        _mk_check(
            "mm_windows_exact",
            "invariant",
            exact["manuscript_mm_table_check"]["ok"]
            and exact["mm_windows"]["consistent"],
            "M_r windows (3r-3 lower, r(r+1)/2 minus 1 upper with odd-side equality "
            "exclusion) recomputed and matched to manuscript Appendix B.2",
            {
                "windows": exact["mm_windows"]["windows"],
                "mismatches": exact["manuscript_mm_table_check"]["mismatches"],
            },
        ),
        _mk_check(
            "omega_certificate_exact",
            "invariant",
            exact["omega_certificate"]["ok"],
            "exact integer certificate for omega <= 2371552/1000000 = 74111/31250 < 3 and "
            "4 <= 2^omega < 8, 9 <= 3^omega < 14, 16 <= 4^omega < 32",
            exact["omega_certificate"]["checks"],
        ),
        _mk_check(
            "rule150_inverse_family_exact",
            "invariant",
            exact["rule150_family"]["failures"] == []
            and exact["manuscript_b4_table_check"]["ok"],
            "Theorem 6.1 (P_n Q_n = 1, support 2k+1 with residues {0, n mod 3}, rho(P)=1, "
            "rho(Q)=floor((n-1)/2), P_4=Q_4, P_n != Q_n for n>=5) verified exactly for all "
            "n in [4,60] with 3 not dividing n and matched to Appendix B.4",
            {
                "n_checked": exact["rule150_family"]["n_checked"],
                "failures": exact["rule150_family"]["failures"],
                "b4_mismatches": exact["manuscript_b4_table_check"]["mismatches"],
            },
        ),
        _mk_check(
            "layout_radius_exact",
            "invariant",
            exact["layout_radius_family"]["ok"],
            "layout-minimized circular radius over Aff(Z_n) reproduces R*(P_n)=1 and "
            "R*(Q_n)=floor((n-1)/3); R*(P_64)+R*(Q_64)=22<32",
            {
                "rows": exact["layout_radius_family"]["rows"],
                "sum_at_64": exact["layout_radius_family"]["sum_at_64"],
            },
        ),
        _mk_check(
            "eca_rule_label_exact",
            "invariant",
            exact["eca_rule_labels"]["ok"],
            "ECA rule numbers from f_R(l,c,h)=(R>>(4l+2c+h))&1 confirm rule 102 = c xor h = "
            "1+S and rule 60 = l xor c = 1+S^-1 under the declared ring convention; "
            "P_90^{2^k} = S^{2^k} P_60^{2^{k+1}} holds unconditionally while the P_102 form "
            "holds iff N | 4*2^k",
            exact["eca_rule_labels"],
        ),
        _mk_check(
            "manuscript_structure_and_bibliography",
            "invariant",
            documents["manuscript_structure"]["ok"],
            "statement count, bibliography entries/DOIs/arXiv ids well-formed and unique, "
            "no placeholders, body citation clusters resolved",
            {
                "statement_count": documents["manuscript_structure"]["statement_count"],
                "bibliography_entries": documents["manuscript_structure"]["bibliography_entries"],
                "doi_count": documents["manuscript_structure"]["doi_count"],
                "arxiv_count": documents["manuscript_structure"]["arxiv_count"],
                "unresolved_clusters": documents["manuscript_structure"]["unresolved_clusters"],
                "ref25_christandl": documents["manuscript_structure"][
                    "ref25_christandl_attribution_present"
                ],
            },
        ),
        _mk_check(
            "audit_ledger_scan",
            "register",
            True,
            "report section 2 and manuscript Appendix B.5 landed rows compared with lane "
            "manifests/results",
            {
                "report_rows": len(documents["audit_ledger_consistency"]["report_rows"]),
                "issues": len(documents["audit_ledger_consistency"]["issues"]),
                "missing_audit_rows": documents["audit_ledger_consistency"][
                    "audit_lanes_missing_from_report"
                ],
                "appendix_b5_issues": documents["audit_ledger_consistency"]["appendix_b5_issues"],
                "lanes_with_failed_checks": documents["results_flag_audit"][
                    "lanes_with_failed_checks"
                ],
            },
        ),
        _mk_check(
            "document_discrepancy_scan",
            "register",
            True,
            "stale-token / stale-claim / broken-reference scan of the eight Round-18 docs",
            {"register_total": len(register), "summary": register_summary(register)},
        ),
        _mk_check(
            "document_coverage_scan",
            "register",
            True,
            "lane and wave-4..7 topic coverage of the eight Round-18 docs",
            {
                "lane_coverage": {
                    doc: {
                        "mentioned": info["lanes_mentioned"],
                        "of": info["of"],
                    }
                    for doc, info in documents["doc_lane_coverage"].items()
                },
                "topic_coverage": {
                    topic: info["mentioned_in"]
                    for topic, info in documents["doc_topic_coverage"].items()
                },
            },
        ),
        _mk_check(
            "prior_findings_reconciliation",
            "register",
            True,
            "live status of the 17 round18_manuscript_audit discrepancies (D01-D17)",
            {
                "fixed": sum(1 for p in prior if p["current_status"].startswith("fixed")),
                "partial": sum(1 for p in prior if p["current_status"].startswith("partially")),
                "open": sum(1 for p in prior if p["current_status"].startswith("open")),
                "expected_drift": sum(
                    1 for p in prior if p["current_status"].startswith("expected")
                ),
                "rows": prior,
            },
        ),
    ]

    failed = [c["name"] for c in checks if not c["ok"]]
    return {
        "base_commit": core.BASE_COMMIT,
        "parameters": {
            "contract": (
                "committed files read only as text/JSON/TSV; no sibling lane, tool or "
                "doc imported or edited; exact int/Fraction arithmetic only; bounded "
                "recomputations certify finite facts only"
            ),
            "caps": {
                "threshold_table_n": [1, 8],
                "mm_windows_r": [2, 3, 4, 5, 6, 7, 8, 9, 16, 32, 64],
                "rule150_family_n_max": 60,
                "layout_radius_n": [5, 7, 8, 10, 11, 13, 14, 16, 25, 32, 40, 64],
                "eca_identity_N_k": [[8, 0], [8, 1], [8, 2], [6, 1], [12, 1], [9, 0]],
                "manifest_hashes_checked": ledgers["manifest_integrity"]["lane_count"],
                "note": (
                    "all scans are over the committed text of the 42 round18 lanes, "
                    "claims.tsv and the eight Round-18 documents; no pytest suite, Lean "
                    "build or full sha256 sweep of other rounds is run"
                ),
            },
            "read_only_targets": {
                "documents_sha256": {doc: core.sha256_file(doc) for doc in core.DOCS},
                "claims_sha256": core.sha256_file("claims.tsv"),
                "tools_sha256": {
                    "tools/build_claims.py": core.sha256_file("tools/build_claims.py"),
                    "tools/reproduce.sh": core.sha256_file("tools/reproduce.sh"),
                    "tools/verify_manifests.py": core.sha256_file("tools/verify_manifests.py"),
                },
            },
        },
        "startup_provenance": STARTUP,
        "exact_recomputations": exact,
        "ledger_audit": ledgers,
        "document_audit": documents,
        "prior_findings_status": prior,
        "discrepancy_register": register,
        "discrepancy_summary": register_summary(register),
        "correction_recommendations": [
            {
                "category": cat,
                "count": sum(1 for e in register if e["category"] == cat),
                "recommendation": RECOMMENDATIONS.get(cat, "review"),
            }
            for cat in sorted({e["category"] for e in register})
        ],
        "verdict": {
            "mathematical_contradictions_found": 0,
            "stale_docs_and_counts": sum(
                1
                for e in register
                if e["category"]
                in (
                    "stale_snapshot_counts",
                    "stale_mathematical_claim",
                    "wrong_count",
                    "documentation_omission",
                )
            ),
            "broken_references": sum(1 for e in register if e["category"] == "broken_reference"),
            "claims_status_mapping": sum(
                1 for e in register if e["category"] == "claims_status_mapping"
            ),
            "manifest_integrity": sum(
                1 for e in register if e["category"] == "manifest_integrity"
            ),
            "note": (
                "the central Round-18 results (Q(T_pauli)=2, Q(M_2)=2, coherent target "
                "thresholds/crossing bound, group-algebra asymptotics, CA Rule-150 "
                "separations, OA GF(4) values, layout-invariant radii) are internally "
                "consistent across the 42 lanes, the integrated ledger and the manuscript; "
                "the discrepancies are documentation staleness, ledger status mapping, "
                "manifest self-hash drift and reference/metadata items"
            ),
        },
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "checks_passed": len(checks) - len(failed),
            "all_checks_passed": not failed,
            "failed_checks": failed,
            "register_entries": len(register),
            "register_by_severity": register_summary(register)["by_severity"],
        },
        "residual_risks": [
            "No pytest collection or Lean build was run: 'tests' counts are static "
            "'def test_' counts, and collected-test counts may differ.",
            "Audited hashes and counts are a snapshot at base commit "
            f"{core.BASE_COMMIT}; any later lane integration or doc repair changes "
            "the register (the runner recomputes it). Later commits on the shared "
            "main checkout (e.g. 82bdee6 integrating round18_coherent_frontier2) "
            "already add some of the wave-7 lanes that the manuscript "
            "forward-references, so the broken-reference finding is transient at "
            "this base.",
            "Primary-source verification is limited to the three fetched records; "
            "2025-2026 preprints (VZ26, 2503.22633v1, 2604.18283v2, 2605.21738v2, "
            "hexagon:2612.04515v1) remain unrefereed and were not fetched here.",
            "The audit verifies textual/numerical consistency and small exact "
            "certificates; it does not re-prove the symbolic theorems of the lanes.",
            "Canonical status mapping is re-implemented from tools/build_claims.py "
            "text; if that function changes the mapping table must be re-read.",
        ],
    }
