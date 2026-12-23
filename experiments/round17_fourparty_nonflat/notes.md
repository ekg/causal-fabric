# Round-17 Wave-4 lane `round17_fourparty_nonflat` — connected non-flat four-party families

Owner: `round17-fourparty-nonflat` · prefix `R17FOUR2-` · round 17 ·
directory `experiments/round17_fourparty_nonflat/` ·
command `python3 -m experiments.round17_fourparty_nonflat.run_all` ·
test command `python3 -m pytest -q tests/test_round17_fourparty_nonflat.py`.

Charge: make progress on the remaining `connected-fourparty-families` task:
(1) resolve the twisted order-4 group-basis pair left open by
`round17_isospectral`; (2) search within declared caps for a genuinely
connected balanced (or concise) 4-party matched-`B` pair with **non-flat 2|2
cuts** and distinct GL orbits or exact rank/restriction/spectral separation;
(3) preserve all honest limits (controlled Bell lifts vs irreducible
factorization, non-LU vs non-GL, no price separation outside proved spectral
points, `omega>2` open, crossing upper non-spectral); (4) produce the full lane
artifacts and tests.

All central arithmetic is exact: Python integers, `fractions.Fraction`, and
Gaussian rationals `Q(i)` represented as pairs of `Fraction`s. There is **no
floating point, no randomness, no wall clock, and no sibling-lane import**.
Bounded finite scans certify bounded finite statements only.

**Startup web-search verification.** A `web_search` call was executed before
any file edit in this worktree. Recorded response id: **`my0c5v2qlrmkhm`**
(provider `openai`; queries on the Verstraete–Dehaene–De Moor–Verschelde
four-qubit classification, Luque–Thibon four-qubit invariants, and the twisted
`Z_2 x Z_2` cocycle/Pauli representation). Primary sources recorded in §8.
Status labels: **proved**, **independently reproduced**, **conjectural**,
**refuted**. Prior-lane results are used as **data only** (no imports).

---

## 0. Short verdict

1. **The committed twisted order-4 pair of `round17_isospectral` is
   LU-equivalent.** The cocycle `alpha(a,b) = (-1)^{a1 b2 + a2 b1}` satisfies
   the exact coboundary identity `alpha(a,b) = f(a) f(b) f(a+b)` with
   `f(a) = (-1)^{a1 a2}`, and
   `T_alternating = (D_f x D_f x D_f x I_4) T_trivial` with `D_f` diagonal
   unitary (`±1` entries). Hence the two tensors lie in one GL/LU/restriction
   orbit; this pair is **not** a non-GL pair. Moreover the alternating cocycle
   defines the **commutative** twisted algebra `C^4` (four explicit `C^4`
   characters verified), correcting the prior lane's `M_2(C)` label.
2. **The genuine nondegenerate `M_2(C)` cocycle `omega(a,b) = (-1)^{a1 b2}`
   gives a genuinely non-GL pair.** `T_pauli` has the **same complete labelled
   profile** as `T_trivial` (all 14 cuts flat: singleton cuts rank 4 eigenvalue
   `1/4`; 2|2 cut ranks `4, 16, 16` all flat with eigenvalues `1/4, 1/16,
   1/16`), is balanced, concise, connected, and has exact tensor rank = border
   rank = 16. The exact local-unitary invariant "rank/charpoly of the partial
   transpose of `rho_{01}`" is **4 for `T_trivial` and `T_alternating`, 16 for
   `T_pauli`** (different characteristic polynomials). Hence `T_trivial` and
   `T_pauli` are not LU-equivalent up to scalars, and by the 1-uniform
   restriction rigidity lemma they are **not GL-equivalent and are
   restriction-incomparable**. This is a positive connected balanced matched-`B`
   non-GL pair, but all cuts are flat (and not all maximal-rank: the `01|23` cut
   has rank `4 < 16`), so every point of the constructive class `K` is blind
   on it.
3. **Exact classification of the `±1` cocycle twists on `Z_2 x Z_2`.** There
   are exactly 16 normalised `±1` 2-cocycles; the `±1` local-diagonal gauge
   space has `F_2` rank 8, giving **8 gauge classes of size 2**. The
   partial-transpose invariant splits them `8/8` (four classes rank 4, four
   classes rank 16). `T_trivial` and `T_alternating` share a class;
   `T_pauli` is in a different class. Every cocycle tensor has identical `B`
   and exact rank 16.
