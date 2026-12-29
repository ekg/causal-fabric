# D5 — Exact finite enumerator for minimal computational worlds (Stage 1)

Status: design note. No implementation, no numbers, no claims yet. Everything
below is a specification to be built and audited in Stage 2. Label claims
accordingly (`conjectural` until the enumerator runs; `refuted` if a control
fails).

## 1. Object of enumeration

A **finite computational world** is `W = (S, A, T)`:

- `S`: finite state set, `|S| = n`, unlabeled (no intrinsic state names).
- `A`: finite intervention alphabet, `|A| = m`, labeled (interventions are named).
- `T`: deterministic action map `T: S × A -> S`, represented as `m` functions
  `T_a: S -> S`. Nondeterministic worlds (`R ⊆ S × A × S`) are a second,
  explicitly flagged layer, never mixed into the deterministic counts.

Why this object: it is the smallest setting in which persistence, repair,
generativity and intervention are all definable exactly, with integer/Fraction
values and no numerical tolerance. A causal event system (finite event set with
a causal partial order and a local update function) is recovered as the special
case where a world is built from event types plus a dependency order; Stage 1
enumerates `T` only and states that boundary so the event-system extension is
not smuggled in.

## 2. Structural decomposition (exact, no dynamics yet)

For `W`:

- `End(W)`: the union of states lying in some strongly connected component of
  the directed graph `{(s, T_a(s)) : s ∈ S, a ∈ A}` that contains a cycle
  (a *recurrent end-component*; `End(W) = ∅` is possible).
- `Basin(W) = S \ End(W)`; reachability is over the same graph.
- `Bisim(W)`: coarsest partition of `S` that is a congruence with respect to
  every `T_a` (behavioral equivalence, inputs observed). `Iso(W)`: orbit under
  `S_n` relabeling. Both are computed, both are reported: `|S| / |Bisim(W)|` is
  an explicit "wasted state" count and must not be confused with `|S| / |Iso|`.

## 3. Signature (all values exact)

Each entry is an exact integer or `fractions.Fraction`; no float appears anywhere.

1. `persistence = |End(W)| / n` (Fraction, denominator `n`).
2. `repair_depth` = `max_{s ∈ S} d(s, End(W))` with `d = ∞` if unreachable and
   `0` when `s ∈ End(W)`; reported as `int` or the literal `"inf"`.
3. `generativity = |⟨T_a : a ∈ A⟩|` (size of the transformation monoid generated
   by the `T_a`, an exact integer bounded by `n^n`). This is a *semantic*
   quantity: two worlds with equal monoid size expose the same set of net
   effects of finite intervention words.
4. `intervention_sensitivity` = fraction of pairs `(s, {a, a'})` with
   `T_a(s) ≠ T_a'(s)`, over `n · C(m, 2)` (Fraction, `0` when `m < 2`).
5. `bisim_quotient = |Bisim(W)| / n`, `iso_waste = |S| / |Iso(W)|` (Fraction = 1).
6. `stratum = (n, m)`, plus `is_deterministic`, `is_trimmed` (`Basin = ∅`).

Signature is a function on isomorphism classes: this is checked, not assumed
(§6, test C3). Persistence and repair depth are graph-determined and are *not*
independent predictors — they are carried because the project asks for exact
joint tables and minimal-`n` witnesses, not because they are proposed as new
scores.

## 4. Canonical labeling and quotienting

Primary quotient is isomorphism (states unlabeled, inputs labeled):

- **Canonical form** `CAN(W)`: individualization-refinement (partition the
  states, refine by multisets of `T_a`-successor classes, individualize one
  state of the first non-singleton cell in a fixed order, recurse) and take the
  lexicographically minimal adjacency bitstring over the resulting leaves.
  `CAN(W) = (n, m, bits)`. Two worlds are isomorphic iff `CAN` is equal.
- **Canonical augmentation at generation**: worlds are generated in `CAN`
  order — a new world is accepted only if it is its own canonical rep, so each
  isomorphism class enters the enumeration once. Every rejected duplicate is
  counted (`duplicate_skips`).
- Secondary quotient `Bisim(W)` is computed for reporting; the enumeration
  itself is over `Iso`, not `Bisim`, so behavioral collapse is visible rather
  than hiding classes.
- World identity for output is `sha256(CAN(W))`; the canonical bitstring itself
  is stored for every class so the certificate is checkable without trusting
  the hash.

## 5. Search caps and completeness accounting

- Enumerations are parameterized by `(n, m)` with hard caps: `n ≤ 5`, `m = 2`
  (full); `n = 6`, `m = 2` only if the node budget passes, always reported as a
  *partial* run.
- Budget counters (all exact integers, logged): `candidate_worlds`,
  `canonical_classes`, `refine_calls`, `duplicate_skips`, `aborted_at_cap`.
- A run is `complete=true` only when `aborted_at_cap=false` and the orbit-sum
  check in §6 (C1) passes. A capped run is never summarized in the same table
  as a complete run; partial rows carry `complete=false` in the JSONL.
- No sampling is permitted. If a level is out of budget, the level is reported
  as not enumerated.

## 6. Controls (must all pass before any table is emitted)

1. **static** — `T_a = id` for all `a`: `persistence = 1`, `repair_depth = 0`,
   `generativity = 1`, `intervention_sensitivity = 0`.
2. **periodic** — single `n`-cycle (one fixed `a`, second `a'` unused):
   `persistence = 1`, `repair_depth = 0`, `generativity = order of the cycle
   permutation = n` when the cycle is primitive, `|Bisim| = n`.
3. **noisy / non-repairable** — a state mapping into a sink outside `End`:
   `repair_depth = "inf"` for that state, `persistence < 1` exactly.
