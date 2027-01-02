# Wave-4 R8 — Factorization invariants, join loss, support intersections, conflict/prime invariants, cohomology, and the lossless premium

*Research-worker note, Wave 4. Strict 22-minute timebox. Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `notes/computation_as_spacetime/wave4/WAVE4_BRIEF.md`, Wave-3 `T7_factorization_invariants.md` / `T9_literature_verification_ledger.md`, and Wave-2 `L4_compatibility_obstructions.md` in full. Built only `experiments/computation_as_spacetime/wave4/R8_factorization/` and this note; no other edits; no commit.*

**Evidence labels.** **[P]** primary source fetched and read in this pass (URLs/locators below); **[W3]/[W2]** result recorded in a Wave-2/3 note read here; **[D]** definition/derivation/proof of this note; **[C]** exact finite computation committed in R8 `results.json` and rechecked by `independent_check.py`; **[OPEN]** unresolved.

---

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question.** What compatibility/factorization structure must a causal fabric carry for coherent computation? R8 executes and tests the Wave-3 T7 program: class-relative factorization invariants, join loss as support-overlap multiplicity, exact separation from conflict order/prime multiplicity and sheaf cohomology, and the search for an unbounded lossless premium.
2. **Alternatives / competing formulations / assumptions.** (a) Factorization invariants are presentation artifacts (one-block partition trivializes them) vs bounded-arity invariants are canonical and unbounded (Thm A). (b) Join loss is a cohomological obstruction vs an MVD/4NF/marginal-reconstruction defect distinct from contextuality H¹ and from event-structure conflict/prime branching. (c) The Round-34 lossless premium is a finite artifact vs an unbounded family; the only proved unbounded family here lives in an explicitly declared **incidence support-splitting class**, not the operational mask/transition class. Assumptions: finite relations/local state sets; declared arity interface or declared incidence-splitting class; functional charted realization with two components. No global clock, metric, dimension, dynamics or spacetime is assumed.
3. **Advance / boundary / failure.** Advance: committed exact reproducible experiment and independent 300-check verifier; exact confirmation of Theorem A for n=2..8; exhaustive verification of Lemmas 1–2 on 350 small charted realizations and reproduction of the Round-32 loss; exact dictionary checks for conflict order/prime multiplicity and nerve/Čech H¹; an analytic unbounded-premium family in the incidence-splitting class with exact premium `m(ceil sqrt m - 1)`. Boundary: the operational Round-34 premium remains **[OPEN]**; the unbounded family does not carry masks/transitions. Failure would be reading the incidence-splitting premium as an operational or dynamical result, or reading a non-box fiber as generativity.
4. **Avoiding proxy progress.** Counts (350, 3136, 300) certify exhaustiveness only. The load is carried by the identities, the exact formula/proof for the premium, and the separation of obstruction types. No generativity, geometry, or physical conclusion is drawn from static compatibility data.
5. **Unresolved / redirection.** Operational synthesis family with unbounded minimal-resource lossless premium; extension of the incidence-splitting optimum to three or more components with overlap-constrained operational masks; whether bounded-interface invariants can constrain sustained generative organization.

---

## 1. Exact results delivered

All numbers below are in `experiments/computation_as_spacetime/wave4/R8_factorization/results.json` and verified by `independent_check.py` (300 checks, 0 failures).

### 1.1 Factorization invariants (Theorem A) [D, C]

For even-parity `E_n = {x in {0,1}^n : sum x even}` and arity class `I(A) = {pi : all blocks <= A}`:

- `ord_I(E_n) = ceil(n/A)`, `beta_I(E_n) = 2^(ceil(n/A)-1)`.
- Computed for n=2..8 and A in {1,2,3,n}: all 25 rows match the formula; all maximal-box checks (inside/disjoint/cover/maximal) pass; all partitions enumerated for n<=5; every feasible m checked via canonical partitions for n=6..8. At A=n (one block) both collapse to 1.
- Single corner `E_5`: A=1 → loss 1, ord 2 (missing corner `(2,2)`); A=2 one block → loss 0, ord 1. The invariant measures interaction with the declared interface, not an absolute property.

### 1.2 Join loss = support-overlap multiplicity; losslessness [D, C]

For a functional two-component charted realization (`R ⊆ S1xS2`, chart map `rho`), with supports `X_s = {q : s in A_q}`, `Y_t = {q : t in B_q}`:

```
sum_q |J_1(E_q)\E_q| = sum_{(s,t) notin R} |X_s cap Y_t|
                     + sum_{(s,t) in R} (|X_s cap Y_t| - 1).
```

