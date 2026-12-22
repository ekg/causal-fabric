# Lane 3 — CA partial-observation / don't-care witness (Round 4)

**Status labels:** proved, independently reproduced, numerically supported,
conjectural, refuted.  Everything in this lane is exact integer table
arithmetic; no floating point, tolerance, SVD, or asymptotic fit is used.
Claims are in `claims.tsv`.

## 0. Files and reproduction

From the repository root:

```bash
python3 -m experiments.context4_ca_partial.run_all
python3 -m pytest -q tests/test_context4_ca_partial.py
```

- `experiments/context4_ca_partial/replacement.py` — exact partial-observation
  model, prescribed h<=2 arbitrary replacement solver, coupled ring rollout
  verifier, independent quotient cross-check, accounting, and the two witness
  fixtures.
- `experiments/context4_ca_partial/run_all.py` — deterministic data generator.
- `experiments/context4_ca_partial/data/results.json` — witness tables,
  trajectories, rollouts, scans, accounting, coverage limits.
- `experiments/context4_ca_partial/data/manifest.json` — SHA-256 of results
  and package sources, parameters.
- `tests/test_context4_ca_partial.py` — 6 deterministic test functions.
- `experiments/context4_ca_partial/notes.md`, `claims.tsv` — this ledger.

Current status: `6 passed` (about 0.8 s); `run_all` about 20 s on this machine,
exact CPU-only Python, no network.  `results.json` is about 77 KB and its
SHA-256 is recorded in `manifest.json`.

## 1. Declared model and units

Reuse `experiments.contextual_ca.core` (lane 2 Round 3) for the CA block,
trajectories, observations and contextual quotient:

- Local rule: `f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`.
- Open block width `w`, horizon `h`, state `x in {0,...,2^w-1}`, boundary input
  `a = 2*L + R in {0,1,2,3}`; `block_step(r,w,x,a)` is synchronous update.
- Trace convention: at layers `t=0..h-1` the block emits its current endpoint
  pair (or a declared partial projection of it), then reads boundary input
  `a_t`; after `h` updates the final observation is a declared function of
  `x^h`.  Interface output to a coupled ring exterior is the endpoint pair
  `endpoint_pair_code(x,w) = (x_0<<1) | x_{w-1}`.
- A context `E` is one of the lane-2 environments: uncoupled open block with
  boundary alphabet, periodic homogeneous ring embedding (exterior cells
  react to the block endpoint output), simple feedback environment, or closed
  autonomous ring.  `EnvironmentTrajectories` supplies the exact realized
  block `(states, inputs)` trajectories.
- Declared observation partiality is explicit: trace mode in
  `{pair,left,right,parity,none}` at each `t<h` and final mode in
  `{full,parity,site0,siteR,none}` at `h` (ring observation modes for closed
  rings).  These are **state-equivalence classes**, not unreachable-state
  removal; reachable-state counts are reported for every witness.  For
  example, `trace=none` declares one observation class at intermediate layers,
  `final=parity` declares two final state-equivalence classes `{0,3}` and
  `{1,2}` for `w=2`.

**Replacement classes (kept distinct):**

1. **Contextual quotient `C_quot`.**  Layer-wise partition of reachable block
   states at each layer, constant on declared observation labels, with a
   deterministic transition table on exercised `(class,input)` pairs
   (`core.min_contextual_quotient`; exact backward refinement for total-input
   contexts and exact partition DP for partial state-dependent inputs).  Cost:
   class-count profile, persistent bits `ceil(log2 max_t |classes_t|)`, table
   and encoder bits.  Also reported: full interface-faithful quotient (a
   quotient preserving the endpoint interface output; for `w=2` endpoints
   equal the full block state, so at least 4 layer-0 classes = 2 bits).
2. **Arbitrary layered replacement `C_arb`.**  Deterministic clocked machine
   with layer state sets `U_0,...,U_h`, initial map `rho0: S0 -> U0`,
   per-layer total transition tables `delta_t: U_t x A -> U_{t+1}`, and state
   observation/interface labels.  It is **not** required to be a homomorphic
   image of R: the same block state `x_t` may occur in several replacement
   states at layer t (occurrence splitting / overlapping cover), and
   unexercised `(u,a)` entries are don't-cares.  Cost same units as above.
   Two validity notions are implemented:
   - **prescribed-trajectory** (fixed declared input stream): exact optimum
     computed for h<=2 by enumerating initial partitions and exact minimum
     colouring of transition buckets;
   - **coupled ring product**: the replacement emits endpoint interface
     outputs that drive exterior cells; validity is exact equality of external
     observation tuples for every initial global configuration.  Verified by
     exact rollout (`verify_coupled_ring_replacement`); not all prescribed
     candidates are coupled-valid, so the coupled check is mandatory for a
     genuine context witness.

