# Round-18 Wave-1 adversarial lane `round18_q2_adv` — independent attack on the proposed proof that `Q(T_pauli)=2`

Owner: `round18-q2-adv` · round 18 · claim prefix `R18Q2A-` · lane directory
`experiments/round18_q2_adv/` · test file `tests/test_round18_q2_adv.py`.

Commands:

```bash
python3 -m experiments.round18_q2_adv.run_all
python3 -m pytest -q tests/test_round18_q2_adv.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction`, and the
Gaussian rationals `Q(i)` (pairs of `Fraction`, class `core.QI`). There is no
floating point, no randomness, no wall clock and no sibling-lane import in
`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `data/results.json` or
`manifest.json`. Bounded finite computations certify finite identities, ranks,
and one proved-complete finite case split (72 coset configurations); no finite
computation is promoted to an unbounded or asymptotic theorem.

**Startup web-search verification.** `web_search` / `fetch_content` were
executed before any source claim in this lane. Recorded response ids:
`my0s7imf6krjuv`, `my0s8a6ge5hta2` (search); `my0s7siu1elra5`,
`my0s8flcaarp48`, `my0s9ajm8ewi92`, `my0s9d8nrp2zyn` (fetch). Exact versions,
URLs, journal/DOI data, locations and quote SHA-256 values are in Section 9 and
in `results.json:sources`.

Status labels: **proved** (complete symbolic proof in these notes plus exact
certificates), **independently reproduced** (named external statement with
exact version/location and exact certificate), **conjectural/open**,
**refuted**. Manual component verdicts use confirmed / qualified / refuted /
open.

**Audit-scope caveat (preserved).** The sibling branch
`pi-subagents/round18-q2-proof-9363d18-5f78-s0-t0` had only untracked
working-tree files at the time of this audit (no committed `notes.md`,
`claims.tsv` or `data/results.json`). Per the Round-18 mandate this lane reads
only *committed* sibling artifacts as text/JSON/TSV and never imports or edits
siblings; therefore this lane did **not** read the uncommitted sibling files.
The component verdict ledger audits the proof architecture named in
`ROUND18_BRIEF.md` / the task description and the committed Round-17
product-pairing and compression antecedents, and independently reconstructs a
complete proof. The conclusion `Q(T_pauli)=2` and all certificates of this lane
stand independently of the target text. Reconciliation with the eventual
committed `q2_proof` text remains an explicit open item (C13).

---

## 0. Short verdict

1. **Target conclusion `Q(T_pauli)=2` is confirmed, and independently proved
   here over `C`.** The exact box `<2>_4 <= T_pauli` is certified
   (`Q >= 2`), and `<3>_4 <= T_pauli` is proved impossible. Therefore
   `Q(T_pauli) = 2` exactly (over `C`, hence over `Q`).
2. **The `T_pauli` slice space is re-derived exactly.** The four slices
   `M_c = sum_{a+b=c} alpha(a,b) E_{a,b}` span a 4-dimensional matrix space
   `V`. With `W = span{I(x)I, I(x)X, X(x)Z, X(x)XZ}`, one has
   `M_c CZ = W_c`, so `V = W CZ`, and the explicit integer conjugator
   `K = [[-1,1,-1,-1],[0,1,0,-1],[1,-1,-1,-1],[1,0,-1,0]]` (`det K = 4`)
   satisfies `K W_i = T_i K` for a basis `T_i` of `M_2(C) (x) I_2`. Hence
   `W = K^{-1}(M_2(C)(x)I_2)K` and `V` is left-right equivalent to
   `M_2(C) (x) I_2`.
3. **Rank-one / rank-three structure: neither exists.** The exact polynomial
   identities are `det M(a,b,c,d) = (a^2-b^2-c^2+d^2)^2` on `W` and its
   negative on the `M_c` parametrisation. The quadratic form has rank 4;
   nonzero elements have rank exactly 2 or 4. There are **no rank-one and no
   rank-three elements** in the slice space. (If the target proof claims such
   elements exist, that claim is refuted; if it uses their absence, confirmed.
   This lane's final obstruction proof does not need the slice-space lemma.)
4. **The proposed compression case analysis is valid in dim B=4 and in the
   rank(R)=2 subcase, but the naive dim B=3 step is a genuine gap if it argues
   "all individual A_p singular => 3-dim span is singular".** That inference is
   refuted by the exact counterexample `A_0=[[1,0],[0,0]]`,
   `A_1=[[0,1],[0,0]]`, `A_2=[[0,0],[1,0]]`: independent rank-1 singular
   matrices whose sum `[[1,1],[1,0]]` has determinant `-1` and rank 2.
5. **The dim B=3 gap is closed independently by the coset obstruction.**
   In the remaining subcase `dim B=3, rank(R)=1`, every `A_p,B_q` must have
   rank 1, and the diagonal restriction forces `A_pB_p` into an affine coset
   `D_p + C R`. The pointwise-product supports of `h_r = H^{-1}(c_r)` are
   pairwise disjoint and independent, so their block sizes are `(1,1,1)` or
   `(2,1,1)`. The `(1,1,1)` case makes `R` invertible (excluded). In the
   `(2,1,1)` case the two-coordinate block ratio satisfies a degree-2 equation
   with roots `+1,-1,+i,-i`; exact `Q(i)` enumeration of all
   `6 pairs x 2 ratios x 6 assignments = 72` configurations shows that every
   configuration has exactly **2** all-invertible cosets (precisely at the two
   singleton-block indices). An all-invertible coset cannot contain the rank<=1
   matrix `A_pB_p`; contradiction.
6. **Verdict ledger counts:** 13 components — **8 confirmed, 2 qualified,
   2 refuted, 1 open** (the open item is reconciliation with the uncommitted
   sibling proof text). No counterexample to the target conclusion was found;
   no `<3>_4 <= T_pauli` restriction exists over `C`.
7. **Honest negatives.** No asymptotic `Q~` value/equality is claimed; no
   characteristic-2 or finite-field statement is claimed; the sibling proof
   text was unread (uncommitted); the hand-combined structural reductions and
   the exhaustive finite case split should receive independent human review;
   no novelty or priority claim is made. A search-provider autogenerated
   summary claiming `Q(M_2)=4` was encountered and rejected (D4).

**Simplest established-math explanation.** `T_pauli` is the product-pairing
form `tr(X Y H(Z * W))` on `M_2(C)`, with `H` the dual-basis map for the Pauli
basis. Any `<3>_4` restriction compresses parties 2,3 into matrices
`C_rs = H(w_r * z_s)` whose span `B` has dimension 3 or 4 because the delta
pairing has rank 3. Rank-one products off the diagonal must lie in `B^perp`.
When `dim B=4` (or `dim B=3` with `rank(B^perp)=2`) this forces all
`A_p,B_q` rank 1 and makes rank-one factors collinear, so `dim span{A_p}<=2`,
contradiction. When `dim B=3` and `rank(B^perp)=1`, the diagonal trace
conditions put the rank<=1 matrices `A_pB_p` into affine cosets
`D_p + B^perp`; the disjoint-support classification of `H^{-1}(c_r)` leaves
72 exact configurations, each having an all-invertible affine coset at the
two singleton-block indices, which cannot contain a rank<=1 matrix. Hence no
`<3>_4` restriction exists.

---

## 1. Definitions, fields, hypotheses, caps

- `G = F_2^2 = {0,1,2,3}` with addition XOR and bits
  `(x_1,x_2) = ((x>>1)&1, x&1)`.
- `T_pauli = sum_{a,b in G} (-1)^{a_1 b_2} |a,b,a+b,a+b>`, support size 16,
  coefficients `+1` on 12 terms and `-1` on 4 terms. (Compare `T_trivial` with
  all coefficients `+1`; `T_trivial` is not the target of this lane.)
- Restriction: `S <= T` iff `S = (A_0 (x) A_1 (x) A_2 (x) A_3) T` for linear
  maps `A_t`; unit tensor `<r>_4 = sum_{j=1}^r e_j^{otimes 4}`;
  `Q(T) = max{r : <r>_4 <= T}` (CVZ arXiv:1709.07851v3 p.3/p.5).
- Fields: all subrank statements over `C` (characteristic 0); exact
  certificates over `Q` and `Q(i)`. Bit-order swaps are local basis
  permutations and do not change `Q`. No characteristic-2 claim.
- Caps (`results.json:parameters.caps`): 16 Pauli products; 256 tensor basis
  tuples; 81 reduced contraction entries; 81 slice-space rank-grid points
  `{-1,0,1}^4` (diagnostic only); 4-dimensional slice space; 6 ratio pairs;
  60 ordered support triples; 72 coset configurations; 144 certified
  all-invertible cosets; 72 coset-rule evaluations. Bounded finite computations
  certify finite identities/ranks and the explicitly proved-complete finite
  case split only.

---

## 2. Exact identities: Pauli algebra, trace pairing, dual-basis map `H`

Let

```
P_0 = I = [[1,0],[0,1]],   P_1 = X = [[0,1],[1,0]],
P_2 = Z = [[1,0],[0,-1]],  P_3 = XZ = [[0,-1],[1,0]].
```

For `a,b in G` with `a=(a_1,a_2)`, `b=(b_1,b_2)` one verifies exactly all
16 products

```
P_a P_b = (-1)^{a_1 b_2} P_{a+b} = alpha(a,b) P_{a^b}.
```

The trace pairing matrix is exact:

```
tr(P_a P_b) = 2 eps_a delta_{a,b},   eps = (1,1,1,-1).
```

In particular `eps_3 = -1` (because `(XZ)^2 = -I`), and this sign is essential.

Define the dual-basis map

```
H : C^4 -> M_2(C),   H(h) = sum_{c=0}^3 h_c P_c / (2 eps_c).
```

Then `tr(H(h) P_c) = h_c` for every `c`, and `H` is a linear isomorphism.

**Exact four-linear identity.** For all `a,b,c,d in G`,

```
T_pauli(a,b,c,d) = tr(P_a P_b H(e_c * e_d)),
```

where `e_c * e_d` is the coordinatewise product: `delta_{cd} e_c`. Check:
`tr(P_aP_b H(delta_{cd} e_c)) = delta_{cd} tr(alpha(a,b) P_{a+b} P_c)/(2 eps_c)`
`= delta_{cd} delta_{c,a+b} alpha(a,b) (2 eps_c)/(2 eps_c)`
`= alpha(a,b) delta_{c,a+b} delta_{d,a+b}`. All 256 basis tuples are checked
exactly in `core.tensor_pauli_identity_report` (0 mismatches).

By four-multilinearity, for arbitrary vectors `u_p,v_q,w_r,z_s in C^4` with
`A_p = sum_a u_p(a) P_a`, `B_q = sum_b v_q(b) P_b`,
`C_rs = H(w_r * z_s)`, the coefficient of
`e_p (x) e_q (x) e_r (x) e_s` in `(A_0(x)A_1(x)A_2(x)A_3)T_pauli` is exactly

```
tr(A_p B_q C_rs).
```

This is verified on a deterministic 3x3 non-basis grid (81/81 entries) as well
as on the 256 basis tuples (see `core.reduction_contraction_report` and
`core.tensor_pauli_identity_report`).

---

## 3. Slice space of `T_pauli` and its rank structure

Reshape parties 0 and 1 against the common label `c=a+b` of parties 2,3:

```
T_pauli = sum_{c in G} M_c (party 0 x party 1) (x) |c>_2 (x) |c>_3,
(M_c)_{a,b} = alpha(a,b) if a+b=c else 0.
```

The four matrices `M_0, M_1, M_2, M_3` are

```
M_0 = diag(1,1,1,-1),
M_1 = signed permutation (0->1,+1),(1->0,+1),(2->3,-1),(3->2,+1),
M_2 = signed permutation (0->2,+1),(1->3,+1),(2->0,+1),(3->1,-1),
M_3 = signed permutation (0->3,+1),(1->2,+1),(2->1,-1),(3->0,+1).
```

Each `M_c` has rank 4, and they span a 4-dimensional subspace `V` of `M_4(C)`.

Let `W = span{I(x)I, I(x)X, X(x)Z, X(x)XZ}` in the two-qubit (bit 1, bit 2)
matrix decomposition, and `CZ = diag(1,1,1,-1)`. Exact multiplication gives

```
M_c CZ = W_c  (c=0,1,2,3),   hence V = W CZ.
```

The explicit integer matrix

```
K = [[-1, 1,-1,-1],
     [ 0, 1, 0,-1],
     [ 1,-1,-1,-1],
     [ 1, 0,-1, 0]]
