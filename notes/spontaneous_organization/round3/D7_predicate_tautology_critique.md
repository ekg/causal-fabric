# D7 — Success predicates, tautology-free necessity, and ablation/intervention/replacement readings

*Round 3, Program D (D7). Additive note; no other files edited. Governing
vision: [`DIRECTION.md`](../../../DIRECTION.md) (read in full together with
`AGENTS.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`,
`manuscript_necessary_fabric.md`, `notes/spontaneous_organization/round2/orientation.md`,
`notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md`, and
`notes/spontaneous_organization/round3/orientation.md`). Exact scripts:
`experiments/spontaneous_organization/round3/d_necessity/d7_core.py`,
`d7_study.py`, `test_d7.py`. All computations are exact finite enumerations,
BFS/Dijkstra, and exhaustive finite word checks. No clock, probability,
scheduler, metric, lattice, asymptotics, physical, quantum, gravitational,
agency, or evolutionary-selection claim is made; no priority claim is made.*

## Report (≤200 words)

A success predicate can encode necessity by reading candidate coordinates,
conjoining or naming the candidate, requiring an exact state or fixed size,
being vacuous, importing supplied initial data, correlating under a selected
schedule, or fixing a budget/representation. Exact audits separate definitional
entailment from dynamical necessity. Nine tautology-free criteria are given:
readout measurability, candidate independence, non-vacuity, non-installation,
label invariance, indexed task/budget, explicit removal semantics, matched
controls, and identifiability/class scope. Sixteen tasks over fourteen binary
local-event worlds expose fake cores: inert passengers, redundant pairs with
empty intersection, budget flips, reaction-dead or universal goals, and
label-dependent predicates.

Five removal readings are compared. For readout-measurable goals under
existential reachability, transient reset is never more destructive than hard
do-clamping, which is never more destructive than incident ablation:
`c_reset ≤ c_do0 ≤ c_inc`, checked on 5,336 finite world/start pairs. Strict
witnesses exist for each step. Under adversarial safety the order reverses:
ablation deletes a harmful absence-guarded event that `do(0)` retains.
Replacement is unordered: a matched-boundary two-site module rescues a
single-site function, while passively trace-equivalent modules can differ in
fault tolerance. Necessity claims must state predicate audit, task index, and
removal reading.

---

## 0. Orientation record (AGENTS.md)

1. **Conceptual question from `DIRECTION.md`.** When does a generated structure
   *have to* be present in the causal realization of sustained behavior, rather
   than being written into the success predicate, the initial condition, the
   observed schedule, or the chosen representation? This is the operational
   counterpart of `DIRECTION.md`'s requirement to separate observable
   behavior/interventions, causal realization, and representation, and to
   quantify over an explicit class of admissible realizations.
2. **Alternative explanations, competing formulations, assumptions.** Apparent
   necessity can be (i) definitional in `O`; (ii) vacuous because `O` is
   universal or the target region is reaction-dead; (iii) supplied by the
   initial state or a privileged installer; (iv) a correlation on one schedule
   or one budget; (v) an artifact of *which* removal semantics is used
   (incident ablation deletes read-side mechanisms; write ablation leaves a
   frozen value; hard clamping preserves read-side mechanisms; transient reset
   allows regrowth; replacement swaps mechanism); or (vi) a representation or
   label artifact. The scripts assume finite binary deterministic one-site-write
   worlds with nonnegative integer costs and declared readout/interface. These
   are explicit specializations, not general ontology.
3. **What counts as advance, boundary result, failure.** Advance: a machine
   check for predicate tautology/vacuity; exact separation of definitional
   entailment from reachable-only dynamical entailment; an existential ordering
   lemma across reset, clamp and incident ablation with strictness witnesses;
   an exact reversal under adversarial safety; and exact replacement
   rescue/fragility witnesses. Boundary: exact fake cores and the conditions
   under which the ordering lemma fails (non-readout-measurable `O`, safety
   success, replacement). Failure would be treating a predicate entailment,
   schedule correlation, single-route ablation, or one chosen replacement as
   intrinsic necessity.
4. **Avoiding count/checklist progress.** World counts, task counts, test
   counts and the exhaustive monotonicity scaffold are validation, not
   scientific progress. The load-bearing contributions are the audit
   distinctions, the reading-order lemma and its failure modes, and the exact
   counterexamples that delimit them.
5. **Unresolved and redirection.** Finite binary deterministic scope; no
   stochastic, continuous, unbounded-history or class-level universal claim
   beyond the explicit lemma. The criteria are necessary hygiene, not a
   decision procedure for choosing the right operational task. Replacement
   classes remain declared rather than canonical. Findings redirect Program D
   toward reporting reading tuples and predicate ladders by default, and toward
   class-level theorems that survive all declared removal readings.

---

## 1. Predicate encoding: where necessity can be written in

Let a finite local-event world be `W = (Σ, E, δ, c)` with state space `S`,
partial deterministic events `e` (a conjunction of guards and one-site write),
nonnegative costs, declared readout `R ⊆ Σ`, task predicate `O: S → {0,1}`,
candidate structure `N` with support `K = supp(N) ⊆ Σ`, disturbance family `D`,
and budget/horizon. A claim "`N` is necessary for `O`" is **definitional** if
`O ⇒ N` holds over the full declared state space or `O` reads `N`'s
coordinates: then the implication needs no transition rule and no admissible
realization class. It is **vacuously true** if `O` is universal or the target
region is reaction-dead. Only when `O` is readout-measurable, does not entail
`N` on the full state space, is falsifiable/non-vacuous, and `N` is generated
from a declared non-`N` start does `O ⇒ N` on reachable states become evidence
of *dynamical* necessity. This is the central distinction; it is why the
scripts compute both `O_implies_N_full_space` and `reachable_O_entails_N`.

