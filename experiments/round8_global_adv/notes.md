# Round 8 lane X1 — global adversarial red-team of frontier targets A, B, C

Owner: `round8-x1-global-adv` (single writer).
Owned files: `experiments/round8_global_adv/`, `tests/test_round8_global_adv.py`.
Status labels: **proved**, **independently reproduced**, **numerically supported**,
**conjectural**, **refuted**. Matrix verdicts additionally use **pass**,
**refute**, **conditional**, **model-dependent**, **unverified**.

All certificates in this lane are exact integer, Boolean, GF(2), or finite-table
computations on bounded objects.  There is no floating point, sampling,
randomness, wall-clock claim, or asymptotic fit.  Bounded checks support or
falsify the stated bounded claims; they are not substitutes for general proofs.

## 0. Objective and reproduction

Red-team all three Round-8 frontier targets as claims arrive: exact definitions,
circularity, model/encoding changes, hidden assumptions, finite-vs-infinite
extrapolation, hardness hypotheses, and novelty claims.  Deliver independent
certificates/counterexamples, a pass/refute matrix with strongest objections and
minimal witnesses, `claims.tsv`, and tests.

```bash
python3 -m experiments.round8_global_adv.run_all
python3 -m pytest -q tests/test_round8_global_adv.py
# Optional read-only live snapshot of sibling Round-8 claim ledgers:
python3 -m experiments.round8_global_adv.claim_ingest
```

`run_all` takes about 2 s and writes `results.json` and `manifest.json`.
The 17-test suite takes about 4 s.  The committed results embed a stable
summary of this lane's own `claims.tsv` (row count and SHA-256) rather than a
live filesystem scan, so reproduction survives integration when sibling
Round-8 claim files appear; `claim_ingest.py` provides the live snapshot tool.

## 1. Model and assumptions fixed by this audit

The matrix is indexed by these declared clauses; changing any can change a
verdict (matrix row X1-X4):

- **CA model:** synchronous binary radius-one ECA on a periodic ring, fixed
  zero open block, or infinite zero-background line, distinguished explicitly;
  `f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`.
- **Rules:** fixed elementary rule unless M6 rule-as-input is named; additivity
  is GF(2)-linear; affine includes a constant term; Rule 110 orbit is the
  reflection/complement orbit only.
- **Input/time encoding:** SLP is a binary-concatenation SLP with terminals
  counted as grammar symbols, rule `i` references only `j<i`; declared bit
  serialization is 2-bit opcode, 1-bit terminal, refs `max(1,ceil_log2 g)`,
  root ref, length header `ceil_log2(N+1)`.  `T` is unary or binary as named;
  `N,i,T` are part of the instance; output is a single cell bit unless
  whole-field is named.
- **CLI/interface/feedback model:** finite deterministic partial/total
  transducers over declared event alphabets; trace semantics; partial
  observation is a map on raw outputs (with free-DC or unobserved defined
  explicitly); feedback is either instantaneous fixed-point equations, unit
  delay causal composition, or asynchronous shared-event product with the
  stated rule; quiescence is partial (no enabled events) or total absorbing
  with uncharged silent output as named.
- **Cost:** vector `(reachable states, ceil(log2 states), transition/output
  entries, declared alphabet/events, clock source, declared environment)`; any
  scalar total is left to declared weights.  Region and environment/clock
  charges are assigned explicitly.
- **Hardness models:** M1 explicit+unary P; M2 SLP+unary P; M3 explicit+binary
  PSPACE∩EXPTIME (exact class open); M4 SLP+binary EXPTIME upper, conditional
  EXPTIME-complete under H1; M5 fixed-period+binary P for fixed period; M6
  finite 256-way rule lookup.  H1/H_space/H_sim30 are named hypotheses, not
  results.

## 2. Track A — arbitrary-SLP additive/affine prediction

### 2.1 Baseline and exact identities (pass, independently reproduced)

