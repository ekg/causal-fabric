# Round 5 lane 8 — adversarial replication notes

Status labels follow the repository protocol: **proved**, **independently
reproduced**, **numerically supported**, **conjectural**, **refuted**.
All checks use exact integer/rational or GF(2) arithmetic; no floating point
is used as a certificate.  This lane imports no other Round-5 lane module;
sibling lanes were read only from their uncommitted worktree files and their
SHA-256 hashes are recorded in `external_spot_checks.json`.

## Reproduction

```bash
python3 -m experiments.round5_adversarial.run_all
python3 -m pytest -q tests/test_round5_adversarial.py
```

`run_all` writes `results.json` (about 0.13 s) and fails if any certificate
assertion fails.  `lane2_audit.json` is an optional raw-JSON audit of the
lane-2 `results.json`; regenerate it with

```bash
python3 -m experiments.round5_adversarial.run_all \
  --lane2-results <path-to-lane2>/experiments/round5_shared_program/results.json
```

No unbounded enumeration is used.  The largest finite scans are 2,401
threshold-grid integers, 768 two-state Mealy machines (2,304 subset and 3,072
abstraction checks), 1,152 CA DAG equality evaluations, 960 open-block series
compositions, and 1,760 single-cell cone queries.

## 1. Amortized thresholds and accounting

### 1.1 Threshold arithmetic is exact and reproduced

Fresh derivation for `M_A(n) = p_A + n s_A` vs `M_B(n) = p_B + n s_B`:
A is strictly cheaper iff `n(s_B - s_A) > p_A - p_B`; ties are separate.
Against brute force over all `(p_A,s_A,p_B,s_B)` in `[0,5]^4` (**2,401 checks,
0 mismatches**) and in separate runs over lane-1's
`round5_amortized_theory.model.threshold_summary` and lane-2's
`round5_shared_program.core.threshold_crossing` on `[0,6]^4` (**2,401 checks
each, 0 mismatches**), the threshold fields and strict-vs-tie boundaries are
exact.  No off-by-one arithmetic defect was found in either sibling helper.

### 1.2 Accounting attacks on independent CA examples

Fresh open-CA examples (all initial block states; exact quotient via
`core.exact_quotient_profile`; full-state on-the-fly has 8-bit shared rule id
and `w=2` state bits; task table program charges transition + terminal +
all-layer encoder + trace/interface tables):

| rule, context | profile / bits | baseline n* | explicit rule truth table (+8) | encoder per copy | runtime op weight 1 |
|---|---|---:|---:|---:|---:|
| Rule 90, `w=2,h=1`, zero boundary, final parity | `[2,2]` / 1 | **5** | **1** | **never** | **3** |
| Rule 6, same | `[2,2]` / 1 | **5** | **1** | **never** | **3** |
| Rule 30, same | `[2,2]` / 1 | **5** | **1** | **never** | **3** |
| Rule 90, all boundaries, final full | `[4,4]` / 2 | **never** | **never** | **never** | **49** |
| Rule 150, zero boundary, final parity | `[1,1]` / 0 | **1** | **1** | **1** | **1** |

Every reported `n*` was checked against brute-force `n = 1..500`.
The same context is therefore "task wins from n=5", "wins at every n", or
"never wins" depending only on whether the rule truth table, encoder sharing,
or runtime work is charged.  The Rule-90 `final=full` row has no state-bit
saving (`[4,4]` vs `w=2`), so storage-only never favors the task machine; with
one bit-equivalent per operation, the table (1 lookup/step) beats full on-the-
fly (`w=2` cell evaluations/step) from `n=49`.  That is an accounting change,
not an algorithmic improvement.

### 1.3 Audit of lane-2 held-out raw rows (272 rows)

Using only lane-2's raw `modes` fields (no lane-2 module imported) and the
fresh threshold function:

* Baseline storage-only `task_machine_shared_tables` vs
  `full_state_on_the_fly`: **166 rows A eventually wins, 106 never wins**
  (the 106 are exactly rows with no persistent-bit saving over `w`).
  Among the 150 finite `n* > 1`, min 2, median 26, max 209; only 51 are ≤5,
  84 are >20, 21 are >100.  The exhaustive-panel summary is dominated by
  `n*=2` (256/544), so quoting "threshold 2" cherry-picks the small-width
  subset; held-out thresholds are mostly larger.
