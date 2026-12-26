# Exact Joint Support-Cover Synthesis for Finite Availability Specifications

*Round 30 working manuscript. Additive to preserved Rounds 1–29; baseline commit
`71970a56bcbf562932b95a81a8696ef1a38ad443`.*

## Abstract

We give a constructive inverse theory for finite deterministic availability
specifications. A local implementation state is characterized by its **exact
support**: the set of specification residual classes that co-occur with that
local state in reachable joint configurations. We derive necessary local
support conditions—initial-closure containment, output consistency, closure
under nonparticipant successful actions, private-action readiness constancy,
and transition-target support containment—and prove that they alone are not
sufficient. A jointly reachable configuration closure with an exact
refinement map adds the missing guard/refusal correlation and yields a
necessary-and-sufficient finite realization criterion that allows reachable
implementations to refine global residuals rather than assuming direct
quotient factorization. The criterion is implemented as an exact
support-family solver that assigns local transition targets on demand, not by
enumerating complete local transition tables as the primary search. An
independent verifier reconstructs residual quotients, candidate supports,
initial closures, transition obligations and joint constraints directly from
the original specification and rejects corrupted certificates.

We establish exact finite counterexamples to marginal support reasoning and to
simultaneous attainment of independent component minima, and a parametric
shared-action chain law: for every `k≥2`, `L≥2`, the shared single-action chain
of length `L` has local marginal minimum 1 in every component, while its joint
Pareto frontier is exactly the `k` mutually incomparable unit profiles `(L in
one component, 1 elsewhere)`, so component minima cannot be attained
simultaneously and no unique componentwise-minimal profile exists: all k frontier profiles share total k+L-1. We compute exact
unrestricted Pareto frontiers within the Round-29 `2^r` cutoff for several
nontrivial multi-residual cases, independently verify and reproduce the
six-event `[6,6]` optimum via an exhaustive 26-subset cover lower bound plus a
replayed 6×6 witness, and cross-check the joint-cover solver against
independent Round-28 exhaustive bounded local-table synthesis on adversarial,
shared-action, `k=3`, and generated held-out cases. Lean formalizes the
arbitrary-`k` support refusal equivalence, participant transition containment,
nonparticipant closure, refinement-to-trace realization, and a nonvacuous
shared-action collective-refusal instance. Additive errata correct stale
Round-29 partition-only prose without rewriting historical files.

## 1. Model and exact supports

Fix a finite component set `ι` (`|ι|=k≥2`), finite action set `A`, finite
residual set `R` of the reachable residual quotient of a deterministic
availability specification, initial residual `q0`, participant predicate
`part : A × ι → Bool` (nonempty participant set per action), enabled mask
`mask : A × R → Bool`, total transition `nxt : A × R → R`, and component
outputs `obs : ι × R → Bool`. The availability specification is total: a
disabled action stutters (`mask a q = false ⇒ nxt a q = q`).

A **finite local realization** consists of finite sets `S_i`, initial local
states `s0_i`, local outputs `out_i : S_i → Bool`, and partial local guards
`step_i : S_i × A ⇀ S_i` for actions involving component `i`. A global
configuration `c = (c_i)` is a tuple of local states. Action `a` is globally
enabled at `c` iff every participant has a local successor; firing updates
participants and leaves nonparticipants unchanged; a disabled action is a
global self-loop. There is no global clock, simultaneous global update, or
free scheduler in the model.

**Profile convention.** A profile `(n_i)` counts *reachable* local states:
every local state must have nonempty exact support (equivalently, every local
state occurs in at least one reachable global configuration). Local states
that never occur in any reachable configurations are *dead* and are excluded
by the bounded exact-support criterion; dead states are removable and cannot
improve a Pareto-minimal budget. This convention is explicit because an
arbitrary tableau-style realization could otherwise include unused rows.

A **refinement map** `ρ` assigns to each reachable global configuration a
specification residual class such that (`Refines` in Lean):

1. `ρ(init) = q0`;
2. component outputs equal `obs_i(ρ(c))` on reachable configurations;
3. `mask_a(ρ(c)) = true` iff `a` is globally enabled at `c`;
4. firing action `a` commutes with the residual update:
   `ρ(fire(c,a)) = nxt_a(ρ(c))`.

For a reachable configuration `c` and local state `s`, define the **exact
support**

`supp_i(s) = { q ∈ R : ∃ reachable c, c_i = s and ρ(c) = q }`.