4. **Positive non-flat balanced matched-`B` non-GL pair.** On the rectangle
   support `{0000, 0011, 1100, 1111}` the state is balanced iff
   `|c0| = |c3|` and `|c1| = |c2|` (exact balance lemma; off-diagonal
   coherences vanish by disjoint "other" supports). For
   `c = (1+i, 1, 1, 1+i)` and `conj(c) = (1-i, 1, 1, 1-i)` the two 4-qubit
   states are balanced, concise, connected, have **identical complete labelled
   `B`** with all three 2|2 cuts **non-flat** (ranks `2, 4, 4`; exact
   characteristic polynomials committed), and both have exact tensor rank 4
   (border rank 4). A degree-(3,3) local-unitary contraction with explicit
   permutation `((0,1,2),(0,2,1),(1,0,2),(1,2,0))` evaluates exactly to
   **`42 + 4i` on `T` and `42 - 4i` on `conj(T)`**. Nonzero imaginary part
   rules out `conj(T) = lambda (x U_i) T` for any nonzero scalar and local
   unitaries (scaling multiplies the invariant by `|lambda|^6 > 0`); hence
   distinct LU and, by 1-uniform rigidity, distinct GL orbits and
   restriction-incomparability. All points of the constructive class `K` are
   blind on this pair by exact complex-conjugation invariance of `K`.
5. **Bounded non-flat scans.** Gaussian rectangle cap `{0, ±1, ±i}`: 4096
   combinations, 1024 balanced states, 6 matched-`B` classes, 4 with non-flat
   2|2 cuts, 4 classes separated by the tested invariants (2 non-flat
   classes). `S_4`-symmetric qubit cap `{-1,0,1}`: 242 nonzero combinations, 38
   balanced states, 6 matched-`B` classes, 5 with non-flat 2|2 cuts; **no
   non-flat class** separated by the tested invariants; one all-cuts-flat
   class is separated (consistent with flat-cut blindness).
6. **Scoped no-go.** Inside the declared families: order-8 group tensors have
   no non-flat matched-`B` pair with distinct GL orbits (the unique one,
   `D_4/Q_8`, is LU-equivalent; abelian order-8 tensors are all-cuts flat);
   OA/AME(4,4) phase states have all cuts maximal-rank flat (no non-flat 2|2
   cut) and class `K` is blind at all `theta`; the Bell-lift family
   `T1_m/T2_m` has all cuts flat; the `±1` twisted cocycles have all cuts flat.
   **No spectral-point or geometric-price separation on any non-flat balanced
   connected 4-party matched-`B` pair is proved**, and `omega > 2` remains
   open.

---

## 1. Definitions, fields, hypotheses, caps

- Parties `[4] = {0,1,2,3}`; labelled cuts `A|A^c` for `empty != A proper
  subset [4]` (14 labelled cuts); canonical representatives are the 7 cuts
  whose side contains party 0: `{0}, {0,1}, {0,2}, {0,3}, {0,1,2}, {0,1,3},
  {0,2,3}`.
- `rho_A(T) = Tr_{A^c}|T><T| / <T,T>`; `B(T)` stores for each labelled cut:
  rank, flatness, normalised nonzero eigenvalue (when flat), zero multiplicity,
  `dim_A`, and the exact normalised characteristic polynomial.
- **Flat cut:** all `rank` nonzero eigenvalues equal `1/rank`; exact integer
  check `K^2 = (tr K / rank) K` on the distinct-pattern Gram `K` (with
  multiplicities).
- **Maximal-rank flat:** flat and `rank = min(dim V_A, dim V_{A^c})`.
- **Balanced:** `rho_i = I_{d_i}/d_i` for every party (singleton cuts flat rank
  `d_i`, eigenvalue `1/d_i`). **Concise:** singleton flattening rank `= d_i`.
  **Connected:** every nontrivial cut flattening rank `> 1`.
- **Laminar / noncrossing (CVZ Definition 3.14):** bipartitions `{S,S^c}`,
  `{T,T^c}` are noncrossing iff one of `S subset T`, `T subset S`,
  `S cap T = empty` holds for some representatives. For 4 parties the 4
  singleton bipartitions are noncrossing with everything and the **three 2|2
  bipartitions pairwise cross**; hence a laminar `theta` may involve all
  singletons but at most one 2|2 cut.
- **Restriction preorder:** `S <= T` iff `S = (x_i A_i) T` with all `A_i`
  invertible (`GL`).
- **Exact rank:** tensor rank `R(T)`; border rank is only claimed when
  squeezed between an exact support upper bound and an exact flattening-rank
  lower bound.
- **Fields:** amplitudes/spectra in `Q(i)` (Gaussian rationals). The
  `±1`-phase twisted tensors, the rectangle pair, and all Gram matrices live
  there; no floating point is used anywhere.
- **Caps** (`results.json["parameters"]["caps"]`): twisted group order 4;
  support 16; 14 labelled cuts; 16 normalised `±1` cocycles; partial-transpose
  dimension 16; characteristic polynomial degree at most 16; Gaussian
  rectangle cap `{0, ±1, ±i}` (4096 combinations; 1024 balanced); symmetric
  qubit cap `{-1,0,1}` (242 nonzero combinations; 38 balanced). Bounded checks are
  certificates only.

