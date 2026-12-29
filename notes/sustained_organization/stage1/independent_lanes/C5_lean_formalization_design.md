# C5 — Lean formalization design: finite causal worlds, realization classes, resource bounds

Lane: Stage 1, independent lanes (C5). Status: design only — no Lean source is written in this
lane, so every theorem below is a *target* (conjectural until a `.lean` file compiles).
Labels follow context conventions: `proved` applies only after a checked Lean build.

## 1. Design constraints taken from context.md

- Finite region of spacetime = transducer: boundary ports in, boundary ports out, interior
  forgotten. Three questions stay separate: structure (dependence + preserving maps),
  cost (resource under *stated* free operations), use (decision).
- Never conflate the four access models: static tensor conversion, nearest-neighbor causal
  realization (wiring charged), observer access to past and future separately, and classical
  probability/entropy profiles vs tensor amplitudes. Each becomes its own Lean namespace with
  its own free-operation structure, and no theorem may cross namespaces without a bridge lemma.
- The baseline quotient is exact causal state with free clock/layer transitions, worst-case
  persistent bit cost `ceil(log2 (max class count))`. Formalize that as the reference before
  any new invariant, so a Lean target cannot silently optimize past its own optimum.
- Every universal negative must be falsifiable by one concrete instance; every universal
  positive needs an inhabitable witness (`Nonempty`/`IsEmpty` checks), not just a statement.

## 2. Module layout (proposed `lean/CausalFabric/`)

```
CausalFabric/FiniteWorld.lean   sites, local alphabet, ring topology, one-step rule, causal cone
CausalFabric/Observation.lean   past/future boundary maps, interventions (do), access separation
CausalFabric/Realization.lean   realization class of a transducer, refinement preorder, quotient
CausalFabric/Persistence.lean   causal states as history classes, class count, persistent bits
CausalFabric/RoleIdentity.lean  port bundling, site orbits under automorphism, role transport
CausalFabric/Resource.lean      state bits, transition storage, wire/translation cost, sensor counts
CausalFabric/Bridge.lean        encodings of experiment artifacts (matrices, ranks, atlases)
CausalFabric/Witnesses.lean     small decidable instances used to discharge nonvacuity
CausalFabric/Adversarial.lean   independent namespace, re-derives bounds without shared lemmas
```

Rule: one spelling per concept. `Sites`, `LocalState`, `Obs`, `Intervention`, `Transducer`
are the only top-level names; `classCount`, `persistentBits`, `translationCost` are the only
resource names. No synonyms (`memory`, `buffer`, `width`) are introduced later.

## 3. Core definitions (signatures only)

### FiniteWorld.lean
```lean
variable {Site : Type} [Fintype Site] [DecidableEq Site]
variable {Local : Type} [Fintype Local] [DecidableEq Local]

structure Topology where
  adj : Site → Site → Bool          -- nearest-neighbor incidence; ring = (i±1 mod N)
  adj_symm : ∀ i j, adj i j = adj j i
  adj_irrefl : ∀ i, adj i i = false

abbrev Config (Site Local : Type) := Site → Local

structure Transducer where
  topo : Topology
  step : Config Site Local → Config Site Local
```

No `Pow`/`Monad` hierarchy: iteration is `Nat.iterate step t`, and the causal cone is
`cone step t s := { s' | ∃ x y, x s' ≠ y s' → ∃ k ≤ t, … }` written explicitly as a
dependent reachability predicate over a `Finset Site` support. Deterministic Boolean rules
(Rule 90/102/170) are instances; interventions below use a *relation* so nondeterministic
`do` is allowed without changing `Transducer`.

### Observation.lean
```lean
structure Boundary (Site Local : Type) where
  input  : Site → Bool               -- which sites expose past ports
  output : Site → Bool               -- which sites expose future ports
  -- grouped access: a partition of exposed sites into observer parties

abbrev PastObs  := Config Site Local → Obs
abbrev FutObs   := Config Site Local → Obs   -- Obs abstract, only DecidableEq needed

structure Experiment where
  past : PastObs; fut : FutObs
  intervention : Option (PartialMap Config Config)   -- do-operator at a site subset
```

