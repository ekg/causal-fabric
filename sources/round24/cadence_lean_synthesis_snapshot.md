# Synthesis: one system, five literatures

*What this repository is, and how it joins up. Read this first; then [`ESSAY.md`](ESSAY.md) for the
argument, [`COMPANION.md`](COMPANION.md) for the formal index, [`RETRACTIONS.md`](RETRACTIONS.md)
for what was withdrawn.*

## 1. The claim

This is **one machine-checked formal system** — 43 Lean modules, 106 indexed claims, one shared
kernel — in which several bodies of theory that are usually developed separately appear as
**instances of the same primitives**:

| body of work | appears here as |
|---|---|
| viability theory (Aubin) | the norm |
| energy games / resource-constrained games | the per-pass stock accounting |
| protection systems (Harrison–Ruzzo–Ullman) | the writer relation and its safety condition |
| closure of constraints (Montévil–Mossio) | the closure relation, with **inverted polarity** |
| hierarchical timescale separation (Simon, Gács) | the temporal tower |
| life-history allocation (Kirkwood; Nunney) | the reproduction/maintenance split |

The claim is **not** that these are new. Three of the six are re-derived here, and saying so is part
of the content. The claim is threefold:

1. **They compose.** Whether there is a *single* choice of primitives under which all six are
   instances is a substantive question, because these literatures look related but have never been
   built in one place. Aubin's kernel has no carrier. Energy games have no constraint-writer. HRU has
   no dynamics at all — it is reachability in a rewrite graph. Montévil and Mossio have no formal
   dynamics. Gács has no resources. Reliability theory has no nesting. This repository puts them in
   one library, where they must typecheck against each other.
2. **The joins are graded, and the grades are stated.** Each link below is marked by what it
   actually is — *same construction*, *instance*, *identification*, or *contrast* — with its
   falsifier. That map is arguably the most useful thing here, because it tells a reader exactly
   where to push.
3. **One bound is not in any of them.** The depth of a nested repair hierarchy, bounded by a
   conserved carrier (§4).

## 2. The junctions, graded

**A. Viability theory → the norm. [same construction]**
`Norm` is the greatest fixed point of the predecessor operator under an action set — which *is* the
standard characterization of the viability kernel (Aubin; Vidal HSCC 2000; the lattice-theoretic
formulations). Proved here as a literal fixed point (`norm_eq_step_norm`) and as a greatest element
(`norm_greatest`, `selfMaintaining_norm`). **No delta on the construction.**
*Falsifier:* if the viability kernel is not what `Norm` is. (It is.)

**B. Energy games → the stock accounting. [same construction]**
`System.S_step` — the stock moves by exactly renewal minus cost per pass — is an energy-game edge
weight: integer weights per move, cumulative sum kept non-negative forever. Affordability
(`Affordable`) is the energy condition. The exclusion "a region every one of whose available
controls has positive net draw has no states" is the standard no-positive-cycle argument.
**No delta on the construction.** The one element not matched in the literature is the *control must
act* guard (`ControlsAct`), which excludes relabelled passive transitions; nearest kin are MDP
action-enabledness and nonzero-regulator conditions, but no named device was found.
*Falsifier:* an energy-game treatment that already includes a relabelled-passivity exclusion.

**C. Protection systems → the writer relation. [same structure, inverted application]**
`Control.Safe` is non-reachability of a right-modifying writer — the same reachability structure as
HRU's safety problem (Harrison, Ruzzo & Ullman, SOSP 1976), including the flavour of its
undecidability. What is *not* in HRU: that the relation is read as **who may rewrite whose
constitutive constraints**, and that safety is *the condition one wants to hold*, with the
irreflexivity characterization (`all_safe_iff_irreflexive`).
*Honest note:* "safety equals irreflexivity of a transitive relation" is a one-line order-theoretic
observation, not a theorem class. Its value here is as a **junction**, not as a result.
*Falsifier:* a protection-model treatment that already frames safety as a normative condition on
constraint-writers rather than as an access question.

