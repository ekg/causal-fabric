# Lane 2 — Round 5 shared-program CA streaming/transducer benchmark

All claims are exact finite computations / exact integer arithmetic unless a
row says otherwise.  Status labels follow the repository protocol (`proved`,
`independently reproduced`, `numerically supported`, `conjectural`,
`refuted`).  Lane ledger: `experiments/round5_shared_program/claims.tsv`.
Everything here is finite-size exact evidence over small instances; **no
asymptotic scaling law is inferred from these sizes**.

## 1. Cost model and accounting conventions

### 1.1 Shared-program total

For `n >= 1` identical copies of a region realization:

```
M_total(n) = M_program + n * M_state
```

* `M_program` is stored once for the deployment (shared transition/output
  program or table, terminal output table/decoder, shared state encoder table,
  environment interface map, context codebook when used).
* `M_state` is held by every copy: persistent quotient state bits plus the
  physical exterior state bits `env_state_bits` when the task is embedded in a
  ring (`m = N - w`; zero for `fixed0`/`free`).  The exterior state charge is
  identical across all modes in a row, so it cancels in pairwise thresholds;
  it is kept in absolute totals.
* `full_description` convention: shared program counts the **all-layer**
  encoder table (`sum_t |X_t| ceil(log2 K_t)`) exactly as Round 4
  `full_description_bits`; per-instance table modes count the Round-4
  `full_description_bits` per copy.
* `runtime_stored` convention: shared program counts only the initialization
  encoder (the all-layer encoder table is build-time metadata not consulted
  online); per-instance table modes count Round-4 `runtime_stored_bits` per
  copy.  Both conventions are computed and reported.
* Encoder/terminal tables: shared quotient modes (flat tables, ANF circuits,
  OBDDs, context-restricted ANF, flat state encodings) use the exact Round-4
  table cost for encoders and terminal payloads; compiled encoder/decoder
  alternatives are also computed and stored in row `components` so the
  comparison is not hidden.  This isolates transition/output representation
  size from encoder-format side effects.
* Clock: Round-4 free-clock convention for layer-specific machines (the layer
  schedule is shared program metadata; no per-instance clock bits).  Full
  on-the-fly is time-homogeneous and needs no clock; flat state encodings
  encode the layer in the state id and also need no clock.  A per-instance
  clock charge would add the same `ceil(log2(h+1))` bits to all
  layer-specific modes and would raise thresholds; see open risks.
* Units are never mixed: program storage is in **bits** with a declared exact
  serialization; per-instance state is in **bits**.  Runtime work is reported
  separately in rule evaluations/step, table lookups/step, exact ANF gate
  evaluations/horizon, exact worst-case OBDD node visits/horizon, and boundary
  input port bits/horizon.  Gate counts and BDD node counts are reported
  separately from program bits.

### 1.2 Exact representations

* **Full-state on-the-fly** (`full_state_on_the_fly`): shared parameter is one
  homogeneous 8-bit rule number (a general 3-input Boolean rule truth table
  needs 8 bits if a fixed universal interpreter is assumed; fixed interpreter
  code is shared infrastructure priced at 0); per-copy state `w` bits.
  Candidate compiled local-rule ANF/OBDD alternatives are recorded in row
  components but are not used to lower the baseline program bits.
* **Full-state shared table** (`full_state_shared_table`): shared exact
  reachable next-state table over the declared layer alphabets; same `w`-bit
  per-copy state; no state reduction.
* **Minimal task machine / contextual quotient** (`task_machine_*`): exact
  layer-specific quotient `K_t`, persistent bits `ceil(log2 max_t K_t)`.  The
  independent response-function baseline (Round-4 `response_function_analysis`)
  is built for every distinct queried quotient and compared; every row matches
  in class counts, partitions, persistent bits and transition bits.
* **Uncontextual quotient** (`uncontextual_*`): same construction with free
  alphabet `{0,1,2,3}` at every layer, no environment interface table.
* **Per-instance tables** (`task_machine_per_instance_tables`,
  `uncontextual_per_instance_tables`): `M_program = 0`; each copy stores its
  own complete transition/output/terminal/encoder tables (+ interface for the
  contextual one), exactly the Round-4 full-description cost per copy
  (`full`) or runtime-stored cost per copy (`runtime`).
