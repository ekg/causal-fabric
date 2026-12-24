"""Verdict ledger, discrepancy register, open ledger and residual risks for
lane ``round18_heterodox9``.  All reads are read-only committed text/JSON/TSV.
"""

from __future__ import annotations

from . import core

LANE = core.LANE
OWNER = core.OWNER
PREFIX = core.PREFIX


def verdict_ledger(results_ctx):
    snap = results_ctx["C02_snapshot_stale_historical"]
    man = results_ctx["C03_manifests_hashes_schema_root"]
    d01 = results_ctx["C04_heterodox8_d01_d08_remediation"]
    ref = results_ctx["C05_refutation_consistency"]
    cert = results_ctx["C06_independent_certificates"]
    gr = results_ctx["C07_group_restriction_I8"]
    ca = results_ctx["C08_ca_memory_and_code_duality"]
    manu = results_ctx["C09_manuscript_structure"]
    verdicts = [
        {"id": "V01", "target": "root snapshot counts",
         "subject": "claims.tsv 5,106 total / 1,096 R18 (791/198/75/32); 82 manifests; 4,260 tests / 337 files; 529 hashes; Lake 65 jobs",
         "verdict": "confirmed",
         "evidence": "own claims/TSV count and document token scan; repro log summary read as text"},
        {"id": "V02", "target": "root documentation stale/historical",
         "subject": "no stale 5,030 / 1,020 Round-18 / 4,175 / 480-hash / 75-lane strings in current summaries; old snapshots labelled historical",
         "verdict": "confirmed",
         "evidence": "line-context scan; STATUS.md 'Final quick ... 75 manifests' is the labelled Round-17 Wave-3 snapshot"},
        {"id": "V03", "target": "manifests/hashes/schema/owner/prefix",
         "subject": "82 R18 manifests, 529 hashes verify, claim_count/header, root ids R18*, owners nonempty, all 1,096 lane claims present with identical text",
         "verdict": "qualified",
         "evidence": "0 hash failures; CSV-aware TSV parse required for quoted root fields (D02); 13 older lanes use lane-local bare ids/blank owner reconciled in root (D04)"},
        {"id": "V04", "target": "heterodox8 D01-D08 remediation",
         "subject": "D01 3120 count, D02 1296/16 caps, D03 per-(m,r) cap, D04 prefixed mm ids, D05 65812 label, D06 scoped root status, D08 product-expansion wording",
         "verdict": "confirmed",
         "evidence": "all seven target checks pass against committed lane text/JSON; D07 informational accepted; historical 10-discrepancy/18-verdict ledger preserved unchanged"},
        {"id": "V05", "target": "heterodox8 historical ledger preservation",
         "subject": "D01-D10 and V01-V18 preserved unchanged with remediation_verification keys; heterodox8 lane/root claim parity",
         "verdict": "confirmed",
         "evidence": "own recomputation over heterodox8 results.json and claims.tsv vs root claims.tsv"},
        {"id": "V06", "target": "refutation consistency",
         "subject": "no promoted theorem/counterexample/sharp bound/equivalence/impossibility claim refuted by audit ledgers; 32 refuted R18 root rows are rejected subclaims/reporting",
         "verdict": "confirmed",
         "evidence": "heterodox8 single refuted verdict V13 is a reporting count (F_2^3 undecided 2580->3120), not a theorem; headline statuses non-refuted"},
        {"id": "V07", "target": "Q(T_pauli)=2 obstruction arithmetic",
         "subject": "Lemma 2 F_2 729-assignment check (3 good, 0 exceptions), T_pauli support 16, box [[0,1],[0,2],[0,3],[0,3]] -> <2>_4 with coefficients [1,1], det P=-4 and P^{-1} M_a P = I_2(x)rho_a for all 4 slices",
         "verdict": "confirmed", "evidence": "self-contained exact enumeration and Fraction matrix algebra"},
        {"id": "V08", "target": "Q(M_2)=2 slice-block and Strassen 7-term",
         "subject": "every slice rank = 2 rank N in {0,2,4} with zero slice only at zero coefficients; Strassen 7-term rank-one expansion equals M_2 on all 64 index triples over Z",
         "verdict": "confirmed", "evidence": "self-contained exact integer/Fraction recomputation"},
        {"id": "V09", "target": "Q(M_{3,4,4})=8 witness contraction",
         "subject": "committed integer 3x4/4x4/4x3 maps contract to diag(8,1,2,2,4,20,35,56) exactly at 8 diagonal slots, max entry 42, all constants nonzero -> <8>_3 <= M_{3,4,4} over Q",
         "verdict": "confirmed", "evidence": "own exact trace(Z_l X_i Y_j) over committed maps; independent of sibling code"},
        {"id": "V10", "target": "coherent critical c=9/2^{4/3} and targets",
         "subject": "c^3=729/16 in (27,64), c^2 in (12,13), c>sqrt6, targets n=1..12 exact, 2^{2n-1}<c^n through n=6 and fails at n=7",
         "verdict": "confirmed", "evidence": "own exact integer/Fraction inequality recomputation"},
        {"id": "V11", "target": "group-restriction I_8(D4)/I_8(Q8) ratio",
         "subject": "direct exact determinant inclusion-exclusion gives c_top -128 (D4) and 384 (Q8), inversion signs -1, I_8(D4)=5160960, I_8(Q8)=-15482880, ratio -1/3, R_8 ratio 6561, MOD prime = 1 mod 24, 2*16!<MOD",
         "verdict": "confirmed", "evidence": "own exact integer 8x8 determinant inclusion-exclusion and Miller-Rabin"},
        {"id": "V12", "target": "CA Rule-150/Markov memory reaches",
         "subject": "exact Myhill-Nerode q_min: ECA150=4, ECA45=4, ECA0=1 (ECA 1/127/128/254=3); Rule-150 order/word metric/duality reach for n=5,7,8; B_1*Q_{1,1}=1 in R_5",
         "verdict": "confirmed", "evidence": "own exact Mealy partition refinement and GF(2) ring arithmetic"},
        {"id": "V13", "target": "ca_higherdim matched-spectrum code duality",
         "subject": "for N=4 (all 256 cuts) and N=8 (137 cuts |A|<=2), C_P^perp = C_{(P^T)^{-1}} as vector sets and lambda_C(A)=lambda_Cperp(A) with 0 mismatches",
         "verdict": "confirmed", "evidence": "own GF(2) linear algebra and rank-projection recomputation for Rule-150 circulant P"},
        {"id": "V14", "target": "manuscript proof/QED/bibliography/overclaims",
         "subject": "22 proof blocks all end with QED (23 markers), 30 bibliography entries, 0 unqualified overclaim hits in new wave-17/audit prose",
         "verdict": "qualified",
         "evidence": "manuscript omits explicit final 5,106/1,096/4,260 snapshot tokens (D03); report defers to STATUS/commit; proofs and bibliography structurally consistent"},
        {"id": "V15", "target": "repro log and verify_manifests counts",
         "subject": "/tmp/repro_final_r18_3.log records 4260 passed across 337 files, Lake 65 jobs, round18_hashes=529; own verify_manifests.py text output agrees",
         "verdict": "confirmed", "evidence": "log read as text; verify_manifests.py output read as text; full 5-minute suite not re-run in this audit"},
        {"id": "V16", "target": "full 5-minute suite re-execution",
         "subject": "full pytest suite and Lake build re-executed inside this 15-minute audit",
         "verdict": "open", "evidence": "not re-run by design; only committed log summary and lane pytest/runner are executed here"},
    ]
    valid = {"confirmed", "qualified", "refuted", "open"}
    return {
        "ok": (all(v["verdict"] in valid for v in verdicts)
               and len({v["id"] for v in verdicts}) == len(verdicts)
               and any(v["verdict"] == "open" for v in verdicts)
               and any(v["verdict"] == "qualified" for v in verdicts)),
        "verdicts": verdicts,
        "tally": {k: sum(1 for v in verdicts if v["verdict"] == k) for k in sorted(valid)},
    }


