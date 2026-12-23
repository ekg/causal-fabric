# Round-17 Wave-7 independent audit lane (`R17W7AUD-`)

Fresh, time-bounded, independent proof / source / novelty audit of the two
committed Wave-7 lanes at HEAD `9a83234`:

- `experiments/round17_ftilde_axioms` (12 claims, 9 checks)
- `experiments/round17_k4_subrank` (18 claims, 33 checks)

Owned paths of this audit lane are only
`experiments/round17_wave7_audit/` and `tests/test_round17_wave7_audit.py`.
Sibling lanes are read as committed JSON/TSV/manifest/notes/source text data
only; there are **no sibling imports**. All arithmetic is exact (`int`,
`Fraction`, `Q(i)`, `Q(sqrt(2), i)`, symbolic); no floating-point literals,
numpy/scipy, randomness or wall clock occur in this lane.

Commands:

```bash
python3 -m experiments.round17_wave7_audit.run_all
python3 -m pytest -q tests/test_round17_wave7_audit.py
python3 tools/verify_manifests.py
```

---

## 1. Provenance and primary sources

Startup `web_search` / `fetch_content` were executed before any lane edit.
Recorded response ids: search `my0i21j5juxli1`, `my0i2ojv023hok`; fetches
`my0i21j5yr62vb`, `my0i2ojvausoh9`, `my0i3hs3wn2g99`,
`my0i3i2ccqojkx`, `my0i3l090yt5hm`, `my0i3un7jq7iqw`,
`my0i3z07xp0en0`, `my0i3sjyumdobd`, and answer fetches `my0i4rb3jglujo`,
`my0i50l617syzg`, `my0i5qshncxl3o`, `my0i5k85c6oe33`.

| source | exact version / URL | verified statements |
|---|---|---|
| VC17 | Vrana-Christandl, arXiv:1603.03964v2 (30 Mar 2016), CMP 352(2) (2017) 621-627; `https://arxiv.org/abs/1603.03964` | Def 1-3; **Theorem 1** `omega(GHZ_H,GHZ)=1/lambda(H)`; cycle `lambda=2` in Sec 3 |
| CVZ_GRAPH | Christandl-Vrana-Zuiddam, arXiv:1609.07476v2 (10 Sep 2019), J. comput. complex. 28 (2019) 57-111; `https://arxiv.org/abs/1609.07476` | **Def 1.1.1: graph-tensor parties are the VERTICES**, local basis = ordered incident edge colours; Example 1.1.2; Eq (4) `q(T(G))<=g<=f<=omega(T(G))`; Lemma 1.1.28; Example 1.1.29 explicit tight maps; **Thm 1.1.37** `q_M(T(G))=q(T(G))=g(G)` min-cut; Example 1.1.38 |
| CVZ | Christandl-Vrana-Zuiddam, arXiv:1709.07851v3 (26 May 2018), JAMS 36(1) (2023) 31-79; `https://arxiv.org/abs/1709.07851` | Def 3.3 `E^theta`, Def 3.16 `E_theta`; **Thm 3.19(i)-(v)** (ii superadditive, iii supermultiplicative, iv degeneration monotone, v flattening-rank bound); Thm 3.24 `E^theta>=E_theta`; Thm 3.30/Cor 3.31; Ex 3.18; Prop 1.6; Ex 1.4 |
| BCFLN | Botero-Christandl-Fraser-Leigh-Nieuwboer, arXiv:2604.18283v2 (18 Sep 2026); `https://arxiv.org/abs/2604.18283` | Lemma 2.17; **Prop 3.2** (`M^theta` is the log-sum `sum theta_b log2 R_b`); footnote 10; Cor 3.5; Prop 3.8 and `S_p` formula; Lemma 3.9; Cor 3.10; **Prop A.1/Eq (A.2)**; Thm 3.1; Thm 3.14; Def 4.1; Prop 4.3 (cites Strassen Prop 3.1.1); **Thm 4.24/Cor 4.25** `W_4 in T_lq^4`; **App B `Q_gamma`** spectrum `(1-gamma,gamma/3,gamma/3,gamma/3)` and `E_AB(Q_gamma)=H_AB|CD(Q_gamma)` for `gamma in [3/4,1]`; Claim D.3 |
| VZ26 | Zuiddam, arXiv:2611.34664v1 (25 Nov 2026); `https://arxiv.org/abs/2611.34664` | Def 2.1 `A`-decomposable; **Def 2.2(a) `A`-good requires multiplicativity**; Def 2.3 `F_w`; Thm 2.4; **Lemma 2.5(iv)** uses `w(ab)=w(a)w(b)`; Thm 1.1/3.1 interval; **Thm 1.9/6.8** non-crossing upper quantum functionals are spectral points; Sec 1 non-multiplicativity of `R~`, `Q~` |
| SDW26 | Sakabe-Dogan-Walter, arXiv:2601.21553v2 (2 Oct 2026, FOCS 2026); `https://arxiv.org/abs/2601.21553` | **Theorem I.1/1.1**: `F_theta(t)=zeta^theta(t)` for every complex tensor and `theta in Theta=P([d])` (d-mode/singleton quantum functionals); upper support functional universal |
| ALP26 | Alman-Li-Pratt, arXiv:2604.01386v2 (27 Sep 2026, FOCS 2026); `https://arxiv.org/abs/2604.01386` | Thm 1.1; Cor 8.7; Cor 8.9; Conj 8.14; **Prop 8.15** `zeta~_theta=zeta^theta` on edges `Theta(kappa)` of the 3-mode triangle; Sec 8.5 lower support functional |
| STR88 | Strassen, J. Reine Angew. Math. 384 (1988) 102-152 | Prop 3.3 extension (cited by VZ26 Prop 2.15 and BCFLN Prop 4.3, the latter prints 3.1.1); Thm 3.8/Eq 3.10 via CVZ |
| STR91 | Strassen, J. Reine Angew. Math. 413 (1991) 127-180 | support functionals quoted via ALP26 Sec 8.5; Prop 5.4 tight tensors via CVZ Cor 4.5 |
| Flanders | Flanders, J. London Math. Soc. 37 (1962) 10-16 (Dieudonne 1949) | maximal dimension of a singular `N x N` matrix space is `N(N-1)`; any subspace of dimension `> N(N-1)` contains an invertible matrix |

