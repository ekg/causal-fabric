# Stage-7 Adversarial Review — HEAD `c06ef0a`

**Verdict: BLOCK** (P1 contract/verifier gaps; no P0 data or proof defect found)

## Correct
- **Model/assignment campaign:** `core.py` enumerates `product(range(4), repeat=m)` for each message (`0/1/2/3` = neither/A/B/both) and treats merged delivery as `U=A∪B` with forwarding continuing after local certification. Checked-in `results.json:3909-3925` gives 10 executions, 77,332 assignments, zero unsafe/agreement/characterization mismatches, and internally consistent totals: local A/B 1,814 each, both 121, either 3,507, merged 15,141, no-merged 62,191, complementary 15,020, merged-only 11,634; diagonal 518/27/491. These match `report.md`, manuscript §2, and `ROSTER.md:108-114`.
- **Core Lean characterization:** `Stage7TwoObserver.lean` `S0_iff_true_maxima_delivered` and `S0_with_reports_characterization` match the stated S0 definition over `F,D,R` only; `exists_maximal_above`, `closure_rule_safety`, and `different_prefix_certifications_agree` are logically coherent by inspection, with no obvious proof gap or hidden maxima input to operational S0.
- **Erratum/scope:** `audit/erratum_epoch_tag.md`, `ASSUMPTIONS.md`, `STATUS.md`, `report.md`, `theorem_map.tsv`, manuscript §3, and `ROSTER` consistently record `ceil(log2 2)=1` bit/report (**2 bits total K=2**), sentinel alternative, and explicit open scopes (dynamic membership, stale evidence, optimality, unmodelled faults). No physical-clock/geometry/priority overclaim found.

## Findings

**P1 — Fair-forwarding Lean theorems omit the all-reports prerequisite.**
- Location: `Stage7TwoObserver.lean:185` (`fair_forwarding_both_certify_iff`) and `:217` (`fair_forwarding_eventually_both_certify_and_agree`).
- Evidence: `fair_forwarding_both_certify_iff` proves only `S0 F (D_A∪D_B) R ↔ maximalElements S R ⊆ (D_A∪D_B)`, where `S0` itself has no all-reports conjunction. The wrapper `S0_with_reports_characterization` at `:112` is the only place `allReports` appears, and the eventual-both-certify composite at `:217` assumes only `hmax : maximalElements S R ⊆ …`. But `claims.tsv:4` (NSTC7-03) says both observers “eventually certify iff all roster reports and all true maximal records are in U (`fair_forwarding_both_certify_iff`)”. Counterexample: in `chain_with_empty_producer`, let `U` contain the `P0#2` record (the sole maximal event) but omit `P1`’s empty closure report. `maximalElements ⊆ U` and Lean `S0` hold, yet operational `s0_on_messages` returns false because `all_reports_present` fails.
- Smallest fix: add an `allReports : Prop` premise and consequent (`allReports ∧ S0` iff `allReports ∧ maxima⊆U`) to `fair_forwarding_both_certify_iff` and the composite, or define an operational `Stop` predicate including reports; align `claims.tsv`, report, and manuscript wording.

**P1 — Independent verifier overclaims reconstruction and witness-output validation.**
- Location: `verifier.py:40-65` (`independent_reference`), `verify_package` `:75`, `:80-88`.
- Evidence: `independent_reference` enumerates from package-supplied `ex['messages']`; it never rebuilds messages from validated `events`/`closure_reports` or checks them against the ten approved specs. `verify_package :75` checks `reference_maximal_set`, `reference_capped`, and `closure_reports` from events, but never checks message payloads, record coverage, or `message_count == len(messages)`. Witness checks `:80-88` validate only code length/range and the three stop booleans; they do not check `A_exact`, `B_exact`, `merged_exact`, `A_set`/`B_set`/`U_set`, `missing_messages`, or the witness category premise. This contradicts `claims.tsv:6,8` (NSTC7-05/07: verifier “reconstructs ten approved inputs” and validates witness “outputs/reference exact and capped”).
- Smallest fix: reconstruct expected messages from each validated execution’s events and roster, compare them to `e['messages']`, assert `e['message_count'] == len(e['messages'])`, verify witness exact/capped outputs and set fields, and assert each witness’s defining condition. Otherwise narrow the claims to what is actually checked.

**P2 — 24/24 tamper coverage does not exercise the verifier gaps above.**
- Location: `verifier.py:103-127` (`verify_tamper_set`).
- Evidence: mutations cover headers, references, counts, flags, summary, and one bad witness code/flag, but none mutates a record `past`/closure payload with matching recomputed counts, none mutates `A_exact`/`B_exact`/`merged_exact`, and none tests `message_count` vs `len(messages)`. Add those mutations and require rejection.

Read-only audit; I did not run the checker/tests/Lean compile. Supervisor should run `python3 experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/check_stage7.py --json`, `pytest experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/test_stage7_contract.py`, and `lake env lean experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/Stage7TwoObserver.lean` before merge.