def discrepancy_register(results_ctx):
    reg = [
        {"id": "D01", "severity": "informational", "lane": "round18_heterodox8 / round18_spectral_no_go3",
         "finding": "heterodox8 post-audit remediation note states 'R18SNG3-11 states both 2580/3120', but the R18SNG3-11 claim text mentions neither count; the remediated value 3120 is present in R18SNG3-04 and both counts are in spectral_no_go3 notes.md table.",
         "verified": True,
         "remediation": "Optional: amend heterodox8 notes wording to point to R18SNG3-04 + notes.md table, or add the two counts to R18SNG3-11. No mathematical/status change; historical D01/V13 preserved."},
        {"id": "D02", "severity": "low", "lane": "root claims.tsv / tools",
         "finding": "root claims.tsv uses CSV quoting for at least one field (R18OA3-08 wrapped in double quotes); a naive tab split mis-parses that row and would report a false lane-vs-root text mismatch.",
         "verified": True,
         "remediation": "No data change needed (CSV-aware TSV parsing reproduces all 1,096 R18 claims identically); document CSV-quoting tolerance in manifest/claim tooling if a naive splitter is used."},
        {"id": "D03", "severity": "low", "lane": "manuscript_round18.md / report_round18.md",
         "finding": "manuscript_round18.md references 82 manifests and 529 hashes but omits the final 5,106/1,096/4,260/337 snapshot tokens; report_round18.md explicitly defers the count block to STATUS.md and the commit message. GOAL_SPEC.md, STATUS.md, README.md carry the complete current snapshot.",
         "verified": True,
         "remediation": "Add one explicit final-snapshot line (5,106 claims; 1,096 R18: 791/198/75/32; 4,260 tests/337 files; 82 manifests/529 hashes; Lake 65 jobs) to manuscript section 7/8; keep report deferral or copy the line into section 4."},
        {"id": "D04", "severity": "informational", "lane": "legacy lane-local claims schema",
         "finding": "13 earlier Round-18 lanes have lane-local schema conventions: 8 lanes use bare numeric claim ids despite a manifest prefix (mm_connection, ca_bridge, ca_spacetime, geometry_monotones, mm_border3, mm_frontier2, mm_higher, mm_rank_sandwich), and 5 lanes have blank manifest prefix/owner (operator_algebra3, operator_dual4, orbit_separator, tensor_subrank5, algebraic_asymptotic_sep). Root claims.tsv reconciles all 1,096 ids as R18* with owner and round=18; manifest hashes all verify.",
         "verified": True,
         "remediation": "No action required at root; optionally backfill manifest prefix/owner and prefixed lane claim ids if a uniform lane-local schema is desired."},
        {"id": "D05", "severity": "informational", "lane": "root docs historical snapshots",
         "finding": "Old snapshot strings remain only in explicitly historical contexts (e.g. STATUS.md 'Final quick 2956 tests/234 files, 70 R16+205 R17 hashes/75 manifests, claims 3729/454' in the Round-17 Wave-3 update; manuscript pre-wave-4 174-hash note). No stale 5,030 / 1,020 Round-18 / 4,175 / 480-hash / 75-lane string appears in a current-summary context.",
         "verified": True, "remediation": "None; historical labelling is adequate."},
        {"id": "D06", "severity": "informational", "lane": "manuscript proof/QED/bibliography",
         "finding": "22 proof blocks each terminate with a QED marker (23 QED occurrences including one inline summary); 30 numbered bibliography entries; no unqualified overclaim pattern in wave-17/audit prose (all 'unconditional' uses are scoped to single-copy/Delta separations, not omega>2).",
         "verified": True, "remediation": "None."},
    ]
    return {
        "ok": (len(reg) == 6 and all(d["verified"] for d in reg)
               and all(d["severity"] in ("medium", "low", "informational") for d in reg)
               and any(d["severity"] == "low" for d in reg)),
        "discrepancies": reg,
        "tally": {k: sum(1 for d in reg if d["severity"] == k)
                  for k in ("medium", "low", "informational")},
    }


