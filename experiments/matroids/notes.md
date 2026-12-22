# Lane 2 notes: packed GF(2) elimination, matroids, stabilizers, linear families

All computations in this lane are exact: packed GF(2) elimination for binary
subspaces and integer/Fraction Gaussian elimination for complex/rational
flattening matrices.  No floating-point rank or SVD is used.  The only
non-exact line in the tests is the illustrative numerical statement that
`log2 3` is not an integer.

## 1. Conventions and objects kept separate

* **GF(2) linear algebra.**  Vectors are Python integers, bit `i` is coordinate
  `i`.  `gf2.rank`/`gf2.rref_basis`/`gf2.nullspace` are packed elimination over
  GF(2).  `gf2.kernel_on_coords` returns elements of a rowspace that vanish on a
  coordinate mask.
* **Binary support code.**  A linear graph tensor is indexed by a binary
  subspace `C <= GF(2)^n` of dimension `k`.  Its unnormalised state is
  `sum_{c in C} |c>` with complex amplitudes all equal to 1; its support code
  is binary.
* **Rank fields are not conflated.**
  * `lambda(U) = r_M(U) + r_M(E\U) - r_M(E)` is an integer matroid
    connectivity (for a linear code `r_M(S) = dim proj_S C =`
    GF(2)-rank of observation rows in `S`).
  * The complex/rational flattening rank of the 0/1 support matrix is
    `2^lambda(U)`; its log2 is `lambda(U)`.
  * The GF(2) rank of a linear CA map `F` is a different object (for example
    Rule 170 on 3 cells has map rank 3, while each party cut has flattening
    rank 4 and log2 rank 2).
  * For a linear subspace support, the 0/1 flattening matrix happens to have
    equal GF(2) and complex rank `2^lambda`, because its distinct rows are
    indicators of disjoint cosets.  This coincidence is not general: the 0/1
    matrix with rows `011, 101, 110` has GF(2) rank 2 and rational rank 3.
  * General entropy functions need not be integer matroid ranks.  For example
    a uniform three-outcome distribution has `H = log2 3`, not an integer.
* **Parties and qubits.**  For a graph tensor of a map `F : GF(2)^N -> GF(2)^N`
  we use coordinates `(x_0..x_{N-1}, y_0..y_{N-1})` and for `N = 3t` three
  contiguous blocks of `t` cells; party A holds input/output qubits of cells
  `0..t-1`, B holds `t..2t-1`, and C holds `2t..3t-1` (each party has `2t`
  qubits = local dimension `4^t`).
* **Pauli layout.**  On `n` qubits a Pauli is packed in `GF(2)^{2n}`: X
  coordinate of qubit `q` is bit `q`, Z coordinate is bit `n+q`; phases are
  ignored.  Symplectic form:
  `omega((x,z),(x',z')) = x.z' + z.x' (mod 2)`.

## 2. Flattening identity for binary linear codes

Let `C <= GF(2)^n` have dimension `k`, and partition the coordinates as
`U | V`.  Put `a = dim proj_U C`, `b = dim proj_V C`, and
`K_U^0 = C cap (U x {0})`, `K_V^0 = C cap ({0} x V)`.  Then
`dim K_U^0 = k - b` and `dim K_V^0 = k - a`.

The flattening matrix `M_{U|V}` has rows indexed by `proj_U C` and columns by
`proj_V C`, with entry 1 iff `(u,v) in C`.

* Two rows `u, u'` are equal iff `u + u' in proj_U K_U^0`; hence there are
  `2^{a-(k-b)} = 2^{a+b-k}` distinct rows.  Equivalently rows in one coset of
  `proj_U K_U^0` are identical, and the support of each row coset is exactly
  one coset of `K_V^0`.
* The distinct rows are indicators of disjoint nonempty cosets of `K_V^0`, so
  they are linearly independent over any field.  Therefore
  ```
  rank_C(M_{U|V}) = rank_Q(M_{U|V}) = rank_{GF(2)}(M_{U|V}) = 2^{a+b-k},
  log2 rank(M_{U|V}) = a + b - k = lambda_M(U).
  ```
  `lambda_M(U) = r_M(U) + r_M(E\U) - r_M(E)` is the connectivity function of
  the represented matroid on the coordinate ground set.