A success predicate can encode necessity through at least these channels:

1. **Coordinate reading / coextensionality.** `O` is `N` or reads a site in
   `supp(N)`. Example: `definitional_core`, `O = (c=1)`, `N = (c=1)`,
   `R = (c)`. Exact audit: `candidate_support_overlaps_readout`,
   `predicate_entails_candidate_on_full_state_space`,
   `predicate_coextensive_with_candidate`.
2. **Conjunctive incorporation.** `O = N ∧ Q`; `O` is not coextensive with `N`
   but logically entails it. Exact witness: `repair_conj_y1`,
   `O = (t=1 ∧ y1=1)` with readout `R=(t)`. Audit fails on
   `predicate_not_readout_measurable` and full-space entailment.
3. **Exact-state, named-structure, or fixed-size predicates.** `O` demands the
   exact intact state, a named site/shape, or the intact count. This makes any
   component of that state definitionally required, or makes a route necessary
   only relative to an unnaturally narrow predicate. `repair_exact_state`
   (`O = state == (1,1,1)`) fails the audit. In-repo D1 already showed the
   weaker version exactly: on `cycle3`, an edge removal preserves closed
   self-maintenance and an existential `cycle_core` is recovered at size 4 in
   3 events, while fixed-size `cycle_core` and exact restoration fail by
   predicate (`D1_README.md` §3–4). No new reproduction of the 11,664-state
   world is needed here.
4. **Vacuity / reaction-dead satisfaction.** `O` is universally true or holds
   on an empty/reaction-dead organization. Exact witness `vacuous_predicate`:
   `O ≡ true`, no events; audit fails on
   `predicate_vacuous_on_full_state_space` and
   `reaction_dead_in_target_region`. D4's `X3` already reproduces Dittrich &
   Speroni di Fenizio's six-of-eight subsets, including `∅` and singletons
   (Dittrich & Speroni di Fenizio 2007, Definitions 3, 10, 13 and Example 15,
   pp. 6, 8, 11).
5. **Initial-condition / installer encoding.** `N` is already true at the raw
   start or is produced by an unguarded "install" event. Then generation
   necessity is imported rather than generated. The audit records
   `raw_initial_N`, `trivial_N_installer`, `supplied_candidate_at_task_start`,
   and `spontaneous_generation_eligible`; maintenance worlds with supplied
   intact organizations are labelled `claim_scope="maintenance"` and are not
   counted as generation evidence.
6. **Schedule-selected correlation.** `N` occurs on a chosen or saturating
   observed history but is causally inert. Exact witness `decoy_passenger`:
   chosen schedule `[build_n, emit_p, produce_o, make_d]` ends at `O=1,D=1`;
   the shorter schedule `[build_n, emit_p, produce_o]` also ends at `O=1` with
   `D=0`. Every removal reading has `necessary=False` for `D`.
7. **Budget, readout, partition, or representation choice.** A role can be
   necessary at budget `B` and redundant at `B+1` (exact `repair_y1_b1` vs
   `repair_y1_b2`); a coarse readout can hide the alternative realization; a
   label-named predicate can distinguish symmetric sites. `named_predicate`
   demonstrates a label-dependent predicate (`label_swap_invariant=False`).
   Eberhardt & Lee's noncommuting abstraction/marginalization example is the
   external cautionary case for partition artifacts (Eberhardt & Lee 2022,
   §4, Eq. (16) and TPM (17), p. 10).

The distinction between definitional, schedule-correlated, supplied, and
dynamically entailed `N` is the same distinction measurement theory makes
between using a criterion as the definition of a construct versus testing it
in a nomological network: Cronbach and Meehl require that a construct "occur
in a nomological net, at least some of whose laws involve observables"
(Cronbach & Meehl 1955, §"The Nomological Net"; see also pp. 282–283 on
construct validity not being a single operational definition). Here the
independent network is the declared task behavior under disturbances and
interventions, not the candidate's own coordinates.

---

## 2. Tautology-free operational criteria

The exact audit is in `d7_core.audit_task`. The following criteria are the
operational discipline; C1–C5 are machine-checked per task, while C6–C9 are
reporting obligations checked in the study output. A claim violating any of
C1–C5 is marked `predicate_tautology_free=False`; a claim that does not itself
carry C6–C9 is incomplete, not thereby false.