Every support is nonempty for reachable local states (and we restrict to
reachable states in Pareto minimization). The central inverse problem is to
characterize which finite support families can arise and to synthesize local
machines from them.

## 2. Local support obligations and joint correlation

For any exact-support realization, the following necessary conditions hold:

* **Output consistency.** `obs_i(q)` is constant over `q ∈ supp_i(s)`, since
  all such residuals co-occur with the same local output.
* **Initial closure.** The closure `X0_i` of `q0` under successful
  actions not involving `i` is contained in the initial support
  `supp_i(s0_i)`.
* **I-closure.** For `a` not involving `i`, if `q ∈ supp_i(s)` and
  `mask_a(q)=1`, then `nxt_a(q) ∈ supp_i(s)`: component `i` does not change
  while a nonparticipant action fires.
* **Private readiness constancy.** If `a` is private to `i`, `mask_a(q)` is
  constant over `q ∈ supp_i(s)` (local readiness determines global readiness).
* **Forced local guard.** Write `Step_i(X,a) = cl_i({nxt_a(q) :
  q∈X, mask_a(q)=1})`, where `cl_i` closes under successful actions not
  involving `i`. If `Step_i(X,a)` is nonempty, `T_i(a)(s)` must be defined to
  a state `t` with `Step_i(X,a) ⊆ supp_i(t)`. Conversely a support with empty
  `Step_i(X,a)` can canonically have undefined guard.
* **Local readiness formula.** Canonically, participant `i` is locally ready
  for `a` at support `X` iff `X` contains a residual `q` with `mask_a(q)=1`.

These local conditions are necessary for every reachable realization (with
profile entries counting reachable local states) but—crucially—are
**not sufficient**. The candidate family also satisfies `⋃_i supp_i(s_i) = R`:
this cover condition is included in the solver's local-family filter and is
implied by closure of the reachable joint set `J` and exact support projection
onto the reachable quotient `R` (every residual is reached by some mask-1
word). Given a family of supports satisfying them, a global
configuration `c` has support intersection `⋂_i supp_i(c_i)`. The actual
residual `ρ(c)` is one element of that intersection; a joint matrix of
marginal possibilities would allow arbitrary combinations and does not encode
which configuration co-occurs with which residual. The missing conditions are:

* **Joint reachability.** There is a reachable set `J` of pairs
  `(q, c)` containing `(q0, init)` and closed under enabled actions using the
  chosen local transitions.
* **Exact support projection.** Each `supp_i(s)` is exactly the set of `q`
  occurring with local state `s` in some pair `(q,c) ∈ J`.
* **Exact guard/refusal correlation.** For every `(q,c) ∈ J` and action `a`,
  `mask_a(q)=1` iff every participant `i` has `Step_i(supp_i(c_i),a)` nonempty,
  i.e. iff every participant's support contains a mask-1 residual.
* **Nonfunctional refinement prohibition.** The same local-state tuple in `J`
  cannot carry two distinct residual classes (in a minimized quotient, distinct
  residuals have different observable futures).

* **All reachable states used.** Every local state `s` in the declared profile
  occurs in some pair `(q,c) ∈ J`; equivalently its exact support is nonempty.
  Dead local states are excluded (and removable from any budget).

The constructive criterion is: a support-family solver choosing local transition
targets per `(i,state,action)` has a valid realization at profile `(n_i)` iff
there is a reachable closed joint set satisfying the above exact conditions;
the canonical local machine uses outputs constant on supports, guards defined
iff `Step_i` is nonempty, and selected transition targets. The solver performs
this check by DFS over local target choices as successful actions are
exercised, with exact-support and functional-refinement checks. The independent
verifier does not trust solver fields: it rebuilds the residual quotient from
the original specification, reconstructs candidate supports, simulates the
network reachable product with the spec quotient, derives exact supports, and
rechecks local transition/guard obligations and joint consistency.

## 3. Marginal support conditions fail; component minima need not coexist

For the shared single-action chain `chain_spec(k,L)`: residuals
`q0→q1→…→q_{L-1}`, one action involving all `k` components, enabled on
`q0,…,q_{L-2}`, disabled self-loop at `q_{L-1}`, and constant outputs.

* **Marginal reasoning failure.** For every component, a single local state
  with support `R` satisfies all local necessary conditions (cover, initial
  closure, I-closure, Step target containment, output/private readiness). Thus
  each component has marginal minimum 1. But `(1,…,1)` is not jointly realizable
  for `L≥2`: every final residual `q_{L-1}` requires collective refusal by at
  least one component, while a single support `R` contains mask-1 residuals and
  keeps every component locally ready there.