```

has `det K = 4` and satisfies `K W_i = T_i K` for every basis element `T_i` of
the standard space `M_2(C) (x) I_2`
(`T_i in {I(x)I, X(x)I, Z(x)I, XZ(x)I}`). Therefore

```
W = K^{-1} (M_2(C) (x) I_2) K,
```

and `V = W CZ` is left-right equivalent to `M_2(C) (x) I_2`. This is an exact
basis-change equivalence, not a literal equality in the raw bit basis (D3).

**Determinant and rank structure.** For
`M(a,b,c,d) = a I(x)I + b I(x)X + c X(x)Z + d X(x)XZ` one has the exact
polynomial identity (`core.det_poly_4`, 24-term expansion over `Q`)

```
det M(a,b,c,d) = (a^2 - b^2 - c^2 + d^2)^2 = Delta(a,b,c,d)^2.
```

For `M_c` parametrised by `(a,b,c,d) |-> sum_c coeff_c M_c`, the determinant is
`-Delta^2` (because `det(CZ) = -1` and `M_c CZ = W_c`). Since `Delta` is a
nondegenerate quadratic form of rank 4:

- `Delta != 0` => `det != 0`, both 2x2 blocks after a first-qubit Hadamard
  have rank 2 => rank 4;
- `Delta = 0`, element nonzero => rank exactly 2 (one of the blocks cannot be
  zero without the other being rank 2);
- zero element has rank 0.

Thus nonzero ranks are exactly `{2,4}`: **no rank-one and no rank-three
elements**. On the diagnostic grid `{-1,0,1}^4`, exact rational ranks tally
`{0:1, 2:32, 4:48}` (`core.slice_space_report`). The symbolic identity covers
all of `C^4`; the grid is only a diagnostic.

---

## 4. Obstruction theorem: no `<3>_4 <= T_pauli`

### 4.1 Reduction and the rank-3 delta pairing

Assume `<3>_4 <= T_pauli`. Then there exist 3x4 matrices `A_t` (`t=0,1,2,3`)
with

```
((A_0 (x) A_1 (x) A_2 (x) A_3) T_pauli)_{p,q,r,s} = delta_{pqrs},
p,q,r,s in {0,1,2}.
```

By Section 2, setting `u_p(a)=(A_0)_{p,a}`, `v_q(b)=(A_1)_{q,b}`,
`w_r(c)=(A_2)_{r,c}`, `z_s(d)=(A_3)_{s,d}` and
`A_p = sum_a u_p(a) P_a`, `B_q = sum_b v_q(b) P_b`,
`C_rs = H(w_r * z_s)`, this is exactly

```
tr(A_p B_q C_rs) = delta_{pqrs}.      (1)
```

(Here and below indices `p,q,r,s` run over `{0,1,2}`.)

**Rank-3 pairing.** The 9x9 matrix `P_{(p,q),(r,s)} = delta_{pqrs}` has exactly
3 nonzero entries — at `((p,p),(p,p))` for `p=0,1,2` — hence rank 3.

Let `B := span{C_rs}` and let `Phi(C) = (tr(A_p B_q C))_{p,q}`. The columns of
`P` are `Phi(C_rs)`, so `dim Phi(B) = rank P = 3`. Hence `dim B >= 3`; since
`B subset M_2(C)` has dimension at most 4, `dim B in {3,4}`.

**Local-map rank.** For `t in {0,1,2,3}`, flatten `<3>_4` across party `t`:
rank 3. Since flattening `T_pauli` across party `t` has rank 4 and the
restriction multiplies on the left by the 3x4 matrix `A_t`, we get
`3 <= rank(A_t) <= 3`, so `rank(A_t)=3`. In particular the rows
`{u_p}`, `{v_q}`, `{w_r}`, `{z_s}` are each linearly independent. Since
`u: C^4 -> M_2`, `e_a |-> P_a` is a linear isomorphism,
`dim span{A_p} = dim span{B_q} = 3`.

(For reference the exact flattening ranks of `T_pauli` across masks
`1,3,5,7,9,11,13` are `[4,4,16,4,16,4,4]`; exact rational check.)

**Off-diagonal relation.** For `p != q`, `delta_{pqrs}=0` for all `r,s`, so
`tr(A_p B_q C)=0` for all `C in B`. Since the trace pairing is nondegenerate,

```
A_p B_q in B^perp  (p != q).             (2)
```

### 4.2 Case `dim B = 4`

Then `B = M_2(C)`, `B^perp = 0`, so `A_p B_q = 0` for all `p != q` by (2).
All `A_p,B_q` are nonzero (they are linearly independent). For `p != q`,
`im(B_q) subset ker(A_p)`, so

```
rank(A_p) + rank(B_q) <= 2.
```

Both ranks are at least 1, hence `rank(A_p)=rank(B_q)=1` for every `p,q`.
Write rank-one factorisations over `C`: `A_p = alpha_p beta_p^T`,
`B_q = gamma_q delta_q^T` (all vectors nonzero in `C^2`). Then
`A_pB_q = (beta_p dot gamma_q) alpha_p delta_q^T = 0` gives
`beta_p dot gamma_q = 0` for all `p != q`. For any two distinct `p,p'`, let
`q` be the third index; both `beta_p` and `beta_{p'}` are orthogonal to the
nonzero vector `gamma_q`, hence collinear. All `beta_p` are collinear, so
`A_p = alpha_p beta^T` for a common `beta` and
`span{A_p} subset span{alpha_p} (x) C beta` has dimension at most
`dim span{alpha_p} <= 2`, contradicting `dim span{A_p} = 3`. Hence
`dim B = 4` is impossible.

