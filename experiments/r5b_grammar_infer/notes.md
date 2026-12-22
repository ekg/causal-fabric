# Lane 8 (Round 5B) — Automatic grammar/DAG inference for CA spacetime tables

**Status labels in this lane:** proved, independently reproduced, numerically
supported, conjectural, refuted.  Every compression ratio, size, equality
check, query/update count and exact fraction in `data/results.json` is exact
integer arithmetic (rational ratios are reduced `Fraction`s displayed with a
decimal convenience rendering).  Wall-clock timings live separately in
`data/timings.json` and are machine-dependent; they are excluded from the
deterministic manifest hash.  No asymptotic or extrapolation claim is made.

## 0. Files and reproduction

From the repository root:

```bash
python3 -m experiments.r5b_grammar_infer.run_all          # about 47 s on this machine
python3 -m pytest -q tests/test_r5b_grammar_infer.py     # 8 passed
```

- `experiments/r5b_grammar_infer/grammar.py` — exact `SLP` (deterministic
  RePair), `BlockDAG` (hash-consed dyadic repeated-block DAG), `BDDManager`
  (reduced ordered BDD), exact equality/query/update methods, exact encoding
  size and ratio helpers.
- `experiments/r5b_grammar_infer/ca_data.py` — deterministic finite CA
  open-rectangle transducer tables and closed-ring spacetime ensemble tables.
- `experiments/r5b_grammar_infer/run_all.py` — deterministic data generator
  and benchmark driver.
- `experiments/r5b_grammar_infer/data/results.json` — exact deterministic
  measurements (656 cases: 256+256 all-rule small scan, 64 held-out open,
  80 held-out ring).  SHA-256 recorded in `manifest.json`.
- `experiments/r5b_grammar_infer/data/timings.json` — wall-clock timings
  (machine-dependent, intentionally not hashed by the deterministic manifest).
- `experiments/r5b_grammar_infer/data/manifest.json` — SHA-256 of results and
  all lane sources, declared splits and parameters.
- `experiments/r5b_grammar_infer/claims.tsv`, `notes.md`.
- `tests/test_r5b_grammar_infer.py` — 8 deterministic exact tests.

The repository's central `tools/verify_manifests.py` was not edited (lane
ownership); the lane manifest is verified inside the lane test.  The parent
can add the lane hook during integration.

## 1. Declared model, interface and units

**CA convention** (identical to `context.md` and
`experiments/transducer/rules.py`):
`f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`, radius-one binary elementary CA.

**Finite tables** (`BinaryTable`: `2^n_vars` input rows, `n_outputs` output
bits per row):

1. `open_rectangle_transducer(rule, w, h)` — deterministic open-rectangle
   relation.  Input bits: `(x0_0..x0_{w-1}, L_0..L_{h-1}, R_0..R_{h-1})`.
   Row index: `x0 | (L_stream << w) | (R_stream << (w+h))`.  Output bits:
   `(F_0..F_{w-1}, LT_0..LT_{h-1}, RT_0..RT_{h-1})` with `F = x^h` and
   `LT_t = x^t_0`, `RT_t = x^t_{w-1}` for `t=0..h-1`.  Every input has
   exactly one output row: a total deterministic finite transducer table.
2. `closed_ring_spacetime(rule, N, h)` — homogeneous periodic ring ensemble
   over all `2^N` initial states.  Input bits = initial cell bits; output bits
   are time-major `(t, cell)` for `t=0..h`, cell `0..N-1` (`(h+1)*N` bits).

**Explicit baselines and exact units (bits, never summed into a vague scalar):**

- `payload_bits = num_rows * n_outputs` — dense declared-order table payload
  (keys implicit in the binary index; zero stored encoder table).
- `relation_bits = num_rows * (n_vars + n_outputs)` — explicit dictionary
  baseline storing key and value per row.
- `metadata_bits = bit_width(n_vars+1) + bit_width(n_outputs+1) +
  bit_width(num_rows+1)` — declared interface descriptor.
- `materialized_encoder_table_bits = num_rows * bit_width(payload_bits+1)` —
  optional generic key→payload-offset encoder table when arbitrary lookup
  cannot rely on the declared dense ordering.  Reported separately; never
  silently omitted.
- Every representation reports exact program bits from its declared encoding
  (below).  `payload_over_program` compares equal bit units.  Ratio > 1 means
  the representation is smaller than the explicit dense payload; ratio < 1 is
  a reported negative result, not hidden.

