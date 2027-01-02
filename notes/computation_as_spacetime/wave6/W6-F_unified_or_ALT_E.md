# Wave-6 W6-F — Realization Geometry of Nonclassical Obstructions: a Partial Realization-Geometry Packaging of CTX and CNS (face vs. fiber modes; T14 separation preserved)

*Wave-6 theory lane W6-F. No physical, quantum-gravity, curvature, agency, selection, or novelty claim is made. This lane pursued the partial realization-geometry packaging branch, not the ALT-E branch; ALT-E remains absent and is not claimed. No common cohomology, categorical functor or identification of latent spaces is constructed.*

**Evidence tags.** **[P]** primary text fetched/read in this pass with locator stated; **[P-A]** abstract or partial primary text fetched in this pass; **[W4]/[W5]/[T14]/[ALT-*]** prior lane read in this pass, primary trail inherited; **[D]** definition, theorem, proof, counterexample, or exact computation of this note; **[O]** unresolved. No novelty is claimed for convex duality/Farkas separation, sheaf-theoretic contextuality, Mermin's square, causal nonseparability, causaltopes/causal fractions, or the "failure-to-glue" framing of indefinite causal order. The derived packaging here is the realization-geometry face/fiber taxonomy, the **zero-convexification lemma** for value-support (face) constraints, the **shared separation theorem** (a common finite convex-feasibility certificate form, not a cohomological/categorical unification), and the explicit exact finite witnesses (including a linear Mermin support inequality and a rational 488-point Baumeler–Wolf separator).

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** The program separates observable behaviour/interventions, causal realization, and mathematical representation, and asks which structures are required for coherent, extended, generative computation. Wave-5 T14 separated two nonclassical failure modes: **CTX** (no global Boolean/value section gluing a compatible family of local sections) and **CNS** (a valid process outside the convex hull of definite-order combs). It proved their logical independence and argued that no set-valued order sheaf can replace the convex layer; a genuine unified obstruction theory remained `[O]` (T14 §5, O2). W6-F asks whether CTX and CNS admit a common exact obstruction theory *beyond* that separation, without identifying them by definition. The answer obtained below is a **partial common convex-feasibility packaging** with an exact face/fiber dichotomy; it preserves T14's separation and constructs no common cohomology or categorical functor.
2. **Alternatives / assumptions held open.** We considered (i) a common sheaf cohomology/Čech class; (ii) an operational test-statistic reduction (ALT-G style); (iii) a common convex-feasibility/dual-certificate theory; (iv) producing the absent fresh alternative ALT-E. We did not obtain a common cohomology or a single set-valued sheaf for both (consistent with T14). We adopt (iii) as a **partial** unification at the level of realization geometry and exact duality. Scope: finite latent sets `X` and finite-dimensional real constraint spaces for the exact theorems; finite context sites with Boolean/support local sections for CTX; finite-dimensional/classical process classes for the exact CNS witness, with quantum process-matrix statements cited from T14/W4 rather than re-derived. No primitive global clock, supplied geometry, metric, lattice, dimension, or physical substrate is introduced.
3. **What counts as advance, boundary, failure.** Advance (partial packaging only): a shared finite convex-feasibility schema in which both CTX (at its Boolean/support layer) and CNS are failures of the realization-intersection test `K∩C≠∅`, with complete separating certificates, PLUS a proved **dichotomy** that preserves T14's distinction: face targets have zero convexification gap (Dirac/extreme realizations suffice), singleton fiber targets can have positive convexification gap (genuine mixtures required). This is not a common cohomology, natural transformation or identification of latent spaces; it does not count as closing T14 O2 or as an ALT-E replacement. Boundary: an exact finite Mermin support inequality and a rational finite 3-party CNS separator; a theorem that support obstructions cannot be repaired by mixing. Failure would be: claiming CTX and CNS are the same predicate, or defining the common schema so abstractly that it gives no new checkable consequence or loses the face/fiber difference.
4. **Avoiding proxy progress.** No count of theorems/tests is offered as progress. The load-bearing content is (a) the shared separation theorem/schema and exact face/fiber dichotomy, (b) the zero-convexification/Dirac lemma, (c) the explicit exact inequalities/separators, and (d) the precise statement of what remains un-unified (no common cohomology, mixed targets, infinite-dimensional extensions). The lab is a verification instrument, not the result.
5. **Unresolved / redirection.** A single cohomological or categorical obstruction theory containing both axes is not constructed (`[O]`). The packaging below is partial realization geometry, not a unified obstruction theory in the cohomological/categorical sense. Mixed targets (neither product of faces nor singleton fiber), infinite-dimensional/C*-algebraic or non-polytopal convex process spaces, and a functorial/natural-transformation link between the CTX and CNS categories remain open. Neither CTX nor CNS is claimed necessary for sustained computation; the discovery here does not redirect the generativity objectives of W6-B/C/D.

## 1. What is and is not unified (summary)

T14 established that CTX and CNS are logically independent obstructions of different categorical type: set-valued value-sheaf gluing versus convex-hull non-membership. This note shows they sit inside one *shared* finite convex-feasibility problem (a partial realization-geometry packaging, not a common cohomology or functor):

> Given a finite (or compact) set `X` of latent global realizers, a linear observation `a: X → V` into a finite-dimensional vector space, and a closed convex constraint set `C ⊆ V`, ask whether `conv(a(X)) ∩ C ≠ ∅`.

Three facts make this non-vacuous and non-collapsing:

1. **Shared separation schema (Theorem 1).** Infeasibility in *both* modes is exactly the existence of a strict separating functional `ℓ`:
   `max_{x∈X} ℓ(a_x) < min_{c∈C} ℓ(c)`.
   In this declared finite packaging, both CTX and CNS infeasibilities are certified by a strict separating functional of the same form. For CTX this is the support-layer obstruction expressed as a linear functional of local distributions (equivalently the 0/1 cover certificate of Theorem 2(3)); for CNS it is the convex separator. This is a shared certificate *form* at the level of finite convex feasibility—not an identification of a set-sheaf object with a convex phenomenon, not a natural transformation between the CTX and CNS categories, and not a common cohomology; the face/fiber dichotomy of Theorem 4 preserves T14's separation.
2. **Face mode (CTX) has zero convexification gap (Theorem 2).** When `C` is a product of faces of local simplices (`C = ∏_U Δ(S_U)`), feasibility is equivalent to the existence of a single **Dirac/global section** `x∈X` with `a_x∈C`. Hence stochastic mixing cannot repair support non-gluing; every face obstruction has a finite **0/1 cover certificate** by forbidden local events.
3. **Fiber mode (CNS) can have positive convexification gap (Theorem 3).** When `C={w}` is a singleton, `w∈conv(a(X))` may hold with no `a_x=w`; genuine mixtures are needed. The exact witness `X={0,1}`, `a=(0,1)`, `w=1/2` proves strictness. The Baumeler–Wolf process `E_det1` supplies an exact rational CNS witness in a declared classical 3-party process class, with an explicit separating game functional (`1 > 5/8` on 488 total-order deterministic environments; general predefined-order bound `3/4` from the primary source).

Thus the packaging is shared at the certificate/duality level only; the axes are preserved by the proved **face-vs-fiber dichotomy** and are not collapsed by definition. No common sheaf cohomology, no natural transformation between the CTX and CNS categories, and no identification of latent spaces is claimed or constructed. The account is a partial realization-geometry packaging rather than a genuine unified obstruction theory in the cohomological/categorical sense.

## 2. Definitions

### 2.1 Realization datum

**D1 (finite realization datum).** A finite realization datum is a quadruple
\[
  \mathcal R=(X,V,a,C),
\]
where `X` is a finite set of **latent global realizers**, `V` is a finite-dimensional real vector space, `a: X→V` is a map (write `a_x:=a(x)`), and `C⊆V` is a nonempty closed convex **constraint set**. Write
\[
  K:=K(\mathcal R):=\operatorname{conv}\{a_x:x\in X\}
   =\Bigl\{\sum_{x\in X}p_x a_x: p\in\Delta(X)\Bigr\}.
\]
Say `\mathcal R` is **realizable** iff `K ∩ C ≠ ∅`. For compact convex latent sets (as in the process case) replace `Δ(X)` by Borel probability measures and `K` by the closed convex hull of `a(X)`; the finite theorems below use finite `X`.

**D2 (face mode / CTX support datum).** A finite **value-support datum** consists of a finite family of contexts `\mathscr U`, finite local outcome spaces `Y_U`, nonempty allowed local support sets `S_U⊆Y_U`, and a finite set `X` of global assignments with restriction maps `r_U:X→Y_U`. Set
\[
  V=\prod_{U\in\mathscr U}\mathbb R^{Y_U},\qquad
  a_x=(\delta_{r_U(x)})_{U\in\mathscr U},\qquad
  C=\prod_{U\in\mathscr U}\Delta(S_U).
\]
This is the finite Boolean/support layer of T14's CTX (§2.1): a global section is an `x∈X` with `r_U(x)∈S_U` for all `U`. If local probability models `d=(d_U)` are prescribed as well, the constraint is the singleton `C={d}` (a fiber-mode problem, not the support/value layer treated as CTX here).
When `X` is the set of all global valuations on the measurement variables (e.g. `{±1}^9` in Mermin), feasibility is exactly the existence of a global section; compatible local sections define a well-defined global valuation because overlaps are shared variables.