* Weighting the declared per-horizon runtime operations at 1 bit-equivalent
  each (`h*(cell evals + lookups) + gate evals or BDD visits + boundary
  input bits`):
  - `task_machine_anf_circuit` vs full OTF: **80 of 166** storage wins become
    losses; 86 further thresholds move; 0 losses become wins.
  - `task_machine_obdd` vs full OTF: **59 of 166** storage wins become
    losses; 93 further thresholds move.
  - `task_machine_per_instance_tables` vs full OTF: 51 previously losing rows
    become wins (tables have fewer ops than cell evaluation).
  - `task_machine_shared_tables` vs full OTF: 0 losses, all 106 previously
    losing equal-state rows become wins from some `n`, 150 thresholds change.
  - `task_machine_shared_tables` vs `uncontextual_shared_tables`: 5 rows
    flip to contextual wins and 17 thresholds change.
  Lane-2's `thresholds_runtime` swaps the encoder table convention but excludes
  these per-step/per-horizon operation counts entirely; the labels
  "runtime" must not be read as total runtime cost.
* Charging an explicit 8-bit rule truth table in addition to the 8-bit rule
  id on `full_state_on_the_fly`: 150/166 shared-table, 166/166 ANF, and
  157/166 OBDD thresholds change (mostly downward; e.g. 2→1), never flipping
  a storage win to a loss.  The 8-bit rule parameter is legitimate only under
  a free primitive rule-lookup convention; otherwise the program-cost
  baseline is undercharged.
* Structural critique, not refutation: `M_program + n M_state` amortizes one
  compiled region over `n` **identical copies**.  If `n` counts distinct
  rules/contexts, each distinct program is charged again (n*=1) and the
  crossover disappears.  Lane-2 states the identical-copy convention, so its
  arithmetic is valid inside that scope.

**Verdict:** no universal amortized threshold claim is convention-free.
State-bit savings are real for the declared quotient vs full state; the
crossover is a pure identity, while whether it occurs at n=1, 5, 50, or never
is controlled by rule/encoder/runtime accounting and copy identity.  No
"change of accounting or genuine tradeoff" answer is possible without fixing
those conventions; the only representation-independent wins are the explicit
state saving and the explicit operation counts.

## 2. Temporally correlated environments

### 2.1 Same per-time alphabets, different trace languages: finite-state witness

Independently reproduced from lane-3's fixture descriptions with fresh
response checkers (`boundary_audit.fixture_audit(h=3)`); lane-3 later committed
claims L3R5-005/008 over the same fixture/core hashes recorded in
`external_spot_checks.json`, and the reproduced bit costs agree.

* Both languages have per-time alphabets `{0,1}` at every step:
  `L_full = {0,1}^3` (8 words) and `L_const = {000,111}` (2 words).
* `R_feedback_observer` (`delta(s,a)=a`, `lam(s,a)=a OR s`, initial `{0}`):
  - on `L_full` the output at step 1 depends on the previous input (streams
    `10` and `00` both have current input 0 but outputs 1 and 0), so no
    1-state-per-layer or 1-state stationary replacement exists; the 2-state
    region itself is valid ⇒ **1 persistent bit**.
  - on `L_const` outputs are `0^h` and `1^h` (nonconstant), and the stationary
    1-state map `g(a)=a` (equivalently layerwise `g_t(a)=a`) is valid ⇒
    **0 persistent bits**.  This avoids the trivial "constant output" attack.
* `R_memory_coupling` (`delta(s,a)=a`, output 1 only on `(1,0)`, initial `{0}`)
  also has 1 bit on `L_full` and 0 bits on `L_const`, but is the weaker
  witness: its output on both constant streams is identically 0, so the
  collapse is just a constant restricted output.

### 2.2 Output-dependent coupled environment and scope caveat

`B_feedback_self_read`: `q∈{0,1}`, `a=ω(q)=q`; region output `b` feeds back
`q'=b`; external observation `ν=b`.  Fresh exact rollout over **all
environment initial states `{0,1}`** with region initial `{0}`:

* coupled boundary streams are exactly `{000,111}` (2 streams), observations
  are `{000,111}`, and the memoryless replacement `output=a` is valid in the
  closed loop ⇒ 0 bits versus 1 bit under the per-time alphabet abstraction
  (all 8 words).
