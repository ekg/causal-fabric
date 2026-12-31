# Synthesis and Counterexamples — Spontaneous Organization Hierarchy, Round 1

Status: research note (additive, 2026-12-31). Governed by `DIRECTION.md`,
`SPONTANEOUS_ORGANIZATION_PROGRAM.md`,
`notes/spontaneous_organization/orientation.md`, and
`notes/spontaneous_organization/protocol.md`. This note compares the two
independent seven-level formulations in `hierarchy/team1.md` and
`hierarchy/team2.md`. It writes no other file and makes no physical, quantum or
gravity claim.

## 0. Orientation record

1. **Question from `DIRECTION.md`.** Under what conditions can a universe of
   locally interacting, initially interchangeable components spontaneously
   develop persistent, differentiated, cumulative organization that becomes
   necessary for its own continued existence; what does this require of its
   causal fabric and what causal geometry does it generate in return? This
   note addresses the comparison and partial-order structure of the seven
   proposed levels, not the truth of any physical lift.
2. **Alternatives and assumptions.** The two notes differ in ambient model
   (local-event footprints vs. a global transition system with a kernel), in
   what “typical” means (almost-sure vs. positive-probability recurrence), in
   whether self-maintenance requires reachability/affectedness/attractor
   closure, and in whether cumulative development requires nested repair sets
   or a behavioural capability profile. Fairness granularity/strength, kernel
   support, trace-versus-linearization weighting, disturbance scheduling and
   initial preparation are all substantive choices, not notation.
3. **Advance, boundary and failure.** Advance is a reconciled implication and
   counterexample map identifying which differences are definitional and
   which are substantive, plus explicit bridge conditions. Boundary results
   are the non-implications, the two formulations' incompatibilities
   (especially L5/M and L7/U), and the finite/infinite collapses. Failure
   would be to force one note's quantifiers onto the other without recording
   the loss, or to count toy examples as spontaneous organization.
4. **Against count/checklist progress.** The toy models are load-bearing only
   because each separates a level or exposes a hidden assumption; theorem and
   counterexample counts are not progress measures. No model below is a
   discovery world; all are separators/calibration.
5. **Unresolved and redirecting.** A canonical behavioural interpretation of
   L7's capability profile and Team 2's repair-depth `ρ`; completion of
   Team 2's model E and shorthand `⊤→c`; a representation-invariant lumping
   theorem; a quantitative scheduler-information theorem; disturbance fairness
   for infinite maintenance; and Lean formalization of the finite core.

## 1. Agreements between the two formulations

- **A1 — Base level.** With a fixed initial state `x₀` and endogenous legal
  events only, an unrestricted planner selecting legal events is exactly
  existential legal reachability: Team 1's `L1 ≡ L2` and Team 2's
  `I = {x₀} ⇒ P = R`. Both treat preparation/exogenous planning as a separate
  issue rather than an endogenous level.
- **A2 — Organization is not assumed to be a total order.** Both exhibit
  incomparable levels: maintenance without enablement, enablement without
  maintenance, typical/fair organization without repair, repair/enablement
  without unbounded accumulation, and unbounded accumulation without
  maintenance or fair/typical attainment.
- **A3 — Trace semantics, not linearization counts.** Both treat Mazurkiewicz
  traces (causal-equivalence classes of independent event occurrences) as the
  physical history object; linearizations are bookkeeping. Both count finite
  maximal (terminal) runs as fair, following Apt–Olderog (1983, p. 68).
- **A4 — Fairness is granular and strength-sensitive.** Both distinguish weak
  from strong fairness (Team 1 W11; Team 2 cites Dubois–Tixeuil 2011, Prop. 2)
  and note that Gouda transition fairness is strictly stronger than
  event/process/label strong fairness (T8; Dubois–Tixeuil Def. 5, Prop. 2,
  pp. 6–7; Gouda 2001, p. 120 defines GF on state transitions). Both note that
  fairness of a schedule can be almost-sure rather than strict
  (Hart–Sharir–Pnueli 1983, p. 360). Team 1 separates run-level from
  every-linearization fairness (Kwiatkowska 1989 motivates causal-history
  fairness). B T7's finite words show linearizations of a finite trace can
  visit different intermediate states/prefixes, but do not establish a
  fairness difference between infinite linearizations: both periodic
  repetitions `(aabb)^ω`, `(abab)^ω` are Gouda-unfair; a genuine infinite-run
  trace-noninvariance witness remains open here.
- **A5 — Finite-state collapse is conditional.** Team 1 proves the finite
  full-support collapse of almost-sure typicality with **run-level Gouda
  transition strong fairness** to the absence of a non-target bottom SCC/closed
  end component reachable from `x₀` by a path avoiding `O` (F1; corrected
  avoid-`O` reachability qualifier in §4.1), strictness of weak fairness (W11),
  and the event/site-SF/GF separation (T8/W12: event/site SF yields only
  `FR_SF ⇒ T`, not the equivalence). Team 2 states the corresponding finite
  `R → F` condition via Gouda fairness and cites Gouda (2001, Thm. 8). Both
  locate a finite-state ceiling for Level 7/U.