`target_a_audit.additive_baseline_audit` recomputes:

- exactly 8 linear rules `{0,60,90,102,150,170,204,240}` and 16 affine rules;
- Frobenius ring formula vs direct evolution for all 8 linear rules, widths
  1..6, `T=0..8`, all input rows: **9,072 checks, 0 mismatches**;
- two-tap rules `{60,90,102}` have wide-ring support `2^popcount(T)` for
  `T=0..12` (39 rows, 0 mismatches); Rule 90 at `T=2^L-1` has support `2^L=T+1`
  for `L=1..10` (1024 support at 10 binary bits);
- Rule 150 has collisions: support sequence at `T=2^L-1`, `L=1..8`, is
  `3,5,11,21,43,85,171,341` (not `2^popcount`; 85 at `T=63`, 341 at `T=255`),
  so "`Theta(T)`" is not uniform over all additive rules;
- ring collisions `N=8,T=8`: zero map for `{0,60,90,102}`, identity for
  `{150,170,204,240}`; Rule 90 minimal nilpotence exponents on `N=1,2,4,8,16`
  are `1,1,2,4,8`;
- `T=2^20` (21 binary bits, 1,048,576 unary length): on width 4 Rule 90 is the
  zero map and Rule 150 the identity.

### 2.2 Dyadic fast-path scope (refute overreach)

`target_a_audit.dyadic_scope_audit` gives minimal scope witnesses:

- smallest non-dyadic SLP `g=3,N=3` (root split 2+1, expanded `111`);
- a non-dyadic SLP even at `N=4=2^2` (`g=5`, root split 3+1, expanded `1001`):
  direct predictions match brute expansion on rules 90/150/110 for `T=0..4`, so
  the word is valid but the dyadic equal-halves precondition is false;
- over all balanced-built words of lengths 2..8 (508 words), the predicate is
  true for **all 276** power-of-two words and false for **all 232** non-power
  lengths.  `N=2^H` alone is insufficient; recursive equal halves are required.

### 2.3 SLP accounting conventions (model-dependent / refuted as unqualified)

- Doubling-chain declared program bits for `g=1..10` are
  `[5,10,20,27,43,52,61,70,96,107]`: **always > g** because of opcodes,
  references and the header; "O(g) bit operations" needs a word-RAM caveat;
- terminal-free convention shifts max length from `2^(g-1)` to `2^g`
  (256 vs 128 at `g=8`);
- an SLP with total `g=8` and 3 reachable symbols has length 2, not 64:
  `2^(g-1)` is tight only for reachable counted terminals;
- `g=20` doubling chain `N=2^19`: boundary accesses visit 20 nodes and
  expansion is refused.

### 2.4 Support blow-up is not a query lower bound (refuted inference)

`target_a_audit.support_vs_query_audit`:

- exact periodic collapse: a p-periodic row on ring `N=mp` equals the repeated
  p-ring evolution; **3,360 checks, 0 mismatches** over rules {90,150,170,110},
  `p<=4`, `m<=4`, `T<=6`;
- witness: block `101` repeated `2^6` times gives SLP `g=10,N=192` (98 declared
  bits), `T=63` (6 binary bits), Rule-90 wide support **64**; every query and
  all 192 cells match the 3-ring period-1 reduction (preperiod 0, period 1);
  Rule-150 support is 85 and also matches;
- constant-row witness: all-ones doubling chain `g=7,N=64,T=63`, wide support
  64, direct output all-zero (query zero for `T in {1,2,3,7,15,31,63}`).

Therefore explicit support blow-up refutes **term enumeration**, not the
existence of a compressed query algorithm.  Arbitrary-SLP additive/affine
prediction remains **unverified/open** (matrix X1-A8, ledger `conjectural`).
Strongest objection to any lower-bound route: for a fixed additive rule the
Frobenius support family has only O(T) possible sets and a poly-size
description; periodic/structured SLPs with maximal support have easy queries,
so a reduction from a generic compressed-word problem must control SLP shape
and cannot use support size alone.

