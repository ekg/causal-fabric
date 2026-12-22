# Lane 2 round-2 notes: N=9,t=3 frame cross-check, ordinary-time Rule 90, and algebraic factorizability

All calculations are exact GF(2) or exact rational/integer arithmetic.  The
only non-exact expressions are the derived price bounds containing `log2 7`;
where a strict inequality is needed we give the exact equivalent (`2^4 > 7`).

Code and tests:
* `experiments/matroids/round2.py` — independent raw-rule/frame cross-check,
  Rule-90 block-matrix/kernel characterization, bounded-factor tensor products.
* `tests/test_matroids_round2.py` — all round-2 assertions.
* `experiments/matroids/round2_results.json` — machine-readable frame tables,
  exact ordinary-time values through `t=128`, and factorization signatures.
* Existing lane code (`gf2.py`, `linear_codes.py`, `stabilizer.py`,
  `ca_families.py`) supplies exact subspaces, graph codes, rational ranks and
  normal-form counts.

Reproduction:
```bash
python3 -m pytest -q tests/test_matroids_round2.py
python3 -m pytest -q tests
python3 experiments/matroids/round2.py > experiments/matroids/round2_results.json
```

## 1. Independent cross-check of lane 10 N=9,t=3 dihedral frames

### 1.1 Conventions and independence

From the raw rule convention
`f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`, `round2.py` builds the one-step
periodic matrix on `N=9` cells directly by evaluating `f_r` on basis inputs,
then computes the 3-step map `F^3` by packed GF(2) matrix powers.  For comparison
with lane 10, output frames act as
`F_{r,s} = S^s R^r F` with `(S u)_i = u_{i+1}` and `(R u)_i = u_{-i}`, i.e.
row `i` of `F_{r,s}` is row `(-1)^r (i+s)` of `F` modulo `N`.  This raw
construction agrees matrix-for-matrix with `ca_families.periodic_map_rows` on
all tested `(rule,N,t)` (included in the tests).

For each frame `F_{r,s}` (18 dihedral frames: `r in {0,1}`, `s in 0..8`):

* dependency graph: bipartite graph on 9 input vertices and 9 output vertices,
  edge `(j, 9+i)` iff `F[i,j]=1`; component sizes are from union-find;
* stabilizer counts `(g,e,s,l)` are computed with this lane's independent
  packed GF(2) stabilizer code from the graph-code stabilizer space
  `L = X_C + Z_{C^perp}` and the BFG formulas of `experiments/matroids/stabilizer.py`.
  Our `e_tuple` order is `(e_AB,e_AC,e_BC)`; lane 10 reports
  `(e_AB,e_BC,e_CA)`, so tables below use **lane-10 order `(AB,BC,CA)`** and
  our code converts explicitly.

### 1.2 Dependency connectivity

Both original maps and every one of their 36 dihedral output frames have a
single connected bipartite component of all 18 vertices.  This was checked
directly on every frame (not inferred only from row permutation).  This
reproduces lane 10's connectivity claim.

### 1.3 Complete frame tables

Every entry below was computed independently and also matches lane 10's
`enumerate_frames` output and its `results/ring_rule_scan.json` summary values.
Party sizes are `n_A=n_B=n_C=6` qubits repeated below as `l_i = 6 - s_i`.

#### Rule 90, N=9, t=3

