# Hierarchy Team 1 — Seven central levels for local-event systems

Status: research note (additive, 2026-12-31). Governed by `DIRECTION.md`,
`SPONTANEOUS_ORGANIZATION_PROGRAM.md`,
`notes/spontaneous_organization/orientation.md`, and
`notes/spontaneous_organization/protocol.md`. This note defines the seven
levels, maps their implication structure, gives explicit counterexamples, and
lists Lean-ready statements. It makes no physical, quantum or gravity claim.

## 0. Orientation record

1. **Question (from `DIRECTION.md`).** Under what conditions can a universe of
   locally interacting, initially interchangeable components spontaneously
   develop persistent, differentiated, cumulative organisation that becomes
   necessary for its own continued existence; what does this require of its
   causal fabric? This note addresses the ordered comparison of seven proposed
   levels and, in particular, whether they form a total hierarchy.
2. **Alternatives/assumptions.** A “planner with unrestricted event selection”
   over legal events is exactly existential legal reachability unless the
   planner has exogenous powers (extra interventions, chosen initial state,
   partial observation or effectivity constraints). “Typical” has no meaning
   without a declared endogenous probability law; positive probability is not
   almost-sure typicality. Fairness is granular (weak/strong; event/site/
   process; causal trace vs linearisation). A finite state space cannot support
   unbounded cumulative capability; unbounded event count or infinite recurrence
   is not accumulation.
3. **Advance/boundary/failure.** Advance is a precise implication/counterexample
   map with weakest explicit side conditions, finite/infinite collapses and
   separations, and non-total-hierarchy witnesses. Boundary results are the
   non-implications and the failure of a single fairness/typicality hierarchy.
   Failure would be to treat linearisation counts, site counts, event counts,
   noisy recurrence, or externally installed structure as organisation.
4. **Against count/checklist progress.** Counterexamples are load-bearing only
   because each separates a conceptual level; no theorem or test count is used
   as a progress measure.
5. **Unresolved.** A general, representation-invariant formal measure of
   “capability” for Level 7 beyond declared behavioural profiles; a theorem
   relating scheduler information bits to the probability of reaching L2 from a
   homogeneous initial ensemble (Lane B); non-trivial homogeneous instances of
   L5–L7 (Lanes A/C/E); physical lifts require additional axioms and remain
   unclaimed.

## 1. Explicit local-event systems without a global clock

### 1.1 Local-event system (LES)

A **local-event system** is a tuple `U = (V, (X_v)_{v∈V}, A, (R_a, W_a, r_a)_{a∈A}, x_0)`:

- `V` is a set of sites (finite or infinite); `X_v` is the nonempty local state
  set at `v`; `X = ∏_{v∈V} X_v` is the configuration set.
- `A` is an event vocabulary (finite or infinite). Each event `a` has a finite
  **read footprint** `R_a ⊆ V` and a nonempty finite **write footprint**
  `W_a ⊆ V`. The one-site-write specialisation is `W_a = {w_a}`.
- `r_a : ∏_{v∈R_a ∪ W_a} X_v ⇀ ∏_{v∈W_a} X_v` is a partial deterministic local
  rule (for a local stochastic rule, `r_a` is a probability distribution over
  local outputs). No adjacency, metric, lattice, dimension or global time
  coordinate is assumed. Site adjacency, when used experimentally, is a declared
  supplied potential-interaction specialisation.
- `x_0 ∈ X` is the initial configuration. **Enabledness**:
  `En_a(x)` holds iff `x` restricted to `R_a ∪ W_a` is in `dom(r_a)`.
  A legal step `x →_a x'` updates exactly `W_a` by `r_a` and leaves every
  `v ∉ W_a` unchanged.

An **event occurrence** is a pair `(a, context)`; parameterised families
`a_n` (e.g. a site-indexed event) are distinct occurrences/events. An event
history is a word `w = a_1...a_n` with `x_{i-1} →_{a_i} x_i`. `run(w)` is the
endpoint. A history is **terminal** if no event is enabled at its endpoint.
An infinite legal history is `h = (x_i, a_i)_{i∈ℕ}` with every step legal.

The prefix index `i` is mathematical bookkeeping, not a physical clock. There is
no requirement that independent events occur in any particular order.

**Finite / bounded / unbounded.** Call `U` **finite-state** when `V`, every
`X_v`, and `A` are finite (hence `X` is finite and every state has finitely many
enabled events). Call it **bounded-site/unbounded-state** when `V` is finite but
some `X_v`, the event vocabulary, or the reachable local values are unbounded
(e.g. an unbounded counter). Call it **unbounded/growing** when `V` is infinite
or state/capability capacity is unbounded. A fixed event budget `B` is a fourth,
orthogonal restriction: with one-site writes, a word of length `B` writes at
most `B` sites, so newly active sites are at most `B` (the existing Lean theorem
`autonomous_accumulation_lower_bound` in
`experiments/autonomous_organization/AutonomousOrganization.lean`). Infinite
legal history (e.g. a finite cycle running forever) is none of these by itself.

### 1.2 Causal order and trace equivalence

For two event occurrences `e, f`, define **dependence**:
`Dep(e,f)` iff `W_e ∩ (R_f ∪ W_f) ≠ ∅` or `W_f ∩ (R_e ∪ W_e) ≠ ∅`.
Occurrences `i < j` in a history are directly causally ordered when
`Dep(a_i, a_j)`; the causal order is its transitive closure. `Indep(e,f)` is
`¬Dep(e,f)`. Two finite histories are **causally equivalent** (same
Mazurkiewicz trace) iff one is obtained from the other by swapping adjacent
independent events. A physical causal history is a trace; its linearisations
are the words in the equivalence class.

