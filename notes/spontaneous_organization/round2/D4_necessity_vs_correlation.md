# D4 — Organizational Necessity vs. Incidental Correlation, Predicate Encoding, and Representation

*Round 2 Program D critical analysis. Additive only; no other files edited. Governing
vision: `DIRECTION.md` (read in full with `AGENTS.md`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`,
`round2/orientation.md`, and `round2/OPERATOR_DIRECTIVE.md` before writing).
Pre-experimental: this note defines necessary organization, separates two common
confounds, proves an exact duality lemma, gives exact finite counterexamples, and
states testable obligations for Program D. No physical, quantum, gravitational,
agency, or selection claim is made; no novelty claim is made.*

## Report (≤250 words)

Program D cannot establish necessary organization from co-occurrence or from a
success predicate that names the candidate structure. I separate *definitional
necessity* (O⇒N by construction), *evidential correlation* (N present on observed or
optimal histories), *world-level ablation necessity* (removing N blocks recovery or
extension under declared O, disturbances D, scheduler S, interface I, budget B), and
*class-level realization necessity* (every admissible realization of the O-profile
contains a counterpart of N up to a declared equivalence). The formal object is the
minimal vital-cut hypergraph K_O: A is a cut when c_O≤B but c_O^{-A}>B;
inclusion-minimal cuts form an antichain. Dually, K_O is the family of minimal
hitting sets of the inclusion-minimal role-support sets M; hence individually
necessary roles are ∩M, redundancy gives cuts of size ≥2, and a null single ablation
is not evidence of no dependence. Exact counterexamples: predicate-encoded c versus
inert passenger d (X1); redundant pair {y1,y2} with no singleton cut (X2);
Dittrich–Speroni di Fenizio's a+b→c network with six of eight subsets organisations,
including ∅ and singletons (X3); in-repo direct/hidden-relay bisimulation and ring
interface ladder (X4); trace-identical one-route and two-route worlds with opposite
ablation verdicts (X5). Necessary organization must be invariant under relabeling,
interface bisimulation where defined, intervention-compatible abstraction (not mere
exact transformation), and ablation-compatible replacement. Proposed obligations:
predicate independence and decoy nulls; matched minimal-cut duality; identifiability
witnesses; invariance quartet; index/sensitivity; class-level or explicit scope;
fake-core calibration; extension and depth chains. No physical lift claimed.

---

## 0. Orientation record (AGENTS.md)

1. **Conceptual question from `DIRECTION.md`.** Under what conditions can an
   organization maintain and develop the causal fabric necessary for its own
   continued existence? Specifically, when does an observed or generated structure
   *have to* be present in the causal realization of sustained behavior, rather than
   merely co-occurring with success or being written into the success predicate?
   `DIRECTION.md` "Necessary structure and existence" asks for properties that
   "must appear in all realizations of a behavior or of a family of behaviors" and
   for continuity of identity under "replacement, repair, alternative encodings, and
   changes of scale". This is a cross-layer question: behavior/interventions →
   causal realization → representation.
2. **Alternative explanations, competing formulations, assumptions.** Apparent
   necessity can be explained by: (i) a success predicate that reads the candidate
   structure's own coordinates or is the organization predicate itself; (ii) an
   inert passenger that happens to be present on every sampled successful history;
   (iii) a budget-, schedule-, or interface-relative optimum; (iv) redundancy that
   makes every single ablation silent while a joint cut is vital; (v) a specific
   representation/model choice (variable set, readout, ablation semantics, coarse
   partition); (vi) supplied initial structure rather than generated organization;
   (vii) vacuous satisfaction (empty/disabled reaction sets, trivial organizations).
   Competing formal traditions: structural-model actual causation (Halpern–Pearl),
   INUS/NESS, minimal cut sets (metabolic networks), RAF/irrRAF autocatalysis,
   chemical organization theory, closure of constraints, causal abstraction/lumping.
3. **Advance, boundary, failure.** Advance: a non-tautological, ablation-based
   definition of necessary organization with an exact success–failure duality,
   explicit representation/replacement invariance conditions, exact counterexamples,
   and measurable obligations. Boundary: exact separations between definitional,
   correlational, world-level, and class-level necessity; counterexamples where
   single ablation, single representation, or single predicate gives the wrong
   verdict. Failure: reporting a predicate-encoded or schedule-selected structure as
   necessary; conflating "necessary" with "present in the observed run"; confining
   the test to singleton ablations; or asserting class-level universality from one
   finite world.
4. **Avoiding count/checklist progress.** Exact enumerations, Lean theorems,
   verifier probes, and obligation checklists are scaffolding. Progress is judged
   only by whether the necessity relation separates worlds that share every declared
   behavioral signature and survives the declared representation/replacement changes
   with honest counterexamples. A larger cut hypergraph or more fake-core tests is
   not itself progress.
5. **Unresolved and redirection.** Open: class-level necessity over a natural
   family of local-event worlds (beyond resource/retention lower bounds); stochastic
   and fair-schedule analogues of the duality; infinite/unbounded extension depth;
   whether any coarse-graining-invariant necessity statement survives all admissible
   partitions; and whether "organization" can be compared across COT, RAF, closure
   of constraints, and operational capacity without equivocation. Findings should
   redirect Program D from single-world ablation tables toward class-level theorems
   and identifiability boundaries.

---

## 1. The cross-layer question and two confounds

Let a finite clockless local-event world be `W = (Σ, Q, E, enabled/write, cost, obs)`
in the sense of `core.py`: an event reads declared sites plus its write site and
writes exactly one site; histories are finite event words; observer access is a
read-site list `R` and action alphabet; `interface_bisimulation` checks all finite
words by exact product BFS. Disturbance family `D`, scheduler class `𝒮`, budget `B`,
and interface `I` are declared parameters.

The central distinction is between an **outcome predicate** `O` and a **candidate
organization** `N`:

- `O` must be an outcome/task predicate evaluated on the declared observable
  interface: readout sites `R`, allowed actions, horizon/budget, and required task
  family `T` (e.g., "after each single-site disturbance in D, the readout returns
  to its target profile within B events"). `O` must not name `N`, its roles, or its
  internal coordinates.
- `N` is an internal causal structure: a declared set of sites/roles, a set of
  events or dependencies, a hypergraph of constraints, a scaffold, or a partition
  of internal states, supported on `C = Σ \ R` (up to the declared role quotient).

Then the substantive hypothesis is cross-layer:

> Every admissible causal realization of the declared `O`-behavior contains a
> counterpart of `N` (or some structure in a declared class) up to the declared
> equivalence; equivalently, in a given world, ablating `N` destroys `O`-capacity.

Two confounds make the claim vacuous if this split is ignored:

- **C1, correlation.** `N` is present on every observed successful history, or on
  every minimum-cost successful schedule, or has high association with `O` under a
  chosen measure. This is evidence about one schedule/measure, not about necessity.
  Without an intervention/ablation or a class-level quantifier, an inert passenger
  and a vital structure are indistinguishable (X1, X5).
- **C2, predicate encoding.** `O` is defined as "`N` survives", "`N` is connected",
  "the organization predicate holds", or reads the same coordinates that define
  `N`. Then `O⇒N` holds by construction and every world reports `N` necessary
  regardless of dynamics. This is a statement about the definition, not about the
  world (X1, X3). The same trap appears if `O` is a structural predicate selected
  post hoc because it correlates with a target: the correlation is then built into
  the predicate.

Construct validity in measurement theory makes the analogous point: if a procedure
exhausts the construct ("intelligence is the score"), the question whether it
measures the construct cannot be asked without contradiction; validation must appeal
to an independent nomological network (Cronbach & Meehl 1955). Here the independent
network is the declared task/interface behavior.

---

## 2. Four necessity notions

Fix a world `W`, outcome predicate `O` on interface `I`, candidate structure `N`
with indicator `1_N`, disturbance family `D`, scheduler class `𝒮`, budget `B`, and
ablation semantics `σ`.

- **(N0) Definitional necessity.** `O(h) ⇒ 1_N(h)=1` for every `h` in the declared
  state space *by the definition of O* (O reads N's coordinates, or O is
  coextensive with N, e.g., the organization predicate itself). Holds in every
  world with that O and state space, independent of transition rules. No dynamical
  content; report as "definitional only" and exclude from evidence.
- **(N1) Evidential correlation.** Under a declared measure `µ` on histories
  (observed run, uniform enabled events, planner-achieved optimal schedule),
  `µ(O ∧ 1_N)/µ(O) = 1` (or N present in every sampled O-history). Neither
  necessary nor sufficient for N2 or N3; X1(d) has probability 1 and is causally
  irrelevant.
- **(N2) World-level ablation necessity.** Under `(W, O, D, 𝒮, I, B, σ)`, there is a
  declared disturbance/condition `(h, δ)` such that `O` is achievable in `W` within
  `B` but not in the ablated world `W^{-N}` (or success probability drops below a
  declared threshold, or minimum cost exceeds `B`). This is counterfactual but
  *relative to the model, the ablation map `σ`, and the contingency family `D`*.
- **(N3) Class-level realization necessity.** Fix a declared class `𝒞` of
  admissible worlds (rules, sizes, initial conditions, representation class), an
  interface `I`, an `O`-profile `φ` (task capacity, trace language, or restoration
  cost table), and an equivalence `≡` on structures (relabeling, interface,
  abstraction, replacement). A structural property `P` is *necessary for `φ`
  across `𝒞`* iff for every `W∈𝒞` with profile `φ`, there exists `N` in `W`
  satisfying `P` up to `≡`. This is the `DIRECTION.md` universal form ("must
  appear in all realizations").

Logical relations (all four are distinct):

- N0 does not imply N2 or N3: X1's `c` is definitionally present in every O-state
  but is merely the readout coordinate.
- N1 does not imply N2: X1's `d` is present on all observed O-histories but
  ablating it leaves `c_O` unchanged.
- N2 does not imply N3: N2 is a fact about one world; a class containing an
  interface-equivalent direct realization without the hidden structure refutes N3
  for that structure (X4, X5).
- N3 does not imply N2 for a named instance: if every realization has two redundant
  maintenance roles but either suffices, each named role can be ablated without
  destroying capacity (X2). N3 says no realization is structurally N-free, not that
  every instance of N is a vital cut.

A useful class-level template already exists in the repo, though it is not about
"organization" per se: the Stage-1 retention-injectivity theorem (conditional on a
common repair policy) and the one-site-write generative lower bound (`k` new active
roles require at least `k` events, Lean `generative_event_lower_bound`) quantify
over declared worlds, not over one witness. Program D's N3 claims should look like
those: explicit class, explicit conditional hypotheses, explicit conclusion and
counterexamples at the boundary (`manuscript_necessary_fabric.md` §4; Lean
`NecessaryFabricStage1.lean`).

---

## 3. Ablation-based necessity, formally

### 3.1 Ablation map `σ`

Necessity depends on what "removing N" means. Declare `σ` as one of:

1. **State ablation / damage:** at a declared time, reset/erase N's coordinates
   (this is a disturbance `δ_N ∈ D`); dynamics before and after are otherwise
   unchanged.
2. **Structural ablation:** for the whole continuation, forbid every event whose
   read set or write site intersects the role set `A` (the `W^{-A}` convention of
   `D_emergent_geometry_team2.md` Definition 2). Sites remain in the world but
   become unreadable/writable only through forbidden events.
3. **Replacement ablation:** substitute a module with a declared interface
   behavior, leaving the rest of the world unchanged.

Report the ablation map and whether the same sites/rules/cost/initial conditions
otherwise match. A verdict under one `σ` need not hold under another; `K_O^{σ}` is
the indexed object. Ablation is defined on roles/role quotient, not raw site labels;
if a cut fails to descend to the quotient, report that failure (D-team2 Definition
4).

### 3.2 Costs, cuts, and the minimal-cut hypergraph

Fix `(W, O, D, 𝒮, I, B, σ)` and a readout set `R` with internal candidate sites
`C ⊆ Σ \ R`. For history/state `h` and disturbance `δ ∈ D`:

```
c_O(h, δ) = min { cost(e) : e a finite legal internal continuation,
                  h·δ·e satisfies O, cost(e) ≤ B }
```

with `c_O = ∞` if no such continuation exists. For stochastic `𝒮`, also report the
exact restoration probability `π_O(h,δ)` and expected cost; for fair `𝒮`, the
worst-case cost over fair schedules. Do not conflate existential reachability,
positive probability, almost-sure fairness, and worst-case cost.

For `A ⊆ C`, let `W^{-A}` be the structurally ablated world (events involving `A`
forbidden). Define:

- `A` is a **vital cut** for `(h,δ,B)` iff `c_O(h,δ) ≤ B` and
  `c_O^{-A}(h,δ) > B` (with `B = ∞` giving reachability necessity).
- `V_min(h,δ)` is the set of inclusion-minimal vital cuts; `K_O(W;D,𝒮,I,B,σ)` is
  the cut hypergraph `{ V_min(h,δ) }` over declared `δ,h` (plus the cost table).
- A candidate organization `N ⊆ C` is **necessary** iff it is itself a vital cut
  (some disturbance makes `O` unrecoverable under `W^{-N}`); **minimally necessary**
  iff `N ∈ V_min`; a role `x` is **individually necessary** iff `{x} ∈ V_min` for
  some `(h,δ)`.
- The **robustness margin** `κ_O = min{|A| : A ∈ V_min}` (when `V_min ≠ ∅`) is a
  diagnostic, not a substitute for the hypergraph (D-team2 Definition 2).

**Lemma 1 (monotonicity and antichain).** If `A` is a vital cut and `A ⊆ B ⊆ C`,
then `B` is a vital cut. Consequently `V_min` is an antichain under inclusion.

*Proof.* `W^{-B}` forbids every event forbidden in `W^{-A}` and possibly more, so
any legal continuation in `W^{-B}` is legal in `W^{-A}`; hence
`c_O^{-B}(h,δ) ≥ c_O^{-A}(h,δ) > B_budget`. ∎

### 3.3 Exact duality between minimal supports and minimal cuts

Fix `h, δ, B` in the deterministic case. The internal participants of an event
are the internal sites in its read set together with its write site (events may
also read/write `R`). Say `N ⊆ C` **supports recovery** if there is a legal
continuation `e` of cost `≤ B` from `h·δ` satisfying `O` whose events all have
internal participants contained in `N`.

**Lemma 2 (success–failure duality).** Let `M = M(h,δ,B)` be the family of
inclusion-minimal role sets supporting recovery. Then:

1. `A ⊆ C` is a vital cut iff `A ∩ N ≠ ∅` for every `N ∈ M`.
2. When `M ≠ ∅`, `V_min(h,δ)` is exactly the family of inclusion-minimal hitting
   sets (transversals) of `M`.
3. A role `x` is individually necessary iff `x ∈ ∩_{N∈M} N`.
4. If `∅ ∈ M` (a recovery route using no internal roles), no vital cut exists; if
   `M = ∅`, `c_O = ∞` and the regime is already failed.

*Proof.* (1) If some `N∈M` is disjoint from `A`, its witness continuation uses no
event involving `A`, so it remains legal in `W^{-A}` and `c_O^{-A} ≤ B`, so `A` is
not a cut. Conversely, if `A` meets every `N∈M` and `c_O^{-A} ≤ B`, take a witness
continuation in `W^{-A}`; its internal participants form a set disjoint from `A`
and contain some minimal support `N∈M`, contradicting `A∩N≠∅`. (2) follows from
(1) and Lemma 1. (3) `{x}` hits every `N∈M` iff `x` lies in every `N`. (4) clear. ∎

Thus the minimal success modes (`M`) and minimal failure modes (`V_min`) are dual
hypergraphs. `M` answers "what minimal internal role sets can maintain/recover the
task?"; `V_min` answers "what minimal losses destroy it?"; `∩M` answers "what is
necessary in every minimal success mode?" A unique "core" exists precisely when
`∩M` is nonempty, and it is `∩M`, not a chosen member of `M`.

This is the local-event analogue of known results in reaction networks: elementary
modes (minimal functional units) and minimal cut sets (minimal reaction deletions
blocking a target function) are dual minimal-hitting-set structures (Klamt & Gilles
2004; Klamt, Zanghellini & von Kamp 2025, §"Evolution of conceptual definitions",
pp. 1–4; the review notes that MCS minimality is with respect to exclusion, not
cardinality, and that reactions in no MCS are non-essential). It also matches the
NESS/INUS idea: a factor may be essential within some sufficient set without being
individually necessary (SEP "Causation in the Law" §5.1.1, quoting Mackie 1980 and
Wright 1985: a cause is "a necessary element in a set of conditions sufficient for
`e` where the set itself need not be necessary for `e`").

### 3.4 Maintenance necessity vs extension necessity; budget-relative necessity

- **Maintenance necessity:** `δ` damages a currently `O`-state; `N` is necessary
  if restoration fails in `W^{-N}` within `B`.
- **Extension necessity:** pre-register a target task/role `τ*` (e.g., a new
  persistent role site or a newly reachable transformation) and a raw initial state
  `s0` with no organization installed. `N` is extension-necessary for `τ*` at `B`
  if `τ*` is reachable from `s0` in `W` within `B` and unreachable in `W^{-N}`
  within `B` (or reachable only via a declared N-free direct route, which must be
  reported as a counterexample). This operationalizes Program E's `Cap(A)`:
  `N` is necessary for capacity `k` iff `Cap^{-N}` misses a task that `Cap` has at
  budget `k`.
- **Budget-relative necessity:** a role can be necessary at `B=1` and redundant at
  `B=2` (X1b). Report reachability necessity (`B=∞`) separately from budget
  necessity (`B` finite). The Stage-1 resource lower bound is a class-level
  lower-bound family, not a budget-relative claim about one world.

### 3.5 Non-vacuity package (necessary conditions on any necessity claim)

Reject a claim unless:

1. `O` is nonempty and not universally true on the declared reachable readout
   space; there is a raw/non-target start from which reaching `O` requires at least
   one internal event (or a declared disturbance for which the do-nothing
   continuation is not in `O`).
2. At least one internal event is enabled in the relevant `O`-states (rules out
   reaction-dead sets, X3).
3. `N` is absent from the declared raw initial condition (or is produced by the
   uniform local rules) and is not a privileged installer; the claim concerns
   generated organization, not supplied structure.
4. For closure-style predicates, at least two constraints/roles are mutually
   dependent and the set cannot split into two independent closed subsystems
   (Montévil & Mossio 2015, Definition 4: each constraint depends directly on at
   least one other in `C`, at least one other depends on it, and for strict closure
   `C` cannot be split into two closed sets).
5. `O` is measurable on the declared readout `R` and does not read `N`'s identity;
   otherwise report "definitional" (N0).

### 3.6 What ablation necessity does not imply; causal-model limits

Ablation necessity is an actual-cause-like notion, not a metaphysics-free relation.
Halpern & Pearl (2005) show that a single but-for test fails under preemption and
omission; their Definition 3.1 uses AC1 (truth), AC2 (a partition `(Z,W)` and
contingency `(x',w')` with both counterfactual dependence and a production/
robustness clause), and AC3 (minimality) — the minimality clause is the analogue of
our `V_min`, and `D`/contingency choice is the analogue of their `W`. They stress
that "the truth of every claim must be evaluated relative to a particular model"
and that "it is possible to construct two closely related structural models such
that C causes E in one and C does not cause E in the other" (author PDF p. 2,
§1; journal 56(4):843–887). In particular, variable selection and allowable
settings matter (their Examples 4.2, 4.3, 5.4). Our response is not to demand an
impossible model-free cause, but to *index* the claim by `(O,D,𝒮,I,B,σ)` and to
test representation invariance (§4).

Network biology gives the same lesson operationally. Single knockouts are silent
in a large fraction of cases (Edelman & Gally 2001, p. 13763: up to 30% of
knockouts show little or no evident phenotypic consequence; fewer than half of
>500 yeast deletions show growth defects). Edelman and Gally distinguish **degeneracy**
(structurally different elements performing the same function) from **redundancy**
(identical elements); a null single ablation therefore does not establish absence
of a causal role, and replacement by structurally different routes must be tested
(§4). In RAF theory, autocatalytic sets are defined by reflexive autocatalysis plus
food-generatedness (Hordijk & Steel 2004; Hordijk, Smith & Steel 2015, Background),
and a maxRAF can contain exponentially many overlapping irreducible RAFs
(Hordijk et al. 2015, citing Theorem 1 part 1 of [21]); thus "the minimal
self-maintaining set" need not be unique. Our `M` and `V_min` embrace this; the
intersection `∩M` is the only support-independent core.

---

## 4. Representation and replacement invariance

Necessity verdicts must be stated relative to a declared class of allowed
representations and replacements. Four distinct invariances are needed; they are
not interchangeable.

### 4.1 Four invariances

- **(I1) Relabeling / world isomorphism.** Let `φ : Σ → Σ'` be a bijection with
  local-state bijections carrying events, read/write sets, costs, readout `R`, `O`,
  `D`, and `σ` to their primed counterparts. Then `c` and `K_O` must be carried
  isomorphically by `φ`. A weaker executable check is *readout measurability*: `O`
  must be invariant under every permutation of internal coordinate labels in `C`
  that leaves `obs_R` unchanged (catches label leakage and predicate encoding).
- **(I2) Interface behavioral equivalence.** `W ≡_I W'` iff for every finite word
  over the declared action alphabet, the interface observation trace sets agree
  (exactly what `core.py:interface_bisimulation` checks by product BFS). This
  preserves the *observable* `O`-profile (reachable traces, minimum interface
  costs). It does **not** preserve hidden ablation profiles: an internal role that
  is never addressed by `I` can be vital in `W` and absent/redundant in `W'` while
  `W ≡_I W'` (X5). Hence no interface-observable claim of the form "hidden role `x`
  is necessary" is identifiable from `I`-behavior alone. Either enrich `I` with the
  ablation/readout that separates them, or label the claim model-relative.
- **(I3) Intervention-compatible abstraction / lumping.** A surjective map `τ` from
  states of `W` to states of `W'` with an intervention map `ω` is admissible for
  necessity claims only if for every allowed action/intervention `a` (including
  declared ablations) and state/history `h`,
  `τ(run_W(h,a)) = run_{W'}(τ(h), ω(a))`, with exact distribution equality in the
  stochastic case (lumpable bisimulation). Mere state aggregation is not enough.
  Prior art: Rubenstein et al. (2017) introduced exact transformations; Beckers &
  Halpern (2019) show exact transformations are too weak — their Example 3.4 makes
  two "completely unrelated" deterministic models exact transformations of each
  other under a degenerate distribution — and develop uniform transformations
  (Definition 3.5: equality for all input distributions) and abstraction/strong/
  constructive abstraction (intervention maps induced by `τ`). Eberhardt & Lee
  (2022, abstract and §3) show that for causal-emergence coarse-grainings, "the
  causal macro variables ... result in interventions with significant ambiguity,
  and ... the operations of marginalization and abstraction do not commute"; a
  macro-level "necessary core" may be an artifact of the partition and uniform
  averaging. Therefore: a coarse-grained necessity claim needs an explicit
  intervention-compatible `(τ,ω)` and a stability check across admissible
  partitions; otherwise report it as partition-relative.
- **(I4) Replacement invariance (ablation-compatible multiple realizability).**
  Replace a module/role implementation by another with the same interface behavior
  under all declared actions *and* the same disturbance/ablation behavior as a
  unit, including cost. If for every `A, δ, h` the primed world's cost/probability
  table equals the original under the replacement map `ρ`, then `ρ` maps `M` and
  `V_min` isomorphically. If only observed output is preserved but failure modes,
  costs, or shared-resource coupling change, the necessity verdict can change;
  then it is a claim about the module class and must be indexed accordingly. This
  is the operational content of Varela, Maturana & Uribe's conceptual claim that
  "the same organization may be realized in different systems with different kinds
  of components as long as these components have the properties which realize the
  required relations" (BioSystems 5(4):187–196, §2, p. 2 of author PDF): we add
  that the "required properties" must include the ablation/intervention profile,
  not only the observed output. The same authors' autopoietic key explicitly
  excludes components that "do not participate in the production of other
  components" (§9 item 6, author PDF p. 7), i.e., a non-participation condition
  against passengers.

### 4.2 Invariance lemma

**Lemma 3.** Let `ρ` be an ablation-equivalence between `W` and `W'` for
`(O,D,𝒮,I,B,σ)`: for every declared `(h,δ)` and `A`, `c_O(h,δ)` and
`c_O^{-A}(h,δ)` in `W` equal the corresponding tables in `W'` under `ρ`, and `ρ`
maps readouts to readouts and `D` to `D'`. Then `ρ(M) = M'` and
`ρ(V_min) = V_min'`; consequently necessity verdicts and the robustness margin are
preserved.

*Proof.* Immediate from Lemma 2 applied to each world, since `ρ` preserves the
family of minimal supports and hence its minimal hitting sets. ∎

**Corollary (identifiability boundary).** If `W ≡_I W'` but there is no `ρ`
preserving the ablation tables (or `ρ` maps a role to different roles), then the
ablation profile is not an invariant of `I`-behavior; necessities of hidden roles
are not observable from `I`. This is a boundary result, not a defect: it is the
operational form of the separation between observable behavior and causal
realization (`DIRECTION.md` "Separate at least three layers").

### 4.3 In-repo exact witnesses for non-invariance

- **Direct vs hidden relay** (`manuscript_necessary_fabric.md` §4.3): read sites
  `{0,2}`, actions `pulse, reset1, toggle`; the two worlds are interface-bisimilar
  (relation size 6); pulse realization costs are 1 vs 2 local events; hidden site
  `h` after pulse is 0 vs 1; minimum enabled one-step action costs are both 1. The
  hidden relay is not identifiable at this interface; the direct world is an
  interface-equivalent replacement without it. Observable cost profiles coincide;
  hidden realization does not.
- **Ring shortcut interface ladder** (`manuscript_necessary_fabric.md` §6 and
  Stage-2/Stage-3 addenda): restricted signal interface excluding `short_forward`
  is equivalent to baseline (relation size 24 at n=8; exactly `3n` for n=4..10);
  full interface separates with witness `["short_forward"]` (relation size 4); flag
  reading separates at the empty word (relation size 1). Whether a shortcut is
  "active/necessary" therefore changes with the declared intervention interface;
  an interface-free necessity verdict is ill-posed.

---

## 5. Exact counterexamples

All transition tables and counts below are finite and exact; X1–X3 and X5 were
recomputed by exhaustive enumeration for this note (see validation), and X4 is
quoted from the repo's exact Stage-1/2/3 artifacts.

### X1 — Predicate-encoded "core", inert passenger, budget-relative necessity

**World X1.** Sites `c,d ∈ {0,1}`; start `(0,0)`; events `e_c: c←1` enabled iff
`c=0`, `e_d: d←1` enabled iff `d=0`; both cost 1; no event reads any other site
besides its own write-site enable condition; readout `R={c}`; `O(h) := (c=1)`.

- `c_O(h0,∅) = 1` via `e_c`; `c_O^{-{c}} = ∞`; `c_O^{-{d}} = 1`.
- The claim "`c` is necessary" is **definitional**: `O` reads `c` (so `{c}`
  overlaps the readout `R`; DO1 rejects it as an internal candidate, and the cost
  computation only records what a definitional test sees). In any world with the
  same `O := c=1` and same state space, `{c}` is a cut regardless of dynamics (N0).
  Once `O` is replaced by `O' := true`, `c` is irrelevant.
- The chosen terminal schedule `[e_c,e_d]` ends at `(1,1) ∈ O`, so `d=1` on every
  terminal O-state sampled by that schedule; yet `d` is **incidentally correlated**
  and causally inert (never read; ablation no effect) (N1, not N2).
- **Budget variant X1b.** Sites `y1,y2,t`; `h=(1,1,1)`; `δ: t←0`; `rep1`
  (`y1=1,t=0 → t←1`) cost 1; `rep2` (`y2=1,t=0 → t←1`) cost 2; `R={t}`;
  `O=(t=1)`. At `B=1`: `c_O=1`, `c_O^{-{y1}}=∞` (rep2 cost 2 exceeds B), so
  `M={{y1}}`, `V_min={{y1}}`; `{y1}` is necessary. At `B=2`: `M={{y1},{y2}}`,
  `V_min={{y1,y2}}`; `{y1}` is no longer necessary. Budget-relative necessity must
  be reported as such, not as structural necessity.

### X2 — Redundant pair: no singleton cut; empty minimal-support intersection

**World X2.** Sites `y1,y2,t ∈ {0,1}`; `h=(1,1,1)`; `δ: t←0`; repair events
`rep1` enabled iff `y1=1,t=0` writes `t←1`; `rep2` enabled iff `y2=1,t=0` writes
`t←1`; `R={t}`; `O=(t=1)`; candidate roles `C={y1,y2}`.

Exact costs from damaged state `(1,1,0)`: `c_O=1`; `c_O^{-{y1}}=1` (via `rep2`);
`c_O^{-{y2}}=1` (via `rep1`); `c_O^{-{y1,y2}}=∞`. Hence:

```
M = { {y1}, {y2} }        (each alone self-maintains)
V_min = { {y1,y2} }       (no singleton cut)
∩M = ∅                    (no individually necessary role; no unique core)
```

Single-role ablation alone would wrongly report "no necessary organization"; a
method taking the union of successful schedules would list both roles without
showing the joint cut; and calling either `{y1}` or `{y2}` "the core" is a fake
core (the two are symmetric under relabeling, and the intersection is empty). This
is the exact synthetic-lethality/redundancy pattern; MCS–EM duality predicts
`V_min` is the minimal hitting set of `M`.

### X3 — Vacuous self-maintaining "organizations" (Dittrich–Speroni di Fenizio)

**World X3.** Reaction network `M = {a,b,c}`, `R = {a + b → c}` from Dittrich &
Speroni di Fenizio (2007), Example 11 (§3.7, pp. 378–379). Using their Definition
2 (closed), Definition 5 (self-maintaining), Definition 6 (organization):

- `A` is closed iff not (`a,b ∈ A` and `c ∉ A`).
- `A` is self-maintaining iff there exists a flux vector `v` with `v_r > 0` for
  active reactions `r ∈ R_A`, `v_r=0` otherwise, and `(Sv)_i ≥ 0` for `i∈A`. If
  `a,b∈A`, the only reaction has `(Sv)_a = -v_r < 0`, so self-maintenance fails.
  Otherwise `R_A = ∅`, so `v=0` satisfies the conditions vacuously.
- Therefore the organizations are exactly the six subsets not containing both `a`
  and `b`: `∅, {a}, {b}, {c}, {a,c}, {b,c}` — the primary source states:
  "Obviously, every set that does not contain a together with b is an organisation.
  So, there are 6 organisations: ∅, {a}, {b}, {c}, {a,c}, and {b,c}" (notation
  normalized). They also note "the empty set is always self-maintaining (as it has
  nothing to maintain) and the set of all possible molecules is always closed"
  (p. 372).

