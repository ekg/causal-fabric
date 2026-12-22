# Lane 2 (Round 5B) — Port-partition optimization and bundling invariance

Owner: lane 2.  Scope: static tensors and finite-horizon transducer tensors on
labeled local ports; minimize declared costs over arbitrary port partitions
or characterize what is invariant under full port relabeling and local GL.

All ranks and certificates are exact: GF(2) row ranks/CP ranks or exact
rational ranks over `fractions.Fraction`.  No floating-point SVD is used as
certificate evidence.  The only floats in `data/results.json` are explicit
`log2` displays of certified integer-rank bounds (`log2 7`, `log2 28`).

Files owned by this lane:

- `experiments/r5b_partition/gf2_tensors.py` — packed GF(2) tensors, exact
  flattening ranks, exact CP-rank tables for 3/4 qubits and pair-merged 3-party
  groupings, local GL action and port permutations.
- `experiments/r5b_partition/partitions.py` — exact unordered set partitions
  and equal-size 3-block partition enumerators.
- `experiments/r5b_partition/graph_tensors.py` — graph codes, matroid
  connectivity, stabilizer normal-form profiles on arbitrary qubit parties,
  explicit Rule-90/102 port permutation, Bell-product reduction tensor.
- `experiments/r5b_partition/examples.py` — minimal Q/GF(2) examples: GHZ vs
  W, product of Bell pairs, exact rational Bell-tensor cut ranks.
- `experiments/r5b_partition/optimize.py` — exhaustive 3/4-qubit exact
  optimization, graph partition heuristics, exact treewidth counterexamples.
- `experiments/r5b_partition/ca_partition.py` — CA port-partition scans at
  `N=3,t=1` and `N=9,t=3`.
- `experiments/r5b_partition/run_checks.py`, `data/results.json`.
- `tests/test_r5b_partition.py`, `notes.md`, `claims.tsv`.

Resource log: `python3 -m experiments.r5b_partition.run_checks` takes about
34.8 s; `python3 -m pytest -q tests/test_r5b_partition.py` takes about 27.6 s
(Python 3 standard library + repository modules; deterministic, no random
seed).

Reproduction:

```bash
python3 -m experiments.r5b_partition.run_checks
python3 -m pytest -q tests/test_r5b_partition.py
```

---

## 0. Status labels

- **proved**: algebraic proof in these notes and/or exact exhaustive finite
  verification over the stated domain.
- **exact certificate**: exact integer/GF(2)/Fraction computation recorded in
  `data/results.json` and reproducible by `run_checks.py`.
- **coverage-limited negative / exhaustive finite result**: holds over the
  explicitly stated finite domain only (all 3/4-qubit GF(2) tensors, all
  partitions of the stated sizes, etc.); no extrapolation to larger formats.
- **external standard fact**: minimum bisection NP-hardness or W-state rank
  over C are cited as standard context; they are not used as unproved premises
  for the finite certificates here (the W4 rational lower bound is proved
  locally by mod-2 reduction).

---

## 1. Model, costs, and allowed operations

A **static tensor** `T` on a finite port set `L` has local space `V_l` at port
`l` (qubit port `dim V_l = 2` in the finite exhaustive domains, or a declared
local register `dim V_l = 2^{deg(v)}` in the graph reduction).  A **port
partition** `pi = {B_1,...,B_k}` is an unordered partition of `L` into `k`
nonempty blocks (parties).  A **declared grouping** fixes a particular labeled
partition `pi_0`; **arbitrary port rebundling** allows any partition in the
chosen class (all `k`-block partitions, or prescribed block sizes).

Declared cost units used here (kept separate, no vague scalar):

1. **party cut-rank profile**: `s_B = log2 rank_Q(T_{B|L\B})` for each block
   `B`; reported as the sorted vector of exponents from exact integers.
   Primary scalar objective: `max_B s_B` (max party-cut bits), an integer.
   `sum_B s_B` is also reported but is not a price; it rewards unbalanced
   singleton peeling (observed explicitly below).
