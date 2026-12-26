# Round 28 Independent Audit Record

Independent read-only audit was performed by a fresh worker agent with shell
access (not the implementation path) against baseline
`ea1768829859116946d449eb31ac07afbc99b9aa`. A second adversarial model worker
reported C1/C2/E4/E5 and E1–E3; those are summarized and recomputed in
`notes/round26_round28_adversarial.md` and the `adversarial_counterexamples`
check.

## Audit verdict

**Scientific/model/Lean/lab/source content: PASS; no P0/P1 mathematical
defects.** The audit's only failing item was the pending finalization record:
the missing `notes/round26_round28_audit.md` made
`tools/check_round26_round28.py` and the contract test fail until this note
and final hashes/commit/quick gate are completed. No false claim was found.

## Independently executed gates (before final note/commit)

* `python3 -m experiments.round26_round28.run_all` — deterministic; 7/7
  checks then; results byte-identical; now 8/8 after adding adversarial
  counterexamples.
* `tools/check_round26_round27.py` — PASS (diff_paths 19, root rows 5655).
* `tools/check_round26_all.py` — PASS. `tools/check_round26_lean.py` — PASS
  (4 modules, 36 theorems).
* Lean compile of `round26_metadata/Round28/CausalDistributedRealization.lean`
  — rc 0; 41 declarations; no forbidden tokens; all 41 depend only on
  `{propext, Classical.choice, Quot.sound}`; 7 key statement checks pass;
  theorem-map 41/41 names match; non-vacuous parity instance verified.
* Root `claims.tsv` byte-identical to baseline; all additions in allowed
  Round-26/27 prefixes; Round-1–27 tracked artifacts untouched.

## Independently recomputed numbers matched

Parity separation: `(1,1)` 16/16, `(1,2)` 144/144, `(2,1)` 144/144 excluded;
`(2,2)` 1296 candidates, 2 feasible, 0 direct-quotient, 2 refinements, reach 4,
bits `(1,1)`, first witness canonical index 593; all exclusion digests
recomputed. Protocols residual 4/4/2/1, bits `(1,1)/(1,1)/(1,1)/(0,0)`.
Locality six rows matched. Four cross-check instances main=independent;
criterion vs direct BFS 0 mismatches over 1296 parity candidates (and 0 over
additional output/availability/shared cases in the audit's independent code).
Held-out k3 masks profiles `(2,1,1),(2,2,1),(2,2,2),(1,2,2)`, reachable
`2,4,8,4`. Round-27 calibration values matched. Six-event downsets 12,
linear extensions 12, local profile `[7,7]`, reachable 12, protocol classes
12/12/12/1, no-action output language 12, silent profile `(1,1)`.

## P1 findings closed in finalization

* P1-1 audit record/hash contract fixed by this note and refreshed manifest.
* P1-2 final cleanliness/quick gate: `REPRO_JOBS=16 bash tools/reproduce.sh
  --quick` is run on the final tree; all files are committed and pushed with
  clean `HEAD == origin/main`; R28DST-12 evidence updated accordingly.

## P2 findings addressed

* Numerical wording corrected: product budgets `(1,2)`/`(2,1)` **attain**
  the naive product bound `R=2`, they do not exceed it; manuscript no longer
  says all 1296 `(2,2)` candidates are feasible.
* Raw witness networks persisted in `results.json` for parity, protocol
  comparison, locality Pareto witnesses, and the six-event local network;
  R28DST-11 wording updated to distinguish persisted key witnesses and
  deterministic reproducible enumeration/witness construction for generated
  cases. Infeasible profiles retain full checked counts and SHA-256 digests.
* Generated held-out suite regenerated to retain only nontrivial `Q≥2` cases
  (six accepted after 17 attempts; residual classes `[2,2,2,2,4,2]`).
* Claim R28DST-02 clarifies cardinality bounds are conditional on
  `Realizes`; Lean network is documented as two-component participant-mask
  model; protocol/source typos and minor wording corrected; source notes align
  STTT DOI and section references.

## Adversarial counterexamples

C1/C2/E4/E5 are now exact checks and E1–E3 resolved as criterion hypotheses
in `notes/round26_round28_adversarial.md`. All satisfy the objective's
requirement to resolve or qualify every reported counterexample.

## Disposition

All substantive audit checks pass, both P1 items are closed, and all P2
precision/documentation items addressed. Remaining open research directions
(general k-component Lean formalization, unbounded/asymptotic local-memory
laws, channel/protocol lattices, six-event exhaustive local minimality,
external specialist review) are explicitly non-blocking future work.
