# Round 8 lane A5 — independent adversarial audit of target A

Owner: lane A5 (`experiments/round8_additive_adv/`, `tests/test_round8_additive_adv.py`).

Status labels used below: **proved**, **independently reproduced**,
**numerically supported**, **conjectural**, **refuted**.  Every result in this
lane is an exact integer, Boolean, GF(2) or finite-table computation on a
declared bounded object; there is no floating point, random sampling, timing
certificate or asymptotic fit.  The checker implementation is fresh and does
not import any sibling Round-7/8 experimental module; a separate read-only
adapter applies the fresh checker to the existing Round-7 dyadic routine.

## 0. Reproduction

```bash
python3 -m experiments.round8_additive_adv.run_all
python3 -m pytest -q tests/test_round8_additive_adv.py
```

`run_all` takes about 11.5 s and writes `data/results.json` and
`manifest.json` (SHA-256 of results and source files).  The test module has 7
tests, runs in about 13.5 s, checks the committed hashes, reruns the fresh
bounded batteries and reproduces `results.json` deterministically.

Files:

- `experiments/round8_additive_adv/core.py` — fresh independent rule
  classification, hash-consed SLP builder/access/enumerator, brute ring/
  infinite/open evolution, exact Frobenius support and scalar carry DP,
  independent 4-state dyadic matrix contraction, ring matrix-power reference,
  exact decision-tree complexity.
- `experiments/round8_additive_adv/checkers.py` — bounded audit batteries and
  the reusable contract checkers `run_algorithm_contract` and
  `validate_reduction_spec`.
- `experiments/round8_additive_adv/run_all.py` — builds/validates certificates,
  writes `data/results.json` + `manifest.json`.
- `experiments/round8_additive_adv/claims.tsv` — claim ledger.
- `experiments/round8_additive_adv/data/results.json`, `manifest.json` —
  machine-readable results and hashes.
- `tests/test_round8_additive_adv.py` — pytest suite.

## 1. Declared model and cost units

- Rule open: **fixed** calibration radius-one elementary CA rule
  `f_r(l,c,h)=(r>>(4*l+2*c+h))&1`; 16 affine rules (8 additive + 8
  complements).  Changing the rule per instance is not allowed by the checker.
- Initial row: binary-concatenation SLP `w_0 in {0,1}^N` of size `g`
  (terminals counted, hash-consed reachable nodes, children precede parents,
  root last).  Expanded length `N`; binary query time `T>=0`; binary target
  cell `i`.
- Boundaries: **ring** (periodic mod `N`), **infinite zero-background**
  (row supported on `[0,N)`, local rule everywhere), and **open fixed-zero**
  (finite block, outside fixed to zero at every step).  They are treated as
  three distinct models, never silently exchanged.
- Cost units reported separately: SLP record inspections, node evaluations,
  GF(2) 4x4 matrix multiplications, low/high bit-transition levels, declared
  working-memory bits (16 per matrix plus acceptance vector), declared program
  bits, explicit row bits, Frobenius support terms and base-cell queries.
  These units are not mixed into a scalar "complexity" score.
- Canonical dyadic grammar: root length `N=2^H`, every `cat` has equal
  power-of-two children.  The fresh matrix contraction is proved/checked only
  for this class; all arbitrary-SLP audits flag any use outside it.
- All searches are bounded with explicit caps (`frobenius_support(max_terms,
  max_updates)`, small-H enumerated words, deterministic finite batteries).
  A bounded failure is reported as a bounded counterexample, not extrapolated
  into a universal impossibility claim.

## 2. Fresh checker suite (for any claimed algorithm or lower bound)

`core.py` independently reimplements:

1. rule classification from the 8-bit truth table and the `D` term convention;
2. SLP construction (`slp_from_word`, `slp_left_fold`,
   `slp_balanced_nondyadic`, `slp_dyadic_zero/delta/constant`,
   `slp_fibonacci_padded`), expansion, point access, depth, canonical flag,
   program-bit serialization, aligned-block counting and node-offset counting;
3. brute evolution on ring/infinite-window/open models and exact query;
4. exact Frobenius support with parity cancellation/caps, scalar coefficient
   DPs on the line and dyadic rings, and exact support-to-output mapping;