No priority over CVZ, VC17, Strassen, BCFLN, VZ26, SDW26, ALP26, Flanders is
claimed; the novelty verdict is bounded and pinned to these versions.

---

## 2. Target artifacts (HEAD `9a83234`)

Both target manifests are self-consistent: results SHA-256/byte lengths and
all `source_sha256` entries match the committed files; `claims.tsv` has the
9-column header, unique ids, allowed statuses, 12+18 rows and the manifest
claim/check counts (12/9 and 18/33) match tasking and the results summaries.
Both target results JSON files contain no floats, complex values or
`Fraction(` text; AST scans of target sources/tests find no float/complex
literals, no numpy/scipy/RNG/clock and no cross-lane imports.

---

## 3. Independent recomputation — `round17_k4_subrank`

All small certificates were rebuilt from independent constructors in
`core.py`:

- **Structural.** `K_4` support 16, profile `[4,4,16,4,4,4,4]`, all cuts flat
  and balanced. True CVZ `T_2(C_4)` (parties = vertices, local ordered pairs
  of incident edge colours) has support 16 and the same profile but is not
  array-equal to `K_4`: swapping the two local bits at party 0 maps it
  exactly onto `K_4` (local-GL equivalence). The target's
  `cvz_graph_tensor_cycle4` uses the same formula as `K_4`, so its equality
  check is tautological (`D4`). `K_4^{otimes 2}` support 256; the explicit
  label map is a bijection and transports `K_4^2` exactly onto `K^(4)`;
  `K^(N)` supports `N^4` and ranks `[N^2,N^2,N^4,N^2,N^2,N^2,N^2]` verified
  at `N=2,4` (`[4,4,16,4,4,4,4]`, `[16,16,256,16,16,16,16]`).