| r | s | g | e=(AB,BC,CA) | s=(A,B,C) | l=(A,B,C) | component sizes |
|---|---|---|---|---|---|---|
| 0 | 0 | 6 | (0,0,0) | (6,6,6) | (0,0,0) | (18,) |
| 0 | 1 | 2 | (2,2,2) | (6,6,6) | (0,0,0) | (18,) |
| 0 | 2 | 4 | (1,1,1) | (6,6,6) | (0,0,0) | (18,) |
| 0 | 3 | 2 | (2,2,2) | (6,6,6) | (0,0,0) | (18,) |
| 0 | 4 | 2 | (1,1,1) | (4,4,4) | (2,2,2) | (18,) |
| 0 | 5 | 2 | (1,1,1) | (4,4,4) | (2,2,2) | (18,) |
| 0 | 6 | 2 | (2,2,2) | (6,6,6) | (0,0,0) | (18,) |
| 0 | 7 | 4 | (1,1,1) | (6,6,6) | (0,0,0) | (18,) |
| 0 | 8 | 2 | (2,2,2) | (6,6,6) | (0,0,0) | (18,) |
| 1 | 0 | 0 | (4,2,2) | (6,6,4) | (0,0,2) | (18,) |
| 1 | 1 | 2 | (2,2,2) | (6,6,6) | (0,0,0) | (18,) |
| 1 | 2 | 0 | (2,4,2) | (4,6,6) | (2,0,0) | (18,) |
| 1 | 3 | 0 | (2,4,2) | (4,6,6) | (2,0,0) | (18,) |
| 1 | 4 | 2 | (2,2,2) | (6,6,6) | (0,0,0) | (18,) |
| 1 | 5 | 0 | (2,2,4) | (6,4,6) | (0,2,0) | (18,) |
| 1 | 6 | 0 | (2,2,4) | (6,4,6) | (0,2,0) | (18,) |
| 1 | 7 | 2 | (2,2,2) | (6,6,6) | (0,0,0) | (18,) |
| 1 | 8 | 0 | (4,2,2) | (6,6,4) | (0,0,2) | (18,) |

#### Rule 102, N=9, t=3

| r | s | g | e=(AB,BC,CA) | s=(A,B,C) | l=(A,B,C) | component sizes |
|---|---|---|---|---|---|---|
| 0 | 0 | 0 | (3,3,3) | (6,6,6) | (0,0,0) | (18,) |
| 0 | 1 | 0 | (3,3,3) | (6,6,6) | (0,0,0) | (18,) |
| 0 | 2 | 0 | (3,3,3) | (6,6,6) | (0,0,0) | (18,) |
| 0 | 3 | 2 | (2,2,2) | (6,6,6) | (0,0,0) | (18,) |
| 0 | 4 | 0 | (3,3,3) | (6,6,6) | (0,0,0) | (18,) |
| 0 | 5 | 0 | (3,3,3) | (6,6,6) | (0,0,0) | (18,) |
| 0 | 6 | 0 | (3,3,3) | (6,6,6) | (0,0,0) | (18,) |
| 0 | 7 | 0 | (3,3,3) | (6,6,6) | (0,0,0) | (18,) |
| 0 | 8 | 0 | (3,3,3) | (6,6,6) | (0,0,0) | (18,) |
| 1 | 0 | 2 | (2,2,2) | (6,6,6) | (0,0,0) | (18,) |
| 1 | 1 | 6 | (0,0,0) | (6,6,6) | (0,0,0) | (18,) |
| 1 | 2 | 2 | (2,2,2) | (6,6,6) | (0,0,0) | (18,) |
| 1 | 3 | 2 | (2,2,2) | (6,6,6) | (0,0,0) | (18,) |
| 1 | 4 | 6 | (0,0,0) | (6,6,6) | (0,0,0) | (18,) |
| 1 | 5 | 2 | (2,2,2) | (6,6,6) | (0,0,0) | (18,) |
| 1 | 6 | 2 | (2,2,2) | (6,6,6) | (0,0,0) | (18,) |
| 1 | 7 | 6 | (0,0,0) | (6,6,6) | (0,0,0) | (18,) |
| 1 | 8 | 2 | (2,2,2) | (6,6,6) | (0,0,0) | (18,) |

Observations from the independent tables:

* **Every Rule-102 frame has `max(s_A,s_B,s_C)=6`**; in fact for Rule 102 all
  three `s` entries equal 6 in all 18 frames.  Hence every Rule-102 frame has
  flattening lower bound `log2 rank >= 6`.  Frames `(1,1),(1,4),(1,7)` have
  `g=6,e=(0,0,0)`, i.e. six GHZ triples, giving explicit rank `2^6=64` and
  exact optimized price `6`.
