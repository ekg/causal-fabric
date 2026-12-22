# Lane 2 — Contextual CA coarse-graining atlas (Round 3)

Status labels follow the repository protocol: **proved** (finite exact
certificate over the stated finite domain), **independently reproduced**,
**numerically supported**, **conjectural**, **refuted**.  All counts,
counts of quotient classes, ranks, and Gram characteristic polynomials below
are exact integers/rationals unless explicitly marked modular.  No numerical
SVD, tolerance, or floating-point rank is used as a certificate, and no
small-size fit is presented as an asymptotic or universality statement.

## 1. Formal hygiene: model, interface, replacement, equivalence, cost

### 1.1 Region model R

Two region models are implemented.

**Open block** (`experiments/contextual_ca/core.py`): width `w` internal cells,
horizon `h`, local rule `f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`, state
`x^t in {0,1}^w` for `t=0..h`, bit `i` of the integer is cell `i` (cell 0
leftmost), boundary pair `b_t = 2*L_t + R_t in {0,1,2,3}`.
At step `t = 0..h-1`:
1. the block emits its current endpoint trace pair `(x^t_0, x^t_{w-1})`
   **before** reading `b_t`;
2. it reads `b_t=(L_t,R_t)` and updates synchronously to `x^{t+1}` with
   `L_t` left of cell 0 and `R_t` right of cell `w-1`;
3. after `h` updates, the terminal output is the final interior `x^h`.

Thus the full trace+final behavior of `x` on stream `b_0..b_{h-1}` is
`((x^0_0,x^0_{w-1}), ..., (x^{h-1}_0,x^{h-1}_{w-1}), x^h)`.  This is the
rectangular open-block convention of `experiments/transducer/rectangle.py`
(`LT_t`, `RT_t` for `t=0..h-1`, `F=x^h`).  It differs from post-update
endpoint emission used in part of Round 2's memory benchmark; the difference
is a different task, not a convention conflict.  For `w=1`, left and right
trace legs carry the same bit; they are kept as two named positions.

**Closed ring** (`N` cells): autonomous periodic ring transition
`x^{t+1}=F_r(x^t)`, no boundary input.  Observation modes act on the whole
ring state (full, global parity, site-0, two endpoint bits, none).

### 1.2 Environment/context E and interface

An environment `E` specifies the set of exact block trajectories
`(x^0,b_0,...,b_{h-1},x^h)` realized under its allowed initial set and
interface constraints.  Implemented contexts:

- uncoupled open block with time-indexed allowed boundary alphabets
  `A_t subset {0,1,2,3}`: all 15 nonempty time-homogeneous alphabets and
  one time-varying example; initial states all or zero;
- closed ring with specified initial set and observation mode;
- periodic homogeneous and heterogeneous ring embeddings (block at position
  `pos`, all/block-zero/all-exterior/zero initial modes; exterior cells may
  have distinct rules or a frozen exterior);
- simple feedback environments with 0 or 1 memory bit (five named variants:
  `delay_right_to_left`, `parity_same_memory`, `memoryless_left_to_right`,
  `memoryless_parity_same`, `memoryless_cross`), where the environment sees
  only the current endpoint trace pair.

No probabilistic or distributional environment is used here; all contexts are
exact sets of deterministic trajectories over a finite horizon.

### 1.3 Allowed replacement and equivalence

A replacement `R'` must be a **layer-wise deterministic quotient of R** on
the reachable block states of `E`: a partition `P_t` of `S_t(E)` at each
layer `t=0..h`, with
- observation constancy on classes (trace label at `t<h`, final label at
  `t=h`);
- a deterministic transition table `G_t(class,b)` on every `(class,input)`
  pair exercised by at least one realized trajectory of `E`;
- exact pointwise equality of emitted trace labels, transitions, and terminal
  label on **every** trajectory realized by `E`.

