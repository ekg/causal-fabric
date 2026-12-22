# Round 7 lane 9 — independent adversarial replication of Round-7 claims

Owner: lane 9 (adversarial replication), `experiments/round7_adversarial/`,
`tests/test_round7_adversarial.py`.

Status labels: **proved**, **independently reproduced**, **numerically
supported**, **conjectural**, **refuted**.  Every assertion in this lane is an
exact integer, Boolean, GF(2) or finite-table computation on bounded objects;
there is no floating point, random sampling, timing claim, or asymptotic fit.
Sibling Round-7 worktrees were read-only snapshotted; hashes and bounded
pure-function smoke results are in `external_spot_checks.json`.

## 0. Reproduction

```bash
python3 -m experiments.round7_adversarial.run_all
python3 -m pytest -q tests/test_round7_adversarial.py
# optional read-only sibling snapshot refresh:
python3 -m experiments.round7_adversarial.external_audit
```

`run_all` validates every certificate below and writes `results.json` and
`manifest.json` in about 3.5 s.  The 15-test suite runs in about 8 s.
`external_audit.py` snapshots sibling worktrees without modifying them and
runs bounded pure-function checks via subprocesses with
`PYTHONDONTWRITEBYTECODE=1`.

## 1. Clock-free definitions and explicit-clock recovery

### 1.1 Independent phase-chain audit (reproduces lanes 1/2 core gap)

For the T-state delay/phase chain (singleton input, outputs `0^{T-1}1`):

- layered residual counts are `q_t=1` at every layer (`b_free=0` bits);
- reachable situations are pairwise incompatible on common residual words, so
  the exact cliques certify `N_T=T` states and `b_stat=ceil_log2 T` bits;
- exact checks: T=1..12 (`phase_resource_table`, 0 mismatches); T=1 has no
  gap, T=2 gives 0 vs 1 bit, T=3 gives 0 vs 2 bits, T=12 gives 0 vs 4 bits.

The state-carried layered expansion has `sum_{t<T} q_t <= T q` states; the
explicit phase-clock construction has `q` region states with a T-symbol phase
input.  Both constructions were verified exactly against all source traces on:

- all 48 two-state one-input Mealy machines at horizons 1,2,3 (144 cases);
- all 768 two-state two-input Mealy machines at horizons 1,2 (1,536 cases).

No mismatches occurred (`expansion_exhaustive_audit`), and the bit inequality
`ceil_log2(sum q_t) <= ceil_log2 q + ceil_log2 T` held in every case.

### 1.2 Explicit-clock accounting: hidden bit and convention splits

1. **Separate modular encoding can cost one extra bit.**  The joint state bound
   is `ceil_log2(T*q)`; encoding region bits and clock bits separately gives
   `ceil_log2 q + ceil_log2 T`, which is never smaller on the tested grid and
   exceeds the joint value by 1 for 36 of the 144 pairs `(q,T)<=12`.  First
   discrepancy: `q=3,T=5` gives joint 4 bits versus separate 5 bits.
2. **Clock-source state count is convention-dependent (T+1 versus T).**
   - An acyclic one-shot source whose unique phase-trace language is exactly
     the prefixes `(),(t0),(t0,t1),...,(t0..t_{T-1})` and whose endpoint is
     quiescent requires T+1 states: the T+1 prefix states have distinct enabled
     sets `{phase_t}` or empty.  This independently reproduces lane 1's C7 and
     its bounded searches (`search_phase_sources(3,3)`, `(4,4)` return no
     smaller source); lane 1's `clock_source(4)` has 5 states, 4 entries,
     3 bits.
   - A cyclic T-state source `i --phase_i--> i+1 mod T`, or a T-state
     holding-last source, has the exact required trace language *up to length
     T* and works in a closed product whose environment blocks after T; lane 2's
     `clock_port_report` uses `phase_generator states=4`, `state_bits=2` for
     T=4.  Both conventions are internally consistent; the charged bit cost
     differs at T=1,2,4,8 (`ceil_log2(T+1) != ceil_log2 T` exactly at powers of
     two).  Any claim "explicit-clock recovery charges exactly T+1 states /
     ceil_log2(T+1) bits" is refuted without the acyclic-quiescence convention;
     conversely the T-state claim requires allowing post-horizon clock events
     or closed-loop blocking.
3. **Clock information cannot be hidden for free in a finite product.**  For
   the T-phase trace, splitting phases between region and environment gives a
   closed product with `r*e >= T` states for every split tested (T=1..12);
   minimum product T and minimum separately-encoded bit sum `ceil_log2 T` are
   attained only by placing all phase states on one side.  If phase chips are
   declared free environment input, the cost is outside the region budget only
   by declaration; it is not a clock-free zero-cost realization.