Thus closure+self-maintenance holds for 6/8 subsets and for reaction-dead sets;
using it as the success predicate for "necessary organization" is tautological or
vacuous. A non-vacuity filter (§3.5) must reject ∅ and reaction-dead singletons; the
closure-of-constraints literature adds the positive condition that each constraint
both depends on and generates another within the closed set (Montévil & Mossio
2015, Definition 4), and Varela et al. (1974, §9 item 6) exclude components that
do not participate in producing others.

### X4 — Representation/replacement non-invariance (in-repo exact)

Quoted exact witnesses (see §4.3): direct vs hidden relay (bisimilar on read
`{0,2}`, actions `pulse,reset1,toggle`, relation size 6; pulse cost 1 vs 2; hidden
state `h` 0 vs 1; min one-step cost 1 both); ring shortcut restricted interface
(relation 24 at n=8; `3n` for n=4..10) vs full interface (relation 4, witness
`["short_forward"]`) vs flag read (relation 1, witness `[]`). These are exact
counterexamples to any interface-free necessity claim about a hidden relay or
shortcut: whether the structure is identifiable/needed changes with the declared
readout and action set. The external causal-model precedent is Halpern & Pearl
Example 5.4 (author PDF pp. 26–27): the one-variable switch model makes switching
a non-cause of arrival, while the two-variable `(LT,RT)` model turns it into a
cause; their comment is explicit: "Can a change in representation turn a non-cause
into a cause? It can and it should!" (because the two-variable model represents an
additional admissible malfunction). Necessity claims must therefore name the
representation class and test invariance; model-relativity is not a refutation of
causality but a condition on the claim.