* **Scope caveat found:** if the region initial state set is also `{0,1}`,
  the coupled streams become `{000, 011, 111}` and observations include
  `(0,1,1) -> (1,1,1)`.  The memoryless `output=a` replacement then fails.
  Thus the 0-bit claim relies on the declared region initial state `{0}`; all
  exterior/environment initial states were checked, but not all region initial
  states.

`R_swapped_output` confirms the distributional separation: for every word in
`{0,1}^3` (8/8) the two initial states give complementary output words, while
under uniform i.i.d. inputs both induce the same uniform distribution over
all 8 output words (each count 1).

### 2.3 Monotonicity and alphabet-abstraction upper bound

Restricting a trace language removes constraints on the arbitrary replacement,
so `L1 ⊆ L2 ⇒ min_cost(L1) ≤ min_cost(L2)`, and the Cartesian per-time
alphabet language is a superset of every `L`, so it gives an upper bound.
Finite check over all 768 two-state machines (16 transition × 16 output tables
× 3 initial sets), 3 strict language-subset pairs and 4 languages at `h=2`:
**2,304 monotonicity checks, 0 violations; 3,072 abstraction checks,
0 violations.**  This is a finite sanity check of a definitional theorem, not
new evidence.

### 2.4 Bounded CA language example

Ring `N=4`, block `w=2,pos=0,h=2`, block rule 6, all 16 initial global
configurations (all 4 exterior initial states × 4 block states) enumerated for
exterior rules 1 and 3.  Both rules have per-time boundary alphabets
`{0,1,2,3}` at `t=0` and `t=1`, and both equations are checked on every
exterior state, but the trace languages differ: 7 streams for exterior rule 1
vs 6 for rule 3.  This verifies the premise for a CA embedding; no coupled
quotient/memory-cost claim for lane 4 is audited because lane 4 had no
results/claims/checker at the audit snapshot (`processes.py`/`analysis.py`
only).

## 3. Hierarchy / grammar compression

### 3.1 Fresh exact equality (no sampling)

Fresh SLP/DAG for an elementary-CA ring layer (`Layer`, `Series`, `Repeat`);
`slp` uses binary doubling and combines set bits of `t`.  Exact all-input
comparison with direct `t`-step simulation on **held-out rules
30, 45, 110, 90, 150, 20, 102, 184, 235**:

* `w=2,3`, `t=1,2,3,4`, both `repeat` and `slp`, all inputs: **1,152 checks,
  0 mismatches**; gate evaluations equal `t*w` and layer steps equal `t`.
* Series composition of two `h=1` open blocks (including pre-update endpoint
  trace ports) vs direct `h=2` open simulation, all rows and all boundary
  streams for `w=2,3`, rules 30/45/110/90/150: **960 checks, 0 mismatches**.
* Single-cell cone queries, `w=3,4`, `t=1..4`, all rows/rules: **1,760 checks,
  0 mismatches**, and memoised cone work equals
  `sum_{r<t} min(w,2r+1)` exactly.

### 3.2 Compression accounting attack

Declared DAG program bits (8-bit rule id, 3-bit opcodes, child references,
width field, repeat count; `explicit_wiring_program_bits` additionally charges
3 neighbor indices per cell at `ceil(log2 w)` bits each); `t=16`, rule 30:

| w | implicit SLP bits | explicit-wiring bits | unrolled circuit bits | flat table bits `w*2^w` | flat/SLP |
|---:|---:|---:|---:|---:|---:|
| 3 | 52 | 70 | 152 | 24 | **0.46** |
| 4 | 53 | 77 | 168 | 64 | 1.21 |
| 6 | 53 | 107 | 168 | 384 | 7.25 |
| 8 | 54 | 126 | 184 | 2,048 | 37.9 |
| 12 | 54 | 198 | 184 | 49,152 | 910 |

* At `w=3` (and up to `w=4` with explicit wiring) the DAG program is
  **larger** than the explicit flat truth table; compression against flat
  tables starts only above a width threshold (w≥4 implicit, w≥6 explicit).
* Against an unrolled circuit (or a loop over the layer), the DAG saves only
  a bounded factor ~3.0–3.4× at these sizes; this is polynomial/logarithmic
  sharing in `t`, not an exponential separation in `t`.  The exponential-in-
  width ratio against the flat table assumes homogeneous uniform wiring
  (implicit in width); charging explicit per-cell wiring shrinks it (e.g.
  910→248 at w=12) and raises the onset width.