| criterion | requirement | exact audit / evidence |
|---|---|---|
| **C1 Readout separation** | `O` factors through declared readout `R`; `supp(N) ∩ R = ∅`. | `readout_measurable` by exhaustive readout-fiber check; `candidate_internal`. |
| **C2 Candidate independence** | `O` does not entail or equal `N` on the full declared state space. Reachable-only entailment is reported separately as dynamical, not definitional. | `O_implies_N_full_space`, `O_coextensive_N_full_space`, `reachable_O_entails_N`. Reject full-space entailment (`repair_conj_y1`, `repair_exact_state`, `definitional_core`). |
| **C3 Non-vacuity** | `O` nonconstant; target reachable from a non-target scripted start; do-nothing fails under a declared disturbance (or an adversarial violation exists); at least one event enabled in reachable `O` states. | `O_universal`, `O_empty`, `do_nothing_fails`, `min_enabled_events_in_reachable_O`, `reaction_dead_in_reachable_O`. Reject `vacuous_predicate`. |
| **C4 Non-installation / scope** | For generation claims: `N` false and `O` false at raw start; `N` reachable by guarded one-site-write rules; no unguarded installer. Maintenance claims with supplied `N` are labelled and cannot support spontaneous-generation conclusions. | `raw_initial_N`, `raw_initial_O`, `N_reachable_from_raw`, `trivial_N_installer`, `generation_flags`, `spontaneous_generation_eligible`. |
| **C5 Label / symmetry invariance** | Declared internal relabelings preserving readout leave `O` invariant. Named coordinates/shapes are permitted only as explicitly declared operational choices and then reported as predicate artifacts. | `label_swap_invariant` and witness; reject `named_predicate`. |
| **C6 Index and sensitivity** | Claim carries `(O, D, I, B, σ, start, class)`; evaluate `B` and `B+1`; report a predicate ladder (weak operational capacity vs conjunctive/exact/named/stronger `O`). Flips are reported, not averaged. | `repair_y1_b1`/`_b2`; `repair_conj_y1`, `repair_exact_state`; exact-state ladder below. |
| **C7 Explicit removal reading** | Declare whether "remove `N`" means incident ablation, write ablation, hard `do(K=v)`, transient reset, or replacement in a named class; state whether candidate values are frozen or erased; compute each reading on matched rules/costs/readout and compare. | `reach_reading_verdicts`, `safety_reading_verdicts`; ordering lemma and its failure modes (Section 3). |
| **C8 Matched controls and duality** | Report both minimal supports `M` and minimal vital cuts `V_min`; no member of `M` is called "the core" unless `∩M ≠ ∅`; include inert-passenger, redundant-pair, and replacement/interface controls. | `minimal_supports_and_cuts`; `decoy_passenger`; `repair` B1/B2: `M` and `V_min` are exact dual hypergraphs. |
| **C9 Identifiability and class scope** | Either exhibit an intervention/readout separating worlds with opposite verdicts, or label the claim model-relative. Class-level `N3` claims quantify over a declared class `𝒞` and search for profile-realizing `N`-free counterexamples; one-world results are labelled `N2`. | `W_good`/`W_bad` passive-equivalence witness; `W_single_module`/`W_double_module` replacement class; all script claims are world-level/finite. |

**Definitional vs dynamical, exactly.** In `core_generation`, `O` is
`o=1`, `R=(o)`, `N` is `n=1`, and `O_implies_N_full_space=False` because state
`(res=1,n=0,p=1,o=1)` satisfies `O` without `N`. Yet
`reachable_O_entails_N=True`: no reachable history from `(1,0,0,0)` produces
`o=1` without first producing `n=1`. That is a genuine finite dynamical
necessity claim, not a truth-table artifact. The audit also confirms
`spontaneous_generation_eligible=True` (raw `N=0`, raw `O=0`, target and
candidate reachable by guarded local events, no trivial installer).

**Non-vacuity is relational, not just logical.** The `W_safety` incident
ablation is "safe" only because `corrupt` and `hold_n` are removed; the
surviving `tick`/`untick` cycle makes the safe region non-dead, so the
negative verdict is not merely a dead-world artifact. Conversely,
`vacuous_predicate` has no enabled events and universal `O`, and is rejected.
Non-vacuity must therefore be checked *after* each removal reading, not only
on the intact world.

---

## 3. Ablation vs intervention vs replacement readings

The task explicitly asks to compare ablation, intervention, and replacement.
These are not synonyms. In a finite local-event world with candidate support
`K`:

- **Incident ablation** `W^{-K}_{inc}` forbids every event whose guard set or
  write site intersects `K` (structural deletion from the interaction graph).
  Candidate coordinates retain their current values, but cannot be read or
  written.
- **Write ablation** `W^{-K}_{write}` forbids only events writing `K`; events
  reading `K` remain. This is what a naive "delete production" implementation
  does; it does not remove the candidate's presence or its read-side effects.
- **Hard do-clamp** `W^{do(K=v)}` keeps all events, sets `K` to constant `v`,
  and overrides writes to `K` (the local-event analogue of replacing the
  structural equations for `K` by constants while keeping equations that read
  `K`). `do(K=0)` is a knockout of state, not a deletion of read-side
  mechanisms.
- **Transient reset** `W^{reset(K=v)}` sets `K` to `v` once and then runs the
  original rules. It permits regrowth and recovery.
- **Replacement** `W^{K/M}` substitutes a declared module `M` for `K`,
  preserving a declared boundary interface (possibly matched in cost and
  fault/disturbance profile). Replacement is a map on mechanisms, not a
  restriction of the event set, so it has no monotone order relative to the
  other readings.

These are the local-event counterparts of distinctions already present in
causal-model and network-perturbation practice. Halpern & Pearl define a
submodel by replacing the equation for intervened variables and leaving the
others; their actual-cause definition is explicitly model-relative, and a
change of variables or allowable settings can turn a non-cause into a cause
(Halpern & Pearl 2005, §2 and Definition 3.1, printed p. 9; Example 5.4,
pp. 26–27). Klamt & Gilles define a cut set by *removal* of reactions and
explicitly warn that their structural verdict is "from a purely structural
point of view" because unknown regulatory circuits or capacity constraints may
make an MCS non-minimal (Klamt & Gilles 2004, pp. 227–228, Remark 1). In
neurobiology, Otchy et al. report that transient inactivation of motor cortex
and Nif severely degrades learned skills that recover spontaneously after
permanent lesions; acute Nif silencing affects downstream HVC activity, and
the off-target effects resolve within days of lesions (Otchy et al. 2015,
abstract and Fig. 2 caption). Thus "lesion", "acute inactivation", "state
knockout", and "replacement" are empirically non-equivalent; the finite
witnesses below isolate the corresponding logical differences without making
a biological claim.

### 3.1 Lemma (existential reading order)

