# Unbounded Finite-Memory Distributed Realization for the Availability Protocol

*Round 29 working manuscript. Additive to preserved Rounds 1–28; baseline
`29b4bd08b512757b45bec5749a9828008a99b7d5`.*

## Abstract

We develop a constructive theory of unbounded finite-memory realization for
the Round-28 availability protocol with arbitrary finite component count
`k ≥ 2`, private actions and explicitly shared communication/commitment
actions. Local guards are partial, readiness is conjunctive, disabled actions
self-loop, and local updates depend only on local state and the committed
action. From successful commitment-history projections we construct finite
sets of compatible residual classes per component. We prove a necessary and
sufficient criterion for finite realization without supplied memory budgets,
prove a `2^r` local-state cutoff and a state-substitution (component-
replacement) theorem, and formulate the resulting finite exact Pareto
procedure. Output consistency, compulsory acceptance of successful actions,
collective refusal of disabled shared actions, and reachable-only refinement
are accounted for explicitly. We implement deterministic decision, synthesis,
Pareto minimization and independent certificates; prove the exact six-event
availability Pareto profile `[6,6]` (bits `[3,3]`) using a general local cover
lower bound over all 26 I-closed output/private-readiness-consistent subsets
and a verified 6×6 witness, dominating Round-28 `[7,7]`; cross-check generated
feasible/infeasible and k=3 availability cases against independent bounded
exhaustive synthesis; and show experimentally and analytically which proof
steps depend on observing enabledness. Lean formalizes the arbitrary-k
view-set construction, `2^|R|` state-space cutoff, canonical network trace
realization from the view criterion, and a nonvacuous shared-action instance
with local readiness but collective refusal. All claims are finite,
availability-protocol relative and scoped; classical asynchronous automata,
trace theory and distributed/bounded synthesis prior art is acknowledged.

## 1. Model and endogenous order

Fix finite component set `ι` (`|ι|=k ≥ 2`), finite residual set `R`, finite
action set `A`. Each action `a` has participant set `parts(a) ⊆ ι`, nonempty;
private actions have one participant, shared commitment/communication actions
have at least two. Component `i` has finite local state set `S_i`, initial
state, local output map `out_i:S_i→O_i`, and partial local transition
`T_i(a):S_i ⇀ S_i` for actions with `i∈parts(a)`. A global configuration is
`c=(c_i)∈∏S_i`. Action `a` is enabled at `c` iff all participants have local
successors; firing updates participants and leaves nonparticipants unchanged.
A disabled action is a declared global self-loop. There is no global clock,
simultaneous global update, or scheduler state: a run is given by an action
word, and all execution order is derived from local commitment order.
Observation under the availability protocol is
`obs(c)=(out_i(c_i))_{i∈ι}, enabled-mask(c))`, where the enabled mask is an
explicit observation bit per action, not hidden access to a cut. Physical local
memory `|S_i|` is counted separately from shared action tables/participants,
historical reachable configurations and analyst word length.

A finite deterministic availability specification is a finite residual system
`S=(R,q0,nxt,mask,obs)` where `mask_a(q)∈{0,1}` observes global availability,
`obs_i(q)` observes component outputs, and `nxt(a,q)` is the total transition
(disabled actions must be observationally self-loops). Realization means that
for every finite action word the network configuration output tuple and enabled
mask equal the specification observation and the observable action-word traces
agree. An implementation may reach multiple network configurations mapping to
one specification residual class (reachable-only refinement); it is never
granted global residuals, execution cuts, failed attempts, or a scheduler.

## 2. Successful histories and compatible residual sets

A word `w=a_0…a_{n−1}` is **successful** from `q` if each action is enabled
at the residual reached by its prefix; disabled attempts are not commitments.
Define the successful commitment sequence `committed(q,w)` recursively by
appending `a` only when `mask_a(q)=1` and continuing at `nxt(a,q)`, otherwise
continuing at `q` (disabled stutter); define the local projection
`proj_i(w)=filter_{a:i∈parts(a)} w`.

For component `i` and word `w`, define the **compatible residual set**

`View_i(w) = { q' ∈ R : ∃ w', Successful(q0,w') ∧ run(q0,w')=q' ∧
proj_i(committed(q0,w')) = proj_i(committed(q0,w)) }`.

