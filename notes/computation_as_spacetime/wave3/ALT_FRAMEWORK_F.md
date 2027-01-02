# Wave 3 — Alternative Framework F: The Sectional Fabric (Region–Sheaf Formalism)

*Independent research note. Read only `DIRECTION.md` and `COMPUTATION_AS_SPACETIME_PROGRAM.md`; no Wave 1 or Wave 2 reports/briefs were consulted. Evidence labels and qualifications are retained below.*

## 0. Orientation record (per `AGENTS.md`)

- **Question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, generative computation to exist? This note follows the program's allowance for independent foundational alternatives that question **eventhood, objecthood and global actuality** (Program §J; Direction "Start from the simplest operational distinctions" and "Do not assume a primitive global clock, foliation, spatial lattice, metric, dimension or graph topology").
- **Alternative explanation / assumptions.** Instead of an event set with a partial order (causal set, event structure, asynchronous history), take **regions and their coverage** as primitive and a **sheaf** of local computational contents as the realization. Reject, as primitives: event points, object labels/worldlines, a global state, a global clock, and a single required global actuality. The competing hypothesis is that coherent computation is **local-to-global sheaf coherence**, and that non-actuality is a genuine cohomological obstruction rather than an error.
- **Advance / boundary / failure.** An advance would be a non-vacuous model of generative computation with **no events at all**, and a sharp separation between *internally forced* local existence and *externally actual* global sections. A boundary result is that even a 5-region fabric can contain local generative orbits with no global actuality. Failure would be: (i) every generative model in this formalism is behaviorally equivalent to one over an atomic/pointed locale (so dropping eventhood gains nothing); (ii) genuine coherent computation requires a presheaf that fails the sheaf axiom; or (iii) formal generativity is only syntactic label inflation.
- **Avoiding proxy metrics.** The value is not theorem count or Lean count; it is whether the formalism changes what counts as a *possible fabric*, *object*, and *actual computation*. The minimal P_ℕ shift below is explicitly a proof-of-concept, not evidence of biological-style self-maintenance.
- **Unresolved / redirect.** Whether pointless fabrics are observationally distinguishable from pointed ones; whether global actuality should be generalized from global sections to torsors/higher sheaves; and whether the generativity definition survives representation change (Section 6).

## 1. Radical move

A causal fabric is no longer a set of events. It is a **locale** (a frame of regions) together with a **sheaf of local computational contents**. Eventhood, causal order, objecthood and global actuality are all *derived*, and may fail to exist. The complete fabric is the whole sheaf over all regions, not a global configuration; restriction to a region models an embedded observer losing access while the unobserved local contents remain in the sheaf. Time is not supplied: iterates of a natural endomorphism are intrinsic relations, not a global clock.

## 2. Definitions

### 2.1 Arena: region frame

A **causal arena** is a frame `L`: a complete lattice with finite meets `∧`, arbitrary joins `∨`, bottom `0` (nowhere), top `1` (whole fabric), and finite meets distributing over arbitrary joins. Elements `U,V,... ∈ L` are **regions**; `U ≤ V` means `U` is contained in `V`. A family `(U_i)` **covers** `U` iff `∨_i U_i = U` (canonical coverage; a finer Grothendieck coverage could be added later). No points, event labels, topology on a point set, order on events, or time coordinate is assumed.

### 2.2 Fabric: sheaf of local contents

A **fabric sector** is a pair `(L,F)` where `F : L^op → Set` is a sheaf for the canonical coverage:

1. `F(0)` is a singleton (the empty content);
2. for every region `U` and cover `(U_i)` of `U`, the restriction map
   `F(U) → ∏_i F(U_i)` is the equalizer of the two maps to `∏_{i,j} F(U_i ∧ U_j)`.