### X5 — Same interface behavior, opposite ablation necessity

**Worlds X5a/X5b.** Interface readout `R={t}`, actions `dmg` (sets `t←0` always)
and `rep` (when `t=0`, sets `t←1`; disabled when `t=1`). Initial `t=1`.

- `X5a`: sites `{y,t}`, initial `y=1`; `rep` is a single event enabled iff
  `y=1,t=0`.
- `X5b`: sites `{y,z,t}`, initial `y=z=1`; `rep` is two local events `rep_y`
  (enabled iff `y=1,t=0`) and `rep_z` (enabled iff `z=1,t=0`), either of which
  writes `t←1`; observed action `rep` executes an enabled repair.

Both worlds induce exactly the same `t`-trace set for every finite action word in
trace-set semantics (the semantics of `core.py:interface_bisimulation`), checked
exhaustively for all 15 words of length ≤3; structurally the `t` transition
relation is identical, since `y=1` always in X5a and `y=1∨z=1` always in X5b.
Yet under structural ablation of `y`:

```
X5a^{-y}: rep disabled forever; c_O = ∞ (unrecoverable)
X5b^{-y}: rep_z remains;         c_O = 1 (recoverable at cost 1)
```

So the same observable behavior is compatible with opposite ablation verdicts for
`y`. No function of passive `I`-traces determines the ablation profile; a
separating intervention/readout (ablate `y`, or read `y`/`z`) or the transition
model is required. This is a concrete finite witness to the need for the
observable-behavior/causal-realization split in `DIRECTION.md`, and to the
identifiability boundary in §4.2.