This is a quotient of `R`, not an arbitrary non-quotient transducer or local
tensor preimage; no bridge to tensor ranks is assumed.  If transitions are
total over a common input alphabet at each layer, the coarsest admissible
quotient is computed by the unique standard backward refinement.  If a
coupled environment makes input availability state-dependent (partial
transition relation), the minimum is computed by an exact dynamic program
over all output-respecting layer partitions, minimizing
`(max_t class_count_t, sum_t class_count_t, class_count_profile)`
lexicographically; the number of optimal partition sequences is recorded.
All partial contexts in the all-256 scans had a unique optimum; 15 curated
coupled observation-restricted entries had 2–10 optimal partition sequences
with the same class-count profile (canonical tie-break documented in data).

### 1.4 Cost unit

The primary cost is worst-case persistent state bits with a free clock and
layer-specific transitions: `persistent_bits = ceil(log2(max_t class_count_t))`.
Class-count profiles are always reported alongside.  Transition-table storage,
per-class output storage, encoder-table storage, build work, and runtime
lookup/cell-evaluation work are counted separately (`memory_metrics` and
`memory_examples.json`).  No scalar is called "complexity" without its unit.

### 1.5 Sanity limits and required checks

- Empty observation (`trace=none`, `final=none`): exactly one class per layer,
  `persistent_bits=0`; verified on all scanned contexts.
- All-free boundary streams with full trace+final observation and all initial
  states defines the **uncontextual quotient** used as baseline; every tested
  observed restriction/alphabet context has cost at most it.
- Environment refinement monotonicity: restricted alphabet subset and
  observation coarsening were tested in `tests/test_contextual_ca.py`; coupled
  exact quotient ≤ time-dependent projected alphabet ≤ time-independent
  projected alphabet ≤ free quotient on tested ring embeddings.
- All quotients used in the curated/held-out summaries were rollout-verified
  on every realized trajectory (`verification_ok=True`).

### 1.6 Exact vs modular labels

Every tensor-rank dictionary records `rank_status="exact_rational"`,
`exact_method` (`modular_rank_equals_dimension_bound`,
`mod_1000003_equals_dimension_bound`, or `bareiss_exact`), and separately
`gf2_rank` and `mod_1000003_rank` as modular cross-checks/lower bounds.
Gram characteristic polynomials are exact integer polynomials computed by
SymPy from the exact integer Gram matrix on the smaller side of the
flattening.  GF(2) linear observability is an exact rank over GF(2) for the
affine linear baseline, not a rational tensor rank and not a certificate for
nonlinear rules.

## 2. Environment families and scanned domains

`run_all.py` generates deterministic data for:

- all 256 rules: open block `w=2,h=1` and `w=3,h=1` across all 15 nonempty
  time-homogeneous boundary alphabets (default trace+final), all 9 open
  observation modes on `free_all`, `zero`, `alpha_0_3` (2304 entries per env
  per size), homogeneous ring `N=3,4,5`/`N=4,5`, five feedback environments,
  block-zero/exterior-all ring case; open `w=2,h=2` ring `N=3` (partial DP
  present), and `w=3,h=2` five boundary alphabets;
- all 256 rules: closed ring `N=3` and `N=4` at `h=1` for all 8 observation
  modes, `N=3,h=2` for 7 modes, `N=5,h=1` for 5 modes;
- curated rules `(0,18,30,45,54,60,90,102,110,150,170,204,240,255)` and
  held-out rules `(1,2,4,22,50,76,94,104,126,146,160,184,210,226,250)`:
  detailed environment/observation tables at `w,h=(2,1),(2,2),(3,1),(3,2)`,
  closed-ring entries, exact static cut/time-cut/MPO/Gram baselines, held-out
  width-4 entries at `w=4,h=1`, and selected held-out observation/closed-ring
  entries.
- Held-out sizes include `w=4,h=1` and `N=4,5` closed rings.  Held-out rules
  are excluded from curated example/witness selection, but by construction
  they are included in the exhaustive all-256 scans; this is a finite
  exhaustive check, not a fitted prediction.

## 3. Exact results: Rule 90 closed-ring parity quotient vs open coupling

Closed ring, starting from all states:

| ring | h | observation | class counts | persistent bits |
|---|---:|---|---|---:|
| N=3 | 1 | parity trace+final | `[2,1]` | 1 |
| N=3 | 2 | parity trace+final | `[2,1,1]` | 1 |
| N=4 | 1 | parity trace+final | `[2,1]` | 1 |
| N=5 | 1 | parity trace+final | `[2,1]` | 1 |

For every `N in {3,4,5,6}` and every ring state `x`, Rule 90 satisfies
`parity(F(x))=0`, so `P(x)=parity(x)` is an exact 2-class congruence
`P(F(x))=0=G(P(x))`.  This is the closed-ring parity quotient (1 bit).

Open trace+final coupling (default full trace pair + final full state):

| block/env | h | class counts | persistent bits |
|---|---:|---|---:|
| `w=2` free all | 1 | `[4,4]` | 2 |
| `w=3` free all | 1 | `[8,8]` | 3 |
| `w=3` free all | 2 | `[8,8,8]` | 3 |
| `w=3` zero boundary | 1 | `[8,4]` | 3 |
| `w=3` zero boundary | 2 | `[8,4,2]` | 3 |
| `w=3` ring `N=4` all | 1 | `[8,4]` | 3 |
| `w=3` ring `N=5` all | 1 | `[8,8]` | 3 |
| `w=3` ring `N=5`, block zero/exterior all | 1 | `[1,4]` | 2 |
| `w=3` feedback `delay_right_to_left` | 1 | `[8,8]` | 3 |

The parity partition is rejected on `w=3,h=1`: all `12/12` same-parity state
pairs are separated by trace pair or final output.  Explicit witness
`x=0` (000) and `y=3` (little-endian 110, both parity 0) at boundary `b=0`:
trace codes `0` vs `2`, final states `0` vs `7`.

Observation restriction changes the picture (same free boundary env):
`trace+final` needs 3 bits; `trace_only` (`t=0` trace, no final) has
`[4,1]` (2 bits finite horizon); `parity_trace+parity_final` has `[2,2]`
(1 bit at `h=1`, `[2,2,2]` at `h=2`); `empty` is 1 class/0 bits.  So the
closed parity quotient disappears under **trace-preserving full trace+final
coupling**, not under every observation-restricted task.

Independent reproduction of the lane-8 compositional congruence condition
(`w=3`, all 4 inputs, all 8 states, all 4140 partitions, proper nontrivial
`c=2..7`): `traces+final` **0**, `traces` **0**, `final` **15** with
minimum `c=4` and counts by classes `{4:1, 5:4, 6:6, 7:4}` — exact match to
`experiments/composition/notes.md`.  The finite-horizon `trace_only` value
`[4,1]` is not a contradiction: lane-8's condition is an unbounded
congruence across all inputs, stronger than a one-step finite horizon.

## 4. Same individual cut spectra, different C(R|E)

### 4.1 Open block `w=2,h=1`: full 7-cut exact spectrum collisions

All 256 rules, free boundary all four streams, init all, trace+final.
Exact node: each of the seven four-party cuts (`left_wall`, `right_wall`,
`bottom`, `top`, `left_wall+right_wall`, `left_wall+bottom`,
`left_wall+top`) has an exact rational rank and exact Gram charpoly on the
smaller side.

- 256 rules collapse to **53 distinct full 7-cut spectrum signatures**;
  53 collision groups, largest size 8; 596 unordered rule pairs inside
  collision groups.
- Across the tested `w=2,h=1` contexts, 468 pairs have some difference and
  240 pairs have a **persistent-bit** difference; 30 of 53 groups contain a
  persistent-bit separation; 47 groups contain some difference.
- Negative result: under the **same default trace+final observation** at
  `w=2,h=1`, no collision pair had a persistent-bit difference; differences
  appear in later-layer class counts, while persistent-bit differences appear
  under observation restrictions.

