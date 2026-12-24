# NecessaryOrganization Lean library — notes, inventory, limitations

Owner: `necessary-organization-lean` · rounds 20–22 · dedicated Mathlib-free Lake
target `NecessaryOrganization`.

Owned paths:
`proofs/lean/lakefile.toml` (target/default target), `proofs/lean/NecessaryOrganization.lean`,
`proofs/lean/NecessaryOrganization/**/*.lean`,
`proofs/lean/necessary_organization/{claims.tsv,notes.md,theorem_map.tsv}`,
`tests/test_necessary_organization_lean.py`,
`tools/check_necessary_organization_lean.py`.

## Build and validation

```bash
cd proofs/lean && lake build NecessaryOrganization
python3 -m pytest -q tests/test_necessary_organization_lean.py
python3 tools/check_necessary_organization_lean.py --json
```

Lean toolchain: `leanprover/lean4:v4.37.1` (installed Lean 4.37.1, Lake 5.0.0).
All modules import only local `NecessaryOrganization.*` modules; no Mathlib, no
`Std`, no `sorry`, no `admit`, no custom axioms, no `native_decide`, no
`noncomputable` data, and no `Classical.choice` in definitions.  Finite closed
arithmetic is checked by core `decide` (kernel reduction), not `native_decide`.

## Module layout and dependency order

`Partition -> Network -> Realization -> Interface -> Relaxation`;
`Graph` (uses Interface), `Gstar` (uses Graph), `Gluing` (uses Network,
Realization, Graph), `JointEncoding` (uses Partition, Network, Graph, Gstar,
Gluing), `Linear` (uses Partition), `Rule150` (uses Partition), `Layout`
(uses Rule150), `Certificate` (uses Gstar, Gluing, Linear, Rule150, Layout).
The umbrella file `proofs/lean/NecessaryOrganization.lean` imports all eighteen modules (original thirteen + `ConstantsForbidden`, `HypergraphCollapse`, `PersistentObstruction`, `OperationalEquivalence`, `SharedInterface`).

## Public theorem inventory

The exact kernel-checked public theorem inventory is 180 declarations (see
`theorem_map.tsv`, which lists every fully qualified theorem by module and is
enforced by the test and tool checker).  Proof-assignment map:

- NO-01 `Partition`: kernel-map `Refines` preorder, meet semilattice laws,
  class counts, normalization kernel/class-count preservation, monotonicity,
  meet product bound, 15 restricted-growth strings of length 4.
- NO-02 `Realization`: computable `localGate` and
  `local_quotient_factorization`; empty-input `top` convention appears in
  `meetList`/`refines_top`.
- NO-03 `Network` + `Realization`: declared finite networks, `ceilLog2` spec
  and leastness, exact integer product/sum costs and `productList_replicate`
  arithmetic, renamed relation-assignment equivalence
  `relationAssignment_realization_iff`, realization cost equality, capacity
  monotonicity.  Full operational DAG-with-executable-tables equivalence is
  not claimed by this partition-structure equivalence and is recorded as
  `operationalDagEquivalenceStatus = .open`.
- NO-04 `Realization`: `forcedClosure = meetList` with
  `forcedClosure_refines_iff`/`forcedClosure_least`,
  `capacityFree_realizable_iff` (vacuous cap `n`), plus explicit
  `operationalDagEquivalenceStatus = .open`.
- NO-05 `Interface`: `ResidualEq` equivalence, sufficiency iff normalized
  refinement, `factor_unique`, finite class representatives.
- NO-06 `Relaxation`: valid bound and `gap_nonneg`, chain product lower bound
  and attainment, `productList_replicate`.
- NO-07 `Graph`: `threeColorable_iff_binaryCap` via the three balanced binary
  matching partitions, `collisionSet_independent`, exact Fin-4 minimum
  collision profile `(6,2,1,0)` and convexity, exact collision lower bound
  `collision_bound_of_indBound`/`collision_bound_pairwise`.
- NO-08 `Gstar`: corrected `G*` witness profile `(2,2,2,4,4,4,4)`, product
  `2048 = 2^3 * 4^4`, pairwise-injective witness, lower bound 2048 via the
  proved collision bound (not via an unverified linear inequality), declared
  `R4*` finite profile arithmetic `1458` under weight sum `12 * sum(1/q_i) <= 30`,
  exact cross-multiplied diagnostic ratio `2048/1458 = 1024/729` reduced,
  ordering `1458 < 2048 < 2916`, ceiling-bit gap zero
  `ceilLog2 2048 = ceilLog2 1458 = 11`, repeated-product law,
  `2916` kept as a labeled historical distinct-only value, and the
  `2|V|-3 alpha` candidate recorded only as `.open` audit status.
- NO-09 `Gluing`: disjoint sum network gluing, componentwise realization
  equivalence, exact product cost multiplication, list direct-sum cost law.
