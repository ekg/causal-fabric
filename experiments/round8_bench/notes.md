# Lane X3 — Round 8 held-out exact benchmark for frontier candidates

**Status labels:** `proved` for exact finite identities and exact arithmetic
where stated; `bounded exact evidence` for finite grids and searches with
explicit caps; `negative bounded result` where a bounded search finds nothing.
No exponent is fitted from small sizes and no asymptotic claim is made from
any table below.  All deterministic data come from
`experiments/round8_bench/data/results.json` (SHA-256 in `manifest.json`).
Wall-clock timings live separately in `data/timings.json` and are explicitly
excluded from the deterministic manifest.

## 0. Scope, files, reproduction

```bash
python3 -m experiments.round8_bench.run_all             # ~8 s
python3 -m pytest -q tests/test_round8_bench.py         # 7 tests
```

Artifacts:

- `core.py` — exact ECA/affine helpers, SLP builders/serialization, exact
  counters, exact reduced-ratio formatting.
- `additive.py` — Track A candidates (expanded/cone/dyadic/terms/periodic/
  delta) plus clearly labelled `naive_*` negative controls.
- `rule110.py` — Track B bounded Rule-110 periodic, window, background, and
  aligned block-codebook candidates.
- `quotients.py` — Track C finite partial-observation/feedback quotient
  candidates and baselines.
- `checks.py` — bounded verification batteries and false-positive probes;
  `collect_checks()` returns **93,645 checks, 0 failures**.
- `examples.py` — held-out grids (seed `20250813`, distinct from Round-7/7B
  calibration seed `20250709`), exact ratio summaries, timing collector.
- `run_all.py` — deterministic writer for `data/results.json` and
  `manifest.json`; writes machine-dependent `data/timings.json` separately.
- `data/results.json` (~2.16 MB committed deterministic output),
  `data/timings.json`, `manifest.json`, `claims.tsv`, `notes.md`.
- `tests/test_round8_bench.py`.

**Why "held-out".**  Candidate algorithms here are exact general constructions,
not fitted functions; no parameter is tuned to the held-out instances.  The
held-out grid is generated from a seed separate from the Round-7/7B
calibration seed so the listed instances were not used when defining the
candidates.  The benchmark evaluates implementations **in this lane** of the
frontier candidate directions; it is a harness and reference point for the
other Round-8 lanes, not an audit of code that does not exist in this
worktree.

## 1. Declared models and cost units

### 1.1 Track A — additive/affine SLP query

- Fixed affine radius-one elementary rule under the calibration convention
  `f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`; 8 additive rules, 16 affine rules.
- Initial row is a binary-concatenation SLP (hash-consed `bit`/`cat`), declared
  encoding: 3-bit terminals, `2+2R`-bit cats with `R=max(1,ceil_log2 g)`,
  `R`-bit root reference, `ceil_log2(N+1)`-bit length header.
- Boundary models: `ring` (periodic width `N`), `infinite` (row supported on
  `[0,N)` in a zero background, target any integer), `open` (block `[0,N)`
  with cells outside fixed to zero at every step).
- `T` is a nonnegative integer in the benchmark (binary input semantics);
  huge cases use 63-bit `T`.
- Candidates:
  - `expanded_baseline`: materialize the row by DFS derivation expansion and
    simulate a finite window synchronously (brute reference);
  - `cone_candidate`: memoized causal-cone recursion (all 256 rules, all three
    boundaries);
  - `dyadic_candidate`: canonical-dyadic grammar + 4x4 GF(2) matrix
    contraction (requires affine rule, ring `N=2^H` or infinite line);
  - `terms_candidate`: arbitrary-SLP Frobenius term enumeration with explicit
    `max_terms`/`max_updates` caps (affine, ring or infinite);
  - `periodic_candidate`: known period `p | N`, augmented `(p+1)x(p+1)` GF(2)
    matrix binary exponentiation;
  - `delta_formula_candidate`: independent scalar carry-DP formula for delta
    rows (cross-check at huge `N,T`).

### 1.2 Track B — Rule-110 gadget/simulation candidates

Fixed binary radius-one Rule 110.  There is no verified universal gadget
library in this lane; the benchmark measures bounded concrete candidates:

- explicit ring brute force and SLP causal-cone query;
- **periodic-block collapse** `pattern` repeated `N/p` times, with/without a
  finite seed overwriting part of the periodic background;