### 2.5 Boundary and encoding traps (refuted unqualified transfers)

`target_a_audit.boundary_encoding_audit`:

- naive integer-offset Frobenius truncation vs exact open fixed-zero evolution
  on the Round-7 cap (`N<=8,T<=6`, all rows, 8 rules): **28,560 checks, 4,602
  mismatches**; first counterexample Rule 90 `N=2,T=2,row 10`: want `[1,0]`,
  got `[0,0]`;
- Rule 15 `N=1,T=2`: open fixed-zero output `[1]` vs infinite zero-background
  `[0]` (affine constant term does not preserve finite support);
- same Rule-90 witness: ring `[0,0]`, open `[1,0]`, naive truncation `[0,0]`;
  ring/open/infinite are not one model;
- rule-as-input: 8 bits / 256 values; rules 0 and 255 are constant for `T>=1`
  on all checked rows; M6 is a finite lookup over fixed-rule problems;
- whole-field output has `N<=2^(g-1)` bits (64 bits vs 1 query bit at `g=7`);
  the algebra is GF(2) XOR.

## 3. Track B — unconditional Rule-110 hardness and the H1 ring lift

### 3.1 Exact local/orbit/ether facts (pass)

`target_b_audit.rule110_basics_audit`:

- truth table `[0,1,1,1,0,1,1,0]`, ANF `[0,1,1,1,0,0,0,1]`, degree 3, not
  affine, not left/center/right permutive, zero-preserving, not one-preserving;
- orbit `{110,124,137,193}`; Rule 30 orbit `{30,86,135,149}`, disjoint;
  reflection/complement conjugacy verified on rings `N=2..5`, `T=0..3`:
  **960 checks, 0 mismatches**;
- 14-cell ether `00010011011111`: Rule 110 preperiod/period `(0,7)` with
  one-step left rotation 4; Rule 30 `(51,1428)`, both within `2^14=16384`.

These local facts do not establish hardness.

### 3.2 Periodic collapse and why periodic compression alone is not hardness (refuted)

`target_b_audit.periodic_collapse_audit`:

- periodic collapse for Rules 110/30, `p<=4`, `m<=4`, `T<=8`: **2,160 checks,
  0 mismatches**;
- Rule 110 p-ring orbit stats for all `2^p` patterns, `p<=6`: maximum
  preperiod+period `2,3,4,4,6,12` (all <= `2^p`); fixed small period has
  2^p-state dynamics, hence P for binary `T`;
- ether with `T=2^40+12345` (41 binary bits) predicted exactly by the period-7
  cycle (bit 1);
- pure periodic SLP block `10` repeated `2^10`: `g=13,N=2048`, preperiod/period
  `2/1`, `T=2^20` (21 bits) predicted exactly;
- H1-shaped block+seed SLP: block `010` repeated `2^10` plus seed `1101` has
  `g=22,N=3076` and 227 declared bits, expansion matches, accesses visit 13
  and 3 nodes.

Consequence: a purely periodic block with small period collapses to a small
ring; hardness needs either an exponentially large block period or an
input-dependent seed, exactly as H1 part 1 requires.  Any claim that periodic
block compression alone gives hardness is refuted.

### 3.3 Ring wrap-around (refuted without guard)

`target_b_audit.boundary_wrap_audit`:

- minimal wrap witness: Rule 110 `N=1,T=1,row 1` gives ring `0` vs
  open/infinite `1`;
- ring-vs-line differing rows grow with `T` (e.g., `N=3,T=2`: 6/8;
  `N=4,T=4`: 14/16);
- no-wrap window lemma (cone not crossing the cut): **3,104 checks, 0
  mismatches**.  An H110-ring lift must carry an explicit window/no-wrap
  condition such as `N>=2T+1` or target at index `T` in length `2T+1`.

### 3.4 Model/hypothesis and documentation audit

