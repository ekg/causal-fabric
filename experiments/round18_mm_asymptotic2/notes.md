# Round-18 Wave-10 lane `round18_mm_asymptotic2` — exact asymptotic spectra, ranks, border/geometric rank and padding for matrix multiplication and group-algebra tensors

Owner `round18-mm-asymptotic2` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18MMAS2-` · lane directory
`experiments/round18_mm_asymptotic2/` · test file
`tests/test_round18_mm_asymptotic2.py`.

Commands:

```bash
python3 -m experiments.round18_mm_asymptotic2.run_all
python3 -m pytest -q tests/test_round18_mm_asymptotic2.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction` over
`Q`, and a tiny exact Gaussian-rational class `Q(i)` for the quaternionic
2-dimensional representation of `Q_8`.  There is **no floating point, no
randomness, no wall clock, no third-party library and no sibling-lane import**
in `__init__.py`, `core.py`, `sections.py`, `run_all.py`,
`data/results.json` or `manifest.json`.  Committed sibling lanes were read
only as committed text/JSON/TSV, never imported or edited.  Bounded exact
computations have declared caps and certify finite facts only; every
asymptotic statement is either a symbolic proof here or an explicitly cited
primary theorem.

**Startup primary-literature verification (executed before any lane file was
written).** `web_search` response ids: **`my108zx03z163u`** (Alder–Strassen
bound; KMZ Theorem 3; WZ25 Theorem 4.22/direct-sum theorem) and
**`my108y853g9fz9`** (tensor padding; CVZ gauge points Example 1.4).
`fetch_content` response ids: **`my1095zmlgf51b`** (KMZ20 Discrete Analysis
PDF), **`my1096dtjvczr0`** (Wigderson–Zuiddam author PDF 2025),
**`my10bacqifz9ld`** (CVZ arXiv:1709.07851v3 PDF).  Follow-up `web_search`
response id **`my10bjb5pd657d`** (Alder–Strassen metadata; VVWXZ24 abstract).
The Elsevier/ScienceDirect page for Alder–Strassen returned HTTP 403; the
bound `R(A) >= 2 dim A - t(A)` was confirmed via the search index and the SIAM
minimal-rank reference, and this is recorded as a provenance caveat.

Status labels: **proved** (symbolic proof and/or exact certificate in this
lane), **independently reproduced** (recomputed exact certificate/citation
check), **conjectural** (open ledger), **refuted/negative** (explicit
counterexample or scoped correction).

---

## 0. Short verdict

1. **Wedderburn records (Theorem 1).** 11 group/cocycle records are certified
   exactly: `V_4` (trivial `[1^4]`, Pauli `[2]`), `Z_2^3` (trivial `[1^8]`,
   Pauli `[2,2]`), `F_2^4` (trivial `[1^16]`, rank-2 cocycle `[2^4]`,
   nondegenerate cocycle `[4]`), `S_3` `[1,1,2]`, `D_4` `[1^4,2]`, `Q_8`
   `[1^4,2]`, `A_4` `[1,1,1,3]`.  Each has exact group axioms, normalized
   unit-modulus cocycle identity, explicit projective representation
   homomorphisms, `sum n_i^2 = |G|`, centre dimension = number of blocks, and
   (where a single field is used) exact block-diagonal span rank `= |G|`.
2. **Tensor-product and 4-party identities (Theorem 2).**
   `A_{G,alpha} tensor A_{H,beta} = A_{GxH, alpha x beta}` and the analogous
   4-party `T` identity hold coefficient-wise; the two product groups are
   identified exactly with the `F_2^4` rank-2 and nondegenerate records.  For
   every small group record, `T_{G,alpha}` has support `d^2` and crossing-cut
   rank `d^2`, so `R = Rbar = R~ = d^2` exactly.
3. **Exact asymptotic endpoints (Theorem 3).** For every finite group `G` and
   normalized unit-modulus 2-cocycle `alpha`, with Wedderburn blocks `n_i`:
   `Q~(A_{G,alpha}) = |G|`; `R~(A_{G,alpha}) = sum_i n_i^omega`;
   `Delta(A) = [|G|, sum_i n_i^omega]`; tensor powers obey
   `Q~(A^{tensor k}) = |G|^k` and `R~(A^{tensor k}) = (sum n_i^omega)^k`;
   direct sums have exact `Q~` when the common singleton quantum value is
   available and `R~` additive by Strassen's direct sum theorem.
4. **Exact single-copy rank records (Theorem 4).** Whenever all Wedderburn
   blocks have size 1 or 2, `R(A) = 2 dim A - t(A)` exactly (Alder–Strassen
   lower, Strassen 7-term `M_2` upper): values `4, 7, 9, 11, 11, 8, 14, 16,
   28` for the declared records.  For `A_4` the own window is `[20,30]`
   (sharpened to `[20,26]` only with the cited sibling 23-term `M_3` bound)
   and for `M_4` `[31,64]` own / `[31,48]` cited.
5. **Exact C-border-subrank and geometric-rank formula (Theorem 5).** Over
   `C`, `Qbar(A_{G,alpha}) = GR(A_{G,alpha}) = sum_i ceil(3 n_i^2/4)`.
   Whenever any `n_i >= 2` this is **strictly below** `Q~(A) = |G|`, yielding
   an infinite family with the strict chain
   `Q(A) <= Qbar_C(A) < Q~(A) <= R~(A)`; for commutative blocks all values
   equal `|G|`.
6. **Asymptotic geometric-rank growth (Theorem 6).** Along tensor powers the
   single-copy `3/4` geometric deficit disappears:
   `lim_k GR(M_n^{tensor k})^{1/k} = n^2 = Q~(M_n)` and
   `lim_k GR(A^{tensor k})^{1/k} = |G| = Q~(A)`.  Exact sequences:
   `GR(M_2^{tensor k}) = 3*4^{k-1}` and
   `GR(A_{F2^4,k1}^{tensor k}) = GR(M_{4^k}) = 3*4^{2k-1}` for all `k>=1`.
7. **Rectangular KMZ arithmetic (Theorem 7).** Exact `Qbar_C = GR_C` values
   for all 64 formats in `[1..4]^3` (including the `e+h<l` branch `eh`),
   `ceil(3m^2/4)` for `m=1..6`, equality on all 37 min-dimension-1 formats
   (with value `1` when at least two matrix dimensions are 1), and strict
   single-copy gaps below `Qbar` on cited small formats.
8. **Unconditional asymptotic chains and `omega` thresholds (Theorem 8).**
   For all spectral points `phi`, `phi(M_2) >= 4` yields the unconditional
   chains `Delta_8 <~ C^4+M_2 <~ M_2^{oplus 2}` and
   `Delta_16 <~ M_2^{oplus 4} <~ M_4`.  The three members of each chain are
   matched complete-bipartite-spectrum tensors with the same `Q~` and
   `R~` strictly increasing **iff** `omega > 2`; at `omega = 2` all collapse
   to the diagonal.  No proof of `omega > 2` is given or claimed.
9. **Matched-pair interval ledger (Theorem 9).** No matched
   complete-bipartite-spectrum pair in the declared catalog has certified
   disjoint `[Q~, R~]` intervals; the 4-party `OA±` and `T_trivial/T_pauli`
   pairs have equal exact `R~ = 16` and open `Q~` intervals.
10. **Scoped padding correction (Theorem 10, honest negative/discrepancy).**
    Under the arity-`k` definitions used by the committed lanes, padding a
    nonzero tensor by a 1-dimensional party gives `Q = Q~ = 1` (gauge point on
    the padding party has flattening rank 1) while preserving `R, Rbar, R~`.
    Thus `Delta(T_pad) = [1, R~(T)]`; in particular
    `Delta(M_2 padded) = [1, 2^omega]` and `Delta(Delta_4 padded) = [1, 4]`.
    The committed `round18_mm_connection` Theorem 8 values `[4, 2^omega]`
    and `[4, 4]` are inconsistent with its own profile `[4,4,4,1,4,4,4]`
    (rank 1 at the padding party) and are corrected here; the `omega > 2`
    implication direction survives, the converse is open.  No sibling file
    was edited.
11. **Geometric-rank blindness of the order-16 pair.** `A_{F2^4,k1}` and
    `A_{F2^4,k2} = M_4` have identical `GR_C = Qbar_C` at every tensor power
    (`3*4^{2k-1}`) while their `R~` differ iff `omega > 2`; geometric rank and
    border subrank cannot separate them at any power.

---

## 1. Definitions, fields, hypotheses and caps

- Finite group `G` of order `d`; normalized 2-cocycle `alpha: GxG -> {|z|=1}`
  with `alpha(e,g)=alpha(g,e)=1` and
  `alpha(g,h) alpha(gh,k) = alpha(h,k) alpha(g,hk)`.  Twisted group algebra
  `C^alpha[G]` has basis `e_g`, product `e_g e_h = alpha(g,h) e_{gh}`.
- Algebra tensor `A_{G,alpha} = sum_{g,h} alpha(g,h) |g,h,gh>` in
  `C^d tensor C^d tensor C^d` (3-party, support `d^2`).  4-party tensor
  `T_{G,alpha} = sum_{g,h} alpha(g,h) |g,h,gh,(gh)^{-1}>` (support `d^2`).
- Matrix multiplication tensor `M_{b,a,c} = sum_{i,j,k} |i*a+j, j*c+k, k*b+i>`
  with leg dimensions `(ba, ac, cb)`; `M_n = M_{n,n,n}` is `MM_n` of KMZ/WZ25
  (matrix multiplication of `n x n` matrices, leg dimension `n^2`).
- Restriction `S <= T` iff `S=(A_1 tensor ... tensor A_k)T`; asymptotic
  restriction `S <~ T` iff `S^{tensor n} <= T^{tensor n+o(n)}`.  Single-copy
  rank `R`, subrank `Q`, border rank `Rbar`, border subrank `Qbar`,
  asymptotic rank `R~ = lim R(T^{tensor n})^{1/n}`, asymptotic subrank
  `Q~ = lim Q(T^{tensor n})^{1/n}`.
- Universal spectral point `phi`: normalized `phi(<r>_k)=r`,
  restriction-monotone, tensor-multiplicative, direct-sum-additive
  (CVZ arXiv:1709.07851v3).  Strassen duality: `Q~(T)=min_phi phi(T)`,
  `R~(T)=max_phi phi(T)` (CVZ Proposition 1.6); value set
  `Delta(T)=[Q~(T),R~(T)]` (VZ26 Theorem 1.1, unrefereed, used as interval
  notation only).  Gauge points `zeta^{(i)}(T) = rank of the i-th flattening`
  are universal spectral points (CVZ Example 1.4).
- Geometric rank over algebraically closed `F` (KMZ Section 1.1):
  `GR(T) = codim{(x,y): T(x,y,z)=0 for all z}`.  `Q <= Qbar <= GR`
  (KMZ Theorem 2).  KMZ Theorem 3: for `e<=h<=l`,
  `Qbar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4)` if `e+h>=l`,
  else `eh`.  `GR` is restriction-monotone, additive under direct sum, and
  equals 1 on the trivial `I_1` (KMZ Section 1.4, p.8).
- `omega`: matrix multiplication exponent, `2 <= omega` (flattening bound),
  `omega <= 2371552/1000000 = 74111/31250` (VVWXZ24 arXiv:2307.07970v2
  abstract).  `Q~(M_m)=m^2` for every `m` (WZ25 Theorem 4.22, Strassen 1987);
  `phi(MM_m) = phi(MM_2)^{log_2 m}` (WZ25 Lemma 4.14), hence
  `R~(M_m)=m^omega` by duality and `R~(M_2)=2^omega`.
- **Fields.** Finite profile/flatness/group/Wedderburn certificates are over
  `Q` (and `Q(i)`/`Q(zeta_3)`-free here); `Q~, R~` and universal spectral
  statements are over `C`; `Qbar, GR` formulas are over `C`; over `Q` only
  `Q <= Qbar_Q <= GR_C` is recorded.
- **Caps** (`results.json parameters.caps`): 11 declared group/cocycle
  records, order `<= 16`; 64 rectangular formats in `[1..4]^3`; exact power
  sandwiches `k <= 4`; max exact Gram side `16`; max flattening matrix
  `16 x 256`.  No search or enumeration approaches the 120 s timebox (lane
  runs in about 2 s).  Bounded computations certify finite facts only.

---

## 2. Theorem 1 — exact Wedderburn / projective representation certificates

**Statement.** The 11 records in `results.json records.records` have the
declared block degrees `n_i`, certified by exact finite arithmetic:

| record | group | order `d` | blocks `n_i` | centre dim | `sum n_i^2` |
|---|---|---:|---|---:|---:|
| `V4_trivial` | `F_2^2`, trivial | 4 | `1,1,1,1` | 4 | 4 |
| `V4_pauli` | `F_2^2`, rank-2 | 4 | `2` | 1 | 4 |
| `s3_trivial` | `S_3` | 6 | `1,1,2` | 3 | 6 |
| `Z2_3_trivial` | `F_2^3`, trivial | 8 | `1^8` | 8 | 8 |
| `Z2_3_pauli` | `F_2^3`, rank-2 | 8 | `2,2` | 2 | 8 |
| `d4_trivial` | `D_4` | 8 | `1,1,1,1,2` | 5 | 8 |
| `q8_trivial` | `Q_8` | 8 | `1,1,1,1,2` | 5 | 8 |
| `a4_trivial` | `A_4` | 12 | `1,1,1,3` | 4 | 12 |
| `F2_4_trivial` | `F_2^4`, trivial | 16 | `1^16` | 16 | 16 |
| `F2_4_k1` | `F_2^4`, rank-2 | 16 | `2,2,2,2` | 4 | 16 |
| `F2_4_k2` | `F_2^4`, rank-4 | 16 | `4` | 1 | 16 |

*Proof/certificates.* For the `F_2^r` cocycles
`alpha(a,b)=(-1)^{sum_t a_{q_t} b_{p_t}}` (`pairs p<q`) we build explicit
rational projective matrices as Kronecker products of `X^{a_p} Z^{a_q}`
Pauli factors on each symplectic pair, tensored with all radical characters.
For `S_3` and `D_4` we build all rational irreducibles (1-dimensional
characters plus the rational standard representation).  For `Q_8` the
2-dimensional irrep is quaternionic and is realized over `Q(i)` by
`A=[[0,1],[-1,0]]`, `B=[[0,i],[i,0]]` (`A^2=B^2=-1`, `AB=-BA`); centre
dimension 5 and commutator subgroup size 2 (index 4) explain the four
1-dimensional blocks and one 2-dimensional block.  For `A_4` the rational
3-dimensional standard representation on `{sum v_i =0} subset Q^4` plus
centre dimension 4 and commutator subgroup size 4 (index 3) explain three
1-dimensional blocks and one 3-dimensional block.  Every record verifies:
group associativity/identity/inverses on all triples; cocycle normality, unit
modulus and cocycle identity on all triples; homomorphism equations
`rho(g)rho(h)=alpha(g,h)rho(gh)` for all pairs; `sum n_i^2=d`; centre
dimension `= #blocks`; and for single-field rational records the block-diagonal
span rank is exactly `d` (so the twisted algebra is isomorphic to
`direct_sum M_{n_i}` by Artin–Wedderburn).