- **Tightness.** `K_4` tight maps `8i-4j,4j-2k,2k-l,l-8i` are injective with
  zero sum on all 16 support terms; system rank 9/dim 7. `T_trivial` and
  `T_pauli` rank 10/dim 6 with parties 1,2 constant over the whole solution
  space; `OA±` rank 13/dim 3 with all four parties constant; Fourier
  transforms blocked (support 16 and 64 respectively, ranks 10/13).
- **Stabilizer.** Exact rational nullspaces give dims `15,9,9,3,3`.
- **Balancedness.** All five tensors are balanced: singleton masks
  `[1,7,11,13]` all rank 4 and flat. The target's
  `degeneration.balanced_table` records masks `[1,3]` (mask 3 is `AB|CD`) and
  derives balancedness from `min_cut_rank==4` only; the table field is wrong
  and the criterion is insufficient in general (`D6`), though the conclusion
  is true here.
- **Boxes.** All target boxes certified independently by matching +
  nonzero coefficients: `<2>_4 <= K_4`, `T_trivial`, `T_pauli`;
  `<3>_4 <= OA±` with exact terms `(0,2,2,3),(1,0,1,1),(2,1,3,0)`;
  `<5>_4 <= K_4^{otimes 2}` in tensor-square labelling
  `[0,1,3,12,15],[0,3,6,12,15],[0,3,12,13,15],[0,3,10,12,15]` and
  matrix-unit labelling `[0,1,5,10,15],...`; twisted squares `<5>_4`;
  `<N>_4`, `<N+1>_4`, `<N+floor(N/4)>_4 <= K^(N)` at `N=4,5,8`. Hence
  `Q(K_4^{otimes 2})>=5>4=Q(K_4)^2`.
- **Slice/trace.** `<r>_4 <= K^(N)` iff `tr(M1^p M2^q M3^r M4^s)=delta`
  derivation audited; certificates checked on all `r^4` tuples for the K4 box
  (`N=2,r=2`, 16 tuples), cycle boxes `N=4,r=5` (625) and `N=5,r=6` (1296),
  with family ranks equal to `r`.
- **Wedderburn / D4,Q8.** Group axioms, rank-8 `Q`/`Q(i)` Wedderburn maps
  independently constructed; `(Phi^{x4})T_G = 512<4>_4 (+) 64 K_4` with zero
  mixed blocks, 4 character terms and 16 matrix terms; six-term restriction
  gives diagonal coefficients `512,512,512,512,64,64`; profile
  `[8,8,20,8,8,8,8]`, support 512, all singleton cuts flat, mask 5 non-flat.
  Both groups therefore have the same local-GL normal form, so they are
  mutually restricting and `phi(T_G)=4+phi(K_4)`; with `Q~(K_4)=4`,
  `R~(K_4)=16` gives `Q~(D4)=Q~(Q8)=8`, `R~=20`, `Delta=[8,20]`.
- **Endpoint arithmetic / upper bound.** `K_4` support = max cut rank = 16
  gives `R~(K_4)=16`; min cut rank 4 and VC17/CVZ give `Q~(K_4)=4`. A simple
  profile argument gives `Q(K_4)<=3` independently: `<4>_4 <= K_4` would force
  all local maps invertible (singleton rank 4) and equal cut profiles, but
  `K_4` has mask-5 rank 16 vs 4 for `<4>_4`. Lower `<2>_4` box gives
  `Q(K_4)>=2`.
- **Product-pairing proof audit (`D5`).** Theorem 5(i) Step 3 chooses a basis
  vector `x_{p0}` that is a non-zero-divisor; the hypothesis only guarantees
  some element of `span{x_1,x_2,x_3}` is one. The `d_B=4` case can be repaired
  by a determinant-quadratic-form argument, but the `d_B=3` case is not
  established as written. Therefore `Q(K_4)=2` (and dependent `Q_M`,
  `Q(T_pauli)=2`, `Q_bar(K4)=2`, `no <3>` assertions) are not established by
  the lane proof; this audit records `Q(K_4) in {2,3}`.