`target_b_audit.hardness_model_audit`:

- cone count formula verified against backward layer expansion:
  **56 checks, 0 mismatches**;
- uniformity/advice toy: a 1-state time-invariant machine on singleton input has
  only traces `[0,0]` or `[1,1]` at length 2, while a layered/free-clock
  horizon-2 machine realizes `[0,1]` with `q_t=1`; per-size machines can encode
  answers no single 1-state machine can, so reductions need uniformity;
- binary-T input-size rows include `T=2^20` (21 bits) and model arithmetic
  `g=10,b=20` max `N=512`, `T=1,048,576`, direct sim ops `536,870,912`;
- H1 scaling arithmetic (imaginary overhead degree 4, `T_M=2^(n^2)`) yields
  polynomial SLP bounds for `n=1..5` — arithmetic consistency of Theorem L,
  **not** verification of H1.  H1 parts 1-3 are all tagged `unverified_by_X1`;
- **documentation conflict (refuted as project claim):** `report_round7.md`
  section 3.4, `GOAL_SPEC.md` g2 and `COUNTEREXAMPLES.md` assert explicit-row
  binary-T Rule-110 prediction is PSPACE-complete, while owning lane R7H-07
  says M3 is in PSPACE/P-hard and PSPACE-hardness is open (requires H_space),
  and `sources/round7_findings.md` B4 found no primary theorem classifying
  binary-T fixed-rule prediction.  The exact M3 class is open;
- unconditional M4 Rule-110 EXPTIME-hardness is **refuted as currently
  claimed** (only `H1 => EXPTIME-complete` is proved; R7H-09 labels H1
  conjectural).  Theorem L is **conditional** on H1;
- response to target B's instruction "make hardness unconditional by verifying
  H1": the current repo supplies neither a glider-level compiler verification
  nor an alternative nonlinear CA hardness theorem; H1 remains the single
  unresolved premise.

### 3.5 Finite-vs-infinite extrapolation

`target_b_audit.finite_ring_extrapolation_audit` independently reproduces the
spatial-constancy caveat:

- local 5-cell cone T=1 constants: `{0,255}`; T=2: six
  `{0,8,64,239,253,255}`;
- ring T=2 constant-output rules: N=2 count 128; N=3 count **64**; N=4 extras
  `{90,128,165,254}` (count 10); N=5 extras `{128,254}` (count 8); N>=6 exactly
  the six.  Unqualified "exactly six spatially constant by T=2" fails on small
  rings.

## 4. Track C — clock-free partial-observation/feedback realization

### 4.1 Clock accounting and conventions

`target_c_audit.clock_accounting_audit`:

- fixed 3-state transient chain: horizon `T=1..4` exact minimum states
  `[1,1,3,3]`, bits `[0,0,2,2]`; one-state replacement valid at `T=2`, invalid
  at `T=3`; initial-mode witness jumps from 1 state/0 bits at horizon 1 to a
  3-state clique/2 bits at horizon 2;
- clock-source convention split (`T=1..8`): acyclic prefix source with
  quiescent endpoint has `T+1` states / distinct enabled sets and trace
  language exactly the prefixes; cyclic and holding-last sources with `T`
  states realize the same trace language up to `T`; bit discrepancy
  `ceil_log2(T+1) != ceil_log2 T` exactly at `T=1,2,4,8`;
- separate modular vs joint state bits over `q,T<=12`: **36 discrepancy pairs,
  max overhead 1**, first at `q=3,T=5` (joint 4 vs separate 5 bits);
- product phase split `T<=8`: every split with `r*e<T` is below the number of
  phase residuals; minimum product states is exactly `T`; minimum separate bit
  sum is `ceil_log2 T`, attained one-sided.  If the environment is declared
  free, its phase information is excluded by declaration, not eliminated;
- cost vectors for the chain (T=1..8) show free/layered vs stationary vs
  explicit acyclic clock trade states, bits and entries; no unique scalar.