`F(U)` is the set of **local computational contents** realizable in `U`; restriction `F(U)→F(V)` (`V≤U`) is forgetting outside `V`; the sheaf axiom is **local coherence**: compatible local contents glue uniquely. `F(1)` is the set of **global sections** (global actualizations). The whole topos `Sh(L)` is the space of all sectors; `L` is the shared arena.

### 2.3 Eventhood derived (and optional)

An **event** of `L` is a **point**: a completely prime filter `P ⊆ L` (i.e. `1∈P`, closed under finite meets, and `∨_i U_i ∈ P ⇒ ∃i, U_i∈P`), equivalently a frame homomorphism `L → 2`. Write `Ev(L)` for the set of points; it may be empty. If points exist, a derived incidence order is `P ≼ Q ⇔ P ⊆ Q` (specialization-style order); no temporal orientation is supplied. An **eventless arena** has `Ev(L)=∅`.

### 2.4 Objecthood and actuality derived

- An **object / pattern** is a subobject (subsheaf) `A ↪ F`. A **realized pattern** is a section `s ∈ A(U)` for some `U`. Identity of patterns across descriptions is equality of subobjects (or natural isomorphism when comparing different sectors); there are no primitive object labels or worldlines.
- The **support** of `A` is `supp(A) = ∨{U ∈ L : A(U) ≠ ∅}`. `A` is **actual at `U`** iff `A(U) ≠ ∅`; it is **actualized** iff `A(supp(A)) ≠ ∅`. The **actualization gap** is the phenomenon `supp(A)` covered by local witnesses while `A(supp(A)) = ∅`.
- **Internal truth.** In the topos `Sh(L)`, each formula has a forcing value `‖φ‖ ∈ L` (Kripke–Joyal/sheaf semantics). In particular, a region `U` forces an existential `∃x∈F, φ(x)` iff there is a cover `(U_i)` of `U` and witnesses `s_i∈F(U_i)` with `U_i ⊢ φ(s_i)`. Thus **internal existence** means `‖∃x∈F, φ(x)‖ = 1`, whereas **global actuality** means `F(1) ≠ ∅` (or the stronger `A(1) ≠ ∅` for a subobject). These can differ. No meta-level actual world is supplied; truth is regional/Boolean-valued when `L` is a complete Boolean algebra.

### 2.5 Processes, persistence, generativity

- A **process** is a subobject `R ↪ F×F`; `(s,t)∈R(U)` means `t` is a possible next content from `s` over `U`. It is **internally functional** if `Sh(L)` forces `∀x ∃!y (x,y)∈R`; it is **internally total** if additionally `∃y` whenever `x` exists. A **natural endocomputation** is a sheaf morphism `T : F → F` (the deterministic special case).
- For `A ↪ F`, let `R_*(A) ↪ F` be the direct-image subsheaf (`t∈R_*(A)(U)` if `t` is locally `R`-related to a section of `A`). The **generated sequence** is `A_0 = A`, `A_{n+1} = A_n ∨ R_*(A_n)` (join in `Sub(F)`), with `A_∞ = ∨_n A_n`. It is **organizationally generative at `A`** if `A_n ⊊ A_{n+1}` for all `n` (unbounded novelty in the subobject order, no finite closure). For a deterministic `T`, a section `s∈F(U)` is **trajectory-generative** if its orbit `{T^n(s)}` has no repetition (`T^m(s)≠T^n(s)` for `m<n`).
- A **persistent subsystem** is a nonempty subobject `A` with `T_*(A) ≤ A` (closed under `T`) and `A(U)≠∅` for some `U`: internal self-maintenance. Persistence and generativity are distinct; one may exist without the other.
- A **coherent extended generative computation** is a tuple `(L,F,R,A)` with `L` nontrivial (`0≠1`, not a one-point arena), `R` internally functional, `A` organizationally generative, and at least one observable distinction (`s≠t∈F(U)` for some `U`, ideally preserved on some `V≤U`). `extended` means supported across regions of `L`, not reducible to a single point; an arena with `Ev(L)=∅` is the extremal case.
- **Observer / intervention (minimal).** An embedded observer is a pair `(O,o)` with `O↪F` and `o∈O(U)`; an intervention is restriction to `V≤U` or application of `R`; a distinction is a pair of sections `s,t∈F(U)` that remain distinct after restriction to some `V≤U`. No observer is assumed external to `F`.

