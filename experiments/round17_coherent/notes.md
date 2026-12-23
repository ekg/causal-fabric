# Round-17 Wave-9 lane `round17_coherent` — coherent (non-monomial) subrank vs monomial diagonal subrank

Owner: `round17-coherent` · prefix `R17COHER-` · round 17 ·
directory `experiments/round17_coherent/` ·
runner `python3 -m experiments.round17_coherent.run_all` ·
tests `python3 -m pytest -q tests/test_round17_coherent.py`.

Charge: decide as far as exact bounded mathematics allows whether coherent
(non-monomial) complex local basis changes/restrictions can overcome the
combinatorial (monomial / tri-colored) obstruction for
`T_trivial = sum_{a,b in F_2^2} |a,b,a+b,a+b>` and
`T_pauli = sum_{a,b} (-1)^{a1 b2}|a,b,a+b,a+b>`, and state the exact relation
between coherent subrank `Q~` and monomial diagonal subrank.

All central arithmetic is exact: Python integers, `fractions.Fraction`,
integer Hadamard/Fourier matrices, exact integer cube inequalities. There is
**no floating point, no randomness, no wall clock and no sibling-lane import**
in the lane code or results. Bounded exact enumerations have declared caps
(`n=1` coordinate-box cap 5000, TCS DFS cap 60000, matrix dimension at most
16) and certify finite facts only. Asymptotic statements rest either on
elementary proofs here or on cited primary theorems with exact versions/URLs/
theorem numbers.

**Startup web-search / fetch verification.** Executed before any edit:
`web_search` response id `my0oihgytjmg92`; `fetch_content` response ids
`my0orxg44s8x14` (arXiv:1605.08416, arXiv:1607.00047, arXiv:1709.07851
abstract pages) and `my0os25g0dlpq6` (HTML of arXiv:1605.08416v1 and
arXiv:1607.00047v3). Exact theorem numbers and URLs in Section 8.

Status labels: **proved** (exact argument/certificates here), **independently
reproduced** (named external theorem with exact version/theorem number plus
exact finite certificates), **conjectural/open**, **refuted** (none used).
Prior-lane results are used as committed text/data only (no imports).

---

## 0. Short verdict

1. **Exact relation between coherent and monomial single-copy subrank.**
   `Q(T) = max_{B_i in GL(V_i)} Q_M((x_i B_i) T)` (Theorem 2.1): every
   `<r>_k <= T` restriction is a coordinate box of size `r` in a suitable
   coherent local basis, and conversely. Hence `Q`/`Q~` are GL-invariant and
   already maximize over all coherent local bases at every tensor power, while
   `Q_M` is not GL-invariant.
2. **Coherent changes can strictly change monomial box maxima.** Explicit
   exact rational counterexample (Section 3): with `A=[[1,1],[1,2]]`,
   `T=(A^{x3})<2>_3` has full support 8, `Q_M(T)=1`, yet
   `(A^{-1})^{x3}T=<2>_3` so `Q(T)=2=min cut rank`. Therefore support-based /
   coordinate-combinatorial obstructions are **not** invariants under coherent
   changes and can in general be evaded; only GL-invariant monotone quantities
   (cut ranks, rank/border rank, singleton flattening rank 4, quantum/gauge spectral points)
   give coherent upper bounds.
3. **Exact n=1 results for the central tensors.** Exhaustive exact box
   enumeration gives `Q_M(T_trivial)=Q_M(T_pauli)=2`,
   `Q_M(OA_+-)=3`, `Q_M(T(G_1))=1`. Single-copy coherent subranks:
   `Q(OA_+-)=3` exact and `Q(T(G_1))=1` exact (equal to `Q_M`, so no coherent
   gap at n=1); `Q(T_trivial)=2` (imported committed R17K4-08) and `Q(T_pauli) in {2,3}` with `Q_M=2` (a coherent
   `<3>_4` restriction is open — no certificate found, and failed bounded
   search is not impossibility).
