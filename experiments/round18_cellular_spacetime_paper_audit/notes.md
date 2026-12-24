# Round-18 lane `round18_cellular_spacetime_paper_audit` (R18CSPA-) — notes

Independent adversarial proof/source/consistency audit of the standalone
manuscript `manuscript_cellular_spacetime.md` (target base commit `ebd1210`,
"Integrate round18 CA characterization lane, claims, registration and manifests").

Owned paths: `experiments/round18_cellular_spacetime_paper_audit/**` and
`tests/test_round18_cellular_spacetime_paper_audit.py`.  Root docs, manuscript,
extraction note and all sibling lanes were read as committed text/JSON/TSV
only; nothing was imported or edited outside the owned paths.

All audit arithmetic is self-contained and exact (Python `int` bit masks,
GF(2) linear algebra, integer Gram matrices, `fractions.Fraction`, exact finite
partition refinement, exact finite-group BFS).  No floats, RNG, clock,
third-party or sibling-lane imports (AST scan in lane tests).  Bounded caps are
declared in `results.json conventions.caps`; finite checks certify finite facts
only, and all-`n`/all-`d` claims are audited structurally and by the cited
analytic lane proofs.

---

## 1. Verdict ledger (26 items: 17 confirmed, 8 qualified, 1 refuted)

The full ledger is `results.json verdict_ledger`.  Highlights:

**Confirmed by independent exact recomputation**

- **V01 Theorem 3.1** (Rule-150 inverse formula/support/radius/distinctness):
  for all 38 `n in [4,60]` with `3` not dividing `n`, `P_n Q_n = 1`, residue
  support `{e : e mod 3 in {0, n mod 3}}`, weight `2k+1`,
  `rho(P_n)=1`, `rho(Q_n)=floor((n-1)/2)`, `P_n != Q_n` iff `n>=5`; also
  cross-checked against exact extended-Euclid `ring_inverse`.
- **V02 Theorem 3.2** (code duality/flat Gram): `lambda_{C^perp}=lambda_C` on
  all proper nonempty labeled cuts for **all invertible matrices at n=2,3**
  (`10,500` cut rows), the graph-code identity `C_P^perp = C_{(P^T)^{-1}}`,
  exhaustive Rule-150 cuts `1022` at n=5 and `16382` at n=7, and the exact
  integer flat-Gram identity `G^2=2^{n-lambda}G`, `rank G = 2^lambda`,
  `trace G = 2^n` on n=4 sampled cuts and n=5 small-side cuts.
- **V03 Proposition 3.3** (Hadamard): exact integer identity
  `H^{⊗2n} T_P = 2^n T_{(P^T)^{-1}}` for all 178 tested invertible matrices
  (all n=1,2,3 plus n=4 spots); with `H_norm = H/√2` this is the claimed
  normalized unitary identity.
- **V09-V11, V13, V14** (streaming/nonlinear laws): exact Myhill-Nerode
  `q_min(P_n)=4`, `q_min(Q_n)=2^{2 floor((n-1)/2)}` for `n=5,7,8,10,11,13`
  (states up to 4096), delay monotonicity `0` violations; suffix-profile equals
  Mealy on all `276` rules `W<=2` plus a deterministic `2053`-rule `W=3`
  sample and all `16` past-window rules on `[-2,-1]`; all-256 ECA distribution
  `{1:6, 2:22, 3:88, 4:140}` (using the reduced minimal dependency hull, as in
  the committed lane) with full-dependency split `{3:88, 4:130}`, left-permutive
  10 rules `q=4`, right-permutive-only 8 rules `q=3`, `{1,127,128,254} q=3`;
  all `492` non-constant symmetric rules `W<=6` (counts `6,10,16,26,42,68 =
  2F_{W+3}`); class-A `q=W+1` for all 30 single-point rules `W<=4`, partial
  subcube `W=4` values `16,9,6,5`, AND-shift powers `W<=2`.
- **V15, V17** (higher dimensions): product-mask `Omega_min=N(2Σrho_i+k)`,
  strict box>axis inequality and `(7,7,7): 9261>3087`; `R_{2,2,2}` has exactly
  128 odd-weight units and all are involutions (so the first non-involutive
  symmetric 3-torus pair is `(2,2,5)` as claimed); box rows exact.