### 4.2 Feedback well-definedness (refuted)

`target_c_audit.feedback_ambiguity_audit`:

- all 16 pairs of 1-state Boolean transducers in instantaneous feedback:
  histogram `{0 solutions: 2, 1 solution: 12, 2 solutions: 2}`; explicit
  `id/not` has none, `id/id` and `not/not` have two;
- all 256 2-state 1-input/1-output Mealy machines, all `65,536` pairs:
  `28,672` well-defined at all four state pairs; `24,064` have some state pair
  with zero solutions and `24,064` some pair with two; from declared initial
  pair `(0,0)`, `40,224` well-defined, `12,672` hit zero solutions, `12,640`
  hit two; max output fixed points 2;
- handshake Boolean equations `g=r, r=g` have two fixed points `(0,0),(1,1)`;
  liveness is needed to select `(1,1)`, and an asynchronous shared-event
  product with `L` enabling only `ready` and `F` only `go` has zero enabled
  events from silence (deadlock).

### 4.3 Non-congruence witnesses for partial observation (refuted candidate claims)

- **Hidden output feedback:** two 1-state regions M1 (`visible=0`, hidden
  `y=x`) and M2 (`visible=0`, hidden `y=0`) have identical visible open-loop
  traces for every input word, but with a context reading hidden `y`, feeding
  `x=y`, and emitting visible `z=y`, closed-loop traces are `[1,1,1,1]` vs
  `[0,0,0,0]`.  Equivalence must cover feedback-visible ports.
- **Input restriction:** 1-state pair identical on allowed open-loop input `a`
  (both output 0) but differing on disallowed `b` (0 vs 1); feedback supplying
  `b` yields external traces `[0,0,0,0]` vs `[0,1,1,1]`.  The feedback-closed
  input alphabet must be inside the equivalence.
- **Free-DC refinement:** 1-state R (`a -> raw2` unobserved, `b -> raw0`) and
  R' (`a -> raw1` observed, `b -> raw0`) are open-loop compatible with spec
  `a -> DC, b -> 0` (checked all words length<=3), yet closed-loop observed
  traces are `[None,0,0,0]` vs `[1,1,1,1]`.  Free-DC compatibility is a
  refinement relation, not equality of observed traces; a feedback theorem must
  restrict contexts to ignore DC entries or require replacements to map DC
  entries to unobserved outputs.

### 4.4 Replacement classes, S3, quiescence and cost vectors (refuted unqualified extension)

`target_c_audit.replacement_classes_audit` independently reproduces Round-4
S3 (`states {0,1,2}`, one input `a`, transitions `0->0,1->2,2->1`, outputs
`DC,0,1`, initial `{0,1}`):

- compatibility pairs: `(0,0),(0,1),(0,2),(1,1),(2,2)`; only `(1,2)`
  incompatible;
- min closed cover size 2, **unique** cover `{0,1},{0,2}`; min partition
  quotient size 3 (only discrete partition is a compatible congruence); full
  raw-interface quotient of R3 is also 3; explicit 2-state replacement valid
  over all 10 checks from both initial states, 2 reachable states/1 bit;
- 2-input extension S3b has the same cover on both inputs, but from initial
  state 0 the region observed trace is `DC,DC,DC,DC` while the cover replacement
  gives `0,1,0,1` — arbitrary replacement not observationally equal under
  feedback (the X1-C4 issue);
- quiescence cost-vector witness: partial quiescent machine (1 state, 0 bits,
  **0 entries**, 0 events) and total silent machine (1 state, 0 bits,
  **2 entries**, 2 events, silent output projected out) have identical observed
  empty trace language at all finite horizons; same states/bits, different
  entries;
- chain cost vectors for `T=1,2,3,4,5,8` show layered free clock
  `(max_q=1, 0 bits, T entries)` vs stationary `(T states, ceil_log2 T bits,
  T entries)` vs explicit acyclic clock `(region T/ceil_log2 T, clock T+1/
  ceil_log2(T+1), T entries)`.

