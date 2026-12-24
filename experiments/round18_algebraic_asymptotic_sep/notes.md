# Round-18 Wave-11 lane `round18_algebraic_asymptotic_sep` — standard asymptotic restriction and degeneration classes of matched-profile / group-basis tensors

Owner `round18-algebraic-asymptotic-sep` · round 18 · goal `my0rmxio-n1hkoc` ·
claim prefix `R18AAS-` · directory `experiments/round18_algebraic_asymptotic_sep/` ·
test file `tests/test_round18_algebraic_asymptotic_sep.py` · base commit `a597269`.

Commands:

```bash
python3 -m experiments.round18_algebraic_asymptotic_sep.run_all
python3 -m pytest -q tests/test_round18_algebraic_asymptotic_sep.py
```

Owned paths only: `experiments/round18_algebraic_asymptotic_sep/**` and
`tests/test_round18_algebraic_asymptotic_sep.py`.  Committed sibling lanes and
root documents are read at most as committed text (`notes.md`, `claims.tsv`,
`data/results.json`), never imported, executed or edited.

All central arithmetic is exact: Python `int` and `fractions.Fraction` over `Q`,
pairs over `Q(i)` (`a + b i`, `i^2 = -1`) and pairs over `Q(zeta_3)`
(`a + b zeta`, `zeta^2 = -1 - zeta`), and GF(2) bit masks for `F_2^r` cocycles.
There is **no floating point, no randomness, no wall clock, no third-party
library and no sibling-lane import** in `__init__.py`, `core.py`, `sections.py`,
`run_all.py`, `data/results.json` or `manifest.json`.  Bounded finite
computations carry declared caps (`data/results.json.checks.C01` `caps`) and
certify finite facts only; no finite computation is promoted to an unbounded or
asymptotic theorem.  No `omega > 2`, priority or novelty claim is made.

**Startup primary-literature verification (executed before lane files were
finalised).**  `web_search` response ids **`my10lzic2gp3k7`** and
**`my10p4olz6mhw8`**; `fetch_content` response ids **`my10lhrk8h13ed`**
(abstracts), **`my10m67s1zt38v`** (CVZ arXiv:1709.07851v3 full PDF via
pure.uva.nl and arXiv:2503.22633 HTML), **`my10ovx6k0hcy5`** (Wigderson–Zuiddam
2025 survey PDF).  One answer-mode fetch returned an empty model response and
is recorded as failed; the CVZ full text was re-fetched via PDF/extraction.
Exact versions, URLs, theorem labels and response ids are in
`data/results.json.checks.C12.result.sources` and Section 11.

Status labels: **proved** (exact argument and/or certificate in this lane),
**independently reproduced** (recomputed exact certificate agreeing with a
committed sibling or a cited theorem value), **conditional** (explicit cited
external premiss), **refuted** (exact counterexample), **negative**, **open**.

---

## 0. Short verdict

1. **The matched family and all finite certificates are reconstructed
   independently.**  All 12 declared group/cocycle records (`C_4`, `F_2^2`
   trivial/Pauli, `F_2^3` trivial/k1, `D_4`, `Q_8`, `F_2^4` trivial/k1/k2,
   `Z_3^2` trivial/nondeg) satisfy the exact group/cocycle axioms (0
   violations); all 16 declared 4-party tensors (adding `OA_+/-`, `m0/m1`) have
   exact cut profiles; `15` matched pairs are enumerated (13 same-order group
   pairs + `OA_+/OA_-` + `m0/m1`).  Group records have flat profile
   `[d,d,d^2,d,d^2,d,d]` on masks `[1,3,5,7,9,11,13]`; `OA_+/-` have
   `[4,16,16,4,16,4,4]`; `m0/m1` have `[4,12,12,4,12,4,4]` non-flat with exact
   `2|2` eigenvalue distribution `2^4,1^8`.
2. **Exact slice-determinant block formula and factor-degree ledger.**
   For every group record the stratified slice pencil determinant
   `D_T(lambda) = det(M_lambda)` equals a probe-independent constant multiple
   of `prod_blocks det(rho_block(z))^{m}` (ratio `-1` for `C_4`, `F_2^2`
   Pauli, `D_4`, `Q_8`; `+1` otherwise, over `Q`, `Q(i)` and `Q(zeta_3)`);
   every 2-dimensional block determinant has symmetric matrix rank `4`
   (irreducible over `C`); the irreducible-factor-degree multiset and the
   perfect-power exponent / maximal-multiplicity pair `(e, m)` are:
   `{1:4}` (trivial `d=4`, `e=1,m=1`), `{2:2}` (Pauli, `e=2,m=2`),
   `{1:8}` (`F_2^3` trivial), `{2:4}` (`F_2^3` k1), `{1:4,2:2}`
   (`D_4/Q_8`, `e=1,m=2`), `{1:16}` (`F_2^4` trivial), `{2:8}` (`F_2^4` k1),
   `{4:4}` (`F_2^4` k2, `e=4,m=4`), `{1:9}` (`Z_3^2` trivial), `{3:3}`
   (`Z_3^2` nondeg, `e=3,m=3`).  No group record has an irreducible slice
   determinant.