---

## 3. Theorem 2 — tensor-product identities and exact rank of `T_{G,alpha}`

**(a) Product identity.** For finite `(G,alpha),(H,beta)`,
`A_{G,alpha} tensor A_{H,beta} = A_{GxH, alpha x beta}` and
`T_{G,alpha} tensor T_{H,beta} = T_{GxH, alpha x beta}` coefficient-wise
(product group coordinates concatenated; inverse coordinatewise).  Exact
checks (`results.json tensor_products`): `V4_trivial x V4_pauli` and
`V4_pauli x V4_pauli` equal the `F_2^4` `k1` and `k2` records exactly.

**(b) 4-party rank squeeze.** For every group record
`T_{G,alpha} = sum_{g,h} alpha(g,h)|g,h,gh,(gh)^{-1}>` has support `d^2`
(the pairs `(g,h)` give distinct 4-tuples) and the crossing cut
`{0,2}|{1,3}` flattening is a weighted permutation matrix of rank `d^2`
(rows `(g,gh)` determine `h`, columns `(h,(gh)^{-1})` determine `g`).
Therefore `support >= R >= Rbar >= flattening rank` gives
`R = Rbar = d^2`.  Together with the maximum-cut gauge spectral point value
`d^2` and `R~ <= R`, we get `R~ = d^2` exactly.  Exact profiles
`[d,d,d^2,d,d^2,d,d]` and rank squeeze are checked for all records of order
`<= 8`.