### 1.3 Blocking, quiescence, composition and feedback ambiguities

1. **Quiescence has two incompatible meanings in the Round-7 lanes.**
   Lane 1 defines quiescent as partial-transition "no enabled events" (a
   one-state halt has 0 table entries and emits the empty output trace).  Lane
   2 defines quiescent as a total absorbing input-insensitive state with
   constant output (for `|A|=2,|C|=1` it needs 2 transition/output entries and
   emits the constant output stream).  Same state count 1, different table
   entries (0 vs 2) and different observable outputs (`[]` vs `[0,0]` at T=2).
   Cross-lane cost comparisons must state this convention.
2. **Blocking versus quiescent halting changes finite behavior.**  On the partial
   machine `0 --('wait',silent)--> 1`, `1 --('go','done')--> 1` with `go`
   undefined at 0: treating undefined events as quiescent halting yields output
   `[]` on word `(go,wait,go)` and halted=true; treating them as blocked/ignored
   yields `['done']` and halted=false.  Without a quiescence symbol or fairness
   assumption, a halted machine and an infinite silent-wait machine have
   identical empty finite meaningful-output traces at every horizon.
3. **Instantaneous feedback is not automatically a function.**  Exhaustive
   enumeration of all 16 pairs of one-state Boolean transducers in
   instantaneous feedback `b1=f(b2), b2=g(b1)` gives 2 pairs with 0 solutions
   (`not`/`id` and `id`/`not`), 12 with 1 solution, and 2 with 2 solutions
   (`id`/`id`, `not`/`not`).  A two-process handshake `L: ready -> go`,
   `F: go -> ready` has exactly one synchronous fixed point `(go,ready)` but
   zero enabled asynchronous transitions from silence (deadlock).  Composition
   and feedback semantics therefore need an explicit delay, handshake or
   fixpoint/readiness rule; lane 1's partial-event product semantics is one
   consistent choice, not a universal reading.
4. **Bus trace-composition formula independently verified.**  Exhaustive
   composition of all 85 partial deterministic processes with 1 or 2 states and
   2 events over 3 bus layouts (shared identity, local+shared, asymmetric
   stutter) gave 21,675 compositions up to trace length 3 and 0 mismatches
   against `Tr(product) = {w : pi_i(w) in Tr(P_i) for all i}`.  This
   reproduces lane 1 C2/C3 on an independent implementation.

### 1.4 Initial-state and horizon loopholes

- A horizon-bounded minimum `N_T` is not an intrinsic region cost.  For the
  fixed 3-state delay chain, exact state/bits values are:
  `T=1: 1/0`, `T=2: 1/0`, `T=3: 3/2`, `T=4: 3/2`.  A one-state replacement
  valid at T=2 fails at T=3 (checked on all words).
- Initial-mode witness (`S0={0,1}` with identical step-0 output 0, divergent
  step-1 output): horizon 1 has an exact 1-state replacement (0 bits); horizon 2
  has a 3-situation incompatibility clique (3 states, 2 bits) and the 1-state
  replacement fails.  If initial modes or post-horizon behavior are left
  uncharged/unconstrained, the reported cost can drop silently.  A clock-free
  claim must fix the horizon (or require unbounded total behavior) and charge
  the initial map/mode.

## 2. SLP query algorithms and exact bounds

### 2.1 Grammar encoding and random access

- Canonical terminal-counted binary SLP: root length `N <= 2^{g-1}`, tight by
  `X_i = X_{i-1}X_{i-1}` for g=1..10; every position on the doubling chain
  inspects exactly g nodes.  Exhaustive access checks over all 440 grammars with
  g<=4 (1,062 position queries) matched expansion with 0 mismatches, with
  visits equal to structural root-to-leaf depth and never above g.
- **Off-by-one conventions matter.**  If terminal symbols are free and g counts
  only concatenation rules, the maximum is `2^g`, not `2^{g-1}` (factor 2 from
  the canonical convention).  With unused symbols, total g is not tight: an
  example with total g=8, reachable k=3 has length 2, not 2^7.  A claim of the
  form `N <= 2^{g-1}` must state whether terminals and unreachable symbols are
  counted.
- **Declared grammar bit size is not g bits.**  Under the Round-6 encoding
  (2-bit opcode, 1-bit terminal, child/root references `ceil_log2 g` bits),
  program bits exceed g for every g>=2 (for example 65 bits at g=8); exact
  reading cost is Theta(g log g) bits, so "O(g) bit operations" without a
  word-RAM caveat is false.
