# Lane 10 — Round 7: goal protocol and operational compressed spacetime query benchmark

Status labels: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  Every number in this lane is exact integer/boolean
arithmetic; no floating point, sampling, wall-clock timing or exponent fit is
used as a certificate.  All finite checks have explicit caps below.

## 0. Reproduction

```bash
python3 -m experiments.round7_goal_bench.evaluate_queue
python3 -m experiments.round7_goal_bench.run_all
python3 -m pytest -q tests/test_round7_goal_bench.py
```

Artifacts:

- `mission_queue.json` — machine-readable prioritized goal queue (G1, G2, G3)
  with dependencies, structured acceptance criteria, baselines and
  stop/redirect rules.
- `experiments/round7_goal_bench/evaluate_queue.py` — deterministic evaluator
  for schema/status/dependencies/priorities/stop rules/files/claim rows/JSON
  fields; CLI exits 0 iff the queue passes.
- `experiments/round7_goal_bench/slp.py` — hash-consed 1D binary-concatenation
  SLP, exact point queries, grammar serialization and all-ones range queries.
- `experiments/round7_goal_bench/ca.py` — exact closed-ring radius-one CA
  rules, expanded baselines, additive Frobenius-support predictor, trivial
  closed forms and SLP causal-cone predictor.
- `experiments/round7_goal_bench/grammars.py` — deterministic grammar families.
- `experiments/round7_goal_bench/benchmark.py` — verification batteries,
  large-N closed-form checks, scaling tables, finite boundaries and
  poly-regime classification.
- `experiments/round7_goal_bench/run_all.py` — writes `data/results.json` and
  `manifest.json` and runs queue self-tests/evaluator.
- `experiments/round7_goal_bench/claims.tsv` — six exact lane claims.
- `tests/test_round7_goal_bench.py` — tests for definitions, formulas,
  verification, benchmark values, queue evaluator and manifest reproduction.

The full `run_all` currently takes about 5 s; the committed tests run the
smaller/critical checks and verify the committed manifest hash.  No external
dependencies are used.

---

## 1. Goal-definition protocol (`mission_queue.json`)

`mission_queue.json` uses schema `round7-mission-queue-v1` and contains:

- `priorities`: `["G1", "G2", "G3"]`;
- **G1** priority 1 — Clock-free interaction-based contextual realization
  (objective, model assumptions, exact success certificate, Round-6
  baselines, goal acceptance criteria, three stop/redirect rules, three
  tasks for the G1 lanes);
- **G2** priority 2 — Compressed nonlinear spacetime prediction (objective,
  model assumptions, exact success certificate, exact baselines, five tasks
  for lanes 4/5/6/7/10, three stop/redirect rules);
- **G3** priority 3 — Next frontier: clock-free partial-observation/feedback
  complexity and structural classification of nonlinear compressed
  prediction; goal `dependencies: ["G1", "G2"]`, plus task-level dependencies
  so the next wave has an explicit launch order and stop/redirect rules.

Every goal states objective, explicit model/assumptions, exact certificate,
baselines, structured `acceptance_criteria`, `stop_rules` with both
`condition` and explicit `redirect`, `next_experiment` and
`last_progress_round`.  The top-level protocol fixes the canonical status
labels, workflow statuses, the two-round stall rule
(`stop_after_rounds_without_progress: 2`) and the evaluator command.

The lane-10 benchmark is recorded as the completed task `G2-T5`, so the queue
itself carries concrete passing evidence: queue checks `Q-1..Q-9` plus
`G2-T5-A1..A13` reference files, claim rows and JSON fields that are present
in this commit.  Planned evidence for G1/G2/G3 open tasks is reported as
`pending`, not as a failure, until the corresponding task is marked `done`.

### 1.1 Deterministic evaluator

`evaluate_queue.py` performs no subprocesses, no timing and no randomness.
It checks:

1. top-level schema/protocol fields, canonical status labels and goal/task
   workflow statuses;
2. required fields and non-empty strings/lists for goals, tasks, stop rules
   and criteria; unique goal/task/criterion ids;
