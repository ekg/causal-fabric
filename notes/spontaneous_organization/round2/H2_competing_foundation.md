# H2 — Competing foundation: Current-Supported Maintenance (CSM)

*Round 2, Program H (independent speculative approaches), team H2. Working note,
2026-12-31. Additive artifact; no existing result changed. Toy artifacts:
`experiments/spontaneous_organization/round2/h_foundations/`
(`csm_foundation.py`, `data/raw.json`, `test_csm_foundation.py`, `README.md`).*

**Status and scope.** This is a *proposal* for an alternative mathematical
foundation, with exact finite calibration witnesses and exact counterexamples.
It is not an empirical or asymptotic theory, does not demonstrate spontaneous
formation or cumulative generativity, and makes no physical, quantum,
gravitational, agency or evolutionary-selection claim. No priority claim is
made; the thermodynamic machinery used is standard and is cited. H1's main note
was not present in the working tree at drafting, but H1's committed artifact
README (`experiments/spontaneous_organization/round2/h_foundations/H1_OCS_README.md`)
identifies H1 as the **Operational Context Sheaf (OCS)** foundation (a finite
possibilistic behavior presheaf / global-section obstruction formalism). This
note was built independently from `DIRECTION.md`, the Round-2 orientation and
the primary literature; the H1 contrast in §1 is based on that artifact README,
not on H1's note text.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** `DIRECTION.md` asks what the
   existence of sustained, generative computation requires of a world, and the
   Round-2 operator directive sharpens this to: *under what conditions can an
   organization maintain and develop the causal fabric necessary for its own
   continued existence?* This note isolates the thermodynamic half of that
   question: when is a recurrent causal structure **maintained by its own
   activity** rather than by a supplied potential well, an initial condition, or
   reversible relaxation? It proposes to treat the causal fabric operationally
   as the oriented network of event types actually carrying stationary current
   in a declared finite Markov law.