2. **exact CP rank** over GF(2) (minimum number of nonzero product tensors),
   and exact rational rank/rank intervals over Q for selected tensors.  For
   tripartite stabilizer tensors the certified log2 rank interval is
   `[max(s), g + sum(e) - 3 min(e) + min(e) log2 7]` (GHZ/EPR/M2 normal form);
   exact rank is stated only when the endpoints coincide or a matching
   explicit decomposition/lower bound is given.
3. **graph cut size**: for the Bell-product graph tensor `T_G`, the exponent
   `log2 cut rank = |delta_G(S)|` in edges; objective `max_B |delta_G(B)|`.

Allowed port-relabeling/GL group: arbitrary permutation of ports `S_n`, and
invertible local maps `GL(V_l)` on each port.  (Permuting input and output
qubit ports independently is allowed when ports are the individual qubits;
that is the key distinction from a fixed declared grouping of `(x_i,y_i)`
pairs.)

Not conflated: static cut/CP rank is not a causal-state memory or runtime
bound.  Finite-horizon deterministic transducers give static spacetime
tensors to which Sections 2–7 apply directly; stationary contextual quotient
cost is interface/task-relative (Section 9).

---

## 2. Invariants under full port relabeling and local GL

Let `lambda_T(B) = rank_Q(flatten_{B|L\B}(T))`.

**Lemma 1 (local-GL invariance, proved).**  For any invertible local maps
`A_l in GL(V_l)`, `lambda_{(otimes A_l) T}(B) = lambda_T(B)` for every
`B subseteq L`.  Proof: the flattening matrix is multiplied on the left and
right by invertible matrices.

**Lemma 2 (port-relabeling covariance, proved).**  For a port permutation
`pi`, `lambda_{pi T}(B) = lambda_T(pi^{-1} B)`.  Hence the complete labeled
cut function transforms by relabeling; the sorted multiset of cut ranks for
each subset size is invariant under `GL x S_n`.

**Corollary (optimization invariant).**  Any objective of the form
`min_pi Phi({lambda_T(B): B in pi})` over all `k`-block partitions (or over
partitions with prescribed sizes) is invariant under local GL and port
relabeling.  In particular, two tensors related by a port permutation (even
without any local GL) have identical optimized values and identical multisets
of partition profiles.

Exact finite checks (`local_gl_and_port_relabeling` in `results.json`):

- all `256` 3-qubit GF(2) tensors x 3 legs x 6 `GL(2,2)` matrices = `4608`
  transforms: 0 cut-profile mismatches;
- 202 deterministic 4-qubit tensors x 4 legs x 6 matrices = `4848`
  transforms: 0 mismatches;
- all `24` permutations of 4 legs on 8 tensors, `2688` subset checks:
  0 covariance mismatches and 0 sorted-signature mismatches.

**The cut function is not a complete invariant (proved).**  Minimal examples:

- **3 qubits over Q:** GHZ `=|000>+|111>` and W `=|100>+|010>+|001>` both
  have flattening rank 2 on all three bipartitions (exact Fraction), but
  exact CP rank 2 vs 3.  W>=3 is certified by the slice-space determinant
  `det([[b,a],[a,0]])=-a^2` (only one projective rank-1 matrix in the
  slice span), plus the explicit 3-term decomposition.
- **4 qubits over Q and GF(2):** GHZ4 (`mask 384`, support `{7,8}`) and W4
  (`mask 278`, support `{1,2,4,8}`) both have identical complete labeled cut
  vector `[2,2,2,2,2,2,2]` over Q (all seven canonical bipartitions) and over
  GF(2), yet exact CP ranks are `2` vs `4` and exact minimum 3-block CP ranks
  `R3_min` are `2` vs `3`.  W4 exact rational rank 4 is proved by
  `rank_Q >= rank_GF(2)=4` (mod-2 reduction of any rational decomposition) and
  the explicit 4-term one-excitation decomposition; every pair-merged GF(2)
  rank is `3` and the pair `(0,1)` has an explicit 3-term Q decomposition, so
  `R3_min_Q=3`.  (Over C, W-state rank 4 is a standard external fact.)