**Representations (all inferred automatically from the finite table):**

1. **Bit SLP** (`bit_slp`): deterministic RePair on the flattened row-major
   payload bit string (alphabet `{0,1}`).  At each step count adjacent pairs,
   choose the most frequent pair, break ties lexicographically (`lexmin`),
   replace all non-overlapping left-to-right occurrences with a new
   nonterminal, stop when no pair occurs at least twice; finish with a start
   rule if more than one top-level symbol remains.  `lexmax` is used only as
   an independent alternative grammar for exact equality checks.
2. **Token SLP** (`token_slp`): same deterministic RePair over the row-word
   sequence (alphabet size `2^n_outputs`, terminal width `n_outputs`).
3. **BlockDAG** (`block_dag`): hash-consed balanced dyadic repeated-block DAG
   over the flat bit string; identical aligned sub-blocks share one node
   (node split `left = length//2`, `right = length-left`).
4. **BDD** (`bdd`): reduced ordered BDD over the output truth-table columns,
   built in an isolated manager per table, fixed canonical decision order
   `[n_vars-1, ..., 0]`.  For a fixed domain/order, root tuples are canonical,
   so root-tuple equality is exact function equality; reachable internal node
   count is canonical.  No variable-order optimization is attempted.

**Exact program-bit encoding conventions** (implemented in
`program_bits()`; headers included so tiny-table overhead is visible):

- SLP: `sym_bits = bit_width(alphabet_size + rule_count)`,
  `arity_bits = bit_width(max_arity + 1)`, header = rule-count field +
  start-symbol field + declared arity-field width; each rule costs
  `arity_bits + len(rhs)*sym_bits`.  Token terminals occupy the symbol-number
  space `0..2^n_outputs-1`, so they cost about `n_outputs` bits per occurrence.
- BlockDAG: internal node costs two child ids (`child_bits`), leaf bits 0/1
  are implicit; header stores root length and node count.
- BDD: each reachable internal node costs one decision-level id plus two child
  ids (`var_bits + 2*child_bits`); root table costs `n_outputs*child_bits`;
  header stores `n_vars`, `n_outputs`, reachable-node count; canonical
  variable order costs 0 stored order-table bits.

**Query / update / equality semantics:**

- *Query* returns one output row / bit range without expanding the full
  sequence: `SLP.slice_symbols(row*n_outputs, n_outputs)` or
  `SLP.symbol_at(row)`; `BlockDAG.slice_symbols(...)`;
  `BDDManager.eval_roots(roots, row)`.  All row queries are verified against
  the explicit payload for every row in every case.
- *Equality* is exact: BDD root-tuple equality within one manager/order
  (`n_outputs` root comparisons); BlockDAG recursive structural equality with
  memoization; SLP exact aligned range decomposition with memoization, never
  allocating an expanded string.
- *Update* is one point/symbol path-copy update returning/recording the changed
  structure: SLP `update_symbol`, BlockDAG `update_bit`, BDD
  `flip_assignment`.  Updates benchmark data-structure mutation cost; they
  mutate a table entry and do **not** preserve CA dynamics.  SLP
  `update_symbol` creates only path-local rules but the current Python object
  copies the rule container (`O(rule_count)` container work, never expanded
  sequence); this implementation detail is recorded separately from
  `rules_added`, and `compacted()` reports reachable-rules size.

## 2. Dataset split and exact-convention checks

Deterministic splits declared in `manifest.json`:

- `DEV_RULES`: rules `r % 16 == 0` (16 rules); `HELDOUT_RULES`: rules
  `r % 16 == 3` (16 rules: 3, 19, 35, 51, 67, 83, 99, 115, 131, 147, 163,
  179, 195, 211, 227, 243).  All 256 rules are scanned at small development
  shapes.
- Dev shapes: open `(2,1),(2,2),(2,3)`; ring `(3,1),(3,2)`.
- Held-out shapes: open `(3,2),(3,3),(4,2),(2,4)` (input bits `7,9,8,10`);
  ring `(4,2),(4,3),(5,2),(5,3),(6,2)` (cells `4..6`, `(h+1)*N` outputs
  `12..20`).

