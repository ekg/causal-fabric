# W7-C — Realization Galois Geometry of CTX/CNS: a kernel-operator exactness theory, convexification rank, and declared-class obstructions to support-only/local-only unification (ALT-E remains absent)

*Wave-7 theory lane W7-C. Timeboxed. No physical, quantum-gravity, curvature, agency, selection, or novelty claim is made. ALT-E is not produced by this lane and remains absent; it must not be cited. No common sheaf cohomology, no categorical natural transformation, and no identification of the CTX and CNS latent spaces is constructed. T14's CTX/CNS independence and finite witnesses are preserved.*

**Evidence tags.** **[P]** primary text fetched/read in this pass (locator stated); **[P-A]** abstract or partial primary text only; **[W3]/[W4]/[W5]/[W6]** prior lane read in this pass, primary trail inherited; **[D]** definition, theorem, proof, or exact counterexample of this note; **[L]** exact finite verification in the W7-C lab (`experiments/computation_as_spacetime/wave7/W7_C_realization_galois/`); **[O]** unresolved. No novelty is claimed for Galois connections, kernel/interior operators, convex geometries, Carathéodory's theorem, finite convex separation/Farkas duality, the Mermin square, parity models, the Baumeler–Wolf process, the OCB process, causal witnesses, causaltopes/causal fractions, contextual fractions, or the failure-to-glue framing of indefinite causal order. The derived packaging here is the **realization adjunction/kernel operator** applied to W6-F's realization datum, the **exactness/extreme-point classification of mixed targets**, the **convexification-rank theorem**, the **two-defect convex-presheaf contrast**, two **declared-class no-go statements**, and the exact finite witness set.

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** The program separates observable behaviour/interventions, causal realization, and mathematical/geometric representation, and asks what a causal fabric must possess for coherent, extended, *sustained generative* computation. Wave-5 T14 separated two nonclassical obstruction types: **CTX** (no global section gluing a compatible family of local value/support data) and **CNS** (a process outside the convex hull of definite-order processes), proved their logical independence with four witnesses, and left a unified obstruction theory `[O]` (T14 §5, O2). Wave-6 W6-F partially packaged both as infeasibility of a finite realization datum `R=(X,V,a,C)`, `K=conv(a(X))`, `K∩C≠∅`, with a shared strict-separation theorem and a face/fiber dichotomy (zero convexification gap for face targets; positive gap possible for singleton fibers), but explicitly left open mixed targets, a common cohomology/functor, and ALT-E. W7-C asks whether the packaging can be advanced toward a genuinely common mathematical structure (not collapse by definition) with exact theorem/counterexample, or whether the absent ALT-E can be produced, or whether a precise obstruction to a declared unification/alternative class can be proved.
2. **Alternatives and assumptions held open.** Competing formulations retained: (i) W6-F's realization datum plus a new adjunction/kernel-operator structure (the selected branch); (ii) categorical/local-global defect taxonomy for convex presheaves; (iii) support/sign-shadow or proper-reduction-local invariants (explicitly obstructed here); (iv) ALT-E (not produced). Scope of the exact theorems: finite `X`; finite-dimensional real `V`; compact/closed convex targets (polyhedral for the mixed-target examples); finite covers/sites for the presheaf contrast; finite-dimensional two-lab process matrices for the CNS witness. No primitive global clock, foliation, metric, dimension, lattice, observer frame, physical substrate, or quantum-gravity claim is assumed. The quantum process-matrix witness is an operational finite-dimensional model, not a spacetime or gravity theory.
3. **What counts as conceptual advance, boundary, or failure.** Advance (partial only): a genuine common object-level mathematical structure—the **realization adjunction** `φ ⊣ ψ` and kernel operator `int=φψ`, with fixed-point lattice and an exactness defect—that strictly refines W6-F's binary intersection test and yields new exact classifications (mixed targets; convexification rank; lattice counterexamples); plus a two-defect categorical contrast (non-surjectivity of `ΔΓ` vs non-saturation of the definite-order subpresheaf) that preserves T14 independence. Boundary: two precise no-go theorems in declared classes (sign-support-factorable invariants cannot be complete for feasibility in the W6-F realization-datum encoding of the Boolean/support probabilistic lift; proper-reduction-factorable invariants cannot decide causal nonseparability in the declared two-lab finite-dimensional process class), with an explicit statement that a transfer bridge to full process-matrix CNS is not supplied, and the exact statement that ALT-E is absent and no common cohomology/functor is obtained. Failure would be: claiming the adjunction is a common cohomology or natural transformation; defining the "unification" so abstractly that it merely renames `K∩C≠∅`; identifying CTX with CNS or their latent spaces; treating finite lab checks as all-parameter theorems; claiming ALT-E or any physical/quantum-gravity conclusion.
4. **Avoiding proxy progress.** No theorem count, test count, or numerical certificate is treated as progress. The load-bearing content is: (a) the adjunction/kernel-operator structure and its non-tautological consequences (fixed points = vertex-induced subpolytopes; exactness criterion via extreme points; exactness not preserved by intersection; non-distributive lattice); (b) the rank theorem `τ=1 ⇔ Dirac`, `τ ≤ c(K) ≤ dim K+1` with sharp attainment of every value; (c) the exact mechanism distinction CTX = `ΔΓ` non-surjectivity vs CNS = non-saturation; (d) the two declared-class no-go statements; (e) preservation of T14 independence. The lab is a verification instrument, not the result.
5. **Unresolved / redirection.** No common cohomology, no natural transformation between CTX and CNS categories, no identification of latent spaces; T14 O2 is not closed. ALT-E remains absent. Mixed targets are *characterized* by the kernel-exactness criterion, not enumerated combinatorially; infinite-dimensional/C*-algebraic and non-polytopal convex process spaces are outside the proved statements; the process-matrix witness is a finite-dimensional quantum operational model with the OCB causal-inequality bound cited from the primary source; the two no-go results restrict only the declared support-only and proper-reduction-local classes, not all conceivable common structures. No generativity/geometry objective of W7-A/B/D/E/F is redirected.

## 1. Summary of the lane and what is (and is not) new

W6-F packaged CTX (at its Boolean/support probabilistic lift) and CNS as infeasibility of `K∩C≠∅` inside a finite realization datum `R=(X,V,a,C)`. A persistent criticism is that `K∩C≠∅` is broad enough to encode arbitrary predicates; the *load-bearing* parts of W6-F were the exact separation duality and the face/fiber dichotomy. This lane advances the packaging in three ways and proves two obstructions.

**Positive structure (the realization adjunction).** For a finite realization datum, define `φ(A)=conv(a(A))` and `ψ(C)=a^{-1}(C)`. Then `φ ⊣ ψ` is a Galois connection; hence `int_R(C):=φψ(C)=conv{a_x : a_x∈C}` is a kernel (interior) operator on convex subsets of `V`. Its fixed points are exactly the **vertex-induced subpolytopes** `conv(a(A))` (`A⊆X`); they form a complete lattice with joins `conv(C_1∪C_2)` and meets `int(C_1∩C_2)`, which need not equal set intersection. The **exactness defect** `D_R(C):=(K∩C)\int_R(C)` is the convexification gap: `D_R(C)=∅` iff `K∩C` is a fixed point iff every extreme point of `K∩C` lies in `a(X)`. Face targets (products of faces of an ambient product of simplices) are always exact (recovering W6-F Theorem 2); singleton/fibre targets need not be. The **convexification rank** `τ_R(C)` (minimal number of atoms in a feasible convex combination) is a common integer grading: `τ=1` iff `C` contains an atom (in particular for feasible face targets), `τ=∞` iff `K∩C=∅`, and `2≤τ≤c(K)≤dim K+1` when `C` is feasible with no atom; every value `1..dim K+1` is attained on a standard simplex. The rank strictly separates *exact-ness* from *Dirac-ness*: exact feasible targets have `τ=1`, but `τ=1` does not imply exactness (`C=[1/2,1]` on `X={0,1}`).