## 3. Constructive examples

### 3.1 Eventless generative fabric over `B = RO(ℝ)`

Let `B = RO(ℝ)` be the complete Boolean algebra of regular open subsets of `ℝ` (meet `∩`, join `int(cl(U∪V))`, complement `int(ℝ\U)`). It is atomless and nontrivial. Regard `B` as frame `L_B`; its locale has `Ev(L_B)=∅` (Theorem 1).

For any set `S`, define the **partition sheaf** `P_S` by
`P_S(U) = { (u_s)_{s∈S} ∈ L^S : u_s∧u_t = 0 (s≠t), ∨_s u_s = U }`,
with restriction `u_s ↦ u_s∧V`. This is a sheaf (gluing uses arbitrary distributivity). Let `σ : ℕ→ℕ`, `σ(n)=n+1`, and define `T = P_σ : P_ℕ→P_ℕ` by
`T(u)_0 = 0`, `T(u)_{n+1} = u_n`.
Then `T` is a natural endomorphism, `T` has no fixed or periodic global sections, and every global section has an infinite orbit. Let `K_n ↪ P_ℕ` be the subsheaf of partitions with `u_k=0` for `k>n`. Then `K_0 ⊊ K_1 ⊊ …`, `T_*(K_n) ≤ K_{n+1}`, and `K_n ∨ T_*(K_n) = K_{n+1}` (cover `1` by the finitely many nonzero `u_0,…,u_{n+1}`). Starting from `A_0=K_0`, the generated sequence is `A_n=K_n`, strictly increasing forever.

Thus there is a coherent extended generative computation with **no events**, no object labels, and no supplied time. `P_2(1)≅B` supplies nontrivial global distinctions (`≥2` global sections). The example is intentionally minimal; it shows formal rather than biological generativity.

### 3.2 Finite obstructed fabric: local generativity, no global actuality

Let `X={0,1,2}` with topology `τ = {∅, {1}, {0,1}, {1,2}, X}`; set `L = τ` with `Z={1}`, `U={0,1}`, `V={1,2}`, `W=X`. `L` is a 5-element spatial frame. Define `F : L^op → Set` by

| region | `F` |
|---|---|
| `0=∅` | `{*}` |
| `Z={1}` | `{0,1}` |
| `U={0,1}` | `ℕ` |
| `V={1,2}` | `ℕ` |
| `W=X` | `∅` |

Restrictions: `F(U)→F(Z)` is the constant map `n↦0`; `F(V)→F(Z)` is `n↦1`; all restrictions with domain `F(W)=∅` or codomain `F(0)` are the unique maps.

**Sheaf check.** The only nontrivial cover of `W` not containing `W` is `{U,V}` (possibly with `Z` and `0`). The equalizer is
`{(n,m)∈ℕ×ℕ : 0 = 1} = ∅ = F(W)`.
Every cover of `U` (resp. `V`, `Z`) must contain `U` (resp. `V`, `Z`) because the proper opens below them do not join to them; those sheaf conditions are trivial. Hence `F` is a sheaf.

Define `T : F→F` by `T_U(n)=n+1`, `T_V(n)=n+1`, `T_Z=id`, `T_W` the unique map `∅→∅`. This is natural: the restrictions `n↦0` and `n↦1` are invariant under `n↦n+1`; empty maps are natural.