- **`Q(K^(N))<=N^2-N`.** The slice/projection argument is valid after adding
  the missing explicit case split (if no `M_2^q` is invertible, all `M_2^q`
  are independent singular matrices of dimension `r>N(N-1)`, contradicting
  Flanders). Arithmetic `(2 delta+1)/N<2` and `r>N(N-1)` verified for
  `N=2..8`.
- **Secondary single-copy claim.** The auto-generated claim that `Q~(K_4)=4`
  has a single-copy diagonalisation is refuted independently: `<4>_4<=K_4`
  is impossible by the profile/invertibility argument above, so
  `Q(K_4)<=3<4`. The stronger `no <3>` statement depends on claim 07.

---

## 4. Independent recomputation — `round17_ftilde_axioms`

- Exact `S_{1/5}` profile `[2,4,2,2,4,2,2]`, balanced, flat at `[1,7,11,13]`,
  mask-3 spectrum `(2/5,2/5,1/10,1/10)`, entropy power `5^10/2^6=9765625/64`,
  `17/10 < H < 9/5`, `c=1/625<1/256`, Choi matrix `[[1,2],[2,1]]` with
  entrywise square determinant `-15`, rank 2, powers ranks `2,4,8`.
- Exact `Q_{12/13}` profile `[2,4,4,2,4,2,2]`, balanced, mask-3 spectrum
  `(4/13,4/13,4/13,1/13)`, entropy power `13^13/2^24`, `9/5<H<19/10`,
  `c=64/13^4<1/256`, optimizer saturation `(4/13)^3(1/13)=c`; integer
  comparisons `13^13<2^50` and `13^65>2^237` verified.
- `W_4` profile `[2^7]`, flat exactly at `[3,5,9]`, not balanced, mask-1
  spectrum `(3/4,1/4)` with `H<1`, mask-3 spectrum `(1/2,1/2)` with `H=1`.
- `a_1,a_2` profiles `[1,4,4]`, `[4,1,4]`, direct sum `[5,5,8]`,
  `M^theta` values `2,4,sqrt(40)`, `6<sqrt(40)<7`; `U_2 (+) U_3 = <5>_4`
  exact (dims corrected: the first draft call used wrong dims and was fixed
  before commit; results record the corrected `True`).
- Laminar masks/pairs (`k=3` party masks `[1,5,3]`; `k=4` non-singletons
  `[3,5,9]`; crossing pairs false, nested pairs true); all comparisons to
  the target result fields match.
- Toy semiring: grid supermultiplicativity/monotonicity, `w<=v`,
  `F_w(s)=2,F_w(t)=1,F_w(st)=4 !=2`, `w((s+t)^12)=11233873`,
  `11233873*2^12>7^12`, upper bound `<=4^n` for `n<=8`, one-generator
  linearity.
- Determinant slack: exact ladders `n=1,2,3` for `S` and `Q` match target
  strings for `eps_n` and Pinsker lower bounds; `ln2` partial sum
  `53056/76545>2/3` verified.
- Declared pairs: committed `R17SPEC3-07` profiles match target; independent
  reconstructions match for `Delta_4/M_2` (`[4,4,4]` each via `<4>_3` and
  `M_2` tensor), `OA±`, twisted pair, `T1_m/T2_m` (`m=1,2`); products and
  exponents verified: `2^6`, `2^20`, `2^16`, `2^40`, `2^18`,
  `5242880=20*2^18`.
- Cyclotomic certificate: `H_2` over `Q(sqrt2,i)` is unitary with `H_2^2=I`;
  all seven cut Gram-similarity identities `G'=A_S G A_S^†` hold for
  `S,Q,W_4,U_2^4`; genuine 2x2 and 4x4 SWAP matrices are unitary over `Q(i)`.
  The target's `swap2_qi()` returns the identity matrix, so its
  `SWAP_unitary_over_Qi` check is vacuous (`D8`).
- Exact `M^theta` scale issue (`D8`): BCFLN's `M^theta` is the log-sum
  `sum theta_b log2 R_b`; ftilde defines `M^theta` as the product
  `prod R_b^{theta_b}` yet prints `E_theta <= M^theta` (mixing log and
  F scales). The intended product inequalities are correct after
  exponentiation, but the notation should be fixed.