- **A6 — Typicality is not fairness and positive probability is not
  almost-sure typicality.** Both have `R ↛ T/F`, `T ↛ F`, `F ↛ T` (with
  different reasons depending on definitions), and both preserve separate
  infinite-system boundaries where typicality and fair robustness separate in
  both directions (`W2`, `W9`; Hart–Sharir–Pnueli's finite theorem is finite).
- **A7 — Repair, enablement and accumulation are logically distinct.** Both
  agree on the core separations `M ↛ S`, `S ↛ M/T`, `L5/L6/L7 ↛ L7` under
  finite/bounded capacity, `L7/U ↛ F/T`, and `M ∧ S ↛ U` (finite systems).
- **A8 — Non-count unboundedness.** Both require a non-count criterion for the
  seventh level: Team 1 uses a behavioural capability profile `Cap`; Team 2
  uses structural repair-depth `ρ` and explicitly says `ρ ≠ counts`. Both warn
  that unbounded time, fair recurrence, site count or event count is not
  cumulative development; both note that a finite state/outcome set cannot
  support the seventh level.
- **A9 — Hidden planner/scheduler/measure information.** Both identify
  existential choice of a successful schedule, repair word, preparation set or
  target predicate as information that must be reported. Team 1 separates
  `Typ⁺` from `Typ^{a.s.}` and rejects canonical linearization weighting;
  Team 2 warns that `M∃` hides a repair scheduler, that `S` is conduit-trivial
  if `O, O′` are arbitrary, that `T` ignores rarity/cost, and asks for
  scheduler-entropy accounting.
- **A10 — Organization predicate, not a privileged ontology.** Both formulate
  levels relative to a declared `O ⊆ X` (and `O₁,O₂` or `O` sets) rather than
  assuming a supplied structure. Team 2 cites Maturana (1999, pp. 151–154) on
  the distinction between organization and structure; Team 1's `O` is a state
  predicate and its `Cap` is a behavioural profile.

## 2. Level-by-level alignment and definitional conflicts

### 2.1 Alignment table

| Slot | Team 1 | Team 2 | Verdict |
|---|---|---|---|
| 1 | `L1`: planner-achievable; `L1^ev ≡ L2`; `L1^C` exogenous control recorded separately | `P`: `∃x∈I, x→*O`; `I={x₀}⇒P⇔R`; `I=X⇒P⇔O≠∅` | **Conflict D1.** Not the same parameterization; collapses to R only when preparation is fixed to `x₀`. |
| 2 | `L2`: finite legal `x₀→*O` | `R`: finite `x₀→*O` | **Agreement.** Same base level (modulo Team 2's unspecified global transition/lumping conventions). |
| 3 | `L3`: `Typ^{a.s.}_μ(O,m)` with `m∈{hit,persist,recur}`; `Typ⁺` separate | `T`: `P_K(limsup X_t∈O)>0` | **Conflict D2.** Almost-sure hit (mode-declared) vs. positive probability of infinite recurrence. |
| 4 | `L4`: `FR_F(O,m)` with declared granularity `γ`, weak/strong fairness, trace-level and mode | `F`: every trace-fair maximal run from `x₀` visits `O`; terminal runs fair | **Conflict D3.** Team 1 parameterizes strength/mode/nonvacuity; Team 2 has one hit-only class and a weaker warning system. |
| 5 | `L5`: `SM_∃`: `x₀∉O`, `Reach_O≠∅`, affectedness, `D`-closure of `Attr_U(O)` | `M`: `∃∅≠C⊆O, ∀c∈C,d∈δ, ∃d(c)→*C`; unreachable `C` allowed | **Conflict D4.** Team 2's `M` is local repair-closed subset, strictly weaker; Team 1 requires reachability and closure over all repairable states and disturbances during repair. |
| 6 | `L6`: `SE(U,O₁,O₂)`: reach `O₁`, path to `O₂` through `O₁`, no-bypass gateway, **new behavioural capability** | `S`: `∃C⊆O, q∈O′: x₀→*C→*q`, `q∉Reach_{U\C}(x₀)` | **Conflict D5.** Gateway core agrees; Team 1 adds non-pre-exclusion and a new-capability clause; Team 2 explicitly allows conduit-trivial `S`. |
| 7 | `L7`: `Cum-∃` — infinite chain of milestones, cumulative gateway, retention, unbounded behavioural `Cap`; **no M requirement** | `U`: infinite run with nested M-sets `C₁⊊C₂⊊…`, unbounded repair-depth `ρ`, each `S`-conduit | **Conflict D6.** Team 2 builds local self-maintenance into `U` (`U⇒M,S,R`); Team 1 separates `L7` from `L5` (W6). Neither subsumes the other without a bridge. |

### 2.2 Definitional conflicts in detail

**D1 — Planner/preparation.** Team 1's `L1^ev` is literally `L2` because a
planner restricted to legal events at a known state can realize any legal
finite word. `L1^C` adds exogenous actions (writes, resets, chosen initial
state) and is an external-control/calibration notion. Team 2's `P` permits an
arbitrary preparation set `I`: if `I` contains a state `x` with `x→*O`, then
`P` holds even when `x₀→*O` fails (Model A: `P, M` true; `¬R`). Conversely, if
`I` excludes `x₀` and no member reaches `O`, `P` can be false while `R` is
true. `P_I` is a preparation subfamily of Team 1's `L1^C`, not a separate
endogenous level. **Provisional resolution:** report `P_I`/`L1^C` as an
external-preparation family, record `I` or `C`, and use `L1 := L2` for the
endogenous hierarchy (with fixed `x₀`).

**D2 — What “typical” means.** Team 1 defines `L3` as `P_μ(m)=1` with `m`
declared; `Typ⁺ := P_μ(m)>0` is separate, and under finite-time `hit` with full
support `Typ⁺ ⇔ L2`. Team 2's `T` is `P_K(limsup_t X_t∈O)>0`: positive
probability of visiting `O` infinitely often, not almost-sure hitting and not
a.s. recurrence. Consequences:

- Model B (`g,z` absorbing, `O={g}`, uniform kernel): `P_K(limsup∈O)=1/2>0`,
  so Team 2 `T` is true, while Team 1 `T^{a.s.}(hit)` is false (hit
  probability `1/2`).
- Model D (`x₀→c→q⇒q`, `O={c}`): Team 1 `T^{a.s.}(hit)` is true
  (deterministic hit of `c`), while Team 2 `T` is false (only finitely many
  visits to `c`).
- If terminal states are padded by absorbing stutter, W1 (`branch_deadlock`)
  also has Team 2 `T` true (`1/2>0`) but Team 1 `T^{a.s.}` false. If they are
  not padded, Team 2's `limsup` is undefined on finite maximal runs.
- Team 2's `T` does not distinguish `hit`, `persist` and `recur`; Team 1's
  modes do.

**Provisional resolution:** canonical `L3 := Typ^{a.s.}_μ(m)` with declared
mode, kernel support and path-extension convention; record Team 2's `T`
separately as `L3⁺_{recur}` (“positive-probability recurrence”). No positive
probability threshold is canonical without declaration.

**D3 — Fairness parameterization.** Team 1's `FR_F` is a family indexed by
granularity `γ` (event type/occurrence, site, process, state-transition/Gouda),
strength (`WF`/`SF`/`GF`), mode `m`, history convention (run-level `FR^{run}`
vs every-linearization `FR^{tr}`), and includes nonvacuity (`F`-nonempty).
Team 2's `F` is one hit-only trace-fair class and does not state nonvacuity.
The apparently small wording difference is substantive:

- For event/site/process granularity, `SF_γ-fair ⊆ WF_γ-fair`; hence
  `FR_WF ⇒ FR_SF`, strictly even in finite systems (W11; Team 2 cites
  Dubois–Tixeuil 2011, Prop. 2).
- Gouda transition fairness `GF` is **not** equivalent to event-label or site
  strong fairness. T8 has label `e` enabled at both `q` and `q'`, firing
  infinitely often at `q'` while transition `(q,e,G)` is never taken from
  recurring `q`; the T8 run is event/site-SF but not GF, even though `O={G}` is
  the unique bottom SCC and `T_a(hit)=1`. Team 2's finite sufficient condition
  “`O` closed, all reachable states can reach `O`, Gouda fairness suffices”
  matches Gouda (2001, Thm. 8), which assumes finitely many states, weak
  stabilization to a closed `O`, and transition-level strong fairness.
  Dubois–Tixeuil Proposition 2 (`GF ⊊ SF ⊊ WF ⊊ D`, pp. 6–7) is process/vertex
  granular, so its SF is not transition-level GF; if “transition-fair” meant
  only weak transition fairness, the condition would be false (W11).
- Team 1's W11 shows finite systems already separate `FR_SF` from `FR_WF`;
  B T8/W12 separates `FR_SF` from `FR_GF` (`T_a ⇔ FR_GF` in finite full
  support, while `FR_SF` fails); Team 2's Model B shows Team 2's positive `T`
  does not imply `F` even under strong fairness.

**Provisional resolution:** every L4 claim must declare `(γ, WF/SF/GF,`
`run-vs-trace convention, mode, terminal convention, nonvacuity)`. Canonical
finite collapse is stated for **run-level `FR_GF`** (Gouda transition strong
fairness), not for event/site `FR_SF` and not for `FR_WF`; event/site SF gives
only `FR_SF ⇒ T` (W12/T8). No transfer of transition-level GF to the
every-linearization trace convention is claimed: T7's finite words only show
different intermediate states and both periodic repetitions are Gouda-unfair;
a genuine infinite-run trace-noninvariance witness remains open. “Gouda
fairness” must not be used as a synonym for weak fairness or for event/site SF.

**D4 — Self-maintenance and closure.** Team 1's `SM_∃` quantifies from the
initial state and over the entire legal attractor: `Reach_O ≠ ∅`, an
affectedness clause prevents vacuous or insensitive persistence, and
`D`-closure of `Attr_U(O)` covers disturbances that strike during an ongoing
repair, not just once at `O`. Team 2's `M` only requires some nonempty
`C⊆O` to be closed under one-step disturbance followed by a legal repair word;
`C` need not be reachable from `x₀`, and there is no affectedness or
disturbance-sequence closure.

- Team 2's Model A has `M` true while `R` false: `C={c,d}` is repaired inside
  itself but unreachable from `x₀→z⇒z`.
- If `δ=∅` or `δ` is the identity on `C`, Team 2's `M` can hold vacuously on a
  static or periodic object; Team 1 reports this as insensitive/static
  persistence, not active self-maintenance (W7 with empty `δ`).
- If `D,O,x₀` are the same and `x₀∉O`, **Team 1 `L5 ⇒ Team 2 M`**: take
  `C=O∩Attr_U(O)` (nonempty by `Reach_O≠∅`). For `c∈C` and `d∈D` defined at
  `c`, `D`-closure gives `d(c)∈Attr_U(O)`, and by definition of `Attr` there
  is a legal word from `d(c)` to some `O`-state, which lies in `O∩Attr_U(O)=C`.
  The converse fails: `M` does not constrain disturbances at intermediate
  repairable states or ensure reachability/affectedness.
- Team 2's own warning “`M∃` hides a repair scheduler” applies equally to
  Team 1's `SM_∃`; Team 1 motivates its existential repair word explicitly and
  records `SM_F`, `SM_μ` as separate strengthenings.

**Provisional resolution:** canonical `L5 := SM_∃`; record Team 2's `M` as
`L5_loc`. Bridge: `L5_loc` plus `C∩Reach(x₀)≠∅`, affectedness, and
`D`-closure of `Attr_U(O)` recovers `L5`. For spontaneous organization, demand
reachability and affectedness; report static persistence separately.

**D5 — Self-enabling and new capability.** Team 1's `L6` requires
`x₀∉O₁∪O₂`, `O₁` reachable, a path through `O₁` to `O₂`, a no-bypass gateway
(no path from `x₀` to `O₂` avoiding `O₁`), and a **new behavioural
capability** unavailable in every `O₁`-avoiding reachable state. Team 2's `S`
requires a reachable `C⊆O`, a path `x₀→*C→*q` with `q∈O′`, and
`q∉Reach_{U\C}(x₀)`, with no new-capability clause and `C` allowed to be a
strict subset of `O`.

- **Team 1 `L6 ⇒ Team 2 S`** with `C=O₁`, `O=O₁`, `O′=O₂`: choose any
  `q∈O₂`; the no-bypass gateway gives `q∉Reach_{U\O₁}(x₀)`.
- The converse fails on Team 2's Model D: `x₀→c→q⇒q`, `O={c}`, `O′={q}`;
  `S, R, F` hold but `q` is terminal with no new observable capability, so
  Team 1's L6 fails its capability clause (and would be conduit-trivial in
  Team 2's own warning).
- Even Team 1's W5 (`consume_pipeline`) makes “new capability” borderline: the
  declared new capability is activation of `e2`/`O₂`, i.e. the enabling of the
  conduit transition itself. Without an independently specified behavioural
  profile `Cap`, L6 can collapse toward `S`.

**Provisional resolution:** canonical `L6` is gateway **plus** an independently
declared behavioural `NewCap`/`O′` profile (not merely an extra site or event
count); record Team 2's `S` as `L6_gw`. Add `x₀∉O₁∪O₂` and, if comparing `S`
to `L6`, require `C=O₁` or no path avoiding the full `O₁`.

**D6 — Cumulative development vs. nested repair sets.** Team 1's `L7` requires
an infinite history with milestones `O_k`, cumulative gateways, functional
retention `Ret(O_k,x_{n_{k+1}})`, and strictly increasing unbounded
behavioural `Cap`; it deliberately does **not** require `L5`. Team 2's `U`
requires an infinite run with nested M-sets `C₁⊊C₂⊊…`, unbounded structural
repair-depth `ρ`, and an `S`-conduit between successive sets; it therefore
implies Team 2's `M,S,R` (and finite `X` forbids the infinite strict chain).
Consequences:

- Team 1 W6 (`one_way_unbounded`) is `L7` true and `L5` false, so it cannot be
  `U`; Team 2's `U` cannot be identified with Team 1's `L7`.
- Team 2's `U` implies local `M`, but **not** Team 1's strong `L5` without
  `D`-closure of the whole attractor, affectedness and `x₀∉O`.
- Team 2's `U` carries no explicit behavioural `Cap`; unbounded `ρ` alone is a
  structural depth parameter and does not by itself satisfy Team 1's
  non-count behavioural requirement. Conversely Team 1's `L7` has gateway and
  retention but no nested M-sets, so it need not satisfy Team 2's `M`.
- Team 2's Model E is intended to witness `U` without `F/T`, but the note's
  shorthand leaves `O={s_n}`, the range of `n`, the `C_k` sets and
  `K(fail)=1` ambiguous; it must be completed before formal use. Team 1 W6
  already supplies a fully specified `L7`-not-`F/T` witness.

**Provisional resolution:** keep two named notions: `C-L7` (Team 1 behavioural
capability chain) and `C-L7_M` (Team 2 nested repair-set chain). Define a
common strengthened `L7_+ = C-L7 ∧ strong L5` with shared milestone predicates,
retention and both `Cap` and `ρ` declared. Neither bare notion implies the
other. Finite-state forbids both.

**D7 — Terminal/limsup/stutter and finite ceiling.** Team 1 uses explicit
modes (`hit`, `persist`, `recur`) and finite maximal runs are fair for L4.
Team 2 uses `limsup` for `T`, which presupposes an infinite state sequence;
finite terminal runs are counted fair for `F` but not given a probability-law
extension for `T`. Under absorbing-stutter completion, terminal `O`-states
contribute to `limsup`; without it `T` is undefined on terminal runs. Team 2's
`A/F` use an undefined shorthand `δ(c/d)=⊤→c`, and model E is under-specified.
Both agree finite `X` forbids unbounded Level 7; Team 2 correctly warns (with
Adams et al. 2017) that this ceiling is definition-dependent and that growing
families must be compared.

**Provisional resolution:** declare the infinite-path completion convention
(absorbing stutter or stop) and report `hit/persist/recur` separately; for
finite systems state the state space and kernel; complete the shorthand models
before Lean/experiment reuse.

**D8 — Ambient model and lumping.** Team 1 defines a local-event system
`(V,(X_v),A,(R_a,W_a,r_a),x₀)` with finite read/write footprints, partial local
rules and event occurrences; its trace quotient is derived from footprint
dependence (Lemma 1.1 commutation). Team 2 begins from a global
`U=(X,→,x₀,K,δ)` with a transition relation and kernel; “trace-fair
(Mazurkiewicz classes, not linearizations)” is stipulated, but no independence
relation or footprint structure is given, and `K` is not specified as
event-indexed or site-indexed. A global transition system can encode supplied
non-local structure; conversely Team 1's local-event systems generate such
global transitions. Team 2 asks for “lumping” checks; Team 1 proves only
bijective relabel/trace-quotient representation invariance (its item 13), not
general lumping or coarse-graining invariance. Both formulate levels relative
to analyst-chosen predicates `O`, `O′`, `C`, `Cap`; Maturana's organization/
structure distinction shows that structural witnesses may change while the
organization predicate is preserved.

**Provisional resolution:** for formal hierarchy statements use Team 1's
finite-footprint LES (or explicitly declare a global transition system as a
quotient/lumping of one), declare event-vs-site kernels and disturbance
locality, and either prove lumping invariance or report sensitivity of `O`,
`Cap` and `C` under coarse-graining.

## 3. Non-total hierarchy: canonical incomparability witnesses

Both formulations are non-total. The canonical witness pairs below are
reconciled across the two notes (definitions of models are in §6.3).

| Pair | Direction failing | Witness | Comment |
|---|---|---|---|
| `L5` vs `L6` | `L5 ⇏ L6`: W4 (`repair_static`); `L6 ⇏ L5`: W5 (`consume_pipeline`) | W4, W5; Team 2 D (`S` not `M`) | Both agree. Team 2's D is a conduit without repair. |
| `L5` vs `L3/L4` | `T/FR ⇏ L5`: W3 (`fragile_success`); `L5 ⇏ T/FR`: W8 (`repair_with_bad_seed`) | W3, W8; Team 2 D (`F` not `M`) | Team 1's `T` is a.s.; Team 2's positive `T` may agree or differ (see D2). |
| `L6` vs `L3/L4` | `L4/T ⇏ L6`: W4; `L6 ⇏ L4/T`: W6 (`one_way_unbounded` with abort), W5 if deterministic `T` holds | W4, W6; Team 2 D (`S` not `T/M`) | Infinite abort branch is essential for `L6 ⇏ T`. |
| `L3` vs `L4` | finite full support: `T_a(hit) ⇔ FR^{run}_{GF}(hit)` (F1), `FR^{run}_{SF} ⇒ T_a` with converse false (W12/T8), but `T_a ⇏ FR_WF`: W11; infinite: `T ⇏ FR_SF/GF`: W2, `FR_SF ⇏ T`: W9 (not a GF separation) | W2, W9, W11, W12/T8; Team 2 B (`T` not `F`), D (`F` not `T`) | Team 2's `T` is positive recurrence; even finite `T ⇏ F` (B) and `F ⇏ T` (D); GF vs event/site SF distinction is load-bearing (T8). |
| `L5 ∧ L6` vs `L7` | `L5 ∧ L6 ⇏ L7`: W10 (`repairable_two_stage`); finite state forbids L7 | W10; Team 2 F (`M,S` not `U`) | Missing unbounded non-count capacity/generative depth. |
| `L7` vs `L5/L4/L3` | `L7 ⇏ L5/FR/T`: W6; `L7_M ⇏ F/T`: Team 2 E (intended) | W6; E (sketch) | Conflict: Team 2 `U ⇒ M`, Team 1 `L7 ⇏ L5`. |
| `L7` vs `L7_M` | `L7 ⇏ U`: W6; `U ⇏ L7` without behavioural `Cap`: Team 2 E (intended) | W6, E | No implication either way as written. |
| `L2` vs `L3/L4` | `L2 ⇏ T/F`: W1, W2; `T/F ⇒ L2` under nonempty hit | W1, W2; Team 2 B | Both agree; Team 2's `T` positive also needs `L2`. |
| `L5_loc` vs `L2` | `M ⇏ R`: Team 2 A (`C` unreachable) | Team 2 A | Conflict with Team 1 `L5 ⇒ L2`. |
| `L6_gw` vs `L5/T` | `S ⇏ M/T`: Team 2 D; finite `S` not `L7`: D/W5 | Team 2 D, W5 | New-capability clause separates canonical L6 from gateway S. |
| `P` vs `R` | `P ⇏ R` (Model A); `R ⇏ P` if `I` excludes `x₀` | Team 2 A | Preparation-dependent; external family. |

**Recurrence/fairness is not accumulation.** W7 (`tick_tock`) is fair and
typically recurrent with no capability growth; Team 2's E is intended as an
unbounded ladder with fair/typical failure. **Static/insensitive persistence is
not self-maintenance:** W4 actively repairs; a no-disturbance cycle like W7
with `δ=∅` would satisfy Team 2 `M` vacuously but not Team 1's affectedness
clause.

## 4. Weakest conditions moving between levels

Condensed merged table. “Exact” means necessary and sufficient under the stated
definitions; “sufficient” is flagged where no simple exact criterion is given
in infinite systems. `T_a := Typ^{a.s.}`, `T+ := Typ⁺`, `T2 := P_K(limsup∈O)>0`.

| Transition | Holds? | Weakest/sufficient condition | Witness / note |
|---|---|---|---|
| `P_I ↔ R` | only if `I={x₀}` | `P_I → R` if `x∈I∩Reach(x₀)` and `x→*O`; exact: `∃x∈I : x₀→*x→*O` | Team 2 A (`P` true, `R` false). |
| `L1^ev ↔ L2` | definitional | Planner restricted to legal events at known state; no exogenous actions | Team 1 §2; `L1^C` separate. |
| `T+ → L2`, `T_a → L2`, `FR_F → L2` | yes (nonempty mode, `F`-nonempty) | Definitional prefix/witness extraction; `FR_F→L2` needs `F`-nonempty | Team 1 §3.1. |
| `L2 → T+(hit)` | yes if `μ` full support | Every finite legal word has positive probability; without full support, need a positive-probability legal witness | Team 1 §3.2; Team 2 warns `K` must be declared. |
| `L2 → T_a(hit)` | not universal | **Finite full support:** no bottom SCC (closed recurrent class) disjoint from `O` is reachable from `x₀` by a positive-probability path avoiding `O` (equiv. every state reachable from `x₀` without hitting `O` can reach `O`; or, after stopping/absorbing at `O`, every reachable bottom SCC meets `O`; §4.1). **Infinite:** `P_μ(avoid O)=0`; sufficient: uniform finite-time hit bound/positive-hazard ranking eliminating avoiding recurrent classes | Failure W1; W2 shows `T_a` still not fair-robust. |
| `L2 → T_a(persist)` | not universal | **Finite full support:** every reachable bottom SCC `⊆ O` in the unstopped chain. **Infinite:** every reachable recurrent class is `μ`-a.s. contained in `O` | W1 fails persist; W7 recur but not persist; W11 persist a.s. true. |
| `L2 → T2` (Team 2 `T`) | not universal | **Finite `K>0`/full support:** some reachable bottom class meets `O` (positive probability of `limsup∈O`); otherwise require positive-probability reachability of a bottom class meeting `O`. Terminal states need stutter/padding | Team 2 B (`T2` true, `T_a` false); D (`T2` false, `T_a` hit true); W8, W9 (`T2` true, `T_a` false); W1 under stutter. |
| `L2 → FR^{run}_{GF}(hit)` | not universal | **Finite full support:** no nonempty closed end component (closed under every enabled event) disjoint from `O` reachable from `x₀` by a path avoiding `O` (F1; §4.1). **Infinite:** no GF-fair avoiding run. Finite sufficient: `O` closed, all reachable states can reach `O`, Gouda transition fairness (Gouda 2001, Thm. 8); weak transition fairness is insufficient (W11) | W1, W2; W11 weak strict; W12/T8 shows event/site SF is not GF |
| `L2 → FR^{run}_{SF,γ}(hit)` | not universal | **Finite full support:** presence of an avoid-`O` closed end component gives an event/site-SF avoiding closed-walk run, so absence of one is necessary for `FR_SF` but **not sufficient**: W12/T8 has no avoid-`O` closed end component and `T_a(hit)=1`, yet an event/site-SF avoiding run exists; only `FR^{run}_{SF} ⇒ T_a` is guaranteed. **Infinite:** no SF-fair avoiding run | W1, W2; W12/T8; Team 2's finite condition should read Gouda transition-level, not event/site SF or weak |
| `L2 → FR_WF(hit)` | not universal | **Finite:** no WF-fair avoiding cycle; necessarily no bottom SCC disjoint from `O` is reachable by a path avoiding `O`, but that is not sufficient because of intermittent-exit avoiders (W11); strictly stronger than the SF and GF conditions. **Infinite:** no WF-fair avoiding causal history | W11 (`FR_SF`/`FR_GF` true, `FR_WF` false); W1, W8 fail all. |
| `T_a ↔ FR^{run}_{GF}` | finite full support: yes (hit F1; persist F2); infinite: no | Finite: `T_a(hit) ⇔ FR^{run}_{GF}(hit)` iff no bottom SCC/closed end component disjoint from `O` is reachable from `x₀` by a path avoiding `O` (§4.1); `T_a(persist) ⇔ FR^{run}_{GF}(persist)` iff every reachable bottom SCC `⊆O` in the unstopped chain. Infinite: `T_a ⇏ FR_GF` (W2); `FR_GF ⇒ T_a` if `μ` is a.s. GF-fair (finite-state state-based full support suffices; more generally state-based full support suffices on countable reachable graphs for GF); the two-state non-full-support kernel in Team 1 F4 shows the hypothesis is not redundant | W2, W11, W12/T8; Hart–Sharir–Pnueli 1983 Thm. 2.1/zero-one law for finite MDPs; Gouda 2001 Thm. 8. |
| `T_a vs FR^{run}_{SF,γ}` | finite full support: only `FR_SF ⇒ T_a` (no converse); infinite: no | Event/site strong fairness is weaker than GF: `T_a(hit) ⇏ FR_SF(hit)` even finite (W12/T8); finite state + state-based full support gives `FR_SF ⇒ T_a` (a uniform positive selection minimum makes μ a.s. SF-fair; an avoid-`O` closed end component admits an SF-fair closed walk). Infinite: `T_a ⇏ FR_SF` (W2); `FR_SF ⇒ T_a` if `μ` is a.s. event/site-SF-fair; this is **not** automatic from finite branching + state-based full support—W9 is a finite-branching state-based full-support kernel with `P(never h)=∏(1-2^{-(n+2)})≈0.577576>0` (selection probabilities along `inc^ω` sum to `1/2`), so it is not a.s. fair and has `FR_WF/SF` true with `T_a` false. A uniform positive lower bound on enabled selection probabilities over the reachable graph (or finite state) suffices by conditional Borel–Cantelli; otherwise fails (W9, event/site; W9's `inc^ω` is GF-fair so not a GF separation) | W2, W9, W12/T8; Hart–Sharir–Pnueli 1983 Thm. 2.1. |
| `FR_WF → FR_SF` | yes | `SF_γ-fair ⊆ WF_γ-fair` (for fixed event/site/process `γ`; both run-level and every-linearization conventions); requiring hit on the larger WF-fair class is stronger, so `FR_WF ⇒ FR_SF` | W11 shows strict converse fails: `FR_SF ⇏ FR_WF`. |
| `FR^{run}_{SF} → FR^{run}_{GF}` | yes in finite full support | In finite state, a GF-fair run is event/site/process SF (some recurring state enables each infinitely recurring event occurrence), so the GF-fair run set is contained in the SF-fair run set; `FR_SF ⇒ FR_GF` | Strict: W12/T8 has `FR_GF` true and `FR_SF` false. |
| `L2 → L5` | not universal | Exact: `x₀∉O` ∧ `Reach_O≠∅` ∧ affectedness ∧ `D`-closure of `Attr_U(O)`. Structural sufficient: repair transition enabled on every damaged repairable state, reversible/redundant encoding, regenerating resource, idempotent repair | W3 (`R/T/FR`, not `L5`); W1; W5 fails. |
| `L5 → L2`, `L5 → L5_loc` | yes (definitional) | `Reach_O≠∅`; `L5⇒M` with `C=O∩Attr_U(O)` as proved in D4 | Team 1 §3.1; proof in §2.2 D4. |
| `L5_loc → L2` | no | Need `C∩Reach(x₀)≠∅` (or some other path `x₀→*O`); `C` reachable is sufficient for deriving `R` from `M` alone, not necessary for `M∧R` if `O` is reachable outside `C` | Team 2 A (`M`, `¬R`); Team 2's stated condition is correct as sufficient, should not be read as necessary for `M∧R`. |
| `L2 → L6` | not universal | Existence of pairwise `O₁,O₂` with `x₀∉O₁∪O₂`, gateway, and independently declared new behavioural capability | W3, W4 fail; W5 passes (with borderline NewCap); Team 2 D gateway but conduit-trivial. |
| `L5 → L6` | not universal | Need a further capability achievable only after `O`; repair closure alone does not create it | W4 (`L5`, not `L6`); W10 has both. |
| `L6 → L5` | not universal | Need `D`-closure/affectedness at/after `O₁,O₂` (and reachable repair attractor) | W5 (`L6`, not `L5`). |
| `L6 → L2`, `L6 → L6_gw` | yes | Definitional; choose `C=O₁`, `O′=O₂` and use no-bypass | Team 1 §3.1; D5. |
| `L6/L5∧L6 → L7` | not universal | Need unbounded behavioural `Cap` (or structural `ρ` if using `L7_M`), infinite nested gateway chain, retention, and unbounded resource/construction depth; finite state forbids | W5 (finite), W10 (`L5∧L6`, finite); Team 2 F; Team 2 warning `S→U` needs unbounded `ρ`. |
| `L7 → L6 → L2`, `L7 → L6_gw` | yes | By definition (each milestone pair is self-enabled/gateway; each stage finite reachable) | Team 1 §3.1; Team 2 `U⇒S,R`. |
| `L7 → L5/L5_loc/L4/T` | no | Need repair closure (`L5`); need no fair/positive-probability abort and declared fairness/measure. A fair abort or `K(fail)>0` can defeat any fixed stage | W6 (`L7`, not `L5/FR/T`); Team 2 E intended; `P(unbounded)=0` in W6. |
| `L7_M → L5_loc/S/R` | yes | `U` has nested M-sets, `S`-conduits and an infinite run; `M` from one `C_k`, `S/R` from conduits | Team 2's transition `U⇒M,S,R`; does **not** give strong `L5` or behavioural `L7`. |
| `L7_M → L7` | no as written | Need a behavioural `Cap` strictly increasing/unbounded and retention; `ρ` alone is structural | W6 is converse `L7` not `U`; E lacks `Cap`. |
| `L4/T → L7` | no | Need unbounded capability growth and gateway depth; fair recurrence/typical hitting of fixed `O` is insufficient; finite state forbids | W7 (fair recurrence, no accumulation); W4 (static repair). |
| `T2 → FR_GF` / `FR_GF → T2` | no | Positive recurrence does not exclude a fair avoiding trap (B); fair hit can be transient/one-way so `limsup O` false (D); without absorbing/stopping at `O`, even `T_a(hit)` need not imply `T2` (D: deterministic hit of `c`, then escape to `q`), and `FR_GF(hit)` alone need not imply `T2` if runs may leave `O` forever; with `O` made absorbing under finite full support, `T_a(hit) ⇔ FR^{run}_{GF}(hit) ⇒ T2`. Event/site `FR_SF` only implies `T_a` and does not give the finite equivalence (W12/T8). | Team 2 B, D; W8/W9 (`T2` true, `T_a` false); W6/W7; W12/T8. |

### 4.1 Finite-chain hitting criterion (correction) and checklist

Let `(X,P)` be a finite Markov chain (or finite local-event system with a
declared kernel and terminal states completed by absorbing stutter), `T⊆X` a
target, `x₀∈X∖T`, and write `x→_+y` iff
`P(x,y)>0` (a positive-probability transition; equivalently an enabled event
with positive probability). Let `Reach_avoid(T)` be the states reachable from
`x₀` by a finite `→_+`-path all of whose states lie in `X∖T`. Then

`P(ever hit T)=1`
⇔ no bottom SCC (closed recurrent class) `C⊆X∖T` of the full support graph is
  reachable from `x₀` by a `→_+`-path inside `X∖T`
⇔ every state in `Reach_avoid(T)` has a `→_+`-path to `T`.

This is the Markov-chain form of Hart–Sharir–Pnueli (1983, p. 361): with goal
set `X` and initial state `i₀`, their avoid-`X` set (states reachable from
`i₀` before a state in `X` is reached) is our `Reach_avoid(T)` with `X`
playing the role of `T`, and their Theorem 2.1 characterizes `h=1` by the
absence of `K`-ergodic subsets of that avoid set.

If target states are made absorbing (stopping on first hit), the first
condition is equivalently: every bottom SCC reachable in the stopped chain is
contained in `T` (meets `T`). The avoid-`T` qualifier is essential in the
unstopped chain: a bottom SCC `C⊆X∖T` reachable only along a path that first
passes through `T` does not violate `P(ever hit T)=1`, because the hitting
event has already occurred before the chain can enter `C`.

**Exact counterexample (Model D below).** On `x₀→c→q⇒q` with `T=O={c}`, the
only bottom SCC is `{q}`, disjoint from `O`; but `{q}` is reachable from `x₀`
only through `c∈O`. Since `x₀→c` is deterministic, `P(hit c)=1` and the event
“ever hit `T`” is decided at the first transition. Hence `T_a(hit)` and
`FR^{run}_{GF}(hit)` (and also event/site `FR_SF(hit)` here, since the run is
deterministic) are true even though the unqualified condition “every reachable
bottom SCC meets `O`” fails. This is why Model D is consistent: the disjoint
bottom SCC is post-target, not reachable by an `O`-avoiding path.

Proof. If a bottom SCC `C⊆X∖T` is reachable within `X∖T`, all transitions on
that finite path and inside `C` have positive probability, and `C` is closed;
thus there is positive probability of following the path and staying in
`C⊆X∖T` forever, so `P(never hit T)>0`. Conversely, if `P(never hit T)>0`,
then on that positive-probability event the chain remains in the finite set
`X∖T` forever and therefore enters a bottom SCC `C⊆X∖T`; the finite prefix to
`C` lies in `X∖T`. For the third form, a state `y∈Reach_avoid(T)` with no
positive-probability path to `T` has all states reachable from `y` within
`X∖T` closed and disjoint from `T`, hence contains such a bottom SCC. ∎

For `FR^{run}_{GF}(hit)` under finite full support (maximal deadlocks fair),
replace “bottom SCC” by “nonempty closed end component (closed under every
enabled event)”; a closed end component `C⊆X∖T` reachable within `X∖T` supports
a GF-fair closed-walk avoiding history (which is also event/site/process SF),
and any GF-fair avoiding history has its set of infinitely recurring states
closed under all enabled transitions and contained in `X∖T`. Event/site SF
alone does not give that closure: W12/T8 has an event/site-SF avoiding run
although `T_a(hit)=1` and no avoid-`O` closed end component exists; it proves
only the implication `FR_SF ⇒ T_a`. `FR_WF(hit)` is stronger still and is not
equivalent to this condition: W11 has no disjoint bottom SCC reachable avoiding
`O`, yet its WF-fair `bcbc…` history avoids `O` because `a` is enabled only
intermittently. For `persist`, keep the unstopped chain: `P(persist in T)=1`
iff every reachable bottom SCC of the unstopped chain is contained in `T`; a
post-target escape to a disjoint bottom SCC does violate persistence.

**Finite-chain checklist.**

1. Declare `x₀`, target `T` (with `x₀∉T` for formation), kernel support
   (`P(x,y)>0` transitions), terminal/stopping convention, mode
   `hit`/`persist`/`recur`, and fairness class if used.
2. For `hit`: either stop/absorb at `T` and check every reachable bottom SCC
   of the stopped chain is contained in `T`, or in the raw support graph
   compute `Reach_avoid(T)` and check that no bottom SCC disjoint from `T` is
   reachable within `X∖T` (equivalently every state in `Reach_avoid(T)` can
   reach `T` by a positive-probability path).
3. Do not count a bottom SCC disjoint from `T` that is reachable only through
   `T` (Model D's `{q}`) as an a.s.-hitting obstruction.
4. For `persist`: keep the unstopped chain and check every reachable bottom SCC
   is contained in `T`; post-target escapes matter.
5. For `FR^{run}_{GF}(hit)` in finite full support: check no nonempty closed end
   component inside `X∖T` is reachable within `X∖T`; for `FR_WF(hit)` also
   exclude intermittent-exit WF-fair avoiding cycles (W11). Event/site `FR_SF`
   gives only `FR_SF ⇒ T_a` with converse false (W12/T8). `FR_WF ⇒ FR_SF`,
   not conversely.
6. Record the finite-state, kernel-support, deadlock/stopping and full-support
   hypotheses; the finite collapse does not extend automatically to infinite
   state spaces (W2, W9). No transfer of the transition-level GF collapse to
   the every-linearization trace convention is claimed (T7's finite words
   show different intermediate states only; both periodic repetitions are
   Gouda-unfair and an infinite-run trace-noninvariance witness remains open).

**Finite-state collapse (Team 1 F1–F4, reconciled with Team 2).** Let `U` be
finite-state, `μ` full support, include maximal finite deadlocks as fair, and
complete terminal states by absorbing stutter when applying the Markov-chain
hitting criterion. Then for `x₀∉O`:

1. `T_a(hit) ⇔ FR^{run}_{GF}(hit) ⇔` no bottom SCC / closed end component
   disjoint from `O` is reachable from `x₀` by a path avoiding `O`
   (equivalently, after stopping/absorbing `O`, every reachable bottom SCC
   meets `O`; proof and checklist in §4.1). The unqualified “every reachable
   bottom SCC meets `O`” is false in the unstopped chain (Model D). Event/site
   `FR_SF` has only `FR_SF ⇒ T_a`; converse false (W12/T8).
2. `T_a(persist) ⇔ FR^{run}_{GF}(persist) ⇔` every reachable bottom SCC is
   contained in `O` in the unstopped chain (post-target escapes matter for
   persistence). Event/site `FR_SF` has only `FR_SF ⇒ T_a`; converse false
   (W12/T8: `G` unique bottom SCC, `T_a(persist)=1`, event-SF run avoids `O`).
3. In finite full support, `FR_WF ⇒ FR_SF ⇒ FR_GF`, strictly at both steps
   (W11; W12/T8); finite collapse is to **Gouda transition strong fairness**
   and end components, not to weak fairness or event/site SF.
4. Team 2's `T2` finite condition “some reachable bottom class meets `O`” is
   the finite criterion for positive-probability `limsup∈O` under full-support
   `K`, not for `T_a(hit)` or `FR_GF`. It is incomparable with corrected F1:
   W1 under absorbing stutter gives `T2` true while `T_a(hit)`/F1 fail, and
   Model D gives `T_a(hit)`/F1 true while `T2` false. Thus `T2` neither implies
   nor is implied by `FR_GF(hit)` in general.
5. **Trace convention:** the collapse is for run-level GF. T7 shows a finite
   trace (`[aabb]=[abab]`, two independent toggles) with different intermediate
   states in its two linearizations, but this is only a finite prefix/state
   difference, not an infinite-run Gouda fairness difference: both periodic
   repetitions `(aabb)^ω` and `(abab)^ω` are Gouda-unfair (they recur at states
   while omitting enabled transitions from those states). Whether one infinite
   trace admits linearizations with different GF status remains open here; the
   every-linearization convention `FR^{tr}_{GF}` is a distinct restriction and
   no transfer of F1/F2 to it is asserted without proof.

**Infinite boundary.** None of F1/F2 transfers automatically: W2 gives
`T_a(hit/persist)` true but `FR_SF/WF/GF` false (`inc^ω` has no recurring state,
so it is even GF-fair); W9 gives `FR_SF` true but `T_a` false for a
state-dependent finite-branching full-support kernel that is not a.s.
event/site-fair (`P(never h)≈0.577576>0`), but its `inc^ω` is GF-fair too, so
W9 does **not** separate GF; the two-state non-full-support kernel in Team 1
F4 gives `FR_GF` true with `T_a` false. W6 gives `L7` true with
`P(unbounded chain)=0`, `L5` false and `FR/T` false. Hart–Sharir–Pnueli's
finite theorem (1983, Thm. 2.1) and Gouda's finite Theorem 8 do not license
infinite-state collapses; both are finite.

**Finite/bounded/unbounded ceiling.** Finite state forbids `L7` because only
finitely many `Cap` values exist and no infinite strict chain of distinct
subsets `C_k⊆X` can exist; this is a Poincaré-recurrence ceiling in the sense
of Adams et al. (2017). Bounded-site/unbounded-state systems can support `L7`
only with unbounded non-count capability and unbounded construction depth;
unbounded state alone is insufficient (W2, W6, W7). A fixed event budget
cannot support unbounded newly active structure under one-site writes (Team 1
cites `autonomous_accumulation_lower_bound`). Infinite event count or fair
recurrence is not accumulation (W7).

## 5. Hidden assumptions

### 5.1 Fairness

- **Granularity and strength.** Event vs. process/site vs. state-transition
  fairness are not interchangeable (Kwiatkowska 1989, pp. 14–15;
  Dubois–Tixeuil 2011, Definitions 3–5 and Prop. 2; Gouda 2001, p. 120). Team 1
  parameterizes `(γ, WF/SF/GF)` and run-vs-trace convention; Team 2's single
  `F` does not. Any claim must fix `γ`, strength, history convention,
  terminal-run convention and nonvacuity (`F`-nonempty).
- **Trace vs. linearization fairness.** B T7's finite words (two independent
  toggles from `(0,0)`, `a` toggling the first bit and `b` the second;
  `[aabb]=[abab]`) show that linearizations of one finite trace can visit
  different intermediate states: `aabb` visits `(1,0),(0,0),(0,1)` and never
  `(1,1)`, while `abab` visits `(1,0),(1,1),(0,1)`. This is a finite prefix/state
  difference only. It does **not** exhibit a Gouda fairness difference between
  infinite linearizations: the periodic repetitions `(aabb)^ω` and `(abab)^ω`
  are both Gouda-unfair (each visits recurring states while omitting enabled
  transitions from them). Whether one infinite trace admits linearizations with
  different Gouda transition fairness remains open here; no genuine
  infinite-run witness is constructed. Team 1 therefore keeps run-level
  fairness and the every-linearization convention distinct without claiming a
  trace-noninvariance theorem from T7; Team 2 stipulates trace fairness without
  defining infinite-trace fairness. Kwiatkowska (1989, Ch. 4) shows naive
  interleaving translations create anomalies and process/event fairness differ.
  The F1/F2 finite collapse is proved for **run-level** GF; do not transfer it
  to every-linearization `FR^{tr}_{GF}` without proof.
- **Gouda vs. strong vs. weak.** Gouda transition fairness `GF` is strictly
  stronger than event/label/process strong fairness: T8/W12 has an event/site
  SF run avoiding `O` while `T_a(hit)=1` and `FR^{run}_{GF}=true`; Gouda's
  Thm. 8 assumes finite states, weak stabilization (closed target, every state
  can reach it) and transition-level strong fairness. Dubois–Tixeuil Prop. 2
  (`GF ⊊ SF ⊊ WF ⊊ D`, pp. 6–7) is stated for their process/vertex granularity,
  so their `SF` must not be identified with transition-level GF. Weak
  transition fairness does not suffice (W11). Do not use “Gouda” as shorthand
  for weak fairness, event/site SF, or the every-linearization convention.
- **Fairness of disturbances.** Team 1 `SM_F`/`SM_μ` quantify over disturbance
  prefixes but not an infinite adversarial disturbance stream; a disturbance
  fairness or measure assumption is needed for long-run maintenance claims.
- **Fairness of repair/choice.** Team 2's warning that `M∃` hides a repair
  scheduler also applies to Team 1's existential `SM_∃` word choice. The
  existential level answers “can a controller repair?” not “does an
  endogenous fair process find the repair?”.

### 5.2 Measure and typicality

- **Positive vs. almost-sure.** Team 2 `T` is positive-probability recurrence;
  Team 1 `L3` is a.s. with declared mode. Model B (`T2` true, `T_a` false) and
  Model D (`T2` false, `T_a` true) show this is not a harmless normalization.
- **Support and kernel type.** Team 1 requires an explicit `μ`; full support is
  an extra hypothesis; there is no uniform law on countably many enabled
  events. Team 2's `K` must specify support (`K>0` = every enabled transition
  positive?), event vs. site selection, state-based vs. history-dependent
  (W9 is state-dependent/counter-indexed, finite-branching, full-support, and
  flagged), and state vs. action granularity. Finite branching plus state-based
  full support does not give a uniform selection lower bound in infinite state
  and does not imply a.s. event/site fairness (W9: `∏(1-2^{-(n+2)})≈0.577576`).
- **Trace vs. linearization weighting.** Team 1 warns that weighting traces by
  number of linearizations is not canonical. Internal Lane B calibration
  (`B_scheduling_team2.md` §4.3) reports for path-6 length 5: 80 words, 10
  goal words, 32 trace classes, 4 goal classes (class sizes `16×1, 16×4`).
  Word-uniform, trace-uniform and enabled-event laws all give aggregate
  `1/8` goal probability, yet within the goal event the size-4 classes carry
  `4/5`, `1/2` and `15/16` of the mass respectively. At length 6 all 32 classes
  have size 5 and all laws give `7/32`. Aggregate coincidence hides a factor-15
  class weighting and a factor-4 linearization weighting. This internal
  calibration illustrates why `K` must be declared at the trace level.
- **Rarity/cost.** Team 2 correctly says `T` ignores rarity/cost; Team 1's
  `Typ⁺` and even `T_a` can be true with exponentially rare success (W2/W6/W9).
  Neither defines expected cost, scheduler entropy or bits of selection bias;
  that is Lane B work.
- **Terminal padding.** `limsup` and `T2` require an infinite extension
  convention for terminal states; F counts terminal runs fair. The two
  conventions interact and must be declared.
- **Finite-state zero-one/topology results.** Hart–Sharir–Pnueli (1983,
  pp. 360–362) show finite-state fair-schedule a.s. convergence depends only
  on transition topology, not positive probability values; this does not
  extend to infinite states (W2, W9).

### 5.3 Closure and repair

- **Reachability of the repair set.** Team 2 `M` allows `C⊆O` unreachable from
  `x₀` (Model A); Team 1 `L5` requires `Reach_O≠∅`. A local repair capacity
  that never forms is not self-maintenance of the actual trajectory.
- **Affectedness vs. vacuous insensitivity.** Team 2 `M` may be vacuous if
  `δ` is empty/identity or does not touch `C`; Team 1 separates static
  persistence from active maintenance via affectedness. W7 with empty `δ`
  would satisfy `M` vacuously.
- **Closure under disturbance sequences.** Team 1 `SM_∃` closes the legal
  attractor under every finite disturbance sequence, including disturbances
  during repair. Team 2 `M` tests one disturbance from `C` and a repair word to
  `C`; it does not exclude a failure when a second disturbance strikes during
  repair. W5 is a one-way pipeline with no repair at all; W10 shows finite
  two-stage repair.
- **Who chooses repair?** `SM_∃` and `M` both allow an existential repair word
  chosen with target knowledge; they are planner/controller levels, not
  endogenous typicality. `SM_F` and `SM_μ` are the fairness/measure
  strengthenings; they require no fair/typical avoiding trap during repair.
- **Predicate target bias.** `O`, `O′`, `C`, `Cap` and `Ret` are declared by
  the analyst. Choosing `O′` after the fact can make `S` conduit-trivial;
  choosing `O` to be a single easily-repairable bit makes `M` trivial.
  Maturana's organization vs. structure distinction requires the organization
  predicate, not the particular structural witness, to be specified
  independently.

### 5.4 Scheduler and planner information

- **Existential success is not spontaneous success.** `L2`, `L5`, `L6`, `L7`
  (and Team 2 `P`, `M`, `S`, `U`) are existential over histories/words/sets.
  A witness may require full state observation, target knowledge and a
  bespoke schedule (Team 1 `L1^C`; Team 2 `P_I`).
- **Planner vs. scheduler.** Team 1 `L1` equals `L2` only because the
  planner has no powers beyond legal events; granting interventions produces
  `L1^C`, which can make every nonempty `O` achievable by writing it directly.
  Team 2 `P` makes preparation set `I` explicit. Neither quantifies planner
  information in bits; that remains open (Team 2 explicitly requests
  scheduler-entropy measurement for `R→T`).
- **Repair scheduler.** `M∃`/`SM_∃` hide a choice of repair word; Team 2
  flags this. Whether a local stochastic law finds it, and at what probability
  or cost, is a different question (Lanes B/C).
- **Selection bias/rarity.** `Typ⁺` and `T2` can both be true for rare
  histories; `Typ^{a.s.}` can still have very slow expected hitting time.
  Scheduler information must include horizon/cost, not only existence of a
  positive-probability path.
- **Causal equivalence.** Both use traces, but scheduler info over
  linearizations vs. traces differs; path-6 shows aggregate probabilities can
  coincide while class weights differ (15/16 vs 4/5 vs 1/2). Count classes,
  not words, and state how a stochastic law is pushed to traces.

### 5.5 Representation, lumping and observer

- **Organization predicate choice.** Both define levels relative to `O`. A
  coarse-graining can merge or split `O`; `Cap` must be observable and
  representation-invariant, not a list of event labels (Team 1 W6's `R:=j`
  profile is a stand-in).
- **Lumping.** Team 2 explicitly asks for lumping comparisons; Team 1's
  invariance result covers bijective relabelings and trace quotients, not
  general coarse-graining. A lumped model may change enabled-event counts,
  terminality, `O`-reachability and fairness granularity.
- **Ambient topology.** Team 1 assumes no adjacency/metric/lattice unless
  declared; Team 2's global `(X,→)` can hide supplied connectivity/structure.
  Both reject equating graph connectivity or low diameter with physical
  geometry; no geometry claim is made here.
- **Organization ≠ structure.** Maturana (1999, pp. 151–154) distinguishes
  relations defining a unity (organization) from actual components/relations
  (structure); structure may change without identity loss. Team 1's `Ret`
  functional retention and Team 2's `ρ` structural depth must be checked
  against this distinction; behavioural `Cap` is closer to organization,
  `C_k`/`R:=j` are structural witnesses.

### 5.6 Model and idealization assumptions

- **Initial condition and nonvacuity.** Team 1 requires `x₀∉O` for formation
  and `F`-nonempty for L4; Team 2's `P/R/T/F/M/S/U` definitions often omit
  `x₀∉O` and nonvacuity. If `x₀∈O`, hitting is trivial; if no fair run
  exists, `F` is vacuous. State `x₀∉O`, `O≠∅`, `F`-nonempty and disturbance
  existence explicitly.
- **Finite vs. infinite branching.** Team 2's `K>0` and bottom-class criteria
  are finite-state statements; Team 1 notes no uniform law on countably many
  enabled events. Finite branching plus state-based full support does not imply
  a.s. event/site fairness (W9), whereas finite state plus state-based full
  support does via a uniform positive selection minimum. Infinite-state results
  (W2, W6, W9) need measure-theoretic hypotheses and, for `SF`, an additional
  uniformity/divergence condition.
- **Local footprints.** Team 1's commutation Lemma 1.1 relies on disjoint write
  footprints/reads; different sites alone do not commute (Lane B T6). Team 2's
  global `→` gives no independence relation. Any trace quotient must verify
  commutativity, not assume it from site distinctness.
- **Disturbance locality and totality.** Team 1 assumes `r`-local partial
  disturbances; Team 2's `δ` is “local decay” but locality/totality are not
  formalized. The choice affects closure and path-6-style enumeration.
- **Hand-designed vs. discovery worlds.** All W1–W12 and A–E are separators or
  calibration worlds, not evidence of spontaneous homogeneous organization.
  Hand-designed scaffolds/roles and target-shaped rules must be labelled
  calibration only (protocol §3).

## 6. Canonical provisional map and concrete toy models

### 6.1 Provisional canonical definitions for Round 1

All levels are relative to a fixed initial state `x₀`, declared organization
predicate(s) with `x₀∉O`, declared observer/lumping, and (when used) declared
measure/fairness/disturbance. These are **provisional canonical readings** for
comparison, not a claim that the definitions are final.

- **C-L1 (preparation family).** `Prep(I) :≡ ∃x∈I, x→*O`. Record separately
  from endogenous levels; `I={x₀}⇔C-L2`. External intervention family `L1^C`
  recorded separately with `C` declared.
- **C-L2 (legal reachability).** `∃` finite legal history `x₀→*O`.
- **C-L3 (almost-sure typical).** `Typ^{a.s.}_μ(m)` for declared mode
  `m∈{hit,persist,recur}`, supported kernel `μ`, and path-extension
  convention. Record `Typ⁺_μ(m)` separately. Record Team 2 `T2` separately as
  `Typ⁺_{recur}` under the declared stutter convention.
- **C-L4 (fair robust).** A family with two explicitly separate conventions,
  nonvacuity and declared `γ`. **Run-level:** `FR^{run}_{γ,S}(m)` says some
  S-fair infinite run exists and every S-fair infinite run from `x₀` satisfies
  `m` (terminal maximal runs count fair), with `S∈{WF,SF}` or `GF` transition
  fairness. **Trace-level (every-linearization):** `FR^{tr}_{γ,S}(m)` says some
  causal history all of whose infinite linearizations are S-fair exists and
  every such history satisfies `m` along every linearization. Canonical finite
  collapse is for run-level `FR^{run}_{GF}`; event/site SF gives only
  `FR^{run}_{SF} ⇒ T` (W12/T8); `FR_WF ⇒ FR_SF` holds in either convention;
  no F1/F2 equivalence is asserted for `FR^{tr}_{GF}`: T7's finite words only
  show different intermediate states (both periodic repetitions are
  Gouda-unfair), and a genuine infinite-run trace-noninvariance witness
  remains open.
- **C-L5 (self-maintaining, strong).** `SM_∃`: `x₀∉O`, `Reach_O≠∅`,
  affectedness, `D`-closure of `Attr_U(O)` over arbitrary finite disturbance
  interleavings. Record Team 2 `M` as `C-L5_loc`; bridge as in D4.
- **C-L6 (self-enabling, gateway + capability).** `SE(U,O₁,O₂)` with
  `x₀∉O₁∪O₂`, reach `O₁`, path to `O₂` via `O₁`, no-bypass gateway, and
  independently declared behavioural `NewCap`/`O′` profile. Record Team 2 `S`
  as `C-L6_gw`; require `C=O₁` (or full `O₁`-avoidance) plus `NewCap` for the
  bridge.
- **C-L7 (behavioural cumulative).** `Cum-∃`: infinite history with milestones
  `O_k`, cumulative gateways, retention predicate `Ret(O_k,x_{n_{k+1}})`, and
  strictly increasing unbounded behavioural `Cap`. No `M` requirement.
- **C-L7_M (nested repair-set cumulative).** Team 2 `U`: infinite run with
  nested M-sets `C₁⊊C₂⊊…`, unbounded structural repair-depth `ρ`, each
  `S`-conduit to the next. Use only with `ρ` defined non-countingly.
- **C-L7_+ (strengthened bridge).** `C-L7 ∧ C-L5` with shared milestones,
  retention and both `Cap` and `ρ` declared. The likely target for later
  self-maintaining cumulative organization.

### 6.2 Canonical provisional implication/counterexample map

Read `→` as “implies under the stated side condition”, `↛` as fails in the
witness; all unconditional arrows are definitional or proved in the notes.

```
                 C-L7 (behavioural Cap)        C-L7_M (nested M, ρ)
                    │  [gateway+retention]        │  [M-set, S-conduit]
                    ▼                             ▼
                 C-L6 ──[NewCap]──► C-L6_gw   C-L5_loc
                    │                             │ [C∩Reach]
                    ▼                             ▼
 L3^{a.s.} ◄─finite full support─► C-L4_GF^{run} ◄─[strict]─ C-L4_SF^{run}
      │                                  ▲              ◄─[strict]─ C-L4_WF^{run}
      │ infinite W2/W9                  │
      ▼                                  │ finite: FR_SF => T, converse fails W12/T8
   C-L2 (legal reach) ◄── C-L5 (strong SM) ◄─[+C∩Reach, affected,
      ▲                                         Attr closure]── C-L5_loc
      │                        C-L5 ──► C-L5_loc (local repair subset)
      ├── C-L3⁺ (positive probability / Team 2 T2)
      ├── C-L6_gw (gateway only)
      └── Prep(I) (Team 2 P; external family)
```

Key arrows and non-arrows (all witnesses detailed in §6.3):

- `L7 → L6 → L2`; `L7 → L6_gw`; `L7 ↛ L5/L5_loc/L4/L3` (W6).
- `L7_M → L5_loc, L6_gw, L2`; `L7_M ↛ L5` (without full attractor closure);
  `L7_M ↛ L7` (without behavioural `Cap`); `L7 ↛ L7_M` (W6).
- `L6 → L6_gw`; `L6_gw ↛ L6` without `NewCap` (Team 2 D).
- `L5 → L5_loc`; `L5_loc ↛ L5`; `L5_loc → L2` only with `C∩Reach(x₀)≠∅`;
  `L5 → L2` by definition.
- `L5 ↛ L6` (W4); `L6 ↛ L5` (W5); `L2 ↛ L5` (W1, W3); `L2 ↛ L6` (W3, W4).
- `L2 ↛ L3^{a.s.}/L4` (W1, W2); `T_a(hit) ⇔ FR^{run}_{GF}(hit)` finite full
  support (F1 with the avoid-`O` reachability qualifier; §4.1);
  `T_a(persist) ⇔ FR^{run}_{GF}(persist)` (F2); `FR^{run}_{SF} ⇒ T_a` with
  converse false (W12/T8); `FR_WF ⇒ FR_SF` and `FR_SF ↛ FR_WF` (W11);
  `T_a ↛ FR_SF/GF` infinite (W2); `FR_SF ↛ T_a` unless `μ` a.s.-fair (W9,
  event/site; W9's kernel is finite-branching state-dependent full support, so
  this is not automatic; W9's `inc^ω` is GF-fair); two-state non-full-support
  kernel gives `FR_GF ↛ T_a`.
- `T2 ↛ FR`, `FR ↛ T2` (Team 2 B, D; W8/W9); `L3⁺`/`T2` ignore rarity/cost.
- `L7 ↛ FR/T` (W6); `FR/T ↛ L7` (W7); `L5 ∧ L6 ↛ L7` (W10);
  `M ∧ S ↛ U` finite (Team 2 F; W10); `S ↛ M/T` (Team 2 D; W5).
- `L1^ev ⇔ L2`; `Prep(I)` with `I={x₀}` `⇔ L2`; `P ↛ R` (Team 2 A);
  `L5` strict stronger than `L5_loc` (D4).

### 6.3 Concrete toy models (unified catalogue)

All models are finite unless marked infinite; `O` is the organization predicate
and `x₀` the initial state. Uniform `μ` means declared uniform over the listed
choices; where a note's shorthand is incomplete it is flagged.

**Team 1 models W1–W12** (as fully specified in `team1.md` §4; core data
repeated for self-containment):

| Model | Specification | Team 1 verdict | Cross-reading / note |
|---|---|---|---|
| **W1** `branch_deadlock` | `s0,s1∈{0,1}`, `x₀=(0,0)`; `l:(0,0)→s0=1`, `r:(0,0)→s1=1`, `g:(1,0)→s1=1`; `O={(1,1)}`; uniform `μ` | `L2`, `T+`; not `T_a`, `FR`, `L5`, `L6`, `L7` | Under absorbing stutter, Team 2 `T2` true (`1/2>0`); shows D2/D7. Minimal path-6-like flaky formation. |
| **W2** `sudden_chance` | `S:ℕ`, `G_k:{0,1}`, `x₀` all 0; `inc:S:=S+1`; `hit_k` iff `S=k∧G_k=0` writes `G_k:=1`; `O:=∃k G_k=1`; uniform over enabled `inc`/`hit_k` | `L2`, `T_a(hit/persist)` true; `FR_WF/SF` false (`inc^ω`); `L6/L7` false; `SM_∃` can hold | `inc^ω` WF/SF-fair avoids `O`; shows infinite `T_a ⇏ FR`. `T2` true since `O` persists. |
| **W3** `fragile_success` | `s∈{0,1,2}`, `x₀=1`; `e:s=1→2`; `O={2}`; `d:s=2→0` | `L1/L2`, `T_a`, `FR_WF/SF` (hit/persist) true; `SM_∃` false (d→0 dead); `L6/L7` false | `T/FR ⇏ L5`; `L2 ⇏ L5`. |
| **W4** `repair_static` | `s∈{0,1}`, `x₀=0`; `e:0→1`; `d:1→0` (identity on 0); `O={1}` | `SM_∃/SM_F/SM_μ`, `L2`, `T_a`, `FR` true; `L6/L7` false | `L5 ⇏ L6`; `L4/T ⇏ L6`. Static one-bit repair: minimal active maintenance, no further capability. |
| **W5** `consume_pipeline` | `s0,s1∈{0,1,2}`, `x₀=(1,0)`; `e1:(1,0)→s0=2`; `e2:(2,0)→s1=1`; `O₁={(2,0)}`, `O₂={(2,1)}`; `d:s0=2→0` | `L2`, `L6` true; `SM_∃` false (`d(O₂)=(0,1)` dead); no `L7` | `L6 ⇏ L5`; `L6 ⇏ L7`. `NewCap` is activation of `e2`; borderline conduit capability (D5). |
| **W6** `one_way_unbounded` | `S:ℕ∪{dead}`, `R:ℕ`; `advance_k:S=k→k+1`; `burn_k:S=k→dead`; `cap_{k,j}:S=k→R:=j` (`j<k`); `stutter:dead→dead`; `O_k={S=k+1}`; `Cap(k+1)` outcomes `j<k+1`; uniform advance/burn | `Cum-∃`/`L7` true; `L5`, `FR`, `T_a` false; `P(unbounded)=0`; `SM_∃` false (`S=m→dead` irreparable) | `L7 ⇏ L5/FR/T`. `burn_0 stutter^ω` WF/SF-fair. Note: stated `2^{-(k+1)}` treats `μ` as uniform over advance/burn, not literally over all enabled events including `cap`; qualitative `P(unbounded)=0` survives. Team 2 `U` false (no M-sets). |
| **W7** `tick_tock` | `s∈{0,1}`, `x₀=0`; `t0:0→1`, `t1:1→0`; `O={1}` | `FR` hit/recur, `T_a` hit/recur true; persist false; `L7` false | Fair recurrence without accumulation. With `δ=∅`, Team 2 `M` vacuously true on `C={1}`, exposing missing affectedness. |
| **W8** `repair_with_bad_seed` | `s0,s1∈{0,1}`, `x₀=(0,0)`; `form:(0,0)→s0=1` (`O={(1,0)}`); `bad:(0,0)→s1=1` terminal `(0,1)`; `d:s0=1→0`; uniform `μ` | `L5` true (`form` repair); `T_a`, `FR_SF/WF` false (`bad` fair terminal trap, fail prob `1/2`); `L2` true | `L5 ⇏ T/FR` even finite. Under absorbing stutter, Team 2 `T2` true (`1/2>0`); `F` false; `M` true. |
| **W9** `summable_offer` | `C:ℕ`, `G:{0,1}`, `x₀=(0,0)`; `inc:C:=C+1` always; `h` iff `G=0` writes `G:=1`; `O={G=1}`; state-dependent kernel at `(C=n,G=0)`: `h` prob `2^{-(n+2)}`, else `inc` (at `G=1`, only `inc`) | `FR_WF/SF` (event/site) true; `FR_GF` false (`inc^ω` has no recurring state and is GF-fair); `T_a` false; `T+` true (`P(never h)=∏(1-2^{-(n+2)})≈0.577576>0`) | State-dependent (counter-indexed) kernel, time-homogeneous on `(C,G)`, finite branching and full support at every state; refutes automatic a.s. event/site fairness from finite branching + state-based full support (selection probabilities along `inc^ω` sum to `1/2`). `FR_SF ⇏ T_a` without a.s.-fair `μ`, but `inc^ω` is GF-fair, so W9 is not a GF separation (two-state non-full-support kernel in team1 F4 is). Team 2 `T2` true (`O` absorbing once hit); shows definition/measure split. |
| **W10** `repairable_two_stage` | `s0,s1∈{0,1,2,3}`, `x₀=(0,0)`; `seed:(0,0)→s0=1` (`O₁`); `advance:(1,0)→s0=2`; `build2:(2,0)→s1=1` (`O₂`); `fix_s0:(0,1)→s0=2`; `fix_s1:(1,1)→s0=2`; disturbances reset sites to 0 | `SM_∃/SM_F/SM_μ` for `O₂`, `SE(O₁,O₂)`, `L2/T/FR` true; `L7` false (finite) | `L5 ∧ L6 ⇏ L7`; missing unbounded capacity. Team 2 F (`M,S` not `U`). |
| **W11** `intermittent_offer` | `S,G∈{0,1}`, `x₀=(0,0)`; `b:S=0→1`; `c:S=1,G=0→0`; `a:S=1,G=0→G=1`; `O={G=1}`; uniform choose `a`/`c` at `S=1,G=0` | `FR_SF`/`FR_GF` hit/persist true; `FR_WF` false (`bcbc…`); `T_a` hit/persist true; `L7` false | Finite strict WF vs SF/GF separation: `FR_WF ⇒ FR_SF ⇒ FR_GF` holds, and here `T_a ⇔ FR_GF` and `FR_SF` also hold, while `FR_WF` fails. Corrected F1 holds: no bottom SCC disjoint from `O` is reachable avoiding `O` (under absorbing stutter the bottom SCC `{(1,1)}` meets `O`); the `bcbc…` history is WF-fair but not SF- or GF-fair. Thus `FR_SF ⇏ FR_WF` (not the converse). |
| **W12** `label_vs_transition` (T8) | `q,q',G`, `x₀=q`, `O={G}`; `e` enabled at `q,q'` with `q--e-->G`, `q'--e-->q'`; `r` toggles `q<->q'`; `G` absorbing stutter; full-support uniform `μ` | `T_a(hit/persist)` true; `FR_GF` true; `FR_event-SF`/`FR_site-SF` hit/persist false; `L7` false | The label-SF avoiding run `q r q' e q' r q r q' e ...` fires `e` infinitely at `q'` but never takes `(q,e,G)` from recurring `q`, so it is not Gouda transition-fair. Refutes any equivalence `T_a ⇔ FR_SF(event/site)`; `FR_SF` gives only `FR_SF ⇒ T_a`. |

**Team 2 models A–F** (as stated in `team2.md`; `⊤→c` and `K(fail)=1` are
unexplained shorthand, flagged):

| Model | Specification | Team 2 verdict | Re-evaluation under Team 1 quantifiers |
|---|---|---|---|
| **A** | `x₀→z⇒z`; `c↔d`; `δ(c/d)=⊤→c`; `O={c,d}`; preparation `I` includes `c`/`d` | `P,M`; `¬R,T,F,S,U` | Team 1: `Prep(I)` true, `L2` false, `T_a`/`FR` false, `SM_∃` false (`Reach_O=∅`), `L6/L7` false. **Direct conflict:** `M` true vs `L5` false. Shows unreachable repair set and `P↛R`. |
| **B** | `x₀→{g,z}`, `g⇒g`, `z⇒z`; `O={g}`, uniform `K`, `δ(g)=z` | `R,T`; `¬F,M` | Team 1: `L2` true; `T_a(hit)` false (`P=1/2`), `T+` true; `FR` false (`z^ω`); `SM_∃` false (`δ(g)=z` dead). **Direct conflict:** `T2` true vs `T_a` false. Shows positive recurrence ≠ a.s. typicality and `T2 ↛ F`. |
| **D** | `x₀→c→q⇒q`; `O={c}`, `O′={q}`, `δ(c)=q` | `S,R,F`; `¬M,T` | Team 1: `L2` true; `T_a(hit)` true (deterministic hit of `c`); `FR(hit)` true, `FR(persist)` false; `SM_∃` false (`Attr={x₀,c}`, `δ(c)=q` not repairable); gateway true but `NewCap` false/trivial (`q` terminal). **F1 check:** `{q}` is a bottom SCC disjoint from `O`, but it is reachable from `x₀` only through `c∈O`; there is no `O`-avoiding path to `{q}`, so corrected F1 holds and `T_a(hit)=1` (stopping at `c`). This is the exact witness that the unqualified “every reachable bottom SCC meets `O`” criterion is false (§4.1). **Conflicts:** `S` true vs canonical `L6`; `T2` false vs `T_a` true. Shows conduit-trivial `S` and `F↛T2`. |
| **F** | `x₀→c`; `c↔d`; `c→q⇒q`; `δ(c/d)=⊤→c`; `O={c,d}`, `O′={q}`, uniform `K` | `R,F,M,S`; `¬T,U` | Team 1: `L2` true; `T_a(hit)` true (`x₀→c∈O`), `T_a(persist)` false (escape to `q`); `FR(hit)` true, `FR(persist)` false; `SM_∃` depends on `δ` being total/closed on `Attr`; `L6` gateway but `q` terminal/no independent `NewCap`; `L7` false. **Conflicts:** `T2` false vs `T_a(hit)` true; `S` true vs canonical `L6` likely false. Shows `M∧S` finite but not `U`, and mode sensitivity. |
| **E** | Sketch: `s₀→f⇒f`, `s_n→s_{n+1}`; `δ(s_n)=s_{n−1}`, `s_{n−1}→s_n`; `O={s_n}`, `K(fail)=1` | `U`; `¬F,T` | **Under-specified.** Needs state index set, whether `O` is all `s_n` or a stage, `C_k` definitions, `δ` domain, and meaning of `K(fail)=1`. Intended: infinite repair ladder with fair/positive failure branch. Team 1 `L7` would additionally require a behavioural `Cap`; `U⇒M,S,R` is intended, not `U⇒L5` strong or `U⇒L7`. |

**Cross-re-evaluation summary (Team 2 A–F under Team 1 quantifiers):**

- **A:** `P`/`M` vs `R`/`L5` conflict; Team 2 `M` does not imply Team 1 `L5`
  or even `L2`.
- **B:** `T` conflict (positive `T2` true; Team 1 `T_a` false); agreement on
  `R`, `¬F`, `¬M`.
- **D:** `S` is gateway-only; Team 1 `L6` fails without `NewCap`; Team 2 `T2`
  false while Team 1 `T_a(hit)` true; agreement `¬M`, `¬U`.
- **F:** Team 2 `T2` false while Team 1 `T_a(hit)` true (mode difference);
  `M`/`S` ≈ finite repair+gateway but `U`/`L7` false; Team 2 `F` hit does not
  imply persistence.
- **E:** intended agreement `U⇒M,S,R`, failure of `F/T`; formal completion
  needed; not a substitute for fully specified W6.

### 6.4 Path-6 calibration cross-check (internal, not a discovery world)

Stage 1's path-6 calibration world (intact initial state, no disruption) has
`10/80` successful five-event words (`4/32` goal trace classes) and `160/160`
terminal six-event words (`125` failing, `35` goal; `32` trace classes, `7`
goal classes; all class sizes 5). Team 1 reads this as `L2` true and
`FR` false (125 failing terminal runs are fair; `L7` is false on the finite
calibration), with a typicality verdict depending on the declared kernel/budget
(on the fixed five/six-event enumeration, `T_a(hit)` is false). Team 2 reads
it as `R` true, `F` false, and—under fixed-budget/full-support and
absorbing-stutter padding of terminal goal states—`T2` true (positive
probability of reaching an `O`-absorbing endpoint), illustrating D2/D7. The trace-quotient numbers are
reported in the internal Lane B note
(`notes/spontaneous_organization/programs/B_scheduling_team2.md` §4.3); they
are not an independent external source. They show aggregate `1/8` hides
nonuniform class weights (`4/5`, `1/2`, `15/16` for size-4 goal classes under
word-, trace- and enabled-event laws at length 5), so a scheduler-information
theorem must specify its measure on traces, not words.

## 7. Primary-source evidence record

External sources actually inspected in this synthesis (search leads were
checked against primary pages; unverified secondary claims are marked):

1. **K. R. Apt and E.-R. Olderog**, “Proof Rules and Transformations Dealing
   with Fairness,” *Science of Computer Programming* **3** (1983), 65–100.
   Definition §2, p. 68 (PDF pp. 3–4): finite terminating (1) and failing (2)
   computation sequences are weakly and strongly fair; weak fairness: if guard
   `B_i` is almost always true then `S_i` is infinitely often chosen; strong
   fairness: if `B_i` is infinitely often true then `S_i` is infinitely often
   chosen. URL: <https://ir.cwi.nl/pub/10274/10274D.pdf>. Used for terminal-fair
   convention and WF/SF definitions.
2. **M. Z. Kwiatkowska**, *Fairness for Non-Interleaving Concurrency*, PhD
   thesis, University of Leicester, 1989. Abstract p. i (Mazurkiewicz trace
   languages, causal independence, trace equivalence); Introduction pp. 2–5
   (no global clock, no centralised scheduler, granularity and strength);
   printed pp. 14–15 (PDF pp. 24–25): the `print('a')/print('b')/print('c')`
   example shows process fairness and event fairness do not coincide; Ch. 4,
   pp. 119–130: fairness for non-interleaving concurrency and anomalies of
   naive interleaving fairness. URL:
   <https://wcl.cs.rpi.edu/pilots/library/papers/consensus/1989kwiatkowskamzphd.pdf>.
   Also published as “Event Fairness and Non-Interleaving Concurrency,”
   *Formal Aspects of Computing* **1**(3) (1989), 213–228 (bibliographic
   metadata verified; journal pages not independently read here).
3. **M. G. Gouda**, “The Theory of Weak Stabilization,” in A. K. Datta and
   T. Herman (eds.), *WSS 2001*, LNCS **2194**, Springer, 2001, pp. 114–123.
   §5, p. 120: strong fairness definition (for every transition `(p,q)`, if `p`
   occurs infinitely many times in the computation then `(p,q)` occurs
   infinitely many times); Theorem 8, pp. 120–121: finite-state weakly
   stabilizing system to `P` is stabilizing to `P` under strong fairness. URL:
   <https://www.cs.utexas.edu/~gouda/papers/conference/The%20Theory%20of%20Weak%20Stabilization.pdf>.
   Primary PDF re-checked for this correction; used for the finite sufficient
   condition, the run-level transition-level GF definition and the separation
   from event/site SF.
4. **S. Dubois and S. Tixeuil**, “A Taxonomy of Daemons in Self-stabilization,”
   arXiv:1110.0334 [cs.DC], 3 October 2011. Definitions 3–5, pp. 5–6: weak
   fairness (continuously enabled process eventually scheduled), strong
   fairness (infinitely often enabled process eventually scheduled), Gouda
   fairness (Definition 5, p. 6: every transition from a configuration
   occurring infinitely often eventually scheduled). Proposition 2, pp. 6–7:
   `GF ⊊ SF ⊊ WF ⊊ D`. URL:
   <https://arxiv.org/abs/1110.0334>, <https://arxiv.org/pdf/1110.0334>.
   Primary PDF re-checked for this correction; used for fairness hierarchy
   strictness. Their fairness is process/vertex granular, so their `SF` must
   not be conflated with event/site granularity or with transition-level GF.
5. **S. Hart, M. Sharir and A. Pnueli**, “Termination of Probabilistic
   Concurrent Programs,” *ACM Transactions on Programming Languages and
   Systems* **5**(3) (July 1983), 356–380. p. 360: strictly fair schedule (all
   execution paths fair) and fair schedule (`μ^σ`-almost every path fair).
   p. 361: with initial state `i₀` and goal `X` (`i₀∉X`), `I` is defined as
   the set of all states reachable with positive probability from `i₀`
   **before a state in `X` is reached** (`i₀∈I`, `I∩X=∅`); Theorem 2.1 states
   that, for finite `I`, `h_{i₀,X}=1` iff `I` does not contain any
   `K`-ergodic set (with equivalent conditions (2)–(4) stated there). Theorem
   2.2 (zero-one law), p. 362; remark p. 362: convergence depends only on
   transition topology, not positive probability values. URL:
   <https://math.huji.ac.il/hart/papers/term-pr.pdf>. Used for finite
   fair-schedule convergence and a.s.-fairness prior art; the avoid-`X`
   definition of `I` is the primary-source form of the avoid-`O` reachability
   qualifier in §4.1; no transfer to infinite state spaces claimed.
6. **A. M. Adams, H. Zenil, P. C. W. Davies and S. I. Walker**, “Formal
   Definitions of Unbounded Evolution and Innovation Reveal Universal
   Mechanisms for Open-Ended Evolution in Dynamical Systems,” *Scientific
   Reports* **7** (2017), Article 997, doi:10.1038/s41598-017-00810-8.
   Definitions 1–2 and discussion: finite closed systems have a Poincaré
   recurrence ceiling; unbounded evolution/innovation defined relative to
   counterfactual isolated systems; open boundaries/external coupling needed
   for unboundedness in finite systems. URL:
   <https://www.nature.com/articles/s41598-017-00810-8>. Used for the
   finite-ceiling caveat and growing-family comparison; not for an OEE claim in
   this program.
7. **W. Banzhaf, B. Baumgaertner, G. Beslon, R. Doursat, J. A. Foster,
   B. McMullin, V. V. de Melo, T. Miconi, L. Spector, S. Stepney and R. White**,
   “Defining and simulating open-ended novelty: requirements, guidelines, and
   challenges,” *Theory in Biosciences* **135** (2016), 131–161,
   doi:10.1007/s12064-016-0229-7. pp. 133–134: “Absence of time limit within a
   small set of possible outcomes … is the hallmark of attractor dynamics …
   it has nevertheless reached an end state”; Taylor's criterion requires an
   indefinite variety of phenotypes rather than cycling through a finite set.
   URL: <https://www.cs.mun.ca/~banzhaf/papers/OEE_2016.pdf>. Used to motivate
   non-count, non-cycle L7; no stronger claim imported.
8. **H. R. Maturana**, “The Organization of the Living: A Theory of the Living
   Organization,” *International Journal of Human-Computer Studies* **51**(2)
   (1999), 149–168, Article No. ijhc.1974.0304. pp. 151–154: organization as
   relations defining a unity vs. structure as actual components/relations;
   a composite unity remains the same while organization is invariant and
   structure changes; different structures can realize the same organization.
   URL:
   <https://biologyofcognition.wordpress.com/wp-content/uploads/2008/06/maturana1975organizationlivingtheorylivingorganization.pdf>.
   Used for the organization/structure distinction only; no autopoiesis
   theorem imported into the hierarchy.
9. **C. Baier and J.-P. Katoen**, *Principles of Model Checking*, MIT Press,
   2008, §10.6.5 “Fairness,” p. 883 ff. TOC/page location and neighbouring
   finite-MDP fairness treatment verified via search; exact Theorem 10.133 was
   **not** independently read in this session, so no theorem number is claimed.
   Used only as neighbouring prior art for finite fairness/end-component
   theory; Team 1's F1/F2 were proved directly in its note.
10. **Internal program records**: `hierarchy/team1.md`, `hierarchy/team2.md`,
    `orientation.md`, `protocol.md`, `SPONTANEOUS_ORGANIZATION_PROGRAM.md`,
    `DIRECTION.md`; and `programs/B_scheduling_team2.md` §4.3 for the internal
    path-6 trace-quotient recomputation. These are not external literature.

**Established vs. new.** Established external results are the weak/strong
fairness definitions and terminal-fair convention (Apt–Olderog), trace/
non-interleaving fairness and process-vs-event granularity (Kwiatkowska),
finite-state strongly-fair stabilization (Gouda), the daemon fairness
hierarchy (Dubois–Tixeuil), finite-state probabilistic fair-schedule
characterization/zero-one law (Hart–Sharir–Pnueli), finite Poincaré ceiling
and unbounded/innovation definitions (Adams et al.), open-ended attractor
caution (Banzhaf et al.), and organization-vs-structure (Maturana). Team 1's
explicit LES hierarchy, F1–F4, W1–W12, Team 2's independent A–F formulation
and U/M definitions, and this note's cross-formulation conflicts, bridge
conditions and canonical provisional map are contributions of the program
notes, not claims of priority over the external literature. No novelty claim
is made for the standard fairness theorems.

## 8. Residual risks and next targets

- **Under-specified models:** Team 2 `A/F` (`⊤→c`) and `E` (`O={s_n}`,
  `K(fail)=1`, `C_k`, `ρ`) must be completed before formalization or comparison
  with W6. Team 1 W6's `2^{-(k+1)}` uses a declared restricted measure over
  advance/burn; the qualitative `P(unbounded)=0` survives literal
  uniform-over-enabled-events but the exact number must be corrected or
  relabelled.
- **Definition choices needing sign-off:** whether canonical `L3` is a.s.
  (Team 1) or positive recurrence (Team 2), whether canonical `L5` requires
  affectedness/reachability, and whether `L7` includes repair closure or
  remains separate. This note recommends Team 1's stronger L3/L5 plus explicit
  separate records for Team 2's weaker notions, and two named L7 variants.
- **Behavioural `Cap` and `ρ`:** both seventh-level definitions still need a
  representation-invariant, observable capability/depth order; `R:=j` and
  nested pairs are stand-ins. Without this, count-based proxies can re-enter
  through the back door.
- **Lumping/representation invariance:** only bijective relabel/trace-quotient
  transport is available; general coarse-graining, event-vs-site kernels and
  observer changes remain open and must be tested sensitivity-wise.
- **Scheduler information:** Lane B supplies conditional KL/selection bounds
  (B Team 2 Lemma 3.3 and Remark 3.4): `D_KL(P_sigma||P) ≥ I_sel(Γ;P)` when
  `P_sigma(Γ)=1`, and the general binary-event bound `d_2(p||P(Γ))` when
  `P_sigma(Γ)=p`; the bound/minimum is not equivalent to baseline a.s. success
  (the `p=1/2`, 1-bit non-a.s. example). Path-6 shows aggregate probabilities
  can hide class weights; the law on traces and rarity/selection cost still
  must be declared.
- **Disturbance fairness:** infinite adversarial disturbance streams and
  repair-scheduler fairness are not fixed; `SM_F`/`SM_μ` are only partial
  answers.
- **Finite/infinite proof obligations:** finite F1/F2 and W1–W12 finite
  instances are Lean-ready; W2/W6/W9 and Team 2 E need a measure-theoretic
  layer; Gouda/Hart–Sharir–Pnueli are prior art, not substitutes for proving
  the exact program statements.
- **Corrections applied in this sync:** Team 1 F1–F4 are now stated for
  **run-level Gouda transition fairness GF**; event/site SF yields only
  `FR_SF ⇒ T` (W12/T8); no transfer to every-linearization trace fairness is
  claimed, and T7's finite words only show different intermediate states (both
  periodic repetitions are Gouda-unfair; infinite-run trace transfer remains
  open). W9 is recorded as a state-dependent finite-branching full-support
  kernel refuting the automatic a.s. event/site-fairness claim; finite state or
  a uniform positive selection lower bound suffices. In Lane B, the KL lower
  bound is separated from conditions
  equivalent to `P(success)=1`: it is conditional on `P_sigma(Γ)=1` (or the
  general binary-event bound `d_2(p||q)` for arbitrary success probability),
  with exact `P(Γ)=1/2`, success `1/2`, cost `1 bit` non-a.s. counterexample in
  B Team 2 Remark 3.4.
- **Spontaneous organization not yet shown:** all models here are
  separators/calibration, many hand-designed with privileged `O`; no claim of
  homogeneous spontaneous formation is made. Discovery worlds must satisfy
  protocol §3 (homogeneity, symmetry accounting, no encoded target, supplied
  vs. generated connectivity).
- **Physical lifts remain unclaimed.** No quantum, relativistic or
  gravitational interpretation is supported by this hierarchy note.