---

## 2. Task 1 — resolution of the twisted order-4 pair

### 2.1 The committed pair (`round17_isospectral`) is LU-equivalent

On `G = Z_2 x Z_2` (elements `0,1,2,3`, addition XOR, bits `a=(a1,a2)` with
`a1 = (a>>1)&1`, `a2 = a&1`) define

```
T_omega = sum_{a,b in G} omega(a,b) |a, b, a+b, a+b>,   omega(a,b) = (-1)^{q(a,b)}.
```

The pair committed in `round17_isospectral` is:
- `T_trivial` (`q = 0`);
- `T_alternating` (`q(a,b) = a1 b2 + a2 b1`, the "nondegenerate alternating
  cocycle" of the prior lane).

Exact certificate: with `f(a) = (-1)^{a1 a2}` we have for all 16 pairs

```
alpha(a,b) = (-1)^{a1 b2 + a2 b1} = f(a) f(b) f(a+b),
```

and `T_alternating = (D_f x D_f x D_f x I_4) T_trivial`, where `D_f =
diag(f(0), f(1), f(2), f(3)) = diag(1,1,1,-1)` is a diagonal unitary (`D_f^T
D_f = I`). The map is verified entrywise on all 16 support terms (0
mismatches). Consequently the two tensors are LU-equivalent, hence GL- and
restriction-equivalent in both directions.

**Algebra correction (honest finding).** The prior lane labelled this cocycle
"nondegenerate alternating" and its twisted algebra `M_2(C)`. Exact computation
of the twisted algebra `e_a e_b = (-1)^{q(a,b)} e_{a+b}` shows:
- for `q_alt`, the structure constants are symmetric (`q_alt(a,b) = q_alt(b,a)`),
  the algebra is commutative with centre dimension 4, every basis vector
  squares to `e_0`, and it has four explicit `C^4` characters
  `e_1 -> s1, e_2 -> s2, e_3 -> -s1 s2` (`s1,s2 in ±1`, all 16 products
  verified). Hence it is `C^4`, **not** `M_2(C)`.
- for `q_pauli(a,b) = a1 b2` the structure constants are not symmetric, the
  centre dimension is 1, and the explicit assignment
  `e_1 -> X, e_2 -> Z, e_3 -> XZ` (Pauli matrices, basis rank 4) verifies all
  16 products; hence this is the genuine nondegenerate cocycle with algebra
  `M_2(C)`.

In cohomology with `F_2` coefficients there are two normalized coboundaries
`q(a,b) = f(a)+f(b)+f(a+b)` (from `f: G -> F_2`, `f(0)=0`): the zero cocycle
and `q_alt`. Thus `q_alt` is precisely the nonzero `F_2` coboundary and must
be gauge-trivial, consistent with the diagonal unitary map. (`H^2(Z_2 x Z_2,
C^*) = Z_2` sees only one nontrivial class, represented by `q_pauli`; the
enlarged `F_2`-coefficient cohomology `H^2(G, Z_2) = Z_2^3` explains why
`q_alt` can be `F_2`-nontrivial yet a `C^*`-coboundary after diagonal
gauge.)

**Verdict:** the committed twisted pair is `LU`-equivalent (explicit diagonal
unitary), same `GL` orbit, same restriction type, exact rank 16 both. It is
**not** a non-GL connected balanced matched-`B` pair.

### 2.2 The genuine `M_2(C)` cocycle pair is non-GL

Let `T_pauli` be `T_omega` with `omega(a,b) = (-1)^{a1 b2}`. Exact results:

| quantity | `T_trivial` | `T_alternating` | `T_pauli` |
|---|---|---|---|
| support | 16 | 16 | 16 |
| entries | `±1` | `±1` | `±1` |
| balanced / concise / connected | yes | yes | yes |
| singleton cuts (4) | rank 4, flat `1/4` | rank 4, flat `1/4` | rank 4, flat `1/4` |
| 2|2 cuts `{01},{23}` | rank 4, flat `1/4` | rank 4, flat `1/4` | rank 4, flat `1/4` |
| 2|2 cuts `{02},{13}` and `{03},{12}` | rank 16, flat `1/16` | rank 16, flat `1/16` | rank 16, flat `1/16` |
| maximal-rank flat all cuts | no (`01|23` rank 4 < 16) | no | no |
| exact tensor rank / border rank | 16 / 16 | 16 / 16 | 16 / 16 |
| partial-transpose rank of `rho_{01}` | **4** | **4** | **16** |
| partial-transpose charpoly | equal to `T_alt` | — | different from `T_trivial` |

The complete labelled profiles and full normalised characteristic polynomials
agree pairwise across all three tensors on all 14 labelled cuts. Exact rank is
16 for every `±1` phase: support 16 is an upper bound and the crossing 2|2
flattening has rank 16 for every unit-modulus phase, giving the matching lower
bound; border rank is squeezed to the same value 16.

**Exact LU/GL separation.** For a 4-party tensor `T`, let `rho_{01} =
Tr_{23}|T><T|` and let `P = rho_{01}^{T_1}` be the partial transpose on party
1. Under local unitaries `U_0 x U_1 x U_2 x U_3`, the operator `rho_{01}`
transforms by conjugation and `P` transforms by unitary similarity
(`(U_0 x U_1 x U_2 x U_3) rho (..)†` partial-transposed on party 1 equals
`(U_0 x U_1^* x U_2 x U_3) P (U_0 x U_1^* x U_2 x U_3)†`), so `rank(P)` and
`charpoly(P)` are local-unitary invariants (and invariant under nonzero
complex scalars). Exact values: `rank(P) = 4` for `T_trivial` and
`T_alternating`, `rank(P) = 16` for `T_pauli`; the full characteristic
polynomials differ. Hence `T_pauli` is not LU-equivalent (up to scalars) to
`T_trivial`.

**1-uniform restriction rigidity lemma** (prior lane `round17_isospectral`,
reproduced here as used data): if all single-party reductions of nonzero
`T, S` are `I_{d_i}/d_i` and `S = (x_i A_i) T` with `A_i` invertible, then
using `rho_i((x_j A_j)T) = A_i rho_i(T) A_i^† / Tr(A_i rho_i(T) A_i^†)` and
polar decomposition every `A_i` is a nonzero scalar times a unitary. Hence for
balanced (1-uniform) tensors, GL-equivalence implies LU-equivalence up to
scalars; contrapositively, non-LU implies **not GL-equivalent** and, since any
restriction between them uses invertible `A_i`, **restriction-incomparable in
both directions**.

**Spectral/class-K blindness.** Both tensors have all cuts flat and matched
`B`. By the flat matched-pair theorem (see §4), every CVZ **lower** quantum
functional `E_theta` (all `theta`, crossing included) has the common value
`sum_b theta_b log_2 r_b`, and every **laminar** upper quantum functional
`E^theta` has the same value. The tensor is not maximal-rank flat (the
`{01}|{23}` cut has rank 4), so the all-`theta` crossing upper theorem does
not apply; crossing upper functionals are order-dependent and not spectral
points anyway (exact `U_2^4` witness in prior lanes; Botero et al. Claim D.3,
Remark D.4). All groupings of the pair remain flat matched. Thus every point
of the constructive class `K` is blind on `T_trivial/T_pauli`; its non-GL
status is certified by the partial-transpose invariant, not by a spectral
point.

### 2.3 Exact enumeration of the `±1` cocycles and gauge classes

Solving the normalized 2-cocycle equation over `F_2` on `Z_2 x Z_2` gives
**16** normalized `±1` cocycles. The `±1` local-diagonal gauge space
`{f(a)+g(b)+l(a+b)}` on the 16 support pairs has `F_2` rank **8** (over `F_2`
this is smaller than the naive 10-dimensional inclusion-exclusion over `Q`
because nonzero `F_2`-homomorphisms `G -> F_2` exist). The 16 cocycles split
into **8 classes of size 2** under this gauge. The partial-transpose invariant
gives `rank(P) = 4` for 8 cocycles (4 classes) and `rank(P) = 16` for 8
cocycles (4 classes). `T_trivial` and `T_alternating` are in the same class;
`T_pauli` is in a different class. Scope: this classifies the `±1` cocycles
under local diagonal `±1` unitaries; arbitrary `±1` phase choices on the same
support all give identical `B` and rank 16, and the partial-transpose
invariant is independent of this gauge classification.

---

## 3. Task 2 — non-flat balanced 4-qubit matched-`B` non-GL pair

### 3.1 Rectangle family and exact balance lemma

Consider the 4-qubit support `{0000, 0011, 1100, 1111}` and
`|T(c)> = c0|0000> + c1|0011> + c2|1100> + c3|1111>` with `c_j in Q(i)`.

**Lemma.** `|T(c)>` is balanced (all single-party marginals `I_2/2`) iff
`|c0| = |c3|` and `|c1| = |c2|`.

*Proof.* For every party `p`, the sets of "other" bit strings appearing with
bit value `0` and with bit value `1` in the support are disjoint, so all
single-party off-diagonal coherences vanish identically. Diagonal balance for
party 0 (and party 1) gives `|c0|^2 + |c1|^2 = |c2|^2 + |c3|^2`; for party 2
(and party 3) gives `|c0|^2 + |c2|^2 = |c1|^2 + |c3|^2`. Adding/subtracting
yields `|c0|^2 = |c3|^2` and `|c1|^2 = |c2|^2`. ∎

### 3.2 The complex-conjugate pair

Take `c = (1+i, 1, 1, 1+i)` and `conj(c) = (1-i, 1, 1, 1-i)`. Both satisfy the
lemma. Exact complete profiles (all 14 labelled cuts):

| cut | rank | flat | unnormalised Gram charpoly (normalised chars in results) |
|---|---|---|---|
| singleton `{i}` (all 4) | 2 | yes | `x^2 - 6x + 9`; normalised charpoly `1, -1, 1/4` (eigenvalues `1/2, 1/2`) |
| `2|2` cut `{01}|{23}` | 2 | **no** | `x^2 - 6x + 5`; normalised charpoly `1, -1, 5/36, 0, 0` (eigenvalues `5/6, 1/6`) |
| `2|2` cuts `{02}|{13}`, `{03}|{12}` | 4 | **no** | `x^4 - 6x^3 + 13x^2 - 12x + 4`; normalised charpoly `1, -1, 13/36, -1/18, 1/324` (eigenvalues `1/3,1/3,1/6,1/6`) |

The labelled profiles and full characteristic polynomials of `T` and
`conj(T)` are identical (conjugation preserves Gram spectra exactly).
`T` is balanced, concise (singleton ranks 2), connected (all cut ranks `> 1`),
and has all three 2|2 cuts non-flat. Exact tensor rank: support size 4 gives
`R(T) <= 4`; the `{02}|{13}` flattening rank is 4 giving `R(T) >= 4`; hence
`R(T) = border rank(T) = 4` (same for `conj(T)` — **no rank separation**).

### 3.3 Exact degree-(3,3) local-unitary invariant and non-GL verdict

For a 4-party tensor `T` and permutations `pi_p in S_3` (`p = 0,1,2,3`),
define the contraction

```
I_pi(T) = sum  prod_{t=1}^3 T[k_t]  prod_{t=1}^3 conj(T[bar k_t])
```

where for each party `p`, the party-`p` index value in conjugate copy
`pi_p(t)` equals that in `T`-copy `t` (so each party has 3 covariant and 3
contravariant index occurrences; summing local unitaries gives
`delta`-contractions, hence `I_pi` is invariant under `U(2)^{x4}`). Under
`T -> lambda T`, `I_pi` scales by `lambda^3 conj(lambda)^3 = |lambda|^6 > 0`
for `lambda != 0`. Under conjugation `I_pi(conj(T)) = conj(I_pi(T))`.

With `pi = ((0,1,2),(0,2,1),(1,0,2),(1,2,0))`, exact evaluation gives:

```
I_pi(T)     = 42 + 4i,
I_pi(conj T)= 42 - 4i.
```

Checks committed in `results.json`: conjugation relation exact; scaling by
`lambda = 1+i` multiplies by `|1+i|^6 = 8` exactly; covariance under the
rational orthogonal `Q = [[3/5,-4/5],[4/5,3/5]]` applied identically on all
four parties leaves `I_pi` unchanged exactly (because one `U(2)^{x4}` is the
identity: `I_pi` is unchanged, and this is a finite exact check of the
invariance calculation, not a substitute for the proof).

**Non-LU / non-GL / restriction.** If `conj(T) = lambda (x_i U_i) T` with
`U_i` unitary and `lambda != 0`, then `I_pi(conj T) = |lambda|^6 I_pi(T)` is a
positive real multiple of `42 + 4i`, whose imaginary part is positive, but
`I_pi(conj T) = 42 - 4i` has negative imaginary part: contradiction. So
`T` and `conj(T)` are not LU-equivalent up to scalars. By the 1-uniform
restriction rigidity lemma they are not GL-equivalent and are
restriction-incomparable in both directions. This is a **genuine non-GL
connected balanced matched-`B` pair with non-flat 2|2 cuts**.

**Spectral status.** Since the 2|2 cuts are non-flat, the flat matched-pair
evaluation theorem does not determine the quantum functionals from `B`. The
identity values coincide (matched `B`), but lower/upper quantum functionals
are suprema over local filters and were not evaluated here. Exact
complex-conjugation invariance of class `K` (§4.2) shows every constructive
point of `K` is equal on `T` and `conj(T)`; a separator, if any, must lie
outside `K` (open). No rank, border-rank or price separation is proved.

### 3.4 Bounded Gaussian rectangle scan

Cap: entries `(re, im)` with `re, im in {-1,0,1}`, `(re,im) != (0,0)` (8
values per slot; 4096 combinations). Results:
- 1024 balanced states (by the exact balance lemma);
- **6 matched-`B` classes**, all with multiple members;
- **4 classes with non-flat 2|2 cuts**;
- **4 classes separated by the tested invariants** ((PT rank, `I_33`)), of
  which **2 are non-flat** classes (including the `42 ± 4i` complex-conjugate
  class of size 256, split 128/128 by the sign of `Im I_33`; another non-flat
  class splits by distinct real `I_33` values `12` vs `96`).
Honest scope: unseparated classes are **not** claimed to be single local
orbits; the tested invariant set is not complete.

---

## 4. Class K, flat matched-pair evaluation, and complex conjugation

### 4.1 Flat matched-pair evaluation (scoped, from prior lanes; restated)

Let `T, S` be nonzero complex 4-party tensors with identical complete labelled
profiles `B(T) = B(S)` and every cut marginal flat of rank `r_b`. Then:
- for **every** `theta in P(B)` (crossing included) the CVZ lower functional
  `E_theta(T) = E_theta(S) = sum_b theta_b log_2 r_b`;
- for every **laminar** (noncrossing) `theta`, the upper functional equals the
  same value;
- if all cuts are maximal-rank flat, the upper equality holds for all `theta`
  (prior `round17_spectral_adv2` Theorem 2).

Crossing/non-laminar upper quantum functionals are order-dependent and not
spectral points (exact `U_2^4` witness; Botero et al. Claim D.3/Remark D.4).
The constructive class `K` (cut ranks/gauge points; all lower quantum
functionals; laminar upper quantum functionals; all groupings; singleton
Strassen support functionals over `C`; laminar points on `T_lq`) is blind on
every matched all-cuts-flat pair. **Both** the twisted non-GL pair
`T_trivial/T_pauli` and the OA/AME phase pair are all-cuts flat, so class `K`
is blind on them.

**Exact rank-sum samples for the twisted pair** (`M^theta = sum_b theta_b
log_2 r_b`; ranks: 4 singleton cuts rank 4, three 2|2 cuts ranks `4,16,16`):
- uniform over all 7 bipartitions: exponent `(4*2 + 2 + 4 + 4)/7 = 18/7`;
- uniform over the three 2|2 cuts: exponent `(2 + 4 + 4)/3 = 10/3`;
- uniform over the four singleton cuts: exponent `2`;
- laminar pair `{0}|rest` and `{0,1}|rest` uniform: exponent `2`.

### 4.2 Exact complex-conjugation invariance of class K

Let `C(T) = conj(T)` coefficientwise. `C` is additive and multiplicative and
maps local invertible filters to conjugate local invertible filters, so it
preserves the restriction preorder. For a pair `T, C(T)`:

- cut ranks coincide (conjugate Gram matrices have the same rank);
- every CVZ lower quantum functional is invariant:
  `E_theta(C(T)) = sup_{A_i} sum_b theta_b H(rho_b((x conj(A_i)) C(T)))`
  equals `E_theta(T)` because conjugation bijects the local invertible filters
  and preserves Gram spectra (hence entropies);
- every CVZ upper quantum functional is invariant: the Schur–Weyl projectors
  `P^{V_b}_{lambda}` have real matrix entries in the standard bases, so
  `P(C(T)^{x n}) = conj(P(T^{x n}))`; nonzero conditions and Schur–Weyl
  entropies `H(lambda/n)` (real combinatorial functions) are preserved, for
  every `theta` and every product order;
- Strassen support functionals `zeta^theta` over `C` are invariant
  (conjugation bijects bases and preserves `H_theta` of supports);
- groupings and laminar points on `T_lq` preserve values.

Therefore every point of the constructive class `K` is blind on any
complex-conjugate pair, in particular on the non-flat pair
`T = (1+i,1,1,1+i)`, `conj(T)`. **Scope warning:** this does not assert
invariance under conjugation for an arbitrary exotic universal spectral point
outside `K` (if `F` is a spectral point then `F o C` is another; `F(C(T))` need
not equal `F(T)` in general). No geometric-price separation is claimed.

---

## 5. Bounded negative scan: `S_4`-symmetric 4-qubit family

Family `sum_{k=0}^4 c_k |D_4^k>` with `c_k in {-1,0,1}` (242 nonzero combinations). A
symmetric state is balanced iff its singleton cut `{0}` has rank 2, flat
eigenvalue `1/2`. Results:
- 38 balanced states;
- **6 matched-`B` classes** (using exact normalised characteristic
  polynomials; grouping by unnormalised charpolys would over-split by norm);
- **5 classes with non-flat 2|2 cuts**;
- tested exact invariants (partial-transpose rank and charpoly of `rho_{01}`;
  degree-(3,3) contraction `I_33`): **0 non-flat classes separated**; one
  all-cuts-flat class of size 20 is separated into 4 invariant profiles
  (consistent with the flat-cut blindness: distinct orbits of flat tensors
  cannot be seen by quantum functionals).
Honest scope: bounded negative scan only; unseparated classes are not claimed
to be single local orbits.

---

## 6. Scoped no-go and open ledger

**Scoped no-go (declared finite families only):**
- Order-8 group tensors (`Z_8`, `Z_4 x Z_2`, `D_4`, `Q_8`): the abelian ones
  are all-cuts flat rank 8 and mutually LU-equivalent via the Fourier form; the
  only non-flat matched-`B` pair is `D_4/Q_8` and it is LU-equivalent (exact
  unitary over `Q(sqrt(2),i)` in `round17_spectral_adv2` Theorem 6). No
  non-flat matched-`B` pair with distinct GL orbits in this family.
- OA/AME(4,4) phase family: all cuts maximal-rank flat; no non-flat 2|2 cuts.
  The non-LU phase pair exists but class `K` is blind for all `theta`.
- Bell-lift `T1_m/T2_m`: all cuts flat matched; exact rank gap at `m=1` but no
  non-flat 2|2 cuts; spectral separation open (`omega>2` one-sided).
- `±1` twisted order-4 cocycles: all cuts flat; exactly 8 diagonal-`±1` gauge
  classes; the non-GL pair `T_trivial/T_pauli` is class-`K` blind.
- Bounded rectangle Gaussian cap and symmetric cap: as in §3.4 and §5.

**Open / honest limits:**
1. `omega > 2` remains open. `(Delta_4, M_2)` separation iff `omega>2`; no
   unconditional spectral-point or geometric-price separation is proved for
   any connected balanced 4-party matched-`B` pair here.
2. Whether an exotic spectral point outside `K` separates `T_trivial/T_pauli`,
   OA/AME, or the non-flat rectangle conjugate pair is open. Exotic points
   exist abstractly for `d>=4` modes (Alman–Li–Pratt Proposition 1.9/Theorem
   3.22) with no explicit values on our pairs.
3. Exact tensor ranks of the nonabelian order-8 group tensors remain open in
   `[11,36]`; no rank separation is obtained.
4. Controlled Bell lifts (`T1_m/T2_m`) are reducible subsystem factorizations
   and are kept distinct from irreducible non-flat constructions.
5. Non-LU and non-GL are distinguished throughout: the partial-transpose and
   `I_33` invariants certify non-LU; 1-uniform restriction rigidity upgrades
   non-LU to non-GL/incomparability only because the tensors are balanced.
6. Crossing upper quantum functionals remain non-spectral/order-dependent; no
   crossing spectral point is claimed.
7. Bounded caps are declared; no bounded computation proves an all-parameter
   or asymptotic statement.

---

## 7. Prior-lane data and novelty comparison

Used strictly as committed data (no imports): `round17_isospectral`
(twisted order-4 pair and group/OA spectra, Eq.(21) values 256/208, 1-uniform
restriction rigidity lemma), `round17_spectral_adv2` (flat-cut evaluation
theorems, `D_4/Q_8` exact unitary equivalence, non-laminar `U_2^4` refutation,
class `K`/QG4 blindness), `round17_balanced_adv` (scoped flat quantum
evaluation, class `K`, moment-polytope facts, 4-qubit diagonal scan),
`round17_fourparty`/`round17_fourparty_audit` (`T1_m/T2_m`, `T_lq`).

**Novel/sharpenings in this lane (modest, no broad priority claim):**
(i) explicit LU resolution and algebra correction (`C^4`, not `M_2`) of the
twisted order-4 pair, plus the exact partial-transpose invariant separation of
`T_trivial` from the true `M_2` cocycle tensor `T_pauli` (a genuinely non-GL
flat matched-`B` pair);
(ii) exact enumeration of the 16 `±1` cocycles and 8 local-diagonal gauge
classes with the PT split 8/8;
(iii) the non-flat balanced 4-qubit complex-conjugate rectangle pair with
exact degree-(3,3) invariant `42 ± 4i`, exact rank 4, matched non-flat `B`,
and non-GL/restriction-incomparability;
(iv) exact complex-conjugation invariance theorem for class `K`;
(v) bounded scans and scoped no-go statements for the declared families.

---

## 8. Sources with exact versions, URLs, theorem numbers

1. **F. Verstraete, J. Dehaene, B. De Moor, H. Verschelde**, *Four qubits can
   be entangled in nine different ways*, arXiv:quant-ph/0109033 (6 Sep 2001),
   Phys. Rev. A 65, 052112 (2002), DOI 10.1103/PhysRevA.65.052112,
   <https://arxiv.org/abs/quant-ph/0109033>. Used as context: SLOCC
   (`GL(2)^4`) classification of pure four-qubit states into nine parameterized
   normal-form families; no theorem from it is used to prove a separation.
2. **S. A. Rather, N. Ramadas, V. Kodiyalam, A. Lakshminarayan**, *Absolutely
   maximally entangled state equivalence and the construction of infinite
   quantum solutions to the problem of 36 officers of Euler*,
   arXiv:2212.06737v2 (14 Sep 2023), Phys. Rev. A 108, 032412 (2023),
   <https://arxiv.org/html/2212.06737v2>. Used: Theorem 1 (unique LU class of
   AME(4,3)); Theorem 2 (infinitely many LU classes of AME(4,d), `d>=4`);
   Eq. (19)–(22) LU invariants including the degree-4 contraction (21) and
   value `8(29+3 cos theta)`. Prior-lane exact evaluation of Eq.(21) on the
   twisted order-4 pair gave 256 for both trivial and alternating phases
   (recorded honest negative; the invariant does not separate them). Our
   degree-(3,3) contraction is a different elementary contraction graph, with
   its LU invariance proved directly.