### 4.3 Case `dim B = 3`

Then `B^perp = C R` for a nonzero `R in M_2(C)`, and (2) gives

```
A_p B_q in C R  (p != q).                (3)
```

**Individual invertibility is impossible.** If some `A_{p0}` were invertible,
then for the two indices `q != p0` equation (3) gives
`B_q = A_{p0}^{-1}(c_{p0,q} R) in C A_{p0}^{-1} R`. Thus both `B_q`
(`q != p0`) lie in one line, and
`span{B_0,B_1,B_2} subset C B_{p0} + C A_{p0}^{-1}R` has dimension at most 2,
contradicting `dim span{B_q}=3`. Hence every `A_p` is singular; since `A_p` is
nonzero, `rank(A_p)=1`. Symmetrically every `B_q` is singular, so
`rank(B_q)=1`.

**Diagonal restriction.** Since `dim B=3` and `dim Phi(B)=3`, the map
`Phi|_B` is injective. The image `Phi(C_rs)` is the 3x3 matrix
`(delta_{pqrs})_{p,q}`: it is zero for `r != s`, and for `r=s` it is the
matrix unit `E_{rr}`. Therefore

```
C_rs = 0  (r != s),   c_r := C_rr,   {c_r : r=0,1,2} a basis of B,
```

and the diagonal entries of (1) give