* **Shared flattened tables** (`task_machine_shared_tables`,
  `uncontextual_shared_tables`): one shared copy of the transition/output
  table, terminal output table, encoder table and interface map; per-copy
  state only `p + env_state_bits`.
* **Compiled ANF circuits** (`task_machine_anf_circuit`,
  `uncontextual_anf_circuit`): Boolean functions for next-class bits and
  output endpoint bits compiled to an exact hash-consed algebraic normal form
  AND/XOR DAG.  Program bits are the exact canonical serialization: each gate
  uses a 2-bit opcode plus two operand indices of width
  `ceil(log2(total_nodes))`, and each output stores one root index; fixed
  headers are excluded consistently.  Gate count is reported separately.
  This is a deterministic compiled representation, not a global minimum gate
  circuit search; thresholds are exact for the declared representation.
* **Compiled OBDDs** (`task_machine_obdd`, `uncontextual_obdd`): shared reduced
  ordered BDD over state bits and boundary input bits; node serialization
  stores level index and two child indices (terminals 0/1) plus roots.  Held-out
  rows with at most 5 layer variables (128 rows) use **exhaustive minimum-order
  search** over all permutations; larger rows and flat encodings use the best
  of four declared candidate orders (`state_first`, `boundary_first`,
  `reverse`, `interleave`).  Flat encodings with more than 6 variables fall
  back to candidate orders.  Exact-minimum-order improvements over the
  candidate best are recorded separately.
* **Context-restricted parameterized circuit**
  (`context_parameterized_anf_circuit`): ANF circuit compiled per layer over
  the minimal code of the allowed boundary alphabet (`ceil(log2 |B_t|)` port
  bits; 0 bits for a singleton alphabet), plus a shared codebook of `2*|B_t|`
  bits per layer mapping codes to boundary pairs, plus the shared interface
  map.  Compared with the generic raw circuit which takes two raw boundary
  bits at every layer even when the alphabet is restricted.
* **Shared flat state encoding** (`flat_state_shared_tables`,
  `flat_state_anf_circuit`, `flat_state_obdd`): layer classes assigned
  disjoint flat ids `offset_t + class_id`; state register width
  `ceil(log2 sum_t K_t)`; transitions are time-homogeneous (one shared program
  for all layers, no layer index).  Union boundary alphabet minimally coded;
  disallowed values and unreachable state ids filled with 0.  The encoder table
  maps physical states to flat ids and therefore widens accordingly.
* **Fill rule:** unreachable state codes, disallowed boundary values and
  unused boundary codes are filled with 0 in compiled truth tables; all valid
  entries are verified exhaustively, and compiled truth tables are verified on
  every assignment including fills.

### 1.3 Threshold solver

`core.threshold_crossing` solves `pa + n*sa < pb + n*sb` exactly over integers
`n >= 1` with no floating point.  It returns the strict-win regime for A
(`a_always_wins`, `a_wins_from_n`, `a_wins_through_n`, `b_always_wins`,
`b_wins_except_tie`, `always_tie`), exact `n_star_strict_a_win`, bounded
`max_n_strict_a_win`, and any exact `tie_at_n`.  Every row stores thresholds
for both `full_description` and `runtime_stored` conventions for 20 declared
mode pairs.  Tests re-check the solver against direct evaluation on
boundaries n*-1, n*, n*+1 and randomized integer cases.

## 2. Files, deterministic panels, manifest, reproduction

Lane files:

* `experiments/round5_shared_program/core.py` — truth-table/ANF/OBDD
  compilation and exact serializations, exact mode costs, exact threshold
  solver, per-row cost builder.
* `experiments/round5_shared_program/run_benchmark.py` — deterministic driver
  writing `results.json` and SHA-256 `manifest.json`.
* `experiments/round5_shared_program/results.json` — exact machine-readable
  results (compact canonical JSON; 2,932,574 bytes and SHA-256
  `d47816533019d6d3d06bd3c33138e1ff40d269d5f24865e718e4805c2ffde5e8` at this
  commit; manifest records both).  Held-out rows retain a compact `components`
  breakdown sufficient to recompute every mode's program/state bits exactly
  (table/encoder/interface/offline counts, gate/node/table counts); both panels
  carry `summary.component_totals`.