3. dependency existence, self-dependency rejection and cycle detection over
   the combined goal+task graph;
4. goal priorities are unique, match `priorities`, and every dependency has
   strictly higher priority (smaller priority number);
5. active goals stalled by at least `stop_after_rounds_without_progress`
   rounds must carry an `obstruction_record` (or be non-active);
6. acceptance criteria of four kinds:
   - `file_exists` — declared relative path is a regular file;
   - `text_contains` — literal needle present in a file;
   - `claim_status` — TSV ledger row exists, has non-empty claim/status/
     evidence, and status is in the criterion's allowed statuses;
   - `json_value_equals` — JSON-typed equality at a dot-separated path.

Criteria are enforced when their task/goal is `done`, inside `queue_checks`,
or marked `enforce_now`; otherwise a false evaluation is reported `pending`
with its detail so in-flight lanes do not invalidate the queue.

The evaluator report has `ok`, `errors`, `warnings`, summary counts and a
per-criterion record.  The committed queue evaluates `ok: true` with 3 goals,
11 tasks and 53 criteria (23 passed / 0 failed / 30 pending at commit time),
and 15 mutation self-tests (missing field, invalid status/label, unknown
dependency, cycle, priority/dependency violation, duplicate id, missing stop
redirect, stalled active goal, missing done-task evidence, claim-status
mismatch, invalid criterion kind, missing claim id, failed queue check, plus
baseline) all behave as expected.

---

## 2. Declared benchmark model and cost units

Query: rule `R`, closed ring width `N`, horizon `T` (non-negative integer),
target cell `i`, initial row `w0` given by a hash-consed 1D
binary-concatenation SLP of reachable node count `g` and length `N`.

Calibration rule convention: `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1` with
`l = x[i-1]`, `c = x[i]`, `h = x[i+1]` indexed modulo `N`.

SLP declaration (`slp.py`):

- terminal node = 2-bit opcode + 1 value bit = 3 bits;
- cat node = 2-bit opcode + two child references of `r = max(1,ceil_log2(g))`
  bits;
- header = `ceil_log2(N+1)` length bits + `r` root-reference bits;
- point query cost = every visited node including the terminal leaf;
- expansion operation count = `2*N - 1` unfolded tree node occurrences
  (independent of DAG sharing);
- rule-128 metadata storage = `g * (ceil_log2(N+1) + 1)` bits for per-node
  length and all-one flags plus a query stack counted explicitly.

Exact operation units (all counted as 1): local CA rule evaluation, SLP node
inspection/expansion occurrence, supported residue computation, support XOR
insertion, Rule-128 metadata node visit and range-traversal node visit.
Exact memory bits count grammar serialization plus main buffers/sets:
row buffers, layer buffers, support residue entries (encoded in
`max(1,ceil_log2(N))` bits each) and Rule-128 metadata/stack.  Local scalar
registers (loop indices, current node/position, single output bit) are
excluded by declaration.  The cost model is uniform abstract operations, not
wall-clock time.

Rules covered (13): additive `0,60,90,102,150,170,204,240`; selected
nonlinear `30,110,128`; affine complement `51`; constant one `255`.

Algorithms compared:

1. **expanded full** — expand row, run `T` full-row updates:
   `time_ops = (2N-1) + T*N + 1`, memory
   `max(grammar_bits + N, 2N if T>0 else N)`.
2. **expanded causal cone** — expand row then compute the target cone layer
   by layer: `time_ops = (2N-1) + B + E + 1`, memory
   `max(grammar_bits + N, N + B, peak_layer_terms)`, with
   `B = min(N,2T+1)`, `E = m^2 + (T-m)N`, `m = min(T, floor(N/2))`.
3. **compressed SLP causal cone** — same layers, but time-0 base cells come
   from SLP point queries: `time_ops = base_visits + E + 1`, memory
   `grammar_bits + peak_layer_terms`.