Exact CA convention cross-checks (in `results.json.verification`): open
rectangle table rows match direct port simulation for all inputs at every
held-out shape (rule 3); ring tables match an independent direct local-rule
implementation for every initial state/time/cell at every held-out shape
(rule 3).  Tests additionally cross-check open tables against an independent
test-side block simulation and ring tables against
`experiments.reference.ca.evolve` for rules `3,30,90,110,195,243`, `N=4,h=2`.

## 3. Exact reconstruction and no-expansion witness

All four representations reconstruct all **656** tables exactly (0 mismatches):
256 all-rule open `w2h2`, 256 all-rule ring `N3h2`, 64 held-out open
(16 rules × 4 shapes), 80 held-out ring (16 rules × 5 shapes).  Every exact
flag in every record is `true`; `run_all.py` raises on any mismatch.

Tests exercise no-expansion operations on a length-16384 all-zero repeated
string and a 14-variable parity truth table (a finite witness, not an
asymptotic claim):

| Representation | Size/length | Program bits | Query | Equality | Update |
|---|---|---|---|---|---|
| RePair bit SLP on `0^16384` | 16384 bits | 150 bits, 14 rules | `symbol_at` 14 rule visits; 50-bit slice 62 visits | exact equality to an independent 4-ary grammar (7 rules, 143 bits) in 763 calls (< 16384); unequal after one-bit update in 47 calls | 14 path depth, 14 rules added; query confirms flipped/unchanged bits |
| BlockDAG on `0^16384` | 16384 bits | 131 bits, 14 internal nodes | query 14 node visits; 5-bit slice 17 visits | structural memo equality to copy | 14 nodes added, 15 path visits, reachable 27, dead 1 |
| BDD on 14-variable parity | 16384 truth rows, 1 output | 393 bits, 27 reachable nodes | one evaluation 14 node visits | canonical root equality 1 root comparison | flip 15 visits, 13 manager nodes added |

These checks are in
`tests/test_r5b_grammar_infer.py::test_no_expansion_operations_on_large_repeated_string`.
No equality/query/update call path calls `expand()`.

## 4. Exact compression results

All ratios below are exact reduced fractions from equal bit units; decimal
renders are convenience only.

### 4.1 All-256 small scan (development shapes)

**Open rectangle `w=2,h=2` (256 rules; payload 384 bits/table, total 98,304):**

- Best per-case representation: BDD in **256/256** (unique minima).
- Best aggregate payload/program: `6144/4039 = 1.521169`; per-case min
  `128/135 = 0.948148` (one case where best program exceeds payload), median
  `192/131 = 1.465649`, max `192/17 = 11.294118`.
- Counts with `program_bits < payload_bits`: BDD **244/256**, token SLP
  **54/256**, bit SLP **6/256**, BlockDAG **4/256**.
  RePair/BlockDAG sequence grammars are mostly larger than the dense payload
  under the declared encoding at this tiny size.

**Closed-ring spacetime `N=3,h=2` (256 rules; payload 72 bits/table, total 18,432):**

- Best representation: token SLP **245/256**, BDD **11/256**.
- Best aggregate payload/program: `1024/1391 = 0.736161`; min `8/11`,
  median `8/11`, max `72/59 = 1.220339`.
- Counts with `program_bits < payload_bits`: BDD **5/256**, token SLP 0/256,
  bit SLP 0/256, BlockDAG 0/256.  The tiny tables are dominated by headers and
  symbol ids; this is a bounded negative result for grammar compression on
  tiny ring tables.

### 4.2 Held-out open-rectangle transducers (64 cases: 16 held-out rules × 4 shapes)

- **BDD is uniquely minimal in 64/64 held-out cases.**
- Best aggregate payload/program: `142336/25423 = 5.598710`; per-case min
  `896/549 = 1.632058` (rule 227 `w3h2`), median `2712128/623545 = 4.349531`,
  max `10240/81 = 126.419753` (rule 51 `w2h4`).
- Per-shape best aggregate ratios: `w2h4 163840/21023 = 7.793369`,
  `w3h3 73728/15643 = 4.713162`, `w4h2 32768/8297 = 3.949379`,
  `w3h2 14336/5883 = 2.436852`.  Every shape has 16/16 BDD wins.
- Representation aggregate ratios and strict-below-payload counts:

| Representation | Aggregate payload/program | decimal | below / equal / above payload |
|---|---|---|---|
| BDD | `142336/25423` | 5.598710 | 64 / 0 / 0 |
| token SLP | `71168/48623` | 1.463669 | 42 / 0 / 22 |
| bit SLP | `142336/149143` | 0.954359 | 19 / 0 / 45 |
| BlockDAG | `284672/295703` | 0.962696 | 21 / 0 / 43 |