* `experiments/round5_shared_program/manifest.json` — SHA-256 manifest with
  results/source hashes, seed, parameters, command.
* `experiments/round5_shared_program/claims.tsv`, `notes.md`.
* `tests/test_round5_shared_program.py`.

Deterministic parameters:

* `SEED = 20250410`; held-out rule sample (same as Round 4):
  `[20, 38, 57, 58, 75, 77, 78, 87, 92, 102, 118, 147, 178, 184, 187, 235]`.
* Held-out panels (16 rules each, 272 rows total):
  * `(w=2,h=3,N=4,init=zero,final=True)` envs `fixed0, ring_ext0, ring, free`;
  * `(w=3,h=3,N=5,init=zero,final=True)` envs `fixed0, ring_ext0, ring, free`;
  * `(w=4,h=3,N=6,init=zero,final=True)` envs `fixed0, ring_ext0, ring, free`;
  * `(w=4,h=4,N=6,init=zero,final=False)` envs `fixed0, ring_ext0, free`;
  * `(w=4,h=2,N=6,init=all,final=False)` envs `ring, free`.
* Exhaustive small panel (all 256 rules, 1,024 rows):
  `(w=2,h=3,N=4,init=zero,final=True)` envs `fixed0, ring_ext0, ring, free`.
* Exact-minimum-order OBDD search enabled for held-out rows with `w <= 3`
  (128 rows); all other rows use declared candidate orders.

Commands from repository root:

```bash
python3 -m experiments.round5_shared_program.run_benchmark   # ~20 s
python3 -m pytest -q tests/test_round5_shared_program.py
sha256sum experiments/round5_shared_program/results.json
```

Current manifest values are written by the run (including `lane_artifacts`
SHA-256 for `notes.md` and `claims.tsv`); results bytes and SHA-256 are checked
by tests against `manifest.json` and the committed `results.json`.

### 2.1 Exact verification totals (all 1,296 rows)

* 956 exact quotients built and structure/minimality/rollout verified
  (free/contextual quotients cached across envs); 7,391/7,391 class pairs
  distinguished; 29,228 allowed rollout checks; 13,120 coupled ring checks and
  470 robust-consistency checks; **0 errors**.
* 956 independent response-function baselines built; 53,451 residual behavior
  entries; **0 response mismatches**; all 1,296 rows have
  `response_baseline_match = true` and `free_response_baseline_match = true`.
* Compiled-representation verification: **2,642,076 total checks, 0 errors**
  (1,032,374 held-out + 1,609,702 exhaustive), comprising **2,421,352
  truth-table output-bit checks** (ANF/OBDD truth tables, context-coded ANF,
  flat machine tables, encoder/terminal maps, local-rule circuits) and
  **220,724 compiled machine-cell checks** (67,224 contextual + 108,684 free
  + 44,816 flat), all with **0 errors**.

## 3. Exact thresholds — held-out panel (272 rows)

All counts below are exact row counts; `n*` is the smallest `n >= 1` with
strict A win and `tie` the largest/non-strict boundary if any.  `full` is the
full-description convention; runtime is reported separately.

### 3.1 Shared task-machine tables vs full-state on-the-fly

`task_shared_tables_vs_full_otf` (`full`):

* `a_always_wins`: 16 rows (contextual state saving already covers program
  difference at n=1).
* `a_wins_from_n`: 150 rows; exact n* values span **2..209** (tie at n*-1
  where `program_diff` is an exact multiple of the state saving).  Notable
  exact thresholds: 48 rows at n*=2, 3 at n*=3, 1 at n*=4, 1 at n*=5, ...
  maximum 209 (rule 102, `(w=4,h=2,N=6,init=all,final=False)`, ring: classes
  `[8,4,1]`, p=3, state saving 1 bit, shared program 216 bits vs OTF program
  8, hence n*=209, tie 208).