Thus higher-order port-partition rank costs (`R4`, `R3_min`, and their
unordered finest-port analogues) are genuine `GL x S_n` invariants not
determined by the cut function.  They can distinguish genuinely non-port-
equivalent tensors even under arbitrary port relabeling.

---

## 3. Universal collapse under unrestricted port sizes; NP-hardness under prescribed sizes

### 3.1 Singleton peeling (proved)

For any nonzero tensor on `n >= k` qubit ports and any `k >= 2`, choose
`k-1` singleton blocks and one block of the remaining `n-k+1` ports.  A
singleton qubit cut has flattening rank at most `2` (`s <= 1`), and the big
block's cut is the same as the cut of its `k-1`-qubit complement, whose
flattening rank is at most `2^{k-1}`.  Therefore

```
min_{k-block partitions pi} max_B log2 rank(T_{B|B^c})  <=  max(1, k-1).
```

For `k=3` the unrestricted optimum is at most `2` bits (cut rank <= 4) for
*every* nonzero qubit tensor, independent of its structure.  For CP rank:
k=2 arbitrary port partition equals a bipartition flattening rank, so its
minimum is <=2; for k=3, merging two singleton blocks still leaves a cut
rank <=4 across the big block, and each 2-qubit vector in the complement
decomposes into at most 2 products, giving `min R3 <= 8` over any field.
Hence no unbounded cut-rank or CP-rank cost survives arbitrary **unrestricted**
port rebundling; only a nonempty-block constraint can keep it above a
constant.

Exact finite confirmations:

- all `65536` GF(2) 4-qubit tensors: `R2_min` distribution
  `{0:1, 1:2601, 2:62934}` (max 2); `R3_min` distribution
  `{0:1, 1:405, 2:13860, 3:51270}` (max 3; tighter than the general bound 8).
- `N=9,t=3` Rules 90 and 102, all 18 individual qubit ports: exact
  unrestricted 3-block minimum max `lambda` is `2` for both rules.  Explicit
  singleton peel `[ {0}, {1}, rest ]` has `lambda = [1,1,2]`; exhaustive
  subset connectivity shows the only `lambda <= 1` sets are empty/full,
  18 singletons and 18 size-17 complements, so no 3-block partition can have
  all blocks `<=1`.
- cell ports (9 ports, each `(x_i,y_i)`): singleton peeling reaches
  `s=(2,2,4)` (max 4) and the exhaustive 3025-partition scan gives exact
  minimum max `s = 4` for both rules; the normal form there is
  `g=0, e=(0,2,2)`, certified exact rank `2^{max s}=16 = 4` bits.

### 3.2 Prescribed-size optimization is NP-hard (proved reduction)

Given a simple graph `G=(V,E)`, build the **Bell-product tensor on vertex
ports**: one EPR pair `|00>+|11>` per edge, with port `v` having local
dimension `2^{deg(v)}`.  Then for every `S subseteq V`, the tensor factors as
a product over edges; internal edges are local and every crossing edge
contributes an independent EPR pair across the cut, so over Q (and any field)

```
rank_Q(flatten_{S | V\S} T_G) = 2^{|delta_G(S)|}.
```

Therefore minimizing `max_B log2 cut_rank` over `k`-block partitions with
prescribed block sizes is exactly minimum max-cut balanced `k`-partition on
`G`.  For `k=2` with equal sizes this is minimum bisection (standard NP-hard).
Unconstrained sizes avoid hardness only via the singleton-peel constant above;
the hardness comes entirely from the declared size constraint/balance.

Exact rational check on small graphs (`bell_product_graph_tensor_exact_checks`):
for `P4`, star `K1,3`, `C4`, and `P6`, every canonical cut rank equals
`2^{cut_size}` exactly over Q (all checks true; support size `2^{|E|}`).