**D. Closure of constraints → the closure relation. [identification, polarity inverted]**
Montévil & Mossio (2015) give a formal closure condition: every constraint depends on and is
generative of others, with *strict* closure forbidding partition into separate closed sets. That is
the nearest formal ancestor of `Closes` (`Refines` + a writer edge) and of the anti-arbitrariness
condition. **The polarity inverts:** their closure *requires* mutual reachability between
constraints; the safety result requires a protected level to be *unreachable* from writers of its own
constraint. No source found states that inversion.
*Grade:* this is an **identification** — a formal relation matched to a mostly-conceptual one — not a
derivation. The primary text was not reachable (PDF blocked); the characterization used here is from
the abstract and an author summary.
*Falsifier:* a closure-of-constraints treatment that already formalizes constraint-writers
normatively and derives a stability condition from unreachability.

**E. Hierarchical timescale separation → the temporal tower. [contrast]**
Simon (1962) and Gács (1986) both have genuine nested-repair hierarchies. Gács's is the closest:
levels with nested working periods, each restoring the level below, reliability below an error
threshold — "repair must outrun damage" made rigorous. Two differences:
- **What bounds depth.** Gács bounds it by *error tolerance*, with **multiplicative** per-level
  slowdown, so depth is limited by precision, not by supply. The rescue here bounds it by the
  **carrier**.
- **What latencies do.** In Simon, latency is a *function of* depth (expected assembly time ∝
  `log_s n`), and he explicitly **rejects** energy budgets as determinants of rate. Here latency is
  what *spends* the budget.
*Falsifier:* see §4.

**F. Life-history allocation → the reproduction split. [identification, contested]**
The ordered prediction — as renewal falls, reproductive decline precedes somatic failure — is the
**disposable-soma / general-life-history** prediction (Kirkwood 1977; Stearns; Partridge & Barton),
which is standardly derived by *optimization over age schedules*, not by a latency argument. So this
is a re-derivation, **and the identification is contested in a specific way**: an optimal
life-history treatment constructed from an energy budget finds that with age-invariant parameters
optimal fertility *rises* with age, so reproductive decline requires auxiliary assumptions, and
theory tends to predict *aligned* onsets with asynchrony poorly documented.
*What is ours here:* only the route, not the destination. The premise (constructing costs at least
what repairing costs, hence reproduction is the outermost loop) is a different derivation of a
known prediction — and it *disagrees* with the optimization model in the age-invariant regime, which
is the most interesting thing about it.
*Falsifier:* comparative data showing aligned or somatic-first onsets as renewal declines.

## 3. What the integration buys, and where it is still weak

**Genuine reuse.** One accounting — `System.S_step` — runs through the norm (`Norm.lean`),
observation-limited selection (`Observation.lean`), derived levels (`DepthDerived.lean`) and the
temporal tower (`DepthTime.lean`). That is four modules on one primitive, and a result proved at one
end is available at the other.

**Result transfer, which no single literature gets.**
- The safety/irreflexivity result is *used* by the depth layer (`Closes` inherits irreflexivity from
  the writer relation).
- The substrate cap (`substrateCap_is_greatest`, `recoverable_magnitude_iff`) is *used* by repair
  latency and by the tower's per-pass charging.
- The observation criterion (`observed_choice_iff`, `policy_exists_iff`) is *used* by the selection
  layer and by the policy question, and supplies the allocation-free half of the parallel/nested
  distinction.

**Where the integration was weaker than it looked — one joint now closed, one still open.** The
repository carried **three stock accounts**, not one:

| account | where | form | join to the shared account |
|---|---|---|---|
| `Substrate` / `stockAfter` | `Substrate.lean` | its own structure, `ℤ` stock | **closed** — `stock_iterate` |
| `System.S` / `S_step` | `Norm.lean` | the shared one, four modules | — |
| `State … ℤ` / `repairLaws` | `Traverse.lean` | ad-hoc per-level `ℤ` arithmetic | **open** |

The first join is now a **theorem**, found by writing this document.
`StockBridge.passSystem` presents a `Substrate` as a `NormTheory.System` whose state is the pass
count, and `stock_iterate` proves *by induction on `S_step`* that the stock after `k` steps is
exactly `Substrate.stockAfter S k`. So the closed form is a **consequence** of the per-pass law
rather than a parallel definition, and anything proved against `S_step` — affordability, the
no-positive-draw exclusion, the tower's per-pass charging — transfers to a `Substrate` by proof.

