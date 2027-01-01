# G3 — Exact tensor, network and correlation-geometry examples connecting causal realization complexity and persistence

*Round-2 Program G working note (G3). Governing vision: [`DIRECTION.md`](../../../DIRECTION.md);
Round-2 orientation: [`orientation.md`](orientation.md). Artifacts:
`experiments/spontaneous_organization/round2/g_information_tensor/`.*

## 0. Orientation record (AGENTS.md)

1. **Question from `DIRECTION.md`.** Under what conditions can an organization maintain the causal
   fabric necessary for continued existence? This lane isolates a minimal exact model: a finite
   support relation `C ⊆ ∏_i Q_i` of admissible configurations, its indicator tensor `T_C`, a
   distribution of local erasures, and local causal repair. We ask which tensor/network/correlation
   quantities bound or predict persistence, and which are blind to it.
2. **Alternatives and assumptions.** Apparent persistence may be explained by (a) local alphabet
   size, (b) redundancy/code distance, (c) correlation/projection loss, or (d) a global repair
   oracle. Assumptions declared: finite exact alphabets, indicator tensor over `Q`, exact MPS
   factorization, i.i.d. site erasure with probability `p` followed by ideal unique decoding,
   and (for repair cost) a pair-read one-site-write GF(2)-linear event model. No supplied clock,
   metric, lattice, topology or global state is assumed.
3. **Advance, boundary or failure.** Advance: an exact survival characterization in terms of the
   difference-support family `Δ(C)`, exact blindness pairs for flattening ranks/MPS bond profile,
   a forced-correlation result from single-erasure persistence, and a repair-event lower bound
   separating tensor bond dimension from causal realization complexity. Boundary/counterexamples:
   identical all-cut tensor geometry and total correlation with different persistence; same
   distance with different random persistence. Failure would be a single static scalar claimed to
   order persistence.
4. **Avoiding count/checklist progress.** The finite certificates (6 examples, 67 grouped
   recomputation checks, pytest) are validation scaffolding only. The conceptual content is the
   separation of (i) tensor factorization geometry, (ii) relational correlation geometry,
   (iii) causal repair complexity, and (iv) erasure persistence.
5. **Unresolved/redirection.** This code model is deliberately minimal and not a generative
   universal organization model. Open: growing-family persistence with causal networks under
   bounded locality, repair bandwidth vs local event cost, and endogenous topology. All
   physical/quantum/gravity lifts remain unclaimed.

## 1. Definitions (all exact finite)

For a nonempty `C ⊆ ∏_{i=1}^n Q_i` (binary examples unless stated):

- **Indicator tensor** `T_C = Σ_{c∈C} |c_1⟩⊗…⊗|c_n⟩`; **flattening rank** `r_S(C)` is the rank
  over `Q` of the matrix flattening `T_C` across `S | S^c`. An exact OBC-MPS in site order has
  minimal bond dimensions equal to contiguous-cut flattening ranks (Pérez-García et al. 2007,
  Theorem 1 p.6; verified here by explicit core construction and contraction).
- **Projection loss** `L_1(C) = |∏_i π_i(C)| − |C|`; **r-wise loss** `L_r(C)=|J_r(C)|−|C|`
  (inherited lane-G/round-33 notions; level-1 losslessness is the lossless-join condition,
  Aho–Beeri–Ullman 1979 pp.108–109).
- **Boolean rank** `br(C)` = minimum number of Cartesian boxes covering `C` (= biclique cover
  number, Chandran–Issac–Karrenbauer 2016 p.11:2).
- **Uniform total correlation** `TC(C)=Σ_i H(p_i)−log_2|C|` for the uniform law on `C`, computed
  as exact log2-prime expressions.
- **Difference-support family** `Δ(C)={supp(x−y): x≠y∈C}`; **code distance**
  `d(C)=min_{D∈Δ(C)} |D|`.
- **Erasure decodability**: an erased site set `E` is uniquely repairable iff no `D∈Δ(C)` has
  `D⊆E` (equivalently projection onto `E^c` is injective on `C`).
- **i.i.d. erasure process** (declared abstract process step): each round erases each site
  independently with rational probability `p`; if the erased set is decodable, the organization
  is repaired to its intact state; otherwise it enters an absorbing extinction class. One-round
  survival is `s_C(p)=Σ_{E decodable} p^{|E|}(1−p)^{n−|E|}`; expected rounds to extinction is
  `1/(1−s)` when `s<1`. This is a process measure, not a physical clock.

## 2. Exact results and counterexamples

### 2.1 Tensor geometry is blind to persistence (R4 vs P4)