- **V19-V21** (word metric/composition/Frobenius): exact BFS in `G_n=<S,P_n>`
  for `n=5,7,8,10,11,13` reproducing `d_n = 3,7,4,6,31,21`, yet `|G_n|=n d_n`,
  `D_1(S^sP^j)=j+min(s,n-s)`, composition defect formula and maximum
  `d_n+n`/`d_n+n-1`; order recurrence `ord(P_{2^A})=2^{A-1}` and
  `ord(P_{2^A m})=2^A ord(P_m)`; weight-7 defect family `n=8,16,20` gives
  `R_pq = n/4+1` or `n/4+2` with defect `n/4-1` or `n/4`; layout conflict
  `n=7,11,13,17` has twist argmins `{1,n-1}` disjoint from `R_circ` argmins and
  `R_circ=2` (n=7) / `3` (n>=11); `B_h` family (120 rows `h<=5,k<=12`:
  product/weight/radius/`rho_circ=h vs k`, equality only `(1,1,4)`) and unit
  criterion `gcd(d,n)=1` (177 rows).
- **Unit census:** independently recomputed `13,824` units `2<=n<=14`,
  `538` tau-fixed under `tau(p)=rev(p^{-1})`, `6,643` distinct inverse pairs;
  `n<=12`: `3,457` units, `1,548` distinct pairs — all match the cited
  R18CAG/process2 numbers.
- **Partitioned 2-block closure:** exact closure sizes `48,360,3072,24480` at
  `n=4,6,8,10` (11 generators), with `P_8,Q_8,P_10,Q_10` outside.
- **V24/V25** (bibliography/separation): HSMR2019 DOI, MFCS2020 DOI, KARI2024
  URL, response ids, prior-art caveat, unrefereed-notes flag, "no priority
  claim", explicit separation from `manuscript_round18.md`; excluded-programme
  tokens (`tensor-coherent`, `matrix-multiplication`, `moment`) occur only in
  exclusion contexts.

**Qualified / refuted**

- **V12 Theorem 4.4 (refuted "In particular" clauses, D03):** the binomial law
  `q_min(W,theta)=C(W,theta-2)+C(W,theta-1)+C(W,theta)` is confirmed for
  `W<=8`, all `theta`, by both profile and Mealy; the manuscript's
  specialisations are off by one: exact values are `q_min(W,1)=W+1`,
  `q_min(W,2)=W(W+1)/2+1 = 3,4,7,11,...` (`W=1..10`), `q_min(W,W+1)=W+1`
  (`W>=1`, AND-type threshold), `q_min(W,0)=1` (constant rule).  The displayed
  formula itself yields `W+1` at `theta=W+1`, so the manuscript contradicts its
  own formula and committed R18CNL4-05.  Also `q_min(W,theta)=Theta(W^3)` fails
  at `theta=1` and `theta=W+1` (both `W+1`); the correct statement is
  `O(W^3)` with `max_theta q_min(W,theta)=Theta(W^3)` and strict `<2^W` for
  `W>=3`.
- **V06 Theorem 3.6 (qualified, D01/D02):** stated coordinate values are
  confirmed by spot checks/cited lanes, but the standalone paper gives no
  `*Proof.*` block or QED for this promoted theorem; and the causal-area symbol
  `A` defined in M1 (`A=Σ_s∏_i(2u_{s,i}+1)`) conflicts with `A_min=dep(f)` in
  Theorem 3.4/§7.1 (see D02).
- **V07/D05, V16/D06, V18/D08-D09, V19/D04, V22/D07, V26/D10:** proof wording,
  notation and scope defects listed in the discrepancy register.

## 2. Manuscript structure findings

- `20` QED markers, `17` `*Proof.*` blocks, **all 17 terminate with QED**.
- **Theorem 3.6** is the only promoted theorem-like statement with no proof
  block and no QED in its block (unprotected theorems = `['3.6']`).
- Embedded proofs ending in QED without a `*Proof.*` header: Theorem 3.7
  (line 500) and Section 6.1 word metric (line 946).
- Orphan QED: line 902 ends Section 5.4 with QED but Section 5.4 contains no
  theorem statement or proof header (scaling/dichotomy/Frobenius prose).
- Literal unresolved placeholder in the Theorem 6.1 proof: `P^jS^t=S^{t-j?}`
  (line 976).  `S` and `P_n` commute (both polynomials in `S`), so
  `G_n = Z_n x Z_{d_n}` and canonical forms multiply by adding shifts and
  exponents.
- All promoted theorems are either proved or explicitly cited to committed
  lanes; the four structural exceptions above are recorded with remediation.

## 3. Discrepancy register (D01-D11, severity + remediation)