---

## 5. Discrepancy register D1-D8

- **D1 (ftilde proof gap).** Theorem 1(6) `F~` superadditivity proof: from
  single-copy direct-sum `F_theta` inequality, taking `n`-th roots and sup
  yields only `max(F~_A,F~_B)`, not `F~_A+F~_B`. The single-copy `E_theta`
  direct-sum inequality is sound; the regularised superadditivity is not
  proved.
- **D2 (ftilde refuted subclaim).** The additive equivalence
  `F~ additive iff R(A+B)=R(A)+R(B)` and the "automatic" inequality
  `R(A+B)>=log2(2^{R(A)}+2^{R(B)})` are false as stated. Exact counterexample
  `A=<2>_4, B=<3>_4`: `A+B=<5>_4`, `F~(A+B)=5=2+3` (additive), but
  `R(A+B)=log2 5 != log2 6=R(A)+R(B)`. The correct R-scale equation is
  `2^{R(A+B)}=2^{R(A)}+2^{R(B)}`; the "automatic >=" is exactly the unproved
  superadditivity statement.
- **D3 (ftilde proof gap).** `Psi_theta` reduction: only
  `Psi<=F~<=F^theta`, `Psi=F^theta` on `T_theta`,
  `(star)=>F~=F^theta`, and `T_theta`-decomposability `=>` equality are
  established. The claimed chain `F_theta<=Psi` off `T_theta`,
  `F~<=Psi`, and the equivalence `F~=F^theta <=> Psi=F^theta <=> (star)` are
  not proved; the target proof reverses `Psi<=F~`.
- **D4 (k4 source/definition).** CVZ Def 1.1.1 graph tensor parties are the
  vertices, not edges; true `T_2(C_4)` equals `K_4` after a local bit swap at
  party 0. Target's equality check uses identical formulas (tautological).
  Downstream Q~=4 is invariant under local/party permutation.
- **D5 (k4 proof gap).** Product-pairing Theorem 5(i) Step 3 assumes a basis
  vector is a non-zero-divisor; the hypothesis only provides one in the
  3-dimensional span. `Q(K_4)=2` not established; this audit records
  `Q(K_4) in {2,3}` (lower `<2>_4`, upper `<=3` by the `<4>_4` profile
  contradiction).
- **D6 (k4 certificate bug).** `degeneration.balanced_table` reports
  `singleton_cut_ranks=[mask1,mask3]` (mask3 is non-singleton) and uses
  rank-only `min_cut_rank==4` as balancedness; e.g. OA rows show `[4,16]`.
  Independent flatness on `[1,7,11,13]` verifies all five tensors are
  balanced; the general criterion remains inadequate.
- **D7 (k4 separation justification).** The listed invariants do not separate
  `T_trivial` from `T_pauli`: both have profile `[4,4,16,4,16,4,4]`,
  stabilizer dim 9, identical pair-multiplicity profiles and subrank 2.
  Non-GL equivalence comes from committed `round17_fourparty_nonflat` data
  (partial-transpose invariant), not from the listed invariants; the cocycle
  asymmetry is only a monomial gauge invariant.
- **D8 (source/hygiene qualifications).** `M^theta` scale mismatch; SDW26
  Thm 1.1 scope is d-mode/singleton quantum functionals, not general laminar
  bipartition `theta` (use VZ26 Thm 6.8 for spectrality); target
  `swap2_qi` returns identity (vacuous SWAP check); k4 notes say "remaining
  three 2|2 cuts" where only two remain; "all support/quantum functionals
  take value 4" is false for non-singleton weights (e.g. OA at
  `theta=delta_{AB|CD}` gives `F^theta=16`; only the minimum gauge is 4).

---

## 6. Qualification register Q1-Q14 and open-risk register R1-R8

Qualifications (Q1-Q14): exact ftilde arithmetic matches target; toy no-go
exact and strategy-only; declared pairs and D4/Q8 blindness verified;
cyclotomic/unitarity certificates true (identity SWAP check vacuous); k4
structural profiles/label map/ranks; all monomial boxes; slice delta
certificates; tightness/stabilizer table; Wedderburn block/six-term/endpoints;
`Q(K^(N))` proof valid; OA/twisted intervals sound; secondary single-copy 4
refutation; k4 primary source/theorem usage verified; ftilde primary
source/theorem usage verified with SDW scope note.

