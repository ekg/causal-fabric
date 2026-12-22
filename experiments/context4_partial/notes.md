# Round 4 lane 2 — Partial-observation / don't-care contextual minimization

Status labels: **proved**, **independently reproduced**, **numerically supported**,
**conjectural**, **refuted**.  All finite-scope claims list their exact domain.

Lane files:
- `experiments/context4_partial/semantics.py` — declared model, free-DC
  compatibility, simulation checks, undefined/abort semantics.
- `experiments/context4_partial/algorithms.py` — exact closed-cover,
  partition-quotient, quotient-of-region, brute-force replacement algorithms.
- `experiments/context4_partial/witnesses.py` — fixtures, exhaustive finite
  checks, graph-coloring hardness family, sanity limits.
- `experiments/context4_partial/run_all.py` — regenerates `results.json`.
- `experiments/context4_partial/results.json` — machine-readable tables and
  certificates.
- `tests/test_context4_partial.py` — regression/checker tests.

Reproduce:
```bash
python3 -m experiments.context4_partial.run_all
python3 -m pytest tests/test_context4_partial.py -q
```
The current run builds in under 1 s and writes deterministic `results.json`.

---

## 1. Declared model and exact semantics

All objects are finite, deterministic, synchronous, and **open-loop** (one
environment state, no feedback or hidden environment state).

### 1.1 Region and partial-observation context

A region `R` is a total Mealy machine `(Q, A, B, δ, λ, I)` with nonempty state
set `Q`, interface inputs `A`, raw outputs `B`, total `δ: Q×A→Q`, total
`λ: Q×A→B`, nonempty initial set `I ⊆ Q`.

A context `E_PO = (A_E, μ)` has:
- `A_E ⊆ A` the finite set of environment-supplied inputs (possibly empty);
- `μ: B → L ∪ {DC}` an observation map, where `L` is a set of observed labels
  and `DC` means **unobserved / free**;
- horizon implicitly unbounded (all finite nonempty words over `A_E`), and no
  environment state or feedback.

The **induced partial contextual specification** `S(R,E_PO)` has states equal
to states reachable from `I` under `A_E` (specified transitions), inputs `A_E`,
transition `δ` restricted to those states, output
`λ_E(s,a) = μ(λ(s,a)) ∈ L ∪ {DC}`, and initial set `I`.

### 1.2 Three entry kinds (do not conflate)

1. **Specified** concrete output `b∈L` or total transition `δ(s,a)=s'`.
2. **Free don't-care** `DC`: an entry of a partial specification imposing **no
   constraint at all**.  A free output accepts any concrete output.  A free
   transition accepts any successor and imposes **no successor-state
   compatibility requirement** (this is a simulation/wildcard semantics:
   specified behavior is only constrained along traces of specified entries).
3. **Missing / undefined** `UNDEF`: an **observable abort**.  In
   `PartialTransitionMachine`, a run that reaches `UNDEF` emits the
   distinguished outcome `ABORT` and stops.  A replacement must abort on
   exactly the same histories and agree on outputs before the abort.  Missing
   is therefore not a wildcard and does not produce cover/overlap gains.

An observation map `μ` can produce kind 2 (`DC`) from a total region; total
regions never induce kind 3.  Kind 3 is analyzed separately on partial machines
(`undefined_vs_dontcare` fixtures).

### 1.3 Replacement classes and cost

