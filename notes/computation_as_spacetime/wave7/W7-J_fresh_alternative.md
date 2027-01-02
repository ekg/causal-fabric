# W7-J — Local-View Complexes: a task-first, topological formulation of computation-as-spacetime

*Wave 7, independent lane W7-J. Timeboxed single pass. Part I below was derived from
`DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, and foundational Wave-1/Wave-2
problem statements, **before reading any Wave-6 synthesis or W6-J/fiber proposal
content** (see the independence log in §II.0 for one incidental grep hit). Part II (comparison with the
Wave-6-J realization-fiber proposal) was appended only afterwards; an independence log
with hashes is recorded in §II.0.*

**Status labels used throughout.** `[P]` = primary source read directly (PDF text
extracted and checked); `[P-abs]` = abstract/selected theorem pages read directly;
`[S]` = secondary/metadata only; `[LAB]` = exact deterministic computation in the
Wave-7 lab; `[ARG]` = argument or formulation of this note; `[OPEN]` = unresolved.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for
   coherent, extended, *sustained generative* computation to exist, and conversely
   which global causal/spacetime structures are compatible with local computational
   relationships and which are inevitable? `DIRECTION.md` also asks that the
   operational starting point be distinctions, transformations, dependence and
   composition, with no supplied global clock, foliation, metric, dimension, lattice or
   physical substrate, and that observable behavior, causal realization and geometric
   representation be separated.

2. **Alternative explanations and assumptions held open.** Competing primitives already
   in the corpus include event-token configuration/possibility fabrics (Wave 1
   `CANDIDATE_FOUNDATIONS_WAVE1.md`, `J1`), rewriting/process algebras, composition-first
   port algebras, tensor/sheaf compatibility, directed homotopy (`wave3/ALT_FRAMEWORK_D.md`),
   defect-flow homology (`wave4/ALT_FRAMEWORK_H.md`), and operational test statistics
   (`wave5/ALT_FRAMEWORK_G.md`). This lane deliberately starts from a primitive those
   formulations do not use: **a finite set of anonymous process roles together with
   local views and compatibility of views in a joint execution** (a combinatorial
   topology of executions). It does not assume an event-token set, a global partial
   order, a clock, a foliation, a metric, a lattice, or a probability/amplitude theory.
   The finite process set, the task specification and the model of computation are
   *declared supplied parameters*, not derived.

3. **What counts as conceptual advance, boundary result, or failure.** Advance: a
   formulation in which necessity for a declared class of computations is an exact
   topological obstruction with no event-token ontology, and which changes what the
   next cycle can say about observation, locality and forced structure. Boundary: an
   exact obstruction naming the hypotheses (model, task carrier map, non-degeneracy)
   and a positive control showing the obstruction is task-specific, not a vacuous
   limitation of the model. Failure for this lane: a reformulation that merely renames
   the layered carrier; a topological obstruction whose hypotheses secretly install the
   desired conclusion; a finite search illegitimately promoted to an all-parameter
   theorem; or a claim of emergent spacetime dimension/physics from a supplied process
   count.

4. **Avoiding proxy progress.** Theorem counts, check counts, runtimes, map counts and
   certificate counts are not progress. The load-bearing question is whether the
   primitive changes the ontology (no global event tokens or order), whether necessity
   becomes a precise no-lift statement rather than a constancy-on-a-fiber assertion, and
   whether the theory can be compared honestly with the prevailing formulation. The
   finite lab is evidence for exact finite claims, not a measure of conceptual progress.

5. **Unresolved, and what would redirect.** The formulation is a theory of *task
   solvability in a model*, not yet of *sustained generativity*: it has no analogue of
   repair, self-maintenance or open-ended construction. It has a supplied finite process
   set and a fixed input/output complex. If the next cycle needs generativity, it must
   either extend this formulation (unbounded/dynamic process sets, tasks that construct
   tasks) or record that this formulation is a boundary result about necessity only.
   What would redirect W7-J: finding that the protocol-complex obstruction is already
   fully captured by the realization-fiber schema without loss (then the fresh
   formulation is a presentation, not a different formulation), or that the topological
   formulation cannot represent a central class of causal fabrics at all.

---

## 1. Independent derivation: why start from local views rather than event tokens

The Wave-1/Wave-2 layered carrier takes as primitive a set `E` of event occurrence
tokens and a family `C ⊆ P(E)` of admissible histories, derives forcing order and
configuration-local order, and defines observers as substructures and observations as
maps on fabrics (`CANDIDATE_FOUNDATIONS_WAVE1.md` D1–D14; `wave2/WAVE2_BRIEF.md`
redirect 1–6). That carrier deliberately keeps *all events, including alternatives*,
in one object and treats a single actual history as a specialization. It also makes
necessity class-relative: forced properties are properties of an explicit class of
admissible realizations (`wave1/H1-realization-classes.md` §§1.3, 1.4).

`DIRECTION.md`'s operational opening suggests a different starting point: *something
can be distinguished from something else; transformations can occur; transformations
can depend on one another and be composed*. The distributed-computing topological
tradition supplies a mature mathematical object built from exactly these ingredients:

- a **process** is an anonymous role; its **local state/view** records what it has
  distinguished so far (its input and the views it has received);
- an **execution** is a finite set of local views that occur together, one per
  participating process; no ordering or global event identity is primitive;
- a **protocol** is a local program; it induces a **protocol complex** `P` whose
  vertices are pairs `(process, local view)` and whose simplices are the compatible sets
  of views arising in a single execution;
- a **task** is a relation between an input complex `I` and an output complex `O`;
  a protocol solves it when local decisions assemble a carried simplicial map `P → O`.

In this formulation there is **no set of global event tokens**: a local view is not an
element of a global event set, and the same local view can occur in many executions.
There is **no primitive causal partial order**: a simplex is a set of compatible views;
the only "past" a site has is the past already encoded inside its local view. There is
**no supplied time**: a communication round is a *subdivision operation* on a complex,
not a coordinate. There is **no metric or dimension** in the physical sense: the
complex has a combinatorial dimension equal to the number of participating processes
minus one, which is a supplied resource parameter, and the geometric information used
is connectivity and homology, not length or curvature.

This is also not the same as the previous alternative frameworks in the corpus:

- **Directed homotopy** (`wave3/ALT_FRAMEWORK_D.md`) takes a directed cubical carrier
  as primitive and studies path categories and 2-homotopy; here there is no carrier and
  no path-order primitive, and the obstruction is a chromatic map between a protocol
  complex and a task output complex.
- **Defect-flow homology** (`wave4/ALT_FRAMEWORK_H.md`) takes a supplied oriented
  2-complex and a conserved current; here complexes are generated by protocols and
  tasks, and homology is used only as an invariant of the output/protocol complex.
- **Operational test statistics** (`wave5/ALT_FRAMEWORK_G.md`) takes a family of
  operational probability laws as primitive; here there is no probability, no port test
  menu, and no marginal-consistency condition; the primitive is partial local views and
  their compatibility in an execution.
- **The layered event carrier** has a global event token set and a configuration
  family; here a *single execution* is a simplex and the whole fabric is the complex of
  all possible executions. In particular `Obs` is not a map from event-token fabrics to
  behaviors: observation is modeled internally by intersection with the star of a
  process-colored vertex.

The rest of Part I makes this precise and checks one exact topological obstruction with
a deterministic exact lab.

---

## 2. Definitions (primary source: Herlihy–Kozlov–Rajsbaum 2013; Herlihy–Shavit 1999)

**D1 (Chromatic simplicial complex).** A finite abstract simplicial complex `K` whose
vertices carry a color `χ(v) ∈ Π` from a finite process set `Π`, with `χ` injective on
every simplex. A simplicial map `φ: K → L` is *color-preserving* if
`χ_L(φ(v)) = χ_K(v)` for every vertex. `[P: HKR 2013 §3.4.1 (chromatic complexes), Def. 3.4.8 (color-preserving maps);
used throughout Ch. 8]`

**D2 (Task).** A (general) task is a triple `(I, O, Δ)` where `I` and `O` are pure
chromatic input/output complexes (vertices are uniquely identified by color and label),
and `Δ: I → 2^O` is a name-preserving (chromatic) carrier map: it is monotone
(`σ ⊆ τ ⇒ Δ(σ) ⊆ Δ(τ)`), and for each simplex `σ` of `I`, `Δ(σ)` is a nonempty
subcomplex of `O` that is pure of dimension `dim σ` and has vertex colors exactly
`names(σ)` (rigid and color-preserving). `[P: HKR 2013 Defs. 3.4.2, 3.4.9 and
8.2.1, p. 211; HS 1999 §2]`

**D3 (Protocol and protocol complex).** A protocol for `n+1` processes is
`(I, P, Ξ)` where `P` is a pure chromatic complex of final local views and
`Ξ: I → 2^P` is a chromatic strict carrier map with `P = ∪_{σ∈I} Ξ(σ)`. The protocol
*solves* `(I,O,Δ)` if there exists a chromatic simplicial **decision map**
`δ: P → O` with `δ(Ξ(σ)) ⊆ Δ(σ)` for every input simplex `σ`. `[P: HKR 2013 Defs. 8.4.1
and 8.4.2, pp. 221–222, Eq. (8.4.1)]`

**D4 (Model of computation).** A model is a class of protocols (for every input complex
`I`) with a fixed class of allowed local primitives and communication. The model used
for the sharp theorem below is the **wait-free layered immediate-snapshot read/write
model**: `n+1` asynchronous processes, atomic read/write registers, no fairness
assumption, any subset may fail by halting, and communication proceeds in layers of
immediate snapshots. `[P: HKR 2013 §8.4, pp. 221–228; HS 1999 §2]`

**D5 (Immediate-snapshot protocol complex as chromatic subdivision).** The protocol
complex of one layer of immediate snapshot on an input simplex `σ` is the standard
chromatic subdivision `Ch σ`; the protocol complex of `r` layers is `Ch^r σ` (and
`Ch^r I` for a complex). A vertex of `Ch σ` is a pair `(i, τ)` with `τ` a nonempty face
of `σ` containing color `i`; a set of such vertices with distinct colors is a simplex
iff the `τ`'s are totally ordered by inclusion and, whenever `i ∈ colors(τ_j)`, the face
attached to `i` is contained in `τ_j`. `[P: HKR 2013 Def. 3.6.3, pp. 93–94; §8.4.1
pp. 222–224; §8.4.2 pp. 226–227; Kozlov 2014 arXiv:1402.4707, Definition 3.1 and
Theorem 6.18, p. 29]`

**D6 (Interpretation table).** `[ARG]`

| Element of the formulation | Interpretation in the operational starting point |
|---|---|
| color `i ∈ Π` | anonymous process/locus role; supplied finite resource parameter |
| vertex `(i, v)` of `P` | one possible local state/view of `i`; its causal past is inside `v` |
| simplex `{(i_k, v_k)}` | a set of local views that are compatible in one execution; no order among them is supplied |
| facet/maximal simplex | a possible complete execution at the protocol's end |
| `τ` face of `σ` | sub-execution where only the processes in `names(τ)` have taken steps |
| two executions indistinguishable to `i` | their simplices share an `i`-colored vertex |
| one layer of immediate snapshot | chromatic subdivision `Ch(−)` |
| `r` layers / `r` rounds | `Ch^r`; a grading, not a global clock |
| protocol solving task | carried color-preserving simplicial map `P → O` |
| geometric content | homotopy type of `P` (connectivity, homology); not a metric or physical dimension |
| embedded observer `i` | the star of an `i`-colored vertex; its entire accessible record is its local view |
| supplied | `Π`, `I`, `O`, `Δ`, model class and subdivision operator |
| derived | `P` from a protocol, compatibility/indistinguishability, connectivity/homology, solvability |

**What is deliberately absent.** No event-token set, no global event identity across
executions, no global partial order/linearization, no external time coordinate, no
metric, no spatial lattice, no probability/amplitude, no assumption that an actual
execution is selected, and no physical/quantum/gravity interpretation. The dimension of
a complex is the number of participating processes minus one and is a supplied
parameter; it is not a derived spatial dimension.

---

## 3. Exact results

The first three results are established theorems, restated with their exact scope.
Proposition 4 is a homological restatement of the three-process/two-set-agreement
special case with a finite exact certificate; Proposition 5 is a finite sharp-contrast
certificate. No novelty is claimed for the impossibility theorems themselves.

### Theorem 1 (Asynchronous Computability Theorem; HS 1999 Thm 3.1, p. 875; HKR 2013 Thm 11.2.1, p. 291)

A decision task `(I,O,Δ)` has a wait-free layered immediate-snapshot read/write
protocol if and only if there is a chromatic subdivision `Div I` of `I` and a
color-preserving simplicial map

```
μ : Div I → O        with        μ(τ) ∈ Δ(carrier(τ, I)) for every simplex τ of Div I.
```

`[P: HS 1999 pp. 875–876; HKR 2013 p. 291 and Cor. 11.4.22 p. 304]`

**Scope.** Finitely many sequential processes; atomic read/write shared memory;
asynchronous wait-free executions (no fairness, any number of halting failures); the
model solves immediate snapshot. The theorem characterizes *solvability*, not
complexity, and is relative to the stated model. The "only if" direction is the one
needed for necessity: any solving protocol induces some chromatic subdivision and a
carried color-preserving map. `[P: HS 1999 §4–5, pp. 882–915]`

### Theorem 2 (Model-independent connectivity obstruction; HKR 2013 Thm 10.1.1, p. 268)

Let `I` be a non-degenerate input complex for consensus (it contains an edge `{v,w}`
with `view(v) ≠ view(w)`), `(I,O,Δ)` an `(n+1)`-process consensus task, and
`(I,P,Ξ)` a protocol such that `Ξ(σ)` is path-connected for every simplex `σ` of `I`.
Then `(I,P,Ξ)` cannot solve the task.

**Proof (from the primary source).** `δ(Ξ({v,w}))` is path-connected and lies in one
path-connected component of `O`. Each component of the consensus output complex is a
single simplex whose vertices all carry the same decision value, so `δ(Ξ(v))` and
`δ(Ξ(w))` must lie in the same component. But solving the task forces
`δ(Ξ(v)) ∈ Δ(v)`, `δ(Ξ(w)) ∈ Δ(w)`, and consensus defines `Δ(v)` (resp. `Δ(w)`) to be
the single vertex labeled with `view(v)` (resp. `view(w)`), which are distinct values.
Contradiction. `[P: HKR 2013 pp. 268–269]`

**Model-specific input (HKR 2013 Thm 10.4.7, p. 282).** For every wait-free layered
immediate-snapshot protocol and every input simplex `σ`, `Ξ(σ)` is `n`-connected
(hence path-connected for `n ≥ 0`). Combining the two gives the classical impossibility
of wait-free consensus in read/write memory; for two processes it is the connected
input complex versus disconnected output complex argument of HS 1999 §3.1, p. 877.
`[P: HKR 2013 pp. 282, 268–269; HS 1999 p. 877]`

**Structural reading.** The theorem separates two layers: a model-independent
structural premise (`Ξ(σ)` path-connected for each input simplex) and a model-specific
theorem that the model's protocols satisfy the premise. Necessity is a property of the
*fiber of the carrier map over an input simplex*, not of a set of static realization
tokens.

### Theorem 3 (Sperner obstruction for `k`-set agreement; HS 1999 Lemma 3.2 p. 880 and Thm 3.3 p. 881; HKR 2013 Thm 10.3.1 p. 277)

If the input complex `I` is non-degenerate for `k`-set agreement (some input simplex
has `k+1` distinct values) and `Ξ(σ)` is `(k−1)`-connected for every simplex `σ`, then
no protocol `(I,P,Ξ)` solves the `k`-set agreement task. In particular, the `k`-set
agreement task has no wait-free read/write protocol for `k ≤ n` (`n+1` processes, dimension `n`), i.e. for `k < n+1`.
`[P: HS 1999 pp. 880–881; HKR 2013 p. 277]`

The HS 1999 proof uses **Sperner's Lemma** (HS 1999 Lemma 3.2, p. 880): if `s(T)` is a
subdivision of an `n`-simplex `T` and `F: s(T) → T` sends every vertex into its
carrier, then some `n`-simplex of `s(T)` has all `n+1` distinct image vertices.
Applying this to the subdivided simplex with `n+1` distinct input values and a
`k`-set-agreement decision map (which can use at most `k` distinct values) forces a
simplex with all `n+1` values, which is not present in the output complex when `k ≤ n`.
The HKR proof replaces the manifold/Sperner argument with `(k−1)`-connectivity and
Sperner's lemma (HKR 2013 Thm 10.3.1, pp. 277–278). `[P]`

### Proposition 4 (homological certificate for the three-process, `k=2` fixed distinct-input case)

Let `T` be the chromatic 2-simplex with vertices `(P,0),(Q,1),(R,2)`, `I_T` its face
closure, and `O_T` the output complex of three-process `2`-set agreement on values
`{0,1,2}`: all chromatic simplices on subsets of `{P,Q,R}` with values in `{0,1,2}`
using at most two distinct values. Let `Δ_T(σ)` be the subcomplex of `O_T` with
`names ⊆ names(σ)` and `values ⊆ values(σ)`. Then no chromatic subdivision `Div(T)`
(in the sense of a subdivision operator with vertices over each face `τ ⊆ T` colored
from `τ`; HKR 2013 Def. 3.6.4 and §11.2) admits a color-preserving simplicial map
`μ: Div(T) → O_T` carried by `Δ_T`.

**Proof (homological route).** Write `γ` for the oriented boundary 1-cycle
`[(P,0),(Q,1)] + [(Q,1),(R,2)] − [(P,0),(R,2)]` in `O_T`.
1. Exact computation `[LAB]` gives `H_1(O_T; Q) ≅ Q` and `[γ] ≠ 0` in `H_1(O_T; Q)`.
2. Let `μ` be carried by `Δ_T`. At each corner vertex of `T` the singleton face forces
   `μ(P_0) = (P,0)`, `μ(Q_1) = (Q,1)`, `μ(R_2) = (R,2)`.
3. On a boundary edge `e = {P_0,Q_1}` of `T`, every simplex of `Div(e)` has carrier
   contained in `e`, so `μ(Div(e)) ⊆ Δ_T(e)`, the 4-cycle on names `{P,Q}` and values
   `{0,1}`. Thus `μ(Div(e))` is a path from `(P,0)` to `(Q,1)` in that 4-cycle. Any
   such path is homologous, relative endpoints, to the direct edge `[(P,0),(Q,1)]`:
   the difference is a multiple of the 4-cycle on `{P,Q}×{0,1}`, and that 4-cycle is a
   1-boundary in `O_T` (it lies in the 2-value subcomplex on processes `{P,Q,R}` and
   values `{0,1}`, a combinatorial 2-sphere). Likewise on the other two edges.
4. Hence `μ(∂ Div(T))` is homologous in `O_T` to `γ`. But `μ` extends over the disk
   `|Div(T)|`, so `μ(∂ Div(T))` is a 1-boundary in `O_T`. Therefore `[γ] = 0`, a
   contradiction. ∎

**Evidence `[LAB]`.** The lab computes, with exact rational boundary-matrix ranks:
`f(O_T) = (9, 27, 21)`, `Betti(O_T) = (1, 1, 3)`; `γ` is a 1-cycle and is not a
1-boundary; all nine two-name/two-value 4-cycles are 1-boundaries in `O_T`;
`Ch(T)` has `f = (12, 24, 13)` and `Betti = (1, 0, 0)`. In addition, an exhaustive
enumeration of all `1728` colour-preserving vertex maps `Ch(T) → O_T` that respect the
vertexwise part of the carrier condition finds that **every one** has a triangle with
three distinct image values (the finite Sperner statement), so `0` are carried
simplicial maps. This is a finite certificate for the one-round case; the homological
argument covers any chromatic subdivision, and HS 1999 Theorem 3.3 covers all `k ≤ n` (`n+1` processes).
`[P: HS 1999 pp. 880–881; LAB]`

**Scope caution.** Proposition 4 is a special-case restatement of Theorem 3, not a new
impossibility theorem. Its value is to exhibit a homological necessity certificate
(`[γ] ≠ 0` in the output complex) in the formulation and to connect it to exact finite
computations.

### Proposition 5 (sharp contrast: quasi-consensus on the same complex and model)

Let `I` be the two-process binary input 4-cycle and let the one-round protocol complex be
`Ch(I)` (`f = (12,12)`, connected, Betti `(1,1)`). Consider two tasks with the same
`I` and the same model:

- **Binary consensus:** `O_cons` has two disjoint edges `{(P,0),(Q,0)}` and
  `{(P,1),(Q,1)}`; `Betti(O_cons) = (2,0)` with two connected components. Exhaustive
  search finds `0` carried color-preserving maps out of `16` vertexwise-carrier
  candidates.
- **Quasi-consensus** (HS 1999 §3.2, pp. 878–879; HKR 2013 p. 292): `O_quasi` adds the
  single mixed output edge `{(P,1),(Q,0)}` and forbids only `{(P,0),(Q,1)}`. `O_quasi` is
  a 3-edge path, `Betti = (1,0)`, and exhaustive search finds `3` carried maps out of the
  same `16` candidates.

Thus adding one allowed output edge, with the same input complex, subdivision,
process count and model, changes the fiber of carried maps from empty to nonempty. This
is a sharp finite control showing that the obstruction is task/carrier-map-specific and
not an artifact of the model or the subdivision. `[P: HS 1999 §3.2; HKR 2013 §11.2
p. 292; LAB]`

**Task composition / hierarchy (adjacent but not generativity).** In this formulation
one can ask when one task implements another: HKR 2013 prove that set agreement
implements weak symmetry-breaking (Thm 9.4.3, p. 256) but not conversely (Thm 9.4.4,
p. 260; Cor. 9.4.5). This is the closest analogue in this formulation to "computation
constructing computation": tasks are resources, reductions are constructions, and there
are strict separations. It is *not* a theory of sustained generativity; see §5. `[P]`

---

## 4. Deterministic lab

**Files.** `experiments/computation_as_spacetime/wave7/W7_J_fresh_alternative/protocol_complex_lab.py`
(stdlib only: `fractions`, `itertools`, `sys`; no external packages, no randomness).

**Exact command.**

```
cd /home/erikg/causal-fabric
python3 experiments/computation_as_spacetime/wave7/W7_J_fresh_alternative/protocol_complex_lab.py
```

**Result.** Exit code `0`; `ALL CHECKS PASSED` (runtime ≈ 1 s on the run recorded below).
Key exact outputs:

```
Chi(T) f={0: 12, 2: 13, 1: 24} Betti={0: 1, 1: 0, 2: 0}
Chi(C4) f={0: 12, 1: 12} Betti={0: 1, 1: 1}; O_cons Betti={0: 2, 1: 0}
O_quasi Betti={0: 1, 1: 0}; quasi carried maps=3/16
consensus carried maps=0/16
O_T f={1: 27, 2: 21, 0: 9} Betti={0: 1, 1: 1, 2: 3}
2-set agreement carried maps=0/1728
Chi^2(C4) f={1: 36, 0: 36} Betti={0: 1, 1: 1}
Chi^2(T) f={1: 267, 2: 169, 0: 99} Betti={0: 1, 1: 0, 2: 0}
```

**What the lab certifies.**
- `Ch(T)` is connected and contractible (`f = (12,24,13)`), and `Ch^2(T)` is connected
  and contractible (`f = (99,267,169)`); `Ch(C4)` and `Ch^2(C4)` are connected with
  Betti `(1,1)`. These are exact rational computations on explicit simplicial complexes.
- `O_T` has `H_1 ≅ Q` generated by `γ`, and `γ` is not a 1-boundary; each of the nine
  two-name/two-value 4-cycles is a 1-boundary in `O_T`.
- All `1728` vertexwise-carrier-preserving colour maps `Ch(T) → O_T` fail the simplex
  condition; all `16` candidates fail for two-process consensus; `3/16` succeed for
  quasi-consensus. The enumeration is exhaustive over the declared candidate set, not
  sampled.
- The one-round `Ch(C4)` and `Ch(T)` computations are exact; the all-round statements
  come from Theorems 1–3, not from extending the search.

**What the lab does not certify.**
- It does not prove Theorems 1–3; those are primary-source results with their own
  proofs (HS 1999 §§4–5; HKR 2013 Chs. 10–11), read directly.
- It does not check every subdivision of `T` exhaustively; the homological argument
  covers arbitrary chromatic subdivisions, and the finite search is only a certificate
  for `Ch(T)` (one layer).
- It does not test infinite process sets, non-classical models, or any generativity
  property.

---

## 5. What the formulation says — and does not say — about `DIRECTION.md`

**What it contributes.**

1. **Necessity without event tokens or a global clock.** The formulation makes the
   operational starting point literal: a site's state is a local view; an execution is
   a compatible set of views; a protocol is a local program; a task is a carrier map
   between input and output complexes. Solvability is the existence of a carried
   chromatic simplicial map. This gives an exact, non-vacuous necessity theory
   (Theorems 1–3) that quantifies over a declared model of computation and does not
   assume a primitive poset, foliation, lattice, metric or physical substrate.

2. **A different notion of forced structure.** The forced object is a property of the
   *space of executions*: connectivity/homology of the protocol complex, and the
   non-existence of a carried map to the output complex. It is not a constant property
   of a set of static realizations, and it is not a metric dimension. For example,
   the two-process consensus obstruction is the mismatch between a connected protocol
   complex and a disconnected output complex; the three-process set-agreement
   obstruction is the nonzero winding of a boundary loop around the single `H_1`
   generator of `O_T`. Both are *relative* invariants: they depend on the task's
   output complex and carrier map, not only on the model.

3. **A local-to-global structure with no global actuality.** The protocol complex
   records all possible executions, glued along indistinguishable local views. No
   execution is selected; no global event identity is needed across executions. An
   embedded observer (a color) sees only its vertex in an execution simplex; composite
   observers see faces. Existence in the complex and accessibility to a local view are
   distinguished without a global event set.

**What it does not say.**

1. **No sustained generativity.** This is the central gap relative to `DIRECTION.md`.
   The formulation is a theory of one-shot task solvability. It has no predicate for
   repair, self-maintenance, reproduction, accumulation or open-ended constructional
   novelty. Task reductions (e.g. set agreement vs weak symmetry breaking, HKR 2013
   §9.4) are a compositional relation between task specifications, not sustained
   generative organization. Extending the formulation to tasks that build tasks or to
   unbounded/dynamic process sets is open `[OPEN]`.

2. **Supplied finite process set and fixed task.** The number of processes and the
   input/output complexes are supplied. The "dimension" of the complex is a supplied
   process count minus one, not an emergent spacetime dimension; connectivity/homology
   are combinatorial-topological invariants, not a Lorentzian or metric geometry. No
   claim of physical curvature, quantum structure, gravity or emergent dimension is
   made or implied.

3. **Classical deterministic, model-specific sharp theorem.** The sharp iff theorem
   (Theorem 1) is for wait-free layered immediate snapshot/read-write. The
   model-independent obstructions require a declared connectivity/homology premise on
   the protocol complex. The formulation does not by itself cover quantum/contextual
   processes, indefinite causal order, probabilistic protocols, Byzantine failures
   (though HKR 2013 Ch. 6 treats them in the same framework), or infinite process sets.
   `[P: HKR 2013 Ch. 6 exists; scoped out here]`

4. **No uniqueness/observability of the representation.** Different protocols for the
   same model and input complex can give different subdivisions/protocol complexes
   that are homotopy equivalent (indeed subdivisions of the same input complex); the
   formulation does not give a canonical protocol complex, only a class. The protocol
   complex is a possibility space, not a unique "the spacetime" of a computation.

**Failure conditions for this lane.** The formulation would fail as a fresh alternative
if it turned out to be merely a notational variant of the layered carrier (no change in
what can be said about necessity or observation), or if the topological obstruction
required installing the conclusion in the task definition. The sharp contrast in
Proposition 5 and the independence of the primitive from event tokens are the evidence
against those failures within the scope tested. It remains a partial answer to
`DIRECTION.md`, not a complete replacement.

---

## 6. Residual risks and unresolved items

- **Finite-to-general gap.** The exhaustive enumeration covers `Ch(T)` and `Ch(C4)`
  only. The general impossibility statements are primary-source theorems; the
  homological restatement (Prop. 4) is valid for any chromatic subdivision under the
  stated carrier conditions. Do not cite the `1728` count as an all-parameter proof.
- **Homological step 3.** The claim that any path in the two-value 4-cycle is
  homologous relative endpoints to the direct edge relies on the 4-cycle being a
  boundary in `O_T`; the lab checks this for the three value pairs. The argument is
  finite and exact for three processes and `k=2`; it does not generalize without care to higher process counts
  (where the relevant connectivity/homology obstruction must be recomputed).
- **Primary-source reliance.** The Asynchronous Computability Theorem and the
  connectivity/Sperner impossibility results were read from the primary monograph and
  journal article (exact page/theorem locators below). The proof of the ACT is long and
  was not independently reproved here; the lab does not verify it. It is used as a cited
  theorem within its stated scope.
- **No generativity.** The formulation does not answer the central sustained
  generativity question; it should be treated as a boundary/structural result on
  necessity, not as a solution to the program. Whether a protocol-complex analogue of
  constructional generativity exists is open.
- **No physical lift.** "Time as subdivision" and "geometric content as homotopy type"
  are mathematical analogies inside a declared model. They are not claims about
  physical time, physical dimension, curvature, quantum gravity or agency.

---

## 7. Sources and evidence ledger

### Primary sources read directly (PDF extracted and theorem text checked)

- **[P] M. P. Herlihy and N. Shavit, "The Topological Structure of Asynchronous
  Computability," *Journal of the ACM* 46(6), November 1999, pp. 858–923, DOI
  10.1145/331524.331529.** Read from the Yale Aspnes mirror PDF
  `https://www.cs.yale.edu/homes/aspnes/pinewiki/attachments/CS425%282f%29Schedule/HerlihyShavit1999.pdf`
  (66 PDF pages; PDF page 18 = journal p. 875). Used: §3.1 binary consensus argument
  (p. 877); Theorem 3.1 (Asynchronous Computability Theorem, p. 875); Lemma 3.2
  (Sperner's Lemma, p. 880); Theorem 3.3 (k-set agreement, p. 881); §3.2
  quasi-consensus (pp. 878–879); §4.1 protocol complexes (p. 882 ff.).
- **[P] M. Herlihy, D. Kozlov and S. Rajsbaum, *Distributed Computing through
  Combinatorial Topology*, Morgan Kaufmann, 2013, ISBN 978-0-12-404578-1.** Read from
  `https://dfklab.com/wp-content/uploads/2021/01/distr.pdf` (431 pages; printed page
  numbers = PDF page numbers). Used: Def. 3.6.3 (standard chromatic subdivision,
  pp. 93–94); Def. 8.2.1 (task, p. 211); Defs. 8.4.1–8.4.2 (protocol, decision map,
  pp. 221–222); §8.4.1–8.4.2 (one-layer and multi-layer immediate snapshot complexes,
  pp. 222–228); Theorem 9.3.6 and Cor. 9.3.7 (no manifold protocol for set agreement,
  p. 251); Theorem 9.4.3 (p. 256), Theorem 9.4.4 and Cor. 9.4.5 (p. 260); Theorem
  10.1.1 (connectivity obstruction, p. 268); Theorem 10.3.1 (k-set agreement and
  (k−1)-connectivity, p. 277); Theorem 10.4.7 (n-connectivity of immediate-snapshot
  protocol complexes, p. 282); Theorem 11.2.1 (colored tasks ACT, p. 291); §11.2
  quasi-consensus (p. 292); Cor. 11.4.22 (p. 304).
- **[P-abs + theorem page] D. N. Kozlov, "Standard protocol complexes for the immediate
  snapshot read/write model," arXiv:1402.4707v1, 19 Feb 2014.** Fetched PDF; abstract,
  Definition 3.1, and Theorem 6.18 (p. 29): each immediate snapshot complex is
  simplicially homeomorphic to a simplex (via homeomorphism `P(r) ≅ P(χ(r))`).
  Supplementary support for the subdivision model; not used as a load-bearing premise.

### Metadata / search-only (not load-bearing)

- **[S]** Elsevier shop metadata for the HKR book (publisher Morgan Kaufmann, 2013,
  ISBN 978-0-12-404578-1), from a web search; the theorem statements themselves were
  read from the book PDF above.
- Search leads only, not used: Herlihy–Rajsbaum–Tuttle overview; Borowsky–Gafni and
  Saks–Zaharoglou (cited inside HS 1999 §3.3, p. 880, but their papers were not fetched
  here); `arXiv:1404.5813` (Kozlov topology of immediate snapshot complexes; not used).

### Internal sources read before Part I was written

`DIRECTION.md`; `COMPUTATION_AS_SPACETIME_PROGRAM.md`; `notes/computation_as_spacetime/orientation.md`;
`notes/computation_as_spacetime/wave1/CANDIDATE_FOUNDATIONS_WAVE1.md`;
`wave1/H1-realization-classes.md`; `wave1/J4-superseding-adversary.md`;
`wave1/C4-round32-34-spacetime.md` (excerpt); `wave2/WAVE2_BRIEF.md`;
`wave2/T1_generativity_predicate.md`; `wave2/FALSIFICATION_PROGRAM_WAVE2.md` (part);
`wave2/ALT_FRAMEWORK_A.md` and `B.md` (heads); `wave3/ALT_FRAMEWORK_D.md`;
`wave4/ALT_FRAMEWORK_H.md`; `wave5/ALT_FRAMEWORK_G.md`. **No Wave-6 synthesis or
W6-J/fiber proposal content was read before the end of Part I.** One incidental
keyword grep over the notes tree surfaced a single line from
`wave6/W6-H_source_page_maps.md` (a homotopy-basis citation in rewriting theory,
unrelated to this lane); it was not used.

---

## Part II — Comparison with the Wave-6-J realization-fiber proposal

*(Appended after Part I was written and hashed; see §II.0 below.)*

### II.0 Independence log

1. Part I (sections 0–7 above, ending before this Part II) was written
   before any Wave-6 synthesis or W6-J/fiber proposal content was opened. (One
   incidental early keyword-grep line from `wave6/W6-H_source_page_maps.md`, about a
   homotopy basis for rewriting, was seen over the whole notes tree; it contained no
   W6-J or realization-fiber content and was not used.) A byte snapshot was saved to
   `/tmp/W7-J_part1_snapshot.md` and its SHA-256 recorded:
   - `8530c581c5b634a7ea2c3157a22b2582f246d273876e519e082e2f6dd3f58e9a`
     (same hash for the note file and the snapshot), timestamp
     `2027-01-02T04:49:12Z` (UTC, from `date -u`).
2. Only after that hash was taken did I read
   `notes/computation_as_spacetime/wave6/W6-J_fresh_synthesis.md` (especially
   §4.2 the fiber proposal, §5.2 the reformulation, and §8 dated
   reconciliation), and grep `notes/computation_as_spacetime/wave6/SYNTHESIS_WAVE6.md`
   for mentions of W6-J/realization fibers. No other Wave-6 lane file was read in full.
3. The lab was extended after Part I to add two finite witnesses requested by
   the comparison (local-face solvability and the same-full-edge-output pair).
   Those additions are recorded in §II.4 and do not alter Part I's derivation.
   The pre-comparison snapshot hash above remains the audit anchor.

### II.1 The W6-J proposal, as stated

W6-J §4.2 proposes the **behavior-indexed realization fiber** as a single
top-level compression of the corpus: a class `𝔅` of operational
behaviors/tasks (test-statistic families, intervention-response tables, or
required interface functions); a declared class `ℜ` of realizations (classical
possibility fabrics, operator-valued processes, graphs/rules, process
matrices, …); a realization relation `R ⊂ ℜ × 𝔅` with projection `τ` (partial
semantics); an observation/access map `Obs : ℜ → Obs`; and a resource/encoding
grading `c : ℜ → Cost` (including every supplied metric, interface,
factorization or type syntax in `c`). For `b ∈ 𝔅`, the realization fiber is
`ℜ_b := {r : (r,b) ∈ R}` and the budget subfiber `ℜ_b^{≤c0}`. W6-J reads:
obstruction = empty subfiber; necessity/forcing = a property `P` true/constant
on the subfiber; recoverability = factorization through `Obs`; non-identifiability
= distinct realizations in the fiber; resource tradeoff = Pareto profile of
`c`; generativity = a progressive path/family in `R` (a parameterized sequence
of behaviors and realizing fabrics) with a declared novelty predicate and
quantifier. It claims this schema assumes no event ontology, no global order,
no Boolean actuality and no single carrier, and proposes it as the next-cycle
reformulation (W6-J §5.2). The Wave-6 synthesis records W6-J as a synthesis
proposal, not a theorem or test result (`SYNTHESIS_WAVE6.md` §2.10, §7/10).

### II.2 Absorption: the protocol-complex formulation as a declared realization theory inside the fiber schema

The fiber schema is set-theoretic enough to absorb Part I by a natural choice:

- `𝔅` = face-indexed tasks `b = (Π, I, O, Δ)` (finite chromatic complexes and a
  chromatic carrier map).
- `ℜ` = protocol realizations `r = (I, P, Ξ, δ)` (a protocol together with a
  candidate decision map) for a fixed model class.
- `R` = `{(r,b) : δ is a chromatic simplicial map and δ(Ξ(σ)) ⊆ Δ(σ) for all σ}`.
- `Obs(r)` = the task behavior induced by `δ` (partial; this is why W6-J's
  relation `R` with projection `τ` is used).
- `c(r)` = `(n, model descriptor, allowed rounds/primitives, …)`; the model of
  computation is part of the declared grading.

Under this reading:
- Theorem 2's obstruction for two-process consensus is an empty fiber at every
  model slice in the wait-free immediate-snapshot class.
- Theorem 3 / Proposition 4's obstruction for three-process two-set agreement
  on distinct inputs is an empty fiber.
- Proposition 5's contrast (consensus vs quasi-consensus) is nonempty vs empty
  fiber over two tasks that differ by one allowed edge.
- The protocol complex `P` and its homotopy/connectivity invariants are the
  realization-side structure; the homotopy type of `P` in the layered
  immediate-snapshot model is `I`'s homotopy type (see §II.4(3)), so a "geometric
  functional constant on the fiber" is here supplied by the input complex, not
  derived from behavior.
- W6-J's three-layer discipline is respected: task `(I,O,Δ)` is the
  observable/interface layer; protocol `(I,P,Ξ)` is the causal-realization
  layer; the homotopy/combinatorial representation is the mathematical layer.
  The supplied/derived split is explicit (Part I D6).

So **the fiber schema survives absorption**: Part I makes no claim that the
fiber language is false or unusable. Nothing in the protocol-complex theorems
violates fiber constancy, because any necessary property is by definition true
on every member of the fiber.

### II.3 What survives from the prevailing layered carrier/fiber schema

1. **The status discipline.** Supplied vs derived vs recoverable vs necessary
   vs representation-invariant is preserved and sharpened: in Part I, `Π, I, O,
   Δ`, the model and the subdivision operator are supplied; `P`, compatibility,
   local indistinguishability, connectivity/homology and solvability are
   derived; no metric, physical dimension or curvature is recovered.
2. **The inverse-problem grammar.** Obstruction, forcing, recoverability,
   non-identifiability and resource tradeoffs all map to fiber notions as in
   §II.2. The protocol theorems are a concrete, non-toy instance of the
   grammar.
3. **The negative geometry result.** The protocol-complex formulation does not
   derive a geometry from computation: the input complex is supplied, and in the
   layered immediate-snapshot model the protocol complex is a subdivision of it,
   hence homotopy equivalent to it (HKR 2013 §8.4.1–8.4.2; Kozlov 2014
   Theorem 6.18). The only "geometric" invariant used is connectivity/homology
   of a supplied complex; the only "dimension" is `|Π|−1`, a supplied process
   count. This reinforces W6-J §1.1 rather than contesting it.
4. **No event ontology, no global order, no Boolean actuality, no single
   carrier.** The protocol-complex formulation independently satisfies W6-J's
   pluralist constraint: its primitive is local views and compatible simplices,
   not a global event set or order. It can serve as one declared realization
   theory (the asynchronous-task/wait-free sector) among the schema's `ℜ`
   choices.
5. **Generativity is not delivered.** Part I's formulation is a one-shot task
   solvability theory; it agrees with W6-J §1.3 and §5 that sustained
   generativity is not solved. It offers a boundary warning: the model's own
   time step is homotopically inert (§II.4(3)), so repeated rounds cannot by
   themselves be a generative path.

### II.4 What changes: four precise refinements / limits of the fiber schema

**(1) The observable behavior in a partial-participation task is a face-indexed
carrier map, not a total input-output table.** A behavior recorded only on total
inputs does not determine the realization fiber. Finite exact witness `[LAB]`:
on the fixed mixed input edge `{P0,Q1}` with `O_cons = O00 ∪ O11`, define

- Task A: singleton `{P0} → (P,0)`, singleton `{Q1} → (Q,1)`, edge
  `→ O_cons` (the ordinary fixed-input consensus task);
- Task B: singleton `{P0} → (P,0)`, singleton `{Q1} → (Q,0)`, edge
  `→ O_cons` (an abstract task, not a valid consensus task);

Both have **identical full-edge allowed outputs** (`O_cons`), yet over the
one-round immediate-snapshot complex `Ch(edge)`:
- Task A has `0/4` carried maps (fiber empty; also impossible at every
  subdivision and in every round);
- Task B has `1/4` carried maps (fiber nonempty at one round).

So an `𝔅` whose elements are only total interface functions or full-input
output tables is under-specified for wait-free partial participation; the fiber
over such a behavior is not well-defined. The carrier map `Δ` on every face
(solo, pairwise, full) is the minimal datum. This is not a refutation of W6-J
(its `𝔅` already includes "required interface functions" and tasks), but it
sharpens what `𝔅` must contain for crash-tolerant computation: **face-indexed
carrier maps**, not total relations.

**(2) Obstruction is a non-lift around a cycle, not merely fiber emptiness.**
Fiber emptiness over the *joint* face-indexed task is extensionally equivalent
to impossibility, but it does not express the local-to-global structure that
produces the impossibility. Exact witness `[LAB]`: for the fixed distinct-input
2-simplex `T = {P0,Q1,R2}` and the three-process two-set-agreement task:

- every proper 1-face of `T` has a nonempty realization fiber: the restricted
  task on each of the three edges is solvable, and the search finds `4/4` valid
  carried maps on each `Ch(edge)`;
- the full 2-simplex `T` has an empty fiber: `0/1728` carried maps on `Ch(T)`,
  and Proposition 4 shows `[γ] ≠ 0` in `H_1(O_T; Q)`.

The obstruction lives in the failure of locally realized choices to glue around
the boundary of `T` (Sperner/monodromy). The fiber schema can state "ℜ_b = ∅";
it has no built-in object for the **winding/connecting obstruction** that
distinguishes this from a pointwise-impossible behavior, because it takes a
realization relation `R ⊂ ℜ × 𝔅` and not a map-of-complexes lift problem. If
the schema's `ℜ` elements are protocols/tasks with internal complexes, then the
obstruction is still a property of the realization theory; the protocol
formulation supplies the relative carrier map and the homotopy invariant that
make it a theorem (Theorems 1–3). What changes is that "necessity" is better
read as **non-existence of a carried map preserving a face-indexed relation**
rather than as a unary property constant on a fiber.

**(3) The model of computation is a qualitative parameter; the internal time
step is homotopically inert.** In the fiber taxonomy, `c : ℜ → Cost` is a
grading and the subfiber `ℜ_b^{≤ c0}` is a budget slice. The wait-free
immediate-snapshot model is not a scalar budget: it is a class of allowed local
primitives (atomic reads/writes/snapshots, wait-free termination). Changing the
allowed primitives can change solvability qualitatively; this is not a scalar
budget. The schema can absorb this only by making `c` a full model descriptor,
in which case `≤ c0` is no longer a resource ordering of the usual kind. More
sharply, the model's internal "time" is chromatic subdivision: for every layer
`r`, `Ch^r I` is a subdivision of `I` and hence homeomorphic to `I` (HKR 2013
Def. 3.6.4 and §8.4.1; Kozlov 2014 Thm 6.18), so all homotopy invariants of the
protocol complex are invariant under adding rounds; the lab checks `Betti(Ch(C4)) = Betti(Ch^2(C4)) =
(1,1)` and `Betti(Ch(T)) = Betti(Ch^2(T)) = (1,0,0)`. Therefore **the
model's time step produces refinement, not a new homotopy type or a new
solvability verdict**: a path/family in `R` that only increases the round count
at fixed task and input complex stays in one homotopy class and cannot change
whether the task is solvable. A process/site set
and task are also supplied, not generated. This is a structural limitation on
using repeated rounds as a generativity path in the fiber schema.

**(4) A second relation is needed for "computation constructing computation."**
W6-J defines generativity as a progressive path/family in the realization
relation `R ⊂ ℜ × 𝔅`. The closest exact construction relation in the protocol
theory is **task reduction/implementation**: HKR 2013 prove that set agreement
implements weak symmetry-breaking (Thm 9.4.3, p. 256) and, via the Moebius task
(Thm 9.4.4, p. 260), that weak symmetry-breaking does not implement set
agreement (Cor. 9.4.5). This is a
binary relation between tasks/models ("there is a protocol solving task B using
objects guaranteeing task A"), not a property of a fiber `ℜ_b` at a fixed `b`.
A single realization relation `R` plus fiber constancy cannot state it without
either (i) encoding the whole reduction as a new behavior in `𝔅`, or (ii)
adding a second relation/operation on `𝔅` or on `R`. If "generativity" or
"computation making computation" is in scope, the fiber schema must be
augmented by a **task-implementation/composition preorder**; fiber nonemptiness
and constancy alone do not provide it. This is not a logical counterexample to
the fiber definition, but it is a counterexample to the claim that the single
relation `R` + fiber constancy exhausts the corpus's constructional structure.

### II.5 Verdict on "counterexample to the realization-fiber formulation"

- **As a formal schema, no counterexample is established.** Given any chosen
  `ℜ`, `𝔅`, `R`, `Obs`, `c`, necessity is by definition fiber invariance and
  obstruction is fiber emptiness; the protocol formulation embeds as one
  realization theory (§II.2). The schema is broad enough to represent the
  majority of the Wave-1–6 results as fiber statements.
- **As a claim to exhaust the load-bearing structure, there are two sharp
  limits.** (i) A fiber over a total I/O behavior is not well-defined for
  wait-free partial-participation tasks: the same total full-edge output data
  supports an empty fiber (Task A, `0/4`) and a nonempty fiber (Task B, `1/4`).
  Face-indexed carrier data is required. (ii) The task-implementation preorder
  (e.g. set agreement implements weak symmetry-breaking, not conversely) is a
  relation between behaviors/models, not a unary property of a fiber; and the
  model's internal round step is homotopically inert, so fiber paths from
  increasing rounds alone cannot supply genuine generativity. These are
  refinements the next cycle should carry, not refutations.
- **What Part I contributes to the fiber reformulation.** It supplies a genuine
  alternative realization theory with no event-token ontology: tasks as
  face-indexed carrier maps, protocols as spaces of compatible local views,
  necessity as a carried-map/lift obstruction with exact finite witnesses. It
  agrees with W6-J's negative geometry result and its pluralism, and it gives
  concrete content to what `ℜ`, `𝔅`, `Obs`, `c` must be in the asynchronous
  distributed-computation sector. It does not claim to supersede the fiber
  schema; it locates where the schema needs face-indexed behavior, a relative
  obstruction map, a qualitative model parameter, and a second construction
  relation.

### II.6 Lab addendum after Part I (new finite witnesses)

The lab was extended after the comparison; all previous checks still pass. Current
deterministic summary (dimensions printed in ascending order; two consecutive
runs produced identical output):

```
Chi(T) f={0: 12, 1: 24, 2: 13} Betti={0: 1, 1: 0, 2: 0}
Chi(C4) f={0: 12, 1: 12} Betti={0: 1, 1: 1}; O_cons Betti={0: 2, 1: 0}
O_quasi Betti={0: 1, 1: 0}; quasi carried maps=3/16
consensus carried maps=0/16
O_T f={0: 9, 1: 27, 2: 21} Betti={0: 1, 1: 1, 2: 3}
2-set agreement carried maps=0/1728
proper 1-face fibers of T: valid=[4, 4, 4] totals=[4, 4, 4]
same-full-edge tasks: A=0/4, B=1/4
Chi^2(C4) f={0: 36, 1: 36} Betti={0: 1, 1: 1}
Chi^2(T) f={0: 99, 1: 267, 2: 169} Betti={0: 1, 1: 0, 2: 0}
ALL CHECKS PASSED
```

- For each of the three proper edges of `T`, `4/4` colour-preserving
  vertexwise-carrier maps are carried, so the local restrictions of the
  three-process two-set-agreement task are solvable.
- On the fixed mixed edge `{P0,Q1}`, Task A (consensus) has `0/4` carried maps;
  Task B (same full-edge output complex `O_cons`, different singleton `{Q1}`
  output) has `1/4`.
- The previous checks (`1728` candidates on `Ch(T)` → `0`; `16` on consensus →
  `0`; `16` on quasi-consensus → `3`; Betti invariance under `Ch` and `Ch^2`)
  are unchanged.

### II.7 Manifest and exact commands

**Created files (W7-J only; no prior file modified, no commit, no staged files).**
- `notes/computation_as_spacetime/wave7/W7-J_fresh_alternative.md` (this note).
- `experiments/computation_as_spacetime/wave7/W7_J_fresh_alternative/protocol_complex_lab.py`
  (stdlib deterministic lab).
- `experiments/computation_as_spacetime/wave7/W7_J_fresh_alternative/README.md`.
- `experiments/computation_as_spacetime/wave7/W7_J_fresh_alternative/tests/test_protocol_complex_lab.py`
  (stdlib `unittest` wrapper; 3 tests).

**Exact commands run.**
```
cd /home/erikg/causal-fabric
python3 experiments/computation_as_spacetime/wave7/W7_J_fresh_alternative/protocol_complex_lab.py
python3 -m unittest discover -s experiments/computation_as_spacetime/wave7/W7_J_fresh_alternative/tests -v
```
Both pass (exit code 0). The lab output was identical across two consecutive runs
(diff empty). SHA-256 of the pre-Wave-6 Part I snapshot:
`8530c581c5b634a7ea2c3157a22b2582f246d273876e519e082e2f6dd3f58e9a`.

**Residual risks for this note.**
1. The protocol-complex formulation answers a task-solvability/necessity question,
   not the sustained-generativity question of `DIRECTION.md`; this is a declared
   scope limit, not an oversight.
2. Theorems 1–3 are cited primary-source results; the lab does not reprove them.
   Proposition 4's homological proof was hand-checked and its finite data computed
   exactly, but it is a special case of the cited set-agreement impossibility and is
   not claimed as a new theorem.
3. The finite enumerations (`1728`, `16`, `4`) are exhaustive only over the declared
   candidate sets for the stated one-round complexes; general all-round claims rely
   on the cited theorems and the homological argument.
4. The comparison with W6-J is a structural/interpretive analysis, not a formal
   refutation of the fiber schema; the stated limits (face-indexed behavior, relative
   obstruction, homotopically inert rounds, need for a second construction relation)
   should be checked against W6-J's intended generality.
5. No external novelty, physical, quantum, curvature, gravity or agency claim is made.