```
tr(A_p B_p c_r) = delta_{pr}.            (4)
```

**Subcase `rank(R)=2`.** Since `rank(A_p)=rank(B_q)=1`, the product `A_pB_q`
has rank at most 1. Being a multiple of `R` of rank 2 by (3), it must vanish:
`A_pB_q=0` for all `p != q`. Both `A_p,B_q` are rank 1, and the collinearity
argument of Section 4.2 again forces `dim span{A_p}<=2`, contradiction.

**Subcase `rank(R)=1`.** Put `h_r := H^{-1}(c_r) = w_r * z_r` (coordinatewise
product of the rows used in the reduction). Since `H` is an isomorphism,
`{c_r}` a basis of `B` means `{h_r}` are linearly independent and span the
3-dimensional space `U = H^{-1}(B)`. Also `C_rs=0` for `r!=s` gives
`w_r * z_s = 0` for `r!=s`: for every coordinate `c_one`,
`w_r(c_one) z_s(c_one)=0`.

We claim the supports `P_r = supp(h_r)` are pairwise disjoint and nonempty.
Nonempty because `h_r != 0` (`c_r != 0`). If a coordinate `x` lay in
`P_r cap P_s` with `r != s`, then `w_r(x) z_r(x) != 0` and
`w_s(x) z_s(x) != 0`, so `w_r(x) z_s(x) != 0`, contradicting
`w_r * z_s = 0`. Thus `P_0,P_1,P_2` are pairwise disjoint nonempty subsets of
the 4 coordinates; because `{h_r}` are independent, each `h_r` is nonzero on
its support and the block sizes are either `(1,1,1)` (one coordinate unused)
or `(2,1,1)` (all four coordinates used). Exact enumeration of ordered
disjoint nonempty support triples gives 60 configurations: 24 of pattern
`(1,1,1)` and 36 of pattern `(2,1,1)` (`core.support_partition_report`).

