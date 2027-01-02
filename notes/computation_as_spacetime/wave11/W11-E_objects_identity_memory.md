# W11-E — Objects, identity and memory as derived intervention phenomena

*Wave-11 lane W11-E, Computation as Spacetime. Read `DIRECTION.md` in full first, then `WAVE11_BRIEF.md`, W10-E, W10-J, W7-E, W8-E, W8-K, W10-A, W10-G, W2-T8, W3-T6 and the Wave-10 synthesis extracts. Only the note and the new lab directory `experiments/computation_as_spacetime/wave11/W11_E_objects_identity_memory/` were created; no prior file was modified; no commit; no staged files.*

**Evidence labels.** **[D]** definition, proof, derivation or counterexample of this note; **[C]** exact finite computation committed in `results.json` and checked by `check_results.py` and `test_w11e.py`; **[P]** primary source fetched and read this pass (abstract/HTML locators in §6); **[I]** prior internal result read here; **[B]** boundary/counterexample; **[O]** unresolved. No physical, quantum-gravity, curvature, dimension, agency, selection, or novelty claim is made; finite checks never become all-parameter claims.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, *sustained generative* organization — distinctions maintained, transformations continuing, new organization arising and interacting without annihilation — separating observable behaviour and interventions, causal realization, and geometric or other mathematical representation? `DIRECTION.md` asks explicitly: *"Can an enduring object be understood as a pattern of causal relations that maintains an identifiable role through transformation and interaction? When does the observed persistence of a role necessitate some bearer of information, some boundary between organizations, or some structure shared across realizations? Study continuity of identity under replacement, repair, alternative encodings, and changes of scale, rather than assuming a privileged material implementation."* W11-E addresses that object/identity/memory sub-question in a concrete constructive local world, without assuming an ontology of objects, sites-as-particles, or a global clock.

2. **Alternative explanations and assumptions held open.** (i) Objects as event things vs roles/patterns; (ii) identity as event identity, structural continuity (threads of replacement/repair), behavioural equivalence, or causal-role continuity; (iii) memory as a stored state, as dependence between causally separated regions, or as a shared record; (iv) representations as supplied encodings vs derived invariants. The lane keeps local asynchronous token/site rewrite worlds, consumptive reaction/assembly worlds (W10-A/W10-G), and event-structure/configurations (W7-E/W8-E, T8) as complementary model families. The exact lab specializes to a finite local site world `W4` with binary sites, asynchronous `copy`/`cnot`/`flip` rules, declared observation/intervention architectures, damage classes, encodings, a causal cut, and a scale map. No primitive global clock, scheduler, metric, dimension, lattice, topology, observer frame, physical substrate, or quantum-gravity hypothesis is installed.

3. **What counts as conceptual advance, boundary result, or failure.** *Advance:* operational definitions of module candidate, repair closure, replacement identity and memory that do not presuppose an ontology; exact constructions separating behaviour, causal-role continuity and representation; a sharp rule/damage/encoding relativity boundary; an exact finite lab with independent replication. *Boundary:* witnesses where repair closure fails, where same behaviour but different causal role, where same causal role but different representation, where memory survives or is erased under declared continuation classes, and where coarse-graining creates/destroys dependence. *Failure:* installing a preferred object decomposition and calling it intrinsic; claiming event identity, behaviour or a single scalar is the object; presenting finite check counts as progress; claiming emergent persistence in a world with a supplied design; any physical claim.

4. **Avoiding proxy progress.** The load-bearing content is the definitional schema, the four-layer separation (event/representation, causal-role/repair, observable behaviour, memory), the explicit rule-class-relative repair boundary (copy vs copy+cnot), the memory non-product relation across a causal cut and its continuation/encoding dependence, and the componentwise scale invariance/obstruction theorem. The `28` producer checks, `37` independent checks, `5` unittests and hash readback are audit corroboration only.

5. **Unresolved questions and possible redirection.** The lab is finite and deterministic/possibilistic; no stochastic or quantum dependence notion is defined; no intrinsic schema/scale selection is claimed (consistent with W2-T8/W3-T6 open items); no unbounded family or infinite-fabric repair theorem is proved. The constructive question this lane hands forward is whether the operational module/memory notion survives in the W11-A/B/C positive open-ended reaction families with endogenous turnover and damage, and whether memory defined as a non-product relation between causally separated regions can be tied to derived causal geometry (W11-D) without importing a metric.

---

## 1. Operational setting and definitions (no ontology assumed)

### 1.1 Constructive local world

**D1 (constructive local world) [D].** A finite constructive local world is
\[
  \mathcal W = (X,\Sigma,\mathcal R,x_0),
\]
where `X` is a finite set of sites, `Σ` a finite local alphabet per site (state space `Σ^X`), `R` a finite set of local rules/events, and `x_0∈Σ^X` an initial state (or a declared finite set `S_0⊆Σ^X` of admissible initial states). Each rule `r∈R` has a finite **support** `supp(r)⊆X`, a read/write site set, and a partial deterministic update `T_r:Σ^{supp(r)}→Σ^{supp(r)}`; `r` is enabled at `x` when defined. A **history** is a finite sequence of enabled rule fires; any enabled rule may fire at any step. There is no global clock, no scheduler, no simultaneous update, and no designated object, module or site ontology. The **complete fabric** is the set of all finite histories from `S_0` (all sites are retained; later inaccessibility deletes nothing).

