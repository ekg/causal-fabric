# When Does Organizational Incompatibility Survive Regularization?

**Round-22 focused manuscript (starting snapshot `0883122`).**

## Abstract

We study finite deterministic organizational computations under repeated independent copies
("regularization"). In the unrestricted common-source graph model, arbitrary joint encoding
eventually collapses to a fractional vertex-cover LP, including a sharp thresholded
constants-forbidden law with an additive finite-block gap. In common-source full-recovery
hypergraphs, fractional covers plus MDS/Vandermonde coding collapse the normalized cost to a
single LP. Persistent incompatibility requires an additional structural restriction:
observation locality, side-information decodability and entropy-cone or matroid obstructions can
survive arbitrary joint encoding. We calibrate this with the undirected 5-cycle index-coding
instance (asymptotic rate `5/2` versus the failed MAIS/cut bound `2`), a distributed-source
modular-sum gap (`2t` versus `t`), and explicit Zhang–Yeung/Ingleton obstructions. Exact solvers,
a classified example catalogue, verified primary-source records, independent adversarial audits,
and a Mathlib-free Lean library with unconditional star/hypergraph/obstruction fragments
accompany every claim. No priority, completed-universal-classification or physics/agency claim
is made.

## 1. Definitions and scope

All inputs are finite; costs use exact integer products/Fractions and ceiling bit lengths unless
declared otherwise. For a finite graph `H=(V,E)` with nonnegative rational weights `w`, let
`W=sum_v w_v` and
`tau_f^w(H)=min{ sum_v w_v x_v : x_v>=0, x_u+x_v>=1 for uv in E }`.
Let `X_t=GF(2^t)^2` have `4^t` states. In the **constants-forbidden** model every vertex sends a
partition into `q_v>=2` classes with discrete meets on edges; weighted log and ceiling costs are
`C_{t,+}^w` and `C_{t,+}^{w,ceil}`. In the **constants-allowed** main model `q_v>=1`.

For hypergraphs `(V,E_H)` with nonempty edges, vertices send partitions of `{0,1}^t`; every
hyperedge jointly recovers the complete input, and `tau_f^w` is the fractional hypergraph cover.

For operational instances, a base input `X_0` gives `X_t=(X_0)^t`; a deterministic broadcast
`B_t` is feasible when `B_t(x)=B_t(x')` and equal side information imply equal local demands.
`C_t(I)=inf log_2 |im B_t|`, and for compositional/subadditive instances
`C_t(I)<=C_t(I)+...` gives `C_infty=lim C_t/t` by Fekete's lemma. [Tier 1]

## 2. Constants-forbidden joint encoding

**Theorem 22.1 (thresholded weighted constants-forbidden law; `R22CF-02/03`, `R22CFA-01..05`).
[Tier 3]** Let `x in {0,1/2,1}^V` be an optimal half-integral fractional vertex cover, split
`V=V_0 union V_{1/2} union V_1`, let `chi=chi(H[V_{1/2}])`, and put
`T_dir=min{t>=1:2^t+1>=chi}` and
`T_aff=1` if `V_1` is empty, otherwise `min{t>=1:2^{2t-1}-|V_{1/2}|2^{t-1}>=|V_1|}`.
For every `t>=max(1,T_dir,T_aff)`,
`C_{t,+}^w(H)=C_{t,+}^{w,ceil}(H)=W+(2t-2)tau_f^w(H)`.
A uniform sufficient threshold is `t>=ceil(log_2(|V|+2))`.

