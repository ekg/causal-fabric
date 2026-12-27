# Independent Stage-3 Prior-Art Audit

**Auditor:** independent Ergo review, separate from the prior-art memo author.
**Inputs:** `distributed_causality.md`, `source_validation.json`, Stage-3 report, claims, and adversarial review.
**Method:** one `web_search` call containing two query strings; three DOI checks total.
**Boundary:** bibliographic spot-check only; no Lean, verifier, experiment, or theorem-level source replay.

## Confirmed citations

1. **Lamport (1978)**
   - Leslie Lamport, “Time, Clocks, and the Ordering of Events in a Distributed System.”
   - *Communications of the ACM* 21(7):558–565, July 1978.
   - DOI `10.1145/359545.359563`; URL <https://doi.org/10.1145/359545.359563>.
   - Independent metadata corroboration: <https://cir.nii.ac.jp/crid/1361418520630724224>.
   - Title, venue, volume, issue, pages, year, and DOI agree with the audited records.
   - The memo's happened-before/process-order/message-edge attribution is appropriate.

2. **Chandy and Lamport (1985)**
   - “Distributed Snapshots: Determining Global States of a Distributed System.”
   - *ACM Transactions on Computer Systems* 3(1):63–75, 1985.
   - DOI `10.1145/214451.214456`; URL <https://doi.org/10.1145/214451.214456>.
   - Independent metadata corroboration: <https://authors.library.caltech.edu/records/4chat-vem22>.
   - Title, venue, volume, issue, pages, year, and DOI are confirmed.
   - The consistent-global-state/marker-protocol attribution is appropriate.

3. **Halpern and Moses (1990)**
   - “Knowledge and Common Knowledge in a Distributed Environment.”
   - *Journal of the ACM* 37(3):549–587, 1990.
   - DOI `10.1145/79147.79161`; URL <https://doi.org/10.1145/79147.79161>.
   - Independent metadata corroboration:
     <https://weizmann.esploro.exlibrisgroup.com/esploro/outputs/journalArticle/KNOWLEDGE-AND-COMMON-KNOWLEDGE-IN-A/993264443303596>.
   - Title, venue, volume, issue, pages, year, and DOI are confirmed.
   - This supports the knowledge-framework citation, not a Stage-3 trace-collision proof.

## Caveats and assessment of secondary citations

- All three audited DOI mappings are bibliographically correct.
- “Verified” in `source_validation.json` means metadata/source-level checking, not theorem-by-theorem validation.
- The Fidge (1988), Mattern (1989), Mazurkiewicz (1977), Zielonka (1987), and Pnueli–Rosner entries
  were outside this three-DOI spot-check and should not be represented as independently rechecked here.
- The supplied Fidge URL is a course-archive PDF; that is useful access evidence, not publisher-primary metadata.
- Mattern is discussed in the memo but has no corresponding record in `source_validation.json`.
- Chandy–Lamport's channel/model assumptions should be stated before treating its marker protocol as a
  direct cost comparator for Stage 3; a snapshot algorithm is not itself a monitor lower bound.
- No exact Halpern–Moses theorem label is cited; the broad “termination/detection limits” sentence is
  background prose, not a formally sourced theorem claim.

## Overclaims and omissions

- No material bibliographic error or unsupported priority claim was found in the audited core memo.
- The memo appropriately disclaims exhaustiveness, universal encoding minimality, and use of common
  knowledge as a black-box proof.
- Provenance repair should not be described generically as a new vector clock: its defensible specific
  contribution is the capped visible-cover statistic, declared delivery semantics, and exact cost ledger.
- The anonymous-monitor result is an operational indistinguishability/equal-trace determinism argument;
  the classical citations do not establish its novelty or make it a common-knowledge theorem.
- Lamport happened-before explains the causal-graph ancestry, but it does not validate the monitor's
  visible-cover statistic, resource charges, schedule enumeration, or Lean semantic correspondence.
- Source age is not a defect, but a two-query audit cannot exclude closer modern work on distributed
  monitoring, causal provenance, runtime verification, or knowledge-based indistinguishability.
- `source_validation.json` mixes newly checked and inherited Stage-2 sources; consumers must preserve
  that distinction rather than calling every listed source Stage-3 verified.

## Relevance to Stage 3

- Lamport is the direct conceptual ancestor of causality as process order plus send/receive order.
- Chandy–Lamport motivates treating global reconstruction and control/channel state as non-free.
- Halpern–Moses supplies background for what distributed agents can know, while Stage 3 proves the
  narrower result directly from equal local traces and different reference values.
- Vector/causal-history work makes provenance metadata prior art at the general level; it neither
  supplies the exact Stage-3 cap-two protocol nor refutes its finite correctness claim.
- These sources support historical positioning only. NSTC3-01 through NSTC3-08 still rest on their
  executable model, exact replay, independent verifier, and separately scoped Lean evidence.
- At the time of this pre-rework audit, P2 caveats were noted (Lean declared a common trace constant; verifier did not recompute every stored group/ancillary field). Both were addressed in the subsequent rework (see `audit/rework_after_auditor_rejection.md`): final Lean derives trace/records semantically and proves general repair theorem; final verifier recomputes groups/ancillary fields and rejects 27/27 mutations.

## Verdict
**PASS for bibliographic accuracy and bounded relevance on the three requested citations.**
No blocker or priority overclaim was found in this limited independent audit. Treat the memo as a
non-exhaustive, source-checked historical map—not proof of novelty, theorem correctness, optimality,
or verification. Add a Mattern source-validation record and exact theorem labels before strengthening
any related historical or theorem-level claim.

*Post-rework resolution note:* this audit is preserved as a time-stamped pre-rework review. Final Lean/verifier changes and Mattern citation removal are recorded in `audit/rework_after_auditor_rejection.md` and the current stage3 manifest; no bibliographic verdict changed.