This is derived solely from the specification and the local projection of
successful commitment history; it is not given by an execution cut or global
residual oracle. It is finite and a subset of `R`. We write `X0_i=View_i(ε)`
(the `i`-closure of `{q0}` under successful actions not involving `i`), and for
action `a` involving `i` define the local set transition

`step_i(X,a) = cl_i({ nxt(a,q) : q∈X, mask_a(q)=1 })`,

where `cl_i` is closure under successful actions not involving `i`. For
`a` not involving `i`, local state is unchanged. The guard at compatible set
`X` is **forced** by availability: `ready_i(a,X)` holds iff there exists
`q∈X` with `mask_a(q)=1`. Intuitively, if `X` contains a residual where `a`
is globally enabled, then at any configuration whose local view yields `X` and
that residual, compulsory acceptance forces participant `i`'s local guard to
be defined; if `X` has no such residual, setting the guard undefined is safe
and only strengthens collective refusal. `View_i(w)` is closed under
nonparticipant successful actions by definition.

### 2.1 Necessity of the compatibility conditions

**Lemma 1 (output consistency).** In any realization, if `q,q'∈View_i(w)`,
then `obs_i(q)=obs_i(q')`.

*Proof.* Both residuals are reached by successful global histories with the
same `i`-projection. Because local transitions depend only on local state and
committed actions involving `i`, and actions not involving `i` leave `i`'s
local state unchanged, both histories leave component `i` in the same local
state `s`. Its local output is fixed, and realization requires local output to
equal `obs_i` at every reached residual; hence equal. ∎

**Lemma 2 (compulsory acceptance and collective refusal).** In any
realization, for every reachable history `w` and action `a`,
`mask_a(run(q0,w)) = 1` iff every participant `i` is locally ready on
`View_i(w)`, i.e. `View_i(w)` contains a residual where `mask_a=1`.

*Proof.* If the observed mask is 1, the global action is enabled, so every
participant guard is defined at its current local state; by Lemma 1 and the
projection property, the current local state is associated with the whole
compatible set, hence the set contains the current residual with mask 1. For
the converse, if all participants' compatible sets contain mask-1 residuals,
then in any realization each participant's local guard at the current local
state is defined (each set's witness residual can be reached with the same
local view; compulsory acceptance at that configuration forces that guard).
Therefore the action would be globally enabled and the availability mask at
`w` would be 1; since the observed mask is `mask_a(run(q0,w))`, it must be 1.
If an action is disabled, at least one participant's guard is undefined,
giving collective refusal even when some other participant is locally ready. ∎

**Lemma 3 (disabled stutter).** If `mask_a(q)=0` then `nxt(a,q)=q` in the
specification residual quotient.

*Proof.* In any realization a disabled action is globally self-looping and
changes no local state. Residue after the failed attempt is therefore the same
configuration/residual class; a specification residual quotient whose
transition moved to a different class would be observationally distinguishable
from the realization, contradicting availability observation equality. ∎

**Lemma 4 (reachable-only refinement).** Any realization `N` with refinement
map `ρ:Reach(N)→R/≈_spec` induces for each local state `s` a compatible set
`C_i(s)={ρ(c): c reachable in N, c_i=s}` which is I_i-closed, has constant
component output and constant private-action readiness, has initial local set
containing `X0_i`, and satisfies `step_i(C_i(s),a) ⊆ C_i(T_i(a)(s))` when the
action fires. Conversely, if a finite family of compatible sets satisfies these
local conditions and the reachable tuple guard/criterion conditions, canonical
local tables using `ready_i`, outputs and transitions `X ↦ step_i(X,a)` realize
the specification. (Proof: induction on successful actions using Lemmas 1–3;
the refinement map need not be injective and is required only on reachable
configurations.) ∎

### 2.2 Sufficient criterion and canonical realization