Access separation is enforced by typing: a `StaticConversion` (invertible local linear map on
party factors) never receives a `Transducer`; a `CausalRealization` never receives an
entropy profile.

### Realization.lean
```lean
def RealizationClass (T : Transducer) (E : Experiment) : Type :=
  Quot (fun a b => ∀ obs, obs a = obs b)   -- observational equivalence

def Refines (R₁ R₂ : Realization) : Prop :=
  ∀ E, RealizationClass R₁ E → RealizationClass R₂ E  -- subject-reduction preorder
```

`RealizationClass` is finite by construction; `ClassCard` is `Fintype.card`. An
*interventional* equivalence relation is stated separately and never identified with the
observational one — the gap between them is an explicit proposition
`ObsEqStrictlyCoarserThanIntEq` that can be true or false per instance.

### Persistence.lean
```lean
def CausalState (T : Transducer) : Type :=
  Quot (fun h₁ h₂ : List Config => ∀ k, FutObs (iterate step k h₁.last) =
                                   FutObs (iterate step k h₂.last))

def persistentBits (T : Transducer) : Nat :=
  Nat.ceilLog2 (max over reachable clock/layer slices of Fintype.card (CausalState T))
```

Free clock/layer transitions are a *parameter* of the count (`ClockModel`), not an axiom:
`persistentBits T clockModel` is monotone decreasing in the number of free transitions.
Generativity is the standard pair: `IsTransient`, `IsRecurrent`, `Coaccessible`, with
"generative" defined as "every history class has a recurrent extension" — no appeal to
entropy or probability.

### RoleIdentity.lean
```lean
structure Role where sites : Finset Site; localDim : Nat
def Aut (T : Transducer) : Group := Equiv.Perm Site preserving topo ∧ step-equivariant
def RoleIdentity (T : Transducer) (π : Aut T) (r : Role) : Role := π • r
```