**Witness (90 vs 150).** Rules 90 and 150 (both affine, both `g=2` at
`N=3,t=1`) have identical exact 7-cut ranks and identical Gram charpolys:
single-party cuts rank `4` with charpoly `[1,-16,96,-256,256]`; the two pair
cuts `left_wall+bottom` and `left_wall+top` rank `8` with charpoly
`[1,-16,112,-448,1120,-1792,1792,-1024,256,0,...]`; `left_wall+right_wall`
rank `16` with identical degree-16 charpoly.  They also have identical free
MPO bond profiles (`max=16`, cuts `[2,4,8,16,8,4,2]`) and identical free
time-cut ranks (`[4,4]`).  Yet under the **same environment and
observation** `zero boundary + final_only` (`trace=none`, `final=full`):
rule 90 has `class_counts=[4,4]`, `persistent_bits=2`; rule 150 has
`class_counts=[2,2]`, `persistent_bits=1`.  Even under the default
trace+final observation with zero boundary their layer-1 class counts differ
(`[4,4]` vs `[4,2]`).  The same 7-cut group also contains rules 105 and 165;
another preferred pair (10,95) gives 1 vs 0 bits under zero/final_only.

### 4.2 Closed ring `N=3`: individual 3-party graph cut spectra

One-step ring graph tensor supports `(x, F(x))`; parties are cells
`(x_i,y_i)`.  All 256 rules collapse to **15 distinct 3-party spectrum
signatures**; largest collision group has 48 rules; 3328 pairs lie in
collision groups, 2200 pairs differ in some tested closed-ring context, and
24 pairs with defined equal `g` differ.

**Witness (102 vs 170).** Both have exact party-cut ranks `[4,4,4]`, flat
Gram charpoly `[1,-8,24,-32,16]` on every party, `s_bits=[2,2,2]`, `g=0`,
`e_AB=e_BC=e_CA=1`, and identical ring-graph MPO cell-pair bond profile
`[4,4]` (max 4).  Under the same closed-ring `N=3,h=1` environment with
`final_full` observation: rule 102 has `class_counts=[4,4]`, `persistent_bits=2`;
rule 170 has `class_counts=[8,8]`, `persistent_bits=3`.  Under parity
observation both need 1 bit but class counts differ (`[2,1]` vs `[2,2]`).
Notice `g` distinguishes 90 from 102/170 (2 vs 0) but does **not**
distinguish 102 from 170, so this separation survives `g`, `e`, party cut
spectra and the exact MPO baseline.

## 5. Environments that reverse rule orderings

Ordering metric definitions are explicit: `pb` is persistent bits; `mcc` is
max class count across layers.  A strict reversal requires
`metric(r1|E1) < metric(r2|E1)` and `metric(r1|E2) > metric(r2|E2)`.

- **Boundary-environment reversal with fixed default trace+final
  observation**, `w=3,h=1`: rules 80 and 95 swap:
  - `alpha_0` (zero boundary): rule 80 `pb=3,mcc=8,cc=[8,4]`; rule 95
    `pb=2,mcc=4,cc=[4,2]`.
  - `alpha_1` (fixed `L=0,R=1`): rule 80 `pb=2,mcc=4,cc=[4,2]`; rule 95
    `pb=3,mcc=8,cc=[8,4]`.
  Across all 15 boundary alphabets there are 24 (env-pair, rule-pair)
  reversals over 6 unordered environment pairs (canonical lexicographic
  witness rules 5 vs 10, `alpha_2` vs `alpha_3`).  At `w=2,h=1` default
  trace+final persistent-bit reversals are **0** because the trace pair is
  the full state (always 4 classes at layer 0).
- **Observation-restriction reversal with the same zero boundary**,
  `w=2,h=1`: rules 90 and 170 swap `pb` between `final_only` (90: `pb=2,
  cc=[4,4]`; 170: `pb=1, cc=[2,2]`) and
  `parity_trace+parity_final` (90: `pb=1, cc=[2,2]`; 170: `pb=2, cc=[4,2]`).
  There are 5056 (env-pair, rule-pair) reversals over 9 unordered
  observation-mode pairs in this scan.