3. **D. Goyeneche, K. Życzkowski**, *Genuinely multipartite entangled states
   and orthogonal arrays*, arXiv:1404.3586 (14 Apr 2014), Phys. Rev. A 90,
   022316 (2014), <https://arxiv.org/pdf/1404.3586>. Used: Theorem 2 and
   Eq. (9) for the OA/AME(4,4) phase construction (cited as prior-lane data).
4. **M. Christandl, P. Vrana, J. Zuiddam**, *Universal points in the
   asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018), J. Amer.
   Math. Soc. 36(1) (2023) 31–79, DOI 10.1090/jams/996,
   <https://arxiv.org/abs/1709.07851>. Used: Definition 2.3 (upper support),
   Theorem 2.4, Lemma 3.2 (commuting projectors), Definition 3.3 (`E^theta`),
   Definition 3.14 (noncrossing), Definition 3.16 (`E_theta`), Lemma 3.6
   (restriction monotonicity), Theorem 3.24 (`E_theta <= E^theta`),
   Theorem 3.35, and the convention that for 4 parties the three 2|2
   bipartitions pairwise cross.
5. **N. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer**, *On
   quantum functionals for higher-order tensors*, arXiv:2604.18283v2
   (18 Sep 2026), <https://arxiv.org/abs/2604.18283>. Used: Proposition 3.2
   (laminar bound `E_theta <= E^theta <= M^theta`), Definition 4.1 (`T_lq`),
   Proposition 4.2 and 4.3, Claim D.3 and Remark D.4 (`U_2^4` non-laminar
   non-normalisation/order dependence).
