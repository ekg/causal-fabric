# Round-20 lane `round20_baseline_audit` — independent audit of baseline repair `2fa96cc`

Owner: `round20-baseline-audit` · Round 20 · claim prefix `R20BAUD-` · baseline commit
`2fa96cc96317e4f113d5481de472f872978705ec`

## 1. Contract and read policy

This lane owns only `experiments/round20_baseline_audit/**` and
`tests/test_round20_baseline_audit.py`.  It audits the committed baseline
repair at `2fa96cc` without importing any sibling lane module and without
editing root or sibling files.  Baseline target files are read only as
committed text/JSON/TSV through `git show`/`git grep` of the pinned commit, so
uncommitted edits in the shared working tree cannot alter the audit snapshot.

All arithmetic is exact: Python integers and `fractions.Fraction`; log-cost
comparisons use integer powers and integer power brackets, never floating
point.  The runner is deterministic and float-free.

## 2. Independent message-semantics recomputation

`core.py` reimplements the partition lattice from restricted-growth strings
and the message model from scratch:

* **Repeated-discrete witness.**  `0011, 0101, 0110, 0123, 0123, 0123, 0123`
  has all 21 pairwise meets discrete (the four repeated `0123` copies are
  self-orthogonal because `meet(id,id)=id`) and product `2^3*4^4 = 2048` with
  profile `(2,2,2,4,4,4,4)`.
* **All partitions with replacement, constants included.**  `Bell(4)=15`;
  exhaustive scan of all `C(21,7)=116280` multisets gives unique optimum
  `2048`.  Constants are included: the constant partition is compatible with
  discrete partitions (`(1,4)` is feasible and appears in the `m=2` optimum
  tie), and `(1,4^6)` is feasible with product `4096`.  The all-distinct
  subset scan (`C(15,7)=6435`) gives unique optimum `2916`, profile
  `(3,3,3,3,3,3,4)`, preserved only as the labeled distinct-only variant.
* **Collision bound R4c.**  For `q=1..4` the minimum identified unordered pair
  counts are `a(1..4)=(6,2,1,0)` (exhaustive scan and balanced-block
  convexity agree).  Pairwise injectivity makes collision sets disjoint, so
  `sum_i a(q_i) <= 6`; `q^2 * 2^a(q) >= 16` for all four `q` yields
  `(prod q_i)^2 >= 16^7/2^6 = 2^22`, hence `prod q_i >= 2048`.  Profile
  enumeration over `q in [1,4]` gives collision-bound minimum `2048`, profile
  `(2,2,2,4,4,4,4)`, attained by the witness (`sum a = 6`); combined
  `max(R4*,R4c)=2048`.
* **R4* domains.**  Exact integer profile search with capacity `q_i q_j >= n`
  and agreement `sum 1/q_i <= (n-1)/n + m/n` gives `1458` with profile
  `(2,3,3,3,3,3,3)` both for `q in [1,4]` and for the historical `q in
  [2,4]`; the profile attains `sum 1/q_i = 5/2`; `(1,4^6)` is permitted with
  product `4096`; among all `q>=2` profiles 16 have product `<=1458`.
* **All 22 declared pairwise rows.**  An independently written exact profile
  feasibility solver reproduces every baseline realizable product and class
  profile for `n in {4,5,6}` and declared `m` ranges.  Combined `R4*+R4c`
  equals the exact optimum on all 22 rows (0 positive combined-gap rows), and
  12 rows have positive gap against R4* alone.  Values include `(4,2)=4`,
  `(4,3)=8`, `(4,4)=32`, `(4,5)=128`, `(4,6)=512`, `(4,7)=2048`, `(5,2)=5`,
  `(5,11)=3796875`, `(6,6)=1458`, `(6,7)=8748`.
* **Exact log ratio versus ceiling bits.**  `2048/1458 = 1024/729` is not a
  power of two and satisfies the exact bracket `49/100 < log2(1024/729) <
  1/2` (checked by integer powers).  Per-edge ceiling-bit sums are `11` for
  the corrected profile, `13` for the R4* profile and `14` for the distinct
  profile: the corrected-versus-R4* ceiling difference is `-2` bits, whereas
  the historical distinct-only gap is `1` bit under both conventions.  The
  cost convention must be named.
