# Round-19 R19MANA independent manuscript/publication audit

Owner `round19-manuscript-audit`, prefix `R19MANA-`. This lane owns only
`experiments/round19_manuscript_audit/**` and
`tests/test_round19_manuscript_audit.py`. It reads
`manuscript_necessary_organization.md`, `ROUND19_BRIEF.md`, root
claims/docs and all `round19_*` lane artifacts as committed text/JSON/TSV
only; sibling lanes are never imported or edited.

Commands:

```bash
python3 -m experiments.round19_manuscript_audit.run_all
python3 -m pytest -q tests/test_round19_manuscript_audit.py
```

All arithmetic in owned modules is exact (`int`, `Fraction`, GF(2) bit
masks, finite RGS partitions). No floating point, RNG, clock, third-party
library or sibling-lane import occurs in owned evidence modules. Bounded
caps: 19 theorem/proposition blocks, 3,375 partition triples on `|X|=4`,
8-point Ingleton profile, Rule-150 rings `n=4..8`.

## Result summary

- 9/9 exact checks pass; 64 numeric/statement cross-check rows all equal
  (plus 1 deliberate discrepancy probe P06 for the Zhang-Yeung DOI).
- 15 verdict-ledger entries: 6 confirmed, 8 qualified, 0 refuted as whole
  areas, 1 open (coordinator remediation pending).
- 15 discrepancy-register entries: 1 high, 7 moderate, 7 low, each with
  concrete remediation; 7 coordinator fix groups in `results.json`.
- All numeric tables in manuscript §2-§8 cross-check against the committed
  lane JSON: foundation 8/125/3375, 3/12/60, 7/94/2188, 7,425 calls,
  15/8/7 instances; distinctions 64/5,832 DFAs, flats 5/15/52, 11 4x4 and
  512 3x3 functions, shared-edge gap 2 classes/1 bit; gap 4/16/64 chains,
  tree 16 vs 3/4 bits, diamond 16/4, 512-network census 493=268+225,
  minimal 3-edge delta=1 (product 8 vs 2-bit LP, 0 tuples <=4), corrected G*
  2048 vs R4* 1458 with profiles (2,2,2,4,4,4,4)/(2,3^6), R4c/combined 2048,
  Delta_combined=0, distinct-only 2916 labeled historical, 1024/243;
  additivity; algebra Ingleton 625/0 and 2592>2500 with exact 15-count
  profile, U24 field dependence, all-rule ranks n=4,5,6 and Rule-150 rows;
  resource 13 fields, q=6 factors 6/3/2 sums 6/5/6, M=2 k=3 Q=8 log2(4/3),
  composition/product/amortization/XOR; CA 38 rows, 17,404 cuts, 320 Gram
  spots, 276/16/1772 suffix rows, ratio 14563/9 at n=37, closures
  48/360/3072, affine 24/24; cybernetics 19,683/216/0, Helly tau=2 4/5,
  probe 7-node/4-leaf, memory 0/4 and 24/256, adaptation 308/100, belief DP
  4096/4096 and 2224/2224; prior art 27 sources / 9 searches / 31 fetches.

## Independent exact spot checks (own code)

1. Partition meet on `X={0,1,2}`: `(0,1,1) ∧ (0,0,1) = (0,1,2)` (2,2 -> 3
   classes, cap-2 violation). Confirms Proposition 2.4.
2. Exhaustive 15^3 = 3,375 partition-triple enumeration of the minimal
   3-edge kernel gap `(theta, theta, id)`, `theta={{0,1,2},{3}}`: 1,039
   feasible tuples, minimum product 8, 0 feasible tuples with product <= 4
   (and <= 2); exact rational vertex enumeration of the R1 separator LP
   gives optimum 2 bits, so Delta = 1 bit. Confirms Theorem 4.2.
3. Recomputed the 8-point Ingleton profile from the four partitions: joint
   counts `[4,3,5,3,5,4,6,3,5,5,6,6,6,7,7]`, Ingleton products 2,592 vs
   2,500; exactly 2 class-count submodularity violations with 4*5=20 <
   21=7*3 at masks 6 and 10 (`c({2,3})c({2,4}) < c({2,3,4})c({2})`).
   Confirms Theorem 5.3; source claim R19ALG-05 subset labels are mislabelled
   (D13) but manuscript numeric statement is right.