**Proof.** For `t>=2`, `q_v>=2` gives `c_v=log_2 q_v>=1`, and discrete meet gives
`q_u q_v>=4^t`, hence `c_u+c_v>=2t`. Setting `x_v=(c_v-1)/(2t-2)` produces a fractional cover,
giving the lower bound; ceiling costs satisfy the same inequalities. For the upper bound use the
fixed nonzero `F_2`-functional `ell` on `F_{2^t}^2`: `V_0` sends its `2` cosets, `V_{1/2}`
uses a proper colouring into the `2^t+1` projective directions `x+c y` and `y`, and `V_1`
sends cosets of distinct binary lines `span(z_v)` with `ell(z_v)=1` chosen outside the union of
at most `|V_{1/2}|2^{t-1}` forbidden vectors in the affine hyperplane of size `2^{2t-1}`. All
edge meets are discrete; the cost is `W+(2t-2)tau_f^w` in power-of-two bit counts. At `t=1`
the lower bound is only `W`, attained exactly for 3-colourable graphs. QED

**Proposition 22.2 (exact boundaries and extensions; `R22CF-04..09`). [Tier 2/3]**
(i) Atlas `n<=5` (52 graphs) and 218 weighted cases verify the construction at threshold and
threshold+1; exhaustive `t=1` enumeration over 15 partitions gives K4 forbidden product `32`
(5 bits) versus lower `4` bits, while K3 is exactly 3-colourable. (ii) Stars have
`C_{t,+}=2t+k-1=W+(2t-2)tau_f` for every `t>=1,k>=1`. (iii) Replacing constants by binary
partitions gives `0<=C_{t,+}^w-C_t^w<=W`; when both laws hold the difference is
`W-2tau_f^w in [0,W]`. (iv) For odd prime `p`, the naive same-formula prime-power law is
**refuted**: at `p=3,t=1`, K_{1,2} has exact integer product `20` versus predicted `18`
(`log_2(10/9)` gap), while the rounded construction gives `2(N+1)` and normalized gap
`O(p^{-2t})`. (v) With bit caps `beta_v`, feasibility needs `beta_v>=1` and
`beta_u+beta_v>=2t`; capped K2/K3 boundary examples are exact. (vi) For K_m with uniform
mandatory rank `r<=t`, the LP optimum is `mt` and the all-half projective construction attains
it iff `m<=2^t+1`; K4 t=1 is an exact obstruction (only three binary matchings of four states)
while t=2 attains 8 bits by four GF(4) directions. General arbitrary-`r_v` LP and non-projective
`m>2^t+1` equality remain open. ∎

## 3. Common-source hypergraph collapse

**Theorem 22.3 (hypergraph MDS collapse; `R22HG-02/03/08`, `R22HGA-01..05`). [Tier 3]**
For every finite common-source full-recovery hypergraph `H` with nonnegative rational weights,
`lim_{t->infty} C_t^w(H)/t = lim_{t->infty} C_t^{w,ceil}(H)/t = tau_f^w(H)`.
Moreover every rational feasible local resource vector is asymptotically realizable.

**Proof.** Every edge transcript is injective into the product of vertex message classes, so
`prod_{v in e} q_v >= 2^t`, giving `sum_{v in e} c_v >= t` for log and ceiling costs and hence
the LP lower bound `t tau_f^w`. For a rational optimal cover `x=a/D`, scale by `k`, set
`R=kD`, shares `r_v=ka_v`, `M=sum_v r_v`, `s=max(1,ceil(log_2 M))`, `q=2^s>=M`, and
`t_0=Rs`. Distinct evaluation points in `GF(q)` give a Vandermonde MDS generator whose any `R`
coordinates recover the input; distributing `r_v` coordinates to vertex `v` gives edge total
`sum_{e} r_v>=R`, class count `2^{s r_v}` and exact weighted cost `t_0 tau_f^w` (ceiling and log
agree because class counts are powers of two). Concatenating blocks gives exact equality at
multiples of `t_0`; for `t=a t_0+b`, concatenate `a` blocks and send all `b` leftover bits at
every vertex, yielding `C_t<=a t_0 tau_f^w+Wb`. Dividing by `t` proves convergence. QED