- Exhaustive over all 350 realizations on 2x2 states with 1..3 charts: identity holds in 350/350; losslessness iff (L1) all `|X_s ∩ Y_t| <= 1` and (L2) each nonempty intersection is reachable in its unique chart holds in 350/350 (230 lossless).
- Corner `E_5` as one chart: loss 1, L1 true, L2 false at `(2,2)`. Full box and diagonal controls are lossless.
- Certified Round-32 corner loaded from `projection_certificate.json`: 7 charts, 9 reachable pairs, total join loss 1, support overlap formula 1, `X_2 ∩ Y_2 = {5,6}` (L1 fails); matches certificate `loss_count=1`.

### 1.3 Conflict order and prime multiplicity [D, C]

Literal configuration family `K(E)` = extendable partial assignments (faces) on literal events `(i,v)`:

| Object | conflict order `rho` | prime multiplicity |
|---|---|---|
| parity `E_3` | 3 (odd triples minimal non-faces) | all 1 |
| corner `E_5` | 2 | all 1 |
| `E_5 x {0,1}` | 2 | all 1 |
| disjunctive-cause control `{∅,{0},{1},{0,2},{1,2}}` | 2 | `p(2)=2`, `p(0)=p(1)=1` |

Thus conflict order detects ternary obstructions but cannot distinguish a 2-way join defect from a full box; prime multiplicity is insensitive to join loss for relation complexes (every occurring literal has singleton face), while the disjunctive-cause family realizes p>1 without a join-defect reading.

### 1.4 Cohomology vs join defect [D, C]

- Component cover `{{0},{1}}` / `{{0},{1},{2}}`: no overlaps, Čech `C^1 = 0`, hence `H^1 = 0`, although join loss is 1 (`E_5`) and 4 (parity `E_3`). This matches T7 Prop. 3 [W3].
- Nerve H¹ over GF(2): component covers 0; join-tree context cover `{{0,1,2},{1,2,3},{2,3,4}}` 0; parity-triangle context cover `{{0,1},{1,2},{0,2}}` 1.
- Reading: cohomology of the context cover detects the contextuality/unsatisfiability cycle, not the join/MVD defect. Prior art alignment: AMB cohomological obstruction is sufficient but not necessary for contextuality [P: arXiv:1111.3620 Props. 4.1–4.3 pp. 5–6; Hardy false positive p. 6; §8 p. 12]; Fagin Thm 1 p. 266 / Prop. 3 p. 271 [P] remains the exact MVD/join statement.

### 1.5 Unbounded lossless premium in the incidence support-splitting class [D, C]

**Declared class.** Observable chart-incidence spec: finite chart set `Q`, component `i` original states each with nonempty support `X_s ⊆ Q` / `Y_t ⊆ Q`. A *support-splitting realization* replaces each original state by copies with nonempty supports partitioning its support (availability preserved), profile `(M1,M2)` = total copies; it is *lossless* iff every cross copy-support intersection has size `<= 1`. Then setting reachable pairs to all nonempty intersections and assigning each to its unique chart gives a valid lossless functional charted realization.

**Small search [C].** Exhaustive over all specs with `|Q|<=3` and `<=2` original states per side: 3136 specs, 1258 with positive premium, distribution `{0:1878, 1:1188, 2:70}`, max premium 2 (e.g. two states each side, both supports `{0,1,2}`: baseline peak 2, lossless min peak 4).

**Complete-availability family [D].** Let `Q_m = {0,...,m-1}`, with `m` original states on each side, every original state supported on all `Q_m`.

- Unrestricted minimal peak = `m`: every original state needs at least one copy; cyclic matchings `E_q = {(i, (q+i) mod m)}` partition `K_{m,m}` into `m` charts, each with full projections. Each chart has join loss `m² - m`; total loss `m²(m-1)`. Every pair has `|X_s ∩ Y_t| = m`, `mu = m-1`, and `L1^cov = m²(m-1)`.
- Lossless lower bound: original state `s` split into `p_s` nonempty blocks, state `t` into `q_t`; every chart lies in one block of each, so losslessness forces `p_s q_t >= m` for all `s,t`. Hence `p_min q_min >= m`, `sum_s p_s >= m p_min`, `sum_t q_t >= m q_min`, and min peak `>= m * min_{pq>=m} max(p,q) = m ceil(sqrt m)`.
- Construction: `p = ceil(sqrt m)`; place the `m` charts in distinct cells of a `p x p` grid with every row and column nonempty; split every state using the same row partition and column partition. Every block pair meets in at most one chart. So lossless min peak = `m ceil(sqrt m)` and
  `premium = m(ceil(sqrt m) - 1) -> infinity`.
- Exhaustive partition-product verification for m<=3 matches; grid construction and lower bound checked for m=1..8. Sequence: `0, 2, 3, 4, 10, 12, 14, 16`.