* **Exact Pareto law.** Any realization must have at least one component with
  at least `L` local states: for a component to be locally unready at
  `q_{L-1}`, its state there must not have occurred earlier (otherwise its
  support contains an earlier mask-1 residual), and the deterministic
  single-action orbit produces at most `L` reachable configurations, so no
  realization of the chain needs more than `L` reachable local states in a
  component. Conversely, assigning `L` singleton states `{q_t}` to one
  component and one state with support `R` to every other component realizes
  the spec. Hence dominated profiles are removed and the Pareto frontier is
  exactly the `k` unit profiles with `L` in one coordinate and 1 elsewhere:
  `k` mutually incomparable tradeoff profiles with total states `k+L-1`.
  Independent component minima `(1,…,1)` are never simultaneously attainable
  for `L≥2`.
* There are further small adversarial examples: `seed51` (`R=3`, one shared
  action, output change on component 0) has marginal minimum profile `(2,1)`
  jointly infeasible and Pareto frontier `[(2,3),(3,1)]`; `seed8` (`R=2`,
  one private and one shared action) has marginal `(1,1)` jointly infeasible
  with joint minimum `(2,1)`. A pure guard/refusal gap with no
  nonfunctional-refinement ambiguity is the single-shared-action
  `R=3,A=1,k=2` specification `masks=(1,1,0)`, `step=((1),(2),(2))`,
  `outputs=((0,0),(1,1),(0,1))`: marginal `(2,2)` has one local option per
  component and fails solely by `guard_correlation`, with exact frontier
  `[(2,3),(3,2)]`. These profiles are verified by exact solver witnesses and
  independent verifier replay.

## 3.1 Simultaneous independent component minima

For each component `i`, let `m_i` be the minimum size of a locally valid
support family for component `i` satisfying output consistency, I-closure,
private-readiness constancy, initial-closure containment and `Step_i`
target-support containment (the independent marginal minimum). Then:

**Theorem 5 (exact simultaneous-minima criterion).** A realization with profile
`(m_1,…,m_k)` exists if and only if there are locally valid families `F_i` of
size `m_i` and local target choices satisfying the exact joint-cover criterion
of §2: reachable functional refinement closure, exact guard/mask correlation
`mask_a(q) = ∧_{i∈parts(a)} ready_i(s_i,a)`, and every local state occurring in
some reachable pair. Equivalently, the deterministic exact solver's
`joint_profile_feasible((m_1,…,m_k))` with exact reachable supports is true.
This is a complete decision procedure for simultaneous attainability of the
independent component minima. A simple closed-form corollary is: if all
`m_i=1`, then simultaneous attainment holds iff every action mask is constant
on `R` (a singleton support `R` is ready for every action enabled somewhere, so
a nonconstant mask violates guard correlation); shared chains `k≥2,L≥2`,
`seed51`, `seed8` and the pure-guard `R=3,A=1` example show that `(m_i)` can
fail in general, while `(1,1)` is attained for trivial constant-mask specs.
No claim of a simpler closed-form characterization for arbitrary `k,R` is made.

## 4. Duplicate-support states

The exact characterization and solver retain **multiplicities** in local
support families: two distinct local states of one component may have the same
exact support, and `joint_profile_feasible` exposes a `distinct_only` switch.
We can prove elimination for *congruent* duplicate states and identify the
precise obstruction outside that case.

**Canonical-guard normal form.** In any realization, if a participant `i` has a
support `X` containing a mask-1 residual for action `a`, then `i`'s local guard
for `a` must be defined at that state (the corresponding reachable
configuration is enabled). If `X` contains no mask-1 residual for `a`, setting
the guard undefined cannot change any globally enabled transition: at every
reachable configuration with that local state the global AND-readiness is
already false. Thus every realization can be converted, with identical state
sets, exact supports, reachable configurations and refinement map, into one
whose guards are canonical (`defined iff supp_i(s) ∩ En_a ≠ ∅`).

**Congruent elimination theorem.** In canonical-guard normal form, let `~` be
the greatest equivalence relation on reachable local states within each
component such that `s ~ s'` implies equal exact support and, for every
participating action `a`, both guards are defined iff both are defined and
their targets are `~`-equivalent. Quotienting each component by `~` is
well-defined, preserves all reachable configurations up to the quotient map,
preserves each exact support (no support expansion), and never increases any
component budget. If the refinement map is constant on every quotient fiber,
it descends and the quotient realizes the specification. Thus congruent
same-support duplicate states are always eliminable without increasing other
budgets.

