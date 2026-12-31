# A2 — Homogeneous universes: symmetry of laws, initial states, realizations and distributions

*Independent team 2 note for program lane A ("Homogeneous universes"), Spontaneous
Organization program. Additive; reads only; no code; all models below are finite
and hand-checkable. Date: 2026-12-31.*

## Orientation record (AGENTS.md; DIRECTION.md)

1. **Conceptual question from `DIRECTION.md`.** Under what conditions can a universe
   of locally interacting, initially interchangeable components spontaneously
   develop persistent, differentiated, cumulative organization that becomes
   necessary for its own continued existence? Lane A's slice: make "interchangeable
   components", "uniform law", and "spontaneous" precise; separate symmetry of the
   law, of the initial state, of an individual realization, and of a distribution;
   locate the minimum asymmetry source; and record exact non-implications.
2. **Alternatives, competing formulations, assumptions.** Apparent homogeneity can
   be supplied by a declared interaction structure (a path, port numbering, ID
   assignment, root, index priority) or hidden in a scheduler; "uniform local rule"
   can be confused with transitive interchangeability; a symmetric *distribution*
   can hide asymmetric *realizations* (and vice versa); deterministic symmetric
   dynamics can contain asymmetric fixed points that are unreachable from a
   symmetric initial state; finite stochastic symmetry breaking (an ensemble of
   asymmetric outcomes) must be distinguished from thermodynamic Gibbs SSB
   (non-uniqueness of equilibrium states in infinite volume). This note declares a
   finite site-labelled representation for exact counterexamples and does not
   assume it as the general ontology.
3. **Advance / boundary / failure.** Advance: exact implication map and an
   asymmetry ledger (deterministic vs nondeterministic vs stochastic semantics;
   orbit-stabilizer cost; target-property vs witness symmetry); tiny exact models;
   primary-source synthesis of distributed symmetry breaking. Boundary result:
   deterministic symmetric law + symmetric initial state admits no asymmetric
   realization; symmetric stochastic laws can produce asymmetric realizations but
   only with an explicit orbit-entropy/selection account; symmetry breaking is
   neither necessary for uniform temporal structure nor sufficient for
   constructibility. Failure: counting new labels or schedules as "spontaneous";
   equating a uniform update formula with interchangeable components; treating
   uniform oscillation as sustained self-maintaining organization.
4. **Avoiding count/checklist progress.** This note is not a theorem-count or
   tamper-probe exercise. Its content is the definitions, the implication
   structure and the exact counterexamples; no novelty is claimed for elementary
   equivariance facts (they are finite forms of Curie/Earman).
5. **Unresolved / possible redirection.** Endogenous partial-order event
   structures (time not a supplied sequence); asymptotic and infinite families;
   operational definition of sustained organization beyond role differentiation;
   whether cumulative organization has a symmetry-accounting law; all physical
   lifts remain conditional and unclaimed.

## 1. Formalization

### 1.1 Abstract setting, then the declared finite specialization

An abstract **world presentation** is a triple `W = (X, E, R)` where `X` is a set
of configurations (or histories), `E` a set of events, and `R ⊆ X × E × X` the
legal transition relation. A group `Γ` acts on `X` and `E`. Call `Γ` a group of
**exact law symmetries** if

```
(x,e,y) ∈ R  ⇔  (γx, γe, γy) ∈ R        for all γ ∈ Γ.
```

`Aut(W)` denotes the largest such subgroup of `Sym(X) × Sym(E)` compatible with
the declared relabelings. For a single-valued deterministic map `f : X → X`,
write `Aut(f) = {γ : γ∘f = f∘γ}`. For a Markov kernel `K(x,·)`, equivariance is
`K(γx, γB) = K(x,B)` for all measurable `B`.

**Declared specialization for the examples.** Let `V` be a finite set of primitive
loci (sites), `A` a finite local-state alphabet, `X ⊆ A^V`, and let `Γ ≤ Sym(V)`
act on configurations by `(γx)_v = x_{γ^{-1}(v)}`. Event tokens are site-indexed
or otherwise labelled, and `γ` permutes them by the same relabeling. A realization
is a finite sequence `h = (x_0, e_0, x_1, …, e_{T−1}, x_T)` with
`(x_t, e_t, x_{t+1}) ∈ R`. This sequence/site representation is an explicitly
declared specialization used to make the counterexamples exact; no global clock,
metric, lattice or fixed topology is assumed by the abstract definitions. If time
itself is endogenous (a partial order of events), one must decide separately
whether `Γ` may permute temporal order; a travelling wave can be fixed by a
combined space–time symmetry although no snapshot is fixed. All examples below
use a fixed finite event order, so `Stab_Γ(h)` is spatial and temporal
symmetry is not conflated with spatial symmetry.

### 1.2 Four symmetry notions (and a fifth, the target property)

Fix an ambient group `Γ` of relabelings (for "homogeneity", require `Γ` to be
transitive on `V`; full interchangeability is `Γ = Sym(V)`).

| Notion | Exact condition | Where it lives |
|---|---|---|
| Law symmetry | `γR = R` for all `γ ∈ Γ_law` (`Γ_law = Γ ∩ Aut(W)`); equivalently `K` equivariant, or `f` equivariant | law / dynamics |
| Initial-state symmetry | `Γ_x0 = {γ ∈ Γ : γx_0 = x_0}`; `x_0` fixed means `Γ_x0 = Γ` | initial condition |
| Realization symmetry | `Stab_Γ(h) = {γ ∈ Γ : γh = h}`; full if `Stab = Γ`; symmetry defect `d(h) = [Γ : Stab_Γ(h)]` | one history |
| Distribution symmetry | `μ(γA) = μ(A)` for all `γ ∈ Γ` and events `A` | law over histories |
| Target property symmetry | `γP = P` for all `γ ∈ Γ` | property to be achieved |

Write `S_0 = Γ_law ∩ Γ_x0` for the symmetry group of the pair (law, initial
state). A target property `P` being `Γ`-invariant means its truth is
representation-invariant; a **witness** `h ∈ P` need not be `Γ`-fixed. This
distinction is used repeatedly below: "there exists a unique leader" can be a
`Γ`-invariant event while each realizing configuration has only the stabilizer of
one chosen leader. An observer who labels a site or chooses a coordinate origin
changes the description, not the world; `Γ`-invariant properties are unaffected.

### 1.3 Uniform local laws versus interchangeability

A law given by "the same local formula at every site" is invariant under the
automorphism group of whatever structure the formula reads. If a neighbour
relation `N` is supplied, the law is at best invariant under `Aut(V,N)`; this is
transitive only if `(V,N)` is vertex-transitive. A path has only a reflection and
is not transitive; a cycle or complete graph is transitive. More generally, a
`Sym(V)`-invariant law can contain a permutation-closed family of events at all
sites/subsets, but a *fixed sparse* interaction graph reduces symmetry to its
automorphism group. Hence:

> **Uniform local rule ≠ interchangeable components.** Homogeneity is a
> statement about the actual transitivity of `Aut(W)` on the primitive loci, not
> about the syntactic uniformity of an update formula.

Two consequences for designing a genuinely homogeneous universe: (i) declare the
ambient `Γ` and verify `Γ_law` (not just "same code per site"); (ii) if an index
priority, port numbering, root, or supplied graph breaks transitivity, record it
as supplied asymmetry (or as a declared specialization), not as emergent
organization. The calibration world of Stage 1 illustrates this: its local rules
are uniform on the supplied path, `Aut(path) = {id, reflection}` is not transitive
(orbits `{0,5}`, `{1,4}`, `{2,3}`), and the initial state `[RAW,VAC,RAW,VAC,VAC,VAC]`
is not reflection-invariant, so `S_0 = {id}`. Its schedule dependence (10/80 at
length 5) is calibration for Lane B, not evidence about homogeneous universes.
No new computation on that world is claimed here.

## 2. Elementary propositions and the asymmetry ledger

All propositions are finite/standard equivariance facts; they are stated because
the program's levels (legally reachable, typical, fair-robust, self-maintaining,
…) need the distinctions.

### Proposition 2.1 (deterministic no-free-symmetry-breaking)

Let `f : X → X` be single-valued with `Γ_law ⊇ Γ`, and let `x_0` satisfy
`γx_0 = x_0` for `γ ∈ Γ_law`. Then `γx_t = x_t` for all `t ≥ 0` and all such `γ`.
Equivalently,

```
Stab_Γ(h) ⊇ Γ_law ∩ Γ_x0 = S_0 .
```

*Proof.* Induction: `γx_{t+1} = γf(x_t) = f(γx_t) = f(x_t) = x_{t+1}`. QED.

This is the finite deterministic core of Curie's principle as formulated by
Earman (2004, §2, PDF pp. 4–5): if the laws are deterministic (CP1), invariant
under a symmetry (CP2), and the initial state is invariant (CP3), then the final
state is invariant (CP4). Earman's diagnosis of a manifestly asymmetric effect is
that the asymmetry comes from one of three factors: asymmetric initial state,
non-invariant laws, or a failure of determinism (p. 5). In event systems the
third factor splits into *nondeterministic schedule selection* and *stochastic
sampling*; see below.

**Corollary 2.1a.** Under a transitive `Γ`, if `Γ_law ⊇ Γ` and `x_0` is `Γ`-fixed,
every state in a deterministic trajectory is `Γ`-fixed, hence constant on `V`
(when `Γ = Sym(V)`, every site has the same state). Therefore any target
requiring two sites in different roles has no deterministic `Γ`-symmetric witness
from a `Γ`-fixed initial state. If the target is `Γ`-invariant but contains no
`Γ`-fixed history, deterministic symmetric dynamics cannot reach it.

**Corollary 2.1b (target-orbit condition).** Suppose a deterministic history `h`
in an orbit `O` with stabilizer `H = Stab_Γ(h)` is realized from `(f, x_0)`.
Then `S_0 ≤ H`; consequently `[Γ : S_0] ≥ [Γ : H]`. Thus the combined
law+initial-state symmetry defect must be at least the target-orbit size. This
is necessary, not sufficient (additional dynamical invariants may prevent
reachability; the true orbit can be a proper sub-orbit or absent altogether).

*Example of the index.* For a unique-leader target on `n` interchangeable sites,
`Γ = S_n`, `H = S_{n−1}`, so `[Γ:H] = n`: a seed that distinguishes one site
(stabilizer `S_{n−1}`) has exactly the minimal defect `n`, not `n!`. For a
differentiated pair on two sites, `H = {id}`, `[Γ:H] = 2` (one bit). For a uniform
all-active state, `H = Γ`, index 1 (zero breaking). On a 4-cycle under `D_4`, an
alternating two-role pattern has orbit size 2 (stabilizer of order 4), so its
cost is one bit, not four. The cost is governed by the target orbit, not by the
number of components.

### Proposition 2.2 (nondeterministic event laws)

Let `R` be `Γ_law`-invariant and `x_0` be fixed. Then `γ` maps legal histories
to legal histories: the **set** of legal histories is `Γ_law`-invariant. Hence
existential reachability of a `Γ`-invariant target is preserved (if `h` reaches
`P`, so does every `γh`). But an individual history `h` need not be fixed; its
stabilizer can shrink to a proper subgroup. Choosing one among several symmetric
enabled events is itself an asymmetry source. If a scheduler is a deterministic
index-priority rule, the asymmetry resides in the scheduler (it is a law
asymmetry once the scheduler is included); if the scheduler is `Γ`-equivariant
random, the induced distribution is `Γ`-invariant. This is why "legally
reachable" (program level 2) is weaker than "typical" or "fair-robust": it
existentially quantifies over the asymmetry-breaking schedule.

### Proposition 2.3 (equivariant stochastic laws)

Let `K` be a `Γ_law`-equivariant Markov kernel and `x_0` a `Γ`-fixed point. Then
the path law `μ` on histories is `Γ`-invariant. Individual sampled paths need
not be fixed. *Proof*: for a finite path
`x_0 → x_1 → … → x_T`, its probability is a product of kernels; applying `γ`
and using `γx_0 = x_0` and equivariance gives the probability of the transformed
path. Summing/integrating preserves invariance.

### Proposition 2.4 (orbit uniformity and minimum selection entropy)

Let a finite group `G` act on a finite set `O` of realizations, and let `μ` be a
`G`-invariant probability measure on `O`. Then for every orbit `O'` in the
support, `μ` is uniform on `O'`: if `h' = gh` then `μ({h'}) = μ(g{h}) = μ({h})`.
Hence conditional on which orbit was realized, the entropy of the orbit element is

```
H_μ(h | orbit) = log_2 |O'| = log_2 [G : Stab_G(h)]  bits.
```

In particular, on a free orbit the outcome reveals `log_2 |G|` bits. If `μ` is
not `G`-invariant, the same asymmetry must be carried by a non-invariant
law/initial state/schedule/description, so a point mass on one `h` has zero
sample entropy but has injected the bias elsewhere. This is an **outcome-entropy
bookkeeping statement**, not a lower bound on the total random coins needed by a
distributed protocol (see §4 for the protocol-level model-dependent bounds).
Also, if the target `P` is a `Γ`-invariant union of orbits, no entropy is needed
for the *event* `h ∈ P`; probability 1 is possible while the realized orbit
element is unspecified.