**D2 (causal order of a history) [D].** For a history `h=(e_1,…,e_n)`, events `e_i,e_j` (`i<j`) are *dependent* if `supp(e_i)∩supp(e_j)≠∅`; the **causal order** `≺_h` is the transitive closure of dependent ordered pairs. Events/regions `A,B⊆{e_1,…,e_n}` are **causally separated** if there is no `a∈A,b∈B` with `a≺_h b` or `b≺_h a`. (Common causal ancestors are allowed; causal separation is no directed causal path either way.)

### 1.2 Architecture, substructures, intervention-distinguishability, repair closure

**D3 (architecture) [D].** A declared architecture is `(Obs, Int, Δ)` where:
- `Obs` is a finite family of observation functions on states/histories into finite outcomes (e.g. reading a site, a logical decode, a boundary record);
- `Int` is a finite family of interventions: external state maps (probe, set a site, zero/flip a site, restrict/block a rule set, cut a link), applied at declared cut points;
- `Δ` is the declared **damage class** (a finite family of state maps on the support of a candidate, e.g. single-site zeroing or flipping).
All three are supplied; different choices are different claims.

**D4 (substructure / module type) [D].** A **substructure** is a pair `M=(S,τ)` with `S⊆X` a declared region/support and `τ:Σ^S→{0,1}` a declared type predicate. A **realization** of `M` is a state `x∈Σ^X` with `τ(x|_S)=1` (or, in a history, a localized pattern matching `τ` on the sites of `S`). Representations of `M` are the state/support patterns realizing it; **event identity** of a realization is literal equality of support and local state values.

**D5 (intervention-distinguishable) [D].** `M` is **intervention-distinguishable** relative to `(Obs, Int)` on a declared test range `X_test⊆Σ^X` if there exist `x,x'∈X_test` with `τ(x|_S)≠τ(x'|_S)` (or a realization and a non-realization) that differ under some declared observation/intervention: for some `o∈Obs` and intervention/context `ι∈Int`, `o(ι(x))≠o(ι(x'))`. If `M` is not distinguishable under the architecture, module talk is empty for that architecture.

**D6 (Δ-repair-closed; candidate persistent module) [D].** Let `Reach_R(U)` be the set of states reachable from `U` by finite sequences of enabled rules in a declared continuation rule class `R_cont⊆R`. `M=(S,τ)` is **Δ-repair-closed** under `R_cont` if for every declared realization `x` (in the declared realization set) and every `δ∈Δ` (extended to fix sites outside `S`), there exists `x'∈Reach_R({δ(x)})` with `τ(x'|_S)=1`. A **candidate persistent module** is a substructure `M` with (i) nonempty realization set, (ii) intervention-distinguishability, and (iii) `Δ`-repair-closure under a declared `R_cont`; optionally (iv) **turnover/renewal**: a local history preserving `τ` while changing the support pattern or the local realization. Every clause is relative to `(Obs,Int,Δ,R_cont)`; no clause is an intrinsic property of a completed fabric alone. Because `τ` is part of `M=(S,τ)` and is supplied, repair closure is always relative to a declared target predicate; for the `W4` code states we distinguish two explicit variants and report both: **(a) encoding-specific same-codeword targets** `τ_A^enc(x) ⇔ x=1111` (for `A_1`) and `τ_B^enc(x) ⇔ x=1010` (for `B_1`); **(b) logical-bit targets** `τ_bit1(x) ⇔ x∈{1111,1010}` and `τ_bit0(x) ⇔ x∈{0000,0101}` (either declared encoding of the same bit).

### 1.3 Replacement identity, causal-role continuity, representation

**D7 (replacement step, thread, identity) [D].** A **replacement step** `A⇒B` for module type `M=(S,τ)` is a finite local history from realization `A` to realization `B` such that `τ` holds at both endpoints and the interiors may differ (with a declared interface if any: events/sites handed over). A **thread** is a connected component of the undirected graph generated by replacement steps. **Identity through replacement** is membership in one thread, relative to the declared type `M`, interface and replacement relation. It implies neither event identity (supports can be disjoint) nor autormorph-invariant selection (without an anchor/history, historically connected copies may be symmetric).

**D8 (causal-role profile; representation) [D].** Given `M` and an architecture, the **causal-role profile** of a realization `x` is the declared pair `(In,Out,W)` where `In` is the set of external interventions/probes that alter `τ(x|_S)` (or its local repair response), `Out` the set of observations whose outcome depends on altering `x|_S`, and `W` the set of local rule routes that restore `τ` after declared damage. Two realizations have **equivalent causal-role profile** if these sets (with declared port correspondence) agree. **Representation** is the literal state/support pattern (or its equivalence class); representation-distinct realizations can share behavior and causal-role profile.

