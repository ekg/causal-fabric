# Round-18 lane `round18_heterodox8` — independent adversarial audit of six integrated lanes

Owner: `round18-heterodox8` · round 18 · claim prefix `R18HET8-` ·
directory `experiments/round18_heterodox8/` · test file
`tests/test_round18_heterodox8.py`.

Commands:

```bash
python3 -m experiments.round18_heterodox8.run_all
python3 -m pytest -q tests/test_round18_heterodox8.py
```

This lane owns **only** `experiments/round18_heterodox8/**` and
`tests/test_round18_heterodox8.py`.  The six audited lanes and root documents
are opened only as committed text / JSON / TSV data; nothing is imported from
them, and nothing outside this lane is edited.

All audit arithmetic is exact and self-contained: Python `int`,
`fractions.Fraction` and GF(2) bit masks.  No floats, no RNG, no wall clock,
no third-party library and no sibling-lane import exist in `__init__.py`,
`core.py`, `sections.py` or `run_all.py` (AST scan, check `C01`).

---

## 1. Targets

`round18_mm_windows6`, `round18_coherent_bounds5`,
`round18_group_restriction3`, `round18_ca_nonlinear4`,
`round18_spectral_no_go3`, `round18_ca_higherdim`.

## 2. What was independently recomputed (own code, not sibling imports)

* **mm_windows6** — the full 216-format exact catalogue (quadratic upper bound
  `min` over 3 cyclic rotations of `(a+1)bc/(b+c)`, integer-refinement upper
  `min_j floor((b j(j+1)+c(s-j)(s-j-1))/s)` with `s=a+1`, flattening/min-cut
  `min(ba,ac,cb)`, `Q_upper`, KMZ `eh-floor((e+h-l)^2/4)`); counts `91`
  min-dim-one, `105` exact = `91 + 9` own witnesses `+ 5` cited rows; S3
  invariance; the 10 coordinate witnesses (own projection/survival
  (`clean`) test); the exhaustive `C(15,7)=6435` single-row/column rank-one
  cell-ansatz enumeration; a fresh 7-term Strassen recomposition of `M_2`
  over the integers; the `(3,3,5)` and `(5,5,5)` scalar arithmetic.
* **coherent_bounds5** — targets `n=1..12` by integer inequality, crossing
  caps by `2r^2-r<=N^2`, multiplicative DP lower bounds from the declared
  blocks, all frontier obstructed/open statuses, per-`t` character-family caps
  `min(2^t, floor((2^t+N/2^t)/2))`, both pair-class certificates
  (`d_w`, `dim ker psi`, kernel basis, support bounds), the exact `m=3, r=4`
  slice identity `sum_c x_c (x) w_c = sum_j E_jj (x) E_jj`, the
  slice-dimension no-go arithmetic, and the Lemma B0 grid counts
  (26/676/48).
* **group_restriction3** — deterministic Miller-Rabin (bases 2..37) plus
  trial division to 199999 for `MOD=41845579776097`, `MOD = 1 mod 24`,
  `2*16! < MOD`; `I_d` divisibility/`|c_top|<=d!` consistency for all 27
  records; the same-order pair census (67); the separator ledger counts; the
  `R_8` ratio `(-3)^8=6561`; the LP histogram theorem on 17 reconstructed
  groups and the `n=2` LP counts for all 134 sides from own lcm
  convolutions; the PT-rank filter certificate 4 -> 16.
* **ca_nonlinear4** — a complete independent de Bruijn Mealy refinement and a
  suffix-profile signature engine: all 65812 rules with `W<=3` (plus the 4
  `W=0` rules), all 16 past-window rules on `[-2,-1]`, the symmetric family
  `W<=6` (class-graph path counts, attainment counts, Fibonacci identity,
  no-three-consecutive criterion), threshold rules `W<=10`, 30 single-point
  polarities, the partial-monomial `W=4` rows, class-A composition closure and
  the strict submultiplicativity witness, and AND-shift powers.
* **spectral_no_go3** — independent cocycles and tensors
  `T_{G,alpha} = sum alpha(a,b) |a,b,ab,(ab)^{-1}>` for the 6 records:
  cocycle axioms, support `d^2`, complete canonical-cut Gram spectra, the four
  matched pairs, purity-sum orbit suprema, the corrected `2x2x2` vertex
  maximisation, unit diagonal slice-space stabiliser dimensions, `I_4` values
  and scaling, grid sizes, and the axiom-failure arithmetic.
* **ca_higherdim** — own torus group-ring engine: layered-minimum exact DP on
  25/64/81 radius vectors, box-vs-axis and refined layer-volume inequalities,
  the product-unit criterion on all 1216 product-mask tuples, `|Aut|` census
  (168/192/48), the local-ring unit characterisation at `Z_2^3`, the first
  3-torus with a symmetric non-involutive unit, the code subspace duality
  `C_P^perp = C_{(P^T)^{-1}}` for all 128 units at `N=8`, `lambda_C`
  invariance on all 820 sampled cuts at `N=20`, and the `Aut`-minimised volume
  census on 399 masks.

## 3. Verdict ledger (18 verdicts)