4. **Tri-colored sum-free / Kleinberg improvement, exact and reproved.**
   Coordinate boxes of `T(G_m)` correspond exactly to tri-colored sum-free
   families in `F_2^m` (Section 4). By Kleinberg arXiv:1605.08416v1
   (Theorem 1 and abstract/Section 3) and Kleinberg–Sawin–Speyer
   arXiv:1607.00047v3 (Theorem 1/2/13), `s(m)^{1/m} -> 2^{H_2(1/3)}`.
   Therefore
   `Q_M~(T_trivial) = Q_M~(T_pauli) = 2^{2H_2(1/3)} = (729/16)^{1/3}`
   (and `Q_M~(T(G_1)) = 2^{H_2(1/3)}`). Since `Q~ >= Q_M~` and the gauge /
   singleton-quantum upper bound is 4,
   `2^{2H_2(1/3)} <= Q~(T_trivial), Q~(T_pauli) <= 4`.
   Exact integer cube brackets:
   `(3571/1000)^3 < 729/16 < (3572/1000)^3`, and the exact chain
   `2^{2H_2(1/3)} > 3571/1000 > 5/2 > sqrt(6) > sqrt(5)` sharpens the
   committed Wave-8 lower endpoint `sqrt(6)`.
5. **Pauli twist contrast.** `T_trivial` and `T_pauli` share support,
   profiles, balanced Grams `4I_4`, rank/border rank 16, and **all** monomial
   box maxima (same support with nonzero `+-1` coefficients), hence the same
   monomial lower bound. Coherent structure differs exactly: `H_4^{x4}` maps
   `T_trivial` to `16 *` the `(C,D,A,B)`-permuted `T_trivial` (support 16,
   self-dual) but maps `T_pauli` to a support-64 tensor with coefficients
   `+8` (48) and `-8` (16); partial-transpose rank of `rho_{AB}` is 4 vs 16
   (non-GL/non-LU pair, committed sibling data re-certified here). No `Q~`
   or spectral separation and no coherent improvement over the tri-colored
   bound is proved.
6. **Honest negatives.** Exact `Q~` inside `[2^{2H_2(1/3)},4]` open; whether
   coherent local maps at some power beat `2^{2H_2(1/3)}` open; whether
   whether `Q(T_pauli)` equals 3 open (`Q(T_trivial)=2` is imported from R17K4-08); `Q_M~` for OA open; `omega>2`
   symbolic; exotic spectral points (ALP26) with no explicit values; no
   unconditional endpoint or geometric-price separator.

---

## 1. Definitions, fields, caps

- Parties `1..4` (labels `A,B,C,D`); labels in `F_2^2` are `0..3` with
  addition bitwise xor; `a1=(a>>1)&1`, `b2=b&1` in the Pauli phase
  `(-1)^{a1 b2}` (matching `round17_fourparty_nonflat`).
- `T_trivial = sum_{a,b in F_2^2} |a,b,a^b,a^b>` (dims `(4,4,4,4)`,
  support 16, all coefficients `+1`).
- `T_pauli = sum_{a,b in F_2^2} (-1)^{a1 b2}|a,b,a^b,a^b>` (same support 16,
  12 coefficients `+1`, 4 coefficients `-1`).
- `OA_plus = sum_{i,j in F_4} |i,j,i+j,i+omega j>` (dims `(4,4,4,4)`,
  support 16; `OA_minus` flips the coefficient of `(0,0,0,0)`).
- `T(G_m) = sum_{a,b in F_2^m} |a,b,a^b,a^b>` with local dimension `N=2^m`;
  `T(G_1)` has dims `(2,2,2,2)`, `T(G_2)=T_trivial` (same support and all
  coefficients `+1`).