- **Weaker max-class-count reversal**, `w=3,h=2`, default trace+final:
  no persistent-bit reversal across the five scanned boundary alphabets, but
  1598 max-class-count reversals over 4 environment pairs, e.g. rules 1
  vs 32: in `alpha_0` mcc 7 vs 4; in `free_all` mcc 7 vs 8 (both `pb=3`).

## 6. Comparisons with requested baselines

- **Full-state** (`w` bits; `N` bits for closed ring): present as
  `full_state_persistent_bits` in every memory summary; 181/1316 curated
  environment entries have quotient persistent bits strictly below `w`.
- **Uncontextual quotient** (free all streams, init all, same observation):
  computed for every entry; by definition the ordinary minimal quotient for
  the full interface.  Example: Rule 90 `w=2,h=1` uncontextual `pb=2`;
  `w=3,h=1` `pb=3`; closed ring full-state observation `pb=3`.
- **Linear observability rank** (GF(2), affine block linearization with the
  context per-time input union): exact quotient class count equals
  `2^(linear rank)` in all `1152/1152` tested uncoupled affine cases
  (16 affine rules × 3 sizes × 4 alphabets × 6 observation modes).  In the
  curated affine entries it matches 414/414 uncoupled and 427/432 coupled
  entries; the 5 mismatches are all `block_zero_ext_all` ring contexts
  (`rule 60 w2,h2 N3`, `102 w2,h2 N3`, `60 w3,h2 N4`, `90 w3,h2 N5`,
  `102 w3,h2 N4`), where the projected-alphabet linearization overestimates
  because block/exterior correlations are ignored.
- **Ordinary time-cut rank** (flattening of the full block relation across
  the temporal cut before `t`): exact ranks and GF(2)/mod cross-checks stored
  for all curated baselines and detailed restricted records.  On the free
  default full trace+final baselines the bit proxy equals uncontextual
  persistent bits in all 56 curated `(rule,size)` rows, but it is a static
  full-tensor baseline and is loose for observation-restricted tasks (e.g.,
  Rule 90 `w=3,h=1` full time-cut ranks `[8,8]` → bit proxy 3 while
  `trace_only` task needs 2 bits).
- **Static cut profiles**: exact 7-cut four-party profiles for curated rules
  and all 256 rules at `w=2,h=1`, plus 3-party ring-graph profiles for all
  256 rules at `N=3`; full spectra in `baselines`/`cut_spectra_w2h1.json`/
  `ring_n3_graph_spectra.json`.  Cut spectra are not sufficient for
  contextual cost (Section 4).
- **`g` where defined**: computed only for the `N=3` one-step graph tensor
  parties `(x_i,y_i)` when the rule is affine (linear part; 16 affine rules
  have defined values; nonlinear rules explicitly `not_defined`).  Values
  include Rule 90 `g=2`, Rule 102 `g=0`, Rule 170 `g=0`, Rule 150 `g=2`,
  Rule 60 `g=0`, Rule 204 `g=0`.  No claim outside this finite scope.
- **MPO bond dimension**: exact minimal contiguous bond dimensions for the
  stated open-chain orderings (open block: `I_0..I_{w-1}, L_0,R_0,LT_0,RT_0,...,
  F_0..F_{w-1}`; ring graph: cell-pair order `(x_i,y_i)`).  For the 56
  curated free baselines the MPO bit proxy is strictly larger than exact
  uncontextual persistent bits in 44/56 rows (e.g., Rule 90 `w=2,h=1` MPO
  max bond 16 / 4-bit proxy vs quotient 2 bits); ring graph Rules
  90/102/170 all max bond 4 / 2-bit proxy.  This is a different cost unit and
  fixed ordering; it is not claimed to be beaten for tensor contraction.

## 7. Memory/cost accounting

`memory_metrics` counts online persistent bits, transition-table entries and
bits on exercised `(class,input)` pairs (and full-alphabet versions), per-class
output-label bits, encoder table bits on reachable states (and exhaustive full
domain), build state-input pairs, and runtime lookups/cell evaluations
separately.  Examples (`memory_examples.json`):

