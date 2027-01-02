# W10-D — Presheaf-level realization adjunction, target-family feasibility duality, and an affine-solvability no-go for common CTX/CNS obstruction theories (ALT-E remains absent)

*Wave-10 theory lane W10-D. Timeboxed. No physical, quantum-gravity, curvature, Lorentzian, dimension, agency, selection, or novelty claim is made. No common sheaf cohomology, no functorial equivalence of the CTX and CNS application categories, no latent-space identification, and no closure of T14 O2 are obtained. T14's CTX/CNS independence and finite witnesses are preserved. **ALT-E remains absent**; it is not produced by this lane and must not be cited.*

**Evidence tags.** **[P]** primary text fetched/read this pass (locator stated); **[P-A]** abstract/partial primary text; **[W9-D]/[W8-D]/[W7-C]/[W6-F]/[T14]** prior lane read in this pass, primary trail inherited; **[D]** definition, theorem, proof, or exact counterexample of this note; **[L]** exact finite verification in the W10-D lab (`experiments/computation_as_spacetime/wave10/W10_D_common_ctxt_alle/`); **[O]** unresolved. No novelty is claimed for Galois connections, kernel/interior operators, convex-geometry closure operators, Farkas/Hahn–Banach separation, affine-vs-convex hull membership, the parity/Mermin/CHSH/OCB witnesses, or the sheaf-cohomological obstruction theory of contextuality. The derived content is: the **presheaf-level realization adjunction** `Φ⊣Ψ` and kernel operator `int_P` on W9-D's convex-presheaf comparison datum; the **target-family feasibility duality** and exactness/extreme-point criterion generalizing W9-D Theorem 2(1) beyond singleton targets; the **face-target saturation theorem** at presheaf level; exact presheaf-level **positive convexification defects** for stochastic CTX and CNS showing the face/fiber split is target-geometric, not axis-specific; and the **affine-solvability no-go** for common linear/cohomological unification attempts in both axes.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** The program separates observable behaviour/interventions, causal realization, and geometric or other mathematical representation, and asks what a causal fabric must possess for coherent, extended, *sustained generative* computation. Wave-5 T14 separated two nonclassical obstruction axes—**CTX** (no global section gluing local value/support data) and **CNS** (a process outside the convex hull of definite-order processes)—proved their logical independence, and left a unified obstruction theory open (T14 §5, O2). W6-F, W7-C, W8-D and W9-D packaged both axes as (convex-)realization problems; W9-D reached a presheaf-level comparison datum `(𝒮,D,P,δ,Q)`, comparison map `c_{D,P}`, `Def=im c`, singleton-target Farkas duality `q∈im c ⇔ Sep(q)=∅`, a tree/cycle gluing criterion, the CNS diamond/same-support/threshold theorem, and declared-class impossibilities, but left open: any common cohomology/homology, any natural equivalence of the CTX and CNS application categories, any latent-space identification, T14 O2, mixed/infinite-dimensional extensions, and ALT-E. W10-D asks whether a genuinely common categorical/cohomological/duality structure can be advanced with exact theorem/counterexample preserving T14 independence, whether ALT-E can be produced, or whether a precise impossibility for a declared unification/alternative class can be proved.
2. **Alternatives and assumptions held open.** Competing formulations remain on record: W9-D's convex-presheaf comparison datum; W7-C's object-level realization adjunction/kernel operator; W8-D's semiring-uniform realization polytope; standard Čech/sheaf cohomology (AMB/Carù); Gogioso–Pinzani causaltopes/causal fractions; **ALT-E (not produced)**. Declared scope here: finite sites; finite-fiber `D`; `R=𝔹` (support/possibility) and `R=ℝ≥0` (probability/convex) positive semirings; finite-dimensional real behavior spaces `P(U)` for the duality/defect statements; finite `ΓD` for the polytope extreme-point criterion; the declared two-lab finite-dimensional process class and supplied local Pauli bases for the CNS witnesses; finite context hypergraphs/CHSH scenario for CTX; the finite declared 3-point definite-order subset `{W(0,0),W(1,0),W(0,1)}` for the CNS affine-solvability witness. No primitive global clock, foliation, metric, dimension, lattice, observer frame, physical substrate, or quantum-gravity claim is installed. Viability/exclusion is distinguished from evolutionary selection; none is claimed.
3. **What counts as conceptual advance, boundary, or failure.** Advance: a presheaf-level adjunction/kernel operator that strictly refines W9-D's comparison-map structure and W7-C's object-level adjunction; a target-family feasibility duality and exactness criterion with exact non-tautological consequences; the proof that the face/fiber (zero-gap vs positive-gap) distinction is **target-geometric rather than axis-specific** (exact positive defect at stochastic CTX and at CNS); and a precise affine-solvability no-go for common linear/cohomological unifications across both axes. Boundary: (i) no affine-solvability-factorable invariant decides feasibility in either axis; (ii) possibility-only/support-factorable invariants fail for stochastic CTX and CNS (W9-D Theorem 5 retained); (iii) ALT-E remains absent and any weight-free alternative is provably insufficient in the declared classes. Failure would be: presenting the adjunction/duality as a common cohomology or an equivalence of CTX/CNS categories; defining the common structure so abstractly that it merely renames `Feas`; collapsing CTX with CNS or identifying latent spaces; treating finite lab checks or the affine-solvability no-go as all-parameter/all-conceivable-cohomology claims; or claiming ALT-E or any physical/quantum-gravity conclusion.
4. **Avoiding proxy progress.** No theorem, test, check, byte, hash, or lane count is progress. The load-bearing content is: the presheaf-level adjunction and its fixed-point lattice of definite hulls; the target-family duality/exactness theorem and face-target saturation; the exact positive-defect witnesses at both axes; the affine-solvability no-go; and the preservation of T14 independence. The lab is a verification instrument, not the result.
5. **Unresolved questions and redirection.** No common sheaf cohomology or homology; no natural transformation/equivalence between the CTX and CNS application categories; no latent-space identification; T14 O2 remains open; mixed/infinite-dimensional/extensions outside finite-dimensional closed convex targets remain `[O]`; **ALT-E remains absent**. This lane redirects no generativity or geometry objective of W10-A/B/C/E/F/G/H/I/J.

---

## 1. Summary: what is common, what is exact, and what is absent