4. **compressed additive** — compute support of
   `Q_T(S) = p(S)^T mod (S^N - 1)` over GF(2) by Frobenius factors
   `p(S)^(2^j) = sum_{d in D} S^(d*2^j)` with residue cancellations, XOR
   convolve selected bits of `T`, then evaluate
   `w_T[i] = XOR_{d in supp(Q_T)} w0[(i-d) mod N]` via exact SLP point
   queries.  `time_ops = factor_ops + conv_ops + slp_visits + 1`, memory
   `grammar_bits + peak_terms * max(1,ceil_log2(N))`.
5. **compressed trivial closed forms** — rule 0/255 constant for `T>=1`
   (point query for `T=0`), rule 51 `w0[i] XOR (T mod 2)`, rules
   170/204/240 one shifted point query, rule 128 cyclic AND window via
   bottom-up all-one metadata and range traversal in `O(g)` node visits
   (`T=0` falls back to a point query).

Grammar families used in verification/scaling: `all_zero`, `all_one`,
`periodic_01`, `single_seed`, `thue_morse`, `fibonacci`, and deterministic
`lcg_uncompressed` (balanced concatenation of LCG bits, `g = Theta(N)`) as a
negative compression control.

---

## 3. Exact verification results (caps explicit)

Committed `data/results.json` (reproduced by `run_all` and verified by its
SHA-256 manifest):

| battery | grid | checks | bit comparisons | failures |
|---|---|---:|---:|---:|
| small exhaustive | N=1..10, T=0..6, all 7 rule classes, all grammars for each N, all cells | 356,394 | 86,422 | 0 |
| medium targeted | N=32 T in {0,1,2,3,5,8,12} with periodic_01/single_seed/thue_morse_k5/lcg; N=64 T in {0,1,2,4} with periodic_01/thue_morse_k6; all cells | 243,324 | 58,196 | 0 |
| total verification | above | 599,718 | 144,618 | 0 |
| large closed-form | N=2^30, analytic Thue-Morse/periodic/all-one/all-zero rows; T in {0,1,2,3,7,2^29,N-1,N+5}; no expansion | 5,014 | — | 0 |

Per-algorithm bit comparison counts: small 15,904 additive + 25,844
compressed cone + 13,916 trivial + 25,844 expanded cone + 4,914 expanded
full; medium 11,264 additive + 18,304 compressed cone + 9,856 trivial +
18,304 expanded cone + 468 expanded full.  Every cell comparison checks the
predicted bit against the brute-force evolved row at that cell; every
formula check verifies the exact counters (`E`, `B`, time/memory formulas,
support bound, window length, peak-layer identity).  Failures: 0.

Large-N closed-form battery uses `N = 2^30` where expanded full simulation at
`T = 2^29` has lower bound `2N-1 + T*N + 1 = 576,460,754,450,907,136`
declared operations and `N` bits of row memory.  It checks SLP point queries
against Thue-Morse popcount parity and periodic mod-2 formulas (44 point
checks plus visit bounds), 1,120 trivial/affine/Rule-128 closed-form
comparisons over 4 grammars × 7 rules × 8 horizons × 5 targets, and 336
additive sparse-support comparisons over 2 grammars × 7 rules × 6 horizons ×
4 targets, plus 3,514 counter checks.  Exact support identities verified at
`T = 2^29`: rule 60/102 support `{0, 2^29}`, rule 90 support `{}` (ring
cancellation `S^(2^29) + S^(-2^29) = 0 mod (S^(2^30)-1)`), rule 150 support
`{0}`, rule 170/240 support `{2^29}`, rule 204 support `{0}`.  These checks
use analytic identities for the test rows, not expansion.

---

## 4. Where `poly(g, logN, logT)` holds and where it fails

### 4.1 Observed and proved polynomial

- **Rules 0, 255, 51, 170, 204, 240** (`proved`): 0 or exactly 1 SLP point
  query, at most `g` node visits; Rule 51 is `w0[i] XOR (T mod 2)`; shifts
  are `w0[(i±T) mod N]`.  Time `O(1)` or `O(g)`, memory `grammar_bits`.
