# D6 — Cross-direction synthesis: a comparison framework for persistence, generation, and organization

Status: framework only. No claim in this note is `proved`; every bridge is `conjectural` and
carries an explicit falsifier. This lane writes no code and runs no experiments.

Purpose: the stage-1 directions (persistence/generativity, necessary organization, entities,
common fabric, lifts) each introduce a vocabulary. If those vocabularies are five names for one
object, the program has one theorem and four restatements; if they are five objects, we need a
written rule for how a reader compares them, what separates them, and which one a stage-2
experiment should be allowed to kill. This note supplies that rule.

Guardrail inherited from `context.md` and not renegotiable here: static tensor conversion,
nearest-neighbor causal realization, observer access to past vs future, and classical
probability/entropy profiles are four different operation sets. Any bridge proposed below is
stated *inside one* of those four, and any price inequality is a conversion obstruction, not a
protocol and not an energy.

## 1. The five directions, stated as objects rather than as prose

| Direction | What it posits | Representative question |
|---|---|---|
| Persistence / generativity | a boundary transducer that keeps producing the same future-side relation | does the relation survive the next block? |
| Necessary organization | some part of the transducer is *forced*, not chosen | which structure does every realization with the same boundary relation share? |
| Entities | there are subregions that are objects rather than bookkeeping | does the boundary quotient have a decomposition into stable parts? |
| Common fabric | all four lanes above are reading one shared dependency structure | is there one invariant with several faces? |
| Lifts | a coarse description is uniquely or minimally refined | is the refinement canonical, and is it the cheapest one? |

Terminology discipline: one spelling per concept. I use **relation** for the exact boundary
dependency (graph-tensor support or Boolean truth table), **quotient** for a class of interior
histories with the same relation among the ports, **state** for anything retained across a time
cut, **organization** for a property of the dependency graph rather than of amplitudes.

## 2. Candidate unifying formal objects

Each candidate below is written so that it is *falsifiable by a single finite fixture* drawn from
the shared conventions (`GF(2)` dynamics; ring of three cells with parties `(x_i, y_i)` of local
dimension 4; rules 90/102/170; graph tensor `T_F = sum_x |x_0,y_0>_A|x_1,y_1>_B|x_2,y_2>_C`
normalized by `2^{-N/2}` only when entropies are computed; scaled tests `t = 2^k`, `N = 3t`,
`t` steps, three contiguous blocks of `t` cells paired input-output at the same coordinates).

### U1. Operational equivalence
Two transducers are equivalent when no allowed task distinguishes them. The whole content is the
allowed-operation class chosen from the four of `context.md`. Under (1) it is invertible local
linear maps; under (3) it is past/future observer access. Serves all five directions and is the
only candidate every direction can be phrased in.
- Predicts: two descriptions of "the same" organization are the same object iff their
  equivalence classes coincide.
- Falsifier: exhibit a fixture where two candidate definitions of equivalence disagree on the
  same allowed-operation list — that is a *definition bug*, not a refutation; or where they
  agree yet one direction's invariant (e.g. multipartite dependence invisible to every cut)
  is not a function of the class, which refutes the claim that the direction is
  equivalence-invariant.
- Collapse risk (high): if `omega` (rank of an allowed conversion), output translations, and
  port bundling are free, the class is coarse enough that several proposed invariants become
  functions of a baseline flattening rank. Report the collapse as a result.

### U2. Residual state
The quotient of interior histories by future-equivalence, with transition structure retained.
Serves persistence/generativity directly, and entities via the decomposition of the quotient.
- Predicts: a transducer is persistent iff its residual quotient has no class growing without
  bound in the free-clock model; organization is the *shape* of the quotient, not its size.
- Baseline it must not merely re-express: the exact causal-state quotient with free clock/layer
  transitions, whose worst-case persistent bit cost is `ceil(log2(max class count))`. Any
  proposed residual-state measure that is an algebraic function of that count is not an
  independent predictor and must stop being benchmarked as one.
- Falsifier: a pair of transducers with identical max class count but different, task-relevant
  residual structure — that pair is the whole program for this candidate.