* `b_always_wins`: 106 rows — **exactly the 106 rows with p_ctx == w** (0
  rows have p_ctx > w).  State saving is zero, so shared minimization can never
  catch the 8-bit rule parameter; e.g. rule 20 at `(w=2,h=3,N=4,ring)`
  classes `[1,2,4,4]`, `p=2=w`, shared program bits 144 vs OTF 8, state diff
  0 (both include the ring exterior 2 bits), loses for all n (n*=None,
  max_n=0).
* Condition counts: p_ctx < w in 166/272 rows; p_ctx == w in 106/272;
  p_ctx > w in 0/272.
* `runtime_stored` changes the exact thresholds because only the
  initialization encoder is charged in the shared program (the all-layer
  encoder table is omitted) while per-copy state is unchanged; kind counts
  stay 16 always / 150 from-n / 106 never, but n* shifts (e.g. rule 20 at
  `(w=4,h=3,N=6,ring_ext0)`: full n*=26 (tie 25), runtime n*=24; rule 102
  ring: full n*=209, runtime n*=177).  Example rule 20 fixed0 w=4 has both
  conventions n*=2 (tie 1).

Concrete held-out examples (`full`, 272 rows):

| rule, config, env | p_ctx vs p_free | shared tables P/S | full OTF P/S | n* (tie) | flat tables n* |
|---|---|---|---|---|---|
| r20, w4 h3 zero final1, fixed0 | 0 vs 3 | 12 / 0 | 8 / 4 | 2 (1) | 11 (tie10) |
| r20, w4 h3 zero final1, ring_ext0 | 1 vs 3 | 84 / 3 | 8 / 6 | 26 (—) | 152 (tie151) |
| r20, w4 h3 zero final1, ring | 3 vs 3 | 186 / 5 | 8 / 6 | 179 (178) | never |
| r20, w4 h3 zero final1, free | 3 vs 3 | 134 / 3 | 8 / 4 | 127 (tie126) | never |
| r102, w4 h2 all final0, ring | 3 vs 3 | 216 / 5 | 8 / 6 | 209 (tie208) | never |
| r57, w2 h3 zero final1, fixed0 | 0 vs 2 | 60 / 0 | 8 / 4 | 2 (1) | never |

In the r20 ring row, p_ctx == p_free == 3 (the ring alphabet spreads to all
four pairs) so contextual shared tables have the same per-copy state as
uncontextual shared tables and 52 more program bits of interface table, hence
they lose to uncontextual for all n; they still eventually beat full-state
on-the-fly at n*=179 (tie 178) because p_ctx=3<w=4 leaves a 1-bit slope
advantage.  In the r20 ring_ext0 row B is `[[0,1,2,3],[0],[0]]`, so only later
layers collapse; p=1 and state saving 3 gives finite n*=26 despite the
interface overhead.

### 3.2 Per-instance tables vs shared tables and vs full on-the-fly

* `task_shared_tables_vs_task_per_instance_tables`: **272/272 rows have
  `a_wins_from_n`, n*=2 (tie at n=1)** in both conventions.  This is an
  accounting identity when the shared program bit count `T > 0` equals the
  per-copy table bits; if `T = 0` the modes tie for all n.
* `task_per_instance_tables_vs_full_otf`: 16 rows `a_wins_through_n` with
  `max_n=1` (task-specific tiny tables can beat the 8-bit generic rule
  parameter at n=1 when p is small; they lose from n=2); 208 rows
  `b_always_wins`; 48 rows `b_wins_except_tie` (tie at n=1).  **Per-instance
  tables never win for any n >= 2 in any of the 272 held-out rows** (nor in
  any of the 1,024 exhaustive rows: 40 max_n=1, 728 always lose, 256 tie at
  n=1 then lose).

### 3.3 Shared contextual vs shared uncontextual tables

`task_shared_tables_vs_uncontextual_shared_tables` (`full`):

* p_ctx < p_free (119 rows): 106 `a_always_wins`, 13 `a_wins_from_n` with
  exact n* in **8..37** (ties at n*-1).  Examples:
  * r87 `(w=2,h=3,N=4,ring_ext0)`: p 0 vs 2, programs 60 vs 46, state diff
    -2, n*=8 (tie 7);
  * r187 same config: p 0 vs 2, programs 60 vs 42, n*=10 (tie 9);
  * r235 same config: p 1 vs 2, programs 80 vs 58, n*=23 (tie 22).