**Common structure (presheaf level; strictly extending W7-C/W8-D/W9-D).** Let `𝒟=(𝒮,D,P,δ)` be W9-D's convex-presheaf comparison datum over `R∈{𝔹,ℝ≥0}` (`𝒮` finite site; `D` set-valued finite-fiber presheaf; `P` a `Conv_R`-valued presheaf; `δ:D→U(P)` natural), with global sections `ΓD=lim D`, `ΓP=lim P`, comparison map `c=c_{D,P}:D_R(ΓD)→ΓP`, `Def(𝒟):=im c`. For a target family `Q=(Q_U⊆P(U))`, define the **target section set**
\[
  \Gamma Q := \Gamma P\cap \prod_{U} Q_U ,
  \qquad
  \Gamma D_Q := \{x\in\Gamma D : c(\delta_x)\in\Gamma Q\}
\]
(where `δ_x=Γδ(δ_x)` is the deterministic global behavior of `x`). Define
\[
  \Phi(A):=c(D_R(A))\quad(A\subseteq\Gamma D),
  \qquad
  \Psi(K):=\Gamma D(K):=\{x\in\Gamma D : c(\delta_x)\in K\},
\]
and `int_P(K):=Φ(Ψ(K))`. Then `Φ⊣Ψ` is a Galois connection between subsets of `ΓD` and `R`-convex subsets of `ΓP`; `int_P=ΦΨ` is a kernel operator whose fixed points are exactly the **definite hulls** `Φ(A)`; `Def=Φ(ΓD)` is a fixed point; and `int_P(ΓQ)=Φ(ΓD_Q)` is the **Dirac hull** of the target. This lifts W7-C's object-level adjunction `(X,V,a,C)` (the one-object site special case) to W9-D's presheaf-level comparison datum and applies uniformly to CTX and CNS without identifying their latent spaces, definite presheaves, or behavior presheaves. In particular `Feas(D,P,Q) ⇔ Def∩ΓQ≠∅`, and the **presheaf convexification defect**
\[
  \mathcal D(\mathcal D,Q) := (Def\cap\Gamma Q)\setminus \Phi(\Gamma D_Q)
\]
measures the failure of the realization intersection to be generated by target-compatible global definite sections.

**Exact new results.**
1. **Presheaf-level realization adjunction** (Theorem 1): `Φ⊣Ψ`; `int_P` kernel operator; fixed-point lattice of definite hulls; `Def` fixed; `int_P(ΓQ)=Φ(ΓD_Q)`.
2. **Target-family feasibility duality and exactness** (Theorem 2): `Feas⇔Def∩ΓQ≠∅`; over `ℝ≥0`, `Feas⇔` no strict separator `max_{Def}ℓ < inf_{ΓQ}ℓ` (generalizing W9-D Theorem 2(1) from singleton targets to arbitrary convex targets); over `𝔹`, join certificates; exactness criterion via extreme points (finite `ΓD`); face-target saturation `Def∩ΓQ=Φ(ΓD_Q)`, hence `Feas⇔ΓD_Q≠∅`.
3. **Target-geometric, not axis-specific, convexification defect** (Theorem 3): support CTX with face targets has zero gap; **stochastic CTX** with the uniform CHSH target has positive defect (feasible via `p=1/16`, no compatible deterministic section); **CNS** with `W_sep=½W(1,0)+½W(0,1)` has positive defect (`W_sep` is causally separable but not a definite-order comb), while `W_OCB` is infeasible. Hence both axes admit zero-gap face targets and positive-gap singleton targets.
4. **Affine-solvability no-go** (Theorem 4): in **both** axes there are target pairs with identical affine-solvability data (rank, consistency, affine solution-space dimension) but opposite feasibility—CHSH uniform vs quantum (`rank 9`, consistent, solution dimension `7`), and CNS `W_sep` vs `W_OCB` on the declared 3-point definite subset (`rank 3`, unique signed solution, dimension `0`). Therefore no invariant factoring through the affine-solvability structure of the linear comparison map decides feasibility in either declared class; any complete common obstruction theory must carry positive-cone/magnitude/convex-boundary data (e.g. the strict separator `Sep` of W9-D Theorem 2).
5. **T14 independence preserved** with the same four distinct profiles; no latent-space identification.

