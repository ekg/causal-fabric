# Round-26 classification of Round-25 claims affected by the vacuity defect

Round-25 files are historical and remain byte-identical; this Round-26 ledger
classifies every claim, manuscript passage and theorem-map entry whose content
depended on the impossible `Round25.CausalTimeVarying.PhasedCausalEncoder`
(`phasedCausalEncoder_impossible`, finite max-phase contradiction).  The
machine-readable sheet is `experiments/round26_reconcile/affected_claims.tsv`.

## Dispositions

- **R25MEM-02, R25MEM-17, R25REQ-04, R25REQ-06, R25REQ-09, MM-R25-04,
  MM-R25-05:** the underlying mathematical statements and finite exact labs
  remain; only the assertion that `CausalTimeVarying.phased_memory_lower_bound`
  was a nonvacuous Lean proof is retracted.  Replacement: fixed step/out
  `CausalOperationalCollision` results are unchanged; Round-26
  `reachableSlice_memory_lower_bound`, `binaryD1ProjectiveSlice_memory_bound`,
  `unitSaturatedEncoder_saturated`, and the exact phase/nonlinear labs supply
  the genuine replacement evidence.
- **MM-R25-06 and theorem-map MM-R25-06:** the phased nonstationary memory
  component is retracted; the residual-history/communication/state-factor and
  schedule/cadence components of `CausalNetworkTradeoff` not depending on
  `PhasedCausalEncoder` remain valid.  The five affected declarations are
  `phase_applyList`, `phase_afterOfFn`, `phased_memory_lower_bound`,
  `phase_slice_le_total`, and `phased_resource_tradeoff`.  Replacement Round-26
  theorem map rows are `MM-R26-01` (vacuity/impossibility + reachable slice
  memory bound + saturated witnesses), `MM-R26-02` (rigidity), `MM-R26-03`
  (recoding), and `MM-R26-04` (exact prefix law).
- **Historical manuscripts** `manuscript_round25_memory.md` (lines 131–135,
  169–175) and `manuscript_necessary_organization_round25.md` (lines 60–63,
  129–131) are superseded on the time-varying Lean claim without editing the
  historical files; Round-26 manuscripts and
  `notes/round26_nonvacuity_audit.md` are authoritative for the correction.
- **Historical Lean files** `Round25/CausalTimeVarying.lean` and
  `Round25/CausalNetworkTradeoff.lean` are preserved byte-identically as a
  recorded counterexample/retraction; Round-26 proves reachable-slice results
  independently and audits all modules for analogous defects.

No other Round-25 claim is affected: the fixed step/out operational collision,
saturation/memory, projective construction/decoding, Cadence bridge,
cut-residual, exact lab, source and historical-preservation claims do not
quantify over the empty structure.