Negative result: under the declared program-bit encoding, RePair and
repeated-block DAGs do **not** beat the dense payload in aggregate on these
held-out finite tables, although they win on individual structured/degenerate
tables (e.g. constant/degenerate rules; token SLP max per-case ratio
`10240/281 = 36.441281`).  BDD compression is strong on these one-step
functions under the fixed descending variable order, but no claim is made that
this persists for larger shapes, other orders, or arbitrary CA rules.

### 4.3 Held-out closed-ring spacetime ensembles (80 cases: 16 rules × 5 shapes)

- Best representation: token SLP **53/80**, BDD **27/80**.
- Best aggregate payload/program: `8704/7819 = 1.113186`; per-case min
  `24/29 = 0.827586` (rule 227 `N4,h2`), median `320/353 = 0.906516`, max
  `16/3 = 5.333333` (rule 51 `N6,h2`).
- Only **25/80** cases have best program bits below payload; the largest ring
  ensemble (`N=6,h=2`, payload 1152 bits) has best aggregate ratio
  `4608/3385 = 1.361300` with BDD winning 13/16 and token SLP 3/16.
- Representation aggregate ratios and below counts: BDD `5440/7009 = 0.776145`
  (25/80), token SLP `2720/3029 = 0.897986` (0/80), bit SLP
  `10880/21797 = 0.499151` (0/80), BlockDAG `43520/177249 = 0.245530` (0/80).
  This is an honest bounded negative result: most small ring tables do not
  benefit from these grammar encodings once headers/symbol ids are charged.

### 4.4 Combined held-out totals (144 cases)

- Best aggregate payload/program: `328192/89941 = 3.648970`; min
  `24/29`, median `896/549 = 1.632058`, max `10240/81`; selected best:
  BDD 91/144, token SLP 53/144.
- Note the aggregate is dominated by the open-rectangle tables; reporting
  per-dataset and per-shape exact numbers avoids hiding the ring negatives.

## 5. Interface/encoder accounting reversal (exact)

When the dense declared binary ordering is used, no encoder table is stored.
If arbitrary key→offset lookup is charged a materialized encoder table
(`rows * bit_width(payload_bits+1)` bits), the total-storage verdict reverses:

- **Held-out open:** dense explicit total `285,760` bits; explicit dictionary
  `570,432` bits; best encoder-inclusive total `457,438` bits.
  Aggregate dense/encoder-inclusive ratio `142880/228719 = 0.624697`;
  dictionary/encoder-inclusive `285216/228719 = 1.247015`.
  Encoder-inclusive best is smaller than dense explicit in **0/64** cases, but
  smaller than explicit dictionary in **60/64** cases (BDD storage beats
  carrying keys+values, not the dense payload).
- **All-256 open `w2h2`:** dense total `101,632`, dictionary `199,936`,
  encoder-inclusive best `215,408`; encoder-inclusive wins vs dense **0/256**,
  vs dictionary **75/256**.
- **All-256 ring `N3h2`:** dense `20,992`, dictionary `27,136`,
  encoder-inclusive `41,934`; wins **0/256** vs both.
- **Held-out ring:** dense `44,592`, dictionary `57,904`,
  encoder-inclusive `65,511`; wins vs dense **6/80**, vs dictionary **13/80**.
- **Combined held-out:** dense `330,352`, dictionary `628,336`,
  encoder-inclusive `522,949`; wins vs dense **6/144**, vs dictionary
  **73/144**.

Thus a headline dense-payload ratio (e.g. 5.60× on held-out open) does not
survive a materialized encoder-table charge relative to dense storage, though
it survives relative to key+value dictionary storage; both are reported
separately.  BDD variable order is canonical descending (0 stored order bits);
a materialized arbitrary order would cost `n_vars*bit_width(n_vars)` bits
(reported per case; e.g. 56 bits at `n_vars=14`, 18 bits at `n_vars=6`).

## 6. Query / update cost tradeoff (exact counts and separate timings)

**Exact operation counts** (verified exact queries over every row of every
tested table; totals across all 144 held-out cases):