5. an independent 4x4 row-source matrix contraction (fresh convention,
   separate from Round-7's implementation) and an independent ring
   `(N+1)x(N+1)` matrix-exponentiation reference for huge binary `T`;
6. exact deterministic decision-tree complexity for small truth tables.

`checkers.py` additionally defines reusable checkers for future A-lane claims:

- `run_algorithm_contract(name, fn, cases, budget_fn)` checks an algorithm's
  bits against brute force on supplied cases and optionally checks declared
  cost metrics.  Self-test: it catches a deliberately wrong always-zero
  algorithm and passes the dyadic algorithm on toy cases.
- `validate_reduction_spec(spec)` checks the declaration fields required of a
  hardness reduction: fixed rule, binary time with polynomial bit length,
  boundary preservation/match, polytime uniformity, matching SLP size
  convention, explicit reduction and polynomial output length.  Self-test:
  it accepts a valid toy and rejects 8 invalid patterns (`varying_rule`,
  `unary_time`, `time_bits_nonpoly`, `boundary_mismatch`,
  `per_horizon_advice`, `size_convention_mismatch`, `not_explicit`,
  `output_nonpoly`).

## 3. Audits and findings

### 3.1 SLP size vs expanded N and canonical-shape conversion

- Independent enumeration of the declared hash-consed reachable SLP class for
  `g=1..5` gives counts `2, 2, 8, 44, 368`; maximum length is exactly
  `2^(g-1)` at every `g`; every enumerated grammar satisfies
  `visits<=depth<=g` and expansion agreement (0 failures).  Canonical dyadic
  grammars always have `g>=H+1` and depth `H+1`; no violation.
- Free-terminal convention: `g_cat` cat rules above one free terminal reach
  `2^(g_cat)` (factor 2 vs counted `g'=g_cat+1`).  Total `g` is not tight when
  nodes are unused: total 8/reachable 3 gives length 2, not 128.
- Declared R6-style program bits first beat explicit row bits at `H=8` for the
  dyadic delta grammar (200 vs 256 bits); tiny rows have program overhead.
- **Canonical-dyadic conversion blow-up (refutes an O(g)-conversion
  assumption).**  On Fibonacci words padded to `2^H`, the arbitrary SLP has
  very few nodes while the exact minimum canonical dyadic grammar
  (= distinct aligned dyadic blocks = canonical builder node count, verified
  equality on every row) grows much faster:

  | `k` | `N` | arbitrary SLP nodes `g` | aligned/canonical nodes | ratio pair |
  |---:|---:|---:|---:|---|
  | 6 | 16 | 10 | 11 | 11/10 |
  | 10 | 128 | 20 | 33 | 33/20 |
  | 14 | 1024 | 29 | 71 | 71/29 |
  | 18 | 8192 | 39 | 205 | 205/39 |

  All `k=3..18` rows have `blocks_equal_canonical_builder=true`.  A
  balanced-but-noncanonical N=8 grammar (depth 5, 9 nodes) is rejected by the
  canonical check; perfect halving of a power-of-two root is canonical, so
  balanced depth alone does not give a non-aligned dyadic division.
- **Verdict:** SLP length bound `N<=2^(g-1)` and small-grammar shape facts
  **independently reproduced**; cheap O(g) conversion to canonical dyadic form
  **refuted** as a general assumption (bounded exact family plus the
  aligned-block count).  This does not prove no other arbitrary-SLP algorithm
  exists.

### 3.2 Canonical-dyadic matrix contraction, cost claims, and huge binary T

- Fresh differential checker: **133,376** ring/infinite comparisons over all
  16 affine rules, `H=0..4` (all words for H<=2, structured words for H=3,4),
  `T` up to 33 including `T=0`, powers/neighbours, ring all cells, near
  boundary targets and far targets via support; **0 failures**.
- Read-only adapter to the existing Round-7 `predict_dyadic`: **86,400**
  comparisons with the same fresh checker/brute reference; **0 failures**.
- Cost accounting on nonzero rows: `node_evals == reachable_nodes`,
  `matrix_muls == 2*cat_nodes`, `transition_levels == H`, ring
  `high_levels == 0`, declared memory equals `16*g+32H+16`; shortcut-zero rows
  correctly report zero node/matrix work and `32H+16` memory bits (less than
  the formula bound, not a violation).  At fixed bit length, numeric `T`
  values (513/515/1021/1023 at H=10) have identical work counts, confirming
  binary-`T` operation growth rather than iteration over `T`.
- **Infinite-line index-bit overclaim (refuted).**  The claim "O(g+logN+logT)
  at any i" omits the bit length of the target index.  For `g=2,H=1,T=1`
  (T bits=1), `i=0` gives 6 high levels while `i=2^100` (101-bit index) gives
  105 high levels, versus `g+H+logT=4`.  The correct bound charges
  `O(log|i|)`.  If the query model restricts `i` to O(logN)-bit indices, the
  original bound is restored.
- **Explicit Frobenius enumeration vs fast dyadic path.**  At `H=12`,
  canonical dyadic delta grammar (`g=25`, 300 program bits vs 4,096 explicit
  bits), `T=1023`, Rule 90 has support 1,024, terms method needs 1,024 SLP
  point queries; the matrix path uses 25 node evaluations/46 matrix
  multiplications and agrees with the independent scalar coefficient DP.
  At `H=21` (`N=2,097,152`), `T=2^20-1` (20-bit binary time), Rule 90 support
  is `2^20=1,048,576`; `frobenius_support` with cap 4,096 raises
  `ResourceLimitError`, while the canonical dyadic delta grammar (`g=43`,
  608 program bits) returns the expected bit with 43 node evaluations, 82
  matrix multiplications, 21 transition levels and 1,376 declared memory bits.
  Rule 150 at the same huge `T` also agrees with its independent scalar carry
  DP and raises the term cap.
- **Plausible wrong algorithm:** padding a non-dyadic ring row with zeros to
  the next power of two and running the dyadic ring algorithm has 312
  mismatches on the bounded N<=4 grid; first witness `N=3`, word `[1,0,0]`,
  Rule 15, `T=3`, `i=0`: true ring 0 vs padded 1.
- **Verdict:** canonical-dyadic positive algorithm **passes** fresh bounded
  exact audit within its model; index-bit cost wording **refuted as stated**;
  explicit term enumeration **refuted** as a poly(logT) algorithm; padded-ring
  candidate **refuted** on a bounded witness.  No arbitrary-SLP poly algorithm
  is established by this audit.

### 3.3 Binary T, high-time-bit collapse, and N=1 boundary defect

- Binary `T` on small rings checked against independent `(N+1)x(N+1)` matrix
  exponentiation: all affine rules, N=2,4,8, T up to `2^20+1`, plus 100-bit
  `T` on N=2,4; 0 failures.
- High-time-bit claims on dyadic rings: even-`|D|` rules `{0,60,90,102}` have
  zero linear map once any time bit >=H is set (264 all-row checks 0 mismatch
  for N=1,2,4 at T=N,2N,2^20); odd-`|D|` rules `{150,170,204,240}` have high
  bits act as identity, so the map equals that at `T mod N` (checked over
  N=1,2,4,8,16 and multiple huge T; 0 failures).
- **Non-dyadic extension is refuted:** with `N=3` (not a power of two), Rule 60
  (`|D|=2` even), `T=4`, `ceil_log2 3=2`, the dyadic shortcut predicts zero
  but exact support mod 3 is `{0,1}`; word `[1,0,0]` evolves to `[1,1,0]`.
  The polynomial identity `S^{2^j}=1` used for dyadic rings fails when N has
  odd factors.
- **N=1 edge defect in the literal N/2 formula (refuted):** exact Rule 90
  nilpotency indices on N=1,2,4,8,16 are `1,1,2,4,8`; the literal `N/2` is
  non-integer at N=1.  Rule 102 indices are `1,2,4,8,16`; Rule 150 periods are
  `1,1,2,4,8` including N=1=1.  The formula is valid for N>=2; the universal
  phrasing needs that qualification.
- **Verdict:** dyadic high-bit collapse **independently reproduced**;
  non-dyadic extension **refuted**; N=1 formula wording **refuted** (edge).

### 3.4 Boundaries: ring vs infinite vs open

- Exhaustive N=1..4 all words, all 16 affine rules, T=0..4, **20,480**
  ring/infinite/open checks (0 failures):
  - interior agreement when `T <= i <= N-1-T`: 2,208 checks, 0 mismatches;
  - first ring vs infinite difference: `N=1, word=[1], Rule 15, T=1, i=0`
    (ring 0 vs infinite 1);
  - first open vs infinite difference **inside the block**:
    `N=1, word=[0], Rule 15, T=2, i=0` (open 1 vs infinite 0); outside-block
    difference also recorded at `i=-1,T=1`;
  - open vs ring difference at the same N=1/T=2 witness.
- Affine constant: uniform on ring (7,840 comparisons, 0 mismatch) and
  infinite line (2,320 comparisons, 0 mismatch), but **nonuniform on the open
  block**: first witness `N=2, word=[0,0], Rule 15, T=2` gives bits `[0,1]`.
- Naive Frobenius offset truncation for the open block: **4,388 mismatches in
  73,824 checks**; first `Rule 90,N=2,T=2,row=01(x=1),i=0` exact 1 vs
  truncated 0.  The fast dyadic routine correctly rejects `model='open'` and
  rejects non-dyadic ring grammars.
- **Verdict:** boundary separations **independently reproduced** (and naive
  boundary transfer **refuted**); affine-constant scope on open confirmed
  nonuniform; any algorithm/lower bound must keep the three models separate.

### 3.5 Cyclic offsets, support formulas, nilpotency, periods

- Exhaustive ring support map vs brute evolution for all 8 additive rules,
  N=1..8, T=0..10 on small/all structured rows: **6,944** checks, 0 failures;
  support size never exceeded `min(N,2T+1)`.
- Wide-ring formulas: Rule 60/90/102 have support `2^popcount(T)` whenever
  `2T<N` (192 checks T=0..63, 0 mismatches).  The first (nondegenerate N>=2)
  failure is `N=2,T=1,Rule 90` support 0 vs `2^popcount=2` with `2T=N`; no
  failure occurs while `2T<N` in the bounded grid.  (N=1 is additionally
  degenerate: Rule 60/90/102 support empty at T>=1.)
- **Support > T+1 refutes universal bound:** Rule 150 (`D={-1,0,1}`) has
  support sizes `3,3,5,11,21,43` at `T=1,2,3,7,15,31`, exceeding `T+1` at
  T=1,3,7,15,31 (first: 3 > 2) while staying within `min(N,2T+1)` (e.g., 43
  <= 63 at T=31).  Rule 150 also refutes a universal `2^popcount` support
  formula; explicit support remains bounded by `|D|^popcount(T)`.
- Nilpotency/period table on dyadic rings (exact bounded support tests):
  Rule90 index `[1,1,2,4,8]` for N=1,2,4,8,16; Rule102 `[1,2,4,8,16]`;
  Rule150 period `[1,1,2,4,8]`; Rules 170/204/240 support size 1 (shift/
  identity, never nilpotent).
- **Verdict:** cyclic offset/support computations **independently reproduced**;
  universal support<=T+1 and 2^popcount readings **refuted**; N=1 N/2 literal
  **refuted**; non-dyadic high-bit shortcut **refuted** (N=3 Rule60 T=4).

### 3.6 Linear automatic-kernel assumptions and offset obstruction

- Carry automaton closure: from initial carry 0, all reachable carries over
  arbitrary `(Tbit,xbit)` transitions are subsets of `{-1,0}` for all 8
  additive rules (exact sets: rule0 `{0}`, rule60 `{0}`, rule90/102/150/170
  `{-1,0}`, rule204/240 `{0}`); no transition leaves the set.
- Scalar coefficient DP vs exact support with 0 mismatches: **25,088**
  infinite-line checks (T<64, x in -24..24) and **7,936** dyadic-ring checks
  (N=1,2,4,8,16, T<32).  Thus the coefficient sequence has a small finite
  automaton; the obstruction is not automaticity itself.
- **Offset-sensitive node witness (refutes node-local kernel summary).**
  On ring N=8, arbitrary noncanonical grammar with word `[1,1,0,1,1,0,0,0]`
  (`g=7`), the same length-3 node `u="110"` occurs at offsets `0` and `3`.
  For Rule 90, `T=1`, `i=0` (support offsets `{1,7}`), the offset-0 occurrence
  contributes 1 and the offset-3 occurrence contributes 0; brute output is 1.
  No single scalar contribution (or offset-blind summary) for `u` can fit
  both placements.
- On the doubling chain (`g=2..10`), the number of distinct `(node,offset)`
  keys in the expanded parse tree is exactly `2^g-1 = 2N-1` (3,7,15,...,1023)
  while only `g` node ids exist.  An offset-aware kernel DP therefore needs
  exponentially many offset states in `g` in this grammar family.
- **Verdict:** finite carry/automatic-kernel property **independently
  reproduced**; offset-blind/node-local kernel DP assumption **refuted** by
  exact witness and offset count.

### 3.7 Lower bounds, model lifting, reduction checker

- Exact base-cell decision-tree complexity equals support size for all affine
  rules (N=2,3,4, all targets i=0, T=0..3) and equals `min(N,2T+1)` for
  Rules 128/254: **216 checks, 0 mismatches**.  Sample N=4: Rule128 T=1 dt=3,
  T=2 dt=4; Rule254 same.  These confirm lower bounds only in the base-cell
  oracle model.
- **Model-lifting refuted:** `Rule128,N=32,T=15` has base oracle bound
  `B=min(32,31)=31`, while the doubling grammar has `g=6` nodes (whole-grammar
  scan reads 6 records and gives the all-ones answer 1).  Thus B does not lower
  bound SLP record queries.  Similarly, Rule90 `H=12,T=1023` has support 1,024
  (base/term query lower bound) while the canonical dyadic fast path uses 25
  node evaluations/46 matrix multiplications.
- Reduction-spec checker self-test: valid toy accepted; all 8 invalid patterns
  rejected with the expected errors.  Algorithm-contract checker self-test:
  catches the wrong always-zero algorithm; accepts fresh dyadic algorithm.
- **Verdict:** base-oracle decision-tree lower bounds **proved/independently
  reproduced** for those finite functions; any unrestricted lift to SLP
  algorithms **refuted** by explicit witnesses; fresh contract checkers
  **independently reproduced**.

### 3.8 Consolidated small counterexamples

| name | exact witness |
|---|---|
| support exceeds T+1 | Rule150, T=1, support size 3 > T+1=2, offsets `[-1,0,1]` |
| ring vs infinite | N=1, word `[1]`, Rule15, T=1, i=0: ring 0, infinite 1 |
| open vs infinite (inside) | N=1, word `[0]`, Rule15, T=2, i=0: open 1, infinite 0 |
| wrap 2^popcount failure (N>=2) | N=2, T=1, Rule90: support 0 vs 2; `2T=N` |
| non-dyadic high-bit shortcut | N=3, Rule60, T=4: support `{0,1}`, word `[1,0,0]` -> `[1,1,0]` |
| padded ring candidate | N=3, word `[1,0,0]`, Rule15, T=3, i=0: ring 0 vs padded 1 |
| N=1 N/2 formula edge | N=1 Rule90 nilpotency index 1; literal N/2 non-integer |
| offset-sensitive node | N=8 word `[1,1,0,1,1,0,0,0]`, node `110` offsets 0/3 contributions 1/0 |
| base-oracle not lift | Rule128 N=32 T=15 B=31 > g=6 |
| support bound not lift | Rule90 H=12 T=1023 support 1024 > fast node evals 25 |
| canonical conversion blow-up | Fibonacci padded N=8192: g=39 vs canonical blocks 205 |

## 4. Verification totals

| audit | exact coverage | checks | failures |
|---|---|---:|---:|
| SLP size/canonical shape | g<=5 enumeration 424 grammars, all-cell access; program bits H=1..16; Fibonacci k=3..18; balanced non-dyadic witness | — | 0 |
| Dyadic contraction | all 16 affine rules, H=0..4, ring all cells + near/far infinite + costs | 133,376 | 0 |
| Round-7 adapter | same fresh checker on existing dyadic routine | 86,400 | 0 |
| Binary T / high bits | huge T vs ring matrix powers, dyadic collapse rows, non-dyadic witness, N=1 rows, Rule150 big T | 2,224 | 0 |
| Boundaries | exhaustive N=1..4, all words/rules/T, interior+affine+open; naive open truncation | 20,480 + 73,824 | 0 audited failures; 4,388 expected naive-truncation counterexamples |
| Cyclic offsets | exhaustive ring support N=1..8, wide formula T=0..63, Rule150 support, nilpotency/period | 6,944 + 192 | 0 |
| Automatic kernel | carry closure, scalar DP vs support, offset witness, doubling offset keys | 33,024 | 0 |
| Lower bounds/reductions | decision-tree 216, lifting witnesses, reduction checker 9 specs, algorithm checker toy | 216 + self-tests | 0 |
| Small counterexamples | 7 named minimal witnesses | — | 0 (expected detections) |

All committed `failure_totals` are 0; the 7 overclaims are intentionally
recorded as refutations, not test failures.

## 5. Target A verdict

**Pass with scope corrections for the canonical-dyadic positive result; open
for arbitrary SLP; several tempting overclaims refuted.**

1. The Round-7 canonical-dyadic affine query algorithm is independently
   reproduced on a large bounded exact grid and against the existing routine
   (0 mismatches).  Its mathematical construction (4x4 state, dyadic matrix
   contraction, affine constant) survives adversarial testing within the
   declared canonical-dyadic ring/infinite model.
2. Its infinite-line cost statement must charge the bit length of the query
   index: exact witness `i=2^100` drives 105 high levels versus 4.  With that
   repair the polynomial-in-encoded-input claim holds for the canonical class.
3. No polynomial arbitrary-SLP algorithm is established, and no unrestricted
   matching lower bound is established.  The explicit term method is
   exponential in `log T` (1,048,576-term support at 20-bit T), canonical
   dyadic recompression can blow up (205 vs 39 nodes on a bounded Fibonacci
   family), and an offset-blind automatic-kernel DP fails on an explicit
   reused-node witness while doubling-chain offset keys are `2^g-1`.
4. Boundary and cyclic models cannot be conflated: ring/infinite/open
   differences appear at N=1, affine constants are nonuniform on open, naive
   open Frobenius truncation fails in 4,388 checks, dyadic high-bit collapse
   fails on non-dyadic N=3, and literal Rule 90 `N/2` fails at N=1.
5. Base-cell/term lower bounds are exact for their oracles but do not lift to
   SLP record queries (Rule128 B=31 vs g=6; Rule90 support 1024 vs fast 25).

Recommended next step for integration: treat `run_algorithm_contract` and
`validate_reduction_spec` as gates for any A1–A4 algorithm/reduction claim;
any claimed arbitrary-SLP poly algorithm must explicitly handle non-dyadic
grammar alignment (not canonical recompression at O(g), not offset-blind node
memoization), and any lower bound must name its oracle and avoid base-cell→SLP
lifting.  The canonical-dyadic theorem may be cited only with the index-bit
qualification and N>=2 edge correction.

## 6. Open risks and limitations

- All checks are bounded exact computations on declared finite ranges; they
  are evidence and small counterexamples, not a proof of a new arbitrary-SLP
  hardness theorem.  Conversely, one counterexample suffices to refute the
  universal overclaims listed above.
- The Fibonacci aligned-block measurement is exact for the declared padded
  words/N<=8192; the structural reason (Sturmian factor complexity) suggests
  continued growth but no unbounded asymptotic theorem is claimed here.
- Cost comparisons depend on declared serialization/matrix/bit units; they do
  not assert wall-clock runtime or physical energy.
- The fresh dyadic implementation uses a row-source matrix convention; it was
  differentially tested against brute force, independent scalar DPs, ring
  matrix powers and the existing Round-7 implementation (0 failures), but is
  not a formal proof of the general theorem.
- No sibling Round-8 A1–A4 files were present in the base tree at audit time;
  the checker suite is self-contained and ready to apply to their claims once
  integrated.  No sibling files were modified.

---

## 7. Round-8 follow-up — adversarial audit of A3 and A1 ⊕P reductions

This follow-up attacks both landed reductions from their definitions:

- **A3** (`experiments/round8_additive_bounds/`): CNF (clauses `<=3`)
  -> base-10 parsimonious SubsetSum -> one-hot subset-sum SLP of size
  `O(m(m+L))`, query `T=(2^m-1)B`, `i=T+t`, for fixed Rules 60/90/102 on
  dyadic ring / zero-padded line / open cone-interior.
- **A1** (`experiments/round8_additive_theory/`): Boolean circuit
  (NOT/AND/OR/XOR fan-in `<=2`) -> 0/1 linear system with gate selectors ->
  base-`B` subset sum -> superincreasing-shift subset-sum SLP of size
  `O(qk)`, query `T=2^H-2^k`, `i=W0`, fixed Rule 102 on the zero-padded
  infinite line only, with the `O(16H)` transposed 4-state mask SLP.

Fresh implementations are in `a3_audit.py` and `a1_audit.py` (no import of
landed A1/A3 code; optional read-only adapters are present and report
unavailable in this isolated branch).  Reproduction:

```bash
python3 -m experiments.round8_additive_adv.run_all
python3 -m pytest -q tests/test_round8_additive_adv.py
```

`run_all` still takes about 12 s; the suite has 9 tests and takes about 14.6 s.
All committed `failure_totals` are 0; the 9 overclaims are intentional
recorded refutations.

### 7.1 A3 reduction: actual counterexample and missing preconditions

**Verdict: REFUTED as unqualified; PASS on repaired nonempty-clause domain.**

Minimal counterexample (`a3_audit.audit_cnf_gadget_and_reduction`):

| field | value |
|---|---|
| input CNF | `nvars=0`, `clauses=[()]` (one empty clause of size 0) |
| CNF -> SubsetSum | weights `[1, 2]`, total `3`, target `t=4`, `L=2`, `B=4` |
| violated Lemma 6.1 precondition | `0<=t<B` fails: `t=4=B` |
| SLP word | length `N=16`, `T=12`, ones `{0,5,10,15}`, `g=8` |
| query cells | Rule60 `i60=16=N`, Rule90 `i90=10`, Rule102 `i102=4` |
| SAT parity | `0` (empty clause unsatisfiable) |
| subset-sum parity | `0` (no subset of `{1,2}` sums to 4) |
| ring Rule60/90/102 bits | `1, 1, 1` (all wrong) |
| cone-inside flags | `False, False, False` (target cell 16 is outside `[0,15]`) |

Also `nvars=0, clauses=[]` gives zero weights; `build_subset_sum_slp` raises
`ValueError: at least one weight required` while the empty formula parity is
1 (missing trivial-instance branch).  `nvars=3, clauses=[()]` gives
`target=4111 > B=4096` and `cone_inside_60=False` (the ring bit happens to be
0, but the claimed cone-interior reduction is already invalid).  In total 4
of 654 tested CNF gadgets had `target>=B`, all involving an empty clause.
Read-only run on landed main (`e9eb35c`/`57c2200`) confirmed
`hardness_instance_from_cnf(0,[()])` returns `all_equal=false` with
`rule60=rule90=rule102=1` vs `sat=subset=0`, and
`build_subset_sum_slp([1,2],4)` accepts `target_cell=16=N`.

**Missing assumptions / repair:** exclude empty clauses (or branch on empty
clause/zero-weight formula as a trivial constant instance), require at least
one weight, and enforce `0<=t<B` in `build_subset_sum_slp`.  For standard
3CNF (nonempty clauses of size 3) every clause digit has total weight digit
`k+3>=4` vs target digit 4, so `target<=total<B` automatically; the
conditional hardness statement survives on that domain.

**What passes independently (repaired domain):**

- Parsimony / no carries: 654 CNFs tested (including empty clauses, repeated
  literals, tautologies), 0 `sat_parity` vs `subset_parity` mismatches, 0
  carry failures (max weight-column digit `<10`; code uses base 10); all
  nonempty-clause gadgets satisfy `target<B` and `target<=total`.
- End-to-end: 307 valid nonempty-clause CNFs (all nonempty single clauses
  `n=1,2`; all nonempty pairs `n=1`; named 4-var/3-clause; deterministic
  random small CNFs) have 0 failures across Rule 60/90/102, cone-interior
  checks, and ring/line/open brute outputs for small `N`.
- Named 4-var/3-clause instance reproduced exactly: weights count 14,
  `L=23`, `g=178`, `N=2^37`, `T_bits=37`, `popcount_T=14`, support `2^14`;
  fresh builder also gets `g=178`.
- Mask selection `T=(2^m-1)B`: over six weight families and all valid
  `t in [0,B)`, submasks of `T` are exactly `{qB}`, T has popcount `m`,
  trailing ones 0, bitlength `m+L`; Rule60/102/90 support offsets and source
  sets are exactly `{qB+t}`, outputs equal subset parity, cone inside true.
  At `t=B` cone flags are false and ring outputs fail (`[1,2]`: bits 1 vs
  parity 0).
- SLP size: 46 weight families including huge gaps (`10^100` weight,
  `L=333`, `N_log2=335`, `g=671 <= bound 4046`; `2^201` weight) all satisfy
  `g <= 4M(M+L+2)+4(M+L)+10`; gaps positive.
- Rule identities and boundaries: 2,832 exhaustive ring/line identity checks
  (N<=4,T<=3) 0 failures; 4,300 boundary checks (1,948 cone-interior
  agreements, 2,352 one-sided open=line) 0 failures; A3 Theorem 4.5 witness
  values reproduced (Rule90 open T2 i0=1, Rule60 open T4 i2=0).
- Conditional implication: fixed rule, binary T, single-cell output,
  `T_bits=M+L`, `popcount_T=M<=T_bits`, `g<=4M(M+L+...)`; `⊕P` upper guess
  has `M<=T_bits` bits and SLP descent; under `P!=⊕P` a poly algorithm would
  imply `P=⊕P`.  No unconditional separation claimed.

### 7.2 A1 reduction: actual counterexample and missing precondition

**Verdict: REFUTED as unqualified implementation; PASS on repaired domain;
agrees with A3 on the common zero-padded-line Rule-102 model.**

Fresh A1 component replay:

- Rule-102 mask DFA vs mask definition: 10,080 checks (H=1..4 all i,T,j plus
  selected H=5..8) 0 failures; mask SLP expands exactly and has 3,5,7,7,8,
  10,11,13,14,16 nodes for H=1..10 (well inside `16(H+1)+4`).
- `T=2^H-L` residue-selection lemma: 3,738 checks / 1,596 selection cases
  across k=1..3, N<=12 using all basis rows, zero/all-one/alternating rows,
  every B<L, submask parity vs residue XOR vs direct line simulation
  (small cases): 0 failures.
- Superincreasing-shift SLP gadget: 12 bounded circuits replayed end-to-end
  (144 checks) with exact parity **and exact solution counts**, no base
  carries, binary T/i, and query bit = circuit parity for all repaired cases.
  Representative exact rows:
  - NOT n=1: q=8, g=71, N=252,294, H=19, T_bits=19, i_bits=12,
    T_popcount=5, support=32, parity=1, count=1.
  - AND n=2: q=14, g=202, N=34,213,372,632, H=36, T_bits=36, i_bits=26,
    T_popcount=8, support=256, parity=1, count=1.
  - OR n=2: same sizes, parity=1, count=3.
  - XOR n=2: g=203, parity=0, count=2.
  - NOT/NOT n=2: q=16, g=197, support=512, parity=0, count=2.
  - 3-input unused-input circuit: q=12, g=108, parity=0, count=4.
- **Minimal landed implementation bug:** `linear_system_from_circuit`'s
  no-gates special case returns `num_vars = output_var + 1` instead of
  including all input variables.  For valid circuit `n_inputs=2, gates=[],
  output_var=0` (output `x0`):
  - circuit parity = `0`, satisfying count = `2` (over 4 assignments);
  - landed branch: `nv=1`, weights `[4,3]`, target `4`, subset parity = `1`,
    subset count = `1`; `parity_mismatch=True`, `count_mismatch=True`.
  For `n_inputs=3, gates=[], output_var=1`, count is 4 vs 2 (parity both 0).
  Read-only run on landed main (`8501a6d`) confirmed the same mismatch in
  `linear_system_from_circuit` + `subset_sum_from_equations` and full query
  replay (`rule102_query_via_support_queries` bit 1 vs circuit parity 0).
  **Fix:** use `num_vars=max(n_inputs, output_var+1)` in the no-gates branch
  (or require at least one gate; a dummy gate can always be added).  All
  tested circuits with `>=1` gate pass fresh replay.

### 7.3 A1 vs A3 model/parameter agreement and hidden-shortcut check

**Agreement on the common model:** both are fixed-rule, arbitrary-SLP,
binary-`T`, binary-`i`, single-cell, exponential-`N`, polynomial-`g/logN/logT`
conditional `P=⊕P` hardness reductions with hard noncanonical-dyadic SLPs.
A1 covers Rule102 on the zero-padded line only; A3 covers Rules60/90/102 and
(cone-interior) ring/line/open.  A1's source is Boolean circuits; A3's source
is CNF/3SAT.  T masks differ (`2^H-2^k` residue mod `2^k` vs
`(2^M-1)2^L` residue mod `2^L`).  No conflicting parameter or hypothesis.

**Mask-SLP / two-SLP inner-product shortcut:** the fresh mask SLP is real and
`O(H)` nodes, and bounded two-SLP GF(2) inner products match Rule-102 line
queries (2,040 checks, 0 failures).  But the bounded helper expands
`Theta(2^H)=Theta(N)` word positions and is not a polynomial algorithm.  The
hard input SLPs are noncanonical dyadic: A1 small gadget `N=1052,g=27` has
133 distinct aligned canonical blocks after padding to 2048; A3 gadget
`[1,2,4,8]` `N=256,g=14` has 50 canonical blocks.  Both lanes explicitly
avoid claiming a mask-SLP algorithm; if a polynomial arbitrary-SLP inner
product with this mask SLP existed, composing it with either reduction would
put `⊕CircuitSAT`/`⊕3SAT` in `P` (i.e. `P=⊕P`).  **No hidden polynomial
shortcut is claimed or found**; absence of a bounded shortcut is not itself a
lower bound, the conditional reduction supplies that argument.  Rule 150
remains open.

### 7.4 Follow-up validation totals

| audit | checks / coverage | failures / verdict |
|---|---:|---|
| A3 identities | 2,832 ring/line identity checks | 0 |
| A3 masks | 576 valid-target mask/query checks over six weight families | 0 |
| A3 SLP size | 46 weight families incl huge gaps | 0 |
| A3 CNF/reduction | 654 CNF parsimony (0 mismatch, 0 carries); 307 valid nonempty CNF replay | 0 valid; 4 target>=B edge witnesses, 1 minimal wrong ring bit |
| A3 boundaries | 4,300 checks (1,948 cone; 2,352 one-sided) | 0 |
| A1 masks | 10,080 DFA/mask-SLP checks + larger-H scaling | 0 |
| A1 mask selection | 3,738 checks / 1,596 selection cases | 0 |
| A1 circuit replay | 12 circuits, 144 checks, parity+count exact | 0 fresh; 1 landed no-gates defect |
| A1 shortcut/model | 2,040 two-SLP checks; mask O(H); model agreement | 0; no shortcut found |

Both reductions are therefore **refuted only on their unqualified edge
implementations** (A3 empty clause / target `>=B`; A1 no-gates allocator),
while their **conditional hardness theorems pass independent bounded replay
and agree on the common model** once those trivial edge guards are repaired.
