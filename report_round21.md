# Round-21 report — Joint encoding, regularization taxonomy, Lean upgrade and audits

**Goal:** `my1uf9cq-ofmwd0` · reference snapshot `d5e9a35` · exact finite
partition-model extension with executable solvers, source ledger, Lean upgrade
and independent audits.  No priority, completed-theory, quantum/SR/physics,
biological or agency claim is made.

## 1. Main theorem: joint-encoding regularization law

For a finite simple graph `H`, let `X={0,1,2,3}`, `t>=1`, `|X^t|=4^t`, and let
a `t`-copy realization assign a partition `pi_v` of `X^t` with `q_v` classes to
each vertex such that `pi_u ^ pi_v` is discrete on every edge `uv`.  Constants
(`q_v=1`) are allowed.  For nonnegative rational vertex weights `w`, define

```
C_t^w(H)        = inf sum_v w_v log_2(q_v),
C_t^{w,ceil}(H) = inf sum_v w_v ceil(log_2(q_v)),
tau_f^w(H)      = min { sum_v w_v x_v : x>=0, x_u+x_v>=1 for all uv in E }.
```

**Theorem (R21JE/R21JA; constants allowed).** For every `t>=1`,
`C_t^w(H) >= 2t*tau_f^w(H)` and `C_t^{w,ceil}(H) >= 2t*tau_f^w(H)`.
Moreover, for any optimal half-integral cover `x in {0,1/2,1}^V` (which exists
by the half-integral vertex-cover theorem), with `H_{1/2}` the induced
half-integral support and `chi=chi(H_{1/2})`, for every

```
t >= T(chi) := 1                       if chi <= 3,
               ceil(log_2(chi-1))      if chi >= 4,
```

one has exact equality `C_t^w(H) = C_t^{w,ceil}(H) = 2t*tau_f^w(H)`.  For
unweighted `w=1`, `tau_f` is half-integral, `2t*tau_f` is an integer, and the
attaining product is exactly `2^{2t*tau_f(H)}`.  Since every finite graph has
finite `chi`, every finite graph attains the LP lower bound for all
sufficiently large `t`: **batching eliminates the one-shot
simultaneous-representation obstruction in this model**.

**Proof outline.**  Discrete meet on an edge implies each class of `pi_u` and
class of `pi_v` intersect in at most one point, so `q_u q_v >= 4^t`;
hence both `log_2 q_u + log_2 q_v >= 2t` and
`ceil(log_2 q_u)+ceil(log_2 q_v) >= 2t`.  Averaging against the dual fractional
matching `max sum y_e` s.t. `sum_{e ni v} y_e <= w_v` and strong LP duality
give the weighted lower bounds.  For an optimal half-integral cover, assign
constant (`q=1`) on `x=0`, discrete (`q=4^t`) on `x=1`, and on `x=1/2` use the
fibers of a projective linear form over `GF(2^t)^2` (`q=2^t`); adjacent
half-integral vertices receive distinct directions via a proper coloring of
`H_{1/2}` and the `2^t+1` projective directions.  Distinct directions are
linearly independent so the two partitions meet discretely; costs are
`0,t,2t=2t x_v` in both log and ceiling conventions, attaining the bound.
`QED.`

**Exact clique threshold.**  For `m>=2`, `tau_f(K_m)=m/2` and
`C_t(K_m)=m*t` iff `m <= 2^t+1`; if `m>2^t+1` then `C_t(K_m)>m*t` because
equality forces each `q_v=2^t` and `m` pairwise orthogonal `q`-class
partitions of `q^2` points, exceeding the pair-agreement/Bush bound `q+1`.
At `t=1`, exact base costs are `2m-3` bits (`P_1(K_m)=2^{2m-3}`) for
`m=3..8`, so `K4` has gap 1 bit and `K_m` gap `m-3` bits before batching.
All finite certificates are in `round21_joint_encoding` and independently
audited in `round21_joint_audit`.

## 2. Regularization taxonomy: three organization types

`round21_regularization` + independent `round21_regularization_audit`:

- **Type I — information/edge-forced:** all 26 bipartite graphs in the
  52-graph `n<=5` atlas have integral optimal fractional cover and threshold
  1; constants/discrete construction attains `C_t=2t*tau_f=2t*tau` for all
  `t>=1` (verified actual partitions at `t=1,2,3`).  All 18 `n<=4` constants-
  allowed base optima are exact via exhaustive enumeration; the unique
  positive one-shot gap is `K4` (1 bit).