* **Coset grouping / flat spectrum.**  Ordering rows and columns by cosets of
  `K_U^0` and `K_V^0`, `M` is a permutation of blocks
  `J_{|K_U^0| x |K_V^0|}` (all-ones blocks) and zeros.  After grouping, the
  reduced matrix is `2^{k-lambda}` times a permutation matrix.  Since a single
  all-ones `m x n` block has one nonzero singular value `sqrt(mn)`, all
  nonzero singular values of the unnormalised `M` are equal to
  `2^{(k-lambda)/2}` with multiplicity `2^lambda`.  Normalising amplitudes by
  `2^{-k/2}` gives squared Schmidt coefficients `2^{-lambda}` each with
  multiplicity `2^lambda`: the spectrum is flat and the entropy is
  `lambda` bits.  `linear_codes.flat_spectrum_check` certifies this without
  floating point via `G^2 = 2^{k-lambda} G` and `tr(G) = 2^k` (where `G` is the
  integer Gram matrix of the 0/1 rows).
* **Graph tensors.**  For `y = F x` the support code is the graph code
  `C_F = {(x, F x)}` of dimension `N`.  Its observation matrix is `[I_N; F]`
  (stacked coefficient rows); the rank of a subset of those rows equals the
  projection dimension of `C_F` on the corresponding coordinates.  This is
  tested for all `512` linear maps on `N=3` and all `2^6` coordinate subsets.

Exhaustive small cases (`experiments/matroids/enumeration.py`):
all `16` subspaces of `GF(2)^3` and all `67` subspaces of `GF(2)^4`, every
nonempty proper coordinate cut:
`96` cuts for `n=3` and `938` cuts for `n=4`; in every case the exact
rational rank, GF(2) rank, and distinct-row count equal `2^lambda`, the flat
spectrum certificate passes, and the coset-reduced matrix is a permutation
matrix.  Connectivity is also verified symmetric, nonnegative, and
submodular on all `67` subspaces of `GF(2)^4`.

### Connectivity-function interpretation

For any `S subseteq E`, `lambda_M(S) = r_M(S) + r_M(E\S) - r_M(E)` is symmetric,
nonnegative and submodular (a standard matroid connectivity function).  In
information terms it is the mutual information between the two sides for a
uniform random variable on the linear source `C`; that coincidence is special
to uniform linear sources and does not make arbitrary Shannon entropy a
matroid rank.

## 3. Pure tripartite stabilizer normal form

Let `|psi>` be a pure stabilizer state on `n = n_A + n_B + n_C` qubits with
Lagrangian stabilizer space `L <= GF(2)^{2n}` of dimension `n` (phases
ignored).  For a party `P` define carefully:

* `L_hatP` = elements of `L` acting trivially on `P` (supported on the other
  two parties).  This is the subspace in the given formula for `g`.
* `L_P` = elements of `L` supported only on `P` (the local subgroup on `P`).

Then the log2 Schmidt rank across `P` is
`s_P = n_P - dim L_P`, and the dispositions are
`l_P = n_P - s_P >= 0` local `|0>` factors.

After checking the Bravyi-Fattal-Gottesman / Looi-Griffiths convention, the
pure tripartite normal form is:
* `g` GHZ triples (one qubit from each party),
* `e_AB, e_AC, e_BC` EPR pairs between the indicated parties,
* local factors on each party.

The single-party Schmidt ranks are
```
s_A = e_AB + e_AC + g,
s_B = e_AB + e_BC + g,
s_C = e_AC + e_BC + g,
```
hence
```
e_AB = (s_A + s_B - s_C - g) / 2,
e_AC = (s_A + s_C - s_B - g) / 2,
e_BC = (s_B + s_C - s_A - g) / 2,
```
and
```
g = dim L - dim(L_hatA + L_hatB + L_hatC).
```

Checking the convention on normal-form components:
* A GHZ triple has `dim L = 3`; each `L_hatP` is 1-dimensional, and their sum
  is 2-dimensional (three lines in a 2-dimensional Z-pair space).  Deficit:
  `3 - 2 = 1 = g`.
* An EPR pair between two parties has `dim L = 2`; it contributes dimension 2
  to the `L_hat` of the third party and nothing to the other two, so deficit 0.
* A local `|0>` on one party contributes dimension 1 to the two `L_hat`s of
  the other parties; its sum has dimension 1, so deficit 0.
This gives the stated `g` formula, and by local Clifford invariance it holds
for every pure tripartite stabilizer state.  The formula requires `L` to be a
pure-state Lagrangian; `tripartite_counts` validates Lagrangianity and checks
`g >= 0`, integrality and nonnegativity of all `e` and `l` counts.