- **Arbitrary replacement**: any total deterministic Mealy machine `R'` with
  the same interface (full input alphabet `A`, raw outputs `B` in the context
  model; or the spec's output alphabet in the direct model), a declared initial
  map `ι: I_S → initial(R')`, and compatibility/simulation from every initial
  state over all words.
- **Partition quotient of the induced spec**: a partition of the reachable
  spec states into nonempty pairwise-compatible blocks, each block closed under
  specified transitions into a single next block (free transitions ignored).
  One replacement state per block.
- **Full-interface quotient of `R`** (Round-3 `quotient-of-R` class): a Mealy
  congruence of the **complete** `R` interface (all inputs `A`, exact raw
  outputs `B`), then cost counts quotient states reachable in the coupled
  product from the quotient initial classes under `A_E`.

Cost unit: number of **reachable replacement states** in the coupled product
from the declared initial map (for the open-loop context, from the mapped
initial states following `A_E`).  Persistent bits are `ceil(log2(states))`,
with 0 bits for one state.

Always:
\[
  C_{\mathrm{arb}} \le C_{\mathrm{part}} \le C_{\mathrm{quotR}} .
\]
Proof: every compatible partition congruence is a closed cover; every full
Mealy congruence of `R` restricts on the reachable states of `S(R,E_PO)` to a
compatible partition congruence (exact raw outputs equal imply observed labels
equal; congruence descends).

---

## 2. Paull–Unger closed-cover theorem for the declared free-DC model

**Theorem 2.1 (closed cover = minimum arbitrary replacement).**
Let `S` be a finite `DontCareSpec` (total transitions or free `DC` transitions,
free/specified outputs, nonempty initial set).  Let `Q_R` be states reachable
from `I` via specified transitions.  Then the minimum number of reachable
states of any total deterministic Mealy replacement compatible with `S` from
every initial state equals the minimum size of a **closed cover** of `Q_R` by
pairwise-compatible sets:
- every `s∈Q_R` lies in some block;
- every block is a clique in the compatibility relation `~` (greatest fixed
  point: specified outputs agree, and both-specified transitions lead to
  compatible targets; a `DC` output or transition on either side imposes no
  constraint);
- for every block `C` and input `a`, the set
  `δ(C,a) = {δ(s,a) : s∈C, δ(s,a)` specified`}` is empty or contained in some
  block of the family.

**Proof.**
*(Cover → replacement)* Given a closed cover `C_1,…,C_k`, define a total
machine `T` with states `1..k`.  On block `C_i` and input `a`, all specified
outputs among members agree (pairwise compatibility); set `λ_T(i,a)` to that
value if present, else an arbitrary output.  For transitions, if `δ(C_i,a)` is
nonempty, pick any `j` whose block contains it and set `δ_T(i,a)=j`; if empty,
pick any block (e.g. 1).  Map each initial state `s0∈I` to any block containing
it.  Define the relation `ρ` containing `(s,i)` whenever `s∈C_i` and every
initial `(s0,ι(s0))`.  For `(s,i)∈ρ` and input `a`: if `λ_S(s,a)` is specified,
it equals `λ_T(i,a)` (consistency of block `C_i`); if `δ_S(s,a)` is specified,
then `δ_S(s,a)∈δ(C_i,a)⊆C_j` for the chosen `j`, so `(δ_S(s,a), δ_T(i,a))∈ρ`;
if `δ_S(s,a)=DC` there is no successor requirement.  Thus `T` is compatible
with `S`, and every block is reachable?  A block not reachable from the mapped
initial blocks can be deleted without uncovering `Q_R` (the simulation along
each reachable word lands in a reachable block containing the reached state);
cost is therefore at most `k`, in fact equal for a minimal cover.

*(Replacement → closed cover)* Let total `T` with initial map `ι` be
compatible with `S`.  Let `U` be the set of `T`-states reachable from
`ι(I)` under `A_E` (all spec inputs).  Define the greatest simulation relation
`ρ` on `Q_R × U` by the same clauses; compatibility means all initial pairs
`(s0,ι(s0))` lie in `ρ`.  For `u∈U` put
`C_u = {s∈Q_R : (s,u)∈ρ}`.  Discard empty `C_u`.  The nonempty sets cover
`Q_R`: if `s` is reachable by specified word `w` from some `s0∈I`, then
`(s, δ_T(ι(s0),w))∈ρ` by induction along the simulation.  Each `C_u` is
pairwise compatible: if `s,t∈C_u` and both have specified outputs on `a`,
both equal `λ_T(u,a)`; if both have specified transitions on `a`, both pairs
`(δ_S(s,a), δ_T(u,a))` and `(δ_S(t,a), δ_T(u,a))` lie in `ρ`, hence both
targets lie in `C_{δ_T(u,a)}` and are compatible by coinduction.  Closure: for
`C_u` and input `a`, every specified `δ_S(s,a)` satisfies
`(δ_S(s,a), δ_T(u,a))∈ρ`, so `δ(C_u,a) ⊆ C_{δ_T(u,a)}`; since `u` is
reachable and all interface inputs are in `A_E`, `δ_T(u,a)∈U`.  The family
has at most `|U|` sets.  ∎

The theorem is stated for the declared simulation/wildcard semantics of `DC`
transitions.  It does not claim any result for a different semantics in which an
unspecified transition is completed to a state whose future specified behavior
must then be tracked; such a semantics would require an extra completion choice
and is outside this lane.

**Finite corroboration (independently reproduced).**
`exhaustive_closed_cover_checks` in `results.json` enumerates every 1-input,
binary-specified-output `DontCareSpec` on `n` states with all states initial:
- `n=2`, total transitions: 36 specs; `n=2`, free `DC` transitions allowed: 81;
- `n=3`, total transitions: 729 specs; `n=3`, free `DC` transitions allowed: 1728.
For every spec, the constructed closed-cover replacement validates
(`constructed_replacement_invalid=0`), the closed-cover minimum equals the
minimum found by exhaustive enumeration of **all** total Mealy replacement
tables (`cover_bruteforce_min_mismatches=0`), and `C_arb ≤ C_part` has zero
violations.  The enumeration is independent of the cover solver (no closed-cover
structure is assumed in the brute-force check).

---

## 3. When arbitrary replacement beats quotients

### 3.1 Characterization

**Proposition 3.1 (transitive compatibility collapses the cover gap).**
If the compatibility relation `~` on `Q_R` is transitive (hence an equivalence
relation), then every minimal closed cover has the same size as the minimal
partition quotient: `C_arb = C_part`.

*Proof.*  A compatible set is contained in a single `~`-class.  Each class
contains at least one cover block (to cover its states), so any closed cover has
at least as many blocks as there are classes.  Conversely, each `~`-class is
itself pairwise compatible; and if `p~q` with specified transitions on `a`,
then `δ(p,a) ~ δ(q,a)` by definition, so the class's specified successors all
lie in a single `~`-class.  The classes therefore form a closed partition of
size equal to the number of classes.  Hence `C_arb = C_part`. ∎

Strict `C_arb < C_part` requires non-transitive compatibility together with
closure preventing any same-size partition; the 3-state witness below is the
smallest such machine on the declared 1-input binary-output domain.

The second inequality `C_part < C_quotR` comes from the context restriction
itself: a full-interface congruence of `R` must preserve raw distinctions that
`A_E` or `μ` can never expose.  Thus:
- `C_arb < C_part`: free-don't-care/non-transitive compatibility (closed cover
  may overlap);