* **Rule-90 frame `(0,4)`** (and `(0,5)`, which has identical counts and
  price) has `g=2, e=(AB,BC,CA)=(1,1,1), s=(4,4,4), l=(2,2,2)`.  Its lower
  bound is `4`; its normal-form upper bound is
  `g+sum(e)-3 min(e)+min(e) log2 7 = 2 + log2 7 = 4.8073549...`, because the
  one EPR pair per edge is an explicit `M_2`/EPR-triangle rank-7 factor (same
  decomposition as Rule 102 t=1) times two GHZ triples (rank 4).
  Lane 10's tie-break picks `(0,4)` over `(0,5)` (`C_hop=36, C_cut=9,
  D_lb=4, C_swap=20` for both); the choice does not affect the price bound.
* **Cut rank of Rule-90 frame `(0,4)`.**  For all three party cuts the exact
  projection dimensions are `dim proj_A C = 5`, `dim proj_{A^c} C = 8` and
  `lambda = 5+8-9 = 4`.  The 0/1 flattening matrix has:
  `log2 rank = 4`, exact rational rank `16`, GF(2) support rank `16`,
  distinct-row count `16`, and passes the exact flat-spectrum Gram identity
  (scale `2^{9-4}=32`).  Thus "cut rank 4" in lane 10 means **log2
  flattening/cut rank 4**; the actual flattening matrix rank is `2^4=16`.
  Same certificate for A, B and C.
* Therefore `price_opt(Rule 102) = 6`, while
  `price_opt(Rule 90) in [4, 2+log2 7]`, giving the certified static gap
  `6 - (2 + log2 7) = 4 - log2 7`, positive exactly because `2^4=16>7`.
  This independently confirms lane 10's N=9,t=3 witness numbers.

## 2. Periodic ordinary-time Rule 90: exact symbolic characterization

For periodic `N=3t` at time `t`, Rule 90 is multiplication by
`h_t(S) = (S+S^{-1})^t = sum_{j=0}^t binom(t,j) mod 2 * S^{t-2j}`.  The
number of shift exponents is governed by Lucas:
`binom(t,j)` is odd iff `j & ~t == 0` (i.e. `j` is a binary submask of `t`).

### 2.1 Block derivation and the exact matrix characterization

Split the `3t` cells into three contiguous blocks `A,B,C` of length `t`.
Define the polynomial coefficients
```
q_k = binom(t, k/2) mod 2   if k is even and 0 <= k < t,
q_k = 0                     if k is odd,
```
equivalently `q_k = 1` iff `k=2j < t` and `j` is a submask of `t`.  Let `L`
be the `t x t` lower-triangular Toeplitz matrix `L_{i,b} = q_{i-b}` for
`i >= b` (`L = sum_{k<t} q_k N^k` with `N` the lower shift, `N^t=0`).  Since
`q_0 = binom(t,0)=1`, `L` is invertible over GF(2).

For `x = (x_A,x_B,x_C)` with block vectors of length `t`, the Rule-90
output on block A is
```
y_A = L x_B + L^T x_C.
```
(Check: for row `i in A`, a B cell `t+b` contributes with exponent
`t+b-i`, coefficient `c_{t+b-i}=q_{i-b}` for `b<=i`; a C cell `2t+c`
contributes with negative exponent `-(t+i-c)`, and symmetry
`c_{-e}=c_e` gives `q_{c-i}` for `c>=i`, which is row `i` of `L^T`.)
Cyclically the three block outputs are
`y_A = L x_B + L^T x_C`, `y_B = L^T x_A + L x_C`,
`y_C = L x_A + L^T x_B`.

Now consider the graph code `C_F = {(x,Fx)}` and the subspaces
`K_P = {x : x_P=0, (Fx)_P=0}` used previously:
```
K_A = {(0, M z, z)},
K_B = {(z, 0, M z)},
K_C = {(M z, z, 0)},       where M = L^{-1} L^T.
```
Because `L` and `L^T` are invertible:
* each `K_P` has dimension `t`;
* the pairwise intersections of `K_A,K_B,K_C` are zero;
* `K_{BC} = {x supported on A : (Fx)_B=(Fx)_C=0}` is zero because on that
  support `y_B=L^T x_A` and `y_C=L x_A`; hence every party-cut log2 rank is
  `lambda(P) = 3t - t - 0 = 2t` for all `t`.

The relation `a+b+c=0` with `a in K_A`, `b in K_B`, `c in K_C` has parameter
equations
```
z_2 = M z_3,  z_3 = M z_1,  z_1 + M z_2 = 0,
```
so `(I + M^3) z_1 = 0`.  Therefore
```
gamma(t) := dim ker(I + M^3) = dim C_F - dim(K_A+K_B+K_C) = g(t)/2.
```
For Rule 90 the transpose/reversal symmetry gives the same `gamma(t)` for
`C_F^perp`, hence
```
g(t) = 2 gamma(t),
e_AB(t) = e_AC(t) = e_BC(t) = (2t - g(t))/2 = t - gamma(t),
s_A(t)=s_B(t)=s_C(t)=2t,  l_P(t)=0.
```
This is an exact symbolic characterization for every `t >= 1`; the matrix
`L` is explicit from the Lucas submask rule.  It was verified against direct
graph-state stabilizer counts for every `t=1..24` (all exact) and against
direct `gamma` values for odd `t<=39`.

Also, for even `t=2t'`, Rule 90 over GF(2) satisfies
`F_{2t'} = (S^2+S^{-2})^{t'}` and the even/odd cells form two disjoint cycles
of length `3t'`, each carrying the `t'` system.  The party blocks split
correspondingly, so normal-form counts add:
`g(2t)=2g(t), e(2t)=2e(t), s(2t)=2s(t)`.  This gives a geometric proof of the
scaling observed in exact data, reducing the non-power-of-two novelty to odd
`t`.

