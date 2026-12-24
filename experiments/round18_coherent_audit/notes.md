# Round-18 independent audit lane `round18_coherent_audit`

Owner: `round18-coherent-audit` · round 18 · claim prefix `R18COHAUD-` ·
base commit `732fc05` · directory `experiments/round18_coherent_audit/` ·
test file `tests/test_round18_coherent_audit.py`.

Commands:

```bash
python3 -m experiments.round18_coherent_audit.run_all
python3 -m pytest -q tests/test_round18_coherent_audit.py
```

This lane is a read-only independent audit of the committed lanes
`round18_coherent_obstruction` (prefix `R18COBS-`) and
`round18_coherent_construction` (prefix `R18CCOH-`), plus the committed
Round-17 claims they cite. Committed target files are read only as
text/JSON/TSV (never imported or edited), with SHA-256 snapshots recorded in
`results.json`.

All arithmetic is exact: Python integers and `fractions.Fraction`. There is no
floating point, no randomness, no wall clock and no sibling-lane import in
`core.py`, `sections.py`, `run_all.py`, `data/results.json` or `manifest.json`.
Bounded exact checks have declared caps (`results.json.parameters.caps`:
coordinate-box enumeration 15^4 = 50625 masks; tensor powers n<=2; group
models m<=4; tightness nullspaces m<=2; target table n<=8; KMZ arithmetic
n<=12; matrix dimension <=16) and certify finite facts only. No numerical
optimization or unbounded search is used as evidence in this lane.

**Startup source verification (executed before lane edits).** `web_search`
response id `my0tde7f0ygkbs` (queries for the KMZ20 theorem statement and CVZ
proposition) is recorded in `results.json.sources`. It independently confirms
the published Kopparty–Moshkovitz–Zuiddam formula
`Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4)` (e+h>=l) with
`Q_bar(<m,m,m>) = GR(<m,m,m>) = ceil(3m^2/4)` (Discrete Analysis 2023,
DOI 10.19086/da.73322; arXiv:2002.09472v3 Theorem 3/6.1; CCC 2020 LIPIcs 169
Article 35 DOI 10.4230/LIPIcs.CCC.2020.35). CVZ metadata (JAMS 36(1) 2023
31–79, DOI 10.1090/jams/996; STOC 2018 DOI 10.1145/3188745.3188766) was
confirmed; exact CVZ theorem/definition text was taken from the committed
fetched-text records (`my0rr8v4ivaacv`, `my0s7mj5gugugi`) and not
independently re-fetched — recorded as a residual risk.

---

## 0. Headline verdicts

**Obstruction lane (`R18COBS-`).**

- Targets `target_n = min{r in Z_{>0}: 16^n r^3 > 729^n}` recomputed exactly:
  `4, 13, 46, 163, 582` (and `2076, 7415, 26483` for n=6,7,8); all exact
  integer inequalities confirmed, including `3*4^{n-1} > c^n` for every n>=3.
  **Confirmed** (minor qualification: at n=1, `4^1 = target_1 = 4`, not strict).
- Duplicate-output contraction `Q_4(T_kind^{x n}) <= Q_3(S_kind,n)` is valid;
  `S_trivial` is GL^3-equivalent to `N^2<N>_3` at n=1 (exact Fourier
  certificate) and `S_pauli` to `M_2` at n=1 (exact Pauli product and
  trace-form certificate; n=2 cocycle/M_4 certificate). KMZ20 gives
  `Q(M_m) <= Q_bar(M_m) = GR(M_m) = ceil(3m^2/4) = 3*4^{n-1}` for `m=2^n`, so
  at n=2 `Q(T_pauli^{x 2}) <= 12 < 13`: target 13 is **impossible** for
  `T_pauli`. **Confirmed.**
- Base profiles, balanced marginals, partial-transpose ranks, Fourier support
  counts, `n=1` exhaustive box maximum 2 and both committed `n=2` boxes
  (size 6) are **reproduced exactly**.