- Tensor power: `T^{x n}` labels each party value by the `n`-tuple in
  `(F_2^2)^n ≅ F_2^{2n}`; `T_trivial^{x n}` has support
  `{(A,B,A^B,A^B)}` with bitwise xor (Wave-8 exact square check; convention
  used here).
- Restriction preorder: `S <= T` iff `S = (A_1 (x) ... (x) A_k) T` with
  local C-linear maps `A_i`; local-GL equivalence uses invertible `A_i`.
  `<r>_k = sum_{j=1}^r e_j^{(x) k}`.
- `Q(T) = max r` with `<r>_k <= T` (single-copy subrank); `Q~(T) =
  lim_n Q(T^{x n})^{1/n} = sup_n Q(T^{x n})^{1/n}` (asymptotic subrank;
  supermultiplicative). `Q~=min_phi phi`, `R~=max_phi phi` over universal
  spectral points (CVZ Prop. 1.6; STR88 Thm 3.8).
- `Q_M(T)`: largest `r` with a **coordinate box** restriction: subsets of
  equal size `r` on each party whose inside support terms form a matching
  (distinct projections on every party) with nonzero coefficients; last-leg
  diagonal rescaling sends the matching to `<r>_k`. `Q_M~(T) =
  limsup_n Q_M(T^{x n})^{1/n}`. `Q_M` is invariant only under monomial
  changes, not under general local GL.
- Rank quantities: tensor rank `R`, border rank, flattening/cut ranks, slice
  and partition rank, Strassen support and CVZ quantum
  functionals `F^theta`, gauge points. Cut ranks and `R`/border rank/quantum
  functionals are monotone under restriction and invariant under local GL.
- Fields: all finite certificates over `Q` (exact `int`/`Fraction`); the
  asymptotic/spectral statements are over `C` via the cited theorems.
- Caps (`results.json parameters.caps`): `n=1` box enumeration cap 5000
  (actual max 309 boxes examined); TCS DFS node cap 60000 (actual max 1409
  nodes); matrix dimension at most 16 (partial transpose); 4-party catalogue
  of 5 tensors; 13 claims; 10 checks. Bounded checks certify finite facts only.

---

## 2. Coherent vs monomial: exact relation (Theorem 2.1)

**Theorem 2.1 (single-copy coherent/monomial equivalence).** For any `k`-tensor
`T` over `C` with finite-dimensional local spaces `V_i`,
`Q(T) = max_{B_i in GL(V_i)} Q_M((x_i B_i) T)`.

*Proof.*
(`<=`) If `Q_M((x B_i)T) >= r`, a coordinate box of size `r` in the new basis
has inside matching `r` distinct projections and nonzero coefficients; scaling
the last-leg basis vectors by inverse coefficients is an invertible local map
and produces `<r>_k <= (x B_i)T`, hence `<r>_k <= T` by composing maps.
(`>=`) Suppose `<r>_k = (x M_i)T` with local maps `M_i: V_i -> W_i`
(`dim W_i >= r`; reduce to `W_i=C^r`). The singleton flattening of `<r>_k`
has rank `r`, and flattening rank cannot exceed `rank(M_i)` times the rank of
`T`'s flattening, so each `M_i` has rank at least `r`; hence `rank(M_i)=r`.
Extend the `r` linearly independent rows of `M_i` (in a basis of `W_i`) to an
invertible `B_i: V_i -> V_i`. Let `P_i` be the coordinate projection onto the
first `r` coordinates; then `P_i B_i = M_i`, so
`(x P_i)(x B_i)T = (x M_i)T = <r>_k`. Thus the first `r x ... x r` block of
`(x B_i)T` equals `<r>_k`: it contains exactly `r` nonzero terms with distinct
projections in every party, i.e., a matching box of size `r`. Hence
`Q_M((x B_i)T) >= r`. ∎