### 2.2 Extended exact data and counterexample

Using the exact `M`-nullity formula, values were computed for all `t=1..128`.
The first 32 are:

| t | gamma(t) | g(t)=2gamma | 2t | g != 2t? |
|---|---|---|---|---|
| 1 | 1 | 2 | 2 | no |
| 2 | 2 | 4 | 4 | no |
| 3 | 3 | 6 | 6 | no |
| 4 | 4 | 8 | 8 | no |
| 5 | 3 | 6 | 10 | **yes** |
| 6 | 6 | 12 | 12 | no |
| 7 | 1 | 2 | 14 | **yes** |
| 8 | 8 | 16 | 16 | no |
| 9 | 3 | 6 | 18 | **yes** |
| 10 | 6 | 12 | 20 | **yes** |
| 11 | 3 | 6 | 22 | **yes** |
| 12 | 12 | 24 | 24 | no |
| 13 | 3 | 6 | 26 | **yes** |
| 14 | 2 | 4 | 28 | **yes** |
| 15 | 3 | 6 | 30 | **yes** |
| 16 | 16 | 32 | 32 | no |
| 17 | 3 | 6 | 34 | **yes** |
| 18 | 6 | 12 | 36 | **yes** |
| 19 | 5 | 10 | 38 | **yes** |
| 20 | 12 | 24 | 40 | **yes** |
| 21 | 3 | 6 | 42 | **yes** |
| 22 | 6 | 12 | 44 | **yes** |
| 23 | 5 | 10 | 46 | **yes** |
| 24 | 24 | 48 | 48 | no |
| 25 | 5 | 10 | 50 | **yes** |
| 26 | 6 | 12 | 52 | **yes** |
| 27 | 3 | 6 | 54 | **yes** |
| 28 | 4 | 8 | 56 | **yes** |
| 29 | 7 | 14 | 58 | **yes** |
| 30 | 6 | 12 | 60 | **yes** |
| 31 | 1 | 2 | 62 | **yes** |
| 32 | 32 | 64 | 64 | no |

The first counterexamples to `g=2t` are `t=5` (`g=6`, `e=(2,2,2)`) and
`t=7` (`g=2`, `e=(6,6,6)`); note `t=3` still has `g=6=2t` because `gamma(3)=3`.
For `t<=128`, the exact formula gives `g=2t` only at `t=1,2,3,4,6,8,12,16,24,
32,48,64,96,128` (checked in `round2.py`; `t=6` etc. are powers of two times
`3` where `gamma(3)=3`); many odd and mixed values deviate.

### 2.3 Special families from the exact characterization

