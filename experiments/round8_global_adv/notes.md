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
existence of a compressed query algorithm.  **Superseded by the Round-8
follow-up (Section 9):** A1 and A3 independently give conditional
`oplusP`-hardness/`oplusP`-completeness for arbitrary-SLP binary-`T` Rule
60/90/102 prediction under `P != oplusP`, so the arbitrary-SLP case for those
rules is resolved in the conditional negative; Rule 150/105 remain open.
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

This supports a restricted theorem: exact observed-trace equality over all
feedback-visible ports is a congruence for causal unit-delay feedback.  It does
not cover free-DC refinement, hidden feedback ports, or unbounded machine
classes.  **Follow-up (Section 9):** C1 provides a scoped fixed-context
profile/realization theorem with an observation-respecting congruence boundary
and raw-quotient gap; C4 refutes the unqualified universal substitutes.  An
unqualified universal partial-observation/feedback theorem remains refuted
(matrix X1-C9), while the scoped C1 theorem survives with explicit qualifiers
(matrix X1-C15).

## 5. Pass/refute matrix (initial pre-integration snapshot)

The table below records the initial 33-row snapshot.  **The live refreshed
matrix (Section 9) has 50 rows**, including the A1/A3/B3/C1/C4 follow-up rows
and updated verdicts for X1-R0/A8/C9; exact machine-readable fields are in
`results.json["pass_refute_matrix"]` and `claims.tsv` (49 claim rows).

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


## 9. Round-8 follow-up refresh against merged sibling artifacts (main)

This section supersedes stale rows in the initial snapshot after main merged
A3 (`round8_additive_bounds`), A1 (`round8_additive_theory`), B3
(`round8_nonlinear_hardness`), C1 (`round8_partial_feedback`), C4
(`round8_partial_adv`) and the B4/C4 follow-up audits.  All new checks are
independent reimplementations in `followup_audit.py`; main was read only.

### 9.1 Strongest surviving claim: A1+A3 target-A certificate

**A1** (`round8_additive_theory`) proves conditional `oplusP`-hardness for
fixed Rule-102 arbitrary-SLP binary-`T` prediction on the zero-padded infinite
line.  **A3** (`round8_additive_bounds`) independently proves conditional
`oplusP`-hardness/completeness for fixed Rules 60/90/102 on dyadic rings,
the zero-padded line and open absorbing blocks with interior cones (plus
affine complements 195/165/153).  Their reductions are different but agree:

| item | A1 | A3 |
|---|---|---|
| source gadget | Boolean circuit -> 0/1 selector linear system -> complement-variable base-B subset sum -> superincreasing shift SLP | CNF clauses<=3 -> base-10 digit subset sum -> subset-sum block SLP |
| query | Rule 102 at `T=2^H-L, i=B` selects residue `B mod L` | Rule 60 at `T=(2^m-1)2^L, i=T+t` selects residue `t mod B`; Rule 90/102 mapped |
| boundaries | zero-padded line only (ring/open open in lane A1) | dyadic ring, line, open interior cone |
| rules | Rule 102; Rule 60/195 mirror; affine 153 | Rules 60/90/102; affine 195/165/153; Rule 150/105 open |
| hard SLP | non-canonical dyadic in NOT/AND/XOR end-to-end instances | non-canonical; named CNF N=2^37 g=177 support16384; `[1,2,4,8]` g=14 vs 16 B-blocks/50 aligned blocks |
| condition | `P != oplusP` | `P != oplusP` |

Our independent A1 audit (`followup_audit.audit_a1_theory`) reproduces:
- Rule-102 Frobenius submask formula: **686 checks, 0 mismatches**;
- residue-selection lemma `T=2^H-2^k, i=B`: **2,212 checks, 0 mismatches**;
- 4-state DFA and transposed mask SLP: **168 checks, 0 mismatches**, max mask
  SLP nodes 9 for `H<=3` (well below bound `16(H+1)+4`);
- superincreasing subset-sum gadget: positions/residues/parities all match,
  including `[1,1,2], k=3` shifts `[1,9,18]`, pads `[0,7,7]`, g=11, length 29;
- circuit -> 0/1 linear system -> subset-sum parsimony: NOT count 1=1, AND
  1=1, XOR count 2=2; base 3/5 no carries;
- end-to-end tiny circuit reductions: NOT `N=252,294`, `g=68`, `k=14`,
  target `3280`, T bits 19, parity 1 matches; AND `N=34,213,372,632`, `g=195`
  matches 1; XOR `N=34,213,372,757`, `g=197` matches 0; all non-canonical;
- shift-span rank formula `dim = N-T`: 14 checks, 0 mismatches.