**Consequences.**
1. `Q~` is already the supremum over all coherent local bases at every power:
   `Q~(T) = sup_n (max_{B_i^{(n)} in GL((V_i)^{x n})} Q_M((x B_i^{(n)})T^{x n}))^{1/n}`.
   A coherent invertible change of basis cannot change `Q` or `Q~`; it only
   changes the monomial box picture.
2. Support-based/combinatorial upper bounds (monomial boxes and coordinate
   F2-linear support-code quotients) are basis-dependent and cannot upper
   bound `Q`/`Q~`. Conversely, monomial boxes give exact restriction lower
   bounds via `Q >= Q_M` and `Q~ >= Q_M~`.
3. GL-invariant monotone quantities (flattening ranks, `R`, border rank,
   singleton flattening rank 4, spectral points) are the correct coherent obstructions.

---

## 3. Explicit coherent counterexample (monomial maxima are not invariant)

Take `<2>_3 = |000> + |111>` and `A = [[1,1],[1,2]]` over `Q`
(`det A = 1`, `A^{-1} = [[2,-1],[-1,1]]`). Let `T = (A (x) A (x) A)<2>_3`.
Exact entries of `T` (all positive, support 8): `2,3,3,5,3,5,5,9` on the eight
binary triples. Exact enumeration of the 2 coordinate boxes (size 1 and the
full size-2 box) gives `Q_M(T)=1`: the full box contains all 8 terms and is
not a matching. But `(A^{-1})^{x3} T = <2>_3` exactly, so `<2>_3 <= T`, hence
`Q(T) >= 2`; the exact cut profile is `[2,2,2]` (all singleton cuts rank 2),
so `Q(T) <= min cut rank = 2`. Therefore `Q(T)=2 > Q_M(T)=1`.

This certifies that coherent local invertible changes can strictly increase
the standard-basis monomial box maximum (and that full-support tensors can
have `Q>1` while `Q_M=1`), so support/combinatorial upper bounds are not
coherent invariants. It does **not** by itself settle the four-party tensors.

Exact check `H_4` on party `0` preserves the full canonical cut profile of
`T_trivial` and `T_pauli` (`coherent_basis_invariance` in `results.json`),
illustrating GL-invariance of cut ranks.

---

## 4. Tri-colored sum-free sets and the monomial asymptotic subrank

**Definition.** A tri-colored sum-free family in `G=F_2^m` is an ordered list
of triples `(a_i,b_i,c_i)` with `a_i+b_i+c_i=0` (`a_i+b_i=c_i` in char 2)
such that `a_i+b_j+c_k=0` iff `i=j=k`. Let `s(m)` be its maximum size.

**Theorem 4.1 (exact box/TCS bijection).** `Q_M(T(G_m)) = s(m)`.
*Proof.* A coordinate box with subsets `A,B,C,D` of size `r` contains the
inside terms `(a,b,a+b,a+b)` with `a in A,b in B,a+b in C∩D`. If the box is a
matching of size `r`, the matched pairs `(a_i,b_i)`, `c_i=a_i+b_i`, have
distinct `a_i,b_i,c_i` (projections distinct) and no off-diagonal sum
`a_i+b_j` lies in `C` (else an extra inside term or repeated projection),
giving a TCS family. Conversely a TCS family yields the box
`A={a_i}, B={b_i}, C=D={c_i}` with exactly the `r` matched terms inside.
Since `T_pauli^{x n}` has the same support as `T_trivial^{x n}=T(G_{2n})`
and all coefficients `+-1` are nonzero, last-leg diagonal rescaling applies
identically; hence
`Q_M(T_pauli^{x n}) = Q_M(T_trivial^{x n}) = s(2n)` for every `n`. ∎

**Exact small certificates.**
- `s(1)=1` (exhaustive DFS: no size-2 TCS in `F_2`), `s(2)=2` (size 2 exists,
  no size 3 in `F_2^2`; both searches below 60000-node cap), matching
  `Q_M(T(G_1))=1` and `Q_M(T(G_2))=Q_M(T_trivial)=Q_M(T_pauli)=2` (exact
  coordinate-box enumeration below 5000-box cap).