* **`t = 2^k` (proved):** `t` has only top bit and zero; the only submask
  `j` with `2j<t` is `j=0`, so `q_0=1` and `L=I`, `M=I`.  Then
  `gamma(t)=nullity(I+I)=t`, hence `g=2t`, `e=(0,0,0)`.  This recovers the
  power-of-two calibration family from the block matrix.
* **`t = 2^k - 1` (closed form from recurrence):** all `j<=t` are submasks,
  so `q_{2j}=1` for all even `2j<t`; `L=(I+N^2)^{-1}`.  Direct computation
  gives the simple matrix action
  `(M x)_0=sum_{even} x`, `(M x)_1=sum_{odd} x`, `(M x)_i=x_{i-2}` for
  `i>=2`.  Solving `(I+M^3)x=0` via the resulting period-6 recurrence gives
  `gamma(t)=gcd(6,t) = 1` for `k` odd and `3` for `k` even.  Verified for
  `k=1..8` (`t=1,3,7,15,31,63,127,255`).
* **`t = 2^k + 1` (observed exact):** `gamma=3` for `k=1..7`
  (`t=3,5,9,17,33,65,129`), so `g=6`; no proof is claimed for all `k`.
* General odd `t`: no simple arithmetic closed form is claimed; the exact
  kernel formula `gamma(t)=nullity(I+(L^{-1}L^T)^3)` is the symbolic
  characterization, and it explains why `2t` fails rather than being a
  tabulated accident.

## 3. Is the N=9,t=3 witness algebraically nonfactorizable beyond graph connectivity?

We separate three notions of factorization.

### 3.1 Original cell-coordinate dependency graph

Both Rule 90 and Rule 102 at `N=9,t=3`, and all 36 dihedral output frames,
have a connected 18-vertex bipartite dependency graph `(18,)`.  Thus there is
no partition of the original input/output cell coordinates into disjoint
blocks or repeated cell triples; in the narrow sense used by lane 10's
`factorization_class="connected"`, both are nonfactorized.  Row permutations
(output frames) preserve component sizes, so frame optimization cannot change
this.

### 3.2 Tensor / local-invertible algebraic factorization (stabilizer normal form)

Under the allowed static local invertible operations, the relevant algebraic
classification is the BFG tripartite stabilizer normal form.  For a pure
tripartite stabilizer state, `(n_A,n_B,n_C,g,e_AB,e_AC,e_BC)` (hence
`l_P=n_P-s_P`) completely determines the local-Clifford class.  Using our
exact normal-form reconstruction and direct tensor-sum stabilizer spaces:

* **Rule 90 lab `(0,0)`:** `g=6,e=(0,0,0),l=(0,0,0)`, i.e. six GHZ triples.
  The literal tensor cube of the `t=1` Rule-90 calibration state
  (`g=2,e=0` on 2 qubits per party) is the exact direct sum of three such
  6-qubit stabilizer spaces and has the same signature
  `(s,g,e,l)=((6,6,6),6,(0,0,0),(0,0,0))`.  Hence the lab Rule-90 N=9 state
  is local-Clifford equivalent to `(Rule90_{t=1})^{tensor 3}`; the connected
  cell dependency graph does **not** make it algebraically a nontrivial
  tensor product of the calibration tensor.
* **Rule-90 frame `(0,4)`:** `g=2,e=(1,1,1),l=(2,2,2)`.  Its normal form is
  `G^{tensor 2} otimes M_2-triangle otimes local |0>^2`.  The literal tensor
  product `Rule90_{t=1} otimes Rule102_{t=1} otimes local(|0>^2)` (each party
  has 2+2+2=6 qubits; `Rule102_{t=1}` is the rank-7 EPR triangle `M_2`) is an
  exact direct-sum stabilizer space with the same signature
  `(s=(4,4,4), g=2, e=(1,1,1), l=(2,2,2))`.  Thus both the optimized Rule-90 frame and its lab frame
  are products of bounded-size factors (local dimension 2 or 4 per party)
  under local Clifford transformations.
* **Rule 102 lab `(0,0)`:** `g=0,e=(3,3,3),l=0`: exact direct sum of three
  copies of the `t=1` Rule-102 `M_2` triangle, signature
  `(s=(6,6,6), g=0, e=(3,3,3), l=(0,0,0))`, matching
  `(Rule102_{t=1})^{tensor 3}`.
