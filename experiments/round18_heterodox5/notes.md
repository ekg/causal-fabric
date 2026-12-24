# Round-18 Wave-7 lane `round18_heterodox5` — independent heterodox audit of wave-4/5/6 promoted results, supersession, docs and manifests

Owner `round18-heterodox5` · prefix `R18HET5-` · round 18 · active goal
`my0rmxio-n1hkoc` · directory `experiments/round18_heterodox5/` · runner
`python3 -m experiments.round18_heterodox5.run_all` · tests
`python3 -m pytest -q tests/test_round18_heterodox5.py` · audited base/head
`d82f2b9`.

This lane owns only `experiments/round18_heterodox5/**` and
`tests/test_round18_heterodox5.py`.  It reads the 39 committed
`experiments/round18_*` lane artifacts and root documents only as
text/JSON/TSV (never imports, executes or edits them); 234 committed lane
artifacts (manifest/results/claims/notes/core/sections where present) plus
the six root documents (240 total) are SHA-256 pinned in `manifest.json`.
All arithmetic is exact: Python `int`, `fractions.Fraction`, GF(2) bit-mask
cyclic polynomials, exact rational ranks, exact integer/Fraction entropy
comparisons by crossed rational powers, and bounded finite grids.  No floats,
RNG, wall clock, third-party library or sibling-lane import is used.  Bounded
computations certify finite facts only.

Startup primary-literature verification (executed before lane files were
written): `web_search` response ids `my0zb2bngu053d` (DM18 Example 1.6,
Landsberg Theorem 4.1/title rank, CVZ Proposition 1.6) and
`my0zb2m1atdq1v` (Kleinberg arXiv:1605.08416, KMZ arXiv:2002.09472,
HSMR2019); `fetch_content` response ids `my0zb5w0ch4nkd` (arXiv:1606.06701
abstract) and `my0zb60cz90lg1` (arXiv:2002.09472 abstract, v3/DA DOI).
Exact URLs/DOIs/theorem labels are in `sections.py` and `data/results.json`.

---

## 0. Short verdict

The strongest new wave-4/5/6 theorems and finite certificates survive
independent exact recomputation.  **No promoted mathematical theorem of the
11 new lanes is refuted.**  However the audit found two classes of real
defects that must be preserved and routed to the coordinator:

1. **A sibling code bug in `round18_spectral_exotic2/core.py` `kron_tensor`**
   (`idx = tuple(a * b ...)` instead of mixed-radix `a*d2+b`), which
   collapses tensor-product labels.  Consequences:
   - claimed `K1(W3 ⊗ W3)=6` is wrong; the proper tensor product has
     `K1(W3 ⊗ W3)=12` (so raw `K1` multiplicativity still fails: `12 != 4`,
     but the reported witness value is wrong);
   - the claimed `phi_K` multiplicativity refutation `phi_K(W3⊗W3)=3 != 4`
     is **invalid** for that witness: proper `K1=12` gives
     `phi_K=(1+sqrt(49))/2=4=2·2`;
   - the lane's `M^theta` multiplicativity witness `W3⊗Tx` profile is wrong
     (`[1,2,2]` instead of proper `[2,4,4]`), so its `results.json`
     `multiplicative=false` is an artifact that contradicts its own claim
     text (and true cut ranks multiply: `W3 [2,2,2] * Tx [1,2,2] =
     [2,4,4]`).  The other `M^theta` conclusion (additivity fails, exact
     `108>100`) is independently confirmed.
2. **Documentation/lane-claim integration lag.**
   - `GOAL_SPEC.md`, `report_round18.md`, `STATUS.md` still state 27 lanes,
     4,397 total claims (387 Round-18), 3,491 tests/282 files; current
     committed repository has 39 round18 lanes, 4,557 root claims (547
     Round-18: 375 proved / 123 independently reproduced / 35 conjectural /
     14 refuted), 294 test files.
   - `manuscript_round18.md` section 4.3 still says trivial `n=2..5` remain
     open, upper `4^n-1`, intervals `[6,16]`/`[6,12]`, and Appendix A omits
     all 11 new lanes.  (Note: manuscript reference 25 listing M. Christandl
     is CORRECT; live arXiv:2503.22633 has six authors including Christandl.
     The opposite claim in `R18MANA-13(e)` is refuted: D04/D15.)
   - committed lane claim `R18CN2E-08` still says trivial `n=2..8` open and
     root `R18CTN2-07` `strongest_objection` still says target 13 is not
     obstructed; both contradict `R18CN6-04` and supersession notes in
     neighbouring rows.