* **Product additivity.**  Brute force on coordinate-wise product of two
  `|X|=2,m=2` gadgets gives single minimum `2` (3 feasible assignments) and
  product minimum `4` (21,316 feasible among 50,625), equal to `2*2`.
  Corrected product rows have ratio `1`/`0` bits; historical distinct-only
  rows have exact ratio `2^t`/`t` bits.  The naive joint AM-GM product at
  `t=2` is the exact huge fraction
  `800704476782743824084831595134976/297558232675799463481 > 2048^2`, so
  joint averaging across copies is invalid.

All baseline stored results in `round19_gap` and `round19_core_audit` for
these values match the independent recomputation with zero mismatches.

## 3. Compatibility-bug scan

Baseline source scan (committed text only) finds the repaired sites:

* `experiments/round19_gap/core.py`: `_orthogonality_bitsets(include_self)`
  adds a self-loop only when `pairwise_orthogonal(p,p,n)` holds (only the
  discrete partition); `_profile_feasible` uses
  `include_self=not distinct_only` and special-cases `q==n` so repeated
  discrete partitions are allowed; `pairwise_min_product_distinct` preserves
  the historical variant.
* `experiments/round19_core_audit/core.py`: flat reflexive orthogonality
  matrix `orth = [[meet(a,b)==idp ...]]` and
  `combinations_with_replacement(...,7)` enumerate message-model multisets.

No live irreflexive/simple-clique/strict-index/reflexive
partition-compatibility bug remains.  Residual informational items:
`_orthogonality_graph` is an unused irreflexive helper with 0 call sites;
`max_clique_size` uses irreflexive bitsets and strict `cand_low`, which is
correct for the simple-clique number of distinct partitions (`n=4 -> 7`) and
is not used by the product optimizer.  Other clique/compatibility sites
(`max_fooling_set`, `exact_clique_cover`, incompatibility `max_clique_size`,
lattice meet helpers) use simple/reflexive conventions appropriate to their
own non-partition-orthogonality tasks.

## 4. Stale 2916/1458/unbounded claims

Seven baseline root documents still carry unqualified refuted claims:

| file | line | stale content |
|---|---|---|
| `README.md` | 107 | `C=2916=2·3^6`, sharp bound `1458`, `Delta=1` bit, `Delta(tG*)=t` |
| `GOAL_SPEC.md` | 285 | `G*=2916=2·3^6` vs `1458`, `Delta(tG*)=t` |
| `STATUS.md` | 47 | `G*` product `2916` vs `1458`, `Delta=1` bit, `Delta(tG*)=t` |
| `REFINEMENT.md` | 59 | `G*` `2916` vs `1458`, `Delta=1` bit, `Delta(tG*)=t` |
| `ASSUMPTIONS.md` | 174 | `Delta(tG*)=t` unbounded total gap, density `1/(2+6 log2 3)` |
| `COUNTEREXAMPLES.md` | 204 | old `2916` vs `1458`, `Delta=1`, `Delta(tG*)=t` |
| `report_round19.md` | 15 | `2916=2·3^6` vs `1458`, `Delta(tG*)=t` |

These root files are outside this lane's ownership; findings are recorded
with status open at baseline and not edited here.

Arithmetic typo `2916 = 2·3^6` (note `2·3^6 = 1458`, while `2916 = 4·3^6`)
also occurs in `manuscript_necessary_organization.md:432,466`,
`experiments/round19_gap/historical_ledger.md:4`, the root and lane
`R19GAP-08` historical claims, and the root stale documents; the baseline
`round19_manuscript_audit/sections.py:904` token check asserts the wrong
`2·3^6` token and would fail after the correct remediation.

## 5. Round-18 Proposition 6.1 / Theorem 6.2 repair audit

The repair is present in baseline `manuscript_cellular_spacetime.md`:
Proposition 6.1 (word metric/duality), Theorem 6.2 (composition defects),
Theorem 6.3 (repeated execution), proof blocks ending QED, explicit
commutation statement, and the old placeholder `P^jS^t=S^{t-j?}` absent.
The baseline paper-audit results record remediation flags D04/D08/all true.