---

## 6. Fake-core taxonomy, minimal organizations, and depth

| Label | Pattern | Exact witness |
|---|---|---|
| F1 predicate-encoded | `O` reads candidate `N` or is coextensive with it | X1 `c` |
| F2 inert passenger | present on observed/optimal histories but unread/ablatable | X1 `d` |
| F3 vacuous satisfaction | empty/disabled event set; trivial set/whole-set closure | X3 `∅,{a},{b},{c}` |
| F4 redundant-route error | single ablation silent; or one minimal support called "the core" | X2 |
| F5 budget/schedule-relative | vital at `B=1`/optimal schedule, not at `B=2` | X1b |
| F6 representation/interface artifact | verdict changes under relabeling, hidden rewrite, or interface | X4 |
| F7 observational non-identifiability | identical interface traces, opposite ablation | X5 |
| F8 supplied precondition | `N` is installed initially or hard-wired, not generated | any world with N in `h0` |
| F9 class-level overreach | one world's N2 reported as N3 over all realizations | direct/relay class |

**Minimal self-maintaining organizations.** For a declared maintenance task family
`(O,D,𝒮,B)` from a declared raw state, define `MSO` as the inclusion-minimal role
sets `N ⊆ C` that support recovery for all declared `δ` (or per-`δ` families
`M(h,δ)`; report which). Lemma 2 gives the exact dual `K_O =` minimal transversals
of `MSO` in the deterministic single-`(h,δ)` case (where `MSO` is the per-`(h,δ)`
family `M`). Consequences:

- The only support-independent "core" is `∩MSO`; if `∩MSO = ∅` there is no unique
  necessary organization. X2 is the exact smallest case (`MSO={{y1},{y2}}`,
  `∩MSO=∅`), and the RAF literature shows overlapping minimal autocatalytic sets
  can be exponentially many (Hordijk et al. 2015), so uniqueness should not be
  assumed.
- Report both `MSO` (success modes) and `V_min` (failure modes); they are dual, and
  neither alone answers both "what minimally maintains?" and "what minimal loss
  destroys?".
- Degeneracy (structurally different routes, same function; Edelman & Gally 2001)
  is not redundancy (identical copies); both appear as alternative members of
  `MSO`, and the cut hypergraph shows whether the loss must be joint.

**Organizational depth (proposal, not established).** Define an *extension chain*
`N_0, …, N_{d-1}` where each `N_i` is generated from the raw initial state by
uniform local rules, and each `N_i` is extension-necessary for reaching `N_{i+1}`
at matched budget `B_i` (unreachable in `W^{-N_i}` within `B_i`, reachable in `W`),
with no declared raw direct route. Report the certified chain, the ablation at each
link, and a **parallel-copy control** that increases cut sizes without increasing
depth. Depth is a structural chain length, not a count of sites/events/types; an
infinite family of increasing depth requires a class-level theorem plus matched
budget scaling, not merely larger examples.