| id | target | verdict | subject |
|----|--------|---------|---------|
| V01 | mm_windows6 | confirmed | 216-format catalogue |
| V02 | mm_windows6 | confirmed | 10 witnesses, `Q(M_{3,3,5})` in `[6,7]` |
| V03 | mm_windows6 | confirmed | 3x5 cell-ansatz finite obstruction |
| V04 | mm_windows6 | confirmed | Strassen `M_2`, rank brackets, rank-47 caveat |
| V05 | mm_windows6 | qualified | bare numeric claim ids vs prefix |
| V06 | coherent_bounds5 | confirmed | frontier/crossing/DP/character caps |
| V07 | coherent_bounds5 | confirmed | Lemma A kernel, slice identity |
| V08 | coherent_bounds5 | qualified | Lemma B0 grid; orthogonality cap label |
| V09 | group_restriction3 | confirmed | MOD, `I_d`, R_8, ledger, LP, PT |
| V10 | ca_nonlinear4 | confirmed | profile, symmetric, threshold, class-A, powers |
| V11 | ca_nonlinear4 | qualified | 65808 vs 65812 rule-count label |
| V12 | spectral_no_go3 | confirmed | catalogue, separator, operator invariants |
| V13 | spectral_no_go3 | **refuted** | R18SNG3-04 F_2^3 undecided count |
| V14 | ca_higherdim | confirmed | DP, inequalities, product-family costs |
| V15 | ca_higherdim | confirmed | transfer algebra, Aut, duality, volume |
| V16 | ca_higherdim | qualified | N=8 matched scan vacuous; `(2d-1)(d-1)` phrasing |
| V17 | integration | qualified | root ledger canonicalization of scoped_no_go |
| V18 | cross-lane | open | open problems and honest negatives |

Tally: 11 confirmed, 5 qualified, 1 refuted, 1 open.

## 4. Discrepancy register (D01–D10)

* **D01 (medium, spectral_no_go3)** — R18SNG3-04 says F_2^3 has
  `976/4096` blind with "remaining 2580 recorded undecided"; `results.json`
  has `certified_blind_count = 976` and `undecided_count = 3120`
  (`976+3120 = 4096`).  `2580` is the F_2^2 undecided count.  This is the
  only refuted item (V13); it is a reporting count, not a theorem.
* **D02 (low, spectral_no_go3)** — declared diagonal-grid cap text says
  `3^4 = 81` per record while `6^4 = 1296` filters are executed for F_2^2
  (`2^4 = 16` for F_2^3).
* **D03 (low, coherent_bounds5)** — declared
  `orthogonality_character_sets_per_m_cap = 40` is a per-`(m,r)` bound; the
  executed per-`m` totals reach `77/174/250` for `m=4/5/6`.
* **D04 (low, mm_windows6)** — lane `claims.tsv` ids are bare `01..11`
  against prefix `R18MW6-`; root `claims.tsv` remediates all 11.
* **D05 (low, ca_nonlinear4)** — claim/notes say 65808 `W<=3` rules while
  results `C02` reports 65812 including the 4 `W=0` rules.
* **D06 (low, integration)** — root canonicalization maps
  `scoped_structured_no_go` (R18CB5-07/08) to `proved`, dropping the scoped
  qualifier from the status column (scope text retained in the claim).
* **D07 (informational, ca_higherdim)** — the 65534-cut matched-pair scan at
  `N=8` is structurally vacuous (all 128 units are involutions); declared as
  K5; the non-degenerate pair is (2,2,5) mask 13 / inverse 19.
* **D08 (informational, ca_higherdim)** — `(2d-1)(d-1) > 0` equivalence is
  the equality case `rho_i=1`; the general inequality follows from the
  product expansion `1 + 2 sum rho_i + 4 C(d,2)`.
* **D09 (informational, mm_windows6)** — HEXAGON26 note is unrefereed (used
  only via sibling text); rank-47 F_2 sources not fetched as primary PDFs.
* **D10 (informational, cross-lane)** — all six results files are float-free
  and all manifest hashes verify.

## 5. Literature checks

`web_search` (response id `my15270bbig1un`) confirmed: CHL19
arXiv:1911.07981 proves border rank `>= 17` for `M_3` (so `R(M_3) >= 17`);
arXiv:2611.34664 resolves to Vrana–Zuiddam "The asymptotic spectrum of
tensors is connected" (unrefereed v1 as declared); Béaur–Kari is LIPIcs MFCS
2020 vol. 170 Art. No. 12, DOI 10.4230/LIPIcs.MFCS.2020.12.

## 6. Honest negatives, open ledger and residual risks

No promoted main theorem of the six lanes is refuted; the refutation is one
reporting count.  Every open item listed in R18HET8-11 stays open (no
`omega > 2`, no exact `Q(M_{3,3,5})`, no exact coherent `Q~`, no four-party
separator, no asymptotic `n+o(n)` restriction, no `Omega_min` for non-product
masks, no order `>16` `I_d`, no class-A power closed form).  Audit
recomputations are bounded finite certificates; the symbolic proofs of the
audited lanes were human-audited and cross-checked on finite instances, not
machine-formalised; several certificates are carried as cited sibling or
external results.  No priority, novelty, quantum, relativistic or
completed-theory claim is made.


## Post-audit remediation verification (coordinator integration)

The historical verdict/discrepancy ledger above is preserved as the audit-time
snapshot. After the audit, the coordinator applied and verified the bounded
remediations without changing any mathematical theorem: D01 `R18SNG3-04`
now records 3120 undecided on `F_2^3` (and R18SNG3-11 strongest_objection states both 2580/3120);
D02 diagonal-grid caps now declare `6^4=1296` (`F_2^2`) and `2^4=16`
(`F_2^3`); D03 the orthogonality cap key/claims/notes now say per `(m,r)`
with totals `1,6,28,77,174,250`; D04 `round18_mm_windows6` lane claim ids are
prefixed `R18MW6-01..11`; D05 `round18_ca_nonlinear4` labels 65,812 rules
(4 at `W=0` plus 65,808 at `W=1..3`); D06 the root five-label canonicalization
keeps `proved` for `scoped_structured_no_go` while the claim text retains the
scoped qualifier; D08 `R18CAHD-02` wording uses the product-expansion proof
step. `remediation_verification` in `data/results.json` records these checks;
historical D01-D10/V01-V18 remain unchanged.