**Theorem 1 (availability compatible-set criterion).** A finite availability
specification is realizable without memory budgets iff there exists a finite
family of compatible-set local machines (equivalently the canonical
`View_i(w)` construction) satisfying: (i) disabled stutter; (ii) constant
component output on every reachable compatible set; (iii) availability guard
equivalence `mask_a(q)=1 ⇔ ∀i∈parts(a), ready_i(a,View_i(w))` on every
reachable history and (iv) local set update
`View_i(w a)=step_i(View_i(w),a)` for successful participant actions and
unchanged otherwise. The canonical machine with local states `X∈View_i(·)`,
outputs `obs_i(X)`, forced guard `ready_i(a,X)` and transition `step_i(X,a)`
then realizes the specification.

*Proof.* Necessity follows from Lemmas 1–4 and the projection definition of
`View_i`: if a participant action commits, appending it to the commitment
history changes the local projection by that action; closure under
nonparticipant successful actions yields `step_i`, and disabled/stuttering
actions leave projections unchanged. Sufficiency follows by induction on
successful actions: the canonical local state is `View_i(w)`; Lemma 2 gives
enabled mask equality; Lemma 1 gives output equality; when an action is
enabled all participant guards are defined and the local update produces
`View_i(w a)`; when disabled collective refusal leaves every local state
unchanged and stutter preserves the residual. Hence all action-word traces
match. The refinement map from reachable canonical configurations to residual
classes is surjective and may be noninjective (reachable-only refinement). ∎

## 3. Cutoff and component-replacement theorem

**Theorem 2 (`2^r` cutoff).** If a finite realization exists for a
specification with `r=|R|` reachable residual classes, then one exists in
which every component has at most `2^r` local states. The canonical local state
space is the finite set `Finset R` of all subsets of residuals, whose cardinal
is `2^r`; Lean proves `local_state_space_card`.

*Proof.* The compatible-set construction of Theorem 1 uses only subsets of
`R`. Therefore the number of distinct compatible sets per component is at
most `2^r`. Components with unreachable local states may restrict to reachable
ones; any nonempty compatible set is an element of `Finset R`. ∎

**Theorem 3 (single-component replacement without increasing other budgets).**
Suppose `N` is a finite realization with refinement map. For any component
`j`, replacing its local machine by the canonical view-set machine for `j`
(using at most `2^r` states) and keeping every other component's states,
table, outputs and budget unchanged yields a realization of the same
specification.

*Proof.* Fix a successful action history `w`. Other components in the combined
network see the same sequence of committed actions as in `N`; by induction on
`w`, when a specification action is enabled it is enabled in `N` and all old
other guards are defined. The new component `j` has guard `ready_j(a,View_j(w))`;
if the action is globally enabled in the specification, the current residual
`q` lies in `View_j(w)` and `mask_a(q)=1`, so the new guard is true and the new
local state advances to `View_j(w a)=step_j(View_j(w),a)`. If the action is
disabled globally, the old network had at least one participant refusing. If
that refusal was not `j`, the same other participant still refuses in the
combined network. If `j` refused in `N`, then no configuration with the same
j-local state (and hence same j-compatible set) could have had `a` enabled;
otherwise compulsory acceptance at that configuration would have forced j's
old guard true. Thus `View_j(w)` contains no mask-1 residual, so the new guard
`ready_j` is false as well. Hence masks and outputs match at every step and
the combined network realizes the specification. ∎

## 4. Unrestricted Pareto procedure and certificates

By Theorems 2–3, every Pareto-minimal profile `(n_1,…,n_k)` satisfies
`1≤n_i≤2^r` for every `i`. Thus the following is an exact finite unrestricted
Pareto-frontier procedure for arbitrary finite `k` and availability
specification: enumerate every profile `n_i∈[1,2^r]`; for each component
enumerate all local output functions `n_i→O_i` and all partial local tables
over participating actions; check availability behavior by deterministic
product-state exploration; collect feasible profiles and return componentwise
minimal state and `ceil(log2 n_i)` profiles. This procedure is implemented by
`general_pareto_by_cutoff` (with a small calibration run on `r=1`); its
worst-case size is exponential in `r` and the action arity, but finiteness and
completeness follow from the proved cutoff/replacement theorem, not from a
heuristic.