- `C_part < C_quotR`: contextual input/observation restriction of a total region
  (a compatible partition of the induced spec may merge states that are
  distinct on the full raw interface);
- both can occur together (the 3-state witness has `2 < 3 = 3`).

### 3.2 Smallest non-partition free-don't-care witness (3 states)

Direct spec `S3` (also induced by total `R3` and partial-observation context
`E3`; see `results.json["witness_3state"]`):
- states `{0,1,2}`, input `{a}`, specified outputs `{0,1}`, initial `(0,1)`;
- transitions: `0→0`, `1→2`, `2→1`;
- outputs: `λ(0,a)=DC`, `λ(1,a)=0`, `λ(2,a)=1`.

Compatibility fixed point: `0~1`, `0~2`, and `1≁2` (witness word `(a)`).
Minimum closed cover: size **2**, unique cover `{0,1}, {0,2}`:
- `{0,1}` is compatible; `δ({0,1},a) = {0,2} ⊆ {0,2}`;
- `{0,2}` is compatible; `δ({0,2},a) = {0,1} ⊆ {0,1}`.

Explicit 2-state total replacement `T` (validated by simulation over all words;
`check_spec_replacement` and context check both return `ok=True`):
- states `{A=0, B=1}`, input `a`, outputs `{0,1}`;
- `δ(A,a)=B`, `λ(A,a)=0`; `δ(B,a)=A`, `λ(B,a)=1`;
- initial map `0↦A, 1↦A`, initial set `{A}`; both replacement states are
  reachable and persistent cost is **1 bit**.
