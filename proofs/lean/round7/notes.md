# Round-7 Lean clock-free/interface core

File: `proofs/lean/Round7.lean` (namespace `ContextualProofs.Round7`).
Checker: `tests/test_round7_lean.py`.

## What is formalized

* `ceilLog2 n` (0 for `n ≤ 1`) and its characterization
  `ceilLog2 n ≤ k ↔ n ≤ 2^k` for `n > 0`, monotonicity, and
  `ceilLog2 (T*Q) ≤ ceilLog2 T + ceilLog2 Q`.
* `LayeredSchedule T Q I`: a uniform-width finite-horizon time-indexed
  transducer with phase-dependent `step`/`out` and one initial state.
  `freeClockBits L = ceilLog2 Q`.
* `unfoldMachine M y0 T`: the time-indexed unfolding of an ordinary
  time-invariant `Machine m I`.  `unfoldMachine_realizes` proves it matches
  the time-invariant machine on all words of length at most `T`.
* `phaseMachine L`: a time-invariant machine carrying the phase in its state
  (`Fin T × Fin Q` encoded in `Fin (T*Q)`).  `phaseMachine_realizes` and
  `phaseCarry_achievable` prove behavior recovery at horizon `T` with
  `phaseCarryStates L = T * Q` states and `phaseCarryBits L = ceilLog2 (T*Q)`.
* `clockPortMachine L`: a `Q`-state time-invariant machine over input alphabet
  `Fin T × I`, where the environment supplies the phase through an explicit
  clock port.  `clockPortMachine_run` / `clockPortMachine_realizes` recover
  the layered output trace on phase-labelled event streams.  Under the
  declared accounting, `clockPortBits L = ceilLog2 Q + ceilLog2 T`
  (`Q` state bits plus `ceilLog2 T` phase-label bits), and
  `freeClockBits L ≤ phaseCarryBits L ≤ clockPortBits L`.
* `chainSchedule T` / `chainMachine T`: transient chain trace `0^{T-1}1` on
  a one-symbol alphabet.  Every free-clock layer has one state (`0` bits),
  every time-invariant realization needs at least `T` states
  (`chain_lower_bound`), and `chainMachine T` attains `T` states.  Hence
  `chainSchedule_minimalStates` gives exact `T`, `chainSchedule_minimalBits`
  gives exact `ceilLog2 T`, and `chainSchedule_clockCost_separation` /
  `twoPhase_clockCost_separation` record the separation (0 vs 1 bit at
  `T = 2`).

## Scope caveats

* `LayeredSchedule` declares a uniform per-layer state capacity `Q`; it does
  not formalize arbitrary nonuniform layer widths or Round-6 residual
  quotient minimization.  `T * Q` is the explicit phase-tagging construction.
* `RealizesSchedule` compares behavior only on input words of length `≤ T`
  from a single declared initial state.
* `clockPortBits` treats the explicit clock port as `T` distinguishable
  phase labels costing `ceilLog2 T` bits.  This is a declared interface
  accounting convention, not a lower bound on all clock/protocol encodings
  and not a runtime bound.
* No Mathlib, no `sorry`, no `admit`.  `#print axioms` reports only
  `propext`, `Classical.choice`, `Quot.sound` (or none) for the main
  theorems.

## Reproduction

From the repository root:

```sh
lake -d proofs/lean build Round7
python3 -m pytest -q tests/test_round7_lean.py
```