**D3 (fiber mode / CNS datum).** Let `V` be a declared finite-dimensional process/behaviour space and let `X⊆V` be a declared set of definite-order realizers (e.g. `X=\mathrm{Comb}(V_{\rm labs})` in T14's notation, the union over declared definite orders of definite-order combs/processes). Put `a_x=x` and `C={W}`. Then
\[
  K\cap C\neq\varnothing
  \iff W\in\operatorname{conv}(\mathrm{Comb})
  \iff \neg\,\mathrm{CNS}(W),
\]
so CNS is precisely infeasibility of a singleton-fiber realization datum. A finite exact witness may replace `X` by the finite extreme deterministic realizers of a declared finite process class; the relation to the full class must then be stated separately (we do so for Baumeler–Wolf in §7.3).

### 2.2 Two target types

- **Face target:** `C=∏_U Δ(S_U)` is a product of faces of local probability simplices.
- **Fiber target:** `C={w}` is a singleton (or, more generally, a prescribed point/affine slice).

The taxonomy retains the T14 distinction as a difference of target geometry, not as a difference of background definitions.

## 3. Theorem 1 — shared separation theorem (common certificate form)

**Theorem 1 (exact common certificate). [D; standard strict separation]**
Let `\mathcal R=(X,V,a,C)` be a finite realization datum with `X` finite, `C` nonempty closed convex, and `K=\operatorname{conv}\{a_x\}`. Then exactly one holds:

1. `\mathcal R` is realizable: `K∩C≠∅`.
2. There exists a linear functional `ℓ∈V^*` such that
   \[
     \max_{x\in X}\ell(a_x) \;<\; \inf_{c\in C}\ell(c).
     \tag{CS}
   \]
Moreover, if `K∩C=∅` then (CS) holds with a strict positive gap; if `X` and the data defining `C` are rational (finite rational `a_x` and polyhedral `C`), a rational separator `ℓ` exists. Conversely, any `ℓ` satisfying (CS) certifies non-realizability.

*Proof.* `K` is a compact convex polytope (finite convex hull). `C` is nonempty closed convex; if `K∩C=∅`, strict hyperplane separation of a compact convex set from a disjoint closed convex set gives `ℓ` and `β` with `ℓ(z)<β<ℓ(c)` for all `z∈K`, `c∈C` (ORF523 Lec5 Theorem 2, p. 2 [P]). Since `K` is compact and `ℓ` linear, `max_{z∈K}ℓ(z)=max_{x∈X}ℓ(a_x)<β≤inf_Cℓ`. Conversely, if (CS) holds, every `z∈K` is a convex combination of `a_x`, so `ℓ(z)≤max_xℓ(a_x)<inf_Cℓ≤ℓ(c)` for all `c∈C`; hence `z∉C`. For rational polyhedral data, linear programming/Farkas duality over `\mathbb Q` yields a rational basic-dual solution (ORF523 Lec5 Theorem 3, p. 5; Farkas variant Lemma 1, p. 9 [P]). ∎

**Consequence.** Both CTX and CNS are special cases of (CS). The difference between them is now entirely in the target type `C` (face product vs singleton), not in the existence of a common certificate form.

## 4. Theorem 2 — face mode: zero convexification gap, Dirac sufficiency, cover certificates

**Theorem 2 (face-mode exactness). [D]**
Let `\mathcal R` be the value-support datum of D2 with all `S_U` nonempty. Let
`X_C:={x∈X: r_U(x)∈S_U for all U}`. Then:

1. `\mathcal R` is realizable iff `X_C≠∅`, i.e. iff there exists a global section.
2. The set of feasible distributions
   \[
     \Delta_{\mathcal R}
     :=\{p\in\Delta(X): A p\in C\},
     \qquad
     (Ap)_{U,y}:=\sum_{x:r_U(x)=y}p_x,
   \]
   equals the face `\Delta(X_C)` of `\Delta(X)` spanned by `{δ_x:x∈X_C}`. In particular every feasible `p` is supported on `X_C`, and if feasible then a Dirac point `δ_x` is feasible.
3. If `X_C=∅`, then the forbidden local events
   \[
     F:=\{(U,y): y\in Y_U\setminus S_U\}
   \]
   cover `X`: every `x∈X` violates at least one `f∈F`. The 0/1 functional
   \[
     \ell_F(d):=-\sum_{(U,y)\in F}d_U(y)
   \]
   satisfies
   \[
     \max_{x\in X}\ell_F(a_x)=-\min_{x\in X}\#\{(U,y)\in F:r_U(x)=y\}\le -1
     <0=\min_{c\in C}\ell_F(c).
   \]
   Hence every face obstruction has a finite **cover certificate** (the forbidden local events cover `X`) and a strict separator with gap at least 1.
4. **Support invariance.** Feasibility depends only on the family `(S_U)` and the relative `(X,r_U)`, not on any positive weights or probability magnitudes. In particular, stochastic mixing of local distributions supported in `S_U` cannot repair an empty global section.

*Proof.* For `p∈Δ(X)`,
`Ap∈C` iff for every `U` and `y∉S_U`, `0=(Ap)_{U,y}=\sum_{x:r_U(x)=y}p_x`.
Since `p_x≥0`, this is iff `p_x=0` whenever `r_U(x)∉S_U` for some `U`, i.e. iff `p∈Δ(X_C)`. This proves (1)–(2) and (4). If `X_C=∅`, each `x` has some `r_U(x)∉S_U`, giving (3). For `c∈C`, each `d_U` is supported in `S_U`, so every `d_U(y)=0` for `y∉S_U`, hence `\ell_F(c)=0`. ∎

**Corollary 2.1 (stochastic parity is a face obstruction). [D; matches R1 §1.3]**
For the parity triangle (`XY`: `x=y`, `YZ`: `y=z`, `XZ`: `x≠z`), `X_C=∅` and `F` is the six forbidden pair events. The local pair distributions uniform on the allowed supports are supported in `C`; Theorem 2(2) says no global distribution `p` with these marginals exists. This recovers the exact signed/no-nonnegative parity computation of Wave-4 R1 §1.3 as an instance of the general zero-convexification lemma.

**Relation to T14.** T14's CTX is a failure of gluing of the value/support presheaf; Theorem 2 locates it as the **extreme-point/face** mode of realization geometry. The theorem does not claim distributional contextuality is a face phenomenon: prescribed local distributions are fiber targets (`C={d}`), where convexification can matter and where the known cohomology-insufficiency caveats apply.

## 5. Theorem 3 — fiber mode: barycentric realizability and convexification gap

**Theorem 3 (singleton-fiber exactness). [D]**
Let `X` be finite, `a:X→V`, `w∈V`, and `C={w}`. Then:

1. Realizable iff `w∈\operatorname{conv}\{a_x\}`; equivalently iff there are `p∈Δ(X)` with `\sum_x p_x a_x=w`.
2. If `dim V=d` and feasible, Carathéodory's theorem gives a feasible `p` with at most `d+1` nonzero atoms.
3. Infeasible iff there exists `ℓ` with `ℓ(w)>\max_{x\in X}\ell(a_x)` (Theorem 1).
4. **Positive convexification gap.** There exist finite data with `w∈\operatorname{conv}\{a_x\}` and no `x` with `a_x=w`: take `X={0,1}`, `a_0=0`, `a_1=1`, `w=1/2`. The unique feasible distribution is `p=(1/2,1/2)`; no Dirac is feasible. [D]

*Proof.* (1) is the definition of convex hull. (2) is Carathéodory. (3) is Theorem 1 with `C={w}`. (4) immediate: `1/2` is the midpoint of `0` and `1`, and equals neither atom. ∎

**Corollary 3.1 (no support predicate decides a fiber target). [D]**
On the same `X={0,1}`, `a=(0,1)`: `w=1/2` is feasible, `w=3/2` is infeasible; both are singleton targets with the same latent support and atoms. The separating functional for `w=3/2` is `ℓ=id`, giving `max_x ℓ(a_x)=1<3/2=ℓ(w)`. For `w=1/2`, no strict separator exists: for every `y∈\mathbb R`, `\max(0,y)\ge y/2`. Thus fiber feasibility is magnitude-sensitive and cannot be decided by the zero/support pattern alone.

## 6. Theorem 4 — face/fiber dichotomy and non-collapse

**Theorem 4 (mode dichotomy). [D]**
Within the finite realization scheme of D1:

1. **Zero convexification gap in face mode.** For every face target `C=∏_U Δ(S_U)` (D2), `K∩C≠∅` implies `\{x:a_x∈C\}≠∅` (Theorem 2(1)–(2)). The feasible measure set is a face of `Δ(X)`; no genuine mixture is ever needed to witness feasibility.
2. **Positive convexification gap in fiber mode.** For singleton targets, `K∩C≠∅` does not imply `\{x:a_x∈C\}≠∅`; exact witness in Theorem 3(4). A feasible fiber can require a genuine barycentric mixture.
3. **Certificate type separation.** Face-mode infeasibility always has a finite 0/1 cover certificate by forbidden local events (Theorem 2(3)); fiber-mode infeasibility has a real separator, and (Corollary 3.1) feasibility depends on magnitudes, so no purely support/cover predicate can decide general fiber targets.
4. **T14 independence is preserved, not collapsed.** The four combinations of T14 Theorem 3 remain distinct in this taxonomy: CTX∧¬CNS (parity/Mermin single-lab support vs trivial one-lab order fiber), ¬CTX∧CNS (single-context OCB process fiber vs total support), ¬CTX∧¬CNS (diagonal definite-order), CTX∧CNS (block product). The realization schema supplies a common *test and certificate form*, not an identification of the two predicates or of their latent spaces (valuations vs combs).

*Proof.* (1) Theorem 2(2); (2) Theorem 3(4); (3) Theorem 2(3) and Corollary 3.1. (4) inherited from T14 Theorem 3, with the interpretations above; the block-product witness preserves restriction of both face and fiber constraints factorwise. ∎

**Exact statement of non-collapse.** Face and fiber modes are not interdefinable by replacing weights with arbitrary convex mixtures, nor by enlarging `X` while keeping the same target type: the face mode is decided by the intersection of local supports and has a purely combinatorial cover certificate; the fiber mode is a convex-membership problem with a positive convexification gap already for two atoms. Conversely, the shared separation theorem shows both are instances of one exact dual-certificate schema. This is the limited sense in which the account is a **partial realization-geometry packaging** (a shared certificate form), not a collapse and not a unified obstruction theory in the sense of a common cohomological or categorical object.

## 7. Exact finite witnesses (computed in the W6-F lab)

Lab path: `experiments/computation_as_spacetime/wave6/W6_F_nonextensive/`.
All numbers below are exact integers/Fractions and were recomputed independently by `check.py`.

### 7.1 Parity triangle (CTX face mode)

- Global assignments `X={0,1}^3`, 8 assignments.
- Contexts `XY` (`x=y`), `YZ` (`y=z`), `XZ` (`x≠z`); allowed local supports each of size 2.
- Global sections: **0**.
- Forbidden local events: `2+2+2=6`; they cover all 8 global assignments (every assignment violates at least one forbidden event).
- Common separator inequality:
  \[
    \ell(d)=\Pr(x=y)+\Pr(y=z)+\Pr(x\ne z).
  \]
  On global Dirac assignments, `\ell\in\{0,2\}` so `\max_X\ell(a_x)=2`. On the face product, each term's event holds on every allowed local atom, so `\ell\equiv 3`; `\min_C\ell=3`. Strict gap `1`.
- Cover separator `\ell_F=-\sum_{F} d_U(y)` has `\max_X\ell_F(a_x)=-1` and `\min_C\ell_F=0`.

### 7.2 Mermin square (CTX face mode): explicit linear support inequality

Nine formal `±1` observables in a 3×3 grid; the six contexts are rows `R1,R2,R3` (product sign `+1`) and columns `C1,C2,C3` (product signs `+1,+1,-1`), matching Mermin 1990 Eq. (4), p. 3374 [P]. Each context has 4 allowed local sections out of 8.

- Global assignments `X={±1}^9`: **512** assignments. Global sections: **0** (Mermin product contradiction: product of the six context products is `1` for any valuation, while required signs multiply to `-1`).
- Forbidden local events: `6×4=24`; they cover all 512 assignments (min violations 1, max 5).
- Define for a global valuation `x` and context `U`:
  \[
    Z_U(x):=\prod_{i\in U}x_i.
  \]
  For a local context distribution `d_U`, let `E_{d_U}[Z_U]=\sum_{o}s_U(o)\,d_U(o)`, where `s_U(o)=\prod_i o_i`.
  The linear functional
  \[
    \ell_{\rm M}(d):=\sum_{U\ne C_3}\mathbb E_{d_U}[Z_U]\;-\;\mathbb E_{d_{C_3}}[Z_{C_3}]
  \]
  satisfies:
  - Over all 512 global Dirac assignments, `\ell_{\rm M}` takes values in `\{-4,0,4\}`; hence `\max_X\ell_{\rm M}(a_x)=4`.
  - On the face product `C`, every allowed local section has `s_U(o)=\operatorname{sign}(U)`; hence each expectation is fixed: `+1` for the five `+` contexts and `-1` for `C_3`. Thus `\ell_{\rm M}\equiv 5(1)-(-1)=6` on the whole face product, so `\min_C\ell_{\rm M}=6`.
  - Strict gap: `6-4=2`.
  This is an exact rational/integer **contextual inequality** certifying the support obstruction; it is a linearization of the product contradiction and is directly verifiable on the 512 assignments. The 24-event cover certificate gives the canonical 0/1 certificate (`\max_X\ell_F=-1<0=\min_C\ell_F`).

**Remark (novelty restraint).** The Mermin algebra, the product contradiction, and the face/support formulation are standard/prior (Mermin 1990; Abramsky–Brandenburger 2011; T14/W4). The particular linear inequality `\ell_{\rm M}` was not found stated verbatim in the sources checked; no priority claim is made.

### 7.3 Baumeler–Wolf deterministic process `E_det1` (CNS fiber mode): exact rational separator

Primary source: Baumeler–Wolf, arXiv:1507.01714v2, §IV.1 Eq. (97) (8×8 matrix), Eq. (98) (deterministic map), §V–VI Example 4 and Theorem 7 proof [P]. Convention used here: matrix rows index the environment return `I=(I_A,I_B,I_C)`, columns index the parties' fed-back outputs `O=(O_A,O_B,O_C)`, with `P(I|O)=E_{I,O}`. The published matrix is column-stochastic.

- **Deterministic map Eq. (98):**
  \[
    I_A=\bar O_B O_C,\qquad I_B=O_A\bar O_C,\qquad I_C=\bar O_A O_B.
  \]
  The lab checks that the Eq. (97) matrix has binary entries, all 8 columns sum to 1, and decodes to exactly this map.
- **Logical consistency.** For every triple of deterministic local operations `h_i:\{0,1\}\to\{0,1\}` (mapping received `I_i` to fed-back `O_i`), the total probability
  \[
    \sum_{I\in\{0,1\}^3}\mathbf 1\{f(h(I))=I\}
  \]
  equals **1**; all `4^3=64` triples have exactly one fixed point. This is the deterministic-operation total-probability condition of Baumeler–Wolf Theorems 2–3 [P]; the lab verifies it both via `f` and directly from the matrix.
- **Causal-game functional (Example 4).** With uniform inputs `a=(a_A,a_B,a_C)`, define the target guess vector
  \[
    g(a)=
    \begin{cases}
      (a_C,a_A,a_B), & \mathrm{maj}(a)=0,\\
      (\bar a_B,\bar a_C,\bar a_A), & \mathrm{maj}(a)=1.
    \end{cases}
  \]
  Under the fixed local strategy "parties forward their inputs to the environment and output the received environment value," the success probability for an environment `E` is the linear functional
  \[
    L(E)=\frac18\sum_{a\in\{0,1\}^3}E_{g(a),a}.
  \]
  The lab computes `L(E_{\rm det1})=1`.
- **Finite total-order deterministic class.** For each of the 6 total orders `p0<p1<p2`, deterministic environments satisfying `f_{p0}` constant, `f_{p1}` a function of `O_{p0}` only, `f_{p2}` a function of `(O_{p0},O_{p1})` only were enumerated. After deduplication there are **488** environments; all are logically consistent. Their `L` distribution is `{0:193, 1/8:192, 1/4:46, 3/8:30, 1/2:21, 5/8:6}`; hence
  \[
    \max_{E\in X_{\rm ord}}L(E)=\frac58\quad\text{(exactly),}\qquad L(E_{\rm det1})=1.
  \]
  Therefore `E_{\rm det1}\notin\operatorname{conv}(X_{\rm ord})`: `L` is a strict separator with gap `3/8` in the common schema (CS). `E_det1` is not itself in `X_ord`.
- **Broader predefined-order bound (primary).** Baumeler–Wolf Example 4 (Sec. VI) and the proof of Theorem 7 (Sec. V) show that any predefined causal order has some party not in the causal future of the others, yielding game success `\le 3/4` (HTML has no page numbers). Since any fixed local strategy's success cannot exceed the optimal ordered strategy bound, the same fixed functional `L` also satisfies `L(E)\le3/4<1` on all predefined-order processes as defined in that framework; thus `E_det1` is outside their procedurally defined definite-order polytope. The lab's 488-environment enumeration is an exact finite check of the sharper `5/8` bound on the total-order deterministic subclass; it does not re-derive the general DAG/stochastic bound (that is cited from the primary source).
- **Scope.** `E_det1` is a **classical/diagonal** deterministic process, a finite rational witness of CNS in a declared 3-party classical process class. Its diagonal process-matrix embedding is via the BW §II.4 classical-limit correspondence [P/W4], not re-derived here. No quantum, geometric, or physical claim is attached.

### 7.4 Common-schema table (all exact)

| Witness | Mode | `X` | `max_{x∈X}ℓ(a_x)` | `min_{c∈C}ℓ(c)` | gap |
|---|---|---:|---:|---:|---:|
| Parity triangle | face/CTX | 8 global assignments | 2 | 3 | 1 |
| Mermin square | face/CTX | 512 global assignments | 4 | 6 | 2 |
| BW `E_det1` | fiber/CNS | 488 total-order deterministic envs | 5/8 | 1 | 3/8 |
| Toy fiber `w=3/2` | fiber | `{0,1}` | 1 | 3/2 | 1/2 |
| Toy fiber `w=1/2` | fiber | `{0,1}` | no strict separator; feasible via midpoint | — | 0 |

All rows instantiate `(CS)` of Theorem 1.

## 8. Limits, what is not unified, and open items

**What is shared (partial common packaging).**
- Both CTX (after the Boolean/support probabilistic lift of D2) and CNS are instances of `K∩C≠∅` for a realization datum; both obstruction predicates are equivalent to existence of a strict separating functional `ℓ` of the same form (Theorem 1).
- Both have exact finite rational certificates in the finite/polyhedral case (cover certificate or separating functional).
- The face/fiber dichotomy (Theorem 4) locates *why* T14 found different categorical types within the two declared target types: face targets are extreme-point/Dirac problems with zero convexification gap; fiber targets are barycentric membership problems with possible positive gap.
- The face/fiber split is partly a choice of formalization: CTX is formalized here as the Boolean/support layer (`C=∏Δ(S_U)`); prescribed local distributions (distributional contextuality) become singleton-fiber targets and can have positive convexification gap. The dichotomy is a theorem about the two declared target types, not an intrinsic classification of all contextuality.

**What is not unified / not claimed.**
- **The schema alone is not the result.** `K∩C≠∅` is deliberately broad and by itself would be tautological; the load-bearing content is the exact duality of Theorem 1, the face collapse to Dirac points and 0/1 cover certificates (Theorem 2), the proved convexification-gap dichotomy (Theorem 4), and the exact finite inequalities/separators of §7. Generality without those consequences would be empty packaging.
- **No common sheaf cohomology.** No claim that a single Čech/abelian sheaf cohomology detects both; T14 §2.3's objection to set-valued order sheaves stands. The common object is a realization/duality scheme, not a cohomology theory.
- **No identification of latent spaces.** CTX uses global valuations/local supports; CNS uses convex sets of processes/combs. A natural transformation or category equivalence between these constructions is not constructed (`[O]`).
- **Mixed targets.** A general datum may have a target that is neither a product of faces nor a singleton (e.g. distributional contextuality with fixed local marginals plus support constraints, hybrid stochastic-possibilistic models). The face/fiber dichotomy covers the two pure modes; a full classification of convexification gaps for mixed `C` is open (`[O]`).
- **Infinite-dimensional/compact extensions.** The finite separation theorem is exact. For compact convex `X` and closed `C` in finite dimension, strict separation holds; for infinite-dimensional C*-algebraic or non-polytopal process spaces, topological hypotheses on `C`/`K` and strong duality require care; not proved here (`[O]`). The process-matrix comb set is not a finite polytope; the finite `E_det1` check is a declared classical subclass witness, not a finite-dimensional convex algorithm for general quantum process matrices.
- **T14 O2 status.** O2 ("unified obstruction theory containing both set-gluing contextuality and convex non-membership") is **partially addressed at the level of a shared finite convex-feasibility packaging** with an exact face/fiber dichotomy; it does **not** close T14 O2, does not construct a common cohomological/categorical obstruction theory, and is not an ALT-E replacement.
- **Generativity/physics.** Neither CTX nor CNS is claimed necessary for sustained generative computation; no geometry, dimension, curvature, Lorentz, quantum-gravity, agency, or selection claim.
- **ALT-E.** This lane did not produce the absent ALT-E framework; it pursued the partial realization-geometry packaging branch. ALT-E remains absent in the historical record and must not be cited.

## 9. Primary-source and prior-art evidence ledger

### 9.1 Local files read in this pass
`DIRECTION.md` (full, first action); `COMPUTATION_AS_SPACETIME_PROGRAM.md` (full); `notes/computation_as_spacetime/orientation.md`; `notes/computation_as_spacetime/wave6/WAVE6_BRIEF.md`; `notes/computation_as_spacetime/wave5/T14_nonclassical_bridge_functorial.md` (full); `notes/computation_as_spacetime/wave4/T4_quantum_observer_bridge.md` (full); `notes/computation_as_spacetime/wave4/T5_dynamic_obstruction.md` (full); `notes/computation_as_spacetime/wave4/R1_contextual_boundary.md` (full); `notes/computation_as_spacetime/wave3/T9_literature_verification_ledger.md` (full); `notes/computation_as_spacetime/wave3/ALT_FRAMEWORK_F.md` (full); `notes/computation_as_spacetime/wave5/ALT_FRAMEWORK_G.md` (full); `notes/computation_as_spacetime/wave4/ALT_FRAMEWORK_H.md` (full); `notes/computation_as_spacetime/wave3/ALT_FRAMEWORK_D.md` (full); `notes/computation_as_spacetime/wave5/SYNTHESIS_WAVE5.md` (grep excerpt confirming ALT-E absent); `notes/computation_as_spacetime/wave4/SYNTHESIS_WAVE4.md` (grep excerpt on missing ALT-E). No prior file was modified.

### 9.2 Primary sources fetched/read this pass

1. **[P] N. D. Mermin**, "Simple unified form for the major no-hidden-variables theorems," *Phys. Rev. Lett.* **65**(27), 3373–3376 (1990), DOI 10.1103/PhysRevLett.65.3373. Read full 4-page PDF: Peres/9-observable construction, six constraints Eq. (4) p. 3374, product of left sides `=1` vs right sides `=−1` (pp. 3374–3375). URL: https://cpb-us-e1.wpmucdn.com/blog.umd.edu/dist/0/196/files/2015/10/Mermin1990-2jvtdbh.pdf. Used for the Mermin sign pattern and product contradiction.
2. **[P] S. Abramsky, A. Brandenburger**, "The sheaf-theoretic structure of non-locality and contextuality," *New J. Phys.* **13**, 113036 (2011), arXiv:1102.0264v7. Read abstract and metadata via https://arxiv.org/abs/1102.0264: contextuality/non-locality correspond exactly to obstructions to global sections; maximal contextuality characterized by non-existence of global sections in the support. Detailed theorem locators (Thm 8.1 etc.) are inherited from T14/W4; not re-extracted here.
3. **[P] Ä. Baumeler, S. Wolf**, "The space of logically consistent classical processes without causal order," *New J. Phys.* **18**, 013036 (2016), arXiv:1507.01714v2. Read HTML https://arxiv.org/html/1507.01714v2: §II.1 Defs 1–3, Theorem 1; §II.3 Theorems 2–3 (total probability/non-negativity); §III–IV; §IV.1 Eq. (97) matrix and Eq. (98) map `I_A=\bar O_B O_C`, `I_B=O_A\bar O_C`, `I_C=\bar O_A O_B`; §V Definition 6 and Theorems 7–8; §VI Example 4 (three-party game, predefined-order bound `3/4`, perfect win with process). Used for `E_det1`, logical consistency conditions, and causal-game bound.
4. **[P] S. Gogioso, N. Pinzani**, "The Geometry of Causality," arXiv:2303.09017v2 (2023). Read abstract and HTML introduction/§2 opening via https://arxiv.org/abs/2303.09017 and https://arxiv.org/html/2303.09017v2: causaltopes, causal fraction, causal separability relative to arbitrary causal constraints, causal contextuality, companion papers "The Combinatorics of Causality" (arXiv:2206.08911) and "The Topology of Causality" (arXiv:2303.07148). **Closest prior art** for convex/polytope treatment of causal separability and causation-contextuality links; no novelty claimed for convex duality/fractions or causal contextuality. Our face/fiber dichotomy and CTX-support inequality are not claimed to appear there.
5. **[P] P. Ghose**, "Indefinite Causal Order from Failure-to-Glue: Contextual Semantics and Parametric Time," arXiv:2601.16494v1 (2026). Read HTML Part I https://arxiv.org/html/2601.16494v1, §§1–7: category of definite-order contexts, presheaf `Adm` into convex sets, Definition 6 global section, Proposition 1 ("guiding principle", not a theorem) identifying causal separability with globalisability and causal nonseparability with failure-to-glue; seven-valued classifier and Part II quantum-gravity/parametric-time discussion (not used). **Direct prior art for the "CNS as failure-to-glue of definite-order presheaf" framing**; no novelty claimed for that framing. Its Proposition 1 is explicitly a guiding slogan, not a proved convex-presheaf theorem; our separation theorem and exact face/fiber results are independent of it.
6. **[P] A. A. Ahmadi (scribe G. Hall)**, ORF 523 Lecture 5, Princeton University, "Separation of convex sets with hyperplanes; Farkas lemma; strong duality," 11 pp. URL: https://www.princeton.edu/~aaa/Public/Teaching/ORF523/ORF523_Lec5.pdf. Read full extracted text: Theorem 1 p. 1 (separation), Theorem 2 p. 2 (strict separation when one set compact, proof pp. 2–4), Corollary 1 p. 4 (point vs closed convex), Theorem 3 p. 5 (Farkas lemma), Farkas variant Lemma 1 p. 9. Used for Theorem 1; standard lecture-note source, not a claim of original attribution.

### 9.3 Inherited primary trails (not re-fetched)
- Oreshkov–Costa–Brukner, arXiv:1105.4464v3, and Araújo et al., arXiv:1506.03776v2: process matrices, causal separability, OCB game value, switch; primary locators in T14/W4. Used only as inherited context for CNS/T14 independence, not in lab computations.
- Abramsky–Brandenburger Thm 8.1/Prop. 3.1, AMB cohomology insufficiency, parity/Mermin support counts, OCB `(2+\sqrt2)/4` and `(4+\sqrt2)/8`: inherited from T14/W4/R1; not independently re-fetched in this pass beyond Mermin PDF and AB abstract.
- Vorob'ev 1962 / ALT-G: not re-read; parity triangle is elementary and no marginal-extension theorem is used.
- Ghose arXiv:2601.16494 was already flagged in T14 §6.3 as adjacent prior art; it is now read at Part I level.

### 9.4 Web searches this pass (leads only)
Three `web_search` calls: (i) "unified obstruction contextuality causal nonseparability process matrices"; (ii) "sheaf theory causal nonseparability process matrix global sections"; (iii) "contextuality and indefinite causal order unified framework"; then targeted queries for "The Geometry of Causality" Gogioso Pinzani, causal contextuality, `"contextuality" "causal nonseparability" arXiv`; then queries for Farkas/separation lecture notes and Abramsky–Brandenburger theorem. Searches located: Gogioso–Pinzani trilogy/causaltopes; Ghose arXiv:2601.16494; Abramsky–Barbosa–Searle "Combining contextuality and causality: a game semantics approach" arXiv:2307.04786 (abstract/metadata fetched: game semantics; prior art for causal/contextuality combination); ORF523 notes; other leads not used (e.g. causal-witness SDP papers, time-delocalized subsystem literature). None was used for a load-bearing statement unless listed in §9.2.

**Novelty qualification.** Convex duality, Farkas separation, sheaf contextuality, Mermin's square, Baumeler–Wolf processes, causal separability, causaltopes/causal fractions, and failure-to-glue formulations are prior art. The exact Mermin linear inequality `\ell_M`, the 488-point rational separator computation for `E_det1`, and the face/fiber dichotomy/zero-convexification lemma packaging were not found verbatim in the sources checked; no priority claim is made.

## 10. Files, validation, and commands

**Created (only new files; no prior files modified; no commit; no staged files).**
- `notes/computation_as_spacetime/wave6/W6-F_unified_or_ALT_E.md` (this note).
- `experiments/computation_as_spacetime/wave6/W6_F_nonextensive/experiment.py`
- `experiments/computation_as_spacetime/wave6/W6_F_nonextensive/check.py`
- `experiments/computation_as_spacetime/wave6/W6_F_nonextensive/tests/test_w6_f.py`
- `experiments/computation_as_spacetime/wave6/W6_F_nonextensive/results.json`
- `experiments/computation_as_spacetime/wave6/W6_F_nonextensive/README.md`

**Commands run from `/home/erikg/causal-fabric`.**

```bash
python3 experiments/computation_as_spacetime/wave6/W6_F_nonextensive/experiment.py
python3 experiments/computation_as_spacetime/wave6/W6_F_nonextensive/check.py
python3 -m unittest experiments/computation_as_spacetime/wave6/W6_F_nonextensive/tests/test_w6_f.py -v
```

**Results.**
- `experiment.py`: exit 0; writes `results.json`; prints parity `(sections=0, max=2, face=3)`, Mermin `(sections=0, max=4, face=6)`, BW `(L(E_det1)=1/1, max total-order=5/8)`.
- `check.py`: exit 0; `CHECK OK`; independently recomputes parity `(0,2,3)`, Mermin `(0,4,6)`, toy mean `1/2`, BW `(1, 5/8)`.
- `unittest`: 8/8 pass, ~0.25 s.
- All arithmetic exact integer/Fraction; no floating point; stdlib only.

**Exact checks recorded in `results.json`.** `E_det1` matrix column sums all 1, entries binary, Eq. (98) match; 64/64 deterministic local operations logical consistency; 488 deduplicated total-order deterministic environments all logically consistent; max `L=5/8`; `E_det1` not in order set; Mermin `ell` values `{-4,0,4}`; forbidden cover min violations 1 for parity/Mermin.

## 11. Residual risks and explicit `[O]` items

1. **Scope of CTX.** We formalize T14's value/support (Boolean) gluing obstruction; distributional contextuality is a fiber-mode problem and is not identified with support contextuality. Any reading of CTX as "operator-valued local sections" must restrict to its Boolean/support shadow.
2. **Scope of `E_det1` lab check.** The lab verifies a finite subclass (488 deterministic total-order environments) and the fixed strategy functional; the broader predefined-order bound `3/4` is cited from Baumeler–Wolf Example 4, not exhaustively re-verified over all DAGs/stochastic processes. The finite separator alone proves `E_det1\notin conv(X_ord)` for the declared finite subclass; the full CNS claim uses the cited general bound.
3. **`E_det1` is classical/diagonal.** No quantum process-matrix claim is computed in this lab; diagonal embedding is inherited from BW §II.4/W4. Quantum switch/OCB remain cited from T14/W4, not recomputed.
4. **Infinite-dimensional/general convex duality.** Theorem 1 is finite-dimensional with compact finite `X`; extension to compact `X`/C*-algebraic process spaces and non-polyhedral spectrahedral `Comb(V)` requires strong separation/topological hypotheses not proved here.
5. **No cohomology; no categorical functor.** The common schema is object-level; no functor/natural transformation between CTX and CNS categories, no cohomology group, no completeness over all possible obstructions.
6. **Mixed target gap.** Classification of convexification gaps for targets that are neither face products nor singletons is open; hybrid contextuality/stochastic models may require a combined face×fiber mode.
7. **Prior art overlap.** Gogioso–Pinzani causaltopes/causal fractions and Ghose's failure-to-glue convex presheaf are close; no novelty is claimed for any framing or convex method. The exact `E_det1` separator computation and Mermin support inequality should be treated as elementary derivations/independent checks, not priority claims.
8. **No physical/generativity claim.** No geometry, dimension, curvature, Lorentz, quantum-gravity, agency, selection, or sustained-computation necessity claim.

---

## 12. Dated correction block (2027-01-02; adversarial review MEDIUM-12)

*This block preserves the original headline wording and states the qualification now reflected in the live text.*

**Original wording (preserved):**
- Title: “a Partial Unified Account of CTX and CNS (face vs. fiber modes)”.
- §1(1): “Both CTX and CNS obstructions are therefore exact linear inequality certificates—not one a set-sheaf object and the other an unrelated convex phenomenon, but the same dual schema.”
- §1 summary: “Thus the unification is genuine at the **certificate/duality level** ...”.
- §6: “This is the sense in which the account is **unified but not a collapse**.”
- §8: “**What is genuinely unified.**”
- §8 T14 O2: “partially addressed: a common exact certificate scheme and a strict mode dichotomy are proved”.

**Qualification.** Theorems 1–4 are correct finite convex-geometry statements in the declared datum `D1`. What they provide is a **partial realization-geometry packaging**—a shared finite convex-feasibility certificate form plus an exact face/fiber dichotomy—not a unified obstruction theory in the sense of a common cohomology or categorical/natural-transformation link, and not an identification of the CTX latent space (global valuations/local supports) with the CNS latent space (combs/processes). The CTX-to-linear-functional step presupposes the probabilistic/support lift of D2: the CTX certificate is fundamentally a combinatorial forbidden-event cover, written as a linear functional over distributions; prescribed local distributions (distributional contextuality) are singleton-fiber targets, not face-mode CTX, and can have positive convexification gap. The face/fiber split is therefore partly a choice of formalization over the two declared target types. The note does not close T14 O2 and is not an ALT-E replacement; no novelty is claimed for the packaging or the convex duality. The live title, abstract, §1, §3 heading, §6, §8 and T14-O2 line have been softened accordingly; the exact finite inequalities/separators of §7 remain the verifiable content.