*Partition `(1,1,1)`.* The subspace `U = span{h_r}` is a coordinate
hyperplane `{h : h(x_0)=0}` for the unused coordinate `x_0`. Then `R=P_{x_0}`
is a valid nonzero generator of `B^perp` (check
`tr(P_{x_0} H(e_c))=delta_{x_0,c}=0` for `c` in the three used coordinates),
and `P_{x_0}` is invertible of rank 2 (`det P_{x_0}=+-1 != 0`), contradicting
`rank(R)=1` in this subcase. (All four unused-coordinate determinants are
`[1,-1,-1,1]`, none zero.)

*Partition `(2,1,1)`.* Let the two-element block of `h_t` be on coordinates
`{a,b}`, with `h_t = alpha e_a + beta e_b` (`alpha,beta != 0`); the other two
blocks are singleton coordinate vectors. The Euclidean orthogonal complement
`U^perp` is spanned by `nu = beta e_a - alpha e_b` (supported on `{a,b}`),
and the exact trace-dual generator of `B^perp` is
`R = beta P_a - alpha P_b` up to scalar. Check:
`tr((beta P_a - alpha P_b) H(alpha e_a + beta e_b))`
`= beta alpha (2eps_a)/(2eps_a) - alpha beta (2eps_b)/(2eps_b) = 0`,
and similarly against the singleton coordinates.

Scaling each `h_r` by a nonzero scalar `mu_r` scales `c_r` by `mu_r`, sends
the affine coset representative `D_p` to `mu_p^{-1} D_p`, leaves
`B = span{c_r}` and `R` unchanged, and hence preserves whether a coset
contains a singular matrix. Therefore normalize each singleton block value to
1 and one coordinate of the two-element block to 1; the remaining parameter is
`t = alpha/beta != 0`. Then `R = P_a - t P_b` up to scalar. The polynomial
`det(P_a - t P_b)` is quadratic in `t` with nonzero leading coefficient
`det(-P_b)`; exact checking over the four projective candidates
`{+1,-1,+i,-i}` finds exactly two distinct roots for each pair, and a
degree-2 polynomial with two distinct roots has no others. The roots are:

```
pair {0,1}: t in {+1,-1}       pair {0,2}: t in {+1,-1}
pair {0,3}: t in {+i,-i}       pair {1,2}: t in {+i,-i}
pair {1,3}: t in {+1,-1}       pair {2,3}: t in {+1,-1}.
```

Finally, for each `p` the affine space of matrices satisfying (4),
`{M in M_2(C) : tr(M c_r)=delta_{pr} for all r}`, is exactly the coset
`D_p + B^perp = D_p + C R` (the kernel of the dual functionals is
`(span c_r)^perp = B^perp`). Since `rank(A_p)=1`, the product `A_pB_p` has
rank at most 1 (and is nonzero because `tr(A_pB_p c_p)=1`); hence each coset
`D_p + C R` must contain a singular matrix. But for `D in M_2` and
`lambda in C`,

```
det(D + lambda R) = det(D) + lambda (det(D+R) - det(D))     (because det R = 0).
```

If `det(D) != 0` and `det(D+R) - det(D) = 0`, then `det(D+lambda R)` is a
nonzero constant for all `lambda`, so the whole coset consists of invertible
matrices and contains no matrix of rank <= 1. Exact Q(i) enumeration of all
`6 pairs x 2 ratios x 6 assignments = 72` configurations (exhaustive under the
proved structural constraints above) shows that in every configuration
exactly 2 of the 3 cosets are all-invertible, and they are precisely the two
indices carrying singleton blocks. Thus for those indices `A_pB_p` cannot lie
in `D_p + C R`, a contradiction.

This closes `dim B=3, rank(R)=1`, and with Sections 4.2 and 4.3 proves that
`<3>_4 <= T_pauli` is impossible over `C`.

### 4.4 Exact lower bound and `Q(T_pauli)=2`

For the box subsets `[0,1]`, `[0,2]`, `[0,3]`, `[0,3]` the only inside support
terms are `(0,0,0,0)` (coefficient `+1`) and `(1,2,3,3)` (coefficient
`alpha(1,2)=(-1)^{0*0}=+1`). The Q-rational 2x4 local maps sending
`0 -> e_0, 1 -> e_1` on party 0; `0 -> e_0, 2 -> e_1` on party 1; and
`0 -> e_0, 3 -> e_1` on parties 2,3 contract `T_pauli` exactly to `<2>_4`
(`core.box_restriction_report`, exact Fraction check, `equals_unit_tensor_2:
true`). Therefore `Q(T_pauli) >= 2`.

Combining with the impossibility of `<3>_4`, `Q(T_pauli) = 2` exactly over `C`
(and over `Q`).

---

## 5. Component-by-component verdict ledger

Recorded in `results.json:verdict_ledger`; counts: confirmed 8, qualified 2,
refuted 2, open 1.

| component | verdict | key evidence |
|---|---|---|
| C01 target conclusion `Q(T_pauli)=2` | confirmed | independent proof + box; target text uncommitted |
| C02 slice space equivalent to `M_2(C)(x)I_2` | confirmed | `M_c CZ=W_c`, `K W_i=T_i K`, `det K=4` |
| C03 rank-one/rank-three structure | confirmed | `det=+-Delta^2`, ranks `{0,2,4}`, no rank 1 or 3 |
| C04 rank-3 diagonal pairing reduction | confirmed | 256 basis tuples, 9x9 delta rank 3 |
| C05 compression cases dim B=4 vs 3 | confirmed | rank-one collinearity; rank(R)=2 same |
| C06 normalization/dual-basis sign weights | confirmed | `eps=(1,1,1,-1)`, trace diag(2,2,2,-2) |
| C07 off-diagonal rank-one-span claim | confirmed | `A_pB_q in C R` valid but insufficient alone |
| C08 diagonal restriction `C_rs=delta_rs c_r` | confirmed | injectivity of `Phi` on 3-dim B |
| C09 all-individual-`A_p`-singular implies no 3d span | **refuted** | exact 3x3 counterexample; invalid inference |
| C10 product-pairing compression alone resolves dim B=3 | qualified | leaves d_B=3 gap; closed here by cosets |
| C11 field and coordinate assumptions | qualified | C char 0; `+-i` roots; eps_3=-1; no char 2 |
| C12 existence of `<3>_4 <= T_pauli` | **refuted** | complete case analysis + coset obstruction |
| C13 reconciliation with committed sibling q2_proof | open | sibling uncommitted; not read |

**Exact counterexample to C09.**

```
A_0 = [[1,0],[0,0]], A_1 = [[0,1],[0,0]], A_2 = [[0,0],[1,0]]
```

have ranks `(1,1,1)`, span dimension 3, and
`A_0+A_1+A_2 = [[1,1],[1,0]]` has determinant `-1` and rank 2. Thus a
3-dimensional subspace of `M_2(C)` can have a basis of singular matrices
(although it cannot be contained in the singular quadric). Any proof step
asserting `each A_p singular => dim span singular => contradiction` is invalid.