Every section `n∈F(U)` and every section `m∈F(V)` has an infinite, non-repeating `T`-orbit. But `F(W)=∅`: there is **no global state** and no global generative orbit. In Kripke–Joyal semantics, `W` forces `∃x∈F` (cover `{U,V}` with witnesses `0∈F(U)`, `0∈F(V)`), and for every finite `k` forces `∃x` whose first `k+1` iterates are pairwise distinct (witnesses lie in `U` or `V`). Thus the fabric is internally nonempty and internally generative at every finite stage, yet externally no global actuality exists. The obstruction is a compatibility failure on the overlap `Z`: every `U`-section restricts to `0`, every `V`-section to `1`, so no pair is compatible. This is failure of gluing **compatibility**, not failure of the sheaf axiom.

### 3.3 Geometric holonomy variant

On `S¹`, let `q:S¹→S¹`, `q(z)=z²`, and let `H` be the sheaf of continuous sections of `q`: `H(O) = {s∈C(O,S¹) : q∘s = id_O}`. Every proper open `O⊊S¹` admits local sections, but `H(S¹)=∅` (the identity cannot lift through the connected double cover; lifting criterion, Hatcher §1.3 Prop. 1.33, pp. 61–62). The support is `1` while `H(1)=∅`: the actualization gap is the whole fabric. The double cover is still an extended object (a nontrivial torsor) with monodromy swapping its two fibers; "no global section" means no global trivialization, not "no object." This motivates higher-sheaf/cohomological generalizations (Section 6).

## 4. Exact results

### Theorem 1 (Eventlessness does not preclude coherent generative computation)

Let `B` be a nontrivial atomless complete Boolean algebra, `L_B` its locale. Then:

1. `Ev(L_B)=∅`;
2. for every set `S`, `P_S` is a sheaf on `L_B`, and `P_2(1)≅B` (so `|P_2(1)|≥2`);
3. `P_ℕ` admits a natural endomorphism `T` with no periodic global sections, and an initial subobject `K_0` whose generated sequence is strictly increasing forever.

**Proof.** (1) Suppose `P⊆B` is a completely prime filter. It is an ultrafilter because `b∨¬b=1∈P` yields `b∈P` or `¬b∈P`; let `a=∧P` (completeness). Then `a∈P`: otherwise `¬a∈P`, and `¬a=∨_{p∈P}¬p`; complete primeness gives `¬p∈P` for some `p∈P`, contradicting `0∉P`. If `x<a`, then `x∉P` (else `a≤x`), so `¬x∈P`, hence `a≤¬x`; thus `x≤a≤¬x`, so `x=x∧¬x=0`. Therefore `a≠0` is an atom, contradicting atomlessness. (2) The sheaf axiom is a direct distributivity check as in §3.1; for Boolean `B`, `(u_0,u_1)↦u_1` is a bijection `P_2(1)→B` with inverse `b↦(¬b,b)`. (3) `K_n` are subsheaves; `T` is natural by construction. If `T^k(u)=u` for `k≥1`, then `u_j=0` for `j<k` and `u_j=u_{j-k}` for `j≥k`, forcing all `u_j=0`, contradicting `∨_j u_j=1`; hence every global section has an infinite orbit. Finally `K_n∨T_*(K_n)=K_{n+1}`: `K_{n+1}(U)` sections are locally constant with labels in `{0,…,n+1}`, so the cover by the regions `u_0,…,u_{n+1}` puts each restriction in `K_n` (labels `≤n`) or in `T_*(K_n)` (labels `≥1`); conversely both are contained in `K_{n+1}`. Induction gives `A_n=K_n`, strictly increasing. ∎

**Interpretation.** Eventhood is a derived, contingent representational role. Coherent generative computation and global distinctions can exist without any events. (Note: `B` still has ultrafilters in its Stone spectrum; these are *not* points of `L_B` because they do not preserve arbitrary joins. The claim is framework-internal, not a claim of physical eventlessness.)

### Theorem 2 (Internal generative existence does not imply global actuality; 5-region counterexample)

For `(L,F,T)` in §3.2:

1. `F` is a sheaf and `T` is a natural endomorphism of `F`;
2. both cover members `U,V` carry trajectory-generative sections (infinite orbits), and the process `T` is coherent across all restrictions;
3. `F(W)=∅`, so there is no global actual state and no global generative orbit;
4. nevertheless `1=W` forces `∃x∈F`, and for every `k` forces the existence of `x` with `T^0x,…,T^kx` pairwise distinct.

**Proof.** (1) Sheaf and naturality checks are in §3.2. (2) `T(n)=n+1` on each `ℕ` has no repetitions. (3) Table. (4) Kripke–Joyal existential clause: a witness on a cover yields forcing; `{U,V}` covers `W`, and both `F(U)` and `F(V)` are nonempty; finite distinctness is witnessed over `U` (or `V`). ∎

**Corollary (actuality criterion).** For any cover `(U_i)` of `U`, the sheaf axiom identifies `F(U)` with compatible families `(s_i∈F(U_i))` satisfying `s_i|_{U_i∧U_j}=s_j|_{U_i∧U_j}`. Hence global actuality is exactly the existence of a compatible local family; the finite example has nonempty local state sets on every member of a cover but an empty compatible family. This refutes the principle *"coherent local generative computation everywhere implies global actuality."*

### What would refute the framework (and its claims)

- **R1 — Spatialization / redundancy of pointlessness.** Exhibit a functor (e.g. a spatialization/points-reflection) from every fabric with a generative global section to a fabric over an atomic/spatial locale (or a causal event poset) preserving all local sections, restrictions, observable distinctions and generative orbits up to behavioral equivalence. Then eventless fabrics are observationally redundant, and the claim that dropping eventhood is a genuine advance is refuted. Conversely, a theorem that no such equivalence preserving generative orbits exists would support the necessity of point-free structure.
- **R2 — Genuine non-sheaf coherence.** Exhibit an operational computation whose locally compatible descriptions must fail to glue (a presheaf genuinely failing the sheaf axiom, as causal functions do in some regimes of arXiv:2303.07148) and whose behavior is not captured as an obstruction/non-actuality. Then requiring sheaves is too strong (or the forcing/actuality identification is wrong).
- **R3 — Global actuality without global sections.** Exhibit an intervention that certifies a single actual global computation in a fabric where `F(1)=∅` (e.g. a twisted torsor/gerbe whose global object is observable). Then identifying actuality with `F(1)≠∅` is refuted and higher sheaves/cohomology must replace it.
- **R4 — Generativity is syntactic inflation.** Show that strict subobject growth or infinite orbits can always be produced by appending a counter to a finite system, and give an operational criterion under which `P_ℕ` fails to be generative. Then the formal definition of generativity is too weak; a representation-invariant novelty measure is needed.
- **R5 — Collapse / vacuity.** Prove that all fabrics satisfying the definitions are trivial (e.g. only singleton sheaves or one-point arenas), or that Theorem 1/2 require assumptions that exclude the intended findings. The explicit examples guard against immediate vacuity, but a general classification could still trivialize the framework.

## 5. Prior art and evidence checked

**Claims I do not make.** I do not claim novelty for: point-free topology/locales; the fact that atomless complete Boolean algebras have no locale points; local-to-global sheaf obstructions; sheaf-theoretic concurrency; or sheaf approaches to causality. Those are established. The sources below were checked for terminology, exact statements and boundaries.

