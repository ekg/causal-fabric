# Stage 1 Status — Necessary Fabric

Complete for declared finite operational scope. Governing vision read in full:
`DIRECTION.md`; orientation: `notes/necessary_fabric/stage1/orientation.md`.

**Claims (`claims.tsv` exact):** 9 rows — 5 `theorem` (NF1-01, NF1-02, NF1-05,
NF1-06, NF1-07), 3 `counterexample` (NF1-03, NF1-04, NF1-08), 1 `open`
(NF1-09). No stale counts. Only NF1-02 has a Lean theorem formalization
(`recovery_preserves_distinct_damaged_states`, `state_repair_preserves_distinct_damaged_states`, and `repair_restores_empty_continuation`, all no axioms), and it is
conditional on a common observer-accessible repair policy; hidden-label repair
evades collapse impossibility (F3). NF1-09 records that all physical/quantum/gravity
lifts are unclaimed and open.

**Results (exact `data/raw.json`):**
- Lane A five profiles: dying closed/non-recoverable/non-generative, 1 state;
  static closed/recoverable (damage-vacuous)/non-generative, 1 state; noisy
  closed/recoverable/non-generative, 2 states; repair closed/recoverable at
  max_repair_cost `1`, non-generative, 1 state; reproductive_repair
  closed/recoverable/generative, 3 states, expanded roles `[0,1]` reachable
  (`path ["repair1"]`, new roles `[1]`). Static/noisy refute single-scalar
  generativity.
- Lane B: retention theorem + positive witness `scramble1`/`clear1`; collapse
  boundary `erase0` (no common repair word up to length 3); 64-combination
  enumeration 4 universal restore pairs, 0 collapsed; observer bisimulation
  relation size `6`, `pulse` realization costs `1` vs `2` local events, hidden
  `h` differs after pulse (`0` vs `1`).
- Lane C: blinded lab train 7/query 7; committed depth-2 tree
  (`source_max_distance <= 3/2`, then `role_fraction <= 2/3`) before reveal;
  7/7 correct, accuracy `"1"`, no confident wrong.
- Lane D: ring source-0 `[0,1,2,3,4,5,6,7] -> [0,1,2,3,1,2,3,4]`, source sum
  `28 -> 16` delta `12`, all-pairs `224 -> 194` (delta `30`), pair `0->4`
  `4 -> 1`; star hub `[0,1,1,1,1,1,1,1]` unchanged (sum `7 -> 7`, delta `0`),
  leaf-1 `[1,0,2,2,2,2,2,2] -> [1,0,1,2,2,2,2,2]` (sum `13 -> 12`, delta `1`,
  pair `1->2` `2 -> 1`), diameter `2`; external observer bisimulation relation
  size `24`, external fixed `0->4 = 4` vs internal `1`.
- Lane E: 5 lifts, every `claimed_this_stage = false`,
  `all_physical_claims_unclaimed = true`; extra axioms A1–A4/B1–B3/C1–C3/D1–D4/E1–E2.
- Lane F: 6 attacks (F1–F6) with preserved verdicts, disagreements, and
  refuted/scoped claims; no universe-resemblance selection.

**Verification (validation only, not conceptual progress):**
`python3 experiments/necessary_fabric/stage1/verifier.py` -> PASS, 9 checks,
0 errors, 45 tamper probes rejected across 8 categories (0 tamper failures;
coverage minima 30/8). Lean core compiles rc0; `#print axioms` gives no axioms
for `recovery_preserves_distinct_damaged_states`,
`state_repair_preserves_distinct_damaged_states`, and
`repair_restores_empty_continuation`.

**Scope:** finite deterministic local-event worlds; event-count cost not time;
no physical curvature, Lorentzian dimension, quantum reconstruction,
quantum-gravity, agency, biological selection, or empirical claim. Full-text
prior-art theorem reading deferred (source review abstract/metadata-level; no
priority claim).

**Artifacts:** `NECESSARY_FABRIC_PROGRAM.md`, `manuscript_necessary_fabric.md`,
`notes/necessary_fabric/stage1/{orientation.md,claims.tsv,theorem_map.tsv,report.md,STATUS.md,ASSUMPTIONS.md,evidence_record.md,discoveries.md}`
and lane/source-review notes; code/data under `experiments/necessary_fabric/stage1/`.

**Open/next:** general all-world and asymptotic necessary organization;
observer-adaptive/policy-relative repair; cost-model comparisons; shared-fabric
response laws; full-text source reading; conditional lifts only with explicit
extra axioms.