The third is now **closed — but as a coercion, and that is the more interesting result.**
`StockBridge.traverseSystem` presents the traverse's reserve as a `System`, and the coherence law
holds. It holds only by letting **"renewal" do double duty as the gate**: `ρ x` is `1` exactly on the
passes where the level is *not* called on. `System.S_step` factors the per-pass change into a
**state** part (`ρ x`) and a **control** part (`c u`); the traverse's change is a *gated* function of
the state alone, which is neither. So the third account is not merely a different encoding — it is
evidence that **the shared law is narrower than the framework's informal description of a per-pass
account.** What does transfer: the traverse's gate condition is an instance of `Affordable`
(`traverse_gate_affordable`), and an insolvent level is unaffordable under the shared condition
(`traverse_insolvent_unaffordable`), which is what the stall in `repair_stalls` is an instance of.
Closing this join *properly* would mean giving `System` a state-dependent cost or a guard in `F` — an
**extension of the shared law**, not a bridge to it.

## 4. The one bound that is not in any of them

**Hierarchy depth bounded by a resource reserve.**

Setup: repair loops are nested. Level `i`'s loop has a **latency** (passes to restore a defended
set) and draws a net amount per pass from one shared carrier. Level `i + 1` must stay solvent for the
whole of level `i`'s repair, so latencies **add**; and each level's own operating cost is charged
upward, so the per-pass draw **grows with height**. With a build-time floor (establishing a level
takes at least one pass), the carrier must cover roughly `Σᵢ (drawᵢ × latencyᵢ)` — **superlinear in
height** — giving

> `n ≤ (3S₀/b)^{1/3}` — depth grows like the **cube root** of the reserve.

Consequences: `solvent_iff_top` — a tower is solvent exactly when its **outermost loop** is, so the
top is the binding constraint; `tower_lower_slack` — lower loops draw strictly less and survive
longer; `withRepro` / `repro_is_binding` / `repro_fails_first` — reproduction is the outermost loop
and its continuation fails before somatic maintenance. `Sched` / `parallel_order_flips` — the
ordering holds where loops are **nested**; where they merely **compete**, the failure order is set by
the schedule, which is the empirical fork.

**The claim — and it is more robust than any single law.** Depth is not one quantity. A hierarchy's
depth is set by **whichever constraint binds first**, and different scarce resources give different
laws. Three are known:

| scarce budget | class | why the law has that form | depth law | source |
|---|---|---|---|---|
| precision of error correction | multiplicative | each level costs a fixed **factor** more while the target improves by a constant factor — so tiny precision gains buy many levels | `O(log log(N/ε))` | QEC threshold theorem |
| money / capacity | multiplicative | a tier is added only when the capacity jump justifies it, and the jumps **compound** | `log(capacity)` levels | storage-hierarchy optimization |
| **material reserve** | **additive, degree 3** | each level must be funded for its whole latency, latencies **add**, and each level's own running cost is charged upward — so demand accumulates as `Σᵢ (i+1)(b·i) ≈ b·n³/3` | **cube root** | **here — no source found** |

So *how deep can this hierarchy be?* has no single answer. It is a function of what is scarce, and
**the third row was empty.** This framing is more robust than the cube root itself: it survives even
if the two assumptions behind the cube root (§5) turn out to be wrong.

**The classes are not one family, and that is itself a result.** I tried to unify the three by saying
*the exponent is the degree of accumulation*, and the attempt is half right. The **additive** class
is a genuine family: demand `a·n^d` gives depth `≤ (S/a)^{1/d}`, a higher degree permits at most as
much depth (`depth_mono_degree`), and the instances give `n ≤ S/a`, `n² ≤ S/a`, `n³ ≤ S/a`. The
**multiplicative** class is not in it — and not for want of the right `d`: polynomial and exponential
demand **cross** (`poly_exp_cross`: `2⁸ < 8³` but `20³ < 2²⁰`), so no monomial tracks multiplicative
accumulation. **Two classes, not one family.**

Within a class the degree is the **return rate on the budget**, and that yields the one design rule
worth extracting: **a level whose cost is flat in its height accumulates linearly and gives depth
linear in the budget.** The tower's cube root comes entirely from outer levels paying for inner
levels' *durations*. Remove that coupling and depth becomes linear. And note this is the *same*
distinction as §3's: a **parallel** structure gives flat per-level cost and linear depth; a **nested**
one gives the root law. **Allocation structure sets both the failure order and the depth law.**