3. **Exact all-`n` equal-copy (GL) separation.**  At power `n` uniform-block
   records have factor-degree set `{m^n}` and `D_4/Q_8` have
   `{1,2,...,2^n}` (verified at `n=1,2,3`, total degree `d^n`).  Hence `11` of
   the `13` same-order group pairs are separated for every `n` (including
   `F_2^4` k1 vs k2: `{4:64}` vs `{16:16}` at `n=2`); the only unseparated
   pairs are `(C_4 trivial, F_2^2 trivial)` and `(D_4, Q_8)`.  Exact power-2
   identities `T_{F_2^2,trivial}^{tensor 2} = T_{F_2^4,trivial}` and
   `T_{F_2^2,Pauli}^{tensor 2} = T_{F_2^4,k2}` are checked coefficient-wise on
   `256` support entries, with PT ranks `16 = 4^2` and `256 = 16^2`.
4. **Exact order-4 asymptotic bounds and a corrected padded-contraction
   no-go.**  For every finite group `G` of order `d` and normalised
   unit-modulus 2-cocycle `alpha`, `R~(T_{G,alpha})=d^2` exactly (support size
   and crossing `{0,2}|{1,3}` flattening rank are both `d^2` for all 12
   records and every tensor power), and `Q~(T_{G,alpha}) <= d` via the
   singleton gauge points `zeta^(i)(T)=dim V_i(T)=d` (CVZ Example 1.4,
   Proposition 1.6).  Hence `T_{G,alpha}` is **not** asymptotically
   restrictable to the 4-party diagonal `<d>_4` (`R~(T)=d^2>d=R~(<d>_4)`),
   while `<d>_4 <=_asympt T` is open (it would require `Q~(T)=d`).  Exact
   `Q~(T_{G,alpha})` remains **open in `[1,d]`**.  The padded contraction
   `A'=(I x I x I x all-ones)T = A_{G,alpha} (x) e_0` is an exact restriction
   of `T` (verified for all 12 records), but the 1-dimensional 4th party
   forces `A'` order-4 `<s>_4` subrank `1` (party-4 flattening rank `1`), so it
   gives **no** lower bound on `Q~(T)`.  The 3-party algebra value
   `Q~(A_{G,alpha})=sum_i m_i^2=d` does not transfer to the 4-party order-4
   `Q~`; this corrects an intermediate draft overclaim.
5. **GL invariants separate the non-group pairs at `n=1`.**  `OA_+/OA_-`:
   `I(OA_+)=96`, `det=+1`, `R(OA_+)=1/84934656` vs `I(OA_-)=48`, `det=-1`,
   `R(OA_-)=-1/5308416` (ratio `-16`); `m0/m1`: on cut `03|12` (mask `9`) the
   dual slice-space maxrank is exactly `3` for `m0` (common kernel dimension
   `1`) and exactly `2` for `m1` (common kernel dimension `2`); on cut
   `02|13` (mask `5`) both are `3`; on `01|23` both are `4`.  PT ranks:
   `OA_+ = OA_- = 16` (blind), `m0 = 14`, `m1 = 12`.  With full-rank singleton
   rigidity, `13` of the `15` matched pairs are single-copy
   restriction-incomparable; `11` are separated for all `n` (group pairs
   only), and all-`n` status of `OA_+/OA_-` and `m0/m1` is open.
6. **Full-rank singleton rigidity (Lemma AAS-1) and refuted sibling lemma.**
   For concise same-format tensors any single-copy restriction is a GL
   equivalence (exact rank argument; verified on all 16 concise tensors).  The
   sibling "balanced `1`-uniform rigidity" lemma is **refuted** by `GHZ_3`
   (balanced, fixed by `diag(1,2)`, `diag(1,1/2)`, `I`), and PT rank is
   **not** GL invariant (filter `diag(1,2,1,1)` on party 2 of
   `T_{F_2^2,trivial}` changes PT rank `4 -> 16`).  This lane never uses the
   refuted lemma.
7. **Directed same-format degeneration obstructions.**  Both perfect-power
   exponent `e` and maximal irreducible-factor multiplicity `m` cannot
   decrease in a GL-orbit limit (closed strata), and reducible homogeneous
   forms are closed (multiplication map on projective spaces is projective),
   so an irreducible target forces an irreducible source.  Over all `40`
   same-format ordered pairs among the `14` records with certified invariants
   (`12` group + `OA_+/-`), exactly `17` are obstructed: `11` among the `12`
   group records (reproducing all committed sibling obstructions) plus `6` new
   explicit obstructions into `OA_+/OA_-` (the three `d=4` group records are
   reducible, and `dim Mat_4` slice space gives the irreducible generic
   determinant `det_4`; `Pauli -> OA_+/-` is also obstructed by `e=2>1`).
   Unobstructed directions are not asserted realizable.