- size-2 TCS in `F_2^3`; explicit size-6 TCS in `F_2^4`
  `{(0,0,0),(1,6,7),(2,9,11),(4,14,10),(8,13,5),(15,12,3)}` (all cross sums
  checked by XOR in `core.verify_tcs_f2`), consistent with the committed
  Wave-8 exhaustive `Q_M(T(G_4))=6` (node cap `10^6`, 247537 nodes). Wave-8
  data are cited as text only; only the m=1,2 maxima and the size-6 witness
  are re-proved/certified here.

**Asymptotic growth rate (independently reproduced).**
Kleinberg arXiv:1605.08416v1 defines tri-colored sum-free sets in an abelian
group, proves the upper bound `|S| <= 6 C(n, floor(n/3))` in `F_2^n`
(Theorem 1 plus the `p=2` specialization in Section 2) and gives the lower
bound `> C(n,floor(n/3)) * 2^{-sqrt(16n/3)}` (abstract/Section 3). Equivalently
Kleinberg–Sawin–Speyer arXiv:1607.00047v3 prove upper `3 theta^m`
(Theorem 1, citing [5] Theorem 4.14) and lower `(theta-delta)^m` for all large
`m` (Theorem 2 / Theorem 13), with
`theta = min_{rho>0}(1+rho+...+rho^{q-1}) rho^{-(q-1)/3}`. At `q=2`,
`f(rho)=(1+rho)rho^{-1/3}` has derivative zero iff `rho=1/2`, giving
`theta = (3/2) * 2^{1/3} = 3/2^{2/3} = 2^{H_2(1/3)}`. Therefore
`lim_m s(m)^{1/m} = 2^{H_2(1/3)}` and
`Q_M~(T(G_1)) = 2^{H_2(1/3)}`,
`Q_M~(T_trivial) = Q_M~(T_pauli) = (2^{H_2(1/3)})^2 = 2^{2H_2(1/3)}`.
Exact algebraic identities: `(2^{H_2(1/3)})^3 = 27/4` and
`(2^{2H_2(1/3)})^3 = 729/16`; exact integer cube brackets
`4*1889^3 < 27*10^9 < 4*1890^3` and
`16*3571^3 < 729*10^9 < 16*3572^3`.

**Interval for `Q~`.** Restriction monotonicity gives
`Q~(T) >= Q_M~(T)`; hence for both twisted tensors
`Q~ >= 2^{2H_2(1/3)}`. Upper bound: the gauge/flattening-rank point
(singleton cut rank 4; CVZ Example 1.4, STR88 Eq. (3.10)) and the singleton
quantum functional (CVZ Theorem 3.30/Corollary 3.31) evaluate to 4 on the
balanced dims-4 tensors (singleton Gram `4 I_4`), so `Q~ <= 4`. Exact
comparison chain:
`3 < 2^{2H_2(1/3)} < 4` (precisely `3^3*16=432 < 729 < 1024 = 4^3*16`)
and `2^{2H_2(1/3)} > 3571/1000 > 5/2 > sqrt(6) > sqrt(5)`
(`3571*2>5000`, `6<25/4`). Thus the Wave-8 `[sqrt(6),4]` lower endpoint is
strictly sharpened to `2^{2H_2(1/3)}` for both `T_trivial` and `T_pauli`.

---

## 5. Single-copy coherent bounds and the n=1 verdict

| tensor | dims | cut profile | `Q_M` (n=1) | `Q` single-copy | coherent gap at n=1 |
|---|---|---|---|---|---|
| `T_trivial` | 4 | `[4,4,16,4,16,4,4]` | 2 | 2 exact (imported R17K4-08) | no coherent gap at n=1 |
| `T_pauli` | 4 | `[4,4,16,4,16,4,4]` | 2 | in `{2,3}` | open (`<3>_4`?) |
| `OA_plus/minus` | 4 | `[4,16,16,4,16,4,4]` | 3 | 3 exact | no |
| `T(G_1)` | 2 | `[2,2,4,2,4,2,2]` | 1 | 1 exact | no |