* **Rule 102 frames `(1,1),(1,4),(1,7)`:** `g=6,e=0`; same LC class as
  `(Rule90_{t=1})^{tensor 3}` and as the Rule-90 lab frame (both six GHZ
  triples).
* **Rule 102 frame `(0,3)`:** `g=2,e=(2,2,2),l=0`; exact direct sum of one
  Rule-90 `t=1` block and two Rule-102 `t=1` `M_2` triangles, signature
  `((6,6,6),2,(2,2,2),(0,0,0))`.
* All 36 frames fall into 10 count classes (7 for Rule 90, 3 for Rule 102);
  every class decomposes into bounded-size factors: GHZ triples, EPR pairs
  (or `M_2` triangles / single Bell pairs) and local `|0>` qubits.  The
  mixed Rule-90 reflection classes `e=(4,2,2),l=(0,0,2)`, `e=(2,4,2),l=(2,0,0)`,
  `e=(2,2,4),l=(0,2,0)` are `2 otimes M_2` plus two Bell pairs on the
  distinguished edge plus local `|0>` on the singleton party.

Consequently, **the N=9,t=3 witness is not algebraically irreducible beyond
graph connectivity if "algebraic factorization" allows the same local
invertible/Clifford equivalence used to define the resource comparison**.
In fact no pure tripartite stabilizer state is irreducible in that sense: BFG
normal form always writes it as a product of single-qubit GHZ/EPR/local
factors.  For the N=9 witness specifically, the lab Rule-90 tensor is
LC-equivalent to the third tensor power of the t=1 calibration tensor, and the
expensive Rule-102 lab tensor is three copies of the t=1 EPR triangle.  The
certified frame-optimized gap `1.193` bits is a finite-size frame/normal-form
effect (moving Rule 90 to frame `(0,4)` changes its normal-form type from
`6 GHZ` to `2 GHZ + M_2 + locals`, lowering its upper rank bound from 64 to
28 while every Rule-102 frame still has cut lower bound 64), not evidence of
algebraic nonfactorizability.

If the open target requires a witness with **no bounded-size algebraic
factorization under allowed local invertibles**, then N=9,t=3 fails that
stronger requirement; if it uses the BRIEF's narrower criterion of no repeated
bounded-size triples in the *original cell dependency graph*, it passes that
criterion.  Any further claim should state which factorization notion is
meant.

### 3.3 Smallest additional algebraic facts

* Both `F90` and `F102` at `N=9,t=3` are 9x9 circulant maps of GF(2)-rank 8
  with kernel `span{(1,...,1)}` and image the even-weight hyperplane; this
  coarse linear-map data is identical for the pair and does not factor either
  map into cell-coordinate blocks (consistent with connectedness).
* The distinction between the optimized frames is therefore genuinely a
  party/frame-dependent normal-form distinction at N=9, not a property of the
  input-output matrix rank or of the unlabeled dependency graph.

## 4. Limits and open questions

* Ordinary periodic Rule 90: `gamma(t)=nullity(I+(L^{-1}L^T)^3)` is proved and
  gives exact values for all `t`; no closed form in elementary arithmetic is
  proved for general odd `t`.  The families `t=2^k` and `t=2^k-1` have
  closed forms; `t=2^k+1` is verified for `k<=7` only.
* The N=9,t=3 cross-check confirms lane 10's frame table and gap numbers
  exactly, including the distinction that "cut rank 4" is log2 flattening
  rank; the matrix rank is 16.
* Algebraic nonfactorizability: N=9,t=3 passes only the original-cell-graph
  connectivity criterion.  It decomposes into bounded-size factors under
  local Clifford/invertible equivalence; any extensive-gap claim based on
  "no decomposition into repeated bounded-size triples" must retain the
  original-dependency-graph qualification and should not be read as
  algebraic entanglement irreducibility.
* No claim is made about four-party stabilizers, non-stabilizer (nonlinear)
  tensors, or actual tensor rank beyond the cited GF(2) counts and explicit
  rank-7 `M_2` certificate.