---

## 7. Testable obligations for Program D

Each obligation is a falsifiable check with a pass criterion.

**DO1 — Predicate–structure separation (anti-tautology).** Pre-register `O` on
readout `R` and task family `T`, and candidate `N ⊆ C = Σ\R`. Programmatically
verify: `O` depends only on `obs_R`; permutations of internal labels in `C` leave
`O` unchanged; `N`'s indicator does not appear in `O`'s definition; `O` is
nontrivial (target reachable from a non-target start; at least one disturbance has
do-nothing not in `O`; at least one internal event enabled in `O`). Run a
label-shuffled world and a passive decoy structure with the same co-occurrence
footprint but no operational coupling. *Pass:* predicate checks succeed and the
decoy produces no vital cut. *Fail:* label claim "definitional/vacuous", never
"necessary".

**DO2 — Matched full ablation and duality.** For each declared `(h,δ,B)`, enumerate
`M(h,δ,B)` and compute `V_min` both directly (BFS over `W^{-A}` for all subsets, or
all subsets up to size 2 plus `M`) and as minimal transversals of `M`; report the
two cost tables and exact rational probabilities under stochastic `𝒮`. Match all
rules, initial state, costs, scheduler, interface, and `σ` except `A`. Verify
Lemma 2 on the finite instance. *Pass:* independent verifier agrees with both
routes; all minimal cuts reported (or an explicit bound and reason). *Fail:*
singleton-only ablation, unmatched budget/rules, or no `M`.