**Theorem 4 (duplicate-support elimination without changing other
budgets).** Let `N` realize a finite availability specification `Q`, and let
component `j` have two local states with the same exact support. Replace
component `j` by the canonical view-set machine `View_j` of Round-29 Theorem 3,
leaving every other component's local states, table, outputs and budget
unchanged. Then the combined network realizes `Q`; every canonical view-set
state `X` has exact support equal to `X`. Indeed, `X` is a closure under
successful nonparticipant actions of a residual reachable with that view state
(or of the initial residual), so every `q ∈ X` is reached with local state
`X`, while the compatible-set criterion gives exact support `⊆ X`. Distinct
view sets therefore have distinct exact supports. Hence duplicate-support
states in any chosen component can always be eliminated without changing any
other component's state budget; the replacement component has `|View_j| ≤ 2^r`
states (its own count may increase or decrease relative to the original, bounded
by `2^r`). If the component's transitions were already congruent on duplicate
supports and the refinement is constant on quotient fibers, the earlier
same-budget congruent quotient applies with no state-count increase at all.


**Exact finite evidence.** The solver keeps multiplicities and has an explicit
`distinct_only` switch. A reproducible bounded search
(`experiments/round26_round30/duplicate_search.py`,
`results.json.checks.duplicate_support_scope`) exhausts the quotient-deduplicated
domain `k=2, A=2`, raw residual count `R=2`, all nonempty participant patterns,
all 16 binary output patterns and reachable models: 6,012 unique quotient
specifications (5,904 with quotient `R=2`, 108 with `R=1`), 63,296 profiles
checked under the `2^R` cutoff, 144 specifications with duplicate local options
and zero specs with a multiset-only feasible profile, zero essential-duplicate
counterexamples and zero layout caps. On calibration specifications (shared
chains `k,L ∈ {2,3}`, `seed51`, `seed8`, collective C3) the multiset and
distinct-only Pareto frontiers are identical. These are exact finite results,
not a proof of universal elimination. An independent exploratory worker
recorded further bounded negative searches (including `A=3,R=3` probes) in
`notes/round26_round30_duplicate_worker.md`; no universal counterexample was
found there either.

## 5. Exact unrestricted Pareto computation

By the Round-29 replacement theorem, every Pareto-minimal profile has
`n_i ≤ 2^r` for `r=|R|`. The Round-30 `unrestricted_pareto` procedure scans
profiles in increasing total local-state weight within this finite cutoff,
skips profiles componentwise at least an already feasible profile, and accepts
each non-dominated profile only when the exact joint support solver plus
independent witness replay succeeds. A full weight layer is dominated by
known feasible profiles, every higher-weight profile is dominated by a profile
in that layer, giving exact termination without an undeclared profile cap.
Computed frontiers (all independently verified):

| case | k | L/R | cutoff | profiles checked | dominated skipped | Pareto state profiles |
|---|---:|---:|---:|---:|---:|---|
| shared chain | 2 | 2 | 4 | 3 | 0 | `[(1,2),(2,1)]` |
| shared chain | 2 | 3 | 8 | 6 | 4 | `[(1,3),(3,1)]` |
| shared chain | 3 | 2 | 4 | 4 | 0 | `[(1,1,2),(1,2,1),(2,1,1)]` |
| shared chain | 3 | 3 | 8 | 11 | 24 | `[(1,1,3),(1,3,1),(3,1,1)]` |
| seed51 | 2 | 3 | 8 | 12 | 31 | `[(2,3),(3,1)]` |
| seed8 | 2 | 2 | 4 | 5 | 8 | `[(2,1)]` |

Bit profiles are the componentwise `ceil(log2)` minima of these state profiles.
The verifier independently checks each frontier profile's down-set minimality
and, given the cutoff `B=2^r` and stopping weight layer `T`, verifies that every
in-cutoff profile not dominated by a frontier witness is infeasible and that
every profile in layer `T` is frontier-dominated (so no higher-weight in-box
profile can be Pareto-minimal). No polynomial efficiency claim is made; search
costs and profile counts are recorded in `results.json` and the independent
frontier audit reproduced all six rows.

## 6. Six-event reproduction and cross-checks