---

## 6. Discrepancy register

- **D1** Sibling `q2_proof` uncommitted: audit of its internal proof text
  deferred; independent theorem and certificates stand.
- **D2** Invalid "all individual `A_p` singular" inference (exact counterexample
  above); repaired by rank-one collinearity and the coset obstruction.
- **D3** "Slice space equals `M_2(C)(x)I_2`" needs basis qualification:
  `V=W CZ` and `W=K^{-1}(M_2(C)(x)I_2)K` (`det K=4`); literal raw-basis
  equality is false; determinant polynomials differ by the sign `det(CZ)=-1`.
- **D4** Autogenerated search summary (response `my0s7imf6krjuv`, query 1)
  claimed `Q(M_2)=4`; not used. Elementary restriction/rank argument gives
  `Q(M_2)<=3` (if `<4>_3 <= M_2` with local dimension 4 then all local maps
  are rank 4 and invertible, forcing GL-equivalence to `<4>_3`, impossible
  since tensor rank of `<4>_3` is 4 while that of `M_2` is 7; see Strassen
  1969); a second search response `my0s8a6ge5hta2` reports ordinary subrank
  `M_2` = 3, consistent with committed Round-17 notes. Search summaries are
  leads, not sources.
- **D5** Characteristic-2 exclusion: trace pairing and `H` require 2
  invertible; no char-2 claim.
- **D6** "Rank-one/rank-three structure": precision fix — the slice space has
  neither rank-1 nor rank-3 elements; ranks are only 0,2,4.

---

## 7. Honest negatives, limitations and open ledger

1. **Sibling proof unreconciled (C13).** The actual `q2_proof` text was
   uncommitted at audit time and per mandate not read; a later audit should
   compare its lemmas line-by-line once committed.
2. **Human review of the structural reductions.** The proof combines short
   algebraic lemmas (rank-one collinearity; affine-coset contradiction) with
   the exact 72-case enumeration. Exhaustiveness rests on: (a) rank-3 pairing
   forces `dim B in {3,4}`; (b) in `dim B=3`, injectivity of `Phi` gives
   `C_rs=delta_rs c_r`; (c) supports of `h_r` are pairwise disjoint,
   nonempty, independent, giving block patterns `(1,1,1)` or `(2,1,1)`;
   (d) scale invariance of the all-invertible-coset property; (e) degree-2
   rank-1 ratio constraints with exact roots `+-1,+-i`. Each step is short
   but should receive independent review.
3. **No characteristic-2 or finite-field statement.** The trace pairing and
   `H` degeneracy invalidate the argument in char 2; open.
4. **No asymptotic claims.** `Q~`, spectral-point separations, `omega>2`
   and related Round-18 campaigns are out of scope; only single-copy
   `Q(T_pauli)=2` is established.
5. **No counterexample found to the target conclusion.** The adversarial
   outcome is: the conclusion is confirmed, the naive dim B=3 compression step
   is refuted/gapped if used, and the exact slice-space rank-one/rank-three
   claims are clarified.
6. **Search/source caveat.** Quote hashes are over explicitly recorded
   normalised transcriptions of fetched PDF text; exact page/version/DOI
   metadata are recorded. Autogenerated search summaries were not trusted.
7. **No novelty priority claim.** The Pauli algebra isomorphism is proved
   directly; subrank definitions are from CVZ; no priority over Strassen,
   CVZ, Burciu-Natale or any preprint is asserted.

---

## 8. Sources, exact versions, quote hashes

The exact quote strings below are the same strings stored (with SHA-256) in
`results.json:sources`.

### S1. M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the asymptotic spectrum of tensors*

- arXiv:1709.07851v3, 26 May 2018; J. Amer. Math. Soc. 36(1) (2023) 31–79;
  DOI 10.1090/jams/996; <https://arxiv.org/abs/1709.07851>.
- Fetched abstract (`my0s7siu1elra5`) and PDF `1709.07851v3`
  (`my0s8flcaarp48`). Used locations: p.3 (restriction, unit tensor), p.5
  (subrank paragraph), p.7 (Proposition 1.6).
- Quote hashes (SHA-256 of the normalised quote string):
  - restriction: `0ef12ff43e53295832969955bc9108f96f76aa13a652aa1242a92b7862bb6414`
  - unit_tensor: `59c4ee7ecbe5525b940e889eac706e6ae4082cf9d37b2f530c697010c26f4c2c`
  - subrank: `0a4082603fdb8d5d37205345c38213a7377c967b8a8eefafabe184110490045a`
  - prop16: `94209d993c5b361221768e35ab1b69564745e716fd45c77753fb3b5744e15a6d`

Exact normalised quotes:

- restriction: "We say f restricts to g, and write f ≥ g, if there are linear maps A_i : F^{m_i} → F^{n_i} such that g = f ◦ (A_1, . . . , A_k) where ◦ denotes composition."
- unit_tensor: "the unit tensor 〈n〉 for n ∈ N is defined as the multilinear map (F^n)^{×k} → F that maps (e_{i_1}, . . . , e_{i_k}) to 1 if i_1 = · · · = i_k and to 0 otherwise."
- subrank: "One commonly defines the tensor rank R(f) = min{r ∈ N | f ≤ 〈r〉}, and the subrank Q(f) = max{s ∈ N | 〈s〉 ≤ f}, and asymptotically the asymptotic rank R~(f) = lim_{n→∞} R(f^{⊗n})^{1/n} and the asymptotic subrank Q~(f) = lim_{n→∞} Q(f^{⊗n})^{1/n}."
- prop16: "Proposition 1.6. Let X ⊆ T be a semiring. Let (∆, φ) be an asymptotic spectrum of X. Let a ∈ X. Then Q~(a) = min_{ξ ∈ ∆} φ(a)(ξ) and R~(a) = max_{ξ ∈ ∆} φ(a)(ξ)."

### S2. S. Burciu, S. Natale, *Fusion rules of equivariantizations of fusion categories*

- arXiv:1206.6625v2, 16 Oct 2019; J. Math. Phys. 54, 013511 (2013);
  DOI 10.1063/1.4774293; <https://arxiv.org/abs/1206.6625>.
- Fetched abstract (`my0s9ajm8ewi92`) and PDF v2 (`my0s9d8nrp2zyn`).
  Used locations: Section 2.3 Eq. (2.7)–(2.8) pp.4–5 (normalized 2-cocycle and
  projective representation); Appendix p.20 (normalized cocycle identity and
  twisted group algebra `k^{alpha}G`).
- Quote hash:
  - cocycle: `c814e002bd115a0c1b685f436d3d32898dc4ac8cf178a5114e12835573cf9383`

Exact normalised quote:

- cocycle: "Let G be a finite group and let α̃ : G × G → k* be a (normalized) 2-cocycle on G, that is, α̃(g, h)α̃(gh, t) = α̃(g, ht)α̃(h, t), α̃(g, e) = 1 = α̃(e, g), ∀ g, h, t ∈ G. A projective representation π of G with factor set α̃ on a vector space V is a map π : G → GL(V), such that π(e) = id_V, π(gh) = α̃(g, h)π(g)π(h), ∀ g, h ∈ G. In other words, π is a representation of the twisted group algebra k^{α̃}G on the vector space V."

### S3. Committed sibling context read as text only (no imports)

- `experiments/round17_k4_subrank/notes.md` Theorem 4 (slice delta
  characterisation) and Theorem 5 (product-pairing theorem), plus its
  post-audit remediation D5 recording the `d_B=3` gap and
  `Q(T_pauli) in [2,3]`.
- `experiments/round17_pauli/notes.md` for the bit/Pauli convention and
  `T_pauli` definition.
- `experiments/round17_k4_subrank/claims.tsv` R17K4-08 (audit D5).
- No sibling lane is imported or modified.

---

## 9. Deterministic reproduction and test coverage

`python3 -m experiments.round18_q2_adv.run_all` writes `data/results.json`
and `manifest.json` with SHA-256 hashes of the results JSON and all owned
source files (`__init__.py`, `core.py`, `sections.py`, `run_all.py`,
`notes.md`, `claims.tsv`) plus `tests/test_round18_q2_adv.py`.

`tests/test_round18_q2_adv.py` checks: results schema/owner/round/prefix;
claims ledger (9 columns, allowed statuses, owner/round, numeric/prefix ids);
absence of floats/RNG/clock/sibling imports in lane modules and of float or
`Fraction(` text in the results JSON; manifest hashes against committed files;
deterministic rebuild equality with committed results JSON; and independent
recomputation of all critical exact certificates (Pauli products, trace
pairing, 256 tensor basis identity, 81 reduced contraction entries, slice
determinant polynomials and conjugacy, box restriction, flattening ranks,
delta rank, singular-basis counterexample, support partition counts, rank-1
ratios, 72-configuration coset enumeration and coset rule, source quote
SHA-256 values, verdict counts).

---

## 10. Residual risks

- R1: Reconcile with committed `q2_proof` when available (C13).
- R2: Independent human review of the structural-reduction chain and the
  finite case-split exhaustiveness is advisable.
- R3: Characteristic-2 / finite-field extension not covered.
- R4: Quote hashes are over recorded normalised transcriptions; page layout
  spacing in PDF extraction is not part of the hash.
- R5: No asymptotic result, no spectral-point separation, no novelty claim.
