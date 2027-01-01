# Lane G — Information, tensor geometry and representation (team 1)

*Spontaneous Organization program, Lane G working memo. Read
[`DIRECTION.md`](../../../DIRECTION.md) first. Lane artifacts:
`experiments/spontaneous_organization/lanes/g_information/`.*

## 0. Orientation record (AGENTS.md)

1. **Conceptual question from `DIRECTION.md`.** Which algebraic,
   information-theoretic, matroidal and tensor-geometric invariants of finite
   organized realizations survive changes of representation and coarse-graining?
   Revisit projection loss, correlation/state-count premium, causal realization
   and resource geometry, and ask what they can and cannot say about
   spontaneous, self-maintaining organization without a supplied clock,
   topology or metric.
2. **Alternatives and assumptions.** Apparent correlation or memory premium may
   be (a) a consequence of the declared local alphabet frame, (b) an artifact
   of residual-class identification, (c) a static-support shadow of dynamics
   that the snapshot cannot see, or (d) a genuine operational obstruction.
   Assumptions audited: finite local alphabets, exact Boolean/set-theoretic
   supports, uniform-on-relation for the support-box entropy comparison, exact
   weighted rational distributions for the full-box product/non-product TC
   separation, and read-only reuse of the committed Round-32/34 all-shared
   two-component certificates.
3. **Advance, boundary or failure.** Advance: exact monotonicity calculus for
   projection loss under representation/coarse-graining operations, with
   counterexamples separating `L_1` from higher `L_r`; static-premium
   trivialization; exact uniform-support Shannon total-correlation
   decomposition/upper bound and L-shape counterexample separating it from the
   support-box log ratio; full-box product (`TC=0`) vs non-product (`TC>0`)
   separation; resource-geometry audit of the certified premium. Boundary:
   matroid exchange failure of support families; snapshot blindness to
   legality/reachability. Failure would be a single scalar claimed to measure
   organization independent of frame.
4. **Avoiding count/checklist progress.** The 256/4096 relation counts, tamper
   probes and tests are verification scaffolding only. The conceptual point is
   the directional invariance map and the exact failures, not the number of
   theorems.
5. **Unresolved and possible redirection.** No static snapshot invariant
   determines the operational premium; no frame-independent correlation
   measure exists; whether an extensive lossless-vs-correlated family exists
   remains open. Findings redirect toward declaring the observation frame and
   including transition/reachability data explicitly.

## 1. Framework and exact definitions

For a finite relation `E ⊆ ∏_{i=1}^k S_i` (a fiber of reachable local-state
tuples at a residual `q`):

- `π_i(E)` are coordinate projections; `box(E) = ∏_i π_i(E)` (`J_1`).
- `J_r(E) = {s : ∀ I⊆[k], |I|=r, π_I(s) ∈ π_I(E)}`, with
  `E ⊆ J_k = E ⊆ … ⊆ J_2 ⊆ J_1`.
- Projection loss `L_r(E) = |J_r(E)| − |E|`; decomposable depth
  `min{r : J_r(E)=E}`.
- Boolean box-cover number `br(E)` = minimum number of Cartesian boxes whose
  union is `E`; for `k=2` this is the classical Boolean rank / biclique cover
  number.
- Operations: local bijections (relabeling), coordinate-wise surjective local
  quotients, coordinate marginalization, conditioning/slicing, coordinate
  duplication, and residual merging `E ∪ F`.

All exact arithmetic uses `int` and `fractions.Fraction`; entropies are kept
as exact Q-linear combinations of `log_2(p)` over primes (canonical dicts;
equality is exact by unique factorization), with >50-digit Decimal strings
used only for display. The committed Round-32 and Round-34 certificates and
the committed Stage-1 path6 schedule results are read only; hashes are
recorded in `data/results.json`.

## 2. Exact results

### G1. Coarse-graining calculus

**Proved (L1).** `L_1` is non-increasing under coordinate-wise surjective local
quotients, marginalization, and conditioning; it is invariant under local
bijections and residual relabeling.