8. **Equal-copy vs `n+o(n)` asymptotic restriction are sharply separated.**
   Equal-copy (`S^{tensor n} <= T^{tensor n}`) is GL equivalence at power `n`
   by Lemma AAS-1; the determinant ledger settles `11/13` group pairs for all
   `n`.  Standard asymptotic restriction
   (`S^{tensor n} <= T^{tensor (n+o(n))}`, i.e. `T` asymptotically restricts
   to `S`; equivalently asymptotic degeneration, CVZ Remark 1.2) remains
   **open in both directions for all 15 matched pairs**: every constructive
   class-K value (gauge points, quantum functionals `F_theta`, asymptotic
   slice rank `= min_theta F_theta`), the exact `R~ = d^2` and the upper
   bound `Q~ <= d` agree inside every matched pair (exact `Q~` is open).
   Any spectral separation must be a non-class-K universal spectral point.
9. **Invalid contraction-transfer warning (refuted).**  The naive inference
   `T_S <=_{\rm asympt} T_T => A_S <=_{\rm asympt} A_T` by applying the same
   contraction to both sides is **not valid**: applying a local map to both
   sides of a restriction is not monotone.  Exact over-`Q` matrix witness:
   `T = diag(0,1,1)`, `S = (I+E_{02}) T` is a restriction of `T`, but with
   `C = diag(1,0,0)` we get `C T = 0` while `rank(C S) = 1`.  Thus the
   Wedderburn direct-sum asymptotics of `A_{G,\alpha}` cannot be transferred
   to the 4-party `T_{G,\alpha}` by this route.
10. **Negative findings preserved.**  `C_4 trivial` vs `F_2^2 trivial` and
    `D_4` vs `Q_8` are unseparated by every invariant computed here (identical
    factor patterns, PT ledger, class-K values, `R~`, the `Q~` upper bound);
    `OA_+/OA_-` are
    PT-blind; all group-basis tensors are slice-blind on crossing cuts
    (`02|13`, `03|12` slice space `= Mat_d`).

---

## 1. Definitions, fields, hypotheses, caps

Machine-readable in `data/results.json.checks.C01.result` (`definitions`,
`caps`) and `C12` (`sources`, `open_ledger`, `residual_risks`).

- Parties `[4]={0,1,2,3}`; canonical cuts contain party 0:
  `[1,3,5,7,9,11,13]`; all proper cuts `1..14`.
- `T_{G,alpha} = sum_{a,b in G} alpha(a,b)|a,b,a*b,a*b>` (support `d^2`);
  the inverse-output convention `|a,b,a*b,(a*b)^{-1}>` differs by the local
  permutation `g -> g^{-1}` on party 3, hence is GL equivalent.
- `A_{G,alpha} = sum_{a,b} alpha(a,b)|a,b,a*b>` (3-party multiplication tensor
  of the twisted group algebra `C^alpha[G]`).
- `OA_pm = sum_{i,j in GF(4)} (pm) |i,j,i+j,i*omega+j>` with the standard
  field `GF(4)` identity `omega^2=omega+1`; `OA_-` has phase `-1` at
  `(i,j)=(0,0)`.  `m0,m1` are the committed function-lift tensors with integer
  tuples `PHI_M0/SIGNS_M0, PHI_M1/SIGNS_M1` (recorded as committed data).
- **Balanced / concise / connected** as in siblings: singleton reduced states
  `I/d`; singleton flattening ranks `d`; every proper cut flattening rank `>1`.
- **Restriction** `S <= T` iff `S=(x_i A_i)T`; **GL equivalence** iff every
  `A_i` invertible; **asymptotic restriction** `S <=_asympt T` iff
  `S^{tensor n} <= T^{tensor (n+a(n))}`, `a(n) in o(n)` (CVZ).
- **Degeneration** `T D S`: `S` in closure of `GL^{times 4}.T`.  Restriction
  implies degeneration; asymptotically restriction and degeneration coincide
  (CVZ Remark 1.2).  Spectral points are monotone under degeneration (CVZ).
- **Universal spectral point**: normalised, restriction-monotone,
  tensor-multiplicative, direct-sum-additive (CVZ Sec. 1.1-1.2).  Gauge point
  `zeta^(i)(T)=dim V_i(T)` (active subspace; CVZ Example 1.4 / Strassen 1988
  Eq. 3.10).  `\widetilde Q = min_xi xi`, `\widetilde R = max_xi xi` (CVZ
  Proposition 1.6).  `\langle n\rangle_4` is the 4-party diagonal unit tensor.