- Left-fold versus dyadic grammar on the same 16-bit word: 31 vs 17 nodes,
  max visits 16 vs 5.  Query cost is grammar-shape dependent, not a lower bound
  on all algorithms.

### 2.2 Additive periodic-ring formulas are exact; boundaries are not one model

- Exhaustively verified the Frobenius offset formula on periodic rings for all
  8 additive rules, widths N=1..8, T=0..12, all rows: 53,040 checks, 0
  mismatches.  Wider structured rows N=9,11,13,16 up to T=20: 5,720 checks, 0
  mismatches.  Degenerate rings N=1,2 and non-dyadic T are included.
- Ring collision/cancellation at N=8, T=8: rules 0,60,90,102 give the zero map;
  rules 150,170,204,240 give the identity map (verified over all 256 rows).
  Rule 90's minimal nilpotence exponent on width 8 is **4**, not 8 (F^8=0 holds
  but is nonminimal); power-of-two widths 1,2,4,8,16 give exponents
  1,1,2,4,8.  Rule 150 is not nilpotent on any ring N<=16 (and cannot be:
  p(1)=1 while x+1 divides x^N+1).
- **Fixed-zero open boundary is different.**  Dropping out-of-range final
  Frobenius offsets is not valid for an open block with fixed zero outside:
  finite-boundary shifts do not commute, so
  `(L+R)^{2^k} != L^{2^k}+R^{2^k}` at the edge.  Smallest counterexample:
  Rule 90, N=2, T=2, row `01` has exact open-boundary output `01` (cell 0 = 1)
  while the naive offset truncation gives 0.  Across N=1..8,T=0..6 there are
  4,602 such mismatches.  Periodic-ring and infinite-line formulas cannot be
  silently reused for this boundary model.
- **Infinite zero-background line is a third model.**  Affine rules with
  constant term do not preserve finite support: Rule 15 on an all-zero infinite
  line is all-ones at T=1 and all-zeros at T=2, whereas a fixed-zero open block
  cell 0 remains 1 at T=2.  Both look like "zero outside `[0,N-1]`"; the output
  semantics differ.  Lane 5 explicitly separates ring/infinite/open models and
  correctly handles the affine constant background.
- Large binary T on small rings: fast polynomial exponentiation / cycle
  reduction verified on 160 rule/width/T combinations including T=2^20,
  2^20-1, 2^20+1; Rule 90 on width 4 at T=2^20 is the zero map and Rule 150 is
  the identity map.  Numeric T can be exponentially larger than its binary
  encoding; algorithms iterating T or enumerating all monomial terms are not
  poly(g,log N,log T).

### 2.3 Exact support/query scaling and the dyadic exception

- On a wide ring, Rule 90/60/102 support is `2^{popcount(T)}`; at
  `T=2^L-1` this is `2^L=T+1`.  Exact checks L=1..12 (support up to 4096) and
  scaling table L=1..10 show support 1024 while binary length is only 10.
  Thus the explicit Frobenius shift-DAG/monomial expansion is exponential in
  log T; a poly(g,log N,log T) claim cannot cite that expansion for arbitrary
  T.  (A different compressed parity algorithm is not ruled out by this.)
- Closed-form audit (225,918 checks, N=1..8, T=0..8, all rows): rules 0/255
  constant for T>=1; 51 `w0[i] xor (T mod 2)`; 170/204/240 shifts/identity;
  128 cyclic AND-cone.  Rule 128 fixes both all-zero and all-one, so it is not
  nilpotent; lane 10's internal `RULE_INFO[128]["class"] = "nonlinear_nilpotent"`
  label is misleading (its actual closed form is AND-cone).
- All-ones dense support family N=3*2^k, T=2^k-1, k=1..10: rules 60/90/102
  have support 1024=T+1 at k=10; Rule 150 support matches lane 10/4 sequence
  3,5,11,21,43,85,171,341,683,1365 exactly.
- Causal-cone count formulas `E(N,T)=sum_{r<T}min(N,2r+1)` and
  `B(N,T)=min(N,2T+1)` verified for all 256 rules, N=1..6, T=0..3, all
  targets (21,504 count rows, 0 mismatches), plus focus rules at N=8,16 up to
  T=7 (56 rows); values matched direct ring evolution.