1. **P. T. Johnstone, "The point of pointless topology," *Bull. Amer. Math. Soc. (N.S.)* 8(1) (1983), 41–53.** DOI: 10.1090/S0273-0979-1983-15080-2. URL: https://www.ams.org/journals/bull/1983-08-01/S0273-0979-1983-15080-2/S0273-0979-1983-15080-2.pdf. Survey of frames/locales and pointlessness; search-indexed excerpt confirms "locales and spaces ... usually afford to ignore ... with the axiom of choice" and the "pointless topology" framing. *Access label:* AMS PDF returned HTTP 403 in the fetch tool; metadata/excerpt obtained from AMS and search index, not a full read.
2. **S. Hazratpour, "Surjection of locales" (extended notes, 8 Feb 2018).** URL: https://sinhp.github.io/files/CT/surjection-of-locales.pdf. Read fully. Def. 1.8 (pp. 2–3): points = complete prime filters = frame maps `O(X)→2`; Example 1.14 (p. 5): for a complete Boolean algebra `B`, complete prime filters correspond bijectively to atoms (proof via `∧P`), hence an atomless Boolean algebra gives a locale with no points; `RO(ℝ^n)` is cited as an atomless example. Notes cite Johnstone (1982) *Stone Spaces* and Mac Lane–Moerdijk (1992). *Access label:* full primary expository source read; Johnstone's book itself not read directly.
3. **S. Mac Lane and I. Moerdijk, *Sheaves in Geometry and Logic: A First Introduction to Topos Theory*, Springer Universitext, 1992.** Ch. VI §6 "Kripke–Joyal Semantics" p. 302, §7 "Sheaf Semantics" p. 315; Ch. IX locale theory. URL (catalog PDF): https://unina2.on-line.it/sebina/repository/catalogazione/documenti/Sheaves%20in%20Geometry%20and%20Logic.pdf. *Access label:* table of contents and standard statements verified via search/catalog; full book not read. Used for standard sheaf gluing and forcing semantics.
4. **C. Heunen and N. van der Schaaf, "Causal Coverage in Ordered Locales and Spacetimes," arXiv:2510.17417v1 (20 Oct 2025); published J. Math. Phys. 67(8), 083506 (2026) per AIP index.** URL: https://arxiv.org/abs/2510.17417. Read HTML through §3. Ordered locales (a preorder `⊴` on opens satisfying a join axiom, Def. 2.3); causal coverage as a generalized Grothendieck topology (Thm. 6.5 per abstract/intro); sheaf condition read as deterministic time evolution; domains of dependence. Intro also motivates point-free physics by noting the complete Boolean algebra of measurable subsets modulo null sets has no atoms (citing Arnold 2003, §2). **Positioning:** this is the closest prior art for point-free causality; unlike this note it keeps a primitive causal order on regions and targets domains of dependence in spacetimes, rather than eventless generative computation and global-actuality obstruction. I did not find its framework applied to our `P_ℕ` shift or 5-region obstruction.
5. **N. van der Schaaf, "Towards Point-Free Spacetimes," PhD thesis, arXiv:2406.15406v2 (2024).** URL: https://arxiv.org/abs/2406.15406. Abstract verified: ordered locales, adjunction with ordered spaces, causal coverage and localic domain of dependence. *Access label:* abstract read.
6. **L. F. Monteiro and F. C. N. Pereira, "A Sheaf-Theoretic Model of Concurrency," LICS 1986, pp. 66–76.** URL: https://lics.siglog.org/1986/MonteiroPereira-ASheafTheoreticMode.html. Abstract read: sheaves of behavior monoids over spaces of locations built from event signatures; keeps events/independence/exclusivity. Prior sheaf concurrency, but not an eventless locale or generative-actuality formalism.
7. **S. Abramsky and A. Brandenburger, "The sheaf-theoretic structure of non-locality and contextuality," *New J. Phys.* 13 (2011) 113036.** DOI: 10.1088/1367-2630/13/11/113036; arXiv:1102.0264v7. URL: https://arxiv.org/abs/1102.0264. Abstract read: contextuality/non-locality correspond to obstructions to global sections. Our finite obstruction is structurally of this kind; the interpretation here as global actuality vs local generativity is different, and the obstruction idea is not claimed as novel.
8. **"The Topology of Causality," arXiv:2303.07148v2 (2023), submitted by N. Pinzani.** URL: https://arxiv.org/abs/2303.07148. Abstract read: presheaf of causal functions; **causal functions fail to form a sheaf under certain circumstances**; causally induced contextuality. Important neighboring warning and falsifier R2.
9. **"A Sheaf-Theoretic Characterization of Tasks in Distributed Systems," arXiv:2503.02556v2 (2025), submitted by B. H. Flores.** URL: https://arxiv.org/abs/2503.02556. Abstract read: task solvability via global sections of a task sheaf and cohomological obstructions. Prior computation/global-section link; not pointless-locale generativity.
10. **A. Hatcher, *Algebraic Topology*, Cambridge University Press, 2002, §1.3 Proposition 1.33, pp. 61–62** (lifting criterion). Official PDF: https://pi.math.cornell.edu/~hatcher/AT/AT.pdf. *Access label:* numbered paraphrase consulted at https://deicyde.github.io/hatcher-at/sources/hatcher-1-3.html; official Hatcher PDF search excerpt also seen; used only for optional §3.3 geometric variant.