**Proposition 22.4 (finite-blocklength and coding-theory boundaries; `R22HG-04..08`). [Tier 2]**
Exact rational vertex enumeration on five hypergraphs (triangle-pair `3/2`, path `1`,
complete 3-uniform `4/3`, weighted triangle `5/2`, single edge `1`) and MDS rank checks at scales
`k=1,2`; exact exhaustive partition checks give triangle t=1 optimum `2` bits versus lower `1.5`
and t=2 equality `3`; fixed bounded alphabets `B^|e|<2^t` are impossible for large `t`; the
construction is `F_2`-linear while the lower bound applies to all nonlinear deterministic maps.
General multilevel-diversity/exact nonmultiple finite-blocklength optima remain open. ∎

## 4. When incompatibility survives arbitrary joint encoding

**Theorem 22.5 (C5 calibration and C_infty; `R22IC-02..07`, `R22ICA-01..05`). [Tier 3]**
For undirected C5 index coding with receiver `i` knowing `x_{i±1}`, the MAIS/cardinality relaxation
is `2` bits/copy and fails. The seven Shannon submodularity inequalities
`I1..I7` plus five decoding equalities `E0..E4` sum exactly to `2H(Y)-5t>=0`, so any deterministic
code has `C_t>=5t/2`; a scalar binary 3-bit code is exact at `t=1`, a rank-5 vector-linear code
on `t=2` attains `5t/2`, and block concatenation gives `C_t<=5t/2+1/2` for odd `t`. Hence
`C_infty(C5)=5/2`, with persistent gap `t/2` over MAIS. ∎

**Theorem 22.6 (distributed observation-locality obstruction; `R22CMP-02`, `R22SOLV-05`,
Lean `distributed_vs_common_persistent_gap`). [Tier 3]** For t-bit independent `X,Y`, local
encoders `f(X),g(Y)` whose joint transcript determines `(X+Y) mod 2^t` must each be injective,
so total cost is `>=2t` (attained by raw `X,Y`). A common-source encoder observing `(X,Y)`
determines the sum with exactly `t` bits. The gap `t` persists for every `t>=1`; exact
exhaustive t=1,2 checks give products `4 vs2` and `16 vs4`. ∎

**Proposition 22.7 (entropy/matroid obstructions and side-info topology; `R22CMP-03..05`).
[Tier 2]** Directed 3-cycle has exact rate `2` versus undirected triangle rate `1` (all 8 states
and two-decoder submodularity certificate). The 4-variable set function
`h(single)=2`, `h(01)=4`, other pairs `=3`, triples/all `=4` satisfies all Shannon submodularity
inequalities but has Zhang–Yeung functional `-1`, certifying strict Shannon < entropic inclusion.
The Vámos rank-4 matroid on 8 elements with five nonbases `AB,AC,AD,BC,BD` satisfies matroid
axioms and has Ingleton defect `15-16=-1`, proving non-representability over every field. ∎

## 5. Relaxation hierarchies, composition/tensor and locality

**Theorem 22.8 (scoped hierarchy/kernel/locality results; `R22HIE-02..07`, `R22CAL-02..05`).
[Tier 2/3]** (i) On paths (all 256 binary relation pairs) AC=tree-DP=global; on K3/C5 not-equal,
AC is nonempty while no global 2-colouring exists; K3 has feasible L2 marginals but empty L3.
(ii) Min-plus composition is associative/unital/distributive; Kronecker fusion is
associative/commutative up to tensor factor order; Pareto pruning commutes with addition while
scalarization loses nondominated points; min-cycle-mean spectral radius is additive under
Kronecker sum and separates regularized contextual equivalence from one-shot equality; named
entrywise/spectral orders are cancellative (no catalysis there; general catalytic order open).
(iii) Constants-forbidden star gap `k-1` gives noncommuting iterated limits `1` vs `0` under
normalization `k+t`, and projective clique thresholds grow as `ceil(log_2(m-1))`.
(iv) A four-site layout conflict has separate cost `6` versus shared layout `8` (gap `2`);
independent per-copy rearrangement resolves it while one shared ordering preserves it; path swap
cut bit-distance is `>=2L` per copy for all `t`. (v) On n-site 1D radius-1 cycles, all-input
dependence needs depth `T>=ceil((n-1)/2)`; sequential sweep attains `n-1`; exact cost vectors show
non-dominated depth/read-bits/volume vs wirelength tradeoffs; Rule-150 ring powers are exact for
`n=4,5,7`. General exact optimal depths/multidimensional locality/catalytic classification
remain open. ∎

