# Counterexample Hunter: Adversarial Memo on Deriving Spacetime from Behavior

**Fresh-lane scope.** This memo was produced by reading only `NECESSARY_SPACETIME_PROGRAM.md` and checking external literature via web search/fetch. I did not consult `manuscript_necessary_spacetime.md`, prior notes, or repository experiments. Claims listed in the program brief as inherited results are therefore treated as context, not as evidence. No physical experiment is claimed; everything below is mathematical/definitary, with exact finite computations where marked.

## 0. Bottom line

A bare input-output behavior does **not** determine a causal architecture, intrinsic time, spatial dimension, communication topology, or geometry. Even exact behavior over all inputs can be shared by realizations with different causal depth, memory, connectivity, clocking, and dimension. The failure persists for several natural strengthenings: full tick-indexed I/O, all single-node interventions, all pairwise marginals, and all radius-1 local neighborhoods.

The constructive replacement should not be "behavior determines architecture" but:

> For a specified behavior, observation protocol, admissible primitive set, and resource class, determine the set of feasible architectures (modulo isomorphism), their Pareto resource frontier, and the properties invariant across every feasible architecture.

Sections 1-2 make this precise and give ten small counterexamples. Section 3 proposes repaired conjectures. Section 4 records prior-art checks. Appendix A is a runnable exact verifier for the main quantitative examples.

---

## 1. What would "behavior determines architecture" have to mean?

Let `Ob_P(R)` be the observable data produced by a realization `R` under an observation protocol `P`. Let `Adm_Γ(C)` be a class of admissible realizations with primitives `Γ` and resource bound `C`.

A claim with genuine content has one of these forms:

- **Universal necessity:** `∀b ∈ B, ∀R ∈ Adm_Γ(C): Ob_P(R)=b ⇒ Q(R)`.
- **Existence:** `∀b ∈ B, ∃R ∈ Adm_Γ(C): Ob_P(R)=b ∧ Q(R)`.
- **Identifiability:** for each `b`, `{R ∈ Adm_Γ(C) : Ob_P(R)=b} / ≅` is a singleton (or a specified small class).
- **Tradeoff:** the Pareto-minimal resource profiles in that feasible set satisfy an inequality.

Most naive inferences silently omit `P`, `Γ`, `C`, and the quantifier. They then fail on finitary examples below.

### 1.1 Observation protocols

Useful distinct protocols include:

- **O1:** one-shot request-response relation, `(x,y)` only.
- **O2:** complete request-response relation for all finite requests, with latency/timing hidden.
- **O3:** full tick-indexed input-output trace under a declared observation clock.
- **O4:** labeled event-level trace, including intermediate events and local order.
- **O_int:** passive data plus a specified family of interventions.

These are not all linearly ordered: `O_int` is a different experimental axis from passive ticking. Claims should name the protocol explicitly.

### 1.2 Architecture versus geometry

Keep separate:

1. **causal dependence** (which event/state value affects which);
2. **logical/functional dependence** (which output depends on which input);
3. **communication** (which physical ports exchange signals);
4. **observation** (which variables an observer can read);
5. **ambient geometry** (adjacency, metric, dimension, embedding).

A behavior directly constrains (2) and the observational projection of (1), but it need not determine the full causal architecture (1), the physical communication structure (3), the observer's access pattern (4), or the ambient geometry (5). In particular, physical adjacency edges that are never used, nodes that are never reached, and clocks that schedule nothing observable are invisible to behavior.

---

## 2. Ten finite counterexamples

Each subsection states a naive proposition, gives a finite construction, verifies it, and records the needed repair.

### CE1. Idle padding: constant behavior has no intrinsic dimension or geometry

**Naive claim N1.** *Every behavior forces a nontrivial causal geometry; its minimal spatial dimension/degree/connectivity is a function of behavior.*

**Construction.** Take observable behavior `B_0`: on every query, the single output port emits `0`; query identity carries no observable effect.

- `R_point`: one node in state `0`, no edges, output `0`.
- `R_square`: four nodes arranged as a `2 × 2` grid with physical nearest-neighbor adjacency, all in state `0`; a designated node outputs `0`.
- `R_torus`: an `m × n` torus with all nodes `0`; a designated node outputs `0`.

All three produce the same infinite observation sequence `0,0,0,...`. `R_point` has no spatial edges; `R_square` and `R_torus` have different adjacency graphs, degrees, and candidate grid dimensions.

**Diagnosis.** The behavior constrains only the causal quotient: here, the output constant. All geometry is idle padding. Any finite behavior can similarly be padded with unreachable or inactive nodes/edges.

**Repair.** Exclude degenerate behavior (require response to at least two independently controllable contexts), require edge-active/reachable/minimal realizations, and still define geometry only relative to an explicit resource class. Otherwise no dimension/degree lower bound follows.

### CE2. Parity on three bits: lookup, circuit, and streaming have the same function and different causal profiles

**Naive claim N2.** *Causal depth, memory, and gate/space complexity are intrinsic to a behavior.*

**Behavior.** `f : {0,1}^3 → {0,1}`, `f(x1,x2,x3) = x1 ⊕ x2 ⊕ x3`, with exact table
```
x1x2x3: 000 001 010 011 100 101 110 111
f(x):     0   1   1   0   1   0   0   1
```

**Three realizations.**