| id | severity | location | finding (short) | remediation |
|---|---|---|---|---|
| D01 | medium | Theorem 3.6 | no proof block/QED in standalone | add proof (decimation `3m=1 mod n` maps residue support to interval; `Lambda` lower bound) or relabel as cited proposition |
| D02 | medium | §2.3 M1 vs Thm 3.4/§7.1 | `A=Σ_s∏(2u+1)` vs `A_min=dep(f)` (would be `2dep+1`) | align M1 to lane `A(C)=R(C)*tau` (R18CA-01/05) |
| D03 | medium | Theorem 4.4 | off-by-one specialisations (`q(W,1)`, `q(W,W+1)`, `Theta(W^3)`) | `q(W,1)=q(W,W+1)=W+1`, `q(W,2)=W(W+1)/2+1`, `q(W,0)=1`, `O(W^3)`/max Theta |
| D04 | low | §6.1/Thm 6.1 proof | placeholder `P^jS^t=S^{t-j?}` | `S`,`P_n` commute; `G_n = Z_n x Z_{d_n}` |
| D05 | low | Thm 3.7 proof | "constant-1 sum over residues modulo d" wrong; gcd(d,n)=1 is unit criterion not inverse step | interval-sum argument `Σ_{j=-(dk+h)}^{dk+h} S^j` reduces to 1 for `r∈{h,h+1}` |
| D06 | low | Thm 5.2 | `rho_i(p)=rho_1(q_i)` typo | `rho_i(p)=rho(q_i)` in `R_{n_i}` |
| D07 | medium | Thm 7.1 bullet | range-capped Q-side depth stated as equality; only `>=` proved | change to `>= ceil(floor((n-1)/2)/R0)` (attainment open, R18CI2-10) |
| D08 | low | §5.4, §3.6/§6.1, §5.1 | orphan QED + unnumbered theorem-level prose; "192 Boolean Minkowski-sum checks" naming vs committed "192 box subadditivity + 192 GF(2) box product" | promote/number statements, align certificate wording |
| D09 | low | §5.4 | `k_i` used for fixed-layout `floor((n_i-1)/2)` while §3 k=`floor((n-1)/3)` | rename to `rho_i` |
| D10 | informational | §8 R18HET9 summary | "14 confirmed/2 qualified/0 refuted/1 open" sums to 17 vs committed "16 verdicts" | cite `11/11 checks, 0 refuted, 1 open` or fix source count |
| D11 | informational | Abstract | "nearest-neighbor depth is Omega(n)" is the R0=1 capped bound (paper later qualifies) | optional "range-capped" wording |

Required paper corrections before publication: **D01, D02, D03, D07** (D03 and
D07 are statement-level mathematical corrections; D01/D02 are completeness and
definition-consistency corrections).

## 4. Preserved historical findings and negative results

All previously established edge cases and negatives are preserved unchanged in
the audited manuscript and in this audit: identity `tau=0` presentation with
`Omega_min=0` (not `n`); `n=4` degenerate `P_4=Q_4` so distinct matched pairs
start `n>=5`; sparse-offset counterexamples to the class-K `X_A` lower bound
(`N=8` mask 109: `X_A=20<24`, `V X_A=160<192`); reversible-linear correction
(only permutation shifts `S^s` have zero gap; `N=8` masks 131/109 give `1` vs
`3`); rule-name correction (`1=NOR, 127=NAND, 128=AND, 254=OR`); honest ties
(uncapped depth `1`, spacetime volume `n`/`N`, peak memory `0`); no quantum/SR/
physics, biological or completed-theory claim; open characterization ledger.

## 5. Residual risks and scope

- The audit recomputes representative certificates exactly at declared caps;
  the large committed exhaustive classes (65,536 four-cell distribution,
  process2 82,554 cuts, 43,080 composition pairs, full n=4 charpoly spectrum
  census) are cross-checked as committed values (C18) and by sub-case
  recomputation, not re-enumerated in full here.
- Manuscript corrections are listed, not applied (manuscript is outside lane
  ownership).
- Bibliography was verified against committed lane source records (DOIs, URLs,
  response ids), not re-fetched from the web in this lane.
- No full test suite or Lake rebuild was run; only lane tests and
  `tools/verify_manifests.py`.

## 6. Runner and reproducibility

```
python3 -m experiments.round18_cellular_spacetime_paper_audit.run_all
python3 -m pytest -q tests/test_round18_cellular_spacetime_paper_audit.py
python3 tools/verify_manifests.py
```

`run_all` writes canonical sorted no-float `data/results.json` and
`manifest.json` with SHA-256 of all owned sources, notes, claims and test file.
Runtime ~8 s; 20/20 checks pass; deterministic byte-for-byte reruns.