*Proof sketch.* For a surjective coordinate map `f`, projections commute with
image and `box(f(E)) = f(box(E))`; every missing tuple of `f(E)` lifts to a
missing tuple of `E`, so `|box(f(E))∖f(E)| ≤ |box(E)∖E|`. For marginalization
`π`, `box(π(E)) = π(box(E))`; the same lifting gives the bound. For conditioning
on a coordinate cylinder `C`, `box(E∩C) ⊆ box(E)∩C`, so
`(box(E∩C)∖(E∩C)) ⊆ (box(E)∖E)`. ∎

**Proved (all r, conditioning).** Every `L_r` is non-increasing under
conditioning: if `x ∈ J_r(E')∖E'` for `E' = E∩C`, then each `r`-projection of
`x` occurs in `E'⊆E`, so `x ∈ J_r(E)`, and `x∉E` (otherwise `x∈E∩C=E'`);
hence `J_r(E')∖E' ⊆ J_r(E)∖E`. ∎

**Counterexamples (r≥2, quotient and marginalization).** The r≥2 monotonicity
is false. On domains `{0,1,2}×{0,1}×{0,1}`, `E={(0,1,1),(1,0,1),(2,0,0)}` has
`L_2=0`; quotienting coordinate 0 by `0,2↦0, 1↦1` yields
`{(0,0,0),(0,1,1),(1,0,1)}` with `L_2=1` (extra `(0,0,1)`). On
`{0,1}×{0,1}×{0,1}×{0,1,2}`, `E={(0,0,1,1),(0,1,0,0),(1,0,0,2)}` has `L_2=0`;
dropping the last coordinate yields the 3-tuple triangle
`{(0,0,1),(0,1,0),(1,0,0)}` with `L_2=1` (extra `(0,0,0)`). Both are certified
in `results.json`. Exhaustive 3×2×2 check: 240/4096 relations violate
`L_2`-monotonicity under the 3→2 quotient, while 0/4096 violate
`L_1`-monotonicity; conditioning gives 0 `L_2` violations.

**Pitfall recorded.** The 256 ternary *binary* relations show 0 violations for
`L_1` and `L_2` under all three operations; small alphabets/arity hide the
r≥2 failures. This is an explicit boundary on extrapolating finite censuses.

**Duplication and merging.** Coordinate duplication satisfies the exact
identity `L_1(dup_i E) = |π_i(E)|·|box(E)| − |E| ≥ L_1(E)` (strict when
`|π_i(E)|≥2` and `E≠∅`). In the binary ternary census: 675 strict increases,
93 unchanged, 0 decreases. Residual merging is non-monotone in both
directions: over all ordered pairs of 2×2 relations, total loss increases in
28 pairs, decreases in 96, and is unchanged in 132. Witnesses:
`{(0,0)}∪{(1,1)}` has loss `0+0→2`; L-shape loss 1 plus `{(1,1)}` loss 0 gives
loss 0.

### G2. Static premium trivialization and Round-32 layers

In transition-free, mask-free static semantics with `R` residuals, every
residual needs a distinct local pair, so `n_1 n_2 ≥ R`; a grid assignment of
distinct cells gives singleton boxes, hence lossless. Unrestricted and
lossless minimum total states both equal `min{n_1+n_2 : n_1 n_2 ≥ R}`
(exact for `R=1..12`; `R=7→6`). **Static state-count premium is identically
0**, even when a nonminimal presentation has unbounded loss.

With masks, the committed Round-32 spec's snapshot partition by
`(output,mask)` has 5 classes (residual pairs 1,2 and 3,4 are snapshot-identical
but dynamically distinct). Distinct observable classes need distinct local
pairs, so `n_0 n_1 ≥ 5` with `n_0,n_1≥2`; `(2,2)` is excluded and the TA-P2c
SSR witness at `(2,3)` independently checks with 0 errors (5 used pairs). This
certifies the layer table:

| model | min total states | what it sees |
|---|---:|---|
| SSR static snapshot | 5 | outputs + availability |
| operational unrestricted | 6 | + step table/reachability |
| operational lossless | 9 | + box fibers |
| replicated lossless | 14 | `(7,7)` upper-bound witness |

The operational minimum's fiber loss is `L_1=1` (only fiber `q=5`, the
L-shape), support box loss total 1, and support intersection at pair `(2,2)` is
`{5,6}` while the realized residual is 6.

### G3. Support loss vs Shannon total correlation (corrected)

**Correction record (uniform-on-support).** An earlier version of this memo
asserted that uniform-on-relation total correlation equals the log support-box
ratio `log_2(|box(E)|/|E|)` for every relation. That general equality is false;
the L-shape below is an explicit counterexample, and the corrected exact
identity/inequality is derived here.

**Correction record (full-box weights).** An earlier version of the G3
theorem/statement also asserted that arbitrary nonuniform weights on a full box
have positive total correlation. That universal claim is false: the nonuniform
product distribution `[[1/3,1/3],[1/6,1/6]]` has a full-box support and exact
`TC=0`. For an arbitrary distribution on a full box, `TC=0` iff it factorizes as
the product of its coordinate marginals; non-product full-box laws have
positive TC. The uniform-on-support equivalence `TC(E)=0 iff E=box(E)` is a
special case for uniform laws, not a general statement about all weights.

For a nonempty finite support `E ⊆ ∏_{i=1}^k S_i` with uniform law
`p(t)=1/|E|`:
- `H(p)=log_2|E|`, and coordinate marginals are
  `p_i(x)=n_i(x)/|E|`, where `n_i(x)=|{t∈E:t_i=x}|`, so
  `H(p_i)=log_2|E| − (1/|E|)Σ_x n_i(x) log_2 n_i(x)`.
- Total correlation is `TC(E)=Σ_i H(p_i) − H(p) = D_KL(p || ∏_i p_i) ≥ 0`
  (standard definition/identity; Watanabe 1960; `dit` documentation).
- Support-box log ratio `= log_2(|box(E)|/|E|) = Σ_i log_2|π_i(E)| − log_2|E|`.

**Exact decomposition.** Let `U_i` be uniform on `π_i(E)`. Since
`D_KL(p_i || U_i) = log_2|π_i(E)| − H(p_i) ≥ 0` (equality iff `p_i=U_i`),
```
TC(E) = log_2(|box(E)|/|E|) − Σ_i D_KL(p_i || U_i).
```
*Proof.* `Σ_i H(p_i) = Σ_i log_2|π_i(E)| − Σ_i D_KL(p_i || U_i)`; subtract
`H(p)=log_2|E|`. ∎

**Consequences.**
1. `TC(E) ≤ log_2(|box(E)|/|E|) = log_2(1 + L_1(E)/|E|)`, with equality iff
   every coordinate marginal is uniform on its projection, i.e. every value in
   `π_i(E)` occurs equally often in `E` (coordinate-balanced). Thus
   `TC(E)=Σ_i log_2|π_i(E)| − log_2|E|` holds only for coordinate-balanced
   laws, not for every uniform-on-support law.
2. For the uniform-on-support law on nonempty `E`, `TC(E)=0` iff
   `p=∏_i p_i` iff `E=box(E)` iff `L_1(E)=0`. The zero equivalence survives
   for uniform-on-support laws; equality of magnitudes does not. For an
   arbitrary distribution, `TC=0` iff `p=∏_i p_i` (factorization /
   independence); a full-box support is necessary but not sufficient, and any
   law whose support `E` is not a full box (`E≠box(E)`) has `TC>0`.