Exact arguments:
- `<2>_4 <= T_trivial,T_pauli` and `<3>_4 <= OA_+-` are verified matching
  boxes with exact last-leg rescaling; `<1>_4 <= T(G_1)` trivial.
- `<4>_4 <= T` for dims `4` would force every local map `A_i: C^4 -> C^4` to
  be invertible (singleton flattening rank 4); then `T` is locally
  GL-equivalent to `<4>_4`, whose every cut rank is 4, contradicting the
  rank-16 crossing `2|2` cut of `T_trivial`, `T_pauli` and OA. Hence
  `Q <= 3` for these three, and `Q(OA)=3` exactly.
- For `T(G_1)` (dims 2), `<2>_4` would force both local maps invertible and
  all cuts rank 2, contradicting the rank-4 crossing `2|2` cut; hence
  `Q=1=Q_M`.
- For `T_trivial`/`T_pauli`, `<3>_4 <= T` (equivalently existence of local
  bases with `Q_M >= 3`, by Theorem 2.1) is **open**. No bounded search is
  promoted to impossibility.

---

## 6. Pauli twist and coherent structure (scoped)

`T_trivial` and `T_pauli` have identical support and cut profiles; both have
singleton Gram `4I_4` (balanced), exact tensor rank = border rank = 16
(support 16 upper, crossing flattening rank 16 lower), and identical monomial
box maxima for every power (`Q_M(T_pauli^{x n})=Q_M(T_trivial^{x n})=s(2n)`,
since box matchings depend only on support and nonzero coefficients, and all
Pauli coefficients are `+-1`). Hence the monomial lower bound `2^{2H_2(1/3)}`
applies identically.

Coherent structure differs exactly:
- `H_4^{x4} T_trivial = 16 *` the `(C,D,A,B)`-permuted `T_trivial` (support
  16, all coefficients 16; `H_4^2=4I`);
- `H_4^{x4} T_pauli` has support 64 with coefficients `+8` (48 entries) and
  `-8` (16 entries);
- partial-transpose rank of unnormalised `rho_{AB}` is 4 for `T_trivial` and
  16 for `T_pauli` (both `rho_{AB}` ranks 4), certifying not LU/GL-equivalent
  and restriction-incomparable by the committed 1-uniform rigidity lemma
  (`round17_fourparty_nonflat` claims R17FOUR2-05/06, cited as data).
Thus coherent basis changes (e.g. Fourier) act structurally differently on
the two twists while monomial boxes see the same numbers. Whether the Pauli
twist changes `Q~` or any exotic spectral value remains open; **no separation
and no coherent improvement over the tri-colored bound is proved**.

---

## 7. Obstruction audit: what is invariant under coherent changes

- **GL-invariant monotone quantities** (cannot be evaded by coherent changes):
  - cut/flattening ranks: profile `[4,4,16,4,16,4,4]` gives `Q~<=4` and
    single-copy `Q<=4`; together with the `<4>_4` GL-equivalence obstruction
    gives `Q<=3` for `T_trivial/T_pauli/OA`;
  - tensor rank and border rank = 16 exactly (support upper, crossing
    flattening lower);
  - singleton flattening rank 4 gives the only upper bound used here; a
    non-standard 4-party "geometric rank=4" reading is not relied on;
  - gauge points and singleton quantum functionals are spectral points
    (CVZ Example 1.4, Theorem 3.30, Corollary 3.31; STR88 Eq. (3.10)),
    evaluating to 4 on these balanced dims-4 tensors, so `Q~<=4`.