- **Rule 128** (`proved`): the AND-cone identity
  `w_T[i] = AND_{o=-T..T} w0[(i+o) mod N]` holds by induction on `T`; when
  `2T+1 >= N` it is the whole-row `all_one` flag.  The implementation builds
  `(length, all_one)` metadata in `g` node visits and answers a cyclic
  substring all-ones query in `O(g)` node visits using the precomputed flags,
  so time `O(g)` for `T>=1` (one point query for `T=0`) and memory
  `grammar_bits + g*(ceil_log2(N+1)+1) + stack`.  This is the only nonlinear
  Rule in the benchmark with a proved poly(g,logN,logT) predictor.
- **Additive 60/90/102/150 on sparse-popcount horizons** (`proved`):
  `support_size <= min(N, |D|^popcount(T))` and
  `time_ops = factor_ops + conv_ops + slp_visits + 1 <= O(|D|^popcount(T) * g)`.
  For `popcount(T) = O(log log T)` (for example `T = 2^k`, where
  `support_size <= |D| <= 3`) time is poly(g, log T) and memory is
  poly(grammar_bits).  Exact rows: at `N = 3*2^k`, `T = 2^k`, support sizes
  are 2 for rules 60/90/102 and 3 for rule 150 in every verified `k`.

### 4.2 Failures of the declared algorithms

- **Additive dense-popcount horizons** (`proved` for 60/90/102): take
  `N = 3*2^k`, `T = 2^k - 1`, periodic_01/single_seed grammars with
  `g = O(k)`.  Then `2T < N`, so no ring wrap occurs, submasks of `T` are all
  `a in [0,T]`, and rules 60/90/102 have exact support size `T+1 = 2^k`
  (verified `k=1..10`: 2,4,8,16,32,64,128,256,512,1024).  Every supported
  residue requires at least one SLP node visit, hence
  `time_ops >= 2^k = T+1`, exponential in `log T = k`; additive memory is
  `Theta(N*k)` (`peak_terms * ceil_log2(N)`; at `k=10`, `N=3072`, periodic
  memory is 18,598 vs expanded full 6,144 for rules 60/90/102).  Rule 150
  dense support values for `k=1..10` are
  `3,5,11,21,43,85,171,341,683,1365` with proved upper bound `3^k`; the exact
  sequence is certified finitely and its asymptotic recurrence is not claimed
  as a theorem here.
- **Nonlinear Rules 30/110 under the generic causal cone** (`proved` failure
  of the algorithm): exact `E(N,T) = m^2 + (T-m)N`, `m = min(T, floor(N/2))`,
  `B = min(N, 2T+1)`.  For `N >= 2T+1`, `E = T^2` and `B = 2T+1`; along
  `T = 2^k` the rule-evaluation count grows like `2^(2k)`, not poly(g,logN,logT).
  For `T >= N/2`, `E` approaches `N*T`, also not polylog in `T`.  This is an
  upper bound/failure of the declared cone algorithm, **not** an impossibility
  theorem for nonlinear compressed prediction; no heuristic failure or
  randomness score is used as hardness evidence.
- **No universal compressed advantage**: compressed additive can lose to
  expanded full on time/memory at small sizes (see §5); compressed cone can
  lose to expanded cone on time even when it beats expanded full; grammar
  shape/compression matters (e.g., `lcg_uncompressed` has `g = Theta(N)`).

---

## 5. Exact finite boundaries (scaling grids)

Additive scaling: `N = 3*2^k`, `k=1..10`, grammars periodic_01 (2^k even? N
even), single_seed at `N//3`, and lcg_uncompressed for `k<=5`; horizons
`T_dense = 2^k - 1` and `T_sparse = 2^k`; rules 60/90/102/150; 200 exact
rows.  Nonlinear scaling: `N = 2^k`, `k=4..8` (plus lcg at k=6), grammars
thue_morse/periodic_01/single_seed, horizons `1,8,N//2,N` (deduped), rules
30/110 (cone) and 128/51/255 (closed form); 305 exact rows.

Exact boundaries from `results.json`:

- **Dense vs sparse support first separates at `k=2`, `N=12`,
  `T_dense=3`, `T_sparse=4`**: support 4 vs 2 for 60/90/102; 5 vs 3 for 150.
  At `k=1` (`T=1` vs `T=2`) both equal 2/3.