All other confirmed results and the exact discrepancy/verdict ledgers are
below.  No target file was edited; all findings are recorded here.

---

## 1. Confirmed strongest new results (exact recomputation)

### 1.1 Crossing-cut Sylvester theorem and target obstructions (`R18CN6-03/04`)

The proof is valid: singleton flattening rank `N` of `T_omega` forces every
local map `A_i` to have rank `r`; the `{02}|{13}` flattening is an `N^2`
weighted permutation matrix; `rank(A_0⊗A_2)=rank(A_1⊗A_3)=r^2`; Sylvester
twice gives `r >= 2r^2 - N^2`, i.e. `2r^2-r <= N^2`.  Exact independent
checks: n=1 profiles for both twists `[4,4,16,4,16,4,4]`; structural
singleton disjointness and crossing bijections n=1,2,3; `r_max(1..8) =
3,11,45,181,724,2896,11585,46341` with boundary certificates
`2r^2-r <= N^2 < 2(r+1)^2-(r+1)`; targets
`4,13,46,163,582,2076,7415,26483`; trivial obstructions
`2·11^2-11=231<=256<276` and `2·45^2-45=4005<=4096<4186`; `N/2<target`
holds n=1..6 and fails n=7,8.  The bound is not tight (`r_max(1)=3` vs
exact `Q=2`) and does not improve the asymptotic endpoint 4.

### 1.2 Group-algebra `4^n-2` theorem (`R18CGA-03` Theorem CGA-1)

Independently confirmed at both exact-certificate and proof-step level.
Exact checks: `n=1` Fourier `(H^⊗4)T_trivial` support 16 all coefficients
16; `(H^⊗4)T_pauli` support 64 with +8 on 48, -8 on 16 and exact sign
formula; Pauli basis `I,X,Z,XZ` satisfies all 16 products and 64 cocycle
triples; Wedderburn change `(Q^⊗3)S_pauli = 4·M_2` exactly (where
`M_2=sum E_ij⊗E_jk⊗E_ik`); `(H^⊗3)S_trivial=16<4>_3`.  Proof audit: Case A
(rank Psi=D-1) yields diagonal `M_eta`, `R_u` diagonal rank ≤1, disjoint
supports `U_q`, circulant rank `r_q<=3`, support ≥D/2 contradicting
`(D-1)D/2>D`; Case B (rank Psi=D) gives off-diagonal vanishing, coordinate
partitions, singleton `2×2` minor coefficient `mu2(ua+n11 va)` (exact
coefficient extraction checked on 8 rational instances) and double-block
minor contradiction.  Character-2 exclusion and asymptotic blindness
`(4^n-2)^{1/n}->4` are correctly stated.

### 1.3 Moment-asymptotic hierarchy/nonadditivity (`R18MAS`)

`W_3` and `D_2` both have singleton profile `(2/3,1/3)`; `D_2` filter
squared weights `(1,1/2)` attains flat `(1/2,1/2,1/2)`.  Exact entropy grid
over the W-class polytope (denominator 12; all rational points with
`lambda_i∈[1/2,1]`, sum≥2) has maximum exactly `3h(2/3)` at `(2/3)^3`
(no point exceeds it by exact rational-power comparison).  Single-cut
entropy sup is 1 bit; product is 8; joint sum sup is `27/4 < 8` (`27<32`).
`p_4` weights sum 1 with exact marginals `(1/2,1/2,0,0)`,
`(1/3,1/3,1/3,0)`, `(1/4,1/4,1/4,1/4)`.  F_2^2 cocycle census: 16
normalized cocycles, 2 coboundaries, `H^2` dim 3, bicharacter split 8/8.
Conditional dependencies (VBCLNWZ25 rational polytope/Thm 1.4, WDGC13
W-pyramid, GL relations) are correctly labelled cited premisses.