4. q=6 factor tradeoff: factors `(6)`, `(2,3)`, `(2,2,2)` give max classes
   6/3/2 and factor sums 6/5/6; M=2 minimum product 8 with k=3 and exact
   penalty ratio 8/6=4/3. Confirms Theorem 6.2.
5. Rule-150 ring `GF(2)[S]/(S^n+1)` for n=4,5,6,7,8: P_n invertible iff
   3 does not divide n (ranks 4,5,4,7,8); P_4=Q_4; Q formula matches for
   n=5,7,8 with support 3,5,5, cyclic radii 2,3,3 and word-metric depths
   d_n-1 = 2,6,3; n=6 has no inverse with rank 4. Confirms §7.2 algebra.
6. AND on F2^2 has 2 classes, fiber sizes [1,3], period subspace {0} (dim 0)
   and minimum linear rank 2; manuscript phrase "class counts (2,2)" is
   wrong (D04).

## Discrepancy register (full detail in `data/results.json`)

| id | severity | location | issue / remediation |
|----|----------|----------|---------------------|
| D01 | high | §11.2 | Cites non-existent committed lanes `round19_core_audit` and `round19_applied_audit`; replace with actual committed audit lane(s) or remove. |
| D02 | moderate | §11.1 item 13; prior_art ZHANG_YEUNG98 | DOI `10.1109/18.681318` is Bennett et al. "Information distance"; correct Zhang-Yeung DOI `10.1109/18.681320` (web response ids `my1jnlkjb11oag`, `my1jnmj7idhlvx`; algebra lane already correct). Fix ledger + manuscript + manifests. |
| D03 | moderate | §8.1; cybernetics note/claim | `0/256` one-state controllers contradicts enumeration formula `m**(mY)*A**(mY)` -> m=1 gives 4; lane convention m1_controllers=4. Correct to `0/4` one-state controllers. |
| D04 | moderate | §5.2 | AND "class counts `(2,2)`" contradicts lane and its own fibers `[1,3]`; say "two classes, fibers [1,3]". |
| D05 | moderate | §6.1 | 13-field parenthetical does not match round19_resource's declared 13 fields (internal/copy edges and edge groups absent); replace with exact field list. |
| D06 | moderate | Theorem 7.1 | "strictly below one box layer" needs `rho_i>=1` (at least two active coordinates); d=2, rho=(1,0) gives equality 3N=3N. Match R19CA-03. |
| D07 | moderate | §7.2 Theorem 7.2 | 19 theorem/proposition blocks but 18 QED; Theorem 7.2 has no own proof/QED (pooled into proof after 7.3). Split proof/QED. |
| D08 | moderate | §11.1 header/items 20-22; §5.3 | Works not in the 27-record prior_art ledger: Kinser, Vámos, Tarry, Bollobás/Bose, Kari/Beaur; HSMR/GMRT live in ca_recovery. Retitle to committed-lanes records, add/drop records. |
| D09 | low | §1.3 | "Every statement ... explicitly in one of three tiers" but 0/19 blocks carry Tier tag; add tags or qualify. |
| D10 | low | subtitle/abstract | "spacetime interfaces" without declared layered time/state semantics; use "finite interfaces" or declare semantics per Revision 2 clause 1. |
| D11 | low | resource/cybernetics manifests | `source_sha256` keys are basenames not repo-relative; hashes pass via resolver fallback; normalize keys. |
| D12 | low | §3.1/§9/§5.1 | Mangled `?—` sentence; "Theorems 2.2–2.4" includes Proposition 2.4; `dim(im L)` vs rowspace; "all units" understates all 15/31/63 rules. |
| D13 | low | R19ALG-05 claim | Subset labels misidentify violation masks (actual 6 & 10); numeric 4*5<7*3 valid. |
| D14 | low | §2.4 | "all certificate-verified" should say 8 realization certificates + 7 exhaustive infeasibility certificates, 15 brute-force agreements. |
| D15 | low | round19_gap/claims.tsv | 9 gap claims use compound statuses outside the declared vocabulary; root claims.tsv normalizes them to proved/independently reproduced. Normalize lane statuses, move detail to evidence. |

