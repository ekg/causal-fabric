# Round-22 hierarchies, composition kernels and tensor/spectral links

All checks use exact int/Fraction arithmetic and bounded finite exact enumeration; no floats/RNG/clock.

## 1. Local relaxation hierarchy, arc consistency, join-tree gluing

For binary CSPs on domain {0,1}, define local marginal level L_k as families of distributions on
subsets of size at most k, supported on locally allowed edge pairs, whose marginals agree on
intersections (projection/consistency). L_2 projections always lie in L_1; levels are nested.

- **Tree/join-tree gluing:** Exhaustive check of all 256 pairs of binary relations on the path
  $0-1-2$ shows arc consistency (AC), tree DP, and global satisfiability coincide exactly
  (zero mismatches). For an acyclic constraint graph/join tree, separator-consistent local
  relations glue globally by the standard tree DP/semiring argument.
- **Cycle failure:** For triangle $K_3$ and odd cycle $C_5$ with not-equal relations
  $\{(0,1),(1,0)\}$, AC domains stay $\{0,1\}$ everywhere (arc-consistent nonempty), while the
  number of global 2-colourings is 0. Thus local 2-consistency does not imply global satisfiability
  when cycles are present.
- **Strict marginal hierarchy:** On $K_3$ not-equal, L_1 (uniform vertex marginals) and L_2
  (edge distribution $1/2$ on $(0,1)$ and $(1,0)$ with uniform marginals) are exactly feasible,
  but L_3 is empty because no global assignment satisfies all three edges. On $C_5$, L_2 edge
  marginals are feasible but global full-level solutions are empty. This records a strict
  finite local-to-global gap (no claim that every cyclic CSP requires level n; determining the
  minimum sufficient level is instance-dependent/open in general).

## 2. Min-plus kernels, fusion and Pareto fronts

A cost kernel $A$ is an $m\times n$ matrix in the min-plus semiring; composition is
$(A\circ B)_{ij}=\min_k(A_{ik}+B_{kj})$. Exact checks verify:
- associativity $(A\circ B)\circ C=A\circ(B\circ C)$ and identity;
- distributivity $A\circ\min(B,C)=\min(A\circ B,A\circ C)$ (entrywise min);
- Kronecker-sum fusion $(A\oplus B)_{(i,k),(j,l)}=A_{ij}+B_{kl}$ is associative and
  commutative up to the tensor-coordinate swap $(i,k)\leftrightarrow(k,i)$.

For vector costs, define the Pareto frontier of a set of cost vectors (discard dominated
points), componentwise addition for concatenation, and prune-after-sum. Exact checks confirm
associativity, commutativity, and that pruning commutes with addition (dominance is preserved by
translation). Scalarization loses Pareto information: with weight $(1,1)$ and frontier
$A=\{(1,3),(2,1),(3,3)\}$, the unique scalar choice $(2,1)$ discards the nondominated point
$(1,3)$; thus scalar/single-objective reduction is not equivalent to retaining the Pareto front.

## 3. Regularized kernels, contextual equivalence, tensor spectral connection

For a square min-plus kernel $A$, define its min cycle mean
$\lambda(A)=\min_{\text{directed cycles }C}\frac{1}{|C|}\sum_{e\in C}A_e$
(exact rational enumeration of simple cycles for bounded matrices). Exact results:
- Spectral/tensor additivity: $\lambda(A\oplus B)=\lambda(A)+\lambda(B)$ (verified on explicit
  kernels and follows from projecting product cycles to closed walks; the simultaneous
  minimum-cycle construction attains the sum).
- Regularization separates one-shot and asymptotic behavior: for
  $A=\begin{pmatrix}3&0\\0&3\end{pmatrix}$, the one-shot minimum diagonal is 3, while the
  2-cycle $0\to1\to0$ has cost 0, so $\lambda(A)=0$; min-plus powers $A^{\circ t}$ give minimum
  diagonal/t equal to 0 for all even $t$ (checked $t=1..6$). For
  $B=\begin{pmatrix}4&0\\0&4\end{pmatrix}$, $\lambda(B)=0$ as well, yet $A\ne B$. Thus $A$ and
  $B$ are **regularized contextually equivalent** for every additive Kronecker context
  $E$ ($\lambda(A\oplus E)=\lambda(A)+\lambda(E)=\lambda(B)+\lambda(E)$) while not one-shot
  equivalent.
- **Catalysis/cancellation scope:** Under entrywise min-plus order, $(A\oplus E)\le(B\oplus E)$
  for all $E$ iff $A\le B$ (cancel any common entry); under the spectral contextual order,
  context cancellation holds by additivity. Hence no catalysis witness exists in these named
  orders. More general contextual orders with non-additive fusion/Pareto constraints and true
  catalytic noncancellation remain explicitly open (not claimed impossible).

## 4. Growing families and noncommuting limits

For constants-forbidden stars $K_{1,k}$ (binary t-copy model), the exact totals are
$C_{t,+}=2t+k-1$ while the constants-allowed/fractional-cover baseline is $2t$, so the gap is
$k-1$, growing with family size $k$ but independent of batching $t$. With the declared diagnostic
normalization $G(k,t)/(k+t)$:
\[
\lim_{t\to\infty}\lim_{k\to\infty}\frac{k-1}{k+t}=1,
\qquad
\lim_{k\to\infty}\lim_{t\to\infty}\frac{k-1}{k+t}=0.
\]
The two iterated limits do not commute; no uniform batching $t$ washes out the additive gap for
all growing $k$. Likewise the proved projective threshold $m\le2^t+1$ for $K_m$ gives
$T(m)=\lceil\log_2(m-1)\rceil$, which grows without bound; for any fixed $t$ sufficiently large
$m$ lies outside the proved construction class. This is a scoped nonuniformity/noncommutation
result, not an exact strict-gap claim for non-projective $m>2^t+1$ constructions (open).

## Scope

All finite checks are bounded certificates supporting the stated lemmas/NOT withholding any
unproved universal classification. General growing-family Sherali-Adams/k-consistency
characterizations, arbitrary contextual catalysis, non-additive fusion, full asymptotic
partition spectra, and collapse-vs-persistent structural classification remain explicit open
frontiers. Independent audit lane recomputes the finite witnesses.