From state 1 the spec specifies `0,1,0,1,…`; `T` from `A` produces exactly that;
from state 2 (`1,0,1,…`) `T` from `B` matches after the first step; from state 0
all outputs are `DC`, so every concrete trace is accepted.

Why no partition quotient of size 2 exists (all 5 partitions checked; 4 with
≤2 blocks fail):
- 1 block `{0,1,2}`: incompatible pair `(1,2)` (word `(a)`);
- `{0,1}|{2}`: block `{0,1}` transitions split — `0→0∈{0,1}`,
  `1→2∈{2}` — so not a congruence;
- `{0,2}|{1}`: block `{0,2}` transitions split — `0→0∈{0,2}`,
  `2→1∈{1}` — so not a congruence;
- `{0}|{1,2}`: incompatible block `{1,2}`.
Thus `C_part = 3` (2 bits), and the full-interface quotient of the total region
`R3` is also 3 (2 bits; `R3` has three distinct raw outputs on its only input,
so the only full congruence is the identity).

**Minimality (proved + finite exhaustive corroboration).**
- `n=1`: only one state, `C_arb = C_part = C_quotR = 1`; no gap.
- `n=2`: if a closed cover has size 1, its single block is the whole state set,
  which is compatible and automatically closed under total transitions; hence
  the one-block partition is a valid partition quotient, so no strict gap.  A
  cover of size 2 cannot be smaller than the identity partition quotient of
  size 2.  Exhaustively checked over all 36 total-transition and 81 free-
  transition 2-state specs: 0 gaps.
- `n=3` (1 input, binary specified outputs, all states initial): exactly 6 of
  729 total-transition specs (and 6 of 1728 free-transition specs) have
  `C_arb < C_part`; all 6 are isomorphic under state relabeling to `S3`
  (canonical-form count 1).  Hence on this declared finite domain `S3` is the
  unique smallest witness up to isomorphism.  No claim is made here about
  3-state machines with larger output alphabets or more inputs beyond the
  explicit context lift below.

The independent raw brute-force enumeration over all total replacements shows
no 1-state replacement (2 candidates for direct spec; 3 raw-output candidates
for the context version) and finds a 2-state one; `results.json` records
`examined_by_k` counts `{1: 2, 2: 16}` (direct) and `{1: 3, 2: 36}` (raw
context).

### 3.3 Smallest raw-region contextual witness (2 states)

A total 2-state region already admits `C_arb = 1 < C_quotR = 2`; a 1-state
region cannot (identity quotient is the only one).  Two variants are recorded:
1. **Hidden output (partial observation)**: `R` has states `{0,1}`, input `a`,
   outputs `{0,1}`, self-loops, `λ(0,a)=1` (hidden: `μ(1)=DC`),
   `λ(1,a)=0` (observed `μ(0)=0`), initial `{0,1}`.  Induced spec:
   state 0 output `DC`, state 1 output `0`, both self-loops.  Both states are
   compatible; one block is a closed cover and a valid partition quotient
   (`C_arb = C_part = 1`, 0 bits), with explicit 1-state raw replacement output
   raw `0` (initial map both to 0).  But `R`'s raw outputs differ on input `a`,
   so only the identity full congruence exists and `C_quotR = 2` (1 bit).