- **Basis-dependent obstructions** (not coherent invariants):
  - coordinate/monomial box maxima (`Q_M`), refuted as universal upper bound
    by the exact dense counterexample in Section 3;
  - the Wave-8 coordinatewise F2-linear support-code quotient no-go: depends
    on the support code in the standard basis; arbitrary complex-linear local
    maps are not covered and change support/coefficients (Fourier already
    changes `T_trivial` support 16 and `T_pauli` to support 64).
- Therefore a combinatorial obstruction can only supply a lower bound
  (`Q~ >= Q_M~`) or a scoped statement about coordinate maps; it cannot prove
  a coherent upper bound below 4 or rule out `<3>_4`.
- Beyond the constructive spectral classes, exotic universal spectral points
  (Alman–Li–Pratt arXiv:2604.01386v2 abstract existence) could in principle
  take values inside `[2^{2H_2(1/3)},4]`; no explicit values are known.

---

## 8. Sources (exact versions, URLs, theorem numbers)

1. **Robert Kleinberg**, *A nearly tight upper bound on tri-colored sum-free
   sets in characteristic 2*, arXiv:1605.08416v1 (26 May 2016), math.CO,
   <https://arxiv.org/abs/1605.08416>. Used: definition of tri-colored
   sum-free set in an abelian group `H`; Theorem 1 (polynomial-method bound
   `|T| <= 3 dim L_{n,d}`, with `p=2`, `d=floor(n/3)`, giving
   `dim L_{n,d} = sum_{k<=n/3} C(n,k) < 2 C(n,floor(n/3))` and the abstract
   bound `<= 6 C(n,floor(n/3))`); abstract/Section 3 lower bound
   `> C(n,floor(n/3)) * 2^{-sqrt(16n/3)}` for all sufficiently large `n`.
2. **Robert Kleinberg, Will Sawin, David E. Speyer**, *The Growth Rate of
   Tri-Colored Sum-Free Sets*, arXiv:1607.00047v3 (6 Jul 2018), Discrete
   Analysis 2018:12, DOI 10.19086/da.3734, <https://arxiv.org/abs/1607.00047>.
   Used: Theorem 1 (`<= 3 theta^n` for `C_q^n`, citing [5] Theorem 4.14),
   Theorem 2 and Theorem 13 (lower bound `(theta-delta)^n` for large `n`,
   using Theorem 4/Pebody), and the definition
   `theta = min_{rho>0}(1+rho+...+rho^{q-1})rho^{-(q-1)/3}`; at `q=2`,
   `theta = 3/2^{2/3} = 2^{H_2(1/3)}` (minimizer `rho=1/2`).
3. **Matthias Christandl, Peter Vrana, Jeroen Zuiddam**, *Universal points in
   the asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018),
   J. Amer. Math. Soc. 36(1) (2023) 31–79, DOI 10.1090/jams/996,
   <https://arxiv.org/abs/1709.07851>. Used: restriction preorder;
   Proposition 1.6 (`Q~=min phi`, `R~=max phi`); Example 1.4 (gauge points);
   Remark 1.2 (monotonicity/extension); Theorem 3.30 and Corollary 3.31
   (singleton quantum functionals are spectral); Corollary 5.7 (asymptotic
   slice rank = min singleton quantum functionals).
4. **Volker Strassen**, *The asymptotic spectrum of tensors*, J. Reine Angew.
   Math. 384 (1988) 102–152, DOI 10.1515/crll.1988.384.102. Used: Theorem 3.8,
   Proposition 3.3, Eq. (3.10) (gauge points).
5. **Jeroen Zuiddam**, *The asymptotic spectrum of tensors is connected*,
   arXiv:2611.34664v1 (25 Nov 2026), <https://arxiv.org/abs/2611.34664>. Used:
   Theorem 1.1/3.1 (spectral value set is the interval `[Q~,R~]`); Theorem
   1.9/6.8 (laminar upper quantum functionals are spectral points).