---

## 4. Theorem 3 — exact asymptotic endpoints of twisted group-algebra tensors

Let `A = A_{G,alpha}` with `C^alpha[G] ~= direct_sum_i M_{n_i}` and
`d = sum_i n_i^2 = |G|`.  Then

```
Q~(A) = d,        R~(A) = sum_i n_i^omega,
Delta(A) = [d, sum_i n_i^omega],
Q~(A^{tensor k}) = d^k,   R~(A^{tensor k}) = (sum_i n_i^omega)^k.
```

*Proof.* (i) `Q~(M_n)=n^2` (WZ25 Theorem 4.22).  For every spectral point
`phi`, additivity under direct sum gives
`phi(A) = sum_i phi(M_{n_i}) >= sum_i Q~(M_{n_i}) = d`; hence
`Q~(A) = min_phi phi(A) >= d`.  The uniform singleton quantum functional is
a universal spectral point (CVZ Theorem 3.30/Corollary 3.31) and takes value
`d` on the balanced tensor `A` (flat profile `[d,d,d]`, local dimension `d`),
so `Q~(A) <= d` and equality holds.  (ii) `R~(M_n) = n^omega` follows from
`R~(M_2)=2^omega`, WZ25 Lemma 4.14 `phi(MM_n)=phi(MM_2)^{log_2 n}` and
spectral duality (max of `phi(MM_2)^{log_2 n}` is `(2^omega)^{log_2 n}=n^omega`).
By Strassen's direct-sum theorem for asymptotic rank (WZ25 Theorem 4.13),
`R~(direct_sum_i M_{n_i}) = sum_i n_i^omega`.  (iii) `A^{tensor k}` has
Wedderburn blocks all `k`-fold products `n_{i_1}...n_{i_k}`, so
`Q~ = sum over tuples of (prod n)^2 = d^k` and
`R~ = sum over tuples of (prod n)^omega = (sum_i n_i^omega)^k`.  (iv) For
direct sums `direct_sum_j A_j` with each `A_j` balanced local dimension
`d_j`, the uniform singleton quantum functional is additive and takes value
`sum_j d_j`, while superadditivity of `Q~` follows from
`min_phi phi(direct_sum) >= sum min_phi phi`; hence
`Q~(direct_sum_j A_j)=sum_j d_j` exactly.  `R~` direct-sum additivity is
WZ25 Theorem 4.13.  ∎

