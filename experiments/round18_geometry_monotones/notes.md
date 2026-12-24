# Round-18 lane `geometry_monotones` — noncommutative slice algebras, polynomial identities, tensor-power structure and exact no-gos

Owner: `round18-geometry-monotones` · round 18 · claim prefix `R18GEOM-` ·
owned paths `experiments/round18_geometry_monotones/**` and
`tests/test_round18_geometry_monotones.py`.  No sibling-lane module is
imported; committed sibling lanes are read as text only.

Commands:

```bash
python3 -m experiments.round18_geometry_monotones.run_all
python3 -m pytest -q tests/test_round18_geometry_monotones.py
```

All central arithmetic is exact: Python `int` and `fractions.Fraction`.
There is **no floating point, no randomness, no wall clock, no third-party
numerical library and no sibling-lane import** in `core.py`, `sections.py`,
`run_all.py`, `data/results.json` or `manifest.json`.  Bounded exact
computations certify finite identities and orderings only; no bounded scan is
promoted to an unbounded or asymptotic theorem.

**Startup web-search verification.** `web_search` / `fetch_content` calls
were executed before any lane file was edited.  Recorded response ids:
`my0rvk5bmc3n88` (Amitsur–Levitzki minimal polynomial identity degree 2n),
`my0rvjxzqzw6ey` (char-0 trace-form criterion: `B(a,b)=Tr(L_ab)` nondegenerate
iff semisimple/separable), `my0rvx3t1zui18` (double centralizer `A''=A` for
unital semisimple subalgebras of `M_n`), `my0rw93kc8jsnf` (Atkinson–Lloyd
matrix-space left-right GL equivalence context), `my0rw79r139qd8`
(partial-transpose congruence under invertible local filters); `fetch_content`
id `my0rvpkk9mn9bd` (Encyclopedia of Mathematics, Amitsur–Levitzki).  Exact
versions/URLs and the used statements are listed in Section 1 and inside
`data/results.json: checks.sources_and_status`.

Status labels: **proved** (symbolic argument here plus exact certificates),
**independently reproduced** (named external statement with exact
provenance), **open / conjectural**, **refuted** (explicit counterexample).

---

## 0. Short verdict

The lane attacks campaign 3 (new tensor geometry: noncommutative operator
algebras of tensor slices, commutator/polynomial-identity constraints,
invariant theory under tensor powers, duality, candidate monotones on
`T_trivial/T_pauli/K4/OA/M2/Delta`).

**No new universal spectral point and no new local-GL invariant monotone is
constructed.**  The lane delivers an exact slice-geometry invariant package, a
tensor-power structure theorem and a sharp no-go package:

1. **Exact slice-algebra catalogue.**  For the primary slicing
   `row=0, col=1, fixed=(2,3)` (post-audit GF(4) correction): `A(T_trivial)=A(T_alt)=A(<4>_4)=C^4` (dim4, centre4, PI-degree1, degree1); `A(T_pauli)=A(K4)=A(OA_plus)=A(OA_minus)=Mat_4` (dim16, centre1, PI-degree4; degrees 2,2,1,1).  `A(MM2(0,1|2)) = Mat_4`,
   `A(MM2(0,2|1)) = M_2`, `A(<2>_3) = C^2`, `A(T_x)` nonsemisimple (dim 2,
   trace-form rank 1, nilpotent slice, `A''` dim 4).
2. **Bipartite blindness verified exactly.**  `T_trivial, T_pauli, T_alt`
   have identical Gram characteristic polynomials on all seven canonical
   bipartitions (profile `[4,4,16,4,16,4,4]`, all flat); `OA_plus, OA_minus`
   form a separate matched pair with profile `[4,16,16,4,16,4,4]`; the
   slice-algebra geometry still separates them.  `K4` has profile
   `[4,4,16,4,4,4,4]`, `<4>_4` has `[4,4,4,4,4,4,4]`.
3. **Exact polynomial-identity certificates.**  `s_2 = 0` and `s_4 = 0`
   completely on `A(T_trivial)` (generators span `A`); `A(MM2(0,2|1)) = M_2`
   satisfies `s_4 = 0` on all 256 generator tuples and `s_2 != 0` (complete
   Amitsur–Levitzki minimal-identity certificate); `A(T_pauli) = Mat_4` has
   `s_2 != 0` and `s_4 != 0` with the deterministic witness
   `s_4(E01,E12,E23,E30) = diag(1,-1,1,-1)` (84 tuples scanned, cap 4096),
   minimal identity `s_8` cited from Amitsur–Levitzki via PI-degree 4.
4. **Slice-closed tensor-power theorem.**  If the span of exact-length `m`
   slice products equals `A(T)` then `A(T^{x n}) = A(T)^{x n}` for all
   `n >= 1`.  Verified hypothesis degrees: `m* = 1,1,1,1,2,2,1` for
   `T_trivial, T_alt, OA_plus, <4>_4, T_pauli, K4, OA_minus` (all OA word
   spans `[16,16,16]`; post-GF4 correction).  All-`n` values:
   `dim A = 4^n` vs `16^n`, centre `4^n` vs `1`, PI-degree `1` vs `4^n`,
   commutator `0` vs `16^n - 1`.  Per-copy exponents: `log2 dim A = 2` vs `4`,
   `log2 PI = 0` vs `2`.