3. **Exact L-shape counterexample.** `E={(0,0),(0,1),(1,0)}` has `|E|=3`,
   `π_i(E)={0,1}`, `|box(E)|=4`, `L_1=1`; both coordinate fiber counts are
   `(2,1)`, so
   `TC = 2[log_2 3 − 2/3] − log_2 3 = log_2 3 − 4/3 = 0.251629167388... bits`,
   whereas `log_2(|box(E)|/|E|) = log_2(4/3) = 2 − log_2 3 = 0.415037499279...
   bits`. The gap is
   `2 D_KL((2/3,1/3) || (1/2,1/2)) = 10/3 − 2log_2 3 = 0.163408331891... bits > 0`;
   strict negativity of `TC − log_2(|box|/|E|) = 2log_2 3 − 10/3`
   is certified by `3^6=729<1024=2^10`. The earlier claim that `2^{TC}`
   equals the box ratio `4/3` is refuted; only `2^{log_2(|box|/|E|)}=4/3`
   holds.
4. **Balanced families (equality holds).** Even parity `E_k` has
   `L_1=2^{k-1}` for all `r<k`, depth `k`, and uniform TC = 1 bit for every
   `k≥2` (verified `k=2..6`). Diagonal `m` has `L_1=m²−m` and uniform
   TC `= log_2 m` (`m=1..6`). For arbitrary nonuniform weights on a full box,
   zero support loss does not determine TC: the criterion is factorization
   `p=∏_i p_i`. The nonuniform product law `[[1/3,1/3],[1/6,1/6]]`
   (marginals `(2/3,1/3)` and `(1/2,1/2)`, all four entries matching
   row×column products) has `L_1=0` and exactly `TC=0`; the non-product law
   `[[2/5,1/10],[1/10,2/5]]` has `L_1=0` and exactly
   `TC=13/5 − log_2 5 = 0.278071905113... > 0` (all four entries mismatch the
   product of marginals `1/4`).

Exhaustive exact checks on all nonempty relations of 2×2 (15), 2×2×2 (255),
and 3×2×2 (4095) give 0 identity failures, 0 equality-vs-marginal-uniformity
mismatches, and 0 zero-vs-box mismatches; equality occurs exactly on the
coordinate-balanced relations (11/15, 55/255, 173/4095 respectively). The exact
weighted full-box examples are certified in `data/results.json`
(`product_support_product_weights`: exact `TC=0`;
`product_support_non_product_weights`: exact `TC=13/5 − log_2 5 > 0`) and
independently recomputed by `verifier.py`.

Thus support loss, Shannon TC, and Boolean rank are three different notions;
none is a monotone rescaling of another. The corrected exact statement is the
decomposition/upper bound above: the zero equivalence is exact, while equality
of TC with the log support-box ratio is conditional on coordinate balance.

### G4. Boolean rank and matroidal boundary

`L_1=0` iff a nonempty relation is a single box (Boolean rank 1). Exhaustive
censuses: 16 relations on 2×2, 64 on 2×3; on 2³, the same
`(L_1,L_2,depth)=(4,0,2)` occurs with Boolean rank 2 and 3, and Boolean rank 2
occurs with `L_1=1..6`. Hence loss spectra and Boolean rank are logically
independent. The committed Round-32 component-0 maximal support faces
`{0,3,4},{2,5},{1,5,6}` (17 independent subsets) fail matroid exchange in 40
cases (e.g. `I={2,5}`, `J={0,3,4}`) and are non-uniform; a matroidal rank
relaxation is not an exact characterization of lossless support layouts.

### G5. Resource geometry of the certified premium

Audited from `synthesis_certificate.json` over all 91 budgets `b_1+b_2≤14`:
unrestricted feasible (45 budgets) iff `b_1,b_2≥3`, a principal orthant with
Pareto minimum `(3,3)`; lossless feasible (36 budgets) iff
`(b_1≥6,b_2≥3) or (b_1≥3,b_2≥6)`, with two incomparable Pareto minima
`(6,3),(3,6)` and a 9-budget hole `{3,4,5}×{3,4,5}`. The lossless set is
**non-convex** (midpoint of `(6,3),(3,6)` is `(4.5,4.5)`, excluded), while the
unrestricted set is convex/principal. Premium: peak and total both 3 states
(ratios `6/3`, `9/6`). Minimal operational `L_1=1`, so premium magnitude is not
determined by projection loss: unbounded `L_1` can coexist with premium 0
(nonminimal diagonal presentations), and premium 3 coexists with `L_1=1`.
Only the one-way implication holds: if a minimum-total unrestricted
realization has `L_1=0`, premium is 0 (positive premium forces lossy fibers at
every minimum realization).