**Validation evidence.**
* Exhaustive enumeration of all `135` Lagrangian subspaces of `GF(2)^6`
  (all pure 3-qubit stabilizer states, parties `(1,1,1)`) gives exactly `5`
  count classes: `(g,e_AB,e_AC,e_BC) = (1,0,0,0)` multiplicity 54; the three
  one-EPR classes multiplicity 18 each; and the all-local class multiplicity
  27.  For each class the canonical normal form reconstructs the class, exact
  support flattening ranks match `2^{s_P}`, and the full local Clifford group
  (order `6^3 = 216`) orbit of the canonical representative equals the class
  exactly; the orbits partition all 135 states.
* Exhaustive enumeration of all `2295` Lagrangian subspaces of `GF(2)^8` with
  parties `(2,1,1)` gives `6` count classes; all counts pass nonnegativity and
  integrality, and canonical reconstruction matches counts and exact support
  flattening ranks for every class.
* All `512` linear maps `F : GF(2)^3 -> GF(2)^3` give a pure 6-qubit graph
  stabilizer state whose counts pass validation; there are `16` count classes.
  In particular the same party Schmidt tuple `(s_A,s_B,s_C)=(2,2,2)` occurs
  both as `(g,e)=(2,(0,0,0))` (32 maps) and `(g,e)=(0,(1,1,1))` (112 maps).
* Random local Clifford invariance: local symplectic transformations on
  parties preserve `g,e,s,l` on all 135 n=3 states and a sample of n=4 states;
  local symplectic group sizes `Sp(2,2)=6` and `Sp(4,2)=720` are checked.
* Reconstruction of small states is exact: canonical normal-form supports have
  size `2^{g+e_AB+e_AC+e_BC}`, every canonical generator fixes each support
  word with phase +1, and exact rational flattening ranks equal `2^{s_P}`.

**Convention warning.**  `L_hatA` (acts trivially on A) must not be confused
with `L_A` (supported only on A).  For GHZ, `dim L_hatA = 1` and
`dim L_A = 0` (so `s_A=1`).  Phases of stabilizer generators are ignored; the
local Clifford group acts as the symplectic group on the binary Pauli space.
The three-party classification does not extend unchanged to four parties and
we make no four-party claim.

## 4. Can `g` be recovered from matroid data?

### 4.1 Full labeled matroid: yes

**Given:** the full labeled rank oracle of the column matroid of a generator
matrix of `L` on the `2n` Pauli coordinates `(x_i, z_i)`, with labels fixed
and parties known.

Over GF(2), a labeled binary matroid determines its represented rowspace
uniquely: any two GF(2) representations with the same linear dependencies are
related by invertible row operations and column scalings, and column scalings
are trivial over GF(2).  Row operations do not change the rowspace.  Hence the
oracle determines `L` and therefore `g`.
Constructively, `gf2.reconstruct_from_rank_oracle` chooses a matroid basis and
recovers each nonbasis column's fundamental circuit; this reconstructs a
representation whose rowspace is `L`.  Exhaustively verified on all `135`
n=3 and all `2295` n=4 Lagrangian spaces: reconstructed `L` equals the
original exactly and recovers `g`.

**Support-code variant.**  For the equal-superposition family on a code
`C <= GF(2)^n`, the full labeled matroid of `C` determines `C`, hence
`C^perp`, hence `L = X_C + Z_{C^perp}` and `g`.  Verified for all `16`
subspaces of `GF(2)^3` and all `67` subspaces of `GF(2)^4` (with parties
`(1,1,1)` and `(2,1,1)` respectively).  Caveat: for an arbitrary stabilizer
state the Z-basis support alone does not determine `L` (e.g. `|+>` and
`|+i>` have the same support but different Pauli spaces); the Pauli matroid
of `L` is the relevant labeled object.

### 4.2 Block ranks only: no

**Given only:** ranks of all party-block unions of the Pauli matroid,
`r(P_A), r(P_B), r(P_C), r(P_AB), r(P_BC), r(P_CA), r(E)`, and party sizes
`n_A,n_B,n_C` (equivalently the three party-entanglement entropies
`s_A,s_B,s_C` and local counts `l_P = n_P - s_P`).

These do **not** determine `g`.  Explicit counterexample on `n_A=n_B=n_C=2`
(6 qubits):
* `GHZ^2`: two GHZ triples, `g=2`, `e=(0,0,0)`, `s=(2,2,2)`, `l=(0,0,0)`.
* `Bell triangle`: one EPR pair on each of AB, AC, BC, `g=0`, `e=(1,1,1)`,
  `s=(2,2,2)`, `l=(0,0,0)`.