Let `W` be a finite deterministic local-event world, `O` readout-measurable on
`R`, `K = supp(N) ⊆ Σ \ R`, and `s` a start state. For a word `w`, let
`δ_σ(s,w)` be its result in variant `σ`, and let `c_σ(s)` be the minimum cost
of a legal word from the variant's start to an `O`-state (`∞` if none). Then
under existential reachability,

```
c_reset(v)(s_{K←v})  ≤  c_do(v)(s_{K←v})  ≤  c_inc(s),
```

and also `c_write(s) ≤ c_inc(s)`.

*Proof.*
1. `c_do(v) ≤ c_inc`: every event in an incident-ablation word avoids all
   guards and writes on `K`. In `W^{do(K=v)}`, those events see the same
   outside-`K` guards and produce the same outside-`K` trajectory; the only
   difference is the constant value of `K`, which they never read or write.
   Since `O` depends only on `R ⊆ Σ\K`, the same word reaches `O`; and
   because words avoiding `K` never inspect `K`, `c_inc(s) = c_inc(s_{K←v})`.
2. `c_reset(v) ≤ c_do(v)`: take an optimal `W^{do(K=v)}` word. Delete any
   events writing `K`; in the clamp world they are no-ops with nonnegative
   cost, so deletion leaves the final state and does not increase cost. The
   remaining word never writes `K`, and all its guards reading `K` see `v` in
   both variants. Starting from `s_{K←v}`, the transient-reset world therefore
   keeps `K=v` throughout that word and follows the same outside-`K`
   trajectory to `O`.
3. `c_write(s) ≤ c_inc(s)`: every incident word avoids all events touching
   `K`, hence also avoids all events writing `K`; it is legal in the
   write-ablation world with the same outside-`K` trajectory. ∎

Consequences for necessity verdicts (`Nec_σ := intact succeeds within budget
B and variant σ does not`):

```
Nec_reset(v)  ⇒  Nec_do(v)  ⇒  Nec_inc,
```

and `Nec_write ⇒ Nec_inc`. The reverse implications fail; in fact, the
strictness witnesses are tiny and exact:

| witness | task/budget | intact | incident ablation | `do(K=0)` | transient reset | verdict pattern |
|---|---|---:|---:|---:|---:|---|
| `W_core` | generation, `B=3` | 3 | ∞ | ∞ | 3 | ablation/do necessary; reset not (identity on `N`-free start) |
| `W_backup` | maintenance, `B=1` | 1 | ∞ | 1 (`backup`) | 1 | ablation necessary; do/reset not |
| `W_regen` | maintenance, `B=2` | 1 | ∞ | ∞ | 2 | ablation & do necessary; reset not |
| `W_regen` | maintenance, `B=1` | 1 | ∞ | ∞ | 2 | all three necessary (reset budget-flips) |
| `W_safety` | safety, `H=2` | safe | safe | unsafe (`corrupt`) | unsafe (`corrupt`) | ablation not necessary; do/reset necessary |

In the `W_safety` row entries are adversarial-safety outcomes, not costs.
In `W_backup`, the intact state is `(res=1,n=1,p=1,o=1)` and the disturbance
sets `o=0`. Incident ablation of `n` removes `primary`, `backup`, `emit_p`,
`build_n`, and `tick`; no event writes `o`, so restoration is impossible.
But `do(n=0)` leaves `backup = (n=0 ∧ p=1 ∧ o=0 → o=1)` enabled and restores
`O` in one event, because the residual `p=1` is read. Hard intervention thus
reveals that the candidate's *presence* was not necessary for one-step repair;
incident ablation overstated necessity by deleting both an event and the
absence-conditioned fallback that reads the candidate's value. Write ablation
is even weaker: it leaves `n=1` frozen and `primary` enabled, so cost is 1.
This is a concrete instance of the general non-equivalence of deleting a
node/mechanism from a graph versus intervening on its state.

In `W_regen`, `produce_o` requires `n=1 ∧ p=1`; after `o` is damaged,
`do(n=0)` blocks regrowth and restoration (`∞`), whereas a transient reset
`n:=0` permits `regrow_n` from residual `p=1` and then `produce_o` at cost 2.
At `B=1` reset also fails (`2>1`), so the verdict flips with budget. The
difference is exactly whether the candidate can be regenerated, i.e. whether
"removal" is permanent or one-shot.

### 3.2 Safety reversal

The existential ordering has a real boundary: under bounded-horizon
*adversarial* safety (all enabled words of length `≤ H` preserve `O`),
incident ablation can be *less* destructive than hard clamping. In `W_safety`:

- sites `(n,o,tick)`, start `(1,1,0)`, `O=(o=1)`;
- events `corrupt` requires `(n=0,o=1)` and writes `o=0`; `tick`/`untick` toggle
  `tick`; `hold_n` writes `n=1`; `build_n` requires `(o=1,n=0)` and writes `n=1`.

Intact `n=1` disables `corrupt`; `tick`/`untick` cycle forever, so the horizon-2
safety check passes. Incident ablation of `n` removes `corrupt`, `hold_n`,
`build_n`; `tick`/`untick` still cycle (so this is not a reaction-dead safe
region). The ablated world is safe, so ablation reports `necessary=False`. Hard
`do(n=0)` starts at `(0,1,0)`, where `corrupt` is enabled; the word `["corrupt"]`
breaks `O`, so `do` reports `necessary=True`. Transient reset `n:=0` also
exposes `corrupt` at step 1, so it too reports necessary. Here the extra events
retained by intervention include both the inhibitory read and the harmful
absence-triggered event; incident ablation removed the harm along with the
guard. Under existential reachability that harm is avoidable and the order
lemma holds; under safety it is not.

This is not a pathology of the toy only. It is the logical core of the
lesion/silencing divergence: a chronic lesion can remove a circuit and its
downstream compensatory or maladaptive responses, while acute silencing can
unmask an off-target absence signal; a structural network cut can remove the
failure mode as well as the function. Any claim that `N` is "necessary for
persistence" must therefore say whether persistence is existential recovery or
adversarial safety.