Let `R4={0000,1111}` (repetition) and `P4={x: Σx_i=0 mod 2}` (even parity). Both have the same
complete set of 7 bipartition flattening ranks: **all ranks are 2**; both have exact minimal
contiguous MPS bond profile `(2,2,2)` and exact verified rational MPS contractions.

| quantity | R4 | P4 |
|---|---:|---:|
| size `|C|` | 2 | 8 |
| all 7 cut flattening ranks | all 2 | all 2 |
| minimal MPS bond profile | (2,2,2) | (2,2,2) |
| code distance `d` | 4 | 2 |
| adversarial erasure tolerance `d−1` | 3 | 1 |
| decodable-set count profile by `|E|` | [1,4,6,4,0] | [1,4,0,0,0] |
| survival `s(1/2)` | 15/16 | 5/16 |
| expected rounds to extinction at `p=1/2` | 16 | 16/11 |
| projection loss `L_1` | 14 | 8 |
| uniform TC | 3 bits | 1 bit |
| Boolean rank | 2 | 8 |

Thus identical complete flattening-rank tensor geometry and minimal MPS bond dimension coexist
with sharply different persistence. `L_1`, TC and Boolean rank differ here and also do not yield
a universal ordering across other pairs below.

### 2.2 Same size, loss, TC and tensor ranks; different persistence (C1 vs C2)

`C1={0000,0001,0110}` and `C2={0000,0011,0101}` have size 3, all 7 cut flattening ranks equal
(ranks 1 or 2), identical MPS bond profile `(1,2,2)`, identical projection loss `L_1=5`, and
identical exact `TC = 2 log_2 3 − 2` bits. Yet `d(C1)=1`, `d(C2)=2`; decodable profiles are
`[1,3,2,0,0]` vs `[1,4,3,0,0]`; at `p=1/2`, `s=3/8` vs `1/2`; expected extinction rounds `8/5`
vs `2`. Boolean rank (`2` vs `3`) separates this pair, but no single examined scalar orders
persistence across all pairs (e.g. Boolean rank 2 has both the highest R4 persistence and the
lower C1 persistence). The representation-invariant predictor is the full difference-support /
decodable-set structure, equivalently the survival polynomial, not any one scalar.

### 2.3 Persistence forces correlation, but correlation magnitude does not determine persistence

**Proved.** Let `C ⊆ ∏_{i=1}^n Q_i` be nondegenerate (`|π_i(C)|≥2` all `i`) and a box
(`L_1=0`). For `n≥2`, pick `x∈C` and change one coordinate to another value in its projection;
the changed tuple is still in the box, so `d(C)=1`. Hence a nontrivial lossless-product
organization cannot survive even one adversarial site erasure. Every `C` with `d(C)≥2` has
`L_1≥1`. Exact box-family enumeration on alphabets `(2,2),(2,2,2),(3,3),(2,2,3)` found 22 boxes
and 0 violations of `d=1`.

For two components, `d≥2` means no two codewords share a row or column, so `C={(i,i):i<m}` (a
matching) with `m=|C|`, local projections of size `m`, `L_1=m²−m`, `flat rank=Boolean rank=m`,
and `TC=log_2 m`. Exact family `m=2..6`: `L_1=2,6,12,20,30`, `TC=log_2 m`, survival at `p=1/2`
is always `3/4`. Thus local persistence requires a correlation/projection-loss premium; its
magnitude is fixed here by `m`, but Sections 2.1–2.2 show correlation magnitudes do not order
persistence generally.

### 2.4 Causal realization complexity vs tensor-network complexity

Declared local causal model: binary sites, one site erased; an event reads at most two sites and
writes one site with a copy or XOR (GF(2)-linear pair-read one-site-write event). Exact BFS over
reachable linear forms gives minimal events per single erasure:

- repetition `R_n`: **1** event (copy any survivor to the erased site);
- even parity `P_n`: **2** events for `n=4` and **1** for `n=3`; general lower bound `n−2` for
  `n≥3` because `x_i` is the XOR of all `n−1` survivors and each is essential. After `t` pair-read
  events any written value is a binary derivation tree with at most `t+1` survivor leaves, so a
  function depending essentially on `r` survivors needs `t≥r−1` events (`r=n−1` for parity).
  A write to the erased site is mandatory; for `n=2` parity requires 1 event.

Hence R4 and P4 have the same MPS bond profile `(2,2,2)`, but causal repair-event complexity
1 vs 2. Tensor-network bond dimension is not causal realization cost. (The misspecified
oracle-only view would also miss this; repair cost is charged to local events, not to a global
coordinator.)

### 2.5 Structural resource bound for erasure persistence