### 1.4 `Q(M_5)`/rectangular/rank sandwiches (`R18MMRS`)

Leg-0 slice formula `rank S(C)=r·rank(C)` confirmed on M_2/M_3 samples;
Strassen 7-term bilinear map equals M_2 on all 16 basis pairs; Kronecker
square `M_2⊗M_2=M_4` exact; coordinate matchings of sizes 1,2,6,9,12,15
for `r=1..6` restrict `M_r` exactly; rectangular ledger 64 formats, 61
exact and 3 open cyclic `(3,4,4)` windows `[7,8]`, KMZ formula S3-invariant
and exact; T(G_3) support 64, singleton row-disjoint rank 8, crossing
permutation rank 64, exact rational `<4>_4` contraction from characters
`(3,5,6,7)` pairs `{0,4},{1,3},{6,7},{2,5}` lambdas `±1/16`; upper 7 by
`<8>_4` contradiction.  Odd-side upper `Q(M_5)<=14` and rectangular
windows rest on the unformalized Zariski generic-basis lemma and the
unrefereed Hexagon note, preserved as qualified risk; no priority claimed.

### 1.5 Spectrum-monotone no-gos and T_sk/S_prime (`R18SM2`)

Cut-rank witness vectors `(2,2,1),(2,1,2),(1,2,2)` with determinant -5;
candidate axiom failures (S1, S2, geometric mean, max/min) exact; support-
only no-go witnesses both full support 8 with GL values 1 vs 2; minrank
`Td=1` vs `Tx=2` under `A0=[[1,1],[0,0]]`; skew space rank-one free
(minors `gamma^2,beta^2,alpha^2`) and no rank-1 element; `T_sk/S_prime`
matched flat scalar Gram profile `[3,3,3]` (Gram `2I_3`), maxrank 2 vs 3
(S_prime witness `-(N1+N2+N3)` det -2), skew `d=2` blow-up rank 6.
`SM2-04` full 25+6 partition scan is bounded and was read as a finite
certificate; named profiles and the T_sk/S_prime separation were
independently reproduced.

### 1.6 Spectral-exotic no-gos (`R18SPX2`, with sibling bug finding)

Confirmed: commutator span dim 0→1 under invertible filter
`I⊗[[1,1],[1,2]]⊗I` (det 1) on `<2>_3`; Koszul K_p ranks for 9 declared
3-party tensors (M2 `[4,16,16,4]`, Delta_4 `[4,12,12,4]`, T_sk `[3,9,3]`,
S_prime `[3,8,3]`, `<3>_3 [3,6,3]`, `<2>_3/W3/Tx [2,2]`); `K1(<r>_3)=r(r-1)`
=2,6,12; `K1(W3 ⊕ Tx)=12 != 4` (direct sum uses correct offset code);
rank-product nonadditivity `6·18=108>100`; matroid basis count on W3
flattening 2 before and 5 after the det-1 shear; support size
nonmonotonicity 2→8.  **Bug:** `kron_tensor` uses componentwise product
`a*b` instead of mixed-radix indexing.  Proper W3⊗W3 has K1=12 (not 6),
proper phi_K=4=2·2 (so the claimed phi_K refutation is invalid), proper
W3⊗Tx profile `[2,4,4]` (so `M^theta` is multiplicative and the sibling
results boolean `false` is an artifact).  Raw K1 multiplicativity still
fails with the proper value 12 != 4.  `k111_dim`, grouped 4-party Koszul
ranks and Cayley hyperdeterminant values were not independently recomputed
(recorded residual gap).

### 1.7 CA general layout invariants (`R18CAG`)

Independent GF(2) ring checks: extended-Euclid inverse product 1 for all
enumerated units `n<=14` (13,824 units, 538 fixed, 6,643 distinct pairs);
tau involution and decimation commutation for n<=10; all 38 Rule-150 rows
`n∈[4,60]` with `3∤n` satisfy `P_n Q_n=1`, `Q_n=D_k(S^3)`, support
3 vs 2k+1, fixed radii 1 vs floor((n-1)/2), layout radii 1 vs k, shared
min gap 0 if n≡1 mod3 else 1, max gap floor((n-1)/2)-1 at m=1; fixed-
layout power law `rho(p^k)=k rho(p)` in regime; Frobenius identity and
layout invariance; radius-one BFS (forward generator steps only) gives
n=11 `p=7` depth 2 and `tau(p)=1754` depth 31 (matching the lane claim);
3|n reachable units are shifts only; `rho_circ` n=7 witness
`rho_circ(2)+rho_circ(25)=2<3=rho_circ(50)` and `rho_span` n=8 `2<3`.  Bridge interpretation qualified: layout-minimized coordinates are
per-tensor declared minima, not shared-layout and not functions of B.