Open risks (R1-R8): F~ multiplicativity/additivity remain open and no new
spectral point; `Q(K_4)=2` (and dependent values) unproved; rank-only
balanced certificate not reusable; Psi/(star) reduction one-directional;
exact `Q~(OA±)`/twisted values open and no separator; 2026 preprints pinned
by version/URL and extraction may misnumber/omit notation; audit is on
committed artifacts with small certificates independently rebuilt, not a
full symbolic re-proof; no-substitution scope is data-only sibling reads.

---

## 7. Verdict ledger (30 target claims)

Statuses: **replicated** (16), **replicated_with_qualification** (10),
**not_established** (3), **partially_refuted** (1).

- `not_established`: `R17FTILDE-02` (F~ superadditivity proof invalid),
  `R17FTILDE-06` (Psi/(star) chain and converse unproved), `R17K4-07`
  (product-pairing proof gap; `Q(K_4) in {2,3}`).
- `partially_refuted`: `R17FTILDE-03` (deficit formalism sound except the
  false `R(A+B)=R(A)+R(B)` equivalence and automatic inequality, with exact
  `<2>_4/<3>_4` counterexample).
- `replicated_with_qualification`: `R17FTILDE-10,11,12`;
  `R17K4-01,08,09,13,14,15,18` (reasons in `results.json:
  verdict_ledger` and D4-D8).
- Remaining 16 claims replicated with exact independent recomputation or
  verified primary theorem numbers.

---

## 8. Novelty and determinism / test coverage

Novelty is bounded: all asymptotic conclusions rest on cited primary
theorems (VC17 Thm 1, CVZ Thm 1.1.37/3.19/3.24/3.30, VZ26 Thm 6.8, ALP Prop
8.15, BCFLN Thm 4.24/Prop A.1/App B, Strassen, Flanders); no priority is
claimed. This lane contributes the independent exact recomputations, the
proof-gap/refutation findings (D1-D8), the 30-claim verdict ledger and the
honest open-risk ledger.

`tests/test_round17_wave7_audit.py` checks target schema/counts/hashes/static
cleanliness, independently recomputes both lanes' small certificates, checks
the declared-pair crosscheck, the 30-row verdict ledger and register sizes,
the no-substitution/static audit, manifest source/result hashes and a fresh
deterministic rebuild equality with the committed results JSON. Bounded exact
computations certify finite identities/ranks/orderings only and never promote
a finite check to an unbounded theorem.

## 10. Post-audit target remediation (after Wave-7 integration)

Target lanes repaired: ftilde `R17FTILDE-02` retracts F~ superadditivity
(only single-copy E_theta direct-sum inequality proved; nth-root/sup gives
max not sum); `R17FTILDE-03` replaces R-additivity by
`2^{R(A+B)}=2^{R(A)}+2^{R(B)}` and records counterexample A=<2>_4, B=<3>_4;
`R17FTILDE-06` restricts to proved Psi<=F~<=F^theta, Psi=F^theta on T_theta
and sufficiency (star)/T_theta-decomposability=>equality; notation M_log vs
M product, SDW singleton scope, support value min-gauge, and SWAP matrix fixed.
k4 `R17K4-01` corrects CVZ parties=vertices and verifies true T2(C4) equals K4
up to local bit swap at party 0; `R17K4-07` retains Q(K4)=2 via claim09 slice
bound N=2 + <2>_4 box while recording product-pairing d_B=3 gap; `R17K4-08`
Q(T_trivial)=2, Q(T_pauli) in [2,3]; `R17K4-13` cites committed PT invariant
for Ttrivial/Tpauli; `R17K4-14` balanced_table singleton masks/flatness fixed;
`R17K4-18` no <4>_4 => Q(K4)<=3; min-gauge/support wording fixed. Audit results
and manifest refreshed; historical discrepancy/verdict registers retained.
