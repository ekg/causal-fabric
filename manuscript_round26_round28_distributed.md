# Finite Asynchronous Distributed Realization: Reachable Refinement, Exact Bounds, and Protocol-Relative Memory

*Round 28 working manuscript. Additive to preserved Rounds 1–27; baseline commit
`ea1768829859116946d449eb31ac07afbc99b9aa`.*

## Abstract

We develop a finite constructive theory of distributed realization for an
explicit two-or-more-component asynchronous subclass. Each component has a
finite local state set and output map, private local actions and shared
communication or commitment actions with declared participant sets, and
partial local guards. Execution order is an action word—a sequence of local
commitments—without a global clock, simultaneous global update, or scheduler
state; disabled actions are a declared total self-loop. Given a finite
deterministic Moore specification, a participant signature and local state
bounds, we prove a sound-and-complete reachable-refinement criterion:
realizability is equivalent to the existence of a map from reachable global
configurations to specification residual classes satisfying initial,
observation, and action commutation conditions. The map need not be
injective; reachable implementations may refine residual classes. We formalize
this criterion and its cardinality inequalities in Lean, with a non-vacuous
two-component parity-flip instance whose refinement map is provably
non-injective.

Exact executable synthesis and an independently implemented exhaustive
enumeration agree on all declared small instances. A two-private-component
parity family provides an exact separation: the centralized residual count is
2 and product budgets `(1,2)`/`(2,1)` attain the naive product bound `R=2` (product `2 >= R`), yet both are infeasible;
within the declared `n_i≤2` region only local profile `(2,2)` is feasible and
of the 1,296 candidates of that profile exactly 2 are feasible, both with four
reachable configurations (never a direct two-config quotient) and non-injective
residual refinement.
Observation protocols are compared explicitly: availability and output-tuple
observation have four residuals and profile `(2,2)`, parity coarsening halves
the residual count to 2 while keeping local bits `(1,1)` and requiring
refinement, and silent observation collapses to 1 residual and profile
`(1,1)`. No coarser protocol reads a hidden cut. A six-case locality family,
held-out generated behaviors, a falsifiable `k=3` resource prediction, Round-27
composition calibrations, and an explicit two-component local-guard encoding
of the six-event causal poset are checked. All claims are finite, exact,
signature-relative and bounded; general distributed synthesis undecidability
and classical asynchronous-automata prior art are explicitly acknowledged.

## 1. Model and endogenous order

### 1.1 Signature, local machines and global configurations

A **signature** consists of `k ≥ 1` components (all key instances use `k=2`
or `k=3`), a finite action alphabet `A`, an owner `own(a)` and a nonempty
participant set `parts(a) ⊆ {0,…,k−1}` with `own(a) ∈ parts(a)`. An action is
*private* if `|parts(a)|=1`, and *shared* (communication/commitment) if
`|parts(a)|≥2`.

A **local machine** for component `i` has a finite local state set `S_i`
(represented canonically as `0,…,n_i−1` with initial state `0`; any finite
inhabited state set can be relabeled so without loss), a local output map
`out_i : S_i → O_i`, and for every participating action `a` a partial
deterministic local guard/transition `T_i(a) : S_i → S_i ∪ {⊥}`. A global
configuration is a tuple `c=(c_0,…,c_{k−1}) ∈ ∏ S_i` with initial configuration
`(0,…,0)`. Action `a` is enabled at `c` iff `T_i(a)(c_i)` is defined for every
`i ∈ parts(a)`. Firing `a` updates every participant to its local successor
and leaves all nonparticipants unchanged. A disabled action is a declared
self-loop in the total observation semantics; equivalently, every action word
deterministically produces a configuration trace.

Shared actions are atomic local commitments on their participants, not a
global synchronous step: nonparticipants are untouched, there is no global tick
or scheduler variable, and a sequence of actions derives order solely from
local commitment choices. Communication/synchronization resources are the
declared participant sets, shared action count, and local action tables; they
are reported separately from local state memory. Historical execution position
is the reachable global configuration/downset cut; analyst coordinates such as
length of an input word are derived, not primitive clocks.

### 1.2 Observation protocols

A protocol is a declared map from global configurations to an observation
alphabet. We use:

* `availability(c) = (out_0(c_0),…,out_{k−1}(c_{k−1}), enabled-mask(c))`,
  where each bit of the mask says whether the corresponding action is enabled;
  the mask is explicitly observed/charged by this protocol;
* `outputs(c) = (out_0(c_0),…,out_{k−1}(c_{k−1}))`;
* `parity(c) = (∑_i out_i(c_i)) mod 2` for binary local outputs;
* `silent(c) = 0`.