### 3.3 Replacement is not ordered

Replacement changes the event set rather than restricting it, so neither
direction of the lemma survives.

1. **Replacement rescue (multiple realizability).** In `W_single_module`,
   a single internal site `n` (built from raw resource `res` at cost 2) enables
   `publish` (cost 1), which raises the module-boundary signal `sig`; `produce`
   (cost 1) then raises `o`. Minimum costs: `sig` at 3, `O` at 4. Incident
   ablation and `do(n=0)` make `O` unreachable (`∞`), so both report
   `necessary=True`. In `W_double_module`, two internal sites `m1,m2` with
   events `c1,c2,publish2` raise `sig` at the same minimum cost 3, and
   `produce` raises `o` at cost 4. The declared boundary `sig` has the same
   reachable Boolean profile and matched minimum cost; `O` is restored within
   `B=4`. Thus the specific single-site `n` is not necessary across this
   declared replacement class, although the module function (raising `sig`) is.
   This is a finite local-event analogue of Varela, Maturana & Uribe's remark
   that "the same organization may be realized in different systems with
   different kinds of components as long as these components have the
   properties which realize the required relations" (Varela et al. 1974, §2,
   PDF p. 2); it does not identify organization with autopoiesis.
2. **Replacement fragility (interface equivalence is insufficient).** In
   `W_good`, the module has two sites `n1,n2`; `repair_o` requires both,
   `renew1`/`renew2` repair a single lost unit, and `damage_o` clears `o`.
   Under the declared disturbance "one module unit plus output"
   (`n1=0,o=0`), restoration takes 2 events (`renew1`, `repair_o`). In `W_bad`,
   a single-site module `m` has the same public interface on
   `{damage_o, repair_o}` with readout `o`; the exhaustive check over all 31
   words of horizon 4 finds identical public traces. Yet under the mapped
   disturbance `(m=0,o=0)`, `m` cannot be renewed and `O` is unreachable
   (`∞`). A structurally isomorphic two-site copy `W_copy` repairs in 2 events.
   So two replacements can be *passively* trace-equivalent to the original on
   all declared healthy-interface actions while having opposite verdicts after
   a declared disturbance. Replacement adequacy must therefore include the
   disturbance/failure profile (the analogue of D4's I4 and of Beckers &
   Halpern's warning that exact transformations can be hidden by a convenient
   distribution; Beckers & Halpern 2019, Example 3.4 and Definition 3.5,
   author PDF p. 4). No replacement-free notion of "the necessary
   realization" follows from passive behavior alone.

### 3.4 Exact-state interaction with the readings

A predicate that reads the candidate can invert the existential ordering,
which is why C1–C2 matter. In `repair_exact_state` (`O = state == (1,1,1)`),
the damaged start is `(1,1,0)`, candidate `y1`, `B=2`. Incident ablation of
`y1` removes `rep1`/`hold1` but leaves `y1` frozen at 1; `rep2` restores
`t=1`, reaching the exact state at cost 2, so incident ablation reports
`necessary=False`. Hard `do(y1=0)` erases the value; no event writes `y1` back,
so the exact state is unreachable and `do` reports `necessary=True`. The
ordering lemma's hypothesis fails because `O` is not readout-measurable on
`R=(t)` (it reads hidden `y1`). This is a clean exact demonstration that a
predicate-encoded candidate makes "ablation" and "intervention" disagree in
the opposite direction from `W_backup`; predicate audit must precede reading
comparison.

---

## 4. Counterexample and fake-core taxonomy

The exact witnesses below are implemented in `d7_study.py`; the audit flags and
verdicts are reproduced by `test_d7.py`. Codes extend D4's F1–F9 with the
reading artifacts; no claim is made that the labels are exhaustive.

| code | fake-core pattern | exact script witness | exact outcome |
|---|---|---|---|
| **F1** | Coextensive / readout-encoded `O` | `definitional_core` | `predicate_tautology_free=False`; violations include `candidate_support_overlaps_readout`, full-space entailment, coextensionality. |
| **F2** | Conjunctive incorporation `O = N ∧ Q` | `repair_conj_y1` | full-space `O⇒N`; audit fails readout measurability and entailment. |
| **F3** | Exact-state / named-structure predicate | `repair_exact_state`; `named_predicate` | exact-state fails audit and flips ablation/do verdicts; named predicate fails label-swap invariance. |
| **F4** | Inert passenger / schedule correlation | `decoy_passenger` | chosen schedule ends `O=1,D=1`; short schedule ends `O=1,D=0`; all readings for `D` are `necessary=False`. |
| **F5** | Redundant pair with fake singleton "core" | `W_repair`, `B=2` | `M={{y1},{y2}}`, `V_min={{y1,y2}}`, `∩M=∅`; no singleton cut; calling `y1` or `y2` the core is unsupported. |
| **F6** | Budget-relative necessity | `repair_y1_b1` vs `_b2` | `y1` incident-ablation necessary at `B=1` (cost 2), not at `B=2`; `M` changes from `{{y1}}` to `{{y1},{y2}}`. |
| **F7** | Supplied precondition / maintenance masquerading as generation | `repair`, `backup`, `regen`, `safety`, `good` maintenance tasks | `raw_initial_N=True` or `supplied_candidate_at_task_start=True`; `spontaneous_generation_eligible=False` (maintenance-scoped). |
| **F8** | Vacuous / reaction-dead target | `vacuous_predicate` | `O` universal, zero enabled events; audit fails vacuity and reaction-dead. |
| **F9** | Label-dependent named coordinate | `named_predicate` | swap `a↔b` changes `O`; `label_swap_invariant=False`, violations include `predicate_label_dependent`. |
| **F10** | Incident ablation deletes read-side fallback | `backup_maintenance`, `B=1` | incident `∞` (`necessary=True`), `do(n=0)` cost 1 via `backup` (`False`), write ablation cost 1 (`False`), reset cost 1 (`False`). |
| **F11** | Incident ablation deletes harmful absence-guard event | `safety_inhibitor`, `H=2` | incident safe (`necessity=False`), `do(n=0)` unsafe on `["corrupt"]` (`True`), reset unsafe (`True`); `tick`/`untick` cycle makes safe world non-dead. |
| **F12** | Transient reset / regrowth artifact | `regen_maintenance_b2` | incident `∞`, `do=∞` (`True`); reset cost 2 (`False`); at `B=1`, reset necessary (`True`). |
| **F13** | Replacement rescue / multiple realizability | `W_single_module` vs `W_double_module`, `B=4` | original incident/do necessary; boundary-matched two-site replacement reaches `O` at cost 4. |
| **F14** | Passive-interface equivalence hides fault-profile difference | `W_good` vs `W_bad` vs `W_copy` | public traces equal (31 words, horizon 4); after damage good cost 2, bad `∞`, copy cost 2. |
| **F15** | Write ablation leaves frozen candidate active | `backup_maintenance`; `regen` | write-ablation cost 1 (same as intact) while incident ablation `∞`; "removal" of production is not removal of presence. |