**Categorical contrast (two local-global defects).** For finite convex-presheaf data, stochastic CTX is exactly **non-surjectivity** of the comparison map `Δ(ΓF)→Γ(ΔF)` (a compatible family of local distributions with no global distribution over compatible deterministic sections; parity is the exact witness with empty source and nonempty target). By contrast, CNS is **non-saturation** of the subpresheaf `Comb⊂𝒫`: there are processes `W∈Comb(V)` and `W'∉Comb(V)` with identical proper-lab reductions. The exact witness is the OCB process versus its computational-basis pinch: both reduce to `I^{A1A2}` on A and `I^{B1B2}` on B, yet the pinch is a one-way (`A≼B`) process with game value `(4+√2)/8≤3/4` while the OCB process has game value `(2+√2)/4>3/4` and is causally nonseparable. Thus the two defects are different mechanisms, not one predicate renamed; T14 independence is preserved.

**Two declared-class no-gos (restricted scope).** (a) In the **W6-F realization-datum encoding of the Boolean/support probabilistic lift**, any invariant factoring through the **oriented support shadow** (signs/zero pattern, no real magnitudes) cannot be complete for feasibility: `w=1/2` and `w=3/2` on `X={0,1}`, `a=(0,1)` have the same sign shadow but opposite feasibility. This is a feasibility statement about finite realization data in that lift, **not** a no-go for full process-matrix CNS; a transfer bridge from process matrices to realization-datum feasibility instances is not supplied. (b) In the **declared two-lab finite-dimensional process class**, any invariant factoring through the **proper-lab reduction map** cannot decide causal nonseparability: `W_OCB` and `W_pinch` have identical local reductions and opposite causal status. Consequently a complete common obstruction theory within these declared classes must use real magnitudes and global process data; a theory covering full process-matrix CNS would additionally require an explicit transfer bridge, which is absent. These are precise boundary results for two natural restricted classes, not theorems against all possible common structures.