Independent GF(2) ring recomputation verifies:

* order recurrence `ord(P_{2^A})=2^{A-1}`,
  `ord(P_{2^A m})=2^A ord(P_m)` for all 28 `n<=44` with `3∤n` (max
  `d=29127` at `n=37`);
* word metric `D_1(S^sP^j)=j+min(s,n-s)`, canonical size `n d_n`, max word
  `d_n-1+floor(n/2)` for `n<=16` with `3∤n` (9 rows);
* duality `tau(S^sP^j)=S^sP^{-j}`, gap `d_n-2j` and max `d_n-2`; composition
  defect formula and max `d_n+n` (even) / `d_n+n-1` (odd);
* Theorem 6.2 weight-7 family `P_n * phi_{n/2-1}(P_n)` for all seven
  `4|n, 8<=n<=44, 3∤n`: weight `7`, factor radii `1`, product radius
  `n/4+1` (`8|n`) or `n/4+2` (`n=4 mod 8`), additive defect `n/4-1` or
  `n/4`;
* disjoint layout conflicts at `n=7,11,13,17`: twist argmins exactly
  `{1,n-1}`, disjoint from circular-radius argmins, `Omega_tw=3n` versus
  `Omega_circ=n(2R_circ+1)`.

Baseline paper-audit results still have stale current verdict targets
V20/V21 labelled as old Theorem 6.1/6.2 instead of Theorem 6.2/6.3, and V19
evidence still says the placeholder "must be fixed" although D04 is marked
fixed; recorded as an open sibling-lane discrepancy.

## 6. Historical refuted ledger preservation

Baseline root and lane `claims.tsv` both preserve refuted
`R19GAP-07/08/09/11` and corrected `R19GAP-13..16`; `R19GAP-10` remains
`proved` (linear-versus-nonlinear messages).  `historical_ledger.md` preserves
`2916`, profile `(3,3,3,3,3,3,4)`, `R4*=1458`, `Delta=1` bit,
`2916^t/1458^t`, the 2048 witness and `log2(1024/729)`.  Core-audit verdicts
preserve the four refuted rows and confirm corrected rows; the Round-19
manuscript-audit notes carry the baseline-repair addendum.

Two ledger inconsistencies are recorded:

1. `historical_ledger.md` header lists `R19GAP-07/08/09/10/11` among rows
   asserting the old G* values, but `R19GAP-10` is proved and asserts linear
   vs nonlinear messages; actual refuted rows are 07/08/09/11.
2. The ledger states `2916 = 2·3^6` (arithmetic typo; correct `4·3^6`).

## 7. Verdict ledger, discrepancy register and remediation statuses

`results.json` carries:

* 12 verdict rows covering the historical/corrected G* claims, core and
  manuscript audit rows, and the Round-18 repair state;
* 7 discrepancy entries: D-01 root stale claims (moderate, open
  root/coordinator-owned), D-02 arithmetic typo (moderate, open
  owner/sibling), D-03 ledger R19GAP-10 over-inclusion (low, open historical
  ledger owner), D-04 wrong token check `2·3^6` (low, open sibling), D-05
  stale Round-18 paper-audit verdict labels/evidence (low, open sibling),
  D-06 unused irreflexive/simple-clique helpers (informational accepted),
  D-07 F2^4 spread not rebuilt (informational residual qualification).

No root or sibling file is edited by this lane.

## 8. Reproduction and residual risks

```
python3 -m experiments.round20_baseline_audit.run_all
python3 -m pytest -q tests/test_round20_baseline_audit.py
```

The runner is deterministic (byte-identical reruns) and writes canonical
sorted-key float-free `data/results.json` and `manifest.json` with SHA-256
hashes.  Residual risks: this is an in-lane independent reimplementation; the
audit snapshot is pinned to git commit `2fa96cc` and ignores live working
tree edits; Round-18 numeric checks are bounded by the declared caps and do
not re-prove analytic all-`n` claims; the F2^4 linear spread certificate in
R19GAP-10 was not independently rebuilt; root/sibling open findings require
their owners' remediation; finite exact certificates certify only declared
finite instances.
