# Lane E — Cumulative Organization (Team 1): exact finite study

Artifacts: `experiments/spontaneous_organization/lanes/e_cumulative/`.
Machine-readable exact values: `data/results.json`; trajectories:
`data/trajectories.json`; independent verifier: `verify_e_cumulative.py`.

## 1. Orientation (AGENTS.md / DIRECTION.md)

- **Conceptual question.** Under what conditions does prior organisation become
  a reusable resource that expands future reachable behaviour, reduces future
  construction costs, enables qualitatively new transformations and increases
  capacity for further development — and how are accumulation, replication,
  computation, differentiation and open-ended generativity distinguished
  operationally, beyond counts of sites/types/events? `DIRECTION.md` asks for
  operational definitions of persistence and generativity, avoiding a single
  scalar that rewards static or noisy behaviour, and separating observable
  behaviour, causal realisation and representation.
- **Alternatives and assumptions.** Apparent cumulative gain might instead be
  (i) copy-number/filled-site growth (replication), (ii) a fixed supplied
  transducer with many input–output traces (computation), (iii) a large
  primitive menu of independent types (differentiation), (iv) a one-step
  artefact of a single retained product with consumed catalysts, (v) a
  schedule/labelling/placement artefact, or (vi) a supplied infinite type
  ladder mistaken for emergent open-endedness. Declared specialisations:
  finite path interaction graph, finite ordered declared type alphabet
  `0..K`, uniform one-index lift schema, single-event steps, no global clock.
  No physical, quantum or gravitational lift is claimed.
- **Advance / boundary / failure.** Advance here is an exact, non-vacuous
  finite battery that separates five phenomena and four non-equivalent
  measures, with matched-count, placement, dependency-rewire and schedule
  controls. Boundary results are as important: raw reachability at matched
  total work is tautological; one-step cost gain is mimicked by consumption;
  trace count growth is mimicked by finite computation; fixed finite worlds
  saturate. Failure would be reporting a single count as cumulation, treating
  the supplied lift schema as emergent open-endedness, or claiming that a
  finite world demonstrates universal generativity.
- **Avoiding count/checklist progress.** We do not report theorem/test counts
  as progress. Each measure was chosen to fail on a concrete control; the
  report is organised around the phenomenon distinctions and boundaries, not
  around coverage counts.
- **Unresolved / redirection.** The prototype is a declared-schema existence
  and measurement study, not a homogeneous spontaneous-emergence world. It
  does not establish schedule-independent accumulation, typicality in a
  stochastic dynamics, or unbounded generativity in a fixed finite alphabet.
  Follow-up should embed these measures in lanes A/B/C/F with uniform local
  rules, endogenous dynamics and decay/repair loops.

## 2. Exact finite prototype

World `W(n,K,mode)`: a path of `n` sites; state `x in {0,...,K}^n`, with `0` raw
and `1..K` declared module types. Events are local rewrites; `disruption`
(site -> 0) is a separate intervention and is excluded from constructive
reachability. There is no probability or observer in the generator.

| mode | constructive rules | retained? |
|---|---|---|
| `cumulative` | `seed`: 0->1; `lift_t`: raw target adjacent to type t -> t+1 | yes (catalyst persists) |
| `cumulative_copy` | cumulative + `copy_t`: raw target adjacent to t -> t | yes |
| `replication` | `seed` + `copy_t` | copies exact type only |
| `differentiation` | independent `seed_t`: raw -> t for every t=1..K | no dependency |
| `retention_ablation` | `seed` + `burn_lift_t`: raw target adjacent to t -> t+1, catalyst -> 0 | no (consumed) |

All constructive events strictly increase the sum of site labels. In
`cumulative`/`copy`/`replication`/`differentiation` they increase filled sites
by exactly one; `burn_lift` conserves filled count and increases label sum by
one. The constructive graph is therefore a finite DAG, and exact BFS gives
reachable sets, shortest costs and witnesses.

Roles are separated in code: `model.py` (generator), `observers.py` (observer
abstractions/measures), `controls.py` (controls/shuffles/ablations),
`build_study.py`/`run_all.py` (evaluator), `verify_e_cumulative.py`
(independent stdlib-only reimplementation).

## 3. Operational measures beyond counts

No single measure is used. For state `s`, with constructive event set `E+`
and one-step effect set `Eff(s) = {v>0 : some e in E+ from s writes v}`:

1. **Expanded reachable behaviour, budgeted and matched-resource.** For an
   observer `O` (types, effect, adjacency, bundle, counts) and incremental
   budget `b`, `B_b(s) = {O(s') : s' reachable from s in <=b events}`. Compare
   `B_b(organized)` with a matched-count/matched-cost control and with all-raw
   at the same *incremental* budget. Important boundary: if `s` is reachable
   from raw in `c` events, then `B_b(s) ⊆ B_{c+b}(raw)` identically; expanded
   reach cannot mean raw set inclusion at matched total work. It must mean
   marginal reach from standing organisation relative to a matched-resource
   control, or cost/frontier capacity.
2. **Reduced construction cost.** Exact shortest event cost `d(s -> target)`
   versus `d(raw -> target)` in the same world; exact gain and amortised
   breadth cost for simultaneously containing `{1..k}`; matched copies (same
   token count and same cost from raw) as control.
3. **Qualitatively new transformations.** `NovelOut(s) = Eff(s) minus
   present types minus primitive outcomes` (outcomes writable from all-raw by
   a single event). Type labels are observer-relative; counts/costs are
   invariant under path reflection and relabelling, but "qualitative" here is
   finite outcome-type novelty, weaker than Banzhaf et al. Type-1/Type-2
   model/meta-model change. **Sustained novelty** additionally requires the
   endpoint to retain every type present at the start, separating retained
   accumulation from one-shot catalyst consumption.
4. **Increased capacity.** Frontier depth at fixed incremental budget
   (`max level reachable in <=b` minus raw baseline); number of distinct types
   simultaneously constructible within budget; maximum distinct types within
   cost `k`; and exact single-site disruption recovery cost.

Observer sensitivity is explicit. Example (`n=6,K=5`, `chain(3)` vs
`copies(3)`, both cost 3, budget 1): `types` observer gives 2 profiles for
both; `bundle` gives 4 vs 2 with 4 organized-only profiles; `effect` 4 vs 2;
`adjacency` 3 vs 2; `counts` 3 vs 3. A single observer can tie or reverse the
ranking; the battery is deliberately plural.

## 4. Exact core results

Reachability/terminal summary (`n=6,K=5`, state space 46656):

| mode | reachable | full/terminal | max distinct | max effect | primitive outcomes |
|---|---:|---:|---:|---:|---|
| cumulative | 484 | 97 | 5 | 3 | [1] |
| cumulative_copy | 790 | 241 | 5 | 4 | [1] |
| replication | 64 | 1 | 1 | 1 | [1] |
| differentiation | 46656 | 15625 | 5 | 5 | [1,2,3,4,5] |
| retention_ablation | 42560 | 11529 | 5 | 5 | [1] |

Every constructive-only terminal state is site-full in each mode
(`terminal_equals_full=true`); filling the workspace blocks further
accumulation unless a site is disrupted. For `cumulative n=5,K=4` there are
160 reachable states, 39 full/terminal; `n=5,K=5`: 162 / 41.

### Accumulated chain vs matched copies (`n=6,K=5`, `k=3`, cost 3 each)

| quantity | `chain(3)` = [1,2,3,0,0,0] | `copies(3)` = [1,1,1,0,0,0] |
|---|---|---|
| effect values | [1,4] | [1,2] |
| novel one-step outcomes | [4] | [2] |
| target 4 cost (raw 4) | 1 (gain 3) | 3 (gain 1) |
| frontier b=1 | max level 4 (gain 3 vs raw 1) | max level 2 (gain 1) |
| sustained novel b=1 | [4] | [2] |
| max distinct types within b=1 | 4 | 2 |
| single-site disruption repair | 1,1,1 (all sites) | not an accumulated breadth state |

Target 5 costs 2 from `chain(3)` vs 5 from raw (gain 3). Thus same site count,
same token count and same construction cost can differ in cost reduction,
frontier depth and novel outcome.

### Retention ablation boundary

- Cumulative simultaneous breadth cost for `{1..k}`, `k=1..5`: **1,2,3,4,5**.
  Lower bound: one site per distinct type. Achieved by the chain.
- Retention ablation: **1,3,6,10,15** = `k(k+1)/2`. Exact proof: every
  constructive ablation event (`seed` or `burn_lift`) increases the sum of
  site labels by exactly 1; any state containing types 1..k has label sum
  >= 1+...+k; packed witnesses achieve the bound.