4. **generative** — a pair of transformations generating the full transformation
   monoid on `n` points: `generativity = n^n` (known value, exact).
5. **repairable** — one absorbing recurrent component with nonempty basin
   (`0 < persistence < 1`), finite `repair_depth ≤ n − 1`.
6. **degenerate** — `n = 1`: all invariants at boundary values; `m = 1`:
   `intervention_sensitivity = 0`; `End = ∅`: `persistence = 0`.

Any control failing is a blocker: the enumerator emits no classification table
until it is fixed, and the failure is recorded as a contradiction, not tuned away.

## 7. Outputs and certificates

Per isomorphism class, one JSONL record:
`{sha256_can, can_bits, n, m, deterministic, signature{...}, |Bisim|, |Iso|, complete}`.

Derived tables: histogram of signatures per `(n, m)`; minimal-`n` witness table
(signature → smallest `n` and one canonical rep); collision table (distinct
canonical reps sharing a signature) — the collision table is the honest check
that no signature is being sold as an identifier.

Certificates, each independently checkable:

- **C1 (orbit sum)**: for each complete `(n, m)`, `Σ_classes |S_n| / |Aut(class)|`
  equals the closed-form count of labeled worlds; exact integer arithmetic.
- **C2 (canonicality)**: for every class with `n ≤ 5`, brute-force all `n! ≤ 120`
  permutations and assert none yields a smaller bitstring.
- **C3 (invariance)**: for every class, all brute-forced relabelings give the
  identical signature tuple.
- **C4 (independent definition)**: for `n ≤ 3`, recompute acceptance predicates
  (recurrent, repairable, generative) by direct bounded simulation of words up
  to the cut-off and assert agreement with §3.
- **C5 (rational exactness)**: every signature field is `int` or `Fraction`;
  assert no float in the JSONL; denominators divide the documented values.

## 8. Performance and correctness audit plan

- Log per level: wall time, `candidate_worlds`, `canonical_classes`,
  `refine_calls`, peak memory. Report growth ratios between consecutive `n` —
  descriptive only; a two-point ratio is not an exponent.
- Separately time canonical labeling vs invariant computation, since the
  canonicalizer is expected to dominate (`|S_n|` worst case).
- Determinism audit: two runs with the same seed and same caps produce
  byte-identical JSONL (`sha256` of the file logged); a third run with caps
  halved must either abort cleanly (`complete=false`) or produce exactly the
  same complete set.
- Correctness audit is §7's five certificates; a matrix of {control, certificate}
  results is stored, and re-run of C2/C3 at `n = 6` is marked *sampled with
  fixed seed* and labelled numerically supported, not proved.
- Known limitations recorded up front: isomorphism quotient only over state
  relabelings (input renaming is not quotiented, deliberately, since
  interventions are named); nondeterministic worlds enumerated separately;
  causal event systems not enumerated in Stage 1.

## 9. Findings

- The signature separates the six controls at `n ≤ 3` by construction of the
  definitions; the enumerator's job is the *joint* distribution and minimal-`n`
  witnesses, and the collision table.
- `persistence` and `repair_depth` are functions of the directed graph of `W`,
  and `generativity` is the monoid size; none of these is an independent
  predictor of realizability cost. The enumerator therefore produces exact
  finite tables, not a ranking (see project rule on algebraically determined
  metrics).
- `bisim_quotient` is the only field that can shrink the state set without
  changing behavior, so it is the natural bridge to the causal-state quotient
  baseline; the enumerator reports it but does not score it.

## 10. Surprises (candidate, to be confirmed or refuted by the run)

- Conjecture S1: for `m = 2`, `repair_depth < ∞` worlds exist whose `End` is a
  single fixed point, so repairable and periodic are strictly separated classes
  already at `n = 2`. (Check at first run; record as confirmed/refuted.)
- Conjecture S2: `generativity = |⟨T_a⟩|` and `intervention_sensitivity` are
  not monotonically related — large monoid size with zero one-step sensitivity
  on some state. (Check; do not report until verified.)

Both are labelled `conjectural`; a single counterexample refutes them and is
kept as a result.

## 11. Open questions

- What is the smallest `n` for which two non-isomorphic worlds share all six
  signature fields and have different `Bisim`? That is the honest first
  question for whether the signature is informative at all.
- Does `iso_waste = |S| / |Iso|` ever exceed 1 at `n ≤ 5` for a trimmed world,
  i.e. are there rigid minimal worlds? (Expected: rigid worlds exist already at
  `n = 3` with `m = 2`; to be checked.)
- How should nondeterministic worlds (`R ⊆ S × A × S`) be canonically labeled?
  Our canonicalizer is deterministic-only; extending it to relations requires a
  different refinement rule and is deferred, not hidden.
- How does the enumerator lift to causal event systems with a partial order of
  events, where the correct equivalence is not state relabeling but a
  pomset/event-structure isomorphism? Deferred to a companion lane.

## 12. Deliverables for Stage 2

- `experiments/d5_enumerator/`: canonicalizer, signature module, control suite,
  certificate scripts, JSONL output, budget logs.
- `notes/sustained_organization/stage1/independent_lanes/D5_*_results.md` with
  exact tables, certificates passed/failed, and conjecture outcomes.
- Each claim in `claims.tsv` tagged proved / independently reproduced / refuted /
  conjectural. No numeric exponent claimed from the sizes enumerated.

## 13. Method notes

- Tooling must be pure integer + `Fraction`; no SVD, no numerical tolerance.
- Every world is stored as its canonical bitstring; every count is reproducible
  from that bitstring alone.
- If the node budget forbids `n = 6`, say so and report the obstruction rather
  than downsampling; a partial enumeration is not a basis for a scaling claim.