Both have the identical Pauli block profile
`A=4, B=4, C=4, AB=6, BC=6, CA=6, ABC=6`, and identical party cut flattening
ranks `4` and flat spectra, yet `g` is 2 versus 0.  The full labeled matroid
does distinguish them (for example the rank of all X coordinates is 2 versus
3).  In general block ranks determine only `s_P = r(P_P)-n_P` and
`l_P = n_P-s_P`; the equations leave one free parameter `g` (changing `g` by
+2 and every `e_ij` by -1 preserves all `s` and `l`).

### 4.3 Intersection formulas

Let `U=L_hatA`, `V=L_hatB`, `W=L_hatC`.  Their triple intersection is zero
(trivial on all three parties implies identity).  For a pure tripartite
stabilizer space, the normal-form computation gives
```
dim U + dim V + dim W - dim(U∩V) - dim(V∩W) - dim(W∩U) + dim(U∩V∩W) = dim L.
```
Thus naive dimension inclusion-exclusion over the three `L_hat`s returns
`dim L` identically and contains **no** information about `g` (verified on all
135 and 2295 states).  The actual `g` is the three-way defect
```
g = dim L - dim(U+V+W).
```
A cheap formula using one combined subspace intersection plus pairwise
intersections is
```
g = dim((U+V)∩W) - dim(U∩W) - dim(V∩W)
```
(and cyclically for any choice of singled-out subspace).  It is verified on
all 135 + 2295 enumerated pure tripartite stabilizer states.  Assumptions:
`L` is a pure tripartite Lagrangian stabilizer space (so triple intersection
is 0 and the inclusion-exclusion sum equals `dim L`), and `U,V,W` are given as
explicit subspaces; computing `dim(U+V+W)` itself is one GF(2) elimination.

## 5. Symbolic linear CA families

### 5.1 Periodic ring: shift polynomials and gcds

On `GF(2)[x]/(x^N+1)` a translation-invariant linear rule with one-step
polynomial `h` evolves by `h^t`.  A circulant multiplication map by `g` has
```
rank_GF(2)(g) = N - deg gcd(g, x^N + 1).
```
Up to monomial units:
* Rule 90: `h = x + x^{-1}`, so `h^t ~ (x^2+1)^t = (x+1)^{2t}`;
* Rule 102: `h = 1+x`, so `h^t ~ (x+1)^t`;
* Rule 170: `h = x`, a unit, so rank `N` for all `t`.

For `N = 3t`:
```
rank(90) = rank(102) = 3t - 2^{v2(t)},
rank(170) = 3t,
```
where `v2(t)` is the 2-adic valuation.  For `t=2^k` this is `2t` for 90/102,
matching the seed's scaled family; for ordinary times the output entropy
differs from `2t` (e.g. `t=3`: 8 vs 6; `t=5`: 14 vs 10).  Verified against
packed elimination for all rules, `N=2..10`, `t=1..4`, and all `N=3t`,
`t=1..16`.

**Power-of-two normal forms (proved by factorization into `t` identical
3-cell copies).**  For `t=2^k`, `N=3t`:
* Rule 90: party cuts log2 rank `s_A=s_B=s_C=2t`, flat spectra,
  `g=2t`, `e_AB=e_AC=e_BC=0`.
* Rule 102: `s=2t`, `g=0`, `e_AB=e_AC=e_BC=t`.
* Rule 170: `s=2t`, `g=0`, `e_AB=e_AC=e_BC=t` (indeed for all `t` by the
  cycle decomposition of `S^t`).

**Ordinary periodic times: a counterexample to extrapolating `g=2t`.**
Exact packed computation for all `t=1..16` shows all three party cuts still
have log2 rank `2t` (flat spectra) for Rules 90/102/170, but Rule 90's `g`
is not `2t` when `t` is not a power of two:

```
 t :  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16
g90:  2  4  6  8  6 12  2 16  6 12  6 24  6  4  6 32
e90:  0  0  0  0  2  0  6  0  6  4  8  0 10 12 12  0   (each pair)
```

