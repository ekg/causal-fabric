# D4 — Logical viability vs. selection mechanisms

Lane: independent adversarial formalization (Stage 1). Scope: separate predicates routinely
conflated in teleological arguments, with no cosmological or evolutionary-frequency claim.
One file only; no computations.

## 1. Setting (finite, exact)

Fix a finite universe set `U` of candidate structures (laws, rules, transducers, world-histories),
each with a finite description. All predicates below are decidable by exhaustion over `U`; none
is a frequency claim unless a measure is explicitly supplied.

- Admissibility constraint `L ⊆ U`: defined by local syntactic/consistency conditions.
- Realization map `R`: from allowed constructions to boundary relations (transducers).
- Retention kernel `K`: population-to-successor-population distribution, given a
  mutation/inheritance kernel `M` and a persistence weight `w`.
- Universe measure `μ`: a probability distribution on `U`, supplied as a modelling assumption.
- Observation predicate `O ⊆ U`: "an observer of the specified type exists and records the
  specified evidence".

Nothing in the structural/cost programme (transducer relations, ranks, prices) requires `μ`,
`K`, or `O`. This note fixes which claims need which of them.

## 2. Viability predicates (exact, finite)

Define seven distinct predicates on `u ∈ U`; write `V_i(A)` for the claim that every `u` in class
`A` satisfies `V_i`.

- `V1` (typing): `u` is well-formed under the local constraints.
- `V2` (satisfiability): `u` satisfies all admissibility constraints; `V2(u) ⇔ u ∈ L`.
- `V3` (boundary realizability): boundary relation of `u` lies in `im(R)` under a stated
  allowed-construction class.
- `V4` (dynamical closure): `u` admits a nonempty invariant subset under a stated update.
- `V5` (differential persistence): in a specified population process `(M, w)`, persistence
  weight `w` is higher on candidates carrying trait `τ` than on those not carrying it.
- `V6` (cumulative selection): iterating `K` yields monotone expected change in mean trait in
  a stated direction; requires variation, heritability `h > 0`, and `V5`.
- `V7` (measure/typicality): `μ(A) ≥ 1-ε` (or `μ_obs(A) ≥ 1-ε`) for stated `μ`, `ε` and,
  when subscripted, observation predicate `O`.

Exact logical relations (only these hold in general):

- `V7 ⇒ V2` *only under the support assumption* `supp(μ) ⊆ L` (or `μ_obs` restricted to `O`).
- `V6 ⇒ V5` by construction (heritability and differential persistence are premises).
- `V5 ⇒ V1` for candidates in `U`, trivially; `V5` says nothing about `V2` outside `U` or
  about `V3` at a fixed boundary.
- `V2`, `V3`, `V4` are pairwise non-nested: feasibility, boundary realization and closure are
  independent; falsity of one does not decide another.
- `¬V2(u)` ("excluded") is a *necessary* exclusion filter; it never entails `V2`, `V3`, `V4`,
  `V5`, `V6` or `V7` for anything. Exclusions are not generability.

Vocabulary: bare "viable" is ambiguous and must be indexed (`V2`-viable, `V3`-viable, ...).
"Evolutionarily viable" is `V5`/`V6`, not `V2` or `V3`.

## 3. Selection without cosmology

`V5`/`V6` are statements about a finite population process; they can be proved, refuted or
simulated inside a finite carrier with no reference to the actual universe. Premises are
independent and each must be stated:

1. *Variation*: at least two traits occur in the population.
2. *Heritability*: `h > 0`; `M` transmits the trait with nonzero fidelity.
3. *Differential persistence*: `w` differs by trait (`V5`).
4. *Retention/reproduction*: a successor population is formed from persisted candidates.

Drop (2): selection cannot accumulate; drop (3): no change in trait mean; drop (1): no degrees
of freedom. Each omission is a counterexample model, not a metaphor. Note `V5` does not require
reproduction of *universes*; a finite population with a retention kernel satisfies it.

## 4. What can be claimed without cosmic reproduction

- **Conditional impossibility (`¬V3` / `¬V2` on a class)**: no construction in class `A` realizes
  boundary relation `T`. Finite universal statement; needs explicit `A` plus proof or exhaustive
  certificate; no `μ`, `K`, or `O`.
- **Existence (`V3`/`V2`)**: explicit witness construction plus exact verification.
- **Cost lower bound**: every realization in `A` consumes resource `≥ r`; universal, finite,
  parameterized by the allowed-construction class.
- **Robustness**: the invariant persists under a named perturbation family.
- **Selection-conditional (`V6`)**: "if `(M, w)` has `h > 0` and `V5`, expected trait mean
  increases". A theorem about the finite process, not about any real history.
- **Measure-free typicality**: "for every `μ` supported on `L` with `μ(u) > 0`, ..." or the
  uniform measure on an explicitly named finite set.

Claims that *require* `V7` (hence `μ` and `O`): "life/structure is likely", "our universe is
typical", "selection must have produced `u`", "trait `τ` is probable among realizations", "the
mechanism suffices for an indefinite future". The last additionally conflates finite-time `V5`
with a limit claim.