---

## 4. Exact exhaustive tensor optimization

### 4.1 All 256 3-qubit GF(2) tensors

Exact CP-rank distribution `{0:1, 1:27, 2:162, 3:66}`; 4 sorted cut
signatures, 6 labeled cut vectors.  The all-2 sorted signature `[2,2,2]`
contains 108 rank-2 and 66 rank-3 tensors.  The minimal witness is
GHZ3 mask 129 (`support {0,7}`) vs W3 mask 22 (`support {1,2,4}`):
identical labeled cut vector `[2,2,2]`, GF(2) CP rank `2` vs `3` (and Q rank
`2` vs `3`, Section 2).  With only 3 ports the 3-block partition is unique, so
the rank separation is not removable by rebundling.

### 4.2 All 65536 4-qubit GF(2) tensors (complete partition optimization)

For each tensor we computed exact `R4`, exact `R3_min = min over 6 pair-merges
of exact 3-party GF(2) CP rank`, exact `R2_min = min over 7 bipartitions of
flattening rank`, and the complete cut vector.

- `R4` distribution: `{0:1, 1:81, 2:2268, 3:21744, 4:37530, 5:3888, 6:24}`.
- `R3_min` distribution: `{0:1, 1:405, 2:13860, 3:51270}`.
- `R2_min` distribution: `{0:1, 1:2601, 2:62934}`.
- 10 sorted cut signatures, 26 labeled cut vectors, 17 distinct
  `(signature,R4,R3_min,R2_min)` classes.
- Four sorted signatures contain multiple rank triples:
  - `[2,2,2,2,2,2,1]`: `(R4,R3,R2)=(2,2,1)` and `(3,2,1)`;
  - `[2,2,2,2,2,2,2]`: `(2,2,2)`, `(4,3,2)`, `(6,3,2)`;
  - `[3,3,3,2,2,2,2]`: `(3,3,2)`, `(4,3,2)`, `(5,3,2)`;
  - `[4,4,2,2,2,2,2]`: `(4,2,2)`, `(4,3,2)`, `(5,3,2)`.
- Same labeled cut vector can also have different `R4` (e.g. all-2 vector
  contains GHZ4 `R4=2,R3=2`, W4 `R4=4,R3=3`, and mask 27606 `R4=6,R3=3`),
  while 4 labeled vectors with one cut rank 1 contain both `R4=2` and `R4=3`
  tensors.

This is a complete finite optimization over all port partitions into 2, 3,
and 4 parties for every 4-qubit GF(2) tensor.  The exact `R3_min` and `R4`
separations between GHZ4 and W4 show that a higher-order rank cost survives
arbitrary port rebundling/relabeling even when every cut rank coincides.

### 4.3 Product of Bell pairs: declared grouping versus optimized rank (exact Q)

For the 4-leg state `(|00>+|11>)_{01} (|00>+|11>)_{23}`:

- exact rational cuts: pair cuts `{0,1}` and `{2,3}` have rank 1; four cross
  pair cuts rank 4; single-leg cuts rank 2;
- exact 3-party rank: merging `{0,1}` or `{2,3}` leaves a Bell pair across
  the two remaining parties, exact rank 2; merging any cross pair has a 4x4
  identity flattening, exact rank 4 (explicit 4-term decomposition);
- declared grouping can therefore show 2 vs 4, while the minimum over all
  3-block partitions is exactly 2.

---

## 5. Heuristic comparison

### 5.1 4-qubit GF(2) exhaustive

For a 4-port tensor a natural min-cut heuristic merges the pair with smallest
2-party cut rank `rank(T_{ij|kl})` and evaluates the resulting exact 3-party
rank.  With optimistic tie-breaking among all minimum-cut pairs it matched
exact `R3_min` on **all 65536** tensors (0 mismatches).  With deterministic
lexicographic tie-breaking it failed on **4122/65536** cases, every gap being
`+1`.  Minimal counterexample mask 20 (`support {2,4}`):
`R3_min=1`, min-cut pairs are `{0,3}` and `{1,2}` (both cut rank 1); merging
`{0,3}` gives rank 2 (lex failure) while merging the entangled pair `{1,2}`
gives the exact optimal rank 1.  This is a coverage-limited finite observation
(not a general theorem) and shows tie-breaking/structural choice matters even
for tiny tensors.