Exact symbolic endpoint forms for the certified records:

| record | `Q~` | `R~` | `GR_C = Qbar_C` |
|---|---:|---|---:|
| `V4_trivial` | 4 | `4` | 4 |
| `V4_pauli` | 4 | `2^omega` | 3 |
| `s3_trivial` | 6 | `2+2^omega` | 5 |
| `Z2_3_trivial` | 8 | `8` | 8 |
| `Z2_3_pauli` | 8 | `2*2^omega` | 6 |
| `d4_trivial` | 8 | `4+2^omega` | 7 |
| `q8_trivial` | 8 | `4+2^omega` | 7 |
| `a4_trivial` | 12 | `3+3^omega` | 10 |
| `F2_4_trivial` | 16 | `16` | 16 |
| `F2_4_k1` | 16 | `4*2^omega` | 12 |
| `F2_4_k2` | 16 | `4^omega` | 12 |

All records with a block `>=2` have `R~(A) > d` iff `omega > 2`; at
`omega=2` every value equals `d`.

---

## 5. Theorem 4 — exact single-copy rank records and windows

*Statement.* Let `A = direct_sum_i M_{n_i}` with `dim A = d`, `t = #blocks`.

- **Alder–Strassen lower bound** (Alder–Strassen 1981):
  `R(A) >= 2d - t`.
- **Upper via blocks**: `R(A) <= sum_i R(M_{n_i})`, with `R(M_1)=1`,
  `R(M_2)<=7` (explicit Strassen 7-term certificate verified exactly in
  `core.verify_strassen_7_terms`), and naive `R(M_n)<=n^3` from the support
  expansion (`27` for `n=3`, `64` for `n=4`).
- **Exactness.** If all `n_i in {1,2}`, then
  `sum_i R(M_{n_i}) = #1 + 7 #2 = 2d - t`, so `R(A)=2d-t` exactly.
  Values: `V4_trivial 4`, `V4_pauli 7`, `s3_trivial 9`, `d4_trivial 11`,
  `q8_trivial 11`, `Z2_3_trivial 8`, `Z2_3_pauli 14`, `F2_4_trivial 16`,
  `F2_4_k1 28`.
- **Windows.** `a4_trivial [1,1,1,3]`: own `[20,30]`, cited-sibling sharpened
  `[20,26]` using the committed `round18_mm_frontier2` 23-term `M_3` upper
  bound (read as text; not re-proved here).  `F2_4_k2 = M_4`: own `[31,64]`,
  cited-sibling `[31,48]` using its rational 48-term certificate.
- Single-copy rank gaps are unconditional on all noncommutative-block records
  `R(A)>=d+1` (e.g. `M_2: 7>4`, `S_3: 9>6`, `D_4/Q_8: 11>8`, `M_2^2: 14>8`,
  `M_2^4: 28>16`).  `Alder–Strassen` full text was not fetched (403); the
  bound is quoted via search metadata and the SIAM minimal-rank paper.

---

## 6. Theorem 5 — exact C-border-subrank and geometric-rank formula

**Statement.** Over `C`, with `A=A_{G,alpha} ~ GL direct_sum_i M_{n_i}`:

```
Qbar(A) = GR(A) = sum_i ceil(3 n_i^2 / 4).
```

Moreover `Qbar(A) = GR(A) < Q~(A) = d` whenever some `n_i >= 2`; if all
`n_i=1` all three equal `d`.

*Proof.* (i) `GR` is GL-invariant and additive under direct sum (KMZ
Section 1.4: monotone under restriction, additive under direct sum, 1 on the
trivial tensor).  For `M_n=<n,n,n>`, KMZ Theorem 3 gives
`GR(M_n)=ceil(3n^2/4)`.  Hence `GR(A)=sum_i ceil(3n_i^2/4)`.
(ii) Over `C`, `Qbar(T) <= GR(T)` (KMZ Theorem 2).  If `T` degenerates to
`<a>` and `S` degenerates to `<b>`, then `T direct_sum S` degenerates to
`<a> direct_sum <b> = <a+b>` (the direct sum of two diagonal tensors in
disjoint bases is a diagonal tensor in the union basis), so `Qbar` is
superadditive under direct sum.  With `Qbar(M_n)=ceil(3n^2/4)` (KMZ
Theorem 3) we get
`sum_i ceil(3n_i^2/4) = sum_i Qbar(M_{n_i}) <= Qbar(A) <= GR(A) = sum_i
ceil(3n_i^2/4)`, hence equality.  (iii) Strictness: `ceil(3n^2/4) <= n^2-1`
for every integer `n>=2` (checked: `n=2` gives `3=3`; for `n=2m`,
`3m^2<=4m^2-1`; for `n=2m+1>=3`,
`3m^2+3m+1<=4m^2+4m`), and `ceil(3*1/4)=1`.  Summing gives
`GR(A) <= d - #{i:n_i>=2} < d` if any `n_i>=2`.  ∎