**Proved.** All `t`-site erasures are uniquely decodable iff projection onto any `n−t` coordinates
is injective, iff `d(C)≥t+1`. Therefore `|C| ≤ q^{n−t}` (Singleton-type bound; cf. Singleton 1964
Theorem 1 p.116). Exact binary `n=4` enumeration over all 65535 nonempty relations gives maximum
`|C|` by tolerance `t=0..4`: `16, 8, 2, 2, 1`; the bound `2^{n−t}` is `16,8,4,2,1`, tight at
`t=0,1,3,4` and non-tight at `t=2` (binary Hamming restriction). Thus local state budget bounds
persistence capability, but is not sufficient; difference-support structure is needed.

## 3. External literature and prior-art boundary

Statuses: `primary_fetched` = fetched primary text read in this session; `primary_metadata_only` =
metadata only. Full ledger with URLs/theorem-page labels: `experiments/spontaneous_organization/
round2/g_information_tensor/data/sources.json`.

- **Singleton (1964)**, *Maximum Distance q-Nary Codes*, IEEE Trans. Inf. Theory 10(2):116–118.
  `primary_fetched`; Theorem 1 p.116 gives `d≤r+1` for `N=q^k, n=k+r`; p.117 Theorem 4 relates
  check-matrix dependence to distance. Used for the projection/Singleton resource bound.
- **Dimakis, Godfrey, Wainwright, Ramchandran (2007)**, *Network Coding for Distributed Storage
  Systems*, INFOCOM 2007; journal IEEE Trans. Inf. Theory 56(9) 2010, arXiv:0803.0632.
  `primary_fetched`; Lemma 1 p.3, Prop. 1 p.4, Prop. 2 p.4 (`α≥1/(n−k)` for MDS repair), Theorem 1
  p.5. Neighboring prior art on storage/repair-bandwidth tradeoffs; our pair-read logical-event
  cost is a different cost model, no transfer claimed.
- **Pérez-García, Verstraete, Wolf, Cirac (2007)**, *Matrix Product State Representations*,
  Quantum Inf. Comput. 7(5–6):401–430, arXiv:quant-ph/0608197v2. `primary_fetched`; Theorem 1 p.6
  (completeness/canonical form via successive SVD; `max_m rank(ρ_m)≤D` MPS bond dimension).
  Used purely as exact linear algebra for indicator tensors.
- **Aho, Beeri, Ullman (1979)**, *The Theory of Joins in Relational Data Bases*, SIGMOD 1979
  pp.107–112, `primary_fetched`; Section 2 pp.108–109 lossless join, Theorem 1 p.109. Prior art
  for level-1 box closure as lossless join.
- **Chandran, Issac, Karrenbauer (2016)**, IPEC 2016, LIPIcs 63:11:1–11:13,
  DOI 10.4230/LIPIcs.IPEC.2016.11, `primary_fetched`; p.11:2 Boolean rank = biclique cover
  number. Prior art for exact small Boolean-rank values.
- **Watanabe (1960)**, *Information Theoretical Analysis of Multivariate Correlation*, IBM J.
  Res. Dev. 4(1):66–82, DOI 10.1147/rd.41.0066, `primary_metadata_only` (bitsavers PDF returned
  HTTP 403); total-correlation formula independently re-derived and checked exactly in code; prior
  lane-G ledger `experiments/spontaneous_organization/lanes/g_information/data/sources.json`
  records the secondary formula check.

No novelty is claimed for Singleton bound, MPS canonical form, lossless joins, Boolean rank,
total correlation, or regenerating codes. Finite exact additions here: the blindness pairs, the
forced-correlation statement, the exact repair-event separation, the exact n=4 table, and the
survival/difference-support formulation.

## 4. Verification and nonclaims

Commands:
```
python3 experiments/spontaneous_organization/round2/g_information_tensor/run_all.py
python3 experiments/spontaneous_organization/round2/g_information_tensor/verify_results.py
python3 -m pytest experiments/spontaneous_organization/round2/g_information_tensor/test_g3_exact.py -q
```
Observed: `run_all.py` deterministic output; `verify_results.py` prints
`independent recomputation PASS (67 grouped checks, 0 mismatches)`; pytest `6 passed`.
All MPS contractions were checked exactly to equal the 0/1 indicator tensors.

**Nonclaims.** All statements are finite exact statements about impacts of declared erasure and
repair models on abstract support relations. The indicator tensor and its MPS/flattening-rank
geometry are a mathematical representation, not physical spacetime, physical geometry, spatial
dimension, area law, curvature, field content, quantum gravity or causation. A bond dimension is
a matrix rank, not a physical length; an MPS is not a physical state claim; an abstract repair
round is not an external clock. The diagonal matching and repetition/parity codes are exact
toy models, not claims about biological, computational or cosmological organization.
