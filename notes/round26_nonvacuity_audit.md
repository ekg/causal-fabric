# Round-26 nonvacuity and semantic-integrity audit

## Historical defect (preserved and reclassified)

`Round25/CausalTimeVarying.lean` defines `PhasedCausalEncoder` with a finite
`CausalEncoder.State`, a map `phase : State → Nat`, `phase_init = 0`, and
`phase_step : phase (step s x) = phase s + 1` for every state and source input.
For every nonempty source alphabet this structure is uninhabited: the finite
nonempty state space attains a maximum phase `M` at some state `s`; choosing any
source pair `x` gives `phase (step s x) = M + 1 > M`, contradicting maximality.
`Round26.CausalTimeVaryingRemediation.phasedCausalEncoder_impossible` proves
`IsEmpty (PhasedCausalEncoder q m)` for `0 < q`; the historical Round-25 file is
left byte-identical as a recorded counterexample/retraction.  The affected
Round-25 declarations are explicitly reclassified as vacuous:
`Round25.CausalTimeVarying.phase_applyList`,
`Round25.CausalTimeVarying.phase_after_ofFn`,
`Round25.CausalTimeVarying.phased_memory_lower_bound`,
`Round25.CausalTimeVarying.phase_slice_le_total`, and
`Round25.CausalNetworkTradeoff.phased_resource_tradeoff` (the first two are helper lemmas quantified over the empty structure, the next two phase-slice results, and the last a dependent network-tradeoff theorem).

## Inhabited replacement and genuine nonstationary bound

`ReachableSliceEncoder` removes global finiteness and requires only finite
phase slices `{s : State // phase s = t}`; an explicit inhabited instance
`trivialSliceEncoder` (state `Nat × Fin 1`, phase first projection) is proved in
Lean.  Saturation is nonvacuous: `unitSaturatedEncoder` gives a binary D=0
three-stream instance satisfying both output surjectivity and exact-one
collision, and `binaryD1ProjectiveSlice` lifts the Round-25 finite-field
projective encoder over `F_2` to an inhabited saturated D=1 instance.  The
genuine theorem `reachableSlice_memory_lower_bound` proves
`q^(2D) ≤ |{s // phase s = D}|` from `RSSaturatedD` at every state, and
`binaryD1ProjectiveSlice_memory_bound` instantiates it.  The Python audit in
`round26_lab` additionally exhausts all finite phase/successor maps on four
states and records the finite-max contradiction.

## Audit of analogous failures

- $\textsf{Fintype State}$ + strictly increasing unbounded `Nat` counter:
  detected in historical Round-25 module (above); no Round-26 structure uses
  this pattern.
- Unreachable-state / hidden-history checks: `ReachableSliceEncoder` defines
  phase and slices directly; no unreachable total-state finiteness or hidden
  unbounded history is assumed.
- External clocks/schedules: no primitive global clock or external scheduler
  appears in Round-26 Lean structures; phase is a derived local coordinate and
  finite slice cardinals are analyst-visible resource counts.
- Forbidden tokens: no `sorry`, `admit`, `native_decide`, `unsafe` or custom
  `axiom` occurs in Round-26 Lean files; `#print axioms` reports only allowed
  standard axioms.
- Nonvacuity tests: `check_round26_lean.py` verifies the historical file hash,
  impossibility theorem, inhabited/saturated witnesses and genuine slice bound
  text/statements, and rejects any attempted redefinition of the impossible
  `PhasedCausalEncoder` structure in Round 26.