Thus every noncommutative twisted group algebra gives an exact strict chain
`Q(A) <= Qbar_C(A) = GR_C(A) < Q~(A) = d <= R~(A)`; over `Q` only
`Q <= Qbar_Q <= GR_C` is recorded.

---

## 7. Theorem 6 — asymptotic geometric-rank rates and order-16 blindness

**Statement.** Define `gamma(T)=lim_k GR(T^{tensor k})^{1/k}` whenever the
limit exists.  Then over `C`:

1. `gamma(M_n)=n^2=Q~(M_n)` for every `n>=1`, with exact
   `GR(M_n^{tensor k})=GR(M_{n^k})=ceil(3 n^{2k}/4)`.
   In particular `GR(M_2^{tensor k})=3*4^{k-1}` for all `k>=1`.
2. For `A=A_{G,alpha}` with blocks `n_i`,
   `GR(A^{tensor k}) = sum_{tuples (i_1..i_k)} ceil(3 (prod_t n_{i_t})^2 / 4)`
   and `(3/4)d^k <= GR(A^{tensor k}) <= (3/4)d^k + t^k`; hence
   `gamma(A)=d=Q~(A)`.
3. The same formulas hold for the border subrank `Qbar` over `C` by Theorem 5
   applied to `A^{tensor k}`; so the asymptotic border-subrank rate also
   equals `Q~`.
4. **Order-16 blindness.** `A_{F2^4,k1}` has `4` blocks of size `2`, so its
   `k`-th power has `4^k` blocks of size `2^k` and
   `GR = 4^k * ceil(3*4^k/4) = 3*4^{2k-1}`.  `A_{F2^4,k2}=M_4` has
   `M_4^{tensor k}=M_{4^k}` and `GR=ceil(3*16^k/4)=3*4^{2k-1}`.  Hence
   `GR_C(A_{F2^4,k1}^{tensor k}) = GR_C(M_{4^k})` for every `k>=1` (checked
   exactly `k=1,2,3`), although `R~` values are `4^k * 2^{k omega}` and
   `4^{k omega}` and differ iff `omega>2`.

*Proof.* Direct from KMZ Theorem 3, block product multiset of tensor powers,
and the ceiling sandwich: `GR <= (3/4) sum prod^2 + t^k = (3/4) d^k + t^k`,
`GR >= (3/4)d^k`; taking `k`-th roots gives `lim = d`.  For `M_n`,
`ceil(3n^{2k}/4)^{1/k} -> n^2`.  ∎

---

## 8. Theorem 7 — rectangular KMZ arithmetic and equality ledger

For `M_{b,a,c}` (`= <b,a,c>` in KMZ notation, leg dims `(ba,ac,cb)`), let
`e<=h<=l` be the sorted matrix dimensions.  KMZ Theorem 3 gives over `C`

```
Qbar(M_{b,a,c}) = GR(M_{b,a,c}) =
    eh - floor((e+h-l)^2/4)   if e+h >= l,
    eh                        if e+h < l.
```

The lane implements this formula in exact integers and computes all 64
formats in `[1..4]^3` (`results.json rectangular_kmz.formats`).  Checks:
`ceil(3m^2/4)` agrees with the sorted formula for `m=1..6`
(`1,3,7,12,19,27`); all 37 formats with a unit matrix dimension have
`Qbar=GR=min` of the two non-unit matrix dimensions when exactly one entry
is 1, and `1` when at least two entries are 1 (e.g. `(1,1,c)` has leg0
dimension 1, so `<q>_3` forces `q<=1`).  Combined with the cited committed
sibling single-copy `Q` table (read as text only): `M_2 2<3`, `M_3 6<7`,
`M_4 9<12`, `(2,2,3) 3<4`, `(2,3,3) 4<5`, `(2,3,4) 4<6`, `(2,4,4) 5<6`,
`(3,3,4) 6<8`, equality at `(2,2,4) 4=4` and on all min-dim-1 formats;
the cited open `(3,4,4)` window `[7,8]` lies below `Qbar=10`.

---

## 9. Theorem 8 — unconditional asymptotic chains and `omega` thresholds

Let `phi` be any universal spectral point.  Since `Q~(M_2)=4` (WZ25
Theorem 4.22), `phi(M_2) >= 4`.  Since `phi` is additive under direct sums
and multiplicative under tensor products:

- `8 <= 4 + phi(M_2)` and `4 + phi(M_2) <= 2 phi(M_2)` (as `4 <= phi(M_2)`),
  so `phi(Delta_8) <= phi(C^4 direct_sum M_2) <= phi(M_2^{oplus 2})` for all
  `phi`.  By spectral duality (CVZ Proposition 1.6 / asymptotic preorder
  characterization) this gives the **unconditional** chain
  `Delta_8 <~ C^4 direct_sum M_2 <~ M_2^{oplus 2}`.
- `16 <= 4 phi(M_2)` and `4 phi(M_2) <= phi(M_2)^2` (again `4<=phi(M_2)`),
  using `M_2 tensor M_2 = M_4` (exact identity verified) and
  `phi(M_2^{oplus 4})=4 phi(M_2)`, `phi(M_4)=phi(M_2)^2`; hence
  `Delta_16 <~ M_2^{oplus 4} <~ M_4` unconditionally.
- `Delta_4 <~ M_2 <~ M_4` similarly (`4 <= phi(M_2) <= phi(M_2)^2`).