- **Slice space** for partition `01|23`: `L(T)=span{M_c}`,
  `M_c[a,b]=alpha(a,b) delta_{a*b,c}`; `D_T(M)=det(M)` nonzero homogeneous
  degree-`d`; irreducible-factor-degree multiset is a `GL^4` invariant.
- **Relative / absolute GL invariants**: `I(T)=sum T_a T_b T_c T_d prod_k
  eps[a_k,b_k,c_k,d_k]` scales by `prod_k det(A_k)`; `R(T)=det(X_{01|23})/
  I(T)^4` is absolute `GL^4`-invariant where defined.
- **Dual slice space** `W^perp` (trace-orthogonal complement); `dim W^perp`,
  `maxrank(W^perp)` are `GL^4` invariants.
- **Fields**: `Q`, `Q(i)` (`C_4`, `D_4`, `Q_8` character/2-dim blocks),
  `Q(zeta_3)` (`Z_3^2` records); GF(2) bit masks for cocycles.  Asymptotic
  statements over `C` via cited CVZ/Strassen/Yamaguchi theorems.
- **Caps** (`C01`): 12 group records + 4 non-group; orders 4,8,9,16; max
  support 256; 14 cuts; Gram component blocks `<=16`; direct PT dim `<=64`
  (`d<=8`), abelian block formula for `d=9,16`; 3 determinant probes per
  record; 120 deterministic subspace combinations (plus up to 600 for an
  extra witness); minor polynomials only in `<=4` variables; power degree
  ledger `n in {1,2,3}`; power-2 support 256.

---

## 2. Exact profile and PT ledger (reproduced)

For all 12 group records: flat canonical ranks `[d,d,d^2,d,d^2,d,d]`,
balanced, concise, connected; all `14` labelled cuts flat.  `OA_+/-`:
`[4,16,16,4,16,4,4]` flat, balanced, concise, connected.  `m0/m1`:
`[4,12,12,4,12,4,4]`, balanced, concise, connected, **not** all-cuts-flat;
on `2|2` cuts exact unnormalised Gram eigenvalue distribution `2^4,1^8`.

Exact partial-transpose ranks (`rho_{01}` partial transpose on party 1):

| record | PT rank | method |
|---|---|---|
| `T_C4_trivial` | 4 | direct |
| `T_F2_2_trivial` | 4 | direct |
| `T_F2_2_pauli` | 16 | direct |
| `T_F2_3_trivial` | 8 | direct |
| `T_F2_3_k1` | 32 | direct |
| `T_D4_trivial`, `T_Q8_trivial` | 20 | direct |
| `T_F2_4_trivial` / `k1` / `k2` | 16 / 64 / 256 | abelian block formula `d^2/|R|` |
| `T_Z3_2_trivial` / `nondeg` | 9 / 81 | abelian block formula |
| `OA_plus`, `OA_minus` | 16, 16 | direct |
| `m0`, `m1` | 14, 12 | direct |

The abelian block formula `rank(P)=d^2/|R|`, `R=rad(beta)`,
`beta(a,b)=alpha(a,b) conj(alpha(b,a))`, is checked against direct exact ranks
for `C_4`, `F_2^2` trivial/Pauli, `F_2^3` trivial/k1 (all agree).  PT rank is a
local-unitary invariant only, not a GL invariant (explicit filter `4 -> 16`
certificate in `C07`).

---

## 3. Slice-determinant block formula and factor ledger (reproduced)

For every group record, exact block decompositions satisfy
`rho(a)rho(b)=alpha(a,b)rho(a*b)` on all `d^2` pairs (0 violations) and the
images of the group basis span `M_m` (`m^2`-dimensional, verified exactly).
The probe identity
`D_T(lambda) = c * prod_blocks det(sum_g lambda_g rho_block(g))^{m}`
holds at `3` deterministic probes (bases `2,3,5`) with a single probe-independent
constant `c`: `-1` for `C_4`, `F_2^2` Pauli, `D_4`, `Q_8`; `+1` otherwise
(over `Q`, `Q(i)`, `Q(zeta_3)`).  Every `2`-dimensional block determinant has
symmetric coefficient matrix rank `4` (irreducible quadratic over `C`).
`3x3` and `4x4` block determinants are generic determinants (block image spans
`M_3/M_4` and `m^2=d`), irreducible by the standard generic-determinant
theorem.  The resulting ledger is Section 0 item 2.  In particular `D_T` is
squarefree iff the twisted group algebra is commutative (`G` abelian trivial
cocycle); `D_4/Q_8` are not squares (`e=1`) but have `m=2`; `F_2^4` k2 is a
fourth power and `Z_3^2` nondeg a cube.