`outputs`, `parity` and `silent` never access the enabledness mask or any
hidden cut. `availability` is the original finer observation with explicit
enabledness; comparing it to coarser protocols recomputes residual classes and
resource profiles rather than granting an uncharged execution-cut oracle.

### 1.3 Specification and realization

A **finite deterministic Moore specification** `S` over `A` and a protocol
observation alphabet `O` has a finite state set `Q`, initial state `q_0`,
total transition `δ : Q×A→Q`, and output `obs : Q→O`. Its post-action trace from
`q` on word `w` is the sequence of observations after each successive action,
with the current-state output checked separately. A network `N` realizes `S`
if for every finite action word `w`:

1. the observation at the configuration reached from `N.init` by `w` equals
   `S.obs` at the specification state reached from `q_0` by `w`, and
2. the post-action output traces agree.

Residual equivalence of specification states is equality of current output and
all future post-action traces. The reachable residual quotient `S.Quot` is
finite, and quotient observation/transitions are well-defined by the usual
right-congruence argument (formalized in Lean).

## 2. Sound-and-complete refinement criterion

Let `Reach(N)` be the set of global configurations reachable from `N.init` by
finite action words. Call `ρ : Reach(N) → S.Quot` a **refinement abstraction**
if:

* `ρ(N.init) = [q_0]`;
* for every reachable `c`, `obs_N(c) = S.quotObs(ρ(c))`;
* for every reachable `c` and action `a`,
  `ρ(c⋅a) = S.quotStep_a(ρ(c))`.

No injectivity is required: multiple reachable configurations may map to the
same residual class.

**Theorem 2.1 (soundness and completeness; Lean).**
`N` realizes `S` iff a refinement abstraction exists. Soundness is proved by
induction over action words (`realizes_of_refinement`); completeness is proved
by choosing a reaching word for each reachable configuration and showing
residual equivalence is word-independent (`refinementMap_of_realizes`). The
canonical abstraction is surjective onto reachable specification residual
classes (`rhoReach_surjective`).

**Theorem 2.2 (cardinality bounds; Lean).** If `N` realizes `S`, then

`#(reachable residual classes of S) ≤ #Reach(N) ≤ |S_0|·|S_1|`

for two components (`card_reachClass_le_reach`, `card_reach_le_product`). The
left inequality is the central residual-count lower bound; the right inequality
is the naive product upper bound. Neither is sufficient for feasibility under
a fixed signature/local allocation, and equality on the left is not necessary:
the implementation can refine residual classes.

**Theorem 2.3 (non-vacuous refinement instance; Lean).** Take `S_0=S_1=Bool`,
actions `false` private to component 0 and `true` private to component 1,
each component flipping its bit on its own action, and `parity` observation
`xor` of the two local bits. The specification has two parity states toggled
by both actions. The network realizes it (`N_realizes_S`), and the canonical
abstraction `rho` is not injective (`rho_not_injective`). Thus a genuine
reachable implementation refines each parity residual with two configurations.

The Lean module has 41 theorem/lemma declarations, no forbidden proof tokens,
and uses only the standard axioms `propext`, `Classical.choice` and
`Quot.sound`. Its scope is two components, arbitrary finite local state types,
arbitrary action type, and arbitrary observation map; the Python lab covers
two and three components on declared bounds.

## 3. Exact bounded synthesis and independent controls

The exact solver takes a specification, signature, protocol, declared local
output alphabets and state bounds, enumerates all local outputs and partial
tables over participating actions, and tests the refinement criterion. Feasible
profiles record the first canonical witness and a product-BFS behavioral check;
infeasible profiles exhaust all candidates and record `checked`, candidate
count and a SHA-256 digest. Pareto-minimal state-count and bit profiles are
computed among feasible profiles.

An independent module (`experiments/round26_round28/exhaustive.py`) uses a
separate local-table enumerator and direct product-BFS trace equivalence rather
than the refinement map. On the four small declared instances—private parity
flips, output-tuple flips, availability flips and shared toggle parity—the
feasible profile sets agree exactly. On all 1,296 candidates of the `(2,2)`
parity domain, refinement-criterion and direct-BFS verdicts agree on every
candidate (0 mismatches). Six generated hidden-network behaviors (seed 2801,
alternating parity/output protocols) agree between solver and independent
exhaustive enumeration, and every hidden network realizes its derived spec.

## 4. Separation theorem and direct-quotient failure

Consider the parity-flip instance of Theorem 2.3.

**Separation statement (exact finite certificate plus analytic argument).**
The centralized residual count is `R=2`. If action `a` is private to component
0 and toggles global parity, component 0 must change its local output whenever
`a` fires, so `|S_0|≥2`; similarly action `b` private to component 1 forces
`|S_1|≥2`. Independent private flips then produce at least four reachable
configurations, so no realization can have exactly `R=2` reachable
configurations (no direct quotient factorization). Product budgets `(1,2)` and
`(2,1)` attain `R=2` yet are infeasible because their local allocation prevents
the corresponding owner output from changing.