### 1.4 Memory

**D9 (memory as non-product dependence between causally separated regions) [D].** Fix a declared distinction: a finite family of admissible **seed** states `S_b` indexed by a distinguishing parameter `b∈B` (e.g. a bit fixed by an earlier source), a **cut** that restricts post-cut rules to supports contained in one of two disjoint regions `L,R` (so every post-cut `L`-event is causally separated from every post-cut `R`-event by D2), an **encoding** (observation decodes `dec_L,dec_R` on the two regions), and a declared **continuation class** `U⊆R_local` of allowed post-cut local events. Let
\[
  \mathrm{Reach}_U(S_B) = \bigcup_{b\in B}\mathrm{Reach}_U(S_b),
  \qquad
  \mathrm{Rel}_U = \{\,(\mathrm{dec}_L(x|_L),\mathrm{dec}_R(x|_R)) : x\in \mathrm{Reach}_U(S_B)\,\}.
\]
**Memory is present** at `(L,R)` under `(U,B,dec)` iff `Rel_U` is **not a product**:
\[
  \mathrm{Rel}_U \neq \operatorname{proj}_L(\mathrm{Rel}_U)\times \operatorname{proj}_R(\mathrm{Rel}_U).
\]
Equivalently, some observed value at one region constrains the possible observed value at the other while no causal path connects them. A quantitative finite index is `mem = 1 − |Rel_U|/(|proj_L|·|proj_R|)` (`0` for product; `1/2` for a diagonal two-point relation in our lab). Without a cut, dependence between `L` and `R` with cross-boundary causal paths is **signalling**, not memory under D9. D9 is a possibilistic dependence notion; probabilistic/quantum analogues need a declared distribution/channel and are not claimed here.

---

## 2. Exact results

Concrete lab world `W4`: sites `0,1,2,3` with bits; adjacent rules `copy(i→j): x_j:=x_i`, `cnot(i→j): x_j:=1−x_i` (both directions) and `flip(i): x_i:=1−x_i`; state space `2^4=16`. Encoding `A` (repetition) `A_0=0000, A_1=1111`; encoding `B` (alternating/dual-rail) `B_0=0101, B_1=1010`; single-site state `1000`; homogeneous type `H` on all four sites with realizations `{0000,1111}`. Rule classes `R_copy` (`copy` only), `R_copy+cnot` (`copy` and `cnot`), `R_full` (`copy,cnot,flip`).

### 2.1 Behaviour is not causal-role/repair continuity [D, C]

Declare architecture `Ad_0`: readout `o(x)=x_0`, and immediate post-intervention readout for every single-site zero (`x_i:=0`) and single-site flip (`x_i:=1−x_i`). The **behaviour signature** `β(x)` records `x_0` at baseline and after each of the eight single-site interventions.

> **Proposition 1 (behaviour equivalence classes; repair separation) [D, C].** In `W4` under `Ad_0`:
> 1. `β(1111)=β(1010)=β(1000)` and `β(0000)=β(0101)`; the 16 states partition into exactly two behaviour classes of size `8` each `[C]`.
> 2. Under `R_copy` and the single-damage class `Δ_single` (one zero or one flip at any support site), module `M_rep(1)=(S=all, τ: x=1111)` is `Δ_single`-repair-closed, whereas `M_single(1)=({0}, x_0=1)` is **not** `Δ_single`-repair-closed: zeroing site 0 yields `0000`, and from `0000` no sequence of copy rules can create a 1 `[C]`. (For `M_rep`, e.g. `1111` with site 2 flipped to `0`, `copy(1→2)` or `copy(3→2)` restores `1111`.)
> 3. Consequently, two realizations with the same observable baseline and immediate intervention behaviour — `1111` (repairable repetition module) and `1000` (unrepairable single-site module) — have different causal-role/repair profiles. **Behavioural equivalence (even including immediate local damage response) does not imply causal-role continuity or repair closure.**

### 2.2 Representation is not causal-role or behaviour continuity [D, C]