**All-`n` power ledger.**  `T^{tensor n}` has block multiset the `n`-fold
products of the base block sizes, and each block of size `m` contributes an
irreducible degree-`m` factor with multiplicity `m`; total degree is `d^n`
(verified `n=1,2,3`).  Uniform-block records have degree set `{m^n}`;
`D_4/Q_8` have `{1,...,2^n}`.  Consequences (`C05`):
`T_{F_2^2,trivial}^{tensor 2}=T_{F_2^4,trivial}` (support 256) and
`T_{F_2^2,Pauli}^{tensor 2}=T_{F_2^4,k2}` (support 256); `F_2^4` k1 vs k2 at
`n=2` have exact multisets `{4:64}` vs `{16:16}`.  `11` of `13` same-order
group pairs are separated for all `n`.

---

## 4. Order-4 asymptotic bounds and the corrected padded-contraction no-go

**Theorem AAS-3 (proved).**  For every finite group `G` of order `d` and
normalised unit-modulus 2-cocycle `alpha`:

1. `R~(T_{G,alpha}) = d^2` exactly.  Support size and the crossing
   `{0,2}|{1,3}` (mask `5`) flattening rank are both `d^2` for all `12`
   records and every power (`T^{tensor n}=T_{G^n,...}` has support and
   crossing rank `d^{2n}`), so exact rank = border rank = asymptotic rank
   `d^2`.
2. `Q~(T_{G,alpha}) <= d`.  `T` is concise, so every active subspace is full:
   `zeta^(i)(T)=dim V_i(T)=d`; by CVZ Proposition 1.6
   `Q~(T)=min_xi xi(T) <= zeta^(i)(T)=d` (equivalently the singleton
   flattening rank is `d`).
3. `T_{G,alpha}` is **not** asymptotically restrictable to the 4-party
   diagonal tensor `<d>_4`: `R~(T)=d^2 > d = R~(<d>_4)` and asymptotic
   restriction is spectral-monotone (CVZ Theorem 1.1).  The reverse direction
   `<d>_4 <=_asympt T` is **open** (it holds iff `Q~(T)=d`).

**Corrected padded-contraction no-go (proved; refutes an intermediate
overclaim).**  Let `M: V_3 -> C` be the all-ones covector `M(e_c)=1`.  The
exact identity `(I x I x I x M) T_{G,alpha} = A_{G,alpha}` padded with a
1-dimensional 4th party is verified for all `12` records (`C09`).  Hence the
padded tensor `A' = A_{G,alpha} (x) e_0` is a restriction of `T` in the
order-4 category.  However `A'` has a 1-dimensional 4th party, so its party-4
flattening rank is `1`; therefore its order-4 diagonal subrank is
`Q(A') = 1` (and asymptotically `Q~(A') = 1`, while `<1>_4 <= A'` because
the `(0,0,0,0)` coefficient is `alpha(0,0)=1`).  Restriction monotonicity
gives only `1 = Q~(A') <= Q~(T)`.  The 3-party algebra theorem
`Q~(A_{G,alpha}) = sum_i m_i^2 = d` (committed `R18ALAS`; Strassen
`Q~(MM_m)=m^2`, direct-sum superadditivity, flat quantum-functional upper
bound) is a statement about the **grouped** 3-party tensor and does not bound
the 4-party order-4 `Q~(T)`.  Exact `Q~(T_{G,alpha})` thus remains open in
`[1,d]`; no new exact value is claimed.

**OA / `m0` / `m1` contractions (`C09`).**  `(I x I x I x M) OA_+ =
A_{F_2^2,trivial}` padded exactly; again the padded tensor has order-4
subrank `1`, so `Q~(OA_+)` is open in `[1,4]` (gauge upper `4`; the cited
sibling interval `[3,4]` is context only and not recomputed here).  `OA_-`
contracts to a non-normalised non-associative signed `F_2^2` tensor; `m0/m1`
contract to non-normalised signed `F_2^2` tensors.  All padded contractions
have last-party flattening rank `1`; no exact `Q~` value is claimed for these
records.

**What the contraction identity is good for.**  It is an exact structural
relation linking the 4-party and 3-party families (useful provenance for the
grouped-algebra asymptotics of committed siblings), but it is *not* a
subrank-transfer argument.

---

## 5. GL invariants and single-copy / all-`n` separation

**Lemma AAS-1 (full-rank singleton rigidity; proved).**  If `S,T` are
same-format 4-party tensors with singleton flattening ranks `d` and
`S=(A_0 x ... x A_3)T`, every `A_i` is invertible.  *Proof:* flatten at party
`i`; `M_T` is `d x d^3` of full row rank with right inverse `R`;
`M_S = A_i M_T C` gives `d = rank(M_S) <= rank(A_i M_T) = rank(A_i) <= d`. ∎
Hence every single-copy restriction between concise same-format tensors is a
GL equivalence, and any `GL^4`-invariant difference certifies non-GL and
single-copy restriction-incomparability in both directions.  Verified all `16`
declared tensors are concise.