## 6. Formal correspondence, solvers, sources and audit

- **Solvers/catalogue (`R22SOLV-01..08`).** Independent primal and dual exact Fraction solvers
  agree on 25 graph/hypergraph LP differential cases with verifiable primal/dual witnesses and
  dual negative certificates; metamorphic relabelling/scaling/duplication/deletion/union checks
  pass; joint-block, modular-sum, C5 code/entropy/MAIS, Vámos/Zhang–Yeung certificates pass;
  CAT-01..CAT-10 classify bounded instances by strongest failed relaxation and regularization
  survival. [Tier 2]
- **Lean (`NO-19..NO-23`, checker PASS; 18 modules, 180 theorem probes).** Unconditional
  Mathlib-free proofs now include: all-`t,k` constants-forbidden star theorem (explicit
  parity/quotient partitions, list-induction lower bound); arbitrary hyperedge ceiling/product
  lower bound and exact single-edge collapse; all-`t` distributed-vs-common modular-sum gap;
  executable local-table realization equivalence with capacities and capacity-free; executable
  shared-interface transducer tables and boundary-once product cost. No `sorry`/`admit`/custom
  axioms/circular or tautological hypotheses; axiom footprint within `{propext, Classical.choice,
  Quot.sound}`. **Explicit gap:** the general weighted Round-21 theorem
  `weighted_joint_encoding_law_certified` remains certificate-scope (supplied half-integral
  cover, dual partial-packing certificate, projective family); all-`t` projective-family and
  half-integrality/dual existence are not yet formalized (D-R22-04). [Tier 2]
- **Sources (`R22SRC-01..08`).** Primary PDFs fetched/byte-hashed for Zhang–Yeung 1998,
  Dougherty–Freiling–Zeger arXiv:1104.3602v1, Boston–Nan 2020 and Blasiak–Kleinberg–Lubetzky;
  Crossref metadata for Bar-Yossef et al. 2011 and Reed–Solomon 1960; unpublished/blocked
  statuses and PDF-math-glyph caveats recorded for Vámos/Ingleton and full texts. No priority or
  clean-extracted-formula overclaim.
- **Independent audits.** R22CFA, R22HGA, R22ICA, R22CMPA, R22HIEA, R22CALA (all pass) and the
  adversarial audit R22ADV (9/9 checks) verify finite certs, solver witnesses, hygiene and Lean
  static scope. Discrepancy ledger: D-R22-01 resolved (V1-empty threshold); D-R22-02/03
  preserved refutations; D-R22-04 open Lean general-R21 gap; D-R22-05..08 source/scope caveats.

## 7. Open frontier

General weighted LP half-integrality/dual and all-`t` projective-family existence in Lean;
general MDS/Vandermonde hypergraph upper bounds in Lean; exact below-threshold non-clique
constants-forbidden costs; non-prime-power ceiling/orthogonality; arbitrary mandatory-dimension
and non-projective `m>2^t+1` realization; general distributed-observation classification;
non-Shannon/copy-lemma separation families beyond C5; catalytic/non-additive contextual orders;
optimal local CA depths and multidimensional spacetime/circuit tradeoffs; general structural
collapse-vs-persistent characterization and undecidability boundaries; preserved Rounds 1–21
tensor/geometric/CA open problems. No priority or completed-theory claim is made.