**DO3 — Identifiability / separating intervention.** For every necessity claim,
either (a) prove the declared interface + action set determines the ablation
profile (e.g., all internal roles are addressable, or the model is fully known), or
(b) exhibit an exact interface-equivalent pair with opposite ablation verdict
(X5 pattern) and the action/readout that separates them, and label the claim
model-relative. *Pass:* separating witness or identifiability proof. *Fail:*
claiming hidden organization necessary from passive traces alone.

**DO4 — Invariance quartet.** For each main claim, run: (i) internal relabeling
permutations and verify equivariance of `M`/`V_min`; (ii) an interface-bisimilar
rewriting (add/remove a hidden relay; restrict/expand action set) and record exact
relation size and witness words (e.g., direct/relay, ring restricted/full); (iii)
an explicit coarse-graining `(τ,ω)` if any macro claim is made, verifying exact
commutation with all allowed actions and ablations (and noting that an exact
transformation is insufficient); (iv) replacement of each role by an
interface-equivalent module with different internal rules, verifying the ablation
table. *Pass:* verdict invariant under (i), (iv), and the declared admissible
abstraction; otherwise downgrade to the relative claim and report the separating
map/witness. *Fail:* unlabeled instability.

**DO5 — Index and sensitivity.** Every claim carries `(O,D,𝒮,I,B,σ,𝒞?,≡?)`.
Test at least two independently motivated outcome predicates (e.g., single-damage
restoration vs extension reachability), two budgets (e.g., `B` minimal and `B+1`),
and two interfaces (restricted vs full action set). Report the necessity spectrum
(which index yields which `K_O`, and whether `∩M` changes). *Pass:* no unindexed
"the necessary organization"; all flips explained. *Fail:* averaging over
predicates or reporting a single selected index.

**DO6 — Class-level scope or explicit downgrade.** Either declare `𝒞` and prove or
exhaustively verify `∀W∈𝒞: profile(W)=φ ⇒ ∃N with P(N)` (with `≡` declared; as in
Stage-1 lower bounds), or explicitly label the result world-level (N2). In both
cases report a counterexample search in `𝒞` for `φ`-realizing worlds lacking the
counterpart. *Pass:* wording matches quantifier and equivalence; *Fail:* N3
wording from one world or one rule family.

**DO7 — Fake-core calibration suite.** Implement exact checks for X1–X5 plus an
F8 supplied-precondition case, with required outputs: X1 `c` definitional and `d`
no cut; X1b verdict flips between `B=1` and `B=2` with `M` changes; X2
`M={{y1},{y2}}`, `V_min={{y1,y2}}`, `∩M=∅`; X3 exactly 6 organisations including
`∅` and singletons, rejected by the non-vacuity filter; X4 representation/interface
relative; X5 trace-identical but opposite ablation. *Pass:* all exact outputs
reproduce independently. This is calibration, not discovery evidence.

**DO8 — Extension necessity and depth chains.** Pre-register a target role/task
`τ*` and budget `B`; verify `τ*` reachable from the raw initial state in `W` within
`B` and unreachable in `W^{-N}` within `B`; explicitly search for and report any
N-free direct route (raw role/scaffold) at the same budget. For depth, construct a
chain `N_0→…→N_{d-1}` with certified schedules and matched-budget ablations at
each link, and exhibit a parallel-copy control that raises cut size but not depth.
Also separate maintenance necessity from extension necessity. *Pass:* exact chain
and counterexample search; no hidden installer; depth not derived from counts.
*Fail:* scalar site/event counts or unmatched budgets.

**DO9 — Lean/certificate targets (central claims only).** Formalize: (L1) Lemma 2
(duality `V_min` = minimal transversals of `M`, and `∩M` = individually necessary
roles); (L2) Lemma 1 (monotonicity/antichain); (L3) Lemma 3 (ablation-equivalence
and relabeling invariance); (L4) the definitional-necessity criterion (if `O` reads
`N`, the verdict has no dynamical content). Use finite exact certificates from DO2
and DO4 for operational correspondence; no `sorry`/`admit`/`native_decide`/custom
axioms.

---

## 8. Provenance, prior art, bibliography

**In-repo priors (no novelty claimed for these).**
`notes/spontaneous_organization/programs/D_emergent_geometry_team2.md`
Definitions 1–5 already define restoration cost, vital cuts, the cut hypergraph
`K_O`, the role quotient, and `Geo_O(W;D,S)` as an organization-indexed object; this
note sharpens that apparatus by separating the readout vocabulary from the
candidate structure, adding the definitional/correlational/class distinctions, the
support–cut duality lemma, explicit invariance conditions, and the calibration
suite. `notes/spontaneous_organization/programs/E_cumulative_team2.md` supplies the
capacity/ablation framing of accumulation; `manuscript_necessary_fabric.md` §4–6
and Stage-1/2/3 addenda supply the exact bisimulation/interface witnesses and the
class-level resource/retention templates. `notes/spontaneous_organization/
SYNTHESIS_ROUND1.md` already noted that no lane operationally tested organization
being necessary for its own continuation; this note defines what such a test must
exclude.

**External primary sources read (targeted sections; not a full proof audit).**