**Cost units are never conflated:** persistent bits, class-count profile,
transition-table bits, output storage, initial/interface encoder bits, optional
per-layer lifting-relation bits, and full-state lookup-table bits are reported
separately.

## 2. Exact prescribed h<=2 solver and certificates

For h=2 and a fixed initial partition `rho0` of reachable `S0` respecting
layer-0 trace labels, form transition buckets `(u0,a0)`.  A bucket has a
single layer-1 transition target, so all occurrences `(x0,a0,x1,a1,x2)` in it
must have constant layer-1 trace label and, for each exercised `a1`, constant
final label.  The bucket signature is the partial function
`(trace1_label, a1 -> final_label)`; missing inputs are don't-cares.  Two
buckets are compatible iff labels agree and their partial functions agree on
common inputs.  Pairwise compatibility of a set of buckets is equivalent to
joint compatibility here, so minimum `|U1|` is exact minimum graph colouring
of the incompatibility graph.  The objective lexicographically minimises
`(max class count, sum class counts, class-count profile)`, matching lane 2.

Certificates in `replacement.py` / data:

- `prescribed_arbitrary_h2` returns the explicit replacement tables and was
  independently cross-checked in tests by a separate brute-force
  partition-plus-k-colourability search (`_bruteforce_h2_prescribed_profile`).