- **bounded gadget window** radius `W` around the target, zero or periodic
  background boundary, ring or zero-padded infinite line;
- **aligned block-codebook search**: blocks of length `L`, map
  `g(a,b,c) = central L-block of F_110^L(abc)` on a `3L` ring (the central
  cone stays inside the `3L` cells, so the ring simulation is exact); a subset
  `C` of blocks is closed iff `g(C^3) subset C`, which by construction induces
  a radius-one `|C|`-ary macro CA and is verified against
  `F_110^{sL}` on macro rings;
- **small periodic background/ether search** over patterns `p <= 6`, return
  time `<= 6`.

All searches are bounded: `L=2,3` exhaustive over subsets of size `>= 2`;
`L=4` all subsets of size `2..4` (`2,500` subsets); no claim beyond those
caps.

### 1.3 Track C — partial-observation / feedback quotient

- Finite deterministic block region with state `x in {0,1}^w` (`w=2,3,4`),
  boundary input pair `(left,right)` from a declared alphabet (full 4 symbols
  or restricted `{(0,0),(1,1)}`), fixed radius-one elementary rule.
- Raw output is the endpoint pair `(left_cell, right_cell) in {0,1}^2`.
- Partial observation map `mu: {0,1}^2 -> labels U {-1}`; `-1` is
  unobserved.  For exact interface replay `-1` is a distinct observed symbol;
  merging `-1` with a concrete label is only tested as a negative control.
- Feedback environment state `q in {0,1}`, deterministic time-homogeneous
  policy `next_q, boundary = policy(q, signal)` where `signal` is either the
  **observed** symbol or the **raw** endpoint code.  Raw feedback models a
  controller seeing more than the declared observer and exposes
  quotient-well-definedness failures.
- Candidates/baselines:
  - `layered_quotient`: layer-wise residual quotient with free clock;
  - `time_invariant_quotient`: exact Moore quotient over all finite words, with
    BFS shortest distinguishing word for every pair of distinct blocks;
  - `explicit_clock_recovery`: verifies layered replay under an explicit
    phase clock and reports acyclic (`h+1` states) and cyclic (`h` states)
    conventions;
  - `retain_all_bits_baseline`: no quotient (`2^w` states, `w` persistent
    bits);
  - `linear_baselines`: ordinary GF(2) observability rank of raw endpoint
    outputs and time-cut state rank (`A^h`), for affine rules only;
  - `query_cache_baseline`: distinct `(epoch,state)` cache for one schedule;
  - `feedback_analysis`: region-only quotient vs feedback-refined quotient and
    minimal joint closed-loop quotient.

### 1.4 Declared counters

- `slp_node_visits`: SLP node records inspected (point query path nodes or
  DFS expansion occurrences).
- `slp_point_queries`: base-row cells fetched through SLP point queries.
- `rule_evals`: local 3-bit truth-table applications.
- `bit_ops`: declared elementary bit operations (rule evaluations ×
  `(4 + anf_gate_ops(rule))`, leaf writes, reads, matrix row XORs, term XORs,
  transition toggles, observation reads).
- `index_ops`: loop/index/bookkeeping operations (cell updates, node
  evaluations, term updates, matrix multiplications, get-calls, lookups).
- `matrix_muls`, `term_updates`: diagnostic breakdowns already included in
  `bit_ops`/`index_ops`; **not** added again.
- `total_ops = slp_node_visits + slp_point_queries + rule_evals + bit_ops +
  index_ops`.
- Memory is declared program/table/transition/matrix/memo bits; recursion
  stacks and Python object overhead are excluded everywhere.
- Ratios are reduced exact integer fractions (`numerator`, `denominator`,
  `text`, and a decimal display string); no floating value is stored in
 `results.json`.  Wall-clock seconds are only in `timings.json`.

## 2. Track A results

### 2.1 Exact agreement and boundary handling

- Bounded batteries: `dyadic_battery` 23,328 checks; `terms_battery` 8,960;
  `periodic_battery` 24,000; `delta_battery` 22,560; `open_boundary_battery`
  3,600; all **0 failures**.
- Held-out canonical dyadic grid (all 16 affine rules × 3 canonical grammar
  kinds × 4 times × ring/infinite targets): **1,152 cases, 0 mismatches**;
  `dyadic_candidate` and `terms_candidate` applicable in all 1,152 cases.