6. **Committed Round-17 lane data (text only, no imports):**
   `round17_oa_subrank` (profiles, n=1/n=2 box maxima 2/3 and 6/9, exact
   `<6>_4` box, Fourier support 16 vs 64/256, balanced Grams `4I_4`,
   exhaustive n=2 searches, open ledger); `round17_fourparty_nonflat`
   (partial-transpose rank 4 vs 16, identical all-cuts-flat profiles, rank 16,
   class-K blindness); `round17_endpoint_exact` / `round17_interval_subrank`
   (`Q(OA)=3`, Wave-8 interval `[sqrt(6),4]`, endpoint ledger).

**Bounded novelty.** The definitions, GL-invariance of cut ranks, quantum
functionals and the tri-colored sum-free growth rate are standard or in the
cited literature. This lane contributes the exact single-copy equivalence
Theorem 2.1, the explicit dense coherent counterexample, the exact box/TCS
bijection and the resulting tri-colored interval for both twisted tensors,
the exact n=1 coherent/monomial bounds, and the honest coherent obstruction
audit. No broad priority is claimed.

---

## 9. Deterministic reproduction and tests

`python3 -m experiments.round17_coherent.run_all` writes `data/results.json`
(canonical sorted JSON, exact ints/bools/strings only, no floats) and
`manifest.json` with SHA-256 of `results.json`, `__init__.py`, `core.py`,
`sections.py`, `run_all.py`, `notes.md`, `claims.tsv` and
`tests/test_round17_coherent.py`. The test file checks schema/prefix/owner/
round, the 13-claim ledger (9 columns, allowed statuses, numeric ids, no empty
cells), hygiene (no float/RNG/clock/numpy/scipy/sibling import; no `Fraction(`
in results), manifest hashes against committed files, deterministic rebuild
equality, and independent exact recomputation of: profiles, box maxima and
certificates, TCS searches/witness, entropy brackets, dense counterexample,
Fourier and partial-transpose certificates, balanced Grams, single-copy
bounds, asymptotic ledger and citations/startup provenance. Bounded exact
calculations certify finite facts only; asymptotic statements are cited with
exact versions/theorem numbers.

---

## 10. Honest negatives, open ledger, residual risks

1. Exact `Q~(T_trivial), Q~(T_pauli)` inside `[2^{2H_2(1/3)},4]` and equality
   or separation within the pair: **open**. The tri-colored lower bound is a
   monomial-box lower bound; no coherent construction beating it and no
   GL-invariant monotone upper bound below 4 is available.
2. Whether coherent local maps at some tensor power yield a larger subrank
   than `Q_M~ = 2^{2H_2(1/3)}`: **open**. Theorem 2.1 reduces this to whether
   some coherent local basis of a tensor power has a monomial box larger
   than `s(2n)`; failed bounded search is not a proof of impossibility.
3. Single-copy `Q(T_pauli) in {2,3}`: **open** whether a coherent restriction
   `<3>_4 <= T_pauli` exists; `Q(T_trivial)=2` is imported from committed
   R17K4-08 and excludes `<3>_4 <= T_trivial`.
4. `Q_M~` for `OA_plus/OA_minus` and whether coherent maps improve its `[3,4]`
   interval: **open**.
5. Pauli twist: identical monomial data and non-GL/non-LU structure; whether
   `Q~` or exotic spectral points differ: **open**. Constructive class K is
   blind on the matched all-cuts-flat pair.
6. `omega > 2` retained symbolic; exotic spectral points (ALP26) have no
   explicit values; carried open items (`Q~(K_4)`, `Q~(T_rect)`,
   `R~(U_3)>3`, D4/Q8 exact rank, source `P_E` and CA bridge) remain open.
7. No unconditional universal-spectral-point or geometric-price separator is
   proved; no claim of impossibility from bounded finite computation.
8. External 2026 preprints are unrefereed; exact theorem numbers recorded for
   the fetched versions.