**What is not claimed.** No common homology/cohomology, no natural transformation between the CTX and CNS categories, no latent-space identification, no closure of T14 O2, no ALT-E, no physical/quantum-gravity claim. The adjunction/kernel-operator structure lives on the W6-F realization datum and applies to any datum; it is a common *exactness theory* connecting the face and fibre regimes, not an identification of contextuality with causal nonseparability. Explicitly: the sense in which it is "common" is object-level (both modes are instances of one kernel operator's exactness defect, and the exactness predicate is proved to separate them); it is not common at the level of the application domains' categories or latent spaces, and it leaves both the cohomological/categorical unification and ALT-E absent.

## 2. Definitions

### 2.1 Realization datum and kernel operator

**D1 (finite realization datum; W6-F D1).** `R=(X,V,a,C)`, `X` finite nonempty, `V` finite-dimensional real vector space, `a:X→V` (write `a_x:=a(x)`), `C⊆V` nonempty closed convex. Let
`K:=K(R):=conv{a_x : x∈X}` and `ā:Δ(X)→V`, `ā(p):=∑_x p_x a_x`. `R` is **feasible** iff `K∩C≠∅`; `R` is **Dirac-realizable** iff `a(X)∩C≠∅`.

**D2 (face and fiber targets; recalled).** `C` is a **face target** if `C=∏_U Δ(S_U)` is a product of faces of the ambient product of simplices `V=∏_U R^{Y_U}` with `a_x=(δ_{r_U(x)})_U` (W6-F D2), or more generally a face of any convex set `W⊇K`. `C` is a **fiber target** if `C={w}` is a singleton.

**D3 (realization adjunction).** Define
`φ_R:2^X→Conv(V)`, `A↦conv{a_x : x∈A}`, and
`ψ_R:Conv(V)→2^X`, `C↦a^{-1}(C):={x∈X : a_x∈C}`,
where `Conv(V)` is the complete lattice of convex subsets of `V` ordered by inclusion (with joins `conv(U_i∪U_j)` and meets intersection; empty convex set allowed).

**D4 (kernel operator and exactness defect).** Define `int_R:=φ_R∘ψ_R`, so
`int_R(C)=conv{a_x : a_x∈C} = conv(a(X)∩C)`.
Define the **convexification gap** `D_R(C):=(K∩C)\setminus int_R(C)`. Call `C` (or the datum at `C`) **`int`-exact / zero-gap** iff `int_R(C)=K∩C`. Note always `int_R(C)⊆K∩C`.

**D5 (convexification rank).** For feasible `C`, define
`τ_R(C):=min{|supp p| : p∈Δ(X), ā(p)∈C}`, and `τ_R(C):=∞` if `K∩C=∅`. For `z∈K`, `τ_K(z):=min{|supp p| : ā(p)=z}` is the Carathéodory rank of `z` in `K`, and `c(K):=max_{z∈K} τ_K(z)` is the Carathéodory number of the polytope `K` relative to its generating set `a(X)`. Then `τ_R(C)=min_{z∈K∩C} τ_K(z)` for feasible `C`.

### 2.2 Finite convex-presheaf data for the two-defect contrast

**D6 (context/value presheaf).** A finite context cover `𝓤` with local outcome sets `F(U)` and restriction maps `res_{U,V}:F(U)→F(V)` for overlaps `V⊆U`. Define `Γ(F):={ (s_U)∈∏_{U∈𝓤}F(U) : res(s_U)=res(s_V) on every overlap }` (compatible deterministic sections), `Δ(S)` the finite-support probability distributions on a set `S`, and `Γ(ΔF)` the compatible families of local distributions. The canonical **comparison map**
`c_F:Δ(Γ(F))→Γ(ΔF)`, `c_F(μ)_U := ∑_{s∈Γ(F)} μ(s)\,δ_{s|_U}`
pushes a distribution on compatible deterministic sections to its local marginals.

**D7 (process presheaf and saturation).** A finite site with a top object `V_0` (a declared set of laboratories) with restriction maps (reductions) on a presheaf `𝒫` of process spaces and a subpresheaf `Comb⊆𝒫` of definite-order processes. For a cover of `V_0` by proper subsets (e.g. the two single-lab subsets of a two-lab scenario), let `R:𝒫(V_0)→∏_{proper}𝒫` be the reduction map. Say `Comb` is **saturated** if `Comb(V_0)` is a union of fibers of `R`: whenever `W∈Comb(V_0)` and `W'∈𝒫(V_0)` have the same proper reductions, then `W'∈Comb(V_0)`.

## 3. Theorem 1 — Realization adjunction and fixed-point lattice

**Theorem 1 (adjunction, kernel operator, fixed-point lattice). [D]**
Let `R=(X,V,a,C)` be a finite realization datum.

1. `φ_R ⊣ ψ_R`: for every `A⊆X` and convex `C⊆V`, `conv(a(A))⊆C ⇔ A⊆a^{-1}(C)`.
2. `int_R=φ_Rψ_R` is a kernel operator on `Conv(V)`: idempotent, monotone, and contractive (`int_R(C)⊆C`).
3. The fixed points of `int_R` are exactly the **vertex-induced subpolytopes** `{conv(a(A)) : A⊆X}` (including `∅`). They form a complete lattice under inclusion, isomorphic to the closed-set lattice of the closure operator `cl_R:=ψ_Rφ_R:2^X→2^X`, `cl_R(A)=a^{-1}(conv(a(A)))`. In `Conv(V)`:
   - arbitrary joins are ambient convex joins: `⋁_i C_i = conv(⋃_i C_i)` (for fixed points);
   - finite meets are `C_1∧C_2 = int_R(C_1∩C_2)`, which need not equal `C_1∩C_2`.
4. The fixed-point lattice need not be distributive, and fixed points need not be faces of `K`.

*Proof.*
(1) If `conv(a(A))⊆C`, then `a(A)⊆C`, so `A⊆a^{-1}(C)`. Conversely if `A⊆a^{-1}(C)` then `a(A)⊆C`; `C` convex gives `conv(a(A))⊆C`.
(2) `int_R(C)⊆C`: all `a_x∈C` and `C` convex. Monotone: `C⊆C' ⇒ a^{-1}(C)⊆a^{-1}(C') ⇒ int(C)⊆int(C')`. Idempotent: put `A=a^{-1}(C)` and `D=conv(a(A))`. Then `D⊆C`, so `a^{-1}(D)⊆a^{-1}(C)=A`; and `a(A)⊆D` gives `A⊆a^{-1}(D)`. Hence `a^{-1}(D)=A` and `int(D)=conv(a(A))=D`. The equality `int=φψ` being a Galois kernel operator is the standard triangular identity `φψφ=φ`.
(3) If `C=int(C)` then `C=φ(A)` with `A=ψ(C)`. Conversely `φ(A)` is fixed because `φψφ=φ`. Fixed points are therefore exactly the image of `φ`. They are closed under arbitrary joins: if `C_i=φ(A_i)`, then `conv(⋃_i C_i)=conv(a(⋃_i A_i))` is again in the image. Properly, the meet of two fixed points is `int(C_1∩C_2)` (the greatest fixed point contained in both), and the resulting lattice is complete; this is the standard fixed-point lattice of a kernel operator, equivalently the closed-set lattice of the closure operator `ψφ` under the Galois bijection `φ↔ψ` on fixed points.
(4) Concrete counterexamples are given in §3.1–§3.2 below: the square diagonals give fixed points `C_1,C_2` with `C_1∩C_2={centre}` not fixed (`int(C_1∩C_2)=∅`), and `C_1` is a fixed point that is not a face of `K` (the centre lies in the interior of `K`); the collinear three-atom example gives a non-distributive fixed-point lattice. ∎

**Corollary 1.1 (Galois-closure interpretation). [D]** The operator `cl_R(A)=a^{-1}(conv(a(A)))` is a closure operator on `X` (extensive, monotone, idempotent); its closed sets `{A : cl_R(A)=A}` satisfy that if `a_x` is in the convex hull of other selected atoms, then `x` is added by `cl_R`. This is an anti-exchange (convex-geometry) closure when `a` is injective on extreme atoms; standard lattice facts apply, no novelty claimed.

### 3.1 Exact counterexample: square diagonals (meet is not intersection; fixed point is not a face)

Let `X` be the four corners of the unit square `(0,0),(1,0),(1,1),(0,1)` in `V=R²`, `a` the identity, `K` the square, and
`C_1=conv{(0,0),(1,1)}` (main diagonal), `C_2=conv{(1,0),(0,1)}` (anti-diagonal).
Then:

- `int_R(C_1)=conv(a(X)∩C_1)=conv{(0,0),(1,1)}=C_1` and `int_R(C_2)=C_2`: both diagonals are fixed points (zero gap for these targets).
- `C_1∩C_2={(1/2,1/2)}` (the centre), while `int_R(C_1∩C_2)=conv(∅)=∅` (no atom is the centre). So the lattice meet `C_1∧C_2=∅` is strictly smaller than the ambient intersection; equivalently `D_R(C_1∩C_2)={(1/2,1/2)}` is a positive gap and `τ_R({(1/2,1/2)})=2`.
- `C_1` is **not** a face of `K`: the centre `(1/2,1/2)` lies in the relative interior of `C_1` and in the interior of `K`, while a proper face of a full-dimensional polytope contains no interior point of `K`. Hence "fixed point of `int_R`" strictly generalizes "face of `K`". (Face targets of W6-F D2 are faces of the *ambient* simplex product, not faces of `K`; this example separates the two notions.)
- The join of `C_1,C_2` in the fixed-point lattice is `conv(C_1∪C_2)=K`, a fixed point.

Lab verification: `results.json -> square_kernel` (`fixed_point_count=16`, `all_16_subsets_fixed=true`, `C1_exact=true`, `C2_exact=true`, `intersection_gap_nonempty=true`, `int_of_intersection=[]`, `C1_is_face_of_K=false`, `tau_center=2`).

### 3.2 Exact counterexample: collinear three atoms (non-distributive fixed-point lattice)

Let `X={0,1/2,1}⊂R`, `a` the identity. The closed sets of `cl_R(A)=a^{-1}(conv(a(A)))` are
`∅, {0}, {1/2}, {1}, {0,1/2}, {1/2,1}, {0,1/2,1}` (7 elements); `{0,1}` is not closed because `1/2∈conv{0,1}`. In the fixed-point lattice (identified with closed subsets), with `a_0={0}`, `b_0={1/2}`, `c_0={1}`:
`b_0∧(a_0∨c_0) = {1/2}` whereas `(b_0∧a_0)∨(b_0∧c_0) = ∅`. Hence the lattice is complete but not distributive. (The closure is the usual 1-D convexity closure; the point is the exact witness, not novelty of convex geometries.)

Lab verification: `results.json -> collinear_kernel` (`closed_subset_count=7`, `nondistributivity_witness.equal=false`, left `["1/2"]`, right `[]`).

## 4. Theorem 2 — Exactness criterion and mixed-target classification

**Theorem 2 (exactness). [D]**
Let `R=(X,V,a,C)` be a finite realization datum with `C` nonempty closed convex (`K∩C` is compact). The following are equivalent:

1. `K∩C = int_R(C)` (zero convexification gap; `R` is `int`-exact at `C`);
2. `K∩C` is a fixed point of `int_R` (a vertex-induced subpolytope of `K`);
3. `K∩C = conv{a_x : a_x∈C}`;
4. every extreme point of `K∩C` belongs to `a(X)`.

Moreover:
5. If `C` is a face of a convex set `W⊇K` (in particular any product of faces of an ambient product of simplices as in W6-F D2), then (1)–(4) hold. Hence face-mode targets have zero convexification gap and recover W6-F Theorem 2.
6. Exactness is not preserved by intersection: the two exact diagonal targets of §3.1 have inexact intersection `{centre}` with `int_R=∅`.
7. `D_R(C)≠∅` iff `K∩C` has an extreme point outside `a(X)`. In particular, if `C` is feasible and not `int`-exact, then `K∩C` has an extreme point outside `a(X)`. (Note that inexactness does **not** force `τ_R(C)≥2`: the mixed target `C=[1/2,1]` on `X={0,1}` is inexact with `τ=1`, because it contains the atom `1` yet `K∩C` contains the non-atom `1/2`.)

*Proof.*
`(1)⇔(2)`: if `K∩C=int_R(C)`, the right side is always a fixed point (Theorem 1(3)). Conversely if `K∩C` is fixed, `K∩C=conv(a(X)∩(K∩C))=conv(a(X)∩C)=int_R(C)` since `a(X)⊆K`.
`(2)⇔(3)`: `int_R(C)=conv(a(X)∩C)=conv{a_x:a_x∈C}`.
`(3)⇔(4)`: if `K∩C=conv(S)` with `S=a(X)∩C` finite, the extreme points of the polytope `conv(S)` are a subset of `S⊆a(X)`. Conversely, if every extreme point of the compact convex `K∩C` lies in `a(X)∩C`, then `ext(K∩C)` is finite; by Krein–Milman, `K∩C` is the closed convex hull of `ext(K∩C)`, and the convex hull of a finite set is already compact/closed, so `K∩C=conv(ext(K∩C))⊆conv(a(X)∩C)⊆K∩C`, giving equality.
(5) Let `z∈K∩C`, `z=∑_x p_x a_x` with `p∈Δ(X)`. Since `a_x∈K⊆W`, `C` is a face of `W`, and `z∈C`, the face property forces `a_x∈C` whenever `p_x>0`. Hence `z∈conv(a(X)∩C)=int_R(C)`; the reverse inclusion is automatic.
(6) §3.1. (7) is the contrapositive of `(1)⇔(4)` since `K∩C=int_R(C)` holds iff every extreme point is an atom: if `D_R(C)≠∅`, not every extreme point of `K∩C` can lie in `a(X)` (otherwise (4)⇒(3)⇒(1)). ∎

**Remark (mixed targets; W6-F open item).** W6-F asked for a classification of convexification gaps for targets that are neither products of faces nor singletons. Theorem 2 gives an exact *intrinsic characterization* (not a finite closed-form enumeration): a finite polyhedral convex target `C` has zero gap iff cutting `K` by `C` creates no new extreme points (every extreme point of `K∩C` is already an atom). In particular zero-gap targets include all vertex-induced subpolytopes of `K` (not just faces), and positive gaps arise exactly when a boundary of `C` cuts through a face of `K` creating a new extreme point. This settles the "mixed targets" question at the level of a complete criterion and exact counterexamples, while leaving a combinatorial classification of all such targets open `[O]`.

### 4.1 Exact mixed/fibre target table for `X={0,1}`, `a=(0,1)`

Here `K=[0,1]`; `int_R(C)=conv(a(X)∩C)`.

| Target `C` | `K∩C` | atoms in `C` | `int_R(C)` | gap? | `τ_R(C)` | strict separator? |
|---|---|---|---|---|---:|---|
| `{0}` | `{0}` | `{0}` | `{0}` | no | 1 | no |
| `{1}` | `{1}` | `{1}` | `{1}` | no | 1 | no |
| `{1/2}` | `{1/2}` | `∅` | `∅` | yes (`{1/2}`) | 2 | no |
| `{3/2}` | `∅` | `∅` | `∅` | no (infeasible) | `∞` | yes (`ℓ=id`) |
| `[1/2,1]` | `[1/2,1]` | `{1}` | `{1}` | yes (`[1/2,1)`) | 1 | n/a (feasible) |
| `[1/3,2/3]` | `[1/3,2/3]` | `∅` | `∅` | yes (`[1/3,2/3]`) | 2 | n/a (feasible) |

The row `[1/2,1]` shows `τ=1` does not imply exactness: there is an atom in `C` (so a Dirac witness exists), yet `K∩C` contains the non-atom point `1/2` outside `int_R(C)`. The row `{1/2}` is W6-F's positive-gap example; `[1/3,2/3]` is a mixed convex target with no atom in `C` and `τ=2`. For `{1/2}`, no strict separator `ℓ=αx` exists: if `α>0` then `max_X ℓ=α>α/2`; if `α<0` then `max_X ℓ=0>α/2`; `α=0` gives `0<0` false. For `{3/2}`, `ℓ(x)=x` gives `max_X ℓ=1<3/2`.

Lab verification: `results.json -> toy_targets`.

## 5. Theorem 3 — Convexification rank: a common integer grading between face and fiber

**Theorem 3 (rank). [D]**
Let `R=(X,V,a,C)` be a finite realization datum and `τ_R` as in D5.

1. `τ_R(C)=1 ⇔ a(X)∩C≠∅`.
2. `τ_R(C)=∞ ⇔ K∩C=∅`.
3. If `K∩C≠∅`, then `2≤τ_R(C)≤c(K)≤dim K+1` whenever `a(X)∩C=∅`; in general `1≤τ_R(C)≤c(K)≤dim K+1`.
4. `τ_R(C)=min_{z∈K∩C} τ_K(z)`; for a singleton `C={w}`, `τ_R({w})` is the Carathéodory rank of `w` in `K`.
5. For every `d≥1` and every `k∈{1,…,d+1}` there exist exact rational data with `dim K=d` and `τ_R({w})=k`: take the standard `d`-simplex `X={0,e_1,…,e_d}` in `R^d` and `w_k=(1/k)(0+e_1+⋯+e_{k-1})` (`k=1` gives `w_1=0`); its barycentric coordinates are `1/k` on exactly `k` vertices and `0` elsewhere, and they are unique.
6. If `C` is a face target (W6-F D2) and feasible, then `τ_R(C)=1` (Theorem 2(5) gives `a(X)∩C≠∅`).
7. `τ_R` is monotone: `C⊆C' ⇒ τ_R(C')≤τ_R(C)`.

*Proof.* (1) `|supp p|=1` means `p=δ_x` and `ā(p)=a_x∈C`. (2) If `p` is feasible, `ā(p)∈K∩C`; conversely if `z∈K∩C`, `z=∑_{x∈X}p_x a_x` with `p∈Δ(X)` (since `K=conv(a(X))`), so `τ_R(C)≤|supp p|<∞`. (3) If `a(X)∩C=∅`, `τ≥2`; Carathéodory in the affine span of `K` (`dim K=d`) expresses any `z∈K` as a convex combination of at most `d+1` points of `a(X)`, so `τ_R(C)≤max_{z∈K}τ_K(z)=c(K)≤d+1` (and `c(K)≤d+1` by the same theorem). (4) is immediate from definitions. (5) The vertices of the standard simplex are affinely independent, so barycentric coordinates are unique; `w_k` has exactly `k` nonzero coordinates, hence any convex representation uses at least those `k` vertices, and the displayed representation uses exactly `k`. (6) Theorem 2(5) implies `int(C)≠∅`, i.e. some atom `a_x∈C`, so `τ=1`. (7) `K∩C⊆K∩C'` gives `min_{K∩C}τ_K ≥ min_{K∩C'}τ_K` (with `∞` as top). ∎

**Interpretation.** `τ_R` is a common integer-valued "convexification complexity" interpolating the two W6-F modes: feasible face targets lie in the `τ=1` stratum (but `τ=1` also contains inexact targets such as `[1/2,1]`); singleton/fibre targets can require any support `1…dim K+1`; `τ` is the minimal number of definite realizers needed to meet `C`. W6-F's zero-gap face case is `τ=1` **plus** exactness. The bound is sharp already on a simplex; the lab verifies `d=1,2,3` and all `k` (`results.json -> simplex_rank`).

## 6. Theorem 4 — Two local-global defects for convex-presheaf data (CTX vs CNS mechanisms)

**Theorem 4 (defect mechanisms). [D]**
Let `F` and `𝒫⊇Comb` be as in D6–D7.

1. **CTX as `ΔΓ` non-surjectivity.** Let `c_F:Δ(ΓF)→Γ(ΔF)` be the canonical comparison map. If `c_F` is not surjective, there exists a compatible family of local distributions that is not a mixture of compatible deterministic sections (a "stochastic contextuality" obstruction). If `ΓF=∅` while `Γ(ΔF)≠∅`, `c_F` is not surjective (its domain is empty and codomain nonempty).
2. **Parity witness.** For the parity triangle (`X={0,1}^3`, contexts `XY:x=y`, `YZ:y=z`, `XZ:x≠z`, allowed local supports of size 2): `ΓF=∅` and `Γ(ΔF)≠∅` (the three uniform local distributions have `(1/2,1/2)` marginals on every shared variable), so `c_F` is not surjective. The deterministic cover certificate has 6 forbidden local events covering all 8 valuations; `ℓ_PAR=Pr(x=y)+Pr(y=z)+Pr(x≠z)` has `max_X=2` vs face value 3 (gap 1); `ℓ_cover` has `max_X=-1` vs 0 (gap 1).
3. **CNS as non-saturation.** Let `Comb⊂𝒫` be the definite-order subpresheaf and `R` the proper-lab reduction map. `Comb` is saturated iff `W∈Comb(V_0)` and `R(W)=R(W')` imply `W'∈Comb(V_0)`. If `Comb` is not saturated, there is a process globally outside `Comb` whose proper reductions are those of a definite-order process; this is exactly the "local data have a separable explanation but the global process does not" pattern.
4. **OCB/pinch witness.** In the finite-dimensional two-lab quantum process class, let
   `W_OCB=(1/4)[I +(1/√2)(Z^{A2}Z^{B1}+Z^{A1}X^{B1}Z^{B2})]` and `W_pinch` its computational-basis pinching `(1/4)[I +(1/√2)Z^{A2}Z^{B1}]`. Then:
   - both are valid process matrices (OCB allowed Hilbert–Schmidt terms; exact PSD certificates);
   - `W_pinch` lies in the one-way `A≼B` cone (terms `identity` and `A≼B:A2B1` only);
   - under the OCB/GYNI protocol (one fixed local instrument per party), `p_succ(W_OCB)=(2+√2)/4>3/4` and `p_succ(W_pinch)=(4+√2)/8≤3/4`; since every causally separable process satisfies the causal inequality `≤3/4` (OCB Eq. (2), Appendix §.1; R1 §1.4), `W_OCB` is causally nonseparable while `W_pinch` is causally ordered;
   - their partial traces over the other laboratory coincide: `Tr_{B1B2}W_OCB=Tr_{B1B2}W_pinch=I^{A1A2}` and `Tr_{A1A2}W_OCB=Tr_{A1A2}W_pinch=I^{B1B2}` (so their proper-lab reductions coincide under any common normalization).
   Hence `Comb` is not saturated.
5. **Mechanisms are distinct.** CTX is a failure of *existence of a preimage* (`c_F` not onto); CNS is a failure of *membership determined by local data* (`Comb` not saturated). Neither is a special case of the other by definition; T14's four independence witnesses (`CTX∧¬CNS`, `CNS∧¬CTX`, neither, both) remain valid (§7).

*Proof.*
(1) `c_F(μ)` has `U`-marginal `∑_s μ(s)δ_{s|_U}`; surjectivity is exactly the statement that every compatible family of local distributions is such a mixture. Empty domain/nonempty codomain gives non-surjectivity.
(2) Direct exact enumeration; see lab and W6-F §7.1. Marginals: on each shared variable the uniform local distributions from the two contexts containing it both give `(1/2,1/2)`; so compatible. `ΓF=∅` because no global assignment satisfies all three parity constraints; the 6 forbidden events are the 2 forbidden pairs per context, and `ℓ_PAR`/`ℓ_cover` values are computed in the lab.
(3) Immediate from D7.
(4) The OCB process is valid (`≥0`, allowed terms, trace 4); `T_1^2=T_2^2=I`, `T_1T_2+T_2T_1=0`, `U=(T_1+T_2)/√2`, `P_+=(I+U)/2` is a projection of trace 8, and `W_OCB=P_+/2≥0` (exact PSD certificate; R1 §1.4). `W_pinch` has only `Z`-type Pauli terms (diagonal), terms `identity` and `A_preceq_B:A2B1`, exact eigenvalues `(1/4)(1±1/√2)>0`. The 32 protocol probabilities are normalized; exact evaluation gives the two `p_succ` values (matching R1 `(2+√2)/4` and `(4+√2)/8`). The reductions follow by tracing out two qubits: only the identity Pauli term survives, giving `Tr_{B1B2}(\tfrac14 I^{A1A2B1B2})=\tfrac14\cdot 4 I^{A1A2}=I^{A1A2}`; both processes have the same identity coefficient `1/4`, so the reductions coincide exactly. Nonseparability of `W_OCB` uses the primary OCB bound `≤3/4` for causally separable processes.
(5) From (1)–(4). ∎

**Remark (scope of the OCB claim).** The lab verifies exact algebra and protocol values; the universal causal inequality bound `≤3/4` for all causally separable processes is cited from OCB (arXiv:1105.4464v3, Eq. (2), Appendix §.1) and was verified at protocol level in W4 R1. This is an operational finite-dimensional quantum process-matrix statement, not a physical or quantum-gravity claim. The diagonal classical subclass is covered separately by W6-F's `E_det1` witness (not recomputed here).

## 7. Theorem 5 — Declared-class obstructions to support-only and local-only unification (W6-F realization-datum/Boolean-support lift and declared two-lab process class)

The following are precise no-go statements for two natural restricted classes of "common obstruction invariant"; they do not rule out all possible common structures. The first is a feasibility statement in the W6-F realization-datum encoding of the Boolean/support probabilistic lift, not a full process-matrix CNS theorem; no transfer bridge to full process-matrix CNS is supplied.

**D8 (oriented support shadow and factorability).** For rational data in a fixed coordinate basis `V=R^n` with either a singleton target `C={w}` or a coordinate-support target, the **oriented support shadow** `σ(R)` consists of `|X|`, `n`, the sign vectors `(sgn(a_x))_{x∈X}∈{-1,0,1}^{n×|X|}`, and (for singletons) `sgn(w)` (or the combinatorial support description of `C` in the support case). An invariant `J` is **sign-support-factorable** if `J(R)` depends only on `σ(R)`.

**D9 (proper-reduction factorability).** In the declared two-lab finite-dimensional process class with reduction map `R:W↦(W|_A,W|_B)`, an invariant `J` is **proper-reduction-factorable** if `J(W)=F(R(W))` for some function `F`.

**Theorem 5 (two declared-class no-gos). [D]**
1. **No sign-support-factorable complete invariant for feasibility in the W6-F realization-datum encoding of the Boolean/support probabilistic lift.** Let `R_{1/2}` be `(X={0,1}, V=R, a=(0,1), C={1/2})` and `R_{3/2}` the same with `C={3/2}`. Both have the same oriented support shadow (atoms signs `(0,+)`; target sign `+`). Yet `R_{1/2}` is feasible: `ā((1/2,1/2))=1/2`; and `R_{3/2}` is infeasible: `K=[0,1]` and the strict separator `ℓ(x)=x` satisfies `max_X ℓ(a_x)=1<3/2`. Hence any sign-support-factorable `J` satisfies `J(R_{1/2})=J(R_{3/2})`; no such `J` can separate realizable from nonrealizable realization data (exactly one of `R_{1/2}`, `R_{3/2}` is feasible), so none is a complete invariant for feasibility in this W6-F realization-datum/Boolean-support-lift encoding. **Scope qualification:** this is not a statement about all process-matrix CNS witnesses; transferring it to full process-matrix CNS requires an explicit bridge from process matrices to realization-datum feasibility instances, and no such bridge is constructed or supplied here.
2. **No proper-reduction-factorable decider of causal nonseparability in the declared two-lab finite-dimensional process class.** In that declared process class, `R(W_OCB)=R(W_pinch)` (both single-lab reductions are `I^{A1A2}` and `I^{B1B2}`), while `W_pinch` is causally ordered (`A≼B`) and `W_OCB` is causally nonseparable (OCB causal inequality value `(2+√2)/4>3/4`; every causally separable process has value `≤3/4`). Hence any proper-reduction-factorable `J` has `J(W_OCB)=J(W_pinch)` and cannot decide causal nonseparability in this class. **Scope qualification:** this is a class statement about proper-lab reductions in the declared finite-dimensional two-lab process class, not a theorem about all process-matrix CNS encodings; relating it to the W6-F realization-datum feasibility encoding likewise requires a bridge that is not supplied.

*Proof.* Immediate from the definitions and the exact witnesses; (1) also follows from W6-F Corollary 3.1 (magnitude-sensitivity), here elevated to a class statement about feasibility in the W6-F realization-datum/Boolean-support lift; (2) from Theorem 4(4) and the OCB bound. ∎

**Consequence (within the declared classes).** Within the W6-F realization-datum/Boolean-support feasibility encoding, any complete common obstruction theory (if one exists) must (i) use real magnitudes, not only combinatorial support/sign/incidence data; within the declared two-lab process class it must (ii) be global in the sense of not factoring through proper-lab reductions. Conversely, CTX at its stochastic layer is determined by the local support/marginal data (`c_F` non-surjectivity), while CNS is not even determined by the full proper-lab reductions; this is a sharp structural asymmetry, not a collapse. These obstructions do not forbid a magnitude-sensitive global common structure; they locate exactly which naive unification strategies fail. **Transfer bridge:** no bridge from full process-matrix CNS to the W6-F realization-datum/Boolean-support feasibility encoding (or conversely) is constructed in this lane; without such a bridge, statements about full process-matrix CNS remain outside Theorem 5.

## 8. T14 independence preserved, with exact finite witnesses

T14 Theorem 3's four independence witnesses remain valid and are not affected by Theorems 1–5. We record them with their verification status in the Wave-6/Wave-7 labs.

| Witness | CTX | CNS | Construction / exact content | Verified |
|---|---|---|---|---|
| Single-lab Mermin scenario + trivial one-lab process | yes | no | Mermin square six contexts on two qubits with one laboratory; `Γ(F)=∅`; the only one-lab comb is the process itself, so no inter-lab order decomposition obstruction | Mermin sections `0/512` (W7-C lab); one-lab CNS argument T14/W4 |
| OCB process, single context per party | no | yes | one fixed local instrument per party → value presheaf has a single local section = global section, so `CTX` false; `W_OCB` violates the causal inequality (`p_succ=(2+√2)/4>3/4`) | W7-C lab exact `p_succ`, `W_OCB>3/4`; OCB bound cited |
| Diagonal definite-order process | no | no | diagonal comb: global value section exists; one-term definite-order decomposition | T14 Cor 1.1; W6-F D2/D3 |
| Tensor product of Mermin and OCB scenarios on disjoint subsystems | yes | yes | obstructions preserved under restriction to tensor factors | T14 Theorem 3(4) (block witness) |

In addition, W6-F's finite face-mode witnesses are independently recomputed in the W7-C lab:
- parity triangle: 0/8 global sections, 6 forbidden events cover all, `ℓ_PAR` max 2 vs face 3 (gap 1), `ℓ_cover` max −1 vs 0 (gap 1);
- Mermin square: 0/512 global sections, 24 forbidden events cover all, `ℓ_M` values `{-4,0,4}`, max 4 vs face 6 (gap 2);
- Baumeler–Wolf `E_det1` (not recomputed in this lab; W6-F lab hash `52d26c25…`): 488 deduplicated total-order deterministic environments, `L(E_det1)=1`, `max_X L=5/8`, gap `3/8`, general predefined-order bound `3/4` cited from the primary source.

The new exact witnesses of this lane (§3.1 square diagonals, §3.2 collinear lattice, §4.1 mixed targets, §5 simplex rank, §6 OCB/pinch non-saturation, §7 support shadow) also preserve the T14 distinction: the adjunction/kernel operator is defined on both modes but does not identify them, and the two-defect/no-go results explain why the modes have different local-global mechanisms.

## 9. What is not unified, limits, and status of T14 O2 / ALT-E

**What is advanced.** An object-level common mathematical structure—the realization adjunction `φ⊣ψ` and kernel operator `int=φψ` with its fixed-point lattice and exactness defect—plus a rank grading and a categorical two-defect contrast. These have exact consequences not implied by the bare predicate `K∩C≠∅`: the fixed-point characterization of zero gap, the extreme-point criterion, the failure of intersection closure, non-distributivity, the sharp rank `1..dim K+1`, and the non-saturation witness with identical proper reductions.

**What is not unified / not claimed.**
- **No common cohomology or homology.** No group-valued or sheaf-cohomological invariant is constructed for both; the Čech/cohomological theory of contextuality (Abramsky–Mansfield–Barbosa) is sufficient but not necessary even for CTX, and no analogue is constructed for CNS.
- **No natural transformation / functor between categories.** The adjunction is on `(2^X, Conv(V))` for each datum, not a functor from a category of context models to a category of process models.
- **No identification of latent spaces.** CTX latent data are global valuations/local supports (or compatible distribution families); CNS latent data are definite-order processes/combs. They remain different `X` and `a`.
- **No closure of T14 O2.** O2 ("unified obstruction theory containing both set-gluing contextuality and convex non-membership, beyond the two-layer construction") is only partially advanced; it is not closed.
- **Mixed targets:** characterized by `int`-exactness (Theorem 2), not enumerated; a combinatorial classification of all zero-gap convex targets is `[O]`.
- **Infinite-dimensional/C*-algebraic extensions:** not proved; the exact finite separation theorem and the kernel-operator statements are finite-dimensional. The quantum process-matrix witness is finite-dimensional (two qubits per lab input/output).
- **Distributional contextuality** is a fibre target (W6-F §8), not face mode; the face/fibre and exactness statements here respect that qualification.
- **Two no-gos are declared-class only:** support/sign-factorable and proper-reduction-factorable invariants. Theorem 5(1) concerns feasibility in the W6-F realization-datum encoding of the Boolean/support probabilistic lift, not full process-matrix CNS; Theorem 5(2) concerns the declared two-lab finite-dimensional process class. No transfer bridge to full process-matrix CNS is supplied. They do not prove that no magnitude-sensitive global common theory exists.
- **Physics/generativity:** no physical, quantum-gravity, curvature, Lorentz, dimension, agency, selection, or sustained-computation necessity claim. Neither CTX nor CNS is claimed necessary for sustained generative computation.

**ALT-E status.** **ALT-E remains absent.** This lane did not construct the independent alternative framework ALT-E; no ALT-E framework is claimed or may be cited. The lane pursued the "advance W6-F toward a common mathematical structure" branch and added exact declared-class obstructions to two restricted unification strategies; it is not an ALT-E replacement.

## 10. Primary-source and prior-art evidence ledger

### 10.1 Local files read in this pass
`DIRECTION.md` (full, first action); `notes/computation_as_spacetime/wave7/WAVE7_BRIEF.md` (full); `COMPUTATION_AS_SPACETIME_PROGRAM.md` (full); `notes/computation_as_spacetime/orientation.md` (full); `notes/computation_as_spacetime/wave6/W6-F_unified_or_ALT_E.md` (full); `notes/computation_as_spacetime/wave5/T14_nonclassical_bridge_functorial.md` (full); `notes/computation_as_spacetime/wave4/T4_quantum_observer_bridge.md` (full); `notes/computation_as_spacetime/wave4/T5_dynamic_obstruction.md` (full); `notes/computation_as_spacetime/wave4/R1_contextual_boundary.md` (full); `notes/computation_as_spacetime/wave3/T9_literature_verification_ledger.md` (full); `notes/computation_as_spacetime/wave3/ALT_FRAMEWORK_F.md` (full); `notes/computation_as_spacetime/wave6/W6-J_fresh_synthesis.md` (full); `notes/computation_as_spacetime/wave6/SYNTHESIS_WAVE6.md` (grep excerpts for W6-F/ALT-E/§15.6); `manuscript_causal_fabric.md` §15.6 (lines 540–560); `notes/computation_as_spacetime/wave5/ALT_FRAMEWORK_G.md`, `wave4/ALT_FRAMEWORK_H.md`, `wave3/ALT_FRAMEWORK_D.md` (opening sections, to confirm ALT-E is distinct and absent); `experiments/computation_as_spacetime/wave4/R1_contextual_boundary/experiment.py` (OCB/pinching/protocol section read for convention cross-check). No prior file was modified.

### 10.2 Primary sources fetched/read this pass

1. **[P]** P. Ghose, "Indefinite Causal Order from Failure-to-Glue: Contextual Semantics and Parametric Time," arXiv:2601.16494v1 (23 Jan 2026). Read arXiv HTML Part I §§1–7: Definition 2 (order-context category/poset), Definitions 3–4 (local forcing, seven-valued classifier), Definition 5 (presheaf `Adm:𝒪^op→Conv`), Definition 6 (global section), Proposition 1 ("Causal separability as globalisability (guiding principle)"), §6 toy synthesis, §7 positioning. Used as closest prior art for the failure-to-glue/CNS-as-global-section framing; its Proposition 1 is explicitly a guiding slogan, and our non-saturation and rank results are independent of it. Part II (quantum-gravity/parametric time) not used. URL: https://arxiv.org/html/2601.16494v1 (abstract https://arxiv.org/abs/2601.16494).
2. **[P-A]** S. Gogioso, N. Pinzani, "The Geometry of Causality," arXiv:2303.09017v2 (27 Jul 2023). Read abstract, introduction, and §2 opening via arXiv HTML: causaltopes as convex polytopes of conditional probability distributions sliced by causality equations; causal fraction and causal separability relative to arbitrary causal constraints computed by linear programs; "causal contextuality" as correlation/implication between causal inseparability and non-locality/contextuality. **Closest prior art for the polytope/fraction treatment of causal separability**; no novelty claimed for convex-polytope/fraction methods. URL: https://arxiv.org/abs/2303.09017, https://arxiv.org/html/2303.09017v2.
3. **[P-A]** S. Abramsky, R. S. Barbosa, S. Mansfield, "The contextual fraction as a measure of contextuality," arXiv:1705.07918v1; *Phys. Rev. Lett.* **119**, 050504 (2017). Read abstract: contextual fraction as quantitative measure, relation to Bell inequalities, linear-program computation, resource-theory monotonicity. Prior art for quantitative noncontextual-polytope fractions. URLs: https://arxiv.org/abs/1705.07918; DOI 10.1103/PhysRevLett.119.050504.
4. **[P-A]** S. Abramsky, S. Mansfield, R. S. Barbosa, "The Cohomology of Non-Locality and Contextuality," arXiv:1111.3620v2; EPTCS 95 (2012), pp. 1–14. Read abstract: Čech cohomology obstruction on an abelian presheaf; its non-vanishing is a sufficient **but not necessary** condition for contextuality. Used for the claim that no common cohomological completeness is available even for CTX. URLs: https://arxiv.org/abs/1111.3620; DOI 10.4204/EPTCS.95.1.

### 10.3 Inherited primary trails (not re-fetched this pass)
- Mermin, "Simple unified form for the major no-hidden-variables theorems," *Phys. Rev. Lett.* **65**(27), 3373–3376 (1990), DOI 10.1103/PhysRevLett.65.3373: six product constraints Eq. (4) p. 3374; primary read in W4 T4/W6-F, sign pattern used and re-verified in the W7-C lab.
- Oreshkov, Costa, Brukner, "Quantum correlations with no causal order," *Nat. Commun.* **3**, 1092 (2012), arXiv:1105.4464v3: process conditions Eqs. (4)–(5), causal separability Eq. (6), causal inequality Eq. (2), OCB process Eq. (7), value Eq. (8), Appendix §.1 causal-inequality bound, §.3 allowed Hilbert–Schmidt terms, §.5 protocol, §.6 classical limit. Primary read in W4 T4/R1; W7-C lab re-verifies the exact Pauli algebra, reductions, and protocol values.
- Baumeler, Wolf, "The space of logically consistent classical processes without causal order," *New J. Phys.* **18**, 013036 (2016), arXiv:1507.01714v2: `E_det1` Eq. (97)/(98), Example 4, Theorem 7. Primary read in W4 T4/W6-F; `E_det1` values cited from W6-F lab, not recomputed in W7-C.
- Abramsky, Brandenburger, "The sheaf-theoretic structure of non-locality and contextuality," *New J. Phys.* **13**, 113036 (2011), arXiv:1102.0264v7: global-section criterion; primary read in W2/W4/W6-F, abstract re-fetched in W6-F/W7 search. Theorem locators inherited (Thm 8.1 pp. 23–24, Prop. 6.4 p. 20, Prop. 3.1 p. 10 per T9/W4/W6-F).

### 10.4 Web searches this pass (leads only)
Two `web_search` batches: (i) queries on unified contextuality/causal-nonseparability process-matrix frameworks; Gogioso–Pinzani causaltopes/causal fraction; causal contextuality sheaf/global section; convex presheaf contextuality gluing. (ii) queries on "failure-to-glue" causal nonseparability; contextual fraction/causal fraction polytope duality; sheaf cohomology causal nonseparability obstruction; matroid/hyperfield Farkas contextuality. Leads located and recorded: Gogioso–Pinzani arXiv:2303.09017 / arXiv:2303.07148 / arXiv:2206.08911; Ghose arXiv:2601.16494; Abramsky–Mansfield–Barbosa arXiv:1111.3620; Abramsky–Barbosa–Mansfield arXiv:1705.07918; "Combining contextuality and causality: a game semantics approach" arXiv:2307.04786; "Resource theory of causal connection" arXiv:2110.03233; "On the definition and characterisation of multipartite causal (non)separability" arXiv:1807.10557; matroid hyperfield arXiv:1601.01204. None used for a load-bearing theorem except those listed in §10.2; search snippets are not evidence.

**Novelty qualification.** Galois connections, kernel/interior operators, convex-geometry closure lattices, Carathéodory's theorem, Farkas separation, the Mermin square, parity models, Baumeler–Wolf processes, OCB processes/causal witnesses, causaltopes/causal fractions, contextual fractions, and the failure-to-glue framing are established prior art. The derived packaging here—the realization adjunction/kernel operator on W6-F's datum, the exactness/extreme-point characterization, the exact mixed-target examples and lattice counterexamples, the convexification-rank theorem with simplex sharpness, the two-defect presheaf contrast, the OCB/pinch non-saturation witness, and the declared-class no-gos—was not found stated verbatim in the limited sources checked; no priority claim is made.

## 11. Files, validation, and commands

**Created (only new files; no prior files modified; no commit; no staged files).**
- `notes/computation_as_spacetime/wave7/W7-C_ctxt_cns_or_alt_e.md` (this note).
- `experiments/computation_as_spacetime/wave7/W7_C_realization_galois/experiment.py`
- `experiments/computation_as_spacetime/wave7/W7_C_realization_galois/check.py`
- `experiments/computation_as_spacetime/wave7/W7_C_realization_galois/tests/test_w7_c.py`
- `experiments/computation_as_spacetime/wave7/W7_C_realization_galois/results.json`
- `experiments/computation_as_spacetime/wave7/W7_C_realization_galois/README.md`

**Commands run from `/home/erikg/causal-fabric`.**

```bash
python3 experiments/computation_as_spacetime/wave7/W7_C_realization_galois/experiment.py
python3 experiments/computation_as_spacetime/wave7/W7_C_realization_galois/check.py
python3 -m unittest experiments/computation_as_spacetime/wave7/W7_C_realization_galois/tests/test_w7_c.py -v
```

**Results.**
- `experiment.py`: exit 0; writes `results.json`; prints parity `sections=0 forbidden=6 ell_PAR 2/3 gap 1`, Mermin `sections=0 forbidden=24 ell_M [-4,0,4] max 4 face 6 gap 2`, toy `τ`/gap table, square `fixed=16 all16fixed=True C1exact=True intersection_gap=True`, collinear `closed=7 equal_witness=False`, OCB `p_succ=(2+√2)/4 > 3/4`, pinch `(4+√2)/8 ≤ 3/4`, `reductions_equal=True`.
- `check.py`: exit 0; `CHECK OK` (independent recomputation of parity, Mermin, toys, square, collinear, simplex ranks, OCB exact values/reductions, support shadow).
- `unittest`: 16/16 pass, ~0.06 s.
- All arithmetic exact integer/Fraction/`Q(√2)`; no floating point; stdlib only.
- `results.json` SHA-256 `ddb5b32e6b42b39daaf6172dfa7a153b30a18f576ebff67115397b42499b0e8f`.

**Exact checks recorded in `results.json` (selected).** parity `global_sections=0`, `forbidden_event_count=6`, `compatible_deterministic_families=0`, `compatible_uniform_distribution_family=true`; Mermin `global_sections=0`, `forbidden_event_count=24`, `ell_M max=4 face=6 gap=2`; square `fixed_point_count=16`, `int_of_intersection=[]`, `C1_is_face_of_K=false`; collinear `closed_subset_count=7`, non-distributivity witness `lhs=["1/2"]`, `rhs=[]`; OCB `protocol_W_OCB.p_succ={"a":"1/2","b":"1/4"}`, `protocol_W_pinch.p_succ={"a":"1/2","b":"1/8"}`, `reductions_equal=true`, `W_OCB_forbidden_terms=[]`, `W_pinch_forbidden_terms=[]`; support shadow `oriented_support_shadows_equal=true`, `feasible_1_2=true`, `feasible_3_2=false`, `strict_separator_exists_1_2=false`, `strict_separator_exists_3_2=true`.

## 12. Residual risks and explicit `[O]` items

1. **Partiality of the advance.** The realization adjunction is an object-level structure on W6-F's datum; it is not a common cohomology, natural transformation, or latent-space identification. T14 O2 remains unclosed; ALT-E remains absent.
2. **Tautology risk.** `int_R` and `D_R` are simple convex-geometry constructions. The non-tautological content is in the exactness/extreme-point theorem, the fixed-point lattice counterexamples, the rank sharpness, the OCB/pinch non-saturation witness, and the declared-class no-gos; the lab is verification, not new mathematics by itself.
3. **Scope of the CNS witness.** The lab proves exact algebra for `W_OCB`/`W_pinch` and their protocol values; the universal causal-inequality bound `≤3/4` for all causally separable processes and the allowed-term validity characterization are cited from OCB (primary) and were checked in W4 R1. The witness is finite-dimensional and quantum-operational; no infinite-dimensional/C*-algebraic extension is claimed. The `E_det1` classical witness is inherited from W6-F and not recomputed here.
4. **No-go scope and absent bridge.** Theorems 5(1)–(2) exclude sign-support-factorable and proper-reduction-factorable invariants only; they do not exclude all magnitude-sensitive global common theories. Theorem 5(1) is a feasibility no-go for the W6-F realization-datum encoding of the Boolean/support lift, not for full process-matrix CNS, and Theorem 5(2) is confined to the declared two-lab process class; no bridge from process matrices to realization-datum feasibility instances is constructed or supplied. The oriented-support-shadow definition is a declared class, not an intrinsic property of all data.
5. **Mixed-target classification.** Theorem 2 is an intrinsic characterization, not a combinatorial enumeration of zero-gap targets; the latter is `[O]`.
6. **Infinite-dimensional/compact extensions.** The finite theorems assume finite `X` and finite-dimensional `V`; compact latent sets/non-polytopal targets and C*-algebraic process spaces are not covered. The kernel-operator algebra would need topological hypotheses.
7. **Prior-art overlap.** Gogioso–Pinzani causaltopes/causal fractions, Abramsky–Barbosa–Mansfield contextual fraction, Abramsky–Mansfield–Barbosa cohomology (sufficient-not-necessary), and Ghose's failure-to-glue presheaf are close neighbors; no novelty is claimed for frameworks, methods, or terminology. The Galois/kernel-operator and Carathéodory components are standard.
8. **No physical/generativity claim.** No geometry, dimension, curvature, Lorentz, quantum-gravity, agency, selection, or sustained-computation necessity is claimed. No claim that CTX or CNS is required for sustained generativity.

---

*End of W7-C note. ALT-E remains absent. T14 independence preserved. No prior file edited; no commit; no staged files.*