> **Proposition 2 (encoding conversion; representation relativity) [D, C].**
> 1. In `W4` with `R_copy+cnot`, the two encodings `A` and `B` are **locally interconvertible**: for both `b∈{0,1}`, `A_b → B_b` by the two CNOT events `cnot(0→1), cnot(2→3)`, and `B_b → A_b` by the two copy events `copy(0→1), copy(2→3)` `[C]`.
> 2. Under `Ad_0`, `β(A_b)=β(B_b)` for both bits `b`. Repair closure depends on the declared target predicate `τ` (D6): **(a) encoding-specific same-codeword targets** — under `R_copy+cnot` both `A_1=1111` and `B_1=1010` are `Δ_single`-repair-closed to their own codeword; under `R_copy` only, `A_1` is repair-closed to `1111` but `B_1` is **not** repair-closed to `1010` (e.g. zeroing site 0 or site 2 gives `0010`/`1000`, and `copy` cannot restore `1010`; flipping sites 1 or 3 gives `1110`/`1011`). **(b) logical-bit targets** — under `R_copy` (and hence under `R_copy+cnot`) both `A_1` and `B_1` are `Δ_single`-repair-closed to `τ_bit1(x) ⇔ x∈{1111,1010}`: every single-site zero/flip damage of either `1111` or `1010` can reach `1111` by `copy` (e.g. `0010` spreads its surviving 1 to all sites), and likewise the bit-0 targets `{0000,0101}` are reachable from all single-site damages of `0000`/`0101` under `R_copy` `[C]`. Both variants are recorded separately in `results.json`; the earlier unqualified phrase 'same code/bit' conflated them.
> 3. Their **representations differ**: the state families `{0000,1111}` and `{0101,1010}` are disjoint, and raw site observations `(x_0,x_1,x_2,x_3)` separate them. The natural encoding `B` (alternating) is supplied by the choice of `Obs`/type predicate: under a raw observation architecture `A` and `B` are distinguishable, under the logical readout they are not.
> **Reading:** representation identity is neither necessary nor sufficient for behavioural/role identity; repair closure further depends on the local rule class (`R_copy` vs `R_copy+cnot`). `A`/`B` illustrate alternative encodings of the same causal role within a supplied observation grammar.

### 2.3 Identity through replacement: thread-relative, not event identity [D, C]

> **Proposition 3 (disjoint-support replacement; ambiguity; failure of event identity) [D, C].**
> 1. In `W4` with `R_copy`, the path `1100 → 1110 → 1111` via `copy(1→2)`, `copy(2→3)` grows a realization of the adjacent-pair type `P_i(x): x_i=x_{i+1}` from support `{0,1}` to `{2,3}` `[C]`. Externally zeroing sites `{0,1}` yields `0011`; the pair type holds on `{2,3}`, and the before/after interiors `{0,1}` and `{2,3}` are disjoint. Thus replacement continuity holds with **no preserved event**.
> 2. Conversely, event/support identity is not sufficient for object identity: `0000` and `1111` share the same support `S={0,1,2,3}` and both realize the homogeneous type `H`, but they are distinct realizations (`b=0` vs `b=1`) related only by external relabeling/encoding; an event-identity reading would conflate them with a single object unless the value/type or an interface is declared.
> 3. At `1111`, two disjoint realizations of `P` exist (`{0,1}` and `{2,3}`). The reflection automorphism `i↦3−i` preserves the local rule set and `1111`, swapping the two pair realizations; so no anchor-free structural rule selects "the" pair `[C]`. Without a declared interface, anchor or history, the thread decomposition is ambiguous (T8 §3.2 / W3-T6 Prop. 1–2 inherited); with the growth history above, the thread selects the right pair as a lineage.
> **Failure conditions:** identity through replacement requires a declared module type, interface/replacement relation and (for canonical selection) an anchor/history; otherwise all same-type states in a connected functioning component can fall into one thread (thread collapse) or symmetric copies remain indistinguishable.

### 2.4 Repair boundary: surviving records and rule-resource relativity [D, C]

> **Proposition 4 (repair closure is relative to the declared local rule class and damage record) [D, C].**
> 1. In `W4` under `R_copy`, `1000` damaged at site 0 to `0000` cannot be restored (`single_1_Rcopy=False`); under `R_copy+cnot`, `cnot(1→0)` maps `0000` to `1000` in one step (`single_1_Rcn=True`) `[C]`. Adding CNOT introduces a local distinction-generating operation at the all-zero state (with fixed reference 0); copy alone cannot create a 1 from all-zero. Hence **candidate-object/repair closure is rule-set-relative**, and the apparent "self-repair" of a single bit under `R_copy+cnot` relies on a supplied local distinction resource, not on redundancy.
> 2. Under total full-support erasure/damage of a code state to the other logical code state (`1111→0000` or `1010→0101`), no record-only deterministic repair can distinguish "damaged from `b=1`" from "legitimately `b=0`": the surviving record is identical, applying W10-J Theorem 2 (uniform deterministic repair exists iff target is a function of surviving data). The code's value is not a function of the fully damaged state; exact restoration requires a surviving copy/record (here the other sites if not all damaged, or an external reference). This recovers the W10-J/ W2-T8 boundary in the concrete world.
> 3. Under single-site damage the repetition/alternating encodings are repairable by redundancy (copy/cnot); under whole-support erasure to a valid other codeword they are not. Thus the same candidate module can be repair-closed for one declared `Δ` and fail for another; `Δ` must be declared.

### 2.5 Memory across a causal cut: exact relations and boundary [D, C]

Take the pre-cut propagation history from a seed bit `b` at site 0 to all sites (for `W4` copy chain `copy(0→1),copy(1→2),copy(2→3)`), then declare the **cut**: post-cut rules restricted to supports `⊆L={0,1}` or `⊆R={2,3}`. Region `L` events and `R` events are causally separated in the dependency DAG of any history once the cut is in force: for the witness history `[copy(0→1), copy(1→2), copy(2→3), copy(1→0), copy(3→2)]` the pre-cut chain has directed paths `0→1→2` and the two post-cut events at `L` and `R` have disjoint supports and no directed path between them `[C]`. (Without the cut, cross-boundary copy rules give a causal path `L→R`; any observed dependence is then signalling/communication, not memory in the sense of D9.)