For a concrete lower bound we use a stronger **local cover lower bound**,
which avoids the matrix-merger/partition assumption flagged by the audit.
Any local state in any realization has a compatible residual set
`C_i(s)⊆R` that is nonempty, I_i-closed, output-constant and
private-readiness-constant; the family of all such sets associated with a
component must cover `R`, one member must contain `X0_i`, and for every
`X` and participating action `a` with nonempty `step_i(X,a)` some family
member `Y` must contain `step_i(X,a)` (target containment). Conversely, local
tables with these families and forced guards can be tested by the criterion.
For six-event, each component has exactly 26 candidate closed subsets; an
exhaustive enumeration of all families up to size 5 checks
`26+325+2600+14950+65780 = 83681` families per component with zero valid
families; size 6 has five valid families per component. Candidate residual
masks, initial-closure masks, action step masks, counts and digests are
persisted in `results.json` under `certificate_data`; the standalone
`tools/check_round26_round29_cover.py` rechecks the entire exclusion from
those certificate fields without importing the synthesis lane. A persisted
6×6 witness is verified by product BFS and the refinement criterion; hence
the exact Pareto state profile is `[6,6]` and bit profile `[3,3]`. The
canonical-block partition search (all `Bell(7)=877` partitions per component)
independently yields feasible profiles `[[6,6],[6,7],[7,6],[7,7]]`, with
Round-28 `[7,7]` dominated.

## 5. Coarser protocol and mask dependence

E4 availability deadlock (`q0` mask c=1, `q1` mask c=0, action c toggles
residuals) violates Lemma 3 disabled stutter; the criterion reports
`disabled_not_stutter` and exhaustive bounded synthesis finds no realization.
Projecting the same specification to outputs-only (drop enabledness mask)
collapses both states to one residual class (constant local outputs), with a
trivial `(1,1)` realization. Thus disabled-action stutter, the collective-
refusal AND equation, and forced `ready_i(a,X)` guards all depend on observing
enabledness; under coarser observation these steps are unavailable and the
problem changes qualitatively. For six-event, action-labeled
availability/outputs/parity all have 12 residual classes (action inputs still
separate cuts), no-action output trace language also 12, silent 1; no coarser
protocol accesses the cut.

## 6. Parametric private parity law and protocol qualification

**Theorem 4 (private-owner parity law).** Let `k≥2`. Suppose action `a_i` is
private to component `i`, local outputs are binary and the observation is the
xor/parity of local outputs (scalar parity protocol). For a specification with
two residual classes (parity toggled by every `a_i`), any realization has
`|S_i|≥2` for every component and at least `2^k` reachable global
configurations, while the central residual quotient has 2 states; the minimal
state profile is `(2,…,2)` and minimal product `2^k`.