- **Additive sparse memory first strictly beats expanded full at `k=4`,
  `N=48`, `T=16`** for periodic_01, single_seed and lcg in all four rules
  (e.g., periodic: 93/105 vs 111 bits; single_seed: 176/188 vs 194).
- **Additive dense memory never beats expanded full for `k<=10`** (0 dense
  wins; at `k=10`, periodic memory 18,598/24,778 vs 6,144).
- **Additive time strictly loses once and ties once**: at `k=1,N=6,T=1`
  rule 150 periodic_01 additive time 19 vs expanded full 18; lcg at the same
  row ties 18 vs 18.  All other additive rows strictly win time.
- **Nonlinear compressed cone vs expanded cone**: 72 strict time losses, 0
  ties.  First loss for periodic_01/thue_morse/single_seed at `k=4, N=16,
  T=8, rule 30` (145/145/157 vs 112); first for lcg_uncompressed at `k=6,
  N=64, T=32` (1,473 vs 1,216).
- **Nonlinear compressed cone vs expanded full**: 0 strict time losses (it
  beats full simulation in every row), but 64 strict memory losses and 6
  ties; first memory loss at `k=4, N=16, T=8` (periodic 77 vs 62; thue/single
  116 vs 101); lcg first at `k=6, N=64, T=32` (493 vs 430).
- **Trivial closed forms**: 0 strict time losses, 0 ties; 44 strict memory
  losses and 2 ties (Rule 128 metadata overhead at small `N`).  First strict
  memory wins: rules 51/255 at `k=4, N=16`; Rule 128 first at `k=7, N=128`
  for periodic_01 (209 vs 256; tie at `k=6` 128 vs 128), and `k=8, N=256`
  for thue_morse (416 vs 512) and single_seed (504 vs 512); lcg Rule 128 has
  no strict memory win up to `k=6`.

These thresholds are exact for the declared grammar encodings, operation
units and caps; they are not exponent fits and do not extrapolate beyond the
caps (asymptotic statements above rest on exact formulas/bounds, not the
finite table).

---

## 6. Strongest objections, negative results and scope

- **Objection (additive):** the dense-family lower bound is for the declared
  support-enumeration algorithm, not all algorithms; on small rings support
  saturates at `<= N` so cost is polynomial in `N`, and an uncompressed
  left-fold grammar has `g=Theta(N)`, making `O(N*g)` polynomial in `g` even
  though no compression is happening.  We report these as model/algorithm
  indexed.
- **Objection (nonlinear):** the cone failure proves only that the generic
  causal-cone approach is not polylog; a special nonlinear algebraic shortcut
  (analogous to Rule 90 or the Rule-128 AND-cone) is not ruled out.  We do not
  claim hardness without an explicit reduction and named conjecture.
- **Objection (queue evaluator):** it checks declared evidence structure
  (file existence, TSV row/status, JSON fields), not semantic truth of
  claims; planned paths for G1/G2/G3 open tasks are deliberately pending and
  mutation self-tests use the real repo root.  The schema is a local
  convention.
- **Negative/scope results retained:** Rule-150 dense support grows as the
  exact finite sequence `3,5,...,1365` with only an exponential upper bound
  proved here; small-size reversals (additive memory/time, cone memory, Rule
  128 metadata) are reported explicitly; expanded full/expanded cone,
  grammar shape, and serialization accounting all affect thresholds; the
  goal queue does not assert universal lower bounds or a vague complexity
  scalar.

---

## 7. Verification totals summary

- Queue: `ok=true`, 3 goals, 11 tasks, 53 criteria (23 passed, 0 failed, 30
  pending at commit), 15/15 evaluator mutation self-tests pass.
- Verification: 599,718 exact checks, 0 failures (small 356,394; medium
  243,324).
- Large closed form: 5,014 exact checks at `N=2^30`, 0 failures.
- Scaling: 200 additive rows + 305 nonlinear rows; exact boundary counts in
  §5; pytest suite verifies all quoted values and manifest SHA-256.