## 5. Avoiding anthropic / selection bias (exact failure modes)

- `B1` *exist ⇒ selected*: inferring `V5`/`V6` from `V2` or from actual existence of `u`.
- `B2` *retrospective fitness*: defining `w` after seeing `u`, so it applies only to observed
  candidates; `V5` must be definable before conditioning on `O`.
- `B3` *observation conflation*: reporting `μ_obs(A) = μ(A∩O)/μ(O)` as if it were `μ(A)`. Only
  valid `μ`-claim is that identity plus stated `μ`, `O`.
- `B4` *reference-class gerrymandering*: changing `U` across arguments so measures appear
  concentrated; fix `U` before measure comparisons.
- `B5` *arena bias*: restricting `U` to candidates reachable from one initial condition and
  calling the reachable set "viable"; reachability is a `V4`-type claim, not `V2`.
- `B6` *extrapolation*: turning a finite-time differential into an asymptotic "will persist"
  claim; that needs a limit theorem with hypotheses, not data.
- `B7` *negative-to-positive*: concluding generability from failure of exclusion tests.

## 6. Theorem targets (statements + obligations)

- **T1 (`V2` ⇏ `V5` separation)**: finite `U`, `L`, `(M, w)` with `L ≠ ∅` and no trait having
  positive fitness differential. Obligation: explicit table.
- **T2 (`V3` ⇏ `V4` separation)**: a boundary relation in `im(R)` with no nonempty closed
  invariant set, and a closed set not in `im(R)` under stated classes. Obligation: two witnesses.
- **T3 (finite selection theorem)**: exact rational statement that `h > 0` and `V5` on a finite
  population imply nonnegative (or positive, with drift bound) expected change of mean trait.
  Obligation: Price-style identity plus finite-population expectation bound.
- **T4 (anthropic conditioning lemma)**: finite `U`, `μ(O) > 0` ⇒ `μ_obs(A) = μ(A∩O)/μ(O)`;
  there is a 3-element `U` with `μ_obs(A) ≥ 1-ε` and `μ(A)` arbitrarily small. Obligation:
  explicit triple; concludes typicality claims need `μ` and `O` as data.
- **T5 (no measure from support)**: two measures on the same finite `U` with opposite verdicts on
  the same nonempty admissible set; hence `L ≠ ∅` and `E ≠ ∅` alone decide no `V7`.
- **T6 (necessity of inheritance)**: `M` that fully randomizes the trait each step keeps expected
  trait mean at baseline under `V5` weights; heritability premise is load-bearing.
- **T7 (exclusion completeness, conditional)**: characterize when a family of `¬V2` tests is
  complete for finite class `A` (`E = U \ L`); give a small class where exclusion leaves a
  non-generable remainder.

## 7. Placement in the project

- Lanes 3 (tensor geometry/bounds) and 6 (transducer) produce `¬V3` and cost statements; these
  are universal, measure-free, unaffected by selection reasoning.
- Lane 5 (ring atlas) supplies finite `U` and exact rule families; the natural testbed for T1,
  T2, T6, T7 at small `N` by exact finite enumeration over stated rules.
- Lane 10 (frames/wiring) fixes the allowed-construction class `A`; every `¬V3` claim must name
  `A`, since viability is relative to the declared free operations.
- No docking with `V7` claims in Stage 1; that form is out of scope.

## 8. Findings

- `V2`–`V6` form a shallow implication structure, not a chain: only `V6 ⇒ V5 ⇒ V1` and
  `V7 ⇒ V2` (given support) hold. "Viable" without an index is under-determined.
- Exclusion criteria (`¬V2`) have zero positive inferential force for generability: they can
  refute a universal realization claim but cannot establish one.
- Selection (`V5`/`V6`) is a finite population-process predicate, fully independent of cosmic
  reproduction; no cosmological premise is needed to state or prove it.
- Only `V7` claims require `μ` and `O`, and they are exactly the claims the project does not make.

## 9. Surprises

- Differential persistence is definable from the retention kernel alone, even without
  replication of the carrier; "reproduction" is not a primitive of the formalization.
- The strongest statements the project can make (`¬V3`, cost bounds, `V6` conditionals) are all
  measure-free; measure-laden statements are epistemically weakest, not strongest.
- A finite-time differential does not imply persistence by definition; `V5` to a limit statement
  is an extra theorem, not an interpretation.

## 10. Open questions

- What is the finite analogue of heritability `h` for transducers whose boundary ports carry the
  transmitted information? Is there a canonical observable trait on boundary relations?
- Does `V3` for ring-atlas families admit an exact decision procedure beyond brute force, e.g.
  meaningful rank or matroid obstructions?
- Can `V6`-type statements be made resource-bounded inside the frame/wiring model, becoming
  theorem targets rather than conditionals?
- Is there a measure-free typicality notion (e.g. domination under all `μ` with fixed support
  and positive weights) that rules out structures without choosing `μ`?
- Do `V2`-admissible but `V3`-unrealizable and `V3`-realizable but `V5`-unpersistent rules both
  exist in a finite ring-atlas sample? (Conjectural; needs exact enumeration.)