**Non-group separation (`C06`).**
- `OA_+/-`: `I=96,48`; `det(X_{01|23})=+1,-1`; `R = det/I^4 =
  1/84934656` and `-1/5308416` (ratio `-16`).  Hence non-GL, non-LU,
  single-copy incomparable.  Covariance of `I` (scales by `chi=prod det A_k`)
  and `det(X_{01|23})` (scales by `chi^4`) is certified exactly on the
  deterministic integer maps `diag(2,1,1,1)` on parties 0,1 and
  `I+E_{01}` on parties 2,3 (`chi=4`) for `OA_-` and `T_{F_2^2,trivial}`.
  Slice space `W = Mat_4` on all three `2|2` cuts
  (`dim 16, maxrank 4, W^perp=0`), PT ranks both `16`, so those are blind.
- `m0/m1`: on cut `03|12` (mask 9) `maxrank(W^perp)` is exactly `3` for `m0`
  (explicit rank-3 witness + common kernel dim `1`) and exactly `2` for `m1`
  (rank-2 witness + common kernel dim `2`); on mask `5` both `3`; on mask `3`
  both `4`; `dim W = 12`, `dim W^perp = 4` for both.  Hence non-GL and
  single-copy incomparable; PT ranks `14` vs `12` independently certify
  non-LU.  Sibling `round18_operator_algebra3` reached the same separation;
  independently recomputed here.

**Summary.**  `13` of the `15` matched pairs are separated at `n=1` (single-copy
restriction-incomparable): `11` group pairs + `OA_+/OA_-` + `m0/m1`.  `11` of
the `15` are separated for all `n` (the `11` group pairs only).  Unseparated at
`n=1`: `(C_4 trivial, F_2^2 trivial)` and `(D_4, Q_8)` (open, not claimed
equivalent).  All-`n` status of `OA_+/OA_-` and `m0/m1` is open.

---

## 6. Refuted sibling lemma and PT limitations (`C07`)

- **Balanced `1`-uniform rigidity is false.**  `GHZ_3 = |000>+|111>` is
  balanced (singleton marginals `I_2/2`) and is fixed exactly by
  `diag(1,2)` on party 0 and `diag(1,1/2)` on party 1 (determinants `2,1/2`).
  Missing factor: tracing out other parties gives `A_i (Tr_{!=i}(C |T><T| C^dag))
  A_i^dag`, not `A_i rho_i(T) A_i^dag`.  This lane never uses that lemma.
- **PT rank is LU-only.**  The invertible diagonal filter `diag(1,2,1,1)`
  (det `2`) on party 2 of `T_{F_2^2,trivial}` changes PT rank `4 -> 16`.

---

## 7. Directed same-format degeneration obstructions (`C08`)

**Lemma AAS-2 (semicontinuity/closure; proved from standard algebra).**  Let
`T D S` be a same-format degeneration over `C` with `D_T` not identically zero.
Then (i) the perfect-power exponent `e` cannot decrease (`e(T) <= e(S)`, since
the set of `e`-th powers is closed); (ii) the maximal irreducible-factor
multiplicity `m` cannot decrease (`m(T) <= m(S)`, since multiplicity strata are
closed); (iii) every `e`-th power and every polynomial with a factor of
multiplicity `>= m` persists in the limit.  In addition, reducible homogeneous
forms form a closed set (multiplication map on products of projective spaces is
projective, hence its image is closed), so an irreducible target forces an
irreducible source.

Exact invariants used (`C08`): group records from the factor ledger; `OA_+/-`
have `e=1,m=1`, irreducible (slice space `Mat_4`, `D=det_4` generic
determinant).  Over the `40` same-format ordered pairs among the `14` records
with certified invariants exactly `17` are obstructed:
- `11` among the `12` group records, reproducing all committed sibling
  obstructions (`Pauli -> C_4/F_2^2 trivial`; `F_2^3 k1 -> trivial/D_4/Q_8`;
  `F_2^4 k1 -> trivial`; `F_2^4 k2 -> trivial/k1`; `Z_3^2 nondeg -> trivial`;
  `D_4/Q_8 -> F_2^3 trivial`);
- `6` new explicit obstructions into `OA_+/OA_-`: `Pauli -> OA_+/-` (also
  `e=2>1`) and `C_4 trivial -> OA_+/-`, `F_2^2 trivial -> OA_+/-`
  (reducible source into irreducible generic determinant `det_4`).

Unobstructed directions are **not** asserted to be realizable degenerations.
`m0/m1` are excluded (their slice-determinant `e,m,reducibility` are not
certified; only `dim W=12, maxrank W=4` and `W^perp` invariants are computed).

---

## 8. Equal-copy vs `n+o(n)` asymptotic restriction; class-K blindness; reductions