Additional diagnosis from D4 remains valid and is not re-enumerated: the
minimal cut hypergraph duality (Lemma 2 there), one-route/two-route
trace-identical worlds with opposite ablation verdicts (X5), and the direct
vs hidden relay interface non-identifiability (X4). D7 adds that even where
the same interface is matched *and* the world is small enough to enumerate
exactly, the verdict can change with the removal reading.

---

## 5. External primary-source record

Sources were read at the indicated primary pages; snippets were leads only.
No priority claim is made for the local-event formulation, the M/V duality, or
the reading distinctions.

- **Halpern & Pearl (2005)**, "Causes and Explanations: A Structural-Model
  Approach. Part I: Causes", *British Journal for the Philosophy of Science*
  56(4):843–887, DOI 10.1093/bjps/axi147; author PDF
  <https://www.cs.cornell.edu/home/halpern/papers/actcaus.pdf> (41 pp.).
  Read §1–3, §5, Appendix A.2. Key locations: §2 defines
  `M_{X←x}` by replacing the equations for intervened variables and leaving
  others (PDF p. 5); §3 Definition 3.1 (AC1–AC3) printed p. 9; AC2(a)/(b)
  structural-contingency and minimality discussion printed pp. 9–11; Example
  5.4 "Can a change in representation turn a non-cause into a cause? It can
  and it should!" printed pp. 26–27; §1 warns "the truth of every claim must
  be evaluated relative to a particular model" (PDF p. 2). Relevance: model-
  relative causal claims and the distinction between state intervention and
  structural deletion; D7's readings are finite local-event analogues, not a
  claim to extend actual-causation theory.
- **Beckers & Halpern (2019)**, "Abstracting Causal Models", *Proceedings of
  the AAAI Conference on Artificial Intelligence* 33:2678–2685, arXiv:1812.03789;
  author PDF <https://www.cs.cornell.edu/home/halpern/papers/abstraction.pdf>
  (8 pp.). Read §2–3 and Definition 3.5. Definition 2.2 gives the
  intervention/submodel semantics; Definition 3.1 defines exact
  `(τ,ω)`-transformation (PDF p. 3); Example 3.4 shows two "completely
  unrelated" models can be mutual exact transformations under a degenerate
  distribution (PDF p. 4); Definition 3.5 strengthens to uniform
  transformation for all `Pr_L` (PDF p. 4). Relevance: passive/one-distribution
  equivalence is insufficient for replacement claims; D7's `W_good/W_bad`
  is a deterministic finite analogue at the public-trace level.
- **Eberhardt & Lee (2022)**, "Causal Emergence: When Distortions in a Map
  Obscure the Territory", *Philosophies* 7(2):30, DOI
  10.3390/philosophies7020030. Read abstract and §2–4 (pp. 1–11). Section 3
  (pp. 5–9) shows macro variables can merge microstates with different causal
  effects, producing ambiguous manipulations; §4 (pp. 9–11) shows abstraction
  and marginalization do not commute, with Eq. (16) and TPM (17) at p. 10
  yielding different state spaces/EI depending on order. Relevance: a
  selected coarse readout or intervention distribution can manufacture
  apparent structure; C6/C9 require indexing and sensitivity.
- **Klamt & Gilles (2004)**, "Minimal cut sets in biochemical reaction
  networks", *Bioinformatics* 20(2):226–234, DOI 10.1093/bioinformatics/btg395.
  Read §"Definition of MCSs" and Remarks 1–4 (pp. 227–229), fragility
  coefficients (p. 232), conclusion (p. 233). Definition: an MCS is a minimal
  (inclusion-irreducible) reaction set whose removal makes a balanced flux
  through the objective reaction impossible (p. 227); Remark 1 stresses this
  is "from a purely structural point of view" and that unknown regulatory
  circuits could make a larger MCS non-minimal (p. 228); conclusion (p. 233)
  contrasts elementary modes (minimal functional supports) with MCSs (minimal
  failure sets). Relevance: D7's `M`/`V_min` duality is a deterministic
  local-event analogue; it is not a stoichiometric flux result.