### 5.2 All 32768 labeled 6-vertex graphs (Bell-product objective)

Exact optimum over the 15 equal `2+2+2` partitions, objective max block cut:
distribution `{0:76, 1:600, 2:4322, 3:8190, 4:11801, 5:5550, 6:2048, 7:165,
8:16}`.  Deterministic heuristic failures:

| heuristic | failures / 32768 | first failure mask |
|---|---:|---:|
| greedy minimum-cut pairing | 16146 | 92 |
| recursive balanced min-cut (split size 2 off, then remaining) | 6361 | 168 |
| min-degree elimination-order consecutive split (treewidth order) | 23527 | 44 |

Exact treewidth of the same graph was also computed for every graph, and is
not a sufficient predictor in either direction:

- treewidth 1 occurs with optima `0,1,2,3,4`; treewidth 2 with optima
  `2,3,4,5`; treewidth 4 with optima `6,7,8`;
- optimum 2 occurs at treewidth 1 and 2; optimum 4 at treewidth 1, 2, 3;
  optimum 8 at treewidth 4 and 5.
- explicit: mask 1 (single edge, tw 1, opt 0) vs mask 31 (star `K1,5`, tw 1,
  opt 4) have same treewidth and different optima; mask 7 (tw 1, opt 2) vs
  mask 35 (triangle + isolates, tw 2, opt 2) have same optimum and different
  treewidth.

No vague "complexity" score is assigned; all entries are exact integers on
the declared graph/port model.

---

## 6. CA transducer graph tensors: port-relabeling collapse of Rules 90/102

### 6.1 Explicit non-dihedral port permutation (proved for odd t)

For a ring of length `n=3t` with `n` odd, let `P` be coordinate permutation
`(P x)_i = x_{2i mod n}` and `S` the cyclic shift.  Because `2` is invertible
modulo odd `n`, `P` is a permutation and `P^{-1} S P = S^2`.  Rule 90 has
one-step matrix `S^{-1}(I+S^2)` and Rule 102 has `I+S`, so

```
F90^t = S^{-t}(I+S^2)^t
      = S^{-t} P^{-1} (I+S)^t P
      = Q F102^t P,      Q = S^{-t} P^{-1}.
```

Both `P` and `Q` are coordinate permutations.  Hence the time-`t` graph
tensors (support `C_F={(x,Fx)}`, all amplitudes 1) are **equal up to relabeling
the input ports by `P` and output ports by `Q`**, with no local basis change.
Verified copies of codewords: `t=1` all 8/8, `t=3` all 512/512, `t=5` all
32768/32768 (`ca_port_permutation_and_frame_certificates`).  Explicit
permutation arrays for `t=3` are stored in `results.json`
(`p=[0,2,4,6,8,1,3,5,7]`, `q=[3,8,4,0,5,1,6,2,7]`).

Consequence: **the previously reported 1.193-bit dihedral gap at `t=3` is a
non-dihedral port-relabeling artifact.**  It is not merely killed by taking an
optimized value: the two labeled kernel/tensor objects are port-permutation
equivalent, so no port-relabeling-invariant quantity (cut-based or CP-rank)
can distinguish them at `t=3` (or any odd `t`, including `t=7,13`).  At
`t=2,4,8` dihedral output frames already map `F90` to `F102` (`s=4,8,16`), so
those are also port-relabeling artifacts.  `t=6` is not covered by the odd
theorem and was not exhaustively checked; the even factor decomposition of the
earlier rounds applies.

### 6.2 `t=1`, `N=3`: all 90 3-block qubit partitions