* p_ctx == p_free (153 rows): 4 `a_always_wins`, 80 `always_tie`, 69
  `b_always_wins`.  The 80 ties are exactly the 80 free-alphabet held-out rows
  where contextual and uncontextual programs are identical and interface is
  0.  The 69 losses are rows where p does not improve and the shared
  interface table makes contextual strictly larger (e.g. r20 w4h3 ring:
  interface 52 bits, contextual program 186 vs uncontextual 134, state equal,
  loses all n).
* `runtime_stored`: 104 always / 19 from-n (n* 3..41) / 80 tie / 69 lose.
  The exact split differs from `full` because the all-layer encoder table in
  the program is replaced by the initialization encoder.

### 3.4 Compiled circuits, OBDDs, context restriction, state encodings

Held-out counts (`full`):

* `task_anf_vs_task_shared_tables` (same state bits, program-only): ANF
  strictly smaller in **2/272** (e.g. rule 102 `(w=4,h=2,N=6,all,final=False,ring)`
  classes `[8,4,1]`: ANF transition 211 vs table program 216, saving 5 bits),
  table smaller in **270/272**.  Exhaustive panel:
  table smaller in **1,024/1,024** (ANF strict wins 0).  Exact ANF
  serialization overhead makes flattened tables a strong baseline in bits.
* `task_obdd_vs_task_anf`: OBDD strictly smaller in **268/272** held-out
  (and 1,024/1,024 exhaustive), larger in 4/272.
* `task_obdd_vs_task_shared_tables`: OBDD strictly smaller in **6/272**,
  tie in 36, larger in 230; exhaustive: tie 237, larger 787, OBDD strict win
  0.  A concrete OBDD-over-table win: rule 57 `(w=4,h=2,N=6,all,final=False,
  ring)` classes `[16,4,1]`: OBDD 310 bits vs shared table 312 (2-bit saving),
  same state bits 5.
* Exact minimum-order OBDD search (128 held-out rows with `nvars<=5`):
  exact order strictly improves on the best declared candidate in **21/128**
  rows (107 equal, 0 worse), saving **10..61 bits** per row (total 508 bits
  across the 21 rows).
* `context_parameterized_anf_vs_task_anf` (program-only, same state):
  * held-out: 96 `a_always_wins`, 36 `always_tie`, 140 `b_always_wins`;
  * all 140 full-alphabet rows lose because the context codebook bits are
    added to an identical generic circuit; all 132 restricted rows win or tie
    (no losses).  Subtracting codebook bits (transition-only comparison):
    all 140 full-alphabet rows tie and all 132 restricted rows strictly win
    (no ties/losses), i.e. the context-coded circuit itself never loses on
    restricted held-out rows;
  * exhaustive: 358 wins / 128 ties / 538 losses with codebook; full-alphabet
    486 all lose, restricted 358 wins / 128 ties / 52 losses.  Without
    codebook: 521 restricted wins / 12 ties / **5 losses** and full 486 ties;
    thus on 5 restricted exhaustive rows the context-coded ANF DAG is
    syntactically larger than the generic raw ANF DAG (e.g. B_t size 3
    re-encoding changes monomials), a small negative result for "restricted
    input coding always shrinks ANF".
* Flat shared state encoding:
  * flat state bits > p_ctx in **270/272** held-out (and 1,024/1,024
    exhaustive); equal in 2/272; flat state bits < w in 86/272 held-out and
    0/1,024 exhaustive.
  * `flat_tables_vs_task_shared_tables`: flat loses in all 272 held-out and
    all 1,024 exhaustive rows (larger state register and larger union-alphabet
    table); `flat_obdd_vs_task_obdd`: flat loses all 272/1,024.
  * `flat_tables_vs_full_otf`: 86 held-out `a_wins_from_n` (n* 11..192; these
    are exactly the 86 rows with flat state bits < w); 186 `b_always_wins`.
    Exhaustive: 1,024 `b_always_wins` (0 rows with flat bits < w).
  * `flat_anf_vs_task_anf`: 18 held-out `a_wins_through_n` with `max_n` 12 or
    20 (flat time-homogeneous circuit is smaller as a program but uses 2 more
    state bits, so it wins only for small n; e.g. rule 57 w2 fixed0 classes
    `[1,1,1,1]`: flat ANF 58 bits vs layer ANF 84, state +2, max_n=12, tie
    n=13); 254 `b_always_wins`.  Exhaustive: 96 `a_wins_through_n` (max_n 12
    or 20), 928 `b_always_wins`.