- Held-out boundary/noncanonical/open grid (all 16 affine rules × 3
  noncanonical grammars × ring/infinite/open × 3 times): **432 cases,
  0 mismatches** for expanded/cone; exact rejection counts:
  `dyadic:canonical_dyadic_grammar_required=288`,
  `dyadic:unsupported_model=144`, `terms:unsupported_model=144`.
- Huge delta grid (`H=16,32,64`, all 16 affine rules, 63-bit times, ring and
  infinite, two delta targets/boundaries): **480 cases, 0 mismatches** between
  `dyadic_candidate` and independent `delta_formula_candidate`.
- Huge periodic grid (`H=16,32`, patterns of length 2 and 4, all 16 affine
  rules, 63-bit times): **192 cases, 0 mismatches** between
  `dyadic_candidate` and `periodic_candidate`.

### 2.2 Exact finite ratios (selected; all instances in `results.json`)

| rule | grammar/kind | T | model | target | expanded ops | cone ops | dyadic ops | terms ops | dyadic/expanded | terms/expanded |
|---:|---|---:|---|---:|---:|---:|---:|---:|---|---|
| 90 | `dyadic_lcg8` | 5 | ring | 6 | 304 | 265 | 110 | 7 | `55/152` | `7/304` |
| 150 | `dyadic_lcg8` | 5 | ring | 2 | 344 | 289 | 109 | 34 | `109/344` | `17/172` |
| 15 | `dyadic_delta8` | 5 | ring | 1 | 304 | 265 | 59 | 10 | `59/304` | `5/152` |
| 204 | `dyadic_periodic8` | 6 | ring | 7 | 312 | 305 | 38 | 10 | `19/156` | `5/156` |
| 90 | `dyadic_lcg8` | 5 | infinite | 9 | 864 | 250 | 145 | 23 | `145/864` | `23/864` |
| 150 | `dyadic_lcg8` | 5 | infinite | 9 | 984 | 275 | 143 | 40 | `143/984` | `5/123` |

At tiny `N=8`, term enumeration is cheaper in raw counted operations than the
fixed-cost matrix contraction (`7` vs `110` for the first row); the structural
difference is only exercised at huge `N,T` where expansion/terms cannot run
as enumerated.  Dyadic memory exceeds expanded memory here
(`43/11` for rule 90 row: grammar program bits plus matrix/transition budget
vs two 8-bit rows); the SLP overhead is real and not hidden (`N=8` balanced
grammar is 53 program bits vs 8 explicit bits; left-fold is 84).

Huge `H=64`, 63-bit `T = 2^63-1`, delta ring cases (all cross-checked against
the carry DP):

| rule | dyadic ops | node evals | matmuls | dyadic memory bits | declared expansion rule evals `N*T` | dyadic/expansion ops |
|---:|---:|---:|---:|---:|---:|---|
| 90 | 1,720 | 129 | 254 | 6,493 | 170,141,183,460,469,231,713,240,559,642,174,554,112 | `215/21267647932558653964155069955271819264` |
| 150 | 2,036 | 129 | 254 | 6,493 | same | `509/42535295865117307928310139910543638528` |
| 15 | 1,280 | 129 | 254 | 6,493 | same | `5/664613997892457936379845936102244352` |
| 204 | 1,342 | 129 | 254 | 6,493 | same | `671/85070591730234615856620279821087277056` |

For periodic rows at `H=32`, pattern `(1,0)` and rule 90/150, the dyadic and
augmented-matrix candidates agree; `periodic_candidate` costs more ops than
the dyadic contraction (`293/139` at `H=16` rule 0), because `(p+1)^3 log T`
bit work with `p=2` is small but not constant-free.  These are exact finite
counts, not fits or asymptotic claims.

### 2.3 Boundary failures and false positives exposed

- **Noncanonical grammar with power-of-two root:** a 5+3 skew grammar of
  length 8 has root length 8 (power of two) but is not canonical dyadic.
  `naive_root_power2_dyadic_screen` accepts it; `dyadic_candidate` rejects with
  `canonical_dyadic_grammar_required`; `terms_candidate` matches expanded
  (recorded in `slp_shape_table.skew_power2_root_grammar`, program bits 53).
- **Affine offset:** homogeneous-linearity-only screen misclassifies all 8
  affine-offset rules `[15,51,85,105,153,165,195,255]`; offset-drop candidate
  has **168 mismatches** on held-out rows (witness rule 15, N=4, T=1,
  target 0: expected 0, got 1); the correct candidates have 0 mismatches.