Seed states `A_0=0000, A_1=1111` (repetition) and `B_0=0101, B_1=1010` (alternating); logical decode `dec_L=x_0, dec_R=x_2`.

> **Theorem 5 (memory relation table) [D, C].** Under D9 with continuation classes `U_∅=∅` (frozen), `U_copy` (`copy` within each pair), `U_full` (`copy,cnot,flip` within each pair):
>
> | seeds / continuation | `Rel` (decoded) | product? | dependence | reading |
> |---|---|---|---|---|
> | `A`, `U_∅` | `{(0,0),(1,1)}` | no | 1/2 | memory at cut |
> | `B`, `U_∅` | `{(0,0),(1,1)}` | no | 1/2 | memory at cut, same decoded relation |
> | `A`, `U_copy` | `{(0,0),(1,1)}` | no | 1/2 | copy retains repetition memory |
> | `B`, `U_copy` | all four pairs | yes | 0 | copy destroys alternating encoding/memory |
> | `A`, `U_full` | all four pairs | yes | 0 | local noise/CNOT erases memory |
> | `B`, `U_full` | all four pairs | yes | 0 | local noise erases memory |
> | `A`, copy+flips in `L` only | all four pairs | yes | 0 | one-sided local noise erases memory |
>
> Exact reachable counts `[C]`: `A`/`U_∅`: 2; `A`/`U_copy`: 2; `B`/`U_copy`: 14; `A`/`U_full`: 16; `A`/one-sided flips: 8.
>
> 1. **Memory at the cut is a non-product relation** (D9). Under frozen or copy-only continuations for repetition `A`, `Rel = {(0,0),(1,1)}` with dependence `1/2`; full local dynamics or one-sided flips make it product (`0`).
> 2. **Encoding × continuation dependence.** At the frozen cut the decoded relation is representation-invariant (`A` and `B` agree), while raw observations differ by representation: raw relations are `{((0,0),(0,0)),((1,1),(1,1))}` for `A` and `{((0,1),(0,1)),((1,0),(1,0))}` for `B` (both non-product, different pairs) `[C]`. Under `U_copy`, copy preserves the repetition pattern but destroys the alternating pattern, so memory retention is encoding-relative. Thus *frozen memory is decoded-representation-invariant among encodings of the same bit, but its maintenance under dynamics is not.*
> 3. **Memory without a repair-closed local object.** Take single-site regions `L={0}`, `R={2}` and seeds `0000`,`1010` frozen: `Rel={(0,0),(1,1)}` non-product (memory), yet neither single-site module (`x_0=1` or `x_2=1`) is repair-closed under `R_copy` after zeroing its site `[C]`. Memory is a relational property of the pair/cut, not a consequence of each region containing a candidate persistent object.
> 4. **Object without memory.** A single admissible seed value `A_1` gives `Rel={(1,1)}`, which is a product (singleton), dependence `0`; persistence of a module realization with no retained alternative distinction is not memory `[C]`.
> 5. **Failure condition.** If `U` is unrestricted local dynamics including flips/cnot, or if either region has independent local noise, the relation becomes product and memory (in the possibilistic sense) is erased; if no cut is declared, cross-boundary rules make the dependence signalling rather than memory. D9 therefore requires declared `(B,cut,U,dec)`; no claim is made that any correlation across a cut is "memory" independently of these data.

### 2.6 Scale change: componentwise image-of-product theorem and spurious memory [D, C]

> **Theorem 6 (scale maps and memory) [D].** Let `Rel⊆O_L×O_R` be a relation and `π=(π_L,π_R)` a **componentwise** coarse-graining with `π_L:O_L→O_L'`, `π_R:O_R→O_R'`.
> 1. If `Rel = A×B` is a product, then its image `π(Rel)` is the product `π_L(A)×π_R(B)`. Hence a componentwise scale map **cannot create memory from a non-memory product relation**. (Proof: `π(a,b)=(π_L a, π_R b)`; the image is exactly the Cartesian product of the projections.)
> 2. A componentwise map **can destroy memory**: the diagonal `{(0,0),(1,1)}` maps to a singleton/product when `π_L(0)=π_L(1)` and `π_R(0)=π_R(1)`.
> 3. A **non-componentwise** map can create apparent dependence from a product relation: with `π(a,b)=(a, a∧b)` on `{0,1}²`, the image of the full product is `{(0,0),(1,0),(1,1)}`, not a product.
>
> **Exact witnesses in `W4` [C].** For the repetition clean-cut states `{0000,1111}`:
> - `π_first(x)=(x_0,x_2)` preserves the diagonal relation `{(0,0),(1,1)}` (memory remains);
> - `π_eq(x)=(1[x_0=x_1], 1[x_2=x_3])` maps both `0000` and `1111` to `(1,1)`, so the macro relation is the singleton `{(1,1)}` — a product, memory destroyed (and both encodings collapse to the same macro symbol);
> - the coupled map `(x_0, x_0∧x_2)` applied to the full product (the `U_full` relation) gives `{(0,0),(1,0),(1,1)}` — apparent dependence created by a scale/aggregation map that couples the two causally separated regions.
> - The finite check of item 1 over all nonempty relations on `{0,1}²` and all functions `{0,1}→{0,1}` for both components passes `[C]`.
>
> **Reading and failure condition.** Whether an object or a memory relation survives a "change of scale" is not representation-invariant: it requires a declared type-preserving scale presentation (W2-T8 D6; W3-T6 Prop. 3; W10-G E6 analogy). Componentwise coarse-graining is safe for creating memory (impossible) but can erase it; coupling across the cut is not a componentwise scale change and can manufacture spurious dependence. Low-diameter/global aggregates are not a geometry claim.