1. `R_lookup`: one atomic node stores the 8-bit output column and emits `f(x)` after one lookup. Stored table: 8 output bits; depth 1 from input availability to output; no persistent dynamic state. (Its 3-bit address decoding/transport is treated as free, an explicit hidden assumption.)
2. `R_chain`: two fan-in-2 XOR gates in series,
   `u = x1 ⊕ x2`, `y = u ⊕ x3`; depth 2 with atomic gates; 2 gates; no persistent state.
3. `R_stream`: state `s ∈ {0,1}`, initially 0; inputs arrive serially and
   `s' = s ⊕ xi`, output `s'`; after three steps the final state is `f(x)`.
   Exact transition/output table:
   ```
   (s, xi)   next s'   output
   (0, 0)       0         0
   (0, 1)       1         1
   (1, 0)       1         1
   (1, 1)       0         0
   ```
   1 persistent bit, 3 sequential updates, a 4-row local table.

All three agree on all 8 inputs. They differ in depth (1 vs 2 vs 3), persistent memory (0 vs 0 vs 1 bit), table/gate counts, and hidden addressing/input-serialization assumptions.

**Diagnosis.** "Depth" and "memory" are not properties of `f`; they are properties of `f` under a chosen primitive set and cost convention. Treating an arbitrary 8-bit lookup as a single depth-1 node hides address transport and table initialization.

**Repair.** Fix primitives and a resource vector; compare Pareto-minimal profiles. For this toy, under atomic gates/lookups the profiles already trade off table size vs depth vs persistent state; no single realization is minimal in all coordinates.

### CE3. Inert hidden state: identical complete tick-indexed I/O with and without memory

**Naive claim N3.** *Complete tick-indexed input-output behavior over all input sequences determines the causal architecture.*

**Construction (two Mealy machines over `{0,1}`).** Let `δ` be next state and `λ` the output.

```
M0: one state q
  state q:  x=0 -> (q, 0)     x=1 -> (q, 1)

M1: hidden state h in {0,1}, initial h=0
  state h=0: x=0 -> (0, 0)    x=1 -> (1, 1)
  state h=1: x=0 -> (1, 0)    x=1 -> (0, 1)
```

`M0` outputs `y_t = x_t` with no memory. `M1` has `δ(h,x) = h ⊕ x`, `λ(h,x) = x`; its hidden parity `h_t = x_1 ⊕ ... ⊕ x_t` never influences the output. For every finite input word, both emit exactly that word. Yet `M1` has two states, one hidden memory bit, and a feedback transition.

**Generalization.** For any machine `M` and any inert finite machine `H` whose output is ignored, the synchronous product `M × H` has the same external behavior as `M` and can have arbitrary extra states and causal edges.

**Diagnosis.** Behavior sees only the reachable quotient modulo behavioral equivalence. Under complete tick-indexed deterministic I/O and reachability/state-minimality, the minimal Mealy machine is unique up to isomorphism (the transducer form of Myhill-Nerode/state minimization). Without minimality, architecture is non-identifiable; even with it, only the transition quotient is recovered, not physical geometry, clocking, or implementation.

**Repair.** State minimality/reachability explicitly; if one wants to compare physical architectures, use observation protocols richer than external I/O or restrict to an irredundant resource class.

### CE4. Opposite arrows and a hidden common cause survive all observed single-node interventions

**Naive claim N4.** *The observational distribution together with all single-node hard interventions on the observed variables determines the causal DAG on those variables.*

**Three models on observed `X,Y ∈ {0,1}`.** All noise variables below are independent fair bits.

- `M→` (`X → Y`): `Y = X ⊕ E`, `X ~ Bern(1/2)`.
- `M←` (`Y → X`): `X = Y ⊕ E`, `Y ~ Bern(1/2)`.
- `M↔` (latent common cause): `X = U ⊕ E_X`, `Y = U ⊕ E_Y`, `U ~ Bern(1/2)`.

**Exact checks.** Direct enumeration in `Fractions` gives in all three models:
- `P(X=x,Y=y) = 1/4` for all four `(x,y)`;
- `P(Y=0 | do(X=x)) = P(Y=1 | do(X=x)) = 1/2` for `x=0,1`;
- `P(X=0 | do(Y=y)) = P(X=1 | do(Y=y)) = 1/2` for `y=0,1`.

Thus the full observational law and all single-node intervention marginal laws on `X,Y` coincide, while the causal graphs differ: `X→Y`, `Y→X`, and two latent arrows with no `X-Y` edge.

**Diagnosis.** These are *unfaithful/non-minimal parameter points*: in `M→` and `M←`, the two observed variables are independent despite the edge, and in `M↔` each latent arrow is distributionally inert because fair noise masks `U`. The positive result in Hauser-Bühlmann (`arXiv:1104.2808v2`, Theorem 10, under strictly positive-density and conservative-target conventions) characterizes equality of *interventional model families* via graph criteria; it is a statement about whole families, not pointwise separation of every parameter tuple. Degenerate parameterizations can therefore produce the same finite behavioral/interventional laws even when the surrounding model families differ. Moreover `M↔` adds an unobserved variable outside the observed-DAG framework.

**Repair.** A causal identifiability claim must specify: observed-variable DAG or latent-variable model; allowed noise/parameter class; intervention targets and semantics; faithfulness, minimality, and causal-sufficiency assumptions. Without those, report the set/equivalence class of compatible models, not a point-estimated graph.

### CE5. Correlation does not imply communication or a direct edge

**Naive claim N5.** *If two outputs are correlated in every observed run, there must be a direct causal/communication edge between them.*

**Construction.** Two bits `A,B`:

- `S` (common cause): `C ~ Bern(1/2)`, `A=C`, `B=C`; edges `C→A`, `C→B`, no `A-B` edge.
- `M` (message): `A ~ Bern(1/2)`, `B=A`; edge `A→B`.

Both give `P(A=0,B=0) = P(A=1,B=1) = 1/2` and zero otherwise. Passive observation cannot distinguish a shared random seed from a one-way message. Under `do(A=0)`, however, `S` leaves `B=C` fair (`P(B=0)=1/2`), while `M` forces `B=0` with probability 1. Thus one intervention on the source distinguishes them; an intervention on `B` would not.

**Diagnosis.** Passive correlation identifies neither communication nor edge direction. Timing (not observed here) plus interventions or extra structural assumptions are needed.

**Repair.** Include the intervention/observation protocol in the behavior specification; always allow hidden common causes unless explicitly excluded.

### CE6. Pairwise local data do not determine a global joint behavior, and local consistency need not glue

**Naive claim N6.** *If all proper local restrictions of a behavior are compatible, there is a unique compatible global behavior; in particular, pairwise marginals determine the joint law.*

**Part (a): same pairwise marginals, different global law.** On `{0,1}^3`, let
```
P_even: 000, 011, 101, 110 each with probability 1/4; other triples 0.
P_odd:  001, 010, 100, 111 each with probability 1/4; other triples 0.
```
For each pair `(X,Y)`, `(X,Z)`, `(Y,Z)`, both distributions have the same marginal: uniform on `{00,01,10,11}` with each entry `1/4`. Yet `X⊕Y⊕Z = 0` always under `P_even` and `= 1` always under `P_odd`.

**Part (b): pairwise-satisfiable constraints with no global solution.** Let `x,y,z ∈ {0,1}` and impose
`C_xy: x⊕y=0`, `C_yz: y⊕z=0`, `C_zx: z⊕x=1`.
Every two constraints are satisfiable: `(0,0,0)` satisfies `C_xy,C_yz`; `(0,0,1)` satisfies `C_xy,C_zx`; `(0,1,1)` satisfies `C_yz,C_zx`. All three together force `(x⊕y)⊕(y⊕z)⊕(z⊕x)=0` on the left but `0⊕0⊕1=1` on the right, so no global assignment exists.

**Diagnosis.** Part (a) is non-uniqueness of a joint law from pairwise marginals; part (b) is failure of global existence from local satisfiability. They are related but distinct. Vorob'ev's extension theorem gives an acyclicity/regularity condition under which every consistent family extends; cycles are exactly where pairwise compatibility can fail. Fine's theorem gives the CHSH inequalities as the exact joint-existence criterion in the four-binary-observable Bell scenario. Abramsky-Brandenburger's sheaf-theoretic formulation identifies contextuality/nonlocality with failure of a global section (Theorem 8.1), with parity obstructions as a special combinatorial case.

**Repair.** Do not treat pairwise/local-to-global as automatic. Require acyclicity of the interaction complex, explicit global-section existence, or CHSH/no-signalling-compatible inequalities; otherwise report the set of all joint extensions or the impossibility certificate.

### CE7. Local neighborhoods and spectra do not determine global geometry

**Naive claim N7.** *If every node has the same radius-1 neighborhood (or the same degree/spectrum/local regularity parameters), then the global graph/geometry is determined.*

**Part (a): connected pair with identical radius-1 neighborhoods.** Let `Q3` be the cube graph on `{0,1}^3`, with edges between vertices differing in exactly one coordinate. Let `M8` (Wagner graph / 4-Möbius ladder) have vertex set `Z_8`, cycle edges `{i,i+1 mod 8}` and four opposite chords `{i,i+4}` for `i=0,1,2,3`.

Both have 8 vertices, 12 edges, degree 3, and are triangle-free. Direct inspection: the neighbors of every vertex are three pairwise nonadjacent vertices, so every closed radius-1 neighborhood is the star `K_{1,3}`. But `Q3` is bipartite (parity of Hamming weight) and has diameter 3, while `M8` contains the odd 5-cycle `0-1-2-3-4-0` and is non-bipartite. They are non-isomorphic with identical vertex count, degree, and radius-1 local view.

**Part (b): same strongly regular parameters and spectrum.** The Shrikhande graph and the `4×4` rook graph `K4 □ K4` both have 16 vertices, degree 6, and parameters `(v,k,λ,μ)=(16,6,2,2)`, with common spectrum `6^1, 2^6, (-2)^9`. They are not isomorphic: the Shrikhande graph is locally a hexagon (its neighbors induce a 6-cycle), whereas the rook graph is locally two disjoint triangles (`2K3`). Thus spectral/SRG parameter data—and even all adjacency-pair common-neighbor counts—do not determine the graph; full radius-1 neighborhood shape does distinguish this pair, while part (a) defeats even that.

**Diagnosis.** The answer depends on the observation radius and on whether labeled ports, traversal probes, or global properties are available. In general, radius-`r` local views determine at most the truncated universal cover; graphs with girth larger than `2r` can be locally indistinguishable while globally different. Graphs with the same spectrum are a still weaker equivalence.

**Repair.** State the local observation radius, graph class, and which geometry invariant is meant (adjacency, shortest-path metric, growth, spectrum). Require global probes or a radius beyond a girth threshold for local-to-global recovery. Treat spectrum as insufficient; the continuous analogue is already established by Gordon-Webb-Wolpert's isospectral planar domains.

### CE8. Clock/synchronization smuggling: parallel one-tick swap versus sequential three-microstep swap