| Query implementation | Held-out combined operations | Open-only | Ring-only |
|---|---:|---:|---:|
| explicit row reads | 33,280 | 30,720 | 2,560 |
| explicit row-bit reads | 328,192 | 284,672 | 43,520 |
| bit SLP rule visits (`slice_symbols`) | 555,338 | 511,049 | 44,289 |
| token SLP rule visits (`symbol_at`) | 167,650 | 165,090 | 2,560 |
| BlockDAG node visits (`slice_symbols`) | 592,896 | 538,624 | 54,272 |
| BDD node visits (`eval_roots`) | 953,960 | 861,440 | 92,520 |

Token SLP query is below the explicit bit-read count (one row-token lookup per
row) and equal to explicit row reads on ring tables; bit-level SLP, BlockDAG
and BDD query operations exceed explicit row-bit reads on the held-out set.
Compression and query cost trade off; neither is claimed to dominate.

**Equality exactness/cost on held-out cases (144):**

- BDD canonical root equality: exact, `root_comparisons` equals the number of
  output columns (7..20); copies equal, one-entry perturbations unequal;
  full-domain evaluation cross-check agrees on all cases.
- BlockDAG structural memo equality: copies 29..859 calls (median 142; max
  `calls/length = 0.365`), perturbed 42..494 calls (max ratio `0.271`), all
  exact.
- SLP range-decomposition equality: exact on all equal/unequal pairs; copies
  103..17,444 calls on 192..10,240-bit strings; **negative result:** in the
  worst observed case calls reach `9379/2048 = 4.58×` the expanded length, so
  exact SLP equality without expansion is not guaranteed cheap by this
  algorithm (it still never allocates the expanded string; BDD/BlockDAG
  canonical forms are the cheap exact-equality paths here).

**Exact update counts (144 held-out cases):**

- Bit SLP: path depth 1..11, rules added 1..11, compacted program bits ≤17,013.
- Token SLP: path depth 1..9, rules added 1..9, compacted program bits ≤11,319.
- BlockDAG: path visits 8..14, nodes added 4..12; fresh DAGs reported.
- BDD: visits 5..11, newly allocated nodes 1..9, updated program bits 159..3,216.
  All updated expansions/evaluations verified exact on all rows/cases.

**Machine-dependent wall-clock snapshot** (`data/timings.json`, excluded from
deterministic manifest; totals over 144 held-out cases, query repeats = 10,
SLP update repeats = 100):

- Query times: explicit 0.0156 s; bit SLP 21.0243 s; token SLP 2.3557 s;
  BlockDAG 2.0238 s; BDD 1.3626 s.
- Inference times: bit SLP 2.8038 s; token SLP 0.6535 s; BlockDAG 0.1323 s;
  BDD 0.1423 s.
- Update times: bit SLP (100 repeats) 1.8060 s; token SLP (100 repeats)
  0.8451 s; BlockDAG single update 0.0081 s; BDD single first-time isolated
  update 0.0008 s.
- Whole `run_all` was about 47 s on this machine; all-rule scans 1.26 s,
  held-out open 42.20 s, held-out ring 3.29 s.
Timings are single-machine snapshots for relative scale; they are not used in
any compression claim.

## 7. Bounded coverage, negative results and open risks

- Finite sizes only: open-rectangle input width `n_vars = w+2h` up to 10 and
  ring `N` up to 6, `h` up to 3.  Exact ratios at these sizes are finite
  measurements; no asymptotic exponent, universal compressibility, or
  transition threshold is claimed.
- The flattened-table RePair/token/block encodings are conservative and lose
  to dense payload on many tables, especially tiny ring ensembles and chaotic
  open rules; declared encoding overhead (headers, arity/child id widths,
  long top-level start sequences) is included in every program-bit count.
  Better encoding conventions or structure-aware grammars could change the
  finite verdicts; no claim is made that these are optimal compression
  schemes.
- BDD equality and canonical node counts are exact only for the declared
  domain and fixed variable order; no variable-order search or cross-order
  equivalence was done.  BDD sizes are reported for that declared order only.
- Update benchmarks are data-structure path-copy operations (they intentionally
  corrupt the table to measure mutation cost), not physical CA updates; SLP
  update container copying is implementation overhead recorded as such.
- Query/equality operation counts are for the stated Python implementations,
  not lower bounds; wall-clock times depend on Python/hardware.
- `tools/verify_manifests.py` was not modified due lane ownership; the lane
  manifest is checked by the lane test and can be integrated by the parent.