5. **Local-GL non-invariance (exact).**  `dim A` and the partial-transpose
   rank of the `(01)|(23)` Gram matrix change under explicit invertible local
   maps (`det = -13, 1, -1`): `dim A(<4>_4) = 4` at the identity and `16`
   under `U2` on all four legs; PT rank of `T_trivial` is `4` and `16` under
   `U2`.  The orbit-supremum of `dim A` is `16 = dim Mat_4` for both `T_pauli`
   and `<4>_4`, so the supremum separates nothing.
6. **Conditional type-functional no-go.**  Universal spectral points are
   invariant under invertible local maps (mutual-restriction argument).
   Hence any spectral point factoring through the isomorphism type of the
   primary slice algebra satisfies `phi = 4` on all seven catalogue tensors
   (`C^4` collides with `<4>_4`, `Mat_4` collides with `U2 . <4>_4`) and
   separates no pair.  This is a conditional no-go, not an impossibility
   theorem; it is consistent with every known value (`4` lies in all
   intervals).
7. **Candidate monotone axiom audit (exact witnesses).**  `dim A` passes
   normalization and additivity, fails multiplicativity (`A0=|010>`,
   `B0=|010>+|100>`: `1 != 1*2`) and restriction monotonicity (exact map
   `(I, shear, I)`: `3 -> 4`).  `centre_dim` passes normalization/additivity
   and fails multiplicativity (`1 != 1*2`) and monotonicity (bounded tiny scan
   witness).  `PI-degree` fails normalization (`1` on all units) and
   additivity (`2 != 4` for `MM2 (+) MM2`).  `commutator_dim` fails
   normalization, multiplicativity (`30 != 3*0`) and monotonicity (`1 -> 3`).
   `nu = sqrt(dim A * dim L)` fails additivity (exact `100 > 96`).  Only the
   cut-rank/gauge value `dim L = r_{row,col}` passes all four axioms.
   `pt_rank` fails monotonicity via GL non-invariance; stabilizer dim/derived
   dim are genuine local-GL invariants but not normalized.
8. **Separation table and no-go ledger N1–N6**, with the computed GL
   invariants (cut ranks, stabilizer dimension `9/9/9/15/9/6/12`, stabilizer
   derived dimension `0/3/0/12/0/0/0`) separating `T_pauli` from
   `T_trivial/T_alt/OA_plus/OA_minus`, `K4` from `OA_plus/OA_minus/<4>_4`,
   and `<4>_4` from `OA_plus/OA_minus`; the pairs `(T_trivial, T_alt)` and
   `(OA_plus, OA_minus)` remain blind for all computed GL invariants
   (committed data covers them; the earlier five-tensor/OA_plus C^4 claims are
   preserved as refuted historical data).
9. **Honest open ledger (OPEN-1..6)** and negative findings preserved.

---

## 1. Sources with exact versions, URLs and used statements