## 3. Consequences for the seven levels

- **Levels 1–3 (planner-achievable, legally reachable, typical/fair-schedule).**
  Snapshot tensor/entropy/matroid invariants cannot separate them: all
  schedules of the path6 calibration world share the same static snapshot,
  while goal reachability differs across schedules and budgets. Committed
  Stage-1 exact enumeration: 10/80 enabled disruption-free five-event path6
  schedules reach the alternating goal (70 fail); at six events there are 160
  enabled disruption-free path6 histories, all 160 terminal without
  disruption, of which 35/160 reach the goal and 125 fail (32 endpoints, 7
  goal endpoints; only 5 all-scaffold dead-end words, a subset of failures).
  Terminality is not goal failure; an earlier reading that treated the 160
  terminal histories as all failing is corrected here. Round-32's snapshot
  merges residuals 1,2 and 3,4 that transitions distinguish; SSR minimum 5 vs
  operational 6 is a direct exact witness of snapshot blindness to dynamics.
- **Levels 4–7 (robust, self-maintaining, self-enabling, cumulative).** These
  require transition/repair/closure structure absent from static relations;
  static invariants at best give outer state-count bounds. Any claim that
  organization "requires correlation" must declare the local alphabet frame,
  the residual partition, and whether dynamics is included, because local
  coarse-graining cannot increase `L_1` and can drive it to 0, while residual
  merging can create or destroy it.
- **No single scalar.** The parity family (constant TC=1 bit, exponential
  support loss) and diagonal family (TC logarithmic, loss quadratic) make the
  program's warning against single scalar organization measures exact.

## 4. External literature (evidence ledger in `data/sources.json`)

- **Aho, Beeri, Ullman (1979)**, *The Theory of Joins in Relational Data Bases*
  (extended abstract, SIGMOD, pp. 107–112; primary PDF fetched): lossless join
  definition (pp. 108–109), Theorem 1 `O(n⁴)` test, Corollary 1, multivalued
  dependency definition and Theorem 4 (p. 112). Our `J_1=box` criterion is the
  relation-specific join dependency; `J_r` generalizes `r`-decomposability.
  No novelty is claimed for lossless-join theory.
- **Chandran, Issac, Karrenbauer (IPEC 2016)**, LIPIcs 63, 11:1–11:13, DOI
  10.4230/LIPIcs.IPEC.2016.11 (primary PDF fetched): p. 11:2 establishes
  Boolean rank = biclique cover number and binary rank = biclique partition
  number; both cover/partition are NP-complete. Our box-cover computations use
  the classical notion.
- **Oum (2005)**, JCTB 95:79–100, DOI 10.1016/j.jctb.2005.03.003 (primary PDF
  fetched): Definition 2.1 cut-rank/rank-width; Proposition 3.1
  `λ_M(X)=cutrk_G(X)+1` for `Bin(G,A,B)`; Corollary 3.2
  branch-width = rank-width+1. Used as matroid/cut-rank context; our matroid
  exchange counterexample shows rank axioms are not exact here.
- **Markov and Shi (2008)**, SIAM J. Comput. 38(3):963–981, DOI
  10.1137/050644756, arXiv:quant-ph/0511069 (abstract fetched): contraction
  `T^{O(1)} exp[O(d)]` from treewidth `d`.