**Specific novelty restraint.** In the checked sources I did not find: (a) the eventless `P_ℕ` natural-shift example with strictly growing generated subobjects on `RO(ℝ)`; (b) the 5-region finite sheaf `F,T` with local generative orbits, forced internal existential, and `F(1)=∅`; (c) the explicit spatialization falsifier R1. I make no claim beyond "not found in sources checked."

## 6. Residual risks and next probes

1. **Counter inflation.** `P_ℕ` grows subobjects by allowing more labels; this is arithmetical generativity, not self-maintenance or open-ended organization. Necessary next step: define novelty modulo natural isomorphism/representation and construct a sheaf whose generated subobjects are pairwise non-isomorphic (e.g. sheaf of finite dependency graphs/rewriting states), then test invariance under retiming, subdivision and recoding.
2. **Why not presheaves?** Pinzani et al. show causal functions can fail sheaf gluing. We need to determine whether such failures are genuine obstruction classes (non-actualizability) or require weakening the sheaf axiom. A presheaf version `(L, P)` with an explicit defect map `P(U)→∏P(U_i)` would broaden the formalism.
3. **Global actuality too strict.** A torsor/gerbe is an actual extended object with no global section. Future versions should replace "global section" by cohomology classes/torsors as actual objects, while retaining `F(1)=∅` as "no trivialization."
4. **Combining eventlessness and obstruction.** The finite obstruction lives on a spatial 3-point arena; the eventless example has global sections. Constructing an atomless-Boolean fabric with `F(1)=∅` and a cover of local generative witnesses would unify both radical moves in one model.
5. **Classical choice/representation dependence.** `RO(ℝ)` completeness and locale pointlessness use classical ZFC; Johnstone's survey notes choice dependence matters (search-indexed excerpt). The event=point identification is representation-internal: Stone-spectrum ultrafilters are not locale points (they do not preserve arbitrary joins). Do not read "no events" as a physical claim.
6. **No formalization/experiments.** The 5-region sheaf check, `P_S` sheaf axiom and `K_n` induction are elementary and should be Lean-formalizable; none were machine-checked in this timebox. Literature access limitations are labeled in §5.

## 7. One-paragraph summary

The Sectional Fabric replaces events by regions and replaces a global actual state by a sheaf of local contents. It exhibits (i) an eventless complete-Boolean arena `RO(ℝ)` supporting a nontrivial partition sheaf and an aperiodic natural shift whose generated subobjects grow without bound, and (ii) a 5-region finite sheaf in which every cover member carries an infinite generative orbit and the whole fabric internally forces existence, yet `F(1)=∅` has no global actuality. Eventhood, objecthood, time and global actuality are all derived and can fail. The framework is falsifiable by spatialization/redundancy, by genuine non-sheaf coherence, by torsor-like actuality without global sections, or by showing that its generativity is only label inflation.