Our independent A3 audit (`audit_a3_reduction`) reproduces: rule identities
1,290/0; CNF gadget 7/0; SLP queries/boundaries 0 mismatches; guess-verify
upper bound 3/0; affine complements 1,176/0; named parity-0 and parity-1
4-var/3-clause CNFs both match all three rules; `[1,2,4,8]` has g=14 vs 16
length-B blocks / 50 aligned blocks.

**Agreement/contradiction:** A1 and A3 have **no contradiction** on the shared
fixed Rule-102 line claim; A1's lower bound is line-only and leaves
ring/open/Rule90/150 open in-lane, while A3 supplies ring/open/Rule90 for
60/90/102.  Rule 150/105 remain open in both.  Both exclude canonical dyadic
from the lower bound and condition on `P != oplusP`.

**No inadvertent polynomial algorithm:** A1's `O(16H)` mask SLP represents
only the mask operand; its inner product with an arbitrary input SLP is
exactly the hard query, and A1 explicitly notes it does not solve arbitrary
two-SLP inner product.  Hard input SLPs in A1 are non-canonical; A3's hard
horizon has trailing ones 0 and support `2^m`, defeating interval/residue
summaries.  Our audit confirms `poly_algorithm_implied_by_a1_or_a3=false`;
both lanes give conditional hardness only.

**Minor A1 wording correction:** the Claim that every Lemma 3.2 gadget is
non-canonical dyadic is false for weights `[1,2]`, `k=2` (shifts `[1,2]`,
pads `[0,0]`, length 4, g=3, canonical dyadic true).  Hard circuit instances
NOT/AND/XOR are non-canonical, so the conditional lower bound is unaffected;
A1 should state non-canonicality only for the hard family/all-residues family.

### 9.2 B3 fixed BlockCA claim under H-UTM

Independent B3 audit (`audit_b3_blockca`):
- block encoding checks 1,002/0; no-go exhaustive q=3,4 L=2 pairs 12,288/0;
  table-size checks 11/0; rule counts exact; Rule 30 ring image counts
  `[1,3,5,11,26,52]` for N=1..6; identity/permutivity facts match.
- B3's fixed-claim evidence gap: B3-06 claims fixed `BlockCA(b>=2)` with fixed
  `F_U` P/PSPACE/EXPTIME-complete **under H-UTM**, but explicit reductions use
  q = `[14,30,30,64,66]` / block widths `[4,5,5,6,7]` (not fixed), no concrete
  fixed UTM/F_U formula or nonlinearity proof is materialized, and the
  space-bounded cyclic/boundary ring encoding is unverified.  H-UTM bundles
  universal-TM existence, compiler correctness, ring overhead and answer-halt
  uniformity.  The theorem is conditional; target B is not resolved as a
  concrete fixed nonlinear CA or Rule-110 theorem.  Main synthesis claims of
  explicit-row binary-T Rule-110 PSPACE-completeness remain unsupported by
  R7H-07/source audit B4 and are not fixed by B3.

### 9.3 C1 vs C4

Independent C1/C4 audit (`audit_c1_c4`):
- C1 W2 raw-reading feedback trace table matches exactly (`R1`: HIDDEN,HIDDEN;
  `R2`: HIDDEN,0; observation-respecting equal HIDDEN,HIDDEN).
- C1 W3: all 9 one-state candidates fail (0 hits), explicit M2 matches, raw
  quotient 3 classes, strict gap `C_arb=2 < C_quot=3`.
- C4 counterexamples reproduced: RP1/RP2 equal `Obs_2={(),(V,)}` but products
  differ (PV/VP only in RP2); phase residuals full `[1,2,1]` vs constant
  `[1,1,1]` (`q=2` vs `q_obs=1`); chain horizon-2 1-state loop matches but
  horizon-3 overproduces OOO; C1 clock table T=1..4 matches.
- **No formal contradiction C1 vs C4**, but **six scope qualifiers** are
  required: (i) C1-003 "partial-observation equality" must be exact
  input-output behavior-tree/profile equality, not observed-language set
  equality (C4-02/03); (ii) C1-004 is fixed-context feasible-set invariance,
  not universal substitutivity (C4-15); (iii) C1-009/C1-012 phase q is
  full-observation-chain-specific; C4-13 refutes observation-independent
  general q; (iv) C1-002 deterministic state-solution semantics is stronger
  than observation-relative well-definedness (C4-11); (v) C1-006 uses raw
  interface quotient, while C4-04 refutes observed-language quotient;
  (vi) C1-005 "output-word marginal" means full trace-word law, unlike C4
  per-step marginals.  C1's scoped profile theorem survives; untested universal
  partial-observation/feedback substitutivity is refuted (X1-C9).