**Lemma 1.1 (commutation).** If `a, b` are independent, both are enabled at `x`,
and both orders are legal, then `b` is enabled after `a`, `a` is enabled after
`b`, and the two endpoints are equal. Consequently finite reachability and
endpoint properties are invariant under trace equivalence; only causal traces,
not the number of linearisations, should be counted as distinct physical
histories. (Proof: disjoint write footprints; neither reads the other's writes.)

This note defines run-level fairness first and records a separate
every-linearisation trace convention below; a trace is `F`-fair in the
every-linearisation convention iff every infinite linearisation is `F`-fair.
For strictly non-interleaving fairness theory see Kwiatkowska (1989), where
fairness is shown to depend on causal independence and process/event
granularity. State-transition (Gouda) fairness is defined on infinite runs, so
the every-linearisation convention is a genuinely separate definition; the
finite T7 words in `programs/B_scheduling_team2.md` show that linearisations of
a finite trace can visit different intermediate states and prefixes, but they do
not establish that infinite linearisations can differ in Gouda fairness (both
periodic repetitions are Gouda-unfair; see §2 L4 and item 15 in §6.2).

### 1.3 Fairness without a global clock

Fix a granularity `γ`: event types, event occurrences per site, write sites, an
explicitly declared process decomposition, or **state transitions** (Gouda /
transition granularity, defined below). Along an infinite legal run `h`, say an
event/site `e` is **enabled cofinitely often** if enabled at all but finitely
many prefixes, and **enabled infinitely often** if enabled at infinitely many
prefixes.

- **Weak fairness `WF_γ`**: if `e` is enabled cofinitely often, it occurs
  infinitely often (Apt & Olderog 1983, p. 68: “if `B_i` is almost always true
  then `S_i` is infinitely often chosen”).
- **Strong fairness `SF_γ`**: if `e` is enabled infinitely often, it occurs
  infinitely often (Apt & Olderog 1983, p. 68: “if `B_i` is infinitely often
  true then `S_i` is infinitely often chosen”).
- **Transition (Gouda) strong fairness `GF`** (granularity `γ` = state-transition
  occurrences): for every state transition `τ = (x,a,x')` in the support graph,
  if state `x` occurs infinitely often in the run then `τ` occurs infinitely
  often (Gouda 2001, p. 120: “for every transition `(p,q)` of system S, if state
  `p` occurs infinitely many times in the computation, then transition `(p,q)`
  occurs infinitely many times”). This is *not* equivalent to event-label or
  site strong fairness: an event label can fire infinitely often at one state
  while a particular transition from a recurring state is never taken (T8/W12
  below; Dubois–Tixeuil 2011, Def. 5 and Prop. 2, pp. 6–7, place Gouda fairness
  strictly above their process-level strong fairness).

Finite maximal (terminating or failing/deadlocked) histories count as both
weakly and strongly fair (Apt & Olderog 1983, p. 68, cases (1) and (2)). For
fixed event/site/process granularity, `SF_γ`-fair runs are a subset of
`WF_γ`-fair runs; therefore requiring organisation on **every** weakly fair run
is strictly stronger than requiring it on every strongly fair run. Granularity
is substantive: Kwiatkowska (1989, pp. 14–15) shows event fairness and process
fairness differ (a process choosing between two prints may starve one print
forever yet be process-fair). In finite state, `GF` implies event/site `SF_γ`
(some recurring state enables each infinitely recurring event occurrence), but
not conversely (T8/W12); in infinite state even `GF` can be vacuous along a run
with no recurring state (W9's `inc^ω`). All fairness claims below are explicitly
relative to a declared `(γ, WF/SF/GF)` and to whether they quantify over runs
(linear histories) or traces (all linearisations).

### 1.4 Organisation predicates and outcome modes

An **organisation predicate** is a declared `O ⊆ X` (a state property; history
properties are generated from it). Nonvacuity requires `x_0 ∉ O` for a
formation claim unless explicitly noted. For a history, define three outcome
modes `m`:

- `hit`: `∃n, O(x_n)`;
- `persist`: `∃N, ∀n≥N, O(x_n)`;
- `recur`: infinitely many `n` with `O(x_n)`.

`hit` is the default for “organization is achieved”; `persist` is the relevant
mode for sustained/self-maintaining organisation. The distinction matters: W7
below (a two-state cycle) is fair-robust `hit`/`recur` but not `persist`.

## 2. The seven levels

Fix `U`, initial `x_0`, organisation target `O` (or `O₁,O₂` for Level 6),
fair class `F`, endogenous law `μ` and disturbance family `D` when used. A level
is a property of this explicitly specified package, never of a trajectory plot
or a site count alone.

### L1 — Planner-achievable

`PlannerAchievable(U,O) :≡ ∃ finite legal word w from x_0, run(w) ∈ O`, where
the planner knows the state and target and may select any enabled legal event.

**Finding L1 ≡ L2.** With unrestricted selection restricted to legal events,
L1 is literally existential legal reachability. It separates from L2 only if
“planner” is granted exogenous powers not in `U`: an intervention class `C` of
non-endogenous actions (direct site writes, resets, chosen initial state), an
observation restriction, or an effectivity requirement. Define
`L1^C :≡ ∃ finite plan using legal events plus C-interventions reaching O`; this
is an external-control notion (calibration/engineering), not a level of
endogenous organisation. For example `C = {write O directly}` makes every
nonempty `O` planner-achievable in a world with empty legal reachability. The
seven-level map below uses `L1 := L1^ev ≡ L2`; `L1^C` is recorded separately.

### L2 — Legally reachable

`LegallyReachable(U,O) :≡ ∃ finite legal history w from x_0 with run(w) ∈ O`.
No probability, fairness, robustness, repair or repeatability is required. This
is the existential-schedule level (the path6 calibration world is L2 for its
alternating goal while most schedules fail).

### L3 — Endogenous-typical

An endogenous law `μ` assigns to every state `x` a probability distribution
`μ_x` over its enabled events (if infinitely many are enabled, an explicit
probability law is required; there is no uniform law on a countable set).
`μ` induces a probability measure `P_μ` on finite/infinite legal histories.
**Full support** means `μ_x(a) > 0` for every `a` enabled at `x`. Define:

- `Typ^+_μ(O,m) :≡ P_μ(m holds for O) > 0`;
- `Typ^{a.s.}_μ(O,m) :≡ P_μ(m holds for O) = 1`.

The central level **L3 is `Typ^{a.s.}_μ`**, with the mode declared (`hit` unless
stated). Rationale: under full support, for finite-time `hit` organisation,
`Typ^+ ⇔ L2` (§6 item 3), so positive probability adds no level; almost-sure is the
first genuinely typical notion. Any threshold `≥ p` can be added but must be
declared; no threshold is canonical. The law `μ` must be justified and compared:
uniform over enabled events is the minimal-information discrete-event
specialisation (an event-indexed stochastic kernel is itself a declared
specialisation, not forced by the absence of a global clock); product of local
stochastic rules is an alternative. If probabilities are assigned to traces,
the pushforward/reweighting from linearisations must be declared; weighting
traces by their number of linearisations is not canonical.

### L4 — Fair-schedule robust

For declared granularity `γ`, strength `S ∈ {WF,SF}` (or `GF` transition
fairness), and an explicit history convention, define:

- **Run-level:** `FR^{run}_S(O,m) :≡` (some infinite legal run from `x_0` is
  S-fair, with maximal finite runs counted fair) `∧` (`∀` infinite legal runs
  `h` from `x_0` that are S-fair, `m` holds for `O` along `h`).
- **Trace-level (every-linearisation convention):** `FR^{tr}_S(O,m) :≡`
  (some causal history all of whose infinite linearisations are S-fair) `∧`
  (`∀` causal histories `τ` from `x_0` all of whose infinite linearisations are
  S-fair, `m` holds along every linearisation of `τ`).

Nonvacuity is essential in both: if no fair history exists, universal
quantification is vacuous. For fixed `γ` and either convention, `SF_γ ⊆ WF_γ`
gives `FR_WF ⇒ FR_SF`; the converse fails even in finite systems (W11). The
`tr` convention is a separate definition, not a theorem of equivalence with
run-level fairness. T7 in B Team 2 supplies the trace-equivalent finite words
`aabb ≡ abab` in the two-independent-toggle world from `(0,0)`: `aabb` visits
`(1,0),(0,0),(0,1)` and `abab` visits `(1,0),(1,1),(0,1)`, so they traverse
different intermediate states and prefix traces. This is a finite prefix
difference only, **not** an infinite-run fairness difference: the periodic
repetitions `(aabb)^ω` and `(abab)^ω` are both Gouda-unfair (the first recurs
at `(1,0)` and `(0,1)` while never taking their transitions to `(1,1)`; the
second recurs at all four states while taking only four of the eight enabled
transitions, e.g. never taking `b` from `(0,0)`). Whether one infinite trace
can have two infinite linearisations that differ in Gouda transition fairness
remains open here; no genuine infinite-run counterexample is constructed in
this note. State-transition (`GF`) fairness is defined on infinite runs, and
the every-linearisation convention is a distinct restriction; the finite
collapse F1–F4 below is therefore stated for **run-level `GF`**, and we do not
transfer it to every-linearisation `GF` traces. For event/site `SF`,
finite-state full support gives only the implication `FR^{run}_{SF}(m) ⇒ T(m)`
(T8/W12). Thus L4 is a family, not one property; canonical members are
`FR^{run}_{GF}`, `FR^{run}_{SF,γ}`, `FR^{run}_{WF,γ}` and their explicitly
labelled trace-level counterparts.

### L5 — Self-maintaining

A **local disturbance family** `D` is a set of partial maps `d : X ⇀ X`, each
changing at most `r` declared sites (`r`-local), representing decay or damage;
disturbances are not endogenous legal events and are not repair interventions.
Let `Reach_O` be the set of states reachable by finite legal endogenous
histories from `x_0` ending in `O`. A **mixed history** alternates legal
endogenous events and arbitrary finite disturbance applications.

Weak (existential-repair) self-maintenance. Define the **legal attractor** of
`O`: `Attr_U(O) := {x ∈ X | some finite legal endogenous word from x ends in
O}` (the empty word puts `O ⊆ Attr_U(O)`). Define

`SM_∃(U,D,O) :≡ x_0 ∉ O ∧ Reach_O ≠ ∅ ∧ affectedness ∧ D-closure of Attr_U(O)`,

where **affectedness** says some admissible disturbance maps some state in
`Reach_O` outside `O` (so maintenance is not vacuous insensitivity), and
**D-closure** says `∀x ∈ Attr_U(O), ∀d ∈ D`, `d(x) ∈ Attr_U(O)` whenever `d`
is defined at `x`. This is the weakest repair guarantee: from every repairable
state, and after any further local disturbance (including during repair), a
legal endogenous repair word to `O` exists; the controller may choose the word,
and no external repair action is allowed. It does not require every endogenous
event choice to stay repairable (that is a stronger fairness/closure condition).
A structure that no disturbance can affect is reported separately as
**insensitive/static persistence**, not active self-maintenance.

Strengthenings (kept separate): `SM_F` requires every `F`-fair endogenous
continuation from every state in `Attr_U(O)` (after a finite disturbance
prefix) to reach/persist in `O`; `SM_μ` requires the corresponding
`P_μ`-almost-sure property under a declared disturbance kernel.
The central L5 is `SM_∃`; it is the weakest level that says “repair is possible
without external intervention”.

### L6 — Self-enabling

For organisation predicates `O₁, O₂` (or `O₁` and a newly enabled capability
profile):

`SE(U,O₁,O₂) :≡ x_0 ∉ O₁ ∪ O₂ ∧ O₁ ∩ Reach ≠ ∅ ∧`
`(∃ legal word from x_0 to O₂ passing through O₁) ∧ (no-bypass gateway) ∧`
`(new capability)`,

where **no-bypass gateway** says there is no legal word from `x_0` to `O₂` all
of whose prefixes avoid `O₁`; and **new capability** says some declared
observable transition/outcome/behaviour available after `O₁` is unavailable in
every `O₁`-avoiding reachable state (not merely an extra site or event count).
A weaker `SE_weak` omits no-bypass (some path through `O₁` suffices); L6 is the
strong gateway notion because “constructs conditions for further organisation”
requires that `O₁` actually enables rather than merely accompanies. L6 is
pairwise; unbounded chains of such pairs are treated in L7.

### L7 — Sustained unbounded cumulative development

A **development chain** is a family `(O_k)_{k∈ℕ}` of organisation predicates, a
declared behavioural capability profile `Cap : X → P(T)` (equivalence classes
of observable transformations/outcomes, not `|V|` or event count), and an
infinite legal history `h` with prefix indices `n_0 < n_1 < ...` (indices are
bookkeeping) such that for every `k`:

1. `x_{n_k} ∈ O_k`, and `O_0` is not present at `x_0`;
2. **cumulative gateway**: every legal path from `x_0` to `O_{k+1}` passes
   through `O_k` (and hence through all earlier stages); `O_{k+1}` is
   self-enabled by `O_k` in the sense of L6;
3. **retention**: `O_k` is functionally retained at stage `k+1` — either its
   supporting structure is still present or its role is realized in `O_{k+1}`
   as expressed by a declared retention predicate `Ret(O_k, x_{n_{k+1}})`;
4. **unbounded non-count capacity**: `Cap(x_{n_k}) ⊊ Cap(x_{n_{k+1}})` (or a
   declared monotone behavioural preorder) and `⋃_k Cap(x_{n_k})` is unbounded
   in distinct behavioural/transformation classes. Strictly increasing total
   event count, active-site count, or noisy recurrence does not count.

`Cum-∃(U)` is existence of such an infinite legal history/chain. Robust modes
`Cum-F` (every `F`-fair history admits an unbounded cumulative chain; or no fair
history caps out below some bound) and `Cum-μ` (`P_μ(unbounded chain)=1` or
`>0`) are distinct strengthenings. The central L7 is `Cum-∃`; it already
implies unbounded construction depth `n_k → ∞` and an unbounded state/capability
space. A finite state space supports at most finitely many `Cap` values, so
`Cum-∃` is impossible there. Conversely unbounded state space does not imply
`Cum-∃` (W2, W6, W7).

## 3. Implication structure and weakest extra conditions

Let `T` abbreviate `Typ^{a.s.}_μ` and `T+` abbreviate `Typ^+_μ`. “Weakest extra
condition” below means an exact necessary-and-sufficient condition where the
definition gives one (repair closure, gateway, unbounded chain) or the finite
end-component/bottom-SCC condition; where no such simple condition exists in
infinite systems this is stated explicitly. Unless a trace convention (`tr`) is
explicitly written, `FR_SF`, `FR_WF` and `FR_GF` in these tables denote
**run-level** fairness over linear histories; `FR_GF` is Gouda transition
strong fairness and `FR_SF`/`FR_WF` are event/site/process granularities.

### 3.1 Unconditional implications (by definition)

| Implication | Holds | Reason |
|---|---|---|
| L1 → L2 and L2 → L1 | yes | unrestricted legal-event planner equals existential legal history |
| `T+ → L2`, `T → L2` | yes | a positive-probability finite-time hit contains a finite legal prefix; a.s. implies positive |
| `FR_F → L2` | yes | F-nonempty plus the fair witness hits `O` in a finite prefix |
| L5 → L2 | yes | nonvacuous formation clause `Reach_O ≠ ∅` |
| L6 → L2 | yes | `O₁` and `O₂` are both on a legal path from `x_0` |
| L7 → L6 → L2 | yes | clauses 1–2 of L7 give the gateway/self-enabling pair at every stage |
| L7 → L2 for every finite milestone | yes | each `O_k` lies on the chain |

### 3.2 Non-implications and exact/sufficient side conditions

| From → To | Universal? | Weakest condition / obstruction | Witness |
|---|---|---|---|
| L2 → T+ | yes if full support | automatic: every finite legal word has positive probability | — |
| T+ → T | no | need `P_μ(avoid O)=0`; finite: no bottom SCC (or closed end component) disjoint from `O` reachable from `x_0` by a path avoiding `O` (F1; §3.3); infinite: no simple trap criterion (positive hazards can kill a.s.) | W1, W6 |
| L2 → T | no | finite: no bottom SCC (or closed end component) disjoint from `O` reachable from `x_0` by a path avoiding `O` (F1; §3.3); infinite: eliminate all positive-probability avoiding recurrent classes; a uniform finite-time reach bound suffices | W1 |
| L2 → FR_GF(hit) | no | finite full support: no nonempty closed end component disjoint from `O` reachable from `x_0` by a path avoiding `O` (F1; §3.3); infinite: no GF-fair avoiding run | W1 |
| L2 → FR_SF(hit) | no | finite full support: presence of an avoid-`O` closed end component gives an event/site-SF avoiding closed-walk run, so absence of one is necessary for `FR_SF` but not sufficient (W12/T8 has none and an event/site-SF avoiding run); event/site SF gives only `FR_SF ⇒ T` (F1), not the GF collapse; infinite: no SF-fair avoiding run | W1, W12 |
| L2 → FR_WF | no | much stronger: no WF-fair avoiding cycle; not implied by a.s. typicality | W1, W11 |
| T → FR_GF | yes in finite full-support finite branching | finite end-component theorem (F1); infinite: fails (W2) | W2 |
| T → FR_SF | no in general | event/site SF is weaker than Gouda transition fairness: T can hold while an event-SF avoiding run exists (W12/T8); `T ⇒ FR_GF` only in finite full support | W12; W2 |
| T → FR_WF | no | finite failure already; need exclusion of WF-fair intermittent avoiders | W11 |
| FR_SF → T | yes if `μ` is a.s. fair | need `μ` a.s. event/site-`SF`-fair; finite-state state-based (time-homogeneous) full support suffices (uniform positive minimum selection), and more generally a uniform lower bound `μ_x(a) ≥ ε > 0` over reachable enabled `(x,a)` suffices (conditional Borel–Cantelli); finite branching plus state-based full support alone is **not** sufficient (W9: `P(never h)=∏(1-2^{-(n+2)})≈0.577576>0`, selection probabilities along `inc^ω` sum to `1/2`); for `GF`, yes if `μ` is a.s. GF-fair (state-based full support suffices on countable reachable graphs); otherwise fail when `μ` puts positive probability on unfair paths (W9 is event/site; its `inc^ω` is GF-fair, so W9 does not separate GF) | W9, F4 |
| FR_WF → FR_SF | yes | `SF_γ ⊆ WF_γ` (run-level or trace-level) | — |
| FR_SF → FR_WF | no | need every WF-fair history constrained | W11 |
| FR_WF → FR_GF | yes in finite state | finite `GF`-fair runs are event/site SF and hence WF-fair; so `FR_WF ⇒ FR_SF ⇒ FR_GF`; strict at both steps (W11; W12/T8) | W11, W12 |
| L2 → L5 | no | `D`-closure of the legal attractor `Attr_U(O)` + affectedness; structural sufficient: regenerating resource, reversible/redundant encoding, or idempotent repair enabled on damaged states | W3 |
| L5 → FR/T | no (base `SM_∃`) | need fair/typical formation plus `SM_F`/`SM_μ` repair, and no fair O-avoiding formation trap | W8 |
| FR/T → L5 | no | disturbance closure of the legal attractor is needed even if formation is robust | W3 |
| L2 → L6 | no | need a no-bypass gateway `O₁` and a new behavioural capability; independent/terminal targets do not qualify | W3, W4 |
| L5 → L6 | no | need a further capability inaccessible without `O` | W4 |
| L6 → L5 | no | need repair closure at or after `O₁`/`O₂` | W5 |
| L6 → FR/T | no | need fair/a.s. non-capped continuation; a competing fair abort defeats it | W6 |
| L5 ∧ L6 → L7 | no | need unbounded Cap/resource supply and no finite cap; finite two-stage repair-and-enable systems cap | W10 |
| L6 → L7 | no | bounded/finite chain of enablements | W5, W10 |
| L4/T → L7 | no | fair recurrence or typical hitting of a fixed `O` has no unbounded capability growth; W7 cycles forever | W7, W2 |
| L7 → L5 | no | one-way growth can be irreparably damaged | W6 |
| L7 → FR_F | no | a fair abort path (deadlock/burn) may exist at some stage | W6 |
| L7 → T | no | positive per-stage abort hazard makes long survival have probability 0 | W6 |
| L5/L6/L7 → L1 | yes | all finite/chain formation clauses yield a legal witness; for L7 each finite stage does | — |

### 3.3 Finite-state collapse (Thm F1–F4; proof sketch)

Let `U` be finite-state (hence finite branching), `μ` full support, `x_0 ∉ O`
for the hit mode, include maximal finite deadlocks as fair, and complete
terminal states by absorbing stutter when evaluating `T`. Write `FR^{run}_{GF}`
for run-level Gouda transition-level strong fairness (every state transition
from an infinitely recurring state occurs infinitely often) and
`FR^{run}_{SF_γ}` for run-level event/site/process strong fairness. Then:

**(F1, hit).** `T(hit) ⇔ FR^{run}_{GF}(hit) ⇔` no nonempty closed end component
`C` (closed under every enabled event) with `C ∩ O = ∅` is reachable from `x_0`
by a path all of whose states lie in `X \ O` (equivalently, no bottom SCC
disjoint from `O` reachable avoiding `O`; or, after making `O`
absorbing/stopping, every reachable bottom SCC meets `O`). The avoid-`O`
qualifier is essential: a bottom SCC disjoint from `O` reachable only after
passing through `O` does not prevent `P_μ(hit O)=1` (three-state witness
`x_0→c→q⇒q` with `O={c}`). For event/site/process SF, finite full support gives
only the implication `FR^{run}_{SF_γ}(hit) ⇒ T(hit)`; the converse is false even
in finite systems (W12/T8: `T(hit)=1` yet an event-label/site SF run avoids `O`).

Proof. `T(hit)` fails iff with positive probability the chain stays in the
finite set `X \ O` forever. By finite-state recurrence this happens iff a
bottom SCC `C ⊆ X \ O` is reachable from `x_0` by a positive-probability path
inside `X \ O` (⇐: follow the path into the closed class `C`; ⇒: the states
visited infinitely often on an avoiding run contain such a bottom SCC). With
full support that bottom SCC is a closed end component; a closed walk in it
covering every transition from its recurring states (or a fair terminal
deadlock) is GF-fair, so `FR^{run}_{GF}(hit)` fails. Conversely, a GF-fair run
avoiding `O` has a nonempty set `S` of states visited infinitely often. For
`p∈S` and every enabled transition `τ=(p,a,p')`, Gouda fairness requires `τ` to
occur infinitely often because `p` recurs infinitely often, so `p'∈S`. Thus `S`
is closed under every enabled transition, is contained in `X \ O`, and gives a
closed end component reachable through the avoiding prefix. The same closed
walk construction is event/site/process SF (every event/site enabled at a
recurring state is taken infinitely often), proving
`FR^{run}_{SF_γ}(hit) ⇒` no avoid-`O` closed end component `⇒ T(hit)`. The earlier
claim that event-label SF alone forces every enabled transition from a recurring
state is false: in W12/T8 label `e` fires infinitely often at `q'` while
transition `(q,e,G)` is enabled at recurring `q` and never taken; only
transition-level fairness closes `S` under all enabled transitions. ∎

**(F2, persist).** `T(persist) ⇔ FR^{run}_{GF}(persist) ⇔` every reachable
bottom SCC is contained in `O` (equivalently, no reachable bottom SCC meets
`X \ O`), in the unstopped chain. For event/site/process SF, finite full
support gives only `FR^{run}_{SF_γ}(persist) ⇒ T(persist)`; the converse fails
(W12/T8: `G` is the unique bottom SCC so `T(persist)=1`, yet the event-SF run
avoids `O` forever). Proof sketch: a reachable bottom SCC meeting `X\O` admits
the closed-walk GF run that visits `X\O` infinitely often, so persistence
fails; conversely a GF-fair run failing persistence has a nonempty set of
infinitely recurring states closed under all enabled transitions and meeting
`X\O`, hence a reachable bottom SCC not contained in `O`. ∎

**(F3, weak fairness).** Finite does **not** make WF-robust equivalent to
a.s. typicality: in finite full support,
`FR^{run}_{WF} ⇒ FR^{run}_{SF_γ} ⇒ FR^{run}_{GF} ⇒ T`, and both first inclusions
are strict (W11 for WF vs SF/GF; W12/T8 for SF vs GF). A WF-fair path may cycle
through a non-closed recurrent region while an exit action is enabled only
intermittently, never continuously; event strong fairness forbids this, and
transition (Gouda) fairness further forbids an event label recurring at one
state from masking a never-taken transition from another recurring state. Hence
the finite collapse is to **Gouda transition strong fairness** (and the
end-component condition), not to all fair schedules.

**(F4, infinite boundary).** In infinite systems neither direction is automatic
without extra hypotheses, and the event/site vs transition granularity must be
kept separate:

- `T ⇏ FR^{run}_{SF_γ}` and `T ⇏ FR^{run}_{GF}`: W2 has `T(hit/persist)=1`
  under uniform μ, yet the run `inc^ω` avoids `O`; it has no recurring state, so
  it is even GF-fair as well as event/site WF/SF.
- `FR^{run}_{SF_γ} ⇏ T` when `μ` is not a.s. fair: W9
  (`P(never h)=∏_{n≥0}(1-2^{-(n+2)})≈0.577576>0`, since
  `∑_n 2^{-(n+2)}=1/2`) has event/site `FR_WF/SF` true and `T` false. But W9's
  `inc^ω` has no recurring state and is therefore GF-fair; W9 does **not**
  show `FR^{run}_{GF} ⇏ T`. For the GF boundary use the two-state non-full-support
  kernel: states `0,O`, events `h:0→O`, `r:0→0`, `μ_0(r)=1`, `μ_0(h)=0`, `O`
  absorbing stutter. Every GF-fair run from `0` must take `h` (state `0` recurs
  and `(0,h,O)` is enabled at `0`), so `FR^{run}_{GF}(hit)` is true, while
  `P_μ(hit O)=0`. With state-based full support on a countable reachable
  graph, every enabled transition from a recurring state has a fixed positive
  probability on each visit and occurs a.s.; a non-full-support or
  history-dependent kernel is needed for this separation.
- **No automatic a.s. fairness from finite branching + full support.** W9 is
  finite branching (two enabled events at each `(n,0)` state) and has a
  state-based (time-homogeneous in the full state `(C,G)`) full-support kernel,
  yet it is **not** a.s. event/site-`SF`-fair: `h` is continuously enabled
  along `inc^ω` but `P(never h)≈0.577576>0`. The conditional selection
  probabilities for `h` along that run sum to `∑_n 2^{-(n+2)}=1/2<∞`, so
  divergence fails and the product of failure probabilities is positive. Thus
  the claim that finite branching plus state-based full support automatically
  gives a.s. event/site fairness is false. Additional sufficient conditions: a
  finite state space with state-based full support (finitely many enabled
  `(state,event)` pairs yield a uniform positive minimum selection probability);
  more generally a uniform lower bound `μ_x(a) ≥ ε > 0` over all reachable
  enabled pairs `(x,a)` (for a countable reachable graph) yields a.s. event/site
  `SF` and `GF` by conditional Borel–Cantelli. A more general sufficient
  condition for a given event is divergence of the sum of its conditional
  selection probabilities at its enabling occurrences, which W9 violates. For
  `GF`, state-based full support itself suffices on countable reachable graphs
  because each recurring `(state,transition)` pair has a fixed positive
  probability per visit.
- If `μ` is a.s. F-fair (finite-state state-based full support suffices for
  event/site `SF` and `GF`; for event/site `SF` on infinite state a uniform lower
  bound or the divergence condition above is needed, while state-based full
  support suffices for `GF` on countable reachable graphs), then
  `FR^{run}_F ⇒ T`. The hypothesis is not redundant (W9 for event/site; the
  two-state kernel above for GF).

Thus **the finite-state hierarchy is not the general hierarchy**: in finite
full-support systems `T` and run-level `FR_GF` coincide, event/site `FR_SF` is
strictly stronger (W12/T8), and `FR_WF` is strictly stronger still (W11); in
infinite systems typicality probability and fair robustness come apart in both
directions, with the event/site and transition granularities explicitly
distinguished.

## 4. Explicit counterexamples

All finite examples are exact finite local-event systems in the sense of §1;
`O` is the stated organisation predicate. “Uniform μ” means uniform over
currently enabled events. `Typ+` denotes `Typ^+`; `T` denotes `Typ^{a.s.}`.

### W1 — `branch_deadlock` (finite; L2, not typical/fair/self-maintaining)

Sites `s0,s1`, values `{0,1}`, `x_0=(0,0)`. Events:
`l`: `(0,0)↦s0:=1`; `r`: `(0,0)↦s1:=1`; `g`: `(1,0)↦s1:=1`.
`O = {(1,1)}`. Legal: `l g` reaches `O`; `r` reaches terminal `(0,1)`.
Uniform μ: hit probability `1/2`; `Typ+` true, `T` false, `FR_SF`/`FR_WF`
false (`r` is a fair deadlock), `SM∃` false (disturbance `(1,1)↦(0,1)` has no
repair), L6/L7 false. This is also `L1=L2` and shows `L2 ⇏ T/FR`; it is the
minimal abstract version of the path6 schedule-dependence calibration.

### W2 — `sudden_chance` (infinite sites; T true, fair-robust false)

Sites `S:ℕ` and `G_k:{0,1}, k∈ℕ`; `x_0` all `0`. Events:
`inc`: `S:=S+1` (always enabled); `hit_k`: enabled iff `S=k` and `G_k=0`,
writes `G_k:=1`. `O :≡ ∃k, G_k=1`. Uniform μ at state `S=k`: enabled events are
`inc` and `hit_k` (if `G_k=0`), so the chance to hit at stage `k` is `1/2`;
`P_μ(no hit in first n stages)=2^{-n} → 0`, hence `T(hit)` and `T(persist)`
true. Yet `inc^ω` is private: every `hit_k` is enabled at only one prefix, so it
is neither cofinitely nor infinitely often enabled; `inc` is chosen infinitely
often. `inc^ω` is therefore WF-, SF- and GF-fair (event and write-site granularity:
site `G_k` is enabled once; site `S` acts; no state recurs so Gouda fairness is
vacuous), and avoids `O`. So `FR_WF`/`FR_SF`/`FR_GF` false. L6/L7 false. (`SM∃` can still hold here: advance to an unmarked future
site and hit it; this example is only a typicality/fairness separator.) Shows
`T ⇏ FR` in infinite systems.

### W3 — `fragile_success` (finite; T/FR true, self-maintenance false)

Single site `s∈{0,1,2}`, `x_0=1`; event `e`: `s=1 ↦ s:=2`; `O={2}`; disturbance
`d`: `s=2 ↦ 0`. Endogenous dynamics has the unique finite history `e` to `2`, so
L1/L2, `T`, `FR_WF`, `FR_SF` (hit and persist) all true. `d` sends `O` to `0`
with no enabled endogenous event (e requires `1`): `SM∃` false; L6/L7 false.
Shows `T/FR ⇏ L5` and `L2 ⇏ L5`.

### W4 — `repair_static` (finite; self-maintaining, not self-enabling)

Single site `s∈{0,1}`, `x_0=0`; event `e`: `0↦1`; disturbance `d`: `1↦0`;
`O={1}`. `e` forms `O`; `Attr_U(O)={0,1}`, and `d` maps `1` to `0` (defined
on `0` as well as the identity), so `Attr_U(O)` is `D`-closed and repair is
possible after every disturbance. Thus `SM∃`, `SM_F`, `SM_μ` and L1/L2,
`T`/`FR` hold. No further organisation/capability exists: L6 false, L7 false.
Shows L5 ⇏ L6 and L4/T ⇏ L6.

### W5 — `consume_pipeline` (finite; self-enabling, not self-maintaining)

Sites `s0,s1∈{0,1,2}`, `x_0=(1,0)`; events `e1`: `(1,0)↦s0:=2`;
`e2`: `(2,0)↦s1:=1`. `O₁={(2,0)}`, `O₂={(2,1)}`; disturbance `d`:
`s0=2 ↦ s0:=0`. `e1` reaches `O₁`, `e2` enabled only at `O₁` reaches `O₂`;
without `O₁` no path to `O₂` (`NewCap` = activation of `e2`/`O₂`), so
`SE(U,O₁,O₂)` true. `d(O₂)=(0,1)` has no enabled event (`e1` needs `1`; `e2`
needs `2`): `SM∃` false; finite so no L7. Endogenous dynamics is deterministic,
so `T`/`FR` for `O₂` hold. Shows L6 ⇏ L5 and L6 ⇏ L7.

### W6 — `one_way_unbounded` (infinite; L7, not L5/FR/T)

Site `S : ℕ ∪ {dead}` plus readout site `R : ℕ`, `x_0: S=0`. For each `k∈ℕ`:
`advance_k`: `S=k ↦ S:=k+1`; `burn_k`: `S=k ↦ S:=dead`;
`cap_{k,j}` (`j<k`): `S=k ↦ R:=j` (distinct observable outcomes);
`stutter`: `S=dead ↦ S:=dead`. Milestones `O_k = {S=k+1}`; `Cap(k+1)` is the
set of observable outcomes `j<k+1` achievable by a single enabled event from
stage `k+1`; `Cap(k+1) ⊊ Cap(k+2)` unbounded. Along
`advance_0 advance_1 ...`, `x_0` is not in any `O_k`, every `O_{k+1}` is
reachable only through `O_k`, and `Cap` is strictly increasing and retained
(every earlier outcome remains reproducible at later stages). Hence `Cum-∃`
true, so L6/L2 true for every finite stage. `burn_0 stutter^ω` is WF/SF/GF-fair
and avoids every `O_k`; at each stage `k` uniform μ chooses `advance` or `burn`
with equal probability (the `cap` events loop without changing `S`), so
`P(reach O_k)=2^{-(k+1)}` and `P(unbounded chain)=0`. Disturbance
`S=m ↦ S:=dead` (m≥1) is irreparable, so no milestone `O_k` is self-maintaining.
Hence L7 ⇏ L5, L7 ⇏ FR, L7 ⇏ T. This also shows unboundedness is non-count:
`Cap` is a behavioural outcome profile, not `|V|` or event count.

### W7 — `tick_tock` (finite; recurrence without accumulation)

Single site `s∈{0,1}`, `x_0=0`; events `t0:0↦1`, `t1:1↦0`; `O={1}`. Every
fair infinite history alternates forever and visits `O` infinitely often:
`FR` hit/recur true (for appropriate modes), `persist` false, `T` hit/recur
true, `persist` false. No capability grows; finite state; `Cum-∃` false. Shows
unbounded time/event count and fair recurrence are not L7; finite systems cannot
satisfy L7.

### W8 — `repair_with_bad_seed` (finite; SM∃, not FR/T)

Sites `s0,s1∈{0,1}`, `x_0=(0,0)`; events `form`: `(0,0)↦s0:=1` (reaches
`O={(1,0)}`); `bad`: `(0,0)↦s1:=1` (reaches terminal `(0,1)`); disturbance `d`:
`s0=1↦s0:=0`. From `O`, `d` returns to `(0,0)`, and `form` repairs to `O`, so
`SM∃` true (repair path exists); but `bad` is a fair terminal trap and uniform
μ fails with probability `1/2`. So `T` and `FR_SF/FR_WF/FR_GF` are false (`bad`
is a fair terminal trap for all declared fair classes). Shows `L5 ⇏ L4/T` even
in finite systems for base existential repair.

### W9 — `summable_offer` (infinite; FR true, a.s. typical false)

Sites `C:ℕ`, `G:{0,1}`, `x_0=(0,0)`; events `inc`: `C:=C+1` always;
`h`: enabled iff `G=0`, writes `G:=1`. `O={G=1}`. Let the state-dependent
kernel at full state `(C=n,G=0)` choose `h` with probability `2^{-(n+2)}` and
`inc` with the remaining probability (at `G=1`, only `inc` is enabled, with
probability `1`). This is a time-homogeneous kernel on states `(C,G)`, finite
branching and full support at every state, but infinite-state. Every WF/SF-fair
history must take `h` at some finite time (if not, `h` is continuously enabled
and chosen finitely often, violating WF), so `FR_WF` and `FR_SF` (event and
site) true. But `P_μ(never h)=∏_{n≥0}(1-2^{-(n+2)})≈0.577576190173>0`
(exact numerical value; since `∑ 2^{-(n+2)}=1/2` the product converges to a
positive constant), so `T` false (while `T+` true). In particular, W9 refutes
the claim that finite branching plus state-based full support automatically
makes `μ` a.s. event/site-fair: the sum of selection probabilities for the
continuously enabled event `h` along `inc^ω` is `1/2<∞`. This state-dependent
(counter-indexed) kernel is flagged as a hand-declared law, not a canonical
uniform rule; it separates fair robustness from μ-almost-sure typicality and
shows the extra hypothesis “μ is a.s. fair” in `FR⇒T` is not redundant. Because
`inc^ω` visits no state twice, it is also Gouda transition-fair; thus W9
separates event/site WF/SF from `T` but does **not** separate
`FR^{run}_{GF}` from `T` (see F4 and the two-state GF witness).

### W10 — `repairable_two_stage` (finite; L5 ∧ L6, not L7)

Sites `s0,s1∈{0,1,2,3}`, `x_0=(0,0)`. Events: `seed`: `(0,0)↦s0:=1` (`O₁`);
`advance`: `(1,0)↦s0:=2`; `build2`: `(2,0)↦s1:=1` (`O₂`);
`fix_s0`: `(0,1)↦s0:=2`; `fix_s1`: `(1,1)↦s0:=2`. Disturbances can reset
either site to `0`. Every one of the six reachable states has a legal path to
`O₂=(2,1)` (the listed transitions are deterministic to `O₂`), and resetting a
site to `0` lands in one of those six states; hence `Attr_U(O₂)` is `D`-closed
and `SM∃`/`SM_F`/`SM_μ` hold for target `O₂`. `seed` makes `O₁` reachable;
`build2` is enabled only after `O₁` and `advance`, and no path reaches `O₂`
without `O₁`; hence `SE(O₁,O₂)` holds. Finite state and bounded capability ⇒ no L7. Shows `L5 ∧ L6 ⇏ L7`; the
missing requirement is unbounded capacity/generative closure, not merely repair
plus one-shot enablement.

### W11 — `intermittent_offer` (finite; FR_SF/FR_GF true, FR_WF false, T true)

Site `S∈{0,1}`, `G∈{0,1}`, `x_0=(0,0)`; events `b`: `S=0↦S:=1`; `c`:
`S=1,G=0↦S:=0`; `a`: `S=1,G=0↦G:=1`; `O={G=1}`. The infinite history
`b c b c ...` never chooses `a`. `a` is enabled at infinitely many prefixes
(every visit to `S=1`) but not cofinitely (disabled at `S=0`); `b,c` are chosen
infinitely often, so this history is WF-fair but not SF-fair (and not GF-fair:
state `(1,0)` recurs infinitely and transition `a` is never taken). Every
SF-fair history must choose `a` (if it never does, `a` is enabled infinitely
often but chosen finitely), hence `FR_SF` and `FR_GF` true while `FR_WF` false.
Uniform μ chooses `a` or `c` equiprobably at each visit to `S=1`, so
`P(never a)=0`: `T` hit/persist true. Thus finite systems separate `T` from
full `FR_WF`; the finite equivalence is with Gouda transition strong fairness
(F1–F4).

### W12 — `label_vs_transition` (finite; T and FR_GF true, FR_event-SF false)

States `q,q',G`, `x_0=q`, `O={G}`; event labels `e,r`: `e` is enabled at both
`q` and `q'`, with `q --e--> G` and `q' --e--> q'`; `r` toggles `q <-> q'`
(enabled at both); `G` is absorbing (self-loop stutter when an action is
required at every state). Put `e` at site 1 and `r` at site 2; use full-support
uniform μ over enabled events. `G` is the unique reachable bottom SCC (no
avoid-`O` closed end component), so `T(hit)=T(persist)=1` and every Gouda-fair
run hits `G` (if `q` recurs, transition `(q,e,G)` must occur infinitely often).
The run
`q --r--> q' --e--> q' --r--> q --r--> q' --e--> ...`
recurs at `q` and `q'`, fires label `e` infinitely often (at `q'`) and `r`
infinitely often, so it is event-label- and site-strong-fair (and weakly fair),
but it is not Gouda-fair because transition `(q,e,G)` is enabled at recurring
`q` and never taken. Hence `FR^{run}_{GF}(hit/persist)` is true while
`FR^{run}_{SF_label}(hit/persist)` and `FR^{run}_{SF_site}(hit/persist)` are
false. This is exactly the T8 counterexample of
`programs/B_scheduling_team2.md` §5.2; it also refutes the false proof step in
earlier F1 drafts that event strong fairness forces every enabled transition
from a recurring state.

## 5. Is the hierarchy total?

No. The partial order (ignoring the definitional L1≡L2 collapse) has:

```
                L7 (Cum-∃)
                 │  (by definition: gateway + retention + unbounded Cap)
                 ▼
                L6 (SE)
                 │
                 ▼
L1 ≡ L2 (legal reach) ◄── L3 (Typ^a.s.)  [finite full support: L3 ⇔ FR^{run}_GF]
        ▲                    ▲
        │                    │ finite: FR_WF ⇒ FR_SF ⇒ FR_GF; strict W11/T8
        ├── L4_SF ───────────┘
        ├── L4_WF (strictly implies L4_SF; not implied by T even finite)
        ├── L5 (SM∃)  [incomparable with L6, L4, L3; W3/W4/W5/W8]
        └── L7 ──► L6, L2, but not L5/L4/L3 (W6)
```

Key incomparabilities/witnesses:

- **L5 vs L6**: W4 (L5, not L6) and W5 (L6, not L5).
- **L5 vs L3/L4**: W3 (L3/FR, not L5), W8 (L5, not T/FR).
- **L4 vs L6**: W4 (L4, not L6), W6 (L6, not L4).
- **L7 vs L5/L4/L3**: W6 (L7, not any of them); L5/L4/T do not give L7
  (W4, W7).
- **L3 vs L4**: finite full support `T ⇔ FR^{run}_{GF}` (F1/F2),
  `FR^{run}_{SF_γ} ⇒ T` with converse false (W12/T8), and
  `T ⇏ FR^{run}_{WF}` (W11); infinite: `T ⇏ FR_SF/GF` (W2), and `FR_SF ⇏ T`
  without μ a.s. fair (W9, event/site; W9's `inc^ω` is GF-fair, so the GF
  separation uses the two-state kernel in F4).
- **L5 ∧ L6 vs L7**: W10 (both, not L7); need unbounded capacity and
  non-capping generative depth.

**Finite / bounded / unbounded.**

- *Finite-state*: L1≡L2; `T+`≡L2; T(hit)⇔FR^{run}_{GF}(hit)⇔no closed end
  component disjoint from `O` reachable from `x_0` by a path avoiding `O`
  (equivalently, after stopping at `O`, every reachable bottom SCC meets `O`);
  T(persist)⇔FR^{run}_{GF}(persist)⇔all reachable bottom SCCs ⊆ `O` in the
  unstopped chain; event/site `FR_SF` gives only `FR_SF⇒T` (W12/T8);
  `FR_WF ⇒ FR_SF ⇒ FR_GF` strictly at both steps (W11; W12/T8); L7 impossible;
  L5/L6 realisable and incomparable (W4, W5, W8, W10).
- *Bounded-site/unbounded-state*: finite sites but unbounded counters/event
  families can make X infinite. L7 possible only if there is an unbounded
  non-count capability chain and unbounded construction depth; finite capacity
  or fixed event budget forbids L7 (local-write lower bound). Unbounded state
  alone does not give L7 (W2, W6, W7).
- *Unbounded/growing*: L7 realisable (W6); positive probability of each finite
  stage does not imply positive probability of the unbounded chain
  (`P(Cum)` may be 0, W6); unbounded event count/recurrence is not cumulative
  (W7); probability and fairness separate (W2, W9). “Sustained” is an
  order-theoretic/infinite-history condition (every finite prefix has its
  inherited past; no global clock), not a claim about an external time
  parameter.

## 6. Lean-ready theorem and counterexample list

The finite core is directly encodable using the existing `LocalEvent` /
`LocalState` / `applyEvent` / `runLocal` pattern in
`experiments/autonomous_organization/AutonomousOrganization.lean` augmented with
states, enabledness, outcomes and fairness. Infinite probabilistic claims need a
separate measure-theoretic layer (Mathlib `MeasureTheory` or exact finite
truncations); this note flags which statements are first-pass finite Lean
targets. No `sorry`/`admit`/`native_decide`/`unsafe`/custom axioms.

### 6.1 Definitions (Lean-ready)

- `LocalUniverse (V X A : Type)` with `read write : A → Finset V`, `rule`,
  `init : ∀ v, X v`; `Enabled x a`; `Step x a x'`; `LegalWord x w`; `Run`.
- `Independent a b : Prop` (from footprints); `TraceEquiv w w'` (adjacent
  independent swaps); `CausalTrace`.
- `FairStrong γ h`, `FairWeak γ h`, `FairTransition h` (Gouda: every enabled
  state transition from a state visited infinitely often occurs infinitely
  often) for `h : ℕ → Option (A × X)` (with `∀ᶠ` / `Frequently` or explicit
  `∃^∞` predicates); finite maximal histories included as fair; `FairTrace F τ`
  (every infinite linearisation `F`-fair).
- `Org : X → Prop`; `Hit O h`, `Persist O h`, `Recur O h`.
- `PlannerAchievable U O`, `LegallyReachable U O` (definitionally equal);
  `TypA.s. μ O m`, `TypPos μ O m`; `FRrun F O m` (run-level) and
  `FRtrace F O m` (every-linearisation convention), kept distinct;
  `SelfMaint U D O` (with legal attractor `Attr_O`, `Reach_O`, `Affected`,
  `DClose Attr_O`);
  `SelfEnabling U O1 O2` (`NoBypass`, `NewCap`);
  `Cumulative U O Cap Ret` (infinite history, monotone prefix milestones,
  gateway, retention, unbounded `Cap`).

### 6.2 Theorems (finite core first, then infinite statements)

1. **`planner_iff_legal`**: `PlannerAchievable U O ↔ LegallyReachable U O`.
2. **`commute_independent`**: independent enabled events commute; finite
   `TraceEquiv` words have equal endpoints; endpoint reachability is
   trace-invariant.
3. **`pos_typ_iff_legal`**: full-support `μ` ⇒ `TypPos μ O hit ↔
   LegallyReachable U O`.
4. **`typ_implies_legal`**: `TypA.s. μ O m → LegallyReachable U O` (for
   nonempty `m`).
5. **`fair_implies_legal`**: `FairNonempty F → (∀ h ∈ F, Hit O h) →
   LegallyReachable U O`.
6. **`finite_end_component_hit`** (F1): finite `U`, full-support `μ`, `x_0 ∉ O`
   ⇒ `TypA.s. μ O hit ↔ FRrun FairTransition O hit ↔ ∀ C, ClosedEndComponent C
   → ReachableAvoiding O C → C ∩ O ≠ ∅`, where `ReachableAvoiding O C` means
   `C` is reachable from `x_0` by a legal path staying in `X \ O` (not mere
   `Reachable C`; equivalently, after stopping at `O`, the stopped chain has
   no reachable bottom SCC disjoint from `O`). For event/site strong fairness,
   prove separately `FRrun FairStrong γ O hit → TypA.s. μ O hit` (and the
   persist analogue); the converse fails (W12/T8: `FRrun FairTransition` true,
   `FRrun FairStrong` false).
7. **`finite_bottom_scc_persist`** (F2): finite `U`, full support ⇒
   `TypA.s. μ O persist ↔ FRrun FairTransition O persist ↔ ∀ C, BottomSCC C
   → Reachable C → C ⊆ O`; event/site SF gives only the implication.
8. **`wf_strictly_stronger`**: finite full support,
   `FRrun FairWeak O m → FRrun FairStrong γ O m → FRrun FairTransition O m`;
   strictness at both steps (W11 for WF vs SF/GF; W12/T8 for SF vs GF);
   `¬ (FRrun FairTransition O hit → FRrun FairWeak O hit)` (W11).
9. **`infinite_boundaries`**: infinite deterministic constructions W2 and W6
   satisfy the legal/fair predicates; with a declared `μ`, W2 gives
   `TypA.s. ∧ ¬FR_SF ∧ ¬FR_GF`; W9 (explicit kernel) gives `FR_SF ∧ ¬TypA.s.`
   but its `inc^ω` is GF-fair; the two-state kernel in F4 gives
   `FR_GF ∧ ¬TypA.s.`.
10. **`selfMaint_implies_legal`**, **`selfEnabling_implies_legal`**;
    **`sm_not_se`** (W4), **`se_not_sm`** (W5), **`sm_not_fr_or_typ`** (W8),
    **`se_not_fr`** (W6), **`cum_not_sm`** (W6), **`sm_and_se_not_cum`**
    (W10).
11. **`finite_not_cumulative`**: `[Fintype X]` (or finitely many `Cap`
    values) ⇒ `¬ Cumulative U O Cap Ret`.
12. **`bounded_budget_not_cumulative`**: a chain with unbounded milestones
    needs unbounded prefix length; one-site-write lower bound (`first_writer_necessity`,
    `autonomous_accumulation_lower_bound`) gives `k` newly active sites requiring
    `≥ k` events; hence no fixed budget supports unbounded new structure.
13. **`representation_invariance`**: bijective site/value/event relabelling and
    trace quotient transport all levels; pushforward `μ` on traces (not raw
    linearisation counts) is the invariant probability object.
14. **`selfMaint_modes`**: `SM_F → SM_∃` and `SM_μ → SM_∃`; W8 shows the
    converses fail.
15. **`gouda_vs_event_sf_and_open_trace_transfer`**: W12/T8 shows event/site
    strong fairness does not imply Gouda transition fairness. T7 (B Team 2)
    supplies trace-equivalent finite words `aabb` and `abab` with different
    intermediate states, but they do **not** witness a Gouda fairness
    difference: their periodic repetitions `(aabb)^ω` and `(abab)^ω` are both
    Gouda-unfair. Whether one infinite trace admits linearisations with
    different Gouda fairness remains open; no transfer of F1/F2 to the
    every-linearisation `FR^{tr}_{GF}` convention is claimed.

### 6.3 Counterexample list (formalisation targets)

Finite, kernel-decidable (no `native_decide`; explicit case proofs):
`W1 branch_deadlock`, `W3 fragile_success`, `W4 repair_static`,
`W5 consume_pipeline`, `W7 tick_tock`, `W8 repair_with_bad_seed`,
`W10 repairable_two_stage`, `W11 intermittent_offer`, `W12 label_vs_transition`
(T8). Infinite/measure counterexamples: `W2 sudden_chance` (fair vs a.s.
typical), `W6 one_way_unbounded` (L7 vs repair/fairness/typicality; stagewise
finite truncations are decidable), `W9 summable_offer` (not a.s.
event/site-fair; requires probability layer; event/site only, not GF), plus the two-state
non-full-support GF kernel in F4.

## 7. Prior art and evidence record

Searches used sparingly: fairness/weak-strong definitions, Mazurkiewicz trace /
non-interleaving fairness, finite-MDP almost-sure/fair reachability, autopoiesis
and open-ended evolution. Primary sources actually read:

1. **K. R. Apt and E.-R. Olderog**, “Proof Rules and Transformations Dealing
   with Fairness,” *Science of Computer Programming* **3** (1983), 65–100.
   Definitions of weak and strong fairness on p. 68: finite terminating (1) and
   failing (2) computation sequences are fair; weak fairness: if guard `B_i` is
   almost always true then `S_i` is chosen infinitely often; strong fairness:
   if `B_i` is infinitely often true then `S_i` is chosen infinitely often.
   URL: https://ir.cwi.nl/pub/10274/10274D.pdf (PDF pp. 3–4; printed pp. 67–68).
   Used for Def. 1.3 and finite-deadlock convention; no claim imported beyond
   these definitions.
2. **M. Z. Kwiatkowska**, *Fairness for Non-Interleaving Concurrency*, PhD
   thesis, University of Leicester, 1989. Abstract p. i; Introduction pp. 2–5
   (no global clock and no centralised scheduler); pp. 14–15 (process vs event
   fairness do not coincide; the `print('a')/print('b')/print('c')` example);
   Chapter 4, pp. 119–130 (“Fairness for Non-Interleaving Concurrency”; trace
   semantics, anomalies of naive interleaving fairness, event/process fairness
   hierarchy). URL:
   https://wcl.cs.rpi.edu/pilots/library/papers/consensus/1989kwiatkowskamzphd.pdf.
   Used for causal-independence/trace framing and fairness-granularity caveat.
   Our finite end-component theorem (F1/F2) is proved here directly; the thesis is
   prior art for the non-interleaving problem, not a source for that theorem.
3. **W. Banzhaf, B. Baumgaertner, G. Beslon, R. Doursat, J. A. Foster,
   B. McMullin, V. V. de Melo, T. Miconi, L. Spector, S. Stepney and R. White**,
   “Defining and simulating open-ended novelty: requirements, guidelines, and
   challenges,” *Theory in Biosciences* **135** (2016), 131–161,
   doi:10.1007/s12064-016-0229-7. pp. 133–134 distinguish open-endedness as
   continual novelty/unbounded evolution/complexity and warn that “absence of
   time limit within a small set of possible outcomes … is the hallmark of
   attractor dynamics … it has nevertheless reached an end state”; Taylor's
   criterion requires an indefinite variety of phenotypes rather than cycling
   through a finite set. URL:
   https://www.cs.mun.ca/~banzhaf/papers/OEE_2016.pdf. Used to motivate L7's
   non-count, non-cycle, unbounded-capability clauses.
4. **C. Rider**, “Closure of Constraints as a Theoretical Model,”
   *Philosophy of Science* **92**(3) (2025), 548–565 (secondary discussion of
   Moreno–Mossio–Montévil–Bich autonomy theory). Section 3 describes
   organisational closure as self-regulation, self-maintenance and self-repair
   through mutually constraining components whose boundary conditions are
   maintained by the system, while remaining thermodynamically open; it
   distinguishes such closure from a feedback loop or externally held
   structure. URL:
   https://www.cambridge.org/core/journals/philosophy-of-science/article/closure-of-constraints-as-a-theoretical-model/66F5B26F146D1DF12CB1B3019B50734A.
   Used only as conceptual motivation for L5's D-closure/affectedness
   conditions; the primary formalisation here is our own.
5. **Baier–Katoen**, *Principles of Model Checking* (MIT Press, 2008), Chapter
   10.6.5 “Fairness,” p. 883 ff. (TOC verified: §10.6.5 at p. 883; §10.6.4
   at p. 880). Standard finite-MDP fair-scheduler/end-component theory is
   neighbouring prior art for F1/F2; exact Theorem 10.133 was not verified from a
   readable page in this session, so no theorem number is claimed here and F1/F2
   are proved directly under our stated hypotheses.
6. **M. G. Gouda**, “The Theory of Weak Stabilization,” in A. K. Datta and
   T. Herman (eds.), *WSS 2001*, LNCS **2194**, Springer, 2001, pp. 114–123.
   §5, p. 120: strong fairness is defined on transitions: “for every transition
   `(p,q)` of system S, if state `p` occurs infinitely many times in the
   computation, then transition `(p,q)` occurs infinitely many times”; Theorem 8,
   pp. 120–121: finite-state weak stabilization to closed `P` gives stabilization
   to `P` under strong fairness. URL:
   https://www.cs.utexas.edu/~gouda/papers/conference/The%20Theory%20of%20Weak%20Stabilization.pdf.
   Primary text read; used for Def. 1.3 GF and F1/F2 finite boundary.
7. **S. Dubois and S. Tixeuil**, “A Taxonomy of Daemons in Self-stabilization,”
   arXiv:1110.0334 [cs.DC], 2011. Definitions 3–5, pp. 5–6: weak, strong and
   Gouda fairness; Definition 5 (Gouda) requires every transition from a
   configuration occurring infinitely often eventually to occur. Proposition 2,
   pp. 6–7: `GF ⊊ SF ⊊ WF ⊊ D` for their process/vertex fairness granularity
   (so their SF is not transition-level GF). URL: https://arxiv.org/abs/1110.0334.
   Primary text read; used for the granularity strictness and T8/W12 boundary.

Established versus new: fairness definitions, non-interleaving fairness
granularity, open-endedness cautions and organisational-closure motivation are
established prior art. The explicit seven-level LES definitions, L1≡L2
collapse, finite run-level `T⇔FR_GF` end-component collapse with event/site
`FR_SF` strictly stronger (W12/T8) and `FR_WF` strictness (W11), infinite
separations W2/W6/W9 (with the GF qualification), non-total-hierarchy witnesses
W3–W12, and the Lean-ready theorem/counterexample list are this note's
contribution. All finite/nonexistence claims are proved by construction above;
the infinite probabilistic claims W2/W6/W9 are exact statements about the
declared kernels.

## 8. Risks and open items

- The L7 capability profile `Cap` must ultimately be defined observably
  (generator/observer separation), not by an event-label list; W6's `R:=j`
  outcomes are a stand-in for a behavioural profile. A general representation-
  invariant capability order remains open.
- The self-maintenance definition quantifies over all finite local disturbance
  sequences; under an infinite adversarial disturbance stream, `SM_F`/`SM_μ`
  need a separate disturbance fairness/measure assumption, not yet fixed.
- `L1^C` exogenous planner power is a calibration/control notion; experiments
  must report separately whether a trajectory used non-endogenous interventions.
- Infinite-system typicality requires choosing a trace-level probability law;
  uniform-over-enabled-events weights linearisations and must be compared with
  trace-reweighted and local-stochastic alternatives.
- Fairness trace convention remains open: F1–F4 are proved for run-level Gouda
  transition fairness; every-linearisation trace fairness and transition
  fairness on the trace quotient are not claimed (T8/W12; T7's finite words
  only witness different intermediate states, and both periodic repetitions
  are Gouda-unfair, so a genuine infinite-run trace-noninvariance witness is
  still open), and event/site SF is strictly weaker than GF.
- All physical/quantum/gravity lifts remain conditional and unclaimed.