- **Equal-copy** (`S^{tensor n} <= T^{tensor n}`): by Lemma AAS-1 this is GL
  equivalence at power `n`; the determinant ledger rules it out at `n=1` for
  `13` pairs (`11` group pairs + `OA` + `m0/m1`) and for all `n` for `11`
  group pairs.
- **Standard asymptotic restriction** (`S^{tensor n} <= T^{tensor (n+o(n))}`):
  CVZ Remark 1.2 identifies it with asymptotic degeneration; CVZ Theorem 1.1
  (spectral duality) says `S <=_asympt T` iff `xi(S) <= xi(T)` for every
  universal spectral point.  For matched pairs the following are **equal**:
  exact cut profiles; gauge points `zeta^(i)=d`; every CVZ quantum functional
  `F_theta` (rank-determined on flat profiles); asymptotic slice rank
  `min_theta F_theta` (CVZ Corollary 5.7); the exact `\widetilde R=d^2`
  and the upper bound `\widetilde Q <= d` (Section 4; exact `Q~` open).  Exact uniform log
  tokens: for group records `product over 7 bipartitions = d^9`,
  `uniform_22 product = d^5`, `uniform singleton = d`; for `OA_+/-`
  `product = 2^20`, `uniform_22 = 2^4`, `uniform singleton = 2^2`.
  Hence no constructive class-K point separates any matched pair; a
  separation requires a non-class-K universal spectral point.  Standard
  asymptotic restriction is **open in both directions** for all `15` pairs.
- **Invalid transfer (refuted).**  Applying the same local contraction to both
  sides of a restriction is not monotone: `T = diag(0,1,1)`, `S=(I+E_{02})T`,
  `C=diag(1,0,0)` give `S<=T` but `C T=0`, `rank(C S)=1`.  Therefore the
  Wedderburn direct-sum asymptotics of `A_{G,\alpha}` (`\widetilde R` in
  `2^\omega`, etc., committed sibling text) does not formally obstruct or
  imply asymptotic restrictions between the 4-party `T_{G,\alpha}`.

---

## 9. Open ledger and residual risks

Open problems (also in `C12.open_ledger`):

1. **OPEN-1** standard asymptotic restriction between any matched pair: open in
   both directions (class-K values, `R~=d^2`, the `Q~` upper bound and slice
   rank all agree; exact `Q~` is open in `[1,d]`).
2. **OPEN-2** existence of a non-class-K universal spectral point separator.
3. **OPEN-3** all-`n` GL status of `C_4 trivial` vs `F_2^2 trivial`, and
   `D_4` vs `Q_8` (unseparated by every computed invariant).
4. **OPEN-4** all-`n` GL separation of `OA_+/OA_-` and `m0/m1` beyond `n=1`.
5. **OPEN-5** exact `Q~` of the 4-party group tensors `T_{G,alpha}` (open in
   `[1,d]`) and of `OA_+`, `OA_-`, `m0`, `m1` (gauge upper `4` each); the
   padded contraction yields order-4 subrank `1` only.
6. **OPEN-6** extension of the slice-determinant invariant to rectangular
   maps / different formats.
7. **OPEN-7** exact slice-determinant `e,m,reducibility` of `m0,m1`.
8. **OPEN-8** `omega > 2` (no proof or assumption here).
9. **OPEN-9** whether the 3-party algebra asymptotics can be transferred to the
   4-party `T_{G,\alpha}`; the naive contraction route is refuted (`C11`).

Residual risks (also in `C12.residual_risks`):

- Cited external theorems (CVZ18, Strassen 1987/1988, Yamaguchi 2014, WZ25,
  generic-determinant irreducibility) are not re-proved; finite caps certify
  finite facts only.
- Exact `Q~(T_{G,\alpha})` is NOT established: the padded contraction
  `A'=A_{G,\alpha}(x)e_0` has order-4 subrank `1`, so the 3-party algebra
  value `Q~(A_{G,\alpha})=d` does not transfer; only `Q~ <= d` (gauge) and
  `R~=d^2` are proved.
- The contraction-nonmonotonicity witness refutes the general inference; it
  does not decide every special case.
- Slice-determinant invariants are fixed-format GL-orbit invariants, not
  rectangular-map monotones.
- `OA_+/-` target irreducibility uses the standard irreducibility of `det_4`.
- No `omega > 2`, priority, novelty, physics/quantum or completed-theory claim.

---

## 10. Reproducibility and test coverage