### U3. Partial orders of viability and resources
Not a scalar. A transducer carries a poset of "which boundary budgets are simultaneously
achievable" (viability) and a poset of free operations (resource preorder). Serves necessary
organization (forced = minimal elements), lifts (refinement = order embedding) and common fabric
(one poset, several readings).
- Predicts: "necessary" is a statement about minimal elements, and "cheaper" is a statement about
  order, so no comparison ever requires a scalar called complexity.
- Falsifier: two instances whose viability posets are isomorphic but whose forced structures
  differ — refutes the identification of organization with viability order. Conversely, if the
  poset is always a chain determined by a single number, this candidate collapses into a scalar
  and is dead on contact with the standing ban.
- Note: this is the only candidate that can even *express* "survives optimization over output
  translations and reflections" without ranking two different frames by an arbitrary score;
  fixed lab frame, best moving frame, and worst frame are three positions in the order.

### U4. Repair closure
The closure of a set of admissible local perturbations: which interior changes leave the boundary
relation unchanged, and which break it. Serves necessary organization (the invariant is what the
closure cannot move), entities (a part is an entity iff its repair closure is local) and
persistence (a defect the closure cannot absorb is a failure of persistence).
- Predicts: organization strength is monotone in the size of the closure; entities are the
  elements of a decomposition of the closure algebra.
- Falsifier: a transducer whose repair closure is trivial (no admissible non-identity repair) yet
  which has no forced structure, or whose closure is maximal yet whose boundary relation pins a
  unique interior. Either refutes "organization = rigidity under repair".
- Collapse risk: for linear `GF(2)` dynamics the closure is a subspace and its dimension may be
  a function of ordinary time-cut rank. Check that first, on rules 90/102/170 at `t = 2, 4`.

### U5. Intervention signatures
The map from boundary or interior interventions to observable response changes: a signature
vector/table per intervention site. Serves entities (a signature class is an entity candidate),
necessary organization (sites whose signature is forced), common fabric, persistence (signature
invariance across blocks) and lifts (the signature table bounds what any lift may merge).
- Predicts: two sites are in the same entity iff their signatures agree on every allowed task;
  the minimal lift is the coarsest refinement preserving the signature partition.
- Baseline: for linear sensors/actuators, individual spacetime observations vs grouped traces
  charged once, and linear observability rank as the cheap comparator. Solve small grouped
  instances exactly before any greedy claim.
- Falsifier: a site pair with identical single-site signatures but distinct joint (two-site)
  signatures. If that happens systematically, signatures must be joint, and the linear rank is
  the wrong baseline; record it as a negative result about the linear baseline, not as a win.

## 3. Competing definitions and how to compare them

Competing pairs worth settling, each a written comparison rather than a preference:

1. **Persistence as block invariance vs. persistence as non-expanding residual quotient.** Agree on
   rule-170 shift-like fixtures, likely disagree where a transducer's relation is invariant while
   its quotient grows (a hidden clock). Discriminating fixture: rule 102 on the 3-cell ring at
   `t = 2` vs `t = 4`, checking whether quotient size grows while the block relation is fixed.
2. **Necessity as "in every realization" vs. necessity as "not removable by any allowed repair."**
   The first is a statement across the allowed construction set; the second is a statement inside
   one realization. They coincide only if the closure is universal. Assume neither.
3. **Entity as a block of the dependency graph vs. entity as a signature class.** If these differ,
   take that difference as the first concrete instance of the central bet, and check the standing
   objection (port bundling) before reporting.
4. **Common fabric as one invariant vs. common fabric as an expository analogy.** The analogy is
   cheap and unfalsifiable; only the invariant version is admissible, and it is admissible only
   with a fixture on which the five readings disagree in a *predicted* way.
5. **Lift uniqueness vs. lift minimality.** Unique need not be minimal and vice versa; state both
   and give the separating example, or drop the word "canonical" entirely.