### 2.7 Layer-separation summary

| witness | observable behaviour `Ad_0` | causal-role / repair closure | representation |
|---|---|---|---|
| `1111` (repetition `A_1`) vs `1000` (single-site) | same `β` (Prop. 1) | `A_1` `R_copy`-repairable; `1000` not | different support size |
| `1111` (`A_1`) vs `1010` (`B_1`) | same `β` | encoding-specific targets: both `R_copy+cnot` repairable; `A_1` also `R_copy`, `B_1` not `R_copy`; logical-bit target `{1111,1010}`: both repairable under `R_copy`; restoring rule route differs (copy vs cnot) | disjoint state families; raw obs differ; locally interconvertible |
| `0000` vs `1111` | different readout (`0` vs `1`) | same homogeneous role/repair profile under `R_copy` | same support, different value/codeword |
| `1100→1110→1111→0011` | replacement thread | pair-type continuity | disjoint interiors `{0,1}` vs `{2,3}`; ambiguous at `1111` without anchor |
| memory `A` frozen/copy-cut | decoded diagonal `{(0,0),(1,1)}` | no local repair-closed single-site object needed | raw relation differs by encoding; invariant under decoded logical readout |
| `U_full` / one-sided noise | product relation | memory erased | — |

---

## 3. Failure conditions and limits (stated explicitly)

- **F1 No architecture, no module.** D5/D6 are empty/trivial without a declared `(Obs,Int,Δ)`: a substructure indistinguishable under one architecture may be distinguished under another; especially a supplied logical decode makes encodings equivalent while raw site observations distinguish them.
- **F2 No declared damage class / target predicate / full-support damage.** `Δ` and `τ` are not intrinsic; under `R_copy` single-site erasure separates encoding-specific repair-closed from unrepairable modules, but the logical-bit target `τ_bit1` makes both `A_1` and `B_1` repairable under `R_copy`, and under `R_copy+cnot` even the encoding-specific targets are repairable by a distinction-creating local rule. Total erasure to another valid codeword is unrepairable by any record-only map (Prop. 4(2); W10-J Thm 2). Candidate-object claims must declare `R`, `Δ`, and the target predicate `τ`.
- **F3 Identity without interface/anchor.** Replacement continuity is thread-relative (D7); event identity is neither necessary (disjoint support) nor sufficient (same support, different type). Without an anchor/interface, symmetric realizations (`1111` pair copies) are not canonically selectable; without a restricted replacement relation, threads can collapse (all same-type states in one connected component).
- **F4 Encoding/observation relativity.** `A`/`B` encodings and raw vs logical observations change what is called the same representation/behaviour; the supplied decode/observation grammar is part of the claim. No encoding-free object notion is proved.
- **F5 Memory needs a cut, a distinction and a continuation class.** D9 depends on `(B,cut,U,dec)`. Without a cut, dependence across `L,R` can be signalling; under `U_full` or one-sided local noise the non-product relation becomes product; under `U_copy` repetition memory survives while alternating memory does not. No stochastic/quantum analogue is defined.
- **F6 Scale maps are not representation-invariant.** Componentwise coarse-graining cannot create memory but can destroy it; non-componentwise maps can create spurious dependence (Theorem 6). A macro-object/macro-memory claim requires a declared type-preserving scale presentation; subdividing/merging sites or reading a global aggregate is not by itself a derived object or geometry.
- **F7 Finite scope.** `W4` is a 16-state deterministic/possibilistic specialization. Exact counts (`28/28`, `37/37` independent checks, `5` unittests) verify these finite statements only; no claim for infinite fabrics, stochastic/quantum worlds, general reaction/assembly carriers, or all rule sets. No physical, curvature, dimension, or spacetime claim is made.
- **F8 No intrinsic ontology.** The lab does not prove that any particular substructure is *the* object; it provides operational candidate definitions and exact separations. In line with `DIRECTION.md` and W2-T8/W3-T6, schema/interface/scale/architecture remain declared; whether a non-supplied selection exists in positive W11-A/B/C worlds remains `[O]`.