Endpoints: `Delta_d` has `Q~=R~=d`; `C^4 direct_sum M_2` has
`Q~=8`, `R~=4+2^omega`; `M_2^{oplus 2}` has `Q~=8`, `R~=2*2^omega`;
`M_2^{oplus 4}` has `Q~=16`, `R~=4*2^omega`; `M_4` has `Q~=16`,
`R~=4^omega`.  All members of the order-8 chain share the complete labelled
flat profile `[8,8,8]`, and all members of the order-16 chain share
`[16,16,16]` (group-algebra profile theorem plus exact checks for the
`F_2^4` records).  Difference polynomials in `x=2^omega` (exact integer
arithmetic):

| difference | polynomial `p(x)` | `p(4)` | sign for `x>4` |
|---|---|---:|---|
| `R~(M_2)-R~(Delta_4)` | `x-4` | 0 | `>0` |
| `R~(C^4+M_2)-R~(Delta_8)` | `x-4` | 0 | `>0` |
| `R~(M_2^2)-R~(C^4+M_2)` | `x-4` | 0 | `>0` |
| `R~(M_2^4)-R~(Delta_16)` | `4x-16` | 0 | `>0` |
| `R~(M_4)-R~(M_2^4)` | `x^2-4x` | 0 | `>0` |

Thus the three classes in each chain are strictly ordered iff `omega>2`,
and collapse to `Delta_d` at `omega=2`.  The `A_4` comparison
`R~=3+3^omega > 12` is also equivalent to `omega>2` (`3^omega>9=3^2`), as
is `S_3`: `2+2^omega>6` (`2^omega>4`).

---

## 10. Theorem 9 — matched-pair interval ledger and conditional equivalences

Exact own checks: all 11 certified group-algebra tensors have complete flat
profile `[d,d,d]` and are balanced (`results.json matched_pair_ledger
.profile_check`); `M_2` and `M_3` have flat profile `[4,4,4]`, `[9,9,9]`.
Hence `Delta_d` and `A_{G,alpha}` are matched complete-bipartite-spectrum
pairs for every certified record with `d=|G|`.  The declared ledger
(`results.json matched_pair_ledger.ledger`) covers:

- `Delta_4/M_2`: `Q~=4/4`, `R~=4/2^omega`; separator iff `omega>2`.
- `Delta_{n^2}/M_n` (`n=3,4,5`): `Q~=n^2/n^2`, `R~=n^2/n^omega`
  (using `R~(M_n)=n^omega` from WZ25 Lemma 4.14 + duality); separator iff
  `omega>2`.
- `Delta_d/A_{G,alpha}` (certified records): `Q~=d/d`, `R~=d/sum n_i^omega`;
  separator iff `omega>2` if some `n_i>=2`, none if all `n_i=1`
  (GL-equivalent to `<d>_3`).
- Order-16 matched triple `Delta_16 / M_2^{oplus 4} / M_4`; order-8
  asymptotic chain `Delta_8 / C^4+M_2 / M_2^{oplus 2}` (NOT a matched
  triple in Wedderburn basis: C^4+M_2 singleton spectrum {1/12 x4,1/6 x4}).
- 4-party `OA_plus/OA_minus` and `T_trivial/T_pauli`: matched profiles cited
  from committed sibling text; exact `R~=16` (support and max cut rank 16 in
  the committed profiles), `Q~` intervals `[3,4]` and `[sqrt(5),4]` cited
  from siblings.  No separator and no omega implication is claimed.
- `K_4` single tensor: `Q~=4`, `R~=16` cited sibling, not a pair.

**No certified disjoint interval.** Every row either has equal exact intervals
or shares `Q~` with an open/conditional `R~` endpoint; `certified_disjoint_
interval = false` for all rows.

**Conditional equivalence theorem.** For `A=A_{G,alpha}` with some block
`n_i>=2`: a universal spectral separator from `Delta_d` exists iff
`R~(A)>d`, i.e. iff `sum n_i^omega > d`, i.e. iff `omega>2` (since each
`n_i^omega >= n_i^2` with equality iff `omega=2` or `n_i=1`).  For the
power-of-two chains the polynomial comparisons give the same equivalence.
No proof of `omega>2` is given or claimed.

---

## 11. Theorem 10 — padding correction (honest negative / sibling discrepancy)

**Statement.** Let `T` be a nonzero `k`-party tensor and let `T_pad` be the
`(k+1)`-party tensor obtained by appending a 1-dimensional party with label 0
(coefficients unchanged).  Then, under the arity-`k` definitions of
restriction, `Q~` and universal spectral points used by CVZ and by the
committed lanes:

1. The gauge spectral point on the padding party has flattening rank 1
   (the flattening matrix is `1 x D` and nonzero), so
   `Q~(T_pad) <= 1`; since `T_pad != 0`, `Q~(T_pad) = 1`.  For the same
   reason `Q((T_pad)^{tensor n}) = 1` for every `n>=1`, hence
   `Q~(T_pad)=1`.
2. `R(T_pad) = R(T)` and `Rbar(T_pad)=Rbar(T)`: a rank decomposition of `T`
   pads to one of `T_pad` (append `e_0` to every rank-one factor), and a rank
   decomposition of `T_pad` restricts to one of `T` (the padding coordinate
   is a nonzero scalar); border rank follows by taking limits.  Hence
   `R~(T_pad)=R~(T)`.
3. Therefore `Delta(T_pad) = [1, R~(T)]`.

Exact certificate (`results.json padding_correction.padding_report`):
`M_2 padded` and `Delta_4 padded` both have profile ranks
`[4,4,4,1,4,4,4]` on the canonical 4-party masks `[1,3,5,7,9,11,13]`, with
the padding-party cut (`mask 7`, isolating the 1-dimensional party) of exact
rank `1`; the padding-party rank equals `1` for both.