* Full-state shared table vs full OTF (same per-copy state, program-only):
  87 rows `a_always_wins` (reachable-state table has fewer than 8 bits of
  program), 22 `always_tie`, 163 `b_always_wins` held-out; exhaustive
  468/64/492.  This is a program-only effect for tiny reachable state sets,
  not a state reduction; full-state table cannot reduce `M_state`.

### 3.5 Condition breakdowns (exact)

Held-out:
* `p_ctx < w`: 166 rows; `task_shared_tables_vs_full_otf` 16 always + 150
  from-n; `task_anf_vs_full_otf` 166 from-n (n* 3..2016; table has lower
  threshold than ANF in most rows).
* `p_ctx == w`: 106 rows; all shared-table/ANF/OBDD-vs-OTF comparisons
  `b_always_wins`; zero rows with p_ctx > w.
* `p_ctx < p_free`: 119 rows; shared contextual vs uncontextual 106 always +
  13 from-n; `p_ctx == p_free`: 153 rows; 4 always / 80 tie / 69 lose.
* env restricted (some `|B_t| < 4`): 132 rows; env full alphabet: 140 rows.

Exhaustive (256 rules at w=2):
* `p_ctx < w`: 544 rows (40 always wins, 504 from-n; shared-table n* 2..81);
  `p_ctx == w`: 480 rows all `b_always_wins`; p_ctx > w: 0.
* `p_ctx < p_free`: 364 rows (332 always, 32 from-n 5..33); equal: 660 rows
  (56 always, 256 tie, 348 lose).
* flat state bits > p_ctx: all 1,024; flat tables always lose to layer
  tables and to full OTF; flat ANF bounded wins 96 rows (max_n 12/20) and
  loses 928.

## 4. Runtime and compile/offline vs runtime accounting

Reported separately in every mode (never converted into bits):
* full-state on-the-fly: `w` block cell evaluations per step, 0 table
  lookups; compiled local-rule circuit gate count is recorded in row
  components (`anf_gate_count`, `obdd_node_count`) and would cost `w*G`
  gate evaluations per step if used instead of the rule parameter.
* table modes: 1 table lookup per step, 0 cell evaluations; program table
  entries reported; offline preprocessing cell evaluations from Round-4
  quotient build recorded in components.
* ANF compiled modes: exact AND/XOR gate count of the layer circuit and exact
  total gate evaluations over the horizon (sum over layers; flat circuit is
  evaluated `h` times); boundary input bits per horizon recorded separately.
* OBDD modes: exact node count and exact worst-case node visits over all
  truth-table assignments per layer summed over the horizon (including filled
  entries, so an upper bound on valid-domain visits); boundary input bits per
  horizon recorded separately.
* context-restricted ANF: boundary input bits per horizon fall to
  `sum_t ceil(log2 |B_t|)` (0 for fixed0) versus `2h` for generic raw
  circuits; e.g. r20 w4h3 fixed0 rb=0 vs 6; ring_ext0 rb=2 vs 6.
* `runtime_stored` vs `full_description`: all-layer encoder table bits are
  part of the full program description but not active online state; thresholds
  differ as shown above.  Encoders/decoders are charged once as shared tables
  in shared modes and per copy in per-instance modes; compiled encoder/decoder
  alternative bit counts are stored in `components` but do not enter primary
  program bits.
* Interface table bits are charged to contextual quotient modes (Round-4
  convention) and not to full-state on-the-fly / uncontextual free modes; a
  variant adding the shared interface constant to every task mode leaves
  pairwise contextual-vs-full thresholds unchanged (same added constant to
  both `M_program`) but would change absolute totals and contextual-vs-free
  comparisons.  This is documented as an accounting choice.