- **Periodic formula without divisibility:** applying the period-2 formula to
  nonperiodic length-5/7/9 rows gives **72 mismatches**; explicit
  `CandidateRejected("period_not_divisor")` is required.
- **Open vs infinite and ring vs infinite:** exhaustive small battery finds
  **835** open≠infinite and **1,025** ring≠infinite instances; witnesses
  recorded.  `naive_open_equals_infinite` / `naive_ring_equals_infinite`
  inherit those mismatch counts.
- **Caps:** Frobenius term enumeration hits `ResourceLimitError` deterministically
  under a low `max_updates` cap (witness: 6 updates exceed cap 5); no unbounded
  search is claimed.
- Other machine-readable rejections: `dyadic_nonaffine` → `non_affine_rule`,
  `dyadic_open`/`terms_open` → `unsupported_model`, `delta_nondyadic_ring` →
  `dyadic_ring_required`.

## 3. Track B results

### 3.1 Periodic blocks and seed/background boundary

- Exhaustive periodic-block reduction battery: all binary patterns of period
  `p=1..4`, repeats with `N<=24`, `T=0..4`: **600 checks, 0 failures**
  (4,900 cell comparisons).  Pure periodic rows reduce exactly to the `p`-ring.
- **Finite seed breaks the collapse:** over periodic backgrounds of period 4
  (the small Rule-110 return patterns `[0,1,1,1]`, `[1,0,1,1]`, `[1,1,0,1]`,
  `[1,1,1,0]` with time period 2) plus a short seed, `background_only_candidate`
  has **78 mismatches in 432 trials** (witness: pattern `[1,0,1,1]`, `N=16`,
  seed `[0,1,1]` at position 0, `T=2`, target 0: expected 0, background-only
  got 1).
- Small periodic background search (`p<=6`, return time `<=6`, 126 patterns,
  3,683 rule evals) finds exactly four nonzero periodic patterns, all period 4
  with time period 2 (and their shifts); this is a bounded search result, not
  a universality or ether-completeness claim.

### 3.2 Bounded gadget windows

- Held-out grid `N in {16,24,32}`, `T=1..5`: exact window radius `W=T` has
  **0 mismatches**; truncated `W=T-1` has **6 mismatches in 15 trials**.
  Truncated windows that do match on degenerate/periodic rows are counted as
  false positives (and a separate periodic-row probe confirms matches under
  background boundary).  Representative exact instance (`N=32,T=4,target=12`):
  expanded `128` rule evals / `1,569` total ops vs exact window width 9,
  `36` rule evals / `442` total ops → exact ratio `442/1569`; truncated
  `W=3` disagrees with expanded.
- `W=T` exactness is a radius-one causal-cone fact; it is **not** a gadget
  simulation of arbitrary space-time and gives no hardness result.

### 3.3 Aligned block codebooks (bounded search)

- `L=2`: 11 subsets checked (size ≥2), 10 closure failures, full codebook
  `[0,1,2,3]` (q=4) closed, 0 proper nontrivial closed codebooks; macro
  verification 2,432 cell checks, 0 mismatches.
- `L=3`: 247 subsets checked, 246 closure failures, full codebook q=8 closed,
  0 proper nontrivial closed codebooks; macro verification 4,608 cell checks,
  0 mismatches.
- `L=4` with declared cap `|C|<=4`: 2,500 subsets checked, 2,500 closure
  failures, 0 closed nontrivial codebooks (196,608 precompute rule evals).
- **False-positive screen:** checking only constant triples `(b,b,b)` plus one
  mixed triple accepts 5 subsets at `L=2` (4 are not closed) and 75 subsets at
  `L=3` (74 are not closed).  A one-step block map `F^1` screen has 0 false
  positives under these caps (both L=2,3 closed only the full codebook) — a
  bounded negative result, not a theorem.
- **Scope:** this search covers only aligned codebooks with a radius-one macro
  rule on `C^3`; it does not implement or refute the H1/H110-ring periodic
  block/gadget simulation lift, and finding no proper small codebook is a
  bounded negative result, not a hardness statement.

### 3.4 Rule 110 on SLP rows

Held-out LCG SLP grammars `N in {8,12,16}` balanced/left-fold, `T=1..4`:
24 checks, 0 mismatches between expanded and cone.  Representative rows:

| N | grammar | T | expanded ops | cone ops | ratio cone/expanded | cone node visits | cone SLP queries |
|---:|---|---:|---:|---:|---|---:|---:|
| 8 | balanced | 1 | 120 | 33 | `11/40` | 12 | 3 |
| 8 | balanced | 2 | 216 | 87 | `29/72` | 20 | 5 |
| 8 | balanced | 3 | 312 | 169 | `13/24` | 28 | 7 |
| 8 | balanced | 4 | 408 | 273 | `91/136` | 32 | 8 |

At tiny sizes the cone costs a growing fraction of expansion (`13/24` at
`T=3`, `91/136` at `T=4`); no extrapolation is claimed.

## 4. Track C results

### 4.1 Exact quotient verification and cost gaps

- Exhaustive small battery: all **256 rules**, `w=2`, `h=1`, four observation
  kinds (`full`, `parity`, `hidden`, `coarse_dc`): **9,216 checks, 0 failures**
  covering transition well-definedness, output consistency, exhaustive
  replay, shortest distinguishing words (minimality), and explicit clock
  recovery.  At `w=2,h=1` the free-clock layered bit bound equals the
  time-invariant bit bound in all cases (`0` strict bit gaps).
- Held-out quotient grid (`seed=20250813`): **32 cases**, widths 2–4, horizons
  1–3, five observation kinds, full/restricted boundary alphabets:
  **23,120 replay checks, 0 mismatches/transition errors**.
  - time-invariant bits > free-clock layered bits: **1/32** (case 9, rule 55,
    `w=3,h=1,left`, restricted alphabet: layered bits 2, time-invariant bits
    3, iteration count 3, max distinguishing word length 3);
  - time-invariant class count > max layered classes: **4/32**;
  - time-invariant realization memory < retain-all-bits memory: **15/32**;
  - case 9 memory: time-invariant `38` bits vs retain-all `59` bits
    (`38/59`); layered `13` bits (`13/59`).
- Clock convention table (`h=1..8`): acyclic clock states `h+1` vs cyclic `h`;
  bit counts differ exactly at `h in {1,2,4,8}` (e.g., `h=1`: 2 states/1 bit
  vs 1 state/0 bits).  The convention must be declared with any clock cost.

### 4.2 Feedback boundary and quotient well-definedness

Over 24 rules (16 affine + 8 nonlinear), `w=3`, five observation kinds,
`h=2`: 120 observed-feedback and 120 raw-feedback cases.

- Observed-signal feedback: **0/120** well-definedness failures and 0 replay
  mismatches in the region quotient (as expected: the quotient is a congruence
  for all allowed inputs and the policy depends only on the class output).
- Raw-signal feedback: region-only partial-observation quotient has
  **56/120** ambiguity failures (at least one class/env-state pair has member
  states choosing different boundary inputs or next classes), and **12/120**
  cases also show a replay mismatch in external observed outputs.  Witness
  example: rule 0, `parity` observation, class `[0,2,5,7]` has 2 distinct
  outcomes under raw feedback.
- Refining the observation to include the raw feedback signal restores
  well-definedness: **0/120** failures and 0 replay mismatches in the refined
  quotient.  The joint `(q,x)` product has `2 * refined_classes` states; its
  minimal external-output quotient can be smaller (e.g., hidden output gives 1
  external class while the refined region has 8 classes and product 16).  The
  two notions (external behavior vs well-defined closed-loop interface) are
  recorded separately and must not be conflated.

### 4.3 False positives exposed

- **Finite-depth screen:** stopping refinement after one step merges states
  that a longer word distinguishes.  Over all 256 rules × 5 observation kinds
  (`w=3`): **476 cases, 1,378 false-positive state pairs**; witness record in
  `results.json` (e.g., rule 1, `left` at `w=3`).
- **Don't-care merge:** coarsening `-1` (unobserved) into a concrete label
  produces **4/4** tested rules with observed-output mismatches (rule 0/90/110/
  204, `coarse_dc`, `w=3`); witness state 1 expected `-1`, merged table outputs
  label 0.
- **Ordinary linear observability rank is not an exact predictor:** over 16
  affine rules × 4 observation maps (`w=3,h=2`, ring linear model), rank
  differs from exact quotient bits in **16** cases (e.g., rule 0, `parity`,
  exact bits 1 vs linear observability rank 2; time-cut rank 0).  Rank is
  reported only as a declared linear baseline.