---

## 4. Exact finite evidence, commands, validation

Lab directory: `experiments/computation_as_spacetime/wave11/W11_E_objects_identity_memory/`.

| file | role |
|---|---|
| `w11e_lab.py` | deterministic stdlib producer (`int`/tuple/BFS only); writes `results.json` |
| `check_results.py` | independent checker; does not import producer; recomputes rules/BFS/relations/causal DAG/scale checks |
| `test_w11e.py` | 5 stdlib `unittest` tests (producer exit, checker, memory table, behaviour/repair separations, hash-seed determinism) |
| `results.json` | deterministic output |
| `README.md` | lab description and limits |

Commands run from the lab directory (also valid with full relative path from repository root):

```bash
PYTHONDONTWRITEBYTECODE=1 python3 w11e_lab.py
PYTHONDONTWRITEBYTECODE=1 python3 check_results.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v test_w11e.py
sha256sum results.json
```

Observed in this pass:
- producer: `checks: 28 / 28 all_checks_pass= True`, exit 0;
- independent checker: `INDEPENDENT CHECK: 37 / 37 passed; ok= True`, exit 0;
- unittests: `Ran 5 tests ... OK`;
- `results.json` SHA-256 `495f5db8425044c5c4d1a6d4542ca66d31de7ce9ad464b4bdcb974c3c44fbe21`; byte-identical under `PYTHONHASHSEED=1` and `2` (tested in `test_w11e.py`). (The pre-audit hash `b08e8cba…` and 26/31 check counts are superseded by the added explicit target predicates and logical-bit repair checks.)

Selected exact output `[C]`: 16 states, 2 behaviour classes of size 8; encoding-specific repair flags `rep_1111_Rcopy=True`, `alt_1010_Rcopy=False`, `alt_1010_Rcn=True`, `single_1_Rcopy=False`, `single_1_Rcn=True`, `hom_Rcopy=True`; logical-bit flags `bit1_from_1111_Rcopy=True`, `bit1_from_1010_Rcopy=True`, `bit1_from_1111_Rcn=True`, `bit1_from_1010_Rcn=True`, `bit0_from_0000_Rcopy=True`, `bit0_from_0101_Rcopy=True`; encoding conversion `A_b→B_b` `[cnot(0→1), cnot(2→3)]`, `B_b→A_b` `[copy(0→1), copy(2→3)]`; memory relations as in Theorem 5; `scale_eq` relation `[[1,1]]`, `first_clean` relation `[[0,0],[1,1]]`, non-componentwise relation `[[0,0],[1,0],[1,1]]`; causal separation witness true; reflection automorphism swaps pair supports.

**Not computed:** infinite/asymptotic claims, stochastic/quantum dependence, general reaction-world modules, intrinsic schema/scale selection, any physical consequence.

---

## 5. Relation to prior internal work

- **W2-T8** (`T8_objects_identity_replacement.md`) defined the classical-definite fabric, schema/interface realizations, replacement D4, damage/repair D5, scale D6, and proved history/embedding/reversibility/repair separations and Prop. 3.3 repair-record injectivity; W11-E instantiates these in a concrete local world, adds an explicit operational candidate-module definition with rule-set-relative repair closure, and adds the non-product memory relation across a causal cut plus the scale image-of-product theorem. The replacement/thread relativity and ambiguity witnesses are finite realizations of T8 §3.2, not new claims of those ideas.
- **W3-T6** supplied intrinsic-selection obstructions and repair-closure generativity independence; W11-E does not claim intrinsic schema selection, and its F3/F4/F7 repeat those boundaries in the concrete lab.
- **W10-J** Theorem 2 (repair-information factorization) and Theorem 3 (presentation relativity/supporter classes) underwrite Prop. 4(2) and the declaration that architecture/encoding/rule class are supplied; the single-site `1000→0000` copy failure vs `cnot` success is a concrete instance of the rule-resource boundary.
- **W10-A/W10-G** provide the constructive-turnover and endogenous-coupling context; W11-E does not import their quantitative claims, and no physical/geometry reading of the cut or scale maps is made.
- **W7-E/W8-E** ACF/covering machinery is not used as the carrier here; the lab is a state-transition local world (not an event-structure covering classification). The two lines meet at the question of observer-recoverable bases/representations: W11-E's `A`/`B` alternative encodings and raw-vs-logical readouts are an independent instance of the DIRECTION separation of behaviour, causal realization and representation; no contradiction with W8-E is claimed.

---

## 6. Primary literature prior-art ledger (bounded search, exact qualification)

Bounded `web_search` (three queries) and `fetch_content` passes were used this turn; search snippets were leads only, not evidence. Primary text actually read:

1. **[P] D. Krakauer, N. Bertschinger, E. Olbrich, N. Ay, J. C. Flack, "The Information Theory of Individuality," arXiv:1412.2447v1 [q-bio.PE] (8 Dec 2014), DOI 10.48550/arXiv.1412.2447; `https://arxiv.org/abs/1412.2447`, HTML `https://arxiv.org/html/1412.2447v1`.** Read: abstract (individuals defined "in terms of ongoing, bounded information processing units rather than lists of static features or conventional replication-based definitions"; "Legitimate individual partitions will propagate information from the past into the future, whereas spurious aggregations will not") and HTML text definitions: autonomy quantity `A* = I(S_{n+1}; S_n)` (mutual information between subsequent system states), non-closure `nC = I(S_{n+1}; E_n | S_n)`, with the quoted statement "closure does not require causal independence, it only states that all influences from the environment are predictable by the system"; boundary detection by incrementally expanding the system and testing autonomy/non-closure (`I`-calculus quantities). Qualification: HTML extraction without page numbers or theorem labels; the journal reference is not displayed in the fetched HTML; used as prior-art context for behavior/information-flow-based individuality and boundary expansion, not as a theorem transfer. Our D9 memory relation is a distinct possibilistic non-product definition across a causal cut; no novelty claim is made for information-based individuality.
2. **[P] K. Doubrovinski, "Individuality from information and intervention: lineages, separation and persistence in cellular automata," arXiv:2611.29287v1 [nlin.CG] (22 Nov 2026), DOI 10.48550/arXiv.2611.29287; `https://arxiv.org/abs/2611.29287`.** Read: abstract only (full PDF/HTML not fetched). Exact abstract statements used as context: individuality for deterministic CA "based on algorithmic information and interventions"; "A lineage is a sequence of regions of space-time whose contents determine each other up to a few bits, and into which perturbations of earlier regions are carried forward"; "Two exact copies of an object cannot be told apart by their contents; they are distinguished by their causal relations, since perturbations of one need not reach the other"; "No region is prescribed"; notions "invariant under computable isomorphisms of the intervention structure and use no metric on space"; and "systems with identical runs, and even identical dependence structure, can differ in their individuals." Qualification: abstract-only read; no theorem/definition locator or proof body verified. It directly supports the separation of content/behaviour from causal relations and the non-prescription of regions, matching our F3/F4 and [C] ambiguity witnesses; no result is transferred.
3. **Bounded search snippets (not primary-read, not load-bearing):** search returned `arXiv:1304.1842` (information measures of autopoiesis/homeostasis; not read), a 2017 *Philosophy, Theory, and Practice in Biology* item on organisms as persisters (`https://philsci-archive.pitt.edu/14545/1/organisms-as-persisters.pdf`, not fetched), and a 2025 paper "A minimalist approach to memory causality" (T&F, not fetched). These were used only as leads confirming that operational individuality, boundaries and memory-causal-path accounts are active neighboring literatures; no definition or theorem is attributed to them.

**Novelty qualification.** The definitions D1–D9 and the exact finite results are internal formulations/witnesses of this lane. They overlap in spirit with T8/W3-T6/W10-J and with Krakauer et al. information-based individuality and Doubrovinski's intervention-lineage framework; no priority or novelty claim is made. A bounded search cannot establish priority.

---

## 7. Unresolved items and possible next redirection

- **[O-1]** Lift the module/memory definitions from the finite deterministic/possibilistic `W4` to the constructive open-ended reaction worlds of W11-A/B/C and to infinite fabrics; check whether non-product memory can be maintained endogenously under turnover without a declared external cut.
- **[O-2]** Probabilistic/quantum operational memory: replace D9's non-product relation by a declared channel/state dependence (e.g. mutual information or conditional dependence), and test whether the representation/continuation relativity survives; no claim is made here.
- **[O-3]** Link memory across a causal cut to derived causal geometry (W11-D) without a metric: are causal-separated dependence regions recoverable from intervention response, and does repair closure induce a canonical causal-role boundary?
- **[O-4]** Generalize the componentwise image-of-product theorem to relational/abstract coarse-grainings and quantity-preserving maps; classify which maps are "safe" (non-creating) for memory.
- **[O-5]** Find a non-supplied selection of schema/interface/encoding from a fabric alone, or prove impossibility in a declared constructive class (inherits T8 open (a), W3-T6 open items).

---

## 8. Files and commands (manifest)

Created (only these; no prior file edited; no commit; no staged files):
- `notes/computation_as_spacetime/wave11/W11-E_objects_identity_memory.md` (this note)
- `experiments/computation_as_spacetime/wave11/W11_E_objects_identity_memory/w11e_lab.py`
- `experiments/computation_as_spacetime/wave11/W11_E_objects_identity_memory/check_results.py`
- `experiments/computation_as_spacetime/wave11/W11_E_objects_identity_memory/test_w11e.py`
- `experiments/computation_as_spacetime/wave11/W11_E_objects_identity_memory/results.json`
- `experiments/computation_as_spacetime/wave11/W11_E_objects_identity_memory/README.md`

Commands and observed results are in §4. No prior file, manuscript, prior-wave note, Lean source or official status file was modified. The overall computation-as-spacetime program is not completed; this lane is a finite operational-definition and separation result, not a resolution of sustained generative organization or derived geometry.