1. Halpern, J. Y., & Pearl, J. (2005). "Causes and Explanations: A Structural-Model
   Approach. Part I: Causes." *The British Journal for the Philosophy of Science*
   56(4), 843–887. https://doi.org/10.1093/bjps/axi147. Author PDF:
   https://www.cs.cornell.edu/home/halpern/papers/actcaus.pdf. Used: §1 model-
   relativity statement (author PDF p. 2); Definition 3.1 AC1–AC3 (p. 9 of author
   PDF); Examples 4.2, 4.3, 5.4 (pp. 16–27); AC2(b)/Example A.3 (pp. 34–35).
2. Beckers, S., & Halpern, J. Y. (2019). "Abstracting Causal Models." *Proceedings
   of the Thirty-Third AAAI Conference on Artificial Intelligence (AAAI-19)*;
   arXiv:1812.03789; https://www.cs.cornell.edu/home/halpern/papers/abstraction.pdf.
   Used: Definition 3.1 exact transformation; Example 3.4 ("completely unrelated"
   models); Definition 3.5 uniform transformation; Examples 3.10, 3.11;
   abstraction/strong/constructive abstraction.
3. Rubenstein, P. K., Weichwald, S., Bongers, S., Mooij, J. M., Janzing, D.,
   Grosse-Wentrup, M., & Schölkopf, B. (2017). "Causal Consistency of Structural
   Equation Models." *Proceedings of the 33rd Conference on Uncertainty in
   Artificial Intelligence (UAI 2017)*, PMLR R15, pp. 151–160; arXiv:1707.00819.
   Used: origin of exact (τ-ω)-transformation.
4. Eberhardt, F., & Lee, L. L. (2022). "Causal Emergence: When Distortions in a Map
   Obscure the Territory." *Philosophies* 7(2), 30.
   https://doi.org/10.3390/philosophies7020030. Used: abstract and §3: ambiguous
   macro interventions, marginalization/abstraction non-commutation.
5. Dittrich, P., & Speroni di Fenizio, P. (2007). "Chemical Organisation Theory."
   *Bulletin of Mathematical Biology* 69(4), 1199–1231; reprinted as Chapter 11 in
   *Systems Biology* (Al-Rubeai & Fussenegger, eds.), pp. 361–393.
   https://doi.org/10.1007/s11538-006-9130-8; chapter PDF:
   https://home.pietrosperoni.it/wp-content/uploads/2006/11/Chapter-11.pdf. Used:
   Definitions 2, 5, 6 (pp. 368, 371, 372); empty-set/whole-set remark (p. 372);
   Example 11 (pp. 378–379).
6. Montévil, M., & Mossio, M. (2015). "Biological organisation as closure of
   constraints." *Journal of Theoretical Biology* 372, 179–191.
   https://doi.org/10.1016/j.jtbi.2015.02.029. Used: Definition 1 (constraint) and
   Definition 4 (closure; dependence/generation and strict-closure non-splitting),
   author PDF pp. 5–13.
7. Varela, F. G., Maturana, H. R., & Uribe, R. (1974). "Autopoiesis: the
   organization of living systems, its characterization and a model." *BioSystems*
   5(4), 187–196. PDF: https://homepages.math.uic.edu/~kauffman/MUV.pdf. Used: §2
   multiple-realizability statement (p. 2 of PDF); §9 key item 6 non-participation
   condition (p. 7).
8. Klamt, S., & Gilles, E. D. (2004). "Minimal cut sets in biochemical reaction
   networks." *Bioinformatics* 20(2), 226–234.
   https://doi.org/10.1093/bioinformatics/btg395. And Klamt, S., Zanghellini, J.,
   & von Kamp, A. (2025). "Minimal cut sets in metabolic networks: from conceptual
   foundations to applications in metabolic engineering and biomedicine."
   *Briefings in Bioinformatics* 26(2), bbaf188.
   https://doi.org/10.1093/bib/bbaf188. Used: MCS definition, exclusion-minimality
   (not cardinality), minimal-hitting-set duality with elementary modes, reactions
   in no MCS (review pp. 1–4).
9. Hordijk, W., & Steel, M. (2004). "Detecting autocatalytic, self-sustaining sets
   in chemical reaction systems." *Journal of Theoretical Biology* 227(4),
   451–461. https://doi.org/10.1016/j.jtbi.2003.11.020. And Hordijk, W., Smith, J.
   I., & Steel, M. (2015). "Algorithms for detecting and analysing autocatalytic
   sets." *Algorithms for Molecular Biology* 10:15.
   https://doi.org/10.1186/s13015-015-0042-8. Used: RAF/irrRAF definitions;
   exponentially many overlapping irrRAFs in a maxRAF.
10. Edelman, G. M., & Gally, J. A. (2001). "Degeneracy and complexity in biological
    systems." *PNAS* 98(24), 13763–13768.
    https://doi.org/10.1073/pnas.231499798. Used: degeneracy vs redundancy and
    silent single knockouts (p. 13763).
11. Cronbach, L. J., & Meehl, P. E. (1955). "Construct validity in psychological
    tests." *Psychological Bulletin* 52(4), 281–302.
    https://doi.org/10.1037/h0040957. Used: construct-validity circularity caution.
12. Stanford Encyclopedia of Philosophy, "Causation in the Law" (Spring 2024
    edition), §5.1.1: INUS/NESS formulation (quoting Mackie 1980 and Wright 1985).
    https://plato.stanford.edu/archives/spr2024/entries/causation-law/.

---

## 9. Scope limits and open questions

- All exact finite results here are deterministic local-event worlds or finite
  reaction networks. Stochastic and fair-schedule necessity require exact
  probability/worst-case tables; the support–cut duality is proved only in the
  deterministic single-`(h,δ)` case and should not be assumed for probabilistic
  policy families.
- N2 is model-, ablation-, and disturbance-relative; N3 (class-level necessity)
  remains mostly open. No claim is made that any of the counterexample patterns is
  absent from all future Program D worlds; the calibration suite exists to detect
  them, not to declare victory.
- The definition of "organization" is not settled across COT, RAF, closure of
  constraints, and operational capacity. This note deliberately works with
  task-level `O` and internal role supports `M`; cross-formalism translation must
  be stated explicitly rather than assumed.
- Infinite-site/unbounded-depth extension necessity, partition-invariant coarse
  necessity, and any relation to Program G's information/tensor invariants remain
  open. No physical, quantum, gravitational, agency, or evolutionary-selection lift
  is claimed; such lifts would require explicit additional axioms.