6. **J. Alman, B. Li, K. Pratt**, *The edge of the asymptotic spectrum of
   tensors*, arXiv:2604.01386v2 (27 Sep 2026), FOCS 2026,
   <https://arxiv.org/abs/2604.01386>. Used: Theorem 1.1/Corollary 8.7 (edge
   support functionals universal over every field), Proposition 1.9/Theorem
   3.22 (abstract existence of spectral points beyond grouped quantum
   functionals for `d>=4` modes).
7. **K. Sakabe, M. L. Doğan, M. Walter**, *Strassen's support functionals
   coincide with the quantum functionals*, arXiv:2601.21553v2 (2 Oct 2026),
   FOCS 2026, <https://arxiv.org/abs/2601.21553>. Used: Theorem 1.1 (cited as I.1 in earlier notes)
   (`zeta^theta = F_theta` over `C`), for the class `K` description.
8. **Houlberg caution.** Houlberg, Zenodo DOI 10.5281/zenodo.25205987,
   v1.1.0 (14 Dec 2026) is an unrefereed, AI-authored packet with a colliding
   identifier; no claim in this lane relies on it.

---

## 9. Deterministic reproduction and test coverage

`python3 -m experiments.round17_fourparty_nonflat.run_all` writes
`data/results.json` (canonical sorted JSON, exact strings/ints only) and
`manifest.json` (SHA-256 of `results.json` and all six owned paths).
`tests/test_round17_fourparty_nonflat.py` checks:
- schema and claim ledger (9 columns, allowed statuses, prefix/owner/round);
- no float/complex literals in lane code (`ast` check);
- no sibling-lane imports;
- manifest hashes match committed files;
- deterministic rebuild equals the committed JSON;
- independent exact re-checks of: twisted profiles, diagonal unitary map,
coboundary, twisted algebra certificates, partial-transpose ranks 4/4/16,
cocycle enumeration counts (16 cocycles, 8 classes of size 2, rank split 8/8),
rectangle balance lemma, matched non-flat 2|2 profiles, exact ranks 4,
degree-(3,3) invariant values `42 ± 4i` and scaling/covariance checks, bounded
scan counts, and citation/web-search provenance.

`python3 tools/verify_manifests.py` verifies the committed manifest hashes
(including this lane via `verify_round17`).
