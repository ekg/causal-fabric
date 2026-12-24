# Round-22 report — Irreducible organization under arbitrary joint encoding

Starting snapshot: `0883122` (Round-21 approved). Goal: `my23is0d-uvna9u`.

## 1. Scope and discipline

All finite evidence uses exact int/Fraction arithmetic; no floats/RNG/clock/third-party/sibling
imports in lane evidence. Analytic statements are Tier 3, bounded finite exact checks Tier 2,
declared finite definitions Tier 1. Historical Rounds 1–21 claims, negative/refuted/qualified
results and manifests are preserved; all new open problems are named below. No priority,
completed-universal-classification, quantum/SR/physics, biological or agency claim is made.

## 2. Summary of established results

1. **Constants-forbidden joint encoding (`round22_constants_forbidden`, `..._audit`).**
   Proved weighted/ceiling thresholded law `C_{t,+}^w(H)=C_{t,+}^{w,ceil}(H)=W+(2t-2)tau_f^w(H)`
   for every `t>=max(1,T_dir,T_aff)` (with `T_aff=1` when `V_1` empty), uniform threshold
   `ceil(log_2(n+2))`, lower bound all `t>=2`, exact t=1 atlas K4 gap (`32` vs `16`), star exact
   `2t+k-1`, constants-allowed difference `[0,W]` and eventual `W-2tau_f`, bit-cap feasibility
   boundary, uniform K_m mandatory-rank LP/K4 calibration. Refuted naive odd prime-power
   same-formula law (`p=3,t=1` star `20` vs `18`, R22CF-08 preserved); prime-power rounding gap
   `O(p^{-2t})` vanishes normalized. Independent audit 6/6 pass.
2. **Hypergraph collapse (`round22_hypergraph`, `..._audit`).** Proved asymptotic collapse
   `C_t^w/t -> tau_f^w` (log and ceiling) for every finite common-source full-recovery hypergraph
   with rational weights via fractional covers + Vandermonde MDS, with explicit scale `R=kD`,
   share counts, `M<=q=2^s`, block length `t_0=Rs`, exact multiples and floor-block+remainder
   convergence; entire rational resource-region scaling; fixed alphabet `B^|e|<2^t` impossibility;
   linear-vs-nonlinear equality; exact denominator-3 LP/MDS/rank checks and exhaustive t=1,2
   rounding checks (triangle t1 2 bits vs lower 1.5; t2 equality). Audit 6/6 pass.
3. **Persistent incompatibility/C5 (`round22_index_coding`, `..._audit`).** Operational model and
   C_infty subadditivity justification; C5 MAIS/cardinality fails at2 while exact 7-submodularity+
   5-decoding Shannon certificate gives `>=5t/2`, tight against rank-5 t=2 vector code (scalar
   binary t1=3), giving `C_infty=5/2` and persistent gap `t/2`; explicit relaxation hierarchy and
   failed-relaxation identification. Audit 5/5 pass.
4. **Campaigns/sources (`round22_campaigns`, `..._audit`, `round22_sources`).** Distributed
   modular-sum/XOR observation gap `2t vs t` all t and exact t1,2 enumeration; directed 3-cycle
   rate2 vs undirected triangle rate1; Vámos rank/Ingleton defect -1; Zhang–Yeung 4-variable
   Shannon polymatroid with ZY=-1; source ledger with 8 records, fetched PDFs/Crossref/quote
   hashes, explicit blocked/unpublished/PDF-glyph caveats and conservative novelty verdicts.
   Audit 4/4 pass.
5. **Hierarchies/composition/tensor (`round22_hierarchies`, `..._audit`).** Local marginal levels
   L1-L3, path AC=tree-DP=global on all256 pairs, K3/C5 cyclic failure, min-plus/Kronecker algebra,
   Pareto non-scalarization, regularized min-cycle-mean spectral contextual equivalence,
   named-order cancellation/no catalysis scope, growing-star noncommuting limits and unbounded
   clique threshold. Audit 4/4 pass.
6. **CA/locality/layout (`round22_ca_locality`, `..._audit`).** Four-site conflicting layout gap2
   (shared vs per-copy resolution), swap cut `2tL` persistent normalized bit-distance, 1D
   light-cone lower `ceil((n-1)/2)` vs sweep `n-1` with exact cost-vector tradeoffs, Rule-150
   finite ring matrices n=4,5,7, K4 one-shot gap resolved at t=2 by GF(4) directions. Audit 3/3
   pass.
7. **Solvers/catalogue (`round22_solvers`).** Independent Solver A (primal vertex enumeration +
   exhaustive partitions) and Solver B (dual packing + code/entropy/matroid certificates).
   Differential over 25 graph/hypergraph LP cases with stored verifiable primal/dual witnesses
   and dual negative certificates; metamorphic relabel/scale/duplicate/delete/union tests;
   CAT-01..CAT-10 classified by strongest failed relaxation and regularization survival.
8. **Adversarial audit (`round22_adversarial_audit`).** 9/9 checks: target integrity/hygiene, no
   floats/forbidden imports, independent edge-case/K4/prime-power/entropy/Vámos/layout/AC/solver
   witness recomputation, source caveat/no-positive-priority scan, static Lean semantics. Ledger:
   D-R22-01 resolved; D-R22-02/03 preserved refutations; D-R22-04 open general-R21 Lean gap;
   D-R22-05..08 source/scope qualifications.