*Proof.*  Action `a_i` changes global parity from an initial/reachable
configuration. If `|S_i|=1`, component `i` has no local state change and no
other participant is updated by private `a_i` (nonparticipants unchanged), so
parity cannot change—contradiction. Thus every `|S_i|≥2`. Firing each private
action changes the corresponding local output (otherwise parity could not
toggle from all components' initial parity configurations), so the
`2^k` parity patterns of component-local bits are reachable (or at least each
component has two distinguishable output states, giving `∏2=2^k` configurations
by independent private action words); minimality follows from the explicit
`2`-state-per-component toggle witness. ∎

The scalar parity observation lacks component outputs and enabled masks, so
this family does not satisfy the Round-29 availability hypotheses and is kept
protocol-qualified. Round-28 committed data verify k=2 (`[2,2]`, reach 4) and
k=3 mask111 (`[2,2,2]`, reach 8); the lab constructs/verifies a k=4 witness
(`[2,2,2,2]`, reach 16). C2 (period-3 private action `a` on component 1 and
identity `b` on component 2) has residual count 3, profile `(3,1)` feasible
(2048 candidates) while `(2,2)` is infeasible with all 1296 candidates
excluded despite product `4≥3`; even `(2,100)` fails because the cycling
component alone needs 3 states. Thus centralized residual count does not
order distributed product (P2 residual2/product4 vs C2 residual3/product3).

## 7. Cross-checks and held-out cases

The criterion agrees with independent Round-28 bounded exhaustive synthesis on
fixed E5 availability-lift `(2,2)`, E4 deadlock (empty), two-private-flip
`(2,2)`, a fixed 3-residual shared-action case where component A is locally
ready at mask0 residual q1 while component B refuses (`[[1,3],[2,3]]`
bounded profiles), six generated nontrivial feasible availability networks
(seed 2901, Q≥2), three generated infeasible stutter-violating availability
specs (criterion false, bounded feasible empty), and two generated k=3
availability networks exhaustively checked over `(2,2,2)` profiles. The
replacement test uses an 8-cycle component with all 8 states reachable; the
other component's `LocalChoice` is kept bit-for-bit unchanged at 2 states;
canonical replacement to 2 states preserves realization for both networks.
The general cutoff procedure small-run calibration and standalone cover
certificate complete the certificate set.

## 8. Lean formalization scope

`proofs/lean_mathlib/round26_metadata/Round29/CausalAvailabilityRealization.lean`
contains 7 declarations for arbitrary finite component/residual/action types:
`viewSet_subset`; `successful_mem_viewSet` (successful-history residual belongs
to each view set); `local_state_space_card` (`Finset R` has `2^|R|` states);
`outLocal_view`; `netRun_view` (canonical netRun state equals view sets);
`viewCriterion_realizes` (actual availability trace realization from
`ViewCriterion`: stutter, run_mem, output consistency, ready equivalence,
part/nonpart/disabled view-update laws); and
`shared_mask0_collective_refusal` for C3, a 3-residual shared-action explicit-witness instance (`VS` is an explicit local-set witness matching the true `viewSet` at mask0 residual q1; the q2 value in `VS` is an explicit witness set, not claimed as the full derived view set) where A is locally ready at mask0 residual q1 while B refuses. The module
compiles directly; no `sorry/admit/native_decide/unsafe/axiom`; only standard
axioms `propext`, `Classical.choice`, `Quot.sound`. Its scope is explicitly
sufficiency from ViewCriterion plus concrete instance/cutoff/view-set lemmas;
necessity and view-update laws are proved in this manuscript, not in Lean, and
full Lean replacement/necessity automation remains future work.

## 9. Prior art, novelty and preservation

Classical finite asynchronous automata (Zielonka 1987; Zielonka 1989/1995;
Genest–Gimbert–Muscholl–Walukiewicz 2010), trace projections and syntactic
congruences (Mazurkiewicz 1987; Diekert–Métivier 1997), distributed synthesis
undecidability (Pnueli–Rosner POPL/FOCS 1989/1990; Finkbeiner–Schewe 2005),
bounded synthesis (Schewe–Finkbeiner 2007), local-specification synthesis
(Madhusudan–Thiagarajan 2001) and communicating machines (Brand–Zafiropulo
1983) are fully acknowledged; `sources/round26/round29/source_validation.json`
records exact DOIs/URLs, fetched-PDF quote hashes/theorem locations and
caveats. Round-29 scoped contributions are the explicit availability view-set
criterion/accounting, `2^r` cutoff and replacement proof, finite exact Pareto
procedure with self-contained cover certificate/verifier, exact six-event
`[6,6]` correction, mask-dependence comparison, generated/k3 cross-checks, and
Lean realization/cutoff/shared-refusal formalization. No priority, unbounded
decidability, physical-spacetime, biological or agency claim is made. Root
historical `claims.tsv` remains byte-identical; all new files are additive and
verified by Round-26/27/28/29 checkers and `REPRO_JOBS=16 bash
tools/reproduce.sh --quick`.

## References (selected)

[1] Zielonka 1987, DOI 10.1051/ita/1987210200991. [2] Genest et al. 2010,
DOI 10.1007/978-3-642-14162-1_5. [3] Mazurkiewicz 1987, DOI
10.1007/3-540-17906-2_30. [4] Diekert–Métivier 1997, DOI
10.1007/978-3-642-59126-6_8. [5] Pnueli–Rosner POPL 1989, DOI
10.1145/75277.75293; FOCS 1990, DOI 10.1109/FSCS.1990.89597. [6]
Finkbeiner–Schewe 2005, DOI 10.1109/LICS.2005.53. [7] Schewe–Finkbeiner 2007,
DOI 10.1007/978-3-540-75596-8_33. [8] Madhusudan–Thiagarajan 2001, DOI
10.1007/3-540-48224-5_33. [9] Brand–Zafiropulo 1983, DOI
10.1145/322374.322380.