| id | source | used statements |
|---|---|---|
| AL50 | S. A. Amitsur, J. Levitzki, *Minimal identities for algebras*, Proc. Amer. Math. Soc. **1** (1950) 449–463; <https://encyclopediaofmath.org/wiki/Amitsur-Levitzki_theorem> | standard polynomial `s_n = sum_sigma sgn(sigma) x_{sigma(1)}...x_{sigma(n)}`; `M_n` satisfies `s_{2n}` and no polynomial of lower degree; `s_2` is the commutativity identity; `s_n` is multilinear |
| DK94 | Yu. A. Drozd, V. V. Kirichenko, *Finite Dimensional Algebras*, Springer 1994; trace-form criterion as quoted in M. R. Patimo, NCAS21 notes p. 20 (<https://home.mathematik.uni-freiburg.de/patimo/NCAS21/MRT.pdf>) | finite-dimensional associative algebra over a field of char 0 is semisimple/separable iff `B(a,b) = Tr(L_{ab})` is nondegenerate |
| DC | R. Goodman, *Representations and Invariants of the Classical Groups*, Ch. 3 p. 27 (<https://sites.math.rutgers.edu/~goodman/pub/repinvar_ch3.pdf>) | double centralizer: unital semisimple `A <= M_n(C)` satisfies `A'' = A`; unitality is needed |
| AL81 | W. D. Atkinson, S. Lloyd, *Primitive spaces of matrices of bounded rank*, J. Austral. Math. Soc. (A) **30** (1981) 473–482 (<https://www.cs.otago.ac.nz/staffpriv/mike/Papers/Matrices/PrimitiveSpaces-1.pdf>) | matrix spaces up to left-right `GL_m x GL_n` equivalence `P S Q^{-1}`; context only |
| PTI | partial-transpose congruence identity for invertible local filters (arXiv:1504.02991 p. 2) | `(rho')^{T_B} = (A (x) B^*) rho^{T_B} (A^dag (x) B^T)/p`; context: this lane shows exactly that the Gram-matrix PT rank still changes under general invertible local maps |
| CVZ18 | M. Christandl, P. Vrana, J. Zuiddam, arXiv:1709.07851v3; JAMS **36**(1) (2023) 31–79, DOI 10.1090/jams/996 | Section 1.1 spectral-point axioms (restriction monotone, multiplicative, additive, `phi(<r>_k)=r`); Example 1.4 gauge points |
| BCFLN26 | N. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer, arXiv:2604.18283v2 | Theorem 3.14 / Claim D.3: lower quantum functionals beyond the singleton regime are not spectral; non-laminar (crossing) upper constructions depend on the isotypic ordering (context only) |
| VZ26 | P. Vrana, J. Zuiddam, arXiv:2611.34664v1 | interval theorem `[Q~(T), R~(T)]` (context only) |
| R17 | committed Round-17 lanes read as text: R17PAULI (rank/border rank 16, `R~ = 16`, `T_alt` LU-equivalent to `T_trivial`, `T_pauli` distinct), R17SPEC3 (rank-only classification Theorem 2, profiles/unitary), R17ISOSECTRAL (degree-4 LU invariant 256 vs 208), R17K4 (`Q(T_trivial)=2`) | data cited as committed context; never imported |

No priority over any of these sources is claimed.

---

## 2. Definitions, fields, hypotheses, caps

- **Tensor**: `k`-party integer tensor `T` with local dimensions `dims` and
  support `supp` (nonzero integer amplitudes); global scaling is irrelevant.
- **Slicing scheme** `(row, col, fixed)`: a partition of the legs; leg `row`
  indexes matrix rows, leg `col` matrix columns, and the legs in `fixed`
  label the slices.  The slice matrix attached to `f in prod_{i in fixed}
  [d_i]` has entries `M_f[i0][i1] = T[idx]`.  Primary scheme for 4-party
  tensors: `(0, 1, (2,3))`; for 3-party tensors: `(0, 1, (2,))` unless stated.
- **Slice span** `L(T) = span_Q{M_f}` and **slice algebra** `A(T) = span_Q`
  of all finite products of slice matrices (non-unital; no identity is
  adjoined).  `dim L(T)` equals the flattening rank across the bipartition
  `{row, col} | fixed`.
- **Invariants**: `dim A`; `dim Z(A)`; `dim [A,A] = dim A - dim Z(A)` for
  semisimple `A`; `trace_form_rank = rank(B)` with
  `B(a,b) = Tr(L_{ab})` on `A` (semisimple iff `rank = dim A`, char 0);
  Wedderburn **block degrees** `n_i` from `dim A = sum n_i^2` and
  `dim Z = #blocks` (unique when solvable); **PI-degree** `max n_i`;
  **commutant** `A'` and **double commutant** `A''`; **generation degree**
  `m*`: least `m` with `dim span{products of exactly m slices} = dim A`;
  exact-length word-span dims for `m = 1,2,3`; **cut profile** (rank, flatness
  `r G^2 = tr(G) G`, Gram characteristic polynomial over `Q`); **PT rank**
  (rank of the partial transpose in leg 0 of the `(01)|(23)` Gram matrix);
  **stabilizer Lie algebra** `{(A_0,...,A_3) : sum_i A_i . T = 0}` and its
  derived dimension.
- **Fields**: `Q` for all exact certificates (`int`, `Fraction`); `C` for
  functional/spectral statements.
- **Caps** (`results.json.parameters.caps`): 7 four-party and 5 three-party
  catalogue tensors; 3 slicing schemes for all seven and 12 ordered
  `(row, col)` schemes for `T_trivial`, `T_pauli`; word-span length cap 3;
  generation-degree cap 4; `s_4` identity scan 256 tuples; `s_4` M_4 witness
  tuple cap 4096 (84 used); centre-monotonicity scan 6 tensors × 4 maps × 2
  legs = 96 restrictions (20 violations).  Bounded scans certify finite facts
  only.

---

## 3. Theorem 1 — exact slice-algebra catalogue (n = 1)

All values exact (`data/results.json: checks.slice_algebra_catalog`).

| tensor | scheme | `dim L` | `dim A` | `dim Z` | `[A,A]` | trace-form | blocks | PI | `m*` | `A'` | `A''` |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `T_trivial` | `0,1\|2,3` | 4 | 4 | 4 | 0 | 4 | `[1,1,1,1]` | 1 | 1 | 4 | 4 |
| `T_pauli` | `0,1\|2,3` | 4 | 16 | 1 | 15 | 16 | `[4]` | 4 | 2 | 1 | 16 |
| `T_alt` | `0,1\|2,3` | 4 | 4 | 4 | 0 | 4 | `[1,1,1,1]` | 1 | 1 | 4 | 4 |
| `K4` | `0,1\|2,3` | 4 | 16 | 1 | 15 | 16 | `[4]` | 4 | 2 | 1 | 16 |
| `OA_plus` | `0,1\|2,3` | 16 | 16 | 1 | 15 | 16 | `[4]` | 4 | 1 | 1 | 16 |
| `OA_minus` | `0,1\|2,3` | 16 | 16 | 1 | 15 | 16 | `[4]` | 4 | 1 | 1 | 16 |
| `<4>_4` | `0,1\|2,3` | 4 | 4 | 4 | 0 | 4 | `[1,1,1,1]` | 1 | 1 | 4 | 4 |
| `MM2(0,1\|2)` | 3-party | 4 | 16 | 1 | 15 | 16 | `[4]` | 4 | 2 | 1 | 16 |
| `MM2(0,2\|1)` | 3-party | 4 | 4 | 1 | 3 | 4 | `[2]` | 2 | 1 | 4 | 4 |
| `<4>_3` | `0,1\|2` | 4 | 4 | 4 | 0 | 4 | `[1,1,1,1]` | 1 | 1 | 4 | 4 |
| `<2>_3` | `0,1\|2` | 2 | 2 | 2 | 0 | 2 | `[1,1]` | 1 | 1 | 2 | 2 |
| `T_x` | `0,1\|2` | 2 | 2 | 0 | 1 | 1 | – | – | 1 | 1 | 4 |

Exact-length word spans: `[4,4,4]` for the `C^4` tensors; `[4,16,16]` for
`T_pauli`, `K4`, and `MM2(0,1|2)`; `[16,16,16]` for `OA_plus` and
`OA_minus`; and `[4,4,4]` for `MM2(0,2|1)`.

**Unit normalization.**  `<r>_4` in local dimension 4: `dim L = dim A =
dim Z = r` for `r = 1,2,3,4`, PI-degree `1`.

**Slicing dependence (labelled!)**.  All 12 ordered `(row, col)` schemes:
`T_trivial`: `dim A = 4` at `(0,1),(1,0),(2,3),(3,2)` and `16` at the other
eight; `T_pauli`: `16` at ten schemes and `4` at `(2,3),(3,2)`.  Three-scheme
table for all seven tensors: `T_trivial` `(0,1|2,3)=4`, `(0,2|1,3)=16`,
`(2,3|0,1)=4`; `T_pauli` `16, 16, 4`; `K4` `16, 16, 16`; `OA_plus` `16, 16,
16`; `OA_minus` `16, 16, 16`; `T_alt` `4, 16, 4`; `<4>_4` `4, 4, 4`.  The
separation of the Pauli pair therefore requires the "input-pair" slicing
`(0,1|2,3)` (slices indexed by the correlated output legs); slicing
`(2,3|0,1)` is blind (both `C^4`).

**Proof remarks.**  `dim A`/centre/commutator/commutant are exact rational
nullspace dimensions; semisimplicity is decided by the char-0 trace-form rank
criterion; block degrees are the unique solution of `sum n_i^2 = dim A`,
`#blocks = dim Z`; `T_trivial` slices are the four commuting
Klein-group permutation matrices (a closed commutative algebra `C^4`);
`T_pauli` slices are four `4 x 4` matrices whose length-2 products span
`Mat_4` (dim 16); `OA_plus` and `OA_minus` already have length-1 slice
span 16 (`dim L = dim A = 16`, `m* = 1`);
`MM2(0,2|1)` slices span `M_2`.

---

## 4. Theorem 2 — complete bipartite blindness (exact)

`data/results.json: checks.bipartite_blindness`.  Canonical masks
`(1,3,5,7,9,11,13)`; crossing cuts are masks 5 and 9; singleton cuts are
masks 1, 7, 11, 13.

- `T_trivial, T_pauli, T_alt`: identical Gram characteristic polynomials on
  all seven masks, profile `[4,4,16,4,16,4,4]`, all cuts flat, identical
  traces (`16`). `OA_plus, OA_minus`: separate matched pair with profile
  `[4,16,16,4,16,4,4]`, all cuts flat, identical traces (`16`).
- `K4`: profile `[4,4,16,4,4,4,4]` (all flat); characteristic-polynomial
  vector distinct from every other catalogue tensor.
- `<4>_4`: profile `[4,4,4,4,4,4,4]`, traces `4`.
- PT rank of the `(01)|(23)` Gram matrix in leg 0: `4` for `T_trivial`,
  `T_alt`, `<4>_4`; `16` for `T_pauli`, `K4`, `OA_plus`, `OA_minus`.
  (`T_trivial` PT charpoly `lambda^12 (lambda-4)^4` reproduces the committed
  R17PAULI value; `OA_plus`/`OA_minus` PT rank 16 is the post-GF4 corrected
  value (the earlier rank-10 claim is preserved as refuted historical data).)

Thus `T_trivial,T_pauli,T_alt` are indistinguishable by complete labelled spectra
and `OA_plus,OA_minus` form a separate matched pair; slice-algebra invariants
separate the T-group from the OA pair and K4, while OA_plus/OA_minus are both
Mat_4 degree1 (not separated by these invariants).

---

## 5. Theorem 3 — commutator and polynomial-identity certificates

`data/results.json: checks.polynomial_identities`.

1. `T_trivial`: slices span `A = C^4` (`dim L = dim A = 4`), hence checking
   the multilinear standard polynomial on generator tuples is a complete
   proof: `s_2` vanishes on all `16` ordered pairs (commutativity) and `s_4`
   on all `256` ordered 4-tuples.
2. `MM2(0,2|1)`: `A = M_2` (dim 4, centre 1, semisimple, block `[2]`) and the
   slices span `A`; `s_2` is not an identity (exact nonzero witness) while
   `s_4` vanishes on all `256` generator tuples.  This is a complete exact
   Amitsur–Levitzki certificate of the minimal identity `s_{2n}` at `n = 2`.
3. `T_pauli`: `A = Mat_4 = M_4` (dim `16 = 4^2`, centre 1, blocks `[4]`).
   `s_2` is not an identity (nonzero commutator).  `s_4` is **not** an
   identity on `M_4`; the deterministic lexicographic search over tuples of
   the eight matrix units `{E01,E12,E23,E30,E02,E13,E20,E31}` (cap 4096
   tuples) finds at tuple 84:
   `s_4(E01,E12,E23,E30) = diag(1,-1,1,-1) != 0`.  Every witness unit reduces
   to zero in the exact span of `A` (trivially: `A = Mat_4`), so the witness
   lies in `A(T_pauli)`.  Minimal identity degree of `M_4` is `8`
   (Amitsur–Levitzki), matching PI-degree 4.
4. `T_x = |000> + |011>`: `dim A = 2`, trace-form rank `1 < 2` (degenerate
   trace form, hence **nonsemisimple**), contains the nonzero nilpotent slice
   `E_01` with `E_01^2 = 0`, commutant dimension 1, double commutant dimension
   4 (strictly containing `A`).
5. Double commutant instances: for semisimple `A` containing the identity,
   `A'' = A` exactly (`T_trivial 4`, `T_pauli 16`, `<4>_4 4`, `MM2(0,2|1) 4`,
   `MM2 (+) MM2 8`); for `<2>_4` (semisimple but `I` not in `A`, identity of
   `A` is the projector `E_00 + E_11`) one has `A'' = A + C(I - P_A)` with
   dimension `3 = 2 + 1`.  This matches the "unitality matters" caveat of the
   double-centralizer theorem.

---

## 6. Theorem 4 — slice-closed tensor-power structure

`data/results.json: checks.tensor_power_theorem`.

**Theorem.**  Let `L = L(T) = span_Q{M_f}` and suppose there is `m >= 1` with
`L^m := span{products of exactly m slices} = A(T)`.  Then for every `n >= 1`
```
A(T^{x n}) = A(T)^{x n}.
```
*Proof.*  Slices of `T^{x n}` are the Kronecker products
`M_{f_1} (x) ... (x) M_{f_n}`.  Products of exactly `m` such slices are
`(word of length m in copy 1) (x) ... (x) (word of length m in copy n)`,
whose span is `(L^m)^{x n} = A^{x n}`.  Hence `A^{x n} <= A(T^{x n})`; the
reverse inclusion holds because the Kronecker product of `n` slices lies in
`L^{x n} <= A^{x n}` and `A^{x n}` is an algebra. ∎

**Exact hypothesis certificates.**  Exact-length word spans (lengths 1..3):
`T_trivial [4,4,4]` (`m*=1`), `T_alt [4,4,4]` (`1`), `OA_plus [16,16,16]`
(`1`), `<4>_4 [4,4,4]` (`1`), `T_pauli [4,16,16]` (`2`), `K4 [4,16,16]`
(`2`), `OA_minus [16,16,16]` (`1`).

**Direct `n = 2` exact checks (cheap cases).**  `T_trivial^{x 2}`: dims
`(16,16,16,16)`, 256 support terms, `dim A = 16 = 4^2`, centre 16,
commutator 0, semisimple, PI-degree 1.  `T_alt^{x 2}`: `dim A = 16`, centre
16.  `<4>_4 (x) <4>_4` equals `<16>_4` on the support (the Kronecker index
set `{4i + j}` is all of `{0..15}`).  `T_pauli^{x 2}`: slice-span dimension
`16 = 4^2` (exact rank), and `dim A = 16^2 = 256` follows from the theorem
with `m* = 2`; the 256-dimensional closure is **not** computed directly.

**All-`n` invariants** (semisimple class): `dim A(T^{x n}) = (dim A)^n`,
`dim Z = Z^n`, `PI-degree = PI^n`, `dim [A,A] = dim^n - Z^n`,
`A(T^{x n}) = (+) over tuples M_{prod n_i}`.

| tensor | `dim A` per copy | `log2 dim A` per copy | `log2 Z` per copy | `log2 PI` per copy |
|---|---|---|---|---|
| `T_trivial, T_alt, <4>_4` | `4^n` | 2 | 2 | 0 |
| `T_pauli, K4, OA_plus, OA_minus` | `16^n` | 4 | 0 | 2 |

So the *additive* `log dim A` capacity and the *max-type* `log PI-degree`
capacity both separate the Pauli pair along tensor powers (rates 2 vs 4 and
0 vs 2), while `dim L` (cut rank) is blind (`4^n` for both).

---

## 7. Theorem 5 — local-GL non-invariance and conditional type no-go

`data/results.json: checks.gl_failure_and_type_nogo`.

Invertible local maps used (exact determinants): `U1` (`det = -13`), `U2`
(lower triangular, `det = 1`), `U3` (`det = -1`).

| tensor | action | `dim A` | `dim Z` | blocks | `dim L` | PT rank |
|---|---|---|---|---|---|---|
| `T_trivial` | id | 4 | 4 | `[1,1,1,1]` | 4 | 4 |
| `T_trivial` | `U2` all four legs | 16 | 1 | `[4]` | 4 | 16 |
| `T_trivial` | `U3` legs 0,1 | 16 | 1 | `[4]` | 4 | 4 |
| `<4>_4` | id | 4 | 4 | `[1,1,1,1]` | 4 | 4 |
| `<4>_4` | `U2` all four legs | 16 | 1 | `[4]` | 4 | 10 |
| `T_pauli` | id | 16 | 1 | `[4]` | 4 | 16 |
| `OA_plus` | id | 16 | 1 | `[4]` | 16 | 16 |
| `OA_plus` | `U1` legs 0,2 | 16 | 1 | `[4]` | 16 | 16 |

Consequences (exact):

1. `dim A`, `dim Z`, `dim L`-independent slice-algebra data and the PT rank
   are **not** invariant under invertible local maps.  (Note the PT
   congruence identity of arXiv:1504.02991 applies to one-sided filters; for
   the Gram matrix the complement-side factor becomes
   `C = A_{23}^T A_{23}`, and the PT rank of `M C M^T` need not equal that of
   `M M^T` — verified exactly above.)
2. The orbit-supremum of `dim A` is `16 = dim Mat_4` for `<4>_4` (via `U2`)
   and for `T_pauli` (already at the identity); it separates nothing.
3. Slice-algebra isomorphism types of the catalogue (post-GF4 correction):
   `C^4` type `{T_trivial, T_alt, <4>_4}`; `Mat_4` type
   `{T_pauli, K4, OA_plus, OA_minus}`; and `A(U2 . <4>_4) = Mat_4` too.
4. **Conditional no-go.**  Universal spectral points are invariant under
   invertible local maps: if `S = (A_0 (x) ... (x) A_k) T` with invertible
   `A_i` then `S <= T` and `T <= S`, so monotonicity gives `phi(S) = phi(T)`.
   Hence any spectral point `phi` factoring through the isomorphism type of
   the primary slice algebra obeys `phi(T_trivial) = phi(<4>_4) = 4` (both
   `C^4`) and `phi(T_pauli) = phi(U2 . <4>_4) = 4` (both `Mat_4`), i.e.
   `phi = 4` on all seven catalogue tensors.  It cannot separate any pair.
   This is *conditional*: it is not an impossibility theorem against
   type-functionals taking other values, and it is consistent with the
   interval/quantum values (`4` lies in all of them, and `R~(T_trivial) = 16`
   is attained by some spectral point that therefore does not factor through
   the slice type).

---

## 8. Theorem 6 — candidate monotone axiom audit

`data/results.json: checks.candidate_monotone_axioms`.

**Exact witnesses.**

- *Multiplicativity of `dim A` and `dim Z` fails.*  `A0 = |010>`: `A(A0) =
  span{E_01}`, dim 1, centre 1, `dim L = 1`; `B0 = |010> + |100>`:
  `A(B0) = span{sigma_x, I} = C^2`, dim 2, centre 2, `dim L = 1` (both
  supported on one slice index).  `A0 (x) B0` has dims `(4,4,4)`, support
  `{(0,3,0),(1,2,0)}`, `dim A = 1` and centre 1.  Hence
  `dim A(A0 x B0) = 1 != 2 = 1*2` and `dim Z(A0 x B0) = 1 != 2 = 1*2`, while
  `dim L` *is* multiplicative here (`1 = 1*1`).
- *Restriction monotonicity of `dim A` and `dim [A,A]` fails.*
  `T = |001> + |010> + |011> + |100>` (`dim A = 3`, centre 1, commutator 1,
  `dim L = 2`) maps under the exact local map `(I, [[1,1],[0,1]], I)` to
  `S = |000> + 2|001> + |010> + |011> + |100>` (`dim A = 4`, commutator 3,
  `dim L = 2`).  The restriction is reproduced exactly; `dim L` is monotone
  here (`2 <= 2`) while `dim A` and `dim [A,A]` strictly increase.
- *Additivity certificates.*  `A(T (+) S) = A(T) (+) A(S)` blockwise, so
  `dim A`, `dim Z`, `dim [A,A]` are additive: `<2>_4 (+) <3>_4` is a unit
  tensor with 5 diagonal terms and `dim A = 2, 3, 5`; `MM2 (+) MM2` has
  `dim A = 8 = 4 + 4`, centre `2 = 1 + 1`, commutator `6 = 3 + 3`.
- *PI-degree additivity fails.*  `PI(MM2(0,2|1)) = 2`,
  `PI(MM2 (+) MM2) = 2 != 4 = 2 + 2` (blocks `[2,2]`).
- *`commutator_dim` multiplicativity fails.*  `MM2(0,2|1)` (commutator 3) `(x)`
  `<2>_3` (commutator 0) has `dim A = 32` and commutator `30 != 0 = 3*0`.
- *`nu = sqrt(dim A * dim L)` additivity fails.*  `T` above: `dim A = 3`,
  `dim L = 2`, `nu = sqrt(6)`; `<2>_3`: `dim A = 2`, `dim L = 2`, `nu = 2`;
  `T (+) <2>_3`: `dim A = 5`, `dim L = 4`, `nu = sqrt(20)`.  Exact integer
  certificate `100 > 96` gives `sqrt(20) > sqrt(6) + 2`.
- *Centre monotonicity fails (bounded scan).*  6 tensors with 2 support terms
  in dims `(2,2,2)`, 4 local maps on legs 1 and 2, `96` restrictions tested,
  `20` strict increases; recorded witness: `T = |001> + |010>` (centre 0) maps
  under the singular filter `[[1,0],[0,0]]` on leg 2 to `R = |010>` (centre
  1).  Bounded scan: certifies the witness only, never a monotonicity
  conclusion.
- *Normalization failures.*  `pi_degree(<r>_4) = 1` for every `r`;
  `dim[A,A](<r>_4) = 0`; `dim A(<r>_4)' = 10, 6, 4, 4` for `r = 1,2,3,4`;
  stabilizer dims `12` for `<4>_4`.

**Verdicts.**  No candidate satisfies all four universal-spectral-point
axioms.  `dim_span = dim L = r_{row,col}` (cut rank) is the unique spectral
point in the table (CVZ Example 1.4 gauge point) and is blind on the three
isospectral tensors `{T_trivial,T_pauli,T_alt}` and the separate matched pair
`{OA_plus,OA_minus}`.  `pt_rank` fails monotonicity because it is not
GL-invariant.  Stabilizer dim and derived dim are genuine local-GL invariants
(monotonicity-consistent) but not normalized.

---

## 9. Separation table and no-go ledger

`data/results.json: checks.separation_and_nogo_ledger`; pairwise table over
all 21 pairs of the seven 4-party catalogue tensors.

Local-GL invariants computed: cut ranks; stabilizer dimension
(`T_trivial 9, T_pauli 9, T_alt 9, K4 15, OA_plus 3, OA_minus 3, <4>_4 12`);
stabilizer derived dimension (`0, 3, 0, 12, 0, 0, 0`).  LU-invariant (not
GL-invariant): PT rank (`4, 16, 4, 16, 16, 16, 4`).

- Pairs separated by the slice algebra: 16 pairs including `(T_trivial,T_pauli)`,
  `(T_pauli,OA_minus)` (degree 2 vs1), `(K4,everything)`; `OA_plus/OA_minus`
  are both Mat_4 degree1 and not separated.
- Pairs separated by computed local-GL invariants: include `(T_trivial,T_pauli)`
  (derived 0 vs3), `(T_trivial,K4)` (cut ranks),
  `(T_trivial, <4>_4)` (cut ranks).
- Pairs blind for the computed invariants: `(T_trivial, T_alt)` (committed
  R17PAULI: `T_alt` is LU-equivalent to `T_trivial`), `(T_trivial, OA_plus)`
  and `(T_alt, OA_plus)` (committed degree-4 LU invariant 256 vs 208 covers
  `OA_plus` vs `OA_minus`; `T_trivial` vs `OA_plus` is left to committed
  data / open).
- **Full-rank restriction lemma.**  All seven tensors have singleton cut
  ranks `4` equal to the local dimension, so any restriction `S <= T` between
  two of them is a local-GL equivalence: `rank_i(S) <= rank(A_i) <= 4` and
  `rank_i(S) = 4` force every `A_i` invertible.

**No-go ledger.**

- **N1.**  Slice-algebra observables are not local-GL invariant (exact
  certificates), so no function of them is a universal spectral point.
- **N2.**  Conditional type-functional no-go (Section 7): any spectral point
  factoring through the primary slice-algebra isomorphism type equals `4` on
  all seven catalogue tensors.
- **N3.**  The three isospectral tensors `{T_trivial,T_pauli,T_alt}` share
  profile `[4,4,16,4,16,4,4]`; `{OA_plus,OA_minus}` form a separate matched
  pair with profile `[4,16,16,4,16,4,4]`; every rank-only spectral point is a
  gauge point (committed R17SPEC3 Theorem 2), hence blind on them; all
  quantum-flat values equal `4`.
- **N4.**  Non-laminar/crossing upper quantum functionals are not spectral
  (BCFLN Theorem 3.14, Claim D.3 order dependence); no lane claim uses a
  crossing distribution.
- **N5.**  Every candidate fails at least one axiom (Section 8): no new
  spectral point, no new monotone.
- **N6.**  Separation achieved is exactly the table above; no unconditional
  spectral separator on any balanced matched-`B` pair is obtained.

---

## 10. Honest open ledger

1. **OPEN-1** Existence of a universal spectral point separating any two of
   `T_trivial, T_pauli, T_alt`, or of `OA_plus, OA_minus` (all known values
   equal `4`).
2. **OPEN-2** Orbit-minimum of `dim A` over invertible local maps for
   `T_trivial` vs `T_pauli` (supremum is `16` for both; minimum not
   determined).
3. **OPEN-3** A GL-invariant refinement of slice-algebra geometry (e.g. an
   orbit-closure invariant) separating the isospectral group.
4. **OPEN-4** Exact `Q~` endpoints in `[2^{2H_2(1/3)}, 4]` (committed open; no
   new information here).
5. **OPEN-5** Extension of the tensor-power theorem beyond `L^m = A` (tensors
   with non-saturated, non-unital slice spans such as `T_x`, `A0` fail
   multiplicativity of `dim A`).
6. **OPEN-6** Existence of *any* monotone built from the slice algebra on the
   full restriction preorder.

---

## 11. Negative findings and scope

- No new universal spectral point; no new local-GL invariant monotone.
- The slice algebra and the Gram partial-transpose rank separate canonical
  representatives invisible to *all* bipartite spectral data, but both fail
  local-GL invariance by explicit exact counterexamples.
- `dim A` fails multiplicativity and restriction monotonicity by exact
  witnesses; `centre_dim`, `PI-degree`, `commutator_dim`, `nu` and `pt_rank`
  fail as tabulated.
- The PT rank of the `(01)|(23)` Gram matrix is not a local-GL invariant
  (only an LU invariant), contrary to a naive reading of the LU congruence
  identity; the congruence acts on a different matrix `M C M^T`.
- `T_pauli^{x 2}` (256-dimensional algebra) was not closed directly; the
  all-`n` value relies on the proved slice-closed theorem plus exact `n = 1`
  word-span rank 16 and exact `n = 2` slice-span rank 16.
- Partial exception: `T_pauli` is not separated from `K4` by the slice
  algebra (`Mat_4`, deg 2) but is separated by their cut profiles
  (`[4,4,16,4,16,4,4]` vs `[4,4,16,4,4,4,4]`); `OA_plus` vs `T_trivial` is
  blind for all computed invariants.
- All bounded scans (centre monotonicity 96 restrictions, `s_4` witness cap
  4096 tuples, `s_4` identity scans 256 tuples, word-span cap 3,
  generation-degree cap 4) certify finite facts only.

---

## 12. Reproducibility

- 9 checks in `sections.CHECKS`: `sources_and_status`,
  `slice_algebra_catalog`, `bipartite_blindness`, `polynomial_identities`,
  `tensor_power_theorem`, `gl_failure_and_type_nogo`,
  `candidate_monotone_axioms`, `separation_and_nogo_ledger`,
  `open_ledger_and_negative_findings`; `summary.check_failures == 0`.
- 12 claims `01`–`12` with prefix `R18GEOM-` in `claims.tsv` (9 columns,
  allowed statuses).
- `data/results.json` written deterministically (sorted keys, indent 2) with
  `manifest.json` recording `results_sha256`, `results_bytes` and
  `source_sha256` over `__init__.py`, `core.py`, `sections.py`, `run_all.py`,
  `notes.md`, `claims.tsv` and the test file.
- Determinism: the JSON contains only ints, strings, lists, dicts and bools;
  no `Fraction` or float leaks.


---

## Post-audit GF(4) correction (round18_heterodox3)

The prior `_gf4_mul` implementation was not field multiplication (it gave 1*1=3, etc.), so the computed `OA_plus` was literally `T_trivial`. Corrected GF(4) multiplication (ω²=ω+1) gives the true OA±: both have profile `[4,16,16,4,16,4,4]`, PT rank 16, and slice algebra `Mat_4` (dim16, centre1, PI4, word spans `[16,16,16]`, generation degree1). The corrected isospectral group is `{T_trivial,T_pauli,T_alt}` with profile `[4,4,16,4,16,4,4]`; `{OA_plus,OA_minus}` form a separate matched pair. Consequently OA_plus/OA_minus are not separated by slice algebra/GL-stabilizer/PT-rank; claims R18GEOM-02/03/06/10 were corrected; all other catalog values remain valid. Historical audit verdict ledger is separate.