- **Type II — simultaneous representation removed by batching:** `K_m`
  `m>=4` has one-shot gap `m-3` bits, removed once `t>=T(m)` with exact
  `C_t(K_m)=m*t`; actual projective constructions checked at thresholds.
- **Type III — surviving under restrictions:**
  - constants forbidden on the star `K_{1,k}` forces `q_leaf>=2` and
    `q_center>=2^{2t-1}`, so `C_t^{forbid}(K_{1,k})=2t+k-1`, an additive gap
    `k-1` persisting at every finite `t` (normalized gap `(k-1)/t -> 0`);
  - copywise product-form local maps (`pi_v^{x t}`) preserve the one-shot
    compatibility relation; `C_t^prod(H)=t*C_1(H)`, so `K_m` has a **linear**
    gap `t(m-3)` at every `t`.  The operative property is availability of
    cross-copy orthogonal partitions (projective directions) with variable
    per-vertex alphabet allocation; removing zero-cost support or cross-copy
    mixing lets the obstruction survive.

Full classification of natural restricted systems where Type II survives
regularization remains open; exact constants-forbidden `C_t(H)` is proved only
for stars and finite base atlas.

## 3. Graph/model extensions, foundation and CA/resource certificates

- `round21_graph_extension` + `round21_graph_extension_audit`:
  `GF(2^t)` and `GF(3^t)` directions, generalized prime-power base
  `p^2` log joint theorem `C_t=2t log_2(p) tau_f` once `p^t+1>=chi`, K4 t=1 and
  K5 t=2 p=3 constructions, bipartite all-`t` exactness (26 atlas graphs), and
  ceiling-rounding scope (`q=3^t` not a power of two: K4 t=1 ceiling 8 bits vs
  log `4 log_2 3<8`; no exact ceiling formula claimed for non-power-of-two
  base).  Conditional high-girth scope from Round 20 is preserved unchanged;
  one-shot binary cap iff 3-colourability and the limits of growing-template
  CSP/hierarchy claims are explicit.
- `round21_foundation` + `round21_foundation_ca_audit`:
  local table existence iff incoming-kernel inclusion (exhaustive n<=4 binary
  maps, 0 mismatches); small DAG chain operational-vs-partition equivalence
  (0 mismatches); **shared-interface gluing** finite theorem
  `global_min=min_b q_b L(b) R(b)` with exact count formula, kernel-constrained
  examples, and a witness with disjoint local argmin boundary sets (global
  optimal boundary count 1 vs many local optima); block-concatenation
  subadditivity `C_{t+s}<=C_t+C_s` with strict K4 `C3=12<5+8=13` and
  `C4=8+8=16`; min-plus associativity and capacity monotonicity.
- `round21_ca_resource`: Rule-150 exact `P_n Q_n=1` and orders for all
  `4<=n<=16`, `3∤n`; BFS word metric endpoints/gaps for
  `n in [4,5,7,8,10,11,13,16]` (group size <=341) including repaired `j=0`
  gap `0` and `d-2j` for `0<j<d`; monomial layout defect `n/2-2` for
  `4|n<=32`; star interface resource tradeoff; all-n odd orders,
  `D_n` classification, nonlinear no-shortening and general layout maxima
  remain open.

## 4. Solvers, source ledger and audits

- `round21_solvers`: two independent exact `Fraction` solvers —
  **A** primal/dual vertex enumeration and **B** half-integral primal
  enumeration + exact rational simplex dual — agree on all 218 `n<=4` weighted
  atlas cases (`weights in {1,2}^V`); every case has verified primal witness
  `x`, dual fractional-matching negative certificate `y` proving no
  realization below `2t*tau_f^w`, and a projective-direction construction
  witness at threshold attaining equality.  Metamorphic relabelling, weight
  scaling, edge-deletion monotonicity and disjoint-union additivity pass;
  explicit K4 dual `sum y=2` gives lower bound `4t` and construction at
  `t=2` gives product `256=2^8`.
- `round21_sources`: 7 source records covering half-integrality/LP duality,
  Bush orthogonal-array bound, order-6 MOLS background, projective
  spreads/partial spreads and covering arrays; 3 arXiv PDFs fetched and
  byte/SHA-256 hashed with quote hashes; metadata-only entries carry explicit
  caveats; 6 conservative novelty verdicts and 5 uncertainty records, no
  priority claim.
- Independent adversarial audit lanes: `round21_joint_audit` (6 checks),
  `round21_regularization_audit` (4), `round21_graph_extension_audit` (4),
  `round21_foundation_ca_audit` (4) all pass with zero discrepancies against
  independently reimplemented exact recomputations; historical Rounds 1–20
  ledgers preserved.