**Naive claim N8.** *The causal depth and temporal structure of a computation are observable from its request-response behavior, without assuming a global clock or update schedule.*

**Behavior `Q_swap`.** On request `(a,b) ∈ {0,1}^2`, respond `(b,a)`. No internal timing is observed.

**Realization `R_par`:** a single transition `(a,b) ↦ (b,a)` with no scratch state. If interpreted as a local simultaneous update, each new bit depends on the *old* value of the other bit; implementing it requires either an atomic multi-write/swap primitive or a commit tick to prevent a race.

**Realization `R_seq`:** state `(a,b,c)` with one scratch bit `c`, and three microsteps:
```
S1(a,b,c) = (a, b, a)    # c <- a
S2(a,b,c) = (b, b, c)    # a <- b
S3(a,b,c) = (a, c, c)    # b <- c
```
`S3∘S2∘S1(a,b,c0) = (b,a,a)` for every initial `c0`, so the visible final state is `(b,a)`. This uses one hidden scratch bit and three causal steps.

Both realize `Q_swap` on all four inputs. If only the response pair is observed, `R_par` (depth 1 plus hidden simultaneity primitive) and `R_seq` (depth 3 plus scratch memory) are indistinguishable. If microsteps or tick count are observed, they are distinguished, but then the observation protocol has added the clock.

**Diagnosis.** "One tick" is not intrinsic when the tick is not observed; synchronous parallel swap also hides mutual dependence in a single atomic step. Without an explicit event/commit model, the temporal relation between the two bit updates is undefined.

**Repair.** Declare whether ticks/simultaneous multi-writes are primitive or observed. In a clock-free model, represent the request as an event structure with explicit read/write dependencies; the sequential realization has an acyclic event order plus scratch, while the parallel map uses an atomic multi-write or synchronization primitive. Count that primitive and latency explicitly.

### CE9. An observed trajectory does not identify the local CA rule or causal chirality

**Naive claim N9.** *A finite spacetime trajectory or set of snapshots determines the local update rule and causal orientation.*

**Setup (explicit assumptions).** Synchronous radius-1 binary CA on the cycle `C_3` with labeled cells `0,1,2`; state `x=(x0,x1,x2)`; update
`x_i(t+1) = r(x_{i-1}(t), x_i(t), x_{i+1}(t))` with indices mod 3. This setup already assumes a global tick, a lattice, a neighborhood radius, and an orientation.

Consider two exact local rules, with rows ordered `111,110,101,100,011,010,001,000`:
```
r_OR  : 1 1 1 1 1 1 1 0     (Wolfram rule 254)
r_XOR : 1 0 1 1 0 1 1 0     (Wolfram rule 150)
```

Start from `x(0)=(0,1,0)`. At `t=0` the three neighborhoods are, in cell order:
`(x2,x0,x1)=001`, `(x0,x1,x2)=010`, `(x1,x2,x0)=100`. Every one has exactly one `1`, so both `r_OR` and `r_XOR` map each to `1`. Hence `x(1)=(1,1,1)`. On `111`, both rules output `1`, so `x(t)=(1,1,1)` for all `t≥1`. The entire observed trajectory is identical, although the rules differ on `011,101,110` (`OR` gives 1; `XOR` gives 0; they also have different linearity).

**Causal chirality.** Let `r_L(a,b,c)=a` (copy left; rule 240) and `r_R(a,b,c)=c` (copy right; rule 170). On `C_2`, left and right neighbors coincide, so `r_L` and `r_R` agree on every state; on any cycle, they agree on every uniform state. Left-vs-right causal orientation is therefore unidentifiable from such symmetric trajectories.

**Diagnosis.** A trajectory constrains only the entries of `r` on neighborhoods actually visited. Prior work on CA reconstruction (Elser, `arXiv:2012.02179`, Phys. Rev. E 104, 034301) notes that unique reconstruction requires the observed states to cover all neighborhood patterns; here visited patterns `{001,010,100,111}` do not separate `OR` from `XOR`. The synchronous tick, lattice, and orientation are model assumptions, not consequences of the observations.

**Repair.** Report the equivalence class of local rules consistent with the reachable neighborhoods; add distinguishing initial conditions/perturbations that cover unseen neighborhoods; only infer chirality relative to an orientation-breaking experiment; and keep ticks/lattices as declared specializations, not emergent geometry.

### CE10. Terminal behavior does not determine a total causal order of commuting events

**Naive claim N10.** *From observed final states/behavior one can reconstruct the total temporal order of internal events.*

**Construction.** Finite state space `Z_3 × Z_3`, initial `(0,0)`. Define two events:
```
A(a,b) = (a+1 mod 3, b)
B(a,b) = (a, b+1 mod 3)
```
Both orders `A` then `B` and `B` then `A` yield `(1,1)`, as does a simultaneous atomic update `(a,b)↦(a+1,b+1)`. If only the final state is observed, `A<B`, `B<A`, and incomparable/concurrent are indistinguishable. Intermediate readout distinguishes some schedules; otherwise not.

**Diagnosis.** The invariant is the partial order modulo commuting independent events, i.e. a Mazurkiewicz trace or event structure, not a total schedule. This is the trace-theory/partial-order semantics of concurrency, not an artifact of this toy.

**Repair.** In a clock-free theory, claim at most a partial causal order/event structure (or a trace equivalence class). A total order requires a resolved local commitment/synchronization primitive and an observation that reads it.

---

## 3. Repaired conjectures and a constructive program

### 3.1 Feasible-set formulation