- `brute_force_quotient_min` is an independent layer-partition backward DP
  (not lane-2's implementation) and agrees on both witnesses:
  rule 6 quotient `[4,3,2]` (2 optimal sequences; candidate partition counts
  `[15,15,4]`), rule 207 quotient `[3,2,2]`.
- All replacements and witnesses are rollout-verified on every realized
  trajectory; coupled witness rollouts cover all 16 initial global states.

## 3. Equality lemmas (where no partial/don't-care gap can occur)

**Lemma H1 (h=1).**  In the declared layer-wise prescribed model at h=1, the
arbitrary replacement minimum equals the contextual quotient minimum for every
context.  Proof: `rho0` partitions `S0`; layer 1 has no outgoing transitions,
so the contextual quotient can merge all terminal states sharing a final
label.  A merged layer-0 class is admissible iff for every common exercised
input `a0`, all successors have the same final label.  That is exactly the
bucket condition for arbitrary replacement.  Checked on all 256 rules at
`w=2` and `w=3` ring `N=4,h=1` for two mode pairs: 512 checks each, 0 gaps
(`scans.h1_ring_w2_N4_all`, `scans.h1_ring_w3_N4_all`).

**Lemma CART (total-input open blocks).**  If the context realizes the full
Cartesian product of allowed future boundary suffixes from every reachable
block state (uncoupled open-block environment with allowed alphabets), every
occurrence of a block state `x_t` has the same future input set and the same
state-determined residual behavior.  Splitting `x_t` across replacement
states cannot reduce the number of residual classes, so `C_arb = C_quot`.
Finite check: `w=2,h=2` all 256 rules over 6 observation mode pairs (1536
checks) has 0 gaps (`scans.open_w2_h2_total_input`).

**Lemma AUTO (autonomous single-input closed rings).**  A closed ring has a
single dummy input and deterministic autonomous dynamics; the observation
suffix from a block state is state-determined, so occurrence splitting cannot
beat the state residual partition.  Finite check: closed ring `N=3,h=2`,
14 curated rules x 4 ring observation modes (56 checks), 0 gaps
(`scans.closed_ring_N3_h2_curated`).

Consequence: a gap needs **both** a non-Cartesian/coupled environment
(history-dependent exercised inputs) and declared partial observation that
makes occurrences of the same block state compatible under different future
input subsets.  This is why the witness below is at `h=2`, not `h=1`, and why
open Cartesian blocks and closed rings do not show it.

## 4. Genuine coupled CA/context witness: rule 6, w=2, h=2

**Context.**  Rule 6, open block `w=2`, horizon `h=2` embedded at position 0 of
a homogeneous ring `N=4` with `initial_mode='all'` (all 16 global initial
states; exterior cells are 2,3).  Declared observation: `trace=none` at
`t=0,1` (one intermediate observation class), `final=parity` at `t=2` (two
state-equivalence classes).  Every block state is reachable at every layer:
reachable state counts `[4,4,4]` (all block states), so this is **not**
unreachable-state removal.

Rule 6 block transition table (`row x`, columns boundary `a=0,1,2,3`):

| x | a=0 | a=1 | a=2 | a=3 | endpoint pair | final parity |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 2 | 0 | 2 | 0 | 0 |
| 1 | 1 | 1 | 0 | 0 | 2 | 1 |
| 2 | 3 | 1 | 2 | 0 | 1 | 1 |
| 3 | 0 | 0 | 0 | 0 | 3 | 0 |

The 16 realized block trajectories (`states x0,x1,x2`, `inputs a0,a1`) and
their declared outputs are stored in `results.json`
(`witness.trajectories`); they are the exact projection of all 16 global
initial states.  Examples: for global exterior zero, block initial states
`0,1,2,3` give `(inputs [0,0],[0,2],[0,0],[0,2])` respectively; for exterior
cell 2 set, `a0=1`, etc.

### 4.1 Contextual quotient (minimum partition quotient)

Exact lane-2 DP and independent brute-force DP agree:

- class counts `[4,3,2]`, persistent bits `ceil(log2 4) = 2`;
- layer 0 classes: `[[0],[1],[2],[3]]` (all 4 initial states needed);
- layer 1 classes: `[[0,3],[1],[2]]`;
- layer 2 classes: `[[0,3],[1,2]]` (final parity classes);
- trace class labels all 0; final class labels `[0,1]`;
- transition table (class -> boundary input -> next class):
  - layer 0 (classes 0..3): `{0:0,1:2,2:0,3:2}`, `{0:1,1:1,2:0,3:0}`,
    `{0:0,1:1,2:2,3:0}`, `{0:0,1:0,2:0,3:0}`;
  - layer 1 (classes 0..2): `{0:0,1:1,2:0,3:1}`, `{0:1,1:1,2:0}`,
    `{0:0,1:1,2:1}`.
- Interface-faithful/complete-observation quotient also needs at least 4
  layer-0 classes because the 4 block states have distinct endpoint pairs, so
  its persistent bits are also 2.

### 4.2 Exact arbitrary layered replacement (coupled-valid)

The prescribed h=2 optimum is also `[2,2,2]` (1 bit) with a machine verified on
all 16 fixed declared trajectories (`witness.prescribed_arbitrary`).  The
coupled product witness is the following total 2-state-per-layer machine
(stored in `witness.coupled_replacement`):

- state sets `U0=U1=U2={0,1}`; initial map `rho0`: `0,1,2 -> 0`, `3 -> 1`.
- layer-0 transition table `delta_0(u,a)`:
  `(0,0)->0, (0,1)->1, (0,2)->1, (0,3)->0, (1,0)->0, (1,1)->0, (1,2)->0, (1,3)->0`.
- layer-1 transition table `delta_1(u,a)`:
  `(0,0)->0, (0,1)->0, (0,2)->0, (0,3)->0, (1,0)->0, (1,1)->1, (1,2)->0, (1,3)->1`.
- trace outputs at layers 0 and 1: `0` for both states (declared trace `none`);
- final labels at layer 2: `0 -> 0`, `1 -> 1` (final parity);
- interface endpoint outputs emitted to the ring exterior at layers 0 and 1:
  constant `0` for both states.

**Coupled rollout verification.**  Simulating R' coupled to the four-cell ring
with its own emitted endpoint outputs (0) and comparing the exact declared
output tuple `(trace_0, trace_1, final_parity)` with R's for all 16 initial
global configurations succeeds (`verify_coupled_ring_replacement`, 16/16
rollouts; also reproduced by an independent simulator in
`tests/test_context4_ca_partial.py`).  Compact rollout table
(`g0` is the initial 4-bit global state; block bits are 0,1; exterior bits
2,3; outputs are `(trace0,trace1,final)`):

| g0 | R block states | R obs | R' states | R' iface | R' coupled inputs | R' obs |
|---:|---|---|---|---|---|---|
| 0 | 0,0,0 | 0,0,0 | 0,0,0 | 0,0 | 0,0 | 0,0,0 |
| 1 | 1,1,0 | 0,0,0 | 0,0,0 | 0,0 | 0,0 | 0,0,0 |
| 2 | 2,3,0 | 0,0,0 | 0,0,0 | 0,0 | 0,0 | 0,0,0 |
| 3 | 3,0,0 | 0,0,0 | 1,0,0 | 0,0 | 0,0 | 0,0,0 |
| 4 | 0,2,1 | 0,0,1 | 0,1,1 | 0,0 | 1,1 | 0,0,1 |
| 5 | 1,1,1 | 0,0,1 | 0,1,1 | 0,0 | 1,1 | 0,0,1 |
| 6 | 2,1,1 | 0,0,1 | 0,1,1 | 0,0 | 1,1 | 0,0,1 |
| 7 | 3,0,0 | 0,0,0 | 1,0,0 | 0,0 | 1,1 | 0,0,0 |
| 8 | 0,0,2 | 0,0,1 | 0,1,1 | 0,0 | 2,3 | 0,0,1 |
| 9 | 1,0,2 | 0,0,1 | 0,1,1 | 0,0 | 2,3 | 0,0,1 |
| 10 | 2,2,2 | 0,0,1 | 0,1,1 | 0,0 | 2,3 | 0,0,1 |
| 11 | 3,0,0 | 0,0,0 | 1,0,0 | 0,0 | 2,3 | 0,0,0 |
| 12 | 0,2,3 | 0,0,0 | 0,0,0 | 0,0 | 3,0 | 0,0,0 |
| 13 | 1,0,0 | 0,0,0 | 0,0,0 | 0,0 | 3,0 | 0,0,0 |
| 14 | 2,0,0 | 0,0,0 | 0,0,0 | 0,0 | 3,0 | 0,0,0 |
| 15 | 3,0,0 | 0,0,0 | 1,0,0 | 0,0 | 3,0 | 0,0,0 |

**Exact minimality.**  R's final parity takes both values 0 and 1 over the 16
initial configurations (e.g., `g0=0` gives 0, `g0=4` gives 1).  In the
layer-wise model the final observation is a state label at layer h, so any
valid replacement needs at least 2 terminal states -> persistent bits >= 1.
The machine above uses max class count 2 -> persistent bits 1.  Therefore
`C_arb = 1 bit` exactly, while `C_quot = 2 bits`.  This is a strict
persistent-bit separation (`2 -> 1`), not merely a table-size difference.

**Non-quotient structure.**  At layer 1, block states 0,1,2 each occur in both
replacement states (7 `(block state, replacement state)` pairs over layers
1-2 vs 3 block states), so no single-valued block-state-to-replacement-state
encoder exists; the gap is exactly occurrence splitting/overlapping cover.

## 5. Baselines: total-input and complete-observation comparisons

| context (rule 6) | observation | quotient profile / bits | arbitrary profile / bits | separation? |
|---|---|---|---|---|
| ring N=4 all (w=2,h=2) | `trace=none`, `final=parity` | `[4,3,2]` / 2 | `[2,2,2]` / 1 | **yes, 2>1** |
| open block w=2,h=2 full alphabet (Cartesian) | `trace=none`, `final=parity` | `[4,4,2]` / 2 | `[4,4,2]` / 2 | no |
| same ring N=4 all | `trace=pair`, `final=full` (complete) | `[4,4,4]` / 2 | `[4,4,4]` / 2 | no |
| same ring N=4 all | `trace=left`, `final=full` | `[4,4,4]` / 2 | `[4,4,4]` / 2 | no |
| same ring N=4 all | `trace=pair`, `final=parity` | `[4,4,2]` / 2 | `[4,4,2]` / 2 | no |
| same ring N=4 all, complete-observation scan | all 256 rules `trace=pair`, `final=full` | — | — | 0 gaps |

The witness therefore requires **partial observation** (unobserved trace /
endpoint interface) together with the coupled ring's partial input
availability; the total-input Cartesian baseline and complete-observation
baseline both erase the gap.  Note the complete-observation baseline for
`w=2` observes the full block state via the endpoint pair; for `w>2` endpoint
pair is only a partial observation, so this baseline label is stated for
`w=2` only.

## 6. Killed prescribed candidate: rule 207 (why coupled verification matters)

Rule 207, `w=2,h=2,N=4,initial_mode='ext_zero',trace='left',final='full'`:

- exact contextual quotient: `[3,2,2]`, persistent bits 2 (brute-force agrees);
- exact prescribed-trajectory arbitrary optimum: `[2,2,2]`, persistent bits 1
  (verified on all 4 declared trajectories);
- **coupled verification fails.**  The initial exterior is the zero vector for
  all four block initial states.  Block initial states `x0=1` and `x0=3` have
  the same observed left trace bit (1) and the same initial environment state,
  but R's final full observations are 1 and 3 respectively.  In a coupled
  product those two initial pairs would start from the same replacement state
  (if merged) and the same exterior state, hence must produce identical
  external observations; contradiction.  They need distinct `U0` states, and
  the left-0 group `{0,2}` is trace-separated from them, so `|U0| >= 3`
  (persistent bits >= 2, matching the quotient).  The total extension of the
  prescribed machine fails rollout (`g0=3`: `[1,1,1]` vs `[1,1,3]`).
- Lesson: fixed-trajectory abstraction (lane-2 trajectory set) is weaker than
  coupled validity when the replacement interface output is unobserved.  Any
  prescribed-trajectory gap must be checked in the coupled product before it
  is called a genuine context witness.

## 7. Bounded prescribed scans (exact finite coverage)

All scans use exact `min_contextual_quotient` + exact prescribed h=2
replacement solver and the shared `(max,sum,profile)` objective.  `any gap`
means arbitrary strictly better profile/cost; `bit gap` means strictly fewer
persistent bits.  Counts are finite exact; they are not asymptotic evidence.

| domain | rules | modes | checks | any gap | bit gap | bit-gap modes |
|---|---:|---:|---:|---:|---:|---|
| ring w=2,h=2,N=4,all | 256 | 25 | 6400 | 824 | 254 | `none/parity` 86, `none/site0` 84, `none/siteR` 84 |
| ring w=2,h=2,N=4,ext_zero | 256 | 25 | 6400 | 138 | 14 | `left`/`right` with `full/parity/site0/siteR` (1-2 each) |
| ring w=2,h=2,N=5,all | 256 | 25 | 6400 | 620 | 40 | `none/parity` 12, `none/site0` 14, `none/siteR` 14 |
| open w=2,h=2 full alphabet | 256 | 6 | 1536 | 0 | 0 | — |
| feedback `delay_right_to_left` w=2,h=2 | 256 | 4 | 1024 | 296 | 50 | `none/full` 7, `none/parity` 43 |
| feedback `parity_same_memory` | 256 | 4 | 1024 | 307 | 46 | `none/full` 8, `none/parity` 38 |
| feedback `memoryless_left_to_right` | 256 | 4 | 1024 | 48 | 0 | — |
| feedback `memoryless_parity_same` | 256 | 4 | 1024 | 128 | 0 | — |
| feedback `memoryless_cross` | 256 | 4 | 1024 | 0 | 0 | — |
| h=1 ring w=2,N=4,all | 256 | 2 | 512 | 0 | 0 | — |
| h=1 ring w=3,N=4,all | 256 | 2 | 512 | 0 | 0 | — |
| closed ring N=3,h=2 curated | 14 | 4 | 56 | 0 | 0 | — |

Complete-observation `pair/full` and `pair/parity` slices of all three ring
w=2,h=2 scans have 0 gaps.  Feedback bit-gap rows are prescribed-trajectory
candidates; only the explicit witnesses rule 6 (valid) and rule 207 (killed)
were coupled-product verified in this lane, so feedback candidates are not
claimed as coupled witnesses.

## 8. Interface/encoder table accounting (rule 6 witness)

All numbers exact; units separate:

| item | quotient rule 6 | coupled arbitrary rule 6 | full-state baseline |
|---|---:|---:|---:|
| persistent bits | 2 | **1** | 2 (w=2) |
| class-count profile | `[4,3,2]` | `[2,2,2]` | 4 states each layer |
| transition table bits (full alphabet, 4 inputs) | 32+12 = 44 | 16 | 32 (lookup table all states x 4 inputs x 2 bits) |
| transition table bits (exercised, lane-2 units 42 exp + 2 final + 20 enc = 64) | 64 total incl per-layer encoder | — | — |
| trace output storage | 0 | 0 | — |
| final output storage | 2 (2 classes x 1 bit) | 2 (2 classes x 1 bit) | — |
| initial encoder / interface map | 8 at layer 0 (4 states x 2 bits) + later encoders 12 | 4 (4 initial states x 1 bit) | — |
| interface output table (2 endpoint bits per state/layer) | — | 8 generically (constant 0 could be 0 compressed) | — |
| standalone description bits | — | 22 (constant iface compressed) / 30 (generic iface table) | 32 |
| non-functional lifting relation (layers >=1: 7+4 pairs x 1 bit) | — | 11 extra -> 41 conservative | 32 |
| quotient total description incl per-layer encoder | 64 | — | 32 |

Verdict:

- **Persistent bits:** witness survives (`1 < 2`).
- **Standalone replacement description** (initial map + full transition tables
  + outputs, constant interface compressed 22 or generic interface table 30):
  survives against full-state lookup table 32 and lane-2 quotient description
  64.
- **Conservative per-layer lifting-relation accounting:** because the witness
  is genuinely non-quotient and splits three layer-1 block states across both
  replacement states, charging a relation table instead of a single-valued
  encoder adds 11 bits, giving 41 > 32 full-state table bits.  In this most
  conservative unit the table-bits advantage is erased.  This is a real
  interface/encoder caveat, not a defect of the persistent-bit separation.
  (If the generic per-state interface output table is also charged, 41 is the
  already-included conservative number above.)

Thus the witness **survives persistent-bit and standalone interface/table
accounting**, but **does not survive the most conservative non-functional
lifting-relation table accounting**; no universal storage advantage is
claimed.

## 9. Coverage limits, negative results, and open risks

1. **Bounded coverage.**  Full all-256 scans only at `w=2,h=2` ring/feedback
   domains and selected observation modes; `w=3,h=2` was not exhaustively
   scanned (the bounded small-domain search was kept to the fast w=2 ring/open
   scans and selected w=3,h=1 checks).  No asymptotic or universality claim.
2. **Genuine witnesses vs prescribed relaxations.**  Many prescribed-trajectory
   bit gaps (including all N4/N5 trace-none cells and ext_zero partial-trace
   cells) are not individually coupled-verified.  Rule 6 is certified coupled
   valid; rule 207 is certified killed with an analytic coupled lower bound.
   Other prescribed candidates, including feedback-env candidates, may be
   spurious or valid; not claimed here.
3. **Hidden environment initial state.**  Rule 6's coupled witness uses the
   full set of initial exterior configurations (`initial_mode='all'`) so the
   same replacement initial state can be paired with different environment
   initial states; the environment's hidden initial state carries distinctions
   not charged to region cost.  With fixed exterior zero (`ext_zero`), N=4
   scans show no trace-none bit gaps.  If the environment initial state were
   observed/fixed or interface outputs were required to match, the witness
   disappears (complete-observation baseline).
4. **Interface-faithful restriction.**  Requiring the replacement's endpoint
   interface output to match R's endpoints along trajectories is effectively
   at least `trace=pair` observation; the complete-observation scans have 0
   gaps.  The rule 6 witness deliberately emits constant endpoint 0 and is not
   interface-faithful; it is valid only under the declared external
   observation and coupled-product semantics.
5. **Closed ring / stationary quotient scope.**  Lemma AUTO covers autonomous
   closed rings in declared trajectory semantics; stationary quotient classes
   (clock-free) and `w>2` complete endpoint observation (which is not full
   state) are separate and not certified here.
6. **No hardness proof.**  This lane implements exact small-domain solvers and
   finds finite witnesses/negatives; it does not prove NP-hardness of the
   general coupled partial-observation minimum (lane 2 covers general
   closed-cover scope).  The h=2 solver's exact graph colouring is exponential
   in bucket count; bounded bucket guard is in code.
7. **Accounting units.**  As above, conservative lifting-relation accounting
   reverses the description-bits verdict; report units explicitly.

## 10. Claim status summary

- **Proved finite certificates:** rule 6 coupled witness `C_arb=1` vs
  `C_quot=2` with exact tables, 16/16 coupled rollouts, terminal lower bound;
  rule 207 prescribed gap killed by coupled rollout plus analytic `|U0|>=3`
  lower bound; independent brute-force cross-checks of quotient and
  prescribed h=2 optimum; all scan counts; h=1 equality and finite checks.
- **Proved structural lemmas (declared trajectory semantics):** h=1 equality;
  Cartesian open-block equality; autonomous single-input closed-ring equality.
- **Coverage-limited negative:** complete-observation ring scans and
  total-input open-block scans show no gap; no coupled-valid strict
  persistent-bit separation beyond the certified rule 6 witness was
  established in the bounded searched domain; w=3,h=2 and unsearched contexts
  remain open.
- **Not claimed:** asymptotic behavior, universal storage advantage of
  arbitrary replacement, interface-faithful/feedback-substitutable rule 6
  witness, general NP-hardness, or any physical CA runtime/energy bound.