### 9.4 Updated matrix and target-resolution verdict

Refreshed matrix: **50 rows — 12 pass, 4 conditional, 4 model-dependent,
28 refute, 2 unverified** (see `results.json`).  Changed/new rows:
- Superseded: X1-R0 (no unconditional resolution), X1-A8 (full-class claim
  refuted: Rule150/105 open), X1-C9 (unqualified universal theorem refuted).
- New target-A rows: X1-A10 (A3 pass), X1-A11 (A1+A3 leading conditional
  target-A certificate), X1-A12 (A5-C13 vs A3 conflict), X1-A13 (A1 pass),
  X1-A14 (A1/A3 no contradiction), X1-A15 (no inadvertent poly algorithm),
  X1-A16 (A1 gadget noncanonical wording correction).
- New target-B rows: X1-B11 (B3 encoding/no-go pass), X1-B12 (B3-06
  conditional H-UTM), X1-B13 (target B not resolved as concrete/Rule110).
- New target-C rows: X1-C10 (C1 W2 pass), X1-C11 (C1 W3 pass), X1-C12 (C4
  counterexamples pass), X1-C13 (C1/C4 compatible, no fatal contradiction),
  X1-C14 (observation-independent q refuted), X1-C15 (C1 scoped theorem
  model-dependent) and X1-X5 (target-resolution summary).

**Verdict on which target is actually resolved:**
- **Target A:** **resolved conditionally for fixed Rules 60/90/102** (and
  affine complements 195/165/153) by the independent A1+A3 certificate under
  the standard hypothesis `P != oplusP`; **not** resolved for Rule 150/105,
  and no unconditional lower bound.  This is the strongest surviving claim
  and the only frontier target with a complete conditional classification for
  a nontrivial rule family.
- **Target B:** **not resolved** as a concrete fixed/Rule-110 theorem.  B3's
  unconditional contributions (block encoding, symbolwise one-step no-go,
  rule-count/model separation, Rule-30 finite facts) pass, but fixed
  BlockCA(b>=2) P/PSPACE/EXPTIME hardness is conditional on the unremoved
  H-UTM bundle and lacks a concrete fixed `F_U`/nonlinearity check; explicit
  reductions use varying q.  Rule 110 / single-cell binary radius-one remains
  open.
- **Target C:** **resolved only in C1's scoped fixed-context profile-relative
  form** (congruence boundary, raw-quotient gap, cost vector/clock table,
  bounded scan), **not** as universal partial-observation substitutivity;
  C4's counterexamples refute unqualified substitutes and force six explicit
  qualifiers.

### 9.5 Contradictions requiring reconciliation in main

1. **A5-C13 vs A3 AB-12**: A5 says arbitrary-SLP poly prediction and matching
   unrestricted lower bound remain unestablished; A3 proves conditional
   `oplusP`-hardness/complete for Rules 60/90/102.  Reword A5 to
   "unconditional lower bound / Rule 150/105" or reconcile.
2. **A1-C9 vs A3 AB-12 scope**: A1 lists ring/open and Rule90/150 reductions
   as open in-lane; A3 proves ring/open/Rule90 for 60/90/102.  Not a
   mathematical contradiction, but merged reports must attribute ring/open to
   A3 and keep Rule150 open.
3. **A1 Lemma 3.2 noncanonical wording** (X1-A16): counterexample weights
   `[1,2],k=2` is canonical dyadic; hard circuit instances remain noncanonical.
4. **B3-06 vs B3-07/B3-11**: fixed `F_U` claim vs explicit checks using varying
   q/block widths and B3's own open item "materialize concrete UTM/universal
   rule to remove H-UTM".  Conditional only; no concrete fixed nonlinear rule.
5. **Synthesis Rule-110 PSPACE claim vs R7H-07/source B4**: unchanged and
   still unsupported; B3 proves a fixed BlockCA/q-ary universal-rule analogue,
   not Rule 110.
6. **C1 vs C4 scope wording**: six qualifiers above; no formal contradiction if
   C1's declared Mealy/profile semantics are kept explicit.

## 10. Updated validation summary

`python3 -m experiments.round8_global_adv.run_all` passes all internal
assertions (including follow-up A1/A3/B3/C1-C4 checks) and writes deterministic
`results.json`/`manifest.json`.  `python3 -m pytest -q
tests/test_round8_global_adv.py` passes **21 tests**, adding follow-up tests
for A1 (mask SLP/subset-sum/circuit reduction/e2e/noncanonical witness),
A3 (CNF/SLP/boundary/affine/dyadic gap), B3 (block encoding/no-go/counts/claim
gaps) and C1/C4 (W2/W3/C4 witnesses/clock/horizon/scope tensions).