### Corollary 2.5 (asymmetry ledger for a target orbit with stabilizer `H`)

Let `O` be a target orbit and `S_0 = Γ_law ∩ Γ_x0`.

| Semantics | Necessary condition / cost | What carries the asymmetry |
|---|---|---|
| Deterministic single-valued | `S_0 ≤ H`; seed/law defect `[Γ:S_0] ≥ [Γ:H]`; not sufficient | law and/or initial state |
| Nondeterministic equivariant event set | legal set `Γ_law`-invariant; individual `h` can have `Stab(h)` proper | schedule/selection (planner at level 2, or scheduler bias) |
| Equivariant stochastic kernel | `μ` is `Γ_law`-invariant; invariant target can have probability 1; conditional orbit-element entropy `log_2[Γ:H]` per realized sample | sampling noise (spontaneous symmetry breaking in the ensemble) |
| Observer/representation | choose a frame/label for description | no world asymmetry; `Γ`-invariant properties unchanged |

"Minimum asymmetry source" is therefore not one scalar. It depends on (a) the
target's stabilizer `H` (equivalently the orbit size `[Γ:H]`), (b) whether the
claim is deterministic, nondeterministic/existential, or stochastic/typical,
(c) whether the target is the invariant event `P` or a specific witness `h`, and
(d) what is treated as the law versus the scheduler/random source. Only when the
target has a `Γ`-fixed witness is the minimum zero. When the claim is "sustained
organization", the stabilizer condition applies to the full history, and an
initial seed is neither sufficient (Proposition 2.1 does not create persistence;
it can be erased, model M2) nor necessary if the target is symmetric.

## 3. Tiny exact models and non-implications

Throughout this section `V = {1,2}`, `Γ = S_2 = {id, τ}` with `τ(x_1,x_2) =
(x_2,x_1)`, and `X = {0,1}^2`. The `Γ`-fixed states are `00` and `11`; the free
orbit is `O = {01,10}`. Write `00` for `(0,0)`, etc. Every model is verified by
direct evaluation of the listed transition/kernel. All are expository; no
novelty is claimed.

### M1. Asymmetric fixed points exist but are not reachable from a symmetric initial state

`f = id` on `X`, `x_0 = 00`. Then `00` is fixed and the only reachable state is
the symmetric orbit `{00}`; `01` and `10` are also fixed points, but exist only
if a seed selects them. Non-implication:

> Existence of asymmetric steady organizations + symmetric law ≠ spontaneous
> reachability from a symmetric initial state.

If instead `x_0 = 01`, the identity law persists it: one bit of seed asymmetry
suffices for this target. This shows the seed cost is target-relative and does
not by itself establish "spontaneous" anything.

### M2. Initial asymmetry can be erased by a symmetric law

`f(x) = 00` for all `x ∈ X`; `x_0 = 01`. Then `x_1 = 00`, and all later states
are symmetric. The law is `S_2`-equivariant (indeed constant). Non-implication:

> Asymmetric initial condition ≠ persistent asymmetric organization.

For sustained organization, an asymmetry must be retained, protected, or
regenerated by the dynamics (cf. level 5 self-maintenance); a symmetric reset or
decay can extinguish it.

### M3. Minimal stochastic spontaneous symmetry breaking (distribution symmetric, every realization asymmetric)

`x_0 = 00`; kernel `K(00, {01}) = K(00, {10}) = 1/2`; `K(01,{01}) =
K(10,{10}) = 1`. Then `K` is `S_2`-equivariant. For `t ≥ 1`, the distribution
`μ_t = 1/2 δ_{01} + 1/2 δ_{10}` is `S_2`-invariant, while every realization has
stabilizer `{id}` (and is therefore asymmetric). The `S_2`-invariant target
`P = {01,10}` ("the two sites are differentiated") has `μ_t(P) = 1`. The
conditional entropy of the realized member of `{01,10}` is `log_2 2 = 1` bit.
By Proposition 2.1, no deterministic `S_2`-equivariant evolution from `00` can
ever enter `P`, since `00` is fixed. Non-implications:

> (a) Law symmetry + symmetric initial state + stochastic law ≠ symmetric
> realizations. (b) Symmetric distribution ≠ symmetric realization.
> (c) A `Γ`-invariant target can be reached with probability 1 while every
> witness is asymmetric. (d) Deterministic reachability from the same symmetric
> state can fail even when a symmetric stochastic law is typical.