| example | pb | full bits | quotient table bits (exercised) | encoder bits | total description incl encoder | full-state table bits (all states×4 inputs) |
|---|---:|---:|---:|---:|---:|---:|
| Rule 90 closed N3 h1 parity | 1 | 3 | 0 | 8 | 11 | 24 |
| Rule 90 open w3 h1 free trace+final | 3 | 3 | 96 | 48 | 184 | 96 |
| Rule 150 open w3 h1 zero trace+final | 3 | 3 | 24 | 48 | 112 | 96 |
| Rule 30 open w2 h2 free trace+final | 2 | 2 | 64 | 24 | 112 | 32 |
| Rule 90 open w3 h2 ring N=4 all | 3 | 3 | 16 | 28 | 67 | 96 |

Across curated environment entries, 181/1316 have persistent-bit savings but
902/1316 have total quotient description bits (including encoder) exceeding
the full-state table bits.  Persistent bits and description bits are separate
units; no universal savings claim is made.

## 8. Held-out rules and sizes (exact samples)

Held-out rules `(1,2,4,22,50,76,94,104,126,146,160,184,210,226,250)` were
evaluated at `(w,h)=(2,1),(2,2),(3,1),(3,2),(4,1)` and closed rings
`N=3,4`.  Sample exact values (persistent bits / class counts):

| rule | w=2,h=1 free / zero | w=3,h=1 free / zero | w=3,h=2 free / zero | w=4,h=1 free / zero |
|---|---|---|---|---|
| 1 | 2 `[4,4]` / 2 `[4,2]` | 3 `[7,7]` / 3 `[7,4]` | 3 `[7,7,7]` / 3 `[7,4,4]` | 4 `[11,11]` / 4 `[11,6]` |
| 50 | 2 `[4,4]` / 2 `[4,3]` | 3 `[8,7]` / 3 `[8,5]` | 3 `[8,7,7]` / 3 `[8,5,3]` | 4 `[16,13]` / 4 `[16,9]` |
| 76 | 2 `[4,4]` / 2 `[4,4]` | 3 `[8,7]` / 3 `[7,7]` | 3 `[8,7,7]` / 3 `[7,7,7]` | 4 `[16,13]` / 4 `[13,13]` |
| 126 | 2 `[4,4]` / 2 `[4,2]` | 3 `[8,7]` / 3 `[8,5]` | 3 `[8,7,7]` / 3 `[8,5,3]` | 4 `[16,12]` / 4 `[14,9]` |
| 250 | 2 `[4,4]` / 2 `[4,4]` | 3 `[8,8]` / 3 `[8,4]` | 3 `[8,8,8]` / 3 `[8,4,4]` | 4 `[16,16]` / 4 `[16,9]` |

Closed ring `N=4,h=1` held-out examples: Rule 1 `full` `[16,6]` pb4,
`parity` `[3,2]` pb2, `final_full` `[6,6]` pb3; Rule 50 `final_full`
`[11,11]` pb4.  Held-out entries also satisfy the same exact
monotonicity/verification checks; no parameter was fitted to them.

## 9. Data, determinism, resource log, reproduction

Commands (from repository root):

```bash
python3 -m experiments.contextual_ca.run_all
python3 -m pytest -q tests/test_contextual_ca.py
python3 seed.py
```

Generated deterministic data under `experiments/contextual_ca/data/`:
`manifest.json` plus 13 JSON files: `atlas_curated.json`,
`atlas_heldout.json`, `all256_w2h1.json`, `all256_w3h1.json`,
`all256_w2h2_ring_scan.json`, `all256_w3h2_scan.json`,
`all256_closed_ring.json`, `cut_spectra_w2h1.json`,
`ring_n3_graph_spectra.json`, `search_separations.json`,
`ordering_reversals.json`, `rule90_closed_open.json`,
`memory_examples.json`.  The manifest records each data file's byte count and
SHA-256, package source SHA-256s, parameters, versions (Python 3.12.3,
SymPy 1.14.0), and summary counts; it contains no wall-clock fields.
Manifest SHA-256 at this commit:
`7613a911c266e08f0c862bbbc5cfd2f0de35fc27a18df8de713aebe449f6ff71`;
total data size about 12.7 MB.  Resource log (this machine, exact CPU-only
Python): `run_all` ~22.6 s wall, full test file ~5.5 s wall, no external
network or numerical libraries beyond SymPy; all 256-rule scans are exact
arithmetic.