For fixed behavior `b`, protocol `P`, primitive set `Γ`, and resource bound `C`, define
`F_{P,Γ,C}(b) := { R ∈ Adm_Γ(C) : Ob_P(R)=b } / ≅`.

Replace "the architecture of `b`" by "the set `F_{P,Γ,C}(b)`." Every necessary statement should be a universal property of this set; identifiability is the assertion that `F` is a singleton (or lies in a named equivalence class). This immediately makes observation protocol, primitives, and resource bounds load-bearing rather than hidden.

### 3.2 Resource-relative Pareto invariants

Fix a resource vector such as
`ρ(R) = (nodes, persistent bits, max fan-in, causal depth, communication edges, latency, initialization bits)`.

No architecture is likely to minimize all coordinates: CE2 gives a table-vs-depth-vs-state tradeoff. The correct target is the Pareto frontier `Pareto(F_{P,Γ,C}(b))`, plus inequalities valid on every point (e.g. depth lower bounds under bounded fan-in, memory lower bounds under serialized input). For finite `C` and finite behavior, `F` is finite and these universal/Pareto questions are in principle decidable by enumeration; the hard questions are the right asymptotic resource classes and invariant definitions.

### 3.3 Elementary single-node collapse lemma

**Lemma (elementary).** Every behavior realizable by a finite-state sequential transducer with finite interface can be realized by a single node with the same transition table and no spatial edges. More generally, any finite-horizon input-output table can be stored in one node.

**Proof sketch.** Take the finite-state machine's own transition/output table as the internal table of one node; all communication ports attach to that node. No spatial edge between distinct computing nodes is used.

**Consequence.** No behavior, by itself, can force spatial dimension `≥1`, a nontrivial communication graph, or a distributed topology. Geometry/dimension lower bounds require an admissible class that excludes one-node oracles, e.g. bounded per-node table/state/fan-in, a requirement that interfaces be spatially separated and physically routed, and no idle padding. CE1 and CE2 are instances.

### 3.4 Observation-protocol stratification

For a fixed behavior, feasible sets shrink under richer observation:
`F_{O4} ⊆ F_{O3} ⊆ F_{O2} ⊆ F_{O1}` (up to re-encoding). A property may be non-invariant at `O2` and invariant at `O3` (e.g. the minimal Mealy quotient when full tick-indexed I/O is observed), while still leaving physical geometry unidentified. Interventions form a separate axis: CE4 shows that even all single-node interventions at a degenerate parameter point may fail to orient an edge, while CE5 shows one source intervention can separate common cause from message. Every theorem should state which axis and assumptions are in force.

### 3.5 Clock-free reconstruction via event structures

Do not use synchronous transition tables as foundational objects unless declared a specialization. A clock-free model should represent behavior as an event structure/partial order (or trace equivalence class), with a primitive notion of local commitment/irreversibility if time is to be derived. Consequences:

- terminal observations identify at most a trace/partial order (CE10);
- "one parallel tick" vs "three sequential microsteps" is not behaviorally meaningful without a declared synchronization primitive or observable timing (CE8);
- a synchronous CA trajectory comes with a tick/lattice by construction, so later recovery of that tick/lattice from the trajectory is circular (CE9).

A repaired endogenous-time conjecture: *if time is derived, it must be defined from an acyclic causal dependency plus irreversible local commitment; no total order may be asserted between commuting events.* The parallel swap in CE8 is a concrete warning: an atomic simultaneous swap is not a well-founded event order unless the atomic multi-write/synchronization primitive is counted as resource.

### 3.6 Local-to-global repairs

Local-to-global inference needs structural hypotheses:

- For pairwise marginal extension: acyclic interaction complex (Vorob'ev) or explicit global compatibility; cycles admit non-extendable consistent families (CE6).
- For binary Bell-type contexts: all CHSH inequalities (Fine) or global-section existence (Abramsky-Brandenburger); absence of a global section is a discovery, not noise.
- For graphs: radius-`r` neighborhoods only determine the truncated universal cover; need `r` past a girth threshold or global probes (CE7).
- Spectra and local regularity parameters are weaker still; Shrikhande/Rook already fail at `(16,6,2,2)` (CE7).

### 3.7 Geometry as an asymptotic, regularized object

Finite behavior plus padding gives no intrinsic dimension (CE1, Lemma 3.3). A defensible "geometry from computation" program should therefore recover geometry only from a **family** of behaviors across scales or resource bounds, with:

- a declared geometry notion (adjacency graph, shortest-path metric, growth/volume, spectral dimension, embedding class);
- uniform local interaction bounds or explicit communication costs;
- an exclusion of idle padding and single-node lookup-table collapse;
- an explicit statement of which features are invariant across all resource-feasible realizations.

Even then, spectrum alone is insufficient (Shrikhande/Rook; continuous analogue Gordon-Webb-Wolpert). The open question is whether resource-relative Pareto profiles produce stable asymptotic invariants that deserve the name "emergent geometry"; this is a proposal/speculation, not an established theorem.

### 3.8 Intervention and latent-variable semantics

A structural causal claim must declare:

1. whether latent variables/common causes are allowed;
2. whether observed variables are causally sufficient;
3. faithfulness/minimality/non-degeneracy assumptions;
4. intervention targets, replacement mechanism, and whether interventions are hard/soft;
5. whether the claim concerns equality of model families or uniqueness of a parameter point.

Otherwise report only observational/interventional equivalence classes or intersections such as CE4.

### 3.9 Practical checklist for proposed results

Before accepting a "behavior forces organization `Q`" claim, ask:

1. What exactly is `Ob_P`? Is latency/clock/intermediate state observed?
2. What are the quantifiers over behaviors and realizations?
3. What primitives and per-node resource bounds are assumed?
4. Are initialization, addressing, synchronization, scratch memory, and communication counted?
5. Are hidden states, latent variables, and shared randomness allowed?
6. Does a degenerate constant/padded/single-node or lookup-table realization satisfy the hypotheses?
7. Are local-to-global steps crossing a cycle or using only radius-`r`/spectral data?
8. Is the conclusion invariantly true on the whole feasible set modulo isomorphism?

---

## 4. Prior-art ledger and status classification

### Established literature consulted

1. **Markov/interventional equivalence.** Verma & Pearl (1990) Markov equivalence criterion; Hauser & Bühlmann, "Characterization and Greedy Learning of Interventional Markov Equivalence Classes of Directed Acyclic Graphs," JMLR 13:2409-2464 (2012), `arXiv:1104.2808v2` (26 Sep 2012), <https://arxiv.org/abs/1104.2808>. Theorem 3 (same skeleton and v-structures) and Theorem 10 (interventional equivalence criterion) are in Section 2; assumptions include strictly positive densities, conservative target family, and model-family (not pointwise) equivalence. Caveat: our CE4 is an unfaithful/non-minimal parameter point; the theorem compares model families, not every parameter tuple. Latent variables lie outside the observed-DAG framework.

2. **Minimal transducer uniqueness.** Myhill-Nerode theorem and finite transducer/Mealy state minimization; see e.g. UCF COT6410 notes, <https://www.cs.ucf.edu/courses/cot6410/Spring2021/Review/part2c.pdf> (Myhill-Nerode theorem, minimal DFA unique up to isomorphism). Caveat: requires complete reachable deterministic behavior, full input alphabet, and full tick-indexed output; otherwise inert states or coarse observations leave non-identifiability (CE3).

3. **Marginal extension.** N. N. Vorob'ev, "Consistent Families of Measures and Their Extensions," Theory Probab. Appl. 7(2):147-163 (1962), DOI <https://doi.org/10.1137/1107014>; Math-Net abstract at <https://www.mathnet.ru/php/archive.phtml?jrnid=tvp&option_lang=eng&paperid=4710&wshow=paper>. Main theorem: regularity of the finite complete complex is necessary and sufficient for every consistent family to be extendable. In the pairwise graph case, acyclicity is the relevant regular case; cycles can fail (CE6). Caveat: this is a criterion for *all* consistent families, not the claim that every individual cyclic family fails.

4. **Joint distributions and CHSH.** A. Fine, "Hidden Variables, Joint Probability, and the Bell Inequalities," Phys. Rev. Lett. 48:291 (1982), <https://doi.org/10.1103/PhysRevLett.48.291>, and "Joint distributions, quantum correlations, and commuting observables," J. Math. Phys. 23:1306 (1982). Fine's theorem: for four binary observables with pairwise-consistent marginals, a joint distribution exists iff all CHSH inequalities hold. Caveat: Bell-type binary scenario; not a universal marginal-problem criterion.

5. **Contextuality as local-to-global obstruction.** S. Abramsky & A. Brandenburger, "The sheaf-theoretic structure of non-locality and contextuality," New J. Phys. 13:113036 (2011), `arXiv:1102.0264v7` (29 Nov 2011), <https://arxiv.org/abs/1102.0264>. Theorem 8.1 gives the equivalence between factorizable hidden-variable realizations and existence of a global section; contextuality/nonlocality correspond to obstructions. Caveat: sheaf cohomology detects some, not all, obstructions; our CE6 parity example is an elementary marginal/constraint obstruction, not a claim about quantum mechanics.

6. **Cospectral strongly regular graphs.** A. E. Brouwer, "Shrikhande graph," <https://aeb.win.tue.nl/drg/graphs/Shrikhande.html>; E. W. Weisstein, "Shrikhande Graph," MathWorld, <https://mathworld.wolfram.com/ShrikhandeGraph.html>. Both Shrikhande and the `4×4` rook graph have parameters `(16,6,2,2)` and spectrum `6^1,2^6,(-2)^9`; the Shrikhande graph is locally a hexagon and is not isomorphic to the rook graph. Caveat: full radius-1 neighborhood shape distinguishes them; spectrum and SRG parameters do not.

7. **Locally indistinguishable cubic graph pair.** MathWorld, "Wagner Graph," <https://mathworld.wolfram.com/WagnerGraph.html> (Wagner graph = 4-Möbius ladder; non-bipartite). The cube `Q3` and Wagner `M8` are both 8-vertex cubic triangle-free graphs, hence both have every radius-1 closed neighborhood `K_{1,3}`, but only `Q3` is bipartite; this was checked directly in Appendix A. Caveat: radius-2 views and global probes distinguish them; this is a radius-specific negative result, and local-convergence/universal-cover theory explains the general phenomenon.

8. **Cellular automaton rule reconstruction.** V. Elser, "Reconstructing cellular automata rules from observations at nonconsecutive times," Phys. Rev. E 104:034301 (2021), DOI <https://doi.org/10.1103/PhysRevE.104.034301>; `arXiv:2012.02179`, <https://arxiv.org/abs/2012.02179>. Unique reconstruction requires the observed initial state and intervening states to cover all possible local input patterns. Caveat: assumes known 1D binary CA, neighborhood size, synchronous update, and determinism; our `OR` vs `XOR` example is an elementary instance.

9. **Partial-order concurrency/trace theory.** A. Mazurkiewicz, "Trace Theory," LNCS 255:279-324 (1987), DOI <https://doi.org/10.1007/3-540-17906-2_30>; I. J. Aalbersberg & G. Rozenberg, "Theory of traces," Theoret. Comput. Sci. 60(1):1-82 (1988), <https://doi.org/10.1016/0304-3975(88)90051-5>. Executions differing only by swaps of adjacent independent events form one trace; a trace determines a labeled partial order. Caveat: the independence relation is itself a model assumption; changing it changes what counts as the same trace.

10. **Spectral geometry (continuous analogy).** C. Gordon, D. L. Webb & S. Wolpert, "One cannot hear the shape of a drum," Bull. Amer. Math. Soc. 27:134-138 (1992), `arXiv:math/9207215`, <https://arxiv.org/abs/math/9207215>. Non-isometric simply connected planar domains can be isospectral. Caveat: continuous domains, not a finite-behavior theorem; included only to show that "spectrum does not determine geometry" is a deep, established theme, not an artifact of finite graphs.

### Status classification

- **Established literature:** entries 1-10 above; CE7's Shrikhande/Rook pair, CE6's marginal/CHSH context, CE9's CA coverage condition, CE10's trace semantics.
- **Elementary independent rediscoveries/constructions:** the explicit parity table and three realizations (CE2); inert Mealy product (CE3); exact uniform-noise intervention intersection (CE4); shared-cause vs message table (CE5); `P_even`/`P_odd` and 3-cycle parity constraints (CE6); cube vs Wagner direct check (CE7); parallel vs sequential swap table (CE8); `OR` vs `XOR` trajectory and chirality check (CE9); commuting `Z3×Z3` increments (CE10).
- **New formulations/proposals:** the feasible-set/resource-vector framework, observation-protocol stratification, clock-free event-structure discipline, and repaired conjectures in Section 3. The single-node collapse lemma is elementary and likely folklore, but is stated here as a load-bearing constraint.
- **Speculation/open:** recovering stable geometry/dimension from asymptotic Pareto frontiers of resource-bounded realizations (Section 3.7). No theorem is claimed.

---

## 5. Findings, surprises, and open questions

### Findings
- Behavior alone determines at most a feasible set of architectures modulo isomorphism; it does not determine unique causal architecture, clock, spatial dimension, or geometry (CE1-CE10).
- Even complete tick-indexed I/O, all observed single-node interventions, all pairwise marginals, and all radius-1 neighborhoods can fail to identify structure (CE3, CE4, CE6, CE7).
- Necessary organization claims must be relative to an observation protocol, primitive set, resource bound, and non-degeneracy/minimality assumptions.

### Surprises
- The single-node collapse lemma is enough to rule out *any* intrinsic spatial-dimension claim unless per-node table/state/fan-in resources or distributed interfaces are bounded (Section 3.3).
- Total randomization can make opposite causal arrows and a latent common cause agree on all observed single-node intervention marginals at a single parameter point (CE4).
- Two connected 8-vertex cubic triangle-free graphs can have identical radius-1 closed neighborhoods and still differ globally in bipartiteness and diameter (CE7).

### Open questions
- Which resource classes and asymptotic limits yield stable, non-tautological geometry/dimension invariants rather than artifacts of a chosen encoding?
- Can a clock-free local-commitment/event-structure primitive be formally specified without smuggling in a tick, and what invariants follow?
- Do marginal/contextuality obstructions like CE6 constrain computational architectures beyond distributional inference, or are they only protocol-level non-identifiability results?
- How should Pareto frontiers of resource-relative realizations be compared across primitive sets so that results are representation-independent?

---

## Appendix A. Exact finite verifier

The following Python 3 snippet uses only exact integers and `fractions.Fraction`; it verifies the main quantitative claims in CE2, CE4, CE6, CE7, and CE9. It was run successfully; output was `ALL_EXACT_CHECKS_PASSED`. It is embedded for replayability and does not write any files.

```python
from fractions import Fraction as F
from itertools import product as P, combinations as C
from collections import deque

# CE2: parity table and streaming realization
par = {x: x[0] ^ x[1] ^ x[2] for x in P((0, 1), repeat=3)}
assert [par[x] for x in P((0, 1), repeat=3)] == [0, 1, 1, 0, 1, 0, 0, 1]
for x in P((0, 1), repeat=3):
    s = 0
    for b in x:
        s ^= b
    assert s == par[x]

# CE4: three models share joint + all observed single-node intervention marginals
def model(kind):
    joint = {(x, y): F(0) for x in (0, 1) for y in (0, 1)}
    doX = {x: {(x, y): F(0) for y in (0, 1)} for x in (0, 1)}
    doY = {y: {(x, y): F(0) for x in (0, 1)} for y in (0, 1)}
    if kind == 'arrow':
        for X, E in P((0, 1), repeat=2): joint[(X, X ^ E)] += F(1, 4)
        for x in (0, 1):
            for E in (0, 1): doX[x][(x, x ^ E)] += F(1, 2)
        for y in (0, 1):
            for X in (0, 1): doY[y][(X, y)] += F(1, 2)
    elif kind == 'reverse':
        for Y, E in P((0, 1), repeat=2): joint[(Y ^ E, Y)] += F(1, 4)
        for x in (0, 1):
            for Y in (0, 1): doX[x][(x, Y)] += F(1, 2)
        for y in (0, 1):
            for E in (0, 1): doY[y][(y ^ E, y)] += F(1, 2)
    else:
        for U, EX, EY in P((0, 1), repeat=3): joint[(U ^ EX, U ^ EY)] += F(1, 8)
        for x in (0, 1):
            for U, EY in P((0, 1), repeat=2): doX[x][(x, U ^ EY)] += F(1, 4)
        for y in (0, 1):
            for U, EX in P((0, 1), repeat=2): doY[y][(U ^ EX, y)] += F(1, 4)
    return joint, doX, doY
ms = [model(k) for k in ('arrow', 'reverse', 'confounder')]
assert ms[0] == ms[1] == ms[2]
assert all(v == F(1, 4) for v in ms[0][0].values())
for x in (0, 1):
    assert ms[0][1][x][(x, 0)] == ms[0][1][x][(x, 1)] == F(1, 2)
    assert ms[0][2][x][(0, x)] == ms[0][2][x][(1, x)] == F(1, 2)

# CE6: equal pairwise marginals, different triples + local/global parity obstruction
E = {(0,0,0):F(1,4),(0,1,1):F(1,4),(1,0,1):F(1,4),(1,1,0):F(1,4)}
O = {(0,0,1):F(1,4),(0,1,0):F(1,4),(1,0,0):F(1,4),(1,1,1):F(1,4)}
def marg(D, idx):
    m = {(a,b):F(0) for a in (0,1) for b in (0,1)}
    for t,w in D.items(): m[tuple(t[i] for i in idx)] += w
    return m
for idx in ((0,1),(0,2),(1,2)):
    assert marg(E,idx) == marg(O,idx) == {(a,b):F(1,4) for a in (0,1) for b in (0,1)}
cons = [lambda x,y,z:(x^y)==0, lambda x,y,z:(y^z)==0, lambda x,y,z:(z^x)==1]
for omit in range(3):
    assert any(all(cons[i](*t) for i in range(3) if i != omit) for t in P((0,1),repeat=3))
assert not any(all(cons[i](*t) for i in range(3)) for t in P((0,1),repeat=3))

# CE7: Q3 vs Wagner (same n, degree, radius-1 star; different bipartiteness)
def edges_q3():
    e=set()
    for v in P((0,1),repeat=3):
        for i in range(3):
            w=list(v); w[i]^=1; e.add(tuple(sorted((v,tuple(w)))))
    return set(P((0,1),repeat=3)), e
def edges_m8():
    e={tuple(sorted((i,(i+1)%8))) for i in range(8)} | {tuple(sorted((i,i+4))) for i in range(4)}
    return set(range(8)), e
for name,(V,Ee) in (('Q3',edges_q3()),('M8',edges_m8())):
    adj={v:set() for v in V}
    for a,b in Ee: adj[a].add(b); adj[b].add(a)
    assert len(V)==8 and len(Ee)==12 and all(len(adj[v])==3 for v in V)
    assert all(w not in adj[u] for v in V for u,w in C(adj[v],2))
    color={}; bip=True
    for s in V:
        if s in color: continue
        color[s]=0; dq=deque([s])
        while dq:
            u=dq.popleft()
            for w in adj[u]:
                if w not in color: color[w]=1-color[u]; dq.append(w)
                elif color[w]==color[u]: bip=False
    assert bip == (name=='Q3')

# CE7: Shrikhande vs rook both SRG(16,6,2,2); local C6 vs 2K3
V16=[(i,j) for i in range(4) for j in range(4)]
rook={tuple(sorted((a,b))) for a,b in C(V16,2) if a[0]==b[0] or a[1]==b[1]}
shrik={tuple(sorted((a,b))) for a,b in C(V16,2) if a[0]!=b[0] and a[1]!=b[1] and ((a[0]-a[1])-(b[0]-b[1]))%4 != 0}
for Ee in (rook,shrik):
    adj={v:set() for v in V16}
    for a,b in Ee: adj[a].add(b); adj[b].add(a)
    assert len(Ee)==48 and all(len(adj[v])==6 for v in V16)
    assert all(len(adj[a]&adj[b])==2 for a,b in Ee)
    assert all(len(adj[a]&adj[b])==2 for a,b in C(V16,2) if b not in adj[a])
for name,Ee in (('rook',rook),('shrik',shrik)):
    adj={v:set() for v in V16}
    for a,b in Ee: adj[a].add(b); adj[b].add(a)
    for v in V16:
        sub=adj[v]; seen=set(); comps=0
        for s in sub:
            if s in seen: continue
            comps+=1; st=[s]; seen.add(s)
            while st:
                u=st.pop()
                for w in adj[u]:
                    if w in sub and w not in seen: seen.add(w); st.append(w)
        assert comps == (2 if name=='rook' else 1)

# CE9: OR (254) vs XOR (150) give same observed trajectory from 010 on C3
ror=lambda a,b,c:a|b|c; rxor=lambda a,b,c:a^b^c
def step(x,r):
    n=len(x); return tuple(r(x[(i-1)%n],x[i],x[(i+1)%n]) for i in range(n))
assert step((0,1,0),ror)==step((0,1,0),rxor)==(1,1,1)
assert step((1,1,1),ror)==step((1,1,1),rxor)==(1,1,1)
order=list(P((0,1),repeat=3))[::-1]
assert (int(''.join(str(ror(*n)) for n in order),2), int(''.join(str(rxor(*n)) for n in order),2)) == (254,150)

print('ALL_EXACT_CHECKS_PASSED')
```