- **Held-out reversal:** case 9 (rule 55, `w=3,h=1,left`, restricted alphabet)
  has time-invariant bits `3 >` layered bits `2` while memory `38 < 59`
  retain-all — a finite reversal of state-count versus memory and bit gaps; it
  is not an asymptotic separation.

## 5. Verification totals

| battery | checks | failures |
|---|---:|---:|
| `affine_classification` | 331 | 0 |
| `slp_shape_table` | 31 | 0 |
| `dyadic_battery` | 23,328 | 0 |
| `terms_battery` | 8,960 | 0 |
| `periodic_battery` | 24,000 | 0 |
| `delta_battery` | 22,560 | 0 |
| `open_boundary_battery` | 3,600 | 0 |
| `additive_false_positive_probes` | 202 | 0 |
| `rule110_periodic_battery` | 600 | 0 |
| `rule110_window_and_seed_battery` | 24 | 0 |
| `rule110_block_codebooks` | 8 | 0 |
| `rule110_slp_battery` | 24 | 0 |
| `quotient_small_battery` | 9,216 | 0 |
| `quotient_clock_and_linear` | 274 | 0 |
| `quotient_feedback_battery` | 487 | 0 |
| **total** | **93,645** | **0** |

`run_all` reproduces `data/results.json` and `manifest.json` deterministically;
the manifest records results SHA-256/bytes, parameters, and SHA-256/bytes of
all source files.  `tests/test_round8_bench.py` verifies those hashes, pinned
counts/ratios, and fresh recomputations of selected held-out cases.

## 6. Strongest objection, limitations, and open risks

**Strongest objection.**  Finite exact agreement against local brute force
does not independently validate other lanes' eventual algorithms, and the
Rule-110 codebook search is restricted to aligned codebooks up to `L=4`.
Several bounded negative results (no proper closed codebook; no one-step
screen false positives at L=2,3) must not be read as impossibility or as
refutation of H1/H110-ring.

Additional limitations:

1. **Self-verification, not adversarial replication.**  The reference engines
   and candidates are in one lane; independent lanes should replay the
   committed held-out grids and challenge the counter definitions.
2. **No asymptotic claims from tables.**  Ratios are exact finite counted
   instances.  Counter-unit choices (what is one bit op/index op, whether
   grammar program bits are charged, memory allocation models) change
   constants; no exponent or crossover is fitted.
3. **Huge-case evidence is two-algorithm cross-validation.**  At `H=64`,
   63-bit `T`, expansion is impossible; outputs are cross-checked between
   dyadic contraction and independent carry-DP formulas, not against expanded
   brute force.
4. **Rule 110 scope.**  The periodic-block reduction is exact for purely
   periodic rows; seed+background and window candidates fail as expected.
   No universal gadget construction, glider decomposition, or fixed q-ary
   simulation was verified; the block search tests only aligned codebooks and
   no claim is made about unaligned/periodic-phase gadget encodings.
5. **Quotient scope.**  Finite total deterministic synchronous block
   transducers with endpoint output, declared boundary alphabets, deterministic
   feedback policy over a 2-state environment, and `-1` treated as a distinct
   observed symbol for exact replay.  General don't-care replacement
   compatibility, non-deterministic environments, unbounded/async protocols,
   and arbitrary replacement classes from the Round-8 C lanes are not covered.
6. **Small instances.**  Declared SLP program bits exceed explicit bits for
   all displayed small fixtures; compression wins only at larger declared
   sizes (see Round-7 shape table; not re-derived as a new asymptotic here).
7. **Timings.**  `data/timings.json` is machine-dependent and excluded from
   `manifest.json`; no deterministic claim uses wall-clock time.

## 7. Recommended next steps

1. Have the Track A algorithms lane run its actual candidate against the
   committed held-out additive grids and this cost-counter interface.
2. Have the Track B lanes map any proposed H1/H110-ring block or gadget
   encoding into the aligned/immediate block-codebook representation or declare
   the extra phase/offset state needed; the current search gives a concrete
   bounded negative baseline for aligned radius-1 codebooks.
3. Have the Track C theory/model lanes state which observation/feedback signal
   is contracted and replay the feedback-well-definedness battery; the 56/120
   raw-feedback ambiguity failures and 12/120 output mismatches are the
   boundary to beat or prove irrelevant under their declared replacement class.