- **Watanabe (1960)**, IBM J. Res. Dev. 4(1):66–82, DOI 10.1147/rd.41.0066:
  metadata verified; original PDF retrieval failed (HTTP 403). The total
  correlation formula and zero-iff-independence property were verified in the
  fetched `dit` documentation (`docs/measures/multivariate/total_correlation.rst`)
  and an abstract snippet; flagged as secondary formula check.
- **Tomassoli (2016)**, *Information Theory for Machine Learning* (tutorial,
  49 pp.; primary PDF fetched): §7 Maximum Entropy, p. 17 gives
  `H(p) ≤ log_2 n` with equality iff `p` is uniform; §13.4 KL Divergence and
  Total Correlation, p. 37 gives
  `TC = KL(p || ∏_i p_i) = Σ_i H(p_i) − H(p) ≥ 0`, zero iff mutually
  independent. Fetched confirmation of the standard identities and support
  bound used in corrected G3; no novelty claimed.
- **Sun and Jafar (2013)**, arXiv:1303.7000 (abstract fetched): non-Shannon and
  Ingleton inequalities strictly tighten distributed index-coding outer bounds
  (2/5→11/28; linear capacity 5/13), supporting the view that entropy/matroid
  inequalities are outer relaxations.
- **Krakauer et al. (2020)**, arXiv:1412.2447 / Theory in Biosciences 139
  (abstract fetched): individuality via coarse-grained partitions that propagate
  information forward. **Rupe and Crutchfield (2018)**, arXiv:1801.00515 /
  Chaos 28:075312 (abstract fetched): behavior-driven local causal states for
  spontaneous coherent structures. Conceptual prior art only.

## 5. Proposed theorems / open problems

*Concurrent-team note.* `G_information_team2.md` (read-only) records
complementary entropy/matroid/LU/sheaf/bisimulation counterexamples. This memo
is independent and makes no exclusivity claim; the overlap is that both teams
find static presentation-relative invariants insufficient without declared
frames, while this memo adds the exact `L_r` monotonicity calculus, the
Round-32/34 resource-geometry audit, and the support-loss vs Shannon-TC
separation.

- **Proved here:** G1 monotonicity calculus and r≥2 counterexamples; G2 static
  trivialization and SSR bound; G3 exact uniform-TC decomposition/upper bound,
  refutation of equating TC with the log support-box ratio by the L-shape
  counterexample, parity/diagonal balanced-family separations, and corrected
  full-box criterion `TC=0 iff p=∏_i p_i` separating product (`TC=0`) from
  non-product (`TC>0`) weights; G4 `L_1=0⟺br≤1` and independence examples; G5
  matroid exchange failure; G6 one-way minimal-loss implication.
- **Open/conjecture G7:** no static invariant of snapshot fibers (all `L_r`,
  Boolean rank, class-count entropy) determines the operational state-count
  premium; transitions/guards/reachability must enter. Related: no
  frame-independent projection-loss scalar exists without a declared local
  alphabet and residual partition.
- **Open:** characterize the exact lossless support minimum by a combined
  biclique-partition/guard-consistency object; find an extensive family with
  lossless-vs-correlated premium (augmented parity family); determine whether
  entropy/TC can ever strictly raise an operational memory lower bound once
  transitions are present; connect coarse-graining monotonicity to repair
  closure (does damage/repair preserve or create support loss?).

## 6. Verification and nonclaims

Commands: `run_all` (deterministic results + SVG; two consecutive runs gave
identical `results.json` SHA-256 `82f109b56b10ab9dcdb8176ca63505d5f778a2314c2770f475c298311e6ddba5`
and identical SVG SHA-256
`8994e3ec88915d88a7d7ed17390203fa2cc35b69233b9fe171af074627e26fc3`),
`verifier` (`independent validation PASS (29 tamper probes, 29 caught,
missed=[])`), and `pytest` (`15 passed`). All claims are finite exact
relational facts. No physical, quantum, gravitational, evolutionary-selection,
priority, or complexity-hardness claim is made. Round-32/34 and Stage-1
historical files are untouched (read-only source hashes recorded in
`data/results.json`).