Exact bounded confirmation (declared `n_i∈{1,2}`, binary outputs):

| profile | feasible | candidates checked | witness reachable configs | abstraction |
|---|---:|---:|---:|---|
| `(1,1)` | no | 16 | — | full exclusion digest |
| `(1,2)` | no | 144 | — | full exclusion digest |
| `(2,1)` | no | 144 | — | full exclusion digest |
| `(2,2)` | yes | 593 first / 1296 all | 4 | 2 feasible networks, 0 injective, 2 non-injective refinements |

Pareto-minimal state profile `(2,2)`, bits `(1,1)`. All 1,296 candidates of
profile `(2,2)` were enumerated with direct behavioral checks: exactly 2 are
feasible, both have 4 reachable configurations and non-injective abstraction;
no feasible candidate has reachable count 2.

## 5. Observation protocols and resource predictions

On the two-bit private-toggle family, four protocol specifications are
compared while the physical local machine semantics are identical:

| protocol | residual classes | Pareto state profile | bits | reachable configs | abstraction |
|---|---:|---|---|---:|---|
| availability `(outputs,enabled mask)` | 4 | `(2,2)` | `(1,1)` | 4 | injective |
| outputs | 4 | `(2,2)` | `(1,1)` | 4 | injective |
| parity | 2 | `(2,2)` | `(1,1)` | 4 | non-injective refinement |
| silent | 1 | `(1,1)` | `(0,0)` | 1 | injective |

Thus parity coarsening halves the global residual count (4→2) while leaving
the minimum local memory bits unchanged `(1,1)`, because both private actions
must still change their owner's local output; the saving appears as required
residual-class refinement. Silent observation removes all output distinctions
and drops local memory to `(0,0)`. No coarser protocol inspects the cut; only
the explicitly declared availability protocol observes the enabledness mask.

## 6. Locality/coordination family and held-out predictions

Complete bounded profiles (`n_i∈{1,2}`, binary outputs) for six cases:

* **PrivateToggleBits** (actions private, output tuple): residual 4, profile
  `(2,2)`, reachable 4, injective.
* **PrivateToggleParity** (actions private, parity): residual 2, profile
  `(2,2)`, reachable 4, non-injective refinement.
* **SharedToggleParity** (one shared toggle): feasible `(1,2),(2,1),(2,2)`;
  Pareto state `(1,2),(2,1)`, bits `(0,1),(1,0)`; reachable 2, injective.
* **SharedToggleBits** (one shared toggle of both bits): residual 2, profile
  `(2,2)`, reachable 2 synchronized (product 4 not saturated), injective.
* **PrivateCoordImpossible** (action owned by component 1 must toggle component
  0 output): all four bounded profiles infeasible, full exclusion digests.
* **SharedCoordFeasible** (same coordinating action made shared): feasible
  `(2,1),(2,2)`, Pareto `(2,1)`, bits `(1,0)`.

**Falsifiable resource prediction (held out).** For `k=3` components with one
private action per component, binary outputs and parity observation, a 2-state
parity specification toggled exactly on mask bits `M` has predicted minimal
state profile `(2 if M_i else 1)`, bit profile `(1 if M_i else 0)`, reachable
configuration count `2^{|M|}`, and requires residual refinement iff `|M|>1`.
The prediction was tested on held-out masks `100, 110, 111, 011` generated
after the rule. All observed profiles, bits, reachable counts and refinement
flags match exactly (`2,4,8,4` reachable configurations respectively).

## 7. Six-event causal poset cross-check

The Round-27 six-event downset system (local chains `A0<A1<A2`,
`B0<B1<B2`, cross-message dependencies `A1<B2`, `B1<A2`; 12 downsets, 12
linear extensions) is encoded as a two-component local-guard network. Actions
`A1` and `B1` are shared communication/commitment actions that update receiver
message flags; `A0`, `A2`, `B0`, `B2` are private. Reachable local states
reduce to `7` each (3 bits each); there are 12 reachable global configurations
bijective to downsets; product-BFS behavior equals the downset availability
spec and the refinement criterion passes with injective 12=12 abstraction.
Plain local stage counts alone cannot enforce cross-message guards; the shared
message commitments supply the required local information.

Protocol recount on the same downset transitions: action-labeled `availability`,
`outputs` and `parity` each have 12 residual classes (action inputs still
separate cuts); no-action output trace-language semantics also has 12 classes;
`silent` collapses to 1 residual class with Pareto profile `(1,1)`. This
cross-checks Round-27 downsets/linear extensions and shows the six-event
instance satisfies the Round-28 hypotheses only after explicit shared-message
encoding, which is documented rather than silently assumed.