Thus the open-loop S3 hierarchy is valid in its declared one-state-context
scope (C4P-013) but does **not** extend unchanged to feedback; a cost vector is
required.

### 4.5 Bounded pass certificate for a properly stated quotient theorem

`target_c_audit.partial_observation_quotients_audit` enumerates all 260 total
1- and 2-state Mealy machines over binary input/output:

- identity observation: 148 exact behavior classes; 4 classes of size 29
  contain 1-state machines, so **112** 2-state machines reduce to 1-state
  observed behavior; 144 singleton 2-state machines require 2 states;
- constant observation: 1 class, all **256** 2-state machines reduce to
  1-state observed behavior;
- causal unit-delay feedback congruence (contexts reading observed output and
  emitting next region input): **33,782 closed-loop runs over 260 contexts
  (18 for constant alphabet), 0 mismatches**.

This supports a restricted theorem: exact observed-trace equivalence over all
feedback-visible ports is a congruence for causal unit-delay feedback.  It does
not cover free-DC refinement, hidden feedback ports, or unbounded machine
classes; the general target C theorem remains **unverified** and must declare
all clauses listed in X1-C9.

## 5. Pass/refute matrix

Full machine-readable matrix is in `results.json["pass_refute_matrix"]`;
33 rows: **6 pass, 19 refute, 3 model-dependent, 1 conditional, 4 unverified**.
Strongest objections and minimal witnesses below are abbreviated; exact fields
are in the JSON and `claims.tsv`.