* Exact component totals across rows are stored in
  `summary.component_totals` (and per-row `components` for held-out rows):
  held-out sums are 6,784 interface bits, 7,114 all-layer encoder table bits,
  1,984 initialization encoder table bits, 2,352 terminal output table bits,
  31,728 quotient-preprocessing cell evaluations and 8,776 environment
  preprocessing cell evaluations; exhaustive sums are 27,136 interface bits,
  9,416 all-layer encoder table bits, 0 init encoder bits (zero init and
  all-ones layer0 classes), 4,792 terminal table bits, 31,532 quotient
  preprocessing cell evaluations and 36,352 environment preprocessing cell
  evaluations.  Compiled encoder alternatives are larger in aggregate for the
  exact serializations: held-out ANF all-layer encoder sum 44,891 bits and
  OBDD 22,708 bits vs shared table 7,114 bits (init 3,902/2,724 vs 1,984), so
  charging shared encoder tables is the cheaper declared convention and is
  used consistently in primary modes.  Compile/offline preprocessing is
  counted separately from online runtime operations everywhere.

## 5. Where minimization / shared compilation wins and where it loses

**Exact conditions (finite benchmark; no asymptotic claim).**

* **Shared vs per-instance tables:** shared flattened tables beat per-instance
  tables for every `n >= 2` iff the shared program bit count is positive
  (272/272 held-out, 1,024/1,024 exhaustive, n*=2, tie at n=1).  At n=1 the
  per-instance task-specific table can tie or, for tiny tasks, beat a generic
  8-bit rule-parameter OTF baseline; per-instance tables never win for n>=2.
* **Minimization vs full-state OTF:** when `p_ctx < w`, shared tables
  eventually win for every such row after an exact finite `n*` determined by
  `(P_shared - 8) / (w - p_ctx)` (with tie when divisible).  When
  `p_ctx == w` (106/272 held-out; 480/1,024 exhaustive), shared minimization
  never wins for any n because there is no per-copy state saving and the
  shared program is larger than the 8-bit rule parameter.  Therefore "large n
  makes minimization win" is **refuted** as a universal claim; the exact
  condition is state saving > 0 (and for compiled representations, program
  overhead below that state saving times n).
* **Contextual vs uncontextual shared programs:** when `p_ctx < p_free`,
  contextual shared tables win for all n (if program difference is nonpositive)
  or from finite n*; when `p_ctx == p_free`, contextual wins only if reduced
  transition/output tables offset the shared interface table; otherwise it
  ties (free env, interface 0) or loses for all n.  Example r20 w4h3 ring:
  equal p=3, interface 52, contextual 186 vs free 134 -> loses all n.
* **Compiled circuits/DDs:** in exact bit serialization, flattened tables
  almost always beat ANF circuits (270/272 held-out; 1,024/1,024 exhaustive)
  and usually beat OBDDs (230/272 held-out; 787/1,024 exhaustive; OBDD ties
  36/237 and wins 6/0).  OBDDs almost always beat ANF (268/272 held-out;
  1,024/1,024 exhaustive).  Exact minimum OBDD order helps 21/128 searched
  rows by 10..61 bits; circuit/DD serialization is syntactic and not a
  minimum-circuit search, so thresholds are representation-relative, not
  optimal-circuit lower bounds.
* **Context-restricted parameterized programs:** restricted boundary coding
  reduces program bits on restricted alphabets (held-out: 96 wins/36 ties, no
  losses with codebook; transition-only all 132 win); on full alphabets it
  pays codebook bits and loses all rows when the codebook is charged.  A
  small exhaustive counterexample set (5 rows) shows context coding can even
  enlarge the exact ANF DAG without codebook, so it is not universally smaller.
* **Shared state encodings:** layer-specific encoding always beats flat
  encoding in total bits in these finite panels (tables/DDs lose all rows;
  flat state register is larger in 270/272 held-out and 1,024/1,024
  exhaustive).  Flat encoding does not win by state bits, but time-homogeneous
  flat ANF circuits are smaller as programs in 18 held-out / 96 exhaustive
  rows and beat layer-specific ANF for small n only (`max_n` 12 or 20);
  flat tables beat full OTF only when flat state bits < w (86 held-out rows,
  n* 11..192), never in the exhaustive panel.