- **Cronbach & Meehl (1955)**, "Construct Validity in Psychological Tests",
  *Psychological Bulletin* 52:281–302; full text at
  <https://psychclassics.yorku.ca/Cronbach/construct.htm>. Read pp. 282–283
  and §"The Nomological Net" (principles 1–3 quoted in text). Key: construct
  validation is required when no single criterion is accepted as an adequate
  definition of the quality; a necessary condition for a construct to be
  scientifically admissible is occurrence in a nomological net with laws
  involving observables. Relevance: "the success predicate is the construct"
  is definitional circularity; an independent task/observable network is
  required. D7 is not a psychological measurement claim.
- **Otchy, Wolff, Rhee et al. (2015)**, "Acute off-target effects of neural
  circuit manipulations", *Nature* 528(7582):358–363, DOI 10.1038/nature16442;
  read abstract and figure captions at
  <https://www.nature.com/articles/nature16442>. Abstract: transient
  inactivations of motor cortex in rats and nucleus interface (Nif) in
  songbirds severely degraded learned skills that "recover spontaneously after
  permanent lesions of the same areas"; Nif silencing acutely affects
  downstream HVC; off-target effects "resolved within days of Nif lesions".
  Fig. 2 caption: transient Nif inactivation severely degrades song, while
  permanent lesions have no noticeable effect when singing resumes two days
  later. Relevance: empirical precedent that lesion and acute manipulation are
  not interchangeable; D7's `W_backup`/`W_safety` are not offered as a
  biological mechanism.
- **Dittrich & Speroni di Fenizio (2007)**, "Chemical Organisation Theory",
  *Bulletin of Mathematical Biology* 69(4):1199–1231, DOI
  10.1007/s11538-006-9130-8; author PDF
  <https://users.fmi.uni-jena.de/~dittrich/p/DS2007.pdf> (38 pp.). Read
  Definitions 3, 10, 13, Example 15 (PDF pp. 6, 8, 11) and the empty-set remark
  ("the empty set is always self-maintaining ... and the set of all possible
  molecules is always closed", PDF p. 11). Example 15 gives six organisations
  among sixteen subsets in the four-species example (D4's X3 reproduces the
  three-species variant exactly). Relevance: closure/self-maintenance predicates
  can accept empty or reaction-dead organizations; D7's vacuity audit is a
  finite formal hygiene, not a critique of the full theory.
- **Varela, Maturana & Uribe (1974)**, "Autopoiesis: The Organization of
  Living Systems, its Characterization and a Model", *BioSystems* 5(4):187–196,
  DOI 10.1016/0303-2647(74)90031-8; author PDF
  <https://homepages.math.uic.edu/~kauffman/MUV.pdf> (10 pp.). Read §2–4, §8D,
  §9 (PDF pp. 2–3, 6–7). Key: "the same organization may be realized in
  different systems with different kinds of components as long as these
  components have the properties which realize the required relations" (§2,
  p. 2); disruption of the production network disintegrates the unity (§4);
  all components/properties/circumstances are "necessary when they participate
  in the realization" but "none is determinant" (§8D, p. 6); §9 item 6
  excludes components that do not participate in producing other components
  (p. 7). Relevance: replacement/multiple realizability and the distinction
  between necessary-when-participating and inert passenger; D7's witnesses are
  not a claim to operationalize autopoiesis.
- **Cusimano & Sterner (2020)**, "The Objectivity of Organizational
  Functions", *Acta Biotheoretica* 68(2):253–269, DOI
  10.1007/s10441-019-09365-9; read HTML §1–3 at
  <https://link.springer.com/article/10.1007/s10441-019-09365-9>. §1 argues
  function attribution "can vary with simple redescriptions of a target's
  relevant causal structure" and may be "sufficiently underdetermined that
  there may be no objective matter of fact about their truth value"; §3 notes
  "relevant aspect" and timescale in direct dependence are under-specified.
  Relevance: prior critique of representation-relative organizational
  predicates; D7's label/readout audit gives exact finite instances without
  claiming to resolve the biological dispute.

---

## 6. Exact computational evidence

All scripts live in `experiments/spontaneous_organization/round3/d_necessity/`
and write no files:
`d7_core.py` (semantics, audit, readings, duality, public-trace comparison,
exhaustive monotonicity scaffold), `d7_study.py` (14 worlds, 16 tasks, exact
expected-check), `test_d7.py` (13 pytest contract tests).

Commands run from repository root:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 \
  experiments/spontaneous_organization/round3/d_necessity/d7_study.py --check
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider \
  experiments/spontaneous_organization/round3/d_necessity/test_d7.py