- Single-site recovery: cumulative chain every occupied site repaired exactly
  in 1 event. Retention ablation packed witness `{1..k}` has max exact repair
  cost `k` (`k=1..5`: 1,2,3,4,5); a single retained type-k product extends to
  k+1 in one event (same next-step gain `k` as the cumulative chain) but
  `sustained_novel_b1=[]` vs cumulative `[k+1]`, because the burn consumes the
  starting type.
- Cost-conditioned distinct-type capacity: at budget 5, cumulative holds 5
  distinct types, retention ablation only 2; retention reaches 5 only at
  budget 15.
- Placement effect: `n=5,K=4` has 8 reachable multisets with different effect
  sets at equal multiset and equal cost. E.g. multiset `[1,1,2]`: state
  `[1,1,2,0,0]` (cost 3) has effect `[1,3]`; state `[1,0,1,2,0]` (cost 3) has
  effect `[1,2,3]`. Path placement/adjacency, not counts, changes available
  next transformations.
- Path reflection is an automorphism: reachable counts, effects, novel
  outcomes, bundle profile counts and recovery multisets all invariant.

## 5. Distinguishing the five phenomena (and two controls)

| phenomenon | reach behaviour | construction cost | novel transformations | capacity / maintenance | verdict |
|---|---|---|---|---|---|
| accumulation (finite cumulative) | marginal bundle profiles 4 vs 2 matched copies; frontier +3 | target 4 cost 1 vs 4; gain 3 | one-step `{4}`, sustained `[4]` | frontier +3; breadth cost linear; repair 1 | positive finite accumulation |
| replication | only type 1, up to 6 copies; 64 states | targets 2..5 unreachable | effect `{1}`, novel 0 | max distinct 1, gain 0 | copy multiplicity only |
| computation (Mealy M4) | residual functions 4 from every state; traces grow 1,2,3,5,9,16,29,52,93,166,296 (L=0..10) | no construction events | fixed output `{0,1}`, novel 0 | residual capacity fixed 4, gain 0 | computation present, not cumulative |
| differentiation | 46656 states; primitive menu supplies all 5 types | new targets cost 1 from raw and state: gain 0 | primitive `[1..5]`, novel 0 | frontier gain 0; diversity supplied | differentiation without accumulation |
| open-ended generativity (declared family) | d=4: new targets b1 `[5]`, b2 `[5,6]`; grows with d | next type 1 vs 5, gain 4; general gain d | one new sustained outcome per depth | frontier +4; grows with depth | domain-relative positive; supplied schema |
| bounded accumulation (fixed K=5) | types 1..5 reachable | gains through depth 4 then stop | `[2],[3],[4],[5]`, then `[]` | ceiling 5; `saturates=true` | bounded, not open-ended |
| retention ablation | one retained product same next-step gain | breadth triangular 1,3,6,10,15 vs 1..5 | sustained novelty `[]` vs `[k+1]` | max distinct 2 at budget 5; repair up to k | boundary: one-step gain insufficient |

Computation control details: supplied 4-state Mealy machine with input
alphabet `{a,b}`, output `{0,1}`; single-input outputs distinguish all four
states (`(0,1),(1,1),(0,0),(1,0)`), so four distinct residual functions and
capacity 4 from every state; no construction cost, no new output symbol, no
capacity gain. Distinct I/O traces grow with input length; this is the
count-artefact that a naive behaviour-trace measure would misclassify.

## 6. Shuffles, matched controls and typicality

- **Dependency-rewire shuffle.** Hold `K`, `K-1` lift rules, one output per
  rule and seed type 1 fixed; permute/assign lift outputs `f(1..K-1) ->
  {1..K}`. Exhaustive exact results:

| K | total maps | full coverage | fraction | orbit-length histogram |
|---:|---:|---:|---:|---|
| 3 | 9 | 1 | 1/9 | 1:3, 2:5, 3:1 |
| 4 | 64 | 2 | 1/32 | 1:16, 2:32, 3:14, 4:2 |
| 5 | 625 | 6 | 6/625 | 1:125, 2:275, 3:165, 4:54, 5:6 |
| 6 | 7776 | 24 | 1/324 | 1:1296, 2:3024, 3:2160, 4:1008, 5:264, 6:24 |

  Exact formula: full coverage requires the orbit of 1 to visit all K types
  ending at K, i.e. an ordering of the K-2 intermediate types; count
  `(K-2)!` out of `K^(K-1)`. Chain structure is not a rule-count artefact.