* Query cost is not free: a full-row query evaluates `t*w=96` rule gates at
  `w=6,t=16` (vs 1 flat lookup); a single-cell query evaluates 87 cone gates;
  rebuilding/patching a rule atom changes the whole program and can change up
  to all table entries.

### 3.3 Spot audit of sibling lane outputs

* **Lane 5 (`hierarchy_theory`)**: ran its own `ca_examples` (rule 30,
  `w=3,4`, `t=1,2,4`) and `parity_circuit_examples(n_max=8)`:
  cone brute-force 992 checks/0 failures; but its CA layer program bits are
  **92 vs flat 31 at w=3** and **124 vs flat 73 at w=4**; at `w=5,t=2` its
  repeat program is **173 bits vs 169 flat**, so its own table confirms the
  small-width negative regime.  Its time-row correctness is only `correct:true`
  on **one representative input per (w,t)**; our 3.1 all-input checks cover
  the held-out rules.  For parity circuits, its program bits exceed the flat
  table through `n=7` and first win at `n=8` (e.g. `n=2`: 66 vs 10), while
  CSE query work is O(n); "exponential compression" is therefore a large-n
  asymptotic-vs-table statement, not a small-n or vs-circuit statement.
* **Lane 6 (`hierarchy_bench`)**: independently called its
  `build_ring_program`/`eval_feedback_program` and
  `build_open_program`/`eval_open_program` as a black box on held-out rules
  30/45/110/90/150/20/102/184/235: **648 ring checks (w=3,4 h=1..3) and 1,200
  open checks (w=2,3 h=1,2), 0 errors**.  This verifies exact expansion on
  these shapes, not its full benchmark/results (which were not present at the
  snapshot).
* **Lane 3 (`boundary_theory`)**: its fixture/core hashes at the audit
  snapshot match the committed lane-3 files.  Its claims L3R5-001/002
  (monotonicity and alphabet upper bound), L3R5-005/008 (constant-stream and
  coupled-feedback fixtures), and L3R5-011 (distributional separation) are all
  consistent with our independent `boundary_audit` checks.  L3R5-012 itself
  states that environment states, encoder/interface/program bits and runtime
  are not charged, so lane-3 costs do not conflict with the amortized
  accounting section; the two lanes price different objects.
* **Lane 1/2**: modules/results read and spot-audited as above.
* **Lane 4/7**: no results/claims (lane 4) or no Lean build (lane 7) at the
  snapshot; not audited.  Lane 10 (operational economics) was not audited.

## 4. Negative results and collapses

1. No threshold arithmetic bug in lane 1 or lane 2; the amortized identity is
   trivial once conventions are fixed.
2. The strongest temporal-correlation finite witness in lane 3 is the
   `R_feedback_observer` constant-stream case (0 vs 1 bit, nonconstant output);
   the `R_memory_coupling` fixture is weaker because the restricted output is
   constant 0.
3. The coupled `B_feedback_self_read` 0-bit conclusion collapses to 1 bit if
   the region initial set includes state 1; reported as a scope caveat.
4. No non-CA/hierarchy exact-equality mismatch found in the tested small
   domains; all fresh SLP/series/cone checks are exact.
5. Exponential compression claims survive only as flat-table asymptotics for
   homogeneous implicit wiring at large enough width/n; they collapse at
   small widths (`w≤4`) and are only a small factor versus unrolled circuits.

## 5. Open risks

* Sibling lane artifacts were uncommitted/incomplete at the snapshot; lane-2
  results are 12.8 MB (SHA recorded) and only its held-out `modes` were
  deeply audited; its exhaustive compact rows were used only through summary
  counts.  Lane-3 committed during the audit and its claims are consistent
  with our fixture checks; lane 4/7/9/10 claims could change after they
  finish.
* The lane-2 runtime-op weighting uses a declared weight of 1 bit-equivalent
  per declared operation; different weights scale the flip counts smoothly
  (the direction is fixed by the operation counts, but exact `n*` is not
  universal).
* The CA language example verifies language/alphabet separation across all
  exterior states but not a coupled quotient cost; that part of lane 4 remains
  unaudited.
* Finite exact checks cover stated small sizes only; no asymptotic theorem is
  claimed here.