## 5. Lean `NecessaryOrganization` upgrade

`proofs/lean/NecessaryOrganization` remains Mathlib-free; `lake build`
95 default jobs / 31 target jobs; checker PASS with **152 theorem probes**
within allowed axiom footprint `{propext, Classical.choice, Quot.sound}`, no
forbidden tokens/imports/sorry/admit/custom axioms, acyclic import graph, and
13 modules + umbrella, 18 Lean claims (NO-01..NO-18).

Round-21 Lean formalization (`JointEncoding.lean`, `Gstar.lean`,
`Gluing.lean`):
- defined `CtValue` (exact minimum weighted ceiling cost relation),
  `TauFValue` (rational fractional vertex-cover LP optimum relation),
  `HalfIntegralCover`, `TauFHalfValue`, `ProjectiveFamily`,
  `DirectionAssignment`, `DualCertificate`, `OrganizationRegime` and
  `JointGraph`;
- proved `classCount_product_ge_of_meetDiscrete`, `edge_bits_lower_bound`,
  `weighted_lower_bound_of_dual`, `coverPartition_feasible`,
  `weightedCeilCost_coverPartition`, and the certificate-scope weighted law
  `weighted_joint_encoding_law_certified`;
- proved general clique lower bound and conditional upper/equality threshold
  `clique_threshold_of_projective_family`, with concrete t=2 projective family
  from `Gstar.dirPart5` giving `clique_threshold_two`;
- proved concrete regularization separation `regularization_constants_gap`
  (star `K_{1,2}`: constants-allowed exact cost 2 vs constants-forbidden
  exact cost 3);
- proved finite shared-interface partition gluing
  `Gluing.shared_interface_gluing_iff` and `shared_interface_cost_product`;
- retained concrete GF(4) `K4,t=2` direction certificate `k4T2_*` (product
  `256=2^8`).

Remediated weak declarations:
- removed `Gstar_additive` (arithmetic-only) → `Gstar_productList_replicate`
  and updated `repeatedRealizationJointOptimalityStatus = .proved` pointing to
  the certificate-form law;
- `glue_realization_iff` → `disjointGlue_realization_iff` plus proved
  shared-interface gluing theorems and `sharedInterfaceGluingStatus = .proved`;
- `checkNetworkRealization_sound` → actual
  `checkRealizationCapacity_sound`/`_complete` (legacy list helper renamed
  `checkCapacityList_sound`);
- `realization_iff_relationAssignment` → `relationAssignment_realization_iff`;
  full operational DAG equivalence remains explicitly open
  (`operationalDagEquivalenceStatus = .open`).

## 6. Snapshot, verification and open frontier

- Starting snapshot: `d5e9a35`; 11 new Round-21 lanes: joint encoding + audit,
  regularization + audit, graph extension + audit, foundation, CA/resource,
  foundation/CA audit, solvers, sources.
- Claims: **5,510 total**; Round-21 **53** (46 proved, 6 conjectural,
  1 refuted; 52 lane claims including refuted naive all-`t` row `R21JE-11` +
  Lean NO-18), with all prior Rounds 1–20 claims preserved.
- Tests: **4,686 tests across 377 files**; all targeted Round-21 and Lean
  tests pass; clean Lean checker PASS 152 theorem probes; 88 Round-21 manifest
  hashes verified across 11 lane manifests.
- Full verification: `REPRO_JOBS=16 bash tools/reproduce.sh --quick` exited 0
  (4,686 passed, Lake builds, checker PASS, manifests verified) and tree was
  committed and pushed to `origin/main`.

**Open frontier (explicit):** exact constants-forbidden `C_t(H)` for general
graphs; exact below-threshold non-clique costs and minimal cover thresholds;
full classification of natural restricted-gate/cost systems where
representation incompatibility survives batching; non-prime-power
orthogonality/projective designs; exact ceiling-cost formulas for
non-power-of-two base sizes; general weighted one-shot graph minimization
(Round-20 open); unconditional high-girth/batching separation beyond the
verified conditional source-ledger scope; general growing-template
CSP/hierarchy complexity; all-n odd Rule-150 order/`sup D_n/n`, all-n `D_n`
classification, nonlinear no-shortening, general all-n `R_circ`/`R_tw` maxima,
general control/interface/infinite-history resource laws; and full Lean
formalizations of all-`t` projective-family/half-integrality existence (certificate
scope only) and general network shared-interface gluing beyond the proved finite
partition-table theorem, plus operational DAG equivalence.  No open problem is claimed solved by bounded
certificates, and no priority/novelty or completed-universal-theory claim is
made.