- Class-K blindness: gauge points, singleton quantum functionals and
  singleton support functionals equal `4^n`; **however** bipartition
  flattening ranks are `16^n` on masks 5,6,9,10 (the `{02}|{13}` and
  `{03}|{12}` 2|2 cuts) and `4^n` on the other ten masks. The minimum over
  class K is still `4^n`, which suffices for the obstruction-lane conclusion,
  but the blanket wording of R18COBS-06 ("bipartition flattening spectral
  points evaluate to `4^n`") is inaccurate. **Qualified (D2, D3).**
- Spectral-point equivalences and the `Q~=min_phi phi(T)` dichotomy are
  logically valid given CVZ Proposition 1.6 and compactness/attainment;
  **confirmed with external-source caveat**.
- Non-tightness, asymptotic ledger `[9/2^{4/3}, 4]`, open ledger and aiXiv
  caveat are **confirmed**.

**Construction lane (`R18CCOH-`).**

- **Theorem 1 forward proof is invalid (refuted).** Its step 1 claims
  `W = span{u_c} = D_r`; this lemma is false. We certify an exact
  `Mat_2(C)(x)Mat_2(C)` counterexample: `T_1=E_11, T_2=E_22, T_3=E_11` and
  rank-one `u_1=E_11+E_12, u_2=E_22, u_3=-E_12` satisfy
  `sum_c T_c (x) u_c = E_11(x)E_11 + E_22(x)E_22`, but `dim span{u_c}=3` and
  `dim D_2=2` (`u_1` is not diagonal). The kernel comparison
  `l -> sum_c l(T_c) u_c` used in the proof is invalid.
- **Theorem 1 converse is valid** (disjoint classes + `P M_j Q^T = E_jj`
  yields `<r>_4 <= T_omega`) and is verified exactly at `r=6, N=16` for both
  twists and both committed `n=2` boxes.
- **Theorem 2 `Q(T_omega)<=N/2` is NOT established**: both cases depend on
  Theorem 1's invalid class decomposition. The Case A integer step
  `r-1<=N-r => 2r<=N+1`, N even integer => `r<=N/2` is itself valid; Case B
  `2r<=sum|C_j|<=N` is valid; the nonzero-omega hypothesis correctly makes
  `M_j` a scaled permutation matrix for singleton classes. But the fatal
  dependency leaves the statement **open** (not refuted for even N; the
  proof-lemma counterexample uses an index set of size 3 and is not a
  `T_omega` instance).
- Therefore the construction lane's upper bounds and exact equalities
  (`Q(T_trivial^{x n}), Q(T_pauli^{x n}) <= 4^n/2 = 2^{2n-1}`, `Q(T_pauli)=2`
  exact, `Q(T^{x 2}) in [6,8]`, `Q(T(G_3))=4=N/2`, and the `n<=6` witness
  obstruction) are **qualified/conditional**. The exact integer arithmetic
  behind them is confirmed.
- **All lower-bound certificates are confirmed exactly**: `<2>_4` at n=1,
  `<6>_4` at n=2 (both distinct committed boxes), the rational character
  certificate `<4>_4 <= T(G_3)` at N=8, and the tensor-product bounds
  `<16>_4 <= T_trivial^{x 3}` and `<12>_4 <= T_pauli^{x 3}` (conditional only
  on the elementary tensor-product lemma, verified exactly). Non-tightness is
  confirmed.
- **Sibling discrepancy D1 (high).** R18COBS-12/13 record `Q(T_pauli) in
  {2,3}` and `n=2` trivial target 13 open, while R18CCOH-04/05/09 claim
  `Q(T_pauli)=2` exact and `Q(T^{x 2})<=8` (which would also obstruct target
  13 for `T_trivial`). Because Theorem 2's proof has a gap, the obstruction
  lane's unconditional statements are the justified ones; the construction
  lane's stronger consequences are not established.

---

## 1. Targets, constant and exact arithmetic

`target_n = min{r in Z_{>0}: 16^n r^3 > 729^n}` is equivalent to the least
integer `r` with `r > c^n`, where `c = (729/16)^{1/3} = 9/2^{4/3}
= 2^{2 H_2(1/3)}`. Exact integer verification (`core.target_table`,
`core.c_checks`, `core.pauli_upper_vs_c_n`):

| n | target r_n | 3*4^{n-1} | 4^n |
|---|---|---|---|
| 1 | 4 | 3 | 4 |
| 2 | 13 | 12 | 16 |
| 3 | 46 | 48 | 64 |
| 4 | 163 | 192 | 256 |
| 5 | 582 | 768 | 1024 |
| 6 | 2076 | 3072 | 4096 |
| 7 | 7415 | 12288 | 16384 |
| 8 | 26483 | 49152 | 65536 |

Every row satisfies `16^n (r_n-1)^3 <= 729^n < 16^n r_n^3` (exact). The
constant checks all hold: `3 < c < 4`, `3571/1000 < c < 3572/1000`,
`c^2 > 6`. The cubed form of `3*4^{n-1} > c^n` is
`27*1024^n > 64*729^n`, verified at n=3 and monotone since `1024/729 > 1`.

The finite-witness equivalence is elementary given the monomial lower bound
`Q_M~(T)=c` (committed text, not re-proved): `Q~(T)=sup_n Q(T^{x n})^{1/n}`
and `Q(T^{x n}) >= target_n` iff `Q(T^{x n})^{1/n} > c`. Minor qualification:
at n=1, `4^1 = target_1 = 4`, so the claim "`4^n > target_n` for all n" is
strict only for n>=2.

---

## 2. Obstruction contraction lemma and KMZ20 application

Contracting a duplicate output leg (party 2 or 3) of `T_kind^{x n}` with the
all-ones covector gives the 3-party structure tensor
`S_{kind,n} = sum_{a,b} omega(a,b)|a,b,a+b>`, while the same local map sends
`<r>_4` to `<r>_3`. Hence `Q_4(T_kind^{x n}) <= Q_3(S_{kind,n})`.

Exact certificates:

- **Trivial twist (n=1, N=4).** Applying `H_4^{x3}` to
  `S = sum_{a,b}|a,b,a+b>` gives exactly `16` at `(w,w,w)` for every `w`, and
  0 elsewhere: `H^{x3} S = 16<N>_3` (`core.trivial_structure_tensor_fourier`).
  For general `n=2n` labels the same character-orthogonality identity gives
  `N^2<N>_3`, so `Q_3(S_trivial,n)=N=4^n`.
- **Pauli twist (n=1).** The Pauli basis `E_a = I, X, Z, XZ` obeys
  `E_a E_b = omega(a,b) E_{a+b}` on all 16 pairs and the corrected trace
  identity `Tr(E_a E_b E_c) = 2 omega(a,b) omega(a+b,a+b) delta_{c,a+b}` on
  all 64 triples (trace Gram matrix diagonal `(2,2,2,-2)`). With the
  invertible diagonal change `Z' = sum_c z_c omega(c,c) E_c` on the third
  factor, the trilinear evaluation of `S_pauli` equals `(1/2)Tr(XYZ')` on
  `M_2`; since `{E_a}` is a basis of `M_2` (rank 4), `S_pauli` is
  GL^3-equivalent to the matrix-multiplication tensor `M_2` (local dimension
  4).
- **Pauli twist (n=2).** The 16 Kronecker products
  `M_A = E_{A mod 4} (x) E_{floor(A/4)}` obey the `chi_2` cocycle for all 256
  products, are trace-orthogonal (`Tr(M_A M_B)=4 delta_{AB}`) and have rank
  16, so the structure tensor is GL^3-equivalent to `M_4` (local dimension
  16). General `n` follows by tensor-product induction (`M_2^{x n} = M_{2^n}`).
- **KMZ20 bound.** `Q(M_m) <= Q_bar(M_m) = GR(M_m) = ceil(3m^2/4)` with
  `m=2^n`, `m^2=4^n`, gives `3*4^{n-1}` for all `n>=1`
  (`core.kmz20_arithmetic` verifies the integer identities
  `m^2 - floor(m^2/4) = ceil(3m^2/4) = 3*4^{n-1}` for n=1..12). At n=2:
  `Q(T_pauli^{x 2}) <= 12 < 13`, so the requested target 13 is impossible.

**Caveat.** The general 4-tensor geometric-rank identity
`GR_4(T_pauli^{x n}) = 3*4^{n-1}` rests on KMZ20 Section 2 prose (higher-order
extension), not a numbered theorem; the n=2 obstruction only uses the 3-tensor
contraction route and numbered KMZ20 inequalities. Theorem numbering differs
between the CCC 2020 version cited by the obstruction lane (Theorem 1/6, 12,
17) and the published Discrete Analysis 2023 version (Theorem 3/6.1); the
formula is confirmed in both (search `my0tde7f0ygkbs`).

---

## 3. Construction lane Theorem 1: proof gap and converse

**Statement.** If `<r>_4 <= T_omega` then there exist disjoint nonempty
classes `C_1,...,C_r`, nonzero `lambda_c`, and full-row-rank `P,Q` with
`P M_j Q^T = E_jj`, where `M_j[a,b] = mu_j(a+b) omega(a,b)`.

**Proof gap (refuted lemma).** Step 1 claims `W = span{u_c} = D_r` by pairing
`sum_c T_c(x)u_c = sum_j E_jj(x)E_jj` with `l(x)id`; the kernel of
`l -> sum_c l(T_c) u_c` is not `W^perp`. Exact counterexample
(`core.theorem1_proof_lemma_counterexample`):

```
T_1 = [[1,0],[0,0]],  T_2 = [[0,0],[0,1]],  T_3 = [[1,0],[0,0]]
u_1 = [[1,1],[0,0]],  u_2 = [[0,0],[0,1]],  u_3 = [[0,-1],[0,0]]
sum_c T_c (x) u_c = E_11 (x) E_11 + E_22 (x) E_22   (exact)
```

Each `u_c` has rank `<= 1`; `dim span{u_c} = 3 > 2 = dim D_2`;
`u_1` is not diagonal; `E_12` is in the span but not in `D_2`. Therefore the
inference `u_c in D_r` and the class decomposition based on it are invalid.
This is an abstract `Mat_2 x Mat_2` identity with an index set of size 3, not
an instance of `T_omega` on an even group, so it refutes the proof lemma, not
the Theorem 1 statement in the intended setting.

**Converse (valid).** Given disjoint classes `C_j`, nonzero `lambda_c` and
`P,Q` with `P M_j Q^T = E_jj`, setting `A_1=P`, `A_2=Q`,
`A_3[j,c]=lambda_c` on `C_j` and `A_4[j,c]=1` on `C_j` gives
`(A_1(x)A_2(x)A_3(x)A_4)T_omega = <r>_4` exactly. `core.reduction_converse_certificate`
verifies `P M_j Q^T=E_jj`, full row ranks, and the full exact contraction
`<6>_4` at `r=6, N=16` for both twists and both committed n=2 boxes (the
construction lane box and the obstruction lane's distinct box).

---

## 4. Construction lane Theorem 2: status

**Statement.** For every finite abelian group `G` of even order `N` and every
`omega: G x G -> Q\{0}`, `Q(T_omega) <= N/2`.

- Case A (some class `C_j={c}`): `M_j` is a scaled permutation matrix because
  `omega(a,a+c)!=0` for all `a`; `r-1` independent rows `x_{j'}` lie in the
  orthogonal complement of `M_j span{y}` (dimension `N-r`), giving
  `r-1 <= N-r`, i.e. `2r <= N+1`. With `N` even and `r` integer: `r <= N/2`.
  The integer step is valid.
- Case B (no singleton class): `2r <= sum_j |C_j| <= N`. Valid.
- **Fatal dependency:** both cases use Theorem 1's class decomposition, whose
  proof has the gap above. Theorem 2 is therefore **open** (not established;
  not refuted for even N).

The nonzero-omega hypothesis is precisely what is needed for `M_j` to be
invertible in Case A and holds for trivial/Pauli twists. The asymptotically
weak conclusion `(4^n/2)^{1/n}=4/2^{1/n}->4` is as stated.

**Conditional consequences (arithmetic confirmed).** If Theorem 2 held, then
`Q(T^{x n}) <= 2^{2n-1}` for all n, `Q(T_pauli)=2` at n=1, `Q(T^{x 2})` in
`[6,8]`, and no target at n<=6 is attainable (exact integers: `2^{10n-3}<729^n`
holds for n=1..6 and fails at n=7; bound `2^{2n-1}` vs threshold r_n:
`2,8,32,128,512,2048` are below `4,13,46,163,582,2076` for n=1..6; at n=7
`8192 > 7415` no longer excludes the threshold). Unconditionally valid:
`Q(T_pauli) in {2,3}` (box lower >=2, contraction upper <=3),
`Q(T_pauli^{x 2}) <= 12 < 13`, `Q(T_trivial^{x 2}) in [6,16]`,
`Q(T_trivial^{x 3}) >= 16`, `Q(T_pauli^{x 3}) >= 12`.

---

## 5. Exact lower-bound certificates (independently confirmed)

- `n=1`: box `A=[0,1], B=[0,2], C=D=[0,3]` gives `<2>_4 <= T_trivial,
  T_pauli` (terms `(0,0,0,0)` and `(1,2,3,3)`, coefficients +1).
- `n=2`: both distinct committed boxes select six matching terms:
  - construction box `A=[0,1,2,4,8,15], B=[0,6,9,14,13,12],
    C=D=[0,3,5,7,10,11]`, Pauli coefficients `(1,1,-1,1,-1,-1)`;
  - obstruction box `A=[0,1,4,6,9,10], B=[0,2,8,11,14,15],
    C=D=[0,3,5,7,12,13]`, Pauli coefficients `(1,1,1,-1,-1,1)`.
  Both give matching size 6 and exact last-leg rescaling to `<6>_4`.
- `N=8`: the character certificate `p=(3,5,6,7)`,
  pairs `{0,4},{1,3},{6,7},{2,5}`, `lambda = +-1/16` evaluates exactly to
  `<4>_4` (4 nonzero outputs, all 1). This confirms the lower bound
  `Q(T(G_3)) >= 4`; the upper bound `<=4` is conditional on Theorem 2 (the
  unconditional contraction bound is `Q(T(G_3)) <= Q_3(<8>_3) = 8`), so the
  exact value `Q(T(G_3))=4` is qualified.
- Tensor products: `T(G_a)(x)T(G_b) = T(G_{a+b})` and
  `<r>_4(x)<s>_4 = <rs>_4` verified exactly for small cases (trivial and
  Pauli), giving `<16>_4 <= T_trivial^{x 3}` and
  `<12>_4 <= T_pauli^{x 3}` (elementary; no asymptotic content).

---

## 6. Non-tightness and asymptotic ledger

CVZ Definition 4.1 tightness for `T(G_m)` support `(a,b,a+b,a+b)` would force
injective `u_i: G -> Z` with `u_1(a)+u_2(b)+u_3(a+b)+u_4(a+b)=0`. Setting
`b=0` gives `u_3(c)+u_4(c) = -u_1(c)-u_2(0)`. Comparing `(a,b)` with `(0,b)`
gives `u_2(b)-u_2(0)=u_1(a+b)-u_1(a)`. For fixed `b!=0`, `a=0` gives
`u_1(b)-u_1(0)` and `a=b` (using `2b=0` in `G=F_2^m`) gives
`u_1(0)-u_1(b)`; equating in the torsion-free codomain `Z` yields
`u_1(b)=u_1(0)`, contradicting injectivity. Valid for every `m>=1`. Exact
nullspace checks at m=1,2 record forced equalities
`u_i(a)=u_i(a')`. The CVZ tight-tensor formulas (Theorem 4.4, Corollary 4.5)
are therefore unavailable.

Endpoint identities: `x^3=729/16`, `3<x<4`, `x^6=531441/256>6^3`. The
asymptotic ledger `Q~(T_trivial), Q~(T_pauli) in [9/2^{4/3},4]` is unchanged;
no coherent advantage is proved or refuted.

---

## 7. Class-K qualification and spectral-point equivalences

Exact n=1 cut ranks (all 14 masks): masks `5,6,9,10` give 16; the other ten
masks give 4. Thus:

- gauge points (singleton cuts): `4^n`;
- singleton quantum functionals: `4^n` (balanced marginal `rho = N I_N`,
  entropy `log D`);
- singleton-theta upper support functionals: `4^n` (projection size
  `>=` flattening rank `4^n`);
- bipartition flattening spectral points: `4^n` on singleton and `{01}|{23}`
  cuts, `16^n` on `{02}|{13}` and `{03}|{12}` cuts (masks 5,6,9,10).

The minimum over class K is `4^n`. R18COBS-06's blanket claim "the
bipartition flattening spectral points evaluate to `4^n`" is inaccurate, and
its "`4^n > target_n` for all n" is an equality at n=1 (`4=target_1`). Neither
affects the obstruction conclusion: obstruction requires `f(T^{x n}) <
target_n`, and every class-K value is `>= 4^n >= target_n` (strict for n>=2;
equality at n=1 still does not witness `< 4`).

Spectral-point equivalences: with `Q~(T)=min_{phi in Delta} phi(T)` (CVZ
Proposition 1.6) and compactness/attainment (CVZ Theorem 1.1),
`Q~(T)<4` iff a universal spectral point with `phi(T)<4` exists (necessarily
outside class K); `Q~(T)>c` iff every universal spectral point has
`phi(T)>c`; `Q~(T)=c` (given `Q~(T)>=c`) iff a universal spectral point has
`phi(T)=c` exactly; a normalized restriction-monotone submultiplicative `f`
with `f(T^{x n})<target_n` obstructs `target_n`. The logic is valid given the
cited external theorems; the exact CVZ text was taken from committed fetch
records, not independently re-fetched.

---

## 8. Geometric rank and polystability scope

n=1 dimension certificates: trivial `GR_4 = 12 - 8 = 4` (max component dim 8
over the 16 character-rank strata); Pauli `GR_4 = 12 - 9 = 3` (max of
`2m^2 + r m - r^2 = 8+2r-r^2` at `r=1` is 9, `m=2`). Closed-form values
`4^n` and `3*4^{n-1}` verified arithmetically. **Qualified:** the general
4-tensor GR identity rests on the KMZ20 Section 2 higher-order extension
prose, not a numbered theorem; the n=2 Pauli obstruction is independent.
Balancedness at n=1 (all singleton marginals `4I_4`) is exact; balanced =>
polystable is Kempf-Ness (external GIT theorem quoted through committed
`round17_k4` notes, not re-proved), whence `Q_bar=Q`. Tensor rank = border
rank = `16^n` follows from support size `16^n` and max cut rank `16^n` with
flattening-rank lower semicontinuity.

---

## 9. Verdict ledger summary

`results.json.verdict_ledger` contains one entry per audited claim
(`R18COBS-01..14`, `R18CCOH-01..12`) with verdict in
`{confirmed, qualified, refuted, open}`:

- **confirmed**: R18COBS-01,02,03,04,05,08,09,11,13; R18CCOH-01,02,07,08,09,10,12.
- **qualified**: R18COBS-06,07,10,12,14; R18CCOH-05,06,11.
- **refuted**: R18CCOH-03 (the key forward proof lemma/step).
- **open**: R18CCOH-04 (Theorem 2 proof has a fatal gap; statement not
  established, not refuted for even N).

---

## 10. Discrepancy register (D1–D8)

- **D1 (high, sibling contradiction).** R18COBS-12/13: `n=2` trivial target 13
  open (`6<=Q<=16`), `Q(T_pauli) in {2,3}` open. R18CCOH-04/05: claims
  `Q(T_pauli)=2` exact and `Q(T^{x 2})<=8` for both twists (would obstruct
  target 13 for `T_trivial`). Resolution: construction claims are conditional
  on unproven Theorem 2; obstruction-lane unconditional statements stand.
- **D2 (medium, internal claim inaccuracy).** R18COBS-06 says all bipartition
  flattening spectral points equal `4^n`; exact ranks are 16 at masks 5,6,9,10
  and 4 at the other ten. Correct statement: min class-K = `4^n`.
- **D3 (minor, quantifier slip).** R18COBS-06 "`4^n > target_n` for all n":
  equality at n=1 (`4=4`), strict for n>=2.
- **D4 (info).** n=2 Pauli upper 12 (R18COBS-04, unconditional) vs 8
  (R18CCOH-04, conditional): consistent, 8<12.
- **D5 (high, committed-text inconsistency).** R18CCOH-04 "closes
  `Q(T_pauli)` in `{2,3}` to 2" vs committed `round17_k4_subrank/claims.tsv`
  claim 08 recording exact value open (audit D5), while
  `round17_k4_subrank/notes.md` prose states `Q(T_pauli)=2`; R18COBS-13 also
  lists it open. Valid unconditional status remains `{2,3}`.
- **D6 (info, scope of counterexample).** Exact proof-lemma counterexample
  uses an index set of size 3 and abstract `T_c`; not a `T_omega` even-N
  instance. Theorem statements remain open, not refuted.
- **D7 (minor, source numbering).** KMZ20 CCC 2020 Theorem 17/12/1/6 vs
  published Discrete Analysis 2023 Theorem 3/6.1; formula identical.
- **D8 (minor, wording).** Obstruction lane's "{02},{13} cut ranks 16^n" omits
  that masks 6,9 (`{03}|{12}`) also rank 16^n; exact mask table recorded.

---

## 11. Bounded novelty and open ledger

This lane contributes an independent exact audit, a certified exact
counterexample to the construction lane's key proof lemma, confirmed converse
certificates, and a discrepancy register. It claims no priority or novelty
beyond that. Open problems: exact `Q(T_pauli) in {2,3}`; exact
`Q(T_trivial^{x 2})` (unconditional `[6,16]`); truth of
`Q(T_omega)<=N/2`, exact `Q(T(G_3))` (unconditional upper 8); targets n>=3;
exact `Q(M_m)`; non-singleton support functionals; exotic spectral points;
asymptotic `Q~` in `[9/2^{4/3},4]`. Residual risks are recorded in
`results.json.open_ledger.residual_risks`: the audit refutes a proof lemma,
not necessarily the theorem statements; conditional upper bounds must not be
promoted as established; KMZ version numbering; CVZ exact text taken from
committed fetch records; 4-tensor GR prose extension; Kempf-Ness quoted;
finite exact checks only; no numerical optimization used as evidence; no
priority claim.