### 1.8 Group-cocycle/Alt_3 decoupling (`R18MMD`)

Group profiles flat scalar Gram `[d,d,d]` for V4/V4_Pauli/S3/D4/Q8/Z3/Z4/
Z2^3_Pauli; Delta_d profiles flat; block slice patterns dim/maxrank/rank-
one-span exact, no rank-one in `[2]` block `W={C⊗I_2}`.  `Alt_3`: flat
profile `[3,3,3]` (Gram `2I_3`), skew 3-dim slice space maxrank 2,
rank-one-free, all 343 monomial boxes max 2 with 6 maximizers, exact
Krishna-Makam 5-term decomposition equals `Alt_3`, Q=2 via box+slice
argument; p4 certificate; omega upper `74111/31250<3` and witness
`2^5>4^2`.  R(Alt_3)=5 lower and Wedderburn Q maps for S3/D4/Z2^3 remain
cited certificates (not rebuilt); Q~(Alt_3) in [2,3], R~ in [3,5] open.

### 1.9 Coherent `n=2` exact lemmas (`R18CN2E`)

Targets and minimality exact; `c^2` bracket `729^2` vs `12^3·256` and
`13^3·256`; n=1 boxes `<2>_4` both twists; n=2 boxes exact 6-term
contractions both twists with consistent last-leg rescaling; second box
size 6; trivial crossing rank 16/256; diagonal-slice N/2 table obstructs
targets n=1..6 and fails n=7; N=16 preimage table 15,13,11,9,7,5,3,1 and
Pauli Z-rank 1,1,0,0; N=8 saturation contraction exact.  CN2E-04
Fourier/Pauli normal-form symbolic lemmas and CN2E-06 Pauli singleton step
were audited structurally, not line-by-line formalized.

### 1.10 Source novelty and manuscript audit

Independent arithmetic: Kleinberg binomial inequality
`sum_{k<=floor(n/3)} C(n,k) < 2 C(n,floor(n/3))` holds n=1..40; rate
identities exact (`c^3=729/16=(27/4)^2`);
CLVW box `[[0,1],[0,3],[0,2]]` selects 2 matching terms of M_2 and all 64
size-3 boxes have max monomial matching 2; p4 sum 1; source metadata keys
and 34 fetch records present; unrefereed/Hexagon/mirror/KMZ-version clash
caveats preserved.  Documentation findings are in Section 2.

---

## 2. Supersession, docs and counts audit

Current committed repository state at `d82f2b9` (excluding this new lane):
39 `round18_*` lane directories; root `claims.tsv` 4,557 rows (547
Round-18: 375 proved / 123 independently reproduced / 35 conjectural / 14
refuted); no duplicate ids; all 11 new lane prefix sets present and
sequential in root.  All 39 lane manifests have matching results
SHA-256/bytes, owned-source hashes and claim counts; no floats or
`Fraction(` tokens in lane results.

Stale items found (documented in D01-D08):
- `GOAL_SPEC.md` G14 / `STATUS.md`: 27 lanes, 4,397 claims, 387 Round-18,
  3,491 tests/282 files; omits new lanes.
- `report_round18.md`: 27 lanes; no wave-4/5/6 ledger rows; trivial
  target 13 described open in item 3.
- `manuscript_round18.md` section 4.3: trivial `n=2..5` open,
  `Q(T_trivial^{⊗n})<=4^n-1`, intervals `[6,16]`/`[6,12]`; Appendix A
  omits new lanes; ref. 25 wrong author (Christandl); 13 Theorem/Lemma
  markers, 28 references, proof blocks structurally present except 5.2/5.3
  prose-derivation caveat.