9. **Lean (`NecessaryOrganization`).** 18 modules + umbrella, 180 public theorem probes, Lake
   default/target builds PASS, checker 9/9 PASS, allowed axiom footprint, no forbidden tokens.
   Unconditional new theorems: constants-forbidden star all `t,k`; hypergraph arbitrary-edge
   product/ceiling lower + single-edge exact collapse; distributed-vs-common persistent modular
   sum gap; executable local-table realization equivalence; shared-interface transducer tables.
   **Open discrepancy D-R22-04:** general weighted R21 theorem remains certificate-scope
   (HalfIntegralCover/DualCertificate/ProjectiveFamily); all-`t` projective-family and
   half-integrality/dual existence not formalized; general MDS hypergraph upper bounds not
   formalized in Lean. This gap is explicitly preserved and flagged.

## 3. Novelty matrix (conservative)

| Area | Status | Prior art relation |
|---|---|---|
| half-integral vertex-cover LP, MDS/Reed–Solomon, index coding, Markov/Shannon/Ingleton/Vámos | classical prior | verified source ledger; no novelty claim |
| thresholded constants-forbidden star/all-t exact law | original synthesis/finite proof here | fractional vertex cover + explicit parity/quotient partitions; no priority claim |
| common-source hypergraph fractional-cover/MDS collapse | original synthesis | classical MDS/LP ingredients; finite-block accounting explicit |
| C5 `5/2` vs MAIS `2` | classical calibration | independently proved/verified in partition framework |
| distributed observation XOR/modular sum `2t vs t` | scoped original obstruction here | elementary injectivity; related distributed source literature not exhaustively surveyed |
| Zhang–Yeung/Vámos witnesses | classical theorems, independent exact recomputation | source caveats preserved |
| zero-sum unbounded R21 `Q~`/`omega>2`/spectral/CA fronts | preserved open | no resolution or priority claim |

## 4. Formal correspondence

- `proofs/lean/NecessaryOrganization/{ConstantsForbidden,HypergraphCollapse,PersistentObstruction,
  OperationalEquivalence,SharedInterface}.lean` correspond to NO-19..NO-23 in
  `proofs/lean/necessary_organization/{claims.tsv,theorem_map.tsv,notes.md}` and manuscript §6.
- NO-18 spans R21 JointEncoding/Gluing/Gstar certificate-scope law (no hidden change to its
  supplied-certificate status).
- `tools/check_necessary_organization_lean.py` passes 9/9 with 180 probes and allowed
  `{propext, Classical.choice, Quot.sound}`; no sorry/admit/custom axioms/circular/definitional
  tautologies.
- Lean statement audit: unconditional headers of NO-19..NO-23 contain no supplied
  `DualCertificate`/`ProjectiveFamily`/`DirectionAssignment` hypotheses; NO-18 remains explicitly
  certificate-scope and recorded as open discrepancy D-R22-04.

## 5. Source and audit custody

`round22_sources` records 8 sources, 8 fetched file/JSON hash records, >=15 quote hashes and
explicit caveats: ZY1998 PDF math glyphs garbled; DFZ arXiv preprint; Vámos 1968 unpublished and
Ingleton 1971 fulltext blocked (secondary Boston–Nan 2020 fetched); Bar-Yossef2011 and
Reed–Solomon1960 metadata-only publisher blocked; Blasiak–Kleinberg–Lubetzky author PDF;
secondary Vámos page. Independent audits and adversarial ledger are preserved under
`experiments/round22_*`.

## 6. Open frontier

- Lean: general weighted R21 half-integrality/dual and all-`t` projective-family existence
  (D-R22-04); general MDS/Vandermonde hypergraph upper bounds; full topological DAG/partial
  extension; general multiboundary gluing; all-`n` genuine operational DAG equivalence beyond
  local table semantics.
- Constants-forbidden general below-threshold/non-clique exact values; arbitrary mandatory
  dimensions/capacities LP realization; non-projective K_m `m>2^t+1` equality; general
  prime-power exact ceiling/rounding laws.
- Hypergraph exact nonmultiple finite-blocklength optima/periodicity; multilevel diversity and
  restricted codes/fixed alphabets.
- General distributed-source/index-coding/minimal persistent-obstruction classification,
  non-Shannon/copy-lemma separations beyond C5, nonlinear/linear general gaps.
- General catalytic/non-additive contextual orders, tensor-spectral asymptotics for partition
  systems, growing-family CSP hierarchy characterization.
- Optimal local CA depths, multidimensional spacetime/circuit tradeoffs, general layout
  persistence under joint multi-copy rearrangement.
- Undecidability limits and preserved Rounds 1–21 open tensor/geometric/CA/control fronts.

## 7. Verification snapshot

Final integrated result (refresh after last full run): claims total 5612 (Round-22 102: 97 Round-22
lane claims + 5 Lean NO rows; statuses computed by `tools/build_claims.py`), 15 new test files,
all manifests verified, Lean checker 180 theorem probes PASS, adversarial audit 9/9 PASS, source
lane 5/5, solvers 5/5. `REPRO_JOBS=16 bash tools/reproduce.sh --quick` and clean pushed snapshot
are recorded in the final completion log; full quick run passed 4719 tests across 392 files, Lean 180
theorem probes overall=PASS, and manifest verification passed (121 Round-22 hashes).