**What is not obtained / not claimed.** No common cohomology or homology; no natural equivalence of the CTX/CNS application categories; no latent-space identification; T14 O2 remains open; no closure/classification of mixed targets or infinite-dimensional/non-polytopal extensions; **ALT-E remains absent** and is not produced here. The affine-solvability no-go is a statement about a declared restricted class (invariants of the affine-linear comparison system's rank/consistency/solution dimension), not about all conceivable cohomology theories or all magnitude-sensitive global structures. No physical/quantum-gravity/generativity claim.

---

## 2. Definitions (extending W9-D)

We use W9-D's definitions D1–D6 verbatim (finite site `𝒮`; set-valued `D` with finite fibers; `Conv_R`-valued `P`; natural `δ:D→U(P)`; global sections `ΓD,ΓP`; comparison map `c_{D,P}`; target families `Q`; feasibility `Feas(D,P,Q)`; `Def=im c`).

**D10 (target section set and target-compatible definite sections).** For a target family `Q=(Q_U)_{U∈Ob 𝒮}` with `Q_U⊆P(U)`, put
\[
  \Gamma Q:=\Gamma P\cap\prod_U Q_U
   =\{p\in\Gamma P : p_U\in Q_U\ \forall U\},
  \qquad
  \Gamma D_Q:=\{x\in\Gamma D : c(\delta_x)\in\Gamma Q\},
\]
where `δ_x:=c(\delta_x)∈ΓP` denotes the deterministic global behavior of `x∈ΓD` (more explicitly `(δ_x)_U=δ_U(\pi_U x)`). When `Q` is the constant singleton family of a global section `q∈ΓP` (i.e. `Q_U={q_U}` for all `U`), `ΓQ={q}`.

**D11 (definite-hull maps, interior operator).** For `A⊆ΓD` define
\[
  \Phi(A):=c(D_R(A))\subseteq\Gamma P
\]
(the `R`-convex hull of `{c(\delta_x):x∈A}`: `Δ(A)` over `ℝ≥0`, the join-semilattice `D_𝔹(A)` over `𝔹`). For an `R`-convex `K⊆ΓP` define
\[
  \Psi(K):=\Gamma D(K):=\{x\in\Gamma D : c(\delta_x)\in K\}.
\]
Set `int_P:=\Phi\circ\Psi` on `R`-convex subsets of `ΓP`. The **Dirac hull** of `Q` is `Φ(ΓD_Q)`, and the **presheaf convexification defect** is
\[
  \mathcal D(\mathcal D,Q):=(Def\cap\Gamma Q)\setminus \Phi(\Gamma D_Q)
\]
(where `Def=Φ(ΓD)=im c`). Call `Q` **presheaf-exact** if `Def∩ΓQ=Φ(ΓD_Q)` (and, when feasible, this is nonempty). Call an `R`-convex target family **face target** if `ΓQ` is a face of `ΓP` in the `R=ℝ≥0` convex sense (`λa+(1-λ)b∈ΓQ`, `a,b∈ΓP`, `λ∈(0,1)` ⇒ `a,b∈ΓQ`); at `R=𝔹` the corresponding combinatorial notion is a sub-join-semilattice target `Q_U=D_𝔹(S_U)` (the W6-F/W8-D/W9-D faces), and `ΓQ` is a sub-join-semilattice of `ΓP`.

**D12 (affine-solvability data; declared class).** Assume `R=ℝ≥0` and `ΓD` finite. Since `c(μ)=∑_{x} μ_x c(\delta_x)` for `μ∈Δ(ΓD)`, `c` is the restriction to the probability simplex of the linear map
\[
  L:\mathbb R^{\Gamma D}\to \mathbb R^{\Gamma P},
  \qquad L(e_x):=c(\delta_x)
\]
(where `ΓP` sits in the ambient finite-dimensional real vector space). For a target `q∈ΓP`, let
\[
  S(q):=\{p\in\mathbb R^{\Gamma D}: Lp=q,\ \textstyle\sum_x p_x=1\}
\]
be the affine solution space of the comparison equation. The **affine-solvability data** of `(𝒟,q)` is the triple
\[
  \alpha(\mathcal D,q):=\bigl(\operatorname{rank}L,\ \mathrm{cons}(q),\ \dim S(q)\bigr),
\]
with `cons(q)=1` iff `S(q)≠∅` and `dim S(q):=-1` if `S(q)=∅`. Note `cons(q)=1` is exactly `q∈aff(Def)`, and when consistent, `dim S(q)=|\Gamma D|-\operatorname{rank}L`. An invariant `J(𝒟,q)` is **affine-solvability-factorable** if `J(𝒟,q)=F(\alpha(\mathcal D,q))` for some function `F`. (This is a declared restricted class: it uses only the rank/consistency/dimension of the linear comparison system, not the values of `c(\delta_x)` or the nonnegativity cone; it is the natural degree-zero linear-algebra data of the comparison map.)

---

## 3. Theorem 1 — Presheaf-level realization adjunction and definite-hull lattice

**Theorem 1. [D]**
Let `𝒟=(𝒮,D,P,δ)` be a convex-presheaf comparison datum over a commutative semiring `R`.

1. **(Galois connection)** For every `A⊆ΓD` and every `R`-convex subset `K⊆ΓP`,
   \[
     \Phi(A)\subseteq K \iff A\subseteq \Psi(K).
   \]
2. **(Kernel operator)** `int_P=ΦΨ` is a kernel operator on the lattice of `R`-convex subsets of `ΓP`: contractive (`int_P(K)⊆K`), monotone, and idempotent. Moreover `ΨΦ` is a closure operator on `2^{ΓD}`.
3. **(Fixed points)** The fixed points of `int_P` are exactly the **definite hulls** `Φ(A)` (`A⊆ΓD`). In particular `Def=Φ(ΓD)=im c` is a fixed point. The fixed-point lattice is complete; its joins are `R`-convex hulls `Φ(A∪A')`, and its meets are `int_P(K∩K')`, which need not equal ambient intersection (the one-object square-diagonal and collinear counterexamples of W7-C Theorem 1 instantiate this on a one-object site).
4. **(Defect and Dirac hull)** For every target family `Q`,
   \[
     \Phi(\Gamma D_Q)=int_P(\Gamma Q)\subseteq Def\cap\Gamma Q,
   \]
   with equality iff `Def∩ΓQ` is a fixed point of `int_P`. In particular `int_P(ΓQ)=Φ(ΓD_Q)` is the smallest definite hull containing all target-compatible deterministic global behaviors; it is empty iff no `x∈ΓD` has `c(\delta_x)∈ΓQ`.

*Proof.*
(1) `(⇒)` If `x∈A`, then `c(\delta_x)∈Φ(A)⊆K`, so `x∈Ψ(K)=ΓD(K)`. `(⇐)` If `A⊆Ψ(K)`, then `c(\delta_x)∈K` for all `x∈A`. Since `K` is `R`-convex (an `R`-subalgebra of `D_R`-algebras / closed under `R`-convex combinations; at `R=𝔹` closed under nonempty finite joins) and `Φ(A)` is the `R`-convex hull of `{c(\delta_x):x∈A}` (and `c` is an `R`-convex/affine map, `c(D_R(A))` consists of `R`-convex combinations of the `c(\delta_x)`), we get `Φ(A)⊆K`.
(2) Contractive: if `x∈Ψ(K)` then `c(\delta_x)∈K`; `K` `R`-convex gives `Φ(Ψ(K))⊆K`. Monotone: `K⊆K'` ⇒ `Ψ(K)⊆Ψ(K')` ⇒ `ΦΨ(K)⊆ΦΨ(K')`. Idempotent: `ΦΨΦ(A) = Φ(Ψ(Φ(A)))`; since `Φ(A)` is `R`-convex, `Ψ(Φ(A))={x:c(\delta_x)∈Φ(A)}` and `A⊆Ψ(Φ(A))`; conversely if `c(\delta_x)∈Φ(A)` then `x∈Ψ(Φ(A))`. Applying `Φ`: `Φ(A)⊆int_P(Φ(A))`, while contractivity gives `int_P(Φ(A))⊆Φ(A)`; so equality. Equivalently the standard triangular identities `ΦΨΦ=Φ`, `ΨΦΨ=Ψ`.
(3) If `K=int_P(K)` then `K=Φ(Ψ(K))` is a definite hull. Conversely `Φ(A)` is fixed because `ΦΨΦ=Φ` from (2). Joins/meets of fixed points of a kernel operator form a complete lattice (standard fixed-point theorem for Galois connections); the failure of distributivity/intersection-closure is witnessed already on the one-object site by W7-C §3.1–3.2 (not recomputed here).
(4) By (1) with `A=ΓD_Q` and `K=ΓQ`: `ΓD_Q=Ψ(ΓQ)` (since `x∈ΓD_Q ⇔ c(\delta_x)∈ΓQ`), so `Φ(ΓD_Q)=ΦΨ(ΓQ)=int_P(ΓQ)`. Contractivity gives `int_P(ΓQ)⊆ΓQ`; monotonicity `ΓQ⊆ΓP` gives `int_P(ΓQ)⊆int_P(ΓP)=Φ(ΓD)=Def` (since `ΓD_{ΓP}=ΓD`). Hence `int_P(ΓQ)⊆Def∩ΓQ`. Equality holds iff `Def∩ΓQ` is fixed (`int_P` is a kernel operator whose fixed points satisfy `int_P(K)=K` iff `K` is a definite hull). ∎

**Remark (relation to prior structure).** On the one-object site (`𝒮={*}`), `ΓD=X`, `ΓP=B`, `c=φ̄`, `Φ(A)=conv(a(A))`, `Ψ(C)=a^{-1}(C)`, and Theorem 1 reduces exactly to W7-C's realization adjunction. On W8-D's datum, the same holds with the `R=𝔹` support layer. The only new ingredient is the site-level lift with target families `Q` and target-compatible global sections `ΓD_Q`. No novelty is claimed for Galois connections/kernel operators themselves.

---

## 4. Theorem 2 — Target-family feasibility duality and exactness

**Theorem 2. [D; Farkas/Hahn–Banach standard, cf. W6-F/W7-C/W9-D]**
Let `𝒟=(𝒮,D,P,δ)` be a comparison datum and `Q=(Q_U)` a target family with each `Q_U⊆P(U)` `R`-convex (so `ΓQ` is `R`-convex; for `R=ℝ≥0`, closed if each `Q_U` is closed). Then:

1. **(Feasibility = realization intersection)**
   \[
     \mathrm{Feas}(D,P,Q)\iff Def\cap\Gamma Q\neq\emptyset.
   \]
2. **(`ℝ≥0` separation duality)** Assume `R=ℝ≥0`, `Def` compact convex (e.g. `ΓD` finite), and `ΓQ` nonempty closed convex. Then
   \[
     \mathrm{Feas}(D,P,Q)\iff \nexists\,\ell\in(\Gamma P)^*:\ \max_{z\in Def}\ell(z)<\inf_{w\in\Gamma Q}\ell(w).
   \]
   Equivalently, if `Def∩ΓQ=∅`, there is a strict separator `ℓ` of the two convex sets; any such `ℓ` certifies infeasibility. This strictly generalizes W9-D Theorem 2(1) (singleton targets) to arbitrary (closed) convex target families.
3. **(`𝔹` join certificates)** Assume `R=𝔹`. Then `Feas(D,P,Q)` iff there exists a nonempty finite subset `A⊆ΓD` whose join `Φ(A)=⋁_{x∈A}c(\delta_x)` lies in `ΓQ`; equivalently, in every site component `U`, the join of the local deterministic behaviors `δ_U(π_U x)` (`x∈A`) lies in `Q_U`. There is no affine duality over `𝔹` (as in W9-D Theorem 2(4)); certificates are combinatorial.
4. **(Exactness criterion; finite `ΓD`, polyhedral target)** Suppose `R=ℝ≥0`, `ΓD` finite, `ΓQ` closed polyhedral, and `Def∩ΓQ` nonempty. Then
   \[
     \mathcal D(\mathcal D,Q)=\emptyset
     \iff
     Def\cap\Gamma Q=\Phi(\Gamma D_Q)
     \iff
     \text{every extreme point of the polytope }Def\cap\Gamma Q\text{ lies in }\{c(\delta_x):x\in\Gamma D_Q\}.
   \]
5. **(Face-target saturation)** Suppose `R=ℝ≥0` and `ΓQ` is a face of `ΓP`. Then
   \[
     Def\cap\Gamma Q=\Phi(\Gamma D_Q)=\mathrm{int}_P(\Gamma Q),
   \]
   and consequently
   \[
     \mathrm{Feas}(D,P,Q)\iff \Gamma D_Q\neq\emptyset
   \]
   (a feasible face target always has a global deterministic section compatible with `Q`; no genuine mixing is needed). At `R=𝔹`, for support face targets `Q_U=D_𝔹(S_U)` with `D=F` the full local-assignment presheaf, the analogous statement is W9-D/W8-D's `Feas⇔X_C≠∅`.

*Proof.*
(1) `⇒`: if `μ∈D_R(ΓD)` and `c(μ)_U∈Q_U` for all `U`, then `z=c(μ)∈Def` and `z∈ΓP∩∏Q_U=ΓQ`. `⇐`: if `z∈Def∩ΓQ`, write `z=c(μ)`; then `c(μ)_U=z_U∈Q_U` for all `U`, so `μ` is feasible.
(2) `Def` is compact convex (image of the compact simplex `Δ(ΓD)` under the affine map `c`, or by hypothesis). `ΓQ` is nonempty closed convex. If disjoint, strict hyperplane separation (in the finite-dimensional ambient space of `ΓP`; standard, cf. W6-F Theorem 1 proof and ORF523 Theorem 2 cited there) gives `ℓ` and `β∈ℝ` with `ℓ(z)<β<ℓ(w)` for all `z∈Def`, `w∈ΓQ`; compactness of `Def` gives `max_{Def}ℓ<inf_{ΓQ}ℓ`. Conversely if such `ℓ` exists, every `z∈Def` and `w∈ΓQ` satisfy `ℓ(z)<ℓ(w)`, so `Def∩ΓQ=∅`; by (1), infeasible. (When `ΓQ` is a singleton `{q}`, this is W9-D Theorem 2(1); when `Q` is a face target, part (5) reduces feasibility to a Dirac problem.)
(3) Over `𝔹`, `D_𝔹(ΓD)` is the join-semilattice of nonempty finite subsets of `ΓD`; `c` preserves finite joins; a nonempty finite `A⊆ΓD` satisfies `c(A)∈ΓQ` iff `⋁_{x∈A}c(\delta_x)∈ΓQ`. `Def∩ΓQ` is then the subset of joins landing in `ΓQ`. The absence of affine duality is W9-D Theorem 2(4).
(4) By (1) and `int_P(ΓQ)=Φ(ΓD_Q)`. If equality holds, `Def∩ΓQ` is the convex hull of the finite set `S:={c(\delta_x):x∈ΓD_Q}`, so every extreme point of the polytope lies in `S` (the extreme points of a polytope contained in `conv(S)` are among `S`). Conversely, if every extreme point of the compact polytope `P_0:=Def∩ΓQ` lies in `S⊆P_0`, then `P_0=conv(ext(P_0))⊆conv(S)=Φ(ΓD_Q)⊆P_0`, giving equality.
(5) Let `z∈Def∩ΓQ`; write `z=c(μ)=∑_x μ_x c(\delta_x)` with `μ∈Δ(ΓD)`, finite support. Since `ΓQ` is a face of `ΓP` and each `c(\delta_x)∈ΓP`, induction on the finite support shows `c(\delta_x)∈ΓQ` whenever `μ_x>0`; hence every such `x` lies in `ΓD_Q`, so `z∈Φ(ΓD_Q)`. Conversely `Φ(ΓD_Q)⊆Def∩ΓQ` by Theorem 1(4). Thus equality; then `Feas` holds iff `Def∩ΓQ≠∅` iff `Φ(ΓD_Q)≠∅` iff `ΓD_Q≠∅`. At `R=𝔹`, the support face-target statement is W6-F/W8-D/W9-D. ∎

**Lab verification.** `results.json -> chsh_affine_solvability` verifies parts (1)–(2) on the CHSH scenario: `M_u` feasible, `M_q` infeasible with exact separator `S(M_q)=2√2 > 2=max_det`; `M_q` has a compatible local model (so it lies in `ΓP`, and `ΓP` is nonempty); `rank_A=9`, affine solution dimension `7` for both. `results.json -> parity_face` verifies the `𝔹`/face-target contrast: 0/8 global sections, the compatible uniform local model lies in `ΓQ≠∅` but `Def∩ΓQ=∅` (face target infeasible), separator gap `1`. The face-target saturation equality itself is proved in (5) and checked numerically in the feasible CHSH uniform case (`Def∩ΓQ={M_u}`, `ΓD_Q=∅` is *not* a face case: the singleton `{M_u}` is not a face of `ΓP` because `M_u` is non-extreme; see Theorem 3).

---

## 5. Theorem 3 — The convexification defect is target-geometric, not axis-specific

**Theorem 3. [D]/[L]**
In the declared finite-dimensional classes:

1. **(Support CTX, face targets: zero gap)** For the support CTX datum `𝒟_sup` (W9-D D4) and a full-support face target `Q_U=D_𝔹(S_U)`, `ΓQ` is a sub-join-semilattice and `Feas⇔X_C≠∅`; when feasible, `Def∩ΓQ=Φ(X_C)`, so `𝒟=∅`. No mixing is required. (W8-D Theorem 2/W9-D Theorem 1 retained.)
2. **(Stochastic CTX, singleton target: positive gap)** In the CHSH scenario (`X={0,1}^4`, 16 global assignments, four contexts `A_iB_j`, binary outcomes), let `M_u` be the uniform local model (`1/4` in every context-outcome cell) and `M_q` the exact quantum CHSH model (`P(a,b|A_i,B_j)=(1+(-1)^{a+b}E_{ij})/4`, `E_{00}=E_{01}=E_{10}=1/\sqrt2`, `E_{11}=-1/\sqrt2`). Then:
   - `M_u` is feasible (`p=1/16` on the 16 assignments gives all pair marginals `1/4`), so `Def∩{M_u}={M_u}` in the singleton-target datum `Q_U={M_u}|_U` (more precisely the target family has `ΓQ={M_u}` when the site includes the top/context objects determining the model);
   - `ΓD_{M_u}=∅`: no global deterministic assignment has all four pair marginals equal to `1/4` (lab: `dirac_compatible_count=0`);
   - hence `int_P(ΓQ)=Φ(ΓD_{M_u})=∅`, while `Def∩ΓQ={M_u}≠∅`; therefore `𝒟(𝒟,M_u)={M_u}≠∅`.
   Thus a **feasible CTX-axis target with non-Dirac global convexification** exists (positive convexification gap on the CTX side).
3. **(CNS, singleton target: positive gap)** In the declared two-lab finite-dimensional process class, `W_sep:=W(1/2,1/2)=(1/4)[I+(1/2)T_1+(1/2)T_2]` is causally separable:
   \[
     W_{\rm sep}=\tfrac12 W(1,0)+\tfrac12 W(0,1),
   \]
   a nonnegative convex combination of definite-order boundary processes (`W(1,0)` is `A≼B`, `W(0,1)` is `B≼A` by W9-D Theorem 4(3)). Yet `W_sep` is not itself in a one-way cone (both `T_1`- and `T_2`-coefficients are nonzero; W9-D Theorem 4(3) says the `A≼B` cone forces `b=0` and `B≼A` forces `a=0`), so `W_sep∉Comb` (the union of definite-order cones). Thus in the CNS site with singleton target `ΓQ={W_sep}`, `ΓD_{W_sep}=∅` and `int_P(ΓQ)=∅`, while `W_sep∈Def∩ΓQ`; hence `𝒟(𝒟,W_sep)={W_sep}≠∅`.
   By contrast, for `W_OCB=W(1/\sqrt2,1/\sqrt2)`, `W_OCB∉Def` (W9-D Theorem 4(4): `|a|+|b|=\sqrt2>1`, and protocol value `p_succ=(2+\sqrt2)/4>3/4`), so `Feas` fails.
4. **(Dichotomy is target geometry)** The zero-vs-positive gap is decided by whether `ΓQ` is a face of `ΓP` (Theorem 2(5)), not by the CTX/CNS axis label: support CTX with local-support face targets and CNS with a singleton extreme definite-order point have zero gap; stochastic CTX with the uniform CHSH target and CNS with `W_sep` have positive gap. T14's independence is unaffected because the four witnesses differ in feasibility status, not in target type.

*Proof.*
(1) W8-D Theorem 2 and W9-D Theorem 1(2); the `𝔹` join statement follows from Theorem 2(3): `Φ(A)=⋁_{x∈A}c(\delta_x)` has local support `S_U` iff every `x∈A` has `r_U(x)∈S_U` for all `U`, iff `A⊆X_C`, and a nonempty finite such `A` exists iff `X_C≠∅`; then `Def∩ΓQ=Φ(X_C)` because every element of `Def` is a join of deterministic behaviors (all in `ΓQ` iff all in `X_C`).
(2) `p=1/16` calculation: each context-outcome cell is matched by exactly 4 of the 16 assignments, so `(Ap)_{ij}(a,b)=4/16=1/4`. No deterministic assignment has uniform pair marginals (a deterministic assignment gives `0/1` tables; lab enumerates all 16 and checks none equals `M_u`). `M_u∈Def` since it is the image of the distribution `p=1/16`; the singleton target `ΓQ={M_u}` (the model determines all local sections because every local table is a marginal of it) contains no deterministic behavior, so `ΓD_Q=∅`. Theorem 1(4) gives the defect.
(3) `W_sep=½W(1,0)+½W(0,1)` is an exact identity in the declared Pauli basis (lab). `W(1,0)`, `W(0,1)` are valid definite-order processes (W9-D Theorem 4(2)–(4)). `W_sep` is not in either one-way cone by W9-D Theorem 4(3), hence not in `Comb`; so `ΓD_Q=∅` while `W_sep∈Def∩ΓQ`. `W_OCB` infeasibility is W9-D Theorem 4(4).
(4) Combine (1)–(3) with Theorem 2(5) and the definition of face; a singleton `{q}` is a face of `ΓP` iff `q` is an extreme point of `ΓP`, which fails for the interior/non-extreme points `M_u` and `W_sep`. T14 statuses are the W9-D §8 table (unchanged). ∎

**Lab verification.** `results.json -> chsh_affine_solvability`: `uniform.dirac_compatible_count=0`, `uniform.feasible=true`, `quantum.feasible=false`, `quantum.CHSH_violates_det_bound=true`, `same_full_support=true`. `results.json -> cns_affine`: `sep_decomposition_matches=true`, `separable_nonnegative_barycentric=true`, `ocb_signed_decomposition_matches=true`, `ocb_barycentric_has_negative_component=true`, `diamond_violated=true`, `p_succ_gt_3_4=true`, `support_equal=true`. `results.json -> parity_face`: `global_sections=0`, `local_model_compatible=true`, `separator_gap=1`. (`W_sep∉Comb` uses W9-D Theorem 4(3) inherited; the lab checks the nonzero `T_1,T_2` coefficients and the exact mixture identity.)

---

## 6. Theorem 4 — Affine-solvability no-go for common linear/cohomological unification

**Theorem 4. [D]/[L]**
Work in the declared classes of D12 (finite `ΓD`, `R=ℝ≥0`). Let `J` be any affine-solvability-factorable invariant (D12), i.e. `J(𝒟,q)=F(rank L, cons(q), dim S(q))`. Then:

1. **(CTX axis)** In the CHSH stochastic-CTX comparison datum (`L=A:R^{16}→R^{16}` the pair-marginal map), the feasible target `q_+=M_u` and the infeasible target `q_-=M_q` have identical affine-solvability data:
   \[
     \operatorname{rank}L=9,\quad \mathrm{cons}(q_\pm)=1,\quad \dim S(q_\pm)=16-9=7,
   \]
   yet `M_u∈Def` (witness `p=1/16`) and `M_q∉Def` (CHSH separator `2√2>2=max_{\det}`). Hence `J(𝒟,M_u)=J(𝒟,M_q)` and `J` cannot decide stochastic feasibility in this class.
2. **(CNS axis)** In the declared 3-point definite-order restriction `X_3={W(0,0),W(1,0),W(0,1)}` of the two-lab class (coefficient coordinates in the `(I,T_1,T_2)` subspace), `L:R^3→R^3` is invertible (`rank L=3`). The targets `q_+=W_sep` and `q_-=W_OCB` are both consistent with unique signed affine solution (`dim S=0`), yet
   \[
     W_{\rm sep}=\tfrac12 W(1,0)+\tfrac12 W(0,1)
   \]
   has nonnegative weights (so `W_sep∈conv(X_3)⊆Def`), while the unique barycentric coordinates of `W_OCB` with respect to `X_3` are
   \[
     W_{\rm OCB}=(1-\sqrt2)\,W(0,0)+\tfrac{1}{\sqrt2}\,W(1,0)+\tfrac{1}{\sqrt2}\,W(0,1),
   \]
   whose first weight `1-\sqrt2<0`; so `W_OCB∉conv(X_3)` (and, in the full definite-order class, `W_OCB∉Def` by W9-D Theorem 4(4)). Hence the two targets have identical `(rank L, cons, dim S)=(3,1,0)` and opposite feasibility, so `J` cannot decide CNS feasibility in this class.
3. **(Consequence)** No invariant factoring only through the affine-solvability structure of the linear comparison system (rank, affine consistency, affine solution-space dimension—equivalently the degree-zero linear-algebra data of `c`) can be complete for either axis, let alone for both. Any complete common obstruction theory outside this declared class must use data that distinguishes a nonnegative solution from a signed solution—i.e. **positive-cone/magnitude/convex-boundary data**. The Farkas strict separator `Sep` of W9-D Theorem 2 (or, over `𝔹`, the forbidden-event cover of W6-F Theorem 2(3)) is such a datum.

*Proof.*
(1) `rank A=9` and `dim S(q)=16−9=7` for any consistent target (lab). `M_u=A(1/16,...,1/16)` so consistent and feasible. `M_q` is a compatible no-signalling local model (a convex combination of the 16 deterministic tables with signed coefficients in the affine hull; lab solves `∑λ_s det_s=M_q, ∑λ_s=1` consistently), hence `Lp=M_q` is linearly consistent with solution dimension 7; but for any `p≥0` with `Ap=M_q`, the CHSH functional `S` would satisfy `S(M_q)=∑_s p_s S(det_s)≤max_s S(det_s)=2`, contradicting `S(M_q)=2√2>2`. So `M_q` is infeasible; `J` is constant on the pair.
(2) The three points `W(0,0)=(1,0,0)`, `W(1,0)=(1,1,0)`, `W(0,1)=(1,0,1)` in `(I,T_1,T_2)` coefficient coordinates are linearly independent (`rank 3`), so barycentric coordinates are unique. The displayed nonnegative and signed decompositions are exact identities (lab), with weights summing to 1 in the signed case (`(1−√2)+1/√2+1/√2=1`). Thus both systems `Lp=q` are consistent with unique solution (`dim 0`), one nonnegative and one not; `J` cannot distinguish. The full-class infeasibility of `W_OCB` is W9-D Theorem 4(4) (diamond `|a|+|b|≤1`); the 3-point computation exhibits the affine-solvability/cone gap concretely in a declared finite subset.
(3) Combine (1)–(2) with D12; the last sentence names the class of data excluded. ∎

**Lab verification.** `results.json -> chsh_affine_solvability`: `rank_A=9`, `affine_rank_differences=8`, `linear_solution_dim=7`, `affine_solution_dim=7`, `same_affine_solvability_data=true`, `uniform.feasible=true`, `quantum.feasible=false`, `quantum.CHSH_violates_det_bound=true`, `det_CHSH_values=[-2,2]`. `results.json -> cns_affine`: `rank_definite_points=3`, `sep_decomposition_matches=true`, `ocb_signed_decomposition_matches=true`, `ocb_weight_sum_is_one=true`, `separable_nonnegative_barycentric=true`, `ocb_barycentric_has_negative_component=true`, `same_affine_solvability_data=true`, `support_equal=true`, `diamond_violated=true`.

**Scope qualification.** The no-go is for the declared affine-solvability-factorable class only. It does **not** say that no richer linear invariant (e.g. the actual vector configuration, a magnitude-sensitive functional, a sheaf cohomology with non-affine coefficients) can decide; it says the affine rank/consistency/dimension data do not. W9-D's homotopy-invisibility theorem (Theorem 2(5)) separately rules out invariants of the homotopy type of the nonempty convex pair `(ΓP,Def)`; W9-D Theorem 5 rules out support/Čech and proper-reduction factorable invariants in its declared classes.

---

## 7. T14 independence preserved

T14 Theorem 3's four witnesses remain valid with the same verification status as W9-D §8; no latent space or definite presheaf is identified.

| T14 witness | `CTX` | `CNS` | W10-D verification |
|---|---|---|---|
| Single-lab Mermin square + trivial one-lab process | yes | no | lab: Mermin `0/512` global sections; one-lab order trivial |
| OCB process, single context per party | no | yes | single context gives a global value section; `W_OCB` infeasible (`diamond_violated`, `p_succ>3/4`) |
| Diagonal/pinched definite-order process | no | no | classical global section; `W_pinch=W(1/\sqrt2,0)` in `A≼B` (W9-D Theorem 4) |
| Tensor product of Mermin and OCB | yes | yes | inherited T14 Theorem 3(4); restriction to factors (not recomputed) |

The four `(CTX,CNS)` profiles `(T,F),(F,T),(F,F),(T,T)` remain pairwise distinct (lab `t14_independence=true`).

---

## 8. ALT-E status and declared alternative-class boundary

**ALT-E remains absent.** This lane did not construct the independent outside-the-convex-paradigm framework ALT-E; no ALT-E framework is claimed or may be cited. The presheaf-level adjunction/duality developed here is a *unification branch inside* the operational-convex representation paradigm, strictly extending W7-C/W8-D/W9-D, not an outside-convex alternative with fresh primitives.

**Declared alternative-class impossibility (possibility-only / weight-free frameworks; inherited pairs, repackaged).** Combined with W9-D Theorem 5:
- In the CHSH scenario, `M_u` (noncontextual, feasible) and `M_q` (contextual, infeasible) have identical **full support presheaves** (`support_full=true` for both; all entries positive). Hence any alternative framework whose primitive semantics factors through local support/possibility data (no magnitudes) cannot decide stochastic CTX.
- In the declared two-lab process class, `W_sep` (causally separable, feasible) and `W_OCB` (causally nonseparable, infeasible) have identical Hilbert–Schmidt support `{I,T_1,T_2}` and identical proper-lab reductions (`I^{A_1A_2}`, `I^{B_1B_2}`). Hence any framework factoring through the unweighted HS support pattern or proper reductions cannot decide CNS.
- Therefore a purely set/relation/possibility-valued ("weight-free") alternative framework—outside or inside the convex paradigm—cannot be complete for both axes in these declared classes. **This is not a proof that ALT-E is impossible**: an outside-convex framework could carry magnitudes, an order/cone-like primitive, or other non-affine structure (the affine-solvability no-go of Theorem 4 already shows any complete framework must carry some positivity/cone/magnitude-sensitive structure). ALT-E is not constructed, and its status remains **absent**.

**T14 O2 status.** Remains open. This lane supplies a presheaf-level adjunction/kernel operator, target-family duality/exactness, positive-defect witnesses at both axes, and an affine-solvability no-go; it does not supply a common sheaf cohomology, a natural equivalence of the CTX and CNS application categories, or a latent-space identification.

---

## 9. Evidence ledger

### 9.1 Local files read this pass
`DIRECTION.md` (full, first action); `notes/computation_as_spacetime/wave10/WAVE10_BRIEF.md` (full); `notes/computation_as_spacetime/wave9/W9-D_common_ctxt_cns_or_alt_e.md` (full); `notes/computation_as_spacetime/wave8/W8-D_common_obstruction_or_alt_e.md` (read through §6.1 and §§1–5); `notes/computation_as_spacetime/wave7/W7-C_ctxt_cns_or_alt_e.md` (full through §11); `notes/computation_as_spacetime/wave6/W6-F_unified_or_ALT_E.md` (full); `notes/computation_as_spacetime/wave5/T14_nonclassical_bridge_functorial.md` (full through §4); `notes/computation_as_spacetime/wave10/ORCHESTRATION_LOG.md`; `notes/computation_as_spacetime/wave9/SYNTHESIS_WAVE9.md` (grep excerpts for W9-D/ALT-E/open items). No prior file was modified.

### 9.2 Primary sources this pass
1. **[P]** S. Abramsky, S. Mansfield, R. S. Barbosa, "The Cohomology of Non-Locality and Contextuality," *EPTCS* **95** (2012), pp. 1–14; arXiv:1111.3620v2. Fetched abstract this pass (`https://arxiv.org/abs/1111.3620`): Čech cohomology on an abelian presheaf from the support; the obstruction class vanishes if a global section exists; non-vanishing is a sufficient but not necessary condition for contextuality. Used only as prior-art/scope boundary for the cohomological comparison; not a load-bearing theorem here.
2. **[W9-D inherited primary trail]** Oreshkov–Costa–Brukner (arXiv:1105.4464v3) process conditions/allowed terms/causal separability Eq. (6)/protocol values; Atserias–Kolaitis (arXiv:2009.09488v1) positive-semiring local-to-global theorem; Mermin PRL 65:3374 Eq. (4); Vorob'ev 1962; BFMY 1983; Abramsky–Brandenburger arXiv:1102.0264v7; Carù arXiv:1701.00656. Not re-fetched this pass; W9-D/W8-D primary locators inherited.
3. **[Standard prior art, no novelty claimed]** Galois connections and kernel/closure operators; Farkas/Hahn–Banach strict separation (W6-F ORF523 Lecture 5 locators inherited); affine-hull membership vs nonnegative convex-hull membership (web search leads: University of Illinois CS586 notes `courses.grainger.illinois.edu/cs586/sp2022/main.pdf#page=35`, Columbia optimization book `math.columbia.edu/department/pinkham/Optimizationbook.pdf#page=293`; snippets only, not load-bearing; the elementary distinction is proved directly in Theorem 4); presheaf/sheaf contextuality cohomology (AMB arXiv:1111.3620). No priority claim is made.

### 9.3 Web searches this pass (leads only)
One `web_search` batch (3 queries): (i) Galois connection/kernel operator convex subsets/polar dual; (ii) Farkas lemma nonnegative solution vs affine solvability/convex hull/affine hull; (iii) presheaf cohomology contextuality convex coefficients obstruction. Leads: nLab Galois connection; Harvard BMI semidefinite background (bipolar theorem); UIUC CS586 and Columbia LP notes (affine vs convex hull); AMB arXiv:1111.3620; Abramsky–Barbosa–Kishida–Lal–Mansfield "Contextuality, Cohomology and Paradox" (pure.ed.ac.uk PDF, fetch failed DNS). Only the AMB abstract was fetched; search snippets are not evidence. No load-bearing novelty claim rests on search results.

**Novelty qualification.** Galois connections, kernel/closure operators, Farkas/Hahn–Banach separation, affine-vs-convex hull membership, sheaf-theoretic contextuality, the parity/Mermin/CHSH/OCB witnesses, the CNS diamond/same-support results (W9-D), and face-target saturation (W8-D) are established prior art or prior-wave results. The derived content of this note is the presheaf-level adjunction/target-family duality packaging, the exactness/extreme-point theorem, the positive-defect witnesses at stochastic CTX and CNS establishing the target-geometric nature of the face/fiber split, and the affine-solvability no-go pairs; no priority claim is made.

---

## 10. Files, validation, and commands

**Created (only new Wave-10 files; no prior files modified; no commit; no staged files).**
- `notes/computation_as_spacetime/wave10/W10-D_common_ctxt_cns_or_alt_e.md` (this note).
- `experiments/computation_as_spacetime/wave10/W10_D_common_ctxt_alle/experiment.py`
- `experiments/computation_as_spacetime/wave10/W10_D_common_ctxt_alle/check.py`
- `experiments/computation_as_spacetime/wave10/W10_D_common_ctxt_alle/tests/test_w10_d.py`
- `experiments/computation_as_spacetime/wave10/W10_D_common_ctxt_alle/results.json`
- `experiments/computation_as_spacetime/wave10/W10_D_common_ctxt_alle/README.md`

**Commands run (from the lab directory).**

```bash
python3 experiment.py
python3 check.py
python3 -m unittest tests/test_w10_d.py -v
```

**Results.**
- `experiment.py`: exit 0; writes deterministic `results.json` (5,943 bytes; SHA-256 `bae82a8055a394f1894799270d75ed402800464f8ea711f951b0e2b7529ceb2c`; two runs gave the same hash); `all_checks_pass=true` (29/29 flags).
- `check.py`: exit 0; `CHECK OK` (independent exact recomputation of CHSH ranks/feasibility/CHSH value, CNS identities/weights/diamond/p_succ/support, parity, Mermin, T14 profiles, no-float scan).
- `unittest`: 4/4 pass (~0.16 s).
- Exact arithmetic only (`int`/`Fraction`/`Q(√2)`); stdlib only; no floats in `results.json`.

---

## 11. Residual risks and explicit `[O]` items

1. **Scope of the common structure.** The presheaf-level adjunction `Φ⊣Ψ` is a formal Galois/kernel structure on W9-D's comparison datum; it is not a common sheaf cohomology, not an equivalence of CTX/CNS application categories, and not a latent-space identification. It does produce exact non-tautological consequences (target-family separation duality, face-target saturation, exactness criterion, positive-defect witnesses, affine-solvability no-go). T14 O2 remains open; **ALT-E remains absent**.
2. **Scope of the affine-solvability no-go.** The theorem is restricted to invariants factoring through `(rank L, cons, dim S)` in the declared finite `ΓD`, `R=ℝ≥0` class. It does not rule out magnitude-sensitive invariants, vector-configuration invariants, or cohomology theories with richer coefficients; it only excludes the degree-zero affine-linear-solvability class. The CNS pair uses a declared finite 3-point restriction `X_3` for the affine-solvability calculation; full-class infeasibility of `W_OCB` is W9-D Theorem 4(4) (diamond) with the OCB primary bound inherited, not rederived here.
3. **Positive-defect witnesses.** `W_sep∉Comb` uses W9-D Theorem 4(3)'s one-way-cone characterization (supplied Pauli basis, declared two-lab class); the lab checks the exact mixture identity and nonzero `T_1,T_2` coefficients, not the full PSD/cone derivation. The CHSH `M_q` separator uses exact `Q(√2)` arithmetic and the 16 deterministic assignments; the quantum correlations are the declared CHSH model (W8-D/W9-D primary trail). The support identity (`support_full`) is computed from the strict positivity of the exact entries.
4. **Face-target saturation.** The proof is for `R=ℝ≥0` faces of `ΓP` and `𝔹` support face targets; general `R`-convex subalgebras may not satisfy the face property. The feasible zero-gap face example on a tree is inherited from W8-D/W9-D, not recomputed in this lab (the lab recomputes the infeasible parity face target and the compatible local model).
5. **Prior-art overlap.** Galois connections, kernel operators, Farkas separation, affine-vs-convex hull membership, sheaf contextuality, CHSH/OCB/Mermin/parity witnesses, W9-D's diamond/same-support, and W8-D's face-target saturation are prior art/prior waves; no novelty is claimed for them. The exact target-family duality/exactness presentation, the positive-defect witnesses at both axes, and the affine-solvability no-go pairs are the derived packaging; no priority claim is made.
6. **No physical/generativity claim.** No geometry, dimension, curvature, Lorentzian, quantum-gravity, agency, selection, or sustained-computation necessity claim; neither CTX nor CNS is claimed necessary for sustained generative computation; no claim of program completion.

---

*End of W10-D note. ALT-E remains absent. No common cohomology or latent-space identification is claimed. T14 independence and finite witnesses are preserved. No prior file was modified; no commit; no staged files.*
