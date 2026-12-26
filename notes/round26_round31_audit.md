# Round 31 Audit

Baseline: clean approved Round-30 commit
`141badebba4cd7309f5813a6e07a44137e552f8e`.

## Local and independent coverage

- Lane `python3 -m experiments.round26_round31.run_all`: 4/4 checks pass
  (`guard_criterion`, `complexity_measurements`, `duplicate_boundary`,
  `certificate_verifier`).
- Guard criterion: exhaustive quotient-dedup `k=2,A=2,R_raw=2` all-output
  domain has 6,012 specs, 3,052 marginal-feasible; GC-true 2,760 equals jointly
  feasible 2,760 with zero mismatches; `m_i=1` corollary 400/400; 60 generated
  held-out specs (seed 31337) zero mismatches; calibration/positive product
  certificate independently verified. Independent workers additionally swept
  R=3,A=2 all-output (130,292 marginal tested, 0 mismatches), R=4,A=1 (3,552
  specs, 0), R=5,A=1 (17,268 specs, 6,388 tested, 0).
- Complexity: corrected exact bounds and parameterized classification; tight
  all-candidate constructions R3=7, R4=15; measured candidate counts,
  option products, pruning ratios and cutoff ratios recorded; no unsupported
  efficiency/asymptotic/inherent lower-bound claim.
- Boundary: congruent quotient instance (2,1)->(1,1); strict noncongruent
  duplicate instance (2,3) with view replacement profile (2,2) and other
  component unchanged; dead-state minimal witness Round28 (2,2) accepted vs
  Round30 rejected with equal frontiers. Independent worker sweep: 6,852
  quotient-unique specs, 912 divergences, all dead-state padding, 0 state/bit
  frontier mismatches, all 912 witnesses verified.
- Lean `CausalCanonicalViewSupport.lean`: 47 theorem/lemma declarations,
  direct compile rc=0, no forbidden tokens/custom axioms, standard axioms only,
  theorem map 47/47, nonvacuous C3 exact-support instance.
- Verifier: reconstructs residual quotient/candidates/marginal options from
  original Spec; valid guard/complexity/boundary certificates pass and 11
  deliberately corrupted fields are rejected.
- Provenance: 19-record source ledger (13 inherited Round-30 verified records +
  6 new metadata-level complexity/asynchronous-synthesis records with caveats),
  conservative novelty matrix, additive Round-30 secondary errata note;
  Round-30 authoritative artifacts unchanged.
- Open scopes: arbitrary k≥3 closed-form guard condition (general exact solver
  criterion applies; pairwise projections insufficient); inherent complexity
  lower bounds beyond exact search-space bounds/tight candidate construction;
  cutoff 2^R tightness/asymptotics; full algorithmic completeness theorem in
  Lean.

Final verification gates: Round-31 checker PASS (4 checks, 9 claims, 19
sources, 47/47 Lean declarations/statement checks, 0 untracked after commit);
preserved Round-26/27/28/29/30 checkers PASS; Round-31 contract pytest PASS;
`REPRO_JOBS=16 bash tools/reproduce.sh --quick` exit 0 (parallel pytest 4810
passed across 431 files, Lake builds, theorem_count=180 overall=PASS,
manifests verified; log `notes/round26_round31_quick_gate.txt`); clean pushed
tree recorded at final commit. Independent worker coverage is documented in
`notes/round26_round31_workers.md`.