```

Observed results:

- `d7_study.py --check`: `D7 CHECK PASS`, 14 worlds, 16 tasks, canonical JSON
  SHA-256 `e2974aa71ae11036a206fcb122891fe2bfb4d7e5a58fee656208e8406f3ab505`.
- Exhaustive existential-order scaffold: 3 sites `(n,p,o)`, 36 non-no-op
  events with empty/single-site guards and one-site binary writes, all event
  subsets of sizes 0,1,2 and all 8 starts = 5,336 world/start pairs; 0
  violations of `c_reset ≤ c_do0 ≤ c_inc` and `c_write ≤ c_inc`. Strict counts:
  `reset<do0` 16, `do0<incident` 136, `write<incident` 136; `write` vs `do0`
  is incomparable (66 `write<do0`, 66 `do0<write`, 5,204 ties). This is a
  finite verification scaffold for Lemma 3.1, not its proof.
- Key exact outputs: `core_generation` costs (intact 3, incident ∞, do0 ∞,
  reset 3, do1 2); `backup_maintenance` (1, ∞, do0 1 via `backup`, reset 1);
  `regen_maintenance_b2` (1, ∞, do0 ∞, reset 2); `safety_inhibitor` (intact
  safe, incident safe with non-dead `tick`/`untick`, do0 unsafe word
  `["corrupt"]`); `repair` B1 `M={{y1}}`, `V_min={{y1}}`, B2 `M={{y1},{y2}}`,
  `V_min={{y1,y2}}`, `∩M=∅`; replacement rescue boundary cost 3 both, `O` cost
  4 both; replacement fragility passive traces equal over 31 words (horizon
  4), good repair cost 2, bad ∞, copy 2.
- `pytest`: 13 passed (the test assertions, not timing, are the evidence).
- No file writes by scripts; no data artifacts added by D7; no existing D6 or
  other sibling artifacts were modified.

---

## 7. Scope, limits, unresolved, and redirection

- **Finite binary deterministic scope.** The lemma holds for finite
  deterministic local-event worlds with nonnegative costs and readout-only
  `O`. It is not claimed for stochastic schedulers, partial-observation POMDPs,
  infinite state spaces, or unbounded-history notions of persistence.
- **Reading semantics are declared, not canonical.** Incident ablation, write
  ablation, clamping, reset and replacement were chosen to expose concrete
  distinctions. Other removal semantics (e.g. parameter perturbation,
  inhibitor injection, deletion with compensation) will require their own
  indexing; the point is that "necessary" without a reading is incomplete.
- **The monotonicity lemma is conditional.** It fails when `O` reads the
  candidate (exact-state witness), under adversarial safety (inhibitor
  witness), and under replacement (not a restriction). It is not a general
  claim that ablation is always strongest.
- **World-level results, not class-level necessity.** The exact world results
  are `N2`-style `(W,O,D,I,B,σ)` facts. No class-level universal over all
  local-event worlds is claimed; `W_core` and the exhaustive scaffold are
  finite verification, not universal theorems. The Stage-1 retention and
  one-site-write lower bounds remain the relevant class-level style
  (`manuscript_necessary_fabric.md` §4).
- **Replacement classes remain a modelling choice.** `W_single_module` vs
  `W_double_module` shows rescue relative to a boundary-matched class;
  `W_good` vs `W_bad` shows that passive interface equivalence can hide
  fault-profile differences. A canonical replacement class would require an
  external justification (e.g., conserved resources, disturbance map,
  cost profile) not supplied by `O` alone.
- **Predicate hygiene is necessary but not sufficient.** The nine criteria
  rule out definitional, vacuous, supplied, label-dependent and single-reading
  claims; they do not decide which operational task `O` is scientifically
  relevant. Choosing `O` remains the conceptual question from `DIRECTION.md`,
  not something to be settled by an audit checklist.
- **Redirection.** Every future Program D necessity claim should report the
  predicate audit (`C1–C5`), the full index and predicate ladder (`C6`), the
  full reading tuple (`C7`), both `M` and `V_min` (`C8`), and scope (`C9`). If
  an ablation-based necessity claim cannot survive a hard-intervention or
  replacement comparison, it should be reported as an ablation-mechanism
  artifact rather than as intrinsic necessary organization. The next useful
  theoretical target is a class-level version of the reading-order lemma with
  explicit fairness/safety assumptions, not more finite witnesses of the same
  pattern.

---

## 8. Bibliography

1. Beckers, S. and Halpern, J. Y. (2019). "Abstracting Causal Models."
   *Proceedings of the AAAI Conference on Artificial Intelligence*
   33:2678–2685. arXiv:1812.03789.
   <https://www.cs.cornell.edu/home/halpern/papers/abstraction.pdf>
2. Cronbach, L. J. and Meehl, P. E. (1955). "Construct Validity in
   Psychological Tests." *Psychological Bulletin* 52:281–302.
   <https://psychclassics.yorku.ca/Cronbach/construct.htm>
3. Cusimano, S. and Sterner, B. (2020). "The Objectivity of Organizational
   Functions." *Acta Biotheoretica* 68(2):253–269.
   DOI 10.1007/s10441-019-09365-9.
4. Dittrich, P. and Speroni di Fenizio, P. (2007). "Chemical Organisation
   Theory." *Bulletin of Mathematical Biology* 69(4):1199–1231.
   DOI 10.1007/s11538-006-9130-8.
5. Eberhardt, F. and Lee, L. L. (2022). "Causal Emergence: When Distortions
   in a Map Obscure the Territory." *Philosophies* 7(2):30.
   DOI 10.3390/philosophies7020030.
6. Halpern, J. Y. and Pearl, J. (2005). "Causes and Explanations: A
   Structural-Model Approach. Part I: Causes." *British Journal for the
   Philosophy of Science* 56(4):843–887. DOI 10.1093/bjps/axi147.
7. Klamt, S. and Gilles, E. D. (2004). "Minimal cut sets in biochemical
   reaction networks." *Bioinformatics* 20(2):226–234.
   DOI 10.1093/bioinformatics/btg395.
8. Otchy, T. M., Wolff, S. B. E., Rhee, J. Y., et al. (2015). "Acute
   off-target effects of neural circuit manipulations." *Nature*
   528(7582):358–363. DOI 10.1038/nature16442.
9. Varela, F. G., Maturana, H. R. and Uribe, R. (1974). "Autopoiesis: The
   Organization of Living Systems, its Characterization and a Model."
   *BioSystems* 5(4):187–196. DOI 10.1016/0303-2647(74)90031-8.
10. In-repo prior: `notes/spontaneous_organization/round2/D4_necessity_vs_correlation.md`
    (N0–N3, X1–X5, DO1–DO7);
    `experiments/spontaneous_organization/round2/d_organizational_necessity/D1_README.md`
    (exact predicate ladder); `manuscript_necessary_fabric.md` §4 (Stage-1
    retention/lower-bound style).