- NO-10 `Linear` (partial; general duality explicitly open): GF(2) `LinMap`
  with linearity laws, factorization implies kernel containment,
  factorization-rank identity, a genuine dimension-one GF(2) kernel/rowspace
  duality proof, and the declared finite Ingleton profile arithmetic
  `2500 < 2592`. General finite-dimensional kernel/rowspace duality is the
  explicit open proposition `linearDualityStatement` with status
  `linearDualityStatus = .open`; no `FieldDuality` hypothesis and no
  conclusion-restating theorem is used.
- NO-11 `Rule150` + `Layout` (partial; all-`n` Rule-150 explicitly open):
  concrete GF(2) cyclic masks with actual convolution multiplication and powers,
  the closed-form inverse-support candidate `closedFormQ`, genuine finite
  inverse checks for `n=5` and `n=7`, support/radius/span definitions,
  monomial layout radius `R_circ(S^a)=gcd(a,n)` core, monomial defect bound,
  sharpness for `4|n`, and the explicit `n=8` endpoint certificate. All-`n`
  unit criterion and direct-product intersection are explicit open statements
  (`UnitCriterionStatement`, `TrivialIntersectionStatement` with open status
  markers); the actual ring word metric, canonical-form theorem and general
  composition-defect formula are not formalized and remain open. No
  definitional `wordLength_formula` or assumed `CanonicalForm` is counted as
  proved coverage.
- NO-12 `Certificate`: executable Bool/Nat checkers with soundness theorems
  for partition families, legacy list capacity helper renamed
  `checkCapacityList_sound`, actual realization capacity checker
  `checkRealizationCapacity_sound`/`checkRealizationCapacity_complete`,
  graph coloring, G* witness, local bound ordering, GF(2)/Ingleton arithmetic,
  Rule-150 n=8 endpoint, and `checkAll_sound`/`checkAll_true`.
- NO-18 `JointEncoding` + `Gstar`/`Gluing` Round-21 formalization:
  definitions `CtValue`, `TauFValue`, `HalfIntegralCover`, `TauFHalfValue`,
  `ProjectiveFamily`, `DirectionAssignment`, `DualCertificate`,
  `OrganizationRegime`, `JointGraph`; proved `edge_bits_lower_bound`,
  `weighted_lower_bound_of_dual`, `coverPartition_feasible`,
  `weightedCeilCost_coverPartition`, and the certificate-scope weighted law
  `weighted_joint_encoding_law_certified`; general clique lower bound and
  upper/equality threshold given a `ProjectiveFamily`
  (`clique_threshold_of_projective_family`), with concrete t=2 family from
  `Gstar.dirPart5` giving `clique_threshold_two`; concrete regularization
  separation `regularization_constants_gap` (star K_{1,2}: constants-allowed
  exact 2 vs constants-forbidden exact 3); shared-interface partition gluing
  equivalence and cost product (`Gluing.shared_interface_gluing_iff`,
  `shared_interface_cost_product`); concrete `K4,t=2` GF(4) direction
  certificate product `256=2^8` (`Gstar.k4T2_*`).

## Explicitly open or limited statements (not proved / not assumed)

1. **Rule-150 all-`n` statements and exact composition-defect formula**
   — `unitCriterionStatus`, `trivialIntersectionStatus`, and
   `compDefectFormulaStatus` are all `.open`. Concrete ring definitions and
   finite `n=5,7` inverse checks are proved; general all-`n` unit-admissibility,
   direct-product intersection, word metric and composition-defect formulas are
   not formalized in Lean. The generator-library caveat is explicit: the
   radius-one library is `{S, S^{-1}, P_n}`; `Q_n = P_n^{-1}` is **not** a
   radius-one generator. The `j=0` endpoint correction and `d_n=1`/`d_n=2`
   degeneracies are documented in the manuscript repair notes rather than
   encoded as a concrete polynomial-order recurrence.
2. **Abstract tree and diamond exactness** (`tree_diamond_exactnessStatus`)
   — `.open`; only chain exactness and abstract gap nonnegativity are proved.
3. **General capacity-free partial extension in topological order**
   (`capacityFreePartialExtensionStatus`) — `.open`; only the capacity-free
   realizability equivalence is proved.
4. **All-n `D_n` classification, exact non-monomial `R_tw` maximum, exact
   general `R_circ` maxima** — `.open` markers `OpenItem`, `Rcirc_maximumStatement`,
   `Rtw_nonomialMaximumStatement`; only the monomial defect bound and `n=8`
   endpoint are proved.
5. **`R4*` validity implication** — `R4*` is formalized as finite profile
   arithmetic (min product 1458 under the declared weight inequality); the
   averaging-inequality derivation that every realization satisfies
   `12*sum_i(1/q_i) <= 30` is not formalized in Lean.  The proved G* lower
   bound uses the exact collision bound `R4c` (`alpha(G)*C(4,2)`), not R4*.