Comparison protocol (mandatory for stage 2), applied to each pair: (a) fix one allowed-operation
list and one fixture set from the shared conventions; (b) state each definition as a function on
that fixture set; (c) find a *separation witness* — a fixture where the two functions differ,
since one witness settles "different objects"; (d) find a *collapse witness* — proof or
computation that one function is determined by a named baseline (flattening rank,
`ceil(log2(max class count))`, time-cut rank, observability rank, message count = distinct
truth-table rows); (e) label the outcome `proved`, `independently reproduced`,
`numerically supported`, `conjectural`, or `refuted`, keeping negative and contradictory
outcomes in the ledger rather than the bin.

## 4. Candidate bridges (all currently `conjectural`)

- B1. `U2`-quotient shape determines a `U3`-poset of viable boundary budgets. *Falsifier:* same
  quotient shape, different viability posets.
- B2. `U4`-closure is a congruence on `U5`-signatures, i.e. two repairs in the closure induce the
  same signature. *Falsifier:* a repair in the closure that changes a signature it should not.
- B3. `U1`-equivalence under invertible local maps is strictly coarser than under
  nearest-neighbor causal realization. This is essentially the `context.md` separation between
  allowed-operation classes 1 and 2; treat it as a required lemma, not a discovery.
- B4. Multipartite dependence invisible to every cut is exactly a property of `U5` joint
  signatures. If true, the central bet becomes a statement about signature tables and the
  port-bundling objection becomes a concrete alternative signature model to test against.

## 5. Stage-2 decision questions

Each question carries a decision rule; if the rule fires the direction is redirected, not retried
(standing rule: two rounds without progress ⇒ record the obstruction).

1. Which of `U1`–`U5` can state the other four? If a candidate cannot express one other it is not
   the fabric candidate. *Decision:* protocol (a)–(e) on the non-expressing pairs.
2. Is "necessary organization" an across-realization or an inside-realization closure statement
   (§3.2)? *Decision:* if the closure is not universal, split the direction in two.
3. For rules 90/102/170 at `t = 2, 4`, is repair-closure dimension determined by time-cut rank?
   *Decision:* if yes, drop closure dimension as a predictor and keep only its algebra.
4. Do single-site intervention signatures separate the same site pairs as joint signatures?
   *Decision:* if not, linear observability rank is the wrong comparator; use exact small instances.
5. Is the `U2` residual quotient for a given rule a function of `ceil(log2(max class count))`?
   *Decision:* if yes report collapse; if no, publish the separating pair as a first positive object.
6. Does a lift exist that is both unique and minimal on the shared fixture set? *Decision:* if
   neither, delete "canonical" and state minimality alone.
7. Which single experiment would most cheaply falsify B4, and can it run in the calibration regime
   (3-cell ring, dimension 4, exact rational/modular ranks)? *Decision:* that experiment goes
   first, ahead of any scaling study.

## 6. Findings, surprises, open questions

**Findings.** The five directions are not obviously one object: only `U1` is expressible by every
other, making it the default fabric candidate but also the one with the highest collapse risk,
being defined by the coarsest free operations. `U3` is the only candidate that honours the ban on
ranking by a vague scalar while still expressing "frame choice matters." Three candidates (`U2`,
`U4`, the linear reading of `U5`) have a named cheap baseline that could determine them — not a
reason to discard them, but each needs a collapse check before any benchmark.

**Surprises.** The ban on scalar complexity is not stylistic: it removes the only candidate (`U3`
collapsed to a chain) that could make several directions commensurable, so if the posets are
chains the synthesis problem gets harder. And the strongest objection in `context.md` (port
bundling) is a *definition* question — bundling is exactly a change in the allowed-operation
list — so it cannot be settled by experiment alone.

**Open questions.**
- Is there a formal object outside `U1`–`U5` — e.g. a functor from the allowed-operation category
  to a category of relations — making the four operation classes of `context.md` comparable
  without conflating them? Not attempted here; flagged, not proposed.
- Does the `t = 2^k` scaling family preserve any candidate invariant, or does each change regime
  between `t = 2, 4` and large `t`? One counterexample at fixed `t` settles a universal claim; no
  fit to small sizes gives an exponent, and this note claims none.
- What is the status of a "necessary organization" claim that holds only after optimization over
  output translations and reflections? Frame-dependent until charged against a concrete
  nearest-neighbor wiring model; until then such claims stay `conjectural`.