Two claims stay distinct: *invariance* (the role's observables are `π`-invariant) and
*transport* (identities can be matched across realizations). Bundling is modeled by
`GroupedPorts : Partition Site` and the question "does bundling alone explain the
distinction?" becomes the proposition `∀ G, G-refinement ⟹ single-cut equality`, i.e. a
testable universal whose negation needs one witness.

### Resource.lean
```lean
def stateBitBound : ℕ := Nat.ceilLog2 classCount           -- baseline, exact
def transitionStorage : ℕ := numReachableClasses * outDeg  -- counted separately from bits
structure WiringModel where hopCost : Site → Site → ℕ       -- nearest-neighbor: graph distance
def translationCost (w : WiringModel) (τ : Site → Site) : ℕ := ∑ i, w.hopCost i (τ i)
```

Bit count, transition storage, and wiring cost are three fields never summed into one scalar.

## 4. Positive theorem targets (each with a nonvacuity witness)

| id | statement (informal) | witness in `Witnesses.lean` |
|---|---|---|
| P1 | `obsEquiv_iff_causalState_eq`: two configurations are future-indistinguishable iff same `CausalState` | Rule 90, N=3, observable = all sites |
| P2 | `minimalRealization_card`: every realization of `T` has `≥ classCount` states; attained | quotient construction is computed by `decide` |
| P3 | `persistentBits_lower_bound`: retaining `b` bits forces `2^b ≥ max class count` | N=3 atlas, class count computed exactly |
| P4 | `grouped_ports_sufficient`: vector bundling gives a well-defined `CausalState` map | two party groupings on the same world |
| P5 | `generative_iff_coaccessible` (finite case) | rule 170 (shift) is generative; rule 90 on even N is not |
| P6 | `roleIdentity_aut_invariant` | reflection symmetry of the ring |
| P7 | `translationCost_nonneg_hop`: charged wiring cost ≥ 0 and strictly grows with offset | τ = shift by 1 vs identity |
| P8 | `freeClock_reduces_classCount`: adding free clock/layer transitions weakly decreases `classCount` | clock model with 0 vs 1 free layer |

Nonvacuity discipline: P2/P3/P5–P8 each carry a named finite instance that satisfies the
hypotheses *and* an instance that violates the conclusion when the hypothesis is dropped, so
no target is proved by `False.elim`. P5's generator is explicitly a hypothesis on the
instance, not a discharge of context's "after two rounds" stopping rule.

## 5. Negative theorem targets (one counterexample each, decidable)

- N1 `free_translation_strictly_coarsens`: with output translations at zero cost, two
  configurations that are inequivalent under fixed-frame local maps become equivalent.
  Witness: a shift pair where the fixed-frame class differs but translated class agrees.
- N2 `no_single_cut_metric_decides_bundled_equivalence`: no function of the three
  single-cut flattening ranks separates all realization classes. Stated as
  `¬ ∃ f, ∀ T₁ T₂, f (cutRanks T₁) = f (cutRanks T₂) → ObsEquiv T₁ T₂`; the negation is
  witnessed by a pair with equal single-cut ranks and inequivalent class profile. *Bridge to
  lane 3/5 data is a separate lemma; this tag stays open until that witness is checked.*
- N3 `no_rank_to_message_bridge_without_distinct_rows`: tensor rank bounds do not imply an
  Alice/Bob message bound unless the truth-table rows are distinct; counterexample with two
  identical rows.
- N4 `dropping_free_clocks_increases_bits`: `persistentBits T noFree > persistentBits T oneFree`
  for an explicit instance, refuting any unconditional "free clock is harmless" claim.
- N5 `classCount_not_monotone_in_N`: a family where increasing `N` does not increase class
  count — guards against reading a fitted exponent as a theorem.

## 6. Proof layering

- **L0 (decidable finite core).** All definitions over concrete `Fin`/`Fintype` with
  `Decidable` instances so small instances close by `decide`/`native_decide`. Emphasis:
  `#eval` is a check, `decide` is a proof; counts reported as exact integers.
- **L1 (partition combinatorics).** Abstract finite-partition lemmas: equivalence classes,
  `Fintype.card` arithmetic, refinement preorder properties. No linear algebra.
- **L2 (counting/log bounds).** `2^b ≥ card` ⟹ `b ≥ ceil(log2 card)`; no asymptotic claims.
- **L3 (algebraic bridge).** GF(2) matrix ranks, flattening ranks, later matroid conditional
  rank from lane 2. Every L3 theorem declares whether it is exact-integer or modular; a
  modular rank implies a rational rank bound only through an explicit lemma.
- **L4 (adversarial re-derivation).** `Adversarial.lean` imports mathlib only, uses no
  `CausalFabric` lemmas, and re-proves P2, P3, N2 independently. Disagreement blocks the
  bridge, not the definition.

## 7. Semantic-bridge audit checklist (Lean ⟷ experiment artifacts)

Each bridge must ship: (a) an explicit encoding function from artifact to Lean type, or a
quotient-invariance proof if the artifact is representation-dependent; (b) its inverse or
injectivity up to the stated equivalence; (c) the artifact file hash and checker id; (d) a
decidable agreement test on at least one non-trivial instance; (e) an explicit tolerance /
modular-vs-rational declaration per context conventions. A bridge failing any of (a)–(e)
is labeled `conjectural` and no theorem may depend on it.

Bridges named here: `matrix_to_linearMap` (GF(2)), `tensor_to_graphState`, `atlas_to_Transducer`
(rules 90/102/170 on rings), `exactClassCount_to_classCount`, and `trace_to_Experiment` for
grouped individual observations charged once.

## 8. Findings, surprises, open questions

- Finding: the causal-state baseline (P3) and minimal-realization optimum (P2) share one
  proof template; a "new invariant" that does not beat `ceil(log2 classCount)` on the same
  free-operation model is algebraically determined and must not be benchmarked (context rule).
- Surprise: access separation is cheap to enforce by typing but expensive to *prove* across
  models; consequently every bridge lemma must name its access model explicitly.
- Open: the exact `ClockModel` parameterization whose `persistentBits` matches lane 10's
  frame/wiring ablation; whether bundling collapses N2 on rings of size 3 (smallest case where
  the question is decidable) but not for `t = 2^k` blocks.
- Open: N2's counterexample depends on lane 3/5 data not yet checked in Lean; until then N2
  is `conjectural`, and P8's clock monotonicity may hold only for the linear case.
- Risk: `native_decide` trusts the compiler; large instances must stay out of L0 proofs and
  be reported as computational checks, not certificates.