2. **Input restriction (no DC)**: `R` states `{0,1}`, inputs `{a,b}`, self
   loops; on `a` both output 0, on `b` outputs 0 and 1; context allows only
   `a` and observes injectively.  Induced spec is the 1-state behavior
   `{0,1}` both output 0, so `C_arb = C_part = 1`, while full congruence of `R`
   must respect input `b` and `C_quotR = 2`.  This separates plain interface
   restriction from don't-care semantics.

---

## 4. Non-uniqueness of minimum covers / replacements

`DontCareSpec` `nonunique4`: 4 states, input `a`, outputs `{0,1}`, all
transitions `→0`, outputs `(DC,DC,0,1)`, all states initial.  Minimum closed
cover size is 2, with 9 minimum covers; a 2-block partition quotient also exists
(so this fixture isolates non-uniqueness, not a cover gap).
Two explicit valid 2-state replacements from different minimum covers are
non-isomorphic:
- `{2}, {0,1,3}` gives a state with output 0 transitioning to a state with
  output 1 that self-loops;
- `{0,2}, {1,3}` gives two self-looping states with outputs 0 and 1.

Both validate by simulation; `_machines_isomorphic` (all state bijections
preserving output and transition) returns false.  This corroborates the
Paull–Unger reported non-uniqueness on an explicit certificate.

---

## 5. Missing transition (undefined) versus free don't-care

`PartialTransitionMachine` with observable abort semantics (`undefined_vs_dontcare`
in `results.json`):
- **P2**: states `{0,1}`, input `a`, outputs `{0,1}`; state 0: `a→0`,
  output `0`; state 1: transition missing (aborts on `a`).  Initial `{0,1}`.
  - Undefined/abort semantics: states are inequivalent (state 0 produces output
    0, state 1 aborts).  Partition refinement gives **2 states (1 bit)**;
    brute-force enumeration of all partial replacements gives minimum 2
    (`examined_by_k = {1: 3, 2: 25}`); the quotient is unique up to
    isomorphism.  A 1-state aborting machine fails at state 0 with witness
    word `(a)`.
  - Interpreting missing entries as free `DC` (wildcard) gives compatibility of
    both states (state 1 imposes no constraint) and a **1-state (0 bit)**
    replacement output 0 self-loop.  Thus the same underlying table has minima
    **2 vs 1** depending on the declared semantics.
- **Missing output on S3**: reinterpreting S3's `DC` output as undefined/abort
  gives **3 states (2 bits)** under abort semantics (`undefined_equivalence_classes`
  partition refinement), versus **2 states (1 bit)** under free don't-care.
  So a free output is also not an aborting output.

The `DC` output in a total region induced by `μ(b)=DC` is explicitly a free
observation, never an abort.  Under the undefined semantics, minimization is a
unique coarsest congruence (partition refinement), not a cover problem; this
agrees with the reported Valmari–Lehtinen result for partial-transition DFAs
(minimal PT-DFA unique up to isomorphism, except the empty-language form).

---

## 6. NP-completeness of minimum closed cover in the declared free-DC model

**Decision problem.** Given a finite `DontCareSpec` (free `DC` transitions and
outputs allowed) and an integer `k`, does it have a closed cover of size ≤ `k`?

**Theorem 6.1.** This decision problem is NP-complete.

**Membership in NP.** A certificate is a family of at most `k` nonempty subsets
of states.  Verify coverage, pairwise compatibility of each subset, and
closure.  Compatibility is the greatest fixed point of an operator on `Q×Q`
and can be computed in polynomial time (≤ `|Q|²` pruning rounds, each
`O(|Q|²|A|)`), and closure is a direct check of successor sets.  Hence
verification is polynomial.