- **Dyadic fast path scope.**  Lane 5's 4x4 GF(2) matrix contraction achieves
  `O(g+H+log T)` exact row operations for *canonical dyadic* grammars (root
  length N=2^H, every cat equal power-of-two halves), ring and infinite-line.
  Our bounded independent smoke (all dyadic rows H<=2, 16 affine rules,
  T in 0..17, ring all cells and infinite boundary targets) ran 22,176 checks
  with 0 mismatches; lane 5's own 251,647-check battery is separate.  For
  non-power-of-two rings and arbitrary SLP shapes the dyadic fast path raises or
  is unavailable and the fallback term enumeration is exponential in
  popcount(T); no poly(g,log N,log T) claim for arbitrary SLP follows from the
  dyadic result.

## 3. Nonlinear structural classification and hardness reductions

### 3.1 Independent 256-rule screen

All values below are exact full-256 scans; they reproduce the key numeric
claims in lanes 4/6 and extend them with caveats:

- affine rules: 16 = linear 8 `{0,60,90,102,150,170,204,240}` + complements
  `{15,51,85,105,153,165,195,255}`; nonlinear 240;
- ANF degree histogram `{0:2, 1:14, 2:112, 3:128}`; Rule 30 degree 2, Rule
  110 degree 3, Rule 128 degree 3;
- left/right/center permutive counts 16/16/16; both left&right `{90,105,150,165}`;
  union of permutive classes 38; Rule 30 is left-permutive, 110 and 128 not;
- monotone 20, unate 104, self-dual 16, zero-preserving 128, one-preserving 128;
- local deterministic decision-tree depth histogram `{0:2, 1:6, 2:54, 3:194}`;
  exactly 24 depth-2 rules depend on all three variables;
- global reflection+color-inversion group gives 88 orbits (8 size1, 36 size2,
  44 size4); Rule 30 orbit `{30,86,135,149}`, Rule 110 orbit
  `{110,124,137,193}` (disjoint); Rule 90 orbit check included;
- global parity conservation on rings N=3..5 holds exactly for
  `{132,150,170,184,204,222,226,240}`;
- Rule 128 fixes all-zero and all-one, so not nilpotent.

### 3.2 Permutivity does not imply finite-ring bijectivity

- Exact bijectivity sets on periodic rings N=3..8 have counts
  36,8,16,6,16,8.  The rules bijective for every tested width are exactly
  `{15,51,85,170,204,240}` (the six constants/shifts/complements); no
  nontrivial nonlinear rule is bijective for all tested widths.
- The permutive union has 38 rules but only 6 are bijective for all tested
  widths; e.g. Rule 30 is left-permutive and bijective on none of N=3..8, and
  Rules 90/150 are bipermutive yet noninvertible on finite rings.  Thus the
  reading "permutive implies bijective/invertible on periodic rings" is
  refuted; on infinite/full-shift configurations left/right permutivity gives
  surjectivity, a different statement.
- Additive ring invertibility: the polynomial criterion
  `gcd(p(z), z^N+1)=1` matches exact GF(2) matrix rank for all 8 rules x
  N=1..16 (0 mismatches).  Rule 90/60/102 are never invertible because
  `p(1)=0`; Rule 150 is invertible only when the tested gcd condition holds.
- Nilpotence is ring-size dependent: bounded ring dynamics N=5 has 8 nilpotent
  rules `{0,8,22,32,54,64,110,124}`, N=6 has 3 `{0,8,64}`; neither Rule 90
  nor Rule 150 is nilpotent at N=5,6 even though Rule 90 is nilpotent at
  N=4,8.  Unqualified infinite-line/ring nilpotence claims are refuted.
- **Spatial constancy caveat.**  Local maps becoming constant by T=2 are
  exactly the six rules `{0,8,64,239,253,255}` (T=1 only 0,255).  On a fixed
  ring at T=2 this fails for small N: N=4 adds `{90,128,165,254}`, N=5 adds
  `{128,254}`, and N=3 has 64 such rules (cone covers the whole ring); N=6,7
  have exactly the six.  "Exactly six spatially constant by T=2" must be
  qualified by local-map/infinite-line or N>2T+1.

### 3.3 Hardness reduction audit: fixed-rule, time, uniformity, correctness

- **Fixed versus input rule.**  The ECA rule field is 8 bits/256 values, so for
  radius-one ECA a rule-as-input language is a finite union of 256 fixed-rule
  languages; M6 classes equal the max over fixed rules, but a reduction that
  *chooses* the rule per instance (e.g. outputs rule 255 for yes, rule 0 for
  no on a trivial row) does not reduce to any fixed-rule language.  Exact toy:
  Rules 0 and 255 are constant maps for all T>=1 (verified all N<=5), so
  varying-rule can encode an answer bit in the rule choice while the fixed-rule
  subproblems are constant.