6. **`2|V|-3 alpha` candidate** — recorded only as a named audit proposition
   with `.open` status and never used as a hypothesis; the exact collision
   bound is the proved replacement.
7. **Linear finite-dimensional duality** — general kernel/rowspace duality is
   the explicit open proposition `linearDualityStatement`; only the
   factorization-to-kernel direction and the dimension-one GF(2) case are
   proved unconditionally. No arbitrary-field duality structure or tautological
   hypothesis is present. The Ingleton profile values are a declared
   certificate; the partition-to-expression derivation is in the Python lane.
8. **Concrete polynomial ring orders `d_n`, direct-product intersection, and
   all-n Rule-150 word metric** are not formalized; finite `n=5,7` ring inverse
   checks and the monomial layout core are proved, while the general statements
   remain explicit open markers.
9. **Round-21 joint-encoding general theorem and shared-interface gluing** —
   Python lanes `round21_joint_encoding`, `round21_regularization`,
   `round21_graph_extension`, `round21_foundation` prove the finite-graph
   theorem, taxonomies and exact certificates. In Lean, `JointEncoding.lean`
   defines `CtValue`/`TauFValue` etc., proves the weighted law in
   primal/dual certificate form (`weighted_joint_encoding_law_certified`),
   clique threshold lower and conditional upper/exact `clique_threshold_two`,
   concrete regularization separation `regularization_constants_gap`, and
   `Gluing` proves finite shared-interface gluing equivalence/cost product.
   The classical half-integrality/LP-optimum existence and all-`t` projective
   family existence enter as explicit primal/dual/direction certificates, not
   as conclusion-restating hypotheses; full operational DAG equivalence
   (`operationalDagEquivalenceStatus`) remains explicitly open.
10. **Weak declarations remediated/qualified:** `Gstar_additive` was removed
    and replaced by arithmetic-only `Gstar_productList_replicate`; `glue_realization_iff`
    was renamed `disjointGlue_realization_iff`; `checkNetworkRealization_sound`
    was replaced by real `checkRealizationCapacity_sound`/`_complete` (legacy
    list helper renamed `checkCapacityList_sound`); `realization_iff_relationAssignment`
    was renamed `relationAssignment_realization_iff` and full operational
    equivalence explicitly opened.

## Conventions kept distinct

- Cost is exact integer class-count product `prod_e q_e`; ceiling-bit cost is
  `sum_e ceilLog2 q_e`.  `ceilLog2 2048 = ceilLog2 1458 = 11`, while the
  exact log-product diagnostic gap is `log2(1024/729)` (~0.4902 bits).  These
  are different cost conventions and are kept separate.
- G* corrected standard message model: `2048` (profile `(2,2,2,4,4,4,4)`);
  all-distinct historical variant: `2916` (kept only as a labeled historical
  value, refuted as the standard-model optimum).
- `2|V|-3 alpha` is never assumed; the valid graph collision bound is
  `sum_i collisionCount4(p_i) <= alpha(G)*6`.


## Round-22 additions (NO-19..NO-23; unconditional fragments and explicit gap)

- NO-19 `ConstantsForbidden`: explicit parity/quotient partitions on `Fin(4^t)` prove
  the all-`t,k` constants-forbidden star theorem `constants_forbidden_star_exact`
  (`star_list_lower`, `star_parts_list_cost`, `leaf_center_meetDiscrete`, class counts);
  no field/projective/dual certificate is assumed.
- NO-20 `HypergraphCollapse`: arbitrary finite edge-list product lower bound
  `classCount_meetList_le_product` / `hyperedge_ceiling_lower`, and unconditional exact
  single-edge collapse `single_edge_collapse_exact`.
- NO-21 `PersistentObstruction`: unconditional all-`t` distributed modular-sum gap
  `distributed_vs_common_persistent_gap` (distributed cost ≥2t, common-source exact t),
  with injective class-count and explicit common-source partition.
- NO-22 `OperationalEquivalence`: local executable table semantics
  `HasLocalTables` equivalent to relation realization with capacities
  (`executable_tables_realizable_iff`) and capacity-free (`capacityFree_executable_tables_iff`).
- NO-23 `SharedInterface`: interface factorization iff executable left/right tables
  (`interface_tables_iff`) and shared-interface product cost boundary counted once.
- **Explicit remaining gap (discrepancy D-R22-04)**: the general weighted Round-21 law
  `weighted_joint_encoding_law_certified` remains certificate-scope (requires supplied
  `HalfIntegralCover`, `DualCertificate`, `ProjectiveFamily`; existence of optimal
  half-integral cover/dual and all-`t` projective family is not yet formalized in Lean).
  General MDS/Vandermonde hypergraph upper bounds beyond the single edge are also not yet
  formalized. This gap is preserved rather than hidden; NO-18 remains marked certificate scope.