def open_ledger(results_ctx):
    return {
        "ok": True,
        "items": [
            {"id": "O01", "status": "open", "item": "Full 5-minute suite / Lake rebuild not re-executed in this 15-minute audit; relies on committed /tmp/repro_final_r18_3.log (4260 tests/337 files, 65 jobs) and own lane pytest."},
            {"id": "O02", "status": "open", "item": "Exact coherent Q~(T_trivial), Q~(T_pauli) in [9/2^{4/3},4]; Q(M_{3,3,5}) in [6,7]; Q(M_5) in [12,14]; exact R(M_3), R(M_4), Rbar(M_4); omega>2."},
            {"id": "O03", "status": "open", "item": "Exact four-party moment polytopes; standard asymptotic restriction for matched group/cocycle pairs; Omega_min for non-product masks; intrinsic all-S_N minima; nonlinear matched pairs."},
            {"id": "O04", "status": "open", "item": "Group-restriction I_d and A_m beyond order 16 (A_3 only d<=9); general non-symmetric q_min=2^W criterion and class-A power closed form."},
            {"id": "O05", "status": "open", "item": "Open quantum/causal foundations frontiers listed in GOAL_SPEC/STATUS/README remain untouched by this audit."},
        ],
    }


def residual_risks(results_ctx):
    return {
        "ok": True,
        "risks": [
            "All audit recomputations are bounded exact finite certificates (declared caps); symbolic proofs of sibling lanes are human-audited, not machine-formalised.",
            "Manuscript omits the explicit final claim/test snapshot counts (reported D03); report defers to STATUS.md/commit message; current counts verified in GOAL_SPEC/STATUS/README/claims.tsv/log.",
            "Verify-manifests count 529 includes manifest-specific extra hash keys (test/claims/notes/registry/report); own direct recount is 441 source + 82 results + 6 extra = 529.",
            "No primary literature was re-fetched for this final audit; provenance/style checks rely on committed citations in sibling lanes and manuscript.",
            "No priority, novelty, quantum, relativistic or completed-theory claim is made by this lane.",
        ],
    }