## 7A. Adversarial counterexamples and criterion hypotheses

An independent adversarial worker confirmed the criterion and supplied four
exact counterexample families, now recomputed in the `adversarial_counterexamples`
check. **C1** (noncommuting private-action parity spec, residual 2, traces
`ab=[0,1,1]`, `ba=[0,1,0]`) is unrealizable at every finite budget because
private updates on disjoint components commute. **C2** (period-3 parity spec,
residual 3, trace `aa=[0,0,1]`) requires at least 3 states on the component
owning `a`: profile `(3,1)` is feasible (2,048 candidates) while `(2,2)` is
infeasible (1,296/1,296 excluded) despite product `4 >= 3`; residual count
does not order distributed product (`P2`: residual 2/product 4 vs `C2`:
residual 3/product 3). **E4** is an availability deadlock spec violating
`mask_c=0 ⇒ quotient stutters`; all bounded profiles are infeasible.
**E5** is the shared-toggle correlation with 2 reachable configs below product
4 and residual 2. E1 enabled-only commutation, E2 dropping observation-mask
matching, and E3 injective/full-product-domain requirements are resolved by
the criterion's all-action commutation, declared observation matching, and
reachable-only non-injective refinement conditions. Full details are in
`notes/round26_round28_adversarial.md`.

## 8. Prior art, limitations and scope

Finite asynchronous automata with distributed alphabets and participant sets
are classical (Zielonka; Mazurkiewicz; Diekert–Métivier; Genest et al.).
Bounded synthesis with per-process size bounds and iterative completeness is
classical (Schewe–Finkbeiner), and general distributed synthesis can be
undecidable (Pnueli–Rosner; Finkbeiner–Schewe). Round-28 does not claim
priority for those ingredients. Its scoped contributions are the explicit
sound-and-complete bounded reachable-refinement abstraction criterion, Lean
formalization with a non-vacuous non-injective instance, exact parity
separation/direct-quotient failure certificates, protocol-indexed local-memory
recomputation without cut access, held-out resource prediction, and local
encoding of the six-event poset. All exhaustive results are bounded
(`n_i≤2` in synthesis controls) and all profiles are signature/protocol
relative. No universal distributed memory law, unbounded decider, physical
spacetime, biological, or agency claim is made.

## 9. Verification and source provenance

The exact lab has 8/8 passing check groups; the Lean module has 41
declarations with standard axioms only; 15 primary-source records, two
fetched-PDF abstract quote hashes, theorem locations where verified, and the
novelty matrix are in `sources/round26/round28/source_validation.json` and
`notes/round26_round28_sources.md`. The full report is
`notes/round26_round28_report.md`; claims are `R28DST-01`…`R28DST-12`.
Historical Round-26/Round-27 checkers and `REPRO_JOBS=16 bash
tools/reproduce.sh --quick` are required gates.

## Selected references

1. W. Zielonka, *Notes on finite asynchronous automata*, RAIRO ITA 21(2)
   (1987), 99–135, DOI 10.1051/ita/1987210200991.
2. B. Genest, H. Gimbert, A. Muscholl, I. Walukiewicz, *Optimal Zielonka-Type
   Construction of Deterministic Asynchronous Automata*, ICALP 2010, DOI
   10.1007/978-3-642-14162-1_5.
3. A. Mazurkiewicz, *Trace theory*, LNCS 255 (1987), DOI
   10.1007/3-540-17906-2_30.
4. V. Diekert and Y. Métivier, *Partial Commutation and Traces*, Handbook of
   Formal Languages 3 (1997), DOI 10.1007/978-3-642-59126-6_8.
5. A. Pnueli and R. Rosner, *On the synthesis of a reactive module*, POPL
   1989, DOI 10.1145/75277.75293.
6. A. Pnueli and R. Rosner, *Distributed reactive systems are hard to
   synthesize*, FOCS 1990, DOI 10.1109/FSCS.1990.89597.
7. B. Finkbeiner and S. Schewe, *Uniform Distributed Synthesis*, LICS 2005,
   DOI 10.1109/LICS.2005.53.
8. S. Schewe and B. Finkbeiner, *Bounded Synthesis*, ATVA 2007, DOI
   10.1007/978-3-540-75596-8_33.
9. P. Madhusudan and P. S. Thiagarajan, *Distributed Controller Synthesis for
   Local Specifications*, CONCUR 2001, DOI 10.1007/3-540-48224-5_33.
10. D. Brand and P. Zafiropulo, *On Communicating Finite-State Machines*,
    JACM 30(2) (1983), DOI 10.1145/322374.322380.