| ID | Target | Verdict | Frontier claim | Strongest objection | Minimal witness |
|---|---|---|---|---|---|
| X1-R0 | cross | refute | One frontier target is already fully resolved | A open, B conditional H1, C no general theorem | X1-A8, X1-B2, X1-C9 |
| X1-A1 | A | pass | Frobenius ring formula exact | Finite caps only; ring collisions | N=8,T=8 zero/identity collisions |
| X1-A2 | A | pass | Two-tap support 2^popcount; T+1 at T=2^L-1 | Rule 150 exceeds T+1; support is not query bound | R90 L=10: 1024 support, 10 bits |
| X1-A3 | A | refute | Support blow-up implies no poly query algorithm | Non sequitur; periodic rows easy | SLP g=10,N=192,T=63 support64 query via 3-ring |
| X1-A4 | A | refute | Dyadic fast path applies to arbitrary SLP / N=2^H | Needs recursive equal halves | g=3,N=3 split 2+1; g=5,N=4 split 3+1 |
| X1-A5 | A | model-dependent | SLP N<=2^(g-1), O(g) bits convention-free | Free terminals, unused symbols, bit encoding >g | g=8: 128 vs 256; 70 declared bits |
| X1-A6 | A | refute | Ring formulas transfer to open/infinite boundaries | Shifts don't commute at edges; affine support | R90 N=2,T=2 open [1,0] vs naive [0,0]; Rule15 open1 vs line0 |
| X1-A7 | A | refute | Unary/binary T and rule-input interchangeable | Input size and finite lookup | T=2^20 21 bits vs 1,048,576; rules 0/255 constant |
| X1-A8 | A | unverified | Arbitrary-SLP additive prediction resolved | No algorithm or matching lower bound | Periodic easy vs non-periodic open |
| X1-A9 | A | model-dependent | Whole-field/non-GF(2) covered by polylog query | Output N bits; XOR field | g=7: 64 output bits vs 1 query bit |
| X1-B1 | B | pass | Rule 110 local facts/orbit/ether | Local facts do not imply hardness | orbit {110,124,137,193}; ether (0,7) |
| X1-B2 | B | refute | Unconditional M4 Rule-110 EXPTIME hardness | H1 unverified; periodic collapse | H1 parts 1-3 unverified; ether period 7 |
| X1-B3 | B | conditional | H1 => EXPTIME-hardness | Valid only under strong H1 block/seed/uniformity | H1 block+seed SLP g=22,N=3076 |
| X1-B4 | B | refute | Periodic-block SLP compression alone gives hardness | p-periodic row state space 2^p | block 10^1024 g=13,N=2048 T=2^20 cycle-predicted |
| X1-B5 | B | refute | Ring lift safe without no-wrap guard | Wrap changes prediction | R110 N=1,T=1,row1 ring0 vs line1 |
| X1-B6 | B | refute | Unary-T P-completeness lifts to binary T | Encoding and model change | T=2^20; M3 in PSPACE, exact class open |
| X1-B7 | B | refute | Rule-as-input adds hardness or rule choice certifies fixed rule | 256-way finite lookup; trivial rules | rules 0/255 constant for T>=1 |
| X1-B8 | B | refute | Synthesis docs claim M3 PSPACE-complete | Contradicts R7H-07 and source audit B4 | 3 documented conflicts; M3 class open |
| X1-B9 | B | unverified | Novelty established beyond search absence | Search-based medium confidence | source audit B9 |
| X1-B10 | B | pass | Upper-bound model arithmetic consistent | Arithmetic gives no hardness | cone 56 checks; layered [0,1] not 1-state |
| X1-C1 | C | pass | Delay-chain costs and horizon loopholes | Horizon-bounded not intrinsic | min states [1,1,3,3]; initial clique [1,3] |
| X1-C2 | C | model-dependent | Clock cost exactly T+1/ceil log2(T+1); encodings agree | Cyclic T-state split; joint vs separate bit | T=1,2,4,8 discrepancy; q=3,T=5 joint4 vs separate5 |
| X1-C3 | C | refute | Visible trace equivalence congruent under feedback | Hidden feedback ports/input restriction | traces [1,1,1,1] vs [0,0,0,0]; [0,0,0,0] vs [0,1,1,1] |
| X1-C4 | C | refute | Open-loop free-DC compatible replacement sound in feedback | Refinement ≠ observed equality | R traces [None,0,0,0] vs R' [1,1,1,1] |
| X1-C5 | C | refute | Feedback always well-defined/unique | Zero/two fixed points, deadlock | id/not none; id/id two; 28672/65536 well-defined |
| X1-C6 | C | refute | S3 hierarchy extends to feedback; unique scalar cost | Open-loop scope; cost vector | S3 2<3=3; quiescence entries 0 vs2; chain vectors |
| X1-C7 | C | pass | Quotient sound under exact observed equality + causal delay | Bounded enumeration, excludes DC refinement | 260 machines, 33782 runs, 0 mismatches |
| X1-C8 | C | refute | Clock info hidden free in environment | Closed product r*e>=T; declaration only | product split min T; T=8 16/64 below |
| X1-C9 | C | unverified | General partial-observation/feedback realization theorem exists | Missing definition clauses; counterexamples | X1-C3/C4/C5/C6 |
| X1-X1 | cross | unverified | Novelty proved vs prior literature | Standard core components; search only | source audit A5/A6/B1/B2/B5/B9 |
| X1-X2 | cross | refute | Bounded finite-ring labels extrapolate | Wrap changes labels | N4 extras {90,128,165,254}; N5 {128,254} |
| X1-X3 | cross | refute | Ledger/report/source audit agree | PSPACE claim, clock convention, H1 | 3 documentation conflicts |
| X1-X4 | cross | refute | Targets comparable without fixing model clauses | Clauses change answers | M1-M6 table; ring/open N=1 witness |

## 6. Cross-cutting findings and novelty audit

