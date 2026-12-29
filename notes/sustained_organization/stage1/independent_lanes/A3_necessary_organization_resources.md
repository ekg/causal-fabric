# A3 — Necessary organization and resources: what every admissible realization must pay

Status: stage-1 independent-lane notes (no computation performed; no other file touched). Labels: `proved` (elementary in-text argument), `conjectural`, `target` (to be certified exactly before use).

## 0. Question

Given a finite spacetime region's boundary transducer (context.md, "Core object"), when is a resource
quantity — residual state, memory, communication, causal depth, shared/distributed organization —
**necessary**, i.e. paid by every admissible realization? Two failure modes dominate and must be
separated in every claim:

1. **single-realization artifact**: a number read off one representation (flattening rank,
   observability rank, one circuit's depth) is a property of that representation, not a lower bound;
2. **degeneracy**: centralization, serialization, state/label relabeling, ancilla, free output
   translation or reflection collapse the number once the class is widened.

Plan: (i) fix explicit admissible realization classes; (ii) define each functional once, per class;
(iii) state the quantifier direction that certifies necessity and the one witness that refutes it;
(iv) enumerate degeneracy routes; (v) list exact theorem and counterexample targets.

## 1. Admissible realization classes (explicit; state what is free, what is costed)

A class `C` = (allowed objects, free operations, costed operations). Every necessity claim is relative
to a class; "the tensor requires X" without a named class will not be asserted.

- **C_local** (context.md static conversion): tensors on a declared 3-party partition, local dim 4 per
  party `(x_i, y_i)`; free = arbitrary invertible *linear* maps on each party; output translation and
  reflection zero cost; not a causal model.
- **C_csm** (causal state machine): deterministic; free clock/layer transitions; persistent state on a
  declared site set; recomputation costed.
- **C_msg1** (Alice/Bob one-message apex): Alice sends one message, Bob predicts the apex value;
  deterministic, one-way.
- **C_int** (interactive): C_msg1 without one-way/one-message restriction. Named only so that C_msg1
  bounds are visibly class-relative.
- **C_nn** (physical nearest-neighbor causal): synchronous layers, radius-1 gates on the ring,
  wiring/translation costed, depth = layer count, state stored at sites.
- **C_cap(k)** (capacity-capped distributed): as C_nn but every site holds ≤ k persistent bits.
- **C_central** (centralized): all residual state and logic at one site, per-site capacity unbounded.
- **C_unr** (unrestricted): arbitrary global map on the boundary, no locality, no capacity. The class
  in which most resource bounds vanish; used as the reference for "not necessary".

Nesting: `C_cap(k) ⊆ C_nn ⊆ C_unr` and `C_central ⊆ C_unr`; C_central need not lie in C_nn. A bound
proved on a *larger* class is stronger; one proved on a smaller class is refuted the moment a realization
in a strictly larger admitted class exists — the most common overclaim in this program.

## 2. Quantifier lemma (proved)

Fix class C and target transducer T. For resource functional ρ on realizations:

- **Necessity on C**: `∀ M ∈ C: M realizes T ⇒ ρ(M) ≥ L`. Proof obligations: cover every M, including
  ancilla, garbage, garbage-only encodings, arbitrary state relabeling, and — where allowed — output
  translation and reflection.
- **Non-necessity**: `∃ M ∈ C` realizing T with `ρ(M) < L`. One witness suffices; a single
  counterexample settles a universal necessity claim (context.md stopping rules).

Binding consequence: each row of a claims table asserting "T requires ≥ L bits / depth / messages" must
name C. Unnamed-class rows are recorded as *one-realization property*, never as a lower bound.

## 3. Resource functionals: definitions, and what is / is not proved

### 3.1 Residual information / state (C_csm)
Baseline (context.md): causal-state quotient with free clock/layer transitions; worst-case persistent
bit cost = `ceil(log2(max class count))`.
- **proved (class-relative):** any realization in C_csm must assign distinct persistent states to
  future-equivalent classes; with x persistent bits there are ≤ `2^x` states; hence
  `x ≥ ceil(log2 |classes|)`. Define *persistent* = state a free clock transition or the readout may
  depend on; garbage never read onto the observable future is then outside the count, so the argument
  covers ancilla.
- **not a bound in C_unr:** if recomputation is free, states can be replaced by recomputation; the
  bound bites only when recomputation is costed or free clock transitions cannot recompute.
- **worst-case vs average:** the quotient count is a worst-case statement. An average/entropy claim
  needs an input distribution and is a different functional, not implied.

### 3.2 Memory (transition storage, costed separately)
Context.md requires transition storage and runtime counted separately from state bits. In C_csm the
quotient count bounds persistent state, *not* the table implementing the free transition (a class set of
size `2^x` may need `~x·2^x` wires). No necessity theorem for table size is established here (→ T4).
Never fold table size into a bit-cost claim.

### 3.3 Communication (C_msg1)
Baseline (context.md): exact message count for Alice/Bob one-message apex prediction = number of
distinct truth-table rows.
- **proved (class-relative):** in deterministic C_msg1, two inputs inducing different apex functions
  on Bob's local view cannot share a message; hence `#messages = #distinct rows`.
- **refuted outside C_msg1:** interactivity (C_int), shared randomness, or relaxed error change the
  count. No class-independent communication necessity exists. Any bridge from a tensor rank bound to
  this count must be proved, not assumed (context.md operational baselines).
- **target C3:** find one rule pair whose one-message row count differs even though first-step rank
  profiles coincide (candidate: rules 90 and 102 on ring 3, §5 T6), showing the exact count tracks
  structure invisible in first-step rank.

### 3.4 Causal depth (C_nn)
- **proved:** a C_nn circuit of d radius-1 layers has dependency cone within ring distance d, so an
  output port whose dependency set has radius r needs depth `d ≥ r`. On ring 3 at t=1: rule 90 needs
  both neighbours (radius 1, excluding `x_i`); rule 170 needs only `x_{i+1}` (radius 1, pure
  permutation). Both bounds are 1 and rule 170 attains depth 1 with wiring only — so depth alone does
  not separate a permutation from an entangling map; a costed wiring term is needed (context.md).
- **not a bound in C_unr:** a global gate realizes any map at depth 1. Depth necessity is meaningful
  only for a declared locality class.

### 3.5 Shared / distributed organization
The tempting claim "multipartite dependence is required" must survive the strongest objection in
context.md: the distinction may come entirely from **port bundling**.
- **W1 (proved, general):** for any target and any declared partition into k ≥ 2 blocks, coarsening the
  partition is a legal realization whenever the class does not fix the partition physically. Hence
  "requires 3-party organization" is not a property of T but of (T, declared partition, allowed
  re-bundlings); a necessity claim must fix the partition physically (as `(x_i,y_i)` per cell does in
  the ring model) or charge re-bundling.
- **W2 (proved):** in C_central one site holds all residual state at cost bounded by §3.1's quotient
  count and with zero communication. So "distributed organization is necessary" is false in C_unr and
  C_central, and can only hold in `C_cap(k)` with a declared cap, or where communication is costed.
- Well-posed form: **conditional shared-organization necessity** — in `C_cap(k)` with k below the
  quotient bound, either some site exceeds its cap or ≥ 1 message/interaction is required. That is a
  capacity-tradeoff statement, not a claim that the tensor is irreducibly tripartite.

## 4. Degeneracy routes (checklist to run against every proposed bound)

1. **Centralization** — move all residual state to one site; kills any distributed-state necessity
   absent a per-site cap (W2).
2. **Serialization** — trade depth for state/memory and vice versa: a depth-d parallel map serializes
   to depth d' > d with less concurrent state. A parallel-space bound is not a depth bound and vice
   versa (→ T5).
3. **Encoding in states/labels** — (a) arbitrary bijective relabeling of persistent states preserves
   `|classes|` and hence §3.1's bit cost, but destroys linear structure: observability rank is *not*
   relabeling-invariant and cannot be a necessity bound in C_csm. (b) Conversely GF(2)-linear
   descriptors (rank, matroid) are invariant under invertible *linear* local maps — exactly why
   C_local is restricted to linear maps; a nonlinear local bijection can collapse a linear rank, so do
   not export a C_local rank bound to a class admitting nonlinear local maps.
4. **Ancilla and garbage** — any state never read by clock transition or readout is free; state bounds
   are on reachable, read state (§3.1 definition).
5. **Free translation / reflection** — zero cost in C_local; a translated rule's fixed-frame cut
   profile may differ from its moving-frame one, so report fixed / best / worst frame separately
   (context.md first open target).

## 5. Exact theorem and counterexample targets

- **T1 (state necessity; provable now):** in C_csm with free clock transitions, worst-case persistent
  bits = `ceil(log2 max class count)`. Certificate: exact class enumeration for rules 90/102/170 on the
  3-ring at t = 1, 2; requires the read-state definition and the costed-recomputation clause.
- **T2 (class-relativity of communication; provable now):** exhibit one explicit instance where
  `#messages(C_msg1) > 0` but `#messages(C_int) < #rows`; this pins §3.3 as a class-relative necessity.
- **T3 (bundling; conjectural):** find a (tensor, partition) where a candidate tripartite invariant
  differs across two partitions into blocks of the same local dimension *and* is invariant under all
  local invertible maps in C_local. If none exists in the ring-3 atlas, record the collapse — context.md
  treats a precise collapse as success.
- **T4 (memory; open):** lower bound on transition-table size (wires) for the same quotient, reported
  separately from persistent bits.
- **T5 (frontier; conjectural):** exact (depth, per-site state) Pareto frontier within C_nn for rules
  90 and 102 at t = 1 on ring 3; one realization below a proposed frontier refutes it.
- **T6 (rank-profile counterexample; target, exact GF(2) certification required):** on the 3-ring at
  t = 1 both rule 90 (`y_i = x_{i-1} XOR x_{i+1}`) and rule 102 (`y_i = x_i XOR x_{i+1}`) have kernel
  `{000, 111}` and rank 2 (by hand here, *not* computed in this lane). If their C_local invariants
  coincide, that is a negative result for first-step rank profiles as a rule discriminator; if they
  differ, exhibit the separating invariant.
- **C1 (falsification test for every necessity claim):** first attempt a witness in the next larger
  class (order: C_unr, C_central, C_nn). If a witness exists, downgrade the claim from necessity to
  one-realization property.

## 6. Findings

1. Necessity is a two-place relation (T, C). The shape "the tensor needs X" is ill-typed here; §2 is
   the enforcement rule for the program's claims tables.
2. Each context.md operational baseline proves necessity only inside its own class: quotient bit cost
   in C_csm, one-message row count in C_msg1, MPO flattening rank for a fixed open-chain ordering.
   They are not cross-class bounds; the bridges (e.g. tensor rank → protocol message count) are
   precisely the currently unproved steps.
3. Two degeneracies are unconditional and kill overbroad claims before any computation: party
   coarsening (W1) and centralization (W2). Neither depends on the rule, so any tripartite or
   distributed-organization claim must be conditional on a declared cap or on charged wiring/
   communication.
4. State relabeling splits candidate functionals into label-invariant (class counts, bit costs) and
   coordinate-dependent (linear rank, observability rank). Only the first family can support
   necessity over classes that permit nonlinear state encodings.

## 7. Surprises (flagged to coordinator)

- The state-bit bound (§3.1) and the message-count bound (§3.3) have the same shape — injectivity of a
  distinguishing map plus counting. Conjecture: they are two readings of one quotient lemma, so
  within a class that permits free relabeling they are not independent resources. Not proved.
- Depth radius gives no separation between rule 90 and rule 170 (both radius 1) while rule 170 is
  wiring-only; a naive depth metric would price a permutation like an entangling map — concrete
  instance of context.md's "never rank rules by a vague scalar".

## 8. Open questions

1. Is there any C_local invariant surviving (a) all local invertible maps, (b) all partitions into
   equal-local-dimension blocks, (c) output translation? If none, does "multipartite dependence" collapse
   to port bundling (the stated strongest objection)?
2. Does a persistent-bit lower bound add across sites in C_nn, or can the free clock transition share
   one compressed encoding across sites? Sum-over-sites vs global quotient is an unresolved gap.
3. Under which exact cost model is recomputation disallowed, so §3.1 applies in C_nn and not only in
   C_csm?
4. Is the exact one-message row count ever strictly between a tensor-based bound and the trivial
   centralized bound? No bridge is proved in this lane.
5. Can the §4 checklist be made machine-checkable: apply each degeneracy transformation to a proposed
   lower-bound certificate and either produce a lower-cost witness or certify class membership?

## 9. Scope discipline
- No numerics, no rank computation, no other file touched. "Proved" items are elementary counting or quantifier lemmas argued in text; ring-rank and rule-pair items need exact integer / GF(2) certification before use.
- Nothing here is a physical energy, a CA runtime bound, a matrix-multiplication algorithm, or generic complexity (context.md).