## Structural audit

- 19 theorem/proposition blocks, numbers sequential per section; 18 QED
  lines; 0 orphan QED; 0 TODO/TBD/FIXME/???/PLACEHOLDER/XXX placeholders.
- Unprotected block: Theorem 7.2 (line 667) — proof content merged into the
  shared proof after Theorem 7.3 (QED at line 693). D07.
- 0/19 headers carry an explicit Tier tag; 1/19 block (Proposition 5.2) has
  no `R19...` claim/label reference in its header.
- Bib/reference checks: all manuscript `R19...-N` claim ids resolve in root
  `claims.tsv`; `R19ALG-A` is a theorem label, not a claim id; root claims
  contains 96 R19 rows (12 ALG, 16 AUD, 13 CA, 12 CYB, 13 DIST, 12 FND,
  12 GAP, 9 RES).

## Manifest / claims / test-count verification

- All 8 Round-19 lane `results_sha256` + `results_bytes` match; all 56
  `source_sha256` entries resolve and match (64 total hashes checked).
- Resource and cybernetics manifests use basename keys (D11); resolver
  fallback passes, strict ROOT join would not.
- `check_count` and `claim_count` match lane results/claims for all 8 lanes.
- Stated test counts in §11.2 match `grep` counts of `def test_`:
  foundation 24, distinctions 25, algebra 13, resource 10, cybernetics 9,
  prior_art 8 (gap 16, ca_recovery 14 not stated in §11.2).
- `python3 tools/verify_manifests.py` passed in the worktree with
  `round19_hashes=72` after this lane (64 before it), `round18_hashes=561`,
  all historical counts green.

## Historical preservation and separation

- HEAD `841700f` on base `acfe8ce` adds only
  `manuscript_necessary_organization.md`; `manuscript_cellular_spacetime.md`,
  `manuscript_round18.md`, Rounds 1-18 artifacts and all sibling Round-19
  lanes are untouched.
- Prior-art findings R19AUD-01..16 and Revision-2 clauses are preserved as
  read-only context; this audit does not edit or replace them.
- The standalone manuscript vs broad Round-18 manuscript separation is
  respected: Round 18 appears only as recovered special cases/exact
  provenance pointers. D01 remains the sole false claim of committed audit
  lanes.

## Residual risks / open items

1. D01-D15 coordinator remediation pending in root manuscript and lane
   derived files; this lane does not edit root docs, tools, claims or
   sibling lanes.
2. Input hashes (`input_snapshot`) bind the current committed manuscript and
   lane JSON; coordinator edits require re-running this lane to refresh
   `data/results.json` and `manifest.json`.
3. `REPRO_JOBS=16 bash tools/reproduce.sh --quick` was not run due to the
   60s per-command cap; manifest verification and all exact spot checks ran
   locally in under 10s.
4. Web lookup was used only to confirm the Zhang-Yeung DOI discrepancy
   (response ids `my1jnlkjb11oag`, `my1jnmj7idhlvx`); other DOIs were
   cross-checked against committed source-ledger records.
5. Finite spot checks certify only declared caps; no asymptotic claim is
   made.
6. Pre-existing out-of-scope: `round19_prior_art` pytest fails on stale
   ROUND19_BRIEF.md/root snapshot hashes after the Revision-2 brief
   integration; this lane neither caused nor edited that lane, and flags it
   for coordinator manifest refresh.


## Baseline repair addendum (R19GAP-13..16)

The initial manuscript audit at snapshot 64cb316 cross-checked the then-committed
G*=2916 vs R4*=1458 values.  Baseline repair refuted those values for the standard
message model (repeated discrete partitions are self-orthogonal): multiset search
gives G*=2048, R4c=2048, combined gap 0; R4* remains 1458 and the R4*-only
diagnostic log-gap is log2(1024/729).  Distinct-only 2916 is retained as a labeled
historical variant.  Historical D-ledger and the original snapshot validity are
preserved; current numeric cross-check rows G07-G11 and V06 record the corrected
values.