Reconstructing the six-event availability specification gives `R=12`, two
components, and exactly 26 candidate supports per component
(I-closed, output-consistent, private-readiness-consistent subsets). Exhaustive
enumeration of distinct support subsets through size 6 yields zero valid
families for sizes 1–5 (counts `26, 325, 2600, 14950, 65780`; 83,681 families
per component) and five valid families at size 6 (230,230 checked), so every
realization has at least six local states in each component (any multiset
family with ≤5 states has a distinct-support subset with the same coverage and
Step-containment properties). The persisted Round-29 6×6 witness network is
independently replayed by Round-30 `verifier.py` with exactly 12 reachable
configurations, successful product BFS behavior and refinement checks; hence
the exact Pareto state profile is `[6,6]`, matching Round-29.

The symmetric Round-30 solver is cross-checked against independent Round-28
exhaustive local-table bounded synthesis over declared finite grids:
`chain_L2_k2` and `seed8` at `(2,2)`, collective shared/private C3 at `(2,3)`,
`chain_L2_k3` at `(2,2,2)`, and six distinct deterministic held-out generated
specs at `(2,2)`. All profile verdicts agree with zero mismatches, including
the collective-readiness C3 profiles `(1,3)` and `(2,3)`. Round-28 exhaustive
synthesis is dead-state-permissive while Round-30 profiles count reachable
states; the declared cross-check grids are convention-insensitive, and broader
random-domain differences were audited to be only dead-state artifacts (see
`notes/round26_round30_adversarial.md`). The hardened verifier validates
well-formedness (including disabled stuttering, profile arity/positivity,
participant sets and owner convention), reconstructs all candidates/obligations
from the original specification, and rejects 18 corrupted certificate
categories while replaying valid witnesses.

## 7. Lean formalization

`proofs/lean_mathlib/round26_metadata/Round30/CausalJointCover.lean` defines a
finite residual context and arbitrary-`k` local network with partial local
guards, reachable configurations and a refinement map. Supports are defined as
the exact residuals reaching each local state. The module proves:

* `support_output_const`: output consistency on exact supports;
* `support_refusal_iff`: `mask_a(ρ(c)) = true` iff for every participant `i`
  there exists `q' ∈ supp_i(c_i)` with `mask_a(q') = true`;
* `support_transition_containment`: for participants, `nxt_a(q')` lies in the
  support of the local transition target whenever `q'` is a mask-1 support
  residual;
* `support_nonparticipant_closure`: nonparticipant action closure (I-closure);
* `run_rho_eq` and `realizes_availability`: refinement commutation implies
  exact trace/mask availability for every finite action word;
* a nonvacuous two-component shared-action chain instance, with
  `chain_refines` and `chain_collective_refusal` showing component `false`
  refusing at `q1` while component `true` remains locally ready.

The module has 31 theorem/lemma declarations, compiles directly under the
Lake/Mathlib environment, has no `sorry`, `admit`, `native_decide`, `unsafe`
or custom axioms, and its `#print axioms` footprint is only `propext`,
`Classical.choice`, `Quot.sound`.

## 8. Prior art, novelty boundaries, and additive errata

Classical finite asynchronous automata and trace theory (Zielonka; Mazurkiewicz;
Diekert–Métivier; Baudru–Morin; Baudru) already model processes synchronized on
distributed alphabets, and Bruschi–Pighizzini–Sabadini (STACS 88, LNCS 294,
pp. 334–345, 1988; DOI `10.1007/BFb0035857`; the Springer online deposit date
2006 is not the original year) characterize concurrent alphabets and show that
a unique global minimum asynchronous automaton need not exist. Bounded synthesis
and distributed realizability have classical decidability/undecidability
boundaries (Pnueli–Rosner; Finkbeiner–Schewe; Schewe–Finkbeiner). New
bibliographic records in the source ledger were verified at metadata/abstract
level, and full texts were not re-read for the three new records. Round-30
claims no priority for these ingredients. Its scoped contributions are the
exact joint-support characterization with explicit guard/refusal correlation,
executable support-family synthesis with independent verification, the
shared-action marginal-failure/component-minima counterexample family, exact
computed finite Pareto frontiers, six-event reproduction, and Lean
formalization of the load-bearing arbitrary-`k` implications.

The additive note `notes/round26_round30_round29_errata.md` records the stale
Round-29 partition-only wording in `experiments/round26_round29/core.py`
and `sources/round26/round29/source_validation.json`; the accepted Round-29
result already rests on the 26-subset cover certificate, independently
reconfirmed here. No Round-29 file is modified. All statements are finite,
bounded, exact, and scoped; no physical-spacetime, biological, agency, or
completed-universal-theory claim is made.