For both Rules 90 and 102 the exact multiset of stabilizer profiles
`(sorted s, g, sorted e)` over all 90 partitions is identical:

| `s` | `g` | `e` | count (each rule) |
|---|---:|---|---:|
| `(1,1,2)` | 0 | `(0,1,1)` | 15 |
| `(1,2,2)` | 1 | `(0,0,1)` | 24 |
| `(2,2,2)` | 0 | `(1,1,1)` | 8 |
| `(2,2,2)` | 2 | `(0,0,0)` | 7 |
| `(1,2,3)` | 0 | `(0,1,2)` | 36 |

Rule 170 has 6 profile types (including a product partition
`s=(0,0,0),g=0,e=0`) and differs from both.

- Declared cell grouping `(x_i,y_i)`: Rule 90 `s=(2,2,2),g=2,e=(0,0,0)`
  (exact rank `2^2=4`, 2 bits); Rule 102 `s=(2,2,2),g=0,e=(1,1,1)` (upper
  `log2 7`, original rank-7 M2 witness).
- Applying the explicit `t=1` port permutation to the declared Rule-90
  grouping gives a Rule-102 partition `[12,17,34]` with profile
  `s=(2,2,2),g=2,e=(0,0,0)`, exact rank 4.  Thus the 4-vs-7 gap at `t=1`
  is entirely declared-grouping relative and disappears under arbitrary port
  rebundling/relabeling.  The full profile-multiset equality is stronger
  evidence: every partition profile of Rule 90 occurs for Rule 102 with the
  same multiplicity.

### 6.3 `t=3`, `N=9`: cell-port versus equal-qubit rebundling

**Cell ports (each port = `(x_i,y_i)`, 9 ports, all 3025 3-block
partitions).**

- Rule 90: 12 distinct profile types; Rule 102: 33 types.
- Both have exact minimum `max s = 4` (achieved by 36 unequal partitions,
  e.g. sizes `(7,1,1)`, `s=(2,2,4)`, `g=0,e=(0,2,2)`, certified exact
  rank `16` = 4 bits) and minimum `g=0`.
- Restricting to equal `3+3+3` cell blocks (280 partitions): both have
  `min max s = 6`, but profile-type counts differ (2 types for 90, 6 for 102).
  Declared contiguous grouping: Rule 90 `s=(6,6,6),g=6,e=(0,0,0)` (exact
  rank `2^6=64`, upper 6 bits) vs Rule 102 `s=(6,6,6),g=0,e=(3,3,3)`
  (upper `3 log2 7 = 8.422` bits).  On the 280 equal cell partitions the
  smallest certified upper bounds are 6 (Rule 90) versus `4+log2 7=6.807`
  (Rule 102), a residual declared-cell-grouping gap of `0.807` bits in the
  upper rank bound, with equal lower bound 6.
- Specific cell rebundlings `residue_orbits {0,3,6},{1,4,7},{2,5,8}` and
  `nonaligned {0,4,8},{1,5,6},{2,3,7}` both give identical profiles
  `s=(6,6,6), g=2, e=(2,2,2)` (upper `6.807` bits) for 90 and 102.

**Equal qubit ports (`6+6+6`, all `2,858,856` unordered partitions per
rule).**

- The complete profile distribution over `lambda = (lambda1,lambda2,lambda3)`
  is identical for Rules 90 and 102:
  `(4,4,4):6`, `(4,4,5):90`, `(4,4,6):297`, `(4,5,5):1116`,
  `(4,5,6):7704`, `(4,6,6):15336`, `(5,5,5):6702`, `(5,5,6):96849`,
  `(5,6,6):624402`, `(6,6,6):2106354` (sum 2,858,856 each).
- Both rules attain `min max lambda = 4` on exactly 6 partitions each, all
  with profile `(4,4,4)`, and all with stabilizer normal form
  `g=2, e=(1,1,1)` (locally `diag_4 ⊗ M_2`), certified rank interval
  `[4, log2 28 = 4.807355]` (exact rank 28 conditional on Alder-Strassen).
  Thus **even the conditional upper-bound gap disappears** once input and
  output qubits may be rebundled arbitrarily at equal party sizes; the
  earlier 1.193-bit gap is tied to the contiguous/cell pairing.