**Honest scope [OPEN].** This is the incidence-level relaxation, not the Round-34 operational all-shared mask/transition class. It removes transition/mask constraints and replaces them by support splitting; it therefore answers the abstract support-overlap question left by T7 §2.4 and does not close T7's operational infinite-family open problem.

---

## 2. Primary literature verified in this pass [P]

1. **R. Fagin, “Multivalued Dependencies and a New Normal Form for Relational Databases,” ACM TODS 2(3):262–278, 1977.** PDF read: https://s3.us.cloud-object-storage.appdomain.cloud/res-files/500-tods77.pdf. Exact: Theorem 1 p. 266 (`X ->> Y` iff `R` is the join of its projections); Proposition 3 p. 271 (tuple-exchange/corner characterization); 4NF Theorem 3 p. 268 (nonloss decomposition into 4NF family). Used for the MVD/join-defect identification only; no novelty claimed.
2. **S. Abramsky, S. Mansfield, R. Soares Barbosa, “The Cohomology of Non-Locality and Contextuality,” EPTCS 95:1–14, 2012, DOI 10.4204/EPTCS.95.1; arXiv:1111.3620.** PDF read: https://arxiv.org/pdf/1111.3620. Exact: Čech cochain complex and Prop. 3.1 p. 3, Prop. 3.2 p. 4 (compatible families ↔ `Čech H^0`), Prop. 4.1 p. 5 (relative cocycle), Prop. 4.2 p. 5 (vanishing ↔ compatible family of linear combinations with prescribed section), Prop. 4.3 p. 6 (vanishing is sufficient, not necessary), Hardy false positive p. 6, limitations §8 p. 12. Used for the cohomology/join-defect separation and the sufficient-not-necessary caveat.
3. **C. Beeri, R. Fagin, D. Maier, M. Yannakakis, “On the Desirability of Acyclic Database Schemes,” JACM 30(3):479–513, 1983, DOI 10.1145/2402.322389.** PDF read: http://cse.unl.edu/~choueiry/Documents/Beeri-JACM-1983.pdf. Exact: Condition 3.7 p. 485 (pairwise vs global consistency); Figure 4 p. 486 (three-relation pairwise-consistent but not globally-consistent example); Theorem 3.4 pp. 488–489 (acyclicity and the 12 equivalent conditions, including (7) and (9)). Used for the context/join-tree controls only.
4. **Inherited, not re-fetched here:** Winskel 1987 and van Glabbeek–Plotkin 2009 for configuration structures/disjunctive causes (status inherited from T9 as `U/X`); T7's primary ledger records Fagin/AMB/BFMY. The literal configuration-complex computations and the disjunctive-cause control are self-contained [C]; no theorem-level claim is imported from the unverified event-structure locators.

**Queries run (Exa):** Fagin 1977 multivalued dependencies theorem 1 join projections; Abramsky Mansfield Barbosa cohomology EPTCS 95 propositions 4.1/4.2; Beeri Fagin Maier Yannakakis desirability acyclic database schemes theorem 3.4.

---

## 3. Novelty ledger and guardrails

- No novelty claimed for MVD/4NF, acyclic schemes, box cover/Boolean rank, Čech cohomology, event structures/configuration structures, or the parity example.
- Candidate contributions [D]: (i) exact executable verification of theorem A and Lemmas 1–2 including the exhaustive 350-case identity; (ii) the explicit separation table/checks of join loss vs conflict order, prime multiplicity and nerve/Čech H¹; (iii) the incidence support-splitting lossless-premium family with exact optimum `m ceil(sqrt m)` and unbounded premium `m(ceil sqrt m - 1)`, explicitly scoped as a relaxation of the operational Round-34 class.
- No physical, geometric, dynamical, quantum-gravity or generativity claim is made.

## 4. Validation and residual risks

- Committed exact computation: `experiment.py` regenerates `results.json`; `independent_check.py` (no import of `experiment.py`) reports `{"ok": true, "checks": 300, "failures": []}`; pytest suite passes.
- Residual risks: (1) Theorem A's invariant is relative to the declared arity class (unrestricted one-block trivializes it). (2) The operational Round-34 mask/transition infinite family is not settled; the incidence-splitting family is a declared abstraction. (3) The conflict-order/prime dictionary is checked on finite examples, not a general theorem. (4) Winskel/vGP locators remain inherited `U/X`; no new primary check of those was completed in this timebox. (5) The Čech/nerve calculation is over constant GF(2) coefficients and the component/context covers; AMB's full free-abelian presheaf `F_Z S_e` was not reimplemented, so only the nerve/component-cover separation and cited AMB propositions are asserted.