- **Random constructive schedule (exact rational DAG propagation).** With
  uniform enabled event instances from all-raw in `n=5,K=4`: all 39 terminal
  states are full; `P(contains type 4)=299/9000` (about 3.32%);
  `E[max level]=2.19627`; `P(all type 1)=6431/81000` (about 7.94%). For
  `n=5,K=5`: `P(contains 5)=1/300` (0.333%); `n=4,K=4`: `P(contains 4)=1/48`.
  Uniform successor-state weighting agrees on `P(contains K)` here but changes
  `P(all type 1)`. Existential reachability of a deep chain does not imply
  typical accumulation; seeding/copying fills the finite workspace and
  dead-ends.
- **Matched-count control.** `chain(k)` and `copies(k)` have identical `n`,
  non-raw count and cost-from-raw `k`; they differ in cost reduction, novel
  outcomes and frontier depth (section 4).
- **Finite-state ceiling.** For fixed `n,K`, state space `(K+1)^n` is finite;
  reachable profiles, effect outcomes (`<=K`) and capacity are bounded.
  `n=6,K=5`: `(K+1)^n=46656`; differentiation reaches all 46656, cumulative
  484. Unbounded event histories or I/O traces in a finite world are not
  unbounded outcome capacity.

## 7. Open-ended family: exact statement and qualifications

For depth `d >= 1`, take `n=K=d+2`. **Claim E-C1:** the chain
`1,2,...,d,0,0` is reachable from all-raw in exactly `d` constructive events:
upper bound by seed then `d-1` lifts along adjacent raw sites; lower bound
because the first event must create type 1 and each later event increases the
maximum existing type by at most one. From this chain, producing type `d+1`
costs exactly 1 event (lift from the top catalyst) versus `d+1` from raw;
cost gain `= d`. The chain's one-step novel outcome is `{d+1}`, frontier at
`b=1` is `d+1` vs raw 1 (gain `d`), and within `b=2` non-primitive targets
`{d+1,d+2}` are reachable. Simultaneous breadth cost for types `1..d+1` is
`d+1`. Exact BFS verifies these values for `d=1..6` (reachable states from raw
18, 54, 162, 486, 1458, 4374).

**Qualifications.** (i) This is *domain-relative* open-endedness within a
declared growing alphabet/lift schema; the schema is supplied, not emergent.
(ii) In a fixed `K=5,n=6` world, novel outcomes are `[2],[3],[4],[5]`, then
`[]` at depth 5, and `saturates=true`; capacity is bounded. (iii) Under
Banzhaf et al.'s classification, this is not a Type-1/Type-2 model or
meta-model change by the system itself; the observer/model supplies the family.
(iv) No claim about unbounded adaptive activity in a single finite dynamics is
made; Bedau et al.'s Class 3 requires unbounded diversity/activity, which a
fixed finite world cannot have.

## 8. Failures and counterexamples (all exact; see `counterexamples` in JSON)

1. **Replication counts are not cumulation.** Replication `n=6,K=5`: 64
   reachable states, up to 6 copies of type 1, max distinct types 1, novel
   outcomes 0, capacity gain 0, targets 2..5 unreachable. Any measure based on
   occupied sites/copy number would call this growth cumulative.
2. **Differentiation diversity is not accumulation.** Differentiation
   `n=6,K=5`: all 46656 states reachable, max 5 distinct types, effect size 5,
   but primitive outcomes already `[1..5]`, novel outcomes 0, cost gain 0 and
   frontier gain 0. Diversity can be supplied by independent primitive rules.
3. **Raw reachability is tautological at matched total work.** In cumulative
   worlds with `n>=K`, all K types are reachable from all-raw; and if `s` is reachable in
   `c` events, every profile reachable from `s` in `b` more events is
   reachable from raw in `<=c+b` events. Expanded reach must be budgeted
   marginal reach relative to matched resources, or cost/frontier capacity.
4. **Computation trace growth is not capacity.** Mealy M4: 4 residual
   functions from every state and fixed 2-symbol output, while distinct I/O
   traces grow to 296 at input length 10. Counting traces/behaviours without
   quotienting by residual function/input length mistakes computation for
   open-ended capacity.