- Pulling back the declared Rule-90 contiguous grouping through the explicit
  `t=3` port permutation gives the Rule-102 partition `[18116,100632,143395]`
  with `s=(6,6,6), g=6, e=(0,0,0)`, exact rank 64 = 6 bits, exactly matching
  Rule 90's declared contiguous profile.

---

## 7. What survives arbitrary rebundling versus only a declared grouping

1. **Unrestricted-size cut-rank optimization:** collapses to a constant
   `<= max(1,k-1)` bits (singleton peel; Section 3.1).  No tensor invariant
   survives except nonzero/zero and minor cut-value pathologies.
2. **Unrestricted-size CP rank:** `R2_min <= 2`; `R3_min <= 8` over any field
   for qubit ports (Section 3.1); observed `R3_min <= 3` over all 4-qubit
   GF(2) tensors.
3. **Prescribed-size optimization:** NP-hard in general via Bell-product
   graph tensors = minimum bisection (Section 3.2); heuristics fail
   extensively (Section 5).
4. **Cut-based costs on port-relabeling-equivalent tensors:** cannot survive
   by Corollary to Lemmas 1–2.  Rules 90/102 at `t=1,2,3,4,5,8` (and all odd
   `t`) are port-permutation equivalent or dihedrally output-relabeled, so
   their declared-grouping gaps are labeling artifacts, not bundling-robust
   invariants (Section 6).
5. **Higher-order tensor-rank costs do survive arbitrary port relabeling for
   genuinely non-equivalent tensors:** `R4` and `R3_min` (minimum over
   3-block partitions of exact CP rank) are `GL x S_n` invariants and
   separate GHZ4 (`R4=2,R3_min=2`) from W4 (`R4=4,R3_min=3`) over Q and GF(2)
   despite identical complete cut functions (Section 2).  They do **not**
   separate Rules 90/102 because those are port-permutation equivalent.
6. **Declared grouping matters** when labels are fixed: t=1 declared cells
   give 4 vs 7; t=3 declared cell blocks give conditional upper bounds
   6 vs 6.807; product-of-Bell-pairs gives 2 vs 4 depending on merged pair.
   But every such difference is relative to a declared partition and is
   erased by the appropriate port relabeling or by optimizing over all
   partitions.

No new invariant or physical/CA price is claimed.  The W4/GHZ4 separation is
already visible to conventional SLOCC/rank invariants; the contribution here
is the exact port-partition/bundling accounting and the explicit collapse of
the calibration pair's reported gap.

---

## 8. Minimal examples and certificates

| witness | exact statement | certificate |
|---|---|---|
| GHZ3 vs W3 (GF(2), Q) | identical complete cut function (all rank 2); CP rank 2 vs 3 | `examples.ghz_vs_w_certificate(3)`, `exhaustive_3qubit_gf2` |
| GHZ4 vs W4 (GF(2), Q) | identical all-7 labeled cut vector `[2,...,2]`; CP rank 2 vs 4; `R3_min` 2 vs 3 | `examples.ghz_vs_w_certificate(4)`, `exhaustive_4qubit_gf2` |
| Product of Bell pairs on 4 legs (Q) | pair merge rank 2 vs cross-pair merge rank 4; optimized 3-block rank 2 | `examples.product_of_bell_pairs_certificate` |
| Bell-product graph tensor (Q) | cut rank `2^{|delta_G(S)|}` for every cut; P4/K1,3/C4/P6 exact | `examples.bell_tensor_exact_cut_ranks` |
| Heuristic tie failure (GF(2)) | mask 20: `R3_min=1`, lex min-cut merge gives 2, optimistic tie succeeds | `exhaustive_4qubit_gf2` |
| Graph heuristic failures | masks 92 (greedy), 168 (recursive min-cut), 44 (treewidth order) | `graph_partition_panel_n6` |
| Treewidth non-determination | masks 1 vs 31 (tw 1, opt 0 vs 4); masks 7 vs 35 (opt 2, tw 1 vs 2) | `graph_partition_panel_n6`, tests |
| Rule 90/102 `t=1` | pulled-back Rule-102 partition gives exact rank-2 profile; all 90 partition profile multisets equal | `ca_t1_partition_scan` |
| Rule 90/102 `t=3` | explicit input/output port permutation maps tensors; equal 6+6+6 profile distributions identical; both optimize to `g=2,e=(1,1,1)` interval `[4,4.807]` | `port_permutation_90_to_102(3)`, `ca_t3_equal_qubit_partition_scan` |
| Singleton peel collapse | `N=9,t=3` unrestricted qubit 3-block min max `lambda=2`; cell min max `s=4` | `ca_t3_unrestricted_qubit_collapse`, `ca_t3_cell_partition_scan` |