**NP-hardness: concrete graph-coloring family.**
Given a simple undirected graph `G=(V,E)`, `V={0,…,n-1}`, construct `M(G)`:
- states: `V ∪ {P, Q}` (so `n+2` states);
- outputs: `{0,1}`;
- inputs: `stay`; one input `("edge",u,v)` for each edge `{u,v}∈E`; one input
  `("check",x)` for each vertex `x∈V`;
- transitions/outputs (all unlisted entries are free `DC`):
  - on `stay`: every state self-loops; `λ(P,stay)=0`, `λ(Q,stay)=1`, vertex
    outputs `DC`;
  - on `("edge",u,v)` (with `u<v`): `u→P`, `v→Q`, `P→P`, `Q→Q`, all other
    states' transition `DC`; all outputs `DC`;
  - on `("check",x)`: `x→Q`, `P→P`, `Q→P`, all other states' transition `DC`;
    all outputs `DC`;
- initial set: all states.

**Proof of compatibility graph.**  Compute the greatest fixed point `~` on
`M(G)`:
- `P` and `Q` conflict on `stay` (outputs 0 vs 1), so `P≁Q`;
- for any vertex `x`, on input `("check",x)`, `δ(x)=Q`, `δ(P)=P`, and
  `P≁Q`, so `x≁P`; also `δ(Q)=P`, `δ(x)=Q`, so `x≁Q`.  Thus `P` and `Q`
  are isolated from every vertex and each other;
- for vertices `x≠y`: the only input where both transitions are specified is
  `stay` (self-loops), except `("edge",x,y)` when `{x,y}∈E`, where they go to
  `P` and `Q` respectively and hence conflict; every other input has at least
  one of the pair at `DC` (no constraint).  Therefore `x~y` iff `{x,y}∉E`:
  compatibility among vertices is exactly the complement graph of `G`.

**Closed covers.**  A pairwise-compatible set is either a clique of the
compatibility graph, i.e. an **independent set of `G`** among vertices, or a
singleton `{P}` or `{Q}` (since `P,Q` are incompatible with all others).
Closure is automatic for every independent set `C⊆V`:
- `stay`: `δ(C,stay)=C ⊆ C`;
- `("check",x)`: successor is `{Q}` if `x∈C`, else empty; `{Q}` is a block;
- `("edge",u,v)`: since `C` is independent it contains at most one of `u,v`,
  so the successor is at most one of `P,Q`; the corresponding singleton block
  contains it.
Closure for `{P}` and `{Q}` also holds (`P,Q` map into `{P}` or `{Q}` on every
input).  Conversely every closed cover must cover `P` and `Q`; because they
are incompatible with all states, each requires its own singleton block, and
the remaining blocks are independent sets of `G` covering `V`.  Hence
\[
  \min\text{closed cover of } M(G) = \chi(G) + 2 .
\]
Therefore `M(G)` has a closed cover of size ≤ `k+2` iff `G` is `k`-colorable.
The construction has `n+2` states and `1+|E|+n = O(n²)` inputs with
`O(n³)` table entries, hence is polynomial.  Since graph `k`-coloring is
NP-complete, the decision problem is NP-hard, and with membership it is
NP-complete. ∎

**Finite corroboration (independently reproduced).**
`hardness_family_checks` in `results.json` verifies
`min_closed_cover(M(G)) = χ(G) + 2` on all `75` labeled graphs with `1≤n≤4`
vertices (0 mismatches) and on selected `n=5,6` graphs (`empty5`: 1+2=3,
`K5`: 5+2=7, `C5`: 3+2=5, `C6`: 2+2=4, `K33`: 2+2=4), with a valid cover
certificate for each.  This finite check corroborates the proof; the proof
itself is the asymptotic NP-completeness claim.

**Source audit / relation to literature (reported, not re-proved).**
- Paull–Unger (1959) minimum closed cover by compatible sets: per Round-3 audit
  (`sources/round3_findings.md` §F2, `sources/round3_sources.md` R3-S3), the
  original PDF was not retrieved; the statement is corroborated by De Micheli's
  chapter and secondary sources.  Our Theorem 2.1 is a self-contained proof for
  our explicitly declared free-DC semantics (including `DC` transitions), not a
  verification of the original theorem numbering.