5. **Consumed catalyst mimics one-step gain.** Retention ablation single
   type-k product: next type costs 1 vs raw `k+1` (same gain `k` as chain),
   and one-step effect has the same novel target value, yet
   `sustained_novel_b1=[]`; breadth costs triangular and recovery costs up to
   `k`. A one-step cost-only or effect-only measure fails.
6. **Dependency shuffle shows chain rarity.** Full-coverage rewires are
   `2/64` (K=4), `6/625` (K=5), `24/7776` (K=6); preserving rule/type counts
   does not preserve accumulation.
7. **Same multiset, different placement.** Equal-multiset, equal-cost
   reachable states can have different effect-set sizes (`[1,3]` vs
   `[1,2,3]`); counts and even token placements are not enough.
8. **Workspace dead ends and schedule typicality.** Every constructive-only
   terminal state is full; under uniform random enabled events, reaching the
   top type is rare (299/9000 at `n=5,K=4`; 1/300 at `n=5,K=5`), while
   `P(all type 1)=6431/81000`. Accumulation requires preserving raw workspace.
9. **Fixed finite world saturates.** Any fixed `(n,K)` has finite state/
   profile/effect capacity and saturates; a finite prototype cannot establish
   open-ended generativity, only a domain-relative family property with
   supplied schema.

## 9. Relation to prior art and what is new here

The exact prototype is a synthesis/measurement contribution, not a claim to
discover cumulative culture, autocatalysis, assembly theory or open-endedness.
Prior art and exact anchors are in `literature_evidence.md` and
`data/results.json:literature_anchors`:

- Cumulative culture ratchet and fidelity: Tennie et al. (2009, p. 2405);
  Lewis & Laland (2012, Table 1); Mesoudi & Thornton (2018, §§2–3 core/extended
  criteria); Kempe et al. (2014, pp. 32–33 infinite dependent levels, `an>1`).
- Open-endedness/novelty and activity classes: Banzhaf et al. (2016,
  pp. 141–142 Type-0/1/2 novelty); Bedau et al. (1998, eqs. 1–8, Classes 1–3);
  Lehman & Stanley (2011, behaviour characterization/novelty metric).
- Recursive construction cost/closure: Sharma et al. (2023, assembly index and
  eq. 1); Hordijk & Steel (2018, §4 RAF, §5 unique maxRAF/subRAF poset).
- Replication vs reproduction: Sayama & Nehaniv (2025, §§2.1, 2.2, 2.3, 2.6;
  Moore criterion and von Neumann inheritable-mutation criterion).

Novel/added here: (a) an exact finite battery that jointly operationalises
marginal reach, cost reduction, outcome novelty, sustained novelty and
capacity with matched-count/placement/dependency/schedule/ablation controls;
(b) the explicit no-free-reach lemma at matched total work; (c) exact
`(K-2)!/K^(K-1)` dependency-rewire count and label-sum potential for the
consumption ablation; (d) the finding that one-step cost/new-outcome measures
are insufficient without sustained retention/breadth/recovery; (e) the
computation trace growth vs residual capacity counterexample. These are
finite-model claims; no broad biological or physical novelty is asserted.

## 10. Validation, residual risks, next steps

Commands:
`python3 -m experiments.spontaneous_organization.lanes.e_cumulative.run_all`;
`python3 -m pytest -q experiments/spontaneous_organization/lanes/e_cumulative/test_e_cumulative.py`;
`python3 experiments/spontaneous_organization/lanes/e_cumulative/verify_e_cumulative.py`.

Residual risks / scope limits:
- Declared path/type/lift schema; not a homogeneous spontaneous world, not a
  stochastic dynamics, no claims of typical emergence.
- "Qualitatively new" is observer-relative finite outcome-type novelty, not
  intrinsic qualitative change; different observers can rank states
  differently (shown).
- Open-ended family unboundedness is supplied by growing `K,n` and uniform
  lift schema; fixed finite alphabet saturates exactly.
- Random-schedule probabilities use specific uniform event/successor weights;
  other endogenous dynamics can differ (both weightings reported).
- Hordijk & Steel 2004 primary theorem number not independently checked (503);
  review §5 relied upon. Moore 1962 quoted via Sayama & Nehaniv review.
- Next: re-run this measurement battery inside lane A homogeneous local-rule
  worlds and lane C decay/repair worlds; test whether cumulative signatures
  survive matched budgets when rules do not encode a type ladder.