- committed lane `R18CN2E-08` says trivial n=2..8 open; root `R18CTN2-07`
  strongest objection says target 13 not obstructed (both contradict
  R18CN6-04).
- `R18CN6-09` lower table from `<2>_4`, `<6>_4` gives trivial n=3 12,
  n=5 72, weaker than committed R18CN2E-07 lower bounds 16, 96 (not
  contradictory, reconciliation recommended).
- `R18COHAUD-14` snapshot says Q(T(G_3)) unconditional upper 8;
  `R18MMR-13` improves to `[4,7]` (snapshot wording).
- lane-level claim statuses use noncanonical vocabulary (`qualified`,
  `conditional`, `open`, `proved_conditional_*`, `scoped_structured_no_go`);
  root normalizes them.

Preserved historical negatives: root Round-18 has 14 refuted rows; prior
audit refuted/qualified ledgers remain in committed lane files.  No old
claim contradicts a promoted theorem except the stale rows above.

---

## 3. Verdict ledger and discrepancies

26 verdict entries (computed in `results.json.summary.verdict_counts`):
confirmed 11, qualified 11, refuted 3 (V21 documentation integration, V25
sibling kron bug witnesses, V26 manuscript_audit Christandl author claim),
open 1 (V24 omega/exotic frontier).  Discrepancy register D01-D15 (high 1,
medium 6, low 4, informational 4) is in `data/results.json` check C16;
D14 is the sibling `kron_tensor` bug, D15 is the false manuscript_audit
author claim, D03 is stale manuscript section 4.3, D05/D06 are stale claim
rows.

No promoted theorem of the 11 new lanes is refuted.  The V25 refutation is
a witness/subclaim refutation inside R18SPX2-05/07 plus a results/claim
contradiction, not a refutation of the general no-go that Koszul ranks fail
the spectral axioms (raw K1 multiplicativity still fails with proper
values).

---

## 4. Open ledger and residual risks

- `omega>2`; exact `Q~(T_trivial), Q~(T_pauli)` in `[9/2^{4/3},4]`;
  exact `Q(T_omega)<=N/2` general (open); exact `Q(M_m)` m>=5; exact
  `R(M_3)`; `Qbar` over Q; exotic universal spectral separator; exact
  `Q~/R~` of `Alt_3`; exact `Q(T(G_3))`; k=4 analytic rank/char-2;
  layout-free operational causal cost.
- Symbolic proofs (CGA-1, crossing Sylvester, diagonal-slice, moment
  flat-maximality, ca_general bridge) audited structurally, not
  proof-assistant formalized.
- Unrefereed sources: Hexagon 2612.04515v1 (AI-generated, mirror-only,
  Lean unverified), VZ26, VBCLNWZ25, Alman-Li; KMZ version-numbering and
  field-scope caveats; WDGC13 classification cited.
- Residual verification gaps: k111-dim/4-party grouped Koszul ranks,
  S3/D4/Z2^3 Wedderburn Q maps, R(Alt_3)=5 lower bound, graph C4/P4/K13
  profiles came from committed/cited certificates rather than fresh code.
- No full pytest or heavy scan was run; lane-local checks only.

---

## 5. Reproduction, owned files, hygiene

```
python3 -m experiments.round18_heterodox5.run_all
python3 -m pytest -q tests/test_round18_heterodox5.py
```

Runner writes deterministic canonical `data/results.json` (sorted keys,
indent 2, trailing newline, no floats/Fraction tokens) and `manifest.json`
with SHA-256/bytes of results, owned sources and all audited targets.
16 checks, 0 failures.  Owned files: `__init__.py`, `core.py`, `sections.py`,
`run_all.py`, `notes.md`, `claims.tsv`, `manifest.json`,
`data/results.json`; test `tests/test_round18_heterodox5.py`.

Caps declared in `results.json.parameters.caps`: flattening local dim ≤16,
unit census n≤14, Rule-150 n≤60, fixed-power n≤14, BFS radius-one n≤11,
Koszul p≤3/dims≤4, coordinate matching r≤6, diagonal-slice N≤256, target
n≤8, entropy grid denominator 12.  All finite checks certify finite facts
only; no priority or completed-theory claim is made.