- Pfleeger (1973) and Garey–Johnson (1979, problem AL7) report NP-hardness of
  incompletely specified state reduction (`sources/round3_sources.md` R3-S4).
  Theorem 6.1 gives an explicit self-contained reduction family for the
  declared model rather than relying on the unretrieved originals.
- Su–Wonham (2004) supervisor reduction uses control covers under partial
  observation; Theorem 3.1 / Corollary 3.1 report NP-completeness / NP-hardness
  (metadata/abstract audit in `sources/round3_sources.md` R3 section H).  This
  is a different control-theoretic model and is not re-proved here; our
  NP-hardness result should be cited for the Mealy don't-care cover model only.
- Cai–Zhang–Wonham (2015) relative observability is a property relative to an
  ambient language, not a state-count minimization theorem; no state-count
  result is used from it.
- Valmari–Lehtinen (2008, primary read in Round 3 audit) Lemma 2.3: minimal
  partial-transition DFA is unique up to isomorphism except the empty-language
  form.  Our undefined-semantics refinement agrees on finite partial Mealy
  machines; the reported result is about `UNDEF` as undefined/reject, not free
  wildcard entries, matching our distinction.

**Novelty risk.** Closed-cover minimization and its NP-hardness are classical.
The narrow contributions here are: (a) an explicit three-way hierarchy
`C_arb ≤ C_part ≤ C_quotR` with exact finite witnesses for each strict step;
(b) the unique (on the declared 1-input binary-output 3-state domain) minimal
non-partition witness and its explicit total-region/partial-observation lift;
(c) the self-contained graph-coloring reduction family with verified finite
instances; (d) exhaustive finite certificates separating missing/undefined from
free don't-care.  No new general complexity class or asymptotic CA claim is
made.

---

## 7. Empty/full sanity limits

`results.json["sanity_limits"]`:
- **Full observation** (`A_E = A`, `μ` injective, no `DC`): over all 16 total
  2-state, 1-input, binary-output regions (initial all states), failures 0:
  `min_closed_cover = min_partition_quotient = min_quotient_of_region =
  ordinary_mealy_minimization`.  The constructed replacement validates.  This
  is the expected reduction to ordinary Moore/Mealy minimization.
- **Empty observation** (`μ(b)=DC` for all `b`, nonempty input): over the same
  16 regions, failures 0: `C_arb = C_part = 1` state, **0 persistent bits**,
  and an explicit 1-state raw replacement validates.  `C_quotR` can remain 1 or
  2 (observed values `[1,2]`) because the quotient-of-R class must preserve
  full-interface raw outputs; this is a replacement-class difference, not a
  contradiction of "empty observation has 0 arbitrary-replacement bits".
- **Zero interaction** (`A_E = ∅`, single initial state): induced spec has one
  state and no inputs; `C_arb = C_part = C_quotR = 1` state, 0 bits; explicit
  replacement validates.
- **No-DC specs**: in the exhaustive free-transition checks, specs with no `DC`
  output or transition have 0 cover-vs-partition gaps (`no_dc_gaps = 0` in all
  four exhaustive classes); with total transitions/full behavior, compatibility
  is equality and the minimum is the ordinary residual partition.

---

## 8. Assumptions, scope limitations, and open risks

1. **Open-loop, one-state context.**  The closed-cover-on-induced-spec
   theorem is proved and implemented for `E_PO=(A_E,μ)` with no environment
   state/feedback.  A stateful/feedback environment couples replacement states
   to environment states; then minimal stationary replacement is not simply a
   closed cover of an open-loop induced spec (Round-3 layered/product theory
   would be needed).  No claim is made for feedback contexts in this lane.