---

## 9. Transducer scope and boundary

A deterministic finite-horizon transducer (e.g. a CA rectangle or ring block)
has a static spacetime tensor on its boundary input/output ports; Sections
2–7 apply verbatim to that tensor, including arbitrary qubit-port partitions
and local GL on ports.  The CA ring scans above are transducer tensors with
`2N` qubit ports (`N=3t` cells).

For a **stationary** contextual transducer quotient, cost is defined relative
to a declared interface (input/output alphabets, observation map, initial
sets, horizon, replacement class); Round 3/4 showed that identical declared
restricted behavior implies identical minimum realization cost, while
rebundling/coarsening the observed interface changes the task and hence can
change state count or bits (e.g. observing one output bit versus both).  Such
a contextual quotient is not a function of the static cut function; no bridge
from static cut ranks to causal memory is claimed, and the port-partition
collapse above must not be confused with a statement about every fixed
interface's contextual cost.  If only the declared interface is renamed
consistently, contextual cost is invariant (trivial renaming); if ports are
rebundled into a different declared input/output/observation split, the
interface declaration changes and the cost is no longer comparable as an
invariant of the same task.

---

## 10. Open risks / coverage limits

- Exact CP-rank optimization is complete only for 4-qubit GF(2) tensors and
  selected rational witnesses; 4x2x2 ranks for larger qubit counts over C are
  not exhaustively certified.  GF(2) CP ranks are finite-field facts and do
  not generally equal Q/C ranks (W4 is checked separately over Q; general
  tensors may differ).
- The universal collapse bounds (Sections 3.1) are for qubit ports/local
  dimension 2; for arbitrary local dimension `d`, `k`-block singleton peel
  gives `<= (k-1) log2 d` and CP refine bound generalizes accordingly; only
  the binary case is certified exhaustively.
- Odd-`t` port permutation proof covers all odd `t`; `t=6` and general even
  `t` outside power-of-two/dihedral cases were not exhaustively scanned at
  `N=18` (too many equal-partition profiles for our scan).  The earlier
  round's factor decomposition remains the relevant statement there.
- The Alder-Strassen conditional exactness of rank 28 at `t=3` is external
  literature input; without it the certified interval for both rules under
  equal qubit rebundling is `[4, log2 28]`, still identical across 90/102.
- Graph heuristic/treewidth results are exhaustive only for `n=6` labeled
  graphs and the stated deterministic heuristics; no claim is made about
  approximation ratios for large graphs or about all possible heuristics.
- Minimum bisection NP-hardness is a standard external theorem; the local
  contribution is the exact Bell-product tensor reduction/cut-rank formula
  (verified on small graphs), not a new complexity proof.
- `t=1` saturation at `g=2,e=0` and `t=3` equal-qubit optimum
  `g=2,e=(1,1,1)` are stabilizer normal-form statements; exact rank 28 is
  conditional on Alder-Strassen, while rank 4 and rank 64 endpoints are
  exact.  No physical energy or CA runtime bound is implied.