* **Full-state shared table:** program-only win in 87/272 held-out rows
  (table bits <8), tie 22, lose 163; no per-copy state reduction, so it
  cannot replace minimization as a state-cost win.

**Accounting vs genuine tradeoff.** The `M_program + n M_state` thresholds are
a change of accounting relative to Round 4's n=1 total description: sharing
encoder/interface tables once and amortizing the program over copies creates
finite n* thresholds where Round 4's per-instance table accounting had
minimization losing everywhere.  Genuine representation tradeoffs also appear:
flat layer encoding buys smaller time-homogeneous circuit programs at the cost
of more state bits (bounded n windows), and exact minimizer state savings only
pay when nonzero.  No exponential compression is claimed; all ratios are exact
finite bit counts and thresholds.

## 6. Negative results and open risks

1. **No universal minimization win.** 106/272 held-out (480/1,024 exhaustive)
   rows have `p_ctx == w`; shared tables lose for all n.  Shared compilation
   only helps when state saving produces a positive slope advantage and n
   exceeds the exact finite program-overhead threshold.
2. **Contextual restriction is not free.** Shared interface tables are charged
   once, but still cause contextual shared tables to lose all n in 69/272
   held-out p-tie rows and make context-parameterized ANF lose all 140
   full-alphabet held-out rows through codebook bits.  Folding codebook/interface
   into a shared external environment specification would shift these
   absolute and threshold counts; components are reported separately.
3. **Compiled circuit serialization is pessimistic in bits.** ANF netlist bit
   counts include opcode/index/root overhead and lose to flattened tables in
   almost all rows in bits; gate counts are much smaller and reported
   separately.  Thresholds are exact for the declared serialization, not lower
   bounds for arbitrary optimal circuits.  OBDD exact-order search is limited
   to <=5 variables; larger and flat rows use declared candidate orders, so
   their OBDD program bits are upper bounds for the declared order family.
4. **Clock and environment-state conventions.** Free shared clock is used for
   layer-specific modes (Round-4 convention); a per-instance clock would add
   `ceil(log2(h+1))` bits to layer-specific state and raise thresholds.  Ring
   `env_state_bits=m` is included per copy in all modes and cancels in
   pairwise thresholds; streaming tasks that supply boundary pairs externally
   would remove it from absolute totals.
5. **Fill values and flat state ids.** Unreachable state codes, disallowed
   boundary values and unused codes are filled with 0; valid entries are
   exhaustively verified.  Flat state encoding includes terminal layer classes
   in `sum_t K_t`, which makes the flat register wider than a nonterminal-only
   encoding; thresholds for that alternative could differ.
6. **Finite sizes only.** All rows are `w<=4,h<=4,N<=6` (held-out) and
   `w=2,h=3,N=4` (exhaustive); no exponent or scaling law is inferred.  The
   exact threshold formulas are algebraic in the measured bit counts, not fits.
7. **Interface/encoder alternative formats.** Primary shared modes charge
   Round-4 table encoders/decoders; compiled encoder/decoder bit counts are
   recorded separately and can be smaller or larger; no claim is made that
   table encoders are best for arbitrary implementations.
8. **No coupled ring simulation of block dynamics inside modes beyond
   verification.** Coupled ring trajectories are verified against quotient
   cells globally (13,120 checks); mode cost accounting prices the declared
   robust layer alphabet and interface map, not joint ring simulation in every
   representation.

## 7. Reproduce and verify

```bash
python3 -m experiments.round5_shared_program.run_benchmark
python3 -m pytest -q tests/test_round5_shared_program.py
sha256sum experiments/round5_shared_program/results.json
```

The test suite re-checks exact truth-table/ANF/OBDD construction, the integer
threshold solver including boundary n, the committed manifest hashes and
verification totals, represented examples and thresholds, condition/negative
counts, exact-min-order OBDD behavior, runtime unit separation, and claims
table format.