**Why the third row is derivable here and not in the clocked literature.** To get from *duration* to
*energy* you normally need a **rate**: duration × power = energy. In a clocked model those are
different currencies with an exchange rate that has to be supplied — and then the answer depends on
the rate you chose. This system has no clock: a **pass** is simultaneously a tick and a unit of draw,
so

> `latency × draw = cost`

is an **identity, not a conversion** — like measuring distance in **paces** rather than metres, where
time and distance are the same currency and no speed is needed. That is exactly why the cell stayed
empty: Gács gets unbounded depth because *time is free* in his setting, and Simon can deny that
budgets set rates at all, because in his model getting from duration to energy requires assuming a
rate.

**So the atemporality in [`ESSAY.md`](ESSAY.md) §2 is not a stylistic feature of the model. It is the
precondition that makes this result derivable.**

**Nearest neighbours.** Benoit, Cavelan, Le Fèvre, Robert & Sun, *Towards Optimal Multi-Level
Checkpointing* (INRIA RR-8930, 2016; IEEE TC 2017): a genuine k-level nested repair system, nested
periods, additive overhead `Σ_ℓ √(2λ_ℓ C_ℓ)` — but **`k` is an input**, there is no conserved stock,
no solvency condition, and the overhead is not superlinear in `k`. And Çetiner, *Where Energy Is Spent
Sets the Depth of Kinetic Proofreading* (arXiv:2608.25748, 2026), which caps effective correction
depth by **where** energy is placed — topologically, with no reserve sum and no failure ordering.

*Falsifier for the taxonomy:* a fourth body of work in which hierarchy depth is bounded by yet another
budget and does not reduce to one of these three — or an argument that two of the three are one law.

## 5. Statuses, and what is not claimed

- **Standard, re-derived here:** the norm as viability kernel; the accounting as an energy game; the
  safety condition as protection-system reachability; the reproduction ordering as disposable soma.
- **Identification, not derivation:** closure-of-constraints (polarity inverted); the senescence
  ordering (contested).
- **New, as far as six targeted literature probes could establish:** the carrier-bounded depth law
  and the outermost-loop binding constraint, plus the *taxonomy* of depth laws by binding budget.
- **Assumed, not proved:** that the tower's levels share one carrier; that constructing costs at
  least what repairing costs. The second is the substantive one.
- **Unmeasured:** every prediction here. Nothing in this repository measures anything.

## References

Ancestors: Aubin, *Viability Theory*; Vidal, *Controlled Invariance of Discrete Time Systems*, HSCC
2000; *Exact Computation of Maximal Invariant Sets for Safe Markov Chains* (IEEE TAC 2022);
*Infinite-State Energy Games* (arXiv:1405.0628); *Energy Parity Games* (arXiv:1001.5183);
Harrison, Ruzzo & Ullman, *Protection in Operating Systems*, SOSP 1976; Yudkowsky & Herreshoff,
*Tiling Agents for Self-Modifying AI*, 2013; Montévil & Mossio, *Biological organisation as closure of
constraints*, J. Theor. Biol. 2015; Rosen, (M,R)-systems; Simon, *The Architecture of Complexity*,
Proc. Am. Phil. Soc. 1962; Gács, *Reliable Computation with Cellular Automata*, 1986; network
calculus (Cruz; Le Boudec).

Nearest neighbours: Benoit, Cavelan, Le Fèvre, Robert & Sun, *Towards Optimal Multi-Level
Checkpointing*, INRIA RR-8930 / IEEE TC 2017; Çetiner, *Where Energy Is Spent Sets the Depth of
Kinetic Proofreading*, arXiv:2608.25748, 2026.

Biology and reliability: Kirkwood, *Evolution of ageing*, Nature 1977; Kirkwood & Rose, Am. Nat.
1991; Stearns, *Life History Evolution*; Partridge & Barton, Nature 1993; Nunney, *Lineage selection
and the evolution of multistage carcinogenesis*, Proc. R. Soc. B 1999 (with 2003, 2020); Gavrilov &
Gavrilova, *The Reliability Theory of Aging and Longevity*, J. Theor. Biol. 2001; Sherbrooke, METRIC
1968 (and Muckstadt, MOD-METRIC, 1973).

The full briefs, with the searches behind each verdict, are the six files in
`process-record/lit/`.