2. **Alternative explanations, competing formulations and assumptions.**
   Apparent persistence/order can be explained by (i) a static equilibrium
   potential well (a crystal); (ii) a reversible rate bias ("hidden repair
   scheduler" in the rates); (iii) homogeneous driven circulation with positive
   entropy production but no differentiated role; (iv) reference/quench choice
   (a uniform-symmetric, potential-preserving or tree-preserving zero-affinity
   reference can classify the same law differently); (v) process-measure choice
   (time occupancy vs event counts); (vi) absorption extinction vs
   flow/quench extinction. Assumptions declared: a finite operational state set
   (an abstract distinction space, not a supplied spatial geometry); a finite
   Markov law with rational rates (the law is supplied; no primitive global
   clock); a declared process measure; cycle affinity and entropy production as
   the drive signatures; `Aut(w)`-relative differentiation. No target
   role/predicate, root, lattice, metric or graph topology is assumed; the
   transition support is part of the law, not space.
3. **What counts as advance, boundary result, failure.** Advance: an
   alternative formalization whose primitive object is the current-bearing
   causal fabric, with exact minimality (no drive below three states), exact
   rational current/EPR/quench/committor/absorption values, and sharp
   counterexamples separating persistence, drive, selection, organization and
   lifetime. Boundary results count as progress: measure- and
   reference-dependence of "selection"; role-dependent extinction; stationary
   snapshots cannot orient a current; fixed finite linear laws cannot express
   self-enabling. Failure would be treating positive EPR as organization, using
   one occupancy scalar, or claiming the toy shows spontaneous formation or
   cumulative organization.
4. **Avoiding count/checklist progress.** The counts reported below (100
   two-state pairs, 4096 three-state single-cycle laws, 13 tests) are
   verification scaffolding only. The conceptual content is the set of
   definitions D1–D8 and the seven counterexamples C1–C7; no theorem count,
   probe count, certificate or audit checklist is treated as progress on the
   central question. No audit loop was run (the operator directive closes the
   procedural audit loop), and this foundation was not formalized in Lean.
5. **Unresolved / redirection.** The foundation is finite-state and its
   examples are single-cycle; it has no formation-from-homogeneous-components
   theorem, no generativity proof, no explicit reservoir/chemostat derivation
   (cycle affinities are coarse-grained inputs), no infinite-state/asymptotic
   survival theory, and no full causal-state observer reconstruction. If later
   work supplies a canonical drive-off reference or proves that the relevant
   quench dependence is gauge artefact, §3.4 C3/C4 weaken; if not,
   "drive-selected" claims should be replaced by the gauge-free
   current/affinity claims. The definitions should be redirected, not defended,
   if the program's other lanes find a non-thermodynamic criterion that
   classifies the same phenomena more invariantly.

---

## 1. Relation to the dominant strategy, Round-1 H, and prior art

The dominant Round-2 lanes A–G use finite local-event worlds, reachability and
repair words, fixed/adaptive topology registers, scheduler classes, blinded
discovery and information/tensor invariants. CSM is deliberately different in
primitive, criterion and verdict:

| Foundation | Primitive object | Organization / maintenance criterion | Contrast with CSM |
|---|---|---|---|
| Round-1 H1 — Distinction-Event Worlds (DEW), COT/RAF closure | multiset rewriting (`e: I_e -> O_e`), histories, recurrent turnover support `S_infty(h)` | productive closure + recoverable co-realization; RAF/CAF; constraint closure | no token rewriting here; states are abstract configurations; CSM adds **drive (cycle affinity) and current topology**. A reversible 2-state well satisfies a word-repair/closure criterion but has `J=0`, `sigma=0`; CSM denies self-maintenance |
| Round-1 H2 — Self-Restoring Operational Sectors (SROS) | supplied potential supports, pre-registered readout partition `O`, disturbance class | sector invariant under `L`, differentiated by `G_L`, `r`-restoration | no pre-registered sector or readout; the current fabric selects itself; repair is a **committor** under the declared stochastic law, not an existential restoration word; differentiation is symmetry/current-profile based, not readout based |
| Round-2 H1 — Operational Context Sheaf (OCS) (per `H1_OCS_README.md`) | finite possibilistic behavior presheaf over a declared context cover; local nonempty binary relations; global sections | compatible local behaviors that have a nonempty global section; obstruction = compatible but no global section; `H^1` GF(2) cycle labelings; cover-relative | **Different axis entirely:** OCS is possibilistic/relational/context-compatibility (global realizability of local margins), with no probabilities, rates, stationary currents, affinities, EPR or committor. CSM is probabilistic/dynamical and asks whether a current-supported fabric is maintained and survives/extincts. OCS's crystal `{00},{00},{00}` and CSM's `S_crystal2` are different controls (global-section count vs equilibrium occupancy); OCS's anticorrelated obstruction `N,N,N` is a compatibility obstruction with 0 global modes, whereas CSM's homogeneous driven ring `N` is a positive-EPR circulation with uniform occupancy. The two foundations do not reduce to each other |
| Round-2 lanes A–G (dominant) | finite one-site-write local events, cost budgets, state-graph reachability, topology registers, schedulers, discovery labs | existential repair word / periodic / accumulation; extinction obstruction under uniform enabled-event selection; geometry as shortest-path/response under supplied/registered topology; observer-interface ladders | CSM replaces reachability/cost by **stationary currents, cycle affinity, EPR, committor and MFPT**, and separates measure/reference layers; no target state, no supplied topology, no scheduler fairness assumption; exact disagreements in §4 |
| COT / RAF / closure of constraints | closed self-maintaining species sets; constructive vs non-constructive RAF; constraints acting on processes | static closure, schedulability, mutual constraint dependence | closure is neither necessary nor sufficient for current-supported maintenance here; CSM is a different axis (drive/current), not a closure notion |
| Self-stabilization (Dijkstra 1974) | supplied legitimate predicate, daemon fairness | convergence to legitimate set from all states | CSM has no legitimate predicate and no fairness quantifier; uses declared probabilistic process measures |
| Stochastic thermodynamics (Schnakenberg 1976; Andrieux–Gaspard 2007; Altaner et al. 2012; Seifert 2012) | master equation / jump chain, currents, affinities, entropy production | NESS/equilibrium classification | **machinery borrowed and cited; not claimed as new.** CSM repurposes it as a foundation for organization and adds operational criteria, minimality and counterexamples |
| Dissipative adaptation / thermodynamic depth (England 2013, 2015; Perunov–Marsland–England 2016; Lloyd–Pagels 1988; Crutchfield–Shalizi 1999) | entropy production bounds; depth of histories/macrostates | tendency toward dissipation-reliable states; depth measures | CSM makes **no dissipation-magnitude principle**; EPR>0 is only a time-asymmetry signature; the macrostate-arbitrariness critique of thermodynamic depth (Crutchfield–Shalizi 1999) is respected by defining candidates from the law's current fabric rather than a supplied coarse-graining |
| Closure of constraints / organizational function (Montévil–Mossio 2015; Mossio–Saborido–Moreno 2009) | constraints acting on processes with time scales; function = closure + differentiation | overall/strict closure; functional differentiation | not adopted; the `Aut(w)` differentiation below is symmetry-based, not functional; flames/hurricanes (Mossio et al. 2009) are the boundary reminder that closure/self-maintenance does not imply function or generative organization |

---

## 2. Operational definitions

### D1. World, histories, declared process measures

A **world** is `W = (X, w)` with finite nonempty state set `X` of operational
configurations (distinctions; no supplied spatial/metric structure) and a rate
function `w: X x X -> Q_{>=0}` with `w(x,x)=0` and finite support. A **history**
is a finite path `x_0 -> x_1 -> ... -> x_n` with `w(x_t, x_{t+1}) > 0`; event
order is the only primitive temporal order. No global clock or single physical
time is assumed.

Two **declared process measures** are used, and every claim is evaluated under
both:

- `mu_J`, the **event-count (jump) measure**: stationary distribution of the
  embedded jump chain `p(x,y) = w(x,y) / k(x)`, `k(x) = sum_{z != x} w(x,z)`;
- `mu_T`, the **time-occupancy measure**: stationary distribution of the
  continuous-time master equation `Q = w - diag(k)`.

`mu_T` is a declared measure (a modelling choice), not a primitive global time;
`mu_J` is clock-free. In an irreducible finite law both are unique. `mu_J` and
`mu_T` can rank the same states differently; every verdict must declare which
measure is used (C4).

### D2. Potential fabric, active fabric, cycle affinity

- **Potential causal fabric:** `P(W) = {(x,y): w(x,y) > 0}` — the law's support.
- **Edge/cycle affinities:** if `w(y,x)>0`, `B(x,y) = ln(w(x,y)/w(y,x))`;
  for a directed simple cycle `C`, `A(C) = sum_{e in C} B(e) =
  ln( prod_{e in C} w(e) / prod_{e in C} w(e*) )`, where `e*` is the reverse
  edge. `A(C)` is independent of the stationary law and of the declared
  measure (the `mu` factors telescope around a closed loop); this is the
  rate-level edge affinity of Andrieux–Gaspard 2007 Eq. (14), whose cycle sums
  equal the steady-state affinity sums of their Eq. (11) (their Eq. (13)) and
  are the Schnakenberg cycle affinities (their Eqs. (16)–(18)).
- **Declared-measure transition matrix:** `M = w` (for `mu_T`) or `M = p` (for
  `mu_J`). **Stationary current** `J_mu(x,y) = mu(x) M(x,y) - mu(y) M(y,x)`.
- **Active causal fabric:** `A_mu(W) = {(x,y): J_mu(x,y) != 0}`; its **net
  orientation** orients `(x,y)` as `x -> y` when `J_mu(x,y) > 0`.
- **Kirchhoff condition:** `sum_y J_mu(x,y) = 0` at every state (verified
  exactly in all worlds).

**Lemma 1 (standard; cited).** For a finite irreducible law and either measure:
`mu` satisfies detailed balance iff `J_mu = 0` on every edge iff every cycle
affinity `A(C) = 0`. This is the equilibrium/reversible case; `A_mu` is empty.
Source: Andrieux–Gaspard 2007 §II.A–B, Eqs. (4)–(8), (11)–(14) (PDF pp. 2–5);
Altaner et al. 2012 §II, §VIII, Eqs. (4), (6), (27)–(29) (PDF pp. 2–6).

### D3. Steady-state entropy production

For declared `mu`,
`sigma_mu = sum_{x<y} J_mu(x,y) ln( mu(x) M(x,y) / (mu(y) M(y,x)) ) >= 0`,
equal to `0` iff `J_mu = 0`. For a single directed cycle, `sigma_mu = J_C *
A(C)` with `J_C` the cycle current and `A(C)` the cycle affinity. Standard
expressions: Andrieux–Gaspard 2007 Eq. (4); Altaner et al. 2012 Eq. (28)–(29).
`sigma_mu > 0` certifies drive/time-asymmetry, **not** organization.

### D4. Differentiated current-supported organization

Let `Aut(W) = { f: X bijection with w(f(x),f(y)) = w(x,y) for all x,y }`.
A nonempty active fabric is **differentiated** if `Aut(W)` does not act
transitively on its support. A **current-supported organization** (CSO) is a
maximal flow-closed connected component `O` of the net-current orientation that
is differentiated. Equivalently, every state of `O` lies on a directed
net-current cycle, no net current crosses `O`, and the current-incidence
profiles `(J_mu(x, .))_{x in O}` have at least two `Aut(W)`-orbits. This is a
declared definition (a proposal, not a theorem); it is deliberately weaker than
functional/organizational differentiation and is not claimed to capture it.

### D5. Self-maintenance

Relative to a declared measure `mu`, a declared damage intervention `D: O -> X`
and a declared loss set `Z subset X`, a CSO `O` is **self-maintaining** if:

1. **Regeneration/throughput:** `O` supports a nonempty active directed cycle
   (equivalently `A(C) != 0` for some cycle in `O`), so every role in `O` is
   traversed by the current rather than supplied once;
2. **Autonomous repair:** the committor `q(x) = P_x(hit O before Z)` from the
   damaged state(s) `D(o)` is high (reported exactly; no threshold is used to
   certify the toy);
3. **Drive dependence:** under at least one declared drive-off reference
   (zero-affinity reference, §3.3), the active fabric of `O` empties or (2)
   fails.

**Qualification.** Only (1) with `A(C) != 0` and the actual (2) are gauge-free;
(3) is *reference-relative* and is reported as a comparison, not a theorem.
C3 demonstrates that different legitimate references disagree. Equations (1)
and (2) do not require (3); they already fail for static equilibrium wells
(C1, C5) and for homogeneous circulation (C2).

### D6. Three extinction notions

- **Absorption extinction:** add an absorbing null state `perp` reachable from
  a declared vulnerable state; absorption probability is 1; report exact mean
  first-passage (MFPT) in events from a declared start state. Compare roles.
- **Quench / flow extinction:** take a declared zero-affinity reference; then
  `sigma=0`, `J=0`, `A_mu` is empty, even though `mu` may still concentrate on
  an "organized" state. This separates **persistence** from **self-maintenance**.
- **Stripping:** delete an active edge/state by intervention and compare the
  active fabric. Not computed here; multi-structure stripping is left open.

### D7. Geometry layers and observer recovery

No metric, dimension or supplied spatial graph is assumed. Three law-internal
layers are distinguished, matching the Round-2 orientation's separation:

- **Supplied/potential geometry:** `P(W)` (support of the law; in the toy a
  complete bidirected 3-graph with no metric).
- **Realized active geometry:** the net-current orientation of `A_mu` (§D4);
  this can be directed, cyclic and endogenous to the law.
- **Effective causal accessibility:** `tau_mu(x -> y)`, expected number of
  events to hit `y` from `x` (exact rational). This is an expected hitting time
  under the declared measure, not a metric; `tau` can be asymmetric even in
  reversible controls, so asymmetry of `tau` alone is not a drive test.
- **Observer-recoverable geometry:** for a declared observation map
  `o: X -> Obs`, the observer's process is the lumping of the hidden law.
  Strong lumpability of the jump chain requires, for every class `C` and target
  class `D`, that `sum_{y in D} p(x,y)` be equal for all `x in C`. If it fails,
  the observed process is not a 2-state Markov chain and only declared observed
  statistics are recoverable; an orientation may require history/time-reversal
  access (C7).

### D8. Generativity boundary (fixed-law obstruction)

**Proposition 2 (fixed-law self-enabling obstruction).** In a finite
irreducible linear law `(X,w)`, every state is visited infinitely often under
the jump chain and every edge with `w>0` is traversed infinitely often almost
surely; the stationary law, currents, cycle space and cycle affinities are
functions of `w` alone, independent of any organization or history. Hence, in
the stationary description, no recurrent activity can be "enabled by" another
organization's activity in the sense that it would otherwise not recur; any
self-enabling/cumulative claim must be formulated as an **intervention
response** (ablate or constrain one structure and compare the resulting law) or
requires a larger/history-dependent law. This is the CSM analogue of the
Round-1 H1 finite-type bound; it is why the toy below claims maintenance and
extinction, not generativity.

---

## 3. Exact minimal model, controls and counterexamples

All values below are exact rationals from `data/raw.json`; floats are only
display (given after `~`). `test_csm_foundation.py` re-verifies every claim; an
independent sympy recomputation of D's stationary laws, cycle ratio, EPR,
committor, absorption and R2 reference was also run in-session.

### 3.1 Minimality: drive/active current needs at least three states

**Proposition 1.** In any irreducible two-state world with `w(0,1) > 0` and
`w(1,0) > 0`, the only simple cycle is `0 -> 1 -> 0`, whose affinity is
`ln(w01/w10) + ln(w10/w01) = 0`. Detailed balance holds with
`mu ∝ (w10, w01)` under both measures; by Lemma 1, `J=0` and `sigma=0`
everywhere. Therefore no active causal fabric—and no drive—can exist with fewer
than three states; the smallest candidate is a directed 3-cycle.

Exact finite validation: over the grid `w01, w10 in
{1,2,3,4,5,6,8,9,12,16}` (100 pairs), **100/100** have zero stationary current
and zero EPR under both measures.

Over the 3-state single-cycle grid `{1,2,4,9}^6` (**4096** laws): **3756** have
nonzero cycle affinity and **340** have zero affinity; among the 3756, **0**
have zero stationary current, and among the 340, **0** have nonzero current
(affinity and current agree in both directions on this finite class,
consistent with Lemma 1); **12** of the 3756 are `Aut(W)`-transitive (the 12
circulant homogeneous driven rings `f != b`) and **3744** are nontransitive.
Thus a differentiated active fabric already exists at `n=3`, and the minimal
driven differentiated CSO is a 3-cycle with a symmetry-breaking rate.

### 3.2 Minimal driven differentiated world `D` (3 states)

State labels are mnemonic only: `0` = raw/precursor, `1` = organized assembly,
`2` = activated/damaged intermediate. Rate law:

```
w(0,1)=4   w(0,2)=9   w(1,0)=1   w(1,2)=1   w(2,0)=1   w(2,1)=9
```

This is a single bidirectional 3-cycle. The driven net-current loop is
`0 -> 2 -> 1 -> 0` (ratio of forward to reverse products `(9*9*1)/(1*1*4) =
81/4`, affinity `A = ln(81/4) > 0`); the opposite orientation has ratio `4/81`
and affinity `-ln(81/4)`.

| quantity | `mu_J` (event counts) | `mu_T` (time occupancy) |
|---|---|---|
| stationary law `mu(0), mu(1), mu(2)` | `13/55, 2/5, 4/11` | `1/14, 11/14, 1/7` |
| current on `0->1` (= `1->2` = `2->0`) | `-7/55` | `-1/2` |
| current on `0->2` (= `2->1` = `1->0`) | `+7/55` | `+1/2` |
| entropy production per measure unit | `(7/55) ln(81/4)` ~ 0.382856 | `(1/2) ln(81/4) = ln(9/2)` ~ 1.504077 |

`Aut(D)` is trivial (size 1): all three roles are differentiated;
`A_mu` is the whole 3-cycle; all currents are divergence-free. Committor from
damaged state `2` to organized state `1` before raw state `0`:
`q_D = 9/10` (exact; from `2`, `p(2,1)=9/10`, `p(2,0)=1/10`).

Expected-event MFPT `tau_J` (row = start, column = target):

```
to 0: (0, 30/11, 38/11)
to 1: (20/11, 0, 13/11)
to 2: (17/11, 39/22, 0)
```

(For example `tau(1->0)=30/11`, `tau(0->1)=20/11`; `tau(2->1)=13/11`,
`tau(1->2)=39/22`; `tau(0->2)=17/11`, `tau(2->0)=38/11`.) These directed
asymmetries are descriptive; the gauge-free drive signatures are `A != 0`,
`J != 0`, `sigma > 0`.

The exact EPR certificates are verified by clearing denominators on the
rational ratios: for `mu_J`, the three edge terms are
`(-7/55) ln(4/11) + (7/55) ln(9/2) + (-7/55) ln(11/18) = (7/55) ln(81/4)`; for
`mu_T`, `(-1/2) ln(4/11) + (1/2) ln(9/2) + (-1/2) ln(11/18) = (1/2) ln(81/4)`
(and the single-cycle certificate `J_C * ln(cycle ratio)` agrees).

### 3.3 Controls and declared drive-off references

- **`S_crystal2` (static two-state crystal):** `w(0,1)=4, w(1,0)=1`.
  `mu_T = (1/5, 4/5)`, `mu_J = (1/2, 1/2)`, `J=0`, `sigma=0`. A reversible
  potential well. Its organized-state occupancy **exceeds** that of `D` under
  both measures (`4/5 > 11/14`; `1/2 > 2/5`).
- **`E_equilibrium3` (three-state equilibrium):** rows have rates
  `(w(x,0),w(x,1),w(x,2)) = (1,9,4)`; detailed balance.
  `mu_T = (1/14, 9/14, 2/7)`, `mu_J = (13/98, 45/98, 20/49)`, `J=0`, `sigma=0`.
  High organized occupancy `9/14` in time with no active current.
- **`N_homogeneous_driven` (undifferentiated circulation):** all forward rates
  `4`, all reverse rates `1`. `mu_J = mu_T = (1/3,1/3,1/3)`; `J_J(0,1)=1/5`,
  `J_T(0,1)=1`; `sigma_J = (6/5) ln 2` ~ 0.831777, `sigma_T = 6 ln 2 = ln 64`
  ~ 4.158883; `Aut(N)` is the cyclic group `C_3` (size 3, transitive). Positive
  EPR and nonzero current, but no differentiated role.
- **`R1_allpair_geom` (uniform/homogenizing reference):** every pair set to
  its geometric mean `sqrt(w_xy w_yx)`: rates `(0,1)=(1,0)=2`,
  `(1,2)=(2,1)=3`, `(2,0)=(0,2)=3`. All affinities zero, `J=0`, `sigma=0`;
  `mu_T = (1/3,1/3,1/3)`, `mu_J = (5/16,5/16,3/8)`. This reference removes both
  drive and potential bias; applied to `S_crystal2` it would misleadingly report
  "excess occupancy" `4/5 vs 1/2` with zero drive.
- **`R2_tree_quench` (potential-preserving reference, tree `(0-1,1-2)`):**
  keep the tree pairs `(0,1),(1,0),(1,2),(2,1)`; set the chord `(2,0),(0,2)` to
  `(9/2, 2)` so that the chord conductance `(9/2)*2 = 9` is preserved and the
  cycle affinity is zero. All affinities zero, `J=0`, `sigma=0`;
  `mu_T = (9/49, 36/49, 4/49)`, `mu_J = (3/10, 2/5, 3/10)`; committor from `2`
  is `2/3`.
- **`R2b_tree_quench` (alternative tree `(0-2,1-2)`):** keep `(0,2)=(9,1)` and
  `(1,2)=(1,9)`; chord `(0,1)` rates `(18, 2/9)` (zero affinity; chord
  conductance `4` preserved). All currents zero; `mu_T = (1/91, 81/91, 9/91)`,
  `mu_J = (1/8, 11/24, 5/12)`; committor from `2` is `9/10`. Its organized
  occupancy `81/91` exceeds `D`'s `11/14`, so relative to `R2b` the drive
  **lowers** organized occupancy, and the committor is unchanged.
- **`D_star_time_reversed`:** `w*(x,y) = mu_T(y) w(y,x) / mu_T(x)`; rates
  `0->1=11, 0->2=2, 1->0=4/11, 1->2=18/11, 2->0=9/2, 2->1=11/2`.
  `mu_T` and `mu_J` are **identical** to `D` under both measures; affinity is
  `ln(81/4)` in the opposite orientation; currents are reversed; EPR is
  unchanged.

### 3.4 Seven exact counterexamples (C1–C7)

- **C1 — Occupancy/persistence is not self-maintenance.** `S_crystal2` beats
  `D` on organized-state occupancy under both measures (`4/5 > 11/14` in
  `mu_T`; `1/2 > 2/5` in `mu_J`) while having `J=0`, `sigma=0`.
- **C2 — Positive EPR is not organization.** `N` has `sigma>0` and nonzero
  current, but `Aut(N)=C_3` is transitive and `mu` is uniform; no differentiated
  role. `sigma>0` alone does not distinguish organization from homogeneous
  circulation.
- **C3 — "Drive-selected" occupancy is reference-dependent.** `D` has
  `mu_T(1)=11/14`. Zero-affinity references give `mu_T(1)=1/3` (`R1`),
  `36/49` (`R2`) and `81/91` (`R2b`). So drive **raises** organized occupancy
  with respect to `R1`/`R2` but **lowers** it with respect to `R2b`. `R1` also
  makes the static crystal `S_crystal2` look "selected" (`4/5` vs `1/2`) with
  zero drive. Only `A(C) != 0`, `J != 0`, `sigma > 0` are gauge-free drive
  signatures.
- **C4 — Selection is process-measure dependent.** Under `mu_J`,
  `mu(1)=2/5` in both `D` and `R2` (no change at all on quench); under `mu_T`,
  `mu(1)` changes from `36/49` to `11/14`. Any scalar "maintained occupancy"
  verdict depends on the declared measure.
- **C5 — Quench extinction without absorption.** `R2` still concentrates
  `36/49` of time occupancy on state `1`, but `J=0`, `sigma=0`, the active
  fabric is empty, and the committor from `2` is `2/3` (vs `9/10` in `D`).
  Persistence remains; current-supported self-maintenance is gone.
- **C6 — Extinction is role-dependent.** Add an absorbing state `perp` reached
  from one declared vulnerable state at rate `eps`. Expected jumps from
  organized state `1` to absorption:
  - vulnerable raw `0`: `D = 41/11 + 55/eps` vs `R2 = 13/4 + 20/eps`; `D > R2`
    for every `eps > 0` (at `eps=1`: `646/11` vs `93/4`);
  - vulnerable damaged `2`: `D = 61/22 + 55/(2 eps)` vs `R2 = 13/4 + 45/eps`;
    `D < R2` for every `eps > 0` (at `eps=1`: `333/11` vs `193/4`).
  The same drive that powers repair lengthens lifetime if loss occurs at the
  depleted raw state and shortens it if loss occurs at the enriched damaged
  state. At `eps in {1/100, 1/10, 1, 10}` the exact values confirm both
  inequalities.
- **C7 — A stationary snapshot cannot orient the current; coarse observers may
  fail lumpability.** `D` and `D_star` have identical `mu_T` and `mu_J` under
  both measures yet opposite active currents and opposite cycle affinities;
  orientation is recoverable only from history/time-reversal statistics, not
  from the stationary distribution. Moreover the binary readout
  `o(x)=1{x=1}` is **not strongly lumpable** on `D`: from the class `{0,2}` the
  one-step jump outflow to class `{1}` is `4/13` from state `0` vs `9/10` from
  state `2` (and within class `{0,2}`: `9/13` vs `1/10`). The observed class
  frequency is `2/5` (`mu_J`) or `11/14` (`mu_T`), but the observed process is
  not a 2-state Markov chain; observer-recoverable geometry is relative to a
  declared interface.

---

## 4. Comparison to the Round-2 self-maintenance / extinction / geometry criteria

**Self-maintenance.** The dominant program's operational core defines
persistence/repair through reachable cycles, periodic persistence and
existential finite repair-action words (or closure/role readout in Round-1 H
foundations). CSM defines it through an active current loop plus a committor
under the uncontrolled declared law. The two are genuinely non-reducible:

- The deterministic two-state cycle with events `0->1`, `1->0` and damage
  `D(1)=0` is word-repairable with cost 1 and period-2 persistent; but its
  detailed-balanced rate lift (`S_crystal2`, `w01=4, w10=1`) has `J=0`,
  `sigma=0`, so CSM does not count it as self-maintaining. Existential repair
  is *controllability*; CSM asks for *current-supported autonomy*.
- Conversely, `D` has a sustained nonzero current loop and committor `9/10`
  without any absorbing dead class, but its uncontrolled stochastic repair is
  not certain (`q<1`); a criterion demanding deterministic repair words for all
  states would not certify it in the same way. The committor is a
  probability/measure verdict, not a word-existence verdict.
- In both frameworks a static crystal or a one-off repair event is not enough;
  CSM adds the exact separation C1/C5 and shows that occupancy alone cannot
  replace the activity test.
**Extinction.** CSM is compatible with the Round-2 Program A aim of
characterizing extinction/absorption under declared measures and vulnerable
classes, and it gives exact rational `alpha + beta/eps` laws for one loss
channel. It adds two distinctions the reachability/extinction-obstruction
framing does not express by itself: (i) **quench extinction** without
absorption (C5): a state can persist with high stationary mass in a
zero-affinity reference while the active fabric is empty; (ii) **role-dependent
lifetime** (C6): current-supported maintenance and shorter lifetime can
coincide. Thus "self-maintaining" and "long-lived" must not be collapsed into
one scalar.

**Geometry.** CSM formalizes the four layers required by the Round-2
orientation exactly: potential support `P(W)`; realized active net-current
orientation `A_mu`; effective accessibility `tau_mu`; observer recovery via a
declared partition/lumpability. It agrees with the manuscript's separation
between supplied potential topology, active topology and fixed-external-model
vs internal geometry, and with the caution that a restricted observer interface
can be blind to a difference. It differs in making the **oriented current** the
primary endogenous geometry: in `D`, the potential graph is a symmetric
bidirected 3-cycle with no metric, yet `A_mu` is a directed cycle `0->2->1->0`
whose orientation is fixed by `sign(A)`; in `R2` the same potential graph has
empty active fabric; in `N` the active cycle is homogeneous. No metric,
dimension or spatial geometry is inferred. `tau_mu` is an effective
accessibility under a declared measure, and its asymmetry alone is not a drive
test (reversible controls also have asymmetric `tau`); this is recorded as a
guard against conflating effective distance with irreversibility. CSM also adds
C7: the stationary snapshot cannot recover the current orientation, so
"observer-recoverable geometry" must specify the access model (single-time
readout vs history vs interventions).

**Differentiation and organization.** CSM's `Aut(W)`-transitivity is a
symmetry/current-profile criterion. It is strictly weaker than the functional
organizational differentiation of Mossio et al. (2009), who require distinct
localizable structures making different contributions to self-maintenance and
use flames/hurricanes as counterexamples to "closure implies function". Under
CSM, `N` is the analogous "circulation" boundary: nonzero drive and current but
no differentiated role, excluded from CSO. `D` is differentiated only in the
minimal symmetry sense; nothing functional or agentive is claimed.

**Cost and thermodynamics.** The machinery is the standard NESS network theory
of Schnakenberg 1976, Andrieux–Gaspard 2007, Altaner et al. 2012 and Seifert
2012: stationarity, Kirchhoff current, detailed balance iff zero current/affinity,
and cycle-decomposed entropy production. The per-traversal cost of a
maintenance cycle is the affinity `A(C) = sigma/J_C` (for `D`, `ln(81/4)`),
which is a log-ratio, not an additive nonnegative event budget; comparing it to
the program's weighted event-cost models is left open. CSM makes no
"more dissipation is more organization" claim. England's (2013) inequality
`beta<Delta Q> + ln pi(->I|II) + Delta S_int >= 0` (Eq. (6)) is about a
coarse-grained forward/backward transition probability and does not supply an
organization criterion; its interpretation as a universal growth/decay-
dissipation bound has been contested (Kolchinsky 2024). The "tendency toward
dissipation-reliable states" of Perunov–Marsland–England (2016) is an adjacent
proposal, not assumed here. Crutchfield–Shalizi's (1999) critique of
thermodynamic depth—depth is arbitrary unless the macroscopic states are
chosen—is the reason CSM derives its candidate organization from the law's
current fabric and `Aut(W)` rather than from a supplied coarse-graining; this
mitigates but does not eliminate state-choice issues (declared state space and
declared measures remain inputs).

**Generativity.** No generative claim is made. Proposition 2 (D8) gives the
exact obstruction in fixed irreducible linear laws; cumulative organization
would require multiple coupled recurrent classes, a history-dependent law or an
interventional self-enabling analysis. This is the main direction for H2
follow-up and the main reason CSM is a foundation for *maintenance/extinction/
geometry* first, not a complete theory of sustained generative organization.

---

## 5. Verification performed

- `python3 csm_foundation.py` writes `data/raw.json` (exact rational strings;
  display floats only in `*_display`).
- `python3 test_csm_foundation.py`: **13 tests passed** (stdlib runner);
  `python3 -m pytest -q test_csm_foundation.py`: **13 passed**.
- Tests assert exact stationary vectors, current matrices and
  divergence-freedom, cycle ratios, exact EPR log-identities (cleared
  denominators on rational ratios), committors, MFPTs, the absorption formulas
  and their orderings across `eps`, automorphism sizes/transitivity, the
  lumpability witness, the two-state and three-state enumeration counts, and
  that committed `raw.json` values agree with recomputation.
- In-session independent sympy check of `D`: stationary laws, cycle ratio
  `4/81`, ctmc EPR `ln(9/2)`, committor `9/10`, absorption MFPTs and `R2`
  stationary laws all matched.
- No Lean formalization and no independent audit were performed (operator
  directive closes the audit loop; exact toy verification and tests are the
  validation scaffolding). Counts are not treated as scientific progress.

---

## 6. Scope, residual risks, open items

1. **Finite, hand-specified law; no formation.** The 3-state roles `0,1,2` are
   declared, not emergent; the law is supplied; there is no homogeneous
   initial-condition/formation theorem. The note claims only non-vacuity and
   discrimination among controls, not spontaneous organization.
2. **Coarse-grained drive.** Cycle affinities are treated as given properties
   of the rate law, under the standard Schnakenberg/Andrieux–Gaspard conditions.
   No explicit chemostats/reservoirs, local detailed balance, energy units or
   physical entropy are modelled; `sigma` is a dimensionless log-ratio
   expression.
3. **Measure and reference dependence.** Only `A(C) != 0`, `J != 0`,
   `sigma > 0` are gauge-free. "Drive-selected occupancy" depends on the
   declared measure (C4) and reference (C3); `D5(3)` is a comparison, not a
   theorem. A canonical reference is not available in this note.
4. **Definition of organization is a proposal.** "Maximal flow-closed
   differentiated current component" may classify other laws differently; the
   exclusion of homogeneous circulation `N` is a definitional choice. The
   `Aut(W)` differentiation is symmetry-based, not functional/organizational.
5. **Scale and topology.** Single-cycle, finite-state; no asymptotic survival,
   no random environments, no multi-scale structure, no site/local spatial
   interaction; no claim that fast global communication is spatial dimension
   (indeed no dimension is defined).
6. **Generativity absent.** Proposition 2 is a boundary result, not a solution;
   no cumulative organization or self-enabling demonstration.
7. **Observer layer partial.** Only one binary lumping and one time-reversal
   pair are computed; a full predictive causal-state (epsilon-machine)
   reconstruction under declared interfaces is left for future work (adjacent
   literature: Rupe & Crutchfield 2018, bibliographic record only).
8. **H1 contrast limited.** H1's main note was not read (absent at drafting);
   independence from H1 relies on the distinct primitives documented in
   `H1_OCS_README.md` (possibilistic behavior presheaf / global sections vs
   probabilistic stationary currents, affinity, EPR, committor) and on the
   documented Round-1 H notes. A direct H1/H2 cross-formalism comparison on
   shared instances remains for synthesis.
9. **No physical/quantum/gravity/agency/selection lift.** All such readings
   require additional axioms and are unclaimed.

---

## 7. Literature and source evidence

Status labels: `[P]` = primary text/abstract read in this session (via
`web_search`/`fetch_content`); `[S]` = secondary/program literature record;
`[B]` = bibliographic record only.

1. `[P]` **Andrieux, D., & Gaspard, P. (2007).** *Fluctuation theorem for
   currents and Schnakenberg network theory.* J. Stat. Phys. 127(1), 107–131.
   DOI `10.1007/s10955-006-9233-5`; arXiv:cond-mat/0512254v3. Read §II.A–B
   (PDF pp. 3–5): Eq. (1) master equation; Eqs. (4)–(6) entropy production,
   current, edge affinity; Eq. (8) detailed balance; Eqs. (11)–(14) edge/cycle
   affinities; Eqs. (16)–(18) cycle decomposition and Schnakenberg conditions.
   Used for D2/D3 definitions and Lemma 1.
2. `[P]` **Altaner, B., Grosskinsky, S., Herminghaus, S., Katthän, L.,
   Timme, M., & Vollmer, J. (2012).** *Network representations of
   non-equilibrium steady states: Cycle decompositions, symmetries and
   dominant paths.* Phys. Rev. E 85, 041133; arXiv:1105.2178v2. Read §II–V,
   §VI, §VIII (PDF pp. 2–6): Eq. (4) Kirchhoff current law; Eq. (6) detailed
   balance; Eq. (12) cycle decomposition; Eqs. (27a,b) current/affinity;
   Eqs. (28)–(29) entropy production; cycle-space detailed balance §VI. Used
   for D2/D3 and the cycle-decomposition framing.
3. `[P-abs/attribution incomplete]` **Schnakenberg, J. (1976).** *Network
   theory of microscopic and macroscopic behavior of master equation systems.*
   Rev. Mod. Phys. 48, 571–585. DOI `10.1103/RevModPhys.48.571`. Full-text
   extraction failed in this session; cycle-affinity/network attribution is
   taken from Andrieux–Gaspard 2007 (ref. [10]) and Altaner et al. 2012
   (ref. [2]), both of which read and cite it. Full-text debt recorded.
4. `[P-abs/contents]` **Seifert, U. (2012).** *Stochastic thermodynamics,
   fluctuation theorems and molecular machines.* Rep. Prog. Phys. 75, 126001;
   arXiv:1205.4176v1. Read abstract and contents: §6.2 entropy production,
   §10.2 cycle representation and entropy production. Used only as standard
   review background, not for a specific theorem number.
5. `[P]` **England, J. L. (2013).** *Statistical physics of self-replication.*
   J. Chem. Phys. 139, 121923; arXiv:1209.1179v1. Read full HTML: Eq. (6)
   `beta<Delta Q> + ln pi(->I|II) + Delta S_int >= 0`; the concluding
   observation that self-replication is relative to an observer's
   coarse-graining. Used as background/contrast only.
6. `[P-abs]` **Kolchinsky, A. (2024).** *Thermodynamic dissipation does not
   bound replicator growth and decay rates.* J. Chem. Phys. DOI
   `10.1063/5.0213466`; arXiv:2404.01130v3. Abstract read: argues against a
   universal dissipation–growth/decay interpretation of England's bound.
   Recorded as residual risk, not used as a premise.
7. `[P-abs]` **Perunov, N., Marsland, R. A., & England, J. L. (2016).**
   *Statistical physics of adaptation.* Phys. Rev. X 6, 021036;
   arXiv:1412.1875. Abstract read: generalized Helmholtz free energy and a
   proposed tendency toward self-organization into states formed through
   reliable absorption/dissipation of work. Adjacent proposal, not adopted.
8. `[P]` **Crutchfield, J. P., & Shalizi, C. R. (1999).** *Thermodynamic depth
   of causal states: Objective complexity via minimal representations.* Phys.
   Rev. E 59(1), 275–283. DOI `10.1103/PhysRevE.59.275`;
   arXiv:cond-mat/9808147. Read PDF §IV–VI, pp. 276–279: thermodynamic depth
   depends on a macroscopic state choice and is arbitrary without one;
   causal-state/epsilon-machine alternative and Eq. (27). Used for the
   macrostate-selection critique and as adjacent observer extension.
9. `[S]` **Montévil, M., & Mossio, M. (2015).** *Biological organisation as
   closure of constraints.* J. Theor. Biol. 372, 179–191.
   DOI `10.1016/j.jtbi.2015.02.029`. Definitions 2–4 (dependence, direct
   dependence, overall/strict closure; multiscale requirement) as recorded from
   the preprint in
   `notes/spontaneous_organization/literature/01_artificial_life_autopoiesis.md`
   §3.3; direct PDF links failed in this session (full-text debt).
10. `[S]` **Mossio, M., Saborido, C., & Moreno, A. (2009).** *An organizational
    account of biological functions.* Br. J. Philos. Sci. 60(4), 813–841.
    DOI `10.1093/bjps/axp036`. Flame/hurricane and organizational-differentiation
    quotations (pp. 825–828) as recorded in the same literature note.
11. `[B]` **Dijkstra, E. W. (1974).** *Self-stabilizing systems in spite of
    distributed control.* Commun. ACM 17(11), 643–644. Background contrast
    only; not re-read this session.
12. `[B]` **England, J. L. (2015).** *Dissipative adaptation in driven
    self-assembly.* Nature Nanotechnology 10, 919–923.
    DOI `10.1038/nnano.2015.250`. Search metadata/abstract only; background
    contrast, not used as a premise.
13. `[B]` **Lloyd, S., & Pagels, H. (1988).** *Complexity as thermodynamic
    depth.* Annals of Physics 188, 186–213. Bibliographic record via
    Crutchfield–Shalizi 1999; background only (their critique is used, not the
    measure).
14. `[B]` **Rupe, A., & Crutchfield, J. P. (2018).** *Local causal states and
    discrete coherent structures.* Chaos 28(7), 075312; arXiv:1801.00515.
    Search metadata only; noted as a natural future observer-extension.
15. `[S]` Round-1 foundations: `notes/spontaneous_organization/programs/
    H_foundations_team1.md` (DEW/COT/RAF, Propositions 1–5) and
    `H_foundations_team2.md` (SROS). Used for the contrasts in §1.
16. `[S]` Round-2 H1 artifact README:
    `experiments/spontaneous_organization/round2/h_foundations/H1_OCS_README.md`
    (names the H1 note `notes/spontaneous_organization/round2/H1_alternative_foundation.md`,
    which was absent at drafting; describes OCS exact headline results). Used for
    the H1/OCS contrast in §1 only.
17. `[S]` Governing and program documents: `DIRECTION.md`,
    `AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`,
    `notes/spontaneous_organization/round2/orientation.md`,
    `notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md`.

No novelty or priority claim is made for the NESS machinery; the proposed
contribution is the CSM foundation interpretation (definitions D1–D8), the exact
minimality and counterexample set C1–C7, and the comparison in §4.