2. **Unbounded horizon.**  The exact minimum closed cover and quotient results
   are for all finite input words (infinite horizon).  `check_spec_replacement`
   and `check_undefined_equivalence` accept a finite `horizon` for checking;
   no closed-cover theorem is claimed for finite-horizon stationary
   replacements (late states may require only smaller remaining horizons, so
   the closed-cover optimality argument does not directly transfer).  Empty
   interaction/horizon-0 is covered trivially.
3. **DC transition semantics.**  Free transition `DC` means no successor
   constraint at all (simulation/wildcard).  This matches the declared
   "incompletely specified" wildcard semantics and the graph-coloring family,
   but a different completion semantics ("choose a concrete next state whose
   future specified behavior must then be matched") could change compatibility
   for machines with specified behavior beyond a free transition.  Do not
   transfer claims across those semantics without re-proof.
4. **Initial sets and cost accounting.**  Initial sets may contain multiple
   states; a replacement comes with an explicit initial map, and cost counts
   reachable replacement states from it.  The full-interface quotient cost
   counts quotient states reachable under `A_E` (including initial quotient
   classes).  Empty observation can therefore have `C_arb=0` bits while a
   full-congruence quotient still requires states; this is intentional under
   the hierarchy, and both numbers should be reported separately for any
   operational claim.
5. **Exhaustive domains are small.**  Exhaustive cover-vs-partition claims
   cover `n≤3`, one input, binary specified outputs, all states initial,
   total and free transitions; brute-force replacement equality covers the
   same 36/81/729/1728 specs.  Minimality of the 3-state witness is proved for
   `n≤2` in general (any alphabet, total transitions) and checked exhaustively
   on `n=3` in the declared 1-input binary-output domain; larger alphabets or
   multiple inputs on 3 states are not exhaustively enumerated.  Graph-family
   verification covers all 75 graphs on `≤4` vertices plus selected `n=5,6`
   graphs; the NP-completeness proof is the asymptotic justification.
6. **Source availability.**  Per Round-3 audit, Paull–Unger 1959, Pfleeger
   1973, Su–Wonham 2004, Cai–Zhang–Wonham 2015, and Garey–Johnson were not
   read in full (metadata/secondary/abstract); the self-contained proofs in
   this lane cover our declared model, while exact theorem numbers in sources
   remain reported/unverified.
7. **No CA witness here.**  A genuine CA/partial-observation context witness is
   lane 3's owned task; this lane supplies the abstract finite-state semantics,
   algorithms, minimal witness, hardness family, and certificates.

---

## 9. Exact certificate index (`results.json`)

- `witness_3state`:
  - direct and induced spec tables;
  - compatibility matrix and incompatible-pair witness `1 vs 2 -> (a)`;
  - unique min cover `[((0,1),(0,2))]`, certificate `ok=true`;
  - direct replacement table `A->B/0, B->A/1`, check `ok=true`;
  - context raw replacement same table, check `ok=true`, 2 reachable states,
    1 bit;
  - raw brute force `min_states=2`, examined `{1:3, 2:36}`;
  - partition quotient `min_states=3`, 4 failures with reasons/witnesses;
  - full-interface region quotient `min_reachable_states=3`, congruence count 1.
- `witness_2state_hidden_output` and `witness_2state_input_restriction`:
  `1 vs 2` arb/quotR, explicit raw replacement `ok=true`.
- `nonunique_minimum`: 9 min covers, two explicit non-isomorphic min
  replacement machines, both validated.
- `undefined_vs_dontcare`: P2 undefined 2 states vs free 1 state; S3 abort 3
  states vs free 2 states; brute force undefined examined `{1:3, 2:25}`.
- `hardness_family`: 75 exhaustive graphs (≤4 vertices) + 5 selected graphs;
  mismatch 0; cover certificates.
- `exhaustive_closed_cover_checks`: 36/81/729/1728 specs; mismatch 0;
  gaps 0/0/6/6; canonical gap forms 0/0/1/1.
- `sanity_limits`: full 16/16 pass, empty 16/16 pass, zero-interaction pass.