**Consequence for committed sibling text.** `round18_mm_connection`
Theorem 8 states `Delta(M_2 tensor <1>)=[4,2^omega]` and
`Delta(Delta_4 tensor <1>)=[4,4]` and that every spectral point satisfies
`phi(T tensor <1>)=phi(T)`.  These values are incompatible with its own
recorded profile `[4,4,4,1,4,4,4]`: the gauge point on the 1-dimensional
party is a universal spectral point with value 1, so `Q~=1` for both padded
tensors.  The corrected endpoints are `Delta(M_2 padded)=[1,2^omega]` and
`Delta(Delta_4 padded)=[1,4]`.  The sibling's separation-iff-`omega>2`
conclusion actually survives: if `omega>2`,
`R~(M_2 padded)=2^omega > 4 = R~(Delta_4 padded)`, so a spectral point
attaining the maximum separates; conversely if `omega=2`, then
`Q~(M_2)=R~(M_2)=4=Q~(Delta_4)=R~(Delta_4)` forces every 3-party spectral
point to take value 4 on both, so `M_2` and `Delta_4` are asymptotically
equivalent; padding commutes with tensor powers
(`(T_pad)^{tensor n}=(T^{tensor n})_pad`) and restriction monotonicity then
forces equal values `phi(M_2 padded)=phi(Delta_4 padded)` for every 4-party
spectral point, so no separator exists.  Only the endpoint values are
corrected.  No sibling file was edited; this is recorded as a scoped
discrepancy under the arity-`k` definitions.

---

## 12. Geometric-rank blindness of the order-16 pair (Theorem 11)

The two matched order-16 group tensors `A_{F2^4,k1}` (blocks `[2,2,2,2]`)
and `A_{F2^4,k2}=M_4` (block `[4]`) satisfy, for every `k>=1`,

```
GR_C(A_{F2^4,k1}^{tensor k}) = 4^k * ceil(3 * 4^k / 4) = 3 * 4^{2k-1}
                             = ceil(3 * 16^k / 4)
                             = GR_C(M_{4^k}),
```

while `Q~(both)=16` and `R~(A_{F2^4,k1})=4*2^omega`,
`R~(M_4)=4^omega`.  Hence no geometric rank or border subrank value at any
tensor power separates these two matched tensors over `C`; their asymptotic
rank separation is exactly the `omega>2` threshold.  (Over `Q`, only
`Q <= Qbar_Q <= GR_C` is available.)

---

## 13. Honest negatives, open ledger and residual risks

**Honest negatives.**

1. No proof of `omega>2`; no unconditional universal spectral separator for
   any matched complete-bipartite-spectrum pair is constructed.
2. Exact `Q~` of the 4-party group-basis tensors `T_{G,alpha}` is not
   determined; the natural padding/slice projection gives only the trivial
   gauge lower bound 1 once the full arity is kept.  Exact `Q~` of
   `OA±`/`T_trivial/T_pauli` remains open inside the cited intervals.
3. Exact single-copy `R(M_3)` and `R(M_4)` remain open; our own windows use
   the naive `n^3` upper bounds (`27`, `64`); `23`/`48` are cited committed
   sibling upper bounds only.  Exact `Qbar` over `Q` remains open.
4. The geometric-rank and border-subrank formulas are over `C` (KMZ); over
   `Q` only the interval `Q <= Qbar_Q <= GR_C` is available.
5. The `A_4` `[1,1,1,3]` certificate uses centre dimension + commutator
   index + one rational 3-dimensional irrep rather than a full block-diagonal
   span rank over one field; `Q_8` uses the exact `Q(i)` quaternionic
   representation for the same reason.  Both are standard finite
   representation theory facts, made explicit.
6. The padding correction is based on the arity-`k` definitions of CVZ and
   the committed lanes; under a different global tensor-network definition
   the sibling statement could be interpreted differently.  No edit is made
   to any sibling.
7. Bounded computations (11 records, order `<=16`, powers `k<=4`, 64
   rectangular formats) certify finite facts only; the asymptotic statements
   are symbolic proofs or cited theorems.

**Open problems.** `omega=2` versus `omega>2`; exact `Q~(T_{G,alpha})` for
4-party group-basis tensors; exact `Q` on `OA±` and the twisted 4-party pair;
exact `R(M_3)`, `R(M_4)` and `Qbar` over `Q`; whether any matched
complete-bipartite-spectrum pair can have provably disjoint `[Q~,R~]`
intervals.

**Residual risks.** (i) KMZ Theorems 2/3 and direct-sum additivity of `GR`
are cited from the fetched PDF, not re-proved; (ii) Alder–Strassen 1981 full
text was not fetched (HTTP 403), the lower bound is quoted via search
metadata and the SIAM minimal-rank reference; (iii) superadditivity of border
subrank under direct sum is proved here but not delegated to a specific
published theorem; (iv) the order-16 all-power `GR` equality is symbolic
using the closed forms, with finite checks `k<=3`; (v) the padding
correction relies on arity-specific definitions; (vi) finite certificates
are not promoted to unbounded theorems.

---

## 14. Primary sources with exact versions, URLs, theorem labels

1. **KMZ20** — S. Kopparty, G. Moshkovitz, J. Zuiddam, *Geometric Rank of
   Tensors and Subrank of Matrix Multiplication*, Discrete Analysis 2023:1,
   25 pp., DOI `10.19086/da.73322`, arXiv:2002.09472v3 (26 Apr 2023), PDF
   <https://pure.uva.nl/ws/files/190689873/Geometric_Rank_of_Tensors_and_Subrank_of_Matrix_Multiplication.pdf>,
   fetched `my1095zmlgf51b`.  Used: §1.1 definition of `GR`; §1.4 basic
   properties (`GR` monotone under `<=`, additive under direct sum, 1 on
   `I_1`); **Theorem 2** `Qbar(T) <= GR(T)`; **Theorem 3** (body Theorem 6.1)
   `Qbar(<e,h,l>)=GR(<e,h,l>)` piecewise formula including the `e+h<l` branch
   `eh`.
2. **WZ25** — A. Wigderson, J. Zuiddam, *Asymptotic spectra: theory,
   applications and extensions*, author PDF dated August 5, 2025,
   <https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf>,
   fetched `my1096dtjvczr0`.  Used: **Theorem 4.13** (Direct sum theorem,
   Strassen [Str88]) `R~(direct_sum MM_{n_i}) = sum R~(MM_{n_i})`;
   **Lemma 4.14** `phi(MM_m)=phi(MM_2)^{log_2 m}`; **Theorem 4.22**
   (Strassen [Str87]) `Q~(MM_m)=m^2`.