- **Time encoding.**  T=2^20 has a 21-bit binary encoding but numeric value
  1,048,576; explicit T-step or 2^popcount term costs are exponential in the
  binary input length.  Any reduction must output T in binary with a
  poly(source-size)-length encoding and must not spend numeric T work;
  unary-T P-completeness (Neary-Woods Rule 110) does not by itself lift to
  binary T.  Lane 7 records exactly this distinction (M1/M2 P, M3 PSPACE,
  M4 EXPTIME upper; EXPTIME-hardness conditional).
- **Uniformity.**  A family of per-horizon machines/advice can encode arbitrary
  bits while no single one-state machine can (exact T=2/3 toy); a hardness
  reduction must be one uniform procedure in the source input, with no
  per-size rule/table advice.
- **Hardness correctness audit of lane 7.**  We independently verified its
  structural guards (orbit membership, linear/affine sets, Rule 30/110
  permutivity), cone formulas, SLP node/depth examples and rule-10/4 claims.
  Lane 7's Theorem L (`H1 => M4 Rule 110 EXPTIME-complete`) is proved as an
  implication; H1 itself (uniform glider-level Cook/Neary-Woods compiler,
  block repetition, phase/output-cell formulas, poly(log t) parameter
  computability) remains unverified and is correctly labeled conjectural.  No
  unconditional EXPTIME-hardness for Rule 110 and no hardness for Rule 30 are
  claimed or should be inferred.  Explicit-row/unary-T P-completeness is cited
  from Neary-Woods, not reproved here.

## 4. Sibling snapshot and spot checks

`external_spot_checks.json` records read-only SHA-256 hashes of 9 sibling
Round-7 worktrees and bounded smoke results:

- lane 1: `clock_source(4)` 5 states/4 entries/3 bits; phase-source searches
  T=3,4 find no smaller than T+1; matches our independent acyclic convention.
- lane 2: `clock_port_report` for T=4 uses 4 phase states/2 bits (the T-state
  cyclic convention) versus lane 1's 5 states/3 bits; recorded as finding F1.
- lane 5: 22,176 independent dyadic smoke checks (all rows H<=2, 16 affine
  rules, T<=17, ring+infinite) 0 failures; huge-T Rule90 zero linear bit and
  Rule150 identity bit; non-dyadic and non-affine rejections pass.
- lane 6: all 10 named window rules derive their claimed normal forms
  (including alternating `32`/`251`); shift-relation search at `a+p<=4` finds
  72 rules, 64 nonlinear; focus degrees match.
- lane 7: orbit/linear/affine sets match; SLP example 8 nodes/depth4; cone
  query agrees with direct ring evolution; structural guard failures 0.
- lane 10: Rule 150 support 1365 and Rule 90 support 1024 at k=10 match our
  sequence; cone counts 24/8 match; `RULE_INFO[128]` class label is
  `"nonlinear_nilpotent"` while all-one-fixed evidence refutes nilpotence.
- lane 8 had no Round-7 files at snapshot time; lane 3 only a Lean artifact
  file; lane 4 artifacts hashed but not re-run exhaustively (its numbers were
  cross-checked independently).

No sibling file was modified.

## 5. Open risks and negative results

- Clock-free cost statements are accounting-indexed: T+1 vs T clock source,
  separate vs joint phase encoding, partial vs total quiescence, and
  horizon/initial-mode conventions all alter exact bit/entry counts.  No
  scalar total is asserted.
- The arbitrary-SLP additive/affine prediction complexity remains open: the
  canonical dyadic matrix algorithm is polynomial, the explicit Frobenius
  expansion is exponential in popcount(T), and non-power-of-two rings/arbitrary
  grammar shapes fall back to the latter.  Our checks neither prove a lower
  bound for all algorithms nor a polynomial algorithm for general SLP.
- Bounded structural claims (bijection N<=8, nilpotence N<=16/rings N<=7,
  symmetry classes, decision-tree depths, rule-128 constancy) are finite
  certificates; extrapolation to all N/infinite lines is not asserted unless
  a short proof is included.
- Hardness remains conditional on H1 for M4; M3 PSPACE-hardness is open; Rule
  30 is unscreened for reductions; fixed-period M5 is in P for fixed p.
- Our independent 256-rule scans use our own encodings/tables; any conflict
  with sibling tables should be resolved against `results.json` and the
  per-rule values in `key_rules`/`spatial_constancy`.