## 10. Risks, negative results, and limits

- **No asymptotic/universality claim.**  Everything here is a finite exact
  atlas at `w<=4,h<=2` (and all-256 scans at `w<=3,h<=2`, `N<=5`); no
  exponent, scaling law, or universality is inferred from small sizes.
- **Finite-domain minimality.**  The exact cut-spectrum separation searches
  cover all 256 rules at `w=2,h=1` and all 256 N=3 ring graph tensors; the
  ring-graph collision witness is for those declared party groupings.  A
  coarser/different port bundling, larger party dimensions, or another
  observation interface could change the comparison.
- **Quotient class only.**  `C(R|E)` is defined for layer-wise quotients of
  `R`; arbitrary non-quotient transducers with the same finite-horizon I/O
  behavior could in general be smaller.  We do not claim quotient optimality
  over all arbitrary transducers, nor a bridge to tensor/linear contextual
  rank except where explicitly computed as a separate baseline.
- **Partial transitions / tie-breaking.**  For state-dependent input
  availability, 15 curated coupled observation-restricted entries had
  multiple optimal partition sequences with identical class-count profile;
  the canonical partition is one optimiser.  Persistent bits/class profiles
  reported are the minimum objective values.
- **Linear baseline scope.**  GF(2) linear observability is exact only for the
  16 affine rules and only on the open block linearization; it ignores
  environment-state correlations in coupled contexts and has 5 observed
  overestimates (`block_zero_ext_all` ring cases).  It is not defined for
  nonlinear rules.
- **`g` scope.**  `g,e` computed only for N=3 one-step affine graph tensors
  parties `(x_i,y_i)`; no claim for N>3, nonlinear graph tensors, or open
  rectangles.  The non-stabilizer abstract witnesses from lane 8 are outside
  this lane's g scope.
- **Static baselines vs contextual task.**  Time-cut ranks, MPO bond
  dimensions, static cut spectra, and `g` are static tensor quantities on
  fixed port partitions/orderings; they do not in general determine
  `C(R|E)` (witnesses above).  Conversely contextual quotients are not
  claimed to beat MPO flattening ranks for tensor contraction.
- **Observation timing.**  The trace+final convention emits current-state
  endpoints at `t=0..h-1` before the update and final `x^h` after `h` updates;
  post-update emission or no-final tasks give different class counts.  Every
  table in the data states its observation modes and horizon.
- **No operational/protocol claim.**  The ordering reversals and contextual
  quotients are exact finite-state minimization statements; no physical CA
  runtime bound, energy claim, or sensor protocol is derived here.

## 11. What is proved vs refuted

**Finite exact certificates (proved in stated domains):** Rule 90 closed
parity quotient values and rejection of parity under open trace+final;
lane-8 compositional quotient counts 0/0/15 min4; all 53 seven-cut collision
groups and witness 90/150 values; all 15 ring-graph N=3 party-spectrum
collision groups and witness 102/170 values; ordering reversal witnesses
80/95 and 90/170 with exact values; linear observability equality on all
1152 uncoupled affine test cases; exact rank/charpoly implementation checked
against SymPy; empty-observation and monotonicity sanity checks.

**Refuted hypotheses:** “identical individual static cut spectra determine
`C(R|E)`” (refuted by 90/150 and 102/170 finite witnesses); “the closed-ring
Rule 90 parity quotient survives open trace+final coupling” (refuted);
“GF(2) linear observability rank equals contextual bits for coupled
state-dependent environments” (refuted by the 5 ring `block_zero_ext_all`
mismatches).

**Open risks:** finite sizes only; quotient-vs-arbitrary-transducer gap;
partial-partition tie multiplicity; scope of `g`; no asymptotic extrapolation.