- **Documentation conflicts to correct before integration:** (i) M3
  explicit-row binary-T Rule-110 "PSPACE-complete" language in
  `report_round7.md`, `GOAL_SPEC.md`, `COUNTEREXAMPLES.md` is not supported by
  R7H-07 or `sources/round7_findings.md` B4; state "PSPACE upper, P-hard,
  PSPACE-hardness open under H_space".  (ii) H1 is conjectural; never write
  "unconditional EXPTIME-hardness" for Rule 110 without a verified lift.
  (iii) Clock source cost is convention-dependent (`T+1` acyclic quiescent vs
  `T` cyclic/holding); quote the convention with the number.
- **Novelty:** source audit is a bounded search with medium confidence for
  absence; `source_check` batches had unclear confidence 0.30.  Core
  mathematical ingredients are standard: Mealy/Myhill-Nerode minimization,
  time-varying → time-invariant `Q -> T×Q` augmentation, Martin-Odlyzko-Wolfram
  additive ring theory, Neary-Woods unary-T Rule-110 P-completeness,
  Markey-Schnoebelen/Lohrey/Chen-Verbin-Yu compressed-word/query bounds.
  Novelty claims should be limited to the exact interface/accounting model,
  tight witnesses, and any genuinely new algorithm/lower bound—not the core
  identities.
- **What would settle each frontier target (next experiment):**
  - **A:** either a poly(g,logN,logT) SLP/automatic-kernel DP for arbitrary
    non-dyadic SLP shapes (e.g., grammar-node DP over a Frobenius-structured
    support automaton) or a reduction from a named compressed-word problem to
    the additive single-cell query that fixes grammar shape; first test the
    smallest non-dyadic witnesses here before scaling.
  - **B:** verify or refute H1 by implementing/checking Cook's glider compiler
    for a small TM and inspecting block lengths/seed size/repetition identity
    and target/time formulas; alternatively find a different nonlinear CA
    with a proved SLP-liftable simulation.  Do not claim M4 hardness until
    then; also correct the M3 documentation claim.
  - **C:** state the realization theorem with explicit clauses: feedback-visible
    port set, closed input alphabet, DC/abort semantics, feedback delay or
    unique causal fixed point/liveness, cost vector + clock convention, horizon
    and initial modes, observation map; then prove congruence/optimality.  Our
    bounded pass certificate X1-C7 and counterexamples X1-C3/C4/C5 are the
    minimal regression set.

## 7. Open risks and negative results

- All certificates are bounded exact checks; they are not general proofs.  The
  matrix separates bounded passes from open/unverified claims.
- Arbitrary-SLP additive/affine prediction remains open (our refutations only
  kill specific overclaims: support blow-up as lower bound, dyadic scope,
  boundary transfers, encoding transfers).
- H1 remains unverified; no unconditional Rule-110 EXPTIME hardness and no
  Rule-30 hardness is asserted.  Neary-Woods unary-T P-completeness is cited,
  not reproved.
- Target C general theorem is not proved; our finite enumeration covers only
  1/2-state total deterministic Mealy machines with exact observed-trace
  equivalence and unit-delay causal feedback, and says nothing by itself about
  unbounded state spaces, nondeterminism, fairness, or asynchronous protocols.
- No first-hand bibliographic verification was possible in this lane; novelty
  verdicts are `conjectural` and contingent on the source audit.
- Live sibling Round-8 claims were not present in this worktree at build time;
  `claim_ingest.py` is provided to snapshot them after integration, and the
  matrix must be re-review against any arriving claims that alter these targets.

## 8. Validation summary

`python3 -m experiments.round8_global_adv.run_all` passes all internal
assertions and writes deterministic `results.json` and `manifest.json`.
`python3 -m pytest -q tests/test_round8_global_adv.py` passes 17 tests covering:
Track-A baseline/support/dyadic/boundary/encoding, Track-B basics/orbit/ether/
periodic collapse/ring wrap/hardness model/documentation conflicts/finite-ring
extrapolation, Track-C clock accounting/feedback witnesses/S3 replacement
classes/partial-observation quotient congruence, matrix schema and exact
verdicts, claims.tsv schema/statuses, claim snapshot reader, and committed
results/manifest reproduction.