3. **CVZ17/23** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in
   the asymptotic spectrum of tensors*, STOC 2018 pp. 289–296, DOI
   `10.1145/3188745.3188766`; J. Amer. Math. Soc. 36(1) (2023) 31–79, DOI
   `10.1090/jams/996`; arXiv:1709.07851v3, fetched `my10bacqifz9ld`.  Used:
   **Example 1.4** (gauge points: flattening ranks are universal spectral
   points); **Proposition 1.6** (`Q~=min_phi phi`, `R~=max_phi phi`);
   **Remark 1.7** (`Q~`, `R~` not multiplicative); Theorem 3.30/Corollary
   3.31 (singleton quantum functionals are universal spectral points).
4. **AS81** — A. Alder, V. Strassen, *On the algorithmic complexity of
   associative algebras*, Theoret. Comput. Sci. 15(2) (1981) 201–211, DOI
   `10.1016/0304-3975(81)90070-0`,
   <https://www.sciencedirect.com/science/article/pii/0304397581900700>.
   Fetch returned HTTP 403; bound `R(A) >= 2 dim A - t(A)` confirmed via
   `web_search` response `my10bjb5pd657d` and SIAM paper *A Complete
   Characterization of the Algebras of Minimal Bilinear Complexity*
   (<https://epubs.siam.org/doi/10.1137/S0097539703438277>).  Caveat recorded.
5. **VVWXZ24** — V. Vassilevska Williams, Y. Xu, Z. Xu, R. Zhou, *New Bounds
   for Matrix Multiplication: from Alpha to Omega*, SODA 2024 pp. 3792–3835,
   DOI `10.1137/1.9781611977912.134`, arXiv:2307.07970v2.  Abstract:
   `omega <= 2.371552`, `alpha >= 0.321334`; fetched via search
   `my10bjb5pd657d`.
6. **STR69** — V. Strassen, *Gaussian elimination is not optimal*, Numer.
   Math. 13 (1969) 354–356, DOI `10.1007/BF02165411`.  Seven-product
   decomposition of `M_2`, rebuilt and verified coefficient-wise in
   `core.strassen_7_terms`.
7. **VZ26** — P. Vrana, J. Zuiddam, *The asymptotic spectrum of tensors is
   connected*, arXiv:2611.34664v1 (25 Nov 2026), unrefereed preprint.
   Context only for the interval notation `Delta(T)=[Q~(T),R~(T)]`; not used
   in any main proof.
8. **Committed sibling lanes read only as text/JSON/TSV, never imported or
   edited:** `round18_mm_connection` (padding Theorem 8 discrepancy),
   `round18_mm_audit`, `round18_mm_rank_sandwich` (rectangular `Q` table,
   quadratic bound, `M_3`/`M_4` cited ranks), `round18_mm_decouple`,
   `round18_mm_frontier2` (cited 23-term and 48-term `M_3`/`M_4` rank upper
   bounds), `round18_algebraic_asymptotic` (`Q~(A)=|G|`, `R~` formula,
   `T_{G,alpha}` profiles), `round17_k4_subrank`, `round17_balcon`,
   `round17_endpoint_exact`.

**Bounded novelty comparison (no priority).** Wedderburn decomposition of
twisted group algebras, `Q~(MM_m)=m^2`, `R~(MM_m)=m^omega`, Strassen
direct-sum theorem, Alder–Strassen rank bound, KMZ border-subrank/geometric-
rank formula and the gauge/quantum spectral points are all prior literature
or committed sibling results.  This lane contributes: (i) exact certified
Wedderburn/projective-representation records for 11 group/cocycle pairs
including `S_3, D_4, Q_8, A_4`; (ii) exact power/direct-sum/product endpoint
laws for the twisted group-algebra family; (iii) exact rank values for all
records whose blocks are 1 or 2 via the self-contained Strassen 7-term
certificate plus cited Alder–Strassen; (iv) exact C-border-subrank and
geometric-rank formula `sum ceil(3n_i^2/4)` with strict gap chain and
asymptotic-rate recovery of `Q~`; (v) exact all-power geometric-rank
blindness of the order-16 matched pair; (vi) unconditional order-8/order-16
asymptotic chains with exact `omega>2` thresholds; (vii) a rigorous scoped
padding correction (`Q~(T_pad)=1`, `R~` unchanged) to the committed padding
endpoint values.

---

## 15. Deterministic reproduction and tests

`python3 -m experiments.round18_mm_asymptotic2.run_all` writes canonical
sorted `data/results.json` (integers/bools/strings/lists/dicts only; no
floats, no `Fraction(` text) and `manifest.json` with SHA-256 of
`results.json`, all six owned source files (`__init__.py`, `core.py`,
`sections.py`, `run_all.py`, `notes.md`, `claims.tsv`) and
`tests/test_round18_mm_asymptotic2.py`.  Runner runtime is about 2 s.

`tests/test_round18_mm_asymptotic2.py` checks: schema/prefix/owner/round/
lane, manifest hashes against committed files, deterministic rebuild
equality, claims ledger schema (9 columns, 14 claims, `R18MMAS2-` ids,
allowed statuses), AST/file hygiene (no floats, no RNG, no clock, no
third-party libraries, no sibling imports, no `Fraction(` in results), all
declared checks passing, and independent recomputation of: the 11 Wedderburn
records and group/cocycle axioms; product-group identities; `T` rank squeeze;
the exact endpoint forms and rank windows; the KMZ formula/rectangular
table/squares/min-dim-1 equality; the Strassen 7-term certificate; the
`omega` integer bracket; the chain difference polynomials and their signs
above `x=4`; padding ranks and corrected endpoints; order-16 GR blindness;
and the source/metadata/open-ledger records.  Bounded exact computations
certify finite facts only and are never promoted to asymptotic theorems.