First counterexamples: `t=5` has `g=6` (not 10) and `e=(2,2,2)`; `t=7` has
`g=2` and `e=(6,6,6)`.  Rule 102 has `g=0, e=t` for every tested `t<=16`
(proved for `t=2^k`, verified beyond); Rule 170 always `e=t`.  The exact
ordinary-time Rule 90 values are reproducible with packed elimination; no
closed-form proof of the Rule 90 `g` sequence is claimed here (open risk).
We do have `g = gamma(C)+gamma(C^\perp)` with `gamma(C) = dim C -
dim(sum_P {c in C: c|_P=0})` verified on this range.

### 5.2 Open interval (zero boundary)

On an open path of `N` cells, Rule 90 is multiplication by the path adjacency
matrix `A_N` over GF(2).  Its characteristic polynomial `p_N(x)` satisfies
`p_0=1, p_1=x, p_N = x p_{N-1} + p_{N-2}` and
```
v_x(p_N(x)) = 2^{v2(N+1)} - 1.
```
(Proof by `p_{2m+1}(x) = x p_m(x)^2` and induction on `v2(N+1)`.)  Since path
adjacency is cyclic/companion with a single nilpotent block at eigenvalue 0,
```
rank(A_N^t) = N - min(t, 2^{v2(N+1)}-1).
```
Rule 102 open is triangular with unit diagonal (`rank=N`); Rule 170 open is
the truncated shift (`rank=max(N-t,0)`).  All verified against packed powers
for `t=1..16`, `N=3t`, and the valuation formula for `N=1..30`.

Normal-form counts for open `N=3t` at time `t` (verified `t=1..16`):
* Rule 90: `s=(2t,2t,2t)`, `g=2t`, `e=(0,0,0)` for all tested `t`
  (unlike the periodic ordinary-time case; we have not proved the all-`t`
  formula symbolically, only verified the range).
* Rule 102 open: `s=(t,2t,t)`, `g=0`, `e_AB=t`, `e_AC=0`, `e_BC=t`,
  `l=(t,0,t)`.
* Rule 170 open: same counts as Rule 102 open; direct proof from
  `y_A=x_B, y_B=x_C, y_C=0` after `t` steps.

Note the open interval breaks the symmetric party-cut equality: the border
cuts have log2 rank `t` rather than `2t`.  This is a concrete boundary
counterexample to reading equal party cuts off the periodic torus.

## 6. Limits, counterexamples, open risks

* The flattening identity is special to linear subspaces; arbitrary nonlinear
  support tensors do not have a matroid connectivity formula, and complex and
  GF(2) support ranks can differ (`011,101,110` example).
* `g` is not determined by block ranks / single-party cut spectra; the
  GHZ^2 vs Bell-triangle pair at `n=(2,2,2)` has identical block profile and
  flat party-cut spectra but `g=2` vs `0`.
* Naive inclusion-exclusion on `L_hatA,L_hatB,L_hatC` is identically `dim L`;
  the three-way defect is exactly `g`.
* The periodic Rule 90 identity `g=2t` fails at ordinary times (`t=5,7`); the
  periodic Rule 102 formula `g=0,e=t` is proved for powers of two and only
  verified for tested ordinary times.
* The open Rule 90 normal-form count `g=2t` and the general ordinary-time
  periodic Rule 90 `g` sequence are empirically verified ranges, not complete
  proofs.
* No four-party classification is attempted; three-party normal-form counts
  do not automatically extend to four parties.
* Only static graph tensors / stabilizer spaces are considered here; no cost
  or protocol claim is made from these counts alone.

## 7. Reproduction and files

```
python3 seed.py
python3 -m pytest -q tests/test_matroids.py
python3 experiments/matroids/enumeration.py --out experiments/matroids/enumeration_summary.json
```

Files:
* `gf2.py` — packed GF(2) elimination, nullspace, subspace operations, matroid
  reconstruction from a labeled rank oracle.
* `linear_codes.py` — binary code flattenings, exact rational rank, flat
  spectrum certificate, coset grouping, graph codes and `[I;F]` observations.
* `stabilizer.py` — Pauli space conventions, tripartite counts, normal-form
  reconstruction, local Clifford symplectic actions and Lagrangian enumeration.
* `matroids.py` — Pauli/support-code matroid views, recovery, block profiles,
  inclusion-exclusion and intersection-formula checks.
* `ca_families.py` — GF(2) polynomial gcds, periodic/open linear CA matrices,
  symbolic rank formulas, graph-state counts.
* `enumeration.py`, `enumeration_summary.json` — exact small-case enumerators
  and compact machine-readable results.
* `claims.tsv` — lane-local claim ledger.
* `tests/test_matroids.py` — all lane tests.