Qualification: this is **dynamical/ensemble symmetry breaking** in a finite
system, not thermodynamic spontaneous symmetry breaking in the sense of
non-unique equilibrium Gibbs measures. In a finite system the symmetric
distribution is a mixture of asymmetric states (Earman 2004, §3, PDF pp. 6–7 gives
the classical bead-on-hoop analogue; SEP §4 notes that the symmetry is "conserved
in the ensemble of the solutions"). Fraser (2016, pp. 585–605, esp. 586–587)
distinguishes the orthodox infinite-volume definition from dynamical/finite
accounts.

### M4. Distribution symmetry can come from an asymmetric ensemble, and realization symmetry is not distribution symmetry

Same `X`, `Γ`, with `f = id`; let `x_0` be drawn from
`μ_0 = 1/2 δ_{01} + 1/2 δ_{10}`. Then every `μ_t = μ_0` is `S_2`-invariant,
while every initial state and every realization is asymmetric. Non-implication:

> Symmetric distribution ≠ symmetric initial state, ≠ a symmetric causal
> mechanism, and ≠ symmetric realizations; ensemble symmetry can be inherited
> from a symmetric distribution over asymmetric seeds.

(Variant showing a different non-implication: with `V = {1,2,3,4}`,
`Γ = S_4`, `x = (1,1,2,2)` has nontrivial stabilizer `S_2 × S_2`, so every
realization of `μ = δ_x` has nontrivial stabilizer, yet `μ` is not `S_4`-invariant.
"Each realization has some symmetry" does not imply "the distribution has full
symmetry".)

### M5. Existential reachability vs typicality vs site-fair robustness; scheduler asymmetry

Same `V`, `Γ`, `x_0 = 00`; events `reset_i` (set site `i` to `0`, always enabled)
and `flip_i` (set site `i` to `1`, enabled iff `x_i = 0`), for `i ∈ {1,2}`;
`Γ` swaps the index labels. Target `P = {01,10}`, read as "reached at some time".
Then:

* `R` is `Γ`-equivariant. `(00, flip_1, 10)` and `(00, flip_2, 01)` are legal:
  **level 2 (legally reachable) succeeds**.
* Uniform choice among enabled events: at `00` the enabled events are
  `reset_1, reset_2, flip_1, flip_2`; probability `1/2` to enter `P` next and
  `1/2` to remain at `00`; hence `P` is hit almost surely:
  **level 3 (typical endogenous) succeeds under this symmetric uniform law**.
* The site-fair round-robin behaviour "schedule each site in turn and choose
  `reset` at every activation" schedules each site infinitely often but keeps
  `x = 00` forever:
  **level 4 (fair-schedule robust) fails even though each site is scheduled
  fairly**. Site fairness does not imply event fairness; a scheduler can always
  choose the symmetry-preserving event.
* A deterministic scheduler that prefers `flip_1` reaches `10` from symmetric
  law and initial state: the scheduler breaks symmetry (a law asymmetry if the
  scheduler is included in the law).

This two-site model is the small template for the Stage-1 path-6 phenomenon of
schedule dependence, separated from any supplied topology: the level-2 legal
history exists, the symmetric random law can be typical, and a fair schedule can
still avoid organization.

### M6. Uniform local rule does not imply interchangeable components

Let `V = {1,2,3}` with supplied path `1—2—3`, `x_0 = 000`, and apply the same
synchronous rule at every site: set site `i` to `1` iff at least one neighbour
of `i` is `1`, otherwise `0`. The formula is uniform, but `Aut(path) = {id,
1↔3}` is not transitive: the centre `2` is distinguished by degree (orbits
`{2}`, `{1,3}`). Therefore "same rule at every site" is compatible with
non-interchangeable roles; to claim homogeneity one must verify `Aut(W)` is
transitive (or declare the path as a specialization). This is a formal
counterexample to using syntactic uniformity as a proxy for homogeneity.

### M7. Symmetric sustained temporal activity without any symmetry breaking

Same `V`, `Γ`, `x_0 = 00`, with `f(x_1,x_2) = (1−x_1, 1−x_2)`. The trajectory is
`00 → 11 → 00 → …`; every state is `Γ`-fixed and the law is `Γ`-equivariant.
Non-implication:

> Nontrivial, non-static sustained behaviour ≠ symmetry breaking.

Under a transitive `Γ`, a `Γ`-fixed configuration is constant on the sites, so
this model has no spatial role differentiation; it is a synchronized global
periodicity. It is not self-maintaining or generative organization, but it shows
that a theory of sustained organization must separately require differentiation
or role structure rather than equating "organized" with "non-static/asymmetric".

### M8. An invariant target can be deterministically impossible yet stochastically typical: leader election on `n` anonymous sites

Let `V = {1,…,n}`, `Γ = S_n`, `X = {0,1}^n`, `x_0 = 0^n`, and let an anonymous
deterministic algorithm be a single `Γ`-equivariant map `f` with `f(0^n) = 0^n`.
By Proposition 2.1 all sites remain in the same state; no state in
`P_LE = {x : Σ_i x_i = 1}` is reachable. Yet `P_LE` is `S_n`-invariant. With
independent symmetric randomness and communication, a symmetric distribution
over leader states exists: each witness has stabilizer `S_{n−1}`, orbit size `n`,
and orbit-entropy `log_2 n` bits. (The abstract kernel "pick a uniform random
site" is a distributional description; with a shared/common random source in a
blackboard model it is not implementable—see Theorem 4.1 of Fraigniaud et al.
below.)

The exact distributed-computing literature (details and theorem numbers in §4)
turns this into precise conditions:

* deterministic anonymous leader election is impossible on rings/complete
  graphs (Angluin 1980; Boldi et al. Corollary 1 for `K_n`, `n>1`, even with port
  awareness); the exact graph condition is Yamashita–Kameda's `σ(G)=1`
  (Theorem 1) and Boldi et al.'s non-proper-fibration condition (Theorem 2);
* a symmetric randomized algorithm can elect a leader with high probability
  using `O(log n)` random bits per processor, and there are `n`-vertex graphs
  requiring `Ω(log n)` bits per processor (Boldi et al. §10.3 Theorems 1–2);
* the exact effect of *correlated* randomness depends on the model: in the
  blackboard model leader election is eventually solvable iff some random source
  is connected to a single party (Theorem 4.1); in the message-passing model with
  port numbers iff `gcd(n_1,…,n_k)=1` (Theorem 4.2) (Fraigniaud, Gelles & Lotker
  2021).

Non-implication: `Γ`-invariance of a target event does not imply deterministic
reachability from a `Γ`-fixed initial state; and "weak election" (detecting that
election is impossible; Boldi et al. Theorem 9, symmetric graph + known `n`)
does not produce organization. For `n=4` this is the anonymous 4-cycle/4-clique
leader instance; the smallest instance is `n=2`.

### M9. Supplied asymmetry is not sufficient for local constructibility (locality bounds)

Give the nodes of an even cycle unique identifiers, so the initial state breaks
every symmetry (`S_0` trivial). A synchronous `t`-round local algorithm sees only
the `t`-neighbourhood. Linial (1992) proves:

* Theorem 2.1 (p. 195): a synchronous algorithm finding a maximal independent
  set in a labeled `n`-cycle needs at least `(1/2)(log* n − 1)` time, and
  3-coloring needs at least `(1/2)(log* n − 3)`; the same bounds hold for
  randomized algorithms.
* Theorem 2.2 (p. 196): 2-coloring a labeled `2n`-cycle with labels from
  `{1,…,2n}` needs at least `n−1` time.
* Corollary 2.1 (p. 197): randomization does not reduce the time required to
  properly color a given graph with a given number of colors in this model.

Non-implication:

> Fully broken symmetry (unique IDs) does not imply that arbitrary organized
> patterns are locally reachable in short time.

Symmetry breaking and locality/resource structure are independent constraints:
no IDs makes leader election impossible (M8), while IDs alone do not make a
2-coloring of an even cycle fast. Randomization is also task- and model-dependent:
it helps leader election (Boldi et al.) but not these coloring lower bounds
(Linial Corollary 2.1).

### M10. Law asymmetry does not imply realization asymmetry

Same `V`, `Γ`; define `f(00)=11`, `f(01)=11`, `f(10)=00`, `f(11)=00`. Then `f`
is **not** `S_2`-equivariant: `τf(01)=τ(11)=11` while
`f(τ01)=f(10)=00`. Starting from `x_0 = 00`, however, the trajectory is
`00 → 11 → 00 → …`, all symmetric. Non-implication:

> A law with a preferred site/index does not force asymmetric realizations;
> asymmetry of the law can be confined to parts of state space that the
> `Γ`-fixed trajectory never visits.

Together with M3/M5 (symmetric law + schedule/noise breaks symmetry) this shows
that "law symmetry" and "realization symmetry" are logically independent unless
determinism is also assumed.

### M11. Symmetric stochastic laws can fail typicality (probability neither 0 nor 1)

Same `V`, `Γ`, `x_0 = 00`; kernel
`K(00,·) = (1/4)δ_{01} + (1/4)δ_{10} + (1/2)δ_{11}`, with `01, 10, 11`
absorbing. `K` is `S_2`-equivariant; `μ` is `S_2`-invariant; the `S_2`-invariant
target `P = {01,10}` is reached with probability `1/2` (and with probability
`1/2` the system ends in the symmetric `11`). Non-implication:

> Symmetric law and symmetric initial state do not imply probability 1 (or 0) of
> an invariant target; "typical" must mean a specified measure and almost-sure
> recurrence/absorption analysis, not merely invariance.

This is a finite-state caution about eventual-probability zero–one laws: those
need the appropriate infinite independent-randomness/tail structure (Fraigniaud
et al. use Kolmogorov's zero–one law under their model), not just symmetry.

### Implication summary table

| Statement | Holds? | Witness |
|---|---|---|
| law `Γ`-sym. + `x_0` `Γ`-fixed + deterministic `f` ⇒ all states `Γ`-fixed | yes | Prop. 2.1 |
| asymmetric fixed points exist + law symmetric ⇒ reachable from symmetric `x_0` | no | M1 |
| asymmetric initial state ⇒ persistent asymmetric organization | no | M2 |
| law `Γ`-sym. + `x_0` `Γ`-fixed + stochastic equivariant ⇒ each realization symmetric | no | M3 |
| symmetric distribution ⇒ symmetric realization | no | M3 |
| symmetric distribution ⇒ symmetric initial state or single mechanism | no | M4 |
| each realization has nontrivial stabilizer ⇒ distribution `Γ`-invariant | no | M4 variant |
| uniform local rule ⇒ interchangeable sites | no | M6 |
| law not `Γ`-symmetric ⇒ asymmetric realization | no | M10 |
| nontrivial sustained temporal activity ⇒ symmetry breaking | no | M7 |
| broken symmetry (IDs) ⇒ fast/local constructibility | no | M9 |
| symmetric law + symmetric initial state + stochastic ⇒ target probability 1 | no | M11 |
| `Γ`-invariant target ⇒ deterministically reachable | no | M3, M8 |
| deterministic reachable target `h` ⇒ `S_0 ≤ Stab(h)` | yes | Prop. 2.1 / Cor. 2.1b |
| `S_0 ≤ Stab(h)` ⇒ deterministic reachability | no | M1-type obstructions |
| `Γ`-invariant distribution on a free orbit ⇒ outcome entropy `log_2 |Γ|` | yes | Prop. 2.4 |

## 4. Distributed symmetry-breaking literature: primary-source record

This section records exactly what was read and what each result establishes.
"PDF p." means the page of the retrieved PDF; journal page numbers are given
where the running heads were visible.

### 4.1 Deterministic anonymous networks: impossibility and exact characterizations

**Angluin (1980).** D. Angluin, "Local and global properties in networks of
processors (Extended Abstract)", *STOC '80*, pp. 82–93, DOI
10.1145/800141.804655. *Access:* ACM page returned 403 and no open PDF was
located; metadata/abstract record and restatements in the primary literature
below were read. The result is the standard impossibility of deterministic
leader election in anonymous symmetric networks (e.g. a ring of four nodes):
processors with identical states and the same deterministic program remain
identical, so no unique leader can be designated. Itai & Rodeh (1990, §1, p. 1)
state the result as: no single program running on all vertices of an arbitrary
ring designates a unique leader in finite time, because symmetry cannot be broken
without allowing either an infinite computation or an erroneous result. This
access limitation is recorded rather than papered over.

**Johnson & Schneider (1985).** R. E. Johnson and F. B. Schneider, "Symmetry
and similarity in distributed systems", *PODC '85*, pp. 13–22, DOI
10.1145/323596.323598; PDF:
<https://www.cs.cornell.edu/fbs/publications/SymAndSim.pdf>. Read in full
(extracted text). Key items:

* Definition of *similarity* as model-independent semantic symmetry; a system
  is symmetric if nodes are similar; *selection problem* (exactly one selected,
  stable); schedules: general, fair (each processor infinitely often), bounded
  fair (each processor at least once in every window of length `k`).
* **Theorem 1** (p. 14): there is no selection algorithm for a system in their
  class `S` with general schedules (proof: continue a selecting schedule so the
  selected processor never runs again; they note this is the FLP halting-failure
  phenomenon).
* **Theorem 7** (§5): a family of systems in their model `Q` has a
  selection algorithm iff there is a set `ELITE` of similarity labels such that
  every system in the family contains exactly one processor with a similarity
  label in `ELITE`. (This is an exact characterization of selection in a
  homogeneous family: the family must supply a unique semantic label.)
* **Theorem 10** (p. 20): graph-theoretically symmetric nodes in a system in `Q`
  are similar. **Theorem 11** (pp. 21–22): in a distributed, symmetric,
  deterministic system in `L` with a symmetric equivalence class of prime size
  `j`, all `j` processors in the class are similar; hence the five-philosopher
  Dining Philosophers problem has no symmetric deterministic solution, while
  six (composite) does.
* Discussion "Encapsulating asymmetry" (p. 21): systems in `Q` cannot break
  symmetry; implementations that can break symmetry must explicitly introduce
  asymmetry; randomized programs are more powerful than deterministic ones.
  This is directly relevant to the program: supplied locks/ports/initial
  asymmetric states are "encapsulated asymmetry", not spontaneous organization.

**Yamashita & Kameda (1996).** M. Yamashita and T. Kameda, "Computing on
anonymous networks. I. Characterizing the solvable cases", *IEEE Transactions on
Parallel and Distributed Systems* 7(1):69–89, DOI 10.1109/71.481599; PDF:
<https://www2.cs.sfu.ca/~tiko/publications/anonyPt1.pdf>. Read key sections.

* Definition 1 (§3.1): the *view* `T^f(v)` of `G` from `v` under a local port
  labeling `f` is an infinite rooted edge-labeled tree of all walks from `v`.
  Two vertices with similar views are indistinguishable to any distributed
  algorithm; Lemma 5 shows every algorithm's information is contained in the
  finite view. Lemma 3 (attributed to Norris 1995) states `T(u) ≡ T(v)` iff the
  depth-`n−1` truncations are isomorphic.
* Definition 2: *symmetricity* `σ(G) = max_f s_f`, where `s_f = n/|T^f|` is the
  number of vertices sharing a view under `f` (Corollary 1 shows it is the same
  for all view classes). Proposition 3: `σ(G)` divides `n` (and each degree
  count). Thus symmetricity is a divisibility obstruction: a graph with
  `σ(G)>1` has at least two indistinguishable vertices in the worst labeling.
* **Theorem 1** (§4.1): `σ(G) = 1` iff `G` is in `D^topology(ELECT-LEADER)`
  (the class of graphs on which leader election is solvable when the topology is
  known). Lemma 6 gives the positive direction (elect the smallest finite view);
  Lemma 7 the negative direction (two similar vertices run identically).
* Abstract: for each of four information regimes (no information, upper bound
  on `n`, exact `n`, topology), the solvable classes are characterized via
  symmetricity; Proposition 1 gives the inclusion chain `D^noinfo ⊆ D^upbound ⊆
  D^size ⊆ D^topology`. The theorem to quote for the topology-known
  case is Theorem 1; the remaining regimes are characterized in later sections
  and in Part II. This confirms that "knowing the size/topology" can supply
  enough asymmetry to break symmetricity or can still leave it.

**Boldi, Shammah, Vigna, Codenotti, Gemmell & Simon (1996).** "Symmetry
breaking in anonymous networks: characterizations", *ISTCS 1996*, IEEE Computer
Society, pp. 16–26; PDF:
<https://static.aminer.org/pdf/PDF/000/451/420/symmetry_breaking_in_anonymous_networks_characterizations.pdf>.
Read in full (extracted text, 11 PDF pages). Key items:

* §5 defines anonymous election (`all processors start from the same initial
  state`; exactly one reaches the election state) and weak election (either one
  leader or all detect impossibility).
* §6 Definition 1 (fibration), Lemma 1 (universal fibration at `p` is the
  processor's view), Lemma 2 (`μ_G : G → Ĝ` factors through every fibration).
* **Theorem 2** (PDF p. 6): for each labelled network there is a weak election
  algorithm; there is an election algorithm exactly when `G` is **not properly
  fibred** (in the asynchronous activation model, only discrete fibrations are
  considered). Proof: processors in the same fibre have the same view and stay
  in the same state, so a proper fibration prevents a unique leader.
* §9 **Theorem 9** (PDF pp. 8–9): if `H` is symmetric and all processors know the
  number `n` of nodes, weak election is possible. **Corollary 1** (PDF p. 9):
  for every `n > 1` it is impossible to elect a leader in `K_n` in the
  synchronous model, even with port awareness. **Corollary 2** (PDF p. 9): with
  port awareness, `K_{i,j}` admits a leader election algorithm iff `i` and `j`
  are relatively prime.
* §10.3 (PDF p. 10): randomized leader election. **Theorem 1** (section 10.3):
  a randomized algorithm elects a unique leader with probability `1 −
  1/poly(n)` using `O(log n)` random bits per processor (text says
  `O(log n)` coins at each processor; the simpler algorithm randomizes port
  labels and then runs the deterministic algorithm). **Theorem 2** (section
  10.3, proof sketch for `K_n`): there are `n`-vertex graphs requiring
  `Ω(log n)` random bits per processor to elect a leader; if there are fewer than
  `n` distinct bit strings, two processors have identical views and election is
  impossible.
* This is the sharpest source for "minimum randomness is model-dependent": with
  known `n` and symmetry, detection of impossibility is possible; election in
  `K_n` is not; private random bits of logarithmic length per processor make it
  w.h.p. possible.

**Norris (1995).** N. Norris, "Universal covers of graphs: isomorphism to depth
`n−1` implies isomorphism to all depths", *Discrete Applied Mathematics*
56(1):61–74 (1995). Not read directly; used through Yamashita–Kameda Lemma 3 and
Boldi et al. Theorem 1 / references. It supplies the finite-view collapse behind
color-refinement-style indistinguishability.

### 4.2 Randomized symmetry breaking, correlated randomness, topology

**Itai & Rodeh (1990).** A. Itai and M. Rodeh, "Symmetry breaking in
distributed networks", *Information and Computation* 88(1):60–87, DOI
10.1016/0890-5401(90)90004-2; PDF:
<https://csaws.cs.technion.ac.il/~itai/publications/lord/all.pdf>. Read abstract
and §§1–2. They consider an anonymous ring with processors having independent
random number generators. Deterministic leader election is impossible; their
probabilistic algorithms may run forever but terminate in finite expected time.
For known `n`: synchronous simple algorithm uses on average at most `2.442 n`
transmitted bits and `O(n)` time; more sophisticated algorithms trade time and
communication; asynchronous average `O(n log n)` bits. **Theorem 2.1** (manuscript
p. 4): the expected number of phases `l(a)` to reduce `a` active processors to
one converges to `2.441716...`. If `n` is not known, finding it is only possible
with high probability / message termination caveats (abstract, §4); correctness
and explicit termination cannot both be guaranteed in general. This is a primary
source for the fact that randomization is a genuine asymmetry resource but has
termination/error qualifications.

**Fraigniaud, Gelles & Lotker (2021).** P. Fraigniaud, R. Gelles and Z. Lotker,
"The topology of randomized symmetry-breaking distributed computing", *PODC
2021*, DOI 10.1145/3465084.3467936; arXiv:2105.11713 (v1, 25 May 2021); PDF:
<https://arxiv.org/pdf/2105.11713>. Read introduction and model. They study
input-free symmetry-breaking tasks (e.g. leader election) in synchronous
fault-free anonymous systems with `n` parties and `k` independent randomness
sources `R_1,…,R_k`, where `n_i` parties share source `R_i` (so randomness may be
correlated/identical). They show: eventual solvability probability is 0 or 1 via
tail/zero–one arguments (§1.1); with the consistency projection, a facet solves
the task iff a name-preserving simplicial map exists to some output facet.
Results stated in §1.2:

* **Theorem 4.1** (blackboard model): leader election is eventually solvable iff
  some randomness source `R_i` is connected to a single party.
* **Theorem 4.2** (message-passing with port numbers): leader election is
  eventually solvable iff `gcd(n_1, n_2, …, n_k) = 1`. If the gcd is 1, this
  holds for every port-number assignment; if gcd > 1, there exists a
  port-number assignment for which it is not eventually solvable.

They explicitly cite Angluin, Yamashita–Kameda, and Boldi et al. as the
deterministic characterizations; this paper sharpens the randomness-source side.
It shows that the "minimum asymmetry source" is not simply "some randomness":
correlations, model (blackboard vs ports/message passing), and divisibility
structure decide whether symmetry can be broken at all.

### 4.3 Locality and supplied identifiers

**Linial (1992).** N. Linial, "Locality in distributed graph algorithms", *SIAM
Journal on Computing* 21(1):193–201, DOI 10.1137/0221015; PDF:
<https://www.cs.huji.ac.il/~nati/PAPERS/locality_dist_graph_algs.pdf>. Read in
full. The model gives every vertex a unique ID (symmetry is broken by supplied
asymmetry). Results: Theorem 2.1 (p. 195, MIS and 3-coloring lower bounds on the
labeled `n`-cycle, same for randomized); Theorem 2.2 (p. 196, 2-coloring the
labeled `2n`-cycle requires `n−1` rounds); Corollary 2.1 (p. 197, randomization
does not help coloring in this model); Theorem 3.1 (p. 198, tree-coloring lower
bound). This is the standard primary source for the independence of locality
constraints from symmetry breaking: even total asymmetry does not make arbitrary
global organization locally constructible.

### 4.4 Physics and philosophy: Curie, SSB, and the ensemble

**Earman (2004).** J. Earman, "Curie's principle and spontaneous symmetry
breaking", *International Studies in the Philosophy of Science* 18(2–3):173–198,
DOI 10.1080/0269859042000311299; PDF:
<https://www.princeton.edu/~hhalvors/teaching/phi538_f2004/EarmanCurie.pdf>.
Read §2 (PDF pp. 4–5) and §3 (PDF pp. 6–7). His formulation is quoted in
Proposition 2.1 above; the three-factor diagnosis is on PDF p. 5. The bead-on-a-
rotating-hoop toy model (PDF §3) explicitly notes that an exactly symmetric
initial state `(θ(0)=0, θ̇(0)=0)` does not move to an asymmetric ground state
when the rotation rate crosses the critical value; some asymmetry/ensemble is
required. Earman also distinguishes three strands of SSB (PDF pp. 2–3),
including the QFT unitarily-inequivalent-vacuum strand; only the finite-
dynamical/ensemble sense is used here.

**SEP (Brading, Castellani & Teh).** K. Brading, E. Castellani and N. Teh,
"Symmetry and Symmetry Breaking", *Stanford Encyclopedia of Philosophy*, first
published 24 July 2003, substantive revision 1 August 2023,
<https://plato.stanford.edu/entries/symmetry-breaking/>. Read §§1, 3 and 4. §1
defines symmetry as invariance under a specified group of transformations and
stresses interchangeability of equal parts. §3 quotes Curie's two conclusions
(asymmetry creates the phenomenon; the symmetry elements of causes are found in
effects, but effects can be more symmetric) and discusses the received
"invariance of deterministic laws" formulation. §4 distinguishes exact,
approximate and broken symmetry; defines SSB via an infinitely degenerate set of
ground states in the infinite ferromagnet (infinite-volume superselection); and
states that "the symmetry of the 'cause' is not lost, it is conserved in the
ensemble of the solutions (the whole 'effect')". This is the conceptual source
for distinguishing a symmetric law/ensemble from asymmetric realizations.

**Norton (2016).** J. D. Norton, "Curie's Truism", *Philosophy of Science*
83(5):1014–1026; PDF:
<https://sites.pitt.edu/~jdnorton/papers/Curie_truism_final.pdf>. Read opening
and relevant discussion. Norton argues Curie's principle can be formulated as a
tautology, vacuous until instantiated: "a symmetry expresses an indifference in
a cause; we should expect that same indifference in the effect"; instantiation
requires specifying the causal relation, at which point the principle can fail
or succeed depending on what counts as cause and effect. This is a useful
alternative formulation for the program's "what is the law vs the schedule vs
the boundary condition" accounting: the accounting is only as strong as the
declared causal decomposition.

**Fraser (2016).** J. D. Fraser, "Spontaneous symmetry breaking in finite
systems", *Philosophy of Science* 83(4):585–605, DOI 10.1086/687263; PDF:
<https://eprints.whiterose.ac.uk/id/eprint/92103/7/Spontaneous%20Symmetry%20Breaking%20in%20Finite%20Systems.pdf>.
Read pp. 585–587 (journal running heads). The orthodox statistical-mechanics
characterization requires non-uniqueness of equilibrium states (Gibbs measures),
which occurs only in the thermodynamic limit; finite systems have a unique
canonical equilibrium distribution; he argues large finite systems can still
account for the success of the standard approach through approximate/dynamically
isolated sectors. This supports the qualification attached to M3/M11: the finite
models here are ensemble/dynamical symmetry breaking, not orthodox finite-volume
Gibbs SSB.

### 4.5 What the literature fixes and what it leaves open for Lane A

The deterministic distributed literature gives exact, graph-theoretic and
model-theoretic characterizations of when the symmetry of a homogeneous anonymous
system prevents a unique designated element: views/colour refinement (Norris;
Yamashita–Kameda), fibrations/covers (Boldi et al.), similarity (Johnson–
Schneider). They agree on the core mechanism: a residual automorphism/covering
that cannot be distinguished leaves groups of processors in identical states, so
no deterministic protocol can pick one. They also show that the right condition
depends on what is supplied: port awareness, complete port awareness, known
topology, known `n`, and symmetry of the graph change the answer (Yamashita–
Kameda Theorems; Boldi et al. Theorems 2, 9 and Corollaries 1–2). The randomized
literature shows that the asymmetry source can be independent random bits
(Itai–Rodeh; Boldi et al. §10.3), but the required amount and correlation
structure are model-dependent (Boldi et al. Theorems 1–2; Fraigniaud et al.
Theorems 4.1–4.2), and randomness does not help some locality tasks (Linial
Corollary 2.1). The philosophy/physics literature supplies the law/state/
ensemble distinction and warns that "spontaneous" has a weaker dynamical meaning
in finite systems than the thermodynamic Gibbs-measure meaning. None of these
sources supplies a general operational definition of sustained, self-maintaining,
cumulative organization; that remains the program's own problem.

## 5. Consequences for Program A and the seven levels

1. **Homogeneity checklist for any proposed homogeneous world.** (i) Declare
   the ambient relabeling group `Γ`, the transitivity/orbits on primitive loci,
   and whether `Γ = Sym(V)` or a smaller transitive group. (ii) Verify
   `Γ_law ⊇ Γ` for the full transition relation/kernel, including scheduler
   rules, event naming, port numbering, topology, and index tie-breaking; a
   uniform formula alone is insufficient (M6). (iii) Report `Γ_x0` (initial
   asymmetry is a seed, not spontaneous organization). (iv) Report the semantics
   of time/choice: deterministic map, nondeterministic event set, or stochastic
   kernel; if nondeterministic, state what the scheduler may know/do. (v) Report
   the target property's `Γ`-invariance and the stabilizer/orbit of its witnesses
   (Prop. 2.4 and Cor. 2.5). (vi) Report whether the claim is about the invariant
   event (some orbit) or a specific labelled witness; if the latter, report the
   selection entropy/scheduler information.
2. **Reading the seven levels.**
   * Level 2 (legally reachable / planner-achievable) can use schedule asymmetry
     as a free resource even when law and initial state are fully symmetric
     (M5); it is the weakest level and should not be reported as spontaneous.
   * Level 3 (typical endogenous) yields a `Γ`-invariant distribution only if
     the endogenous rule is `Γ`-equivariant; an invariant target may be reached
     with probability 1 (M3) or intermediate probability (M11); realized
     witnesses can all be asymmetric. Orbit entropy `log_2[Γ:H]` is the relevant
     bookkeeping for a symmetric distribution.
   * Level 4 (fair-schedule robust) needs event-level/causal-equivalence
     fairness, not only site fairness: a site-fair schedule can keep selecting a
     symmetry-preserving event forever (M5). This matches the program brief's
     warning to use causal-equivalence classes rather than naive linearization
     counts.
   * Level 5 (self-maintaining) requires the asymmetry to be retained or
     regenerated under disturbance/decay; a one-time asymmetric seed can be
     erased by a symmetric reset (M2). Repair may itself need a symmetry-breaking
     perturbation or an asymmetric store; that cost must be counted.
   * Levels 6–7 (self-enabling, unbounded cumulative development) are not
     settled by finite symmetry accounting. If cumulative organization requires
     persistent differentiated roles/boundaries, then it lies on the broken-
     symmetry side; if it can be uniform and synchronized, M7 shows temporal
     activity alone is not enough.
3. **What would count as a genuine homogeneous spontaneous-organization
   result.** A `Γ`-transitive law (ideally declared `Γ`) with `Γ`-fixed initial
   state, `Γ`-equivariant endogenous dynamics, and a `Γ`-invariant target event
   that becomes typical (probability 1 or an explicit asymptotic law) *without*
   a supplied root/index/port/topology asymmetry, with an explicit account of
   the orbit entropy/scheduler information and of persistence under disturbance.
   Differentiated organization will normally require a symmetric distribution
   over asymmetric realizations (M3) or a declared symmetry-breaking seed; it
   cannot arise deterministically from a symmetric state (Prop. 2.1).
4. **Open questions.**
   * Endogenous time: define histories as partial orders/event structures with-
     out a primitive schedule; decide whether `Γ` acts on temporal order; check
     whether results change for symmetric cyclic histories/travelling waves.
   * Infinite/asymptotic regimes: finite orbit entropy is a diagnostic, but
     unbounded families and infinite-volume limits (Fraser; SEP §4) need
     separate definitions; no claim here about thermodynamic SSB in finite toy
     models.
   * Operational organization: the models above measure differentiation/
     stabilizers of configurations/histories, not sustained self-maintenance or
     cumulative generativity; a symmetric uniform cycle (M7) and a noisy
     fluctuating state must not be confused with organization.
   * Representation invariance: the results are stated in a site-labelled
     specialization; transfer the ledger to an abstract transition system and
     to causal/operational equivalence classes (this is the program's general
     representation-invariance task).
   * Physical/quantum/gravity lifts: none attempted; all such lifts require
     additional axioms and remain unclaimed.

## 6. Source and access record

Search routes used (`web_search`): Angluin title/ring impossibility; Yamashita–
Kameda views/symmetricity; Boldi–Shammah–Vigna–Codenotti–Gemmell–Simon
fibrations/elections; Linial locality; randomized leader election anonymous
networks; Johnson–Schneider similarity; Itai–Rodeh symmetry breaking; Fraigniaud–
Gelles–Lotker randomized symmetry breaking topology; Norris universal covers;
Friedli–Velenik Gibbs definition (not used; direct retrieval failed); Curie's
principle, Earman, Norton, SEP, Fraser finite SSB. Primary texts read directly
(full text or cited sections): Johnson–Schneider 1985; Yamashita–Kameda 1996;
Boldi et al. 1996; Linial 1992; Itai–Rodeh 1990; Fraigniaud–Gelles–Lotker 2021;
Earman 2004; Norton 2016; Fraser 2016; SEP entry. Not read directly: Angluin
1980 (ACM metadata/abstract record only; 403 on ACM, no open PDF found; result
corroborated by Itai–Rodeh §1 and Boldi et al. references); Norris 1995 (read as
Lemma 3 of Yamashita–Kameda and cited in Boldi et al.).

```
[Ang80]   D. Angluin, Local and global properties in networks of processors
          (Extended Abstract), STOC '80, pp. 82-93, DOI 10.1145/800141.804655.
[BSV+96]  P. Boldi, S. Shammah, S. Vigna, B. Codenotti, P. Gemmell, J. Simon,
          Symmetry breaking in anonymous networks: characterizations, ISTCS 1996,
          IEEE Computer Society, pp. 16-26.
          URL: https://static.aminer.org/pdf/PDF/000/451/420/symmetry_breaking_in_anonymous_networks_characterizations.pdf
[FGL21]   P. Fraigniaud, R. Gelles, Z. Lotker, The topology of randomized
          symmetry-breaking distributed computing, PODC 2021,
          DOI 10.1145/3465084.3467936; arXiv:2105.11713.
[IR90]    A. Itai, M. Rodeh, Symmetry breaking in distributed networks,
          Information and Computation 88(1):60-87 (1990),
          DOI 10.1016/0890-5401(90)90004-2.
[Lin92]   N. Linial, Locality in distributed graph algorithms, SIAM J. Comput.
          21(1):193-201 (1992), DOI 10.1137/0221015.
[JS85]    R. E. Johnson, F. B. Schneider, Symmetry and similarity in distributed
          systems, PODC '85, pp. 13-22, DOI 10.1145/323596.323598.
[YK96]    M. Yamashita, T. Kameda, Computing on anonymous networks. I.
          Characterizing the solvable cases, IEEE TPDS 7(1):69-89 (1996),
          DOI 10.1109/71.481599.
[Nor95]   N. Norris, Universal covers of graphs: isomorphism to depth n-1 implies
          isomorphism to all depths, Discrete Applied Mathematics 56(1):61-74
          (1995) (used via [YK96] Lemma 3; not read directly).
[Ear04]   J. Earman, Curie's principle and spontaneous symmetry breaking,
          International Studies in the Philosophy of Science 18(2-3):173-198
          (2004), DOI 10.1080/0269859042000311299.
[Nor16]   J. D. Norton, Curie's Truism, Philosophy of Science 83(5):1014-1026
          (2016).
[SEP23]   K. Brading, E. Castellani, N. Teh, Symmetry and Symmetry Breaking,
          Stanford Encyclopedia of Philosophy (first published 2003; rev. 2023),
          https://plato.stanford.edu/entries/symmetry-breaking/.
[Fra16]   J. D. Fraser, Spontaneous symmetry breaking in finite systems,
          Philosophy of Science 83(4):585-605 (2016), DOI 10.1086/687263.
```