`python3 -m experiments.round18_algebraic_asymptotic_sep.run_all` writes
deterministic `data/results.json` (`sort_keys=True, indent=2`, trailing newline,
exact int/str/bool/list/dict only, no floats, no `Fraction(` text) and
`manifest.json` (SHA-256 of `results.json`, all owned source files,
`notes.md`, `claims.tsv`, and the test file; `results_bytes`, `check_count=12`,
`assertion_count=22`, `claim_count`, `failures=[]`).  The runner takes about
15 s (well under 120 s).  `tests/test_round18_algebraic_asymptotic_sep.py`
checks: schema/prefix/owner/round; manifest hashes against committed files;
deterministic rebuild equality; 9-column `claims.tsv` with `R18AAS-` prefix
and allowed statuses; AST hygiene (no float/complex literals, no forbidden
imports, no sibling imports, no `Fraction(` in results JSON); all 12 checks and
22 assertions passing; independent recomputation of key exact certificates
(group/cocycle, profiles, slice-determinant factor ledger, power ledger,
`\widetilde Q` contraction/gauge/Wedderburn ingredients, PT ranks, `OA` and
`m0/m1` invariants, degeneration table, class-K blindness, contraction
non-monotonicity witness, sources/startup ids).

Owned files: `__init__.py`, `core.py`, `sections.py`, `run_all.py`,
`notes.md`, `claims.tsv`, `manifest.json`, `data/results.json`; test file
`tests/test_round18_algebraic_asymptotic_sep.py`.

---

## 11. Primary sources (exact versions, URLs, labels, response ids)

Full machine-readable list in `data/results.json.checks.C12.result.sources`.

1. **CVZ18** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
   asymptotic spectrum of tensors*, STOC 2018 pp. 289-296; J. Amer. Math. Soc.
   36(1) (2023) 31-79; DOI `10.1090/jams/996`; `arXiv:1709.07851v3` (26 May
   2018); <https://arxiv.org/abs/1709.07851>,
   <https://pure.uva.nl/ws/files/63847365/1709.07851.pdf>.  Responses
   `my10lzic2gp3k7`, `my10m67s1zt38v`.  Used: Sec. 1.1 restriction and
   asymptotic restriction with `n+o(n)`; Theorem 1.1 (spectral theorem /
   Strassen duality for the asymptotic preorder); Remark 1.2 (restriction
   implies degeneration; asymptotic restriction equals asymptotic
   degeneration); Example 1.4 (gauge points `zeta^(i)(T)=dim V_i(T)`, Strassen
   1988 Eq. 3.10); Proposition 1.6 (`\widetilde Q=min`, `\widetilde R=max`);
   Theorem 3.30 / Corollary 3.31 (quantum functionals are universal spectral
   points); Corollary 5.7 (asymptotic slice rank `= min_theta F_theta`).
2. **Yamaguchi14** — N. Yamaguchi, *Factorization of group determinant in some
   group algebras*, `arXiv:1405.1900v1` (8 May 2014), math.RT;
   <https://arxiv.org/abs/1405.1900>.  Responses `my10lzic2gp3k7`,
   `my10lhrk8h13ed`.  Used: Theorem 8 (Frobenius group determinant
   factorization), Theorem 20 (dihedral/quaternion form).
3. **WZ25** — A. Wigderson, J. Zuiddam, *Asymptotic spectra: theory,
   applications and extensions*, Bull. Amer. Math. Soc. DOI
   `10.1090/bull/1880` (2026); 2025 author PDF dated August 5, 2025;
   <https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf>.
   Responses `my10p4olz6mhw8`, `my10ovx6k0hcy5`.  Used: Theorem 4.22
   (`\widetilde Q(MM_m)=m^2`, Strassen 1987); omega bracket
   `2 <= omega < 2.371339` (2025 edition).
4. **Strassen87/88** — V. Strassen, *Relative bilinear complexity and matrix
   multiplication*, J. reine angew. Math. 375/376 (1987) 406-443; *The
   asymptotic spectrum of tensors*, J. reine angew. Math. 384 (1988) 102-152,
   DOI `10.1515/crll.1988.384.102`.  Used via WZ25 Theorem 4.22 and CVZ18.
5. **GENERIC_DET** — standard algebraic geometry: the determinantal variety
   `{rank <= n-1}` is the image of the irreducible variety
   `Mat_n x Mat_n` under `(P,Q) -> P diag(1,...,1,0) Q`, hence irreducible;
   therefore `det_n` is irreducible over an algebraically closed field.
   Response `my10p4olz6mhw8`.  Used for `OA_+/-` (`D = det_4`) and the `3x3`,
   `4x4` block determinants (`M_3`, `M_4`).
6. **Committed siblings (text only, never imported or edited)** —
   `round18_algebraic_restriction`, `round18_operator_algebra3`,
   `round18_algebraic_asymptotic` (source of the `PHI_M0/SIGNS_M0/PHI_M1/
   SIGNS_M1` integer tuples), `round18_mm_decouple`, `round18_algebraic_sep`,
   `round18_moment_asymptotic`.  Prior values are recomputed independently and
   cited as context; no priority or novelty over them or the literature is
   claimed.
